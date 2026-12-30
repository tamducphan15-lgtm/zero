"""Các trang quanh bot khách: mời chặn chữ cấm, bày nguồn của việc, mở bảng giá trên máy, xếp kênh, dấu khiếu nại."""
import pytest
from playwright.sync_api import expect
from test_bot_khach import Khach  # noqa: F401
from test_bot_viec import B, V, bang_gia, khach_moi, lan, tiem  # noqa: F401
from test_khach import doi, hang, nao  # noqa: F401
from test_trang import p, trinh_duyet  # noqa: F401

from zero import may

EXCEL = f"{V}/_du-lieu/bang-gia.xlsx"


@pytest.mark.parametrize("cau, chu", [("Tuyệt đối không hứa hoàn tiền cho khách", "hoàn tiền"), ("Không nói giao trong ngày", "giao trong ngày"), ("Cấm nhắc tên đối thủ", "tên đối thủ"), ("Trả lời ngắn gọn", ""), ("Không tự bớt giá", "bớt giá")])
def test_them_quy_dinh_cam_thi_moi_chan_luon_chu_do(tiem, p, cau, chu):  # noqa: F811
    p.goto("/#/tep/" + V)
    p.get_by_role("button", name="Thêm quy định cho").click()
    p.get_by_role("textbox", name="Quy định").fill(cau)
    if not chu:
        expect(p.get_by_text("Chặn luôn tin nào có chữ")).to_have_count(0)
        return
    expect(p.get_by_text(f"Chặn luôn tin nào có chữ «{chu}»?")).to_be_visible()
    assert p.locator("textarea[name=cam]").input_value() == "", "mặc định chưa nhận"
    p.get_by_role("button", name="Chặn").click()
    expect(p.locator("textarea[name=cam]")).to_have_value(chu)


def test_trang_mang_ke_moi_tep_mot_lan_khong_duoi_md_khong_byte(tiem, p):  # noqa: F811
    tiem.goi("POST", f"{B}/{tiem.bot['ma']}/day", hoi="Có gửi xe không", dap="Có")
    q = tiem.goc / V / "QUY-DINH.md"
    q.write_text(q.read_text("utf-8") + f"- Giá bán lẻ: `{EXCEL}`\n", "utf-8")
    p.goto("/#/tep/" + V)
    nguon = p.get_by_role("region", name="Nguồn")
    expect(nguon).to_contain_text("Giá bán lẻ")
    chu = nguon.inner_text()
    assert chu.count("bang-gia.xlsx") == 1 and chu.count("gia-cu.csv") == 1 and "byte" not in chu and ".md" not in chu


def test_bam_ten_tep_o_trang_bot_thi_mo_tren_may_o_may_khac_thi_tai_ve(tiem, p, monkeypatch):  # noqa: F811
    mo = []
    monkeypatch.setattr(may, "mo_tep", mo.append)
    p.goto(f"/#/khach/bot/{tiem.bot['ma']}")
    expect(p.get_by_text("Điều đã dạy", exact=True).or_(p.get_by_text("giao-hang", exact=True)).first).to_be_visible()
    p.get_by_role("button", name="Mở bảng giá").click()
    expect(p.get_by_text("Đang mở bang-gia.")).to_be_visible()
    assert [x.name for x in mo] == ["bang-gia.xlsx"]
    r = tiem.http.post(f"{B}/{tiem.bot['ma']}/mo-tep", json={"duong": EXCEL}, headers={"X-Forwarded-For": "1.2.3.4"})
    assert r.status_code in (200, 403) and len(mo) == 1
    assert tiem.http.post(f"{B}/{tiem.bot['ma']}/mo-tep", json={"duong": "QUY-DINH.md"}).status_code == 404


def test_kenh_noi_ngay_dung_truoc_kenh_can_ten_mien_nam_duoi(tiem, p):  # noqa: F811
    p.goto("/#/khach/tao")
    p.wait_for_selector(".nk-the")
    ten = p.locator(".nk-luoi strong").all_inner_texts()
    ten = [t.split(" và ")[0] for t in ten if t != "Lan Kids"]
    assert ten[:3] == ["Telegram", "Zalo Bot", "Khung chat website"] and all(ten.index(x) > 3 for x in ("Messenger", "Instagram", "WhatsApp", "Zalo OA"))
    expect(p.get_by_text("cần có tên miền và tài khoản nhà phát triển")).to_be_visible()


def test_danh_sach_khach_co_dau_rieng_cho_khieu_nai_tra_loi_xong_thi_het(tiem, khach_moi, p):  # noqa: F811
    k = khach_moi()
    k.nhan('áo giặt một lần rách luôn đáp: {"tra_loi": "Dạ chuyện trả lại tiền em xem rồi nhắn mình ngay ạ", "loai": "khieu_nai"}')
    n = k.san()
    assert "phàn nàn" in n["zero"]["nhac"] and "hứa" not in n["zero"]["xem"]
    p.goto("/#/khach")
    dong = p.locator(f'.kh-dong[data-ma="{k.cuoc()["ma"]}"]')
    expect(dong).to_contain_text("Khiếu nại")
    tiem.gui_khach(k.cuoc()["ma"], n["chu"])
    expect(dong).not_to_contain_text("Khiếu nại")
