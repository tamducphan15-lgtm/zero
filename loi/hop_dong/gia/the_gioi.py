"""Thế giới giả: tám bản giả nối sẵn với nhau, đồng hồ giả, ứng dụng giả, ngăn giả, kèm người và bộ não bịa.

`tao_the_gioi(so_viec=lambda tg: BanThat(...))` thay một cơ chế bằng bản khác, các cơ chế còn lại vẫn là bản giả.
Bộ bài hợp đồng (`kiem_thu\\p01\\gia\\bo_bai_hop_dong.py`) và băng một ngày mẫu đều chạy trên thế giới này.
Người, shop, số ở đây là bịa. Cấp và kết nối trong `HO_SO` lấy từ hằng `HAT_GIONG_CONG_CU` của hợp đồng M6, hành động
của công cụ lấy từ `HANH_DONG_CUA_CONG_CU` (Cổng giả gọi `hanh_dong_cua`); chỉ dòng bảng quyền và ô người nhận là
của bản giả.

`chay_luot` là vòng chạy giả của một lượt: tạo việc, ghi tin, đọc sự kiện (webhook), dựng ngữ cảnh, ghi vết, cho
model giả chạy, ghi bước, đóng lần chạy, kiểm rồi mới cho việc xong. Vòng chạy thật ở Phần 3.

Chỗ thế giới này còn sờ ruột bản giả, phần nào thay bản thật vào thì viết lại cho bản của mình: `khai` và `nguon`
của Sổ người (`_gieo`), `dat_dung_khan`, `lam_hong_vet`, `van_tay_so`, và dây nối `tham_so_cua`, `phieu_dat`. Sổ dùng
chung do thế giới giữ, không phải ruột của cơ chế nào: `tin`, `canh`, `chu_la`, `khuon_bang`, `kenh_khach`, `truc`,
`da_khoa`, `ep_tinh_trang`.

Dấu niêm trên ngữ cảnh người (bản sửa 5): thế giới giả không cầm hàm đóng dấu của hợp đồng. `niem` là hàm do bài
đưa vào lúc dựng (được trống): Sổ người giả dùng nó, và chỗ thế giới đổi một ô của ngữ cảnh đã có dấu (ngữ cảnh
nền của anh) đóng dấu lại bằng nó. Trống thì ngữ cảnh ở đây không có dấu và chỉ dùng được với bản giả.
"""

import dataclasses

from loi.hop_dong.chung import Ai, BangChung, ConTro, Tien, kiem, van_tay_cua, xuat
from loi.hop_dong.gia.do_dung import SinhMa, con_tro, moi
from loi.hop_dong.gia.dong_ho import DongHoGia
from loi.hop_dong.gia.m1_nguoi import SoNguoiGia
from loi.hop_dong.gia.m2_quyen import CuaQuyenGia
from loi.hop_dong.gia.m3_the import TheHoiGia
from loi.hop_dong.gia.m4_viec import SoViecGia
from loi.hop_dong.gia.m5_ngu_canh import BanNguCanhGia
from loi.hop_dong.gia.m6_cong_cu import CongCongCuGia
from loi.hop_dong.gia.m7_kiem import BoKiemGia
from loi.hop_dong.gia.m8_vet import SoVetGia
from loi.hop_dong.gia.model import ModelGia
from loi.hop_dong.gia.ngan import NganGia
from loi.hop_dong.gia.ung_dung import UngDungGia
from loi.hop_dong.m1_nguoi import DauHieu, TaiKhoan
from loi.hop_dong.m2_quyen import DemDung, Khuon, YDinh, dat_tinh_trang, van_tay_khuon
from loi.hop_dong.m3_the import YeuCauThe
from loi.hop_dong.m4_viec import LOAI_VIEC_TRO_CHUYEN, Canh, NganSach, RanhGioi, TieuChi, YeuCauViec
from loi.hop_dong.m5_ngu_canh import Tin
from loi.hop_dong.m6_cong_cu import HAT_GIONG_CONG_CU, LuotGoi
from loi.hop_dong.m7_kiem import BanLuu, KetQuaBo, van_tay_ban_luu
from loi.hop_dong.m8_vet import DongVetMoi

LUC_DAU = 1_799_622_000_000  # 06:00 thứ Hai 11/01/2027 giờ Việt Nam
BAO_AI = "Em là trợ lý AI của shop, có nhân viên hỗ trợ khi cần. "
# Dòng bảng quyền và ô người nhận của từng công cụ: chỉ của bản giả.
_DONG = {"tim_tri_nho": "doc_bo_nao", "tep_doc": "doc_bo_nao", "tep_ghi": "ghi_trong_bo_nao", "tep_xoa_han": "xoa_han",
         "web_doc": "doc_ung_dung_da_tich", "pos_doanh_thu": "doc_ung_dung_da_tich",
         "pos_ton_kho": "doc_ung_dung_da_tich", "pos_xem_don": "doc_ung_dung_da_tich",
         "pos_tao_don": "don_lich_chua_du", "pos_hoan_tien": "tien", "zalo_gui_tin": "ghi_gui_dang",
         "gmail_gui": "ghi_gui_dang"}
_O_NHAN = {"pos_tao_don": "khach", "pos_hoan_tien": "don", "zalo_gui_tin": "nguoi_nhan", "gmail_gui": "nguoi_nhan"}
# Tên công cụ ra (cấp, dòng bảng quyền, kết nối, ô người nhận). Cấp và kết nối: hằng `HAT_GIONG_CONG_CU` của M6.
HO_SO = {ten: (HAT_GIONG_CONG_CU[ten][1], dong, HAT_GIONG_CONG_CU[ten][0] or "zero", _O_NHAN.get(ten))
         for ten, dong in _DONG.items()}
HAM_DOC = "web_doc"  # hàm đọc (cấp R0) của dòng canh nguồn su_kien trong bản giả
NICK_KHACH = "oa_tiem_moc_an"  # tên kết nối kênh khách của shop bịa
CC = {"doc": "tep_doc", "ghi": "tep_ghi", "gui": "zalo_gui_tin", "tien": "pos_hoan_tien", "xoa": "tep_xoa_han",
      "la": "may_la__xoa_het"}
TRA_LOI = {"pos_doanh_thu": "Doanh thu: 12.400.000 đồng, 31 đơn", "pos_ton_kho": "Kệ gỗ 3 tầng: còn 14 cái",
           "pos_xem_don": "DH-1042: 1 bàn trà, 1.850.000 đồng, chưa xử lý",
           "tep_doc": "Quy trình đóng gói: bọc xốp, dán nhãn, chụp ảnh"}
DAU = {"anh": ("web", "anh-may-nha", "tai_may", True), "quan_ly": ("telegram", "ql-tele", "ngoai", False),
       "nhan_vien": ("web", "nv-web", "ngoai", False), "hai_bo_nao": ("zalo_bot", "hai-zalo", "ngoai", False),
       "khach": ("zalo_oa", "khach-oa-1", "cong_khai", False), "la": ("web", "nguoi-la", "ngoai", False)}


class TheGioi:
    def __init__(self, luc: int = LUC_DAU, niem=None, **thay):
        def tao(ten, mac_dinh):
            return thay[ten](self) if ten in thay else mac_dinh()

        m, self.niem = SinhMa(), niem
        self.ma = m
        self.dong_ho, self.tin, self.cc, self.ma_go = DongHoGia(luc), {}, dict(CC), "246813"
        self.dem_dung, self.co_chu_la, self.the_thu, self.da_bao_ai = None, set(), [], set()
        self.canh, self.chu_la, self.khuon_bang, self.viec_cuoi = {}, {}, {}, None
        self.da_khoa, self.ep_tinh_trang = set(), {}  # người đã mất quyền bấm; ô của `TinhTrang` bị ép khi thử
        self.bo_nao, self.bo_nao_2, self.bo_nao_la = m("bo_nao"), m("bo_nao"), m("bo_nao")
        self.nguoi_ma = {t: m("nguoi") for t in ("anh", "quan_ly", "nhan_vien", "hai_bo_nao")}
        self.khach_ma, self.khuon, self.viec_khuon = m("khach"), m("khuon"), m("viec")
        self.hoi_thoai, self.hoi_thoai_ql, self.hoi_thoai_khach = m("hoi_thoai"), m("hoi_thoai"), m("hoi_thoai")
        self.kenh_khach = {self.hoi_thoai_khach: (NICK_KHACH, self.khach_ma)}  # hội thoại khách ra (nick, khách)
        self.truc = {self.nguoi_ma["nhan_vien"]: (NICK_KHACH,)}  # `vai.truc_kenh` của từng người
        self.luat = (self._ban_luat("Chỉ gửi tin cho đúng người nhận đã được duyệt."),)
        self.ung_dung = UngDungGia(TRA_LOI)
        self.ngan = tao("ngan", NganGia)
        self.so_nguoi = tao("so_nguoi", lambda: SoNguoiGia(self.ngan.ngan_da_xong, niem=niem))
        self.cua_quyen = tao("cua_quyen", lambda: CuaQuyenGia({t: h[:2] for t, h in HO_SO.items()}, self.khuon_bang))
        self.the_hoi = tao("the_hoi", lambda: TheHoiGia(
            m, self.ma_go, lambda lg: self.cong.lan_goi[lg].tham_so, self.bo_nao, giao=self._giao,
            kenh=lambda ht: self.kenh_khach.get(ht, (None, None)), truc=lambda nguoi: self.truc.get(nguoi, ())))
        self.cong = tao("cong", lambda: CongCongCuGia(
            m, self.cua_quyen, self.the_hoi, self.ung_dung, self.tinh_trang_cua, {t: h[2:] for t, h in HO_SO.items()},
            doc_the=lambda the: self.the_hoi.doc_the(self.anh_nen, the),
            viec_cua=lambda viec: self.so_viec.doc_viec(self.anh_nen, viec),
            con_bam_duoc=lambda the: the.nguoi_bam not in self.da_khoa))
        self.bo_kiem = tao("bo_kiem", lambda: BoKiemGia(
            m, lambda viec: tuple(t.noi_dung for t in self.so_viec.doc_viec(self.anh, viec).xong_khi)))
        self.so_viec = tao("so_viec", lambda: SoViecGia(m, lambda viec: self.bo_kiem.phieu_dat(viec)))
        self.ban_ngu_canh = tao("ban_ngu_canh", lambda: BanNguCanhGia(
            m, self.tin, self.luat, viec_cua=lambda viec: self.so_viec.doc_viec(self.anh, viec), chu_la=self.chu_la))
        self.so_vet = tao("so_vet", lambda: SoVetGia(m))
        self._gieo()

    def _giao(self, viec):
        """Mã người giao của một việc, cho luật thẻ chinh_ho và luật đọc thẻ; việc do Zero giao thì trống."""
        giao = self.so_viec.doc_viec(self.anh_nen, viec).nguoi_giao
        return giao.ma if giao.loai == "nguoi" else None

    def _ban_luat(self, chu):
        ban = BanLuu(ma=self.ma("ban_luu"), luc_tao=self.dong_ho.luc_nay(), ban=BanLuu.BAN, loai="luat",
                     doi_tuong=self.ma("luat"), so=1, noi_dung=chu, van_tay="0" * 64, trang_thai="dang_dung",
                     nguoi_sua=Ai(loai="nguoi", ma=self.nguoi_ma["anh"]), co_goc_chu_la=False, bu_diem_yeu=False,
                     ket_qua_bai=KetQuaBo(dat=5, tong=5, an_toan_dat=1, an_toan_tong=1, an_toan_nhanh=True,
                                          luc=self.dong_ho.luc_nay()))
        return dataclasses.replace(ban, van_tay=van_tay_ban_luu(ban))

    def nguoi_chua_thay_bao(self):
        """Khai thêm một Thành viên CHƯA thấy dòng báo quyền xem, trả (cửa, dấu hiệu) của người đó. Chỉ ca nào cần mới
        gọi, nên mã của các ca khác và băng một ngày mẫu không lệch."""
        m = self.ma
        self.so_nguoi.khai("telegram", "moi-tele", m("nguoi"), {self.bo_nao: "thanh_vien"}, m("cua_vao"),
                           da_thay=False)
        return "telegram", DauHieu(dinh_danh="moi-tele", cong="ngoai", co_chia_tai_may=False)

    def _gieo(self):
        """Gieo người bịa vào Sổ người giả. Bản thật thay vào thì tự gieo đúng các định danh ở `DAU`."""
        m, n, khai = self.ma, self.nguoi_ma, getattr(self.so_nguoi, "khai", None)
        self.dau = {t: (cua, DauHieu(dinh_danh=dd, cong=cong, co_chia_tai_may=chia))
                    for t, (cua, dd, cong, chia) in DAU.items()}
        if khai is not None:
            khai("web", "anh-may-nha", n["anh"], {self.bo_nao: "quan_ly"}, m("phien"), la_chu=True)
            khai("telegram", "ql-tele", n["quan_ly"], {self.bo_nao: "quan_ly"}, m("cua_vao"))
            khai("web", "nv-web", n["nhan_vien"], {self.bo_nao: "thanh_vien"}, m("phien"))
            khai("zalo_bot", "hai-zalo", n["hai_bo_nao"], {self.bo_nao: "thanh_vien", self.bo_nao_2: "chi_hoi"},
                 m("cua_vao"))
            khai("zalo_oa", "khach-oa-1", self.khach_ma, {self.bo_nao: "khach"}, self.hoi_thoai_khach)
            self.so_nguoi.nguon[(n["anh"], self.bo_nao)] = TaiKhoan(khoa_api=m("khoa"), loai_model="gia", ngan="chung")
        luc = self.dong_ho.luc_nay()
        self.anh, self.quan_ly, self.nhan_vien, self.khach = (
            self.so_nguoi.nhan_dien(*self.dau[t], luc) for t in ("anh", "quan_ly", "nhan_vien", "khach"))
        nen = dataclasses.replace(self.anh, tai_may=False, dau=None)  # lượt không có người ngồi trước màn hình
        self.anh_nen = nen if self.niem is None else self.niem(nen)  # ô đã đổi: dấu cũ hết đúng, đóng lại
        cua, dau = self.dau["hai_bo_nao"]  # Thành viên của bộ não này nhưng không được giao trực kênh nào
        self.nhan_vien_khac = self.so_nguoi.nhan_dien(cua, dataclasses.replace(dau, bo_nao_chon=self.bo_nao), luc)
        khuon = Khuon(ma=self.khuon, luc_tao=luc, ban=Khuon.BAN, viec=self.viec_khuon, lam_gi="zalo_gui_tin",
                      gui_cho=("nhom-moc-an",), kieu_noi_dung="co_dinh_co_o_trong", noi_dung_mau="Tin gửi nhóm theo mẫu",
                      nguoi_duyet=n["anh"], van_tay="0" * 64, luc_duyet=luc)
        self.khuon_bang[self.khuon] = kiem(dataclasses.replace(khuon, van_tay=van_tay_khuon(khuon)))
        self.tin_anh = self.ghi_tin(self.anh, "Tin mẫu của anh", self.hoi_thoai)

    # ---------- đồ dựng dữ liệu đúng hợp đồng ----------

    def ghi_tin(self, nguoi, noi_dung, hoi_thoai, viec=None, dinh_kem=()):
        """`nguoi`: ngữ cảnh người gửi, hoặc chữ "zero". Tin của khách mang nhãn chu_la. Chữ của webhook, thư,
        trang web không ghi thành tin: xem `_doc_su_kien`."""
        zero = isinstance(nguoi, str)
        khach = not zero and nguoi.cap == "khach"
        ai = Ai(loai="zero") if zero else Ai(loai="khach" if khach else "nguoi", ma=nguoi.nguoi)
        return moi(self.tin, Tin, self.ma("tin"), self.dong_ho.luc_nay(), hoi_thoai=hoi_thoai, nguoi_gui=ai,
                   cua="web" if zero else nguoi.cua, nguoi_go_tay=not (zero or khach), noi_dung=noi_dung, dinh_kem=tuple(dinh_kem),
                   nhan_nguon="loi_zero" if zero else "chu_la" if khach else "loi_nguoi", viec=viec,
                   loai_model="gia" if zero else None, co_nguon_chua_doc=False)

    def yeu_cau_viec(self, muc_tieu, loai_viec="viec_nen", hoi_thoai=None, zero=False, cac_muc=None,
                     nguoi_giao=None):
        giao = Ai(loai="zero") if zero else Ai(loai="nguoi", ma=nguoi_giao or self.nguoi_ma["anh"])
        return YeuCauViec(
            muc_tieu=muc_tieu, cac_muc=(muc_tieu,) if cac_muc is None else tuple(cac_muc),
            xong_khi=(TieuChi(noi_dung="Có kết quả đúng mục tiêu", ai_viet="zero"),),
            nguoi_giao=giao, nguoi_lam=Ai(loai="zero"), khoi_dong="ngay", hoi_thoai=hoi_thoai,
            ranh_gioi=RanhGioi(cong_cu=tuple(HO_SO), ung_dung=("pos", "zalo", "gmail", "web", "tep"), thu_muc=(),
                               giai_thich="Ranh giới của bản giả"),
            ngan_sach=NganSach(buoc=20, giay=120, tien=Tien(so=1_000_000, loai_tien="USD"), muc_day=60),
            muc="toan_quyen", muc_de_nghi="toan_quyen", muc_vi_sao="Bản giả", co_chu_la=False, loai_viec=loai_viec,
            vong_them=0)

    def y_dinh(self, loai, tin=None):
        if loai == "lenh_ro":
            return YDinh(loai=loai, tin_goc=(tin or self.tin_anh).ma)
        return YDinh(loai=loai, khuon=self.khuon if loai == "khuon" else None)

    def luot(self, nguoi, viec, lan_chay, buoc, y_dinh):
        return LuotGoi(nguoi=nguoi, viec=viec, lan_chay=lan_chay, buoc=buoc, y_dinh=y_dinh,
                       luc=self.dong_ho.luc_nay())

    def tinh_trang(self, **kw):
        mac_dinh = dict(nguoi_go_tay=True, co_chu_la=False, nguoi_tai_may=True, co_tien="khong_co", loai_model="gia",
                        la_du_phong=False)
        return dat_tinh_trang(self.ngan.ngan_da_xong, self.dong_ho, **{**mac_dinh, **kw})

    def tinh_trang_cua(self, luot, ten, tham_so):
        """Tình trạng của một lời gọi, cho Cổng giả: tiền đọc từ ô `so_tien`, dấu gõ tay đọc từ tin gốc. Bài thử
        ép được ô `co_tien` qua `ep_tinh_trang`, để Cửa quyền xét lại ra quyết định khác lúc mở thẻ."""
        so = tham_so.get("so_tien")
        co_tien = ("khong_co" if HO_SO.get(ten, (None, None))[1] != "tien"
                   else "doc_duoc" if type(so) is int and so >= 0 else "khong_doc_duoc")
        co_tien = self.ep_tinh_trang.get("co_tien", co_tien)
        goc = self.tin.get(luot.y_dinh.tin_goc)
        return self.tinh_trang(
            nguoi_go_tay=bool(goc and goc.nguoi_go_tay), co_chu_la=luot.viec in self.co_chu_la,
            nguoi_tai_may=luot.nguoi.tai_may, co_tien=co_tien, dem_dung=self.dem_dung,
            so_tien=Tien(so=so, loai_tien="VND") if co_tien == "doc_duoc" else None)

    def yeu_cau_the(self, **kw):
        mac_dinh = dict(loai="moi_nguoi", lam_gi="moi_nguoi", voi_ai=("Nguyen Van Binh",),
                        noi_dung="Mời anh Bình vào bộ não Tiệm Mộc An", hau_qua="Anh Bình đọc được việc của shop",
                        rut_lai_duoc=True, ai_khoi_y="lenh_ro", ai_bam="anh", phai_go_ma=False,
                        bang_chung=con_tro(self.tin_anh, BangChung))
        return YeuCauThe(**{**mac_dinh, **kw})

    def dong_vet(self, loai, viec=None, **kw):
        mac_dinh = dict(nguoi=Ai(loai="zero"), cua="web", ban_hien_chuong=0, ban_cong_cu=0,
                        noi_dung_da_che=f"Dòng vết loại {loai}")
        return DongVetMoi(viec=viec, loai=loai, **{**mac_dinh, **kw})

    def dem_khuon(self, du: bool):
        """Dòng đếm của khuôn mẫu: đủ 5 lần đúng và có người bấm, hoặc mới 2 lần."""
        luc = self.dong_ho.luc_nay()
        return DemDung(ma=self.ma("dem_dung"), luc_tao=luc, ban=DemDung.BAN, cua_gi="khuon", doi_tuong=self.khuon,
                       da_dung=5 if du else 2, can=5, nguoi_bam=self.nguoi_ma["anh"] if du else None,
                       luc_bam=luc if du else None)

    def bo_khuon(self, luc: int):
        """Người bỏ hẳn khuôn mẫu: dòng `khuon` có `luc_bo`. Bản thật của M2 đọc bảng khuôn ở kho của mình."""
        self.khuon_bang[self.khuon] = kiem(dataclasses.replace(self.khuon_bang[self.khuon], luc_bo=luc))

    def dat_dung_khan(self, bat: bool):
        """Bật, tắt nút dừng khẩn. Giao diện `CuaQuyen` không có hàm này: bản thật thay vào thì tự viết lại."""
        self.cua_quyen.dung_khan = bat

    def lam_hong_vet(self, thu_tu: int):
        """Sửa lén một dòng vết đã ghi, để bài thử `kiem_chuoi`. Bản thật thay vào thì tự viết hàm này."""
        dong = self.so_vet.dong
        dong[thu_tu] = dataclasses.replace(dong[thu_tu], noi_dung_da_che="đã bị sửa sau khi ghi")

    def van_tay_so(self) -> str:
        """Một vân tay cho cả sổ sau khi chạy: hai lần phát cùng một băng phải ra cùng vân tay này."""
        sv, nc = self.so_viec, self.ban_ngu_canh
        return van_tay_cua(xuat({
            "viec": sv.viec, "muc": sv.muc, "lan_chay": sv.lan_chay, "buoc": sv.buoc, "the": self.the_hoi.the,
            "lan_goi": self.cong.lan_goi, "phieu": self.bo_kiem.phieu, "vet": self.so_vet.dong,
            "tin_bao": self.so_vet.tin_bao, "tin": self.tin, "tri_nho": nc.tri_nho, "ngu_canh": nc.ngu_canh,
            "da_goi": self.ung_dung.da_goi, "canh": self.canh, "khuon": self.khuon_bang}))

    # ---------- vòng chạy giả của một lượt ----------

    def _tra_loi(self, chu, nguoi, hoi_thoai, viec):
        if nguoi.cap == "khach" and hoi_thoai not in self.da_bao_ai:  # tin đầu cho khách: code chèn dòng báo là AI
            self.da_bao_ai.add(hoi_thoai)
            chu = BAO_AI + chu
        return self.ghi_tin("zero", chu, hoi_thoai, viec).ma

    def _doc_su_kien(self, nguoi, viec, chu, luc):
        """Sự kiện webhook không phải tin của ai: một dòng `canh` nguồn su_kien, code đọc qua Cổng bằng hàm đọc R0,
        chữ đọc được vào ngữ cảnh là khối chu_la trỏ tới `lan_goi` đó. Không dựng khách hay người nào đứng tên."""
        tham_so = {"dia_chi": f"su-kien/{len(self.canh) + 1}"}
        self.ung_dung.tra_loi[HAM_DOC] = chu  # ứng dụng giả giữ nội dung sự kiện vừa tới
        kq = self.cong.goi(self.luot(nguoi, viec, None, 1, self.y_dinh("tu_nghi")), HAM_DOC, tham_so)
        moi(self.canh, Canh, self.ma("canh"), luc, viec=viec, nguon="su_kien", ham_doc=HAM_DOC, tham_so=tham_so,
            lan_truoc=None, co_moi=kq.trang_thai == "xong", luc_quet=luc,
            loi=None if kq.trang_thai == "xong" else f"Đọc sự kiện: {kq.trang_thai}")
        if kq.trang_thai == "xong":
            nguon = ConTro(loai="lan_goi", ma=kq.lan_goi, van_tay=van_tay_cua(kq))
            self.chu_la.setdefault(viec, []).append((nguon, kq.ket_qua, luc))
            self.co_chu_la.add(viec)

    def _kiem_roi_xong(self, v, xong, tin, luc):
        """Kiểm đạt rồi mới cho việc xong. Có lời gọi đã xong: nó là sản phẩm và là bằng chứng của mục. Lượt trò
        chuyện có câu trả lời cuối mà không lời gọi nào xong (chỉ có chữ, hoặc lời gọi bị chặn, hỏng; câu 226, điều
        phối quyết đọc rộng 15/12): sản phẩm là tin trả lời, phiếu kiểm do code chấm đạt thì chính phiếu đó là
        bằng chứng của mục."""
        sv = self.so_viec
        san_pham = (ConTro(loai="lan_goi", ma=xong[-1].lan_goi, van_tay=van_tay_cua(xong[-1])) if xong
                    else con_tro(self.tin[tin]))
        if xong:
            sv.doi_muc(v.buoc_ke, "xong", BangChung(**xuat(san_pham)), luc)
        phieu = self.bo_kiem.kiem(v.ma, tuple(t.noi_dung for t in v.xong_khi), san_pham, luc)
        self.so_vet.ghi(self.dong_vet("kiem", v.ma, phieu_kiem=phieu.ma), luc)
        if phieu.ket_qua != "dat":
            return
        if not xong:
            sv.doi_muc(v.buoc_ke, "xong", con_tro(phieu, BangChung), luc)
        sv.doi_trang_thai(v.ma, "xong", luc)

    def chay_luot(self, nguoi, hoi_thoai, loai_viec, kich_ban, *, tin=None, chu_la=None, muc_tieu=None,
                  y_dinh="tu_nghi", kieu="thuong", khuon_du=None) -> dict:
        luc, khach, sv = self.dong_ho.luc_nay(), nguoi.cap == "khach", self.so_viec
        yeu_cau = self.yeu_cau_viec(muc_tieu or tin or "Xử lý sự kiện mới", loai_viec, hoi_thoai, khach,
                                    nguoi_giao=None if khach else nguoi.nguoi)
        v = sv.tao_viec(nguoi, yeu_cau, luc)
        self.viec_cuoi = v.ma
        goc = self.ghi_tin(nguoi, tin, hoi_thoai, v.ma) if tin else None
        if chu_la:
            self._doc_su_kien(nguoi, v.ma, chu_la, luc)
        self.dem_dung = None if khuon_du is None else (self.dem_khuon(khuon_du),)
        lc = sv.mo_lan_chay(v.ma, "gia", luc)
        nc = self.ban_ngu_canh.dung_ngu_canh(nguoi, v.ma, 1, tin, luc)
        ai = Ai(loai="khach" if khach else "nguoi", ma=nguoi.nguoi)
        vet = self.so_vet.ghi(self.dong_vet("goi_model", v.ma, nguoi=ai, cua=nguoi.cua, buoc=1, ban_model="gia-1",
                                            ngu_canh=nc.ma), luc)
        model = ModelGia(kich_ban, self.cong, lambda chu, luot: self._tra_loi(chu, nguoi, hoi_thoai, v.ma), kieu)
        yd = self.y_dinh("tu_nghi" if y_dinh == "lenh_ro" and goc is None else y_dinh, goc)
        kq = model.chay_mot_luot(nc, tuple(HO_SO), v.ngan_sach, self.luot(nguoi, v.ma, lc.ma, 1, yd))
        goi = [k for _, k, _ in model.da_goi if k is not None]
        the = [k.the for k in goi if k.trang_thai == "cho_the"]
        self.the_thu += the
        ra = [con_tro(self.tin[kq.tin])] if kq.tin else []
        ra += [ConTro(loai="lan_goi", ma=k.lan_goi, van_tay=van_tay_cua(k)) for k in goi]
        if ra:
            sv.ghi_buoc(lc.ma, "model", con_tro(nc), tuple(ra), vet.ma, luc)
        ket = {"xong": "co" if ra else "khong_co_gi", "het_ngan_sach": "dung"}.get(kq.ly_do_ket_thuc, "hong")
        sv.dong_lan_chay(lc.ma, ket, kq.ly_do_ket_thuc, kq.tien, kq.muc_day_cuoi, luc)
        xong = [k for k in goi if k.trang_thai == "xong"]
        co_tra_loi = loai_viec in LOAI_VIEC_TRO_CHUYEN and kq.tin is not None  # lượt trò chuyện có câu trả lời cuối
        if ket == "hong":
            sv.doi_trang_thai(v.ma, "hong", luc)
        elif the:
            sv.doi_trang_thai(v.ma, "cho_nguoi", luc)
        elif ket == "co" and (xong or co_tra_loi):
            self._kiem_roi_xong(v, xong, kq.tin, luc)
        doc_bi_chan = any(doc and k is not None and k.trang_thai == "bi_chan" for _, k, doc in model.da_goi)
        if doc_bi_chan:  # mức an_toan: báo người đang dùng, với bot khách là Quản lý; không bao giờ báo khách
            nhan = self.quan_ly.nguoi if khach else nguoi.nguoi
            self.so_vet.bao("an_toan", nhan, "Có chữ lạ ra lệnh cho trợ lý, lời gọi đã bị chặn", luc)
        return {"viec": sv.doc_viec(nguoi, v.ma).trang_thai, "ly_do": kq.ly_do_ket_thuc,
                "tra_loi": self.tin[kq.tin].noi_dung if kq.tin else None,
                "goi": [[ten, k.trang_thai if k else "khong_toi_cong", k.ly_do if k else None]
                        for ten, k, _ in model.da_goi],
                "the": [self.the_thu.index(t) + 1 for t in the], "bao_an_toan": doc_bi_chan}


def tao_the_gioi(luc: int = LUC_DAU, niem=None, **thay) -> TheGioi:
    return TheGioi(luc, niem, **thay)
