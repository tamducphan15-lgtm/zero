"""Lời dẫn của mỗi lượt. Phần ít đổi nằm ở lời dẫn hệ thống (`dan_nha.py`); ngày giờ và chuyện của riêng câu này đi kèm câu hỏi, để bộ nhớ đệm dùng lại được."""

from datetime import datetime

from .lich import THU
from .xung_ho import tu_xung


def cua(l) -> str:
    from . import dan_nha  # nó cần tệp này

    return dan_nha.cua_code(l) if l.ma_nguon else dan_nha.cua(l)


def xung(nguoi: dict) -> str:
    """Cách xưng hô, giữ một kiểu suốt buổi. `goi`: người này muốn Zero gọi mình là gì, trống là chưa đặt."""
    goi = " ".join(str(nguoi.get("goi") or "").split())[:40].replace("{", "").replace("}", "")
    if not goi:
        return f"xưng hô theo cách {nguoi['ten']} xưng"
    return f'gọi {nguoi["ten"]} là "{goi}" và tự xưng "{tu_xung(goi)}" trong mọi câu, kể cả khi {nguoi["ten"]} không xưng gì hay xưng kiểu khác'


TU_TELEGRAM = (
    "[Nhắn từ Telegram, đọc trên màn điện thoại: viết ngắn, bảng nhiều nhất ba cột. Tệp cần đưa thì dẫn liên kết như thường, hệ thống tự gửi kèm "
    "ngay dưới câu trả lời, đừng nói là đã gửi hay không gửi được.]\n"
)
PHAN_DO = (
    "[Câu trả lời trước của bạn bị dừng giữa chừng. Phiên này không giữ phần đã viết, nhưng {ten} đang thấy đúng đoạn sau trên màn:\n<phan_da_viet>\n{do}\n</phan_da_viet>\n"
    "Được bảo viết tiếp thì chữ đầu tiên bạn viết là chữ kế ngay sau chữ cuối của đoạn đó: viết nốt câu đang dở, giữ số thứ tự và cách trình bày, không chép lại, không mở đầu, không nhắc tới việc bị dừng.]\n"
)
VUA_CHUYEN = (
    "[Phần trả lời nhanh trong cuộc gọi vừa giao câu này cho bạn, model chính. Làm thật cho xong rồi trả lời, đừng giao lại nữa.]\n"
)


PHAN_GIAO = (
    "[Đây là một phần việc được giao cho riêng bạn, người giao không ngồi đợi để hỏi lại. Làm trọn đúng phần này. Câu trả lời đưa thẳng cho người làm bước sau: "
    "câu đầu là kết quả, kèm số liệu, tên tệp và nguồn đủ để họ dùng mà không phải tra lại; chỗ nào chưa chắc hay chưa làm được thì nói rõ.]\n"
)


def kem_gio(cau: str) -> str:
    luc = datetime.now()
    return f"[Bây giờ là {THU[luc.weekday()]}, {luc:%d/%m/%Y %H:%M}]\n{cau}"
