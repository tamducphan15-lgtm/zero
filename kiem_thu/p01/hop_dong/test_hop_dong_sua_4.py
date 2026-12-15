"""T1.21: các điểm của bản sửa thiết kế số 4 ở hợp đồng M1 tới M4 (phiên nối 1.3c): `YeuCauViec.cac_muc` (V1),
khuôn có `luc_bo` (V7), `RaNgoai.tep` khi đưa cả bộ não (V8), tiền tố của `Ai` loại chuyen_gia kiểm ở chính kiểu
`Ai` (V5), dấu kiểu đính kèm được rỗng (W1), con trỏ loại viec (W7), kiểu của `BoNoi.chay_mot_luot` (V3), hai hàm
`doc_the`, `quet_han` của giao diện `TheHoi`."""

import dataclasses
import inspect
from dataclasses import dataclass, replace
from typing import Annotated, get_args, get_origin, get_type_hints

from dung.phu import bai
from loi.hop_dong import chung, m5_ngu_canh, m6_cong_cu
from mau_hop_dong import (KIEU, LUC, M2, M3, M4, NGAY, RA_KHOA, RA_LINK, RA_XUAT, THE, TIEN, TINH_TRANG, bc, bo_trong,
                          ct, dau, goi_y, hai_dau, hop_le, ma, mau, thay, tu_choi)

N = dict(lat="1.3", ma=[], nguyen_ly=["P5"])
CG_DUNG = chung.Ai(loai="chuyen_gia", ma=ma("chuyen_gia"))
CG_SAI = chung.Ai(loai="chuyen_gia", ma=ma("luat"))
KHUON_CAU_LOI = "chuyen_gia phải mang mã chuyen_gia_ và 26 chữ ULID"


@dataclass(frozen=True, kw_only=True)
class TinThu(chung.GiaTri):
    """Kiểu thử mang trường đính kèm được rỗng, như `tin.dinh_kem` của M5 sẽ khai ở phiên 1.4b."""

    TEN = "TinThu"

    dinh_kem: chung.DinhKem0


def tham(ham) -> list[str]:
    return list(inspect.signature(ham).parameters)[1:]


def cac_dau(h):
    """Mọi dấu kiểu gốc của một trường, kể cả dấu của phần tử trong danh sách."""
    h = bo_trong(h)
    if get_origin(h) is Annotated:
        yield dau(h)
        if dau(h).ten in ("ds", "ds1"):
            yield from cac_dau(get_args(get_args(h)[0])[0])


def nen_cua(h):
    """Kiểu nền của một trường, đã bỏ dấu được trống và lớp danh sách."""
    h = bo_trong(h)
    if get_origin(h) is Annotated:
        nen = get_args(h)[0]
        return nen_cua(get_args(nen)[0]) if dau(h).ten in ("ds", "ds1") else nen
    return h


# V1: trường danh sách mục của YeuCauViec tên là cac_muc; muc vẫn là mức của việc.

@bai("T1.21", cau=[48], **N)
def test_tao_viec_thieu_danh_sach_muc_bi_tu_choi():
    yc = mau("YeuCauViec")
    hai_dau(yc, "cac_muc: thiếu trường", cac_muc=None)
    tho = chung.gui(yc)
    del tho["cac_muc"]
    assert "cac_muc: thiếu trường" in tu_choi(chung.nhan, M4.YeuCauViec, tho)
    assert "cac_muc" not in {f.name for f in dataclasses.fields(M4.Viec)}  # dòng viec không mang danh sách mục
    assert chung.dau_cua(M4.YeuCauViec, "cac_muc").ten == "ds1"


@bai("T1.21", cau=[48], **N)
def test_cac_muc_rong_bi_tu_choi():
    hai_dau("YeuCauViec", "cac_muc", cac_muc=())
    hai_dau("YeuCauViec", "cac_muc", cac_muc="Lấy số bán")  # chữ trần không đứng thay danh sách


@bai("T1.21", cau=[48], **N)
def test_cac_muc_co_phan_tu_la_chu_rong_bi_tu_choi():
    for sai in ("", "   ", "\n"):
        hai_dau("YeuCauViec", "cac_muc[1]", cac_muc=("Lấy số bán", sai))
    hai_dau("YeuCauViec", "cac_muc[0]", cac_muc=(7,))


@bai("T1.21", cau=[48], **N)
def test_yeu_cau_viec_du_ca_muc_va_cac_muc_thi_nhan():
    yc = hop_le(mau("YeuCauViec", muc="de_xuat", cac_muc=("Lấy số bán", "Soạn bảng", "Gửi anh xem")))
    assert yc.muc == "de_xuat" and yc.cac_muc == ("Lấy số bán", "Soạn bảng", "Gửi anh xem")
    assert chung.dau_cua(M4.YeuCauViec, "muc").tham == chung.MUC  # muc vẫn là mức của việc
    hop_le(replace(yc, cac_muc=("Một mục",)))


# V7: khuôn có luc_bo là hết hiệu lực, không xét gì thêm.

@bai("T1.21", cau=[48], **N)
def test_khuon_co_luc_bo_la_het_hieu_luc():
    def tt(luc, co_tien="khong_co", **kw):
        return replace(TINH_TRANG, luc=luc, co_tien=co_tien, **kw)
    k = mau("khuon", het_han=LUC + NGAY, toi_da_lan=TIEN, toi_da_thang=TIEN,
            da_dung_thang=chung.Tien(so=0, loai_tien="VND"))
    assert M2.khuon_con_hieu_luc(k, tt(LUC)) == (True, ())
    assert M2.khuon_con_hieu_luc(k, tt(LUC, "doc_duoc", so_tien=TIEN)) == (True, ())
    da_bo = hop_le(thay(k, luc_bo=k.luc_duyet))  # bỏ ngay lúc duyệt vẫn là đã bỏ
    for tinh_trang in (tt(LUC), tt(LUC, "doc_duoc", so_tien=TIEN), tt(LUC + 90 * NGAY)):
        con, thieu = M2.khuon_con_hieu_luc(da_bo, tinh_trang)
        assert con is False and len(thieu) == 1 and thieu[0].startswith("luc_bo")  # không xét gì thêm
    tu_do = thay(da_bo, o_trong=(M2.OTrong(ten="loi_nhan", kieu="chu_tu_do", lay_tu="zalo_doc_tin"),))
    assert M2.khuon_con_hieu_luc(tu_do, tt(LUC))[1] == M2.khuon_con_hieu_luc(da_bo, tt(LUC))[1]


@bai("T1.21", cau=[48], **N)
def test_khuon_co_luc_bo_truoc_luc_duyet_bi_tu_choi():
    k = mau("khuon")
    hai_dau(k, "luc_bo", luc_bo=k.luc_duyet - 1)
    hai_dau(k, "luc_bo", luc_bo=0)
    hop_le(thay(k, luc_bo=k.luc_duyet))
    hop_le(thay(k, luc_bo=k.luc_duyet + NGAY))


# V8: đưa cả bộ não ra ngoài thì RaNgoai.tep phải trống.

@bai("T1.21", cau=[48], **N)
def test_ra_ngoai_ca_bo_nao_ma_co_tep_bi_tu_choi():
    for ra in (RA_KHOA, RA_XUAT):
        hop_le(ra)
        hai_dau(replace(ra, tep=ct("tep")), "tep: phải trống khi cai_gi là bo_nao")
    hop_le(RA_LINK)
    hop_le(replace(RA_LINK, cai_gi="thu_muc"))


# V5: tiền tố mã của Ai kiểm một chỗ ở chính kiểu Ai, cho mọi trường mang Ai.

@bai("T1.21", cau=[48], **N)
def test_ai_loai_chuyen_gia_sai_tien_to_bi_tu_choi_o_chinh_kieu_ai():
    hop_le(CG_DUNG)
    for sai in (ma("luat"), ma("ban_luu"), ma("nguoi"), "chuyen_gia_1", "chị Lan"):
        hai_dau(replace(CG_DUNG, ma=sai), "ma: " + KHUON_CAU_LOI)
    hai_dau(replace(CG_DUNG, ma=None), "ma: bắt buộc")
    # bốn loại kia giữ đúng khuôn câu báo lỗi cũ
    assert "ma: nguoi phải mang mã nguoi_ và 26 chữ ULID" in tu_choi(chung.kiem, chung.Ai(loai="nguoi", ma=ma("khach")))
    assert "ma: team phải mang mã hoi_thoai_ và 26 chữ ULID" in tu_choi(chung.kiem, chung.Ai(loai="team", ma=ma("team")))


@bai("T1.21", cau=[48], **N)
def test_nguoi_lam_cua_viec_va_muc_quy_trinh_cung_duoc_kiem_tien_to():
    hop_le(mau("viec", nguoi_lam=CG_DUNG))
    hop_le(mau("YeuCauViec", nguoi_lam=CG_DUNG))
    hop_le(mau("MucQuyTrinh", nguoi_lam=CG_DUNG))
    for ten in ("viec", "YeuCauViec", "MucQuyTrinh"):
        hai_dau(ten, "nguoi_lam.ma: " + KHUON_CAU_LOI, nguoi_lam=CG_SAI)
    qt = mau("QuyTrinh")
    hai_dau(qt, KHUON_CAU_LOI, muc=(replace(qt.muc[0], nguoi_lam=CG_SAI),))


# W1: dấu kiểu đính kèm được rỗng, cho tin.dinh_kem; the.dinh_kem vẫn là ds1.

@bai("T1.21", cau=[48], **N)
def test_dau_kieu_dinh_kem_duoc_rong_nhan_danh_sach_rong():
    assert hop_le(TinThu(dinh_kem=())).dinh_kem == ()
    assert chung.dau_cua(TinThu, "dinh_kem").ten == "dinh_kem0"
    assert chung.loi_dinh_kem((), duoc_rong=True) == [] and chung.kiem_dinh_kem((), duoc_rong=True) == ()
    hai_dau(TinThu(dinh_kem=None), "dinh_kem: thiếu trường")  # được rỗng, nhưng vẫn bắt buộc
    assert "dinh_kem: thiếu trường" in tu_choi(chung.nhan, TinThu, {})


@bai("T1.21", cau=[48], **N)
def test_dau_kieu_dinh_kem_duoc_rong_nhan_ca_hai_dang_va_cung_phep_kiem():
    hop_le(TinThu(dinh_kem=(ct("tep", "dr_02", ung_dung="drive"),)))  # dạng hai: đối tượng của ứng dụng đã nối
    hop_le(TinThu(dinh_kem=(ct("tep"), ct("tep", "dr_02", ung_dung="drive"))))
    for sai in ((ct("tin"),), ("bao-cao.xlsx",), "bao-cao.xlsx", (ct("tep", "..\\x"),), (ct("tep", "C:\\x"),),
                (ct("tep", "/x"),), (ct("viec"),)):
        hai_dau(TinThu(dinh_kem=sai), "dinh_kem")
        assert chung.loi_dinh_kem(sai, duoc_rong=True) == chung.loi_dinh_kem(sai)  # phần tử qua cùng một phép kiểm


@bai("T1.21", cau=[48], **N)
def test_dinh_kem_cua_the_rong_van_bi_tu_choi():
    hai_dau(THE, "dinh_kem: danh sách phải có ít nhất một phần tử", dinh_kem=())
    hai_dau("YeuCauThe", "dinh_kem", dinh_kem=())
    assert chung.dau_cua(M3.The, "dinh_kem").ten == "dinh_kem" and chung.loi_dinh_kem(()) and chung.loi_dinh_kem([])
    tu_choi(chung.kiem_dinh_kem, ())
    hop_le(thay(THE, dinh_kem=None))  # thẻ không có tệp thì để trống


# W7: LOAI_CON_TRO thêm viec; ở M1 tới M4 không trường nào nhận.

@bai("T1.21", cau=[48], **N)
def test_con_tro_loai_viec_khong_duoc_nhan_o_truong_nao_cua_M1_toi_M4():
    assert chung.LOAI_CON_TRO[-1] == "viec" and len(chung.LOAI_CON_TRO) == 11
    hop_le(ct("viec"))
    hai_dau(ct("viec"), "ma", ma=ma("muc_viec"))  # con trỏ tới bản ghi mang mã của đúng bảng đó
    assert "viec" not in chung.LOAI_BANG_CHUNG
    hai_dau(bc(), "loai", loai="viec", ma=ma("viec"))
    b = mau("buoc")
    for loai in ("model", "cong_cu", "kiem", "the"):
        hai_dau(b, "vao: bước", loai=loai, vao=ct("viec"))
        hai_dau(b, "ra: bước", loai=loai, ra=(ct("viec"),))
    hai_dau("muc_viec", "doi_tuong", doi_tuong=ct("viec"))
    hai_dau(THE, "doc_thay_o_dau", ai_khoi_y="doc_thay", doc_thay_o_dau=ct("viec"))
    hai_dau(THE, "dinh_kem", dinh_kem=(ct("viec"),))
    hai_dau(replace(RA_LINK, tep=ct("viec")), "tep")
    tran = set()  # trường ConTro không ghi loại: chỉ vào, ra của bước, đã có luật theo loại bước
    for kieu in KIEU:
        for f in dataclasses.fields(kieu):
            h = goi_y(kieu)[f.name]
            cac = list(cac_dau(h))
            for d in cac:
                assert d.ten != "con_tro" or "viec" not in d.tham, (kieu.TEN, f.name)
            if nen_cua(h) is chung.ConTro and not any(d.ten in ("con_tro", "dinh_kem", "dinh_kem0") for d in cac):
                tran.add((kieu.TEN, f.name))
    assert tran == {("buoc", "vao"), ("buoc", "ra")}


# V3: chay_mot_luot của BoNoi khai đúng kiểu của M5, M6, không để object.

@bai("T1.21", cau=[48], **N)
def test_bo_noi_chay_mot_luot_khai_dung_kieu_cua_M5_va_M6():
    ham = M4.BoNoi.chay_mot_luot
    assert tham(ham) == ["ngu_canh", "cong_cu", "ngan_sach", "luot"]
    tho = inspect.signature(ham).parameters
    assert tho["ngu_canh"].annotation == "NguCanh" and tho["luot"].annotation == "LuotGoi"  # tên trong nháy
    gy = get_type_hints(ham, localns={"NguCanh": m5_ngu_canh.NguCanh, "LuotGoi": m6_cong_cu.LuotGoi})
    assert gy["ngu_canh"] is m5_ngu_canh.NguCanh and m5_ngu_canh.NguCanh.TEN == "ngu_canh"
    assert gy["luot"] is m6_cong_cu.LuotGoi and gy["ngan_sach"] is M4.NganSach and gy["return"] is M4.KetQuaLuot
    assert object not in gy.values()
    assert not hasattr(M4, "NguCanh") and not hasattr(M4, "LuotGoi")  # không nhập thẳng: m7 nhập m4, m5 trong hàm


# Mục 5.1: giao diện TheHoi thêm doc_the, quet_han.

@bai("T1.21", cau=[48], **N)
def test_giao_dien_the_hoi_co_doc_the_dung_ten_tham_so():
    assert tham(M3.TheHoi.doc_the) == ["nguoi", "the"]  # đọc, không đổi gì: không nhận giờ
    gy = get_type_hints(M3.TheHoi.doc_the)
    assert gy["nguoi"] is M3.NguCanhNguoi and gy["the"] is str and gy["return"] is M3.The
    loi_chu = " ".join(M3.TheHoi.doc_the.__doc__.split())
    for chu in ("ai_bam", "nguoi_giao", "Quản lý", "la_chu", "chinh_ho", "chinh_khach", "TuChoi"):
        assert chu in loi_chu, chu  # luật "Ai đọc được một thẻ" khai ngay ở hàm
    loi_bam = " ".join(M3.TheHoi.bam.__doc__.split())
    for chu in AI_BAM_CO_LUAT:
        assert chu in loi_bam, chu  # luật "ai_bam nghĩa là ai" khai ngay ở hàm bấm


@bai("T1.21", cau=[203], **N)
def test_giao_dien_the_hoi_co_quet_han_dung_ten_tham_so():
    assert tham(M3.TheHoi.quet_han) == ["luc"]
    luc = inspect.signature(M3.TheHoi.quet_han).parameters["luc"]
    assert luc.default is inspect.Parameter.empty and luc.annotation is int
    assert get_type_hints(M3.TheHoi.quet_han)["return"] == tuple[M3.The, ...]
    ham = {t for t, h in vars(M3.TheHoi).items() if inspect.isfunction(h) and not t.startswith("_")}
    assert ham == {"mo_the", "bam", "doc_the", "quet_han"}


AI_BAM_CO_LUAT = chung.AI_BAM + ("la_chu", "truc_kenh", "khong_du_quyen")
