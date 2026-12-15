"""Bản giả của M2 Cửa quyền. KHÔNG phải bảng quyền 44 dòng: chỉ vài luật theo dòng bảng quyền của công cụ, đủ để
phần khác thử ba ngả làm, thẻ, từ chối. Bảng thật ở Phần 2.

Luật của bản giả, theo thứ tự: dừng khẩn thì từ chối; công cụ có dòng tien mà không có tiền thì từ chối; R0 thì làm;
lệnh đọc thấy trong chữ lạ thì từ chối (chặt hơn bảng thật, nơi nhiều ô "đọc thấy" ra thẻ); khách chỉ ra thẻ cho
nhân viên trực ở dòng don_lich_chua_du, còn lại từ chối; cấp chi_hoi thì từ chối; dòng xoa_han, tien và công cụ không
có hồ sơ ra thẻ phải gõ mã. Gõ mã xét dòng bảng quyền, không xét cấp (câu 126): gửi tin là R3 nhưng thẻ của nó là thẻ
bấm nút. Còn lại chỉ làm khi là R1, là lệnh rõ do người gõ tay và không có chữ lạ, hoặc mang dấu khuon: khuôn có
trong bảng `khuon`, còn hiệu lực theo `khuon_con_hieu_luc` (khuôn có `luc_bo` là hết) và dòng đếm đã đủ.
"""

from loi.hop_dong.chung import TuChoi, kiem
from loi.hop_dong.m1_nguoi import NguCanhNguoi
from loi.hop_dong.m2_quyen import QuyetDinh, TinhTrang, YDinh, dem_dung_du, khuon_con_hieu_luc

LA = ("R3", "xoa_han")  # công cụ không có hồ sơ: theo dòng xoa_han, cấp R3
GO_MA = ("xoa_han", "tien")  # dòng bảng quyền mà thẻ của nó phải gõ mã


class CuaQuyenGia:
    def __init__(self, ho_so: dict | None = None, khuon: dict | None = None):
        self.ho_so = dict(ho_so or {})  # tên công cụ ra (cấp, dòng của bảng quyền)
        self.khuon = {} if khuon is None else khuon  # bảng khuôn dùng chung với bên gọi: mã ra `Khuon`
        self.dung_khan = False

    def _dau_khuon(self, y_dinh, tinh_trang):
        khuon = self.khuon.get(y_dinh.khuon) if y_dinh.loai == "khuon" else None
        return (khuon is not None and khuon_con_hieu_luc(khuon, tinh_trang)[0]
                and any(d.doi_tuong == khuon.ma and dem_dung_du(d) for d in tinh_trang.dem_dung or ()))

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
            return ra("the", ai_bam="nhan_vien_truc") if dong == "don_lich_chua_du" else ra("tu_choi", "cap_nguoi")
        if nguoi.cap == "chi_hoi":
            return ra("tu_choi", "cap_nguoi")
        if dong in GO_MA:
            return ra("the", ai_bam="anh", go_ma=True)
        ro = y_dinh.loai == "lenh_ro" and tinh_trang.nguoi_go_tay and not tinh_trang.co_chu_la
        return ra("lam") if cap == "R1" or ro or self._dau_khuon(y_dinh, tinh_trang) else ra("the", ai_bam="anh")
