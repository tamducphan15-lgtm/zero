"""Dự án: cuộc trong đó tự có hướng dẫn, tài liệu, điều đã dặn riêng; ai được mời thì thấy, ai không thì không; bỏ dự án không mất cuộc nào."""
import json

import pytest

from test_cong_su import lan, nao  # noqa: F401
from zero import chu_tg, kho
from zero.mang import cong_su

D = "/api/du-an"


@pytest.fixture
def da(tam, nao):  # noqa: F811
    goc = kho.thu_muc_tep(nao) / "Quán mới"
    goc.mkdir(exist_ok=True)
    (goc / "mat-bang.md").write_text("Mặt bằng Trần Phú giá thuê mười tám triệu, đặt cọc ba tháng.", "utf-8")
    return tam.goi("POST", D, ten="Mở quán", huong_dan="Luôn tính bằng triệu đồng.", thu_muc="Quán mới")["ma"]


def cuoc(k, da: str) -> str:
    return k.goi("POST", f"{D}/{da}/cuoc")["ma"]


def test_cuoc_trong_du_an_co_san_huong_dan_tai_lieu_va_dieu_da_dan(tam, da):
    ht = cuoc(tam, da)
    chu = tam.hoi("loi dan", ht)["chu"]
    assert "## Dự án Mở quán" in chu and "Luôn tính bằng triệu đồng." in chu and "thư mục Quán mới/" in chu
    chu = tam.hoi("Mặt bằng Trần Phú đặt cọc mấy tháng?\nvao", ht)["chu"]
    assert "Từ tài liệu riêng của dự án này" in chu and "đặt cọc ba tháng" in chu
    ngoai = tam.goi("POST", "/api/hoi-thoai")["ma"]
    assert "Mở quán" not in tam.hoi("loi dan", ngoai)["chu"] and "tài liệu riêng của dự án" not in tam.hoi("Mặt bằng Trần Phú đặt cọc mấy tháng?\nvao", ngoai)["chu"]
    # sửa câu trả lời trong dự án thì chỉ dự án nhớ
    t = tam.hoi("Tổng vốn?", ht)
    r = tam.goi("POST", f"/api/tin/{t['ma']}/sua", dung_la="Vốn phải kể cả tiền cọc")
    tam.nghe(r["tin_zero"]["ma"])
    assert "Vốn phải kể cả tiền cọc" in tam.hoi("loi dan", ht)["chu"] and "Vốn phải kể cả tiền cọc" not in tam.hoi("loi dan", ngoai)["chu"]
    assert [b["dung_la"] for b in tam.goi("GET", f"{D}/{da}/rieng")["bai_hoc"]] == ["Vốn phải kể cả tiền cọc"]


def test_moi_ai_thi_nguoi_do_thay_het_nguoi_khac_khong_thay(tam, lan, nhi, da):  # noqa: F811
    ht = cuoc(tam, da)
    tam.hoi("Chuyện của quán", ht)
    kin = [("GET", f"{D}/{da}"), ("GET", f"{D}/{da}/cuoc"), ("GET", f"{D}/{da}/rieng"), ("GET", f"/api/hoi-thoai/{ht}"), ("POST", f"{D}/{da}/cuoc")]
    for k in (lan, nhi):
        assert all(k.http.request(c, d, json={}).status_code == 404 for c, d in kin)
    ma_lan = next(n["ma"] for n in tam.goi("GET", D)["nguoi"] if n["ten"] == "Lan")
    tam.goi("PATCH", f"{D}/{da}", nguoi=[ma_lan])
    assert lan.goi("GET", D)["ds"][0]["ten"] == "Mở quán"
    c, = [c for c in lan.goi("GET", f"{D}/{da}/cuoc") if c["ma"] == ht]
    assert c["nguoi"] == "Tâm" and c["chua_doc"]
    lan.hoi("Lan hỏi thêm", ht)
    tin = tam.goi("GET", f"/api/hoi-thoai/{ht}")["tin"]
    assert tin[2]["nguoi"] == "Lan"
    assert ht not in {c["ma"] for c in lan.goi("GET", "/api/hoi-thoai")}  # danh sách riêng của Lan thì không lẫn
    assert "của người khác" in lan.goi("DELETE", f"/api/hoi-thoai/{ht}", ma=403)["loi"] and "người lập dự án" in lan.goi("PATCH", f"{D}/{da}", ma=403, ten="x")["loi"]
    # nhiều người đọc chung thì không mang trí nhớ riêng của ai vào
    tam.goi("POST", "/api/tri-nho", loai="ban_than", chu="Tâm bị đau dạ dày")
    chu = tam.hoi("loi dan", ht)["chu"]
    assert "đau dạ dày" not in chu and "Người trong dự án: Tâm, Lan" in chu
    tam.goi("PATCH", f"{D}/{da}", nguoi=[])
    assert lan.http.get(f"/api/hoi-thoai/{ht}").status_code == 404


def test_chuyen_cuoc_vao_ra_va_bo_du_an_khong_mat_cuoc(tam, nao, da):  # noqa: F811
    ht, tin = tam.gui("cuộc có trước")
    tam.nghe(tin)
    tam.goi("POST", f"{D}/chuyen", cuoc=ht, du_an=da)
    assert next(c for c in tam.goi("GET", "/api/hoi-thoai") if c["ma"] == ht)["ten_du_an"] == "Mở quán"
    assert tam.goi("GET", f"/api/hoi-thoai/{ht}")["du_an"]["ma"] == da
    tam.goi("DELETE", f"{D}/{da}")
    assert next(c for c in tam.goi("GET", "/api/hoi-thoai") if c["ma"] == ht)["ten_du_an"] == "" and "## Dự án" not in tam.hoi("loi dan", ht)["chu"]
    tam.goi("POST", f"{D}/{da}/lay-lai")
    assert ht in {c["ma"] for c in tam.goi("GET", f"{D}/{da}/cuoc")}
    tam.goi("POST", f"{D}/chuyen", cuoc=ht, du_an="")
    assert ht not in {c["ma"] for c in tam.goi("GET", f"{D}/{da}/cuoc")}


def test_chuyen_gia_mac_dinh_tra_loi_cuoc_moi_va_van_goi_duoc_nguoi_khac(tam, nao, da):  # noqa: F811
    kt = cong_su.them(nao, "Kế toán dự án", "Xem sổ.", "Ghi rõ kỳ tính.")
    cong_su.them(nao, "Viết bài dự án", "Viết bài.", "Câu ngắn.")
    tam.goi("PATCH", f"{D}/{da}", chuyen_gia=kt)
    t = tam.hoi('zero theo_chuyen_gia {"chuyen_gia": "Viết bài dự án"}', cuoc(tam, da))
    assert t["ai"]["ten"] == "Kế toán dự án" and "Câu ngắn." in t["chu"]


def test_bieu_do_va_bieu_mau_len_telegram_thanh_chu_doc_duoc():
    do = json.dumps({"tieu_de": "Doanh thu", "don_vi": "đ", "nhan": ["T1", "T2"], "chuoi": [{"ten": "A", "so": [1200000, 90]}]}, ensure_ascii=False)
    assert chu_tg.html(f"```bieu-do\n{do}\n```") == "<b>Doanh thu</b>\n• T1: 1.200.000 đ\n• T2: 90 đ"
    mau = json.dumps({"tieu_de": "Cần biết", "o": [{"ten": "Cỡ", "chon": ["S", "M"]}, {"ten": "Ngày"}]}, ensure_ascii=False)
    assert "• Cỡ (S, M)\n• Ngày" in chu_tg.html(f"```bieu-mau\n{mau}\n```")
    assert chu_tg.html("```bieu-do\nhỏng\n```") == "<pre>hỏng</pre>"
