"""Bản giả của M2 Cửa quyền. KHÔNG phải bảng quyền 44 dòng: chỉ một bảng nhỏ theo cấp của công cụ, đủ để phần khác
thử ba ngả làm, thẻ, từ chối. Bảng thật ở Phần 2.

Luật của bản giả: dừng khẩn thì từ chối; công cụ có dòng tien mà không có tiền thì từ chối; R0 thì làm; lệnh đọc
thấy trong chữ lạ thì từ chối; khách chỉ ra thẻ cho nhân viên trực ở R2; R3 và công cụ không có hồ sơ ra thẻ phải gõ
mã; R2 chỉ làm khi là lệnh rõ do người gõ tay và không có chữ lạ, hoặc khuôn đã đủ số lần đúng.
"""

from loi.hop_dong.chung import TuChoi, kiem
from loi.hop_dong.m1_nguoi import NguCanhNguoi
from loi.hop_dong.m2_quyen import QuyetDinh, TinhTrang, YDinh, dem_dung_du

LA = ("R3", "xoa_han")  # công cụ không có hồ sơ: theo dòng xoa_han, cấp R3


class CuaQuyenGia:
    def __init__(self, ho_so: dict | None = None):
        self.ho_so = dict(ho_so or {})  # tên công cụ ra (cấp, dòng của bảng quyền)
        self.dung_khan = False

    def kiem_quyen(self, nguoi, cong_cu, tham_so, y_dinh, viec, tinh_trang):
        for gia_tri, kieu in ((nguoi, NguCanhNguoi), (y_dinh, YDinh), (tinh_trang, TinhTrang)):
            if type(gia_tri) is not kieu:
                raise TuChoi(f"kiem_quyen: cần {kieu.TEN}")
            kiem(gia_tri)
        cap, dong = self.ho_so.get(cong_cu, LA)

        def ra(ket_qua, ly_do="bang_quyen", ai_bam=None, go_ma=False):
            go_ma = ket_qua == "the" and (go_ma or tinh_trang.co_tien == "khong_doc_duoc")
            return kiem(QuyetDinh(ket_qua=ket_qua, ai_bam=ai_bam, phai_go_ma=go_ma, ly_do=ly_do, dong_bang=dong))

        if self.dung_khan:
            return ra("tu_choi", "dung_khan")
        if dong == "tien" and tinh_trang.co_tien == "khong_co":
            return ra("tu_choi")
        if cap == "R0":
            return ra("lam")
        if y_dinh.loai == "doc_thay":
            return ra("tu_choi")
        if nguoi.cap == "khach":
            return ra("the", ai_bam="nhan_vien_truc") if cap == "R2" else ra("tu_choi", "cap_nguoi")
        if nguoi.cap == "chi_hoi":
            return ra("tu_choi", "cap_nguoi")
        if cap == "R3":
            return ra("the", ai_bam="anh", go_ma=True)
        du = y_dinh.loai == "khuon" and any(d.doi_tuong == y_dinh.khuon and dem_dung_du(d)
                                            for d in tinh_trang.dem_dung or ())
        ro = y_dinh.loai == "lenh_ro" and tinh_trang.nguoi_go_tay and not tinh_trang.co_chu_la
        return ra("lam") if cap == "R1" or du or ro else ra("the", ai_bam="anh")
