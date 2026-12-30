"""Nhiều bộ não: ai thấy cái nào, xoá rồi lấy lại, xuất rồi nhập vẫn đủ mà không kèm khoá, thư mục có sẵn, Chủ hỏi chéo được còn người khác thì không."""
import io
import json
import os
import threading
import time
import zipfile
from datetime import datetime, timedelta
from pathlib import Path

import pytest

from zero import kho, khoa, luot
from zero.mang import bo_nao, tri_nho

TOKEN = "1234567890:AAFabcdefghijklmnopqrstuvwxyz0123456"


@pytest.fixture
def ba(tam, vao):
    """Một người mới, bộ não riêng còn trống."""
    ten = f"Ba {kho.ma_moi()}"
    tam.goi("POST", "/api/nguoi", ten=ten, mat_khau="mat khau", ten_bo_nao="Nhà " + ten)
    k = vao(ten)
    toi = k.goi("GET", "/api/toi")
    k.ma, k.bo, k.ten, k.ten_bo = toi["nguoi"]["ma"], toi["bo_nao"][0]["ma"], ten, toi["bo_nao"][0]["ten"]
    return k


def moi(tam, ten: str = "", **them) -> str:
    return tam.goi("POST", "/api/bo-nao", ten=ten or f"Kho {kho.ma_moi()}", **them)["ma"]


def cua(k) -> list[str]:
    return [b["ma"] for b in k.goi("GET", "/api/toi")["bo_nao"]]


def o(k, bo: str):
    """Mở bộ não này: mọi lời gọi sau đó là của nó."""
    k.http.headers["X-Bo-Nao"] = bo
    return k


@pytest.fixture
def chu(vao):
    """Chủ, trên một kết nối riêng để đổi bộ não không ảnh hưởng bài khác."""
    return vao("Tâm")


def tai_ve(k, bo: str) -> bytes:
    r = k.http.get(f"/api/bo-nao/{bo}/xuat")
    assert r.status_code == 200 and "attachment" in r.headers["content-disposition"]
    return r.content


def nhap(k, goi: bytes, ma: int = 200) -> dict:
    r = k.http.post("/api/bo-nao/nhap", files={"tep": ("bo-nao.zip", io.BytesIO(goi))})
    assert r.status_code == ma, r.text
    return r.json()


def test_tao_xep_thu_tu_dung_dau_la_mac_dinh(chu):
    a, b = moi(chu), moi(chu)
    assert cua(chu)[-2:] == [a, b]
    dau = [b, *(m for m in cua(chu) if m != b)]
    chu.goi("POST", "/api/bo-nao/thu-tu", ds=dau)
    assert cua(chu) == dau
    chu.goi("PATCH", f"/api/bo-nao/{b}", ten="Xưởng may")
    assert chu.goi("GET", "/api/toi")["bo_nao"][0] == {"ma": b, "ten": "Xưởng may", "rieng": True, "moi": False, "tai_lieu_cua": "", "quan_ly": True, "co_khach": False}
    ht = chu.goi("POST", "/api/hoi-thoai")["ma"]  # không nói bộ não nào thì vào cái mặc định
    assert kho.mot(b, "SELECT 1 FROM hoi_thoai WHERE ma=?", ht)
    chu.goi("POST", "/api/bo-nao/thu-tu", ds=[*dau[1:], b])


def test_nguoi_khac_khong_thay_khong_dung_toi_bo_nao_cua_chu(chu, ba):
    a = moi(chu)
    ds = ba.goi("GET", "/api/bo-nao")
    assert [b["ma"] for b in ds["ds"]] == [ba.bo] and ds["rac"] == [] and ds["nguoi"] == []
    for cach, duong, than in (("GET", "/co", {}), ("GET", "/xuat", {}), ("PATCH", "", {"ten": "x"}), ("DELETE", "", {}), ("POST", "/nguoi", {"nguoi": ba.ma, "vao": True}), ("POST", "/lay-lai", {})):
        ba.goi(cach, f"/api/bo-nao/{a}{duong}", ma=403, **than)
    ba.goi("POST", "/api/bo-nao", ma=403, ten="Lén")
    ba.goi("GET", "/api/thu-muc", ma=403)
    o(ba, a).goi("GET", "/api/hoi-thoai", ma=403)


def test_cho_nguoi_vao_roi_rut_ra_thi_het_duong_vao(chu, ba):
    a = moi(chu)
    chu.goi("POST", f"/api/bo-nao/{a}/nguoi", nguoi=ba.ma, vao=True)
    assert cua(ba) == [ba.bo, a]
    v = o(ba, a).goi("POST", "/api/viec", ten="Mỗi sáng", loi_giao="noi chào", kieu="lam", lich={"kieu": "ngay", "gio": "07:00"})
    kho.them(a, "tg_nguoi", ma="99", nguoi=ba.ma, ten="Ba", ten_dung="", luc=kho.bay_gio())
    dang = ba.gui("cham 5")[1]
    ba.goi("PATCH", f"/api/bo-nao/{a}", ma=403, ten="Đổi tên")  # được vào không phải là được quản
    chu.goi("POST", f"/api/bo-nao/{a}/nguoi", nguoi=ba.ma, vao=False)
    ba.goi("GET", "/api/hoi-thoai", ma=403)
    assert dang not in luot.dang_chay
    assert kho.mot(a, "SELECT bat FROM viec WHERE ma=?", v["ma"])["bat"] == 0 and not kho.doc(a, "SELECT 1 FROM tg_nguoi")
    assert "chỉ có bộ não này" in chu.goi("POST", f"/api/bo-nao/{ba.bo}/nguoi", ma=409, nguoi=ba.ma, vao=False)["loi"]


def test_xoa_vao_thung_rac_viec_ngung_chay_lay_lai_du(chu, ba):
    a = moi(chu, "Sổ tạm")
    o(chu, a).goi("POST", "/api/tri-nho", loai="kinh_doanh", chu="Kho ở Gò Vấp")
    chu.goi("DELETE", f"/api/bo-nao/{a}")
    assert a not in cua(chu) and a not in kho.moi_bo_nao()  # đồng hồ và Telegram chỉ đi qua danh sách này
    chu.goi("GET", "/api/tri-nho", ma=403)
    rac = next(b for b in chu.goi("GET", "/api/bo-nao")["rac"] if b["ma"] == a)
    assert rac["ten"] == "Sổ tạm" and rac["bo_han"][:10] == (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d")
    chu.goi("POST", f"/api/bo-nao/{a}/lay-lai")
    assert [d["chu"] for d in chu.goi("GET", "/api/tri-nho")["dieu"]] == ["Kho ở Gò Vấp"]
    assert "chỉ có bộ não này" in o(ba, ba.bo).goi("DELETE", f"/api/bo-nao/{ba.bo}", ma=409)["loi"]


def test_qua_30_ngay_thi_bo_han_thu_muc_co_san_van_con(chu, tmp_path):
    ngoai = tmp_path / "Tài liệu"
    ngoai.mkdir()
    (ngoai / "giá.txt").write_text("áo 120", "utf-8")
    a, giu = moi(chu, thu_muc=str(ngoai)), moi(chu)
    for m, ngay in ((a, 31), (giu, 29)):
        chu.goi("DELETE", f"/api/bo-nao/{m}")
        kho.sua("", "bo_nao", m, xoa_luc=(datetime.now().astimezone() - timedelta(days=ngay)).isoformat(timespec="seconds"))
    bo_nao.bo_han()
    assert not (kho.goc / "bo_nao" / a).exists() and (ngoai / "giá.txt").exists()
    assert [b["ma"] for b in chu.goi("GET", "/api/bo-nao")["rac"] if b["ma"] in (a, giu)] == [giu]


def test_bo_han_xong_du_noi_khac_con_cam_danh_sach_cu(chu):
    """Đồng hồ hay Telegram lấy danh sách bộ não từ trước rồi mới ngó tới bộ não này: không giữ được thư mục đang dọn, cũng không đẻ lại nó."""
    a, thoi = moi(chu), threading.Event()
    kho.sua("", "bo_nao", a, xoa_luc="2026-01-01")

    def ngo():
        while not thoi.is_set():
            try:
                kho.mot(a, "SELECT 1")
            except Exception:
                pass
    luong = threading.Thread(target=ngo)
    luong.start()
    try:
        bo_nao.bo_han()
        time.sleep(0.1)  # còn ngó thêm một lúc sau khi đã dọn
    finally:
        thoi.set()
        luong.join()
    assert not (kho.goc / "bo_nao" / a).exists() and a not in kho.moi_bo_nao()


def test_lam_viec_thang_tren_thu_muc_co_san(chu, tmp_path):
    ngoai = tmp_path / "Cửa hàng"
    (ngoai / "con").mkdir(parents=True)
    (ngoai / "con" / "ghi.md").write_text("Nhập 40 áo", "utf-8")
    xem = chu.goi("GET", f"/api/thu-muc?duong={ngoai}")
    assert xem["con"] == [{"ten": "con", "duong": str(ngoai / "con")}] and xem["cha"] == str(tmp_path)
    a = moi(chu, "", thu_muc=str(ngoai))
    assert next(b for b in chu.goi("GET", "/api/bo-nao")["ds"] if b["ma"] == a)["ten"]
    assert o(chu, a).http.get("/api/tep?duong_dan=con/ghi.md").text == "Nhập 40 áo"
    assert chu.goi("GET", f"/api/bo-nao/{a}/co")["so_tep"] == 1
    for sai in (str(ngoai / "con"), str(tmp_path), "C:\\", str(kho.goc), "cho-nao"):  # lồng nhau, cả ổ, chỗ của Zero, không có
        chu.goi("POST", "/api/bo-nao", ma=409 if sai in (str(ngoai / "con"), str(tmp_path)) else 400, ten="x", thu_muc=sai)
    ngoai.rename(tmp_path / "Đã dời")
    assert "Không thấy thư mục" in chu.goi("POST", f"/api/hoi-thoai/{chu.goi('POST', '/api/hoi-thoai')['ma']}/tin", ma=409, chu="chào")["loi"]
    assert not ngoai.exists()  # không tự tạo thư mục trống rồi làm như không có gì
    chu.goi("DELETE", f"/api/bo-nao/{a}")


def test_thu_muc_co_san_o_dia_khac_van_luu_xoa_lay_lai_duoc(chu, tmp_path, monkeypatch):
    """Windows không đổi tên được từ ổ này sang ổ kia. Bản cất và thùng rác nằm ở ổ của Zero."""
    ngoai, that = tmp_path / "Ổ khác", os.replace
    (ngoai / "Hoá đơn").mkdir(parents=True)
    (ngoai / "Hoá đơn" / "a.txt").write_text("100", "utf-8")

    def khac_o(tu, den):
        if Path(tu).is_relative_to(ngoai) != Path(den).is_relative_to(ngoai):
            raise OSError(18, "The system cannot move the file to a different disk drive", str(tu), 17)
        that(tu, den)
    monkeypatch.setattr(os, "replace", khac_o)
    a = moi(chu, "", thu_muc=str(ngoai))
    goi = lambda cach, viec, **than: o(chu, a).http.request(cach, "/api/tep/" + viec, json=than).json()  # noqa: E731
    moc = goi("PUT", "chu", duong="ghi.md", chu="một")["moc"]
    moc = goi("PUT", "chu", duong="ghi.md", chu="hai", moc=moc)["moc"]
    assert "moc" in goi("PUT", "chu", duong="ghi.md", chu="ba", moc=moc)  # mốc trả về là mốc trên đĩa, lưu tiếp không bị báo lệch
    assert chu.http.put("/api/tep/len?duong=b.txt", content=b"len").json() == {"duong": "b.txt"}
    rac = goi("POST", "xoa", duong=["Hoá đơn", "ghi.md"])["ma"]
    assert sorted(p.name for p in ngoai.iterdir()) == ["b.txt"]
    goi("POST", "lay-lai", ma=rac)
    assert (ngoai / "Hoá đơn" / "a.txt").read_text("utf-8") == "100" and (ngoai / "ghi.md").read_text("utf-8") == "ba"
    assert {p.name for p in ngoai.iterdir()} == {"Hoá đơn", "b.txt", "ghi.md"}  # không để lại tệp tạm
    chu.goi("DELETE", f"/api/bo-nao/{a}")


def test_xuat_roi_nhap_lai_giu_du_va_khong_kem_khoa(chu, ba):
    a = moi(chu, "Kho gốc")
    o(chu, a).goi("POST", "/api/tri-nho", loai="kinh_doanh", chu="Xưởng Minh Phát giao thứ Ba")
    chu.goi("POST", f"/api/bo-nao/{a}/nguoi", nguoi=ba.ma, vao=True)
    ht, tin = chu.gui("noi Chào shop")
    chu.nghe(tin)
    chu.nghe(chu.gui(f"noi token của bot là {TOKEN} nhé", ht)[1])
    o(ba, a).hoi("noi của Ba")
    chu.goi("POST", "/api/viec", ten="Báo sáng", loi_giao="noi x", kieu="lam", lich={"kieu": "ngay", "gio": "07:00"})
    bi_mat = khoa.ma_hoa({"token": TOKEN})
    kho.them(a, "tg_bot", ma="1", ten="b", ten_dung="b", bi_mat=bi_mat, luc=kho.bay_gio(), trang_thai="loi")
    kho.them(a, "ket_noi", ma="k", ten="pos", kieu="http", dia_chi="https://x", dong_lenh="", bi_mat=bi_mat, dang_nhap=bi_mat, luc=kho.bay_gio())
    goc = kho.thu_muc_tep(a)
    (goc / "Ghi chú").mkdir()
    (goc / "Ghi chú" / "nhập hàng.md").write_text("Nhập 40 áo", "utf-8")
    (goc / "Ghi chú" / "bot.md").write_text(f"dán {TOKEN} vào", "utf-8")
    (goc / ".env").write_text("X=1")

    goi = tai_ve(chu, a)
    z = zipfile.ZipFile(io.BytesIO(goi))
    assert sorted(z.namelist()) == ["so.db", "tep/Ghi chú/nhập hàng.md", "zero.json"]
    assert TOKEN.encode() not in b"".join(z.read(t) for t in z.namelist()) and bi_mat not in z.read("so.db")
    assert kho.mot(a, "SELECT bi_mat FROM ket_noi")["bi_mat"] == bi_mat  # bản đang dùng còn nguyên khoá

    r = nhap(chu, goi)
    assert r["ten"] == "Kho gốc 2" and sorted(r["khong_kem"]) == [".env", "Ghi chú/bot.md"]
    o(chu, r["ma"])
    assert [d["chu"] for d in chu.goi("GET", "/api/tri-nho")["dieu"]] == ["Xưởng Minh Phát giao thứ Ba"]
    chu_tin = [t["chu"] for t in chu.goi("GET", f"/api/hoi-thoai/{ht}")["tin"]]
    assert chu_tin[1] == "Chào shop" and "token của bot là •••" in chu_tin[3]
    assert chu.http.get("/api/tep?duong_dan=Ghi chú/nhập hàng.md").text == "Nhập 40 áo"
    assert [(v["ten"], v["bat"]) for v in chu.goi("GET", "/api/viec")] == [("Báo sáng", False)]  # một việc không chạy ở hai nơi
    assert [k["bat"] for k in chu.goi("GET", "/api/ket-noi")] == [False] and chu.goi("GET", "/api/telegram")["bot"] is None
    assert len(o(ba, r["ma"]).goi("GET", "/api/hoi-thoai")) == 1  # phần của Ba vẫn của Ba, Chủ không thấy lẫn vào
    assert chu.hoi("noi vẫn trả lời được", ht)["trang_thai"] == "xong"


def test_tep_nhap_hong_thi_noi_ro_va_khong_de_lai_gi(chu):
    dem = io.BytesIO()
    with zipfile.ZipFile(dem, "w") as z:
        z.writestr("ảnh.txt", "x")
    nguyen = tai_ve(chu, moi(chu))
    truoc = set((kho.goc / "bo_nao").iterdir())
    for goi in (b"khong phai zip", dem.getvalue(), nguyen[: len(nguyen) // 2]):
        assert "không phải bộ não" in nhap(chu, goi, 400)["loi"]
    moi_hon = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(nguyen)) as cu, zipfile.ZipFile(moi_hon, "w") as z:
        so = cu.read("so.db")
        z.writestr("so.db", so[:60] + (999).to_bytes(4, "big") + so[64:])  # chỗ SQLite ghi số bản của sổ
        z.writestr("zero.json", cu.read("zero.json"))
        z.writestr("tep/../../../thoat.txt", "x")
    assert "mới hơn" in nhap(chu, moi_hon.getvalue(), 409)["loi"]
    assert set((kho.goc / "bo_nao").iterdir()) == truoc and not list(kho.goc.rglob("thoat.txt"))


def test_chu_hoi_cheo_thay_du_bon_cho_va_noi_ro_tu_dau(chu, ba):
    tri_nho.them(ba.bo, ba.ma, "kinh_doanh", "Xưởng Đại Cát giao vải thứ Năm")
    ba.hoi("noi Đại Cát vừa báo tăng giá vải")
    (kho.thu_muc_tep(ba.bo) / "đối tác.md").write_text("Đại Cát: vải thun, trả sau 15 ngày", "utf-8")
    a = o(chu, moi(chu))
    assert ba.ten_bo in a.hoi("loi dan")["chu"]
    tra = a.hoi(f'zero hoi_bo_nao_khac {json.dumps({"bo_nao": ba.ten_bo, "tu_khoa": "đại cát"}, ensure_ascii=False)}')["chu"]
    for can in (f'Từ bộ não "{ba.ten_bo}"', f"Trí nhớ của {ba.ten}", "giao vải thứ Năm", "tăng giá vải", "Tệp đối tác.md", "trả sau 15 ngày"):
        assert can in tra
    du = a.hoi(f'zero hoi_bo_nao_khac {json.dumps({"bo_nao": ba.ten_bo, "mo": "đối tác.md"}, ensure_ascii=False)}')["chu"]
    assert "vải thun" in du
    ngoai = a.hoi(f'zero hoi_bo_nao_khac {json.dumps({"bo_nao": ba.ten_bo, "mo": "../so.db"}, ensure_ascii=False)}')["chu"]
    assert "nằm ngoài" in ngoai


def test_nguoi_khac_khong_co_cong_cu_hoi_cheo(chu, ba):
    ten = f"Két {kho.ma_moi()}"
    tri_nho.them(moi(chu, ten), "x", "kinh_doanh", "Lãi quý ba 90 triệu")
    assert ten not in ba.hoi("loi dan")["chu"]
    tra = ba.hoi(f'zero hoi_bo_nao_khac {json.dumps({"bo_nao": ten, "tu_khoa": "lãi quý"}, ensure_ascii=False)}')["chu"]
    assert "Không có công cụ" in tra and "90 triệu" not in tra
    from zero import mang
    assert "hoi_bo_nao_khac" not in {c.name for c in mang.cong_cu_cho(False)} and "hoi_bo_nao_khac" in {c.name for c in mang.cong_cu_cho(True)}


def test_nhan_ra_khoa_mat_khau_va_khong_cham_voi_tep_lon():
    co = ("1234567890:AAF" + "a1" * 17, "MẬT KHẨU wifi:\n abc12345", "mk: abcd1234", "Password=hunter22", "sk-" + "a1" * 15, 'API_KEY = "abcd1234efgh5678"', "client_secret: abcd1234efgh5678x",
          "eyJ" + "a" * 30 + ".eyJ" + "b" * 900 + "." + "c" * 40, "-----BEGIN RSA PRIVATE KEY-----\nabc\n-----END RSA PRIVATE KEY-----")
    for m in co:
        chu = f"Giá áo 120000 đồng.\n{m}\nhết"
        assert bo_nao.chu_kin(chu) and m not in bo_nao.che_kin(chu), m
    for m in ("Đổi mật khẩu ở trang Cài đặt", "token là gì", "Giá 1200000: hai áo", "task-" + "a1" * 20):
        assert not bo_nao.chu_kin(m) and bo_nao.che_kin(m) == m, m
    dau = time.perf_counter()
    assert not bo_nao.chu_kin("Khách mua áo task-01, giá 120000 đồng.\n" * 25_000)
    assert time.perf_counter() - dau < 3  # từng mất hơn một phút
