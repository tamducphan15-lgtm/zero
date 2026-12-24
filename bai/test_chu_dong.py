"""Zero chủ động: mục tiêu theo dõi, gợi ý từ việc lặp, quy trình tự đề xuất, rà 90 ngày, model nhẹ cho việc nền, dòng trạng thái."""
import asyncio
import json
from datetime import datetime

import pytest

from test_bang_viec import bang, can, don, tra_loi  # noqa: F401
from test_quy_trinh import gio  # noqa: F401
from test_theo_lich import SANG
from zero import hoc, kho, luot
from zero.mang import chu_dong, cong_su, model, quy_trinh


def toi(k) -> dict:
    return k.goi("GET", "/api/toi")["nguoi"]


# ---------- mục tiêu theo dõi ----------
def dat_muc_tieu(k, loi: str, **them) -> str:
    """Đặt bằng lời, rồi cho lần xem kế làm đúng `loi` (Claude giả làm theo lời giao)."""
    a = {"ten": "Đơn trễ", "nguon": "tệp don.csv", "dang_noi": "đơn quá hẹn", "lich": SANG, **them}
    assert "Đã đặt mục tiêu" in k.hoi("zero dat_muc_tieu " + json.dumps(a, ensure_ascii=False))["chu"]
    v = next(v for v in k.goi("GET", "/api/viec") if v["ten"] == a["ten"])
    assert v["theo_doi"] and v["quyen"] == "doc"
    return v["ma"]


def xem(gio, ma: str, loi: str, lan: int) -> None:  # noqa: F811
    kho.sua(gio.bo_nao(), "viec", ma, loi_giao=loi)
    gio.tam.goi("POST", f"/api/viec/{ma}/chay")
    gio.cho(ma, lan, "xong")


GOI = "zero neu_goi_y " + json.dumps({"ten": "Nhắn chị Lan", "loi_giao": "noi đã soạn tin", "vi_sao": "Đơn 1042 hẹn hôm qua", "nguon": "don.csv", "khoa": "don 1042 tre"}, ensure_ascii=False)


def test_theo_doi_co_gi_moi_thi_goi_y_mot_lan_khong_co_thi_im(tam, gio):  # noqa: F811
    kho.ghi(gio.bo_nao(), "DELETE FROM chuyen_gia")
    c = cong_su.them(gio.bo_nao(), "Kho hàng", "", "Vai")
    ma = dat_muc_tieu(tam, "", chuyen_gia="Kho hàng")
    truoc = tam.goi("GET", "/api/bao")["ds"]
    xem(gio, ma, "noi Không có gì mới", 1)
    assert not bang(tam)["goi_y"] and tam.goi("GET", "/api/bao")["ds"] == truoc
    xem(gio, ma, GOI, 2)
    assert "Đã đưa" in tra_loi(gio, ma)
    g, = bang(tam)["goi_y"]
    assert g["ten"] == "Nhắn chị Lan" and g["vi_sao"] == "Đơn 1042 hẹn hôm qua" and g["nguoi_lam"] == "Kho hàng"
    moi = [b["tieu_de"] for b in tam.goi("GET", "/api/bao")["ds"] if b not in truoc]
    assert moi == ["Gợi ý: Nhắn chị Lan"]  # một chuyện báo một lần, không thêm tin "việc đã xong"
    tam.goi("POST", f"/api/goi-y/{g['ma']}", nhan=False)
    xem(gio, ma, GOI, 3)
    assert not bang(tam)["goi_y"] and "đã nêu trước đây" in tra_loi(gio, ma)
    vao = (kho.goc / "phien-gia" / kho.mot(gio.bo_nao(), "SELECT phien FROM hoi_thoai WHERE ma=(SELECT hoi_thoai FROM viec WHERE ma=?)", ma)["phien"]).read_text("utf-8")
    assert "- Nhắn chị Lan [don 1042 tre]" in vao  # lần sau biết đã nêu gì
    assert c


# ---------- việc lặp trong chat ----------
def ngay(*cac: str) -> list[datetime]:
    return [datetime.fromisoformat(c) for c in cac]


def test_nhip_lap():
    assert chu_dong.nhip(ngay("2026-12-21T07:20", "2026-12-22T07:05", "2026-12-23T08:00", "2026-12-24T07:40")) == {"kieu": "ngay", "gio": "07:00"}
    assert chu_dong.nhip(ngay("2026-12-17T07:20", "2026-12-18T07:20", "2026-12-21T07:20", "2026-12-22T07:20")) == {"kieu": "tuan", "thu": [0, 1, 2, 3, 4], "gio": "07:15"}
    assert chu_dong.nhip(ngay("2026-12-10T09:31", "2026-12-17T10:00", "2026-12-24T09:40")) == {"kieu": "tuan", "thu": [3], "gio": "09:30"}
    assert chu_dong.nhip(ngay("2026-10-05T09:00", "2026-11-05T09:00", "2026-12-05T09:00")) == {"kieu": "thang", "ngay": 5, "gio": "09:00"}
    assert chu_dong.nhip(ngay("2026-12-01T09:00", "2026-12-04T09:00", "2026-12-24T09:40")) is None and chu_dong.nhip([]) is None


def lap(k, gio, ngay_: list[str], cac_buoc: str = "làm") -> str:  # noqa: F811
    """Một cách làm đã mở trong chat vào các ngày này."""
    ma = kho.ma_moi()
    kho.them(gio.bo_nao(), "cach_lam", ma=ma, nguoi=toi(k)["ma"], hoi_thoai="", tin="", trang_thai="dung", ten="Báo doanh thu", khi_nao="x", cac_buoc=cac_buoc, cau="[]", luc=kho.bay_gio())
    for d in ngay_:
        t = k.hoi(f'zero mo_cach_lam {{"ma": "{ma}"}}')
        kho.sua(gio.bo_nao(), "tin", t["ma"], luc=d)
    return ma


def test_viec_nho_deu_trong_chat_thi_goi_y_dat_lich(tam, gio):  # noqa: F811
    ma = lap(tam, gio, ["2026-12-10T09:31:00", "2026-12-17T10:00:00", "2026-12-24T09:40:00"])
    n, c = {**toi(tam)}, kho.mot(gio.bo_nao(), "SELECT * FROM cach_lam WHERE ma=?", ma)
    for _ in range(2):
        asyncio.run(chu_dong.xem_cach_lam(gio.bo_nao(), n, c))
    g, = bang(tam)["goi_y"]
    assert g["lich_chu"] == "09:30 thứ Năm hằng tuần" or "thứ Năm" in g["lich_chu"]
    v = gio.viec(tam.goi("POST", f"/api/goi-y/{g['ma']}", nhan=True)["viec"])
    assert v["lich"] == {"kieu": "tuan", "thu": [3], "gio": "09:30"} and v["bat"] and v["gan_nhat"] is None


@pytest.mark.parametrize("dat", [True, False])
def test_quy_trinh_zero_de_xuat_phai_qua_bai_thu_moi_tu_bat(tam, gio, monkeypatch, dat):  # noqa: F811
    thu = []

    async def hoi_json(*a, **k):
        return {"dang": True, "ten": f"Báo cáo {dat}", "mo_ta": "", "buoc": [{"ten": "Gom", "loai": "lam", "giao": "Gom số", "can_co": []}, {"ten": "Soát", "loai": "kiem", "giao": "", "can_co": ["đủ số"]}],
                "ca": [{"vao": f"ca {i}", "dung": "có số"} for i in range(3)]}

    async def chay_thu(bo, n, cau):
        thu.append(cau)
        return "ra", [], {}

    async def cham(dung, vao, *a, **k):
        return {"dat": dat or len(thu) != 5, "vi_sao": "thiếu số"}  # bản trượt: ca hai, lần hai
    monkeypatch.setattr(chu_dong.dong_co, "hoi_json", hoi_json)
    monkeypatch.setattr(luot, "chay_thu", chay_thu)
    monkeypatch.setattr(hoc, "cham_diem", cham)
    ma = lap(tam, gio, ["2026-12-01T09:00:00"] * 5, "1. Gom\n2. Soát\n3. Báo")
    asyncio.run(chu_dong.xem_cach_lam(gio.bo_nao(), toi(tam), kho.mot(gio.bo_nao(), "SELECT * FROM cach_lam WHERE ma=?", ma)))
    q = quy_trinh.tim(gio.bo_nao(), f"Báo cáo {dat}")
    assert (len(thu), q["trang_thai"]) == ((9, "dung") if dat else (5, "nhap"))
    assert ("đã bật" if dat else "chưa bật") in tam.goi("GET", "/api/bao")["ds"][0]["chu"]
    asyncio.run(chu_dong.xem_cach_lam(gio.bo_nao(), toi(tam), kho.mot(gio.bo_nao(), "SELECT * FROM cach_lam WHERE ma=?", ma)))
    assert len(thu) == (9 if dat else 5)  # một cách làm chỉ đề xuất một lần
    if not dat:  # người xem rồi tự bật
        assert tam.goi("POST", f"/api/quy-trinh/{q['ma']}/bat")["trang_thai"] == "dung"


# ---------- rà 90 ngày ----------
def test_viec_lap_qua_90_ngay_thi_hoi_con_can_khong(tam, nhi, gio):  # noqa: F811
    v, mot = gio.dat("noi có 2 đơn", SANG), gio.dat("noi x", {"kieu": "mot_lan", "luc": "2031-12-30T09:00:00"})
    kho.sua(gio.bo_nao(), "viec", v["ma"], luc="2030-11-01T00:00:00+07:00")
    kho.sua(gio.bo_nao(), "viec", mot["ma"], luc="2030-11-01T00:00:00+07:00")
    tam.goi("POST", f"/api/viec/{v['ma']}/chay")
    gio.cho(v["ma"], 1, "xong")
    kho.ghi(gio.bo_nao(), "UPDATE lan_chay SET luc='2031-01-01T07:00:00' WHERE viec=?", v["ma"])
    chu_dong.ra_viec(gio.bo_nao())
    chu_dong.ra_viec(gio.bo_nao())
    assert len([b for b in tam.goi("GET", "/api/bao")["ds"] if "Còn cần việc" in b["tieu_de"] and b["viec"] == v["ma"]]) == 1
    c, = can(tam, "ra")
    assert (c["viec"], c["chay"], c["co_ich"]) == (v["ma"], 1, 1) and gio.viec(v["ma"])["bat"]  # chưa trả lời thì việc vẫn bật
    nhi.goi("POST", f"/api/bang-viec/viec/{v['ma']}/ra", ma=404, con_can=False)
    tam.goi("POST", f"/api/bang-viec/viec/{v['ma']}/ra", con_can=True)
    chu_dong.ra_viec(gio.bo_nao())
    assert not can(tam, "ra")
    chu_dong._dat(gio.bo_nao(), v["ma"], ra_hoi="2031-03-03T06:00:00")
    tam.goi("POST", f"/api/bang-viec/viec/{v['ma']}/ra", con_can=False)
    assert not gio.viec(v["ma"])["bat"]


# ---------- model nhẹ ----------
def test_chay_tot_muoi_lan_lien_thi_xuong_model_nhe_hong_thi_ve_lai(tam, gio, monkeypatch):  # noqa: F811
    async def du_suc(*a):
        return True
    monkeypatch.setattr(model, "_du_suc", du_suc)
    monkeypatch.setattr(chu_dong, "TOT_LIEN", 2)
    v = gio.dat("model nao", SANG)

    def chay(lan):
        tam.goi("POST", f"/api/viec/{v['ma']}/chay")
        gio.cho(v["ma"], lan, "xong")
        return tra_loi(gio, v["ma"])
    chinh = chay(1)
    assert "sonnet" not in chinh and chay(2) == chinh
    assert gio.viec(v["ma"])["model_nhe"] == "Sonnet 5.6" and "claude-sonnet-5-6" in chay(3)
    assert "sonnet" not in tam.hoi("model nao")["chu"]  # trò chuyện vẫn model chính
    kho.ghi(gio.bo_nao(), "UPDATE tin SET bi_sua=1 WHERE ma=(SELECT tin FROM lan_chay WHERE viec=? ORDER BY rowid DESC LIMIT 1)", v["ma"])
    assert gio.viec(v["ma"])["model_nhe"] == "" and chay(4) == chinh  # bị sửa một lần là về lại
    chay(5)
    assert "sonnet" in chay(6)
    kho.ghi(gio.bo_nao(), "UPDATE lan_chay SET luc='2020-01-01T00:00:00' WHERE viec=?", v["ma"])
    tam.goi("PATCH", f"/api/viec/{v['ma']}", ten="Tên mới")
    assert gio.viec(v["ma"])["model_nhe"]
    tam.goi("PATCH", f"/api/viec/{v['ma']}", loi_giao="noi việc khác")
    assert gio.viec(v["ma"])["model_nhe"] == ""  # đổi lời giao là đếm lại


# ---------- dòng trạng thái ----------
def test_dong_trang_thai(tam, nhi, gio):  # noqa: F811
    d = tam.goi("GET", "/api/bang-viec/dem")
    assert d["chay"] == 0 and d["can"] == 0
    gio.dat("Uống nước", {"kieu": "mot_lan", "sau_phut": 12}, kieu="nhac")
    v = gio.dat("ngu", {"kieu": "lam_ngay"})
    gio.cho(v["ma"], 1, "dang")
    d = tam.goi("GET", "/api/bang-viec/dem")
    assert d["chay"] == 1 and d["toi"] == {"ten": "Việc thử", "con": 720}
    assert nhi.goi("GET", "/api/bang-viec/dem") == {"chay": 0, "can": 0, "toi": None}
    tam.goi("POST", f"/api/tin/{next(l.ma for l in luot.dang_chay.values() if l.lan)}/dung")
