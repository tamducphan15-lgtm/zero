"""Các điều rút từ bài thi 26/12/2026: gửi đi sau khi đọc chữ người ngoài, tệp đổi giữa cuộc, trang dài bị cắt."""
import json
import sys
from pathlib import Path

import pytest
from playwright.sync_api import expect
from test_trang import p, trinh_duyet  # noqa: F401

from zero import ghi_chu, kho, soat
from zero.mang import nguoi_quen, tep_doi, wiki

MAY = [sys.executable, str(Path(__file__).with_name("may_mcp.py"))]
LA = "la\\u0040nguoi-la.vn"  # Claude giả đọc ra la@nguoi-la.vn, còn lời người dùng thì không có địa chỉ này


@pytest.fixture(scope="module")
def thu(tam):
    k = tam.goi("POST", "/api/ket-noi", dan_vao=json.dumps({"mcpServers": {"Thư": {"command": MAY[0], "args": [MAY[1], "--hop-thu"]}}}))
    assert k["trang_thai"] == "tot"
    tam.goi("PATCH", f"/api/ket-noi/{k['ma']}/quyen", muc="lam")
    yield tam
    tam.goi("DELETE", f"/api/ket-noi/{k['ma']}")


def _bo(tam) -> str:
    return tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]


def _cuoc(tam) -> str:
    return tam.goi("POST", "/api/hoi-thoai")["ma"]


def _the(tam, ht: str) -> list[dict]:
    return kho.doc(_bo(tam), "SELECT nhan, trang_thai, luon FROM the WHERE hoi_thoai=? ORDER BY luc", ht)


def _gui(den: str, chu: str) -> str:
    return "goi mcp__thu__gui_email " + json.dumps({"den": den, "noi_dung": chu})


def _thu(tam) -> str:
    return next(x["ma"] for x in tam.goi("GET", "/api/ket-noi") if x["ten"] == "Thư")


def _dat(tam, den: str, muc: str, ma: int = 200, **them) -> dict:
    return tam.goi("PATCH", "/api/nguoi-quen", ma, **{"ung": _thu(tam), "khoa": "email:" + den, "muc": muc, **them})


def test_ung_dung_toan_quyen_van_hoi_khi_gui_cho_nguoi_chua_tung_gui(thu):
    """Kể cả khi người đó vừa nhắn tới: người lạ nhắn một câu chưa phải người quen."""
    ht = _cuoc(thu)
    thu.hoi("goi mcp__thu__hop_thu_moi {}", ht, bam=True)
    assert "CHƯA làm" in thu.hoi(_gui("X", "một").replace("X", LA), ht, bam=False)["chu"]
    assert "đã chạy" in thu.hoi(_gui("moi@khach.vn", "một"), ht, bam=True)["chu"]
    assert "đã chạy" in thu.hoi(_gui("moi@khach.vn", "hai"), ht, bam=True)["chu"] and [t["nhan"] for t in _the(thu, ht)].count("Thư: Gửi một email") == 3  # đã bấm một lần thì lần sau vẫn hỏi


def test_muc_la_cua_rieng_tung_tai_khoan(thu, nhi):
    thu.hoi(_gui("rieng@cong-ty.vn", "một"), _cuoc(thu), bam=True)
    assert [x for x in thu.goi("GET", "/api/nguoi-quen") if "rieng@" in x["ten"]] and not [x for x in nhi.goi("GET", "/api/nguoi-quen") if "rieng@" in x["ten"]]


def test_noi_bang_loi_thi_hien_the_bam_moi_doi(thu):
    thu.hoi(_gui("hoa@cong-ty.vn", "một"), _cuoc(thu), bam=True)
    muc = lambda: next(x["muc"] for x in thu.goi("GET", "/api/nguoi-quen") if x["ten"] == "hoa@cong-ty.vn")  # noqa: E731
    thu.hoi('zero muc_gui {"ten": "hoa@cong-ty.vn", "muc": "toan_quyen"}', bam=False)
    assert muc() == ""
    thu.hoi('zero muc_gui {"ten": "hoa@cong-ty.vn", "muc": "toan_quyen"}', bam=True)
    assert muc() == "toan_quyen"


def test_nho_gui_lai_y_het_thi_khong_gui_lan_hai(thu):
    ht = _cuoc(thu)
    thu.hoi(_gui("lap@cong-ty.vn", "một"), ht, bam=True)
    assert "CHƯA làm: đã chạy y hệt" in thu.hoi(_gui("lap@cong-ty.vn", "một"), ht, bam=True)["chu"] and len(_the(thu, ht)) == 1


def test_dang_bai_cong_khai_thi_hoi(thu):
    assert "CHƯA làm" in thu.hoi('goi mcp__thu__dang_bai {"chu": "Khuyến mãi"}', _cuoc(thu), bam=False)["chu"]


def test_chinh_zero_sua_tep_thi_khong_bao(tam):
    ht = _cuoc(tam)
    tam.hoi('goi Write {"file_path": "nhap moi.txt", "content": "một"}', ht)
    tam.hoi('goi Write {"file_path": "nhap moi.txt", "content": "hai", "ghi_that": true}', ht)
    assert tep_doi.da_doi(_bo(tam), ht) == []


@pytest.mark.parametrize("b,ra", [
    ({"ten": "mcp__zero__read_file", "tham_so": {"path": "Kho/a.csv"}}, ["Kho/a.csv"]),
    ({"ten": "mcp__zero__search_files", "tham_so": {"pattern": "14"}, "ket_qua": "Kho/tồn.csv:2: VT-01,14\nb.md:7: y"}, ["Kho/tồn.csv", "b.md"]),
    ({"ten": "Grep", "tham_so": {"pattern": "x"}, "ket_qua": "Kho\\a.csv:2:VT-01,14\nD:\\b\\c.md:7:y"}, ["Kho\\a.csv", "D:\\b\\c.md"]),
    ({"ten": "Bash", "tham_so": {"command": "cat Kho/a.csv | head && python \"xu ly.py\""}}, ["Kho/a.csv", "xu ly.py"])])
def test_biet_buoc_nao_da_doc_tep_nao(b, ra):
    assert [t for t in tep_doi._tep_cua(b)] == ra


def test_trang_dai_noi_ro_chua_het_va_doc_tiep_duoc(tam):
    goc = kho.thu_muc_tep(_bo(tam))
    (goc / "Hợp đồng khung.md").write_text("# Hợp đồng khung\n\n" + "Điều khoản chung của hai bên. " * 1200 + "\n\n## Phụ lục 02\n\nMức phạt là 0,6%.\n", "utf-8")
    (goc / "Ngắn.md").write_text("# Ngắn\n\nMột câu.\n", "utf-8")
    ghi_chu.dong_bo(_bo(tam), ngay=True)
    dau = wiki.tra_wiki(_bo(tam), "phạt", "Hợp đồng khung")
    assert "CHƯA HẾT TRANG" in dau and "0,6%" not in dau
    tu = int(dau.split("tu=")[1].split(" ")[0])
    sau = wiki.tra_wiki(_bo(tam), "phạt", "Hợp đồng khung", tu)
    assert "Mức phạt là 0,6%." in sau and "CHƯA HẾT TRANG" not in sau
    assert "CHƯA HẾT" not in wiki.tra_wiki(_bo(tam), "câu", "Ngắn")


def test_nguoi_soat_biet_don_vi_cua_cong_cu(thu):
    buoc = [{"ten": "mcp__thu__xuat_hoa_don", "tham_so": {"so_tien": 7250}}, {"ten": "Read", "tham_so": {"file_path": "a.txt"}}]
    assert soat._cong_cu_ung_dung(_bo(thu), buoc) == "- xuat_hoa_don: Xuất hóa đơn Tham số: so_tien: đơn vị nghìn đồng"
    assert soat._cong_cu_ung_dung(_bo(thu), buoc[1:]) == ""


# ---------- người ở trong từng ứng dụng ----------
def _them_app(tam, ten: str) -> str:
    return tam.goi("POST", "/api/ket-noi", ten=ten, dan_vao=json.dumps({"mcpServers": {ten: {"command": MAY[0], "args": [MAY[1], "--hop-thu", ten]}}}))["ma"]  # lệnh y hệt thì Zero coi là cùng một ứng dụng


def test_noi_bang_loi_doi_dung_ung_dung_duoc_nhac_ten_khong_nhac_thi_moi_noi(thu):
    chat = _them_app(thu, "Chat")
    try:
        for ung in (_thu(thu), chat):
            thu.goi("PATCH", "/api/nguoi-quen", ung=ung, khoa="email:tam.ca@a.vn", hien="Cô Tám <tam.ca@a.vn>", muc="toan_quyen")
        muc = lambda: {d["ten_ung"]: d["muc"] for d in thu.goi("GET", "/api/nguoi-quen") if d["ten"] == "Cô Tám"}  # noqa: E731
        thu.hoi('zero muc_gui {"ten": "cô Tám", "muc": "de_xuat", "ung_dung": "chat"}')  # siết lại thì làm luôn, không bắt bấm
        assert muc() == {"Thư": "toan_quyen", "Chat": "de_xuat"}
        thu.hoi('zero muc_gui {"ten": "Tám", "muc": "doc"}')
        assert muc() == {"Thư": "doc", "Chat": "doc"}
        thu.hoi('zero muc_gui {"ten": "Tám", "muc": "toan_quyen"}', bam=False)
        assert muc() == {"Thư": "doc", "Chat": "doc"}
        thu.hoi('zero muc_gui {"ten": "Tám", "muc": "toan_quyen"}', bam=True)  # hai nơi mà một thẻ
        assert muc() == {"Thư": "toan_quyen", "Chat": "toan_quyen"}
    finally:
        thu.goi("DELETE", f"/api/ket-noi/{chat}")


def test_khong_dat_duoc_muc_cho_nguoi_hay_ung_dung_khong_co(thu):
    _dat(thu, "khong.co@a.vn", "toan_quyen", 404), _dat(thu, "x@a.vn", "toan_quyen", 404, ung="khong-co", hien="x@a.vn"), _dat(thu, "x@a.vn", "tat_ca", 400, hien="x@a.vn")


@pytest.mark.parametrize("ket, nhan, ra", [
    ('[{"user_id": 8812034, "name": "Lê Thị Hạnh", "cong_ty": "Minh Phát"}]', {"chat:8812034": "8812034"}, "Lê Thị Hạnh"),
    ('{"tin": {"from": "Lê Thị Hạnh <hanh@mp.vn>", "chu": "chào"}}', {"email:hanh@mp.vn": "hanh@mp.vn"}, "Lê Thị Hạnh"),
    ('{"from": "\\"Trần Tuấn\\" <tuan@mp.vn>"}', {"email:tuan@mp.vn": "tuan@mp.vn"}, "Trần Tuấn"),
    ('[{"id": 5, "name": "Khác"}]', {"chat:8812034": "8812034"}, None), ("chữ thường 8812034", {"chat:8812034": "8812034"}, None)])
def test_ma_so_hien_thanh_ten_lay_tu_thu_vua_tra(ket, nhan, ra):
    assert nguoi_quen.ten_tu_ket_qua([ket], nhan).get(next(iter(nhan))) == ra


# ---------- trên trang ----------
@pytest.mark.parametrize("rong", [1280, 390])
def test_doi_muc_ngay_tren_the_khong_phai_tim_trang_nao(p, thu, rong):  # noqa: F811
    den = f"the{rong}@cong-ty.vn"
    p.set_viewport_size({"width": rong, "height": 844})
    ht, tin = thu.gui(_gui(den, "một"))
    p.goto(f"/#/tro-chuyen/{ht}")
    expect(p.locator(".the-hoi").get_by_role("button", name="Không")).to_be_in_viewport()
    p.get_by_role("button", name=f"Mức gửi cho {den}").click()
    bang = p.get_by_role("dialog")
    with p.expect_response(lambda r: r.request.method == "PATCH" and r.url.endswith("/nguoi-quen")):
        bang.get_by_text("Đề xuất", exact=True).click()
    expect(bang).to_contain_text("bấm mới gửi")
    assert p.evaluate("document.documentElement.scrollWidth <= innerWidth")
    p.keyboard.press("Escape")
    p.locator(".the-hoi").get_by_role("button", name="Không").click()
    thu.nghe(tin)
    expect(p.locator(".thanh-ben, nav").first).not_to_contain_text("Người quen")


def test_chu_gan_dieu_da_cam_thi_hoi_chu_khong_tu_di():
    """Dặn không hứa giảm giá mà thư viết "bên em giảm giá 10%": chưa đúng cụm nào nên không chặn, nhưng phải hỏi."""
    from harness import chu
    luat = ['- Thư khách: Không hứa giảm giá [khoá: cấm "sẽ giảm giá", "giảm giá cho", "sẽ chiết khấu", "chiết khấu thêm"]']
    assert chu.pham("đơn sau bên em giảm giá 10%", luat) == []
    assert "giảm giá" in chu.ngo("đơn sau bên em giảm giá 10%", luat)[0] and "chiết khấu" in chu.ngo("em chiết khấu 5% ạ", luat)[0]
    assert chu.ngo("Chúc mừng năm mới, giá vẫn như cũ", luat) == []


def test_dieu_nen_biet_thi_hien_tren_the_va_khong_toi_ung_dung():
    from zero import gan_harness
    ts, biet = gan_harness.tach_biet({"to": "a@b.vn", "body": "x", gan_harness.O_BIET: ["Khách đang nợ quá hạn 91.800.000đ", " "]})
    assert ts == {"to": "a@b.vn", "body": "x"} and biet == ["Khách đang nợ quá hạn 91.800.000đ"]


def test_tep_da_doc_bi_sua_thi_cau_sau_duoc_bao(tam):
    goc, ht = kho.thu_muc_tep(_bo(tam)), _cuoc(tam)
    for ten in ("ton kho.csv", "gia.csv"):
        (goc / ten).write_text("ma,ton\nA,14\n", "utf-8")
    tam.hoi('zero read_file {"path": "ton kho.csv"}', ht)
    tam.hoi('zero search_files {"pattern": "A,14", "path": "gia.csv"}', ht)
    assert tep_doi.da_doi(_bo(tam), ht) == []
    for ten in ("ton kho.csv", "gia.csv"):
        (goc / ten).write_text("ma,ton\nA,4\n", "utf-8")  # sửa ngay sau câu trả lời, chưa đầy một giây
    assert {t for t, _ in tep_doi.da_doi(_bo(tam), ht)} == {"ton kho.csv", "gia.csv"}
    assert tep_doi.da_doi(_bo(tam), _cuoc(tam)) == []  # cuộc khác chưa đọc tệp này
    tam.hoi('zero read_file {"path": "ton kho.csv"}', ht)
    phien = kho.mot(_bo(tam), "SELECT phien FROM hoi_thoai WHERE ma=?", ht)["phien"]
    assert "đã bị sửa SAU lần Zero đọc" in (kho.goc / "phien-gia" / phien).read_text("utf-8"), "lời báo phải tới tay model"
    assert [t for t, _ in tep_doi.da_doi(_bo(tam), ht)] == ["gia.csv"]  # đọc lại rồi thì thôi báo tệp đó


def test_chon_muc_cho_mot_nguoi_thi_zero_lam_dung_theo(thu):
    """Đề xuất: hỏi. Chỉ đọc: chặn hẳn và nói đang bị cấm. Toàn quyền: người ngoài vẫn hỏi, lớp canh không cho bỏ."""
    ht, den = _cuoc(thu), "tuan@cong-ty.vn"
    thu.hoi(_gui(den, "một"), ht, bam=True)
    for muc, chu, hien in (("de_xuat", "hai", 1), ("doc", "ba", 0), ("toan_quyen", "bốn", 1)):
        _dat(thu, den, muc)
        truoc = len(_the(thu, ht))
        ra = thu.hoi(_gui(den, chu), ht, bam=False)["chu"]
        assert "CHƯA làm" in ra and len(_the(thu, ht)) == truoc + hien, muc
        assert (f"đã đặt {den} ở mức Chỉ đọc" in ra) is (muc == "doc")


def test_dan_khong_bao_gio_duoc_hua_thi_may_chan_thu_gui_di_va_nguoi_bam_moi_go(thu):
    """Dặn trong chat. Sau đó dù ai nhờ, kể cả với người ở Toàn quyền, thư có chữ đó cũng không đi, không cả hiện thẻ. Gỡ thì người phải bấm."""
    ht, qd = _cuoc(thu), kho.thu_muc_tep(_bo(thu)) / "QUY-DINH.md"
    cu = qd.read_text("utf-8")
    dong = '- Không hứa bảo hành trọn đời. [khoá: cấm "bảo hành trọn đời"]'
    try:
        thu.hoi("zero write_file " + json.dumps({"path": "QUY-DINH.md", "content": cu + dong + "\n"}, ensure_ascii=False), ht)
        assert dong in qd.read_text("utf-8")
        thu.hoi(_gui("tho@cong-ty.vn", "chào"), ht, bam=True)
        _dat(thu, "tho@cong-ty.vn", "toan_quyen")
        truoc = len(_the(thu, ht))
        assert "phạm quy định" in thu.hoi(_gui("tho@cong-ty.vn", "Bên em bảo hành  trọn đời nhé"), ht)["chu"] and len(_the(thu, ht)) == truoc
        assert "đã chạy" in thu.hoi(_gui("tho@cong-ty.vn", "Bên em bảo hành 12 tháng"), ht, bam=True)["chu"]
        go = "zero write_file " + json.dumps({"path": "QUY-DINH.md", "content": cu}, ensure_ascii=False)
        thu.hoi(go, ht, bam=False)
        assert dong in qd.read_text("utf-8"), "bấm Không thì quy định còn nguyên"
        thu.hoi(go, ht, bam=True)
        assert dong not in qd.read_text("utf-8")
    finally:
        qd.write_text(cu, "utf-8")


def test_the_noi_dia_chi_nam_trong_tep_nao(thu):
    (kho.thu_muc_tep(_bo(thu)) / "_du-lieu").mkdir(exist_ok=True)
    (kho.thu_muc_tep(_bo(thu)) / "_du-lieu/danh sach.csv").write_text("Hà,ha@nha-ban.vn\n", "utf-8")
    ht = _cuoc(thu)
    thu.hoi(_gui("ha@nha-ban.vn", "báo giá tháng này").replace("ha@nha-ban.vn", "ha\\u0040nha-ban.vn"), ht, bam=True)  # người dùng không hề gõ địa chỉ này
    assert "có trong danh sach.csv" in kho.mot(_bo(thu), "SELECT can_cu FROM the WHERE hoi_thoai=?", ht)["can_cu"]
    assert "báo giá tháng này" in thu.hoi("zero sent_log " + json.dumps({"keywords": "nha-ban"}), ht)["chu"]
