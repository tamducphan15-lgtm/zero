"""Khung cắm: thả một tệp vào zero/mang là có bảng, đường web, công cụ, lời dẫn; bản nâng cấp sau chỉ chạy bước mới."""
import types

import mcp.types as mt

from zero import kho, kiem, mang, mcp_zero, quyen


def _cai(monkeypatch, **co):
    m = types.ModuleType("thu")
    m.__dict__.update(co)
    monkeypatch.setattr(mang, "tat_ca", lambda: {"thu": m})
    for f in (mang.cong_cu, mang.nhan, mang.ghi):
        f.cache_clear()
    return m


def test_bang_nang_dan_khong_chay_lai_buoc_cu(tmp_path, monkeypatch):
    cu = kho.goc
    try:
        m = _cai(monkeypatch, BANG=["CREATE TABLE thu_a(x)"])
        kho.dat_goc(tmp_path)
        kho.them("aa", "thu_a", x=1)
        m.BANG.append("ALTER TABLE thu_a ADD COLUMN y DEFAULT 5")
        kho.dong()
        assert kho.mot("aa", "SELECT * FROM thu_a") == {"x": 1, "y": 5}
    finally:
        kho.dat_goc(cu)


async def _chay(ten):
    return await mcp_zero._goi(None, ten, {"gi": "ổ"})


def test_cong_cu_co_nhan_va_tinh_la_ghi(monkeypatch):
    import asyncio
    _cai(monkeypatch, CONG_CU=[mt.Tool(name="lam_o", inputSchema={})], goi=lambda l, ten, a: f"đã {a['gi']}", NHAN={"lam_o": ("Làm", "gi")}, GHI={"lam_o"})
    assert asyncio.run(_chay("lam_o")) == "đã ổ"
    assert quyen.nhan_buoc("", "mcp__zero__lam_o", {"gi": "ổ"}) == "Làm: ổ"
    assert kiem.la_ghi({"ten": "mcp__zero__lam_o", "tham_so": {}})


def test_mot_mang_hong_khong_chan_mang_khac(monkeypatch):
    def hong(*_):
        raise RuntimeError
    _cai(monkeypatch, loi_dan=hong)
    assert mang.loi_dan("", {}) == ""


def test_khong_hai_mang_khai_cung_mot_duong():
    """Trùng thì đường khai trước che mất đường sau, trang kia hỏng mà không ai báo."""
    duong = [(c, r.path) for _, m in mang.gop("router") for r in m.routes for c in getattr(r, "methods", None) or ()]
    assert len(duong) > 50 and [d for d in set(duong) if duong.count(d) > 1] == []
