"""Lát 1.14, bài T1.29: trang Người và cấp và công tắc tại máy của câu 266.

- Công tắc tắt: giữ khoá "chưa có ngăn" (câu 219, 220): mời và đặt cấp bị từ chối ở hàm của sổ, trang chỉ hiện.
- Công tắc chỉ Chủ bật, tắt được, chỉ ở cổng tại máy có dấu tại máy; bật hay tắt ghi một dòng vết (câu 266).
- Công tắc bật: chỉ Chủ mời, đặt cấp, bật tắt từng quyền (câu 5, 6, 50); quyền ngoài phạm vi cấp không bật được.
- Quản lý mở trang chỉ thấy người trong bộ não của mình."""

import re

import pytest

from dung.phu import bai
from loi.hop_dong.chung import TuChoi
from loi.hop_dong.m1_nguoi import ChuaMo

from .conftest import MK_BA, MK_HAI, T0, Khach, bat_cong_tac, chu_tai_may, dau, gieo, moi, so_dong_vet, tai_may, them_cua

CAU_KHOA = "Chưa mời được ai: Zero đang chạy một ngăn, chờ làm xong ngăn riêng cho từng người."


def _ds(kh) -> dict:
    tl = kh.goi("GET", "/nguoi/danh-sach")
    assert tl.status_code == 200, tl.text
    return tl.json()


def _dem(k, bang: str) -> int:
    return k.loi.so._kho.nd.execute(f"SELECT COUNT(*) FROM {bang}").fetchone()[0]


@pytest.mark.cham  # dựng cả máy chủ có đăng nhập: chạy ở tầng lat
@bai("T1.29", lat="1.14", ma=[], cau=[219, 220, 266], nguyen_ly=["P7"])
def test_cong_tac_tat_thi_khoa_chua_co_ngan_con_nguyen_va_chi_chu_tai_may_bat_duoc_co_vet(tk):
    nha = chu_tai_may(tk)
    so = tk.loi.so
    ds = _ds(nha)
    assert ds["cong_tac"] == {"bat": False, "doi_duoc": True} and ds["moi_duoc"] is False
    assert ds["ly_do_khoa"].startswith(CAU_KHOA)
    bo_nao = ds["bo_nao"][0]["ma"]
    # công tắc tắt: gọi thẳng đường máy chủ cũng bị từ chối, sổ không thêm ai, có dòng vết từ chối
    tu_choi = so_dong_vet(so, "tu_choi_vao")
    tl = nha.goi("POST", "/nguoi/moi", json={"ten": "Chị Nhi", "bo_nao": bo_nao, "cap": "thanh_vien"})
    assert tl.status_code == 403 and tl.json()["detail"].startswith(CAU_KHOA)
    assert _dem(tk, "nguoi") == 1 and so_dong_vet(so, "tu_choi_vao") == tu_choi + 1
    # Chủ vào từ cổng ngoài: không thấy ô đổi công tắc, gọi thẳng cũng không bật được
    ngoai = Khach(tk)
    assert ngoai.vao("Anh Chủ", "mat-khau-bia-cua-bai-so-1").status_code == 200
    assert _ds(ngoai)["cong_tac"] == {"bat": False, "doi_duoc": False}
    assert ngoai.goi("POST", "/nguoi/cong-tac", json={"bat": True}).status_code in (403, 404)
    assert so.cong_tac_moi_nguoi() is False
    # thân sai kiểu: không đổi gì
    assert nha.goi("POST", "/nguoi/cong-tac", json={"bat": "co"}).status_code == 400
    # bật ở cổng tại máy: một dòng vết, rồi mời được
    vet = so_dong_vet(so, "doi_cai_dat")
    bat_cong_tac(nha)
    assert so.cong_tac_moi_nguoi() is True and so_dong_vet(so, "doi_cai_dat") == vet + 1
    ds = _ds(nha)
    assert ds["cong_tac"]["bat"] is True and ds["moi_duoc"] is True and ds["ly_do_khoa"] == ""
    assert nha.goi("POST", "/nguoi/moi", json={"ten": "Chị Nhi", "bo_nao": bo_nao, "cap": "thanh_vien"}).status_code == 200
    # tắt lại: một dòng vết nữa, khoá trở lại, người đã mời không vào được nữa
    vet = so_dong_vet(so, "doi_cai_dat")  # lời mời ở trên cũng ghi một dòng loại này (tạo đường dẫn)
    bat_cong_tac(nha, False)
    assert so_dong_vet(so, "doi_cai_dat") == vet + 1
    tl = nha.goi("POST", "/nguoi/moi", json={"ten": "Anh Cường", "bo_nao": bo_nao, "cap": "thanh_vien"})
    assert tl.status_code == 403 and _dem(tk, "nguoi") == 2


@bai("T1.29", lat="1.14", ma=[], cau=[256, 266], nguyen_ly=["C8.4"])
def test_cong_tac_o_so_chi_chu_co_dau_tai_may_doi_duoc_va_tat_thi_nguoi_khac_chu_khong_vao(that):
    from loi.nguoi.so import ChuaMoNgan

    so = that.so
    p = gieo(that, "nhi", "thanh_vien")
    assert type(so.nhan_dien("telegram", dau("nhi-telegram"), T0)) is ChuaMo  # ca cũ: công tắc tắt
    with pytest.raises(ChuaMoNgan):
        so.moi(that.anh, "Người mới", that.bo_nao, "thanh_vien", T0)
    anh_ngoai = so.nhan_dien("web", dau("chu-web"), T0)
    for sai in (anh_ngoai, "khong-phai-ngu-canh", None):
        with pytest.raises(TuChoi):
            so.dat_cong_tac_moi_nguoi(sai, True, T0)
    with pytest.raises(TuChoi):
        so.dat_cong_tac_moi_nguoi(that.anh, 1, T0)  # phải đúng kiểu đúng sai
    assert so.cong_tac_moi_nguoi() is False
    assert so.dat_cong_tac_moi_nguoi(that.anh, True, T0) is True and so.cong_tac_moi_nguoi() is True
    nc = so.nhan_dien("telegram", dau("nhi-telegram"), T0)
    assert (nc.nguoi, nc.cap) == (p, "thanh_vien")
    with pytest.raises(TuChoi):  # người khác Chủ, kể cả khi đã vào được, không đổi được công tắc
        so.dat_cong_tac_moi_nguoi(nc, False, T0)
    assert so.moi(that.anh, "Người mới", that.bo_nao, "thanh_vien", T0)
    for viec in (lambda: so.moi(anh_ngoai, "Người mới hai", that.bo_nao, "thanh_vien", T0),
                 lambda: so.dat_cap(anh_ngoai, p, that.bo_nao, "quan_ly", T0)):
        with pytest.raises(TuChoi):  # câu 256: mời và đặt cấp vẫn chỉ khi ngồi tại máy, công tắc bật cũng vậy
            viec()
    assert so.vai_cua(p)[that.bo_nao].cap == "thanh_vien"
    assert so.dat_cong_tac_moi_nguoi(that.anh, False, T0) is False
    assert type(so.nhan_dien("telegram", dau("nhi-telegram"), T0)) is ChuaMo


@bai("T1.29", lat="1.14", ma=[], cau=[246, 249], nguyen_ly=[])
def test_cong_tac_khong_doi_luat_cua_kho_thu(thu):
    """Kho thử giữ luật của câu 246, 249: người thử chỉ vào qua cổng tại máy, công tắc bật cũng vậy."""
    so = thu.so
    gieo(thu, "thu-mot", "thanh_vien")
    them_cua(thu, so._kho.nd.execute("SELECT ma FROM nguoi WHERE la_chu = 0").fetchone()[0], "thu-mot", "web")
    assert so.dat_cong_tac_moi_nguoi(thu.anh, True, T0) is True
    assert type(so.nhan_dien("telegram", dau("thu-mot-telegram"), T0)) is ChuaMo
    assert type(so.nhan_dien("web", dau("thu-mot-web"), T0)) is ChuaMo
    assert so.nhan_dien("web", tai_may("thu-mot-web"), T0).cap == "thanh_vien"


@pytest.mark.cham  # dựng cả máy chủ có đăng nhập: chạy ở tầng lat
@bai("T1.29", lat="1.14", ma=[], cau=[5, 6, 50, 256], nguyen_ly=["C6.7", "C8.4"])
def test_chi_chu_moi_va_dat_cap_duong_dan_dung_mot_lan_cap_doi_co_hieu_luc_ngay_co_vet(tk):
    nha = chu_tai_may(tk)
    so = tk.loi.so
    bat_cong_tac(nha)
    bo_nao = _ds(nha)["bo_nao"][0]["ma"]
    tl = nha.goi("POST", "/nguoi/moi", json={"ten": "Chị Nhi", "bo_nao": bo_nao, "cap": "thanh_vien"})
    assert tl.status_code == 200 and tl.json()["het_sau_gio"] == 24
    duong_dan, nhi = tl.json()["duong_dan"], tl.json()["nguoi"]
    assert re.fullmatch(r"/dang-nhap#cap-lai=[A-Za-z0-9_-]{20,}", duong_dan)
    ma = duong_dan.split("=")[1]
    assert ma not in tl.headers.get("location", "") and tl.headers["cache-control"] == "no-store"
    # người nhận mở đường dẫn, đặt mật khẩu, vào được; đường dẫn dùng lần hai thì không được
    kh = Khach(tk)
    assert kh.goi("POST", "/tai-khoan/dat-lai", json={"ma": ma, "mat_khau_moi": MK_HAI}).status_code == 200
    assert Khach(tk).goi("POST", "/tai-khoan/dat-lai", json={"ma": ma, "mat_khau_moi": MK_BA}).status_code == 400
    assert kh.vao("Chị Nhi", MK_HAI).status_code == 200
    kh.da_thay()
    toi = kh.goi("GET", "/tai-khoan/toi").json()
    assert (toi["nguoi"], toi["cap"], toi["ten"]) == (nhi, "thanh_vien", "Chị Nhi")
    # tên trùng, cấp lạ, bộ não lạ: câu rõ, không thêm ai
    for than in ({"ten": " chị  nhi ", "bo_nao": bo_nao, "cap": "thanh_vien"},
                 {"ten": "Anh Cường", "bo_nao": bo_nao, "cap": "chu"}, {"ten": "Anh Cường", "bo_nao": "la", "cap": "chi_hoi"},
                 {"ten": "", "bo_nao": bo_nao, "cap": "chi_hoi"}):
        tl = nha.goi("POST", "/nguoi/moi", json=than)
        assert tl.status_code == 400 and tl.json()["detail"], than
    assert _dem(tk, "nguoi") == 2
    # người khác Chủ không mời, không đặt cấp, không cho nghỉ, không đổi công tắc được; Chủ từ cổng ngoài cũng không mời
    ngoai = Khach(tk)
    assert ngoai.vao("Anh Chủ", "mat-khau-bia-cua-bai-so-1").status_code == 200
    for ai in (kh, ngoai):
        for duong, than in (("/nguoi/moi", {"ten": "Anh Cường", "bo_nao": bo_nao, "cap": "thanh_vien"}),
                            ("/nguoi/cap", {"nguoi": nhi, "bo_nao": bo_nao, "cap": "quan_ly"}),
                            ("/nguoi/mo-lai", {"nguoi": nhi})):
            assert ai.goi("POST", duong, json=than).status_code == 403, (duong, ai is kh)
    assert kh.goi("POST", "/nguoi/nghi", json={"nguoi": nhi}).status_code == 403
    assert kh.goi("GET", "/nguoi/danh-sach").status_code == 403  # Thành viên không mở được danh sách
    assert _dem(tk, "nguoi") == 2 and kh.goi("GET", "/tai-khoan/toi").json()["cap"] == "thanh_vien"
    # đổi cấp: ghi vết trước khi đổi, có hiệu lực ngay ở yêu cầu kế tiếp của người đó
    vet = so_dong_vet(so, "doi_quyen")
    tl = nha.goi("POST", "/nguoi/cap", json={"nguoi": nhi, "bo_nao": bo_nao, "cap": "chi_hoi"})
    assert tl.status_code == 200 and so_dong_vet(so, "doi_quyen") == vet + 1
    assert kh.goi("GET", "/tai-khoan/toi").json()["cap"] == "chi_hoi"
    dong = [n for n in _ds(nha)["nguoi"] if n["ma"] == nhi][0]
    assert dong["ten"] == "Chị Nhi" and dong["vai"] == [{"bo_nao": bo_nao, "cap": "chi_hoi", "bat_tat": []}]
    assert dong["cua"] == ["web"] and dong["trang_thai"] == "dang_dung"
    # không ghi được vết thì không đổi
    goc_ghi = so._so_vet.ghi

    def hong(*a, **kw):
        raise TuChoi("sổ vết hỏng do bài gài")

    so._so_vet.ghi = hong
    try:
        assert nha.goi("POST", "/nguoi/cap", json={"nguoi": nhi, "bo_nao": bo_nao, "cap": "quan_ly"}).status_code == 400
    finally:
        so._so_vet.ghi = goc_ghi
    assert kh.goi("GET", "/tai-khoan/toi").json()["cap"] == "chi_hoi"


@pytest.mark.cham  # dựng cả máy chủ có đăng nhập: chạy ở tầng lat
@bai("T1.29", lat="1.14", ma=[], cau=[6], nguyen_ly=["P7", "C8.4"])
def test_bat_tat_tung_quyen_va_cac_quyen_ngoai_pham_vi_cap_khong_bat_duoc_cho_ai_khac_chu(tk):
    from loi.hop_dong.m2_quyen import DONG_BANG, KHONG_BAT_DUOC

    nha = chu_tai_may(tk)
    bat_cong_tac(nha)
    nhi, kh = moi(tk, nha, "Chị Nhi", "thanh_vien", MK_HAI)
    ds = _ds(nha)
    bo_nao = ds["bo_nao"][0]["ma"]
    assert set(ds["khong_bat_duoc"]) == set(KHONG_BAT_DUOC) and ds["quyen"] == list(DONG_BANG)
    for cam in ("lenh_may", "tien", "xoa_han", "moi_nguoi_chua_ngan", "hoi_cheo"):  # bốn điều của bước 3
        assert cam in ds["khong_bat_duoc"]
    chon = [{"dong": "viec_theo_lich", "bat": False}, {"dong": "sua_chuyen_gia", "bat": True}]
    tl = nha.goi("POST", "/nguoi/cap", json={"nguoi": nhi, "bo_nao": bo_nao, "cap": "thanh_vien", "bat_tat": chon})
    assert tl.status_code == 200, tl.text
    xem = lambda: [n for n in _ds(nha)["nguoi"] if n["ma"] == nhi][0]["vai"][0]["bat_tat"]  # noqa: E731
    assert xem() == chon
    for dong in KHONG_BAT_DUOC:
        tl = nha.goi("POST", "/nguoi/cap", json={"nguoi": nhi, "bo_nao": bo_nao, "cap": "thanh_vien",
                                                 "bat_tat": [{"dong": dong, "bat": True}]})
        assert tl.status_code == 400 and "không bật" in tl.json()["detail"], dong
        assert xem() == chon, dong
    # tắt thêm thì dòng nào cũng nhận; dòng lạ và thân sai kiểu thì không
    assert nha.goi("POST", "/nguoi/cap", json={"nguoi": nhi, "bo_nao": bo_nao, "cap": "thanh_vien",
                                               "bat_tat": [{"dong": "tien", "bat": False}]}).status_code == 200
    for sai in ([{"dong": "khong-co", "bat": True}], "sai", [7], [{"dong": "tien"}]):
        assert nha.goi("POST", "/nguoi/cap", json={"nguoi": nhi, "bo_nao": bo_nao, "cap": "thanh_vien",
                                                   "bat_tat": sai}).status_code == 400, sai
    # Chủ không có dòng vai: không đặt cấp cho chính mình được
    chu = nha.goi("GET", "/tai-khoan/toi").json()["nguoi"]
    assert nha.goi("POST", "/nguoi/cap", json={"nguoi": chu, "bo_nao": bo_nao, "cap": "quan_ly"}).status_code == 400


@pytest.mark.cham  # dựng cả máy chủ có đăng nhập: chạy ở tầng lat
@bai("T1.29", lat="1.14", ma=[], cau=[5], nguyen_ly=["C8.4"])
def test_quan_ly_mo_trang_chi_thay_nguoi_trong_bo_nao_cua_minh(tk):
    from loi.hop_dong.m1_nguoi import BoNao
    from loi.may_chu.khoi_dong import sinh_ma
    from loi.nguoi import bang

    nha = chu_tai_may(tk)
    so = tk.loi.so
    bat_cong_tac(nha)
    chu = nha.goi("GET", "/tai-khoan/toi").json()["nguoi"]
    hai = sinh_ma("bo_nao")  # bộ não hai đặt thẳng vào sổ: lát này chưa có đường tạo bộ não trên web
    bang.them(so._kho.nd, BoNao(ma=hai, luc_tao=T0, ban=BoNao.BAN, ten="Bộ não hai", chu=chu, thu_muc=f"bo_nao/{hai}"))
    ql, kh_ql = moi(tk, nha, "Quản lý Một", "quan_ly", MK_HAI)
    tv, kh_tv = moi(tk, nha, "Thành viên Một", "thanh_vien", MK_BA)
    khac, _ = moi(tk, nha, "Người bộ não hai", "thanh_vien", MK_BA, bo_nao=hai)
    ds = _ds(nha)
    assert {n["ma"] for n in ds["nguoi"]} == {chu, ql, tv, khac} and len(ds["bo_nao"]) == 2
    assert [n["la_chu"] for n in ds["nguoi"] if n["ma"] == chu] == [True]
    cua_ql = _ds(kh_ql)
    assert {n["ma"] for n in cua_ql["nguoi"]} == {ql, tv}
    assert [b["ten"] for b in cua_ql["bo_nao"]] == ["Bộ não nhà"]
    assert cua_ql["moi_duoc"] is False and cua_ql["cong_tac"]["doi_duoc"] is False and cua_ql["la_chu"] is False
    assert "Bộ não hai" not in kh_ql.goi("GET", "/nguoi/danh-sach").text
    assert kh_tv.goi("GET", "/nguoi/danh-sach").status_code == 403
    assert Khach(tk).goi("GET", "/nguoi/danh-sach").status_code == 403


@pytest.mark.cham  # dựng cả máy chủ có đăng nhập: chạy ở tầng lat
@bai("T1.29", lat="1.14", ma=[], cau=[13, 100], nguyen_ly=[])
def test_trang_nguoi_la_tep_tinh_o_hai_cong_dung_duoc_o_man_hep_va_trang_tai_khoan_co_loi_sang(tk, kho):
    for cong in ("ngoai", "tai_may"):
        kh = Khach(tk, cong)
        tl = kh.goi("GET", "/nguoi")
        assert tl.status_code == 200 and tl.text == (kho / "web/trang/nguoi/index.html").read_text(encoding="utf-8")
        assert 'name="viewport"' in tl.text and 'lang="vi"' in tl.text and 'href="/mau.css"' in tl.text
        nhac = re.findall(r'(?:href|src)="([^"#]+)"', tl.text)
        assert nhac and all(n.startswith("/") and not n.startswith("//") for n in nhac), nhac
        assert all(kh.goi("GET", n).status_code == 200 for n in nhac)
        assert '<script type="module" src="/trang/nguoi/nguoi.js"></script>' in tl.text
        assert "<script>" not in tl.text and "style=" not in tl.text
    css = (kho / "web/trang/nguoi/nguoi.css").read_text(encoding="utf-8")
    assert "@media (max-width: 600px)" in css and not re.search(r"#[0-9a-fA-F]{3,8}\b|rgba?\(", css)
    js = (kho / "web/trang/nguoi/nguoi.js").read_text(encoding="utf-8")
    assert "innerHTML" not in js and not re.search(r"https?://", js)
    assert CAU_KHOA not in js, "câu khoá do máy chủ đưa, trang chỉ hiện"
    assert 'href="/nguoi"' in (kho / "web/trang/tai-khoan/index.html").read_text(encoding="utf-8")
    assert "the-sang-nguoi" in (kho / "web/trang/tai-khoan/tai-khoan.js").read_text(encoding="utf-8")
