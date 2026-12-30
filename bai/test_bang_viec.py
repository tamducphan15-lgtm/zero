"""Trang Việc: cái gì cần người, cái gì đang chạy; công tắc Zero tự làm việc nền; ba mức quyền; gửi dồn dập thì dừng lại hỏi; gợi ý."""
import json
import time

import pytest
from playwright.sync_api import expect

from test_theo_lich import GUI_THU, SANG, gio  # noqa: F401
from test_trang import p, trinh_duyet  # noqa: F401
from zero import kho, luot, quyen, theo_lich
from zero.mang import bang_viec


@pytest.fixture(autouse=True)
def don(gio):  # noqa: F811
    yield
    gio.tam.goi("PUT", "/api/bang-viec/che-do", che="chay")
    kho.ghi(gio.bo_nao(), "DELETE FROM goi_y")
    bang_viec._gui.clear()


def cho(gio, viec: str, *trang_thai: str) -> None:  # noqa: F811
    gio.cho(viec, 1, *trang_thai)


def bang(k) -> dict:
    return k.goi("GET", "/api/bang-viec")


def can(k, kieu: str) -> list[dict]:
    return [c for c in bang(k)["can"] if c["kieu"] == kieu]


def giao(gio, loi_giao: str, **them) -> str:  # noqa: F811
    """Giao một việc chạy ngay phía sau, đợi xong, trả mã việc."""
    v = gio.dat(loi_giao, {"kieu": "lam_ngay"}, **them)
    cho(gio, v["ma"], "xong", "hong")
    return v["ma"]


def tra_loi(gio, viec: str) -> str:  # noqa: F811
    return kho.mot(gio.bo_nao(), "SELECT t.chu FROM lan_chay c JOIN tin t ON t.ma=c.tin WHERE c.viec=? ORDER BY c.rowid DESC LIMIT 1", viec)["chu"]


def tep(gio, ten: str) -> bool:  # noqa: F811
    return (kho.thu_muc_tep(gio.bo_nao()) / ten).exists()


# ---------- một trang ----------
def test_viec_nen_xong_thi_vao_da_xong_mo_ra_thay_vi_sao_chay(tam, nhi, gio):  # noqa: F811
    ma = giao(gio, "noi Có 3 tệp mới")
    b = bang(tam)
    assert [x["chu"] for x in b["xong"] if x["viec"] == ma] == ["Có 3 tệp mới"] and not b["can"]
    lan, = tam.goi("GET", f"/api/bang-viec/viec/{ma}")
    assert lan["vi_sao"] == "Làm ngay, chạy phía sau" and lan["trang_thai"] == "xong"
    tam.goi("POST", f"/api/viec/{ma}/chay")
    gio.cho(ma, 2, "xong")
    assert tam.goi("GET", f"/api/bang-viec/viec/{ma}")[0]["vi_sao"] == "Bấm Chạy ngay"
    assert bang(nhi)["viec"] == [] and bang(nhi)["xong"] == []
    nhi.goi("GET", f"/api/bang-viec/viec/{ma}", ma=404)
    nhi.goi("POST", f"/api/bang-viec/lan/{lan['lan']}/xem", ma=404)


def test_the_dang_doi_nam_o_can_anh_chi(tam, gio):  # noqa: F811
    v = gio.dat(GUI_THU % "thư nền", SANG)
    tam.goi("POST", f"/api/viec/{v['ma']}/chay")
    gio.cho_the(v["ma"])
    c, = can(tam, "the")
    assert c["ten"] == "Việc thử" and c["the"]["tham_so"]["body"] == "thư nền"
    tam.goi("POST", f"/api/the/{c['the']['ma']}", dong_y=True)
    gio.cho(v["ma"], 1, "xong")
    assert not can(tam, "the")


def test_viec_hong_nam_o_can_anh_chi_toi_khi_bo_qua(tam, gio):  # noqa: F811
    ma = gio.dat("het luot", {"kieu": "lam_ngay"})["ma"]
    cho(gio, ma, "cho_lai")
    gio.toi("2031-03-03T06:11:00")  # thử lại một lần vẫn hết lượt
    cho(gio, ma, "hong")
    c, = can(tam, "hong")
    assert c["viec"] == ma and c["loi"]
    tam.goi("POST", f"/api/bang-viec/lan/{c['lan']}/xem")
    tam.goi("POST", f"/api/bang-viec/lan/{c['lan']}/xem", bo_dau=True)  # Hoàn tác
    assert any(x.get("lan") == c["lan"] for x in tam.goi("GET", "/api/bang-viec")["can"])
    tam.goi("POST", f"/api/bang-viec/lan/{c['lan']}/xem")
    assert not can(tam, "hong") and any(x["viec"] == ma and x["trang_thai"] == "hong" for x in bang(tam)["xong"])


def test_dong_tom_tat_la_cau_dau_khong_co_manh_bang_mo_ra_co_du_va_co_tep(tam, gio):  # noqa: F811
    kho.thu_muc_tep(gio.bo_nao()).joinpath("tong.txt").write_text("x", "utf-8")
    ma = giao(gio, 'goi Write {"file_path": "tong.txt", "content": "x"}')
    lan, = tam.goi("GET", f"/api/bang-viec/viec/{ma}")
    assert lan["tep"] == ["tong.txt"]
    chu = "Tổng chưa giao **1.650.000 đồng**, đã ghi vào `tong.txt`.\n\n| Đơn | Tiền |\n| --- | --- |\n| Chị Lan | 450.000 |\n\n" + "Đơn cô Mai trễ hai ngày nên cần gọi lại sớm. " * 6
    kho.sua(gio.bo_nao(), "tin", kho.mot(gio.bo_nao(), "SELECT tin FROM lan_chay WHERE viec=?", ma)["tin"], chu=chu)
    x, = [x for x in bang(tam)["xong"] if x["viec"] == ma]
    assert x["chu"].startswith("Tổng chưa giao 1.650.000 đồng, đã ghi vào tong.txt.\nĐơn cô Mai") and x["chu"].endswith("sớm.") and "|" not in x["chu"] and "--" not in x["chu"]
    assert tam.goi("GET", f"/api/bang-viec/viec/{ma}")[0]["chu"] == chu
    assert bang_viec.tom_tat("chữ " * 200).endswith("chữ…") and "\n" not in bang_viec.tom_tat("Dòng một.\n" * 60)
    dai = [f"Dòng {i}: " + "bán được nhiều ly hơn hôm trước vì trời nắng, khách quen ghé đông, " * 4 for i in range(1, 4)]
    r = bang_viec.tom_tat("\n\n".join(dai)).split("\n")
    assert [d[:6] for d in r] == ["Dòng 1", "Dòng 2", "Dòng 3"] and all(len(d) <= 111 and d.endswith("…") for d in r)  # bản tin ba dòng dài vẫn thấy đủ ba dòng
    assert bang_viec.tom_tat("**Muối Mây** 204 ly\n\n- Trà đào 138 ly\n- Bạc xỉu 90 ly") == "Muối Mây 204 ly\nTrà đào 138 ly\nBạc xỉu 90 ly"  # bản tin ngắn hiện đủ mọi dòng, khỏi bấm


def test_viec_zero_noi_chua_lam_duoc_thi_nam_o_can_anh_chi_sua_loi_giao_roi_chay_lai(tam, gio, p):  # noqa: F811
    ma = giao(gio, "noi **Chưa làm được:** không có tệp sổ quỹ tháng 13.", ten="")
    c, = can(tam, "hong")
    assert c["viec"] == ma and c["loi"] == "Không có tệp sổ quỹ tháng 13." and not any(x["viec"] == ma for x in bang(tam)["xong"])
    b = next(b for b in tam.goi("GET", "/api/bao")["ds"] if b["viec"] == ma)
    assert b["loai"] == "hong" and b["tieu_de"].startswith("Chưa làm được: ") and b["chu"] == "Không có tệp sổ quỹ tháng 13."
    p.goto("/#/viec")
    the = p.locator(".bv-can")
    expect(the).to_contain_text("Không có tệp sổ quỹ tháng 13.")
    expect(the.locator(".hang .nut")).to_have_text(["Sửa lời giao", "Chạy lại", "Bỏ qua"])  # chạy lại y nguyên thì hỏng y như cũ
    the.get_by_role("button", name="Sửa lời giao").press("Enter")
    expect(the.get_by_label("Việc cần làm")).to_be_focused()
    p.keyboard.press("Escape")
    expect(the.get_by_label("Việc cần làm")).to_have_count(0)
    expect(the.get_by_role("button", name="Sửa lời giao")).to_be_focused()
    the.get_by_role("button", name="Sửa lời giao").click()
    the.get_by_label("Việc cần làm").fill("noi Tổng thu 12 triệu")
    the.get_by_role("button", name="Giao lại").click()
    xong = p.locator(".bv-phan", has=p.get_by_role("heading", name="Đã xong"))
    expect(xong).to_contain_text("Tổng thu 12 triệu", timeout=15000)
    expect(p.locator(".bv-can")).to_have_count(0)
    x, = [x for x in bang(tam)["xong"] if x["viec"] == ma]
    assert x["trang_thai"] == "xong" and x["ten"].startswith("Noi Tổng thu")  # tên tự đặt đi theo lời giao mới


@pytest.mark.parametrize("cuoi,hong", [("[Kết quả: không làm được]", True), ("**[Kết quả: Không làm được].**", True), ("[Kết quả: làm được]", False)])
def test_viec_nen_dat_hay_khong_theo_dong_cuoi_zero_tu_cham_va_dong_do_khong_hien_ra(tam, gio, cuoi, hong):  # noqa: F811
    chu = "Trong thư mục không có sổ quỹ tháng 13."  # câu mở đầu không theo mẫu nào
    ma = giao(gio, "khoi " + json.dumps(f"{chu}\n\n{cuoi}", ensure_ascii=False), ten="Sổ quỹ")
    assert tra_loi(gio, ma) == chu
    assert [c["loi"] for c in can(tam, "hong") if c["viec"] == ma] == ([chu] if hong else [])
    assert [x["trang_thai"] for x in bang(tam)["xong"] if x["viec"] == ma] == ([] if hong else ["xong"])


def test_bam_khong_cho_the_thi_viec_ghi_la_chua_lam(tam, gio):  # noqa: F811
    v = gio.dat(GUI_THU % "thư không gửi", SANG)
    tam.goi("POST", f"/api/viec/{v['ma']}/chay")
    tam.goi("POST", f"/api/the/{gio.cho_the(v['ma'])['ma']}", dong_y=False)
    gio.cho(v["ma"], 1, "xong")
    x, = [x for x in bang(tam)["xong"] if x["viec"] == v["ma"]]
    assert x["trang_thai"] == "chua_lam" and not bang(tam)["can"]
    b = next(b for b in tam.goi("GET", "/api/bao")["ds"] if b["viec"] == v["ma"] and not b["the"])
    assert b["loai"] == "chua_lam" and b["tieu_de"] == "Chưa làm: Việc thử"


# ---------- đặt theo giờ ngay tại trang ----------
def test_dat_theo_gio_hoi_gio_tai_cho_mac_dinh_mot_lan(tam, p):  # noqa: F811
    truoc = {v["ma"] for v in tam.goi("GET", "/api/viec")}
    p.goto("/#/viec")
    p.get_by_role("button", name="Giao việc", exact=True).click()
    p.get_by_label("Giao việc gì?").fill("noi Ghi nhịp")
    p.get_by_role("button", name="Đặt theo giờ").click()
    expect(p.get_by_label("Khi nào chạy")).to_have_value("mot_lan")
    assert p.url.endswith("#/viec") and "Khi có sự kiện" not in p.get_by_label("Khi nào chạy").inner_text()
    dat = p.get_by_role("button", name="Đặt lịch")
    for co in ({"width": 390, "height": 844}, {"width": 1280, "height": 800}):
        p.set_viewport_size(co)
        for mo in (False, True):  # mở phần gập ra dài hơn màn thì nút vẫn còn đó
            p.locator(".bv-gio details").evaluate("(e, mo) => { e.open = mo; }", mo)
            expect(dat).to_be_in_viewport(ratio=1)
    p.get_by_label("Ngày giờ").fill("")
    p.get_by_role("button", name="Đặt lịch").click()
    assert {v["ma"] for v in tam.goi("GET", "/api/viec")} == truoc  # chưa có giờ thì chưa đặt gì
    p.get_by_label("Ngày giờ").fill("2050-03-04T09:30")
    p.get_by_role("button", name="Đặt lịch").click()
    expect(p.locator(".bao-noi")).to_contain_text("Một lần, 9:30 4/3/2050")
    v, = [v for v in tam.goi("GET", "/api/viec") if v["ma"] not in truoc]
    assert v["lich"] == {"kieu": "mot_lan", "luc": "2050-03-04T09:30:00"} and v["loi_giao"] == "noi Ghi nhịp" and p.url.endswith("#/viec")
    tam.goi("DELETE", f"/api/viec/{v['ma']}")


def test_dat_viec_trong_chat_thi_kem_ma_viec_de_hien_the_nho(tam, gio):  # noqa: F811
    t = tam.hoi('zero dat_viec {"ten": "Báo cáo", "kieu": "lam", "loi_giao": "noi 5", "lich": {"kieu": "ngay", "gio": "07:00"}}')
    v, = [v for v in tam.goi("GET", "/api/viec") if v["ten"] == "Báo cáo"]
    assert t["mang"]["viec"] == [v["ma"]] and "viec" not in tam.hoi("noi chào").get("mang", {})


# ---------- lệnh máy nào phải hỏi ----------
@pytest.mark.parametrize("lenh,viec", [
    ('cd "C:/bo_nao/tep" && ls -la thu/ 2>&1; if [ -f thu/su-kien.txt ]; then echo "--- content:"; cat -A thu/su-kien.txt | tail -n 20; fi', ""),
    ("[ -d thu ] && cut -d , -f 2 don.csv | sort", ""), ("cat gui.py", ""), ("grep start nhat-ky.txt", ""), ("for f in *.txt; do head -n 2 $f; done", ""), ("python tinh.py", ""), ("test -f a.txt && python tinh.py", ""),
    ("python gui.py", "điều khiển"), ("cat a.txt; python gui.py", "điều khiển"), ("ls\npython gui.py", "điều khiển"), ("echo $(python gui.py)", "điều khiển"), ("ls | python gui.py", "điều khiển"), ("start zalo.exe", "mở một chương trình"),
    ('curl -s "http://x.vn/a?b=1&c=2" -d "{}" ', "gửi dữ liệu"), ("curl -F tep=@a.txt http://x.vn", "gửi dữ liệu"), ("curl -X POST http://x.vn", "gửi dữ liệu"), ("curl.exe --data-binary @a.txt http://x.vn", "gửi dữ liệu"),
    ("gh api repos/a/b/issues -f title=x", "gửi dữ liệu"), ("git push", "gửi dữ liệu"), ('echo "import pyautogui" > x.py', "điều khiển")])
def test_lenh_chi_xem_thi_khong_hoi_lenh_gui_hay_dieu_khien_thi_hoi(tmp_path, lenh, viec):
    (tmp_path / "gui.py").write_text("import pyautogui\n", "utf-8")
    (tmp_path / "tinh.py").write_text("print(1)\n", "utf-8")
    ra = quyen.lenh_lam_that(lenh, tmp_path)
    assert ra.startswith(viec) and bool(ra) is bool(viec)


# ---------- công tắc ----------
def test_cong_tac_tat_thi_viec_nam_doi_loi_nhac_van_toi_bat_lai_thi_chay(tam, nhi, gio):  # noqa: F811
    nhi_bo = nhi.goi("GET", "/api/toi")["bo_nao"][0]["ma"]
    tam.goi("PUT", "/api/bang-viec/che-do", che="tat")
    t = tam.hoi('zero dat_viec {"ten": "Đếm", "kieu": "lam", "loi_giao": "noi 5", "lich": {"kieu": "lam_ngay"}}')["chu"]
    assert "CHƯA chạy" in t and "công tắc \"Zero tự làm việc nền\"" in t
    v, n = gio.viec(next(x["ma"] for x in tam.goi("GET", "/api/viec") if x["ten"] == "Đếm")), gio.dat("Uống nước", {"kieu": "mot_lan", "sau_phut": 5}, kieu="nhac")
    gio.toi("2031-03-03T06:06:00")
    gio.cho(n["ma"], 1, "xong")
    assert gio.viec(v["ma"])["gan_nhat"] is None and gio.viec(v["ma"])["dang_doi"]
    assert "đang Tắt" in tam.goi("POST", f"/api/viec/{v['ma']}/chay", ma=409)["loi"]
    assert "\"Zero tự làm việc nền\" đang Tắt" in tam.hoi("zero xem_viec {}")["chu"] and bang_viec.che_do(nhi_bo) == "chay"  # mỗi bộ não một công tắc
    tam.goi("PUT", "/api/bang-viec/che-do", che="chay")
    gio.cho(v["ma"], 1, "xong")


def test_quan_sat_thi_toi_gio_chi_thanh_goi_y_bam_moi_lam(tam, gio):  # noqa: F811
    tam.goi("PUT", "/api/bang-viec/che-do", che="quan_sat")
    v, d = gio.dat("noi đã làm", SANG), gio.dat("noi đã xem", SANG, quyen="doc")
    gio.toi("2031-03-03T07:00:00")
    gio.cho(d["ma"], 1, "xong")  # việc chỉ đọc thì vẫn chạy
    gio.cho(v["ma"], 1, "xong")
    g, = bang(tam)["goi_y"]
    assert g["viec"] == v["ma"] and tra_loi(gio, d["ma"]) == "đã xem"
    assert tam.goi("POST", f"/api/goi-y/{g['ma']}", nhan=True)["viec"] == v["ma"]
    gio.cho(v["ma"], 2, "xong")
    assert tra_loi(gio, v["ma"]) == "đã làm" and not bang(tam)["goi_y"]


def test_chi_quan_ly_doi_duoc_cong_tac(tam, nhi, gio):  # noqa: F811
    assert bang(nhi)["doi_duoc"]  # Nhi là Quản lý ở bộ não của mình
    bo = nhi.goi("GET", "/api/toi")["bo_nao"][0]["ma"]
    kho.ghi("", "UPDATE vai SET vai='nhan_vien' WHERE bo_nao=? AND nguoi=(SELECT ma FROM nguoi WHERE ten='Nhi')", bo)
    try:
        nhi.goi("PUT", "/api/bang-viec/che-do", ma=403, che="tat")
        assert not bang(nhi)["doi_duoc"]
    finally:
        kho.ghi("", "UPDATE vai SET vai='quan_ly' WHERE bo_nao=? AND nguoi=(SELECT ma FROM nguoi WHERE ten='Nhi')", bo)


# ---------- ba mức quyền ----------
@pytest.mark.parametrize("lenh", ['goi Write {"file_path": "cam.txt", "content": "x"}', 'zero run {"code": "open(1)"}', GUI_THU % "chào",
                                  'zero write_doc {"path": "cam.docx", "content": "x"}', 'zero edit_file {"path": "QUY-DINH.md", "old_string": "# ", "new_string": "x"}'])
def test_viec_chi_doc_khong_ghi_khong_gui_duoc_gi(tam, gio, lenh):  # noqa: F811
    ma = giao(gio, lenh, quyen="doc")
    chu = tra_loi(gio, ma)
    assert "Chỉ đọc" in chu and "CHƯA làm gì" in chu or "Không có công cụ" in chu, "công cụ ghi thì không đưa ra cho lượt chỉ đọc"
    assert not tep(gio, "cam.txt") and not tep(gio, "cam.docx") and not can(tam, "the")


def test_viec_chi_doc_van_doc_duoc(tam, gio):  # noqa: F811
    assert "Chỉ đọc" not in tra_loi(gio, giao(gio, "zero xem_viec {}", quyen="doc"))


def test_de_xuat_thi_lan_nao_cung_hoi(tam, gio):  # noqa: F811
    v = gio.dat(GUI_THU % "chào", SANG, quyen="de_xuat")
    for i in (1, 2):
        tam.goi("POST", f"/api/viec/{v['ma']}/chay")
        tam.goi("POST", f"/api/the/{gio.cho_the(v['ma'])['ma']}", dong_y=True)
        gio.cho(v["ma"], i, "xong")


# ---------- gửi dồn dập ----------
# ---------- gợi ý ----------
def test_goi_y_nhan_thi_chay_khong_thi_khong_neu_lai(tam, nhi, gio):  # noqa: F811
    bo, n = gio.bo_nao(), tam.goi("GET", "/api/toi")["nguoi"]["ma"]
    ma = bang_viec.goi_y(bo, n, "Gọi khách Lan", "noi đã soạn lời gọi", "Lan hẹn hôm nay, thấy ở thư sáng", "Thư", khoa="lan-24")
    assert ma and bang_viec.goi_y(bo, n, "Gọi lại Lan", "noi x", "như trên", "Thư", khoa="LAN-24") == ""
    nhi.goi("POST", f"/api/goi-y/{ma}", ma=404, nhan=True)
    v = tam.goi("POST", f"/api/goi-y/{ma}", nhan=True, loi_giao="noi đã sửa lời giao")["viec"]
    gio.cho(v, 1, "xong")
    assert tra_loi(gio, v) == "đã sửa lời giao"
    tam.goi("POST", f"/api/goi-y/{ma}", ma=409, nhan=False)
    ma = bang_viec.goi_y(bo, n, "Dọn kho", "noi x", "Kho đầy", "Tệp")
    tam.goi("POST", f"/api/goi-y/{ma}", nhan=False)
    assert bang_viec.goi_y(bo, n, "Dọn kho", "noi x", "Kho vẫn đầy", "Tệp") == "" and not bang(tam)["goi_y"]
    tam.goi("POST", f"/api/goi-y/{ma}/lay-lai")
    assert len(bang(tam)["goi_y"]) == 1


def test_nhieu_viec_toi_gio_mot_luc_thi_chay_tung_dot(tam, gio, monkeypatch):  # noqa: F811
    monkeypatch.setattr(theo_lich, "CUNG_LUC", 1)
    a, b = gio.dat("ngu", {"kieu": "lam_ngay"}), gio.dat("noi xong", {"kieu": "lam_ngay"}, ten="Sau")
    gio.cho(a["ma"], 1, "dang")
    time.sleep(0.2)
    assert gio.viec(b["ma"])["gan_nhat"] is None
    tam.goi("POST", f"/api/tin/{next(l.ma for l in luot.dang_chay.values() if l.lan)}/dung")
    gio.cho(b["ma"], 1, "xong")


def test_dat_theo_gio_va_sua_bang_ban_phim_esc_dong_duoc_con_tro_khong_roi(tam, gio, p):  # noqa: F811
    p.goto("/#/viec")
    nut_gio, giao_viec = p.get_by_role("button", name="Đặt theo giờ"), p.get_by_label("Giao việc gì?")
    p.get_by_role("button", name="Giao việc", exact=True).press("Enter")
    giao_viec.fill("Báo doanh thu hôm qua")
    nut_gio.press("Enter")
    expect(p.get_by_label("Khi nào chạy")).to_be_focused()
    p.keyboard.press("Escape")
    expect(p.get_by_label("Khi nào chạy")).to_have_count(0)
    expect(nut_gio).to_be_focused()
    expect(giao_viec).to_have_value("Báo doanh thu hôm qua")
    nut_gio.press("Enter")
    p.get_by_label("Khi nào chạy").select_option("ngay")
    p.get_by_role("button", name="Đặt lịch").press("Enter")
    expect(p.locator(".bao-noi")).to_contain_text("Đã đặt")
    expect(nut_gio).to_be_focused()  # đặt xong thì ô giao việc đóng lại
    the = p.locator(".bv-dong", has_text="Báo doanh thu hôm qua")
    if the.get_attribute("open") is None:
        the.locator("summary").first.press("Enter")
    for dong in (lambda: p.keyboard.press("Escape"), lambda: the.get_by_role("button", name="Lưu").press("Enter")):
        the.get_by_role("button", name="Sửa", exact=True).press("Enter")
        expect(the.get_by_label("Tên việc")).to_be_focused()
        dong()
        expect(the.get_by_label("Tên việc")).to_have_count(0)
        expect(the.get_by_role("button", name="Sửa", exact=True)).to_be_focused()


def test_bam_xong_mot_the_thi_the_ke_chua_truot_toi_duoi_ngon_tay_va_hoan_tac_duoc(tam, gio, p):  # noqa: F811
    for so in (31, 32):
        giao(gio, f"noi **Chưa làm được:** thiếu tệp số {so}.", ten=f"Việc thiếu {so}")
    p.goto("/#/viec")
    the = p.locator(".bv-can")
    expect(the).to_have_count(2)
    ke, y = the.nth(1), the.nth(1).bounding_box()["y"]
    ten = the.nth(0).locator("h2").inner_text()
    the.nth(0).get_by_role("button", name="Bỏ qua").click()
    da = p.locator(".bv-da")
    expect(da).to_contain_text(f"Đã bỏ qua: {ten}")
    assert abs(p.locator(".bv-can").first.bounding_box()["y"] - y) < 3 and ke
    da.get_by_role("button", name="Hoàn tác").click()
    expect(the).to_have_count(2)
    expect(da).to_have_count(0)
    for c in can(tam, "hong"):
        tam.goi("POST", f"/api/bang-viec/lan/{c['lan']}/xem")
