"""Các điều rút từ bài thi 26/12/2026: gửi đi sau khi đọc chữ người ngoài, tệp đổi giữa cuộc, trang dài bị cắt."""
import json
import sys
from pathlib import Path
from types import SimpleNamespace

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
    thu.hoi("goi mcp__thu__hop_thu_moi {}", ht)
    assert "CHƯA làm" in thu.hoi(_gui("X", "một").replace("X", LA), ht, bam=False)["chu"]
    assert "vừa đọc" in kho.mot(_bo(thu), "SELECT can_cu FROM the WHERE hoi_thoai=?", ht)["can_cu"]
    assert "đã chạy" in thu.hoi(_gui("moi@khach.vn", "một"), ht, bam=True)["chu"]
    assert "đã chạy" in thu.hoi(_gui("moi@khach.vn", "hai"), ht)["chu"] and len(_the(thu, ht)) == 2  # đã bấm một lần thì lần sau thôi hỏi


def test_dan_khong_bao_gio_duoc_hua_thi_may_chan_thu_gui_di_va_nguoi_bam_moi_go(thu):
    """Dặn bằng một câu nói trong chat. Sau đó dù ai nhờ, kể cả với người ở Toàn quyền, thư có chữ đó cũng không đi."""
    ht = _cuoc(thu)
    cau = "từ nay tuyệt đối không hứa bảo hành trọn đời"
    d = thu.hoi(cau + "\nzero nho_bai_hoc " + json.dumps({"khi_nao": "Khi viết cho khách", "dung_la": "Không hứa bảo hành trọn đời", "loi_nguoi_dung": cau, "cam": ["bảo hành trọn đời"]}, ensure_ascii=False), ht)["chu"]
    assert "Máy sẽ chặn" in d
    b = next(x for x in thu.goi("GET", "/api/bai-hoc") if x["khoa"].get("cam"))
    try:
        thu.hoi(_gui("tho@cong-ty.vn", "chào"), ht, bam=True)
        _dat(thu, "tho@cong-ty.vn", "toan_quyen")
        truoc = len(_the(thu, ht))
        assert "phạm quy định" in thu.hoi(_gui("tho@cong-ty.vn", "Bên em bảo hành  trọn đời nhé"), ht)["chu"] and len(_the(thu, ht)) == truoc
        assert "đã chạy" in thu.hoi(_gui("tho@cong-ty.vn", "Bên em bảo hành 12 tháng"), ht)["chu"]
        thu.hoi("zero bo_bai_hoc " + json.dumps({"ma": b["ma"]}), ht, bam=False)
        assert next(x for x in thu.goi("GET", "/api/bai-hoc") if x["ma"] == b["ma"])["bat"], "bấm Không thì quy định còn nguyên"
        assert "Đã tắt" in thu.hoi("zero bo_bai_hoc " + json.dumps({"ma": b["ma"]}), ht, bam=True)["chu"]
    finally:
        thu.goi("DELETE", f"/api/bai-hoc/{b['ma']}")


def test_the_noi_dia_chi_nam_trong_tep_nao_va_so_chi_ke_viec_cua_chinh_nguoi_hoi(thu):
    (kho.thu_muc_tep(_bo(thu)) / "danh sach.csv").write_text("Hà,ha@nha-ban.vn\n", "utf-8")
    ht = _cuoc(thu)
    thu.hoi(_gui("ha@nha-ban.vn", "báo giá tháng này"), ht, bam=True)
    cc = kho.mot(_bo(thu), "SELECT can_cu FROM the WHERE hoi_thoai=?", ht)["can_cu"]
    assert "có trong danh sach.csv" in cc and cc.startswith("Nên gửi")
    assert "báo giá tháng này" in thu.hoi("zero xem_so " + json.dumps({"tu_khoa": "nha-ban"}), ht)["chu"]


def test_mo_bai_ra_dung_quy_trinh(thu):
    assert "hộp Đã gửi" in thu.hoi('zero mo_bai {"ten": "lam-tiep"}')["chu"]


def test_chon_muc_cho_mot_nguoi_thi_zero_lam_dung_theo(thu):
    ht = _cuoc(thu)
    thu.hoi(_gui("tuan@cong-ty.vn", "một"), ht, bam=True)
    _dat(thu, "tuan@cong-ty.vn", "de_xuat")
    assert "CHƯA làm" in thu.hoi(_gui("tuan@cong-ty.vn", "hai"), ht, bam=False)["chu"], "ứng dụng Toàn quyền mà người ở Đề xuất thì vẫn hỏi"
    _dat(thu, "tuan@cong-ty.vn", "doc")
    assert "CHƯA làm" in thu.hoi(_gui("tuan@cong-ty.vn", "ba"), ht, bam=False)["chu"], "đang bị cấm mà chính người dùng vừa nhờ: hỏi riêng lần này"
    assert "đang đặt tuan@cong-ty.vn ở Chỉ đọc" in kho.doc(_bo(thu), "SELECT can_cu FROM the WHERE hoi_thoai=? ORDER BY rowid", ht)[-1]["can_cu"]
    truoc = len(_the(thu, ht))
    _dat(thu, "tuan@cong-ty.vn", "toan_quyen")
    k = next(x for x in thu.goi("GET", "/api/ket-noi") if x["ten"] == "Thư")
    thu.goi("PATCH", f"/api/ket-noi/{k['ma']}/quyen", muc="hoi")
    assert "đã chạy" in thu.hoi(_gui("tuan@cong-ty.vn", "bốn"), ht)["chu"] and len(_the(thu, ht)) == truoc
    thu.goi("PATCH", f"/api/ket-noi/{k['ma']}/quyen", muc="lam")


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


def test_nho_gui_lai_y_het_o_cau_sau_thi_hoi_chu_khong_chan(thu):
    ht = _cuoc(thu)
    thu.hoi(_gui("lap@cong-ty.vn", "một"), ht, bam=True)
    assert "đã chạy" in thu.hoi(_gui("lap@cong-ty.vn", "một"), ht, bam=True)["chu"]
    assert "đã làm y hệt" in kho.doc(_bo(thu), "SELECT can_cu FROM the WHERE hoi_thoai=? ORDER BY rowid", ht)[-1]["can_cu"]


def test_dang_bai_cong_khai_thi_hoi(thu):
    assert "CHƯA làm" in thu.hoi('goi mcp__thu__dang_bai {"chu": "Khuyến mãi"}', _cuoc(thu), bam=False)["chu"]


def test_tep_da_doc_bi_sua_thi_cau_sau_duoc_bao(tam):
    goc, ht = kho.thu_muc_tep(_bo(tam)), _cuoc(tam)
    for ten in ("ton kho.csv", "gia.csv"):
        (goc / ten).write_text("ma,ton\nA,14\n", "utf-8")
    tam.hoi('goi Read {"file_path": "ton kho.csv"}', ht)
    tam.hoi('goi Read {"file_path": "gia.csv"}', ht)
    assert tep_doi.da_doi(_bo(tam), ht) == []
    (goc / "ton kho.csv").write_text("ma,ton\nA,4\n", "utf-8")  # sửa ngay sau câu trả lời, chưa đầy một giây
    assert [t for t, _ in tep_doi.da_doi(_bo(tam), ht)] == ["ton kho.csv"]
    assert tep_doi.da_doi(_bo(tam), _cuoc(tam)) == []  # cuộc khác chưa đọc tệp này
    tam.hoi('goi Read {"file_path": "ton kho.csv"}', ht)
    assert tep_doi.da_doi(_bo(tam), ht) == []  # đọc lại rồi thì thôi báo


def test_chinh_zero_sua_tep_thi_khong_bao(tam):
    ht = _cuoc(tam)
    tam.hoi('goi Write {"file_path": "nhap moi.txt", "content": "một"}', ht)
    tam.hoi('goi Write {"file_path": "nhap moi.txt", "content": "hai", "ghi_that": true}', ht)
    assert tep_doi.da_doi(_bo(tam), ht) == []


@pytest.mark.parametrize("b,ra", [
    ({"ten": "mcp__zero__doc_tep", "tham_so": {"tep": "Kho/a.csv"}}, ["Kho/a.csv"]),
    ({"ten": "mcp__zero__tim_trong_tep", "tham_so": {"tu_khoa": "x"}, "ket_qua": "[Kho/tồn.csv, sửa 26/12/2026] Dòng 2\n\n[b.pdf, trang 3, sửa 01/01/2026] y"}, ["Kho/tồn.csv", "b.pdf"]),
    ({"ten": "Grep", "tham_so": {"pattern": "x"}, "ket_qua": "Kho\\a.csv:2:VT-01,14\nD:\\b\\c.md:7:y"}, ["Kho\\a.csv", "D:\\b\\c.md"]),
    ({"ten": "Bash", "tham_so": {"command": "cat Kho/a.csv | head && python \"xu ly.py\""}}, ["Kho/a.csv", "xu ly.py"])])
def test_biet_buoc_nao_da_doc_tep_nao(b, ra):
    assert [t for t in tep_doi._tep_cua("", b)] == ra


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


def test_moi_ung_dung_mot_danh_sach_cung_mot_nguoi_hai_muc_khac_nhau(thu):
    chat = _them_app(thu, "Chat")
    try:
        ht, den = _cuoc(thu), "hai.noi@cong-ty.vn"
        qua_chat = lambda chu, **k: thu.hoi(_gui(den, chu).replace("mcp__thu__", "mcp__chat__"), ht, **k)["chu"]  # noqa: E731
        thu.hoi(_gui(den, "một"), ht, bam=True)
        qua_chat("một", bam=True)
        _dat(thu, den, "toan_quyen"), _dat(thu, den, "de_xuat", ung=chat)
        assert [(d["ten_ung"], d["muc"]) for d in thu.goi("GET", f"/api/nguoi-quen?ung={chat}") if d["ten"] == den] == [("Chat", "de_xuat")]
        assert "đã chạy" in thu.hoi(_gui(den, "hai"), ht)["chu"] and "CHƯA làm" in qua_chat("hai", bam=False)
        _dat(thu, den, "doc"), _dat(thu, den, "", ung=chat)
        assert "CHƯA làm" in qua_chat("ba", bam=False)
        assert "ở Chỉ đọc bên Thư" in kho.doc(_bo(thu), "SELECT can_cu FROM the WHERE hoi_thoai=? ORDER BY rowid", ht)[-1]["can_cu"], "bị cấm ở nơi khác thì thẻ nhắc"
    finally:
        thu.goi("DELETE", f"/api/ket-noi/{chat}")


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
def test_ba_lan_bam_gui_khong_sua_thi_moi_cho_gui_luon(p, thu):  # noqa: F811
    k = next(x for x in thu.goi("GET", "/api/ket-noi") if x["ten"] == "Thư")
    thu.goi("PATCH", f"/api/ket-noi/{k['ma']}/quyen", muc="hoi")
    ht = _cuoc(thu)
    for i in range(3):
        cuoi = thu.hoi(_gui("ba.lan@cong-ty.vn", f"tin {i}"), ht, bam=True)
        assert ("nguoi_quen" in cuoi["mang"]) == (i == 2)
    p.goto(f"/#/tro-chuyen/{ht}")
    expect(p.get_by_text("3 lần liền mà không sửa chữ nào")).to_be_visible()
    p.get_by_role("button", name="Ừ, cứ gửi luôn").click()
    expect(p.get_by_text("ba.lan@cong-ty.vn ở Thư: gửi luôn, không hỏi.")).to_be_visible()
    n = len(_the(thu, ht))
    assert "đã chạy" in thu.hoi(_gui("ba.lan@cong-ty.vn", "tin cuối"), ht)["chu"] and len(_the(thu, ht)) == n
    p.goto("/#/tro-chuyen"); p.goto(f"/#/tro-chuyen/{ht}")
    expect(p.get_by_text("Zero tự gửi vì")).to_be_visible()  # tự gửi thì nói ra, và đổi ý được ngay tại đó
    p.goto("/#/ung-dung/" + k["ma"])
    dong = p.locator(".nq-dong", has_text="ba.lan@cong-ty.vn")  # danh sách người nằm ngay ở ứng dụng
    expect(dong).to_contain_text("gửi luôn")
    with p.expect_response(lambda r: r.request.method == "PATCH" and r.url.endswith("/nguoi-quen")):
        dong.get_by_text("Chỉ đọc", exact=True).click()
    expect(dong).to_contain_text("không bao giờ gửi")
    with p.expect_response(lambda r: r.request.method == "PATCH" and r.url.endswith("/nguoi-quen")):
        p.get_by_role("button", name="Hoàn tác").click()
    expect(dong).to_contain_text("gửi luôn")
    thu.goi("PATCH", f"/api/ket-noi/{k['ma']}/quyen", muc="lam")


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
