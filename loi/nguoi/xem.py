"""Ai mở xem được gì của ai (câu 38, 52, 66, 70, 94, 144, 247). Đúng một đường mở xem là `QuyenXem.mo_xem`, và lần
mở được nào cũng ghi một dòng vết loại xem TRƯỚC khi trả lời; không ghi được vết thì không mở. Không có tin báo từng
lần. Dòng xem nằm ở Sổ vết của bộ não chứa thứ được mở, không ở kho hệ thống (khối Kiểu của M8).

Không tin ô `cap` của ngữ cảnh bên gọi đưa (bản sửa 5, điểm L2 của báo cáo kiểm an toàn): mỗi lần mở, và mỗi lần
đặt cờ cho chủ xem, đều hỏi lại Sổ người. Người phải còn trong sổ và đang dùng, `la_chu` là của sổ, cấp là dòng `vai`
của đúng bộ não, và lượt đó đi qua cùng cổng một ngăn như mọi đường khác của Sổ người: trên kho thật, khi ngăn chưa
xong, người không phải chủ hệ thống không mở xem được gì. Ngữ cảnh mà cấp hay bộ não không còn khớp sổ (tự khai, bị
hạ cấp, bị khoá) thì bị từ chối trọn, phải nhận diện lại. Còn hở tới phiên nối 1.9e (dấu niêm): ngữ cảnh dựng tay
mang đúng mã và đúng cấp của một người có quyền vẫn qua. `ThuXem` do bên gọi điền cho tới khi có bảng nội dung thật.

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

from loi.hop_dong.chung import Ai, TuChoi, ma_dung
from loi.hop_dong.m1_nguoi import NguCanhNguoi, Nguoi, kiem_dau
from loi.hop_dong.m8_vet import DongVetMoi
from loi.nguoi.so import SoNguoiThat
from loi.vet.so import SoVetThat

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
    def __init__(self, so_nguoi, vet_theo_bo_nao):
        """`so_nguoi`: Sổ người thật, nơi tra lại người, cấp và hỏi cổng một ngăn. `vet_theo_bo_nao(mã bộ não)` trả
        Sổ vết thật của đúng bộ não đó, nơi ghi dòng xem."""
        if type(so_nguoi) is not SoNguoiThat or not callable(vet_theo_bo_nao):
            raise TuChoi("quyền xem: cần Sổ người thật và hàm trả Sổ vết theo mã bộ não; không có đường xem nào "
                         "nằm ngoài sổ và ngoài vết")
        self._so, self._kho, self._so_vet, self._vet_cua = so_nguoi, so_nguoi._kho, so_nguoi._so_vet, vet_theo_bo_nao

    def _vet_bo_nao(self, bo_nao: str) -> SoVetThat:
        """Sổ vết của bộ não chứa thứ được mở. Thứ hàm trả về phải là Sổ vết thật trên sổ của ĐÚNG bộ não đó: dòng
        xem không được rơi vào kho hệ thống, vào bộ não khác, hay vào một thứ không phải vết."""
        so_vet = self._vet_cua(bo_nao)
        if (type(so_vet) is not SoVetThat or (SoVetThat.ve_kho(so_vet) or ())[:2] != ("bo_nao", bo_nao)
                or not callable(getattr(so_vet, "ghi", None))):
            raise TuChoi("quyền xem: không có Sổ vết của đúng bộ não chứa thứ muốn mở, nên không mở")
        return so_vet

    def _can_nguoi(self, nguoi, viec: str, luc) -> Nguoi:
        """Dòng người của SỔ cho ngữ cảnh bên gọi đưa: Sổ người tra lại và hỏi cổng một ngăn. Khách không có gì ở
        đây."""
        if type(nguoi) is not NguCanhNguoi or type(luc) is not int:
            raise TuChoi(f"{viec}: phải đưa ra NguCanhNguoi của người đang dùng và giờ")
        kiem_dau(nguoi, self._kho.goc)  # dấu niêm, của đúng gốc này, trước khi đọc ô nào của ngữ cảnh
        if nguoi.cap == "khach":
            raise KhongDuocXem("khách không mở xem được nội dung trong Zero")
        return self._so._tra_lai(nguoi, viec, luc)

    def cho_chu_xem(self, nguoi: str, ket_noi: str) -> bool:
        """Người này có đang bật cho chủ hệ thống xem kết nối cá nhân này không. Đọc sổ mỗi lần hỏi."""
        hang = self._kho.nd.execute("SELECT bat FROM cho_chu_xem WHERE nguoi = ? AND ket_noi = ?",
                                    (nguoi, ket_noi)).fetchone()
        return hang is not None and hang[0] == 1

    def dat_cho_chu_xem(self, nguoi: NguCanhNguoi, ket_noi, bat, luc) -> None:
        """Bật hay tắt cho chủ hệ thống xem một kết nối cá nhân. Chỉ đặt được cho kết nối của chính người gọi."""
        if type(bat) is not bool or type(ket_noi) is not str or not ket_noi.strip():
            raise TuChoi("cho chủ xem: chỉ người trong Zero đặt cho kết nối của chính mình, bật hoặc tắt")
        ng = self._can_nguoi(nguoi, "cho chủ xem", luc)
        # cờ của một người, không thuộc bộ não nào: dòng vết này ở Sổ vết của kho hệ thống
        self._so_vet.ghi(DongVetMoi(
            nguoi=Ai(loai="nguoi", ma=ng.ma), cua=nguoi.cua, loai="doi_cai_dat", ban_hien_chuong=0,
            ban_cong_cu=0, noi_dung_da_che=f"Người {ng.ma} {'bật' if bat else 'tắt'} cho chủ hệ thống xem "
                                           f"kết nối cá nhân {ket_noi}"), luc)
        self._kho.nd.execute("INSERT INTO cho_chu_xem (nguoi, ket_noi, bat, luc) VALUES (?, ?, ?, ?) ON CONFLICT "
                             "(nguoi, ket_noi) DO UPDATE SET bat = excluded.bat, luc = excluded.luc",
                             (ng.ma, ket_noi, int(bat), luc))

    def _ly_do_tu_choi(self, ng: Nguoi, cap: str, bo_nao: str, thu: ThuXem) -> str | None:
        """Lời từ chối, hoặc trống khi được mở. `ng` là dòng người của sổ, `cap` là cấp sổ đang ghi cho người đó ở
        `bo_nao` (bộ não của lượt này); không ô nào ở đây lấy từ lời tự khai của ngữ cảnh."""
        cua_minh, la_chu = ng.ma == thu.cua_ai, ng.la_chu is True
        if thu.loai in RIENG_HAN:
            return None if cua_minh else "việc của tôi và trí nhớ riêng: chỉ chính người đó mở được"
        if thu.loai in CO_CO_CA_NHAN and thu.ca_nhan:
            if cua_minh or (la_chu and thu.ket_noi is not None and self.cho_chu_xem(thu.cua_ai, thu.ket_noi)):
                return None
            return "email, lịch cá nhân: chỉ chủ tài khoản, và chủ hệ thống khi chính người đó đang bật cho xem"
        if la_chu:
            return None
        if bo_nao != thu.bo_nao:
            return "nội dung của bộ não khác: bộ não kín, chỉ chủ hệ thống hỏi chéo được"
        if cua_minh:
            return None
        if thu.loai in THEO_LOI_MOI:
            return None if ng.ma in thu.duoc_moi else "dự án, phòng Team: riêng người tạo và người được mời"
        if cap == "quan_ly":
            cua_chu = self._kho.nd.execute("SELECT 1 FROM nguoi WHERE ma = ? AND la_chu = 1", (thu.cua_ai,)).fetchone()
            return "thứ của chủ hệ thống: Quản lý không mở xem được" if cua_chu else None
        if thu.loai == "chat":
            return "chat của người khác: chỉ Quản lý của bộ não đó và chủ hệ thống xem lại được"
        return "thứ của người khác trong bộ não: theo bảng quyền của Cửa quyền, lát này chưa mở cho cấp này"

    def mo_xem(self, nguoi: NguCanhNguoi, thu, luc) -> None:
        """Cho mở xem thì trả về sau khi đã ghi vết; không cho thì `KhongDuocXem`. Bên gọi chỉ đọc sau khi hàm này về."""
        if type(nguoi) is not NguCanhNguoi or type(luc) is not int:
            raise TuChoi("quyền xem: phải đưa ra NguCanhNguoi của người đang dùng và giờ")
        kiem_dau(nguoi, self._kho.goc)
        if (type(thu) is not ThuXem or thu.loai not in LOAI_THU or not ma_dung(thu.bo_nao, "bo_nao")
                or not ma_dung(thu.cua_ai, "nguoi") or type(thu.ca_nhan) is not bool
                or type(thu.duoc_moi) is not tuple or not (thu.ket_noi is None or type(thu.ket_noi) is str)):
            raise TuChoi("quyền xem: thứ muốn mở không đúng khuôn, hoặc loại không biết")
        ng = self._can_nguoi(nguoi, "mở xem", luc)
        if not self._so._co_bo_nao(thu.bo_nao):
            raise TuChoi("quyền xem: bộ não chứa thứ muốn mở không có trong sổ")
        # `_tra_lai` đã giữ: ô cap của ngữ cảnh đúng bằng cấp sổ đang ghi cho người này ở bộ não của ngữ cảnh
        ly_do = self._ly_do_tu_choi(ng, nguoi.cap, nguoi.bo_nao, thu)
        if ly_do is not None:
            raise KhongDuocXem(ly_do)
        self._vet_bo_nao(thu.bo_nao).ghi(DongVetMoi(
            nguoi=Ai(loai="nguoi", ma=ng.ma), cua=nguoi.cua, loai="xem", ban_hien_chuong=0, ban_cong_cu=0,
            noi_dung_da_che=f"Mở xem {thu.loai} của người {thu.cua_ai} ở bộ não {thu.bo_nao}"), luc)
