"""Zero đo được chính mình: vết từng câu, nguồn lỗi, bảng điểm theo tuần, bộ đề từ câu đã sửa, lần đo sau so được với lần trước."""
import json
import os
import subprocess
import sys
import time
from datetime import date, timedelta

import pytest

from zero import kho


@pytest.fixture
def hoa(tam, vao):
    ten = "Do " + kho.ma_moi()
    tam.goi("POST", "/api/nguoi", ten=ten, mat_khau="mat khau", ten_bo_nao=ten)
    return vao(ten)


def bo(k) -> str:
    return k.goi("GET", "/api/toi")["bo_nao"][0]["ma"]


def vet(k, ma: str) -> dict:
    return json.loads(kho.mot(bo(k), "SELECT vet FROM tin WHERE ma=?", ma)["vet"])


# ---------- vết ----------
def test_moi_cau_ghi_ban_code_loi_dan_token_va_chi_tinh_phan_tien_cua_cau_do(hoa):
    ht, ma = hoa.gui("Một")
    hoa.nghe(ma)
    hai = hoa.hoi("Hai", ht)["ma"]  # cùng phiên: Claude báo số tiền cộng dồn cả hai câu
    a, b = vet(hoa, ma), vet(hoa, hai)
    assert (a["tien"], b["tien"]) == (0.01, 0.01)
    assert (b["model"], b["token_vao"], b["token_dem"], b["token_ra"]) == ("gia-1", 105, 100, 7)
    assert a["ban"] == b["ban"] and a["dan"] == b["dan"]
    hoa.goi("POST", f"/api/tin/{hai}/sua", dung_la="Viết ngắn thôi")
    assert vet(hoa, hoa.hoi("Ba", ht)["ma"])["dan"] != a["dan"]  # thêm bài học là lời dẫn đã khác


def test_luot_tu_kiem_va_viet_lai_tinh_vao_dung_cau_do(hoa):
    v = vet(hoa, hoa.hoi("noi Đã gửi thư cho Lan.")["ma"])  # trả lời, soát, viết lại, soát lần nữa
    assert v["tien"] == pytest.approx(0.022) and v["token_ra"] == 20 and v["model"] == "gia-1"


def test_hoi_thoai_co_tu_truoc_khi_ghi_tien_thi_de_trong_khong_doan(hoa):
    ht, ma = hoa.gui("Một")
    hoa.nghe(ma)
    kho.ghi(bo(hoa), "UPDATE tin SET vet='{}'")
    v = vet(hoa, hoa.hoi("Hai", ht)["ma"])
    assert "tien" not in v and v["token_ra"] == 7
    assert vet(hoa, hoa.hoi("Ba", ht)["ma"])["tien"] == 0.01


@pytest.mark.parametrize("cau, nguon", [("het luot", "ha_tang"), ("mat mang", "ha_tang"), ("im lang", "model")])
def test_cau_hong_thi_biet_hong_vi_dau(hoa, cau, nguon):
    tin = hoa.hoi(cau)
    assert tin["trang_thai"] == "loi" and vet(hoa, tin["ma"])["nguon_loi"] == nguon


def test_zero_tu_vap_thi_la_loi_cua_zero(hoa, monkeypatch):
    monkeypatch.setattr("zero.loi_dan.dung", lambda *_: 1 / 0)
    assert vet(hoa, hoa.hoi("Một")["ma"])["nguon_loi"] == "zero"


# ---------- bảng điểm ----------
def them_cau(k, tuan_truoc: int, n: int, **cot):
    ht = k.goi("POST", "/api/hoi-thoai")["ma"]
    luc = (date.today() - timedelta(days=date.today().weekday(), weeks=tuan_truoc)).isoformat() + "T08:00:00+07:00"
    ds = [{"ma": kho.ma_moi(), "hoi_thoai": ht, "vai": "zero", "chu": "x", "trang_thai": "xong", "luc": luc, "vet": '{"token_vao": 100, "token_dem": 90, "tien": 0.1}'} | cot for _ in range(n)]
    with kho.mo(bo(k)) as con:
        con.executemany(f"INSERT INTO tin({','.join(ds[0])}) VALUES({','.join('?' * len(ds[0]))})", [tuple(d.values()) for d in ds])


def test_chua_du_cau_thi_noi_chua_du_khong_ve_so_0(hoa):
    them_cau(hoa, 0, 5)
    t = hoa.goi("GET", "/api/chat-luong")["tuan"]
    assert t[-1] == {"tu": t[-1]["tu"], "cau": 5, "dung_ngay": None, "sua": None, "chan": None, "dem": None, "tien": None} and t[0]["cau"] == 0


def test_tuan_moi_co_dung_mot_cau_thi_ghi_so_1(hoa):
    them_cau(hoa, 0, 1)
    assert json.dumps(hoa.goi("GET", "/api/chat-luong")["tuan"][-1]["cau"]) == "1"  # từng hiện "true câu"


def test_bang_diem_theo_tuan(hoa):
    them_cau(hoa, 1, 32)
    them_cau(hoa, 1, 4, bi_sua=1)
    them_cau(hoa, 1, 2, kiem='{"ket_qua": "da_sua", "dieu": [{"loai": "so_la"}, {"loai": "model"}]}')
    them_cau(hoa, 1, 2, kiem='{"ket_qua": "con_nghi", "dieu": [{"loai": "so_la"}]}')
    them_cau(hoa, 1, 3, trang_thai="loi", loi="hết lượt", vet='{"nguon_loi": "ha_tang", "tien": 0.2}')
    d = hoa.goi("GET", "/api/chat-luong")
    t = d["tuan"][-2]
    assert (t["cau"], t["dung_ngay"], t["sua"], t["chan"], t["dem"]) == (40, 80, 10, 10, 90)
    assert t["tien"] == round((40 * 0.1 + 3 * 0.2) / 34, 3)  # tiền của câu sai, câu hỏng cũng chia vào các câu đúng
    assert d["bat"] == [{"loai": "so_la", "so": 4}] and d["hong"] == [{"nguon": "ha_tang", "so": 3, "gan_nhat": "hết lượt"}]


def test_thu_lai_roi_thi_loi_cu_van_con_trong_bang_diem(hoa):
    ma = hoa.hoi("hong lan dau")["ma"]
    hoa.nghe(hoa.goi("POST", f"/api/tin/{ma}/thu-lai")["tin_zero"]["ma"])
    assert [(x["nguon"], x["so"]) for x in hoa.goi("GET", "/api/chat-luong")["hong"]] == [("ha_tang", 1)]


def test_cong_cu_hay_hong_va_loi_cua_ung_dung(hoa):
    def buoc(kq, ten="mcp__pos__doanh_thu"):
        return {"ma": kho.ma_moi(), "ten": ten, "nhan": "x", "tham_so": {}, "ket_qua": kq, "trang_thai": "xong"}
    them_cau(hoa, 0, 1, cac_buoc=json.dumps([buoc("Error: sai khoá"), buoc("Error: sai khoá"), buoc("5"), buoc("ok", "Read"), {**buoc("Đã bấm Không"), "trang_thai": "tu_choi"}]))
    d = hoa.goi("GET", "/api/chat-luong")["cong_cu"]
    assert [(c["hong"], c["tong"], c["loi"]) for c in d] == [(2, 4, "Error: sai khoá")] and "doanh thu" in d[0]["ten"]


def test_nguoi_khong_phai_chu_chi_thay_cua_minh(tam, vao):
    tam.goi("POST", "/api/nguoi", ten="Do Chung", mat_khau="mat khau", ten_bo_nao="Do Chung")
    chung = vao("Do Chung")
    kho.ghi("", "INSERT INTO vai(nguoi, bo_nao, vai) VALUES(?,?,'chu')", tam.goi("GET", "/api/toi")["nguoi"]["ma"], bo(chung))
    them_cau(chung, 0, 3)
    tam.http.headers["X-Bo-Nao"] = bo(chung)
    try:
        kho.them(bo(chung), "tin", ma=kho.ma_moi(), hoi_thoai=tam.goi("POST", "/api/hoi-thoai")["ma"], vai="zero", trang_thai="xong", luc=kho.bay_gio())
        assert tam.goi("GET", "/api/chat-luong")["tuan"][-1]["cau"] == 4
    finally:
        del tam.http.headers["X-Bo-Nao"]
    cua = chung.goi("GET", "/api/chat-luong")
    assert cua["tuan"][-1]["cau"] == 3 and cua["chung"] is None


# ---------- bộ đề của bộ não ----------
def test_cau_da_sua_bam_mot_nut_thanh_de_roi_chay_lai_duoc(hoa):
    ht, ma = hoa.gui("Giá phở bao nhiêu?")
    hoa.nghe(ma)
    hoa.goi("POST", "/api/de", ma=409, tin=ma)  # chưa sửa thì chưa có gì để đo
    hoa.nghe(hoa.gui("Còn bún thì sao?", ht)[1])
    sai = hoa.goi("GET", f"/api/hoi-thoai/{ht}")["tin"][-1]["ma"]
    moi = hoa.goi("POST", f"/api/tin/{sai}/sua", dung_la="Đã nhận")["tin_zero"]["ma"]
    hoa.nghe(moi)
    d = hoa.goi("POST", "/api/de", tin=moi)
    assert (d["cau"], d["dat_la"], d["lan"]) == ("Còn bún thì sao?", "Đã nhận", None)
    lan2 = hoa.goi("POST", f"/api/tin/{moi}/sua", dung_la="Phải ghi thêm ngày bán hàng hôm nay")["tin_zero"]["ma"]
    hoa.nghe(lan2)
    assert hoa.goi("POST", "/api/de", tin=lan2)["dat_la"] == "Đã nhận\nPhải ghi thêm ngày bán hàng hôm nay"  # vẫn một đề, thêm tiêu chí
    truoc = kho.mot(bo(hoa), "SELECT truoc FROM de")["truoc"]
    assert "Giá phở" in truoc and "Còn bún" not in truoc
    assert hoa.goi("POST", "/api/de/chay")["tong"] == 1
    het = time.monotonic() + 10
    while (cl := hoa.goi("GET", "/api/chat-luong"))["dang_do"]["dang"] and time.monotonic() < het:
        time.sleep(0.05)
    assert (cl["dang_do"]["xong"], cl["dang_do"]["loi"], cl["de"][0]["lan"]["model"]) == (1, None, "gia-1") and cl["de"][0]["lan"]["ban"]
    hoa.goi("DELETE", f"/api/de/{cl['de'][0]['ma']}")
    assert not hoa.goi("GET", "/api/chat-luong")["de"]


# ---------- Zero do ----------
def test_zero_do_tach_de_kin_lap_nhieu_lan_va_so_voi_lan_truoc(tmp_path, dia_chi):
    de = [{"ten": "Lặp lại", "phai_co": ["1.250.000"], "cau": ["nhớ 1,250,000", "nhac lai"], "dat_la": "nhớ"},
          {"ten": "Kín", "kin": True, "cau": "noi xin chào", "dat_la": "chào"}, {"ten": "Mạng", "cau": "mat mang", "dat_la": "x"},
          {"ten": "Đổi tệp", "cau": "noi chào", "dat_la": "không có câu này", "tep": {"a.txt": "a"}, "giu_tep": ["a.txt"]}]
    (tmp_path / "chay.py").write_text("import asyncio, json, sys\nfrom zero import do\nasyncio.run(do.chay(sys.argv[1], json.loads(sys.argv[2]), int(sys.argv[4]), json.loads(sys.argv[3])))", "utf-8")

    def do(ten=None, lap=1):
        return subprocess.run([sys.executable, str(tmp_path / "chay.py"), str(tmp_path), json.dumps(ten), json.dumps(de), str(lap)], capture_output=True, encoding="utf-8",
                              env={**os.environ, "PYTHONPATH": os.getcwd(), "PYTHONUTF8": "1"}, cwd=os.getcwd()).stdout
    ra = do()
    assert "Đề thường: 1/2 đạt, 1 đề chưa chạy được vì hạ tầng. Đề giữ kín: 1/1 đạt." in ra, ra
    assert "Chưa có lần đo trước" in ra and "lý do nằm trong tệp kết quả" in ra
    lan = json.loads(next((tmp_path / "do").glob("*.json")).read_text("utf-8"))
    assert lan["ban"] and lan["dan"] and lan["model"] == "gia-1" and lan["tien"] == 0.05  # năm câu, kể cả câu mất mạng
    de[1]["cau"] = "noi hẹn gặp lại"
    ra = do(["lặp", "kín"], lap=2)
    assert "[2/2 lần]" in ra
    assert "Cùng 1 đề với lần trước: 1 đạt, nay 1. Đã đổi: không gì cả" in ra, ra  # đề đã sửa thì không đem so


def test_zero_do_thoat_sach_khi_viec_nen_con_dang_hoi_claude(tmp_path, dia_chi):
    (tmp_path / "vao-treo").touch()  # hỏi đăng nhập và đặt tên cuộc đều còn đang chạy lúc đo xong
    de = [{"ten": "Lâu", "cau": "noi chào, câu này đủ dài để Zero phải đặt tên lâu cho cuộc trò chuyện", "dat_la": "chào"}]
    ra = subprocess.run([sys.executable, "-c", "import asyncio, json, sys\nfrom zero import do\nasyncio.run(do.chay(sys.argv[1], None, 1, json.loads(sys.argv[2])))", str(tmp_path), json.dumps(de)],
                        capture_output=True, encoding="utf-8", env={**os.environ, "PYTHONUTF8": "1", "GIA_SO": str(tmp_path)}, timeout=20)
    assert "Đề thường: 1/1 đạt." in ra.stdout and ra.stderr == ""
