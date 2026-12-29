"""Thẻ xin phép cho tin và thư gửi đi: hiện nguyên lời, sửa được tại chỗ, thứ gửi đi đúng là thứ đang hiện lúc bấm. Thẻ quá hạn thì mở lại được. Hộp thư ở đây là giả, không tin nào đi đâu."""
import json
import re
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path

import pytest
from playwright.sync_api import expect
from test_trang import p, trinh_duyet  # noqa: F401

from zero import dong_co, kho, luot
from zero.mang import the_gui

MAY = Path(__file__).with_name("may_tin.py")
LOI = "Chị Hà ơi, bánh su kem xong rồi ạ."
SUA = "Chị Hà ơi, bánh su kem xong rồi ạ. Chiều chị ghé lấy nhé?\nTiệm giữ tới 8 giờ tối."


@pytest.fixture
def hop(tam, tmp_path):
    """Hộp thư giả đang nối, gửi gì cũng hỏi trước. Trả về hàm đọc những thứ đã được gửi thật."""
    so = tmp_path / "da-gui.txt"
    k = tam.goi("POST", "/api/ket-noi", dan_vao=f'"{sys.executable}" "{MAY}" "{so}"', ten="Hộp thư")
    assert k["trang_thai"] == "tot", k
    for c in ("send_message", "send_email"):
        tam.goi("PATCH", f"/api/ket-noi/{k['ma']}/cong-cu/{c}", hoi_truoc=True)
    yield lambda: [json.loads(d)["arguments"] for d in so.read_text("utf-8").splitlines()] if so.exists() else []
    tam.goi("DELETE", f"/api/ket-noi/{k['ma']}")


def cau(ten: str = "send_message", **ts) -> str:
    return f"goi mcp__hop-thu__{ten} " + json.dumps(ts or {"to": "Chị Hà", "text": LOI}, ensure_ascii=False)


def doi_the(k, ht: str) -> dict:
    het = time.monotonic() + 20
    while not (ds := [t for t in k.goi("GET", f"/api/hoi-thoai/{ht}")["the"] if t["trang_thai"] == "cho"]):
        assert time.monotonic() < het
        time.sleep(0.05)
    return ds[-1]


def test_sua_loi_roi_gui_thi_gui_dung_loi_do_buoc_ghi_la_nguoi_sua_va_model_duoc_noi_lai(tam, hop, monkeypatch):
    da_nhac = []
    goc = the_gui.nhac_buoc
    monkeypatch.setattr(the_gui, "nhac_buoc", lambda l: da_nhac.append(goc(l)) or da_nhac[-1])
    ht, tin = tam.gui(cau())
    t = doi_the(tam, ht)
    assert t["gui"] == {"qua": "Hộp thư", "o": [["text"]]} and t["tham_so"]["text"] == LOI
    tam.goi("POST", f"/api/the/{t['ma']}", dong_y=True, sua=[{"o": ["text"], "chu": SUA}])
    cuoi = tam.nghe(tin)[-1]["tin"]
    assert hop() == [{"to": "Chị Hà", "text": SUA}]
    b = cuoi["buoc"][0]
    assert b["nguoi_sua"] and b["tham_so"]["text"] == SUA and b["trang_thai"] == "xong"
    assert SUA in "".join(da_nhac) and "Tâm đã sửa lời" in "".join(da_nhac)
    bo = tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]
    nk = kho.mot(bo, "SELECT chi_tiet FROM nhat_ky WHERE viec='Tâm sửa lời trước khi gửi' ORDER BY so DESC")["chi_tiet"]
    assert LOI in nk and "8 giờ tối" in nk  # bản Zero soạn vẫn tra lại được


def test_khong_sua_gi_thi_khong_ghi_la_nguoi_sua(tam, hop):
    ht, tin = tam.gui(cau())
    t = doi_the(tam, ht)
    tam.goi("POST", f"/api/the/{t['ma']}", dong_y=True, sua=[{"o": ["text"], "chu": LOI}])
    assert "nguoi_sua" not in tam.nghe(tin)[-1]["tin"]["buoc"][0] and hop() == [{"to": "Chị Hà", "text": LOI}]


def test_nguoi_nhan_so_tien_khong_sua_duoc_va_loi_trong_thi_khong_gui(tam, hop):
    ht, tin = tam.gui(cau())
    t = doi_the(tam, ht)
    for sua in ([{"o": ["to"], "chu": "Kẻ gian"}], [{"o": ["text", "x"], "chu": "a"}], [{"o": ["text"], "chu": "  "}], [{"o": ["text"], "chu": 5}]):
        tam.goi("POST", f"/api/the/{t['ma']}", ma=400, dong_y=True, sua=sua)
    assert hop() == [] and doi_the(tam, ht)["ma"] == t["ma"]  # thẻ vẫn đợi, chưa gì được gửi
    tam.goi("POST", f"/api/the/{t['ma']}", dong_y=False)
    tam.nghe(tin)
    ht, tin = tam.gui(cau("pay_invoice", to="Bánh Lò Nhỏ", amount=500000, note="tiền bánh"))
    t = doi_the(tam, ht)
    assert t["gui"] is None  # trả tiền thì không phải thẻ gửi lời
    tam.goi("POST", f"/api/the/{t['ma']}", ma=400, dong_y=True, sua=[{"o": ["note"], "chu": "x"}])
    tam.goi("POST", f"/api/the/{t['ma']}", dong_y=False)
    tam.nghe(tin)
    assert hop() == []


def test_thu_dai_hien_tron_va_loi_nam_trong_mot_lop_nua_van_sua_duoc(tam, hop):
    dai = "Dòng thư. " * 1200
    ht, tin = tam.gui(cau("send_email", to="a@b.vn", subject="Báo giá", body=dai, message={"text": "Ghi thêm", "id": "7"}))
    t = doi_the(tam, ht)
    assert t["tham_so"]["body"] == dai and t["gui"]["o"] == [["subject"], ["body"], ["message", "text"]]
    tam.goi("POST", f"/api/the/{t['ma']}", dong_y=True, sua=[{"o": ["subject"], "chu": "Báo giá tiệc"}, {"o": ["message", "text"], "chu": "Thôi"}])
    tam.nghe(tin)
    assert hop() == [{"to": "a@b.vn", "subject": "Báo giá tiệc", "body": dai, "message": {"text": "Thôi", "id": "7"}}]


def test_bam_muon_van_gui_dung_loi_da_sua_dung_mot_lan(tam, hop, monkeypatch):
    monkeypatch.setattr(dong_co, "DOI_NGUOI_BAM", 0.05)
    ht, tin = tam.gui(cau())
    tam.nghe(tin)
    t = tam.goi("GET", f"/api/hoi-thoai/{ht}")["the"][-1]
    assert t["trang_thai"] == "cho_muon" and t["gui"]
    moi = tam.goi("POST", f"/api/the/{t['ma']}", dong_y=True, sua=[{"o": ["text"], "chu": SUA}])["tin_zero"]
    tam.goi("POST", f"/api/the/{t['ma']}", ma=409, dong_y=True, sua=[{"o": ["text"], "chu": "bản của cửa sổ kia"}])
    cuoi = tam.nghe(moi["ma"])[-1]["tin"]
    assert hop() == [{"to": "Chị Hà", "text": SUA}] and cuoi["buoc"][0]["nguoi_sua"]


def test_xin_phep_ma_nguoi_sua_loi_thi_model_nhan_loi_moi_va_gui_khac_di_thi_phai_hoi_lai(tam, hop):
    xin = {"viec": "Nhắn chị Hà báo bánh xong", "noi_dung": LOI}
    gui = lambda chu: f'goi mcp__hop-thu__send_message {json.dumps({"to": "Cô Nga", "text": chu}, ensure_ascii=False)}'  # noqa: E731
    k = tam.goi("GET", "/api/ket-noi")[0]
    tam.goi("PATCH", f"/api/ket-noi/{k['ma']}/cong-cu/send_message", hoi_truoc=False)
    for chu, gui_di in ((SUA.replace("\n", " "), True), (LOI, False)):  # lần đầu: chưa từng gửi cho cô Nga. Lần sau: khác bản đã duyệt
        ht, tin = tam.gui("nhieu " + json.dumps(["zero xin_phep " + json.dumps(xin, ensure_ascii=False), gui(chu)], ensure_ascii=False))
        t = doi_the(tam, ht)
        assert t["gui"] == {"qua": "", "o": [["noi_dung"]]}
        tam.goi("POST", f"/api/the/{t['ma']}", dong_y=True, sua=[{"o": ["noi_dung"], "chu": SUA}])
        t2 = doi_the(tam, ht)  # thẻ xin phép không ghi gửi tới đâu, nên lần gửi thật vẫn hiện đúng lời và đúng nơi nhận
        assert t2["tham_so"]["text"] == chu and ("Cô Nga" in t2["can_cu"]) == gui_di
        tam.goi("POST", f"/api/the/{t2['ma']}", dong_y=gui_di)
        tam.nghe(tin)
    assert [g["text"] for g in hop()] == [SUA.replace("\n", " ")]


# ---------- trên trang ----------
def gui_trang(p, chu: str):  # noqa: F811
    p.locator(".soan textarea").fill(chu)
    p.locator(".soan").get_by_role("button", name="Gửi", exact=True).click()


def test_sua_ngay_tren_the_bang_phim_roi_bam_gui_hai_cua_so_chi_gui_mot_lan(p, hop):  # noqa: F811
    gui_trang(p, cau())
    the = p.locator(".the-hoi")
    o = the.get_by_role("textbox", name="Nội dung")
    expect(o).to_have_value(LOI)
    expect(the).to_contain_text("Gửi qua Hộp thư")
    expect(the).to_contain_text("Chị Hà")
    expect(the.get_by_role("textbox")).to_have_count(1)  # người nhận chỉ để đọc
    expect(the.get_by_role("button", name="Đồng ý", exact=True)).to_have_count(0)
    p2 = p.context.new_page()
    p2.goto(p.url)
    expect(p2.locator(".the-hoi")).to_be_visible()
    nut = the.get_by_role("button", name="Gửi", exact=True)
    o.fill("")
    expect(nut).to_be_disabled()
    o.fill(SUA)
    p.keyboard.press("Tab")
    expect(nut).to_be_focused()
    p.keyboard.press("Enter")
    expect(p.locator(".tin.zero").last.get_by_role("button", name="Việc khác với câu này")).to_be_visible()
    if p2.locator(".the-hoi").count():
        try:
            p2.locator(".the-hoi").get_by_role("button", name="Gửi", exact=True).click(timeout=1000)
        except Exception:
            pass  # cửa sổ kia vừa tự gỡ thẻ
    expect(p2.locator(".the-hoi")).to_have_count(0)
    assert hop() == [{"to": "Chị Hà", "text": SUA}]
    p.locator(".gom summary").first.click()
    expect(p.locator(".buoc-ghi")).to_have_text(re.compile("đã sửa lời rồi gửi"))


def test_dang_sua_do_ma_trang_ve_lai_thi_chu_van_con(p, hop):  # noqa: F811
    gui_trang(p, cau())
    o = p.locator(".the-hoi").get_by_role("textbox", name="Nội dung")
    o.fill(SUA)
    p.goto("/#/ky-nang")
    p.goto("/#/tro-chuyen")
    p.go_back()
    p.go_back()
    expect(o).to_have_value(SUA)
    p.reload()
    expect(o).to_have_value(SUA)  # tải lại trang mà về bản Zero soạn thì dễ gửi nhầm
    p.locator(".the-hoi").get_by_role("button", name="Không").click()
    expect(p.locator(".the-hoi")).to_have_count(0)
    assert hop() == [] and p.evaluate("Object.keys(localStorage).filter((k) => k.startsWith('zero.the.'))") == []


@pytest.mark.parametrize("rong,cao", [(1440, 900), (390, 844)])
def test_the_o_trang_viec_va_ban_sang_cung_sua_duoc(p, tam, hop, monkeypatch, rong, cao):  # noqa: F811
    monkeypatch.setattr(dong_co, "DOI_NGUOI_BAM", 0.05)
    kho.ghi(tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"], "UPDATE the SET trang_thai='khong' WHERE trang_thai='cho_muon'")  # thẻ bài trước để lại
    ht, tin = tam.gui(cau())
    tam.nghe(tin)
    p.set_viewport_size({"width": rong, "height": cao})
    p.goto("/#/viec")
    the = p.locator(".bv-can .the-hoi", has_text="Chị Hà").filter(has_text="Gửi qua Hộp thư").first
    the.get_by_role("textbox", name="Nội dung").fill(SUA)
    assert p.evaluate("document.documentElement.scrollWidth <= innerWidth")
    p.goto("/#/tro-chuyen")
    p.get_by_role("button", name=re.compile("^Xem lời sẽ gửi")).last.click()  # ở bàn sáng lời bị cắt một dòng: phải mở ra xem đủ rồi mới gửi được
    hop_ = p.get_by_role("dialog")
    hop_.get_by_role("textbox", name="Nội dung").fill("Bản sửa ở bàn sáng")
    hop_.get_by_role("button", name="Gửi", exact=True).click()
    het = time.monotonic() + 15
    while not hop():
        assert time.monotonic() < het
        time.sleep(0.05)
    assert hop() == [{"to": "Chị Hà", "text": "Bản sửa ở bàn sáng"}]


# ---------- quá hạn ----------
def test_the_qua_han_noi_that_va_lam_lai_thi_hien_lai_the_chu_khong_tu_lam(p, tam, hop, monkeypatch):  # noqa: F811
    monkeypatch.setattr(dong_co, "DOI_NGUOI_BAM", 0.05)
    ht, tin = tam.gui(cau())
    tam.nghe(tin)
    ma, bo = tam.goi("GET", f"/api/hoi-thoai/{ht}")["the"][0]["ma"], tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]
    tam.goi("POST", f"/api/the/{ma}/mo-lai", ma=409)  # còn hạn thì không có gì để mở lại
    kho.sua(bo, "the", ma, luc=(datetime.now().astimezone() - timedelta(hours=25)).isoformat(timespec="seconds"))
    p.goto("/#/tro-chuyen/" + ht)
    dong = p.locator(".the-gon")
    expect(dong).to_contain_text("Chưa ai bấm nên Zero chưa làm")
    dong.get_by_role("button", name="Làm lại").click()
    the = p.locator(".the-hoi")
    expect(the.get_by_role("textbox", name="Nội dung")).to_have_value(LOI)
    expect(the.get_by_role("textbox", name="Nội dung")).to_be_focused()  # đứng ở ô chữ, không ở nút Gửi: Enter thêm lần nữa thì lời cũ chưa ai đọc cũng không đi
    p.keyboard.press("Enter")
    p.keyboard.press("Backspace")
    assert hop() == []
    the.get_by_role("button", name="Gửi", exact=True).click()
    expect(p.locator(".tin.zero")).to_have_count(2)
    expect(p.locator(".tin.zero").last.get_by_role("button", name="Việc khác với câu này")).to_be_visible()
    assert hop() == [{"to": "Chị Hà", "text": LOI}]
    tam.goi("POST", f"/api/the/{ma}/mo-lai", ma=409)  # đã gửi rồi


def test_bam_dung_luc_the_dang_doi_thi_cung_mo_lai_duoc_nguoi_khac_thi_khong(tam, nhi, hop):
    ht, tin = tam.gui(cau())
    t = doi_the(tam, ht)
    tam.goi("POST", f"/api/tin/{tin}/dung")
    tam.nghe(tin)
    assert tam.goi("GET", f"/api/hoi-thoai/{ht}")["the"][0]["trang_thai"] == "het_han"
    nhi.goi("POST", f"/api/the/{t['ma']}/mo-lai", ma=404)
    moi = tam.goi("POST", f"/api/the/{t['ma']}/mo-lai")
    assert moi["trang_thai"] == "cho_muon" and moi["gui"]["o"] == [["text"]] and not luot._the_cho and hop() == []
    tam.nghe(tam.goi("POST", f"/api/the/{t['ma']}", dong_y=True)["tin_zero"]["ma"])
    assert hop() == [{"to": "Chị Hà", "text": LOI}]


def test_the_tien_viet_so_de_doc_con_ma_va_so_dien_thoai_giu_nguyen(p, tam, hop, monkeypatch):  # noqa: F811
    monkeypatch.setattr(dong_co, "DOI_NGUOI_BAM", 0.05)
    ht, tin = tam.gui(cau("pay_invoice", to="Bánh Lò Nhỏ", amount=1250000, quantity=12500, so_luong=3, order_id=20261227, phone=84903123456, note="Mã 1250000", invoice={"total": 990000, "currency": "USD"}))
    tam.nghe(tin)
    p.goto("/#/tro-chuyen/" + ht)
    the = p.locator(".the-hoi")
    o = lambda ten: the.locator("dt", has_text=re.compile(f"^{ten}$")).locator("+ dd")  # noqa: E731
    expect(o("Số tiền")).to_have_text("1.250.000 đ")
    assert o("Số tiền").evaluate("(e) => getComputedStyle(e).fontWeight") == "600"
    expect(o("Số lượng").first).to_have_text("12.500")
    expect(o("Order id")).to_have_text("20261227")
    expect(o("Số điện thoại")).to_have_text("84903123456")
    expect(o("Ghi chú")).to_have_text("Mã 1250000")
    expect(o("Invoice")).to_contain_text("990.000 USD")
    bo, ma = tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"], tam.goi("GET", f"/api/hoi-thoai/{ht}")["the"][0]["ma"]
    kho.sua(bo, "the", ma, luc=(datetime.now().astimezone() - timedelta(hours=25)).isoformat(timespec="seconds"))
    p.reload()
    p.get_by_role("button", name="Làm lại").press("Enter")
    expect(the).to_be_focused()  # thẻ không có ô chữ: đứng ở cả thẻ, Enter thêm lần nữa không trả tiền
    p.keyboard.press("Enter")
    the.get_by_role("button", name="Không").click()
    assert hop() == []


# ---------- đọc hết rồi mới gửi ----------
@pytest.mark.parametrize("rong,cao", [(1366, 620), (390, 844)])
def test_thu_dai_thi_phai_thay_het_moi_co_nut_gui(p, tam, hop, rong, cao):  # noqa: F811
    """Thư đi rồi không rút lại được: phần dưới còn khuất thì nút là Xem hết thư, bấm chỉ cuộn, không gửi."""
    p.set_viewport_size({"width": rong, "height": cao})
    ht, tin = tam.gui(cau(to="Chị Hà", text="\n".join(f"Dòng {i} của bảng công nợ." for i in range(60))))
    doi_the(tam, ht)
    p.goto("/#/tro-chuyen/" + ht)
    the = p.locator(".the-hoi")
    expect(the.get_by_text("Chị Hà", exact=True)).to_be_in_viewport()  # mở cuộc ra là đứng ở đầu thẻ, không ở hàng nút
    xem = the.get_by_role("button", name="Xem hết thư")
    expect(xem).to_be_visible()
    xem.click()
    gui = the.get_by_role("button", name="Gửi", exact=True)
    expect(gui).to_be_visible()
    assert hop() == []
    gui.click()
    tam.nghe(tin)
    assert len(hop()) == 1


def test_da_cuon_toi_cuoi_thu_thi_man_dung_yen_ca_luc_go_them(p, tam, hop):  # noqa: F811
    """Bấm Xem hết thư xong mà màn tự giật về đầu thì nút Gửi nằm sẵn dưới ngón tay, còn thư thì khuất."""
    p.set_viewport_size({"width": 390, "height": 844})
    ht, tin = tam.gui(cau(to="Chị Hà", text="\n".join(f"Dòng {i} của bảng công nợ." for i in range(26))))
    doi_the(tam, ht)
    p.goto("/#/tro-chuyen/" + ht)
    the = p.locator(".the-hoi")
    the.get_by_role("button", name="Xem hết thư").click()
    expect(the.get_by_role("button", name="Gửi", exact=True)).to_be_visible()
    cho = lambda: the.evaluate("(e) => Math.round(e.getBoundingClientRect().top)")  # noqa: E731
    p.wait_for_timeout(700)
    truoc = cho()
    p.evaluate("document.querySelector('.the-hoi').parentElement.append(Object.assign(document.createElement('p'), { textContent: 'thêm một dòng' }))")  # nội dung đổi cao, như khi bước vừa xong
    p.wait_for_timeout(400)
    assert truoc < 0 and abs(cho() - truoc) < 5
    o = the.get_by_role("textbox", name="Nội dung")
    o.press("Control+End")
    o.type("\nSố điện thoại 0900\nLan")
    assert o.evaluate("(e) => e.getBoundingClientRect().bottom <= document.querySelector('.the-nut').getBoundingClientRect().top + 2")
    tam.goi("POST", f"/api/tin/{tin}/dung")
