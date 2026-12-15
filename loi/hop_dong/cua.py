"""Hằng `CUA`: danh sách cửa vào duy nhất của Zero (câu 212), 13 tên.

`NguCanhNguoi.cua`, `tin.cua`, `vet.cua`, `the.cua_bam` chỉ nhận tên trong hằng này; `cua_vao.loai` chỉ nhận năm
tên của người trong Zero, vì khách và `bo_chay` không có dòng `cua_vao`. Tên khác bị từ chối ở cả hai đầu.
Thêm kênh là sửa hằng này. Bộ bài dùng đúng các tên đó. Gọi thoại đi cửa `web`; việc theo lịch và webhook
không phải cửa: lượt của chúng mang ngữ cảnh và cửa của người giao hay người duyệt khuôn.
"""

# Người trong Zero.
CUA_NGUOI = ("web", "telegram", "zalo_bot", "khoa_ai", "claude_code")
# Khách. Bản sửa thiết kế số 3 thêm threads (câu 133).
CUA_KHACH = ("zalo_oa", "messenger", "telegram_khach", "zalo_ca_nhan", "web_khach", "binh_luan", "threads")
# Chỉ khi bộ chạy bài chạy trên D:\ZeroDuLieu-thu\.
CUA_BO_CHAY = "bo_chay"

CUA = CUA_NGUOI + CUA_KHACH + (CUA_BO_CHAY,)


def cua_duoc_vao(ten, *, la_kho_thu: bool) -> bool:
    """Tên cửa có được nhận không. `bo_chay` chỉ mở trên kho thử; tên ngoài hằng thì không bao giờ."""
    if not isinstance(ten, str) or ten not in CUA:
        return False
    return la_kho_thu is True if ten == CUA_BO_CHAY else True
