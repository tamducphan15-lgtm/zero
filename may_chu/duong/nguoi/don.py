"""Dọn người nghỉ đã tới hạn (phiếu 1.14, bước 5; câu 195): hàm mà bộ hẹn giờ của lát sau gọi theo lịch.

Lát 1.14 chưa có bộ hẹn giờ chạy thật, và Zero chưa có trí nhớ riêng, việc của tôi, chat riêng. Vì vậy hàm này nhận
từ bên gọi hai hàm: `xoa_rieng(mã người)` xoá thật phần riêng của người đó (thư mục `rieng\\<người>\\` và chat riêng),
và `chep_cau_goc(mã người)` chép câu gốc sang trí nhớ chung nào đang trỏ về chat riêng sắp xoá. Tệp này không tự xoá
gì trên đĩa: chỗ duy nhất được xoá dữ liệu của người là tầng kho.

Từ lát 1.15, hàm xoá thật có ở tầng kho: `loi.kho.rieng.ham_xoa_rieng(noi, ngữ cảnh của Chủ)` trả đúng hàm
`xoa_rieng` để đưa vào đây (bài T1.34 chứng minh xoá thật). Bộ hẹn giờ gọi hàm dọn theo lịch thì chưa có.

Thứ tự cho từng người, hạn cũ trước: sổ ghi dòng vết (không ghi được thì không xoá), chép câu gốc, xoá, rồi sổ đánh
dấu đã dọn. Hỏng ở bước nào thì người đó chưa bị đánh dấu và lần dọn sau làm lại. Giờ do bên gọi đưa."""

from loi.hop_dong.chung import TuChoi


def don_nguoi_nghi_toi_han(so, nguoi_bam, luc, xoa_rieng, chep_cau_goc=None) -> tuple:
    """Trả (những người vừa dọn xong, những người dọn hỏng). `nguoi_bam` là ngữ cảnh của Chủ: tệp này không tự xét nó,
    Sổ người kiểm dấu niêm và kiểm đúng là Chủ ở từng bước, và ngay ở dòng đầu (hỏi sổ với một mã trống: không phải
    Chủ thì sổ từ chối, là Chủ thì sổ trả sai và không ghi gì)."""
    if type(luc) is not int or not callable(xoa_rieng) or not (chep_cau_goc is None or callable(chep_cau_goc)):
        raise TuChoi("dọn người nghỉ tới hạn: cần giờ và hàm xoá phần riêng")
    so.sap_don_rieng(nguoi_bam, "", luc)
    xong, hong = [], []
    for nguoi in so.nguoi_nghi_toi_han(luc):
        try:
            if not so.sap_don_rieng(nguoi_bam, nguoi, luc):
                continue
            if chep_cau_goc is not None:
                chep_cau_goc(nguoi)
            xoa_rieng(nguoi)
            so.ghi_da_don_rieng(nguoi_bam, nguoi, luc)
            xong.append(nguoi)
        except (TuChoi, OSError):
            hong.append(nguoi)
    return tuple(xong), tuple(hong)
