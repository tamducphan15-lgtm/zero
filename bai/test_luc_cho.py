"""Trò chuyện lúc chờ và lúc đọc, trong trình duyệt thật: ý nghĩ thành lời, màn đứng yên khi chữ chảy, tệp sinh ra trước mắt, hàng nút gọn, thẻ hỏi đọc được."""
import time
import json
import re
import time

import openpyxl
import pytest
from openpyxl.chart import BarChart, Reference
from playwright.sync_api import expect
from test_trang import p, trinh_duyet  # noqa: F401

from zero import kho, loi_dan, mang, mcp_zero


def hoi(p, cau: str) -> None:  # noqa: F811
    o = p.locator(".soan textarea")
    o.fill(cau)
    o.press("Enter")


# ---------- nghĩ thành lời ----------
def test_y_nghi_hien_luc_cho_tung_dong_mot_roi_gap_lai_xem_duoc_ca_sau_khi_tai_lai(p, tmp_path, monkeypatch):  # noqa: F811
    monkeypatch.setattr("zero.dich_nghi.DUNG", 1.0)
    monkeypatch.setattr("zero.dich_nghi.MOI_GIAY", 1000)
    tep = tmp_path / "xong.txt"
    hoi(p, f"nghi {tep.as_posix()}")
    expect(p.locator(".dong-nghi")).to_contain_text("Cộng từng món rồi mới viết.")
    expect(p.locator(".y-nghi")).to_have_count(1)  # mỗi lúc một ý, ý mới thay ý cũ tại chỗ
    expect(p.locator(".y-nghi")).to_have_text("Đếm lại ba món trong bảng giá", timeout=15_000)  # câu tiếng Anh tới tay người xem bằng tiếng Việt
    expect(p.locator(".dong-nghi")).not_to_contain_text("counting")
    tep.write_text("x")
    gap = p.locator(".gom")
    expect(gap.locator("summary")).to_have_text(re.compile(r"^Zero nghĩ \d+ giây$"))
    expect(p.locator(".y-nghi")).to_have_count(0)
    expect(gap.locator("ol")).to_be_hidden()
    p.reload()
    gap.locator("summary").click()
    expect(gap.locator("li")).to_have_text(["Cộng từng món rồi mới viết.", "Đếm lại ba món trong bảng giá"])


def test_bam_gui_la_zero_nhan_loi_ngay_khong_doi_may_chu(p):  # noqa: F811
    p.route("**/api/hoi-thoai", lambda r: r.fallback() if r.request.method == "GET" else (p.wait_for_timeout(600), r.fallback()))
    p.locator(".soan textarea").fill("chào")
    p.keyboard.press("Enter")
    assert p.evaluate("new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(() => r(document.querySelector('.dang-chay')?.textContent))))") == "Zero đang nghĩ"
    expect(p.locator(".zero .tin-nut")).to_be_visible()


# ---------- chữ chảy ----------
MAU = """## Kết quả tháng 12

Lãi **6.985.000 đ**, *cao nhất* từ `tháng 9`. Xem [bảng giá](Bảng giá.xlsx) hoặc ~~bản cũ~~.

| Món | Giá | Ghi chú |
|---|---:|---|
| **Cà phê** | 29.000 đ | bán chạy |
| Trà đào | 45.000 đ | `mới` |

- **Thêm lạnh**: 2 * 3 là 6
- [ ] Gọi bà Hạnh
1. Một
2. **Hai** và *ba*

> Trích **đậm**

```python
x = "**không phải đậm**"  # |
```

---
Hết, nhớ **giữ sổ**."""


def test_dau_dinh_dang_khong_bao_gio_lo_ra_luc_chu_dang_chay(p):  # noqa: F811
    lo = p.evaluate("""async (mau) => {
      const { va } = await import("/web/js/dang-viet.js"), { veVao } = await import("/web/js/markdown.js"), lo = [];
      for (let i = 1; i <= mau.length; i++) {
        const o = document.createElement("div"); veVao(o, va(mau.slice(0, i)));
        o.querySelectorAll("pre").forEach((x) => x.remove());
        const chu = o.innerText || o.textContent;
        if (/\\*\\*|##|~~|`|\\||\\]\\(|\\[[ x]?\\]|^\\s*[*#>_-]+\\s*$/m.test(chu)) lo.push([i, mau.slice(Math.max(0, i - 24), i), chu.slice(-40)]);
      }
      return lo;
    }""", MAU)
    assert not lo, lo[:8]


DAI = "Đoạn này kể chuyện của tiệm trong một ngày mưa, khách ngồi lâu hơn và gọi thêm bánh. " * 3


def dai_dong(p):  # noqa: F811
    n = p.locator(".zero .tin-nut").count()
    hoi(p, "khoi " + json.dumps("\n\n".join(f"Đoạn {i}. {DAI}" for i in range(14)), ensure_ascii=False))
    expect(p.locator(".zero .tin-nut")).to_have_count(n + 1, timeout=15_000)


@pytest.mark.parametrize("rong, cao", [(1280, 800), (390, 844)])
def test_gui_xong_cau_hoi_len_dau_man_va_man_dung_yen_toi_khi_bam_xuong_cuoi(p, rong, cao):  # noqa: F811
    p.set_viewport_size({"width": rong, "height": cao})
    dai_dong(p)
    dai_dong(p)
    dau_man = "(i) => { const d = document.querySelectorAll('.tin.nguoi')[i].getBoundingClientRect().top - document.querySelector('.cuon').getBoundingClientRect().top; return d > 10 && d < 24; }"
    p.wait_for_function(dau_man, arg=1, timeout=3000)  # chữ dài gấp mấy lần màn mà câu hỏi vẫn ở đầu
    xuong = p.get_by_role("button", name="Xuống cuối")
    xuong.click()
    expect(xuong).to_be_hidden()
    assert p.evaluate("(() => { const c = document.querySelector('.cuon'); return c.scrollHeight - c.scrollTop - c.clientHeight; })()") < 3
    hoi(p, "noi ngắn thôi")  # câu trả lời ngắn cũng vậy
    expect(p.locator(".zero .tin-nut")).to_have_count(3)
    p.wait_for_timeout(500)
    p.wait_for_function(dau_man, arg=2, timeout=3000)


# ---------- tệp sinh ra trước mắt ----------
def test_tep_dang_ghi_thi_thay_tung_dong_xong_thi_mo_duoc_ngay_ca_khi_zero_con_dang_lam(p, tmp_path):  # noqa: F811
    cho, dong = tmp_path / "cho", [["Món", "Giá"], *[[f"Món {i}", 20000 + i] for i in range(1, 12)]]
    hoi(p, f"sinh {cho.as_posix()} ghi_bang " + json.dumps({"tep": "Bảng giá mưa.xlsx", "viec": [{"trang": "Giá", "dong": dong}]}, ensure_ascii=False))
    the = p.locator(".the-tep")
    expect(the).to_contain_text("Bảng giá mưa.xlsx")
    expect(the.locator(".tt-phu")).to_have_text(re.compile(r"Zero đang ghi, \d+ dòng"))
    expect(the.locator(".tt-dong").nth(2)).to_contain_text("20.002")
    cho.write_text("x")
    expect(the.locator(".tt-phu")).to_have_text("Zero đã tạo · Bảng tính, 12 dòng")
    expect(p.locator(".dang-chay")).to_be_visible()  # lượt chưa xong mà tệp đã mở được
    the.get_by_role("button", name="Mở").click()
    expect(p.locator(".ngan-xem .tep-bang")).to_contain_text("Món 11")
    (tmp_path / "cho2").write_text("x")
    expect(p.locator(".zero .van-ban")).to_have_text("Đã lập xong bảng.")
    p.reload()
    expect(the.locator(".tt-phu")).to_have_text("Zero đã tạo · Bảng tính, 12 dòng")


def test_sua_tep_da_co_thi_the_ghi_da_sua_va_hoan_tac_ngay_tren_the(p, tam):  # noqa: F811
    lenh = "zero ghi_van_ban " + json.dumps({"tep": "tin-mua.docx", "noi_dung": "bản %s", "che_do": "thay"}, ensure_ascii=False)
    tam.hoi(lenh % "một")
    hoi(p, lenh % "hai")
    the = p.locator(".the-tep")
    expect(the).to_contain_text("Zero đã sửa · Văn bản Word")
    expect(p.locator(".tep-da-sua")).to_have_count(0)  # không kể hai lần
    the.get_by_role("button", name="Hoàn tác").click()
    expect(the).to_contain_text("Đã về bản trước")


def test_tep_nhap_ngoai_thu_muc_lam_viec_thi_khong_khoe(tam, tmp_path):
    tin = tam.hoi(f"goi Write {json.dumps({'file_path': str(tmp_path / 'nhap.py'), 'content': 'x'})}")
    assert "tep" not in tin["buoc"][0]


def test_bieu_do_trong_excel_di_kem_so_that(tam):
    goc = kho.thu_muc_tep(tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"])
    so = openpyxl.Workbook()
    for d in (["Tháng", "Thu"], ["T10", 10], ["T11", "=B2+2"]):
        so.active.append(d)
    bd = BarChart()
    bd.title = "Thu theo tháng"
    bd.add_data(Reference(so.active, min_col=2, min_row=1, max_row=3), titles_from_data=True)
    bd.set_categories(Reference(so.active, min_col=1, min_row=2, max_row=3))
    so.active.add_chart(bd, "D2")
    so.save(goc / "co-bieu-do.xlsx")
    b = tam.goi("GET", "/api/tep/bang?duong=co-bieu-do.xlsx")
    assert b["bieu_do"] == [{"loai": "cot", "tieu_de": "Thu theo tháng", "nhan": ["T10", "T11"], "chuoi": [{"ten": "Thu", "so": [10, 12]}]}] and not b["hinh"]


# ---------- hàng nút, thẻ hỏi ----------
@pytest.mark.parametrize("rong, cao", [(1280, 800), (390, 844)])
def test_duoi_cau_tra_loi_chi_mot_hang_vai_nut_con_lai_sau_ba_cham(p, rong, cao):  # noqa: F811
    p.set_viewport_size({"width": rong, "height": cao})
    hoi(p, "noi Xin chào.")
    hang = p.locator(".zero .tin-nut")
    expect(hang).to_be_visible()
    assert hang.locator("button:visible").count() <= 4 and hang.bounding_box()["height"] < 50
    ba_cham = p.get_by_role("button", name="Việc khác với câu này")
    ba_cham.click()
    don = p.get_by_role("menu", name="Việc khác với câu này")
    expect(don.get_by_role("menuitem", name="Chia sẻ")).to_be_visible()
    expect(don).to_contain_text("giây")
    don.get_by_role("menuitemradio", name="Thích").click()
    expect(don).to_be_hidden()
    expect(hang.get_by_role("button", name="Đã thả: Thích")).to_be_visible()


def test_dong_y_xong_thi_con_mot_dong_noi_zero_dang_lam_tiep(p, tmp_path):  # noqa: F811
    p.route(re.compile(r"/api/the/"), lambda r: r.fallback())
    hoi(p, 'nhieu ' + json.dumps(['goi mcp__pos__xoa_don {"don": "D05", "noi_dung": "Xoá đơn trùng"}', f'goi Bash {{"command": "sleep 2", "description": "đợi"}}']))
    the = p.locator(".the-hoi")
    expect(the.locator("dt")).to_have_text(["Đơn", "Nội dung"])
    the.get_by_role("button", name="Đồng ý", exact=True).click()
    expect(p.locator(".zero .the-gon")).to_have_text("Đã đồng ý, Zero đang làm tiếp")
    expect(p.locator(".zero .tin-nut")).to_be_visible(timeout=15_000)
    expect(p.locator(".the-gon")).to_have_count(0)


def test_moi_o_cua_cong_cu_deu_co_ten_tieng_viet(p):  # noqa: F811
    khoa = set()

    def gom(k):
        for ten, con in (k.get("properties") or {}).items():
            khoa.add(ten)
            gom(con)
            gom(con.get("items") or {})
    for c in [*mcp_zero.CONG_CU, *mang.cong_cu_cho(True)]:
        gom(c.inputSchema)
    co = set(p.evaluate("import('/web/js/tin.js').then((m) => Object.keys(m.TEN_O))"))
    assert not khoa - co - {"tool_name", "input", "tool_use_id"}


# ---------- xưng hô ----------
def test_da_dat_cach_goi_thi_loi_dan_giu_mot_kieu_chua_dat_thi_nhu_cu():
    def dan(**them):
        return loi_dan.dung("trong", {"ma": "do", "ten": "Tâm", "la_chu": 1, **them})[0]
    assert 'gọi Tâm là "anh" và tự xưng "em"' in dan(goi="anh")
    assert "xưng hô theo cách Tâm xưng" in dan() and dan(goi="") == dan()


def test_y_nghi_moi_thay_ngay_vao_cho_y_cu_khong_xep_hang(p):  # noqa: F811
    r = p.evaluate("""async () => {
      const { taoDongNghi } = await import("/web/js/dong-nghi.js"), d = taoDongNghi(), nghi = (ms) => new Promise((x) => setTimeout(x, ms)), ra = []; document.body.append(d.el);
      d.them("Ý một"); await nghi(300); ra.push(d.el.textContent);
      d.them("Ý hai"); await nghi(20); d.them("Ý ba"); await nghi(400); ra.push(d.el.textContent, d.el.children.length);
      d.them("Ý bốn"); d.het(); await nghi(300); ra.push(d.el.textContent, d.el.hidden); return ra; }""")
    assert r == ["Ý một", "Ý ba", 1, "", True]


def test_ca_duong_di_gap_thanh_mot_dong_mo_ra_thay_tung_phan(p):  # noqa: F811
    hoi(p, "nhieu " + json.dumps(['goi Bash {"command": "echo 1", "description": "Đếm món"}', 'goi Bash {"command": "echo 2", "description": "Cộng tiền"}']))
    expect(p.locator(".zero .tin-nut")).to_be_visible(timeout=15_000)
    gom = p.locator(".zero .gom")
    expect(gom.locator(":scope > summary")).to_have_text("Zero đã làm 2 bước")
    expect(p.locator(".zero .buoc").first).to_be_hidden()
    gom.locator(":scope > summary").click()
    expect(p.locator(".zero .buoc")).to_have_count(2)
    expect(p.locator(".zero .buoc").last).to_be_visible()


def test_sua_cau_ngay_tai_cho_man_khong_trong(p, tam):  # noqa: F811
    hoi(p, "noi một")
    expect(p.locator(".zero .tin-nut")).to_be_visible()
    p.locator(".tin.nguoi").hover()
    p.get_by_role("button", name="Sửa và hỏi lại").click()
    o = p.get_by_role("textbox", name="Sửa câu này")
    expect(o).to_have_value("noi một")
    expect(p.locator(".zero .van-ban")).to_be_visible()  # câu trả lời cũ còn đó, chỉ mờ đi
    o.press("Escape")
    expect(p.locator(".bong-nguoi")).to_be_visible()
    p.locator(".tin.nguoi").hover()
    p.get_by_role("button", name="Sửa và hỏi lại").click()
    cuoc = p.locator(".cot-ht .ht-dong")
    expect(p.locator(".cot-ht .dang-chon")).to_have_count(1)  # danh sách đã có cuộc này
    dia_chi, so_cuoc = p.url, cuoc.count()
    o.fill("noi hai")
    o.press("Enter")
    expect(p.locator(".zero .van-ban")).to_have_text("hai", timeout=15_000)
    expect(p.locator(".tin.nguoi")).to_have_count(1)
    p.reload()
    expect(p.locator(".zero .van-ban")).to_have_text("hai")
    expect(p.locator(".cot-ht .dang-chon")).to_have_count(1)
    assert p.url == dia_chi and cuoc.count() == so_cuoc  # vẫn cuộc đó, không đẻ thêm cuộc nào


def test_viet_tiep_noi_vao_bai_dang_do_thanh_mot_bai_lien(p):  # noqa: F811
    hoi(p, "ngu")
    chu, tin = p.locator(".zero .van-ban"), p.locator(".tin")
    expect(chu).to_have_text("Đang làm dở")
    p.keyboard.press("Escape")
    expect(chu).to_have_text("Đang làm")  # chữ cuối có khi mới ra một nửa: bỏ ngay lúc dừng, bấm Viết tiếp thì không chữ nào đổi trước mắt
    p.get_by_role("button", name="Viết tiếp").click()
    lien = "Đang làm Đã nhận: Viết tiếp đúng từ chỗ đang dở, không lặp lại phần đã viết."  # chữ cuối có khi mới ra một nửa nên model viết lại từ chữ đó
    expect(chu).to_have_text(lien, timeout=15_000)
    expect(tin).to_have_count(2)  # một câu hỏi, một bài trả lời: không thấy tin "Viết tiếp" ở giữa
    expect(p.get_by_role("button", name="Viết tiếp")).to_have_count(0)
    p.reload()
    expect(chu).to_have_text(lien)
    expect(tin).to_have_count(2)


def test_luc_soat_lai_noi_dang_soat_gi(p):  # noqa: F811
    r = p.evaluate("""async () => {
      const { taoTinZero } = await import("/web/js/tin.js"), v = taoTinZero({ ma: "x", trang_thai: "dang", chu: "Lãi 19.720 đ.", luc: Date.now() }, [], { doi() {} }); document.body.append(v.el);
      const pha = () => v.el.querySelector(".pha").textContent, ra = [];
      v.kiem("dang", "Đang đối chiếu 19.720 đ với dữ liệu đã đọc"); ra.push(pha()); v.kiem("viet_lai", "", ["19.720 đ"]); ra.push(pha(), [...CSS.highlights.get("dang-soat")].map(String).join()); return ra; }""")
    assert r == ["Đang đối chiếu 19.720 đ với dữ liệu đã đọc", "Đang sửa chỗ chưa đúng", "19.720\u00a0đ"]  # đúng con số đang ngờ có gạch chân trong bài


def test_dang_soat_thi_bai_da_doc_duoc_chep_duoc_va_o_soan_nhu_luc_ranh(p):  # noqa: F811
    hoi(p, "noi Đã gửi thư, soát lâu.")
    expect(p.locator(".hang-soat")).to_contain_text("Đang đối chiếu việc đã nói với các bước đã chạy")
    expect(p.locator(".tin.zero").get_by_role("button", name="Sao chép")).to_be_visible()
    assert p.locator(".zero .van-ban").evaluate("e => getComputedStyle(e).opacity") == "1"
    expect(p.get_by_role("button", name="Dừng", exact=True)).to_be_hidden()
    expect(p.get_by_role("button", name="Gửi", exact=True)).to_be_visible()
    p.get_by_role("button", name="Thôi soát").click()
    expect(p.locator(".hang-soat")).to_have_count(0)
    expect(p.locator(".zero .tin-nut")).to_contain_text("đã dừng soát")


def test_gach_chan_dung_cau_dang_ngo_du_co_dau_dam_va_bang(p):  # noqa: F811
    r = p.evaluate("""async () => {
      const { taoTinZero } = await import("/web/js/tin.js"), ra = [];
      for (const [chu, cum] of [["Mở đầu. Tháng này lãi **5 triệu**, tăng nhẹ. Hết.", "Tháng này lãi **5 triệu**, tăng nhẹ."], ["| Món | Giá |\\n|---|---|\\n| Trà | 5 |\\n| Bánh | 7 |", "| Bánh | 7 |"], ["Có 1.870 ly, riêng trà 870 ly.", "870 ly"]]) {
        const v = taoTinZero({ ma: "x", trang_thai: "dang", chu, luc: Date.now() }, [], { doi() {} }); document.body.append(v.el);
        v.kiem("viet_lai", "", [cum]); ra.push([...CSS.highlights.get("dang-soat")].map(String).join("|").replace(/\s+/g, " ")); v.el.remove(); }
      return ra; }""")
    assert r == ["Tháng này lãi 5 triệu, tăng nhẹ.", "Bánh7", "870 ly"]  # hai ô liền nhau của cùng một hàng


def test_sua_mot_cau_thi_chi_cau_do_sang_khong_sang_ca_doan(p):  # noqa: F811
    r = p.evaluate("""async () => {
      const { taoTinZero } = await import("/web/js/tin.js"), v = taoTinZero({ ma: "x", trang_thai: "dang", chu: "Câu một đúng. Câu hai sai. Câu ba đúng.", luc: Date.now() }, [], { doi() {} }); document.body.append(v.el);
      v.kiem("viet_lai", "", ["Câu hai sai."]); v.chuSua("Câu một đúng. Câu hai đã sửa. Câu ba đúng.", [{ cu: "Câu một đúng. Câu hai sai.", moi: "Câu một đúng. Câu hai đã sửa." }]);
      const o = v.el.querySelector(".van-ban"), dau = [[...CSS.highlights.get("vua-sua")].map(String), v.el.querySelectorAll(".vua-sua").length, CSS.highlights.has("dang-soat"), getComputedStyle(o).getPropertyValue("--sang")];
      o.getAnimations().forEach((a) => a.finish()); await new Promise((r) => setTimeout(r, 50));
      return [...dau, CSS.highlights.has("vua-sua")]; }""")
    assert r == [["Câu hai đã sửa."], 0, False, "100%", False]


def test_chu_con_dang_chay_thi_chua_bay_hang_soat(p):  # noqa: F811
    r = p.evaluate("""async () => {
      const { taoTinZero } = await import("/web/js/tin.js"), v = taoTinZero({ ma: "x", trang_thai: "dang", chu: "", luc: Date.now() }, [], { doi() {} }), dai = "Một câu khá dài. ".repeat(30).trim(); document.body.append(v.el);
      v.chu(dai); v.kiem("dang", "Đang đối chiếu", []);
      let som = 0; const chua = () => v.el.querySelector(".van-ban").textContent.length < dai.length;
      while (chua()) { if (v.el.querySelector(".hang-soat")) som++; await new Promise(requestAnimationFrame); }
      return [som, !!v.el.querySelector(".hang-soat")]; }""")
    assert r == [0, True]


def test_go_cau_moi_luc_cau_truoc_dang_soat_thi_zero_lam_ngay(p):  # noqa: F811
    hoi(p, "noi Đã gửi thư, soát lâu.")
    expect(p.locator(".hang-soat")).to_be_visible()
    hoi(p, "noi câu hai")
    expect(p.locator(".tin.zero").nth(1).locator(".van-ban")).to_have_text("câu hai")
    expect(p.locator(".hang-soat")).to_have_count(1)  # câu một vẫn còn đang soát
    expect(p.get_by_text("Làm ngay sau câu trên")).to_have_count(0)
    p.get_by_role("button", name="Thôi soát").click()
    expect(p.locator(".zero .tin-nut")).to_have_count(2)


@pytest.mark.parametrize("rong, thu", [(1280, False), (1040, True), (900, True), (820, True), (700, False)])
def test_gui_cau_dau_thi_ban_mo_di_van_dung_dang_cu(p, tam, rong, thu):  # noqa: F811
    """Bản chép của bàn đo suốt quãng nó còn trên màn: các cột phải đứng đúng chỗ như trước khi bấm."""
    tam.goi("POST", "/api/cua-toi", loai="viec", ten="Gọi thợ sửa máy xay", luc=time.strftime("%Y-%m-%d"))
    p.set_viewport_size({"width": rong, "height": 800})
    p.evaluate("(thu) => localStorage.setItem('zero.thu_ben', thu ? '1' : '')", thu)
    p.goto(p.url.split("#")[0] + "#/tro-chuyen")
    p.reload()
    expect(p.locator(".ban-the:visible").first).to_be_visible()
    r = p.evaluate("""async () => {
      const cot = (goc) => [...goc.querySelectorAll(".ban-the")].filter((e) => e.offsetWidth).map((e) => { const r = e.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.top), Math.round(r.width)]; });
      let truoc; const lech = [], o = document.querySelector(".soan textarea"); o.value = "noi một"; o.dispatchEvent(new Event("input", { bubbles: true })); await new Promise((r) => setTimeout(r, 60));
      const canh = new MutationObserver(() => { const b = document.querySelector(".bong-di:has(.ban-the)"); if (b && !lech.length) lech.push(JSON.stringify(cot(b)) === JSON.stringify(truoc) ? 0 : [truoc, cot(b)]); }); canh.observe(document.body, { childList: true, subtree: true });
      document.querySelectorAll(".ban-the").forEach((e) => { e.hidden = false; }); truoc = cot(document.querySelector(".duoi-soan")); // đủ ba cột như một tiệm đang có việc và khách. Đo và bấm liền một nhịp, bàn tự cập nhật xen vào giữa thì hai bên khác nhau oan
      document.querySelector(".nut-gui:not(.nut-dung)").click(); await new Promise((r) => setTimeout(r, 400)); canh.disconnect();
      return [truoc.length, lech]; }""")
    assert r == [3, [0]], r


def test_cau_hoi_dau_doi_loi_chao_tat_roi_moi_hien(p):  # noqa: F811
    r = p.evaluate("""async () => {
      const o = document.querySelector(".soan textarea"); o.value = "noi một"; o.dispatchEvent(new Event("input", { bubbles: true }));
      let chong = 0, khung = 0; document.querySelector(".nut-gui:not(.nut-dung)").click();
      for (const het = performance.now() + 400; performance.now() < het;) { khung++; const chao = [...document.querySelectorAll(".bong-di")].some((e) => +getComputedStyle(e).opacity > 0.05), moi = [...document.querySelectorAll(".tin.nguoi, .tin.zero")].some((e) => +getComputedStyle(e).opacity > 0.05); if (chao && moi) chong++; await new Promise(requestAnimationFrame); }
      return [khung > 3, chong]; }""")
    assert r == [True, 0]


@pytest.mark.parametrize("rong", [1280, 390])
def test_nut_lui_dong_ngan_tep_truoc_chua_roi_cuoc(p, rong):  # noqa: F811
    p.set_viewport_size({"width": rong, "height": 844})
    hoi(p, "zero ghi_bang " + json.dumps({"tep": "Lùi.xlsx", "viec": [{"trang": "A", "dong": [["Món", "Giá"], ["Trà", 5]]}]}, ensure_ascii=False))
    expect(p.locator(".zero .tin-nut")).to_be_visible()
    cuoc, ngan, mo = p.url, p.locator(".ngan-xem"), p.locator(".the-tep").get_by_role("button", name="Mở")
    mo.click()
    expect(ngan.locator(".tep-bang")).to_be_visible()
    p.go_back()
    expect(ngan).to_be_hidden()
    assert p.url == cuoc
    p.wait_for_function("!document.querySelector('.the-tep').style.viewTransitionName && !document.body.classList.contains('dang-no')")
    mo.click()
    expect(ngan.locator(".tep-bang")).to_be_visible()
    p.wait_for_function("!document.body.classList.contains('dang-no')")
    p.evaluate("document.activeElement?.blur()")
    p.keyboard.press("Escape")  # tiêu điểm không nằm trong ô nào: Esc đóng ngăn
    expect(ngan).to_be_hidden()
    assert p.url == cuoc and p.evaluate("history.state?.xem ?? null") is None  # nấc đã thêm lúc mở cũng được rút


def test_soat_ra_mot_cho_sai_thi_chi_doan_do_doi_doan_khac_dung_yen(p):  # noqa: F811
    hoi(p, "khoi " + json.dumps("Đoạn mở đầu, sửa một chỗ.\n\nĐã gửi thư cho Lan.\n\nĐoạn cuối giữ nguyên.", ensure_ascii=False))
    expect(p.locator(".hang-soat")).to_contain_text("Đang sửa lại")
    expect(p.locator(".zero .van-ban")).to_contain_text("Đoạn cuối giữ nguyên.")
    p.evaluate("document.querySelectorAll('.zero .van-ban > p').forEach((e, i) => { e.dau = i; })")
    expect(p.locator(".zero .van-ban")).to_contain_text("Chưa gửi thư cho Lan.")
    expect(p.locator(".zero .tin-nut")).to_be_visible()
    assert p.evaluate("[...document.querySelectorAll('.zero .van-ban > p')].map((e) => e.dau ?? null)") == [0, None, 2]
    p.get_by_role("button", name="Đã sửa 1 chỗ").click()
    expect(p.locator(".cho-sua del")).to_have_text("Đã")
    expect(p.locator(".cho-sua ins")).to_have_text("Chưa")


def test_sua_toi_luc_chu_con_dang_chay_thi_chi_doan_sua_sang_len(p):  # noqa: F811
    r = p.evaluate("""async () => {
      const { taoTinZero } = await import("/web/js/tin.js"), dai = "Đoạn cuối dài. ".repeat(40).trim(), v = taoTinZero({ ma: "x", trang_thai: "dang", chu: "", luc: Date.now() }, [], { doi() {} }); document.body.append(v.el);
      v.chu("Mở đầu.\\n\\nLãi 5 đ.\\n\\n" + dai); await new Promise((r) => setTimeout(r, 120)); v.kiem("viet_lai", "", []); v.chuSua("Mở đầu.\\n\\nLãi 6 đ.\\n\\n" + dai);
      return [[...v.el.querySelectorAll(".vua-sua")].map((e) => e.textContent.replace(/\\u00a0/g, " ")), v.el.querySelector(".van-ban").lastChild.textContent === dai]; }""")
    assert r == [["Lãi 6 đ."], True]


def test_buoc_hong_ma_zero_da_vuot_qua_thi_khong_nam_tren_cau_tra_loi_dung(p):  # noqa: F811
    r = p.evaluate("""async () => {
      const { taoTinZero } = await import("/web/js/tin.js"), buoc = [{ ma: "a", nhan: "Đọc tệp", trang_thai: "loi", ket_qua: "hỏng" }, { ma: "b", nhan: "Đọc lại tệp", trang_thai: "xong", ket_qua: "ok" }];
      const ve = (kiem, trang_thai = "xong") => { const v = taoTinZero({ ma: "x", trang_thai, chu: "Lãi 5 đ.", luc: Date.now(), ms: 1000, buoc, kiem }, [], { doi() {} }); return [v.el.querySelector(".gom > summary").textContent, v.el.querySelectorAll(".gom .buoc.loi").length]; };
      return [ve({ ket_qua: "dat", dieu: [] }), ve({ ket_qua: "con_nghi", dieu: [{ loai: "model", chi_tiet: "x" }] }), ve(null, "dung")]; }""")
    assert r == [["Zero đã làm 2 bước", 1], ["Zero đã làm 2 bước, 1 bước lỗi", 1], ["Zero đã làm 2 bước, 1 bước lỗi", 1]]


def test_danh_sach_tiep_so_van_la_danh_sach_con_nam_dung_dau_dong_thi_khong(p):  # noqa: F811
    r = p.evaluate("""async (cac) => { const { veVao } = await import("/web/js/markdown.js"); return cac.map((c) => { const o = document.createElement("div"); veVao(o, c); return [...o.children].map((e) => e.tagName + (e.start > 1 ? e.start : "") + (e.children.length > 1 ? "x" + e.children.length : "")); }); }""",
                   ["**Dọn dẹp**\n6. Lau máy\n7. Rửa phin", "Nhóm hai\n6. Lau máy\n7. Rửa phin", "**Dọn dẹp**\n6. Lau máy", "Tiệm mở từ năm\n2005. Từ đó tới nay vẫn một chỗ.", "Ghi chú\n12. Một câu lẻ"])
    assert r == [["P", "OL6x2"], ["P", "OL6x2"], ["P", "OL6"], ["P"], ["P"]]


def test_viet_tiep_ma_man_con_cho_thi_man_dung_yen(p):  # noqa: F811
    hoi(p, "ngu")
    expect(p.locator(".zero .van-ban")).to_have_text("Đang làm dở")
    p.keyboard.press("Escape")
    nut = p.get_by_role("button", name="Viết tiếp")
    expect(nut).to_be_visible()
    p.wait_for_timeout(350)  # lúc gửi câu đầu còn đang trượt
    cho = "document.querySelector('.zero .van-ban').getBoundingClientRect().top"
    truoc = p.evaluate(cho)
    # canh suốt quãng nối: chữ đang dở ở nguyên tới khi chữ mới nối vào, không lúc nào bài trống. Đo một lần sau khi bấm thì lúc máy nhanh chữ mới đã về trước khi kịp đo.
    p.evaluate("() => { window.__trong = 0; new MutationObserver(() => { const e = document.querySelector('.zero .van-ban'); if (!e || !e.textContent.startsWith('Đang làm')) window.__trong++; }).observe(document.body, { subtree: true, childList: true, characterData: true }); }")
    nut.click()
    expect(p.locator(".dang-chay")).to_be_visible()
    expect(p.locator(".zero .van-ban")).to_contain_text("không lặp lại phần đã viết", timeout=15_000)
    assert p.evaluate("window.__trong") == 0
    assert abs(p.evaluate(cho) - truoc) < 2


def test_tep_dang_xem_khong_bam_sang_cuoc_moi(p, tam):  # noqa: F811
    hoi(p, "zero ghi_bang " + json.dumps({"tep": "Bám theo.xlsx", "viec": [{"trang": "A", "dong": [["Món", "Giá"], ["Trà", 5]]}]}, ensure_ascii=False))
    p.locator(".the-tep").get_by_role("button", name="Mở").click()
    ngan, chip = p.locator(".ngan-xem"), p.locator(".tep-dang-mo button")
    expect(ngan.locator(".tep-bang")).to_be_visible()
    expect(chip.first).to_be_visible()
    hoi(p, "noi câu cùng cuộc")
    expect(p.locator(".zero .tin-nut")).to_have_count(2)
    expect(ngan).to_be_visible()  # vẫn cuộc đó thì tệp ở lại
    p.get_by_role("link", name="Cuộc mới").first.click()
    expect(ngan).to_be_hidden()
    expect(chip).to_have_count(0)
    hoi(p, "nhac lai chuyện khác")
    expect(p.locator(".zero .tin-nut")).to_have_count(1)
    ht = p.url.rsplit("/", 1)[-1]
    bo = tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]
    assert "tep_mo" not in kho.mot(bo, "SELECT vet FROM tin WHERE hoi_thoai=? AND vai='nguoi'", ht)["vet"]


def test_esc_luc_o_soan_trong_thi_dong_ngan_tep(p):  # noqa: F811
    hoi(p, "zero ghi_bang " + json.dumps({"tep": "Đóng nhanh.xlsx", "viec": [{"trang": "A", "dong": [["Món", "Giá"], ["Trà", 5]]}]}, ensure_ascii=False))
    p.locator(".the-tep").get_by_role("button", name="Mở").click()
    ngan, o = p.locator(".ngan-xem"), p.locator(".soan textarea")
    expect(ngan.locator(".tep-bang")).to_be_visible()
    expect(p.locator(".zero .tin-nut")).to_be_visible()
    o.fill("đang gõ")
    o.press("Escape")
    expect(ngan).to_be_visible()
    o.fill("")
    o.press("Escape")
    expect(ngan).to_be_hidden()


def test_trinh_doc_man_hinh_nghe_viec_dang_lam_va_cau_tra_loi(p, tmp_path):  # noqa: F811
    tep, noi = tmp_path / "xong.txt", p.locator(".chat > .an-mat[role=status]")
    hoi(p, f"nghi {tep.as_posix()}")
    expect(noi).to_have_text(re.compile("đang nghĩ|Cộng từng món|Đếm lại ba món"))
    tep.write_text("x")
    expect(noi).to_have_text(re.compile(r"^Zero đã trả lời\. \S"), timeout=15_000)


def test_dong_ngan_xem_tep_thu_ve_the_va_con_the(p):  # noqa: F811
    hoi(p, "zero ghi_bang " + json.dumps({"tep": "Thu gọn.xlsx", "viec": [{"trang": "A", "dong": [["Món", "Giá"], ["Trà", 5]]}]}, ensure_ascii=False))
    the = p.locator(".the-tep")
    the.get_by_role("button", name="Mở").click()
    ngan = p.locator(".ngan-xem")
    expect(ngan.locator(".tep-bang")).to_be_visible()
    ngan.get_by_role("button", name="Đóng", exact=True).click()
    expect(ngan).to_be_hidden()
    p.wait_for_function("!document.querySelector('.the-tep').style.viewTransitionName")
