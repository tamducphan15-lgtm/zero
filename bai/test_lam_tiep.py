"""Bấm một cái là làm tiếp: nút bước kế, bỏ qua một lần, làm thử, chuyên gia làm sẵn, tìm gần đúng."""
import json
from datetime import datetime, timedelta

from playwright.sync_api import expect
from test_trang import p, trinh_duyet  # noqa: F401

from harness import canh
from zero import chu_tg, kho, theo_lich


def test_nut_buoc_tiep_theo_gui_dung_cau(p, tam):  # noqa: F811
    ht = tam.goi("POST", "/api/hoi-thoai")["ma"]
    khoi = "```viec-tiep\n" + json.dumps([{"nhan": "Soạn thư cho chị Hạnh", "cau": "noi Đã soạn thư."}, {"nhan": "Đặt nhắc hạn", "cau": "noi x"}], ensure_ascii=False) + "\n```"
    ma = tam.goi("POST", f"/api/hoi-thoai/{ht}/tin", chu="noi Chị Hạnh hỏi giá.", tep=[])["tin_zero"]["ma"]
    tam.nghe(ma)
    kho.sua(tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"], "tin", ma, chu="Chị Hạnh hỏi giá.\n\n" + khoi)
    p.goto("/#/tro-chuyen/" + ht)
    o = p.get_by_role("group", name="Làm tiếp").last
    expect(o.get_by_role("button")).to_have_count(2)
    o.get_by_role("button", name="Soạn thư cho chị Hạnh").click()
    expect(p.locator(".bong-nguoi").last).to_contain_text("noi Đã soạn thư.")
    assert "Có thể nhắn tiếp" in chu_tg.html(khoi) and "viec-tiep" not in chu_tg.html(khoi)


def test_bo_qua_dung_mot_lan_roi_hoan_tac_duoc(tam):
    b, n = tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"], tam.goi("GET", "/api/toi")["nguoi"]["ma"]
    v = theo_lich.dat(b, n, ten="Tổng hợp", loi_giao="tổng hợp công nợ " + kho.ma_moi(), lich={"kieu": "ngay", "gio": "07:00"})
    cu = v["lan_toi"]
    r = tam.goi("POST", f"/api/viec/{v['ma']}/bo-qua")
    assert datetime.fromisoformat(r["lan_toi"][:19]) - datetime.fromisoformat(cu[:19]) == timedelta(days=1) and r["cu"] == cu
    assert tam.goi("POST", f"/api/viec/{v['ma']}/bo-qua", lay_lai=cu)["lan_toi"][:19] == cu[:19]
    kho.sua(b, "viec", v["ma"], lan_toi="2030-01-01T07:00:00+07:00")
    assert next(x for x in tam.goi("GET", "/api/viec") if x["ma"] == v["ma"])["le"] == "Tết Dương lịch"
    tam.goi("DELETE", f"/api/viec/{v['ma']}")


def test_quy_dinh_bi_chan_lan_dau_nguoi_noi_ro_thi_cho_bam_rieng_lan_nay(tmp_path):
    c, luat = canh.Canh(tmp_path), ['- Thư khách: không hứa giảm giá [khoá: cấm "giảm giá cho"]']
    xin = lambda ma, **k: c.xin("p", "l", ma, "mcp__thu__send_mail", {"to": "a@b.vn", "body": "Em giảm giá cho chị 10%"}, kenh="thu", quy_dinh=luat, **k)  # noqa: E731
    assert xin("1", co_nguoi=True).kieu == "chan"
    q = xin("2", co_nguoi=True)
    assert q.kieu == "hoi" and "Trái điều bạn đã dặn" in q.ly and "[khoá" not in q.ly
    assert xin("3").kieu == "chan", "việc nền không có người ngồi đó thì không có ngoại lệ"


def test_chuyen_gia_lam_san_bam_la_co(p, tam):  # noqa: F811
    p.goto("/#/chuyen-gia")
    o = p.locator(".cg-san li", has_text="Kế toán công nợ")
    o.get_by_role("button", name="Thêm").click()
    expect(p.locator(".cg-luoi").first).to_contain_text("Kế toán công nợ")
    expect(p.locator(".cg-san li", has_text="Kế toán công nợ")).to_have_count(0)
    c = next(c for c in tam.goi("GET", "/api/chuyen-gia")["ds"] if c["ten"] == "Kế toán công nợ")
    tam.goi("DELETE", f"/api/chuyen-gia/{c['ma']}")


def test_nho_mang_mang_van_tim_ra_cuoc(p, tam):  # noqa: F811
    dau = kho.ma_moi()[:5]
    tam.nghe(tam.gui(f"noi Khách Sao Mai còn nợ {dau} đồng tiền hàng.")[1])
    p.goto("/#/tro-chuyen")
    p.keyboard.press("Control+k")
    p.get_by_role("combobox", name="Tìm nhanh").fill(f"khách nợ tiền {dau}")
    expect(p.locator("#tn-ds")).to_contain_text("Sao Mai")
