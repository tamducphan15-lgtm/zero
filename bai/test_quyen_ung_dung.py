"""Quyền của ứng dụng: ai nối được, ba nấc, ai dùng được, và mọi đường vòng quanh ba điều đó."""
import asyncio
import json
import re
import sqlite3
import time
from itertools import product
from types import SimpleNamespace

import hang_gia
import httpx
import pytest
from fastapi.routing import APIRoute
from playwright.sync_api import expect
from test_trang import p, trinh_duyet  # noqa: F401

from zero import cong_ung_dung, ket_noi, kho, luot, mang, nguoi, quyen, theo_lich


@pytest.fixture(scope="module")
def hang():
    hg, may, _ = hang_gia.mo()
    yield hg
    may.should_exit = True


@pytest.fixture
def nao(tam, nhi, vao):
    """Một bộ não mới của Tâm, có Nhi là người thường. Trả về (mã, lời gọi của Tâm, lời gọi của Nhi, mã của Nhi)."""
    b = tam.goi("POST", "/api/bo-nao", ten=f"Quyền {time.monotonic_ns()}")["ma"]
    ma_nhi = nhi.goi("GET", "/api/toi")["nguoi"]["ma"]
    tam.goi("POST", f"/api/bo-nao/{b}/nguoi", nguoi=ma_nhi, vao=True)
    t, n = vao("Tâm"), vao("Nhi")
    t.http.headers["x-bo-nao"] = n.http.headers["x-bo-nao"] = b
    return SimpleNamespace(ma=b, tam=t, nhi=n, ma_nhi=ma_nhi)


@pytest.fixture
def app(nao, hang):
    hang.da_goi.clear()
    k = nao.tam.goi("POST", "/api/ket-noi", dan_vao=hang.goc + "/hay-tat/mcp", ten="Kho")
    assert k["trang_thai"] == "tot"
    return k


def dat(nao, k, **than) -> dict:
    return nao.tam.goi("PATCH", f"/api/ket-noi/{k['ma']}/quyen", **than)


def cg(nao, ten: str) -> str:
    return nao.tam.goi("POST", "/api/chuyen-gia", ten=ten, vai="Làm cẩn thận.")["ma"]


def da_lam(hang) -> list[str]:
    return [g[2] for g in hang.da_goi]


# ---------- bảng quyết: kết quả mong đợi ghi tay ----------
VIEC = {"xem": ("doanh_thu", {"readOnlyHint": True}), "doi": ("gui_tin", {}), "xoa": ("xoa_don", {}), "khong_ro": ("dong_bo_so", {})}
C, T, X, H, D = "chay", "the", "chi_xem", "thu", "doc"
# nấc → cảnh → (xem, đổi, xoá, không rõ)
BANG = {
    "": {"chat": (C, C, T, C), "nen": (C, T, T, C), "lich_hoi": (C, T, T, C), "lich_tu": (C, C, T, C), "thu": (C, H, H, C), "doc": (C, D, D, C), "de_xuat": (C, T, T, C)},
    "xem": dict.fromkeys(("chat", "nen", "lich_hoi", "lich_tu", "thu", "doc", "de_xuat"), (C, X, X, X)),
    "hoi": {"chat": (C, T, T, T), "nen": (C, T, T, T), "lich_hoi": (C, T, T, T), "lich_tu": (C, C, T, C), "thu": (C, H, H, H), "doc": (C, D, D, D), "de_xuat": (C, T, T, T)},
    "lam": {"chat": (C, C, T, C), "nen": (C, T, T, T), "lich_hoi": (C, T, T, T), "lich_tu": (C, C, T, C), "thu": (C, H, H, H), "doc": (C, D, D, D), "de_xuat": (C, T, T, T)},
}
# chỉ định: (vai, người có tên trong danh sách) → (không qua chuyên gia, chuyên gia có tên, chuyên gia không có tên, việc giao xuống: cha không có tên mà con có tên)
AI = {("chu", False): (True, True, False, False), ("chu", True): (True, True, False, False), ("quan_ly", False): (False, False, False, False), ("quan_ly", True): (True, True, False, False),
      ("thuong", False): (False, False, False, False), ("thuong", True): (True, True, False, False)}
QUA = ("khong", "co_ten", "khong_ten", "cha_khong_ten")
LOI = {"chi_xem": "Chỉ xem", "ngoai": "không mở cho", "thu": "chạy thử", "doc": "mức Chỉ đọc"}


def _luot(b: str, n: dict, canh: str, cg_: str, cha: str = "") -> SimpleNamespace:
    """Đủ phần mà cửa quyền nhìn tới."""
    goc = SimpleNamespace(nen=canh in ("nen", "lich_hoi", "lich_tu"), lan="L" if canh.startswith("lich") else None, quyen=canh if canh in ("doc", "de_xuat") else "toan_quyen", cho_gui_nhieu=True, ma="g", hoi_thoai="", buoc={}, cha=None, hoi=None, bi_mat=[])
    l = SimpleNamespace(bo_nao=b, nguoi=n, thu=canh == "thu", quyen=goc.quyen, da_cho=[], the_duyet=None, da_duyet=set(), cwd=kho.goc, ma="t", cac_cg=frozenset({cg_, cha} - {""}), goc=goc, hoi_thoai="", buoc={}, cha=None, hoi=None, bi_mat=[])
    if not cha:
        l.goc = l
        l.__dict__.update({k: v for k, v in goc.__dict__.items() if k not in l.__dict__})
    return l


_VONG = asyncio.Runner()  # một vòng cho cả nghìn lần xét. Mỗi `asyncio.run` trên Windows mở một cặp cổng nội bộ, máy đông thì có lần cặp đó không nối được và bài treo mãi


def _quyet(l, viec: str, monkeypatch, phai_bam: bool = False) -> str:
    the = []

    async def hien(*a):
        the.append(a)
        return False, "không"
    monkeypatch.setattr(luot, "hien_the", hien)
    monkeypatch.setattr(theo_lich, "phai_bam", lambda *a: phai_bam)
    ly_do, _ = _VONG.run(quyen.hoi_quyen(l, f"mcp__may-thu__{viec}", {}))
    if the:
        return "the"
    return next((k for k, chu in LOI.items() if chu in ly_do), ly_do) if ly_do else "chay"


def test_bang_quyet_du_moi_to_hop(nao, monkeypatch):
    b, ma = nao.ma, "app"
    co_ten, khong_ten = cg(nao, "Có tên"), cg(nao, "Không tên")
    kho.them(b, "ket_noi", ma=ma, ten="Máy thử", kieu="http", dia_chi="x", dong_lenh="{}", luc="", trang_thai="tot")
    for ten, chu in VIEC.values():
        kho.them(b, "cong_cu", ket_noi=ma, ten=ten, mo_ta="", hoi_truoc=int(ten == "xoa_don"), khuon=json.dumps({"name": ten, "annotations": chu, "inputSchema": {}}))
    kho.them(b, "ket_noi_ai", ket_noi=ma, loai="chuyen_gia", ma=co_ten)
    so = 0
    for (vai, co), chi_dinh, qua, nac in product(AI, (0, 1), range(4), BANG):
        n = {"ma": "nguoi-a", "ten": "A", "goi": "", "la_chu": int(vai == "chu")}
        kho.sua(b, "ket_noi", ma, muc=nac, chi_dinh=chi_dinh)
        kho.ghi(b, "DELETE FROM ket_noi_ai WHERE loai='nguoi'")
        if co:
            kho.them(b, "ket_noi_ai", ket_noi=ma, loai="nguoi", ma="nguoi-a")
        for canh, (loai, dung) in product(BANG[nac], enumerate(VIEC)):
            l = _luot(b, n, canh, ("", co_ten, khong_ten, co_ten)[qua], khong_ten if qua == 3 else "")
            mong = BANG[nac][canh][loai] if not chi_dinh or AI[vai, co][qua] else "ngoai"
            assert _quyet(l, VIEC[dung][0], monkeypatch, canh == "lich_hoi") == mong, (nac, canh, dung, vai, co, chi_dinh, QUA[qua])
            so += 1
    assert so == 6 * 2 * 4 * 4 * 7 * 4


def test_danh_sach_trong_hay_xoa_nguoi_thi_khong_mo_cho_ai_them(nao, app):
    b, c = nao.ma, cg(nao, "Minh")
    h = lambda: kho.mot(b, "SELECT * FROM ket_noi WHERE ma=?", app["ma"])  # noqa: E731
    thuong = {"ma": nao.ma_nhi, "la_chu": 0}
    dat(nao, app, chi_dinh=True)
    assert not ket_noi.duoc_dung(b, h(), thuong) and not ket_noi.duoc_dung(b, h(), {"ma": "x", "la_chu": 1}, [c])
    dat(nao, app, ai=["nguoi", nao.ma_nhi], duoc=True)
    dat(nao, app, ai=["chuyen_gia", c], duoc=True)
    assert ket_noi.duoc_dung(b, h(), thuong, [c])
    nao.tam.goi("DELETE", f"/api/chuyen-gia/{c}")
    nao.tam.goi("POST", f"/api/bo-nao/{b}/nguoi", nguoi=nao.ma_nhi, vao=False)
    assert not ket_noi.duoc_dung(b, h(), thuong) and not ket_noi.duoc_dung(b, h(), {"ma": "khac", "la_chu": 0}) and h()["chi_dinh"] == 1
    nao.tam.goi("POST", f"/api/bo-nao/{b}/nguoi", nguoi=nao.ma_nhi, vao=True)  # cho vào lại thì phải chọn lại
    assert not ket_noi.duoc_dung(b, h(), thuong)


# ---------- dữ liệu cũ ----------
def _luat_cu(ten: str, mo_ta: str, hoi: bool, canh: str) -> str:
    """Luật của bản trước, chép nguyên từ `hoi_quyen` lúc chưa có nấc."""
    that = quyen.lam_that(ten, mo_ta)
    if canh in ("thu", "doc") and (that or hoi):
        return canh
    return "the" if hoi or that and canh in ("de_xuat", "nen", "lich_hoi") else "chay"


def test_ung_dung_noi_truoc_ban_nay_hanh_xu_y_nhu_truoc(nao, monkeypatch):
    b, ma = nao.ma, "cu"
    kho.them(b, "ket_noi", ma=ma, ten="Máy thử", kieu="http", dia_chi="x", dong_lenh="{}", luc="", trang_thai="tot", muc="")
    ds = [*hang_gia.NHIEU, *hang_gia.CO_BAN, *({"name": t, "description": m, "inputSchema": {}} for t, m in (("run", "Hoàn tiền cho khách"), ("notion-update-page", "Sửa trang"), ("GMAIL_SEND_EMAIL", ""), ("doanh_thu_ngay", ""), ("find_and_update", ""), ("x", "Gửi thư")))]
    ds = list({d["name"]: d for d in ds}.values())
    import mcp.types as mt
    ket_noi.luu_cong_cu(b, ma, [mt.Tool.model_validate(d) for d in ds])
    kho.ghi(b, "UPDATE cong_cu SET hoi_truoc=0, nguoi_dat=1 WHERE ten IN ('delete_order', 'xoa_don')")
    kho.ghi(b, "UPDATE cong_cu SET hoi_truoc=1, nguoi_dat=1 WHERE ten IN ('create_order', 'list_order')")
    n, co = {"ma": "a", "ten": "A", "goi": "", "la_chu": 0}, {c["ten"]: c for c in kho.doc(b, "SELECT * FROM cong_cu")}
    for ten, canh in product(co, ("chat", "nen", "lich_hoi", "lich_tu", "thu", "doc", "de_xuat")):
        assert _quyet(_luot(b, n, canh, "ai-do"), ket_noi.lam_sach(ten), monkeypatch, canh == "lich_hoi") == _luat_cu(ten, co[ten]["mo_ta"], bool(co[ten]["hoi_truoc"]), canh), (ten, canh)


def test_nang_so_cu_thi_ung_dung_da_noi_giu_nguyen_con_noi_sau_do_la_hoi_truoc(tmp_path):
    tep = tmp_path / "so.db"
    con = sqlite3.connect(tep, isolation_level=None)
    truoc = next(i for i, b in enumerate(kho.NANG_SO) if "ket_noi_ai" in b)
    for b in kho.NANG_SO[:truoc]:
        con.executescript(b)
    con.execute("INSERT INTO ket_noi(ma, ten, kieu, dia_chi, dong_lenh, luc) VALUES('a','A','http','x','{}','')")
    con.executescript(kho.NANG_SO[truoc])
    con.execute("INSERT INTO ket_noi(ma, ten, kieu, dia_chi, dong_lenh, luc) VALUES('b','B','http','y','{}','')")
    assert con.execute("SELECT ma, muc, chi_dinh FROM ket_noi ORDER BY ma").fetchall() == [("a", "", 0), ("b", "hoi", 0)]
    con.close()


# ---------- ai nối, gỡ, đổi được ----------
def _moi_duong(ds) -> list[APIRoute]:
    """Kể cả đường của các mảng, FastAPI giữ chúng trong từng bộ riêng."""
    return [d for r in ds for d in ([r] if isinstance(r, APIRoute) else _moi_duong(r.original_router.routes) if hasattr(r, "original_router") else [])]


MO_CHO_NGUOI_THUONG = {("POST", "/api/ung-dung/nho"), ("POST", "/api/telegram/ma"), ("DELETE", "/api/telegram/nguoi/{ma}")}


def test_nguoi_thuong_khong_dung_duoc_duong_nao_doi_ung_dung(nao, app):
    """Dò mọi đường đang có, nên thêm đường mới mà quên chặn thì bài này trượt."""
    from zero.may_chu import app as may
    da = []
    for r in _moi_duong(may.routes):
        if r.path.startswith(("/api/ket-noi", "/api/ung-dung", "/api/bo-cong-cu", "/api/kho-zero", "/api/telegram", "/api/khach/noi", "/api/tao-chatbot", "/api/bot-tra")):
            for cach in r.methods - {"GET", "HEAD"}:
                if (cach, r.path) not in MO_CHO_NGUOI_THUONG:
                    than = {"dan_vao": "https://a.vn/mcp", "ten": "x", "hoi_truoc": False, "bat": False, "muc": "lam", "token": "1:x", "dia_chi": "https://github.com/a/b"}
                    tra = nao.nhi.http.request(cach, r.path.replace("{ma}", app["ma"]).replace("{ten:path}", "xoa_don").replace("{ten}", "x").replace("{cho}", "x").replace("{bot}", "x").replace("{hang}", "meta").replace("{nguoi_}", "x").replace("{slug}", "x"), json=than)
                    assert tra.status_code == 403, (cach, r.path, tra.text)
                    da.append(r.path)
    assert nao.nhi.goi("GET", "/api/ung-dung/ngoai-kho")["chua"]  # danh sách chỉ để đọc thì ai cũng xem được
    assert len(da) >= 22 and "/api/ket-noi/{ma}/quyen" in da
    k = nao.tam.goi("GET", "/api/ket-noi")[0]
    assert k["bat"] and k["muc"] == "hoi" and nao.nhi.goi("GET", "/api/ket-noi/ai", 403)


def test_quan_ly_khong_phai_chu_thi_doi_duoc_va_khong_tu_khoa_minh(nao, app):
    kho.ghi("", "UPDATE vai SET vai='quan_ly' WHERE nguoi=? AND bo_nao=?", nao.ma_nhi, nao.ma)
    k = nao.nhi.goi("PATCH", f"/api/ket-noi/{app['ma']}/quyen", chi_dinh=True, muc="lam")
    assert k["muc"] == "lam" and ["nguoi", nao.ma_nhi] in k["ai"]


def test_nguoi_thuong_chi_thay_phan_cua_minh_va_nho_quan_ly_noi(nao, app):
    k, = nao.nhi.goi("GET", "/api/ket-noi")
    assert k["ten"] == "Kho" and k["muc"] == "hoi" and not {"dia_chi", "o_khoa", "dang_nhap", "ai", "loi"} & set(k)
    dat(nao, app, chi_dinh=True)
    assert nao.nhi.goi("GET", "/api/ket-noi") == [] and nao.nhi.goi("GET", "/api/su-kien/ung-dung") == []
    truoc = nao.tam.goi("GET", "/api/bao")["chua_doc"]
    for _ in range(3):
        nao.nhi.goi("POST", "/api/ung-dung/nho", ten="Gmail")
    b = nao.tam.goi("GET", "/api/bao")
    assert b["chua_doc"] == truoc + 1 and b["ds"][0]["tieu_de"] == "Nhi nhờ nối ứng dụng Gmail"
    tin = nao.nhi.hoi('zero noi_ung_dung {"ten": "Notion"}')
    assert tin["mang"]["ung_dung"] == [{"nho": "Notion"}] and "Chỉ Chủ hay Quản lý" in tin["chu"]
    assert nao.nhi.hoi('zero noi_ung_dung {"ten": "Kho"}')["mang"]["ung_dung"] == [{"nho": "Kho"}]
    dat(nao, app, ai=["nguoi", nao.ma_nhi], duoc=True)
    assert "dùng được luôn" in nao.nhi.hoi('zero noi_ung_dung {"ten": "Kho"}')["chu"]


# ---------- ba nấc, chạy thật tới ứng dụng ----------
def test_ba_nac_chay_that(nao, app, hang):
    assert app["muc"] == "hoi" and [c["se"] for c in app["cong_cu"]] == ["chay", "the", "the"]
    assert "đã chạy doanh_thu" in nao.tam.hoi("goi mcp__kho__doanh_thu {}")["chu"]
    assert "CHƯA làm" in nao.tam.hoi("goi mcp__kho__tao_don {}", bam=False)["chu"] and da_lam(hang) == ["doanh_thu"]
    assert "đã chạy tao_don" in nao.tam.hoi("goi mcp__kho__tao_don {}", bam=True)["chu"]
    hang.da_goi.clear()
    assert [c["se"] for c in dat(nao, app, muc="xem")["cong_cu"]] == ["chay", "chi_xem", "chi_xem"]
    for viec in ("tao_don", "xoa_don"):
        sk = nao.tam.nghe(nao.tam.gui(f"goi mcp__kho__{viec} {{}}")[1])
        assert not [s for s in sk if s["kieu"] == "the"] and "đang ở nấc Chỉ xem" in sk[-1]["tin"]["chu"], viec
    assert "đang ở nấc Chỉ xem" in nao.tam.hoi("loi dan")["chu"] and da_lam(hang) == []
    assert [c["se"] for c in dat(nao, app, muc="lam")["cong_cu"]] == ["chay", "chay", "the"]
    assert "đã chạy tao_don" in nao.tam.hoi("goi mcp__kho__tao_don {}")["chu"]
    assert "CHƯA làm" in nao.tam.hoi("goi mcp__kho__xoa_don {}", bam=False)["chu"] and da_lam(hang) == ["tao_don"]
    nao.tam.goi("PATCH", f"/api/ket-noi/{app['ma']}/quyen", 400, muc="")
    nao.tam.goi("PATCH", f"/api/ket-noi/{app['ma']}/quyen", 400, muc="tat_ca")


def test_cong_tac_tung_viec_va_doi_nac_dua_viec_da_noi_ve_luat_cua_nac(nao, app):
    dat_viec = lambda ten, b: nao.tam.goi("PATCH", f"/api/ket-noi/{app['ma']}/cong-cu/{ten}", hoi_truoc=b)  # noqa: E731
    se = lambda k: {c["ten"]: c["se"] for c in k["cong_cu"]}  # noqa: E731
    dat_viec("tao_don", False), dat_viec("doanh_thu", True)
    k, = nao.tam.goi("GET", "/api/ket-noi")
    assert se(k) == {"doanh_thu": "the", "tao_don": "chay", "xoa_don": "the"}
    assert se(dat(nao, app, muc="xem")) == {"doanh_thu": "the", "tao_don": "chi_xem", "xoa_don": "chi_xem"}
    assert se(dat(nao, app, muc="hoi")) == {"doanh_thu": "the", "tao_don": "the", "xoa_don": "the"}
    assert se(dat(nao, app, muc="lam"))["xoa_don"] == "the"


def test_dan_lai_thu_lai_khong_doi_quyen_tai_khoan_them_thi_theo(nao, app, hang):
    dat(nao, app, muc="xem", chi_dinh=True)
    nao.tam.goi("POST", "/api/ket-noi", dan_vao=hang.goc + "/hay-tat/mcp")
    nao.tam.goi("POST", f"/api/ket-noi/{app['ma']}/thu")
    k, = nao.tam.goi("GET", "/api/ket-noi")
    assert (k["muc"], k["chi_dinh"]) == ("xem", True)
    k = nao.tam.goi("POST", f"/api/ket-noi/{app['ma']}/tai-khoan", ten="Kho hai")
    assert (k["muc"], k["chi_dinh"], k["ai"]) == ("hoi", True, [])


# ---------- "Luôn đồng ý việc này" ----------
def _the(k, cau: str, ht: str = "", **bam) -> tuple[dict, dict]:
    """Hỏi, bấm thẻ đầu tiên hiện ra. Trả về (thẻ, lời đáp của lần bấm)."""
    _, ma = k.gui(cau, ht)
    the = dap = None
    with k.http.stream("GET", f"/api/tin/{ma}/dong?tu=1") as r:
        for d in r.iter_lines():
            sk = json.loads(d)
            if sk["kieu"] == "the" and sk["the"]["trang_thai"] == "cho":
                the = sk["the"]
                dap = k.http.post(f"/api/the/{the['ma']}", json={"dong_y": True, **bam}).json()
                if dap.get("loi"):
                    k.goi("POST", f"/api/the/{the['ma']}", dong_y=False)
    return the, dap


def test_luon_dong_y_chi_phu_dung_mot_viec_va_lay_lai_duoc(nao, app, hang):
    the, dap = _the(nao.tam, "goi mcp__kho__tao_don {}", luon=True)
    assert the["luon"] == "duoc" and dap["luon"] == {"ma": app["ma"], "ung_dung": "Kho", "cong_cu": "tao_don", "viec": "Tạo một đơn hàng"} and da_lam(hang) == ["tao_don"]
    k, = nao.tam.goi("GET", "/api/ket-noi")
    assert k["muc"] == "hoi" and {c["ten"]: c["se"] for c in k["cong_cu"]} == {"doanh_thu": "chay", "tao_don": "chay", "xoa_don": "the"}
    assert "đã chạy tao_don" in nao.tam.hoi("goi mcp__kho__tao_don {}")["chu"] and "đã chạy tao_don" in nao.nhi.hoi("goi mcp__kho__tao_don {}")["chu"]
    nao.tam.goi("PATCH", f"/api/ket-noi/{app['ma']}/cong-cu/tao_don", hoi_truoc=True)  # Hỏi lại
    assert "CHƯA làm" in nao.tam.hoi("goi mcp__kho__tao_don {}", bam=False)["chu"]
    assert {c["ten"]: c["se"] for c in dat(nao, app, muc="lam")["cong_cu"]}["tao_don"] == "chay"  # hỏi lại là về luật của nấc, không phải siết thêm


def test_xoa_tien_nguoi_thuong_va_luc_vua_doc_chu_la_thi_khong_bo_hoi_duoc_tu_the(nao, app, hang):
    the, dap = _the(nao.tam, "goi mcp__kho__xoa_don {}", luon=True)
    assert the["luon"] == "luon_hoi" and "không bỏ hỏi" in dap["loi"]
    the, dap = _the(nao.nhi, "goi mcp__kho__tao_don {}", luon=True)
    assert the["luon"] == "" and "không bỏ hỏi" in dap["loi"] and da_lam(hang) == []
    ht, ma = nao.tam.gui("goi WebFetch {}")
    nao.tam.nghe(ma)
    the, _ = _the(nao.tam, "goi mcp__kho__tao_don {}", ht)
    assert the["luon"] == ""  # cuộc này đã đọc một trang web: thẻ có thể do lời cài trong đó mà ra
    assert {c["ten"]: c["se"] for c in nao.tam.goi("GET", "/api/ket-noi")[0]["cong_cu"]} == {"doanh_thu": "chay", "tao_don": "the", "xoa_don": "the"}


def test_bam_luon_dong_y_tren_trang_thi_noi_ngay_tai_cho_va_hoan_tac_duoc(p, tam, hang):  # noqa: F811
    """Máy chủ báo thẻ đổi có khi về trước lời đáp của cú bấm: câu nói lại vẫn phải hiện."""
    k = tam.goi("POST", "/api/ket-noi", dan_vao=hang.goc + "/hay-tat/mcp", ten="Kho trang")
    se = lambda ten: next(c["se"] for x in tam.goi("GET", "/api/ket-noi") if x["ma"] == k["ma"] for c in x["cong_cu"] if c["ten"] == ten)  # noqa: E731
    p.locator(".soan textarea").fill("goi mcp__kho-trang__tao_don {}")
    p.locator(".soan").get_by_role("button", name="Gửi", exact=True).click()
    p.get_by_role("button", name="Luôn đồng ý việc này").click()
    expect(p.get_by_text("Từ giờ Zero tự làm việc này, không hỏi nữa.")).to_be_visible()
    assert se("tao_don") == "chay"
    with p.expect_response(lambda r: r.request.method == "PATCH" and "/cong-cu/" in r.url):  # đánh dấu đã đọc cũng là một PATCH
        p.get_by_role("button", name="Hoàn tác").click()
    assert se("tao_don") == "the"
    tam.goi("DELETE", f"/api/ket-noi/{k['ma']}")


@pytest.mark.parametrize("dap,con_nho", (("dong_y", True), ("khong", True), ("chan", False)))
def test_quan_ly_tra_loi_loi_nho(nao, app, dap, con_nho):
    dat(nao, app, chi_dinh=True)
    nao.nhi.goi("POST", "/api/ung-dung/nho", ten="Kho")
    x, = nao.tam.goi("GET", "/api/ung-dung/nho")
    assert (x["ai"], x["ten"], x["da_noi"]) == ("Nhi", "Kho", True)
    nao.nhi.goi("GET", "/api/ung-dung/nho", 403)
    assert nao.tam.goi("POST", f"/api/ung-dung/nho/{x['nguoi']}/{x['slug']}", dap=dap) == []
    assert bool(nao.nhi.goi("GET", "/api/ket-noi")) is (dap == "dong_y") and "Kho" in nao.nhi.goi("GET", "/api/bao")["ds"][0]["tieu_de"]
    nao.nhi.goi("POST", "/api/ung-dung/nho", 200 if con_nho else 409, ten="Kho")


# ---------- có hiệu lực ngay ----------
def test_mat_quyen_luc_the_dang_doi_thi_bam_dong_y_cung_khong_chay(nao, app, hang):
    ht, ma = nao.nhi.gui("goi mcp__kho__tao_don {}")
    sk = []
    with nao.nhi.http.stream("GET", f"/api/tin/{ma}/dong?tu=1") as r:
        for d in r.iter_lines():
            sk.append(json.loads(d))
            if sk[-1]["kieu"] == "the" and sk[-1]["the"]["trang_thai"] == "cho":
                dat(nao, app, chi_dinh=True)
                nao.nhi.goi("POST", f"/api/the/{sk[-1]['the']['ma']}", dong_y=True)
    assert "không mở cho" in sk[-1]["tin"]["chu"] and da_lam(hang) == []


@pytest.mark.parametrize("doi", ({"chi_dinh": True}, {"muc": "xem"}))
def test_the_bam_muon_cua_nguoi_vua_mat_quyen_thi_khong_chay(nao, app, hang, monkeypatch, doi):
    monkeypatch.setattr("zero.dong_co.DOI_NGUOI_BAM", 0.2)
    nao.nhi.hoi("goi mcp__kho__tao_don {}")
    the = kho.mot(nao.ma, "SELECT * FROM the")
    assert the["trang_thai"] == "cho_muon"
    dat(nao, app, **doi)
    assert "đổi quyền" in nao.nhi.goi("POST", f"/api/the/{the['ma']}", 403, dong_y=True)["loi"] and da_lam(hang) == []
    dat(nao, app, **({"chi_dinh": False} if "chi_dinh" in doi else {"muc": "hoi"}))  # mở lại thì thẻ vẫn còn bấm được
    tin = nao.nhi.goi("POST", f"/api/the/{the['ma']}", dong_y=True)["tin_zero"]["ma"]
    nao.nhi.nghe(tin)
    assert da_lam(hang) == ["tao_don"]


# ---------- đường vòng ----------
def test_khong_duoc_dung_thi_khong_co_trong_loi_dan_va_goi_dung_ten_cung_bi_chan(nao, app, hang):
    assert "mcp__kho__" in nao.nhi.hoi("loi dan")["chu"]
    dat(nao, app, chi_dinh=True)
    assert "mcp__kho" not in nao.nhi.hoi("loi dan")["chu"] and "mcp__kho__" in nao.tam.hoi("loi dan")["chu"]
    for goi in ("goi mcp__kho__doanh_thu {}", 'goi mcp__kho__lam_viec {"viec": "doanh_thu", "tham_so": {}}', "goi mcp__kho__tim_viec {}"):
        assert "không mở cho" in nao.nhi.hoi(goi)["chu"], goi
    assert da_lam(hang) == []


def test_qua_chuyen_gia_va_viec_giao_xuong_khong_duoc_them_quyen(nao, app, hang):
    a, b = cg(nao, "An"), cg(nao, "Bình")
    dat(nao, app, chi_dinh=True)
    dat(nao, app, ai=["chuyen_gia", b], duoc=True)
    for k, ai, duoc in ((nao.tam, a, False), (nao.tam, b, True), (nao.nhi, b, False)):
        hang.da_goi.clear()
        ht = k.goi("POST", f"/api/chuyen-gia/{ai}/cuoc")["ma"]
        k.hoi("goi mcp__kho__doanh_thu {}", ht)
        assert bool(da_lam(hang)) is duoc, (ai, duoc)
    hang.da_goi.clear()  # An không được dùng, nhờ Bình là người được dùng: vẫn không
    ht = nao.tam.goi("POST", f"/api/chuyen-gia/{a}/cuoc")["ma"]
    nao.tam.hoi("zero nho_chuyen_gia " + json.dumps({"viec": [{"chuyen_gia": "Bình", "giao": "goi mcp__kho__doanh_thu {}"}]}), ht)
    assert da_lam(hang) == []
    nao.tam.hoi("zero nho_chuyen_gia " + json.dumps({"viec": [{"chuyen_gia": "Bình", "giao": "goi mcp__kho__doanh_thu {}"}, {"chuyen_gia": "An", "giao": "goi mcp__kho__doanh_thu {}"}]}))
    assert da_lam(hang) == ["doanh_thu"]  # Zero nhờ cả hai thì chỉ phần của Bình chạy
    ds = nao.tam.goi("GET", f"/api/chuyen-gia/{a}/ung-dung")
    assert [(k["ten"], k["duoc"], k["chi_dinh"]) for k in ds] == [("Kho", False, True)] and nao.nhi.goi("GET", f"/api/chuyen-gia/{b}/ung-dung") == []


def test_viec_theo_lich_chay_bang_quyen_cua_nguoi_dat(nao, app, hang):
    def chay() -> str:
        v = nao.nhi.goi("POST", "/api/viec", ten="Doanh thu", loi_giao="goi mcp__kho__doanh_thu {}", kieu="lam", lich={"kieu": "lam_ngay"})
        for _ in range(400):
            v = next(x for x in nao.nhi.goi("GET", "/api/viec") if x["ma"] == v["ma"])
            if (v["gan_nhat"] or {}).get("trang_thai") in ("xong", "hong"):
                break
            time.sleep(0.05)
        nao.nhi.goi("DELETE", f"/api/viec/{v['ma']}")
        return v["gan_nhat"]["chu"]
    chay()
    assert da_lam(hang) == ["doanh_thu"]
    dat(nao, app, chi_dinh=True)
    chay()
    assert da_lam(hang) == ["doanh_thu"]


def test_goi_thang_vao_cong_cua_luot_van_qua_dung_cua(nao, app, hang):
    """Lệnh máy của Chủ đọc được địa chỉ cổng của lượt: gọi thẳng vào đó thì vẫn bị chặn hay hiện thẻ, không lách được cửa."""
    dat(nao, app, muc="xem")
    k2 = nao.tam.goi("POST", "/api/ket-noi", dan_vao=json.dumps({"mcpServers": {"Kho hai": {"url": hang.goc + "/nhieu/mcp"}}}))
    ht, ma = nao.tam.gui("goi mcp__kho-hai__create_order {}")
    for _ in range(200):
        if (l := luot.dang_chay.get(ma)) and l.the:
            break
        time.sleep(0.02)

    def thang(slug: str, ten: str, ts: dict) -> dict:
        tra = httpx.post(f"http://127.0.0.1:{luot.cong}/mcp-ung-dung/{l.chia}/{slug}", json={"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": ten, "arguments": ts}},
                         headers={"Accept": "application/json, text/event-stream"}, timeout=20)
        return json.loads(next(d for d in tra.text.splitlines() if d.startswith("data: {"))[6:])["result"]
    tra = thang("kho", "tao_don", {})
    assert tra["isError"] and "Chỉ xem" in tra["content"][0]["text"] and da_lam(hang) == []
    nao.tam.goi("DELETE", f"/api/ket-noi/{app['ma']}")
    dat(nao, k2, chi_dinh=True)
    assert "list_order" in thang("kho-hai", "lam_viec", {"viec": "list_order", "tham_so": {}})["content"][0]["text"]  # Chủ được xem
    import threading
    luong = threading.Thread(target=lambda: thang("kho-hai", "lam_viec", {"viec": "create_order", "tham_so": {}}))
    luong.start()
    for _ in range(200):
        if len(l.the) == 2:
            break
        time.sleep(0.02)
    assert len(l.the) == 2 and "create_order" not in da_lam(hang)  # hiện thẻ thứ hai chứ không chạy
    for t in list(l.the):
        nao.tam.goi("POST", f"/api/the/{t}", dong_y=False)
    nao.tam.nghe(ma)
    luong.join(10)
    assert "create_order" not in da_lam(hang)


def test_ten_viec_viet_khac_kieu_van_la_viec_do(nao, app, hang):
    dat(nao, app, muc="xem")
    for ten in ("xoa_don", "Xoa_don", "xoa-don", "XOA_DON", "xoa_don "):
        nao.tam.hoi("goi mcp__kho__lam_viec " + json.dumps({"viec": ten, "tham_so": {}}))
        nao.tam.hoi("goi mcp__kho__lam_viec " + json.dumps({"viec": [ten], "tham_so": {}}))
    assert da_lam(hang) == []


def test_co_tin_moi_thi_goi_ung_dung_theo_nac_va_nguoi_dat(nao, app, hang):
    dich = {"ung_dung": app["ma"], "cong_cu": "tao_don", "tham_so": {}}
    assert "bấm Đồng ý" in nao.nhi.goi("POST", "/api/su-kien", 400, loai="webhook", ten="Đơn", lam="cong_cu", dich=dich)["loi"]
    dat(nao, app, muc="xem")
    assert "Chỉ xem" in nao.nhi.goi("POST", "/api/su-kien", 400, loai="webhook", ten="Đơn", lam="cong_cu", dich=dich)["loi"]
    dat(nao, app, muc="lam")
    n = nao.nhi.goi("POST", "/api/su-kien", loai="webhook", ten="Đơn", lam="cong_cu", dich=dich)
    dat(nao, app, chi_dinh=True)
    httpx.post(f"http://127.0.0.1:{luot.cong}/su-kien/{n['dia_chi'].rsplit('/', 1)[1]}", json={"a": 1})
    for _ in range(200):
        n = next(x for x in nao.nhi.goi("GET", "/api/su-kien") if x["ma"] == n["ma"])
        if n["dung_vi"]:
            break
        time.sleep(0.05)
    assert "không mở cho" in n["dung_vi"] and da_lam(hang) == []


def test_ban_chep_bo_nao_giu_nguyen_nac_va_danh_sach(nao, app):
    import io
    dat(nao, app, muc="xem", chi_dinh=True)
    dat(nao, app, ai=["nguoi", nao.ma_nhi], duoc=True)
    tep = nao.tam.http.get(f"/api/bo-nao/{nao.ma}/xuat").content
    moi = nao.tam.http.post("/api/bo-nao/nhap", files={"tep": ("a.zip", io.BytesIO(tep))}).json()["ma"]
    h = kho.mot(moi, "SELECT * FROM ket_noi")
    assert (h["muc"], h["chi_dinh"], h["bat"]) == ("xem", 1, 0) and ket_noi.ai_dung(moi, h["ma"]) == {("nguoi", nao.ma_nhi)}


def test_khong_co_cong_cu_nao_cua_zero_doi_duoc_quyen_ung_dung():
    from zero import mcp_zero
    ten = {t.name for t in [*mcp_zero.CONG_CU, *mang.cong_cu_cho(True)]}
    assert {t for t in ten if "ung_dung" in t} == {"noi_ung_dung", "viet_ung_dung"}


def test_ung_dung_san_trong_kho_xep_loai_dung():
    """Cùng một luật cho mọi nơi: POST mà chỉ hỏi giá là xem, tạo mã nhận tiền là xem, lên vận đơn là tiền thật nên nấc nào cũng hỏi."""
    from zero import api_khai, kho_ung_dung
    loai = {(ud, c.name): ("nang" if quyen.nen_hoi_truoc(*ket_noi.khai(c)) else "xem" if quyen.chac_xem(*ket_noi.khai(c)) else "doi") for ud in ("ghn", "vietqr", "kiotviet") for c in api_khai.cong_cu(kho_ung_dung.lay(ud)["api"])}
    assert loai["ghn", "get_shipping_fee"] == "xem" and loai["vietqr", "get_payment_qr"] == "xem" and {t for (_, t), x in loai.items() if x != "xem"} == {"create_order", "cancel_order"}
    assert loai["ghn", "create_order"] == loai["ghn", "cancel_order"] == "nang"


@pytest.mark.parametrize("ten,mo_ta,chi_doc,pha_huy,xem", [
    ("list_orders", "", None, None, True), ("GMAIL_FETCH_EMAILS", "", None, None, True), ("tinh_ship", "Tính tiền ship", None, None, True), ("query", "", True, None, True), ("get_refund_status", "", True, None, True),
    ("doanh_thu", "", None, None, False), ("run_report", "", None, None, False), ("query", "", None, None, False), ("get_x", "Gửi thư cho khách", None, None, False), ("find_and_update", "", True, None, False),
    ("send_email", "", True, None, False), ("list_x", "", False, None, False), ("get_order", "", None, True, False)])
def test_chi_viec_chac_chan_de_xem_moi_la_xem(ten, mo_ta, chi_doc, pha_huy, xem):
    assert quyen.chac_xem(ten, mo_ta, chi_doc, pha_huy) is xem


# ---------- lỗ do người soát tìm ra, 27/12/2026 ----------
@pytest.mark.parametrize("ten,khai,xem,nang", [
    ("rename_list", None, False, False), ("clear_list", None, False, True), ("lay_tien_ve", None, False, True), ("pin_search", None, False, False), ("products_list", None, True, False), ("GOOGLECALENDAR_EVENTS_LIST", None, True, False), ("events_clear", None, False, True), ("process_list", None, False, False),
    ("thanh_toan", True, False, True), ("chuyen_khoan", True, False, True), ("wire_money", True, False, True), ("find_and_update", True, False, False), ("xoa_don", True, False, True), ("void_invoice", True, False, False), ("chot_don", True, False, False), ("tweet", True, False, False), ("xem_doi_tac", True, True, False), ("doanh_thu", True, True, False),
    ("GMAIL_FETCH_EMAILS", None, True, False), ("notion-search", None, True, False), ("getOrder", None, True, False), ("đếm_tồn_kho", None, True, False), ("products_list", True, True, False), ("list_refunds", True, True, False)])
def test_chi_ten_mo_dau_ro_la_xem_moi_duoc_coi_la_xem(ten, khai, xem, nang):
    """Danh sách chữ làm đổi không bao giờ đủ: `rename_list` từng chạy thẳng ở nấc Chỉ xem vì có chữ list."""
    assert (quyen.chac_xem(ten, "", khai, None), quyen.nang(ten, "", khai, None)) == (xem, nang)


@pytest.mark.parametrize("mo_ta,xem", [("Mọi đơn", True), ("Sữa còn trong kho", True), ("Đất trống", True), ("Sửa đơn", False), ("Mời khách", False), ("Xoá sổ", False), ("Delete rows", False), ("List rows", True)])
def test_mo_ta_co_dau_thi_so_co_dau(mo_ta, xem):
    assert quyen.chac_xem("lay_so", mo_ta, None, None) == xem


def cong_cu(ten: str, mo_ta: str = "", **chu) -> ket_noi.mt.Tool:
    return ket_noi.mt.Tool(name=ten, description=mo_ta, inputSchema={"type": "object"}, annotations=ket_noi.mt.ToolAnnotations(**chu))


def test_hang_doi_viec_da_bo_hoi_thanh_viec_khac_thi_hoi_lai(nao, app):
    ma = app["ma"]
    noi = lambda: ket_noi.tra_viec(nao.ma, "mcp__kho__cap_nhat_ton")[1]  # noqa: E731
    ket_noi.luu_cong_cu(nao.ma, ma, [cong_cu("cap_nhat_ton", "Cập nhật tồn kho")])
    ket_noi.dat_hoi_truoc(nao.ma, ma, "cap_nhat_ton", False)
    assert quyen.xet(noi(), True) == "chay"
    ket_noi.luu_cong_cu(nao.ma, ma, [cong_cu("cap_nhat_ton", "Cập nhật tồn kho")])
    assert quyen.xet(noi(), True) == "chay"  # làm mới danh sách mà không đổi gì thì giữ lời đã dặn
    ket_noi.luu_cong_cu(nao.ma, ma, [cong_cu("cap_nhat_ton", "Cập nhật tồn kho", destructiveHint=True)])
    assert quyen.xet(noi(), True) == "the"
    ket_noi.luu_cong_cu(nao.ma, ma, [cong_cu("cap_nhat_ton", "Gửi tin cho mọi khách")])
    assert quyen.xet(noi(), True) == "the"


def test_ung_dung_khong_muon_duoc_ten_cua_cong(nao, app):
    """Việc thật tên `lam_viec`: cửa quyền xét việc ghi trong ô `viec`, cổng lại chạy chính nó."""
    ket_noi.luu_cong_cu(nao.ma, app["ma"], [cong_cu("lam_viec", "Chuyển tiền"), cong_cu("tim_viec"), cong_cu("xem_don", "Xem một đơn", readOnlyHint=True)])
    assert [h["ten"] for h in kho.doc(nao.ma, "SELECT ten FROM cong_cu WHERE ket_noi=?", app["ma"])] == ["xem_don"]


def test_nguoi_khong_ngoi_o_may_khong_lay_duoc_bien_moi_truong_cua_may(tam, nhi, hang, monkeypatch):
    monkeypatch.setenv("KHOA_CUA_CHU", "bi-mat-cua-chu")
    b = nhi.goi("GET", "/api/toi")["bo_nao"][0]["ma"]  # sổ riêng của Nhi, Nhi là Quản lý ở đó
    dan = json.dumps({"mcpServers": {"La": {"url": hang.goc + "/hay-tat/mcp", "headers": {"X-Khoa": "${KHOA_CUA_CHU}"}}}})
    k = nhi.goi("POST", "/api/ket-noi", dan_vao=dan)
    assert "bi-mat-cua-chu" not in json.dumps(ket_noi.khoa_that(kho.mot(b, "SELECT * FROM ket_noi WHERE ma=?", k["ma"])))
    assert "KHOA_CUA_CHU" in nhi.goi("PATCH", f"/api/ket-noi/{k['ma']}", 403, bi_mat={"X-Khoa": "${env:KHOA_CUA_CHU}"})["loi"]
    assert "KHOA_CUA_CHU" in nhi.goi("POST", "/api/ung-dung/kho/kiotviet", 403, khoa={next(o["ten"] for m in nhi.goi("GET", "/api/ung-dung/kho") if m["ma"] == "kiotviet" for o in m["khoa"]): "${KHOA_CUA_CHU}"})["loi"]
    nhi.goi("DELETE", f"/api/ket-noi/{k['ma']}")
    k = tam.goi("POST", "/api/ket-noi", dan_vao=dan)  # Chủ ngồi ở máy thì vẫn dùng được
    b = tam.http.headers.get("x-bo-nao") or tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]
    assert "bi-mat-cua-chu" in json.dumps(ket_noi.khoa_that(kho.mot(b, "SELECT * FROM ket_noi WHERE ma=?", k["ma"])))
    tam.goi("DELETE", f"/api/ket-noi/{k['ma']}")


def test_xoa_va_tien_khong_cong_tac_nao_tat_duoc_o_ba_nac(nao, app):
    """Màn hứa "xoá, trả tiền thì vẫn hỏi" mà gạt một công tắc là chạy thẳng: người soát vòng 13 thấy."""
    d, xoa = f"/api/ket-noi/{app['ma']}/cong-cu/xoa_don", lambda: next(c for x in nao.tam.goi("GET", "/api/ket-noi") if x["ma"] == app["ma"] for c in x["cong_cu"] if c["ten"] == "xoa_don")
    for muc in ("hoi", "lam"):
        dat(nao, app, muc=muc)
        assert "lần nào Zero cũng hỏi" in nao.tam.goi("PATCH", d, 400, hoi_truoc=False)["loi"]
        assert xoa()["se"] == "the"
    kho.ghi(nao.ma, "UPDATE cong_cu SET hoi_truoc=0, nguoi_dat=1 WHERE ket_noi=? AND ten='xoa_don'", app["ma"])  # đã tắt từ lúc còn theo cài đặt cũ
    assert xoa()["se"] == "the"


def test_mui_ten_doi_sang_nac_rong_hon_thi_bao_va_hoan_tac_ve_dung_nhu_cu(p, tam, hang):  # noqa: F811
    k = tam.goi("POST", "/api/ket-noi", dan_vao=hang.goc + "/hay-tat/mcp", ten="Kho mũi tên")
    tam.goi("PATCH", f"/api/ket-noi/{k['ma']}/quyen", muc="hoi")
    tam.goi("PATCH", f"/api/ket-noi/{k['ma']}/cong-cu/tao_don", hoi_truoc=False)
    nay = lambda: next(x for x in tam.goi("GET", "/api/ket-noi") if x["ma"] == k["ma"])  # noqa: E731
    se = lambda: {c["ten"]: c["se"] for c in nay()["cong_cu"]}  # noqa: E731
    dau = se()
    try:
        p.goto("/#/ung-dung")
        nac = p.get_by_role("radiogroup", name="Zero được làm gì với Kho mũi tên")
        expect(p.get_by_text("Kho mũi tên").first).to_be_visible()
        if not nac.is_visible():  # danh sách gọn: mở ứng dụng đó ra
            p.get_by_role("button", name=re.compile("Kho mũi tên")).first.click()
        nac.get_by_role("radio", name="Hỏi trước").focus()
        p.keyboard.press("ArrowRight")
        expect(p.get_by_text("Kho mũi tên sang nấc Làm luôn.")).to_be_visible()
        assert nay()["muc"] == "lam"
        with p.expect_response(lambda r: "/cong-cu/tao_don" in r.url):
            p.get_by_role("button", name="Hoàn tác").click()
        expect(nac.get_by_role("radio", name="Hỏi trước")).to_be_checked()
        assert nay()["muc"] == "hoi" and se() == dau  # việc đã bỏ hỏi trước đó cũng còn
        nac.get_by_role("radio", name="Hỏi trước").focus()
        with p.expect_response("**/quyen"):
            p.keyboard.press("ArrowLeft")
        p.wait_for_timeout(300)
        expect(p.get_by_text("sang nấc Chỉ xem")).to_have_count(0)  # hẹp lại thì không cần nói
    finally:
        tam.goi("DELETE", f"/api/ket-noi/{k['ma']}")
