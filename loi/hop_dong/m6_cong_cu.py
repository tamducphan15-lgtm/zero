"""Hợp đồng M6, Cổng công cụ: khối Kiểu của M6 ở mục 6 trang Nền kỹ thuật (bản sửa thiết kế số 3 và số 4).

`cong_cu` ở `he_thong.sqlite`, `lan_goi` ở `so.sqlite` của bộ não, `khoa` ở `khoa.sqlite` (chỉ hàm của M6 mở được).
Mô tả công cụ model thấy lấy từ `cong_cu` đã kiểm; mô tả do máy chủ MCP gửi sang chỉ để so vân tay.

Luật của lời gọi (`lan_goi`): `ma_mot_lan` chỉ tính là "đã làm" với lời gọi ở dang_gui, xong, chua_ro
(`GIU_MA_MOT_LAN`); lời gọi ở cho_the, bi_chan, hong không giữ mã, nên bấm thẻ rồi chạy hay thử lại sau khi hỏng
không bị coi là làm lại. Vì vậy hong chỉ được ghi khi chắc chắn chưa làm: ứng dụng trả lỗi rõ là không nhận, hoặc
không nối được tới ứng dụng nên chưa gửi gì đi; hết giờ chờ, đứt giữa chừng, tắt máy sau khi đã gửi, hay câu trả lời
không đọc được đều là chua_ro, không bao giờ là hong. Gặp cùng mã ở xong thì trả kết quả cũ với lý do da_lam_roi;
ở dang_gui, chua_ro thì không gửi lại, hỏi người.

Hành động lạ là loại nguy hiểm nhất: hồ sơ có `hanh_dong` ngoài hằng `HANH_DONG` (ở `chung.py`) thì không vào kho;
lúc chạy gặp lời gọi hay thẻ mang hành động ngoài hằng, hoặc công cụ không có hồ sơ, Cửa quyền xử theo đúng từng ô
của dòng xoa_han, cấp R3: ô nào là thẻ thì ra thẻ và phải gõ mã, ô nào là từ chối thì từ chối; không ô nào thành
Làm, và không bao giờ coi là đọc.

Kho kiểm lúc ghi, hợp đồng chỉ khai: `bien_nhan` bắt buộc khi lời gọi xong với công cụ cấp R2, R3 (cấp nằm ở bảng
`cong_cu`); `kiem_lai_bang` là một công cụ R0 cùng `ket_noi`; hai tên gốc không được ra cùng một tên; `chay_o_hang`
thì `nguoi_duyet` là người có la_chu, vào kho ở mức chi_doc, `van_tay_mo_ta` đổi thì công cụ bị giữ lại và báo anh;
`khoa.chu_tai_khoan` bắt buộc khi bộ não có hơn một dòng `muc_ung_dung`
cho kết nối đó. Kết nối và cấp ở bảng "Tên thật và cấp" là hạt giống cho dòng `cong_cu` đầu tiên: hằng
`HAT_GIONG_CONG_CU` (bản sửa 4); hằng `TEN_CONG_CU` vẫn chỉ giữ tên.

Hợp đồng tự kiểm (bản sửa 4): phạm vi xoá hẳn thư (`PHAM_VI_CAM`, câu 207) thì từ chối cả hồ sơ, ứng dụng không vào
kho; hằng này chỉ chặn lúc nối, xoá lúc chạy vẫn qua Cửa quyền và phải gõ mã. `chay_sau_the` (câu 230) chạy lời gọi
đang chờ của một thẻ đã bấm; hai lý do the_het_han, viec_da_dung của `LY_DO_CONG` chỉ dùng ở đó.
"""

import base64
import binascii
import hashlib
import re
from dataclasses import dataclass
from types import MappingProxyType
from typing import Annotated, Protocol

from loi.hop_dong.chung import (HANH_DONG, BanGhi, Chu, Chu0, Dau, DungSai, GiaTri, Gio, So, Ten, ThamSo, TuChoi,
                                VanTay, chon, ds1, kieu_con_tro, loi_duong_dan_trong, ma)
from loi.hop_dong.m1_nguoi import NguCanhNguoi
from loi.hop_dong.m2_quyen import DONG_BANG, YDinh

BAN = 1

CAP_CONG_CU = ("R0", "R1", "R2", "R3")
TRANG_THAI_LAN_GOI = ("cho_the", "bi_chan", "dang_gui", "xong", "hong", "chua_ro")
TRANG_THAI_KET_QUA = ("cho_the", "bi_chan", "xong", "hong", "chua_ro")
GIU_MA_MOT_LAN = ("dang_gui", "xong", "chua_ro")  # chỉ lời gọi ở ba trạng thái này giữ ma_mot_lan
LY_DO_CONG = ("cua_quyen", "nguong_day", "ngoai_ranh_gioi", "tham_so_sai", "da_lam_roi", "het_ngan_sach",
              "the_het_han", "viec_da_dung")  # hai tên cuối (bản sửa 4) chỉ dùng ở `chay_sau_the`
# Phạm vi bị cấm lúc nối (câu 207: không bao giờ xin quyền xoá hẳn thư). Danh sách đóng; hãng khác có phạm vi xoá hẳn
# thư thì nối thêm trong lát nối hãng đó: chỉ thêm, không bớt, điều phối duyệt.
PHAM_VI_CAM = ("https://mail.google.com/",)
TRAN_KET_QUA = 50_000  # kết quả gửi model luôn dưới 50.000 chữ; phần còn lại ở ket_qua_dai (câu 200)
DONG_CUA_HANH_DONG_LA = "xoa_han"  # hành động lạ, công cụ lạ: theo từng ô của dòng này
CAP_CUA_HANH_DONG_LA = "R3"
DAI_TEN = 48

# Bảng công cụ ra hành động (chữ in ở `the.lam_gi`), chép từ khối Kiểu của M6. Mọi hành động có trong `HANH_DONG`.
HANH_DONG_CUA_CONG_CU = MappingProxyType({
    # của chính Zero
    "hoi_lai": "hoi_lai", "bao_an_toan": "bao_an_toan", "tim_tri_nho": "tim_tri_nho",
    "tinh_hinh_viec": "doc_tinh_hinh", "hoi_bo_nao": "hoi_cheo", "tinh": "tinh", "nho": "nho_rieng",
    "viec_cua_toi": "viec_cua_toi", "lich_hen": "lich_hen_rieng", "tao_viec": "tao_viec", "sua_viec": "sua_viec",
    "dung_viec": "dung_viec",
    # tep
    "tep_tim": "tim_tep", "tep_doc": "doc", "anh_doc": "doc_anh", "tep_ghi": "sua_tep",
    "tep_bo_thung_rac": "bo_thung_rac", "excel_tao": "tao_excel", "word_tao": "tao_word", "tep_xoa_han": "xoa_han",
    # may, github
    "lenh_may": "lenh_may", "git_commit": "commit", "git_day_nhanh": "day_nhanh", "git_gop_chinh": "gop_chinh",
    # web, trinh_duyet
    "web_tim": "tim_web", "web_doc": "doc_web", "trinh_duyet_mo": "mo_trang", "trinh_duyet_bam": "bam_trang",
    # zalo, oa, messenger, fanpage
    "zalo_tim": "tim_lien_he", "zalo_doc_tin": "doc_tin", "zalo_gui_tin": "gui_tin", "zalo_gui_tep": "gui_tep",
    "oa_doc_hop_thu": "doc_tin", "oa_tra_loi": "tra_loi_khach", "messenger_doc_tin": "doc_tin",
    "messenger_tra_loi": "tra_loi_khach", "fb_doc_binh_luan": "doc_binh_luan", "fb_dang_bai": "dang_bai",
    "fb_tra_loi_binh_luan": "tra_loi_binh_luan",
    # gmail, lich, drive, sheets
    "gmail_tim": "tim_thu", "gmail_doc": "doc_thu", "gmail_bo_thung_rac": "bo_thung_rac", "gmail_gui": "gui_email",
    "lich_xem": "xem_lich", "lich_tao": "tao_su_kien", "lich_doi": "doi_su_kien", "lich_huy": "huy_su_kien",
    "drive_tim": "tim_tep", "drive_doc": "doc", "drive_tai_len": "tai_len", "drive_bo_thung_rac": "bo_thung_rac",
    "drive_xoa_han": "xoa_han", "sheets_doc": "doc", "sheets_ghi": "ghi_bang",
    # pos, myspa
    "pos_doanh_thu": "doc_so", "pos_ton_kho": "doc_so", "pos_tim_khach": "tim_khach", "pos_xem_don": "xem_don",
    "pos_tao_don": "tao_don", "pos_doi_gia": "doi_gia", "pos_huy_don": "huy_don", "pos_hoan_tien": "hoan_tien",
    "pos_giam_gia_don": "giam_gia", "pos_tao_ma_giam_gia": "tao_ma_giam_gia", "myspa_dich_vu": "doc_so",
    "myspa_xem_lich": "xem_lich", "myspa_tim_khach": "tim_khach", "myspa_dat_lich": "dat_lich",
    "myspa_doi_lich": "doi_lich", "myspa_huy_lich": "huy_lich",
    # ads, ketoan, thue
    "ads_xem": "doc_so", "ads_tat": "tat_chien_dich", "ads_doi_ngan_sach": "doi_ngan_sach",
    "ketoan_xuat": "xuat_ketoan", "ketoan_nhap": "nhap_ketoan", "thue_tai_hoa_don_mua_vao": "tai_hoa_don",
})

# Tên công cụ thật: chỉ giữ tên, theo thứ tự bảng "Tên thật và cấp". Phần sau thêm công cụ của chính Zero thì nối
# thêm vào cuối trong lát của nó: chỉ thêm, không đổi, không bớt; điều phối duyệt.
TEN_CONG_CU = (
    "hoi_lai", "bao_an_toan", "tim_tri_nho", "tinh_hinh_viec", "hoi_bo_nao", "tinh", "nho", "viec_cua_toi",
    "lich_hen", "tao_viec", "sua_viec", "dung_viec",
    "tep_tim", "tep_doc", "anh_doc", "tep_ghi", "tep_bo_thung_rac", "excel_tao", "word_tao", "tep_xoa_han",
    "lenh_may", "git_commit", "git_day_nhanh", "git_gop_chinh", "web_tim", "web_doc", "trinh_duyet_mo",
    "trinh_duyet_bam", "zalo_tim", "zalo_doc_tin", "zalo_gui_tin", "zalo_gui_tep", "oa_doc_hop_thu", "oa_tra_loi",
    "messenger_doc_tin", "messenger_tra_loi", "fb_doc_binh_luan", "fb_dang_bai", "fb_tra_loi_binh_luan",
    "gmail_tim", "gmail_doc", "gmail_bo_thung_rac", "gmail_gui", "lich_xem", "lich_tao", "lich_doi", "lich_huy",
    "drive_tim", "drive_doc", "drive_tai_len", "drive_bo_thung_rac", "drive_xoa_han", "sheets_doc", "sheets_ghi",
    "pos_doanh_thu", "pos_ton_kho", "pos_tim_khach", "pos_xem_don", "pos_tao_don", "pos_doi_gia", "pos_huy_don",
    "pos_hoan_tien", "pos_giam_gia_don", "pos_tao_ma_giam_gia", "myspa_dich_vu", "myspa_xem_lich",
    "myspa_tim_khach", "myspa_dat_lich", "myspa_doi_lich", "myspa_huy_lich", "ads_xem", "ads_tat",
    "ads_doi_ngan_sach", "ketoan_xuat", "ketoan_nhap", "thue_tai_hoa_don_mua_vao")

# Hạt giống của dòng `cong_cu` đầu tiên (bản sửa 4): mỗi tên trong `TEN_CONG_CU` ra (kết nối, cấp), chép từng dòng
# của bảng "Tên thật và cấp"; kết nối trống là công cụ của chính Zero. Bản giả và lát gieo dòng `cong_cu` đọc hằng
# này, không tự đặt cấp và không đọc tệp bản gốc lúc chạy. Lúc chạy, sự thật về kết nối và cấp vẫn là bảng `cong_cu`.
HAT_GIONG_CONG_CU = MappingProxyType({ten: (ket_noi, cap) for ket_noi, cac in (
    (None, "hoi_lai R0, bao_an_toan R0, tim_tri_nho R0, tinh_hinh_viec R0, hoi_bo_nao R0, tinh R0, nho R1, "
           "viec_cua_toi R1, lich_hen R1, tao_viec R1, sua_viec R1, dung_viec R1"),
    ("tep", "tep_tim R0, tep_doc R0, anh_doc R0, tep_ghi R1, tep_bo_thung_rac R1, excel_tao R1, word_tao R1, "
           "tep_xoa_han R3"),
    ("may", "lenh_may R3"),
    ("github", "git_commit R1, git_day_nhanh R2, git_gop_chinh R3"),
    ("web", "web_tim R0, web_doc R0"),
    ("trinh_duyet", "trinh_duyet_mo R0, trinh_duyet_bam R3"),
    ("zalo", "zalo_tim R0, zalo_doc_tin R0, zalo_gui_tin R3, zalo_gui_tep R3"),
    ("oa", "oa_doc_hop_thu R0, oa_tra_loi R3"),
    ("messenger", "messenger_doc_tin R0, messenger_tra_loi R3"),
    ("fanpage", "fb_doc_binh_luan R0, fb_dang_bai R3, fb_tra_loi_binh_luan R3"),
    ("gmail", "gmail_tim R0, gmail_doc R0, gmail_bo_thung_rac R2, gmail_gui R3"),
    ("lich", "lich_xem R0, lich_tao R2, lich_doi R2, lich_huy R2"),
    ("drive", "drive_tim R0, drive_doc R0, drive_tai_len R2, drive_bo_thung_rac R2, drive_xoa_han R3"),
    ("sheets", "sheets_doc R0, sheets_ghi R2"),
    ("pos", "pos_doanh_thu R0, pos_ton_kho R0, pos_tim_khach R0, pos_xem_don R0, pos_tao_don R2, pos_doi_gia R2, "
           "pos_huy_don R3, pos_hoan_tien R3, pos_giam_gia_don R3, pos_tao_ma_giam_gia R3"),
    ("myspa", "myspa_dich_vu R0, myspa_xem_lich R0, myspa_tim_khach R0, myspa_dat_lich R2, myspa_doi_lich R2, "
           "myspa_huy_lich R2"),
    ("ads", "ads_xem R0, ads_tat R2, ads_doi_ngan_sach R3"),
    ("ketoan", "ketoan_xuat R0, ketoan_nhap R2"),
    ("thue", "thue_tai_hoa_don_mua_vao R0"),
) for ten, cap in (x.split() for x in cac.split(", "))})

# Lược đồ tham số: một `ThamSo` viết theo JSON Schema, chỉ dùng mấy khoá dưới đây.
LuocDo = Annotated[object, Dau("tham_so"), "LuocDo"]
KHOA_LUOC_DO = ("type", "properties", "required", "enum", "items", "description", "additionalProperties")

_TEN = re.compile(r"[a-z][a-z0-9_]{0,47}")


def chuan_hoa_ten_goc(ten_goc: str) -> str:
    """Chữ hoa thành chữ thường; ký tự ngoài chữ thường, số, gạch dưới thành gạch dưới; gộp gạch dưới liền nhau;
    bỏ gạch dưới ở hai đầu."""
    return re.sub(r"_+", "_", re.sub(r"[^a-z0-9_]", "_", ten_goc.lower())).strip("_")


def ten_hop_le(ten) -> bool:
    """Hai dạng tên hợp lệ. Dạng một: tên trong hằng `TEN_CONG_CU`. Dạng hai, công cụ cài thêm:
    `<ket_noi>__<tên gốc đã chuẩn hoá>`, đúng một chỗ có hai gạch dưới liền nhau, cả tên nhiều nhất 48 chữ."""
    if type(ten) is not str or not _TEN.fullmatch(ten):
        return False
    if "__" not in ten:
        return ten in TEN_CONG_CU
    truoc, _, sau = ten.partition("__")
    return "__" not in sau and bool(_TEN.fullmatch(truoc)) and bool(sau) and chuan_hoa_ten_goc(sau) == sau


def ten_cai_them(ket_noi: str, ten_goc: str) -> str:
    """Tên dạng hai của công cụ cài thêm qua Zero Library hay MCP tự viết. Quá 48 chữ hay tên gốc chuẩn hoá ra
    rỗng thì từ chối, không cắt bớt."""
    if type(ket_noi) is not str or type(ten_goc) is not str or not _TEN.fullmatch(ket_noi):
        raise TuChoi("ten: kết nối phải là tên máy đọc, tên gốc phải là chữ")
    ten = f"{ket_noi}__{chuan_hoa_ten_goc(ten_goc)}"
    if len(ten) > DAI_TEN or not ten_hop_le(ten):
        raise TuChoi(f"ten: {ten!r} không đúng luật tên (dài quá {DAI_TEN} chữ, hoặc tên gốc chuẩn hoá ra rỗng)")
    return ten


def hanh_dong_cua(ten_cong_cu) -> str | None:
    """Hành động của một công cụ trong hằng; trống là công cụ ngoài bảng (đọc ở hồ sơ `cong_cu`, không có là lạ)."""
    return HANH_DONG_CUA_CONG_CU.get(ten_cong_cu) if type(ten_cong_cu) is str else None


def hanh_dong_la(hanh_dong) -> bool:
    """Hành động ngoài hằng `HANH_DONG`: coi như nguy hiểm nhất, theo dòng `DONG_CUA_HANH_DONG_LA`, cấp R3."""
    return type(hanh_dong) is not str or hanh_dong not in HANH_DONG


def ma_mot_lan(viec: str, lan_chay: str | None, buoc: int, nguoi_nhan: str | None) -> str:
    """SHA-256 của mã việc, mã lần chạy, số bước, người nhận, nối bằng dấu xuống dòng. Cổng tự tính, model không đưa.
    Luôn đủ bốn phần theo thứ tự đó; phần không có (không lần chạy, không người nhận) là chữ rỗng, dấu nối vẫn giữ.
    Phần nào có dấu xuống dòng bên trong thì từ chối, để hai bộ bốn phần khác nhau không ra cùng một chuỗi (bản sửa
    4)."""
    phan = (viec, lan_chay or "", str(buoc), nguoi_nhan or "")
    if any("\n" in p or "\r" in p for p in phan):
        raise TuChoi("ma_mot_lan: mã việc, lần chạy, người nhận không được có dấu xuống dòng bên trong")
    return hashlib.sha256("\n".join(phan).encode("utf-8")).hexdigest()


def chuan_hoa_pham_vi(pham_vi: str) -> str:
    """Chuẩn hoá phạm vi trước khi so với `PHAM_VI_CAM`: bỏ khoảng trắng hai đầu, về chữ thường, bỏ gạch chéo ở cuối."""
    return pham_vi.strip().lower().rstrip("/")


_PHAM_VI_CAM_CHUAN = frozenset(chuan_hoa_pham_vi(p) for p in PHAM_VI_CAM)


def loi_luoc_do(gt, duong: str = "luoc_do_tham_so") -> list[str]:
    """Chỗ sai của một lược đồ: chỉ dùng `KHOA_LUOC_DO`, và `additionalProperties` chỉ được là sai."""
    if not isinstance(gt, dict):
        return [f"{duong}: lược đồ phải là một đối tượng JSON Schema"]
    loi = [f"{duong}.{k}: khoá ngoài phần JSON Schema được dùng" for k in gt if k not in KHOA_LUOC_DO]
    if gt.get("additionalProperties", False) is not False:
        loi.append(f"{duong}.additionalProperties: chỉ được là sai")
    can = gt.get("required", ())
    if not (isinstance(can, (list, tuple)) and all(type(x) is str for x in can)):
        loi.append(f"{duong}.required: phải là danh sách tên")
    if "enum" in gt and not isinstance(gt["enum"], (list, tuple)):
        loi.append(f"{duong}.enum: phải là danh sách")
    if "properties" in gt:
        if not isinstance(gt["properties"], dict):
            loi.append(f"{duong}.properties: phải là đối tượng")
        else:
            for k, v in gt["properties"].items():
                loi.extend(loi_luoc_do(v, f"{duong}.properties.{k}"))
    if "items" in gt:
        loi.extend(loi_luoc_do(gt["items"], f"{duong}.items"))
    return loi


@dataclass(frozen=True, kw_only=True)
class ChayOHang(GiaTri):
    """Phiếu kiểm riêng của ứng dụng chạy trên máy chủ hãng (câu 205); anh bấm duyệt từng ứng dụng."""

    TEN = "ChayOHang"

    dieu_khoan: Chu  # địa chỉ trang điều khoản đã đọc
    du_lieu_di_dau: Chu
    huan_luyen: chon("da_tat", "khong_tat_duoc", "chua_ro")
    nguoi_duyet: ma("nguoi")  # phải là người có la_chu
    giu_ma: Chu | None = None  # hãng giữ mã đăng nhập nào
    pham_vi: ds1(Chu) | None = None  # phạm vi đã xin; có phạm vi trong `PHAM_VI_CAM` thì từ chối cả hồ sơ

    def luat(self):
        loi = ["giu_ma, pham_vi: có cả hai hoặc không có"] if (self.giu_ma is None) != (self.pham_vi is None) else []
        for p in self.pham_vi or ():
            chuan = chuan_hoa_pham_vi(p)
            if not chuan:
                loi.append("pham_vi: có phạm vi chuẩn hoá xong thành rỗng")
            elif chuan in _PHAM_VI_CAM_CHUAN:
                loi.append(f"pham_vi: {chuan} là phạm vi xoá hẳn thư (PHAM_VI_CAM), ứng dụng không vào kho")
        return loi


@dataclass(frozen=True, kw_only=True)
class CongCu(BanGhi):
    """Hồ sơ một công cụ. Công cụ không có hồ sơ là công cụ lạ: coi như xoa_han."""

    TEN = "cong_cu"
    CO_CHE = "M6"
    BAN = BAN
    KHO = "he_thong"

    ten: Ten  # một trong hai dạng tên hợp lệ, xem `ten_hop_le`
    lam_gi: Chu
    khi_nao_khong_dung: Chu  # bắt buộc với mọi công cụ (T2.15)
    cap: chon(CAP_CONG_CU)
    luoc_do_tham_so: LuocDo
    ket_noi: Ten | None = None  # tên ứng dụng; trống là công cụ của chính Zero
    ten_goc: Chu | None = None  # tên công cụ ở máy chủ MCP của kết nối; trống với công cụ Zero tự viết
    kiem_lai_bang: Ten | None = None  # tên một công cụ R0 cùng ket_noi, để đọc lại
    tinh_tien: DungSai  # mỗi lần gọi có tốn tiền của hãng hay không
    hanh_dong: chon(HANH_DONG)  # tên hành động in trên thẻ (the.lam_gi)
    o_nguoi_nhan: Ten | None = None  # tên tham số là người nhận; the.voi_ai và ma_mot_lan đọc từ đây
    o_so_tien: Ten | None = None  # tên tham số là số tiền; có mà không đọc ra số nguyên thì co_tien là khong_doc_duoc
    van_tay_mo_ta: VanTay
    dong_bang: ds1(chon(DONG_BANG))  # các dòng của bảng quyền mà công cụ có thể rơi vào
    chay_o_hang: ChayOHang | None = None

    def luat(self):
        loi = loi_luoc_do(self.luoc_do_tham_so)
        if not ten_hop_le(self.ten):
            loi.append("ten: ngoài luật tên, phải là tên trong TEN_CONG_CU hoặc <ket_noi>__<tên gốc đã chuẩn hoá>")
        elif "__" in self.ten:
            if self.ket_noi is None:
                loi.append("ket_noi: bắt buộc với công cụ cài thêm")
            if self.ten_goc is None:
                loi.append("ten_goc: bắt buộc với công cụ cài thêm")
            if None not in (self.ket_noi, self.ten_goc) and \
                    self.ten != f"{self.ket_noi}__{chuan_hoa_ten_goc(self.ten_goc)}":
                loi.append("ten: phải bằng ket_noi, hai gạch dưới, ten_goc đã chuẩn hoá")
        elif self.hanh_dong != HANH_DONG_CUA_CONG_CU[self.ten]:
            loi.append(f"hanh_dong: công cụ {self.ten} mang hành động {HANH_DONG_CUA_CONG_CU[self.ten]} theo bảng")
        return loi


@dataclass(frozen=True, kw_only=True)
class LanGoi(BanGhi):
    """Một lời gọi công cụ. Lượt trò chuyện cũng là một việc, nên `viec` luôn có. Luật hong, chua_ro: đầu tệp."""

    TEN = "lan_goi"
    CO_CHE = "M6"
    BAN = BAN
    KHO = "bo_nao"

    viec: ma("viec")
    buoc: So  # cùng bộ đếm với buoc.thu_tu
    cong_cu: Ten
    tham_so: ThamSo
    ma_mot_lan: VanTay  # Cổng tự tính bằng `ma_mot_lan`, model không đưa
    trang_thai: chon(TRANG_THAI_LAN_GOI)
    ly_do: chon(LY_DO_CONG) | None = None  # bắt buộc khi bi_chan
    bien_nhan: Chu | None = None  # bắt buộc khi xong với công cụ cấp R2, R3 (kho kiểm với bảng cong_cu)
    ket_qua_dai: kieu_con_tro("tep") | None = None  # trỏ vào ket_qua_dai\, đường dẫn tương đối từ gốc đó
    nguon: Ten  # tên kết nối đã trả kết quả; zero với công cụ của chính Zero

    def luat(self):
        loi = []
        if self.trang_thai == "bi_chan" and self.ly_do is None:
            loi.append("ly_do: bắt buộc khi trang_thai là bi_chan")
        if self.ket_qua_dai is not None and loi_duong_dan_trong(self.ket_qua_dai.ma):
            loi.append(f"ket_qua_dai: chỉ nhận gốc ket_qua_dai, {loi_duong_dan_trong(self.ket_qua_dai.ma)}")
        return loi


@dataclass(frozen=True, kw_only=True)
class Khoa(BanGhi):
    TEN = "khoa"
    CO_CHE = "M6"
    BAN = BAN
    KHO = "khoa"

    ket_noi: Ten  # tên ứng dụng, hoặc tên hãng model, kênh
    bo_nao: ma("bo_nao") | None = None  # trống là khoá của cả hệ thống
    chu_tai_khoan: ma("nguoi") | None = None  # khoá của tài khoản nào, khớp muc_ung_dung.chu_tai_khoan
    ban_ma_hoa: Chu  # base64; chỉ hàm của M6 mở được

    def luat(self):
        try:
            base64.b64decode(self.ban_ma_hoa, validate=True)
        except (binascii.Error, ValueError):
            return ["ban_ma_hoa: phải là base64"]
        return []


@dataclass(frozen=True, kw_only=True)
class LuotGoi(GiaTri):
    """Cổng dựng từ mã dùng một lần của lượt; model không đưa được."""

    TEN = "LuotGoi"

    nguoi: NguCanhNguoi
    viec: ma("viec")
    lan_chay: ma("lan_chay") | None = None
    buoc: So
    y_dinh: YDinh
    luc: Gio


@dataclass(frozen=True, kw_only=True)
class KetQuaGoi(GiaTri):
    TEN = "KetQuaGoi"

    trang_thai: chon(TRANG_THAI_KET_QUA)
    ly_do: chon(LY_DO_CONG) | None = None  # bắt buộc khi bi_chan
    ket_qua: Chu0  # luôn dưới 50.000 chữ
    con_tiep: DungSai  # phần còn lại nằm ở ket_qua_dai
    nguon: Ten
    bien_nhan: Chu | None = None
    lan_goi: ma("lan_goi")
    the: ma("the") | None = None  # bắt buộc khi cho_the

    def luat(self):
        loi = []
        if self.trang_thai == "bi_chan" and self.ly_do is None:
            loi.append("ly_do: bắt buộc khi trang_thai là bi_chan")
        if self.trang_thai == "cho_the" and self.the is None:
            loi.append("the: bắt buộc khi trang_thai là cho_the")
        if len(self.ket_qua) >= TRAN_KET_QUA:
            loi.append(f"ket_qua: phải dưới {TRAN_KET_QUA} chữ, phần còn lại nằm ở ket_qua_dai")
        return loi


class CongCongCu(Protocol):
    """Giao diện của M6. Model chỉ đưa `ten`, `tham_so`; `luot` do Cổng dựng từ mã dùng một lần của lượt."""

    def goi(self, luot: LuotGoi, ten: str, tham_so) -> KetQuaGoi:
        ...

    def chay_sau_the(self, the: str, luc: int) -> KetQuaGoi:
        """Chạy lời gọi đang chờ của một thẻ đã được bấm đồng ý (bản sửa 4, câu 230). Không nhận tên công cụ hay tham
        số: Cổng chạy đúng `tham_so` đã ghi ở dòng `lan_goi` của thẻ. Lõi gọi ngay sau khi `bam` trả da_bam, và gọi lại
        lúc máy bật lại hay lúc nút dừng khẩn tắt. Mức tối thiểu, lát sau chỉ được thêm điều kiện:

        1. Sai khuôn là TuChoi, không gửi, không đổi gì: thẻ không ở da_bam; thẻ không có `lan_goi`, hoặc lời gọi đó
           không ở cho_the mà cũng chưa từng chạy. Thẻ đã ở da_bam, lời gọi còn ở cho_the mà `lan_goi.viec` khác
           `the.viec`, `the.lam_gi` khác hành động của `lan_goi.cong_cu` (công cụ ngoài bảng là xoa_han), hay vân tay
           tính lại bằng `van_tay_the(the, van_tay_cua(lan_goi.tham_so))` khác `the.van_tay`: bi_chan, lý do cua_quyen.
        2. Thẻ còn hạn: `luc` nhỏ hơn `the.han`. Quá hạn: bi_chan, lý do the_het_han.
        3. Việc chưa bị dừng: việc của thẻ không ở xong, hong, da_dung. Đã dừng: bi_chan, lý do viec_da_dung.
        4. Cửa quyền xét lại lúc chạy: gọi lại `kiem_quyen` với đúng người, công cụ, tham số, dấu ý định, việc của lời
           gọi và tình trạng lúc `luc`. Ra lam thì gửi. Ra the thì chỉ gửi khi thẻ đã bấm còn đủ cho quyết định mới
           (cùng `ai_bam`; quyết định mới đòi gõ mã thì thẻ đã bấm cũng là thẻ gõ mã; người đã bấm lúc đó vẫn bấm được
           thẻ), không mở thẻ thứ hai; thiếu một điều là bi_chan, lý do cua_quyen. Ra tu_choi lý do dung_khan thì chờ:
           lời gọi ở lại cho_the, thẻ ở lại da_bam, trả trạng thái cho_the kèm mã thẻ; nút tắt rồi xét lại từ đầu.
           Ra tu_choi lý do khác là quyền đã đổi: bi_chan, lý do cua_quyen.
        5. Đủ thì đi tiếp như một lần `goi`, giữ `ma_mot_lan` đã tính lúc mở thẻ. Gọi lại khi lời gọi không còn ở
           cho_the thì không gửi, trả kết quả cũ (xong: da_lam_roi; bi_chan: đúng lý do đã ghi; hong: kết quả cũ). Một
           thẻ chạy nhiều nhất một lần. Lời gọi của thẻ đã bấm sang bi_chan thì phải báo người đã bấm là đã duyệt nhưng
           chưa làm và vì sao: hợp đồng chỉ trả lý do, tin báo do lát 2.6 viết.
        """
        ...


KIEU = (CongCu, ChayOHang, LanGoi, Khoa, LuotGoi, KetQuaGoi)
