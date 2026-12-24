"""Rà bộ công cụ: chỉ đúng cái trùng, mơ hồ, lâu không dùng; giấu thì Zero không còn thấy và hiện lại được; mô tả riêng sống qua lần liệt kê sau."""
import json
import time

import mcp.types as mt
import pytest

from zero import ket_noi, kho
from zero.mang import ky_nang as kn

CU = "2026-01-01T00:00:00+07:00"


@pytest.fixture
def k(tam):
    tam.http.headers["x-bo-nao"] = tam.bo = tam.goi("POST", "/api/bo-nao", ten=f"Rà {time.monotonic_ns()}")["ma"]
    yield tam
    tam.http.headers.pop("x-bo-nao")


def app(k, ten: str, cong_cu: dict, luc: str = CU, goi_luc: str = "", dich_vu: str = "") -> str:
    ma = kho.ma_moi()
    kho.them(k.bo, "ket_noi", ma=ma, ten=ten, kieu="http", dia_chi=f"https://{ma}.vn/mcp", dong_lenh=json.dumps({"truyen": "http", "url": f"https://{ma}.vn/mcp"}), trang_thai="tot", luc=luc, goi_luc=goi_luc, dich_vu=dich_vu)
    ket_noi.luu_cong_cu(k.bo, ma, [mt.Tool(name=t, description=m, inputSchema={"type": "object"}) for t, m in cong_cu.items()])
    return ma


def ra(k) -> list[tuple]:
    return [(d["loai"], d["nut"], d.get("ten"), d["chu"]) for d in k.goi("GET", "/api/bo-cong-cu")["dong"]]


def test_chi_dung_cho_can_gon(k):
    gio = kho.bay_gio()
    a = app(k, "Kho A", {"list_orders": "Liệt kê đơn hàng theo ngày, trạng thái.", "get_stock": "Tồn kho từng mặt hàng ở chi nhánh."}, goi_luc=gio)
    app(k, "Kho B", {"list_orders": "Liệt kê đơn hàng theo ngày, trạng thái.", "xem_bao_cao": "xem báo cáo"}, goi_luc=gio)
    app(k, "Bỏ quên", {"tra_thoi_tiet": "Thời tiết một tỉnh trong bảy ngày tới."})
    app(k, "Mới nối", {"tra_tu_dien": "Nghĩa của một từ tiếng Anh, có ví dụ."}, luc=gio)
    app(k, "Kho A chi nhánh hai", {"get_stock": "Tồn kho từng mặt hàng ở chi nhánh."}, goi_luc=gio, dich_vu="kho")
    kho.sua(k.bo, "ket_noi", a, dich_vu="kho")
    ds = ra(k)
    assert [d[:3] for d in ds] == [("lau", "tat", None), ("trung", "giau", ["list_orders"]), ("mo_ho", "mo_ta", ["xem_bao_cao"])] and "Bỏ quên" in ds[0][3]
    assert k.goi("GET", "/api/bo-cong-cu")["dong"][1]["ten_nut"] in ("Kho A", "Kho B")
    d = k.goi("GET", "/api/bo-cong-cu")
    assert d["tong"] == sum(c["chu"] for c in d["chu"]) > 3000 and any(c["ten"].startswith("Kho A (2") for c in d["chu"])


def test_ung_dung_nhieu_cong_cu_thi_giau_cai_chua_dung(k):
    a = app(k, "Bán hàng", {f"lay_so_{i}": f"Lấy số liệu loại {i} của cửa hàng theo ngày." for i in range(14)}, goi_luc=kho.bay_gio())
    ht, tin = k.gui("x")
    k.nghe(tin)
    kho.sua(k.bo, "tin", tin, cac_buoc=json.dumps([{"ten": "mcp__ban-hang__lay_so_3", "tham_so": {}, "trang_thai": "xong"}]))
    d = next(x for x in k.goi("GET", "/api/bo-cong-cu")["dong"] if x["nut"] == "giau")
    assert "chỉ dùng 1" in d["chu"] and len(d["ten"]) == 13 and "lay_so_3" not in d["ten"]
    k.goi("POST", "/api/bo-cong-cu/giau", ung_dung=a, ten=d["ten"], giau=True)
    assert "): lay_so_3\n" in ket_noi.dong_loi_dan(k.bo) + "\n" and [t.name for t in ket_noi.cong_cu_da_luu(k.bo, a)] == ["lay_so_3"]
    ket_noi.luu_cong_cu(k.bo, a, [mt.Tool(name=f"lay_so_{i}", description="Mô tả của hãng, dài hơn hai mươi lăm chữ", inputSchema={"type": "object"}) for i in range(14)])  # hãng liệt kê lại thì vẫn giấu
    r = k.goi("GET", "/api/bo-cong-cu")
    assert len(r["giau"][0]["ten"]) == 13 and not r["dong"]
    k.goi("POST", "/api/bo-cong-cu/giau", ung_dung=a, ten=["lay_so_3"], giau=True, ma=400)
    k.goi("POST", "/api/bo-cong-cu/giau", ung_dung=a, ten=d["ten"], giau=False)
    assert len(ket_noi.cong_cu_da_luu(k.bo, a)) == 14


def test_zero_viet_lai_mo_ta_nguoi_nhan_moi_doi(k):
    a = app(k, "Lịch", {"run": "run"}, goi_luc=kho.bay_gio())
    moi = k.goi("POST", "/api/bo-cong-cu/mo-ta", ung_dung=a, ten="run")["mo_ta"]
    assert moi.startswith("Dùng khi") and ket_noi.cong_cu_da_luu(k.bo, a)[0].description == "run"
    k.goi("PATCH", "/api/bo-cong-cu/mo-ta", ung_dung=a, ten="run", mo_ta=moi)
    ket_noi.luu_cong_cu(k.bo, a, [mt.Tool(name="run", description="run", inputSchema={"type": "object"})])
    assert ket_noi.cong_cu_da_luu(k.bo, a)[0].description == moi and not ra(k)


def test_ky_nang_trung_va_bo_quen(k):
    n = k.goi("GET", "/api/toi")["nguoi"]["ma"]
    for ten, khi in (("Báo cáo tuần", "Khi nhờ tổng kết thu chi một tuần của tiệm"), ("Báo cáo thu chi", "Khi nhờ tổng kết báo cáo thu chi tuần của tiệm"), ("Dịch thư", "Khi nhờ dịch thư khách nước ngoài sang tiếng Việt")):
        kn.tao(k.bo, n, ten, khi, "Bài")
    kho.sua(k.bo, "ky_nang", "dich-thu", luc=CU)
    assert [(d[0], d[1]) for d in ra(k)] == [("lau", "tat"), ("trung", "tat")]


def test_chi_chu(nhi):
    nhi.goi("GET", "/api/bo-cong-cu", ma=403)
