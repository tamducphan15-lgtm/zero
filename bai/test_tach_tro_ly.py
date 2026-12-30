"""Trợ lý này không lộ gì cho người ngoài: dò mọi đường web từ chính ứng dụng, đường mới tự vào bảng. Công cụ của model thì `test_thu_muc.py` quét."""
import io
import re

import httpx
import pytest
from fastapi.routing import APIRoute, APIWebSocketRoute

from zero import kho
from zero.duong import ai, bo, chi_chu
from zero.may_chu import app

# Đường không nhận trợ lý nào ở tiêu đề X-Bo-Nao. Đường mới rơi vào đây thì phải tự xét rồi mới khai: nó đọc hay sửa dữ liệu của trợ lý thì phải lấy trợ lý qua `duong.bo`
CUA_NGUOI = ("/api/day", "/api/giao-dien", "/api/hai-lop", "/api/phien", "/api/mat-khau", "/api/toi", "/api/giong/thu", "/api/khach/kenh/hinh/", "/api/ung-dung/hinh/", "/api/ung-dung/ngoai-kho")  # của chính người gọi, hay hình của hãng
CUA_TRO_LY = ("/api/tro-ly",)  # mã nằm ngay trong địa chỉ, bài dưới gọi từng đường
NGOAI = ("/s/", "/su-kien/", "/web/", "/sw.js", "/zalo_verifier", "/api/ban", "/api/mang", "/api/dang-", "/api/dat-lai-mat-khau", "/api/quen-mat-khau", "/api/lan-dau", "/api/tu-xa/chao",
         "/api/ket-noi/dang-nhap/ve", "/api/moc/", "/api/truoc-buoc/", "/api/bang-viec/doc-cau")  # trang công khai, cửa đăng nhập, lời gọi mang chìa riêng


def _cac(ds):
    for r in ds:
        if isinstance(r, (APIRoute, APIWebSocketRoute)):
            yield r
        elif con := getattr(getattr(r, "original_router", r), "routes", None):
            yield from _cac(con)


def _can(d) -> set:
    return {x.call for x in d.dependencies} | {y for x in d.dependencies for y in _can(x)}


DUONG = [(cach, r.path, _can(r.dependant)) for r in _cac(app.routes) if isinstance(r, APIRoute) for cach in sorted(r.methods - {"HEAD"})]
dia = lambda duong, ma="x": re.sub(r"\{[^}]+\}", ma, duong)  # noqa: E731


@pytest.fixture(scope="module")
def hai(tam, vao):
    """An có một trợ lý riêng. Bình là người thường, Tâm là Chủ, cả hai đều không ở trong đó."""
    for ten in ("An tách", "Bình tách"):
        tam.goi("POST", "/api/nguoi", ten=ten, mat_khau="mat khau")
    an = vao("An tách")
    an.bo = an.goi("POST", "/api/tro-ly", ten="Sổ riêng của An")["ma"]
    return an, {"người thường": vao("Bình tách"), "Chủ": tam}


def test_moi_duong_cua_tro_ly_deu_chan_nguoi_ngoai_ke_ca_chu(hai):
    an, ngoai = hai
    lot, so = [], 0
    for cach, duong, can in DUONG:
        if bo not in can:
            continue
        so += 1
        for ai_, k in ngoai.items():
            for them in ({"headers": {"X-Bo-Nao": an.bo}}, {"params": {"bo_nao": an.bo}}):
                r = k.http.request(cach, dia(duong), **them, **({} if cach == "GET" else {"json": {}}))
                if r.status_code != 403:
                    lot.append((ai_, cach, duong, r.status_code))
    assert not lot and so > 250


def test_duong_khong_lay_tro_ly_thi_phai_khai_vi_sao(hai):
    la = [(c, d) for c, d, can in DUONG if d != "/" and bo not in can and chi_chu not in can and not d.startswith(CUA_NGUOI + CUA_TRO_LY + NGOAI)]
    assert not la, "đường này lấy trợ lý ở đâu? Dùng `duong.bo`, hoặc khai ở đầu tệp kèm lý do"
    assert not [d for c, d, can in DUONG if d.startswith(CUA_NGUOI) and ai not in can and d != "/api/toi"]


def test_duong_mang_ma_tro_ly_trong_dia_chi_cung_chan(hai):
    an, ngoai = hai
    ma_ngoai = {ten: k.goi("GET", "/api/toi")["nguoi"]["ma"] for ten, k in ngoai.items()}
    lot = []
    for cach, duong, can in DUONG:
        if not duong.startswith("/api/tro-ly/{ma}"):
            continue
        for ten, k in ngoai.items():
            if (ten, cach) == ("Chủ", "DELETE") or duong.endswith("/lay-lai"):  # Chủ quản danh sách: bỏ vào thùng rác được, mà không mở được. Lấy lại thì trợ lý phải đang ở thùng rác, xem `test_tro_ly_rieng`
                continue
            r = k.http.request(cach, dia(duong, an.bo), **({} if cach == "GET" else {"json": {"ten": "Lộ", "nguoi": ma_ngoai[ten], "vao": True}}))
            if r.status_code != 403:
                lot.append((ten, cach, duong, r.status_code))
    assert not lot


def test_chu_chi_thay_ten_va_ai_dung(hai, tam):
    an, _ = hai
    [x] = [x for x in tam.goi("GET", "/api/tro-ly")["ds"] if x["ma"] == an.bo]
    assert set(x) == {"ma", "ten", "loai", "hinh", "mau", "nguoi", "cua_toi"} and not x["cua_toi"] and [n["ten"] for n in x["nguoi"]] == ["An tách"]
    binh = hai[1]["người thường"].goi("GET", "/api/tro-ly")
    assert an.bo not in str(binh["ds"]) + str(binh["rac"])


@pytest.mark.parametrize("duong", [r.path for r in _cac(app.routes) if isinstance(r, APIWebSocketRoute)])
def test_o_cam_tieng_noi_va_dong_lenh_cung_chan(hai, dia_chi, duong):
    an, ngoai = hai
    for k in ngoai.values():
        r = httpx.get(dia_chi + dia(duong), params={"bo_nao": an.bo}, headers={"Connection": "Upgrade", "Upgrade": "websocket", "Sec-WebSocket-Version": "13", "Sec-WebSocket-Key": "dGhlIHNhbXBsZSBub25jZQ==",
                      "Cookie": "; ".join(f"{t}={v}" for t, v in k.http.cookies.items())})
        assert r.status_code == 403


def test_nguoi_ngoai_khong_nhap_xuat_duoc(hai):
    an, ngoai = hai
    assert ngoai["người thường"].http.post("/api/tro-ly/nhap", files={"tep": ("a.zip", io.BytesIO(b"x"))}).status_code == 403
    assert an.http.get(f"/api/tro-ly/{an.bo}/xuat").status_code == 200
    assert kho.mot("", "SELECT count(*) n FROM vai WHERE bo_nao=?", an.bo)["n"] == 1
