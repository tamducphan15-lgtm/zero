"""Tin cho khách ở bộ não chạy trên thư mục trợ lý: qua cổng một lần, vào sổ kèm tên người bấm, phạm quy định có khoá thì không đi."""


import pytest
from playwright.sync_api import expect
from test_khach import ban, cuoc, doi, gui, hang, noi  # noqa: F401
from test_trang import p, trinh_duyet  # noqa: F401

from zero import chu_nha
from zero.loi import Loi
from zero.mang import khach, thu_muc


@pytest.fixture(scope="module")
def nao(tam) -> str:
    return tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]


@pytest.fixture(scope="module")
def tiem(tam, nao, hang):  # noqa: F811
    tam.ma = tam.goi("GET", "/api/toi")["nguoi"]["ma"]
    tam.goi("POST", "/api/tro-ly", nguoi=tam.ma, bat=True)
    tam.nha = thu_muc.cua(tam.ma)
    (tam.nha / "cong-viec/QUY-DINH.md").write_text('- Không hứa hoàn tiền. [khoá: cấm "hoàn tiền"]\n', "utf-8")
    tam.fb = noi(tam, "messenger", trang="101", token="EAA-dung", bi_mat_app="app-mat")
    yield tam
    tam.goi("POST", "/api/tro-ly", nguoi=tam.ma, bat=False)


def nhan(tiem, hang, ai: str, chu: str) -> dict:  # noqa: F811
    ban(tiem.fb, hang.tin_messenger(ai, chu))
    return doi(lambda: cuoc(tiem, chu))


def so(tiem) -> list[dict]:
    return chu_nha.cua(tiem.nha).viec_ra_ngoai()


def toi(hang, ai: str) -> list[str]:  # noqa: F811
    return [g["chu"] for g in hang.gui if g["toi"] == ai]


def test_bam_gui_thi_vao_so_ten_khach_kenh_va_ai_bam(tiem, hang):  # noqa: F811
    c = nhan(tiem, hang, "c1", "Ghế này còn không")
    tiem.goi("PATCH", f"/api/khach/ho-so/{c['ho_so']['ma']}", ten="Ngọc")
    gui(tiem, c, "Dạ còn ạ")
    assert toi(hang, "c1") == ["Dạ còn ạ"]
    v = doi(lambda: (x := so(tiem)[0]) and x["tinh_trang"] == "tra" and x)
    assert (v["ai"], v["vao"]) == ("Tâm", {"to": "Ngọc (Messenger và bình luận)", "kenh": "Messenger và bình luận", "body": "Dạ còn ạ", "files": []})
    d = tiem.goi("GET", "/api/da-gui")["ds"][0]
    assert d["khach"] and d["gui"] and d["ai"] == "Tâm" and d["nhan"] == ["Ngọc (Messenger và bình luận)"]


def test_hai_lan_tra_loi_y_het_cho_mot_khach_van_di_ca_hai(tiem, hang):  # noqa: F811
    c = nhan(tiem, hang, "c2", "Lấy giúp mình một cái")
    for i in range(2):
        gui(tiem, c, "Dạ vâng ạ")
        ban(tiem.fb, hang.tin_messenger("c2", f"Thêm cái nữa {i}"))
    assert toi(hang, "c2") == ["Dạ vâng ạ"] * 2


def test_pham_quy_dinh_co_khoa_thi_khong_gui_noi_ro_pham_gi_khach_van_doi(tiem, hang):  # noqa: F811
    c, truoc = nhan(tiem, hang, "c3", "Trả hàng được không"), len(so(tiem))
    r = tiem.goi("POST", f"/api/khach/cuoc/{c['ma']}/gui", 409, chu="Dạ em hoàn tiền cho mình ngay ạ")
    assert "Không hứa hoàn tiền" in r["loi"] and "[kho" not in r["loi"] and "Quy định" in r["cach_sua"]
    c = tiem.goi("GET", f"/api/khach/cuoc/{c['ma']}")
    assert toi(hang, "c3") == [] and c["ai"] == "cho" and len(c["tin"]) == 1 and len(so(tiem)) == truoc


def test_lop_canh_hong_thi_khong_gui_gi(tiem, hang, monkeypatch):  # noqa: F811
    c = nhan(tiem, hang, "c4", "Bàn này cao bao nhiêu")

    def hong(*_, **__):
        raise Loi("Lớp canh hỏng.")
    with monkeypatch.context() as m:
        m.setattr(chu_nha.ChuNha, "bao", hong)
        assert "đang hỏng" in tiem.goi("POST", f"/api/khach/cuoc/{c['ma']}/gui", 503, chu="Dạ 75 phân ạ")["loi"]
    assert toi(hang, "c4") == [] and len(tiem.goi("GET", f"/api/khach/cuoc/{c['ma']}")["tin"]) == 1


def test_kenh_bao_loi_thi_so_ghi_loi_nguoi_khac_bam_gui_lai_thi_so_ghi_ten_ho(tiem, nhi, nao, hang):  # noqa: F811
    ma_nhi = nhi.goi("GET", "/api/toi")["nguoi"]["ma"]
    tiem.goi("POST", f"/api/bo-nao/{nao}/nguoi", nguoi=ma_nhi, vao=True)
    nhi.http.headers["x-bo-nao"] = nao
    try:
        c = nhan(tiem, hang, "c5", "Giao thứ Bảy được không")
        hang.hong = {"code": 551, "message": "x"}
        assert gui(tiem, c, "Dạ được ạ")["trang_thai"] == "hong"
        assert doi(lambda: (x := so(tiem)[0]) and x["tinh_trang"] == "loi" and x)["ai"] == "Tâm"
        hang.hong = None
        tin = tiem.goi("GET", f"/api/khach/cuoc/{c['ma']}")["tin"][-1]
        assert nhi.goi("POST", f"/api/khach/tin/{tin['ma']}/gui-lai")["trang_thai"] == "xong" and toi(hang, "c5") == ["Dạ được ạ"]
        v = doi(lambda: (x := so(tiem)[0]) and x["tinh_trang"] == "tra" and x)
        assert (v["ai"], v["vao"]["body"]) == ("Nhi", "Dạ được ạ")
        assert nhi.goi("GET", "/api/da-gui") is None  # sổ là của Chủ
    finally:
        hang.hong = None
        nhi.http.headers.pop("x-bo-nao")
        tiem.goi("POST", f"/api/bo-nao/{nao}/nguoi", nguoi=ma_nhi, vao=False)


def test_gui_lai_mot_cau_nay_da_bi_cam_thi_van_khong_di(tiem, hang):  # noqa: F811
    c, qd = nhan(tiem, hang, "c6", "Có tặng gì không"), tiem.nha / "cong-viec/QUY-DINH.md"
    hang.hong = {"code": 551, "message": "x"}
    gui(tiem, c, "Dạ tặng nệm ạ")
    hang.hong, cu = None, qd.read_text("utf-8")
    qd.write_text(cu + '- Hết chương trình tặng. [khoá: cấm "tặng nệm"]\n', "utf-8")
    tin = tiem.goi("GET", f"/api/khach/cuoc/{c['ma']}")["tin"][-1]
    assert "Hết chương trình tặng" in tiem.goi("POST", f"/api/khach/tin/{tin['ma']}/gui-lai", 409)["loi"]
    tin = tiem.goi("GET", f"/api/khach/cuoc/{c['ma']}")["tin"][-1]
    assert tin["trang_thai"] == "hong" and "Hết chương trình tặng" in tin["loi"] and toi(hang, "c6") == []
    qd.write_text(cu, "utf-8")


def test_nhan_rieng_nguoi_binh_luan_cung_qua_cong(tiem, hang):  # noqa: F811
    ban(tiem.fb, hang.binh_luan("Xin giá ghế bành", ma="66_1"))
    c, truoc = doi(lambda: cuoc(tiem, "ghế bành")), len(hang.gui)
    tiem.goi("POST", f"/api/khach/cuoc/{c['ma']}/nhan-rieng", 409, chu="Dạ em hoàn tiền ạ")
    assert len(hang.gui) == truoc
    tiem.goi("POST", f"/api/khach/cuoc/{c['ma']}/nhan-rieng", chu="Dạ 1.250.000đ ạ")
    assert doi(lambda: (x := so(tiem)[0]) and x["tinh_trang"] == "tra" and x)["vao"]["body"] == "Dạ 1.250.000đ ạ"


def test_moi_duong_gui_deu_doi_ten_nguoi_bam(tiem):
    """Không tên người bấm thì không gọi được: đường nào quên là hỏng ngay lúc viết, không phải lúc tin đã đi."""
    with pytest.raises(TypeError, match="nguoi"):
        khach.gui("x", "y", "Dạ")


def test_trang_da_gui_noi_ten_khach_kenh_va_ai_bam(tiem, hang, p):  # noqa: F811
    c = nhan(tiem, hang, "c7", "Có tủ gỗ không")
    tiem.goi("PATCH", f"/api/khach/ho-so/{c['ho_so']['ma']}", ten="Chị Hà")
    gui(tiem, c, "Dạ có tủ gỗ sồi ạ")
    p.goto("/#/da-gui")
    dong = p.locator(".mv-gui li", has_text="Chị Hà (Messenger")
    expect(dong).to_contain_text("Tâm gửi: Dạ có tủ gỗ sồi ạ")
    expect(dong).to_contain_text("Đã gửi")
    dong.locator("summary").click()
    expect(dong).to_contain_text("Tâm đọc rồi bấm gửi qua Messenger")
    expect(dong).not_to_contain_text("body")
