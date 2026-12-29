"""Việc của tôi: đặt, nhắc đúng giờ đúng một lần, đánh dấu, hoàn tác, chuỗi thói quen, giao cho Zero, và không ai xem được của ai."""
import asyncio
import json
import sqlite3
import zipfile
from datetime import date, datetime, timedelta
from pathlib import Path

import pytest
from playwright.sync_api import expect
from test_telegram import TOKEN, doi, gan
from test_trang import p, trinh_duyet  # noqa: F401

from zero import kho, kiem, soat, theo_lich
from zero.mang import viec_toi


class DongHo:
    def __init__(self, luc: datetime):
        self.luc = luc

    def __call__(self) -> datetime:
        return self.luc


@pytest.fixture
def dh(monkeypatch):
    """Đồng hồ đứng yên ở 9 giờ sáng thứ Năm 24/12/2026, bài nào cần thì vặn."""
    d = DongHo(datetime(2026, 12, 24, 9, 0))
    monkeypatch.setattr(theo_lich, "dong_ho", d)
    monkeypatch.setattr(viec_toi, "NHIP", 0.05)
    return d


@pytest.fixture(scope="module")
def nao(tam) -> str:
    return tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]


@pytest.fixture(autouse=True)
def sach(nao, dh):
    kho.ghi(nao, "DELETE FROM vt_muc")
    kho.ghi(nao, "DELETE FROM vt_sach")
    kho.ghi(nao, "DELETE FROM bao")


def them(k, loai: str, ten: str, **t) -> dict:
    return k.goi("POST", "/api/cua-toi", loai=loai, ten=ten, **t)["muc"]


def xong(k, m: dict, **t) -> dict:
    return k.goi("POST", f"/api/cua-toi/{m['ma']}/xong", **t)


def xem(k) -> dict:
    return k.goi("GET", "/api/cua-toi")


def nhac(k) -> list[str]:
    return [b["tieu_de"] for b in k.goi("GET", "/api/bao")["ds"]]


def noi(k, **a) -> dict:
    return k.hoi("zero viec_cua_toi " + json.dumps(a))


# ---------- nhắc ----------
def test_hen_nhac_truoc_30_phut_dung_mot_lan(tam, nao, dh):
    m = them(tam, "hen", "Thợ sửa máy lạnh", luc="2026-12-25T15:00", ghi_chu="Số 5 ngõ 3")
    assert m["nhac_truoc"] == 30
    dh.luc = datetime(2026, 12, 25, 14, 29, 59)
    viec_toi.nhac(nao)
    assert not nhac(tam)
    dh.luc = datetime(2026, 12, 25, 14, 30, 1)
    viec_toi.nhac(nao)
    viec_toi.nhac(nao)
    b, = tam.goi("GET", "/api/bao")["ds"]
    assert b["tieu_de"] == "Còn 30 phút: Thợ sửa máy lạnh" and "15:00 thứ Sáu, 25/12/2026" in b["chu"] and "Số 5 ngõ 3" in b["chu"] and b["loai"] == "nhac"


def test_tat_may_mo_lai_chua_qua_thi_nhac_ngay_qua_roi_thi_noi_da_lo(tam, nao, dh):
    them(tam, "hen", "Khám răng", luc="2026-12-24T11:00", nhac_truoc=60)
    them(tam, "hen", "Họp phụ huynh", luc="2026-12-24T10:00")
    them(tam, "viec", "Gọi ngân hàng", luc="2026-12-24T10:10")
    dh.luc = datetime(2026, 12, 24, 10, 40)
    viec_toi.nhac(nao)
    assert sorted(nhac(tam)) == ["Chưa làm: Gọi ngân hàng", "Còn 20 phút: Khám răng", "Đã lỡ: Họp phụ huynh"]


def test_tat_ngang_giua_luc_nhac_thi_khong_nhac_hai_lan(tam, nao, dh):
    m = them(tam, "viec", "Uống thuốc", luc="2026-12-24T10:00")
    dh.luc = datetime(2026, 12, 24, 10, 0, 1)
    viec_toi.nhac(nao)
    kho.sua(nao, "vt_muc", m["ma"], nhac_luc="2026-12-24T10:00")  # như bị tắt sau khi đã ghi chuông mà chưa kịp gạch sổ
    viec_toi.nhac(nao)
    assert nhac(tam) == ["Tới giờ: Uống thuốc"]


def test_doi_gio_thi_nhac_theo_gio_moi_xong_roi_thi_khong_nhac(tam, nao, dh):
    m, x = them(tam, "hen", "Cà phê", luc="2026-12-24T10:00"), them(tam, "viec", "Nộp tiền điện", luc="2026-12-24T10:00")
    tam.goi("PATCH", f"/api/cua-toi/{m['ma']}", luc="2026-12-24T16:00")
    xong(tam, x)
    dh.luc = datetime(2026, 12, 24, 10, 5)
    viec_toi.nhac(nao)
    assert not nhac(tam)
    dh.luc = datetime(2026, 12, 24, 15, 31)
    viec_toi.nhac(nao)
    assert nhac(tam) == ["Còn 29 phút: Cà phê"]


def test_dat_sat_gio_thi_nhac_dung_gio_khong_nhac_ngay(tam, nao, dh):
    them(tam, "hen", "Shipper tới", luc="2026-12-24T09:10")
    viec_toi.nhac(nao)
    assert not nhac(tam)
    dh.luc = datetime(2026, 12, 24, 9, 10)
    viec_toi.nhac(nao)
    assert nhac(tam) == ["Tới giờ: Shipper tới"]


def test_viec_lap_xong_thi_sang_lan_sau_hen_lap_tu_sang(tam, nao, dh):
    m = them(tam, "viec", "Đổ rác", lap={"kieu": "tuan", "thu": [0, 3], "gio": "20:00"}, buoc=["Rác khô", "Rác ướt"])
    assert m["han"] == "2026-12-24T20:00"
    tam.goi("PATCH", f"/api/cua-toi/{m['ma']}", buoc=[{"ten": "Rác khô", "xong": True}, {"ten": "Rác ướt", "xong": False}])
    r = xong(tam, m)["muc"]
    assert r["han"] == "2026-12-28T20:00" and not any(b["xong"] for b in r["buoc"]) and xem(tam)["lap_xong"][0]["ten"] == "Đổ rác"
    h = them(tam, "hen", "Học đàn", lap={"kieu": "tuan", "thu": [3], "gio": "10:00"})
    sn = them(tam, "hen", "Sinh nhật mẹ", lap={"kieu": "nam", "ngay": 29, "thang": 2, "gio": "08:00"})
    assert sn["han"] == "2028-02-29T08:00" and "29/2 mỗi năm" in sn["lap_chu"]
    dh.luc = datetime(2026, 12, 24, 9, 30)
    viec_toi.nhac(nao)
    dh.luc = datetime(2026, 12, 24, 10, 5)
    viec_toi.nhac(nao)
    assert next(x for x in xem(tam)["hen"] if x["ma"] == h["ma"])["han"] == "2026-12-31T10:00" and nhac(tam) == ["Còn 30 phút: Học đàn"]


def test_vong_nen_that_khong_can_ai(tam, nao, monkeypatch):
    """Chạy bằng đồng hồ thật, không gọi model lần nào."""
    monkeypatch.setattr(theo_lich, "dong_ho", datetime.now)
    truoc = kho.mot(nao, "SELECT count(*) n FROM tin")["n"]
    m = them(tam, "viec", "Tắt bếp", luc=(datetime.now() + timedelta(hours=1)).isoformat(timespec="minutes"))
    kho.sua(nao, "vt_muc", m["ma"], nhac_luc="2000-01-01T00:00")
    assert doi(lambda: nhac(tam), 10) and kho.mot(nao, "SELECT count(*) n FROM tin")["n"] == truoc


# ---------- đánh dấu, hoàn tác ----------
def test_hoan_tac_tung_loai_doi_va_khong_de_len_thu_moi_hon(tam):
    r = tam.goi("POST", "/api/cua-toi", loai="viec", ten="Mua sữa", luc="2026-12-26")
    m = r["muc"]

    def lui(doi_):
        return tam.goi("POST", f"/api/cua-toi/hoan-tac/{doi_}")
    s = tam.goi("PATCH", f"/api/cua-toi/{m['ma']}", ten="Mua sữa tươi", luc="2026-12-27")
    assert "đổi tiếp" in tam.goi("POST", f"/api/cua-toi/hoan-tac/{r['doi']}", 409)["loi"]
    l = lui(s["doi"])
    assert (l["muc"]["ten"], l["muc"]["han"]) == ("Mua sữa", "2026-12-26")
    assert lui(l["doi"])["muc"]["ten"] == "Mua sữa tươi"  # làm lại
    x = xong(tam, m)
    assert xem(tam)["xong"][0]["ma"] == m["ma"] and not xem(tam)["viec"]
    lui(x["doi"])
    assert xem(tam)["viec"][0]["ma"] == m["ma"] and xem(tam)["thanh_tich"]["viec"] == 0
    lui(tam.goi("DELETE", f"/api/cua-toi/{m['ma']}")["doi"])
    assert len(xem(tam)["viec"]) == 1


def test_bam_xong_tren_loi_nhac_o_chuong_bam_lai_khong_nhay_lan_sau(tam, nao, dh):
    m = them(tam, "viec", "Uống thuốc", lap={"kieu": "ngay", "gio": "10:00"})
    dh.luc = datetime(2026, 12, 24, 10, 0)
    viec_toi.nhac(nao)
    khoa = tam.goi("GET", "/api/bao")["ds"][0]["viec"].removeprefix("cua-toi/")
    assert tam.goi("POST", "/api/cua-toi/nhac", khoa=khoa)["chu"].startswith("Xong: Uống thuốc.")
    assert tam.goi("GET", "/api/bao")["chua_doc"] == 0
    assert "đã xong hoặc đã đổi giờ" in tam.goi("POST", "/api/cua-toi/nhac", khoa=khoa)["chu"]
    assert next(x for x in xem(tam)["viec"] if x["ma"] == m["ma"])["han"] == "2026-12-25T10:00"


def test_telegram_co_nut_xong(tam, nao, dh, _telegram_gia):
    tg = _telegram_gia
    tg.them_bot(TOKEN)
    tam.goi("POST", "/api/telegram", token=TOKEN)
    may = gan(tg, tam, 777)
    them(tam, "viec", "Đón con", luc="2026-12-24T16:30")
    dh.luc = datetime(2026, 12, 24, 16, 30)
    viec_toi.nhac(nao)
    assert may.bam(may.tra("Tới giờ: Đón con"), "Xong")["text"] == "Xong: Đón con. Hôm nay sạch việc!"
    assert xem(tam)["xong"][0]["ten"] == "Đón con"


# ---------- thói quen ----------
@pytest.mark.parametrize("lam, thu, nghi, ra", [
    ("22 23 24", [], 0, (3, 3, 0)), ("22 23", [], 0, (2, 2, 0)), ("21 22", [], 0, (0, 2, 0)),  # hôm nay chưa làm thì chưa đứt, hôm qua bỏ là đứt
    ("20 21 23 24", [], 1, (4, 4, 0)), ("18 19 21 23 24", [], 1, (2, 3, 0)),
    ("16 18 21 23", [0, 2, 4], 0, (4, 4, 0)), ("", [], 2, (0, 0, 2))])
def test_chuoi(lam, thu, nghi, ra):
    assert viec_toi.chuoi({f"2026-12-{d}" for d in lam.split()}, thu, nghi, date(2026, 12, 24)) == ra


def test_thoi_quen_dat_moc_ngay_sach_tat_duoc_khong_nhac(tam, nao, dh):
    m = them(tam, "thoi_quen", "Đi bộ")
    v = them(tam, "viec", "Trả sách", luc="2026-12-24")
    for d in ("2026-12-22", "2026-12-23"):
        assert xong(tam, m, ngay=d)["mung"] == []
    assert xong(tam, m)["mung"] == ["Đi bộ: 3 ngày liền"]
    assert xong(tam, v)["mung"] == ["Hôm nay sạch việc"]
    t = xem(tam)["thanh_tich"]
    assert t["hom_nay_sach"] and t["sach"] == 1 and "3 ngày liền một thói quen" in t["huy_hieu"] and "ngày là tròn" in t["ke"]
    them(tam, "viec", "Thêm việc hôm nay", luc="2026-12-24")
    assert not xem(tam)["thanh_tich"]["hom_nay_sach"]
    xong(tam, m, co=False)
    tam.goi("PATCH", "/api/cua-toi/cai", mung=False)
    assert xong(tam, m)["mung"] == [] and xem(tam)["thoi_quen"][0]["chuoi"] == 3
    tam.goi("PATCH", "/api/cua-toi/cai", mung=True)
    dh.luc += timedelta(days=3)
    viec_toi.nhac(nao)
    assert not nhac(tam)
    assert "30 ngày" in tam.goi("POST", f"/api/cua-toi/{m['ma']}/xong", 400, ngay="2026-10-01")["loi"]


# ---------- trong chat ----------
def test_chua_gan_telegram_thi_zero_khong_hua_nhan_telegram(nhi):
    assert "chưa gắn Telegram" in noi(nhi, lam="them", loai="viec", ten="Tưới cây", luc="2026-12-25T07:00")["chu"]


def test_noi_trong_chat_them_doi_xong_bo_deu_co_bien_nhan(tam):
    t = noi(tam, lam="them", loai="hen", ten="Thợ sửa máy lạnh", luc="2026-12-25T15:00")
    c, = t["mang"]["viec_toi"]
    assert c["chu"] == "Đã thêm" and c["dong"] == "Lịch hẹn: Thợ sửa máy lạnh, 15:00 thứ Sáu, 25/12/2026, nhắc trước 30 phút" and c["doi"]
    t = noi(tam, lam="sua", ten="tho may lanh", luc="2026-12-26T09:00")
    assert "9:00 thứ Bảy, 26/12/2026" in t["mang"]["viec_toi"][0]["dong"]
    assert "Đã có sẵn" in noi(tam, lam="them", loai="hen", ten="thợ sửa máy lạnh", luc="2026-12-26T09:00")["chu"]
    noi(tam, lam="them", loai="viec", ten="Gọi ngân hàng")
    noi(tam, lam="them", loai="viec", ten="Gọi thợ điện")
    assert "mấy mục giống vậy" in noi(tam, lam="xong", ten="gọi")["chu"]
    t = noi(tam, lam="xong", ten="việc gọi ngân hàng")
    assert t["mang"]["viec_toi"][0]["chu"] == "Đã xong" and [m["ten"] for m in xem(tam)["viec"]] == ["Gọi thợ điện"]
    noi(tam, lam="chua_xong", ten="gọi ngân hàng")
    assert len(xem(tam)["viec"]) == 2
    t = noi(tam, lam="bo", ten="thợ điện")
    tam.goi("POST", f"/api/cua-toi/hoan-tac/{t['mang']['viec_toi'][0]['doi']}")
    assert "Gọi thợ điện" in noi(tam, lam="xem")["chu"]
    assert "đã qua rồi" in noi(tam, lam="them", loai="hen", ten="Hẹn cũ", luc="2026-12-20T09:00")["chu"] and "cần đủ ngày và giờ" in noi(tam, lam="them", loai="hen", ten="Hẹn thiếu", luc="2026-12-26")["chu"]


def test_xem_so_thay_ghi_chu_buoc_da_xong_buoc_con_lai_va_viec_vua_xong(tam, monkeypatch):
    ho_so = [{"ten": "Giấy khám sức khoẻ", "xong": True}, {"ten": "Hoá đơn ba tháng", "xong": True}, {"ten": "Đăng ký tập huấn"}, {"ten": "Nộp hồ sơ"}]
    them(tam, "viec", "Mua quà sinh nhật Nhi", luc="2026-12-27", ghi_chu="Thích đồ gốm.\nNăm ngoái đã tặng ấm trà.")
    xong(tam, them(tam, "viec", "Trả tiền điện"))
    for i in range(30):
        them(tam, "viec", f"Việc lặt vặt {i}", ghi_chu="Dặn dò dài để sổ dày lên. " * 8)
    them(tam, "viec", "Làm hồ sơ an toàn thực phẩm", buoc=ho_so)
    t = noi(tam, lam="xem")
    so = t["chu"]
    assert "đã xong: Giấy khám sức khoẻ; Hoá đơn ba tháng" in so and "còn lại: Đăng ký tập huấn; Nộp hồ sơ" in so
    assert "Thích đồ gốm. Năm ngoái đã tặng ấm trà." in so and "Trả tiền điện (đã xong thứ Năm, 24/12/2026)" in so
    assert "ghi chú" not in noi(tam, lam="sua", ten="quà sinh nhật Nhi", sao=True)["chu"]  # biên nhận vẫn một dòng
    thay = []

    async def hoi(dau_bai, *a, **k):
        thay.append(dau_bai)
        return {"cho": []}
    monkeypatch.setattr("zero.dong_co.hoi_json", hoi)
    ban = kiem.LuotXong("Còn thiếu giấy nào?", "Còn thiếu giấy khám sức khoẻ.", [{"ma": "1", "nhan": "Xem sổ", "ten": "mcp__zero__viec_cua_toi", "tham_so": {"lam": "xem"}, "trang_thai": "xong", "ket_qua": so}], Path("."), "", [], False)
    asyncio.run(soat.nguoi_soat(ban, [], "x"))
    assert "đã xong: Giấy khám sức khoẻ" in thay[0]  # sổ dài vẫn tới trọn tay người soát


def test_loi_dan_phan_ro_viec_cua_toi_va_viec_zero(tam):
    chu = tam.hoi("loi dan")["chu"]
    assert "viec_cua_toi" in chu and "tới lúc đó AI làm" in chu


# ---------- giao cho Zero ----------
def test_giao_cho_zero_roi_lay_ve(tam, nao):
    m = them(tam, "viec", "Soạn danh sách đồ Tết", ghi_chu="Cho sáu người")
    r = tam.goi("POST", f"/api/cua-toi/{m['ma']}/giao")
    ma = kho.mot(nao, "SELECT giao FROM vt_muc WHERE ma=?", m["ma"])["giao"]
    v = next(v for v in tam.goi("GET", "/api/viec") if v["ma"] == ma)
    assert r["zero"]["trang_thai"] == "doi" and v["lich"]["kieu"] == "mot_lan" and "Cho sáu người" in v["loi_giao"]
    r = tam.goi("POST", f"/api/cua-toi/{m['ma']}/lay-ve")
    assert "zero" not in r and ma not in {v["ma"] for v in tam.goi("GET", "/api/viec")}


# ---------- riêng tư ----------
def test_khong_ai_xem_duoc_cua_ai_ke_ca_chu(tam, nhi, nao, tmp_path):
    m = them(nhi, "viec", "Mua quà bí mật cho ba")
    ma_nhi = kho.mot(nhi.goi("GET", "/api/toi")["bo_nao"][0]["ma"], "SELECT nguoi FROM vt_muc WHERE ma=?", m["ma"])["nguoi"]
    kho.ghi(nao, "INSERT INTO vt_muc(ma, nguoi, loai, ten, luc) VALUES('cuanhi', ?, 'viec', 'Chuyện riêng của Nhi', '2026')", ma_nhi)  # cùng một bộ não với Chủ
    assert not xem(tam)["viec"] and "Chuyện riêng" not in noi(tam, lam="xem")["chu"]
    for ma in (m["ma"], "cuanhi"):
        for cach, duong in (("PATCH", ""), ("DELETE", ""), ("POST", "/xong"), ("POST", "/giao"), ("POST", "/lay-ve")):
            tam.goi(cach, f"/api/cua-toi/{ma}{duong}", 404)
    tep = tmp_path / "xuat.zip"
    tep.write_bytes(tam.http.get(f"/api/bo-nao/{nao}/xuat").content)
    zipfile.ZipFile(tep).extract("so.db", tmp_path)
    con = sqlite3.connect(tmp_path / "so.db")
    assert not con.execute("SELECT 1 FROM vt_muc").fetchall()
    con.close()
    for b in (nao, nhi.goi("GET", "/api/toi")["bo_nao"][0]["ma"]):
        assert "bí mật" not in json.dumps(kho.doc(b, "SELECT * FROM nhat_ky"), ensure_ascii=False)


# ---------- lịch ứng dụng khác ----------
def test_xem_kem_lich_ung_dung_chi_doc(tam, nao, monkeypatch):
    import mcp.types as mt

    from zero import cong_ung_dung
    da_goi = []
    kho.ghi(nao, "INSERT INTO ket_noi(ma, ten, kieu, dia_chi, dong_lenh, trang_thai, luc) VALUES('lichgia', 'Google Calendar', 'http', '', '[]', 'tot', '2026')")
    khuon = {"inputSchema": {"type": "object", "properties": {"timeMin": {"type": "string"}, "timeMax": {"type": "string"}, "calendarId": {"type": "string"}, "singleEvents": {"type": "boolean"}, "q": {"type": "string"}}}}
    for ten in ("GOOGLECALENDAR_EVENTS_LIST", "GOOGLECALENDAR_CREATE_EVENT"):
        kho.ghi(nao, "INSERT INTO cong_cu(ket_noi, ten, mo_ta, hoi_truoc, khuon) VALUES('lichgia', ?, '', 0, ?)", ten, json.dumps(khuon))

    async def goi_gia(self, ten, a):
        da_goi.append((ten, a))
        return mt.CallToolResult(content=[mt.TextContent(type="text", text=json.dumps({"items": [
            {"id": "1", "summary": "Họp tuần", "start": {"dateTime": "2026-12-25T02:00:00Z"}, "htmlLink": "https://calendar.google.com/x"}, {"id": "2", "summary": "Nghỉ lễ", "start": {"date": "2026-12-31"}, "htmlLink": "javascript:1"},
            {"id": "3", "summary": "Đã qua", "start": {"date": "2026-12-01"}}]}))])
    monkeypatch.setattr(cong_ung_dung.UngDung, "goi", goi_gia)
    assert [x["cong_cu"] for x in tam.goi("GET", "/api/cua-toi/cac-lich")] == ["GOOGLECALENDAR_EVENTS_LIST"]
    assert tam.goi("GET", "/api/cua-toi/lich-ngoai") == {"ten": "", "ds": []}
    tam.goi("PATCH", "/api/cua-toi/cai", lich_ngoai="lichgia")
    r = tam.goi("GET", "/api/cua-toi/lich-ngoai")
    gio = datetime.fromisoformat("2026-12-25T02:00:00+00:00").astimezone().strftime("%Y-%m-%dT%H:%M")
    assert r["ten"] == "Google Calendar" and [(x["ten"], x["han"], bool(x["link"])) for x in r["ds"]] == [("Họp tuần", gio, True), ("Nghỉ lễ", "2026-12-31", False)]
    tam.goi("GET", "/api/cua-toi/lich-ngoai")
    (_, a), = da_goi
    assert a["timeMin"].startswith("2026-12-24T00:00") and a["calendarId"] == "primary" and a["singleEvents"] is True and "q" not in a
    tam.goi("PATCH", "/api/cua-toi/cai", lich_ngoai="")
    kho.ghi(nao, "DELETE FROM cong_cu WHERE ket_noi='lichgia'")
    kho.ghi(nao, "DELETE FROM ket_noi WHERE ma='lichgia'")


def test_dat_nhac_ma_may_chua_bao_duoc_thi_co_nut_bat_ngay_duoi_cau_tra_loi(p, tam):  # noqa: F811
    """Nhắc 6 giờ sáng mà chỉ báo trong trang thì người không mở trang lỡ việc: nói ra và đưa nút bật ngay đó. Mọi việc cũng phải thấy lời nhắc này."""
    ht = tam.goi("POST", "/api/hoi-thoai")["ma"]
    ma = tam.goi("POST", f"/api/hoi-thoai/{ht}/tin", chu='zero viec_cua_toi {"lam": "them", "loai": "viec", "ten": "Lấy hàng sớm", "luc": "2030-01-02T06:00"}', tep=[])["tin_zero"]["ma"]
    tam.nghe(ma)
    p.goto("/#/tro-chuyen/" + ht)
    expect(p.locator(".moi-bao")).to_contain_text("Tới giờ Zero")
    p.goto("/#/viec")
    expect(p.locator(".bv-cua-toi")).to_contain_text("tự làm")
