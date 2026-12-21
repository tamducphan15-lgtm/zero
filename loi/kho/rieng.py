"""Xoá hẳn phần riêng của người đã nghỉ tới hạn (câu 195; lát 1.15): thư mục `rieng\\<người>\\` của gốc dữ liệu.

Không qua thùng rác: quá 90 ngày là hết đường mở lại, nên không có bản giữ thêm 30 ngày. Tệp này dùng đúng các chốt xoá
hẳn của thùng rác lõi (`rac._xoa_han`: đích phải nằm hẳn trong nền, không là lối nối, lối tắt; tệp chỉ đọc vẫn xoá).

Hàm không tự biết ai đã tới hạn: Sổ người quyết và ghi vết trước (`sap_don_rieng`), hàm dọn người nghỉ
(`may_chu.duong.nguoi.don.don_nguoi_nghi_toi_han`) gọi sau. Tệp này không đọc giờ máy, không mở sổ nào.
"""

from loi.hop_dong.chung import TuChoi, ma_dung
from loi.kho import mo, rac


def xoa_rieng_nguoi_nghi(noi, nguoi, ma_nguoi) -> tuple[int, int]:
    """Xoá hẳn thư mục `rieng\\<mã người>\\` của một người đã nghỉ tới hạn. Trả (số tệp, dung lượng) đã xoá; người đó
    chưa có thư mục riêng thì trả (0, 0).

    Chỉ ngữ cảnh mang cấp chu, có dấu niêm của đúng gốc dữ liệu này. Mã người phải đúng khuôn `nguoi_` kèm 26 chữ
    ULID: đường xoá tính từ gốc dữ liệu cộng mã đã kiểm. Thư mục `rieng\\` hay thư mục của người đó là lối nối, lối tắt
    thì từ chối, không gỡ lối nối, không đi theo nó."""
    nguoi = mo.can_nguoi(nguoi, rac._goc(noi))
    if nguoi.cap != "chu":
        raise TuChoi("xoá phần riêng của người nghỉ: là việc hệ thống, chỉ ngữ cảnh mang cấp chu gọi được")
    if not ma_dung(ma_nguoi, "nguoi"):
        raise TuChoi("xoá phần riêng của người nghỉ: phải đưa mã nguoi_ và 26 chữ ULID")
    nen = noi.goc / "rieng"
    dich = nen / ma_nguoi
    if not rac._co(dich):
        return 0, 0
    if rac._la_loi_tat(nen) or rac._la_loi_tat(dich) or not noi.la_duong_that(nen) or not dich.is_dir():
        raise TuChoi("xoá phần riêng của người nghỉ: thư mục riêng là lối nối, lối tắt hay không phải thư mục")
    da_do = rac._do(dich)
    rac._thu_lai(lambda: rac._xoa_han(dich, nen))
    return da_do


def ham_xoa_rieng(noi, nguoi):
    """Hàm `xoa_rieng(mã người)` để đưa cho `don_nguoi_nghi_toi_han`: xoá thật bằng `xoa_rieng_nguoi_nghi` với ngữ
    cảnh của Chủ. Ngữ cảnh được kiểm ở từng lần xoá, không kiểm một lần rồi tin."""
    def xoa_rieng(ma_nguoi):
        return xoa_rieng_nguoi_nghi(noi, nguoi, ma_nguoi)

    return xoa_rieng
