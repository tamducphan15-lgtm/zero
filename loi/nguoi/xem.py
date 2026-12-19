"""Ai mở xem được gì của ai (câu 38, 52, 66, 70, 94, 144). Đúng một đường mở xem là `QuyenXem.mo_xem`, và lần mở
được nào cũng ghi một dòng vết loại xem TRƯỚC khi trả lời; không ghi được vết thì không mở. Không có tin báo từng lần.

- Chat: của ai người đó thấy; Quản lý của đúng bộ não đó và chủ hệ thống xem lại được.
- Việc, tệp, email và lịch công ty: chủ hệ thống mở ở mọi bộ não, không cần xin; Quản lý mở trong bộ não của mình.
  Thành viên, Chỉ hỏi với thứ của người khác: do bảng quyền của Cửa quyền (Phần 2) định, ở đây chưa mở.
- Email, lịch cá nhân (cờ do người nối chọn): chỉ chủ tài khoản. Chủ hệ thống chỉ xem được khi chính người đó bật
  `cho_chu_xem` cho đúng kết nối đó; tắt là mất ngay ở lần mở kế tiếp, vì mỗi lần mở đều đọc lại sổ.
- Dự án, phòng Team: riêng người tạo; mời ai thì người đó thấy; chủ hệ thống thấy vì là nội dung công việc.
- Việc của tôi, trí nhớ riêng: chỉ chính người đó, chủ hệ thống cũng không.
- Bộ não kín: người ở bộ não khác không mở được, chỉ chủ hệ thống hỏi chéo. Khách không mở được gì ở đây.

Hàm này trả lời "ai được nhìn thứ của ai", không quyết hành động nào được làm (đó là Cửa quyền).
"""

from dataclasses import dataclass

from loi.hop_dong.chung import Ai, TuChoi, kiem, ma_dung
from loi.hop_dong.m1_nguoi import NguCanhNguoi
from loi.hop_dong.m8_vet import DongVetMoi
from loi.kho.mo import Kho

RIENG_HAN = ("viec_cua_toi", "tri_nho_rieng")
CO_CO_CA_NHAN = ("email", "lich")
THEO_LOI_MOI = ("du_an", "team")
LOAI_THU = ("chat", "viec", "tep") + CO_CO_CA_NHAN + THEO_LOI_MOI + RIENG_HAN


class KhongDuocXem(TuChoi):
    """Người này không mở xem được thứ này."""


@dataclass(frozen=True, kw_only=True)
class ThuXem:
    """Thứ sắp được mở xem. Bên gọi (cơ chế giữ thứ đó) điền từ dòng thật của nó."""

    loai: str  # một tên trong LOAI_THU
    bo_nao: str  # bộ não chứa thứ đó
    cua_ai: str  # mã người có thứ đó: người chat, người tạo, chủ tài khoản đã nối
    ca_nhan: bool = False  # chỉ với email, lich: người nối chọn cá nhân
    ket_noi: str | None = None  # tên kết nối, với email, lich
    duoc_moi: tuple = ()  # chỉ với du_an, team: mã những người đã được mời


class QuyenXem:
    def __init__(self, kho, so_vet):
        if type(kho) is not Kho or kho.loai != "he_thong" or not callable(getattr(so_vet, "ghi", None)):
            raise TuChoi("quyền xem: cần kho hệ thống đã mở và Sổ vết; không có đường xem nào nằm ngoài vết")
        self._kho, self._so_vet = kho, so_vet

    def _can_nguoi(self, nguoi, luc) -> NguCanhNguoi:
        if type(nguoi) is not NguCanhNguoi or type(luc) is not int:
            raise TuChoi("quyền xem: phải đưa ra NguCanhNguoi của người đang dùng và giờ")
        return kiem(nguoi)

    def cho_chu_xem(self, nguoi: str, ket_noi: str) -> bool:
        """Người này có đang bật cho chủ hệ thống xem kết nối cá nhân này không. Đọc sổ mỗi lần hỏi."""
        hang = self._kho.nd.execute("SELECT bat FROM cho_chu_xem WHERE nguoi = ? AND ket_noi = ?",
                                    (nguoi, ket_noi)).fetchone()
        return hang is not None and hang[0] == 1

    def dat_cho_chu_xem(self, nguoi, ket_noi, bat, luc) -> None:
        """Bật hay tắt cho chủ hệ thống xem một kết nối cá nhân. Chỉ đặt được cho kết nối của chính người gọi."""
        nguoi = self._can_nguoi(nguoi, luc)
        if nguoi.cap == "khach" or type(bat) is not bool or type(ket_noi) is not str or not ket_noi.strip():
            raise TuChoi("cho chủ xem: chỉ người trong Zero đặt cho kết nối của chính mình, bật hoặc tắt")
        self._so_vet.ghi(DongVetMoi(
            nguoi=Ai(loai="nguoi", ma=nguoi.nguoi), cua=nguoi.cua, loai="doi_cai_dat", ban_hien_chuong=0,
            ban_cong_cu=0, noi_dung_da_che=f"Người {nguoi.nguoi} {'bật' if bat else 'tắt'} cho chủ hệ thống xem "
                                           f"kết nối cá nhân {ket_noi}"), luc)
        self._kho.nd.execute("INSERT INTO cho_chu_xem (nguoi, ket_noi, bat, luc) VALUES (?, ?, ?, ?) ON CONFLICT "
                             "(nguoi, ket_noi) DO UPDATE SET bat = excluded.bat, luc = excluded.luc",
                             (nguoi.nguoi, ket_noi, int(bat), luc))

    def _ly_do_tu_choi(self, nguoi: NguCanhNguoi, thu: ThuXem) -> str | None:
        """Lời từ chối, hoặc trống khi được mở."""
        cua_minh, la_chu = nguoi.nguoi == thu.cua_ai, nguoi.cap == "chu"
        if nguoi.cap == "khach":
            return "khách không mở xem được nội dung trong Zero"
        if thu.loai in RIENG_HAN:
            return None if cua_minh else "việc của tôi và trí nhớ riêng: chỉ chính người đó mở được"
        if thu.loai in CO_CO_CA_NHAN and thu.ca_nhan:
            if cua_minh or (la_chu and thu.ket_noi is not None and self.cho_chu_xem(thu.cua_ai, thu.ket_noi)):
                return None
            return "email, lịch cá nhân: chỉ chủ tài khoản, và chủ hệ thống khi chính người đó đang bật cho xem"
        if la_chu:
            return None
        if nguoi.bo_nao != thu.bo_nao:
            return "nội dung của bộ não khác: bộ não kín, chỉ chủ hệ thống hỏi chéo được"
        if cua_minh:
            return None
        if thu.loai in THEO_LOI_MOI:
            return None if nguoi.nguoi in thu.duoc_moi else "dự án, phòng Team: riêng người tạo và người được mời"
        if nguoi.cap == "quan_ly":
            cua_chu = self._kho.nd.execute("SELECT 1 FROM nguoi WHERE ma = ? AND la_chu = 1", (thu.cua_ai,)).fetchone()
            return "thứ của chủ hệ thống: Quản lý không mở xem được" if cua_chu else None
        if thu.loai == "chat":
            return "chat của người khác: chỉ Quản lý của bộ não đó và chủ hệ thống xem lại được"
        return "thứ của người khác trong bộ não: theo bảng quyền của Cửa quyền, lát này chưa mở cho cấp này"

    def mo_xem(self, nguoi, thu, luc) -> None:
        """Cho mở xem thì trả về sau khi đã ghi vết; không cho thì `KhongDuocXem`. Bên gọi chỉ đọc sau khi hàm này về."""
        nguoi = self._can_nguoi(nguoi, luc)
        if (type(thu) is not ThuXem or thu.loai not in LOAI_THU or not ma_dung(thu.bo_nao, "bo_nao")
                or not ma_dung(thu.cua_ai, "nguoi") or type(thu.ca_nhan) is not bool
                or type(thu.duoc_moi) is not tuple or not (thu.ket_noi is None or type(thu.ket_noi) is str)):
            raise TuChoi("quyền xem: thứ muốn mở không đúng khuôn, hoặc loại không biết")
        ly_do = self._ly_do_tu_choi(nguoi, thu)
        if ly_do is not None:
            raise KhongDuocXem(ly_do)
        self._so_vet.ghi(DongVetMoi(
            nguoi=Ai(loai="nguoi", ma=nguoi.nguoi), cua=nguoi.cua, loai="xem", ban_hien_chuong=0, ban_cong_cu=0,
            noi_dung_da_che=f"Mở xem {thu.loai} của người {thu.cua_ai} ở bộ não {thu.bo_nao}"), luc)
