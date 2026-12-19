"""Sổ vết thật của M8 (lát 1.8): cài giao diện `SoVet` trên một kho SQLite đã mở bằng `loi.kho.mo`.

Một tệp kho là một chuỗi vân tay riêng (sổ của bộ não, hay kho hệ thống cho dòng không thuộc bộ não nào). Sổ chỉ ghi
thêm: dòng sau mang vân tay dòng trước, và một mốc cuối (`vet_moc`: số dòng, dòng cuối, vân tay cuối) đổi trong cùng
giao dịch với dòng mới. Sửa một ô, rút một dòng ở giữa, bỏ dòng đầu, chèn dòng tay, cắt đuôi, thay sổ rỗng, mất mốc
đều bị `kiem_so` bắt; `kiem_chuoi` chỉ ra dòng hỏng đầu tiên, và báo lỗi `SoVetHong` khi sổ hỏng mà không có dòng nào
để chỉ (không bao giờ trả trống như sổ lành). Đưa hàm `ky` thì mốc cuối mang chữ ký, sửa cả dòng cuối lẫn mốc vẫn bị
bắt; khoá ký lấy ở đâu là việc của bên gọi.

- `ghi`: kiểm đủ ô bắt buộc theo hợp đồng, che chữ bằng `loi.vet.che.che`, rồi mới ghi. Sổ đang hỏng hay kho đang
  bận quá giờ chờ thì không ghi được, và `ghi_roi_chay` không chạy lệnh ra ngoài.
- `vi_sao`: các dòng của một việc theo thứ tự ghi. Khách không xem được; người bộ não khác không xem được, trừ anh.
  Chữ được che lại trước khi trả ra: mẫu che thêm sau này bắt được chữ cũ thì dòng trả ra không mang chữ.
- `bao`: tin báo nằm ở chuông web, chữ đã che, nhiều lỗi cùng gốc của một người là một tin. Kênh ngoài, tắt tiếng
  là việc của Phần 7.
- `xoa_chu`: xoá chữ theo yêu cầu; ghi dòng vết loại xoa trước, rồi mới làm trống chữ. Vân tay của dòng tính trên
  vân tay của nội dung nên chuỗi vẫn kiểm được.
- `rut_gon`: dòng thường quá 12 tháng thì bỏ chữ, còn ai, làm gì, lúc nào; dòng của tiền, quyền, thẻ giữ đủ 5 năm.
  Hẹn giờ chạy là việc của Phần 13. Không dòng nào bị bỏ khỏi sổ.

Giờ (`luc`, mili giây) và mã do bên gọi đưa: tệp này không đọc giờ máy, không tự sinh mã. Ba bảng `vet`, `vet_moc`,
`tin_bao` do tệp này tự bảo đảm lúc mở, vì khuôn đầu của kho chưa có chúng.
"""

import dataclasses
import hmac
import json
import sqlite3
from contextlib import contextmanager
from dataclasses import dataclass

from loi.hop_dong.chung import NGAY, Ai, Tien, TuChoi, kiem, ma_dung, nhan, van_tay_cua, xuat
from loi.hop_dong.m1_nguoi import NguCanhNguoi
from loi.hop_dong.m2_quyen import QuyetDinh, YDinh
from loi.hop_dong.m8_vet import DongVetMoi, TinBao, Vet, van_tay_vet
from loi.kho.loi import LoiKho
from loi.kho.mo import Kho
from loi.vet.che import che

HAN_THUONG = 366 * NGAY  # 12 tháng, tính dư để không bao giờ rút sớm hơn 12 tháng lịch (câu 146)
HAN_GIU_LAU = 1827 * NGAY  # 5 năm, tính dư để không bao giờ rút sớm hơn 5 năm lịch
LOAI_GIU_LAU = ("the", "doi_quyen", "dung_khan", "cho_muon_goi", "tu_choi_vao")  # dòng của quyền và thẻ
TRAN_RUT_MOT_LAN = 10_000
MAC_DINH_RUT_MOT_LAN = 1_000
VAN_TAY_TAM = "0" * 64  # chỗ giữ tạm trước khi tính vân tay thật của dòng

_LONG = {"nguoi": Ai, "quyet_dinh": QuyetDinh, "y_dinh": YDinh, "tien": Tien}  # ô lồng, cất dạng JSON
_COT_VET = tuple(f.name for f in dataclasses.fields(Vet))
_COT_TIN = tuple(f.name for f in dataclasses.fields(TinBao))
_KHUON = (
    """CREATE TABLE IF NOT EXISTS vet (
    thu_tu INTEGER PRIMARY KEY AUTOINCREMENT, ma TEXT NOT NULL UNIQUE, luc_tao INTEGER NOT NULL,
    ban INTEGER NOT NULL, viec TEXT, buoc INTEGER, nguoi TEXT NOT NULL, cua TEXT NOT NULL, loai TEXT NOT NULL,
    ban_model TEXT, ban_hien_chuong INTEGER NOT NULL, ban_cong_cu INTEGER NOT NULL, ngu_canh TEXT, quyet_dinh TEXT,
    y_dinh TEXT, the TEXT, phieu_kiem TEXT, tien TEXT, noi_dung_da_che TEXT NOT NULL, da_xoa INTEGER NOT NULL,
    van_tay_noi_dung TEXT NOT NULL, van_tay_truoc TEXT, van_tay TEXT NOT NULL, luc_rut_gon INTEGER) STRICT""",
    "CREATE INDEX IF NOT EXISTS vet_theo_viec ON vet (viec, thu_tu)",
    """CREATE TABLE IF NOT EXISTS vet_moc (
    so INTEGER PRIMARY KEY CHECK (so = 1), so_dong INTEGER NOT NULL, thu_tu_cuoi INTEGER NOT NULL,
    van_tay_cuoi TEXT NOT NULL, chu_ky TEXT) STRICT""",
    """CREATE TABLE IF NOT EXISTS tin_bao (
    thu_tu INTEGER PRIMARY KEY AUTOINCREMENT, ma TEXT NOT NULL UNIQUE, luc_tao INTEGER NOT NULL,
    ban INTEGER NOT NULL, muc TEXT NOT NULL, nguoi TEXT NOT NULL, noi_dung TEXT NOT NULL, goc_loi TEXT,
    kenh TEXT NOT NULL, trang_thai TEXT NOT NULL, luc_doc INTEGER) STRICT""",
)
_DOC_VET = f"SELECT thu_tu, {', '.join(_COT_VET)} FROM vet"
_DOC_TIN = f"SELECT {', '.join(_COT_TIN)} FROM tin_bao"


class LoiVet(LoiKho):
    """Lỗi của Sổ vết."""


class KhongGhiDuocVet(LoiVet):
    """Dòng vết không ghi được (kho bận quá giờ chờ, tệp hỏng, mất bảng): việc đang chờ dòng vết này không được chạy."""


class SoVetHong(LoiVet):
    """Sổ vết không còn lành: không ghi tiếp, không trả dòng hỏng ra như lời thật."""


@dataclass(frozen=True)
class KetQuaKiem:
    lanh: bool
    so_dong: int  # số dòng đã đọc tới lúc dừng
    dong: Vet | None = None  # dòng hỏng đầu tiên; trống khi sổ lành, hay khi hỏng ở mốc cuối
    thu_tu: int | None = None  # dòng hỏng là dòng thứ mấy của sổ, đếm từ 1
    ly_do: str = ""


@dataclass(frozen=True)
class KetQuaRutGon:
    da_rut: int  # số dòng đã bỏ chữ; ở chế độ chạy thử là số dòng sẽ bỏ
    con_lai: int  # số dòng tới hạn còn chờ lần gọi sau
    chay_thu: bool


def _json(gt) -> str | None:
    return None if gt is None else json.dumps(xuat(gt), sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def _tho(hang) -> dict:
    """Một hàng của bảng `vet` (đã bỏ cột `thu_tu`) thành dữ liệu thô theo tên trường của hợp đồng."""
    d = dict(zip(_COT_VET, hang))
    d["da_xoa"] = {0: False, 1: True}.get(d["da_xoa"], d["da_xoa"])
    for ten in _LONG:
        if d[ten] is not None:
            try:
                d[ten] = json.loads(d[ten])
            except ValueError:
                pass  # ô không còn là JSON: để nguyên, hợp đồng sẽ từ chối
    return d


def _dung(hang) -> tuple[Vet, list[str]]:
    """Dựng `Vet` từ một hàng. Trả kèm các chỗ sai so với hợp đồng; hàng sai vẫn dựng được để chỉ ra đúng dòng."""
    d = _tho(hang)
    try:
        return nhan(Vet, d), []
    except TuChoi as e:
        for ten, kieu in _LONG.items():
            if isinstance(d[ten], dict):
                try:
                    d[ten] = nhan(kieu, d[ten])
                except TuChoi:
                    pass
        return Vet(**d), list(e.loi)


def _giu_lau(d: dict) -> bool:
    """Dòng của tiền, quyền, thẻ: có tiền, gắn với một thẻ, thuộc loại của quyền và thẻ, hoặc Cửa quyền không cho
    làm ngay (ra thẻ, từ chối). Ô quyết định không đọc được thì coi là giữ lâu."""
    if d["tien"] is not None or d["the"] is not None or d["loai"] in LOAI_GIU_LAU:
        return True
    qd = d["quyet_dinh"]
    return qd is not None and not (isinstance(qd, dict) and qd.get("ket_qua") == "lam")


def ghi_roi_chay(so_vet, dong: DongVetMoi, luc: int, chay):
    """Lệnh ra ngoài: ghi vết xong mới được chạy. `ghi` từ chối hay hỏng thì lỗi đi thẳng lên, `chay` không được
    gọi. Trả (dòng vết, kết quả của `chay`); ghi kết quả của lệnh thành dòng vết sau đó là việc của bên gọi."""
    vet = so_vet.ghi(dong, luc)
    return vet, chay(vet)


class SoVetThat:
    def __init__(self, kho: Kho, sinh_ma, ky=None):
        """`sinh_ma(tên bảng)` trả mã mới. `ky(chữ)` trả chữ ký của mốc cuối, hoặc bỏ trống là mốc không ký."""
        if type(kho) is not Kho or not callable(sinh_ma) or not (ky is None or callable(ky)):
            raise TuChoi("Sổ vết: cần một kho đã mở, hàm sinh mã, và hàm ký nếu có")
        self.kho, self._ma, self._ky = kho, sinh_ma, ky
        try:
            kho.nd.execute("PRAGMA secure_delete=ON")  # chữ đã bỏ thì ghi đè bằng số không, không nằm lại trong tệp
            for lenh in _KHUON:
                kho.nd.execute(lenh)
        except sqlite3.Error as e:
            raise LoiVet(f"Sổ vết: không bảo đảm được bảng của sổ ({e})") from e

    # ---------- đồ dùng bên trong ----------

    @contextmanager
    def _giao_dich(self, kieu: str = "IMMEDIATE"):
        nd = self.kho.nd
        nd.execute(f"BEGIN {kieu}")
        try:
            yield nd
            nd.execute("COMMIT")
        except BaseException:
            try:
                nd.execute("ROLLBACK")
            except sqlite3.Error:
                pass
            raise

    def _chu_ky(self, so_dong: int, thu_tu: int, van_tay: str) -> str | None:
        return None if self._ky is None else str(self._ky(f"vet_moc:{so_dong}:{thu_tu}:{van_tay}"))

    def _moc_khop(self, moc, so_dong, thu_tu, van_tay) -> str:
        """Lời nói rõ mốc cuối lệch ở đâu; rỗng là khớp. `so_dong` trống thì không so số dòng."""
        if moc is None:
            return "" if thu_tu is None else "mất mốc cuối mà sổ đã có dòng"
        if self._ky is not None:
            can = self._chu_ky(moc[0], moc[1], moc[2])
            if moc[3] is None or not hmac.compare_digest(str(moc[3]), can):
                return "mốc cuối: chữ ký không khớp"
        if (moc[1], moc[2]) != (thu_tu, van_tay) or (so_dong is not None and moc[0] != so_dong):
            return "mốc cuối không khớp dòng cuối của sổ: sổ bị cắt đuôi, bị thay, hay có dòng thêm tay"
        return ""

    def _ghi_trong(self, nd, dong: DongVetMoi, luc: int) -> Vet:
        """Ghi một dòng trong giao dịch đang mở: nối vào dòng cuối, rồi dời mốc cuối."""
        cuoi = nd.execute("SELECT thu_tu, van_tay FROM vet ORDER BY thu_tu DESC LIMIT 1").fetchone() or (None, None)
        moc = nd.execute("SELECT so_dong, thu_tu_cuoi, van_tay_cuoi, chu_ky FROM vet_moc WHERE so = 1").fetchone()
        lech = self._moc_khop(moc, None, *cuoi)
        if lech:
            raise SoVetHong(f"sổ vết không còn lành, không ghi tiếp: {lech}")
        chu = che(dong.noi_dung_da_che)
        truong = {f.name: getattr(dong, f.name) for f in dataclasses.fields(dong)}
        vet = Vet(**{**truong, "noi_dung_da_che": chu}, ma=self._ma("vet"), luc_tao=luc, ban=Vet.BAN, da_xoa=False,
                  van_tay_noi_dung=van_tay_cua(chu), van_tay_truoc=cuoi[1], van_tay=VAN_TAY_TAM)
        vet = kiem(dataclasses.replace(vet, van_tay=van_tay_vet(vet)))
        gia_tri = [_json(getattr(vet, c)) if c in _LONG else getattr(vet, c) for c in _COT_VET]
        thu_tu = nd.execute(f"INSERT INTO vet ({', '.join(_COT_VET)}) VALUES ({', '.join('?' * len(_COT_VET))})",
                            gia_tri).lastrowid
        so_dong = (moc[0] if moc else 0) + 1
        nd.execute("INSERT INTO vet_moc (so, so_dong, thu_tu_cuoi, van_tay_cuoi, chu_ky) VALUES (1, ?, ?, ?, ?) "
                   "ON CONFLICT (so) DO UPDATE SET so_dong = excluded.so_dong, thu_tu_cuoi = excluded.thu_tu_cuoi, "
                   "van_tay_cuoi = excluded.van_tay_cuoi, chu_ky = excluded.chu_ky",
                   (so_dong, thu_tu, vet.van_tay, self._chu_ky(so_dong, thu_tu, vet.van_tay)))
        return vet

    def _nguoi_xem(self, nguoi, lam_gi: str) -> NguCanhNguoi:
        if type(nguoi) is not NguCanhNguoi:
            raise TuChoi(f"{lam_gi}: phải đưa ra NguCanhNguoi của người đang dùng")
        nguoi = kiem(nguoi)
        if nguoi.cap == "khach":
            raise TuChoi(f"{lam_gi}: khách không xem được vết")
        if self.kho.loai == "bo_nao" and nguoi.bo_nao != self.kho.cua and nguoi.cap != "chu":
            raise TuChoi(f"{lam_gi}: vết của bộ não khác, chỉ anh hỏi chéo được")
        return nguoi

    def _tra_ra(self, vet: Vet) -> Vet:
        """Che trước khi trả ra. Chữ trong sổ mà bộ che hôm nay còn bắt được gì thì dòng trả ra không mang chữ,
        đúng khuôn của một dòng đã bỏ chữ (sổ không đổi, vân tay giữ nguyên)."""
        if vet.da_xoa or che(vet.noi_dung_da_che) == vet.noi_dung_da_che:
            return vet
        return dataclasses.replace(vet, noi_dung_da_che="", da_xoa=True)

    def _don_byte(self) -> None:
        """Sau khi bỏ chữ: dồn tệp WAL về tệp chính và cho lần ghi sau viết đè từ đầu tệp WAL. Phần đuôi tệp WAL
        có thể còn chữ cũ tới khi bị viết đè hay tới khi kho đóng (xem bàn giao 1.8). Không dồn được thì lần sau."""
        try:
            self.kho.nd.execute("PRAGMA wal_checkpoint(RESTART)").fetchall()
        except sqlite3.Error:
            pass

    # ---------- giao diện `SoVet` ----------

    def ghi(self, dong, luc):
        if type(dong) is not DongVetMoi:
            raise TuChoi("ghi: cần DongVetMoi")
        if type(luc) is not int or luc < 0:
            raise TuChoi("ghi: thiếu giờ; giờ phải là số mili giây do bên gọi đưa")
        dong = kiem(dong)
        try:
            with self._giao_dich() as nd:
                return self._ghi_trong(nd, dong, luc)
        except sqlite3.Error as e:
            raise KhongGhiDuocVet(f"không ghi được dòng vết ({e})") from e

    def vi_sao(self, nguoi, viec):
        self._nguoi_xem(nguoi, "vi_sao")
        if not ma_dung(viec, "viec"):
            raise TuChoi("vi_sao: phải gọi bằng mã việc")
        ra = []
        for hang in self.kho.nd.execute(_DOC_VET + " WHERE viec = ? ORDER BY thu_tu", (viec,)).fetchall():
            vet, loi = _dung(hang[1:])
            if loi:
                raise SoVetHong(f"dòng vết {vet.ma} không còn đúng như lúc ghi: {loi[0]}")
            ra.append(self._tra_ra(vet))
        return tuple(ra)

    def bao(self, muc, nguoi, noi_dung, luc, goc_loi=None):
        chu = che(noi_dung) if type(noi_dung) is str else noi_dung
        tin = kiem(TinBao(ma="tin_bao_" + "0" * 26, luc_tao=luc, ban=TinBao.BAN, muc=muc, nguoi=nguoi, noi_dung=chu,
                          goc_loi=goc_loi, kenh="chuong_web", trang_thai="cho"))
        try:
            with self._giao_dich() as nd:
                if goc_loi is not None:  # nhiều lỗi cùng gốc của một người là một tin
                    cu = nd.execute(_DOC_TIN + " WHERE goc_loi = ? AND nguoi = ? ORDER BY thu_tu LIMIT 1",
                                    (goc_loi, nguoi)).fetchone()
                    if cu is not None:
                        return nhan(TinBao, dict(zip(_COT_TIN, cu)))
                tin = kiem(dataclasses.replace(tin, ma=self._ma("tin_bao")))
                nd.execute(f"INSERT INTO tin_bao ({', '.join(_COT_TIN)}) VALUES ({', '.join('?' * len(_COT_TIN))})",
                           [getattr(tin, c) for c in _COT_TIN])
                return tin
        except sqlite3.Error as e:
            raise LoiVet(f"không ghi được tin báo ({e})") from e

    def kiem_chuoi(self):
        kq = self.kiem_so()
        if kq.lanh:
            return None
        if kq.dong is None:
            raise SoVetHong(f"sổ vết hỏng mà không có dòng nào để chỉ: {kq.ly_do}")
        return kq.dong

    # ---------- ngoài giao diện: kiểm cả sổ, đọc, xoá chữ, rút gọn ----------

    def kiem_so(self) -> KetQuaKiem:
        """Đọc cả sổ từ dòng đầu: từng dòng đúng hợp đồng, vân tay khớp, nối đúng dòng trước; rồi so mốc cuối."""
        try:
            with self._giao_dich("DEFERRED") as nd:
                truoc, dem, thu_tu = None, 0, None
                for hang in nd.execute(_DOC_VET + " ORDER BY thu_tu"):
                    dem += 1
                    vet, loi = _dung(hang[1:])
                    if not loi and vet.van_tay_truoc != truoc:
                        loi = ["van_tay_truoc: không khớp dòng đứng trước, có dòng bị rút, bị chèn hay bị đổi chỗ"]
                    if loi:
                        return KetQuaKiem(lanh=False, so_dong=dem, dong=vet, thu_tu=dem, ly_do=loi[0])
                    truoc, thu_tu = vet.van_tay, hang[0]
                moc = nd.execute("SELECT so_dong, thu_tu_cuoi, van_tay_cuoi, chu_ky FROM vet_moc WHERE so = 1"
                                 ).fetchone()
                lech = self._moc_khop(moc, dem, thu_tu, truoc)
                return KetQuaKiem(lanh=not lech, so_dong=dem, ly_do=lech)
        except sqlite3.Error as e:
            return KetQuaKiem(lanh=False, so_dong=0, ly_do=f"không đọc được sổ hay mốc cuối ({e})")

    @property
    def dong(self) -> tuple:
        """Mọi dòng đang nằm trong sổ, theo thứ tự ghi, đúng như đang cất (chưa che lại, chưa kiểm chuỗi)."""
        return tuple(_dung(h[1:])[0] for h in self.kho.nd.execute(_DOC_VET + " ORDER BY thu_tu").fetchall())

    @property
    def tin_bao(self) -> dict:
        cac = self.kho.nd.execute(_DOC_TIN + " ORDER BY thu_tu").fetchall()
        return {h[0]: nhan(TinBao, dict(zip(_COT_TIN, h))) for h in cac}

    def xoa_chu(self, nguoi, ma_vet, dong_xoa, luc) -> Vet:
        """Xoá chữ của một dòng theo yêu cầu. `dong_xoa` là dòng vết loại xoa của chính lần xoá này: ghi nó trước,
        rồi mới làm trống chữ, trong cùng một giao dịch. Ai được xoá là việc của Cửa quyền; ở đây chỉ chặn khách
        và người bộ não khác. Gọi lại với dòng đã xoá thì không làm gì thêm ngoài dòng vết mới."""
        self._nguoi_xem(nguoi, "xoa_chu")
        if not ma_dung(ma_vet, "vet"):
            raise TuChoi("xoa_chu: phải gọi bằng mã dòng vết")
        if type(dong_xoa) is not DongVetMoi or dong_xoa.loai != "xoa":
            raise TuChoi("xoa_chu: cần DongVetMoi loại xoa của lần xoá này")
        if type(luc) is not int or luc < 0:
            raise TuChoi("xoa_chu: thiếu giờ")
        dong_xoa = kiem(dong_xoa)
        try:
            with self._giao_dich() as nd:
                if nd.execute("SELECT 1 FROM vet WHERE ma = ?", (ma_vet,)).fetchone() is None:
                    raise TuChoi(f"xoa_chu: không có dòng vết {ma_vet}")
                self._ghi_trong(nd, dong_xoa, luc)
                nd.execute("UPDATE vet SET noi_dung_da_che = '', da_xoa = 1 WHERE ma = ? AND da_xoa = 0", (ma_vet,))
                hang = nd.execute(_DOC_VET + " WHERE ma = ?", (ma_vet,)).fetchone()
        except sqlite3.Error as e:
            raise KhongGhiDuocVet(f"không xoá được chữ của dòng vết ({e})") from e
        self._don_byte()
        return _dung(hang[1:])[0]

    def rut_gon(self, luc, *, han_thuong: int = HAN_THUONG, han_giu_lau: int = HAN_GIU_LAU,
                toi_da: int = MAC_DINH_RUT_MOT_LAN, chay_thu: bool = False) -> KetQuaRutGon:
        """Bỏ chữ của dòng đã quá hạn giữ, cũ trước: dòng thường sau `han_thuong`, dòng của tiền, quyền, thẻ sau
        `han_giu_lau`. Dòng còn lại ai, làm gì, lúc nào và các vân tay, nên chuỗi vẫn kiểm được. Hai hạn là số anh
        đổi được ở Cài đặt, bên gọi đưa vào. Gọi lại không làm gì thêm; `chay_thu` chỉ đếm."""
        so = (luc, han_thuong, han_giu_lau, toi_da)
        if any(type(x) is not int for x in so) or luc < 0 or han_thuong <= 0 or han_giu_lau < han_thuong:
            raise TuChoi("rut_gon: giờ và hai hạn phải là số mili giây, hạn giữ lâu không ngắn hơn hạn thường")
        if not 1 <= toi_da <= TRAN_RUT_MOT_LAN or type(chay_thu) is not bool:
            raise TuChoi(f"rut_gon: mỗi lần từ 1 tới {TRAN_RUT_MOT_LAN} dòng, chay_thu là đúng hoặc sai")
        try:
            with self._giao_dich("DEFERRED" if chay_thu else "IMMEDIATE") as nd:
                cu = nd.execute(_DOC_VET + " WHERE da_xoa = 0 AND luc_tao <= ? ORDER BY thu_tu",
                                (luc - han_thuong,)).fetchall()
                toi_han = [h[0] for h in cu
                           if not _giu_lau(_tho(h[1:])) or h[1 + _COT_VET.index("luc_tao")] <= luc - han_giu_lau]
                lam = toi_han[:toi_da]
                if not chay_thu:
                    nd.executemany("UPDATE vet SET noi_dung_da_che = '', da_xoa = 1, luc_rut_gon = ? "
                                   "WHERE thu_tu = ? AND da_xoa = 0", [(luc, t) for t in lam])
        except sqlite3.Error as e:
            raise LoiVet(f"không rút gọn được sổ vết ({e})") from e
        if lam and not chay_thu:
            self._don_byte()
        return KetQuaRutGon(da_rut=len(lam), con_lai=len(toi_han) - len(lam), chay_thu=chay_thu)
