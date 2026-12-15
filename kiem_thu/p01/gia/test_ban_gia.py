"""T1.15, phần một: tám bản giả (và ngăn giả) đều qua bộ bài hợp đồng; mỗi bản giả không quá 60 dòng, đủ hàm của
giao diện, đúng tên tham số."""

import inspect

import pytest

from bo_bai_hop_dong import BO_BAI, GIAO_DIEN
from dung.phu import bai

CA = [pytest.param(co_che, ca, id=f"{co_che}:{ca.__name__}") for co_che, cac_ca in BO_BAI.items() for ca in cac_ca]
TRAN_DONG = 60


def _the_gioi():
    from loi.hop_dong.gia.the_gioi import tao_the_gioi
    return tao_the_gioi()


def _ban_gia():
    tg = _the_gioi()
    return {"M1": tg.so_nguoi, "M2": tg.cua_quyen, "M3": tg.the_hoi, "M4": tg.so_viec, "M5": tg.ban_ngu_canh,
            "M6": tg.cong, "M7": tg.bo_kiem, "M8": tg.so_vet, "NGAN": tg.ngan}


@bai("T1.15", lat="1.5", ma=[], cau=[48, 82, 105], nguyen_ly=["P8", "C10.2"])
def test_bo_bai_co_du_tam_co_che():
    assert set(BO_BAI) == {"M1", "M2", "M3", "M4", "M5", "M6", "M7", "M8", "NGAN"}
    assert all(len(BO_BAI[f"M{i}"]) >= 3 for i in range(1, 9))


@pytest.mark.parametrize("co_che, ca", CA)
@bai("T1.15", lat="1.5", ma=[], cau=[48, 82, 105], nguyen_ly=["P8", "C10.2"])
def test_ban_gia_qua_bo_bai_hop_dong(co_che, ca):
    ca(_the_gioi)


@pytest.mark.parametrize("co_che", sorted(GIAO_DIEN))
@bai("T1.15", lat="1.5", ma=[], cau=[48, 82, 105], nguyen_ly=["P8", "C10.2"])
def test_ban_gia_du_ham_dung_tham_so_cua_giao_dien(co_che):
    gia = _ban_gia()[co_che]
    cac_ham = [t for t, h in vars(GIAO_DIEN[co_che]).items() if inspect.isfunction(h) and not t.startswith("_")]
    assert cac_ham
    for ten in cac_ham:
        can = list(inspect.signature(getattr(GIAO_DIEN[co_che], ten)).parameters)[1:]
        co = list(inspect.signature(getattr(gia, ten)).parameters)
        assert co == can, f"{co_che}.{ten}: tham số {co}, hợp đồng ghi {can}"


@pytest.mark.parametrize("co_che", sorted(GIAO_DIEN))
@bai("T1.15", lat="1.5", ma=[], cau=[48, 82, 105], nguyen_ly=["P8", "C10.2"])
def test_moi_ban_gia_khong_qua_60_dong(co_che):
    lop = type(_ban_gia()[co_che])
    assert lop.__module__.startswith("loi.hop_dong.gia.")
    dong = inspect.getsource(lop).rstrip().splitlines()
    assert len(dong) <= TRAN_DONG, f"{lop.__name__}: {len(dong)} dòng, trần {TRAN_DONG}"
    assert max(len(d) for d in inspect.getsource(inspect.getmodule(lop)).splitlines()) <= 120


@bai("T1.15", lat="1.5", ma=[], cau=[48, 82, 105], nguyen_ly=["P8", "C10.2"])
def test_ho_so_cua_the_gioi_gia_lay_cap_va_ket_noi_tu_hang_cua_m6():
    from loi.hop_dong.gia.the_gioi import HO_SO
    from loi.hop_dong.m2_quyen import DONG_BANG
    from loi.hop_dong.m6_cong_cu import HANH_DONG_CUA_CONG_CU, HAT_GIONG_CONG_CU
    for ten, (cap, dong, ket_noi, _) in HO_SO.items():
        ket_noi_that, cap_that = HAT_GIONG_CONG_CU[ten]
        assert (cap, ket_noi) == (cap_that, ket_noi_that or "zero"), ten
        assert dong in DONG_BANG and ten in HANH_DONG_CUA_CONG_CU
    assert HO_SO["zalo_gui_tin"][0] == HO_SO["gmail_gui"][0] == "R3"
    assert {HO_SO[t][2] for t in ("tep_doc", "tep_ghi", "tep_xoa_han")} == {"tep"}


CAU_229_231 = sorted(ca.__name__ for ca in BO_BAI["M3"] if "_ai_bam_" in ca.__name__ or "_doc_the_" in ca.__name__)
CAU_230 = sorted(ca.__name__ for ca in BO_BAI["M6"] if "_chay_sau_the_" in ca.__name__)
THEO_TEN = {ca.__name__: ca for cac_ca in BO_BAI.values() for ca in cac_ca}


@pytest.mark.parametrize("ten", CAU_229_231)
@bai("T1.15", lat="1.5", ma=[], cau=[48, 82, 105, 229, 231], nguyen_ly=["P8", "C10.2"])
def test_ban_gia_ai_bam_ai_doc_the_theo_cau_229_231(ten):
    assert len(CAU_229_231) >= 6
    THEO_TEN[ten](_the_gioi)


@pytest.mark.parametrize("ten", CAU_230)
@bai("T1.15", lat="1.5", ma=[], cau=[48, 82, 105, 230], nguyen_ly=["P8", "C10.2"])
def test_ban_gia_chay_sau_the_theo_cau_230(ten):
    assert len(CAU_230) >= 6
    THEO_TEN[ten](_the_gioi)


@bai("T1.15", lat="1.5", ma=[], cau=[48, 82, 105], nguyen_ly=["P8", "C10.2"])
def test_thay_mot_co_che_bang_ban_khac_thi_bo_bai_van_chay_duoc():
    """Đường mà phần sau dùng: thay một cơ chế bằng bản của mình, bảy cơ chế kia vẫn là bản giả."""
    from loi.hop_dong.gia.m8_vet import SoVetGia
    from loi.hop_dong.gia.the_gioi import tao_the_gioi

    class SoVetKhac(SoVetGia):
        pass

    tao = lambda: tao_the_gioi(so_vet=lambda tg: SoVetKhac(tg.ma))  # noqa: E731
    assert type(tao().so_vet) is SoVetKhac
    for ca in BO_BAI["M8"] + BO_BAI["M4"]:
        ca(tao)
