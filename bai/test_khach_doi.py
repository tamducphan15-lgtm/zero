"""Hỏi "khách nào đang đợi" là có hàng thẻ ngay trong chat: người đọc rồi bấm Gửi, mỗi câu tới đúng người và chỉ một lần. Model không gửi được câu nào."""
import asyncio
import re
from concurrent.futures import ThreadPoolExecutor
from types import SimpleNamespace

import pytest
from playwright.sync_api import expect
from test_bot_khach import THIEU
from test_khach import ban, fb, hang, nao, noi  # noqa: F401
from test_telegram import doi
from test_trang import p, trinh_duyet  # noqa: F401

from zero import kho
from zero.mang import don_khach, khach, khach_doi

HOI_DON = "Tiệm có xuất hoá đơn không đáp: " + THIEU % ("hoá đơn", "xuất hoá đơn", "Tiệm có xuất hoá đơn không", "xuất hoá đơn") + ' biết rồi [xuất hoá đơn: Có, trong ngày]: {"tra_loi": "Dạ tiệm có xuất hoá đơn trong ngày ạ", "loai": "hoi", "cau_hoi": [{"hoi": "Tiệm có xuất hoá đơn không", "y": "xuất hoá đơn", "dap": "Dạ tiệm có xuất hoá đơn trong ngày", "nguon": "{nguon}"}]}'


@pytest.fixture
def tiem(tam, fb, hang, nao):  # noqa: F811
    """Tiệm có một bot để Tắt, nối Messenger giả. `khach(tên, câu)`: một khách mới nhắn tới, trả mã cuộc. `toi(tên)`: các câu kênh giả đã nhận cho khách đó."""
    kho.ghi(nao, "UPDATE kh_cuoc SET cho_luc='', can=''")
    bot, so = tam.goi("POST", "/api/bot-khach", ten="Bé Mây", dat={"viec": "moi", "shop": "Tiệm Mây"})["ma"], {}

    class Tiem:
        bo = nao

        def nhan(self, ten: str, chu: str) -> str:
            ai = so.setdefault(ten, f"kd{len(so)}{bot}")
            truoc = kho.mot(nao, "SELECT count(*) n FROM kh_tin")["n"]
            ban(fb, hang.tin_messenger(ai, chu))
            doi(lambda: kho.mot(nao, "SELECT count(*) n FROM kh_tin")["n"] > truoc)
            c = kho.mot(nao, "SELECT ma, khach FROM kh_cuoc WHERE ngoai=?", ai)
            tam.goi("PATCH", f"/api/khach/ho-so/{c['khach']}", ten=ten)
            return c["ma"]

        def toi(self, ten: str) -> list[str]:
            return [g["chu"] for g in hang.gui if g["toi"] == so[ten]]

        def the(self, *ma: str) -> list[dict]:
            return tam.goi("GET", "/api/khach-doi?ma=" + ",".join(ma))["the"]

        def soan(self, *ma: str) -> list[dict]:
            for m in ma:
                tam.goi("POST", f"/api/bot-khach/soan/{m}", san=True)
            return self.the(*ma)
    yield Tiem()
    hang.hong = None
    tam.goi("DELETE", f"/api/bot-khach/{bot}")


# ---------- hỏi thế nào thì bày hàng thẻ ----------
@pytest.mark.parametrize("cau", ["Khách nào đang đợi", "khach nao dang doi", "Khách nào đang đợi, cần trả lời gì trước", "có ai đang chờ trả lời không em", "Trả lời khách giúp anh", "trả lời hết khách đi", "Còn mấy khách đang đợi vậy?", "mấy khách chưa trả lời", "Khách nào cần trả lời?"])
def test_hoi_hang_khach_thi_bay_the(cau):
    assert khach_doi.hoi_hang(cau)


@pytest.mark.parametrize("cau", ["Trả lời khách Ngọc là còn bánh nhé", "Cách trả lời khách khó tính", "Khách nào cho tiền boa nhiều nhất", "Khách hàng thân thiết của mình là ai", "Doanh thu tuần này", "Viết bài trả lời khách hàng chê cà phê"])
def test_hoi_chuyen_khac_ve_khach_thi_khong_bay(cau):
    assert not khach_doi.hoi_hang(cau)


def test_hoi_xong_thi_the_nam_san_doi_lau_nhat_dung_dau_va_khach_chua_nhan_gi(tam, tiem):
    a, b = tiem.nhan("Chị Hà", "Muối Mây bao nhiêu đáp: Dạ Muối Mây có hai cỡ ạ"), tiem.nhan("Anh Bảo", HOI_DON)
    kho.ghi(tiem.bo, "UPDATE kh_cuoc SET cho_luc='2026-01-01T08:00:00+07:00' WHERE ma=?", b)
    t = tam.hoi("Khách nào đang đợi")
    assert t["mang"]["khach_doi"] == {"ma": [b, a]}
    ha = doi(lambda: (x := {c["ma"]: c for c in tiem.the(a, b)}) and x[a]["nhap"] and x[b]["nhap"] and x, 15)
    assert ha[a]["vuong"] == "" and ha[a]["nhap"]["chu"] == "Dạ Muối Mây có hai cỡ ạ"
    assert "chưa biết: xuất hoá đơn" in ha[b]["vuong"]
    assert tiem.toi("Chị Hà") == tiem.toi("Anh Bảo") == []


def test_model_goi_tra_loi_khach_thi_loi_nam_tren_the_nguoi_bam_moi_gui(tam, tiem):
    ma = tiem.nhan("Ngọc", "Trà đào còn không đáp: Dạ còn ạ")
    t = tam.hoi(f'zero tra_loi_khach {{"ma": "{ma}", "chu": "Dạ còn 5 ly ạ"}}')
    assert "CHƯA gửi" in t["buoc"][-1]["ket_qua"] and t["mang"]["khach_doi"]["ma"] == [ma]
    [c] = tiem.the(ma)
    assert c["nhap"]["chu"] == "Dạ còn 5 ly ạ" and tiem.toi("Ngọc") == []
    tam.goi("POST", f"/api/khach/cuoc/{ma}/gui", chu=c["nhap"]["chu"], moc=c["moc"])
    assert tiem.toi("Ngọc") == ["Dạ còn 5 ly ạ"]


def test_nhan_tu_telegram_nho_tra_loi_khach_chung_chung_thi_zero_cung_chi_soan(tiem):
    ma = tiem.nhan("Ngọc", "Trà đào còn không đáp: Dạ còn ạ")
    l = SimpleNamespace(bo_nao=tiem.bo, nguoi={"ma": "x"}, nen=False, thu=False, thoai=False, tg={"chat": 1}, hoi={"chu": "Trả lời khách giúp anh"}, the_duyet=None)
    assert "CHƯA gửi" in asyncio.run(khach.goi(l, "tra_loi_khach", {"ma": ma, "chu": "Dạ còn ạ"}))
    assert tiem.toi("Ngọc") == [] and tiem.the(ma)[0]["nhap"]["chu"] == "Dạ còn ạ"


# ---------- không gửi câu cũ, không gửi hai lần ----------
def test_khach_nhan_them_hay_don_vua_doi_thi_cau_cu_khong_toi_khach(tam, tiem):
    ma = tiem.nhan("Vy", "Giữ em 2 bánh đáp: Dạ em giữ 2 bánh ạ")
    [c] = tiem.soan(ma)
    tiem.nhan("Vy", "à thôi 5 bánh đáp: Dạ em giữ 5 bánh ạ")
    r = tam.goi("POST", f"/api/khach/cuoc/{ma}/gui", 409, chu=c["nhap"]["chu"], moc=c["moc"])
    assert "vừa nhắn thêm" in r["loi"] and tiem.toi("Vy") == []
    [c] = tiem.soan(ma)
    assert c["nhap"]["chu"] == "Dạ em giữ 5 bánh ạ"
    don = don_khach._them(tiem.bo, "don", kho.mot(tiem.bo, "SELECT * FROM kh_cuoc WHERE ma=?", ma), {"mon": [{"ten": "Bánh su", "sl": 5, "gia": 12000, "ghi": ""}], "luc": "", "ten": "Vy", "dien_thoai": "", "dia_chi": "", "ghi": "", "lay": True})
    con_dung = tiem.the(ma)[0]["moc"]
    tam.goi("PATCH", f"/api/don-khach/{don}", luc="3 giờ chiều mai")
    assert "Đơn" in tam.goi("POST", f"/api/khach/cuoc/{ma}/gui", 409, chu="Dạ em giữ 5 bánh ạ", moc=con_dung)["loi"]
    assert tiem.toi("Vy") == []
    tam.goi("POST", f"/api/don-khach/{don}/bo")


def test_bam_nhieu_lan_cung_luc_van_chi_mot_cau_va_nguoi_khac_tra_roi_thi_thoi(tam, tiem):
    ma = tiem.nhan("Phúc", "Mấy giờ mở cửa đáp: Dạ sáu giờ rưỡi ạ")
    [c] = tiem.soan(ma)
    with ThreadPoolExecutor(5) as nhom:
        kq = list(nhom.map(lambda _: tam.http.post(f"/api/khach/cuoc/{ma}/gui", json={"chu": c["nhap"]["chu"], "moc": c["moc"]}).status_code, range(5)))
    assert sorted(kq) == [200, 409, 409, 409, 409] and tiem.toi("Phúc") == ["Dạ sáu giờ rưỡi ạ"]
    [c] = tiem.the(ma)
    assert not c["mo"] and c["tra"]["chu"] == "Dạ sáu giờ rưỡi ạ"


def test_kenh_hong_thi_giu_lai_gui_lai_dung_mot_lan(tam, tiem, hang):  # noqa: F811
    ma = tiem.nhan("Thư", "Còn bàn không đáp: Dạ còn ạ")
    [c] = tiem.soan(ma)
    hang.hong = {"code": 551, "message": "x"}
    assert tam.goi("POST", f"/api/khach/cuoc/{ma}/gui", chu="Dạ còn ạ", moc=c["moc"])["trang_thai"] == "hong"
    [c] = tiem.the(ma)
    assert c["mo"] and c["tra"]["trang_thai"] == "hong" and tiem.toi("Thư") == []
    lai = lambda ma_=200: tam.goi("POST", f"/api/khach/tin/{c['tra']['ma']}/gui-lai", ma_, moc=c["moc"])  # noqa: E731
    lai()
    lai(409)
    assert tiem.toi("Thư") == ["Dạ còn ạ"]


def test_bo_nao_khac_khong_thay_the(nhi, tiem):
    ma = tiem.nhan("Khách kín", "Mành tre đáp: Dạ có ạ")
    r = nhi.goi("GET", "/api/khach-doi?ma=" + ma)
    assert r == {"the": [], "them": []}
    assert "khach_doi" not in (nhi.hoi("Khách nào đang đợi").get("mang") or {})


# ---------- trong trình duyệt ----------
def hoi(p, cau: str = "Khách nào đang đợi"):  # noqa: F811
    p.set_viewport_size({"width": 1440, "height": 900})
    if not p.locator(".soan textarea").is_visible():
        p.goto("/#/tro-chuyen")  # trợ lý khách mở ra là trang Khách
    o = p.get_by_role("textbox", name="Nhắn cho Zero")
    o.fill(cau)
    o.press("Enter")
    return p.locator(".hk").last


def the_cua(hk, ten: str):
    return hk.locator(".hk-the", has_text=ten)


def test_tra_loi_ca_hang_khach_ngay_trong_chat(p, tam, tiem):  # noqa: F811
    """Đáp một điều thì lời của khách đó tự đầy, khách khác cùng hỏi cũng đầy theo; gửi một loạt thì kể ai trước rồi mới gửi."""
    tiem.nhan("Anh Bảo", HOI_DON)
    tiem.nhan("Chị Hà", "Muối Mây bao nhiêu đáp: Dạ Muối Mây có hai cỡ ạ")
    tiem.nhan("Cô Năm", HOI_DON)
    hk = hoi(p)
    expect(hk.locator("h3")).to_have_text("3 khách đang đợi")
    expect(hk.locator(".hk-the.mo")).to_have_count(1)
    expect(the_cua(hk, "Chị Hà")).to_contain_text("Gửi được", timeout=15000)
    dien = hk.get_by_role("textbox", name="Xuất hoá đơn")
    expect(dien).to_be_visible(timeout=15000)
    expect(hk.get_by_role("button", name=re.compile("câu đã đủ"))).to_be_hidden()  # mới một câu đủ
    dien.fill("Có, trong ngày")
    dien.press("Enter")
    expect(hk.get_by_role("textbox", name="Trả lời Anh Bảo")).to_have_value("Dạ tiệm có xuất hoá đơn trong ngày ạ", timeout=20000)
    expect(the_cua(hk, "Cô Năm")).to_contain_text("Gửi được", timeout=20000)
    assert any("xuất hoá đơn: Có, trong ngày" in t.read_text("utf-8") for t in kho.thu_muc_tep(tiem.bo).rglob("dieu-da-day.md"))  # đúng tệp mà ô "Zero chưa biết" ở trang Khách ghi
    hk.get_by_role("button", name="Gửi 3 câu đã đủ").click()
    hop = hk.get_by_role("group", name="Sẽ gửi cho ai")
    expect(hop.locator("li")).to_have_count(3)
    expect(hop).to_contain_text("Chị Hà qua MessengerDạ Muối Mây có hai cỡ ạ")
    assert tiem.toi("Chị Hà") == []
    p.wait_for_timeout(600)
    hop.get_by_role("button", name="Gửi 3 câu").click()
    expect(hk.locator(".hk-ket")).to_contain_text("Đã gửi 3 câu", timeout=15000)
    expect(hk.locator("h3")).to_have_text("Đã trả lời hết")
    assert [tiem.toi(t) for t in ("Anh Bảo", "Chị Hà", "Cô Năm")] == [["Dạ tiệm có xuất hoá đơn trong ngày ạ"], ["Dạ Muối Mây có hai cỡ ạ"], ["Dạ tiệm có xuất hoá đơn trong ngày ạ"]]
    p.reload()  # mở lại cuộc: thẻ nói tình trạng bây giờ, không phải lúc hỏi
    expect(p.locator(".hk .hk-the.xong")).to_have_count(3, timeout=15000)
    tiem.nhan("Chị Hà", "Cỡ lớn nhé đáp: Dạ em ghi cỡ lớn ạ")
    expect(p.locator(".hk h3")).to_have_text("Còn 1 khách đang đợi", timeout=20000)


def test_ban_phim_sua_loi_ctrl_enter_gui_roi_sang_khach_ke(p, tiem):  # noqa: F811
    tiem.nhan("Một", "A đáp: Dạ một ạ")
    tiem.nhan("Hai", "B đáp: Dạ hộp quà 260.000đ ạ")
    hk = hoi(p)
    o = hk.get_by_role("textbox", name="Trả lời Một")
    expect(o).to_have_value("Dạ một ạ", timeout=15000)
    expect(the_cua(hk, "Hai")).to_contain_text("Đọc kỹ", timeout=15000)
    o.fill("Dạ một, em sửa ạ")
    o.press("Control+Enter")
    hai = hk.get_by_role("textbox", name="Trả lời Hai")
    expect(hai).to_be_focused()
    hai.press("Control+Enter")  # tay còn đè phím từ thẻ trước
    p.wait_for_timeout(600)
    hai.press("Control+Enter")  # giá chưa thấy trong tài liệu: lần đầu chỉ đưa mắt tới lời nhắc
    expect(hk.get_by_role("button", name="Gửi dù vậy")).to_be_visible()
    assert tiem.toi("Một") == ["Dạ một, em sửa ạ"] and tiem.toi("Hai") == []
    p.wait_for_timeout(600)
    hai.press("Control+Enter")
    expect(hk.locator("h3")).to_have_text("Đã trả lời hết", timeout=10000)
    expect(hk.locator("h3")).to_be_focused()
    assert tiem.toi("Hai") == ["Dạ hộp quà 260.000đ ạ"]


def test_dang_mo_the_ma_khach_nhan_them_hay_nguoi_khac_tra_thi_the_tu_noi(p, tam, tiem):  # noqa: F811
    tiem.nhan("Vy", "Giữ em 2 bánh đáp: Dạ em giữ 2 bánh ạ")
    tu = tiem.nhan("Tư", "Còn bàn không đáp: Dạ còn ạ")
    hk = hoi(p)
    o = hk.get_by_role("textbox", name="Trả lời Vy")
    expect(o).to_have_value("Dạ em giữ 2 bánh ạ", timeout=15000)
    o.fill("Dạ em giữ 2 bánh cho Vy nha")
    tiem.nhan("Vy", "à thôi 5 bánh đáp: Dạ em giữ 5 bánh ạ")
    expect(o).to_have_value("Dạ em giữ 5 bánh ạ", timeout=20000)
    expect(the_cua(hk, "Vy")).to_contain_text("Khách vừa nhắn thêm. Zero đã soạn lại.")
    hk.get_by_role("button", name="Lấy lại để sửa tiếp").click()  # chữ người đã gõ không mất
    expect(o).to_have_value("Dạ em giữ 2 bánh cho Vy nha")
    tam.gui_khach(tu, chu="Dạ còn hai bàn ạ")
    expect(the_cua(hk, "Tư")).to_contain_text("Đã trả lời", timeout=10000)
    expect(the_cua(hk, "Tư")).to_contain_text("Tâm: Dạ còn hai bàn ạ")
    assert tiem.toi("Vy") == [] and tiem.toi("Tư") == ["Dạ còn hai bàn ạ"]


def test_don_vua_doi_thi_loi_cu_rut_khoi_the_va_zero_soan_lai(p, tam, tiem):  # noqa: F811
    ma = tiem.nhan("Vy", "Giao em 2 bánh đáp: Dạ em ghi 2 bánh ạ")
    don = don_khach._them(tiem.bo, "don", kho.mot(tiem.bo, "SELECT * FROM kh_cuoc WHERE ma=?", ma), {"mon": [{"ten": "Bánh su", "sl": 2, "gia": 12000, "ghi": ""}], "luc": "", "ten": "Vy", "dien_thoai": "", "dia_chi": "", "ghi": "", "lay": True})
    hk = hoi(p)
    o = hk.get_by_role("textbox", name="Trả lời Vy")
    expect(o).to_have_value("Dạ em ghi 2 bánh ạ", timeout=15000)
    o.fill("Dạ em ghi 2 bánh cho Vy ạ")
    tam.goi("PATCH", f"/api/don-khach/{don}", luc="3 giờ chiều mai")
    expect(the_cua(hk, "Vy")).to_contain_text("Đơn vừa đổi. Zero đã soạn lại", timeout=20000)
    expect(o).to_have_value("Dạ em ghi 2 bánh ạ")
    assert tiem.toi("Vy") == []
    tam.goi("POST", f"/api/don-khach/{don}/bo")


def test_mot_cau_hong_giua_loat_thi_noi_ro_ai_va_thu_lai_duoc(p, tiem, hang):  # noqa: F811
    for t in ("Một", "Hai", "Ba"):
        tiem.nhan(t, f"{t} đáp: Dạ {t} ạ")
    hk = hoi(p)
    hk.get_by_role("button", name="Gửi 3 câu đã đủ").click(timeout=20000)
    hang.hong = {"code": 551, "message": "x"}
    p.wait_for_timeout(600)
    hk.get_by_role("button", name="Gửi 3 câu", exact=True).click()
    ket = hk.locator(".hk-ket")
    expect(ket).to_contain_text("Đã gửi 2 câu", timeout=15000)
    expect(ket).to_contain_text("Một chưa nhận được")
    expect(the_cua(hk, "Một").first).to_contain_text("Chưa gửi được")
    ket.get_by_role("button", name="Thử lại 1 câu").click()
    expect(hk.locator("h3")).to_have_text("Đã trả lời hết", timeout=15000)
    assert [tiem.toi(t) for t in ("Một", "Hai", "Ba")] == [["Dạ Một ạ"], ["Dạ Hai ạ"], ["Dạ Ba ạ"]]


def test_hoi_hang_khach_thi_khong_tra_hop_thu_hai_lan(tam, tiem):
    """Thẻ đã kèm sẵn từng khách, mở thêm hộp thư là bắt model đọc hai lần cùng một thứ."""
    tiem.nhan("Ngọc", "Bánh còn không shop")
    assert not [b for b in tam.hoi("Khách nào đang đợi?")["buoc"] if "xem_khach" in b["ten"]]
