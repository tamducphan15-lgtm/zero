"""Lưu câu trả lời thành Word, gõ / thấy cách làm của trợ lý, chọn mức nghĩ cho từng cuộc, mang lời dặn từ ứng dụng khác sang."""
import json
import re

import docx
import pytest
from playwright.sync_api import expect
from test_trang import p, trinh_duyet  # noqa: F401

from zero import kho
from zero.mang import mang_loi_dan, thu_muc

BAO_GIA = "## Báo giá chị Hạnh\n\nGiá xem ở [bảng giá](_du-lieu/gia.csv).\n\n| Món | Giá |\n|---|---:|\n| Ghế | 1.250.000 đ |\n"


@pytest.fixture(scope="module")
def tl(tam):
    tam.bo = tam.goi("POST", "/api/tro-ly", ten=f"Ngang {kho.ma_moi()[:4]}")["ma"]
    tam.v = thu_muc.nha(tam.bo) / "cong-viec"
    (tam.v / "_du-an/ban-hang").mkdir(parents=True)
    (tam.v / "_du-an/ban-hang/QUY-DINH.md").write_text("# Bán hàng\nKhi nào: báo giá\n\n## Nguồn\n", "utf-8")
    (tam.v / "_skill/rieng/bao-gia-nhanh.md").write_text("# Báo giá nhanh\nKhi nào: khách hỏi giá gấp\n\n1. Tra giá.\n", "utf-8")
    yield tam
    kho.sua("", "bo_nao", tam.bo, xoa_luc=kho.bay_gio())


def goi(tl, cach, duong, ma=200, **than):
    r = tl.http.request(cach, "/api" + duong, headers={"X-Bo-Nao": tl.bo}, **({} if cach == "GET" else {"json": than}))
    assert r.status_code == ma, r.text
    return r.json()


def cau(tl, chu: str, *truoc: str) -> str:
    """Một cuộc đã có câu trả lời `chu`. `truoc`: các tệp Zero đã đụng tới ở câu trước."""
    ht = goi(tl, "POST", "/hoi-thoai")["ma"]
    for t, vet in (("Đã xem.", {"mang": {"tep": [{"duong": d} for d in truoc]}}), (chu, {})):
        ma = kho.ma_moi()
        kho.them(tl.bo, "tin", ma=ma, hoi_thoai=ht, vai="zero", chu=t, tep="[]", trang_thai="xong", luc=kho.bay_gio(), cac_buoc="[]", vet=json.dumps(vet))
    return ma


def quy_dinh(tl) -> str:
    return (tl.v / "QUY-DINH.md").read_text("utf-8")


# ---------- lưu thành Word ----------
def test_luu_word_vao_dung_viec_cua_cuoc_bam_lai_khong_ra_ban_hai(tl):
    ma = cau(tl, BAO_GIA, "_du-an/ban-hang/cu.xlsx")
    r = goi(tl, "POST", f"/tin/{ma}/word")
    assert r == {"duong": "_du-an/ban-hang/Báo giá chị Hạnh.docx", "viec": "Bán hàng"}
    d = docx.Document(tl.v / r["duong"])
    assert [x.text for x in d.tables[0].rows[1].cells] == ["Ghế", "1.250.000 đ"] and "Giá xem ở bảng giá." in [x.text for x in d.paragraphs]
    assert goi(tl, "POST", f"/tin/{ma}/word") == r and len(list((tl.v / "_du-an/ban-hang").glob("*.docx"))) == 1
    (tl.v / r["duong"]).unlink()
    assert goi(tl, "POST", f"/tin/{ma}/word") == r, "xoá rồi thì bấm là có lại"
    assert tl.http.get("/api/tep/tai", params={"duong": r["duong"], "bo_nao": tl.bo}).content[:2] == b"PK"


def test_cuoc_chua_thuoc_viec_nao_thi_khong_de_tep_nam_thang_trong_du_an(tl):
    a, b = (goi(tl, "POST", f"/tin/{cau(tl, 'Một câu thường.')}/word")["duong"] for _ in range(2))
    assert a.rsplit("/", 1)[0] == b.rsplit("/", 1)[0] == "_du-an/luu-tu-tro-chuyen" and a != b
    assert (tl.v / "_du-an/luu-tu-tro-chuyen/QUY-DINH.md").is_file()


def test_nguoi_ngoai_tro_ly_khong_luu_duoc(tl, nhi):
    assert nhi.http.post(f"/api/tin/{cau(tl, 'Riêng.')}/word", headers={"X-Bo-Nao": tl.bo}).status_code == 403


# ---------- mức nghĩ ----------
def test_muc_nghi_chi_doi_do_nghi_cua_dung_cau_do(tl):
    def muc(trang):
        ht = goi(tl, "POST", "/hoi-thoai")["ma"]
        ma = goi(tl, "POST", f"/hoi-thoai/{ht}/tin", chu="xin chào", trang=trang)["tin_zero"]["ma"]
        tl.http.headers["X-Bo-Nao"] = tl.bo
        try:
            tl.nghe(ma)
        finally:
            del tl.http.headers["X-Bo-Nao"]
        return kho.mot(tl.bo, "SELECT vet ->> '$.muc' m FROM tin WHERE ma=?", ma)["m"]
    assert [muc({"muc": m}) for m in ("nhanh", "vua", "ky")] == ["low", "medium", "high"] and muc({}) == "high"
    kho.ghi(tl.bo, "INSERT OR REPLACE INTO model_dat(khoa, gia) VALUES('muc', 'max')")
    assert muc({"muc": "ky"}) == "max", "Kỹ không hạ mức trợ lý đang đặt"
    kho.ghi(tl.bo, "DELETE FROM model_dat")


# ---------- mang lời dặn ----------
def test_tach_loi_dan_bo_tieu_de_ngay_dau_gach_va_dong_cho_gui_thang():
    dan = ("## Cách trả lời\n**Về tôi:**\n- **Xưng em**, gọi tôi là chị\n1. Giá viết đủ số.\n[2025-03-02] - Quán ở TP. Hồ Chí Minh\n* xưng em, gọi tôi là chị\n\n"
           "Luôn trả lời tiếng Việt. Viết câu ngắn. Đừng dùng biểu tượng.\n- Người trong nhà: ai-do@la.vn\n---\n")
    assert mang_loi_dan.tach(dan) == ["Xưng em, gọi tôi là chị", "Giá viết đủ số.", "Quán ở TP. Hồ Chí Minh", "Luôn trả lời tiếng Việt.", "Viết câu ngắn.", "Đừng dùng biểu tượng."]


def test_chi_ghi_dong_da_chon_nam_tren_muc_nguon(tl):
    (tl.v / "QUY-DINH.md").write_text("# Quy định\n\n- Viết ngắn.\n\n## Nguồn\n- Giá: hỏi Lan\n", "utf-8")
    ds = goi(tl, "POST", "/quy-dinh/tach", chu="- viết ngắn\n- Gọi tôi là chị\n- Ký tên Lan")
    assert [x["da_co"] for x in ds] == [True, False, False] and "Gọi tôi" not in quy_dinh(tl)
    goi(tl, "POST", "/quy-dinh/nhieu", cac=["Gọi tôi là chị", "Ký tên Lan"])
    assert quy_dinh(tl).replace("\r\n", "\n") == "# Quy định\n\n- Viết ngắn.\n- Gọi tôi là chị\n- Ký tên Lan\n\n## Nguồn\n- Giá: hỏi Lan\n"
    truoc = quy_dinh(tl)
    goi(tl, "POST", "/quy-dinh/nhieu", 400, cac=["Được", "Người trong nhà: x@y.vn"])
    goi(tl, "POST", "/quy-dinh/nhieu", 400, cac=[])
    assert quy_dinh(tl) == truoc


# ---------- trên trang ----------
@pytest.fixture
def trang(p, tl):  # noqa: F811
    p.evaluate("b => localStorage.setItem('zero.bo_nao', b)", tl.bo)
    p.goto("/#/tro-chuyen")
    p.reload()
    p.wait_for_selector(".soan textarea")
    return p


def test_go_gach_cheo_thay_cach_lam_chon_la_dung(trang, tl):
    o = trang.locator(".soan textarea").first
    o.fill("/")
    dau = trang.get_by_role("option").first
    expect(dau).to_contain_text("Báo giá nhanh")
    expect(dau).to_contain_text("khách hỏi giá gấp")
    o.press("Enter")
    expect(o).to_have_value("/bao-gia-nhanh ")
    o.press_sequentially("cho chị Hạnh")
    o.press("Enter")
    expect(trang.locator(".bong-nguoi")).to_have_text(re.compile("/bao-gia-nhanh.*cho chị Hạnh"))
    expect(trang.locator(".tin.zero .tin-nut").first).to_be_visible(timeout=20000)
    hoi = kho.mot(tl.bo, "SELECT vet ->> '$.trang.lenh.cach_lam' d FROM tin WHERE vai='nguoi' ORDER BY so DESC LIMIT 1")
    assert hoi["d"] == "_skill/rieng/bao-gia-nhanh.md"


def test_chon_muc_nghi_nho_theo_cuoc_va_luu_word_hien_the(trang, tl):
    nut = trang.locator(".soan-model").first
    nut.click()
    expect(trang.get_by_role("menuitemradio", name="Kỹ", exact=True)).to_have_attribute("aria-checked", "true")
    trang.get_by_role("menuitemradio", name="Nhanh", exact=True).click()
    expect(nut).to_contain_text("Nhanh")
    o = trang.locator(".soan textarea").first
    o.fill("xin chào")
    o.press("Enter")
    trang.get_by_role("button", name="Lưu thành Word").click(timeout=20000)
    expect(trang.locator(".the-tep")).to_contain_text(".docx")
    expect(trang.get_by_role("button", name="Tải về")).to_be_visible()
    trang.reload()
    expect(trang.locator(".the-tep")).to_contain_text("Zero đã tạo")
    expect(nut).to_contain_text("Nhanh")
    trang.goto("/#/tro-chuyen")
    expect(nut).not_to_contain_text("Nhanh")


def test_dan_loi_dan_chi_ghi_dong_minh_tich(trang, tl):
    trang.goto("/#/bai-hoc")
    trang.get_by_role("button", name="Mang từ ChatGPT, Claude").click()
    trang.locator("dialog textarea").fill("- Báo số kèm đơn vị\n- Thích nhạc bolero")
    trang.get_by_role("button", name="Tách thành từng dòng").click()
    ghi = trang.locator("dialog[open] .nut-xac-nhan")
    expect(ghi).to_be_disabled()
    trang.get_by_label("Báo số kèm đơn vị").check()
    expect(ghi).to_have_text("Ghi 1 dòng")
    ghi.click()
    expect(trang.locator(".qd-dong", has_text="Báo số kèm đơn vị")).to_be_visible()
    assert "bolero" not in quy_dinh(tl)
