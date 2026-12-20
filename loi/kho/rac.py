"""Thùng rác lõi (lát 1.7, câu 72 và 85): chỗ duy nhất được bỏ dữ liệu của người.

Bốn hàm: `bo_vao_rac`, `lay_lai`, `liet_ke_rac`, `don_rac`, cho bốn loại món: hoi_thoai, tep, ghi_chu, bo_nao.
Mỗi món là một dòng bảng `rac`, giữ: loại, chỗ cũ, người tạo, người xoá, giờ xoá, hạn (giờ xoá cộng 30 ngày).

- tep, ghi_chu: `cho_cu` là đường dẫn tương đối dưới `bo_nao\\<mã>\\tep\\`, viết bằng gạch chéo xuôi. Tệp hay thư
  mục được chuyển sang `thung_rac\\<bo_nao>\\<mã món>\\`, đo số tệp và dung lượng trước và sau.
- hoi_thoai: `cho_cu` là mã hội thoại. Bản ghi trong sổ không bị xoá, chỉ có dòng `rac` đánh dấu; cơ chế đọc hội
  thoại lọc theo dòng đó. Tới hạn, `don_rac` mới xoá bản ghi.
- bo_nao: `cho_cu` là mã bộ não. Cả thư mục bộ não được chuyển đi; dòng `rac` nằm ở kho hệ thống (`so="he_thong"`).

Ai được xoá là việc của Cửa quyền (Phần 2), không quyết ở đây. Nhưng ranh giới bộ não kín (câu 11) giữ ngay ở
đây, không chờ Cửa quyền (bản sửa 5, điểm L5 của báo cáo kiểm an toàn). Sàn của `bo_vao_rac`: chỉ bỏ được món của
đúng bộ não mình đang ở, trừ người có cấp chu; món loại bo_nao chỉ ngữ cảnh cấp chu bỏ được; cấp khach không bỏ
được món nào.

Ai lấy lại (câu 234, 244): trong hạn, người đã xoá và người tạo ra món lấy lại được món đó; Quản lý của bộ não và
anh lấy lại được mọi chat, tệp, ghi chú của bộ não; cả một bộ não đã bỏ thì chỉ ngữ cảnh cấp chu thấy và lấy lại.
Ai lấy lại được món nào thì thấy món đó trong thùng rác; khách không lấy lại được gì.

Dòng `rac` đọc lại từ sổ không được tin (`_mon_tin_duoc`): mã món, loại, `bo_nao` phải đúng khuôn, `bo_nao` phải
bằng bộ não của sổ đang mở (ở sổ hệ thống thì bằng `cho_cu`), và mọi đường dẫn tính từ gốc dữ liệu cộng mã đã kiểm.
Thư mục `tep\\` hay `thung_rac\\<bo_nao>\\` của một bộ não là lối nối, lối tắt thì mọi hàm từ chối, không gỡ lối nối.

Giờ (`luc`, mili giây) và mã món (`rac_` kèm 26 chữ ULID) do bên gọi đưa: tệp này không đọc giờ máy, không sinh mã.
Bảng `rac` do bước đổi khuôn 0002 của kho tạo lúc mở sổ; tệp này không tạo bảng nào.
"""

import errno
import os
import shutil
import stat
import time
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

from loi.hop_dong.chung import NGAY, Ai, TuChoi, ma_dung
from loi.hop_dong.m8_vet import DongVetMoi
from loi.kho import mo
from loi.kho.loi import LoiKho
from loi.kho.noi import NoiDuLieu

LOAI = ("hoi_thoai", "tep", "ghi_chu", "bo_nao")
LOAI_TEP = ("tep", "ghi_chu")
BANG_CUA_LOAI = {"hoi_thoai": "hoi_thoai"}  # loại là bản ghi trong sổ: tên bảng, cột khoá là `ma`
SO = ("bo_nao", "he_thong")
HAN = 30 * NGAY
SO_LAN_THU = 5  # số lần thử khi tệp bị khoá thoáng qua (Windows)
CHO_GIUA_LAN = 0.2  # giây, nhân với số lần đã thử
MAC_DINH_MOT_LAN = 100
TRAN_MOT_LAN = 500  # `don_rac` không xoá quá số món này một lần gọi
_ngu = time.sleep

_COT = ("ma", "loai", "bo_nao", "cho_cu", "nguoi_tao", "nguoi_xoa", "luc_xoa", "han", "trang_thai", "so_tep",
        "dung_luong", "luc_xong", "vet")


class LoiRac(LoiKho):
    """Lỗi của thùng rác."""


class KhongCoMon(LoiRac):
    """Không có món đó: chỗ cũ không có gì để bỏ, mã món lạ, hay món đã bị dọn hẳn."""


class HetHan(LoiRac):
    """Món đã quá 30 ngày: không lấy lại được nữa."""


class ChoCuDaCo(LoiRac):
    """Chỗ cũ đang có thứ khác: không ghi đè, món vẫn ở thùng rác."""


class ChuyenHong(LoiRac):
    """Không chuyển được tệp (bị khoá quá số lần thử, hay bản sau khi chuyển không đủ)."""


@dataclass(frozen=True)
class MonRac:
    ma: str
    loai: str
    bo_nao: str
    cho_cu: str
    nguoi_tao: str
    nguoi_xoa: str
    luc_xoa: int
    han: int
    trang_thai: str  # trong_rac, da_lay_lai, da_don
    so_tep: int
    dung_luong: int
    luc_xong: int | None = None  # giờ lấy lại hay giờ dọn
    vet: str | None = None  # mã dòng vết của lần dọn


@dataclass(frozen=True)
class KetQuaDon:
    da_don: tuple  # MonRac đã xoá hẳn; ở chế độ chạy thử là các món sẽ bị xoá
    hong: tuple  # (mã món, lời): món chưa xoá được, lần sau dọn tiếp
    con_lai: int  # số món quá hạn còn trong thùng rác sau lần gọi này
    chay_thu: bool


# ---------- kiểm đầu vào, đường dẫn ----------


def _gio(luc) -> int:
    if type(luc) is not int or luc < 0:
        raise TuChoi("thùng rác: giờ phải là số mili giây do bên gọi đưa")
    return luc


def _goc_rac(noi: NoiDuLieu, bo_nao: str) -> Path:
    return noi.thung_rac / bo_nao


def _can_khong_loi_noi(noi: NoiDuLieu, bo_nao: str | None) -> None:
    """Thư mục thùng rác của gốc, và `thung_rac\\<bo_nao>\\`, `tep\\` của một bộ não, không được là lối nối, lối tắt,
    cũng không được nằm sau một lối nối. Gặp thì từ chối, không gỡ lối nối rồi làm tiếp."""
    xet = [noi.thung_rac]
    if bo_nao is not None:
        xet += [_goc_rac(noi, bo_nao), noi.goc / "bo_nao" / bo_nao / "tep"]
    for p in xet:
        if _la_loi_tat(p) or not noi.la_duong_that(p):
            raise TuChoi(f"thùng rác: thư mục {p.name} là lối nối hay lối tắt, hoặc nằm sau một lối nối: không làm gì")


def _mon_tin_duoc(kho, mon) -> str:
    """Một dòng `rac` đọc lại từ sổ không được tin. Trả mã bộ não đã kiểm của món, để mọi đường dẫn tính từ gốc dữ liệu
    cộng mã này chứ không lấy chữ của dòng; dòng không đúng khuôn hay không phải của sổ đang mở thì từ chối."""
    if not ma_dung(mon.ma, "rac") or mon.loai not in LOAI or not ma_dung(mon.bo_nao, "bo_nao"):
        raise TuChoi("dòng rac trong sổ không đúng khuôn (mã món, loại, bộ não): không làm gì với nó")
    if kho.loai == "he_thong":
        dung, bo_nao = mon.loai == "bo_nao" and mon.cho_cu == mon.bo_nao, mon.bo_nao
    else:
        dung, bo_nao = mon.loai != "bo_nao" and mon.bo_nao == kho.cua, kho.cua
    bang = BANG_CUA_LOAI.get(mon.loai)
    if not dung or (bang is not None and not ma_dung(mon.cho_cu, bang)):
        raise TuChoi("dòng rac trong sổ không phải món của sổ đang mở: không làm gì với nó")
    return bo_nao


def _duong_tep(noi: NoiDuLieu, bo_nao: str, cho_cu) -> Path:
    """Đường dẫn thật của một `cho_cu` loại tệp. Chỉ nhận đường tương đối nằm hẳn dưới `tep\\` của bộ não."""
    loi = "chỗ cũ của tệp: phải là đường dẫn tương đối dưới thư mục tệp của bộ não, viết bằng gạch chéo xuôi"
    if type(cho_cu) is not str or not cho_cu or "\\" in cho_cu or ":" in cho_cu or "\x00" in cho_cu:
        raise TuChoi(loi)
    phan = PurePosixPath(cho_cu).parts
    if not phan or "/".join(phan) != cho_cu or any(p in ("", ".", "..", "/") for p in phan):
        raise TuChoi(loi)
    goc_tep = noi.goc / "bo_nao" / bo_nao / "tep"
    duong = goc_tep.joinpath(*phan)
    try:
        cha, nen = duong.parent.resolve(), goc_tep.resolve()
    except OSError as e:
        raise TuChoi(loi) from e
    if cha != nen and nen not in cha.parents:  # một thư mục trên đường là lối tắt trỏ ra ngoài
        raise TuChoi(loi)
    return duong


def _la_loi_tat(p: Path) -> bool:
    return p.is_symlink() or p.is_junction()


def _co(p: Path) -> bool:
    return p.exists() or _la_loi_tat(p)


def _nguon(noi: NoiDuLieu, nd, loai: str, bo_nao: str, cho_cu) -> Path | None:
    """Thứ sắp bỏ: đường dẫn (tệp, thư mục, bộ não) hoặc trống khi là bản ghi trong sổ. Không có thì từ chối."""
    if loai in LOAI_TEP:
        duong = _duong_tep(noi, bo_nao, cho_cu)
        if _la_loi_tat(duong):
            raise TuChoi("chỗ cũ là lối tắt: không bỏ vào thùng rác")
        if not duong.exists():
            raise KhongCoMon(f"không có tệp {cho_cu} trong bộ não")
        return duong
    if loai == "bo_nao":
        duong = noi.goc / "bo_nao" / cho_cu
        if not duong.is_dir() or _la_loi_tat(duong):
            raise KhongCoMon(f"không có bộ não {cho_cu}")
        return duong
    bang = BANG_CUA_LOAI[loai]
    if not ma_dung(cho_cu, bang):
        raise TuChoi(f"chỗ cũ của {loai}: phải là mã {bang}_ và 26 chữ ULID")
    if not _co_bang(nd, bang) or not nd.execute(f"SELECT 1 FROM {bang} WHERE ma=?", (cho_cu,)).fetchone():
        raise KhongCoMon(f"sổ không có {loai} {cho_cu}")
    if nd.execute("SELECT 1 FROM rac WHERE loai=? AND cho_cu=? AND trang_thai='trong_rac'",
                  (loai, cho_cu)).fetchone():
        raise TuChoi(f"{loai} {cho_cu} đã ở trong thùng rác")
    return None


# ---------- sổ ----------


def _co_bang(nd, bang: str) -> bool:
    return bool(nd.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (bang,)).fetchone())


def _goc(noi) -> str | None:
    """Đường thật của gốc dữ liệu sắp thao tác, để phép kiểm dấu niêm so gốc ngay ở hàm của thùng rác (điểm M2 của
    lượt kiểm an toàn thứ hai): ngữ cảnh do Sổ người của gốc khác đóng dấu bị từ chối trước khi mở sổ nào. Thứ đưa
    vào không phải nơi dữ liệu thì trả trống; lối mở sổ ngay sau đó từ chối nó."""
    return noi.goc_that() if type(noi) is NoiDuLieu else None


def _so_vet_that(so_vet, kho=None):
    """`don_rac` chỉ nhận Sổ vết THẬT: đúng kiểu `SoVetThat` (lớp con, vật có hàm `ghi` đều không), dựng trên một
    `Kho` do `mo.py` trả; và khi đã mở sổ đang dọn thì kho của Sổ vết phải là kho của đúng sổ đó, ở đúng gốc đó. Vật
    giả thì không có dòng vết thật nào, nên không xoá (điểm NÊN SỬA 4 của lượt kiểm an toàn thứ hai)."""
    from loi.vet.so import SoVetThat  # nhập trong hàm: `loi.vet` nhập `loi.kho`

    kho_vet = getattr(so_vet, "kho", None)
    if type(so_vet) is not SoVetThat or not mo.la_kho_da_mo(kho_vet):
        raise TuChoi("dọn thùng rác: phải đưa Sổ vết thật, dựng trên một kho do `mo.py` mở; không có vết thật thì "
                     "không xoá")
    if kho is not None and (kho_vet.loai, kho_vet.cua, kho_vet.goc, kho_vet.duong) != (kho.loai, kho.cua, kho.goc,
                                                                                    kho.duong):
        raise TuChoi("dọn thùng rác: Sổ vết thật phải là của đúng sổ đang dọn, ở đúng gốc dữ liệu này")
    return SoVetThat


def _mo_so(noi, nguoi, so, bo_nao):
    if so not in SO:
        raise TuChoi("thùng rác: sổ phải là bo_nao hoặc he_thong")
    if so == "he_thong":
        if nguoi.cap != "chu":  # câu 244; kho hệ thống cũng chỉ cấp chu mở
            raise TuChoi("thùng rác của cả hệ thống (món loại bo_nao): chỉ ngữ cảnh cấp chu thấy, lấy lại, dọn")
        kho = mo.mo_he_thong(noi, nguoi)
    else:
        kho = mo.mo_so_bo_nao(noi, nguoi, bo_nao or nguoi.bo_nao)
    try:
        _can_khong_loi_noi(noi, kho.cua if so == "bo_nao" else None)
    except BaseException:
        kho.dong()
        raise
    return kho


@contextmanager
def _giao_dich(nd):
    nd.execute("BEGIN IMMEDIATE")
    try:
        yield
    except BaseException:
        nd.execute("ROLLBACK")
        raise
    nd.execute("COMMIT")


def _doc(nd, ma: str) -> MonRac | None:
    dong = nd.execute(f"SELECT {', '.join(_COT)} FROM rac WHERE ma=?", (ma,)).fetchone()
    return MonRac(*dong) if dong else None


# ---------- chuyển, đo, xoá ----------


def _thu_lai(ham):
    """Gọi `ham`; bị khoá thoáng qua (`PermissionError`) thì thử lại, nhiều nhất `SO_LAN_THU` lần."""
    for lan in range(1, SO_LAN_THU + 1):
        try:
            return ham()
        except PermissionError:
            if lan == SO_LAN_THU:
                raise
            _ngu(CHO_GIUA_LAN * lan)


def _do(p: Path) -> tuple[int, int]:
    """(số tệp, dung lượng) của một tệp hay một cây thư mục, không đi theo lối tắt."""
    if _la_loi_tat(p) or not p.is_dir():
        return 1, p.lstat().st_size
    so_tep = dung_luong = 0
    for goc, _, cac_tep in os.walk(p, followlinks=False):
        for ten in cac_tep:
            so_tep += 1
            dung_luong += (Path(goc) / ten).lstat().st_size
    return so_tep, dung_luong


def _tao_thu_muc(goc: Path, dich: Path) -> None:
    for p in reversed([dich, *dich.parents]):
        if p != goc and goc in p.parents:
            p.mkdir(mode=0o700, exist_ok=True)


def _bo(p: Path) -> None:
    if p.is_dir() and not _la_loi_tat(p):
        shutil.rmtree(p)
    else:
        p.unlink()


def _go_chi_doc(ham, duong, loi) -> None:
    """Tệp thường mang cờ chỉ đọc (Windows không cho xoá): gỡ cờ của đúng tệp đó rồi xoá lại. Mọi ca khác (bị khoá
    thoáng qua, lối tắt, thư mục) ném nguyên lỗi. Chỉ `_bo_han` gọi, trên đường nằm trong thư mục của một món."""
    p = Path(duong)
    if not isinstance(loi, PermissionError) or _la_loi_tat(p) or not p.is_file() or p.lstat().st_mode & stat.S_IWRITE:
        raise loi
    os.chmod(p, stat.S_IWRITE | stat.S_IREAD)
    ham(duong)


def _bo_han(p: Path) -> None:
    """Xoá hẳn một thứ đã nằm trong thùng rác, kể cả tệp mang cờ chỉ đọc."""
    if p.is_dir() and not _la_loi_tat(p):
        shutil.rmtree(p, onexc=_go_chi_doc)
        return
    try:
        p.unlink()
    except PermissionError as e:
        _go_chi_doc(os.unlink, p, e)


def _xoa_han(dich: Path, nen: Path) -> None:
    """Chốt cuối trước mọi lần xoá hẳn: đích phải nằm hẳn trong `nen`, không phải chính `nen`, không là lối tắt."""
    try:
        that, goc = dich.resolve(), nen.resolve()
    except OSError as e:
        raise TuChoi(f"xoá hẳn: không đọc được đường dẫn {dich.name}") from e
    if _la_loi_tat(dich) or that == goc or goc not in that.parents or that.parent != dich.parent.resolve():
        raise TuChoi(f"xoá hẳn: {dich.name} không nằm hẳn trong thùng rác, không xoá")
    _bo_han(dich)


def _chep_roi_bo(nguon: Path, dich: Path, truoc: tuple[int, int]) -> None:
    """Khác ổ nên không đổi tên được: chép, đo đủ số tệp và dung lượng, rồi mới bỏ bản cũ."""
    try:
        if nguon.is_dir():
            shutil.copytree(nguon, dich, symlinks=True)
        else:
            shutil.copy2(nguon, dich)
        du = _do(dich) == truoc == _do(nguon)
    except OSError:
        du = False
    if not du:
        if _co(dich):
            _bo(dich)
        raise ChuyenHong(f"bản chép của {nguon.name} không đủ số tệp hay dung lượng: bản cũ còn nguyên")
    try:
        _thu_lai(lambda: _bo(nguon))
    except OSError as e:
        if _co(nguon) and _do(nguon) == truoc:  # chưa mất gì ở bản cũ: bỏ bản chép, coi như chưa chuyển
            _bo(dich)
            raise ChuyenHong(f"không bỏ được bản cũ của {nguon.name} ({e}): bản cũ còn nguyên") from e
        # bản cũ đã bị bỏ dở: bản đủ là bản vừa chép, giữ nó; phần sót ở chỗ cũ để người xem


def _chuyen(nguon: Path, dich: Path) -> tuple[int, int]:
    """Chuyển một tệp hay một thư mục, trả (số tệp, dung lượng). Hỏng thì bản cũ còn nguyên ở `nguon`."""
    truoc = _do(nguon)
    if _co(dich):
        raise ChoCuDaCo(f"{dich.name}: chỗ tới đang có thứ khác, không ghi đè")
    try:
        _thu_lai(lambda: os.rename(nguon, dich))
    except OSError as e:
        if e.errno != errno.EXDEV:
            raise ChuyenHong(f"không chuyển được {nguon.name} sau {SO_LAN_THU} lần thử: {e}") from e
        _chep_roi_bo(nguon, dich, truoc)
        return truoc
    if _do(dich) != truoc:
        try:
            os.rename(dich, nguon)
        except OSError:
            pass
        raise ChuyenHong(f"{nguon.name}: sau khi chuyển không đủ số tệp hay dung lượng")
    return truoc


def _bo_thu_muc_trong(p: Path) -> None:
    try:
        p.rmdir()
    except OSError:
        pass


def _duoc_lay_lai(nguoi, mon: MonRac) -> bool:
    """Câu 234: người đã xoá, người tạo ra món, Quản lý của đúng bộ não đó, và anh. Khách thì không.
    Câu 244: món là cả một bộ não thì chỉ ngữ cảnh cấp chu."""
    if nguoi.cap == "khach":
        return False
    if mon.loai == "bo_nao":
        return nguoi.cap == "chu"
    return (nguoi.cap == "chu" or nguoi.nguoi in (mon.nguoi_xoa, mon.nguoi_tao)
            or (nguoi.cap == "quan_ly" and mon.bo_nao == nguoi.bo_nao))


# ---------- bốn hàm ----------


def bo_vao_rac(noi, nguoi, *, ma, loai, cho_cu, nguoi_tao, luc, bo_nao=None) -> MonRac:
    """Bỏ một món vào thùng rác. Gọi lại với cùng mã và cùng món thì trả món đã có, không làm gì thêm."""
    nguoi = mo.can_nguoi(nguoi, _goc(noi))
    if not ma_dung(ma, "rac") or loai not in LOAI:
        raise TuChoi(f"bỏ vào thùng rác: mã món phải là rac_ và 26 chữ ULID, loại là một trong {LOAI}")
    if not (nguoi_tao == "zero" or ma_dung(nguoi_tao, "nguoi") or ma_dung(nguoi_tao, "khach")):
        raise TuChoi("bỏ vào thùng rác: người tạo phải là mã người, mã khách, hoặc zero")
    _gio(luc)
    if nguoi.cap == "khach":  # sàn tầng kho, cách tạm chặt nhất; lát 2.2 và 10.2 nới theo bảng quyền
        raise TuChoi("bỏ vào thùng rác: cấp khach không bỏ được món nào")
    if loai == "bo_nao":
        if not ma_dung(cho_cu, "bo_nao") or bo_nao not in (None, cho_cu):
            raise TuChoi("bỏ bộ não vào thùng rác: chỗ cũ phải là mã bo_nao_ và 26 chữ ULID")
        if nguoi.cap != "chu":
            raise TuChoi("bỏ bộ não vào thùng rác: chỉ ngữ cảnh cấp chu")
        so, bn = "he_thong", cho_cu
    else:
        so, bn = "bo_nao", bo_nao or nguoi.bo_nao
        if bn != nguoi.bo_nao and nguoi.cap != "chu":  # bộ não kín (câu 11) giữ ngay ở kho
            raise TuChoi("bỏ vào thùng rác: chỉ bỏ được món của đúng bộ não mình đang ở")
    kho = _mo_so(noi, nguoi, so, bn)
    nd, nguon, dich = kho.nd, None, None
    try:
        if so == "he_thong":
            _can_khong_loi_noi(noi, bn)
        nd.execute("BEGIN IMMEDIATE")
        try:
            cu = _doc(nd, ma)
            if cu is not None:
                _mon_tin_duoc(kho, cu)
                if (cu.loai, cu.bo_nao, cu.cho_cu, cu.nguoi_tao, cu.nguoi_xoa) != (loai, bn, cho_cu, nguoi_tao,
                                                                                    nguoi.nguoi):
                    raise TuChoi(f"mã món {ma} đã dùng cho món khác")
                nd.execute("ROLLBACK")
                return cu
            nguon = _nguon(noi, nd, loai, bn, cho_cu)
            so_tep = dung_luong = 0
            if nguon is not None:
                cho = _goc_rac(noi, bn) / ma
                _tao_thu_muc(noi.goc, cho)
                try:
                    so_tep, dung_luong = _chuyen(nguon, cho / nguon.name)
                except BaseException:
                    _bo_thu_muc_trong(cho)
                    raise
                dich = cho / nguon.name
            nd.execute(f"INSERT INTO rac ({', '.join(_COT)}) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'trong_rac', ?, ?, "
                       "NULL, NULL)", (ma, loai, bn, cho_cu, nguoi_tao, nguoi.nguoi, luc, luc + HAN, so_tep,
                                       dung_luong))
            nd.execute("COMMIT")
        except BaseException:
            if nd.in_transaction:
                nd.execute("ROLLBACK")
            if dich is not None and _co(dich) and not _co(nguon):  # sổ không ghi được: đưa món về chỗ cũ
                os.rename(dich, nguon)
                _bo_thu_muc_trong(dich.parent)
            raise
        return _doc(nd, ma)
    finally:
        kho.dong()


def lay_lai(noi, nguoi, ma, luc, *, so="bo_nao", bo_nao=None) -> MonRac:
    """Lấy lại một món khi chưa hết hạn: người đã xoá, người tạo ra món, Quản lý của bộ não đó, hoặc anh (câu 234).
    Chỗ cũ đang có thứ khác thì không ghi đè."""
    nguoi = mo.can_nguoi(nguoi, _goc(noi))
    if not ma_dung(ma, "rac"):
        raise TuChoi("lấy lại: mã món phải là rac_ và 26 chữ ULID")
    _gio(luc)
    kho = _mo_so(noi, nguoi, so, bo_nao)
    try:
        with _giao_dich(kho.nd):
            mon = _doc(kho.nd, ma)
            if mon is None or mon.trang_thai == "da_don":
                raise KhongCoMon(f"thùng rác không có món {ma}")
            bn = _mon_tin_duoc(kho, mon)
            if so == "he_thong":
                _can_khong_loi_noi(noi, bn)
            if not _duoc_lay_lai(nguoi, mon):
                raise TuChoi("lấy lại: chỉ người đã xoá, người tạo ra món, Quản lý của bộ não và anh lấy lại được")
            if mon.trang_thai == "da_lay_lai":
                return mon
            if luc >= mon.han:
                raise HetHan(f"món {ma} đã quá 30 ngày, không lấy lại được")
            if mon.loai not in BANG_CUA_LOAI:
                ve = noi.goc / "bo_nao" / bn if mon.loai == "bo_nao" else _duong_tep(noi, bn, mon.cho_cu)
                cho = _goc_rac(noi, bn) / mon.ma
                if _co(ve):
                    raise ChoCuDaCo(f"chỗ cũ {mon.cho_cu} đang có thứ khác: không ghi đè, món vẫn ở thùng rác")
                if _la_loi_tat(cho) or not _co(cho / ve.name):
                    raise KhongCoMon(f"thùng rác không còn giữ bản của món {ma}")
                _tao_thu_muc(noi.goc, ve.parent)
                _chuyen(cho / ve.name, ve)
                _bo_thu_muc_trong(cho)
            kho.nd.execute("UPDATE rac SET trang_thai='da_lay_lai', luc_xong=? WHERE ma=?", (luc, ma))
        return _doc(kho.nd, ma)
    finally:
        kho.dong()


def liet_ke_rac(noi, nguoi, *, so="bo_nao", bo_nao=None) -> tuple[MonRac, ...]:
    """Các món đang ở thùng rác, cũ trước. Quản lý của bộ não và anh thấy hết; người khác chỉ thấy món mình xoá
    hay mình tạo ra. Ai lấy lại được món nào thì thấy món đó. Sổ hệ thống (món là cả một bộ não) chỉ cấp chu xem.
    Dòng không tin được thì không hiện."""
    nguoi = mo.can_nguoi(nguoi, _goc(noi))
    kho = _mo_so(noi, nguoi, so, bo_nao)
    try:
        ra = []
        for d in kho.nd.execute(f"SELECT {', '.join(_COT)} FROM rac WHERE trang_thai='trong_rac' "
                                "ORDER BY luc_xoa, ma").fetchall():
            mon = MonRac(*d)
            try:
                bn = _mon_tin_duoc(kho, mon)
            except TuChoi:
                continue
            if so == "he_thong":
                _can_khong_loi_noi(noi, bn)
            if mon.nguoi_xoa == nguoi.nguoi or _duoc_lay_lai(nguoi, mon):
                ra.append(mon)
        return tuple(ra)
    finally:
        kho.dong()


def _don_mot(noi, kho, nguoi, so_vet, mon: MonRac, luc: int) -> MonRac:
    nd = kho.nd
    bn = _mon_tin_duoc(kho, mon)  # kiểm lại ngay trước khi ghi vết và xoá: nền để xoá tính từ mã đã kiểm
    if kho.loai == "he_thong":
        _can_khong_loi_noi(noi, bn)
    if mon.vet is None:  # mỗi món đúng một dòng vết, kể cả khi lần xoá trước hỏng giữa chừng
        # gọi hàm `ghi` của LỚP Sổ vết thật: một hàm `ghi` gắn đè lên đối tượng không thay được lần ghi thật
        vet = _so_vet_that(so_vet, kho).ghi(so_vet, DongVetMoi(
            nguoi=Ai(loai="zero"), cua=nguoi.cua, loai="xoa", ban_hien_chuong=0, ban_cong_cu=0,
            noi_dung_da_che=(f"dọn thùng rác: xoá hẳn {mon.loai} {mon.cho_cu} của bộ não {mon.bo_nao}, món "
                             f"{mon.ma}; người tạo {mon.nguoi_tao}, người xoá {mon.nguoi_xoa} lúc {mon.luc_xoa}, "
                             f"hết hạn {mon.han}; {mon.so_tep} tệp, {mon.dung_luong} byte")), luc)
        nd.execute("UPDATE rac SET vet=? WHERE ma=?", (vet.ma, mon.ma))
    with _giao_dich(nd):
        bang = BANG_CUA_LOAI.get(mon.loai)
        if bang is None:
            cho = _goc_rac(noi, bn) / mon.ma
            if _co(cho):
                _thu_lai(lambda: _xoa_han(cho, _goc_rac(noi, bn)))
        elif _co_bang(nd, bang):
            nd.execute(f"DELETE FROM {bang} WHERE ma=?", (mon.cho_cu,))
        nd.execute("UPDATE rac SET trang_thai='da_don', luc_xong=? WHERE ma=?", (luc, mon.ma))
    return _doc(nd, mon.ma)


def don_rac(noi, nguoi, so_vet, luc, *, so="bo_nao", bo_nao=None, toi_da=MAC_DINH_MOT_LAN,
            chay_thu=False) -> KetQuaDon:
    """Xoá hẳn các món quá hạn, mỗi món một dòng vết ghi qua `so_vet`: Sổ vết THẬT (`SoVetThat`) dựng trên
    kho của đúng sổ đang dọn; vật giả, hay Sổ vết của sổ khác, của gốc khác thì từ chối.

    Việc hệ thống: chỉ ngữ cảnh mang cấp chu gọi được. Một lần gọi xoá nhiều nhất `toi_da` món, cũ trước;
    `chay_thu=True` thì chỉ trả danh sách món sẽ bị xoá, không xoá, không ghi vết. Không ghi được vết thì không xoá.
    """
    nguoi = mo.can_nguoi(nguoi, _goc(noi))
    if nguoi.cap != "chu":
        raise TuChoi("dọn thùng rác: là việc hệ thống, chỉ ngữ cảnh mang cấp chu gọi được")
    _so_vet_that(so_vet)
    if type(toi_da) is not int or not 1 <= toi_da <= TRAN_MOT_LAN or type(chay_thu) is not bool:
        raise TuChoi(f"dọn thùng rác: toi_da từ 1 tới {TRAN_MOT_LAN}, chay_thu là đúng hoặc sai")
    _gio(luc)
    kho = _mo_so(noi, nguoi, so, bo_nao)
    try:
        _so_vet_that(so_vet, kho)
        tat_ca = [MonRac(*d) for d in kho.nd.execute(
            f"SELECT {', '.join(_COT)} FROM rac WHERE trang_thai='trong_rac' AND han<=? ORDER BY han, ma", (luc,))]
        qua, hong = [], []
        for mon in tat_ca:  # dòng không tin được: không ghi vết, không xoá, không chiếm chỗ của món thật
            try:
                _mon_tin_duoc(kho, mon)
                qua.append(mon)
            except TuChoi as e:
                if len(hong) < TRAN_MOT_LAN:
                    hong.append((mon.ma, f"{type(e).__name__}: {e}"))
        chon = qua[:toi_da]
        if chay_thu:
            return KetQuaDon(da_don=tuple(chon), hong=tuple(hong), con_lai=len(tat_ca) - len(chon), chay_thu=True)
        xong = []
        for mon in chon:
            try:
                xong.append(_don_mot(noi, kho, nguoi, so_vet, mon, luc))
            except Exception as e:  # một món hỏng không chặn món khác; món đó còn trong thùng rác, lần sau dọn tiếp
                hong.append((mon.ma, f"{type(e).__name__}: {e}"))
        return KetQuaDon(da_don=tuple(xong), hong=tuple(hong), con_lai=len(tat_ca) - len(xong), chay_thu=False)
    finally:
        kho.dong()
