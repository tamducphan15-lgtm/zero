"""T1.3 và T1.31: ai mở xem được gì của ai, và lần mở nào cũng để lại một dòng vết.

Thành viên không xem được chat người khác; Quản lý của bộ não và anh xem được. Anh mở mọi nội dung công việc ở mọi bộ
não, không ai nhận tin báo từng lần. Email, lịch cá nhân: anh chỉ xem được khi chính người đó bật, tắt là mất ngay.
Việc của tôi, trí nhớ riêng: không ai khác mở được, kể cả anh."""

import pytest

from dung.phu import bai
from kiem_thu.p01.nguoi.conftest import T0, doc_tin_bao, doc_vet, gieo, ma, tai_may
from loi.hop_dong.chung import TuChoi
from loi.hop_dong.m1_nguoi import NguCanhNguoi

NHAN_3 = dict(lat="1.9", ma=[], cau=[2, 3, 11, 38], nguyen_ly=["C10.4", "C8.4"])
NHAN_3_247 = dict(lat="1.9", ma=[], cau=[2, 3, 11, 38, 247], nguyen_ly=["C10.4", "C8.4"])  # câu 247 làm rõ câu 38
NHAN_31 = dict(lat="1.9", ma=[], cau=[144, 52, 66, 70, 94], nguyen_ly=["C4.6", "P6"])


@pytest.fixture
def canh(thu):
    """Một bộ não có Quản lý, hai Thành viên, một Chỉ hỏi; bộ não hai có Quản lý riêng. `nc[ten]` là ngữ cảnh."""
    from loi.nguoi.xem import QuyenXem

    so = thu.so
    thu.hai = so.tao_bo_nao(thu.anh, "Bộ não hai", T0)
    thu.nguoi, thu.nc = {"anh": thu.chu}, {"anh": thu.anh}
    for ten, cap, bo_nao in (("ql", "quan_ly", thu.bo_nao), ("tv", "thanh_vien", thu.bo_nao),
                             ("tv2", "thanh_vien", thu.bo_nao), ("ch", "chi_hoi", thu.bo_nao),
                             ("ql_hai", "quan_ly", thu.hai)):
        thu.nguoi[ten] = gieo(thu, ten, cap, bo_nao=bo_nao)
        thu.nc[ten] = so.nhan_dien("telegram", tai_may(f"{ten}-telegram"), T0)
    thu.nc["khach"] = NguCanhNguoi(nguoi=ma("khach", 5), cap="khach", bo_nao=thu.bo_nao, cua="zalo_oa", tai_may=False,
                                   phien=ma("hoi_thoai", 5))
    thu.xem = QuyenXem(so.kho, so.so_vet)
    return thu


def _thu(canh, loai, cua_ai, bo_nao=None, **kw):
    from loi.nguoi.xem import ThuXem

    return ThuXem(loai=loai, bo_nao=bo_nao or canh.bo_nao, cua_ai=canh.nguoi[cua_ai], **kw)


def _vet_xem(canh):
    return [v for v in doc_vet(canh.so.so_vet) if v.loai == "xem"]


def _mo(canh, ai, thu_xem, luc=T0):
    """Đúng khi mở được; lần mở được phải thêm đúng một dòng vết loại xem mang tên người mở."""
    truoc = len(_vet_xem(canh))
    try:
        canh.xem.mo_xem(canh.nc[ai], thu_xem, luc)
    except TuChoi:
        assert len(_vet_xem(canh)) == truoc  # không mở thì không có dòng "đã xem"
        return False
    sau = _vet_xem(canh)
    assert len(sau) == truoc + 1 and sau[-1].nguoi.ma == canh.nc[ai].nguoi and sau[-1].cua == canh.nc[ai].cua
    assert thu_xem.cua_ai in sau[-1].noi_dung_da_che and thu_xem.loai in sau[-1].noi_dung_da_che
    return True


# ---------- T1.3 ----------


@bai("T1.3", **NHAN_3)
def test_thanh_vien_khong_xem_duoc_chat_nguoi_khac(canh):
    chat_tv = _thu(canh, "chat", "tv")
    assert _mo(canh, "tv", chat_tv)  # chat của ai người đó thấy
    for ai in ("tv2", "ch", "khach"):
        assert not _mo(canh, ai, chat_tv), ai
    assert not _mo(canh, "tv", _thu(canh, "chat", "ql"))  # cấp dưới không xem chat của Quản lý
    assert not _mo(canh, "tv", _thu(canh, "chat", "anh"))
    assert not _mo(canh, "khach", _thu(canh, "tep", "tv"))


@bai("T1.3", **NHAN_3_247)
def test_quan_ly_va_anh_xem_duoc_va_co_ghi_vet(canh):
    chat_tv = _thu(canh, "chat", "tv")
    assert _mo(canh, "ql", chat_tv) and _mo(canh, "anh", chat_tv)
    assert not _mo(canh, "ql_hai", chat_tv)  # Quản lý của bộ não khác: bộ não kín
    chat_hai = _thu(canh, "chat", "ql_hai", bo_nao=canh.hai)
    assert not _mo(canh, "ql", chat_hai) and _mo(canh, "anh", chat_hai)  # chỉ anh hỏi chéo được
    assert not _mo(canh, "ql", _thu(canh, "chat", "anh"))  # Quản lý không xem chat của anh
    nguoi_xem = [v.nguoi.ma for v in _vet_xem(canh)]
    assert nguoi_xem == [canh.nguoi["ql"], canh.nguoi["anh"], canh.nguoi["anh"]]
    assert canh.so.so_vet.kiem_chuoi() is None  # các dòng xem nằm trong chuỗi vết lành


@bai("T1.3", **NHAN_3)
def test_khong_co_duong_xem_nao_nam_ngoai_vet(canh):
    from loi.nguoi.xem import QuyenXem

    class VetHong:
        def ghi(self, dong, luc):
            raise RuntimeError("sổ vết không ghi được")

    hong = QuyenXem(canh.so.kho, VetHong())
    with pytest.raises(RuntimeError):  # không ghi được vết thì không mở, kể cả anh
        hong.mo_xem(canh.nc["anh"], _thu(canh, "chat", "tv"), T0)
    for sai in (None, object()):
        with pytest.raises(TuChoi):
            QuyenXem(canh.so.kho, sai)
    for khong_phai_nguoi in (None, "anh", canh.nguoi["anh"], {"cap": "chu"}):
        with pytest.raises(TuChoi):
            canh.xem.mo_xem(khong_phai_nguoi, _thu(canh, "chat", "tv"), T0)
    with pytest.raises(TuChoi):  # loại thứ không biết thì không mở
        canh.xem.mo_xem(canh.nc["anh"], _thu(canh, "thu_la", "tv"), T0)
    cong_khai = [t for t in dir(QuyenXem) if not t.startswith("_")]
    assert sorted(cong_khai) == ["cho_chu_xem", "dat_cho_chu_xem", "mo_xem"]  # đúng một đường mở xem


# ---------- T1.31 ----------


@bai("T1.31", **NHAN_31)
def test_anh_mo_duoc_noi_dung_cong_viec_o_moi_bo_nao_khong_ai_nhan_tin_bao(canh):
    for loai in ("chat", "viec", "tep", "email", "lich", "du_an", "team"):
        assert _mo(canh, "anh", _thu(canh, loai, "tv")), loai
        assert _mo(canh, "anh", _thu(canh, loai, "ql_hai", bo_nao=canh.hai)), loai
    assert len(_vet_xem(canh)) == 14  # mỗi lần mở một dòng vết
    assert not doc_tin_bao(canh.so.so_vet)  # không ai nhận tin báo từng lần
    # email, lịch công ty: Quản lý của bộ não xem được, Thành viên khác thì không
    assert _mo(canh, "ql", _thu(canh, "email", "tv")) and not _mo(canh, "tv2", _thu(canh, "lich", "tv"))


@pytest.mark.parametrize("loai", ["email", "lich"])
@bai("T1.31", **NHAN_31)
def test_email_lich_ca_nhan_anh_chi_xem_duoc_khi_chinh_nguoi_do_bat(loai, canh):
    rieng = _thu(canh, loai, "tv", ca_nhan=True, ket_noi="hop_thu_tv")
    assert _mo(canh, "tv", rieng)  # chủ tài khoản
    assert not _mo(canh, "anh", rieng) and not _mo(canh, "ql", rieng)
    # người khác bật hộ không có nghĩa gì: mỗi người chỉ bật được cho kết nối của chính mình
    canh.xem.dat_cho_chu_xem(canh.nc["anh"], "hop_thu_tv", True, T0)
    canh.xem.dat_cho_chu_xem(canh.nc["ql"], "hop_thu_tv", True, T0)
    assert not _mo(canh, "anh", rieng)
    canh.xem.dat_cho_chu_xem(canh.nc["tv"], "hop_thu_tv", True, T0 + 1)
    assert canh.xem.cho_chu_xem(canh.nguoi["tv"], "hop_thu_tv") is True
    assert _mo(canh, "anh", rieng)  # bật là có hiệu lực ngay
    assert not _mo(canh, "ql", rieng) and not _mo(canh, "tv2", rieng)  # chỉ mở cho anh, không mở cho Quản lý
    assert not _mo(canh, "anh", _thu(canh, loai, "tv", ca_nhan=True, ket_noi="hop_thu_khac"))  # bật từng kết nối
    canh.xem.dat_cho_chu_xem(canh.nc["tv"], "hop_thu_tv", False, T0 + 2)
    assert not _mo(canh, "anh", rieng)  # tắt là mất ngay
    with pytest.raises(TuChoi):
        canh.xem.dat_cho_chu_xem(canh.nc["khach"], "hop_thu_tv", True, T0)
    loai_vet = [v.loai for v in doc_vet(canh.so.so_vet)]
    assert loai_vet.count("doi_cai_dat") >= 4  # lần bật, tắt nào cũng có vết


@pytest.mark.parametrize("loai", ["viec_cua_toi", "tri_nho_rieng"])
@bai("T1.31", **NHAN_31)
def test_viec_cua_toi_va_tri_nho_rieng_khong_ai_khac_mo_duoc(loai, canh):
    rieng = _thu(canh, loai, "tv")
    assert _mo(canh, "tv", rieng)
    canh.xem.dat_cho_chu_xem(canh.nc["tv"], "hop_thu_tv", True, T0)  # bật cho xem email không mở được phần riêng
    for ai in ("anh", "ql", "tv2", "ch", "ql_hai", "khach"):
        assert not _mo(canh, ai, rieng), ai
        assert not _mo(canh, ai, _thu(canh, loai, "tv", ca_nhan=True, ket_noi="hop_thu_tv")), ai
    assert _mo(canh, "anh", _thu(canh, loai, "anh")) and not _mo(canh, "ql", _thu(canh, loai, "anh"))


@pytest.mark.parametrize("loai", ["du_an", "team"])
@bai("T1.31", **NHAN_31)
def test_du_an_va_phong_team_mac_dinh_rieng_nguoi_tao_moi_ai_thi_nguoi_do_thay(loai, canh):
    rieng = _thu(canh, loai, "tv")
    assert _mo(canh, "tv", rieng) and _mo(canh, "anh", rieng)
    for ai in ("tv2", "ch", "ql", "ql_hai", "khach"):
        assert not _mo(canh, ai, rieng), ai
    da_moi = _thu(canh, loai, "tv", duoc_moi=(canh.nguoi["tv2"], canh.nguoi["ql_hai"]))
    assert _mo(canh, "tv2", da_moi) and not _mo(canh, "ch", da_moi)
    assert not _mo(canh, "ql_hai", da_moi)  # được mời nhưng đang ở bộ não khác: bộ não vẫn kín
