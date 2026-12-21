"""Lát 1.10, phiên 1.10d: khoá cho AI ngoài (phiếu 1.10, bước 6; mã 30.14).

- Khoá gắn một người, một bộ não, một hạn, một phạm vi; trên đĩa chỉ có bản băm.
- Khoá đi qua cửa vào của lõi (cửa `khoa_ai`): Sổ người nói khoá là của ai, người đó còn vai ở bộ não đó không.
- Phạm vi lạ, phạm vi không khớp đường, đường không khai cho khoá, khoá quá hạn, khoá đã thu hồi, khoá bị sửa một chữ,
  yêu cầu nhắc bộ não khác: từ chối. Khoá không tạo được khoá khác, không bao giờ là tại máy.
Mọi dữ liệu ở `tmp_path`; tên người, mã phiên, chìa đều bịa."""

import re

import pytest

from dung.phu import bai
from kiem_thu.p01.khung.test_cua_vao import CHIA, goi, ma_phien, tg  # noqa: F401 - `tg` là đồ dùng của bài
from kiem_thu.p01.nguoi.conftest import T0, tai_may

NGAY = 86400 * 1000
PHAN_AI = '''from starlette.requests import Request
from may_chu.khung.khai import Duong
from may_chu.khung.ung_dung import luot_cua


async def doc(request: Request):
    ng = luot_cua(request).nguoi()
    return {"nguoi": ng.nguoi, "cap": ng.cap, "bo_nao": ng.bo_nao, "cua": ng.cua, "tai_may": ng.tai_may}


DUONG = [Duong("GET", "/ai/chat", doc, ai_duoc_vao="da_dang_nhap", khoa_ai=("chat", "toan_quyen")),
         Duong("GET", "/ai/dong-bo", doc, ai_duoc_vao="da_dang_nhap", khoa_ai="dong_bo"),
         Duong("GET", "/ai/chi-chu", doc, ai_duoc_vao="chu", khoa_ai=("chat", "toan_quyen"))]
'''


def _mang(khoa: str) -> dict:
    return {"Authorization": f"Bearer {khoa}"}


def _banh_tai_may(k) -> dict:
    """Bánh phiên của Chủ kèm dấu tại máy, lấy đúng lối thật: xin mã bằng lời chứng của chìa rồi đổi mã."""
    from loi.may_chu.mo_tai_may import TEN_DAU, chung
    from may_chu.khung.ung_dung import TEN_PHIEN

    ma = goi(k, "POST", "/tai-may/xin-ma", cong="tai_may", json={"luc": k.gio, "chung": chung(CHIA, k.gio)}).json()["ma"]
    dau_tm = goi(k, "POST", "/tai-may/doi-ma", cong="tai_may", json={"ma": ma}).cookies[TEN_DAU]
    return {"Cookie": f"{TEN_PHIEN}={ma_phien('chu')}; {TEN_DAU}={dau_tm}"}


@bai("T1.2", lat="1.10", ma=["30.14"], cau=[4, 11], nguyen_ly=["P6", "C8.4"])
def test_khoa_cho_ai_ngoai_gan_nguoi_bo_nao_han_pham_vi_va_di_qua_cua_vao_cua_loi(tg, tmp_path):  # noqa: F811
    (tmp_path / "duong" / "ai").mkdir(parents=True)
    (tmp_path / "duong" / "ai" / "duong.py").write_text(PHAN_AI, encoding="utf-8")
    k = tg.dung()
    b = k.so.tao_bo_nao(k.nc_chu(), "Bộ não B", T0)
    ql = k.them("ql", "quan_ly")
    banh = _banh_tai_may(k)

    def nc_chu():
        return k.so.nhan_dien("web", tai_may(ma_phien("chu"), bo_nao_chon=k.a), T0)

    def tao(o=None, **than):
        return goi(k, "POST", "/khoa-ai", cong="tai_may", headers=banh, bo_nao=o or k.a, json=than)

    def dung(khoa, duong="/ai/chat", cong="ngoai", **kw):
        return goi(k, "GET", duong, cong=cong, headers=_mang(khoa), **kw)

    # ---- Chủ ngồi tại máy tạo khoá cho chính mình: chuỗi thô hiện đúng một lần, trên đĩa chỉ có bản băm ----
    tl = tao(pham_vi="chat")
    assert tl.status_code == 200 and tl.headers["cache-control"] == "no-store", tl.text
    d = tl.json()
    khoa = d["khoa"]
    assert re.fullmatch(rf"zk1\.chat\.{k.a}\.\d+\.[A-Za-z0-9_-]{{43}}", khoa)
    assert (d["nguoi"], d["bo_nao"], d["pham_vi"], d["het_han"]) == (k.chu, k.a, "chat", k.gio + 90 * NGAY)
    duoi = khoa.rsplit(".", 1)[1].encode()
    for tep in k.may.goc.rglob("*"):
        assert not tep.is_file() or duoi not in tep.read_bytes(), f"chuỗi thô của khoá nằm trong {tep.name}"
    # ---- khoá vào được: đúng người, đúng bộ não, cửa khoa_ai, không bao giờ là tại máy, ở cả hai cổng ----
    for cong in ("ngoai", "tai_may"):
        for duong in ("/vao/toi", "/ai/chat", "/ai/chi-chu"):
            tl = dung(khoa, duong, cong)
            assert tl.status_code == 200 and tl.json() == {
                "nguoi": k.chu, "cap": "chu", "bo_nao": k.a, "cua": "khoa_ai", "tai_may": False}, (cong, duong)
    # ---- phạm vi không khớp đường, đường không khai cho khoá: từ chối; khoá không tạo được khoá khác ----
    assert dung(khoa, "/ai/dong-bo").status_code == 403, "khoá phạm vi chat không vào đường chỉ cho dong_bo"
    assert dung(khoa, "/thu/ghi-chu").status_code == 403, "đường không khai khoa_ai thì không khoá nào vào được"
    so_cua = lambda: len(k.so._kho.nd.execute("SELECT 1 FROM cua_vao WHERE loai = 'khoa_ai'").fetchall())  # noqa: E731
    co = so_cua()
    assert goi(k, "POST", "/khoa-ai", cong="tai_may", headers=_mang(khoa), json={"pham_vi": "chat"}).status_code == 403
    assert goi(k, "POST", "/khoa-ai", cong="tai_may", headers={**banh, **_mang(khoa)}, bo_nao=k.a,
               json={"pham_vi": "chat"}).status_code == 403, "kèm cả phiên của Chủ: đã mang khoá thì chỉ xét khoá"
    assert so_cua() == co
    # ---- khoá chỉ ở bộ não của nó: nhắc bộ não khác ở đâu cũng bị từ chối; sửa một chữ của khoá là thành khoá lạ ----
    assert dung(khoa, f"/ai/chat?bo_nao={b}").status_code == 403
    assert dung(khoa, bo_nao=b).status_code == 403
    assert dung(khoa, f"/ai/chat?bo_nao={k.a}").status_code == 200
    het = khoa.split(".")[3]
    for sua in (khoa.replace(k.a, b), khoa.replace(".chat.", ".toan_quyen."), khoa.replace(het, str(int(het) + NGAY)),
                khoa[:-1] + ("A" if khoa[-1] != "A" else "B"), khoa.upper(), "zk1." + khoa, khoa + " x", "", "zk1"):
        assert dung(sua).status_code == 403, sua[:20]
    assert goi(k, "GET", "/ai/chat", headers={"Authorization": f"Basic {khoa}"}).status_code == 403
    # ---- phạm vi lạ thì từ chối: lúc tạo, và cả khi một khoá mang phạm vi lạ đã nằm trong sổ ----
    for than in ({"pham_vi": "quan_tri"}, {}, {"pham_vi": ["chat"]}, {"pham_vi": "chat", "han_ngay": 0},
                 {"pham_vi": "chat", "han_ngay": 9999}, {"pham_vi": "chat", "han_ngay": "x"},
                 {"pham_vi": "chat", "han_ngay": True}):
        tl = tao(**than)
        assert tl.status_code == 400 and "khoa" not in tl.json(), than
    assert so_cua() == co
    khoa_la = f"zk1.quan_tri.{k.a}.{k.gio + 30 * NGAY}.{'y' * 43}"
    k.so.them_cua_vao(nc_chu(), k.chu, "khoa_ai", khoa_la, T0)
    assert dung(khoa_la).status_code == 403 and dung(khoa_la, "/vao/toi").status_code == 403
    # ---- khoá cho người khác: quyền của khoá là quyền của người đó (C8.4), khoá người là khoá mất ngay ----
    tl = tao(pham_vi="toan_quyen", nguoi=ql)
    assert tl.status_code == 200, tl.text
    khoa_ql = tl.json()["khoa"]
    assert dung(khoa_ql).json() == {"nguoi": ql, "cap": "quan_ly", "bo_nao": k.a, "cua": "khoa_ai", "tai_may": False}
    assert dung(khoa_ql, "/ai/chi-chu").status_code == 403, "khoá của Quản lý không vào đường chỉ cho Chủ"
    tl = tao(b, pham_vi="chat", nguoi=ql)  # bộ não B: Quản lý này không có vai ở đó
    assert tl.status_code != 200 or dung(tl.json()["khoa"]).status_code == 403
    assert tao(pham_vi="chat", nguoi="nguoi_khong_co").status_code in (400, 403)
    k.so.khoa_nguoi(nc_chu(), ql, T0)
    assert dung(khoa_ql).status_code == 403, "người bị khoá thì khoá của họ mất ngay ở lượt kế"
    # ---- hạn: quá hạn thì từ chối, khoá còn hạn vẫn chạy ----
    ngan = tao(pham_vi="chat", han_ngay=1).json()
    assert ngan["het_han"] == k.gio + NGAY and dung(ngan["khoa"]).status_code == 200
    k.gio += NGAY + 1
    assert dung(ngan["khoa"]).status_code == 403, "khoá quá hạn"
    assert dung(khoa).status_code == 200
    # ---- thu hồi: mất ngay; người khác Chủ không thu hồi được ----
    assert goi(k, "DELETE", f"/khoa-ai/{d['ma']}", headers=_mang(khoa)).status_code == 403
    assert goi(k, "DELETE", "/khoa-ai/cua_vao_khong_co", cong="tai_may", headers=banh, bo_nao=k.a).status_code == 403
    assert dung(khoa).status_code == 200
    tl = goi(k, "DELETE", f"/khoa-ai/{d['ma']}", cong="tai_may", headers=banh, bo_nao=k.a)
    assert tl.status_code == 200 and tl.json() == {"thu_hoi": True}
    assert dung(khoa).status_code == 403 and dung(khoa, "/vao/toi").status_code == 403


@bai("T1.9", lat="1.10", ma=["30.14"], cau=[], nguyen_ly=["P8"])
@pytest.mark.parametrize("kw", [
    dict(ai_duoc_vao="da_dang_nhap", khoa_ai="quan_tri"),
    dict(ai_duoc_vao="da_dang_nhap", khoa_ai=("chat", "la")),
    dict(ai_duoc_vao="da_dang_nhap", khoa_ai=["chat"]),
    dict(ai_duoc_vao="da_dang_nhap", khoa_ai=None),
    dict(ai_duoc_vao="ai_cung_duoc", khoa_ai="chat"),
    dict(ai_duoc_vao="tai_may", khoa_ai="chat"),
    dict(ai_duoc_vao=("tai_may", "chu"), khoa_ai="chat"),
])
def test_duong_khai_pham_vi_khoa_ai_la_hay_vo_nghia_thi_bang_khai_bi_tu_choi(kw):
    from may_chu.khung.khai import Duong, ThieuKhai, xet_bang

    async def ham():
        return {}

    dung = xet_bang("thu", "duong.py", [Duong("GET", "/x", ham, ai_duoc_vao="da_dang_nhap", khoa_ai="chat"),
                                        Duong("GET", "/y", ham, ai_duoc_vao="chu")])
    assert (dung[0].khoa_ai, dung[1].khoa_ai) == (("chat",), ()), "không khai khoa_ai thì không khoá nào vào được"
    with pytest.raises(ThieuKhai):
        xet_bang("thu", "duong.py", [Duong("GET", "/x", ham, **kw)])
