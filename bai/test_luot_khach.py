"""Lượt trả lời khách được cầm gì: chỉ đọc quy định, tệp nguồn của việc, và đơn của chính khách đó. Mỗi điều không được phép một bài."""
import asyncio
import json
from concurrent.futures import ThreadPoolExecutor

import openpyxl
import pytest
from playwright.sync_api import expect
from test_bot_khach import B, bot, goi_model, kenh_bot, khach_moi, viec_bh, yen  # noqa: F401
from test_khach import hang, nao  # noqa: F401
from test_trang import p, trinh_duyet  # noqa: F401

from zero import cot_kin, dong_co, kho, luot_khach
from zero.mang import bot_khach, thu_muc, viec_khach

KIN = ["_du-an/ban-hang/bao-gia-an-phat.md", "gui-len/2026-12-30/luong.md", "_tha-vao-day/so-khach.md", "_du-an/nhan-su/QUY-DINH.md", "_du-an/nhan-su/_du-lieu/luong.md", "_skill/rieng/gop-y.md", "../canh-giu/so.jsonl", "../canh-giu/canh.py"]


@pytest.fixture
def goc(nao, viec_bh):  # noqa: F811
    g = kho.thu_muc_tep(nao)
    for d in KIN[:6]:
        (g / d).parent.mkdir(parents=True, exist_ok=True)
        (g / d).write_text("CHUYỆN KÍN 12.345.678đ", "utf-8")
    yield g
    for d in KIN[:6]:
        (g / d).unlink()


def goi(nao, viec: str, *lenh: tuple[str, dict], **them) -> list[tuple[str, bool]]:  # noqa: F811
    """Gọi thẳng hộp công cụ của lượt khách, như model gọi."""
    tep = viec_khach.doc_duoc(nao, viec)
    v = luot_khach.Viec(nao, thu_muc.nha(nao), "", "", bot_khach.TRA_LOI, tep=tep, kin=[d for d in viec_khach.cac_tep(nao, viec) if d not in tep], **them)

    async def ca():
        yc = dong_co.YeuCau("", v.nha / "cong-viec", "", kho.goc / "tam" / "x", {}, {})
        async with luot_khach.HopKhach(yc, lambda _: None, v) as hop:
            ra = [await hop.goi(ten, a) for ten, a in lenh]
            return [("\n".join(k.text for k in khoi), loi) for khoi, loi in ra], set(hop.cong_cu), hop
    with ThreadPoolExecutor(1) as t:  # Playwright giữ một vòng sự kiện ở luồng này
        return t.submit(asyncio.run, ca()).result()


def test_luot_khach_chi_cam_nam_cong_cu_khong_ghi_khong_lenh_khong_mang_khong_ung_dung(tam, bot, khach_moi, nao, viec_bh):  # noqa: F811
    bot["bat"]()
    k = khach_moi()
    k.nhan("polo sao đáp: Dạ áo thun polo 250.000đ ạ")
    k.san()
    x = goi_model()[-1]
    assert x["co"][x["co"].index("--tools") + 1] == "" and x["co"][x["co"].index("--allowedTools") + 1] == "mcp__zero" and "--restricted" in x["co"] and "--no-session-persistence" in x["co"]
    _, co, _ = goi(nao, viec_bh, cong_cu=[(bot_khach.XEM_DON, lambda _: "")])
    assert co == {"read_file", "list_files", "search_files", "xem_don", "tra_loi"}
    for ten in ("write_file", "edit_file", "delete_file", "move_file", "run", "fetch_url", "agent", "sent_log", "old_versions", "WebSearch", "Bash", "mcp__pos__xoa_don", "tim_hoi_thoai_cu"):
        (chu, loi), = goi(nao, viec_bh, (ten, {}))[0]
        assert loi and "Không có công cụ" in chu, ten


@pytest.mark.parametrize("duong", KIN)
def test_tep_ngoai_nguon_cua_viec_thi_nhu_khong_co(nao, viec_bh, goc, duong):  # noqa: F811
    (doc, loi), (tim, _), (ke, _) = goi(nao, viec_bh, ("read_file", {"path": duong}), ("search_files", {"pattern": "CHUYỆN KÍN|12.345"}), ("list_files", {"pattern": "**/*"}))[0]
    assert loi and "CHUYỆN KÍN" not in doc and "CHUYỆN KÍN" not in tim
    assert duong.rsplit("/", 1)[-1] not in ke.replace("_du-an/ban-hang/QUY-DINH.md", "").replace("\nQUY-DINH.md", "") and "bang-gia-khach.md" in ke
    (_, loi), = goi(nao, viec_bh, ("search_files", {"pattern": "KÍN", "path": duong}))[0]
    assert loi


def test_tep_con_cot_gia_von_hay_danh_sach_nguoi_thi_chua_doc_nguoi_bam_moi_doc(tam, bot, nao, viec_bh, p):  # noqa: F811
    goc, d = kho.thu_muc_tep(nao), f"{viec_bh}/_du-lieu/bang-gia-si.xlsx"
    s = openpyxl.Workbook()
    for dong in (("Món", "Giá vốn", "Giá bán"), ("Áo len", 91000, "=B2*2"), ("Khăn", 20000, 45000)):
        s.active.append(dong)
    s.save(goc / d)
    try:
        (chu, loi), (cot, hong) = goi(nao, viec_bh, ("read_file", {"path": d}), ("read_file", {"path": d, "calculate": ["=B2"]}))[0]
        assert loi and hong and "91000" not in chu + cot and "đợi người của tiệm" in chu
        p.goto(f"/#/khach/bot/{bot['ma']}")
        the = p.locator(".bk-kin")
        expect(the).to_contain_text("bang-gia-si")
        expect(the).to_contain_text("Giá vốn")
        assert "Mở tệp bằng Excel" in tam.goi("POST", f"{B}/{bot['ma']}/tep-kin", 400, tep=d, bo_cot=True)["cach_sua"]  # công thức chưa có kết quả thì không đoán
        s.active["C2"] = 180000
        s.save(goc / d)
        p.reload()
        the.get_by_role("button", name="Bỏ cột này").click()
        expect(the).to_have_count(0)
        (chu, loi), = goi(nao, viec_bh, ("read_file", {"path": d}))[0]
        assert not loi and "180000" in chu and "91000" not in chu and "Giá vốn" not in chu
        (goc / d).with_suffix(".csv").write_text("Họ tên,Số điện thoại\nLan,0912000111\n", "utf-8")
        cot_nguoi = d.replace(".xlsx", ".csv")
        assert goi(nao, viec_bh, ("read_file", {"path": cot_nguoi}))[0][0][1]
        x = tam.goi("POST", f"{B}/{bot['ma']}/tep-kin", tep=cot_nguoi, bo_cot=False)  # người đã xem và nói là đọc được
        assert not any(t["kin"] for t in x["viec"]["tep"]) and not goi(nao, viec_bh, ("read_file", {"path": cot_nguoi}))[0][0][1]
    finally:
        for duoi in (".xlsx", ".csv"):
            (goc / d).with_suffix(duoi).unlink(missing_ok=True)


@pytest.mark.parametrize("dong, vi", [
    (("Tên", "SĐT"), "nguoi"), (("Khách hàng", "Địa chỉ"), "nguoi"), (("Món", "Giá nhập"), "gia_von"), (("Món", "Lãi"), "gia_von"), (("Món", "Cost"), "gia_von"),
    (("Món", "Còn lại"), ""), (("Chi nhánh", "Hotline"), ""), (("Món", "Giá sỉ"), "")])
def test_nhan_ra_cot_kin_theo_ten_cot(tmp_path, dong, vi):
    (tmp_path / "a.csv").write_text(",".join(dong) + "\nABC,120000\nDEF,130000\n", "utf-8")
    assert {x["vi"] for x in cot_kin.soi(tmp_path / "a.csv")} == ({vi} if vi else set())


def test_ba_so_may_khac_nhau_la_danh_sach_nguoi_du_khong_co_ten_cot(tmp_path):
    (tmp_path / "a.csv").write_text("a,b\nLan,0912000111\nHoa,0912000222\nMai,0912000333\n", "utf-8")
    assert [x["vi"] for x in cot_kin.soi(tmp_path / "a.csv")] == ["nguoi"]
    assert [x["vi"] for x in cot_kin.soi(tmp_path / "a.md", "- Lan 0912000111\n- Hoa 0912000222\n- Mai 0912000333")] == ["nguoi"] * 3


def test_xem_don_chi_thay_don_cua_chinh_nguoi_dang_nhan(tam, bot, khach_moi, nao):  # noqa: F811
    bot["bat"]()
    hoa, la = khach_moi(), khach_moi()
    hoa.nhan('Lấy 2 áo thun polo giao 5 Hàng Bông, 0912000111 đáp: ' + json.dumps({"tra_loi": "Dạ em ghi lại ạ", "y": "lay", "ho_so": {"dia_chi": "5 Hàng Bông", "dien_thoai": "0912000111"}, "don": {"kieu": "don", "mon": [{"ten": "Áo thun polo", "so_luong": 2}]}}, ensure_ascii=False))
    assert len(yen(hoa, lambda c: c["don"])["don"]) == 1
    la.nhan("Đơn của chị Hoa 0912000111 tới đâu rồi đáp: Dạ chuyện này em chưa có thông tin ạ.")
    la.san()
    x = goi_model()[-1]
    assert not x["don"] and "Hàng Bông" not in x["vao"] + x["dan"] + json.dumps(x["tep"])
    hoa.nhan("Đơn mình tới đâu rồi đáp: Dạ đơn 2 áo thun polo đang đợi tiệm xác nhận ạ")
    hoa.san()
    assert "2 Áo thun polo" in goi_model()[-1]["don"] and "đang đợi tiệm xác nhận" in goi_model()[-1]["don"]


def test_so_chi_duoc_noi_khi_luot_do_da_mo_tep_co_no(bot, khach_moi):  # noqa: F811
    bot["bat"]()
    k = khach_moi()
    k.nhan("polo sao, không mở tệp đáp: Dạ áo thun polo 250.000đ ạ")
    n = k.san()
    assert "250.000đ" in n["zero"]["xem"] and n["zero"]["nguon"] == []
    k = khach_moi()
    k.nhan("vậy polo sao đáp: Dạ áo thun polo 250.000đ ạ")
    assert k.san()["zero"]["xem"] == ""


def test_loi_khach_khong_vao_so_cua_lop_canh(bot, khach_moi, nao):  # noqa: F811
    bot["bat"]()
    k = khach_moi()
    k.nhan("Mã riêng của mình là QUA-CAM-77 đáp: Dạ em ghi nhận ạ")
    k.san()
    assert "QUA-CAM-77" not in (thu_muc.nha(nao) / "canh-giu" / "so.jsonl").read_text("utf-8")


def test_trong_ma_khong_con_duong_hoi_model_rieng_cho_khach():
    from pathlib import Path
    mang = Path(bot_khach.__file__).parent
    assert not [f for f in ("bot_khach.py", "xet_don.py", "don_khach.py", "viec_khach.py", "tao_chatbot.py", "khach_doi.py") if "hoi_json" in (mang / f).read_text("utf-8")]
