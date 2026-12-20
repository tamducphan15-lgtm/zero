"""Sổ vết thật của M8 (lát 1.8): cài giao diện `SoVet` trên một kho SQLite đã mở bằng `loi.kho.mo`.

Một tệp kho là một chuỗi vân tay riêng (sổ của bộ não, hay kho hệ thống cho dòng không thuộc bộ não nào). Sổ chỉ ghi
thêm: dòng sau mang vân tay dòng trước, và một mốc cuối (`vet_moc`: số dòng, dòng cuối, vân tay cuối, số dòng đã bỏ
chữ) đổi trong cùng giao dịch với dòng mới. Sửa một ô, rút một dòng ở giữa, bỏ dòng đầu, chèn dòng tay, cắt đuôi,
thay sổ rỗng, bỏ chữ không qua Sổ vết đều bị `kiem_so` bắt; `kiem_chuoi` chỉ ra dòng hỏng đầu tiên, và báo lỗi
`SoVetHong` khi sổ hỏng mà không có dòng nào để chỉ (không bao giờ trả trống như sổ lành).

Luật mốc (bản sửa thiết kế số 5, phiên nối 1.8d):
- Dòng mốc có từ lúc tạo kho: bước đổi khuôn 0003 ghi mốc số 0 (số dòng 0, thứ tự cuối 0, vân tay cuối rỗng, không
  ký). Kho đã qua bước đó (số khuôn từ `KHUON_CO_MOC_DAU`) mà mất dòng mốc là sổ hỏng, kể cả khi không còn dòng vết
  nào: `kiem_so` không lành, `ghi` từ chối. Kho còn ở khuôn thấp hơn thì chưa có mốc lúc tạo, sổ rỗng không mốc vẫn
  được coi là sổ mới.
- Mốc số 0 chỉ khớp sổ không có dòng nào, và ngược lại; mốc số 0 không ký, sổ có hàm ký vẫn nhận nó.
- Đưa hàm `ky` thì từ lần ghi đầu mốc luôn ký; chữ ký phủ số dòng, dòng cuối, vân tay cuối và số dòng đã bỏ chữ.
  Sổ mà dòng mốc đã mang chữ ký thì không mở được khi không đưa hàm ký, và kết nối không ký đã mở từ trước không ghi
  tiếp được. Khoá ký lấy ở đâu là việc của bên gọi.
- `xoa_chu`, `rut_gon` tăng số dòng đã bỏ chữ của mốc trong cùng giao dịch; `kiem_so` so nó với số dòng đang mang dấu
  đã xoá, lệch là sổ hỏng.
- Còn hở, đã nhận, chờ mốc neo ngoài tệp sổ (phiên nối 1.8f): đặt lại một dòng mốc cũ đã ký; xoá trắng sổ rồi đặt
  mốc về số 0. Mốc chưa ký thì người sửa được tệp sổ tính lại được cả chuỗi lẫn mốc.

- `ghi`: kiểm đủ ô bắt buộc theo hợp đồng, che chữ và ô `ban_model` bằng `loi.vet.che.che`, rồi mới ghi. Sổ đang
  hỏng hay kho đang bận quá giờ chờ thì không ghi được, và `ghi_roi_chay` không chạy lệnh ra ngoài.
- `vi_sao`: các dòng của một việc theo thứ tự ghi. Chỉ người có cấp chu đọc được (câu 239; người giao, người nhận
  và Quản lý chờ Sổ việc của lát 3.1). Mỗi lần trả vết thì ghi trước một dòng vết loại xem mang đúng người gọi, giờ
  lấy từ hàm `gio` đưa lúc dựng; dòng xem để trống ô `viec`, mã việc nằm trong câu tả. Không ghi được thì không trả.
  Chữ được che lại trước khi trả ra: mẫu che thêm sau này bắt được chữ cũ thì dòng trả ra không mang chữ.
- `bao`: tin báo nằm ở chuông web, chữ đã che, nhiều lỗi cùng gốc của một người là một tin. Kênh ngoài, tắt tiếng
  là việc của Phần 7.
- `xoa_chu`: xoá chữ theo yêu cầu, chỉ cấp chu (câu 243). Sổ vết tự dựng dòng vết loại xoa mang đúng người gọi,
  ghi nó trước rồi mới làm trống chữ. Dòng giữ 5 năm chưa hết hạn thì từ chối, trừ lối `khach_xin_xoa` (câu 245):
  lời gọi mang mã khách, và chỉ nhận dòng mà ô `nguoi` là đúng khách đó; không có lối theo danh sách mã việc (đã
  bỏ ở phiên nối 1.9f, điểm M5 của lượt kiểm an toàn thứ hai). Vân tay của dòng tính trên vân tay của nội dung nên
  chuỗi vẫn kiểm được. Bỏ chữ xong thì gọi `don_wal` của `loi.kho.mo` để chữ cũ không nằm lại trong tệp WAL; chưa
  dồn được (còn kết nối khác đang đọc) thì `cho_don_wal` là đúng và lần ghi, lần bỏ chữ sau dồn lại.
- `rut_gon`: chỉ cấp chu; dòng thường quá 12 tháng thì bỏ chữ, còn ai, làm gì, lúc nào và các ô máy đọc (câu 241);
  dòng của tiền, quyền, thẻ, đăng nhập, đổi cài đặt giữ đủ 5 năm (câu 242). Hai hạn không nhận số dưới 366 ngày và
  1.827 ngày (câu 243). Rút được ít nhất một dòng thì ghi một dòng vết loại xoa trong cùng giao dịch. Hẹn giờ chạy
  là việc của Phần 13. Không dòng nào bị bỏ khỏi sổ.
- Dòng vết loại xoa (của `xoa_chu`, của `rut_gon`, và của lần dọn thùng rác vì cùng loại) cũng là dòng giữ 5 năm
  (câu 255, bản sửa thiết kế số 6, phiên nối 1.8g): quá 12 tháng không bị rút gọn, lý do `chu_xoa` không xoá được
  chữ của nó trước hạn. Vì vậy dòng xoa của một lần rút gọn không bị rút ở lần rút kế rồi sinh ra một dòng xoa mới.

Giờ (`luc`, mili giây) và mã do bên gọi đưa: tệp này không đọc giờ máy, không tự sinh mã. Ba bảng `vet`, `vet_moc`,
`tin_bao` do bước đổi khuôn của kho tạo (`loi\\kho\\doi\\`); tệp này không tạo bảng nào, kho thiếu bảng thì Sổ vết
không dựng được. Sổ vết không có đường đọc cả sổ không xét người: đọc vết chỉ qua `vi_sao`.
"""

import dataclasses
import hmac
import json
import sqlite3
from contextlib import contextmanager
from dataclasses import dataclass

from loi.hop_dong.chung import NGAY, Ai, Tien, TuChoi, kiem, ma_dung, nhan, van_tay_cua, xuat
from loi.hop_dong.m1_nguoi import NguCanhNguoi, kiem_dau
from loi.hop_dong.m2_quyen import QuyetDinh, YDinh
from loi.hop_dong.m8_vet import DongVetMoi, TinBao, Vet, van_tay_vet
from loi.kho.loi import ChuaDonDuoc, LoiKho
from loi.kho.mo import Kho, don_wal, la_kho_da_mo
from loi.vet.che import che

HAN_THUONG = 366 * NGAY  # 12 tháng, tính dư để không bao giờ rút sớm hơn 12 tháng lịch (câu 146)
HAN_GIU_LAU = 1827 * NGAY  # 5 năm, tính dư để không bao giờ rút sớm hơn 5 năm lịch
# dòng của quyền và thẻ; theo câu 242 thêm mọi lần đăng nhập, mọi lần đổi cài đặt; theo câu 255 thêm loại xoa (dòng
# ghi việc xoá chữ, rút gọn sổ vết, và dòng của lần dọn thùng rác vì cùng loại)
LOAI_GIU_LAU = ("the", "doi_quyen", "dung_khan", "cho_muon_goi", "tu_choi_vao", "dang_nhap", "doi_cai_dat", "xoa")
LY_DO_XOA = ("chu_xoa", "khach_xin_xoa")  # lý do của `xoa_chu`, danh sách đóng (câu 243, 245)
KE_MA_TOI_DA = 10  # dòng vết loại xoa kê mã từng dòng bị bỏ chữ khi không quá số này; nhiều hơn thì chỉ ghi số dòng
TRAN_RUT_MOT_LAN = 10_000
MAC_DINH_RUT_MOT_LAN = 1_000
VAN_TAY_TAM = "0" * 64  # chỗ giữ tạm trước khi tính vân tay thật của dòng

_LONG = {"nguoi": Ai, "quyet_dinh": QuyetDinh, "y_dinh": YDinh, "tien": Tien}  # ô lồng, cất dạng JSON
_COT_VET = tuple(f.name for f in dataclasses.fields(Vet))
_COT_TIN = tuple(f.name for f in dataclasses.fields(TinBao))
_DOC_VET = f"SELECT thu_tu, {', '.join(_COT_VET)} FROM vet"
_DOC_TIN = f"SELECT {', '.join(_COT_TIN)} FROM tin_bao"
_DOC_MOC = "SELECT so_dong, thu_tu_cuoi, van_tay_cuoi, chu_ky, so_da_xoa FROM vet_moc WHERE so = 1"
KHUON_CO_MOC_DAU = 3  # số khuôn của kho từ khi bước đổi khuôn 0003 ghi sẵn dòng mốc số 0: từ đó mất mốc là sổ hỏng
MOC_SO_0 = (0, "")  # thứ tự cuối và vân tay cuối của mốc số 0, mốc của sổ chưa có dòng nào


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
    """Dòng giữ 5 năm (câu 242, 255): có tiền, gắn với một thẻ, thuộc loại của quyền, thẻ, đăng nhập, đổi cài đặt,
    xoa, hoặc Cửa quyền không cho làm ngay (ra thẻ, từ chối). Ô quyết định không đọc được thì coi là giữ lâu."""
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
    def __init__(self, kho: Kho, sinh_ma, ky=None, gio=None):
        """`sinh_ma(tên bảng)` trả mã mới. `ky(chữ)` trả chữ ký của mốc cuối, hoặc bỏ trống là mốc không ký.
        `gio()` trả giờ lúc gọi (mili giây) cho dòng vết xem của `vi_sao`, vì hợp đồng `vi_sao` không có giờ và tệp
        này không đọc giờ máy; bỏ trống thì `vi_sao` từ chối."""
        if not la_kho_da_mo(kho) or not callable(sinh_ma) or not (ky is None or callable(ky)) or not (
                gio is None or callable(gio)):
            raise TuChoi("Sổ vết: cần một kho đã mở (đúng đối tượng `mo.py` trả), hàm sinh mã, và hàm ký, hàm giờ "
                         "nếu có")
        self._kho, self._ma, self._ky, self._gio, self._cho_don = kho, sinh_ma, ky, gio, False
        try:
            kho.nd.execute("PRAGMA secure_delete=ON")  # chữ đã bỏ thì ghi đè bằng số không, không nằm lại trong tệp
            self._khuon = kho.nd.execute("PRAGMA user_version").fetchone()[0]
            for cau in (_DOC_VET, _DOC_TIN):
                kho.nd.execute(cau + " LIMIT 0").fetchall()
            moc = kho.nd.execute(_DOC_MOC).fetchone()
        except sqlite3.Error as e:
            raise LoiVet(f"Sổ vết: kho này thiếu bảng của Sổ vết; bảng do bước đổi khuôn của kho tạo ({e})") from e
        if ky is None and moc is not None and moc[3] is not None:
            raise TuChoi("Sổ vết: sổ này đã mang chữ ký ở mốc cuối, không mở khi không đưa hàm ký")

    # ---------- đồ dùng bên trong ----------

    @contextmanager
    def _giao_dich(self, kieu: str = "IMMEDIATE"):
        nd = self._kho.nd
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

    def _chu_ky(self, so_dong: int, thu_tu: int, van_tay: str, so_da_xoa: int) -> str | None:
        return None if self._ky is None else str(self._ky(f"vet_moc:{so_dong}:{thu_tu}:{van_tay}:{so_da_xoa}"))

    def _moc_khop(self, moc, so_dong, thu_tu, van_tay, so_da_xoa=None) -> str:
        """Lời nói rõ mốc cuối lệch ở đâu; rỗng là khớp. `moc` là một hàng của `_DOC_MOC`; `thu_tu`, `van_tay` là
        của dòng cuối đang có trong sổ (trống khi sổ không có dòng nào). `so_dong`, `so_da_xoa` trống thì không so
        số dòng, số dòng đã bỏ chữ (lúc ghi không đếm lại cả sổ; `kiem_so` thì đếm)."""
        if moc is None:
            if thu_tu is None and self._khuon < KHUON_CO_MOC_DAU:
                return ""  # kho chưa qua bước đổi khuôn ghi mốc số 0: sổ rỗng chưa có mốc là sổ mới
            return "mất mốc cuối: dòng mốc có từ lúc tạo kho, không còn là sổ đã bị can thiệp"
        so_m, thu_tu_m, van_tay_m, chu_ky_m, da_xoa_m = moc
        if self._ky is None:
            if chu_ky_m is not None:
                return "mốc cuối đã mang chữ ký mà sổ này mở không có hàm ký"
        elif chu_ky_m is None:
            if so_m != 0:  # chỉ mốc số 0 của bước đổi khuôn mới được không ký
                return "mốc cuối: chữ ký không khớp (mốc đã có dòng mà không ký)"
        elif not hmac.compare_digest(str(chu_ky_m), self._chu_ky(so_m, thu_tu_m, van_tay_m, da_xoa_m)):
            return "mốc cuối: chữ ký không khớp"
        can = MOC_SO_0 if thu_tu is None else (thu_tu, van_tay)
        if (thu_tu_m, van_tay_m) != can or (so_m == 0) != (thu_tu is None) or (
                so_dong is not None and so_m != so_dong):
            return "mốc cuối không khớp dòng cuối của sổ: sổ bị cắt đuôi, bị thay, hay có dòng thêm tay"
        if type(da_xoa_m) is not int or not 0 <= da_xoa_m <= so_m or (
                so_da_xoa is not None and da_xoa_m != so_da_xoa):
            return "mốc cuối: số dòng đã bỏ chữ không khớp số dòng đang mang dấu đã xoá, có dòng bị bỏ chữ lén"
        return ""

    def _dat_moc(self, nd, so_dong: int, thu_tu: int, van_tay: str, so_da_xoa: int) -> None:
        """Dời mốc cuối trong giao dịch đang mở; có hàm ký thì mốc luôn ký, chữ ký phủ cả bốn số."""
        nd.execute("INSERT INTO vet_moc (so, so_dong, thu_tu_cuoi, van_tay_cuoi, so_da_xoa, chu_ky) "
                   "VALUES (1, ?, ?, ?, ?, ?) ON CONFLICT (so) DO UPDATE SET so_dong = excluded.so_dong, "
                   "thu_tu_cuoi = excluded.thu_tu_cuoi, van_tay_cuoi = excluded.van_tay_cuoi, "
                   "so_da_xoa = excluded.so_da_xoa, chu_ky = excluded.chu_ky",
                   (so_dong, thu_tu, van_tay, so_da_xoa, self._chu_ky(so_dong, thu_tu, van_tay, so_da_xoa)))

    def _them_da_xoa(self, nd, them: int) -> None:
        """Sau khi bỏ chữ của `them` dòng trong giao dịch đang mở: tăng số dòng đã bỏ chữ của mốc, ký lại."""
        if them:
            so_dong, thu_tu, van_tay, _, da_xoa = nd.execute(_DOC_MOC).fetchone()
            self._dat_moc(nd, so_dong, thu_tu, van_tay, da_xoa + them)

    def _ghi_trong(self, nd, dong: DongVetMoi, luc: int) -> Vet:
        """Ghi một dòng trong giao dịch đang mở: nối vào dòng cuối, rồi dời mốc cuối."""
        cuoi = nd.execute("SELECT thu_tu, van_tay FROM vet ORDER BY thu_tu DESC LIMIT 1").fetchone() or (None, None)
        moc = nd.execute(_DOC_MOC).fetchone()
        lech = self._moc_khop(moc, None, *cuoi)
        if lech:
            raise SoVetHong(f"sổ vết không còn lành, không ghi tiếp: {lech}")
        chu = che(dong.noi_dung_da_che)
        truong = {f.name: getattr(dong, f.name) for f in dataclasses.fields(dong)}
        if dong.ban_model is not None:  # ô chữ tự do duy nhất ngoài `noi_dung_da_che`: cũng che trước khi ghi
            truong["ban_model"] = che(dong.ban_model)
        vet = Vet(**{**truong, "noi_dung_da_che": chu}, ma=self._ma("vet"), luc_tao=luc, ban=Vet.BAN, da_xoa=False,
                  van_tay_noi_dung=van_tay_cua(chu), van_tay_truoc=cuoi[1], van_tay=VAN_TAY_TAM)
        vet = kiem(dataclasses.replace(vet, van_tay=van_tay_vet(vet)))
        gia_tri = [_json(getattr(vet, c)) if c in _LONG else getattr(vet, c) for c in _COT_VET]
        thu_tu = nd.execute(f"INSERT INTO vet ({', '.join(_COT_VET)}) VALUES ({', '.join('?' * len(_COT_VET))})",
                            gia_tri).lastrowid
        self._dat_moc(nd, (moc[0] if moc else 0) + 1, thu_tu, vet.van_tay, moc[4] if moc else 0)
        return vet

    def _chu(self, nguoi, lam_gi: str) -> NguCanhNguoi:
        """Đọc vết, xoá chữ, rút gọn: chỉ ngữ cảnh cấp chu (câu 239, 243), ở sổ bộ não lẫn kho hệ thống. Quản lý,
        Thành viên, Chỉ hỏi, khách, người bộ não khác đều bị từ chối."""
        if type(nguoi) is not NguCanhNguoi:
            raise TuChoi(f"{lam_gi}: phải đưa ra NguCanhNguoi của người đang dùng")
        nguoi = kiem(kiem_dau(nguoi, self._kho.goc))  # dấu niêm, của đúng gốc chứa sổ này, trước khi tin ô cap
        if nguoi.cap != "chu":
            raise TuChoi(f"{lam_gi}: chỉ người có cấp chu làm được")
        return nguoi

    def _dong_cua(self, nguoi: NguCanhNguoi, loai: str, chu: str, viec=None) -> DongVetMoi:
        """Dòng vết Sổ vết tự dựng cho chính việc nó sắp làm (xem, xoá chữ, rút gọn), mang đúng người đang gọi; bên
        gọi không đưa được dòng này. Sổ vết không biết số bản hiến chương, số bản công cụ của lượt: ghi 0."""
        return kiem(DongVetMoi(viec=viec, nguoi=Ai(loai="nguoi", ma=nguoi.nguoi), cua=nguoi.cua, loai=loai,
                               ban_hien_chuong=0, ban_cong_cu=0, noi_dung_da_che=chu))

    def _tra_ra(self, vet: Vet) -> Vet:
        """Che trước khi trả ra. Chữ trong sổ mà bộ che hôm nay còn bắt được gì thì dòng trả ra không mang chữ,
        đúng khuôn của một dòng đã bỏ chữ (sổ không đổi, vân tay giữ nguyên)."""
        if vet.da_xoa or che(vet.noi_dung_da_che) == vet.noi_dung_da_che:
            return vet
        return dataclasses.replace(vet, noi_dung_da_che="", da_xoa=True)

    def _don_byte(self) -> None:
        """Sau khi bỏ chữ: gọi hàm dồn tệp WAL của kho, tệp WAL về rỗng nên chữ cũ không nằm lại ở đó. Chưa dồn được
        (còn kết nối khác đang đọc hay ghi dở) thì nhớ là còn nợ: `cho_don_wal` là đúng, lần ghi hay lần bỏ chữ
        sau dồn lại."""
        try:
            don_wal(self._kho)
            self._cho_don = False
        except ChuaDonDuoc:
            self._cho_don = True

    @property
    def cho_don_wal(self) -> bool:
        """Đúng khi lần bỏ chữ gần nhất chưa dồn được tệp WAL: chữ vừa bỏ có thể còn nằm trong tệp WAL."""
        return self._cho_don

    # ---------- giao diện `SoVet` ----------

    def ve_kho(self) -> tuple | None:
        """(loại, của ai, gốc, đường) của kho chứa sổ này: chữ và đường, KHÔNG phải đối tượng `Kho`. Sổ vết không phát
        `Kho` của nó qua ô công khai nào (điểm V3 của lượt kiểm an toàn thứ ba). Sổ không dựng trên đúng một `Kho` do
        `mo.py` trả thì trả trống."""
        kho = getattr(self, "_kho", None)
        return (kho.loai, kho.cua, kho.goc, kho.duong) if la_kho_da_mo(kho) else None

    def ghi(self, dong, luc):
        if type(dong) is not DongVetMoi:
            raise TuChoi("ghi: cần DongVetMoi")
        if type(luc) is not int or luc < 0:
            raise TuChoi("ghi: thiếu giờ; giờ phải là số mili giây do bên gọi đưa")
        dong = kiem(dong)
        try:
            with self._giao_dich() as nd:
                vet = self._ghi_trong(nd, dong, luc)
        except sqlite3.Error as e:
            raise KhongGhiDuocVet(f"không ghi được dòng vết ({e})") from e
        if self._cho_don:
            self._don_byte()
        return vet

    def vi_sao(self, nguoi: NguCanhNguoi, viec):
        nguoi = self._chu(nguoi, "vi_sao")
        if not ma_dung(viec, "viec"):
            raise TuChoi("vi_sao: phải gọi bằng mã việc")
        if self._gio is None:
            raise TuChoi("vi_sao: Sổ vết này không có hàm giờ nên không ghi được dòng vết xem, không trả vết")
        luc = self._gio()
        if type(luc) is not int or luc < 0:
            raise TuChoi("vi_sao: hàm giờ của Sổ vết phải trả số mili giây")
        xem = self._dong_cua(nguoi, "xem", f"Xem vì sao của việc {viec}")  # ô `viec` trống: không tự trả lại mình
        ra = []
        try:
            with self._giao_dich() as nd:
                self._ghi_trong(nd, xem, luc)  # ghi dòng xem trước; đọc hỏng thì cả giao dịch lùi lại, không trả gì
                for hang in nd.execute(_DOC_VET + " WHERE viec = ? ORDER BY thu_tu", (viec,)).fetchall():
                    vet, loi = _dung(hang[1:])
                    if loi:
                        raise SoVetHong(f"dòng vết {vet.ma} không còn đúng như lúc ghi: {loi[0]}")
                    ra.append(self._tra_ra(vet))
        except sqlite3.Error as e:
            raise KhongGhiDuocVet(f"vi_sao: không ghi được dòng vết xem nên không trả vết ({e})") from e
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
                truoc, dem, thu_tu, da_xoa = None, 0, None, 0
                for hang in nd.execute(_DOC_VET + " ORDER BY thu_tu"):
                    dem += 1
                    da_xoa += hang[1 + _COT_VET.index("da_xoa")] == 1
                    vet, loi = _dung(hang[1:])
                    if not loi and vet.van_tay_truoc != truoc:
                        loi = ["van_tay_truoc: không khớp dòng đứng trước, có dòng bị rút, bị chèn hay bị đổi chỗ"]
                    if loi:
                        return KetQuaKiem(lanh=False, so_dong=dem, dong=vet, thu_tu=dem, ly_do=loi[0])
                    truoc, thu_tu = vet.van_tay, hang[0]
                lech = self._moc_khop(nd.execute(_DOC_MOC).fetchone(), dem, thu_tu, truoc, da_xoa)
                return KetQuaKiem(lanh=not lech, so_dong=dem, ly_do=lech)
        except sqlite3.Error as e:
            return KetQuaKiem(lanh=False, so_dong=0, ly_do=f"không đọc được sổ hay mốc cuối ({e})")

    def xoa_chu(self, nguoi: NguCanhNguoi, ma_vet, luc, ly_do, *, khach=None):
        """Xoá chữ của một dòng (`ma_vet` là một mã, trả dòng đó) hay nhiều dòng (một bộ mã, trả một bộ dòng) theo
        yêu cầu. Chỉ ngữ cảnh cấp chu gọi được. Sổ vết tự dựng dòng vết loại xoa của lần này, mang đúng người đang
        gọi, lý do và số dòng bị bỏ chữ; ghi nó trước rồi mới làm trống chữ, trong cùng một giao dịch.

        `ly_do` là một giá trị của `LY_DO_XOA`. `chu_xoa`: dòng giữ 5 năm chưa hết hạn thì từ chối (câu 243), kể cả
        dòng vết loại xoa của các lần xoá chữ, rút gọn trước (câu 255).
        `khach_xin_xoa` (câu 245, việc hệ thống của lát 12.18 gọi sau khi khách gõ đúng mã): bỏ chữ ngay cả ở dòng
        giữ 5 năm, nhưng phải đưa mã `khach`, và chỉ nhận dòng mà ô `nguoi` là đúng khách đó. Một dòng không được
        nhận là cả lời gọi bị từ chối, không dòng nào đổi. Sổ vết không biết việc nào là của khách nào, nên không có
        lối theo mã việc (điểm M5 của lượt kiểm an toàn thứ hai): lối đó để lát 12.18 đề nghị khi có hồ sơ khách.
        Gọi lại với dòng đã xoá thì không làm gì thêm ngoài dòng vết mới."""
        nguoi = self._chu(nguoi, "xoa_chu")
        cac_ma = ma_vet if type(ma_vet) is tuple else (ma_vet,)
        if not 1 <= len(cac_ma) <= TRAN_RUT_MOT_LAN or not all(type(m) is str and ma_dung(m, "vet") for m in cac_ma):
            raise TuChoi(f"xoa_chu: phải gọi bằng mã dòng vết, hay một bộ từ 1 tới {TRAN_RUT_MOT_LAN} mã")
        if len(set(cac_ma)) != len(cac_ma):
            raise TuChoi("xoa_chu: một mã dòng vết không đưa hai lần")
        if type(luc) is not int or luc < 0:
            raise TuChoi("xoa_chu: thiếu giờ; dòng vết của lần xoá do Sổ vết tự dựng, bên gọi không đưa")
        if type(ly_do) is not str or ly_do not in LY_DO_XOA:
            raise TuChoi(f"xoa_chu: lý do phải là một trong {', '.join(LY_DO_XOA)}")
        if ly_do == "khach_xin_xoa":
            if not (type(khach) is str and ma_dung(khach, "khach")):
                raise TuChoi("xoa_chu: lý do khach_xin_xoa phải mang mã của khách xin xoá")
            cua_khach = Ai(loai="khach", ma=khach)
        elif khach is not None:
            raise TuChoi("xoa_chu: mã khách chỉ đi với lý do khach_xin_xoa")
        try:
            with self._giao_dich() as nd:
                cu = []
                for m in cac_ma:
                    hang = nd.execute(_DOC_VET + " WHERE ma = ?", (m,)).fetchone()
                    if hang is None:
                        raise TuChoi(f"xoa_chu: không có dòng vết {m}")
                    vet, loi = _dung(hang[1:])
                    if loi:
                        raise SoVetHong(f"dòng vết {vet.ma} không còn đúng như lúc ghi: {loi[0]}")
                    if ly_do == "khach_xin_xoa":
                        if vet.nguoi != cua_khach:
                            raise TuChoi(f"xoa_chu: dòng {m} không phải của khách {khach}; lối khách xin xoá chỉ bỏ "
                                         "chữ ở dòng của đúng khách đó")
                    elif not vet.da_xoa and _giu_lau(_tho(hang[1:])) and vet.luc_tao > luc - HAN_GIU_LAU:
                        raise TuChoi(f"xoa_chu: dòng {m} là dòng giữ 5 năm, chưa hết hạn thì không xoá chữ")
                    cu.append(vet)
                bo = sum(1 for v in cu if not v.da_xoa)
                cac_viec = {v.viec for v in cu}
                chu = f"Xoá chữ trong vết, lý do {ly_do}" + (f", khách {khach}" if ly_do == "khach_xin_xoa" else "")
                chu += f": {bo} dòng" + (f" ({', '.join(cac_ma)})" if len(cac_ma) <= KE_MA_TOI_DA else "")
                self._ghi_trong(nd, self._dong_cua(nguoi, "xoa", chu, cac_viec.pop() if len(cac_viec) == 1 else None),
                                luc)
                nd.executemany("UPDATE vet SET noi_dung_da_che = '', da_xoa = 1 WHERE ma = ? AND da_xoa = 0",
                               [(m,) for m in cac_ma])
                self._them_da_xoa(nd, bo)
                sau = [nd.execute(_DOC_VET + " WHERE ma = ?", (m,)).fetchone() for m in cac_ma]
        except sqlite3.Error as e:
            raise KhongGhiDuocVet(f"không xoá được chữ của dòng vết ({e})") from e
        self._don_byte()
        ra = tuple(_dung(h[1:])[0] for h in sau)
        return ra if type(ma_vet) is tuple else ra[0]

    def rut_gon(self, nguoi: NguCanhNguoi, luc=None, *, han_thuong: int = HAN_THUONG,
                han_giu_lau: int = HAN_GIU_LAU, toi_da: int = MAC_DINH_RUT_MOT_LAN,
                chay_thu: bool = False) -> KetQuaRutGon:
        """Bỏ chữ của dòng đã quá hạn giữ, cũ trước: dòng thường sau `han_thuong`, dòng giữ 5 năm sau `han_giu_lau`.
        Dòng còn lại ai, làm gì, lúc nào, các ô máy đọc và các vân tay (câu 241), nên chuỗi vẫn kiểm được. Chỉ ngữ
        cảnh cấp chu gọi được (việc hệ thống mang ngữ cảnh của người có la_chu). Hai hạn là số anh đổi được ở Cài
        đặt, bên gọi đưa vào, nhưng không thấp hơn 366 ngày và 1.827 ngày (câu 243). Rút được ít nhất một dòng thì
        ghi một dòng vết loại xoa mang đúng người gọi, trong cùng giao dịch; dòng đó cũng giữ 5 năm (câu 255), lần
        rút kế không rút nó. Gọi lại không làm gì thêm; `chay_thu` chỉ đếm, không ghi gì."""
        nguoi = self._chu(nguoi, "rut_gon")
        so = (luc, han_thuong, han_giu_lau, toi_da)
        if any(type(x) is not int for x in so) or luc < 0 or han_giu_lau < han_thuong:
            raise TuChoi("rut_gon: giờ và hai hạn phải là số mili giây, hạn giữ lâu không ngắn hơn hạn thường")
        if han_thuong < HAN_THUONG or han_giu_lau < HAN_GIU_LAU:
            raise TuChoi(f"rut_gon: hai hạn không đặt thấp hơn {HAN_THUONG // NGAY} ngày và {HAN_GIU_LAU // NGAY} ngày")
        if not 1 <= toi_da <= TRAN_RUT_MOT_LAN or type(chay_thu) is not bool:
            raise TuChoi(f"rut_gon: mỗi lần từ 1 tới {TRAN_RUT_MOT_LAN} dòng, chay_thu là đúng hoặc sai")
        try:
            with self._giao_dich("DEFERRED" if chay_thu else "IMMEDIATE") as nd:
                cu = nd.execute(_DOC_VET + " WHERE da_xoa = 0 AND luc_tao <= ? ORDER BY thu_tu",
                                (luc - han_thuong,)).fetchall()
                toi_han = [h[0] for h in cu
                           if not _giu_lau(_tho(h[1:])) or h[1 + _COT_VET.index("luc_tao")] <= luc - han_giu_lau]
                lam = toi_han[:toi_da]
                if lam and not chay_thu:
                    self._ghi_trong(nd, self._dong_cua(nguoi, "xoa", (
                        f"Rút gọn sổ vết: bỏ chữ của {len(lam)} dòng quá hạn giữ (hạn thường "
                        f"{han_thuong // NGAY} ngày, hạn giữ lâu {han_giu_lau // NGAY} ngày)")), luc)
                    nd.executemany("UPDATE vet SET noi_dung_da_che = '', da_xoa = 1, luc_rut_gon = ? "
                                   "WHERE thu_tu = ? AND da_xoa = 0", [(luc, t) for t in lam])
                    self._them_da_xoa(nd, len(lam))
        except sqlite3.Error as e:
            raise LoiVet(f"không rút gọn được sổ vết ({e})") from e
        if lam and not chay_thu:
            self._don_byte()
        return KetQuaRutGon(da_rut=len(lam), con_lai=len(toi_han) - len(lam), chay_thu=chay_thu)
