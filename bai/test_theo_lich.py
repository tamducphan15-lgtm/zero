"""Việc theo lịch: đặt bằng lời, tới giờ thì nhắc hoặc làm, kết quả nằm trong chuông, gửi ra ngoài thì hỏi đủ năm lần."""
import json
import sqlite3
import time
from datetime import datetime

import pytest

from zero import dong_co, kho, luot, theo_lich

SANG = {"kieu": "ngay", "gio": "07:00"}
GUI_THU = 'goi mcp__thu__send_email {"to": "lan@vidu.vn", "body": "%s"}'


class DongHo:
    """Bài kiểm vặn giờ, việc tới giờ chạy ngay ở lần ngó sau, không phải ngồi đợi."""

    def __init__(self, tam):
        self.nay, self.tam = datetime(2031, 3, 3, 6, 0), tam  # thứ Hai

    def toi(self, chu: str) -> None:
        self.nay = datetime.fromisoformat(chu)

    def dat(self, loi_giao: str, lich=SANG, **them) -> dict:
        return self.tam.goi("POST", "/api/viec", **{"ten": "Việc thử", "loi_giao": loi_giao, "kieu": "lam", "lich": lich, **them})

    def viec(self, ma: str) -> dict:
        return next(v for v in self.tam.goi("GET", "/api/viec") if v["ma"] == ma)

    def bo_nao(self) -> str:
        return self.tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]

    def so_lan(self, ma: str) -> int:
        return kho.mot(self.bo_nao(), "SELECT count(*) n FROM lan_chay WHERE viec=?", ma)["n"]

    def cho(self, ma: str, lan: int = 1, *trang_thai) -> dict:
        """Đợi lần chạy thứ `lan` xong rồi trả về việc."""
        for _ in range(600):
            co = self.so_lan(ma) >= lan
            v = self.viec(ma)
            if co and (v["gan_nhat"]["trang_thai"] in trang_thai if trang_thai else v["gan_nhat"]["trang_thai"] != "dang"):
                return v
            time.sleep(0.02)
        raise AssertionError(f"chờ mãi không xong: {v}")

    def cho_the(self, ma: str) -> dict:
        for _ in range(600):
            if t := [t for l in list(luot.dang_chay.values()) if l.lan for t in l.the.values() if t["ma"] in luot._the_cho]:
                return t[0]
            time.sleep(0.01)
        raise AssertionError(f"không có thẻ: {self.viec(ma)}")

    def yen(self) -> None:
        time.sleep(0.12)  # vài lần ngó đồng hồ


@pytest.fixture
def gio(tam, monkeypatch):
    g = DongHo(tam)
    monkeypatch.setattr(theo_lich, "dong_ho", lambda: g.nay)
    yield g
    for v in tam.goi("GET", "/api/viec"):
        tam.goi("DELETE", f"/api/viec/{v['ma']}")


def chuong(k, viec: str) -> list[dict]:
    return [b for b in k.goi("GET", "/api/bao")["ds"] if b["viec"] == viec]


# ---------- đặt ----------
def test_dat_bang_loi_trong_chat_roi_nghe_lai_dung_gio(tam, gio):
    lich = {"kieu": "tuan", "thu": [0, 1, 2, 3, 4], "gio": "7:30"}
    dat = "zero dat_viec " + json.dumps({"ten": "Báo doanh thu", "kieu": "lam", "loi_giao": "Xem doanh thu hôm qua", "lich": lich, "gui_cho": "khong"})
    tin = tam.hoi(dat)
    assert "7:30 thứ Hai tới thứ Sáu mỗi tuần. Lần tới: 7:30 thứ Hai, 03/03/2031" in tin["chu"] and tin["kiem"]["ket_qua"] == "dat"
    assert tin["buoc"][0]["nhan"] == "Đặt việc theo lịch: Báo doanh thu"
    tam.hoi(dat)  # lượt chạy lại không đẻ việc thứ hai
    v, = tam.goi("GET", "/api/viec")
    assert (v["ten"], v["lich_chu"], v["lan_toi"][:16]) == ("Báo doanh thu", "7:30 thứ Hai tới thứ Sáu mỗi tuần", "2031-03-03T07:30")
    assert v["ma"] in tam.hoi("zero xem_viec {}")["chu"]
    assert "Lần tới: 9:00 thứ Ba, 04/03/2031" in tam.hoi("zero sua_viec " + json.dumps({"ma": v["ma"], "lich": {"kieu": "tuan", "thu": [1], "gio": "09:00"}}))["chu"]
    tam.hoi("zero bo_viec " + json.dumps({"ma": v["ma"]}))
    assert tam.goi("GET", "/api/viec") == []


def test_gio_da_qua_hay_lich_sai_thi_noi_ro(tam, gio):
    assert "đã qua rồi. Bây giờ là 6:00 thứ Hai" in tam.hoi('zero dat_viec {"ten": "x", "kieu": "nhac", "loi_giao": "x", "lich": {"kieu": "mot_lan", "luc": "2031-03-03T05:00"}}')["chu"]
    assert "Chưa viết việc" in tam.goi("POST", "/api/viec", ma=400, loi_giao=" ", lich=SANG)["loi"]


def test_noi_da_dat_ma_khong_dat_thi_bi_bat(tam, gio):
    assert tam.hoi("noi Đã đặt lịch 07:00 mỗi ngày để báo doanh thu.")["kiem"]["dieu"][0]["loai"] == "noi_xong"


def test_viec_cua_ai_nguoi_do_thay(tam, nhi, gio):
    v = gio.dat("xem đơn")
    assert nhi.goi("GET", "/api/viec") == []
    nhi.goi("PATCH", f"/api/viec/{v['ma']}", ma=404, ten="x")


# ---------- tới giờ ----------
def test_nhac_dung_gio_khong_goi_model(tam, gio):
    v = gio.dat("Uống thuốc sau ăn", {"kieu": "mot_lan", "sau_phut": 15}, kieu="nhac", ten="Uống thuốc")
    gio.toi("2031-03-03T06:14:59"); gio.yen()
    assert chuong(tam, v["ma"]) == []
    gio.toi("2031-03-03T06:15:00")
    v = gio.cho(v["ma"])
    b, = chuong(tam, v["ma"])
    assert (b["loai"], b["tieu_de"], b["chu"], b["da_doc"]) == ("nhac", "Nhắc: Uống thuốc", "Uống thuốc sau ăn", False)
    assert not v["bat"] and v["lan_toi"] is None  # việc một lần, xong là thôi
    tam.http.post("/api/bao/doc", json={"ma": b["ma"]})
    assert chuong(tam, v["ma"])[0]["da_doc"]


def test_viec_lam_chay_trong_hoi_thoai_rieng_kem_ket_qua_lan_truoc(tam, gio):
    v = gio.dat("xem đơn hôm qua")
    gio.toi("2031-03-03T07:00:01")
    v = gio.cho(v["ma"])
    assert v["gan_nhat"]["chu"] == "Đã nhận: xem đơn hôm qua" and v["lan_toi_chu"] == "7:00 thứ Ba, 04/03/2031"
    b, = chuong(tam, v["ma"])
    assert (b["loai"], b["tieu_de"], b["chu"], b["hoi_thoai"], b["tin"]) == ("ket_qua", "Việc thử", "Đã nhận: xem đơn hôm qua", v["hoi_thoai"], v["gan_nhat"]["tin"])
    hoi, dap = tam.goi("GET", f"/api/hoi-thoai/{v['hoi_thoai']}")["tin"]
    assert hoi["chu"] == "xem đơn hôm qua" and hoi["theo_lich"]["hen"].startswith("2031-03-03T07:00") and dap["ma"] == b["tin"]
    phien = kho.mot(gio.bo_nao(), "SELECT phien FROM hoi_thoai WHERE ma=?", v["hoi_thoai"])["phien"]
    gio.toi("2031-03-04T07:00:00")
    gio.cho(v["ma"], 2)
    moi = kho.mot(gio.bo_nao(), "SELECT phien FROM hoi_thoai WHERE ma=?", v["hoi_thoai"])["phien"]
    assert moi != phien and "Đã nhận: xem đơn hôm qua" in (kho.goc / "phien-gia" / moi).read_text("utf-8")


def test_chi_bao_khi_co_gi_moi_thi_khong_lam_on_chuong(tam, gio):
    v = gio.dat("noi Không có gì mới.", {"kieu": "moi", "phut": 30})
    gio.toi("2031-03-03T06:30:00")
    assert gio.cho(v["ma"])["lan_toi"][11:16] == "07:00" and chuong(tam, v["ma"]) == []


def test_tat_qua_nhieu_lan_thi_chay_bu_dung_mot_lan_va_noi_la_tre(tam, gio):
    v, moi = gio.dat("xem đơn"), gio.dat("ngó kho", {"kieu": "moi", "phut": 30}, ten="Ngó kho")
    gio.toi("2031-03-06T09:10:00")
    v = gio.cho(v["ma"]); gio.yen()
    assert gio.so_lan(v["ma"]) == 1 and v["lan_toi"].startswith("2031-03-07T07:00") and v["gan_nhat"]["tre"]
    assert chuong(tam, v["ma"])[0]["tieu_de"] == "Việc thử (chạy trễ, hẹn 7:00 thứ Hai, 03/03/2031)"
    assert gio.so_lan(moi["ma"]) == 0 and gio.viec(moi["ma"])["lan_toi"][11:16] == "09:30"  # việc lặp theo phút thì chờ lần sau


def test_dang_chay_thi_khong_chong_len_chinh_no_va_sua_luc_dang_chay_van_giu(tam, gio):
    v = gio.dat("ngu", {"kieu": "moi", "phut": 5})
    gio.toi("2031-03-03T06:05:00")
    gio.cho(v["ma"], 1, "dang")
    assert "đang chạy rồi" in tam.goi("POST", f"/api/viec/{v['ma']}/chay", ma=409)["loi"]
    gio.toi("2031-03-03T06:10:00"); gio.yen()
    assert gio.so_lan(v["ma"]) == 1
    tam.goi("PATCH", f"/api/viec/{v['ma']}", lich=SANG, loi_giao="xem đơn")
    tam.goi("POST", f"/api/tin/{gio.viec(v['ma'])['gan_nhat']['tin']}/dung")
    v = gio.cho(v["ma"])
    assert (v["gan_nhat"]["trang_thai"], v["loi_giao"], v["lan_toi"][:16]) == ("dung", "xem đơn", "2031-03-03T07:00")


def test_chay_ngay_tat_bat_xoa_lay_lai(tam, gio):
    v = gio.dat("xem đơn")
    tam.goi("POST", f"/api/viec/{v['ma']}/chay")
    assert gio.cho(v["ma"])["lan_toi"].startswith("2031-03-03T07:00")
    tam.goi("PATCH", f"/api/viec/{v['ma']}", bat=False)
    gio.toi("2031-03-05T09:00:00"); gio.yen()
    assert gio.so_lan(v["ma"]) == 1
    assert tam.goi("PATCH", f"/api/viec/{v['ma']}", bat=True)["lan_toi"].startswith("2031-03-06T07:00")
    tam.goi("DELETE", f"/api/viec/{v['ma']}")
    gio.toi("2031-03-08T09:00:00"); gio.yen()
    tam.goi("POST", f"/api/viec/{v['ma']}/lay-lai"); gio.yen()
    assert gio.viec(v["ma"])["lan_toi"].startswith("2031-03-09T07:00") and gio.so_lan(v["ma"]) == 1


# ---------- hỏng ----------
def test_claude_qua_tai_thi_thu_lai_mot_lan_sau_muoi_phut(tam, gio):
    v = gio.dat("hong lan dau")
    gio.toi("2031-03-03T07:00:00")
    v = gio.cho(v["ma"], 1, "cho_lai")
    assert v["gan_nhat"]["lai_luc"].startswith("2031-03-03T07:10") and chuong(tam, v["ma"]) == []
    gio.toi("2031-03-03T07:10:00")
    v = gio.cho(v["ma"], 1, "xong")
    assert "Lần này được" in v["gan_nhat"]["chu"] and [b["loai"] for b in chuong(tam, v["ma"])] == ["ket_qua"] and gio.so_lan(v["ma"]) == 1


def test_thu_lai_van_hong_thi_bao_hong(tam, gio):
    v = gio.dat("mat mang")
    gio.toi("2031-03-03T07:00:00"); gio.cho(v["ma"], 1, "cho_lai")
    gio.toi("2031-03-03T07:10:00"); gio.cho(v["ma"], 1, "hong"); gio.yen()
    b, = chuong(tam, v["ma"])
    assert b["loai"] == "hong" and "Không nối được tới Claude" in b["chu"] and b["tin"]


def test_zero_bi_tat_giua_chung(tam, gio):
    """Chưa làm đổi gì thì mở lại là làm lại ngay, đã gửi rồi thì chỉ báo, không gửi lần nữa."""
    bo = gio.bo_nao()
    for ten, buoc, ket in [("chỉ đọc", [], "xong"), ("đã gửi", [{"ma": "b", "ten": "mcp__thu__send_email", "nhan": "thư: send email", "tham_so": {}, "ket_qua": "ok", "trang_thai": "xong"}], "hong")]:
        v = gio.dat("xem đơn " + ten)
        ht = tam.goi("POST", "/api/hoi-thoai")["ma"]
        kho.sua(bo, "viec", v["ma"], hoi_thoai=ht)
        kho.them(bo, "lan_chay", ma="lc" + v["ma"], viec=v["ma"], tin="z" + v["ma"], hen_luc="2031-03-03T05:00:00", luc=kho.bay_gio(), trang_thai="dang")
        kho.them(bo, "tin", ma="n" + v["ma"], hoi_thoai=ht, vai="nguoi", chu=v["loi_giao"], trang_thai="xong", luc=kho.bay_gio(), lan="lc" + v["ma"])
        kho.them(bo, "tin", ma="z" + v["ma"], hoi_thoai=ht, vai="zero", trang_thai="dang", luc=kho.bay_gio(), tra_loi_cho="n" + v["ma"], lan="lc" + v["ma"],
                 cac_buoc=json.dumps(buoc))
        luot.don_sau_khi_tat()
        assert gio.cho(v["ma"], 1, "xong", "hong")["gan_nhat"]["trang_thai"] == ket, ten
        assert chuong(tam, v["ma"])[0]["loai"] == {"xong": "ket_qua", "hong": "hong"}[ket]


# ---------- gửi ra ngoài ----------
def chay(gio, v, lan: int, bam: bool | None = True) -> dict:
    gio.tam.goi("POST", f"/api/viec/{v['ma']}/chay")
    if bam is not None:
        gio.tam.goi("POST", f"/api/the/{gio.cho_the(v['ma'])['ma']}", dong_y=bam)
    return gio.cho(v["ma"], lan)


def test_gui_di_thi_hien_the_va_chuong_bao_ngay(tam, gio):
    v = gio.dat(GUI_THU % "chào", gui_cho="nguoi_nha")
    gio.toi("2031-03-03T07:00:00")
    the = gio.cho_the(v["ma"])
    b, = chuong(tam, v["ma"])
    assert (b["loai"], b["tieu_de"], b["the"]) == ("can_quyet", "Cần bấm: Việc thử", the["ma"]) and b["chu"].startswith("lan@vidu.vn · thu: send email") and gio.viec(v["ma"])["gan_nhat"]["cho_bam"]
    tam.goi("POST", f"/api/the/{the['ma']}", dong_y=True)
    v = gio.cho(v["ma"])
    assert v["bam_lien"] == 1 and [(b["loai"], b["da_doc"]) for b in chuong(tam, v["ma"])] == [("ket_qua", False), ("can_quyet", True)]


def test_viec_chi_doc_thi_tu_chay(tam, gio):
    v = gio.dat('goi mcp__pos__xem_doanh_thu {"ngay": "2031-03-02"}')
    assert "đã chạy mcp__pos__xem_doanh_thu" in chay(gio, v, 1, None)["gan_nhat"]["chu"]


@pytest.mark.parametrize("lenh", ["python -c 'import uiautomation'", "python gui.py"])
def test_lenh_may_dieu_khien_cua_so_cung_hien_the(tam, gio, lenh):
    kho.thu_muc_tep(gio.bo_nao()).joinpath("gui.py").write_text("import pyautogui\n", "utf-8")
    v = gio.dat("goi Bash " + json.dumps({"command": lenh, "description": "nhắn Lan"}))
    assert "chưa làm" in chay(gio, v, 1, False)["gan_nhat"]["chu"].lower()


def test_nam_lan_bam_lien_thi_hoi_roi_moi_tu_chay_phai_sua_thi_dem_lai(tam, gio):
    v = gio.dat(GUI_THU % "chào", gui_cho="nguoi_nha")
    chay(gio, v, 1); chay(gio, v, 2)
    assert chay(gio, v, 3, False)["bam_lien"] == 0  # bấm Không là đếm lại
    for i in range(4, 8):
        assert not chay(gio, v, i)["hoi_tu_chay"]
    assert "chưa đủ 5 lần" in tam.goi("PATCH", f"/api/viec/{v['ma']}", ma=409, tu_chay=True)["loi"]
    v = chay(gio, v, 8)
    assert v["hoi_tu_chay"] and not v["tu_chay"] and chuong(tam, v["ma"])[1]["tieu_de"] == 'Cho "Việc thử" tự gửi từ lần sau?'
    assert tam.goi("PATCH", f"/api/viec/{v['ma']}", tu_chay=True)["tu_chay"]
    v = chay(gio, v, 9, None)
    assert "đã chạy mcp__thu__send_email" in v["gan_nhat"]["chu"]
    tam.goi("POST", f"/api/tin/{v['gan_nhat']['tin']}/sua", dung_la="phải ghi rõ ngày")
    tam.goi("POST", f"/api/the/{gio.cho_the(v['ma'])['ma']}", dong_y=False)  # trả lời lại cũng phải hỏi, vì không gửi thêm lần nữa mà không ai biết
    v = gio.viec(v["ma"])
    assert (v["tu_chay"], v["bam_lien"]) == (False, 0)
    for b in tam.goi("GET", "/api/bai-hoc"):
        tam.goi("DELETE", f"/api/bai-hoc/{b['ma']}")


def test_doi_loi_giao_thi_dem_lai_doi_gio_thi_khong(tam, gio):
    v = gio.dat(GUI_THU % "chào")
    chay(gio, v, 1)
    assert tam.goi("PATCH", f"/api/viec/{v['ma']}", lich={"kieu": "ngay", "gio": "08:00"})["bam_lien"] == 1
    assert tam.goi("PATCH", f"/api/viec/{v['ma']}", loi_giao="việc khác")["bam_lien"] == 0


def test_gui_khach_chi_tu_chay_khi_dung_cau_mau(tam, gio):
    mau = "Chào {tên}, mai {giờ} mình có hẹn nhé."
    v = gio.dat(GUI_THU % "Chào chị Lan, mai 9 giờ mình có hẹn nhé.", gui_cho="khach", mau=mau)
    kho.sua(gio.bo_nao(), "viec", v["ma"], bam_lien=5)
    tam.goi("PATCH", f"/api/viec/{v['ma']}", tu_chay=True)
    assert "đã chạy" in chay(gio, v, 1, None)["gan_nhat"]["chu"]
    kho.sua(gio.bo_nao(), "viec", v["ma"], loi_giao=GUI_THU % "Chào chị Lan, quán giảm giá 50%.")
    assert "CHƯA làm" in chay(gio, v, 2, False)["gan_nhat"]["chu"]


@pytest.mark.parametrize("tham_so,khop", [
    ({"to": "lan@vidu.vn", "body": "Chào chị Lan, mai 9 giờ mình có hẹn nhé."}, True),
    ({"ten_hien": "chị Lan", "tin": {"chu": "Chào chị  Lan, mai 9 giờ mình có hẹn nhé."}}, True),
    ({"body": "Chào chị Lan, mai 9 giờ mình có hẹn nhé. Giảm giá 50%."}, False), ({"body": "Chào chị Lan, mai 9 giờ mình có hẹn nhé.", "subject": "Khuyến mãi lớn"}, False),
    ({"to": "lan@vidu.vn"}, False)])
def test_khop_cau_mau(tham_so, khop):
    assert theo_lich.khop_mau("Chào {tên}, mai {giờ} mình có hẹn nhé.", tham_so) is khop


def test_xoa_va_chi_tien_thi_luc_nao_cung_hien_the(tam, gio):
    v = gio.dat('goi mcp__pos__xoa_don {"don": "D05"}')
    kho.sua(gio.bo_nao(), "viec", v["ma"], tu_chay=1)
    assert "đã chạy" in chay(gio, v, 1)["gan_nhat"]["chu"]


def test_the_cua_viec_bam_muon_thi_gui_dung_mot_lan_va_tinh_mot_lan_bam_dung(tam, gio, monkeypatch):
    monkeypatch.setattr(dong_co, "DOI_NGUOI_BAM", 0.05)
    v = gio.dat(GUI_THU % "chào")
    v = chay(gio, v, 1, None)
    assert v["gan_nhat"]["cho_bam"] and v["bam_lien"] == 0 and [b["loai"] for b in chuong(tam, v["ma"])] == ["can_quyet"]
    tam.nghe(tam.goi("POST", f"/api/the/{chuong(tam, v['ma'])[0]['the']}", dong_y=True)["tin_zero"]["ma"])
    v = gio.cho(v["ma"], 1, "xong")
    assert not v["gan_nhat"]["cho_bam"] and v["bam_lien"] == 1 and gio.so_lan(v["ma"]) == 1
    assert [b["loai"] for b in chuong(tam, v["ma"])] == ["ket_qua", "can_quyet"]


# ---------- trang, sổ cũ, mở cùng Windows ----------
def test_dau_cua_hoi_thoai_doi_khi_viec_nen_them_tin(tam, gio):
    v = gio.dat("xem đơn")
    tam.goi("POST", f"/api/viec/{v['ma']}/chay")
    v = gio.cho(v["ma"])
    dau = tam.goi("GET", f"/api/bao?hoi_thoai={v['hoi_thoai']}")["dau"]
    assert dau == tam.goi("GET", f"/api/hoi-thoai/{v['hoi_thoai']}")["dau"]
    tam.goi("POST", f"/api/viec/{v['ma']}/chay"); gio.cho(v["ma"], 2)
    assert tam.goi("GET", f"/api/bao?hoi_thoai={v['hoi_thoai']}")["dau"] != dau


def test_so_cua_dot_2_mo_ra_con_nguyen_du_lieu(tmp_path, monkeypatch):
    monkeypatch.setattr(kho, "goc", tmp_path)
    monkeypatch.setattr(kho, "_da_nang", {})
    duong = tmp_path / "bo_nao" / "cu" / "so.db"
    duong.parent.mkdir(parents=True)
    con = sqlite3.connect(tmp_path / "dang-dung.db")  # dựng xong mới đưa vào chỗ, kẻo Zero của bài khác thấy sổ dở là mở
    con.executescript("".join(kho.NANG_SO[:2]) + """PRAGMA user_version=2;
        INSERT INTO hoi_thoai(ma, nguoi, luc) VALUES('h', 'n', '2026-12-22');
        INSERT INTO tin(ma, hoi_thoai, vai, chu, trang_thai, luc) VALUES('t', 'h', 'zero', 'câu cũ', 'xong', '2026-12-22');
        INSERT INTO the(ma, tin, hoi_thoai, nhan, cong_cu, tham_so, trang_thai, luc) VALUES('x', 't', 'h', 'n', 'Bash', '{}', 'cho', '2026-12-22');""")
    con.close()
    (tmp_path / "dang-dung.db").rename(duong)
    luot.don_sau_khi_tat()
    assert kho.mot("cu", "SELECT chu, lan FROM tin") == {"chu": "câu cũ", "lan": None}
    assert kho.mot("cu", "SELECT trang_thai FROM the")["trang_thai"] == "het_han" and kho.doc("cu", "SELECT * FROM viec") == []
    kho.dong()


def test_mo_cung_windows(tam, nhi):
    assert tam.goi("GET", "/api/khoi-dong") == {"bat": False}
    assert tam.goi("POST", "/api/khoi-dong", bat=True) == {"bat": True}
    loi_tat = (kho.goc / "startup" / "Zero.lnk").read_bytes()
    assert "--khong-mo".encode("utf-16-le") in loi_tat and "Zero.cmd".encode("utf-16-le") in loi_tat
    assert tam.goi("POST", "/api/khoi-dong", bat=False) == {"bat": False} == tam.goi("GET", "/api/khoi-dong")
    nhi.goi("POST", "/api/khoi-dong", ma=403, bat=True)
