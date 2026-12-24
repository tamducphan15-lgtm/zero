"""Đăng nhập vào ứng dụng qua trang của hãng (hãng giả ở `hang_gia`), nhiều tài khoản một dịch vụ."""
import hang_gia
import httpx
import pytest
from hang_gia import bam, dang_nhap, doc, noi

from zero import kho


@pytest.fixture(scope="module")
def hang():
    hg, may, _ = hang_gia.mo()
    yield hg
    may.should_exit = True


@pytest.fixture(autouse=True)
def _don(tam):
    yield
    for k in tam.goi("GET", "/api/ket-noi"):
        tam.goi("DELETE", f"/api/ket-noi/{k['ma']}")


def _so(tam) -> str:
    return tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]


def test_dan_mot_dia_chi_roi_dang_nhap_la_dung_duoc(tam, hang):
    k = tam.goi("POST", "/api/ket-noi", dan_vao=hang.goc + "/shop/mcp", ten="Shop")
    assert (k["trang_thai"], k["dang_nhap"]["can_ma"]) == ("dang_nhap", False) and "đăng nhập" in k["loi"]
    assert "Đã nối Shop" in dang_nhap(tam, k)
    k = doc(tam, k["ma"])
    assert k["trang_thai"] == "tot" and [c["ten"] for c in k["cong_cu"]] == ["doanh_thu", "tao_don", "xoa_don"] and k["goi_luc"] is None
    assert "Quận 1: doanh thu 111 triệu" in tam.hoi('goi mcp__shop__doanh_thu {"ngay": "hôm nay"}')["chu"]
    k = doc(tam, k["ma"])
    assert k["goi_luc"] and k["goi_loi"] is None
    cac = [*hang.token, *hang.moi]
    for tep in kho.goc.rglob("*"):  # token không nằm trần ở đâu: sổ, nhật ký, cấu hình của lượt
        assert not tep.is_file() or not any(t.encode() in tep.read_bytes() for t in cac), tep


def test_tu_choi_thi_noi_ro_va_dang_nhap_lai_duoc(tam, hang):
    k = tam.goi("POST", "/api/ket-noi", dan_vao=hang.goc + "/shop/mcp", ten="Shop")
    url = tam.goi("POST", f"/api/ket-noi/{k['ma']}/dang-nhap")["url"]
    assert "từ chối" in bam(url, "tu-choi").text
    assert doc(tam, k["ma"])["trang_thai"] == "dang_nhap" and "từ chối" in doc(tam, k["ma"])["loi"]
    assert "đã cũ" in bam(url, "Quận 1").text  # địa chỉ của lần trước không dùng lại được
    assert "Đã nối" in dang_nhap(tam, k)


def test_doi_tai_khoan_giua_chung_thi_tai_khoan_cu_van_dung(tam, hang):
    k = noi(tam, hang, "Shop")
    url = tam.goi("POST", f"/api/ket-noi/{k['ma']}/dang-nhap")["url"]
    assert doc(tam, k["ma"])["dang_nhap"]["dang_cho"] and "111 triệu" in tam.hoi("goi mcp__shop__doanh_thu {}")["chu"]
    assert "vẫn dùng tài khoản cũ" in bam(url, "tu-choi").text
    k = doc(tam, k["ma"])
    assert k["trang_thai"] == "tot" and not k["dang_nhap"]["dang_cho"]
    dang_nhap(tam, k, "Quận 7")
    assert "777 triệu" in tam.hoi("goi mcp__shop__doanh_thu {}")["chu"]


def test_nguoi_la_goi_dia_chi_quay_ve_thi_khong_duoc_gi(tam, hang, dia_chi):
    k = noi(tam, hang, "Shop")
    for state in ("", "x", f"{_so(tam)}.{k['ma']}.doan-bua", "..khong.co.bo"):
        assert "đã cũ" in httpx.get(dia_chi + "/api/ket-noi/dang-nhap/ve", params={"state": state, "code": "x"}).text
    la = tam.goi("POST", "/api/ket-noi", dan_vao=hang.goc + "/iss-la/mcp")  # câu trả lời mang tên một nơi đăng nhập khác
    hang.dong.clear()
    assert "không phải từ đúng nơi" in dang_nhap(tam, la) and hang.dong == []  # mã đăng nhập không được đem đổi


def test_token_het_han_thi_tu_lam_moi_bi_thu_hoi_thi_bao(tam, hang):
    hang.han = 1  # ngắn hơn mức làm mới sớm: lời gọi nào cũng phải làm mới trước
    k = noi(tam, hang, "Shop")
    hang.han, hang.dong[:] = 3600, []
    assert "111 triệu" in tam.hoi("goi mcp__shop__doanh_thu {}")["chu"] and hang.dong == ["refresh_token"]
    hang.thu_hoi(ca_moi=False)  # token chết sớm hơn hạn ghi: bị từ chối thì làm mới rồi gọi lại
    assert "111 triệu" in tam.hoi("goi mcp__shop__doanh_thu {}")["chu"]
    hang.thu_hoi()
    tin = tam.hoi("goi mcp__shop__doanh_thu {}")
    assert "hết hạn hoặc bị thu hồi" in tin["chu"] and tin["mang"]["ung_dung"] == [{"ma": k["ma"]}]
    assert doc(tam, k["ma"])["trang_thai"] == "dang_nhap"
    assert "noi_ung_dung" in tam.hoi("loi dan")["chu"].split("Shop: đang không dùng được")[1][:300]
    dang_nhap(tam, k)
    assert "111 triệu" in tam.hoi("goi mcp__shop__doanh_thu {}")["chu"]


def test_hang_khong_cho_token_lam_moi_thi_het_han_la_dang_nhap_lai(tam, hang):
    hang.han = 1
    k = tam.goi("POST", "/api/ket-noi", dan_vao=hang.goc + "/khong-moi/mcp")
    chu = dang_nhap(tam, k)
    hang.han = 3600
    assert "hết hạn" in chu and doc(tam, k["ma"])["trang_thai"] == "dang_nhap"


def test_viec_can_them_quyen_thi_xin_them_luc_dang_nhap_lai(tam, hang):
    k = noi(tam, hang, "Shop")
    assert "cần thêm quyền" in tam.hoi('goi mcp__shop__tao_don {"khach": "Lan"}', bam=True)["chu"]
    url = tam.goi("POST", f"/api/ket-noi/{k['ma']}/dang-nhap")["url"]
    assert set(httpx.URL(url).params["scope"].split()) == {"doc", "ghi"}
    bam(url, "Quận 1")
    assert "đã chạy tao_don" in tam.hoi('goi mcp__shop__tao_don {"khach": "Lan"}', bam=True)["chu"]


@pytest.mark.parametrize("h,bi_mat", [("khong-dang-ky", ""), ("bi-mat", "bi-mat-khach-9876")])
def test_hang_khong_cho_tu_dang_ky_thi_dan_client_id(tam, hang, h, bi_mat):
    k = tam.goi("POST", "/api/ket-noi", dan_vao=f"{hang.goc}/{h}/mcp")
    assert k["dang_nhap"]["can_ma"] and k["dang_nhap"]["ve"].endswith("/api/ket-noi/dang-nhap/ve")
    loi = tam.goi("POST", f"/api/ket-noi/{k['ma']}/dang-nhap", 400)
    assert "chưa cho Zero tự đăng ký" in loi["loi"] and k["dang_nhap"]["ve"] in loi["cach_sua"]
    assert "Đã nối" in dang_nhap(tam, k, client_id="ma-tu-tao", client_secret=bi_mat)


def test_hai_tai_khoan_mot_dich_vu(tam, hang):
    mot = noi(tam, hang, "Shop quận 1")
    assert tam.goi("POST", f"/api/ket-noi/{mot['ma']}/tai-khoan", 409, ten="shop Quận 1")
    hai = tam.goi("POST", f"/api/ket-noi/{mot['ma']}/tai-khoan", ten="Shop quận 7")
    assert hai["trang_thai"] == "dang_nhap" and hai["ma"] != mot["ma"]
    dang_nhap(tam, hai, "Quận 7")
    assert "111 triệu" in tam.hoi("goi mcp__shop-quan-1__doanh_thu {}")["chu"] and "777 triệu" in tam.hoi("goi mcp__shop-quan-7__doanh_thu {}")["chu"]
    dan = tam.hoi("loi dan")["chu"]
    assert "Shop quận 1, Shop quận 7 là 2 tài khoản riêng của cùng một dịch vụ" in dan and "hoi_lai" in dan
    tam.goi("PATCH", f"/api/ket-noi/{mot['ma']}", bat=False)
    dan = tam.hoi("loi dan")["chu"]
    assert "mcp__shop-quan-1__" not in dan and "mcp__shop-quan-7__" in dan and "tài khoản riêng" not in dan
    assert tam.goi("PATCH", f"/api/ket-noi/{hai['ma']}", ten="Shop Thủ Đức")["ten"] == "Shop Thủ Đức"
    tam.goi("DELETE", f"/api/ket-noi/{mot['ma']}")
    assert "777 triệu" in tam.hoi("goi mcp__shop-thu-duc__doanh_thu {}")["chu"]


def test_moi_bo_nao_kin(tam, nhi, hang):
    k = noi(tam, hang, "Shop")
    assert nhi.goi("GET", "/api/ket-noi") == [] and "mcp__shop__" not in nhi.hoi("loi dan")["chu"]
    for cach, duong, than in (("POST", "/dang-nhap", {}), ("POST", "/tai-khoan", {"ten": "x"}), ("PATCH", "", {"ten": "x"}), ("POST", "/thu", {})):
        nhi.goi(cach, f"/api/ket-noi/{k['ma']}{duong}", 404, **than)
