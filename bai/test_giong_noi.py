"""Nói chuyện với Zero trên trang web: nói là có chữ, gọi thì được trả lời ngay, chen ngang được, đọc to nghe như người nói."""
import asyncio
import json
import time

import httpx
import pytest
from websockets.exceptions import ConnectionClosed, InvalidStatus
from websockets.sync.client import connect

from zero import doc_loi, kho, luot, may_tieng
from zero.loi import Loi
from zero.mang import model


@pytest.fixture
def giong(monkeypatch):
    """Máy nghe, máy đọc giả: gói tiếng "noi" là bắt đầu có tiếng, "cau: x" là vừa nói xong câu x. Tiếng đọc của một câu là chính câu đó."""
    class Nghe:
        def __init__(self):
            self.dang, self.dem = False, "đoán dở"

        def vao(self, pcm):
            chu = pcm.decode()
            self.dang = chu == "noi"
            yield ("noi",) if self.dang else ("doan", chu.removeprefix("cau: "))

    async def doc(chu, giong, toc=1.0):
        doc.da.append((giong, toc))
        if "mất tiếng" in chu:
            raise Loi("Không lấy được giọng đọc.")
        return doc_loi.loi(chu).encode()
    doc.da = []
    monkeypatch.setattr(may_tieng, "LuongNghe", Nghe)
    monkeypatch.setattr(may_tieng, "ra_chu", lambda mau: mau)
    monkeypatch.setattr(may_tieng, "doc", doc)
    monkeypatch.setattr(may_tieng.Goi, "co", lambda g: True)
    monkeypatch.setattr(may_tieng, "_may_doc", lambda cho: None)
    return doc


class O:
    """Ổ cắm tiếng nói của một người đang gọi."""

    def __init__(self, khach, bo: str = "", **dau):
        goc = str(khach.http.base_url)
        self.o = connect(goc.replace("http", "ws").rstrip("/") + "/api/giong/noi" + (f"?bo_nao={bo}" if bo else ""), proxy=None,
                         additional_headers={"Cookie": "; ".join(f"{k}={v}" for k, v in khach.http.cookies.items()), **dau}).__enter__()

    def gui(self, x) -> None:
        self.o.send(x.encode() if isinstance(x, str) else json.dumps(x))

    def nhan(self) -> dict:
        m = json.loads(self.o.recv(timeout=20))
        return {**m, "tieng": self.o.recv(timeout=20).decode()} if m["kieu"] == "doc" else m

    def toi(self, kieu: str) -> list[dict]:
        ds = [self.nhan()]
        while ds[-1]["kieu"] != kieu:
            ds.append(self.nhan())
        return ds


@pytest.fixture
def o(tam, giong):
    model._nghi.clear()  # bài khác vừa cho Claude hết lượt
    o = O(tam)
    yield o
    o.o.close()


def goi_thoai(khach, chu: str, ht: str = "") -> tuple[str, str]:
    ht = ht or khach.goi("POST", "/api/hoi-thoai")["ma"]
    return ht, khach.goi("POST", f"/api/hoi-thoai/{ht}/tin", chu=chu, tep=[], thoai=True)["tin_zero"]["ma"]


def loi_doc(ds: list[dict]) -> list[str]:
    return [m["tieng"] for m in ds if m["kieu"] == "doc"]


# ---------- nghe ----------
def test_noi_thi_chu_hien_dan_roi_chot(o):
    o.gui("noi")
    assert [m["kieu"] for m in o.toi("tam")] == ["noi", "tam"]
    o.gui("cau: hôm nay bán được bao nhiêu")
    assert o.toi("cau")[-1]["chu"] == "hôm nay bán được bao nhiêu"


def test_chua_tai_bo_nghe_thi_noi_cach_lam(tam, giong, monkeypatch):
    monkeypatch.setattr(may_tieng.Goi, "co", lambda g: False)
    o = O(tam)
    o.gui("noi")
    m = o.nhan()
    assert "Chưa tải bộ nghe" in m["loi"] and "Cài đặt" in m["cach_sua"]


def test_o_cam_chi_nhan_nguoi_da_vao_tu_chinh_trang_nay_va_bo_nao_cua_ho(tam, nhi, dia_chi):
    la = httpx.Client(base_url=dia_chi)
    khach = type("K", (), {"http": la})
    with pytest.raises((InvalidStatus, ConnectionClosed)):
        O(khach)
    with pytest.raises((InvalidStatus, ConnectionClosed)):
        O(tam, Origin="https://trang-la.vn")
    with pytest.raises((InvalidStatus, ConnectionClosed)):
        O(nhi, bo=tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"])


# ---------- gọi ----------
def test_cuoc_goi_model_nhanh_dap_va_cau_noi_nam_trong_hoi_thoai_nhu_chat_thuong(tam, o):
    ht, tin = goi_thoai(tam, "model nao")
    o.gui({"viec": "doc", "tin": tin})
    assert "claude-sonnet-năm-sáu mức low" in " ".join(loi_doc(o.toi("het")))
    ds = tam.goi("GET", f"/api/hoi-thoai/{ht}")["tin"]
    assert [t["vai"] for t in ds] == ["nguoi", "zero"] and ds[0]["chu"] == "model nao"
    assert "claude-sonnet-5-6 mức low" not in tam.hoi("model nao", ht)["chu"]  # nhắn chữ thì vẫn model chính
    tin = goi_thoai(tam, "nhac lai", ht)[1]
    chu = tam.nghe(tin)[-1]["tin"]["chu"]
    assert "Đang gọi thoại" in chu and "model nao" in chu  # nhớ chuyện trước như chat


def test_viec_that_thi_giao_cho_model_chinh_lam_trong_chinh_cau_do(tam, o):
    ht, tin = goi_thoai(tam, "zero giao_lai {}")
    o.gui({"viec": "doc", "tin": tin})
    ds = o.toi("het")
    assert {"kieu": "viec", "tin": tin} in ds and "model chính" in " ".join(loi_doc(ds))
    t = tam.goi("GET", f"/api/hoi-thoai/{ht}")["tin"]
    assert len(t) == 2 and t[1]["trang_thai"] == "xong" and "Làm luôn việc này" in t[1]["chu"]


def test_ngoai_cuoc_goi_thi_khong_doi_model(tam):
    assert "Làm luôn việc này" in tam.hoi("zero giao_lai {}")["chu"]


def test_doc_khong_dau_markdown_dai_thi_chi_doc_phan_dau(tam, o):
    tin = goi_thoai(tam, "noi **Doanh thu** hôm nay 12.500.000đ. " + "Đây là một câu nói khá dài để cho đủ chữ. " * 40)[1]
    o.gui({"viec": "doc", "tin": tin})
    cau = loi_doc(o.toi("het"))
    assert cau[0] == "Doanh thu hôm nay mười hai triệu năm trăm nghìn đồng." and "màn hình" in cau[-1] and sum(map(len, cau)) < 900


def test_chen_ngang_thi_thoi_doc_ngay_va_cau_sau_doc_binh_thuong(tam, o):
    ht, tin = goi_thoai(tam, "ngu")
    o.gui({"viec": "doc", "tin": tin})
    het = time.monotonic() + 20
    while "Đang làm dở" not in str(luot.dang_chay[tin].su_kien) and time.monotonic() < het:
        time.sleep(0.02)
    o.gui({"viec": "thoi"})
    tam.goi("POST", f"/api/tin/{tin}/dung")
    sau = goi_thoai(tam, "noi Câu sau đây.", ht)[1]
    o.gui({"viec": "doc", "tin": sau})
    assert all(m.get("tin") == sau for m in o.toi("het"))


def test_giong_hong_thi_cuoc_goi_van_song(tam, o):
    o.gui({"viec": "doc", "tin": goi_thoai(tam, "noi Câu này mất tiếng rồi.")[1]})
    assert [m["kieu"] for m in o.toi("het")] == ["cam", "het"]
    o.gui({"viec": "doc", "tin": goi_thoai(tam, "noi Câu này nghe được.")[1]})
    assert loi_doc(o.toi("het")) == ["Câu này nghe được."]


def test_khong_doc_duoc_cau_cua_nguoi_khac(nhi, tam, giong):
    tin = tam.gui("noi chuyện riêng của Tâm")[1]
    tam.nghe(tin)
    o = O(nhi)
    o.gui({"viec": "doc", "tin": tin})
    assert "Không có tin này" in o.nhan()["loi"]
    nhi.goi("GET", f"/api/giong/doc/{tin}", 404)


# ---------- đọc to, cài đặt ----------
def test_doc_to_mot_cau_theo_giong_da_chon(tam, giong):
    tam.goi("PATCH", "/api/giong", moi={"giong": "nam_minh", "toc": 1.2})
    ma = tam.hoi("noi Chào **anh**. Có 3 đơn.")["ma"]
    r = tam.http.get(f"/api/giong/doc/{ma}")
    assert (r.headers["content-type"], r.text) == ("audio/mpeg", "Chào anh.Có ba đơn.")
    assert set(giong.da) == {("nam_minh", 1.2)}
    assert "không có gì để đọc" in tam.goi("GET", f"/api/giong/doc/{tam.hoi('noi ---')['ma']}", 404)["loi"]


def test_cai_dat_rieng_tung_nguoi_sai_thi_tu_choi(tam, nhi):
    tam.goi("PATCH", "/api/giong", moi={"nghe": "may"})
    assert tam.goi("GET", "/api/giong")["dat"]["nghe"] == "may" and nhi.goi("GET", "/api/giong")["dat"]["nghe"] == ""
    for sai in ({"nghe": "x"}, {"toc": 9}, {"la": 1}, {"giong": "la"}):
        tam.goi("PATCH", "/api/giong", 400, moi=sai)
    from zero.mang import giong_noi
    bo, ma = (d := tam.goi("GET", "/api/toi"))["bo_nao"][0]["ma"], d["nguoi"]["ma"]
    giong_noi.dat_lai(bo, ma, rieng={"thu_kho": "nam_minh"}, giong="hoai_my")
    assert giong_noi.giong_cua(bo, ma, "thu_kho")[0] == "nam_minh" and giong_noi.giong_cua(bo, ma, "ke_toan")[0] == "hoai_my"


@pytest.mark.parametrize("ms, may, ra", [(0.01, 0.01, b"ms"), (9, 0.01, b"may"), (None, 0.01, b"may")])
def test_microsoft_cham_hay_hong_thi_giong_tren_may_doc_thay(monkeypatch, ms, may, ra):
    async def microsoft(*a):
        if ms is None:
            raise OSError
        await asyncio.sleep(ms)
        return b"ms"

    def tren_may(*a):
        time.sleep(may)
        return b"may"
    monkeypatch.setattr(may_tieng, "_doc_microsoft", microsoft)
    monkeypatch.setattr(may_tieng, "_doc_tren_may", tren_may)
    monkeypatch.setattr(may_tieng, "CHAM", 0.2)
    monkeypatch.setattr(may_tieng, "_hong_toi", 0.0)
    monkeypatch.setattr(may_tieng.Goi, "co", lambda g: True)
    assert asyncio.run(may_tieng.doc("Xin chào.", "hoai_my")) == ra
    if ms is None:
        monkeypatch.setattr(may_tieng.Goi, "co", lambda g: False)
        with pytest.raises(Loi, match="Microsoft"):
            asyncio.run(may_tieng.doc("Xin chào.", "hoai_my"))


def test_goi_thieu_mot_tep_thi_coi_nhu_chua_tai(tmp_path, monkeypatch):
    monkeypatch.setattr(kho, "goc", tmp_path)
    g = may_tieng.GOI["doc"]
    g.cho.mkdir(parents=True)
    for t in g.can:
        (g.cho / t).touch()
    assert g.co()
    (g.cho / "tts.json").unlink()
    assert not g.co()


def test_goi_tai_ve_sai_dau_thi_khong_dung(tmp_path, monkeypatch):
    monkeypatch.setattr(kho, "goc", tmp_path)
    monkeypatch.setattr(may_tieng.nhat_ky, "ghi", lambda *a, **k: None)
    g = may_tieng.Goi("thu", 1, [("https://vidu.vn/a.onnx", "0" * 64)], ("a.onnx",))
    that = httpx.AsyncClient
    monkeypatch.setattr(may_tieng.httpx, "AsyncClient", lambda **k: that(transport=httpx.MockTransport(lambda yc: httpx.Response(200, content=b"la"))))
    assert asyncio.run(may_tieng._tai(g)) is False
    assert not g.co() and "không đúng bản gốc" in g.loi and not list((tmp_path / "giong").iterdir())


# ---------- chữ thành lời ----------
@pytest.mark.parametrize("vao, ra", [
    ("Bán được **12.500.000đ**, tăng 8%.", "Bán được mười hai triệu năm trăm nghìn đồng, tăng tám phần trăm."),
    ("Có 21 đơn, 15 đơn, 105 đơn", "Có hai mươi mốt đơn, mười lăm đơn, một trăm lẻ năm đơn."),
    ("Họp 14h30 ngày 24/12/2026", "Họp mười bốn giờ ba mươi ngày hai mươi bốn tháng mười hai năm hai nghìn không trăm hai mươi sáu."),
    ("Xem [báo cáo](out/a.xlsx) nhé", "Xem báo cáo nhé."),
    ("Máy claude-sonnet-5-6 làm 3-5 phút", "Máy claude-sonnet-năm-sáu làm ba đến năm phút."),
    ("```py\nx = 1\n```", "Có một đoạn mã, xem trên màn hình."),
])
def test_doc_so_tien_ngay_gio_nhu_nguoi_noi(vao, ra):
    assert doc_loi.loi(vao) == ra


def test_tach_cau_tu_luong_chu_khong_cat_giua_so():
    con, ra = "", []
    chu = "Doanh thu 1.250.000đ hôm nay. Còn 3 đơn! Anh xem nhé"
    for i in range(0, len(chu), 7):
        cau, con = doc_loi.tach(con + chu[i:i + 7], False)
        ra += cau
    ra += doc_loi.tach(con)[0]
    assert [c.strip() for c in ra] == ["Doanh thu 1.250.000đ hôm nay.", "Còn 3 đơn!", "Anh xem nhé"]


@pytest.mark.parametrize("vao, ra", [
    ("Chào Tâm, hôm nay là thứ Năm, trời đẹp", ("Chào Tâm, hôm nay là thứ Năm,", "trời đẹp")),
    ("Bán được 1, 2, 3 đơn", ("", "Bán được 1, 2, 3 đơn")),
    ("**Tổng hôm nay**, có 5 đơn", ("", "**Tổng hôm nay**, có 5 đơn")),
])
def test_cau_dau_cat_o_dau_phay_de_co_tieng_som(vao, ra):
    assert doc_loi.doan_dau(vao) == ra
