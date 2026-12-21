"""Lát 1.10, phiên 1.10b: bảng khai đường (bước 1; bài T1.9).

Mỗi thư mục `may_chu\\duong\\<phần>\\` có `duong.py` khai từng đường kèm `ai_duoc_vao`. Thiếu khai thì máy chủ không
khởi động: không ứng dụng nào được dựng, không cổng nào được mở. Thư mục phần trong bài là thư mục bịa ở `tmp_path`."""

import pytest

from dung.phu import bai

# NHÃN TẠM của phiên 1.10b, giống hệt phiên 1.10a (xem bàn giao 1.10a, 1.10b): chỉ một bài mang nhãn lát 1.10 là bảng
# phủ coi lát 1.10 đã tới và tầng ghi đỏ cho tới khi đủ T1.2, T1.9, T1.25, T1.26 (phiên 1.10d). Nhãn thật của tệp này:
# T1.9, lat 1.10, cau 251, nguyen_ly P8. Phiên 1.10d đổi dòng dưới và mã bài ở từng dòng `@bai`.
NHAN = dict(lat="1.6", ma=["30.20"], cau=[219], nguyen_ly=["P6", "C8.3"])

DAU = "from starlette.requests import Request\nfrom may_chu.khung.khai import Duong\n\n\n" \
      "async def xem(request: Request):\n    return {'cong': request.state.cong}\n\n\n"


def _phan(thu_muc, ten: str, bang: str | None):
    (thu_muc / ten).mkdir(parents=True)
    if bang is not None:
        (thu_muc / ten / "duong.py").write_text(DAU + bang + "\n", encoding="utf-8")
    return thu_muc


@bai("T1.36", **NHAN)
def test_phan_khai_du_thi_duong_cua_no_tu_co_o_dung_cong_da_khai(tmp_path):
    from starlette.testclient import TestClient

    from may_chu.khung.khai import gom_bang
    from may_chu.khung.ung_dung import Khung, dung_hai_ung_dung

    goc = _phan(tmp_path / "duong", "thu", "DUONG = [Duong('GET', '/thu/xem', xem, ai_duoc_vao='ai_cung_duoc'),\n"
                "         Duong('GET', '/thu/chi-ngoai', xem, ai_duoc_vao='ai_cung_duoc', cong=('ngoai',))]")
    bang = gom_bang(goc)
    assert "thu" in bang and "_khung" in bang, "khung cũng khai đường của chính nó trong cùng bảng"
    ung = dung_hai_ung_dung(Khung(None, None), bang)
    tm = TestClient(ung["tai_may"], base_url="http://127.0.0.1:45001")
    ng = TestClient(ung["ngoai"], base_url="http://127.0.0.1:45002")
    assert tm.get("/thu/xem").json() == {"cong": "tai_may"} and ng.get("/thu/xem").json() == {"cong": "ngoai"}
    assert ng.get("/thu/chi-ngoai").status_code == 200 and tm.get("/thu/chi-ngoai").status_code == 404


@bai("T1.36", **NHAN)
@pytest.mark.parametrize("bang", [
    "DUONG = [Duong('GET', '/thu/xem', xem)]",  # không khai ai được vào
    "DUONG = [Duong('GET', '/thu/xem', xem, ai_duoc_vao=None)]",
    "DUONG = [Duong('GET', '/thu/xem', xem, ai_duoc_vao='')]",
    "DUONG = [Duong('GET', '/thu/xem', xem, ai_duoc_vao='ai_do')]",  # tên lạ
    "DUONG = [Duong('GET', '/thu/xem', xem, ai_duoc_vao=('chu', 'ai_do'))]",
    "DUONG = [Duong('GET', '/thu/xem', xem, ai_duoc_vao=('ai_cung_duoc', 'chu'))]",  # ai cũng được thì không kèm ai
    "DUONG = [Duong('GET', '/thu/xem', xem, ai_duoc_vao='chu', cong=('cong_la',))]",
    "DUONG = [Duong('LAY', '/thu/xem', xem, ai_duoc_vao='chu')]",
    "DUONG = [Duong('GET', 'thu/xem', xem, ai_duoc_vao='chu')]",
    "DUONG = [Duong('GET', '/thu/xem', xem, ai_duoc_vao='chu'), Duong('GET', '/thu/xem', xem, ai_duoc_vao='chu')]",
    "DUONG = [Duong('GET', '/song', xem, ai_duoc_vao='ai_cung_duoc')]",  # trùng đường của khung
    "DUONG = [{'duong_dan': '/thu/xem'}]",
    "BANG_KHAC = []",  # tệp có mà không có bảng DUONG
    None,  # thư mục phần không có duong.py
])
def test_duong_khong_khai_ai_duoc_vao_hay_khai_sai_thi_bang_khai_bi_tu_choi(tmp_path, bang):
    from may_chu.khung.hai_cong import HaiCong
    from may_chu.khung.khai import ThieuKhai, gom_bang
    from loi.may_chu.khoi_dong import DungKhoiDong

    goc = _phan(tmp_path / "duong", "thu", bang)
    with pytest.raises(ThieuKhai) as e:
        gom_bang(goc)
    assert "phần thu" in str(e.value) and "duong.py" in str(e.value)
    with pytest.raises(DungKhoiDong):
        HaiCong(None, None, cong=(0, 0), thu_muc_duong=goc)


@bai("T1.36", **NHAN)
@pytest.mark.parametrize("bang", ["DUONG = [Duong('GET', '/thu/xem', xem)]", None])
def test_duong_khong_khai_ai_duoc_vao_thi_lenh_chay_dung_voi_loi_ro_khong_mo_cong_nao(tmp_path, bang, may):
    from loi.may_chu import khoi_dong

    goc = _phan(tmp_path / "duong", "thu", bang)
    may.cai()
    loi_in, da_mo = [], []
    assert khoi_dong.chay(may.goc, may.chia, in_ra=loi_in.append, cong=(0, 0), thu_muc_duong=goc,
                          da_mo=da_mo.append) == 2
    assert da_mo == [] and any("ZERO KHÔNG KHỞI ĐỘNG" in d and "ai_duoc_vao" in d and "phần thu" in d for d in loi_in)


@bai("T1.36", **NHAN)
def test_duong_gan_thang_vao_ung_dung_ma_khong_qua_bang_khai_thi_bi_bat(tmp_path):
    from may_chu.khung.khai import ThieuKhai, gom_bang, kiem_du_khai
    from may_chu.khung.ung_dung import Khung, dung_hai_ung_dung

    bang = gom_bang(tmp_path / "chua-co-thu-muc-duong")
    assert list(bang) == ["_khung"], "chưa phần nào có đường: chỉ có đường của khung"
    ung = dung_hai_ung_dung(Khung(None, None), bang)
    kiem_du_khai(ung["ngoai"], "ngoai", bang)

    async def lau(): return {}

    ung["ngoai"].add_api_route("/lau", lau, methods=["GET"])
    with pytest.raises(ThieuKhai):
        kiem_du_khai(ung["ngoai"], "ngoai", bang)
    kiem_du_khai(ung["tai_may"], "tai_may", bang)


@bai("T1.36", **NHAN)
def test_duong_cho_nguoi_co_cap_ma_chua_co_cua_vao_thi_tra_cau_chua_mo(tmp_path):
    """Cửa vào là phần của phiên 1.10c. Tới lúc đó đường đòi một cấp người không mở cho ai, kể cả tại máy có dấu."""
    from starlette.testclient import TestClient

    from may_chu.khung.khai import gom_bang
    from may_chu.khung.ung_dung import CAU_CHUA_MO, Khung, dung_hai_ung_dung

    goc = _phan(tmp_path / "duong", "thu", "DUONG = [Duong('GET', '/thu/xem', xem, ai_duoc_vao=('chu', 'quan_ly'))]")
    bang = gom_bang(goc)
    khach = TestClient(dung_hai_ung_dung(Khung(None, None), bang)["ngoai"], base_url="http://127.0.0.1:45002")
    tl = khach.get("/thu/xem")
    assert tl.status_code == 403 and tl.json()["detail"] == CAU_CHUA_MO
    da_hoi = []

    async def cua_vao(ket_noi, duong):
        da_hoi.append((duong.duong_dan, duong.ai_duoc_vao))

    khach = TestClient(dung_hai_ung_dung(Khung(None, None, cua_vao=cua_vao), bang)["ngoai"],
                       base_url="http://127.0.0.1:45002")
    assert khach.get("/thu/xem").status_code == 200 and da_hoi == [("/thu/xem", ("chu", "quan_ly"))]
