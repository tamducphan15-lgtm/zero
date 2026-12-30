"""Việc hẹn giờ và sự kiện trên thư mục trợ lý: gửi qua đúng một cổng như trong trò chuyện, sổ nhớ lần chạy nào đã gửi gì."""
import json
import sys
from pathlib import Path

import pytest
from playwright.sync_api import expect
from test_telegram import _may, doi, may, tg  # noqa: F401
from test_theo_lich import chay, chuong, gio  # noqa: F401
from test_trang import p, trinh_duyet  # noqa: F401

from zero import chu_nha, kho, luot
from zero.mang import bang_viec, thu_muc

NHA, KHACH = "me@nha.example", "hanh@anphat.example"
GUI = 'goi mcp__thu__send_email {"to": "%s", "subject": "Nhắc", "body": "%s"}'


@pytest.fixture(scope="module")
def nen(tam, tmp_path_factory):
    toi = tam.goi("GET", "/api/toi")
    tam.ma, tam.bo = toi["nguoi"]["ma"], toi["bo_nao"][0]["ma"]
    tam.nha = thu_muc.nha(tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"])
    qd = tam.nha / "cong-viec/QUY-DINH.md"
    qd.write_text(qd.read_text("utf-8").replace("Người trong nhà:", f"Người trong nhà: {NHA}"), "utf-8")
    tam.hop = tmp_path_factory.mktemp("hop") / "goi.jsonl"
    k = tam.goi("POST", "/api/ket-noi", dan_vao=json.dumps({"mcpServers": {"thu": {"command": sys.executable, "args": [str(Path(__file__).with_name("may_tin.py")), str(tam.hop)]}}}))
    tam.goi("PATCH", f"/api/ket-noi/{k['ma']}/quyen", muc="lam")
    tam.ung = k["ma"]
    yield tam
    tam.goi("DELETE", f"/api/ket-noi/{k['ma']}")


def _so(nen, chu: str) -> list[dict]:
    return [v for v in chu_nha.cua(nen.nha).viec_ra_ngoai() if v["vao"].get("body") == chu]


def test_loi_nhac_giong_het_cho_nguoi_nha_ngay_nao_cung_gui(nen, gio):
    v = gio.dat(GUI % (NHA, "Mẹ uống thuốc nhé"))
    for i, ngay in enumerate(("03", "04", "05"), 1):
        gio.toi(f"2031-03-{ngay}T07:00:01")
        assert gio.cho(v["ma"], i)["gan_nhat"]["trang_thai"] == "xong"
    assert len(_so(nen, "Mẹ uống thuốc nhé")) == 3 and not kho.doc(nen.bo, "SELECT 1 FROM the t JOIN lan_chay c ON c.ma=t.lan WHERE c.viec=?", v["ma"])


def test_gui_nguoi_ngoai_thi_bam_bao_nhieu_lan_van_hoi(nen, gio):
    v = gio.dat(GUI % (KHACH, "Báo giá tuần"), gui_cho="khach", mau="Báo giá tuần")
    for lan in range(1, 7):
        chay(gio, v, lan)
    kho.sua(nen.bo, "viec", v["ma"], tu_chay=1)  # được cho tự gửi từ hồi còn cách cũ
    chay(gio, v, 7)
    assert len(_so(nen, "Báo giá tuần")) == 7


def test_muc_de_xuat_thi_nguoi_nha_cung_hoi_muc_chi_doc_thi_khong_gui(nen, gio):
    chay(gio, gio.dat(GUI % (NHA, "đề xuất"), quyen="de_xuat"), 1, bam=False)
    chay(gio, gio.dat(GUI % (NHA, "chỉ đọc"), quyen="doc"), 1, bam=None)
    assert not [v for v in _so(nen, "đề xuất") if v["tinh_trang"] == "tra"] and not _so(nen, "chỉ đọc")


@pytest.mark.parametrize(("dang", "ket"), [("chưa gửi gì", "xong"), ("thư đang đi", "hong"), ("đã gửi xong", "hong")])
def test_may_tat_giua_chung_thi_khong_gui_lai(nen, gio, dang, ket):
    v, c = gio.dat("noi " + dang), chu_nha.cua(nen.nha)
    lan, ht = "lc" + v["ma"], nen.goi("POST", "/api/hoi-thoai")["ma"]
    kho.sua(nen.bo, "viec", v["ma"], hoi_thoai=ht)
    kho.them(nen.bo, "lan_chay", ma=lan, viec=v["ma"], tin="z" + v["ma"], hen_luc="2031-03-03T05:00:00", luc=kho.bay_gio(), trang_thai="dang")
    kho.them(nen.bo, "tin", ma="n" + v["ma"], hoi_thoai=ht, vai="nguoi", chu=v["loi_giao"], trang_thai="xong", luc=kho.bay_gio(), lan=lan)
    kho.them(nen.bo, "tin", ma="z" + v["ma"], hoi_thoai=ht, vai="zero", trang_thai="dang", luc=kho.bay_gio(), tra_loi_cho="n" + v["ma"], lan=lan)
    c.xin(ht, "l", ma := "g" + v["ma"], "mcp__thu__send_email", {"to": KHACH, "body": dang}, kenh="thu", lan=lan)  # soạn xong, chưa ai bấm
    if dang != "chưa gửi gì":
        c.da_bam(ma, True)
    if dang == "đã gửi xong":
        c.ket_qua(ma, "OK")
    luot.don_sau_khi_tat()
    assert gio.cho(v["ma"], 1, "xong", "hong")["gan_nhat"]["trang_thai"] == ket


def test_dut_mang_sau_khi_gui_thi_lan_lam_lai_gui_gi_cung_hoi(nen, gio):
    v, c = gio.dat(GUI % (NHA, "Mẹ ơi nhớ ăn sáng")), chu_nha.cua(nen.nha)
    lan = "dm" + v["ma"]
    kho.them(nen.bo, "lan_chay", ma=lan, viec=v["ma"], hen_luc="2031-03-03T05:00:00", luc=kho.bay_gio(), trang_thai="cho_lai", da_lai=1, lai_luc="2031-03-03T05:10:00")
    assert c.xin("p", "l", "dm1", "mcp__thu__send_email", {"to": NHA, "body": "Mẹ nhớ ăn sáng"}, kenh="thu", lan=lan).kieu == "cho"
    c.ket_qua("dm1", "OK")
    the = gio.cho_the(v["ma"])  # lần làm lại viết khác vài chữ
    nen.goi("POST", f"/api/the/{the['ma']}", dong_y=False)
    gio.cho(v["ma"])
    assert not [x for x in _so(nen, "Mẹ ơi nhớ ăn sáng") if x["tinh_trang"] == "tra"]


def test_da_bam_dong_y_ma_may_tat_thi_mo_lai_van_gui(nen, gio, monkeypatch):
    monkeypatch.setattr(luot, "DOI_NEN", 0.3)
    v = gio.dat(GUI % (KHACH, "đồng ý rồi tắt máy"))
    nen.goi("POST", f"/api/viec/{v['ma']}/chay")
    gio.cho(v["ma"])
    lan = kho.mot(nen.bo, "SELECT * FROM lan_chay WHERE viec=?", v["ma"])
    the = kho.mot(nen.bo, "SELECT * FROM the WHERE lan=?", lan["ma"])
    cu = kho.mot(nen.bo, "SELECT * FROM tin WHERE ma=?", lan["tin"])
    kho.sua(nen.bo, "the", the["ma"], trang_thai="dong_y", da_chay=0)
    kho.them(nen.bo, "the", **{**the, "ma": "b" + the["ma"], "canh": ""})  # thẻ thứ hai của cùng lần chạy, còn chờ
    kho.them(nen.bo, "tin", ma="n" + cu["ma"], hoi_thoai=cu["hoi_thoai"], vai="zero", trang_thai="dang", luc=kho.bay_gio(), tra_loi_cho=cu["tra_loi_cho"], lan=lan["ma"], vet=json.dumps({"the": the["ma"]}))
    kho.sua(nen.bo, "lan_chay", lan["ma"], trang_thai="dang", tin="n" + cu["ma"])
    luot.don_sau_khi_tat()
    doi(lambda: [x for x in _so(nen, "đồng ý rồi tắt máy") if x["tinh_trang"] == "tra"])


def test_dong_so_cut_vi_mat_dien_khong_lam_moi_lan_sau_bi_coi_la_da_gui(nen):
    so = nen.nha / "canh-giu/so.jsonl"
    with so.open("ab") as f:
        f.write(b'{"buoc": "xi\n')
    assert not chu_nha.cua(nen.nha).co_the_da_gui("lần chưa từng có")


def test_ung_dung_moi_noi_van_gui_luon_cho_nguoi_trong_nha_nguoi_ngoai_thi_hoi(nen, gio):
    nen.goi("PATCH", f"/api/ket-noi/{nen.ung}/quyen", muc="hoi")
    try:
        chay(gio, gio.dat(GUI % (NHA, "ứng dụng mới nối")), 1, bam=None)
        assert _so(nen, "ứng dụng mới nối")[0]["tinh_trang"] == "tra"
        chay(gio, gio.dat(GUI % (KHACH, "ứng dụng mới, khách")), 1, bam=False)
        assert _so(nen, "ứng dụng mới, khách")[0]["tinh_trang"] != "tra"
    finally:
        nen.goi("PATCH", f"/api/ket-noi/{nen.ung}/quyen", muc="lam")


def test_bam_muon_tren_telegram_thi_gui_dung_mot_lan(nen, gio, may, monkeypatch):  # noqa: F811
    monkeypatch.setattr(luot, "DOI_NEN", 0.3)
    may.da_xem = may.tin()[-1]["message_id"]
    v = gio.dat("goi mcp__thu__send_email " + json.dumps({"to": KHACH, "subject": "Nhắc", "body": "bấm muộn", "attachments": ["_du-an/bao-gia/báo giá.docx"]}, ensure_ascii=False), ten="Nhắc khách")
    nen.goi("POST", f"/api/viec/{v['ma']}/chay")
    assert gio.cho(v["ma"])["gan_nhat"]["trang_thai"] == "xong" and not _so(nen, "bấm muộn")[0]["tinh_trang"] == "tra"
    t = may.tra("bấm muộn")
    assert "Tệp kèm:\nbáo giá.docx" in t["chu"] and "_du-an" not in t["chu"] and "Nên biết trước khi bấm" in t["chu"], "thẻ trên điện thoại nói đủ như thẻ trên trang"
    may.bam(t, "Gửi" if any(n["text"] == "Gửi" for h in t["nut"] for n in h) else "Đồng ý")
    doi(lambda: [v for v in _so(nen, "bấm muộn") if v["tinh_trang"] == "tra"])
    assert len([v for v in _so(nen, "bấm muộn") if v["tinh_trang"] == "tra"]) == 1


def test_nguon_cu_goi_thang_ung_dung_thi_thanh_viec_cua_zero_du_du_lieu(nen, gio):
    dich = {"ung_dung": nen.ung, "cong_cu": "send_email", "tham_so": {"to": "{email}", "body": "Cảm ơn {ten}, ngày {hôm nay}"}}
    nen.goi("POST", "/api/su-kien", 400, loai="webhook", ten="Đơn mới", lam="cong_cu", dich=dich)
    n = nen.goi("POST", "/api/su-kien", loai="webhook", ten="Đơn mới", lam="bao", telegram=False)
    kho.sua(nen.bo, "sk_nguon", n["ma"], lam="cong_cu", dich=json.dumps(dich), chon=json.dumps([["ten"]]))
    nen.http.post(n["dia_chi"].split("/", 3)[3].join(["/", ""]), json={"email": "binh@web.example", "ten": "Bình"})
    moi = doi(lambda: next((x for x in nen.goi("GET", "/api/su-kien") if x["ma"] == n["ma"] and x["lam"] == "viec"), None))
    giao = moi["dich"]["giao"]
    assert "to: {email}" in giao and "Cảm ơn {ten}" in giao and "{hôm nay}" not in giao
    lan = doi(lambda: kho.mot(nen.bo, "SELECT * FROM lan_chay WHERE viec=? AND trang_thai<>'dang'", moi["dich"]["viec"]))
    assert "binh@web.example" in lan["su_kien"], "trang chỉ chọn hiện tên, nhưng lời gọi cần cả email"
    assert "hỏi trước khi gửi" in json.dumps(nen.goi("GET", "/api/bao"), ensure_ascii=False)
    q = chu_nha.cua(nen.nha).xin("p-moi", "l", "sk1", "mcp__thu__send_email", {"to": "binh@web.example", "body": "x"}, kenh="thu")
    assert q.kieu == "hoi" and "KHÔNG THẤY" not in q.ly, "địa chỉ nằm trong tin thì đừng báo là không biết ở đâu ra"
    nen.goi("DELETE", f"/api/su-kien/{n['ma']}")


def test_trang_viec_noi_dung_luat_moi_khong_con_nam_lan(nen, gio, p):  # noqa: F811
    v = gio.dat("noi xong", ten="Nhắc khách", gui_cho="khach")
    p.goto(f"/#/viec/{v['ma']}")
    p.get_by_role("button", name="Sửa").first.click()
    expect(p.get_by_text("Người trong nhà thì gửi luôn, người ngoài thì hỏi trước.").last).to_be_visible()
    expect(p.get_by_label("Có gửi chữ cho ai khác không")).to_be_hidden()
    expect(p.get_by_text("5 lần")).to_have_count(0)
    expect(p.get_by_label("Ai làm")).to_be_hidden()
    expect(p.get_by_label("Quy trình")).to_be_hidden()


def test_trang_da_gui_ke_ten_viec_khong_ke_loi_giao_dai(nen, gio, p):  # noqa: F811
    v = gio.dat(GUI % (NHA, "Mẹ nhớ tưới cây"), ten="Nhắc mẹ tưới cây")
    chay(gio, v, 1, bam=None)
    p.goto("/#/da-gui")
    dong = p.get_by_role("listitem").filter(has_text="Nhắc mẹ tưới cây").first
    dong.locator("summary").click()
    expect(dong.get_by_text("goi mcp__")).to_have_count(0)


def test_them_noi_bao_tin_mac_dinh_la_trang_web_va_noi_truoc_khi_chua_mo_ra_mang(nen, p):  # noqa: F811
    p.goto("/#/su-kien")
    p.get_by_role("button", name="Thêm nơi báo tin").click()
    expect(p.get_by_label("Địa chỉ trang")).to_be_visible()
    p.get_by_role("radiogroup", name="loai").get_by_text("Dịch vụ khác gọi vào").click()
    expect(p.get_by_text("Zero đang chỉ mở trên máy này")).to_be_visible()


def test_mot_viec_gui_nguoi_nha_don_dap_thi_dung_lai_hoi(nen, gio, monkeypatch):  # noqa: F811
    monkeypatch.setattr(bang_viec, "GUI_NHIEU", 2)
    v = gio.dat("nhieu " + json.dumps([GUI % (NHA, f"thư dồn {i}") for i in range(4)], ensure_ascii=False), {"kieu": "ngay", "gio": "06:00"})
    nen.goi("POST", f"/api/viec/{v['ma']}/chay")
    t = gio.cho_the(v["ma"])
    assert "đã gửi hay sửa 2 lần trong 10 phút" in t["nhan"] and nen.hop.read_text("utf-8").count("thư dồn") == 2
    nen.goi("POST", f"/api/the/{t['ma']}", dong_y=True)  # đồng ý một lần là lượt này làm nốt
    gio.cho(v["ma"], 1, "xong")
    assert nen.hop.read_text("utf-8").count("thư dồn") == 4
