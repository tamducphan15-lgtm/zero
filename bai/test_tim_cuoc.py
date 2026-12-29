"""Tìm trong các cuộc, chọn nhiều cuộc để xoá, phím tắt, và khung trang đứng yên: vòng so Zero với các ứng dụng cùng loại."""
import json
import re

import pytest
from playwright.sync_api import expect
from test_trang import p, trinh_duyet  # noqa: F401

from zero import kho

DAI = "\n".join(f"- Việc thứ {i}: kiểm kê bàn ghế, dọn quầy và ghi sổ cuối ca." for i in range(60))
KHOP = "[...CSS.highlights.get('tim-thay') ?? []].map((v) => { const r = v.getBoundingClientRect(), c = document.querySelector('.cuon').getBoundingClientRect(); return [v.toString(), r.top > c.top && r.bottom < c.bottom]; })"


@pytest.fixture(scope="module")
def cuoc(tam):
    """cuoc(tên, *tin): dựng sẵn một cuộc, tin lẻ là của người, tin chẵn là của Zero."""
    toi = tam.goi("GET", "/api/toi")
    bo, ma_nguoi = str(toi["bo_nao"][0]["ma"]), toi["nguoi"]["ma"]

    def tao(ten, *tin):
        ma, luc = kho.ma_moi(), kho.bay_gio()
        kho.them(bo, "hoi_thoai", ma=ma, nguoi=ma_nguoi, chuyen_gia="", loai="", ten=ten, luc=luc)
        for i, chu in enumerate(tin):
            kho.them(bo, "tin", ma=kho.ma_moi(), hoi_thoai=ma, vai="zero" if i % 2 else "nguoi", chu=chu, tep="[]", trang_thai="xong", luc=luc, vet=json.dumps({}))
        return ma
    return tao


def tim(tam, chu: str) -> dict[str, dict]:
    return {c["ten"]: c for c in tam.goi("GET", f"/api/hoi-thoai?tim={chu}")}


# ---------- đoạn khớp ----------
def test_doan_khop_doc_duoc_va_dung_dau_thang(tam, cuoc):
    cuoc("Bảng món", "Lập bảng", "Giá mới, tính từ mùng một, đã gồm thuế:\n\n| Món | Giá |\n|---|---:|\n| Trà gừng **mật ong** | 45.000 đ |\n| Trà đào | 39.000 đ |")
    c = tim(tam, "mat ong")["Bảng món"]
    assert "Trà gừng mật ong 45.000 đ" in c["doan"] and not re.search(r"[|*]|--", c["doan"])
    assert c["doan"].startswith("…") and c["doan"][1:].split()[0] in "Giá mới, tính từ mùng một, đã gồm thuế:".split()  # cắt ở hết một chữ
    cuoc("Chuyện máy", "Máy rửa ly hỏng", "Đang rửa thì hỏng.", "Mua rượu rum không?", "Mua một chai rựa cũng được, đắt lắm.", "Còn cái thang", "Rửa sạch rồi cất.")
    assert "rựa" in tim(tam, "rựa")["Chuyện máy"]["doan"]  # tin mới hơn chỉ có "rửa"
    assert "Rửa sạch" in tim(tam, "rua")["Chuyện máy"]["doan"]  # gõ không dấu thì tin mới nhất
    assert "doan" not in tim(tam, "chuyen may")["Chuyện máy"]  # khớp ngay ở tên


@pytest.fixture(scope="module")
def sua_bao_loc(cuoc):
    """Năm cuộc cùng có hai từ "đổi", "sữa", mỗi cuộc một kiểu, dựng ngược thứ tự phải ra."""
    cuoc("Chuyện đội ca", "Ai sửa máy?", "Đội sửa chữa tới lúc 8 giờ.")  # khớp cả cụm nhưng sai dấu
    cuoc("Hai nơi", "Có nên đổi không?", "Dạ nên.", "Vậy sữa thì sao?", "Dạ giữ nguyên.")
    cuoc("Tin rải", "Hỏi", "Muốn đổi thì gọi trước cho nơi giao sữa.")
    cuoc("Nguyên cụm", "Hỏi", "Tuần sau đổi sữa cho rẻ.")
    cuoc("Đổi nhà cung cấp sữa", "Bảo Lộc báo giá bao nhiêu?", "Sữa Bảo Lộc 36.000 đ một lít, rẻ hơn chỗ cũ 2.000 đ.")


def test_du_moi_tu_la_ra_khong_can_lien_nhau_khong_can_dau(tam, sua_bao_loc):
    ten = lambda chu: [c["ten"] for c in tam.goi("GET", f"/api/hoi-thoai?tim={chu}")]  # noqa: E731
    assert ten("đổi sữa") == ["Đổi nhà cung cấp sữa", "Nguyên cụm", "Tin rải", "Hai nơi", "Chuyện đội ca"]
    assert ten("doi sua")[0] == "Đổi nhà cung cấp sữa" and set(ten("doi sua")) == set(ten("đổi sữa"))
    assert ten("sữa bảo lộc rẻ hơn") == ["Đổi nhà cung cấp sữa"] == ten("rẻ sữa hơn lộc bảo")
    assert ten("đổi sữa zzz") == []
    c = tim(tam, "sữa bảo lộc rẻ hơn")["Đổi nhà cung cấp sữa"]
    assert "Sữa Bảo Lộc 36.000 đ một lít, rẻ hơn" in c["doan"] and c["tin"]


def test_ctrl_k_va_trang_moi_cuoc_ra_cung_thu_tu_va_boi_dam_tung_tu(p, sua_bao_loc):  # noqa: F811
    p.goto("/#/cac-cuoc")
    p.get_by_placeholder("Tìm trong các cuộc").fill("đổi sữa")
    dong = p.locator(".ht-day .ht-dong")
    expect(dong).to_have_count(5)
    trang = [t.split("\n")[0] for t in p.locator(".ht-day .ht-ten").all_inner_texts()]
    expect(dong.filter(has_text="Tin rải").locator("mark")).to_have_text(["đổi", "sữa"])
    expect(dong.filter(has_text="Nguyên cụm").locator("mark")).to_have_text(["đổi sữa"])
    p.keyboard.press("Control+k")
    p.keyboard.type("đổi sữa")
    nhanh = p.locator(".tim-nhanh [role=option]")
    expect(nhanh.filter(has_text="Tin rải").locator("mark")).to_have_text(["đổi", "sữa"])
    assert [t for t in p.locator(".tim-nhanh [role=option] > span:first-of-type").all_inner_texts() if t in trang] == trang
    nhanh.filter(has_text="Tin rải").click()
    p.wait_for_function("CSS.highlights.has('tim-thay')")
    assert [t for t, thay in p.evaluate(KHOP) if thay] == ["đổi", "sữa"]


def test_tim_wiki_cung_khong_can_lien_nhau(tam):
    tam.http.put("/api/tep/len?duong=Wiki/Cách đổi vị cho sữa chua.md", content="Nội dung khác hẳn.")
    assert [t["ten"] for t in tam.goi("GET", "/api/wiki?q=đổi sữa")["ds"]] == ["Cách đổi vị cho sữa chua"]


def test_ban_da_cat_cua_mot_cau_hoi_khong_lot_vao_ket_qua(tam, cuoc):
    ma = cuoc("Cuộc đang xem", "Hỏi", "Bản mới nói về trà lài.")
    cu = cuoc("Cuộc đang xem", "Hỏi", "Bản cũ nói về trà atisô.")
    bo = str(tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"])
    kho.sua(bo, "hoi_thoai", cu, loai="ban", an=1)
    assert [c["ma"] for c in tam.goi("GET", "/api/hoi-thoai?tim=tra") if c["ten"] == "Cuộc đang xem"] == [ma]
    assert tam.goi("GET", "/api/hoi-thoai?tim=atiso") == [] == tam.goi("GET", "/api/hoi-thoai?kho=rac&tim=atiso")


def test_ket_qua_nao_cung_co_doan_khop(tam, cuoc):
    for i in range(45):
        cuoc(f"Cuộc phụ {i}", "Hỏi gì đó", "Nhắc tới bánh quẩy ở đây.")
    ra = tam.goi("GET", "/api/hoi-thoai?tim=banh quay")
    assert len(ra) == 45 and all("bánh quẩy" in c["doan"] and c["tin"] for c in ra)


def test_ctrl_k_cho_thay_khop_o_dau_va_bam_la_toi_dung_cau(p, cuoc):  # noqa: F811
    cuoc("Lịch khai trương", "Lập kế hoạch", f"{DAI}\n\nNhớ treo **đèn lồng giấy** ở hiên trước 17 giờ.\n\n{DAI}", "Cảm ơn", "Dạ.")
    p.keyboard.press("Control+k")
    p.keyboard.type("den long giay")
    dong = p.locator(".tim-nhanh [role=option]", has_text="Lịch khai trương")
    expect(dong.locator("mark")).to_have_text("đèn lồng giấy")
    assert dong.locator("mark").evaluate("(e) => +getComputedStyle(e).fontWeight") >= 600
    dong.click()
    expect(p.locator(".cuon")).to_be_visible()
    p.wait_for_function("CSS.highlights.has('tim-thay')")
    assert p.evaluate(KHOP) == [["đèn lồng giấy", True]]
    assert p.evaluate("[document.scrollingElement.scrollTop, location.hash.includes('tim=')]") == [0, False]
    p.locator(".soan textarea").click()
    assert p.evaluate("CSS.highlights.has('tim-thay')") is False


def test_trang_moi_cuoc_tim_ra_doan_khop_va_bam_lui_con_nguyen_ket_qua(p, cuoc):  # noqa: F811
    cuoc("Chỗ mua khăn", "Mua ở đâu", f"{DAI}\n\nKhăn thổ cẩm mua ở Sa Pa.", "Ừ", "Dạ.")
    p.goto("/#/cac-cuoc")
    p.get_by_placeholder("Tìm trong các cuộc").fill("tho cam")
    dong = p.locator(".ht-day .ht-dong")
    expect(dong).to_have_count(1)
    expect(dong.locator("mark")).to_have_text("thổ cẩm")
    dong.locator("a").click()
    p.wait_for_function("CSS.highlights.has('tim-thay')")
    assert p.evaluate(KHOP) == [["thổ cẩm", True]]
    p.go_back()
    expect(p.get_by_placeholder("Tìm trong các cuộc")).to_have_value("tho cam")
    expect(dong).to_have_count(1)


# ---------- chọn nhiều cuộc ----------
def test_chon_nhieu_cuoc_xoa_mot_lan_va_hoan_tac(p, tam, cuoc):  # noqa: F811
    for i in range(3):
        cuoc(f"Nháp {i}", "x", "Đoạn nháp tạm.")
    p.goto("/#/cac-cuoc")
    o_tim, dong, tich = p.get_by_placeholder("Tìm trong các cuộc"), p.locator(".ht-day .ht-dong"), lambda ten: p.get_by_role("checkbox", name=ten)
    o_tim.fill("doan nhap tam")
    expect(dong).to_have_count(3)
    cao = dong.nth(2).bounding_box()["y"]
    dong.nth(0).hover()
    tich("Nháp 2").check()
    expect(p.get_by_text("Đã chọn 1", exact=True)).to_be_visible()
    assert dong.nth(2).bounding_box()["y"] == cao  # hàng việc hiện ra mà các dòng đứng yên
    tich("Nháp 0").check()
    p.get_by_role("button", name="Xoá", exact=True).click()
    expect(p.get_by_text("2 cuộc đã vào thùng rác, giữ 30 ngày.")).to_be_visible()
    expect(dong).to_have_count(1)
    assert {"Nháp 0", "Nháp 2"} <= {c["ten"] for c in tam.goi("GET", "/api/hoi-thoai?kho=rac")}
    p.get_by_role("button", name="Hoàn tác").click()
    expect(dong).to_have_count(3)
    dong.nth(0).hover()
    tich("Nháp 1").check()
    p.get_by_role("button", name="Chọn hết 3").click()
    expect(p.get_by_text("Đã chọn 3", exact=True)).to_be_visible()
    o_tim.fill("doan nhap")  # đổi chữ tìm thì bỏ chọn: không xoá nhầm thứ không còn thấy trên màn
    expect(p.get_by_text("Đã chọn 3", exact=True)).to_be_hidden()
    expect(p.locator(".kd-dong")).to_be_visible()


# ---------- phím tắt ----------
def test_phim_tat_cua_khung_va_bang_ke(p):  # noqa: F811
    thu = lambda: p.evaluate("document.body.classList.contains('thu-ben')")  # noqa: E731
    p.locator(".soan textarea").fill("bánh mì")
    p.keyboard.press("Control+b")
    assert thu() is True
    p.keyboard.press("Control+b")
    assert thu() is False
    p.keyboard.press("Control+/")
    bang = p.get_by_role("dialog", name="Lệnh và phím tắt")
    for phim in ("Ctrl K", "Alt N", "Ctrl B", "Ctrl /", "Shift Enter", "Esc"):
        expect(bang.get_by_text(phim, exact=True)).to_be_visible()
    p.keyboard.press("Control+b")  # hộp đang mở thì khung bên dưới đứng yên
    assert thu() is False
    p.keyboard.press("Escape")
    expect(p.locator(".soan textarea")).to_have_value("bánh mì")
    p.goto("/#/viec")
    expect(p.locator(".dau-trang h1")).to_have_text("Việc")
    p.keyboard.press("Alt+n")
    expect(p.locator(".chat.man-chao")).to_be_visible()


def test_ctrl_b_trong_o_soan_ghi_chu_van_la_chu_dam(p):  # noqa: F811
    p.request.put("/api/tep/len?duong=Wiki/Chữ đậm.md", data="giá mới")
    p.goto("/#/tep/Wiki%2FCh%E1%BB%AF%20%C4%91%E1%BA%ADm.md?sua")
    o = p.locator(".trang textarea").first
    o.click()
    o.press("Control+a")
    o.press("Control+b")
    expect(o).to_have_value(re.compile(r"\*\*"))
    assert p.evaluate("document.body.classList.contains('thu-ben')") is False


# ---------- khung đứng yên ----------
def test_tai_lieu_khong_cao_hon_man_nen_ung_dung_khong_troi_len(p, cuoc):  # noqa: F811
    for i in range(30):
        cuoc(f"Cuộc cho dài {i}", "x", "y")
    p.reload()
    expect(p.locator(".cot-ht .ht-dong").nth(25)).to_be_attached()
    for trang in ("tro-chuyen", "cac-cuoc", "tep", "chi-phi", "cua-toi"):
        p.goto("/#/" + trang)
        expect(p.locator(".trang > *").last).to_be_visible()
        p.wait_for_timeout(300)
        assert p.evaluate("document.scrollingElement.scrollHeight - innerHeight") <= 0, trang
    p.evaluate("[...document.querySelectorAll('.nut-nguoi, .ben-cuon .an-mat')].forEach((e) => e.scrollIntoView({ block: 'start' }))")
    assert p.evaluate("document.scrollingElement.scrollTop") == 0
    expect(p.locator(".ben-dau")).to_be_in_viewport(ratio=1)


@pytest.mark.parametrize("rong", [1000, 1280, 1920])
def test_sang_the_ben_canh_thi_ten_trang_va_hang_the_dung_yen(p, rong):  # noqa: F811
    p.request.put("/api/tep/len?duong=Wiki/Giờ mở cửa.md", data="7 giờ")
    p.set_viewport_size({"width": rong, "height": 800})
    for me in ("do-thi", "chuyen-gia", "khach", "viec"):
        p.goto("/#/" + me)
        expect(p.locator(".trang-cot > *").first).to_be_attached()
        p.wait_for_timeout(250)
        cho = {}
        for the in p.evaluate("[...document.querySelectorAll('.the-trang a')].map((a) => a.getAttribute('href'))"):
            p.goto("/" + the)
            expect(p.locator(f".the-trang a[aria-current][href='{the}']")).to_be_visible()
            p.wait_for_timeout(350)
            cho[the] = p.evaluate("['.dau-trang h1', '.the-trang nav'].map((q) => { const r = document.querySelector(q)?.getBoundingClientRect(); return r && [r.left, r.top, r.right].map(Math.round); })")
        assert len(cho) > 1 and len({json.dumps(v) for v in cho.values()}) == 1, cho


def test_chon_ca_dai_bang_shift_esc_la_bo_chon_va_cat_nhieu_cuoc(p, tam, cuoc):  # noqa: F811
    for i in range(5):
        cuoc(f"Dải {i}", "x", "Đoạn dải thử.")
    p.goto("/#/cac-cuoc")
    p.get_by_placeholder("Tìm trong các cuộc").fill("doan dai thu")
    dong = p.locator(".ht-day .ht-dong")
    expect(dong).to_have_count(5)
    o, so = p.locator(".ht-day .tep-o input"), lambda n: p.get_by_text(f"Đã chọn {n}", exact=True)
    dong.nth(0).hover()
    o.nth(0).click()
    dong.nth(3).hover()
    o.nth(3).click(modifiers=["Shift"])
    expect(so(4)).to_be_visible()
    expect(o.nth(4)).not_to_be_checked()
    p.keyboard.press("Escape")
    expect(so(4)).to_be_hidden()
    expect(p.locator(".ht-day .tep-o input:checked")).to_have_count(0)
    expect(p.get_by_placeholder("Tìm trong các cuộc")).to_have_value("doan dai thu")  # Esc chỉ bỏ chọn, chữ đang tìm còn nguyên
    p.get_by_placeholder("Tìm trong các cuộc").fill("")
    expect(p.locator(".ht-day").get_by_role("link", name="Dải 1")).to_be_visible()  # thanh bên cũng có cuộc này
    for t in ("Dải 1", "Dải 2"):
        p.locator(".ht-day .ht-dong", has_text=t).hover()
        p.get_by_role("checkbox", name="Chọn " + t).check()
    p.get_by_role("button", name="Cất", exact=True).click()
    expect(p.get_by_text("Đã cất 2 cuộc.")).to_be_visible()
    expect(p.locator(".ht-day").get_by_role("link", name="Dải 1")).to_have_count(0)
    assert {"Dải 1", "Dải 2"} <= {c["ten"] for c in tam.goi("GET", "/api/hoi-thoai?kho=cat")}
    p.get_by_role("button", name="Hoàn tác").click()
    expect(p.locator(".ht-day").get_by_role("link", name="Dải 1")).to_be_visible()
    assert not {"Dải 1", "Dải 2"} & {c["ten"] for c in tam.goi("GET", "/api/hoi-thoai?kho=cat")}


def test_bang_phim_tat_hai_cot_thang_nhau(p):  # noqa: F811
    p.keyboard.press("Control+/")
    expect(p.locator(".ds-lenh")).to_have_count(2)
    assert len(set(p.locator(".ds-lenh dd").evaluate_all("(ds) => ds.map((d) => Math.round(d.getBoundingClientRect().left))"))) == 1
