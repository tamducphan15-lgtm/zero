"""Lỗi của kho. Mỗi lỗi mang `loi`: danh sách lời, mỗi lời nói rõ một chỗ. Không lời nào chứa giá trị bí mật."""


class LoiKho(Exception):
    def __init__(self, loi):
        self.loi = (loi,) if isinstance(loi, str) else tuple(loi)
        super().__init__("; ".join(self.loi))


class KhongMo(LoiKho):
    """Kho không mở được. Không có đường nào mở tạm."""


class KhongCoKho(KhongMo):
    """Kho, hay thư mục dữ liệu, chưa có. Không tự tạo, không rơi sang kho khác."""


class KhoLa(KhongMo):
    """Tệp kho không phải của đích đang gọi (ví dụ tệp sổ của bộ não khác chép sang)."""


class QuyenTepLa(KhongMo):
    """Quyền tệp cho thêm người ngoài tài khoản chạy lõi, SYSTEM và nhóm quản trị. Phải báo anh."""


class DoiHong(KhongMo):
    """Đổi khuôn kho không chạy được: tệp đánh số sai, bước hỏng, hay kho mới hơn code."""


class KhongCoThuMucChia(KhongMo):
    """Nơi dữ liệu không được đưa thư mục chìa, hay thư mục đó chưa có: kho khoá không mở. Lõi không tự tạo."""


class ChuaDonDuoc(LoiKho):
    """Chưa dồn hết được tệp WAL của một kho đang mở: chữ cũ có thể còn trong tệp WAL. Không lặng lẽ coi như xong."""


class ThieuChia(LoiKho):
    """Không có chìa, hay chìa không bóc ra được: không lưu, không giải."""


class KhongMaHoaDuoc(LoiKho):
    """Thiếu thư viện mã hoá: từ chối lưu, không bao giờ cất dạng chữ thường."""


class KhongGiaiDuoc(LoiKho):
    """Một khoá đã cất không giải ra được (lệch chìa, dòng bị sửa): phải nhập lại, không trả rỗng."""


class CauHinhHong(LoiKho):
    """Cả ba bản cấu hình đều không đọc được: dừng, không trả cấu hình trống."""


class CauHinhBiKhoa(LoiKho):
    """Một bản cấu hình không mở được sau đủ số lần đọc (đang bị khoá): dừng và báo, không lùi về bản cũ hơn, vì bản
    cũ hơn có thể mang mức rộng hơn bản đang dùng."""


class ChuaCoCauHinh(LoiKho):
    """Chưa từng có tệp cấu hình nào. Nói rõ là chưa có, không trả cấu hình trống."""
