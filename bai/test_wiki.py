"""Wiki: đưa tài liệu vào thì có trang ghi rõ nguồn, hỏi lại thì tìm ra và dẫn đúng; tệp là tệp .md thật nên sửa từ ngoài cũng thấy ngay."""
import json
import os
import time
import unicodedata

import pytest

from zero import ghi_chu, kho
from zero.mang import wiki

DOI_TRA = "CHÍNH SÁCH ĐỔI TRẢ\nKhách được đổi hàng trong vòng 7 ngày kể từ ngày nhận.\nPhí đổi mỗi lần là 30.000 đồng.\nHàng giảm giá trên 50% không được đổi.\nCửa hàng nhận đổi ở mọi chi nhánh."


@pytest.fixture
def ba(tam, vao):
    """Mỗi bài một người mới, bộ não trống."""
    ten = f"Ba {kho.ma_moi()}"
    tam.goi("POST", "/api/nguoi", ten=ten, mat_khau="mat khau", ten_bo_nao="Nhà Ba")
    k = vao(ten)
    toi = k.goi("GET", "/api/toi")
    k.ma, k.bo, k.ten, k.goc = toi["nguoi"]["ma"], toi["bo_nao"][0]["ma"], ten, kho.thu_muc_tep(toi["bo_nao"][0]["ma"])
    return k


def viet(k, duong: str, chu: str) -> None:
    """Một tệp xuất hiện hay đổi từ bên ngoài, như Obsidian vừa lưu."""
    p = k.goc / duong
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(chu, "utf-8")
    ghi_chu._soat_luc.pop(k.bo, None)  # như đã qua hai giây


def y(chu: str, trich: str = "", **d) -> dict:
    return {"chu": chu, "trich": trich or chu, **d}


def ghi(k, ten: str, *cac_y, nguon="cs.txt", loai="quy_dinh", **d) -> dict:
    return k.hoi("zero ghi_wiki " + json.dumps({"ten": ten, "loai": loai, "y": cac_y, "nguon": nguon, **d}, ensure_ascii=False))


def trang(k, ten: str) -> dict:
    return k.goi("GET", f"/api/wiki/trang?ten={ten}")


def tim(k, cau: str, **d) -> str:
    return k.hoi("zero tim_wiki " + json.dumps({"cau": cau, **d}, ensure_ascii=False))["chu"]


def bam(k, **d) -> dict:
    r = k.http.post("/api/wiki/xu-ly", json=d)
    assert r.status_code == 200, r.text
    return r.json()


def hoan_tac(k, ma: str) -> int:
    return k.http.post("/api/wiki/hoan-tac", json={"ma": ma}).status_code


@pytest.fixture
def co_trang(ba):
    viet(ba, "cs.txt", DOI_TRA)
    ba.tin = ghi(ba, "Đổi trả", y("Khách được đổi hàng trong 7 ngày", "đổi hàng trong vòng 7 ngày kể từ ngày nhận"), y("Phí đổi 30.000 đồng một lần", "Phí đổi mỗi lần là 30.000 đồng"), ten_goi_khac=["hoàn hàng"], lien_quan=["Bảo hành"])
    return ba


# ---------- chắt ----------
def test_dua_vao_wiki_thi_co_trang_md_kem_nguon_va_han_xem_lai(co_trang):
    k = co_trang
    assert "Đã tạo trang [[Đổi trả]]: thêm 2 ý" in k.tin["chu"] and k.tin["buoc"][0]["nhan"] == "Ghi vào Wiki: Đổi trả"
    tep = (k.goc / "Wiki/Đổi trả.md").read_text("utf-8")
    assert tep.startswith("---\naliases: [hoàn hàng]\nngay: 20") and "\nxem_lai: 20" in tep and "- Khách được đổi hàng trong 7 ngày [^1]\n- Phí đổi 30.000 đồng một lần [^2]\n" in tep
    t = trang(k, "hoan hang")  # tên gọi khác, gõ không dấu
    assert t["ten"] == "Đổi trả" and t["nguon"][0] == {"so": 1, "ten": "cs.txt", "tep": "cs.txt", "trich": "đổi hàng trong vòng 7 ngày kể từ ngày nhận", "ghi": f"ngày {time.strftime('%d/%m/%Y')}", "con": True}
    assert t["thieu"] == ["Bảo hành"] and k.goi("GET", f"/api/wiki/cua-tin?tin={k.tin['ma']}") == {"trang": [{"duong": "Wiki/Đổi trả.md", "ten": "Đổi trả", "moi": True}], "dang": False}


@pytest.mark.parametrize("cac_y, vi", [
    ([y("Đổi trong 14 ngày", "đổi hàng trong vòng 14 ngày")], "không có nguyên văn"),
    ([y("Đổi trong 10 ngày", "đổi hàng trong vòng 7 ngày")], "số 10 không có"),
])
def test_doan_trich_khong_co_that_hay_sai_so_thi_khong_vao_wiki(ba, cac_y, vi):
    viet(ba, "cs.txt", DOI_TRA)
    t = ghi(ba, "Đổi trả", *cac_y)
    assert "CHƯA ghi" in t["chu"] and vi in t["chu"] and t["buoc"][0]["trang_thai"] == "loi" and not (ba.goc / "Wiki").exists()


def test_ngay_cua_tai_lieu_chi_can_co_trong_tai_lieu(ba):
    viet(ba, "bb.txt", "Biên bản ngày 05/12/2026\nGiá túi canvas 92.000 đồng.")
    assert "CHƯA ghi" in ghi(ba, "Giá xưởng", y("Biên bản 06/12/2026: túi canvas 92.000 đồng", "túi canvas 92.000 đồng"), nguon="bb.txt")["chu"]
    assert "Đã tạo" in ghi(ba, "Giá xưởng", y("Biên bản 05/12/2026: túi canvas 92.000 đồng", "túi canvas 92.000 đồng"), nguon="bb.txt")["chu"]


def test_nguon_phai_co_that_va_nam_trong_bo_nao(ba, tam):
    assert "không có tệp nguồn" in ghi(ba, "X", y("Một hai ba"), nguon="../../he_thong.db")["chu"]
    assert "chưa đọc trang web" in ghi(ba, "X", y("Một hai ba"), nguon="https://vi.du/bai")["chu"]
    noi = ba.hoi('Shop mình mở cửa lúc 8 giờ sáng\nzero ghi_wiki ' + json.dumps({"ten": "Giờ mở cửa", "loai": "quy_dinh", "nguon": "người dùng", "y": [y("Shop mở cửa lúc 8 giờ sáng", "mở cửa lúc 8 giờ sáng")]}, ensure_ascii=False))
    assert "Đã tạo trang" in noi["chu"] and trang(ba, "Giờ mở cửa")["nguon"][0]["ten"] == f"Lời {ba.ten} trong trò chuyện"


def test_tai_lieu_word_va_pdf_doi_chieu_duoc_con_pdf_khong_doc_duoc_thi_noi_ro(ba):
    import docx
    d = docx.Document()
    d.add_paragraph("Túi da bảo hành 12 tháng.")
    d.save(ba.goc / "bh.docx")
    (ba.goc / "bh.pdf").write_bytes(b"%PDF-1.4 \0\1")
    assert "Đã tạo" in ghi(ba, "Bảo hành túi", y("Túi da bảo hành 12 tháng"), nguon="bh.docx")["chu"]
    assert "Đã tạo" in ghi(ba, "Thuê mặt bằng", y("Tiền thuê trả mồng 5 hằng tháng"), nguon="bh.pdf")["chu"]
    assert "máy chưa đối chiếu được" in trang(ba, "Thuê mặt bằng")["nguon"][0]["ghi"] and "máy" not in trang(ba, "Bảo hành túi")["nguon"][0]["ghi"]
    from test_tep import _pdf
    (ba.goc / "gia.pdf").write_bytes(_pdf("Bang gia", "Tui vai gia 90.000 moi cai"))
    assert "CHƯA" in ghi(ba, "Giá túi vải", y("Tui vai gia 75.000 moi cai"), nguon="gia.pdf")["chu"]
    assert "Đã tạo" in ghi(ba, "Giá túi vải", y("Tui vai gia 90.000 moi cai"), nguon="gia.pdf")["chu"] and "máy" not in trang(ba, "Giá túi vải")["nguon"][0]["ghi"]


def test_trung_chu_de_thi_gop_vao_trang_cu_khong_de_trang_moi(co_trang):
    k = co_trang
    viet(k, "moi.txt", "Quy định mới. Khách được đổi hàng trong 7 ngày. Khách mang theo hoá đơn khi đổi.")
    hai = (y("Khách được đổi hàng trong 7 ngày"), y("Khách mang theo hoá đơn khi đổi"))
    t = ghi(k, "Chính sách đổi trả", *hai, nguon="moi.txt")
    assert "Wiki đã có trang gần chủ đề này" in t["chu"] and "[[Đổi trả]]" in t["chu"]
    assert "gộp vào trang [[Đổi trả]]: thêm 1 ý, 1 ý đã có sẵn" in ghi(k, "đổi trả", *hai, nguon="moi.txt")["chu"]
    chu = trang(k, "Đổi trả")["chu"]
    assert chu.count("đổi hàng trong 7 ngày") == 1 and "7 ngày [^1] [^3]" in chu and "hoá đơn khi đổi [^4]" in chu
    assert "không thêm gì mới" in ghi(k, "Đổi trả", *hai, nguon="moi.txt")["chu"]  # đưa lại đúng tài liệu cũ
    assert len(list((k.goc / "Wiki").glob("*.md"))) == 1


def test_nguon_moi_trai_nguon_cu_thi_giu_ca_hai_roi_nguoi_chon(co_trang):
    k = co_trang
    viet(k, "2027.txt", "Từ 2027 khách được đổi hàng trong 14 ngày.")
    moi = "Khách được đổi hàng trong 14 ngày"
    t = ghi(k, "Đổi trả", y(moi, "khách được đổi hàng trong 14 ngày"), nguon="2027.txt")
    assert "giống mà khác ý đang có" in t["chu"] and "14 ngày" not in trang(k, "Đổi trả")["chu"]
    t = ghi(k, "Đổi trả", y(moi, "khách được đổi hàng trong 14 ngày", trai_voi="Khách được đổi hàng trong 7 ngày"), nguon="2027.txt")
    assert "Mâu thuẫn đã ghi vào trang" in t["chu"]
    assert "không khớp nhau. Chưa rõ bên nào đúng" in tim(k, "đổi hàng mấy ngày")
    assert "7 ngày" in ghi_kem(k, "Khách đổi hàng trong mấy ngày?") and "14 ngày" in ghi_kem(k, "Khách đổi hàng trong mấy ngày?")
    m = k.goi("GET", "/api/wiki/soat")["mau_thuan"][0]
    assert (m["cu"], m["moi"]) == ("Khách được đổi hàng trong 7 ngày", moi)
    r = bam(k, viec="chon", duong=m["duong"], so=m["so"], giu="moi")
    chu = trang(k, "Đổi trả")["chu"]
    assert "~~Khách được đổi hàng trong 7 ngày~~ (không còn đúng" in chu and "Mâu thuẫn" not in chu and k.goi("GET", "/api/wiki/soat")["mau_thuan"] == []
    assert hoan_tac(k, r["ma"]) == 200
    assert "Mâu thuẫn" in trang(k, "Đổi trả")["chu"]


def test_hoan_tac_ngay_duoi_cau_tra_loi_tru_khi_da_sua_tiep(co_trang):
    k = co_trang
    viet(k, "Wiki/Đổi trả.md", (k.goc / "Wiki/Đổi trả.md").read_text("utf-8") + "\nThêm tay")
    assert hoan_tac(k, k.tin["ma"]) == 409
    viet(k, "Wiki/Đổi trả.md", (k.goc / "Wiki/Đổi trả.md").read_text("utf-8").removesuffix("\nThêm tay"))
    assert hoan_tac(k, k.tin["ma"]) == 200
    assert not trang(k, "Đổi trả")["co"]


def test_dinh_tai_lieu_hoi_cau_thuong_thi_tu_chat_o_nen(ba):
    mot = {"ten": "Đóng gói", "loai": "quy_dinh", "y": [y("Hàng dễ vỡ bọc 3 lớp"), y("Bịa thêm một ý", "không hề có trong tài liệu")]}
    viet(ba, "gui-len/qt.txt", "Quy trình. Hàng dễ vỡ bọc 3 lớp. chắt chậm\n" + "Dòng cho đủ dài. " * 30 + "\nchắt: " + json.dumps(mot))  # chữ có dấu nằm ở dạng \\u nên câu bịa không vô tình thành chữ của tài liệu
    ma = ba.gui("noi Tệp này có 2 phần.", tep=["gui-len/qt.txt"])[1]
    tin = ba.nghe(ma)[-1]["tin"]
    assert tin["mang"]["wiki"] == {} and not (ba.goc / "Wiki").exists()  # câu trả lời đã giao, việc chắt còn đang chạy
    r = ba.goi("GET", f"/api/wiki/cua-tin?tin={ma}")
    assert [t["ten"] for t in r["trang"]] == ["Đóng gói"] and "Bịa" not in trang(ba, "Đóng gói")["chu"]
    assert "wiki" not in ba.nghe(ba.gui("noi Vẫn 2 phần.", tep=["gui-len/qt.txt"])[1])[-1]["tin"].get("mang", {})  # đã có trang lấy từ tệp này


# ---------- tìm, dẫn nguồn ----------
def test_tim_co_dau_khong_dau_va_ten_goi_khac(co_trang):
    k = co_trang
    viet(k, "Khác/Bàn ghế.md", "Bàn gỗ sồi đặt ở sảnh.")
    for cau in ("phí đổi hàng", "phi doi hang", "hoàn hàng tốn bao nhiêu"):
        assert "[[Đổi trả]] (sửa" in tim(k, cau) and "[^2] cs.txt" in tim(k, cau)
    assert "Không thấy ghi chú nào" in tim(k, "bán nhà") and "[[Đổi trả]]" in tim(k, "bán nhà")  # có dấu thì "bán" không phải "bàn"; vẫn kể tên các trang đang có
    assert "[[Bàn ghế]] (sửa" in tim(k, "ban go soi")


def test_dieu_lien_quan_ro_di_kem_cau_con_cau_thuong_thi_khong(co_trang):
    k = co_trang
    kem = lambda c: ghi_kem(k, c)
    assert "7 ngày" in kem("Khách được đổi hàng trong mấy ngày vậy?") and "7 ngày" in kem("khach doi hang trong may ngay")
    for c in ("Hôm nay trời thế nào?", "Tính 15% của 2.350.000", "Viết câu chúc sinh nhật cho khách", "Đổi 5 đô ra tiền Việt"):
        assert kem(c) == "", c


def ghi_kem(k, cau: str) -> str:
    return wiki.kem_cau(type("L", (), {"bo_nao": k.bo, "hoi": {"chu": cau}}))


def test_tra_loi_quen_dan_nguon_thi_code_dan_them(co_trang):
    k = co_trang
    cau = "Khách đổi hàng trong mấy ngày?\n"
    assert k.hoi(cau + "noi Khách được đổi hàng trong 7 ngày.")["chu"].endswith("Nguồn: [[Đổi trả]]")
    dung = k.hoi(cau + "noi Khách được đổi hàng trong 7 ngày [[Đổi trả]].")
    assert dung["chu"].count("[[") == 1 and dung["kiem"]["ket_qua"] == "dat" and not dung["kiem"]["dieu"]


# ---------- tệp thật ----------
def test_sua_xoa_tu_ngoai_thi_thay_ngay_va_xoa_chi_muc_thi_dung_lai(co_trang):
    k = co_trang
    viet(k, "Bảo hành.md", "Xem [[Đổi trả|trang đổi trả]] và ![[anh.png]]\n```\nif [[ a ]]; then\n```")
    assert [n["ten"] for n in trang(k, "Đổi trả")["nhac_toi"]] == ["Bảo hành"] and trang(k, "Đổi trả")["thieu"] == [] and trang(k, "Bảo hành")["thieu"] == []
    dau = k.goi("GET", "/api/wiki/do-thi")
    assert [c[1] for c in dau["cham"]] == ["Đổi trả", "Bảo hành"] and dau["soi"] == [[0, 1]]
    for b in ("ghi_chu", "ghi_chu_ten", "ghi_chu_noi", "ghi_chu_doan"):
        kho.ghi(k.bo, f"DELETE FROM {b}")
    ghi_chu._soat_luc.pop(k.bo)
    assert "30.000" in tim(k, "phí đổi hàng") and len(k.goi("GET", "/api/wiki/do-thi")["soi"]) == 1
    os.remove(k.goc / "Bảo hành.md")
    ghi_chu._soat_luc.pop(k.bo)
    assert trang(k, "Đổi trả")["nhac_toi"] == [] and not trang(k, "Bảo hành")["co"]


def test_do_thi_khong_doi_thi_khong_gui_lai(co_trang):
    r = co_trang.http.get("/api/wiki/do-thi")
    assert co_trang.http.get("/api/wiki/do-thi", headers={"if-none-match": r.headers["etag"]}).status_code == 304
    viet(co_trang, "Mới.md", "x")
    assert co_trang.http.get("/api/wiki/do-thi", headers={"if-none-match": r.headers["etag"]}).status_code == 200


def test_do_thi_chia_nhom_theo_thu_muc_ngay_sau_wiki_va_khong_ke_tai_lieu_cua_bot(ba):
    for duong in ("Wiki/Nguồn/Báo cáo/A.md", "Wiki/Nguồn/B.md", "Wiki/C.md", "Nguồn/D.md", "E.md", "Tài liệu/Bot/F.md"):
        viet(ba, duong, "Xem [[B]] và [[F]]")
    d = ba.goi("GET", "/api/wiki/do-thi")
    assert {c[1]: c[2] for c in d["cham"]} == {"A": "Nguồn", "B": "Nguồn", "C": "", "D": "Nguồn", "E": ""}
    ten = [c[1] for c in d["cham"]]
    assert {frozenset(ten[i] for i in s) for s in d["soi"]} == {frozenset(x + "B") for x in "ACDE"}


def test_ghi_chu_hom_nay_va_anh_theo_ten(ba):
    duong = ba.goi("POST", "/api/wiki/hom-nay")["duong"]
    assert duong == f"Ghi chú ngày/{time.strftime('%Y-%m-%d')}.md"
    assert trang(ba, duong)["chua_co_tep"] and not (ba.goc / duong).exists() and ba.goi("GET", "/api/wiki/do-thi")["cham"] == []  # mở ra xem thì chưa thành ghi chú
    ba.goi("POST", "/api/wiki/hom-nay", chu="Gọi thợ điện")
    ba.goi("POST", "/api/wiki/hom-nay", chu="Đặt thêm túi")
    dong = trang(ba, duong)["chu"].splitlines()
    assert dong[0].startswith("# ") and [d[8:] for d in dong[2:]] == ["Gọi thợ điện", "Đặt thêm túi"]
    viet(ba, "Ảnh/kho hàng.png", "x")
    assert ba.goi("GET", "/api/wiki/tep?ten=kho hàng.png") == {"duong": "Ảnh/kho hàng.png"}
    ba.goi("GET", "/api/wiki/tep?ten=khac.png", ma=404)


# ---------- soát ----------
def test_soat_liet_ke_va_nut_xu_ly_tung_cho(ba):
    dai = "Nhân viên ca tối kiểm quỹ, khoá két, tắt điện, bật camera rồi gửi ảnh chụp sổ quỹ vào nhóm quản lý trước khi ra về"
    viet(ba, "Wiki/Đóng cửa.md", f"- {dai} [^1]\n- Xem [[Kết sổ]]\n\n[^1]: [a.txt](<a.txt>), ngày 01/12/2026: \"kiểm quỹ\"\n")
    viet(ba, "Wiki/Cuối ca.md", f"---\nxem_lai: 2026-01-02\n---\n- {dai} nhé\n- Riêng ý này chỉ trang này có [^1]\n\n[^1]: [b.txt](<b.txt>), ngày 02/12/2026: \"ý này\"\n")
    s = ba.goi("GET", "/api/wiki/soat")
    assert [d["ten"] for d in s["qua_han"]] == ["Cuối ca"] and s["lien_ket_chet"][0]["ten"] == "Kết sổ" and [d["ten"] for d in s["mo_coi"]] == ["Cuối ca", "Đóng cửa"] and s["khong_nguon"] == []
    assert s["mo_coi"][0]["gan"]["ten"] == "Đóng cửa" and len(s["trung"]) == 1
    lam = lambda **d: bam(ba, **d)
    lam(viec="van_dung", duong="Wiki/Cuối ca.md")
    lam(viec="bo_lien_ket", duong="Wiki/Đóng cửa.md", den="Kết sổ")
    assert "- Xem Kết sổ" in trang(ba, "Đóng cửa")["chu"]
    lam(viec="noi", duong="Wiki/Đóng cửa.md", den="Cuối ca")
    s = ba.goi("GET", "/api/wiki/soat")
    assert not s["qua_han"] and not s["lien_ket_chet"] and not s["mo_coi"]
    r = lam(viec="gop", duong="Wiki/Cuối ca.md", den="Wiki/Đóng cửa.md")
    t = trang(ba, "Cuối ca")  # tên cũ vẫn dẫn tới đúng chỗ
    assert t["ten"] == "Đóng cửa" and "Riêng ý này chỉ trang này có [^2]" in t["chu"] and [n["tep"] for n in t["nguon"]] == ["a.txt", "b.txt"] and not (ba.goc / "Wiki/Cuối ca.md").exists()
    assert hoan_tac(ba, r["ma"]) == 200
    assert trang(ba, "Cuối ca")["ten"] == "Cuối ca" and "[^2]" not in trang(ba, "Đóng cửa")["chu"]
    lam(viec="tao", den="Kết sổ")
    assert trang(ba, "Kết sổ")["co"]


def test_ghi_chu_tu_go_khong_bi_bao_thieu_nguon_con_cua_zero_thi_xac_nhan_la_het(ba):
    viet(ba, "Wiki/Thực đơn mùa đông.md", "Ca cao nóng 35.000đ")
    viet(ba, "Wiki/Giá thuê.md", "---\nxem_lai: 2099-01-01\n---\n- Giá thuê 12 triệu\n")
    assert [d["ten"] for d in ba.goi("GET", "/api/wiki/soat")["khong_nguon"]] == ["Giá thuê"]
    ma = bam(ba, viec="xac_nhan", duong="Wiki/Giá thuê.md")["ma"]
    assert ba.goi("GET", "/api/wiki/soat")["khong_nguon"] == [] and "xác nhận" in trang(ba, "Giá thuê")["nguon"][0]["ten"]
    assert hoan_tac(ba, ma) == 200 and ba.goi("GET", "/api/wiki/soat")["khong_nguon"]


def test_ghi_chu_chua_co_thi_goi_y_ten_gan_giong_va_noi_duoc_nhac_o_dau(ba):
    viet(ba, "Wiki/Thực đơn mùa đông.md", "Thêm [[Ca cao nóng]] vào tháng 12")
    viet(ba, "Công thức/Ca cao đá.md", "x")
    viet(ba, "Công thức/Cà phê muối.md", "x")
    t = trang(ba, "Ca cao nóng")
    assert not t["co"] and [g["ten"] for g in t["nhac_o"]] == ["Thực đơn mùa đông"] and [g["ten"] for g in t["gan"]] == ["Ca cao đá"]
    assert set(ba.goi("GET", "/api/wiki/ten")) == {"Thực đơn mùa đông", "Ca cao đá", "Cà phê muối"}


# ---------- bộ não kín ----------
def test_bo_nao_khac_khong_thay_ghi_chu_cua_nhau(co_trang, nhi):
    assert "[[Đổi trả]]" not in tim(nhi, "phí đổi hàng") and not trang(nhi, "Đổi trả")["co"] and nhi.goi("GET", "/api/wiki?q=doi tra")["ds"] == []
    assert nhi.http.get(f"/api/wiki/trang?ten=Đổi trả&bo_nao={co_trang.bo}").status_code == 403
    assert nhi.http.post("/api/wiki/xu-ly", json={"viec": "van_dung", "duong": f"../../{co_trang.bo}/tep/Wiki/Đổi trả.md"}).status_code == 403


# ---------- đổi tên ghi chú ----------
def doi_ten(k, duong: str, ten: str) -> dict:
    r = k.http.post("/api/tep/doi-ten", json={"duong": duong, "ten": ten})
    assert r.status_code == 200, r.text
    return r.json()


def test_doi_ten_ghi_chu_thi_moi_lien_ket_toi_no_doi_theo_va_doi_lai_duoc(ba):
    viet(ba, "Wiki/Trà đào.md", "---\ntags: [món]\n---\n# Trà đào\n\nPha 5 phút. Xem [[Trà đào#Giá]].")
    thuc_don = "Bán [[Trà đào]], ![[trà đào|món mới]], [[Wiki/Trà đào.md#Giá|giá]], [[tra dao]] và [cách pha](<Wiki/Trà đào.md>).\n\n`[[Trà đào]]` là cách viết.\n\n[^1]: Sổ tay: \"theo [[Trà đào]]\"\n"
    viet(ba, "Thực đơn Tết.md", thuc_don)
    viet(ba, "Sổ/Khác.md", "[[Trà đào cũ]] và [pha](../Wiki/Tr%C3%A0%20%C4%91%C3%A0o.md#Giá)")
    r = doi_ten(ba, "Wiki/Trà đào.md", "Trà đào cam sả")  # bôi cả ô rồi gõ lại nên mất đuôi
    assert r == {"duong": "Wiki/Trà đào cam sả.md", "lien_ket": 7, "o": ["Trà đào cam sả", "Khác", "Thực đơn Tết"], "sot": []}
    assert (ba.goc / r["duong"]).read_text("utf-8") == "---\ntags: [món]\n---\n# Trà đào cam sả\n\nPha 5 phút. Xem [[Trà đào cam sả#Giá]]."
    assert (ba.goc / "Thực đơn Tết.md").read_text("utf-8") == ("Bán [[Trà đào cam sả]], ![[Trà đào cam sả|món mới]], [[Trà đào cam sả#Giá|giá]], [[Trà đào cam sả]] và [cách pha](<Wiki/Trà đào cam sả.md>).\n\n"
                                                               "`[[Trà đào]]` là cách viết.\n\n[^1]: Sổ tay: \"theo [[Trà đào]]\"\n")
    assert (ba.goc / "Sổ/Khác.md").read_text("utf-8") == "[[Trà đào cũ]] và [pha](<../Wiki/Trà đào cam sả.md#Giá>)"
    t = trang(ba, "Trà đào cam sả")
    assert t["co"] and {n["ten"] for n in t["nhac_toi"]} == {"Thực đơn Tết", "Khác"} and trang(ba, "Thực đơn Tết")["thieu"] == []
    assert doi_ten(ba, r["duong"], "Trà đào")["lien_ket"] == 7
    assert (ba.goc / "Wiki/Trà đào.md").read_text("utf-8").count("Trà đào") == 2 and trang(ba, "Thực đơn Tết")["thieu"] == []


def test_doi_ten_khi_co_ghi_chu_trung_ten_thi_khong_noi_nham(ba):
    viet(ba, "Wiki/Giá.md", "giá chính")
    viet(ba, "Quán 2/Giá.md", "giá quán hai")
    viet(ba, "Sổ.md", "[[Giá]] và [[Quán 2/Giá]]")
    assert doi_ten(ba, "Quán 2/Giá.md", "Giá mới")["lien_ket"] == 1
    assert (ba.goc / "Sổ.md").read_text("utf-8") == "[[Giá]] và [[Giá mới]]"
    assert doi_ten(ba, "Quán 2/Giá mới.md", "Giá")["lien_ket"] == 1  # tên ngắn là của ghi chú kia
    assert (ba.goc / "Sổ.md").read_text("utf-8") == "[[Giá]] và [[Quán 2/Giá]]"


def test_doi_ten_quen_duoi_thi_tep_nao_cung_giu_duoi(ba):
    viet(ba, "a.txt", "x")
    assert doi_ten(ba, "a.txt", "b")["duong"] == "b.txt" and doi_ten(ba, "b.txt", "b.csv")["duong"] == "b.csv"
    viet(ba, "Kỳ 1.md", "x")
    assert doi_ten(ba, "Kỳ 1.md", "Kỳ 1.2")["duong"] == "Kỳ 1.2.md"


def test_lien_ket_chet_noi_sang_duoc_ghi_chu_ten_gan_giong(ba):
    viet(ba, "Wiki/Trà đào cam sả.md", "Pha 5 phút.")
    viet(ba, "Thực đơn.md", "Bán [[Trà đào|trà]].")
    chet, = ba.goi("GET", "/api/wiki/soat")["lien_ket_chet"]
    assert chet["gan"] == [{"duong": "Wiki/Trà đào cam sả.md", "ten": "Trà đào cam sả"}]
    r = bam(ba, viec="noi_sang", duong=chet["gan"][0]["duong"], den=chet["ten"])
    assert (ba.goc / "Thực đơn.md").read_text("utf-8") == "Bán [[Trà đào cam sả|trà]]." and ba.goi("GET", "/api/wiki/soat")["lien_ket_chet"] == []
    assert hoan_tac(ba, r["ma"]) == 200 and "[[Trà đào|trà]]" in (ba.goc / "Thực đơn.md").read_text("utf-8")


def test_tai_lieu_cua_bot_khong_lan_vao_ghi_chu(ba):
    viet(ba, "Wiki/Công thức.md", "Bột, bơ, trứng.")
    truoc = ba.goi("GET", "/api/wiki")
    viet(ba, "Tài liệu/Bảng giá tháng 12.md", "Bánh sừng bò 30.000đ")
    r = ba.goi("GET", "/api/wiki")
    assert (r["tong"], r["ds"], r["tai_lieu"]) == (truoc["tong"], truoc["ds"], truoc["tai_lieu"] + 1)
    assert ba.goi("GET", "/api/wiki?q=bảng giá tháng 12")["ds"] == [] == ba.goi("GET", "/api/wiki?q=bánh sừng bò")["ds"]
    assert "30.000" in tim(ba, "bánh sừng bò giá bao nhiêu")  # Zero vẫn tra được


# ---------- mở trang lúc đang nạp hàng trăm nguồn ----------
@pytest.fixture
def dem_quet(monkeypatch):
    """Số lần cả thư mục làm việc bị quét. Nhịp đặt thật dài: đã đối chiếu một lần thì chỉ còn chỗ nào cố ý quét mới quét."""
    lan, that = [], ghi_chu._di
    monkeypatch.setattr(ghi_chu, "NHIP", 600.0)
    monkeypatch.setattr(ghi_chu, "_di", lambda goc: lan.append(1) or that(goc))
    return lan


def ghi_thang(k, ten: str, *cac_y: str, **d) -> dict:
    return wiki.ghi_trang(k.bo, kho.ma_moi(), ten, "quy_dinh", [y(c) for c in cac_y], "[cs.txt](<cs.txt>)", lambda t: True, **d)


def test_ghi_sua_hoan_tac_mot_trang_khong_quet_ca_thu_muc_ma_chi_muc_van_dung(ba, dem_quet):
    viet(ba, "Kho hàng.md", "Xem [[Giờ mở cửa]].")
    ghi_chu.dong_bo(ba.bo)
    dem_quet.clear()
    ghi_thang(ba, "Giờ mở cửa", "Quán mở cửa lúc sáu giờ sáng")
    ghi_thang(ba, "Giờ mở cửa", "Chủ nhật quán nghỉ buổi chiều", lien_quan=["Ca làm"])
    t = trang(ba, "Giờ mở cửa")
    assert "sáu giờ sáng" in t["chu"] and "nghỉ buổi chiều" in t["chu"] and [n["ten"] for n in t["nhac_toi"]] == ["Kho hàng"] and t["thieu"] == ["Ca làm"]
    assert "nghỉ buổi chiều" in wiki.tra_wiki(ba.bo, "chủ nhật có nghỉ không") and [d["ten"] for d in ba.goi("GET", "/api/wiki/soat")["lien_ket_chet"]] == ["Ca làm"]
    ma = bam(ba, viec="tao", den="Ca làm")["ma"]
    assert trang(ba, "Giờ mở cửa")["thieu"] == [] and ba.goi("GET", "/api/wiki/soat")["lien_ket_chet"] == []
    assert hoan_tac(ba, ma) == 200 and trang(ba, "Giờ mở cửa")["thieu"] == ["Ca làm"]
    assert ba.http.post("/api/wiki/hom-nay", json={"chu": "nhập thêm cà phê"}).status_code == 200 and "nhập thêm cà phê" in wiki.tra_wiki(ba.bo, "nhập thêm cà phê")
    assert dem_quet == []


def test_trang_vua_doi_tu_ngoai_chua_kip_quet_thi_zero_khong_ghi_de(ba, dem_quet):
    ghi_chu.dong_bo(ba.bo)
    (ba.goc / "Wiki").mkdir()
    p = ba.goc / "Wiki" / "Bảo hành.md"
    p.write_text("- Lời người vừa gõ ở Obsidian", "utf-8")  # chỉ mục chưa biết tệp này
    assert ba.http.post("/api/wiki/xu-ly", json={"viec": "tao", "den": "Bảo hành"}).status_code == 409
    assert not ghi_thang(ba, "Bảo hành", "Bảo hành mười hai tháng")["moi"]
    p.write_text(p.read_text("utf-8").replace("mười hai tháng", "mười hai tháng, người sửa thêm"), "utf-8")
    ghi_thang(ba, "Bảo hành", "Mang theo hoá đơn khi tới tiệm")
    chu = p.read_text("utf-8")
    assert "Lời người vừa gõ" in chu and "người sửa thêm" in chu and "Mang theo hoá đơn" in chu
    p.unlink()
    assert ghi_thang(ba, "Bảo hành", "Bảo hành hai năm cho máy pha")["moi"] and "Lời người" not in p.read_text("utf-8")


def test_trung_ten_voi_ghi_chu_rieng_thi_lan_ghi_sau_van_gop_vao_trang_wiki(ba):
    viet(ba, "Giá.md", "ghi chú riêng của người dùng")
    for c in ("Bạc xỉu bán ba mươi nghìn", "Trà đào miễn phí thêm đá"):
        assert ghi_thang(ba, "Giá", c, trang_moi=True)["ten"] == "Giá (Wiki)"
    chu = (ba.goc / "Wiki" / "Giá (Wiki).md").read_text("utf-8")
    assert "Bạc xỉu" in chu and "Trà đào" in chu and (ba.goc / "Giá.md").read_text("utf-8") == "ghi chú riêng của người dùng"


def test_can_xem_chi_tinh_lai_khi_co_ghi_chu_doi_va_luon_dung_nhu_tinh_tu_dau(ba, monkeypatch):
    lan, that = [], wiki._cap_trung
    monkeypatch.setattr(wiki, "_cap_trung", lambda *a: lan.append(1) or that(*a))

    def soat() -> dict:
        """Kết quả lúc máy đang chạy phải bằng kết quả của máy vừa mở lại."""
        nay = ba.goi("GET", "/api/wiki/soat")
        lan.clear()
        assert ba.goi("GET", "/api/wiki/soat") == nay and lan == []  # chưa gì đổi: không tính lại
        wiki._nho_soat.clear()
        assert ba.goi("GET", "/api/wiki/soat") == nay and lan == [1]
        return nay
    gan = lambda s: {d["ten"]: d["gan"] and d["gan"]["ten"] for d in s["mo_coi"]}
    viet(ba, "Wiki/Pha phin.md", "cà phê phin robusta nước sôi ủ ba phút")
    viet(ba, "Wiki/Pha máy.md", "cà phê máy arabica áp suất chín")
    assert gan(soat()) == {"Pha phin": "Pha máy", "Pha máy": "Pha phin"}
    viet(ba, "Wiki/Phin giấy.md", "cà phê phin robusta nước sôi ủ hai phút")
    assert gan(soat())["Pha phin"] == "Phin giấy"  # trang mới giống hơn
    (ba.goc / "Wiki/Phin giấy.md").rename(ba.goc / "Wiki/Phin lọc.md")
    ghi_chu._soat_luc.pop(ba.bo)
    assert gan(soat())["Pha phin"] == "Phin lọc"
    viet(ba, "Wiki/Phin lọc.md", "bảng lương nhân viên")  # hết giống
    assert gan(soat())["Pha phin"] == "Pha máy"
    viet(ba, "Kho.md", "Xem [[Pha phin]] và [[Pha lạnh]]")
    s = soat()
    assert "Pha phin" not in gan(s) and [d["ten"] for d in s["lien_ket_chet"]] == ["Pha lạnh"]
    (ba.goc / "Kho.md").unlink()
    (ba.goc / "Wiki/Pha máy.md").unlink()
    ghi_chu._soat_luc.pop(ba.bo)
    s = soat()
    assert gan(s) == {"Pha phin": None, "Phin lọc": None} and s["lien_ket_chet"] == []


# ---------- tệp vừa đổi từ ngoài, chỉ mục chưa biết ----------
NGUOI_GO = "- Lời người dùng gõ tay"
O_NGOAI = {
    "trang ra khỏi thư mục con": ({"Wiki/Cũ/Bảo hành.md": NGUOI_GO}, lambda w: (w / "Cũ/Bảo hành.md").rename(w / "Bảo hành.md"), "Wiki/Bảo hành.md"),
    "trang vào thư mục con": ({"Wiki/Cũ/Khác.md": "", "Wiki/Bảo hành.md": NGUOI_GO}, lambda w: (w / "Bảo hành.md").rename(w / "Cũ/Bảo hành.md"), "Wiki/Cũ/Bảo hành.md"),
    "xoá trang có tên gọi khác trùng tên một trang đang có": (
        {"Wiki/Hậu mãi.md": "---\naliases: [Bảo hành]\n---\n- Gọi tổng đài", "Wiki/Bảo hành.md": NGUOI_GO}, lambda w: (w / "Hậu mãi.md").unlink(), "Wiki/Bảo hành.md"),
    "chép vào tệp có tên dạng NFD": ({"Wiki/Khác.md": ""}, lambda w: (w / unicodedata.normalize("NFD", "Bảo hành.md")).write_text(NGUOI_GO, "utf-8"), unicodedata.normalize("NFD", "Wiki/Bảo hành.md")),
    "chép vào thư mục con": ({"Wiki/Cũ/Khác.md": ""}, lambda w: (w / "Cũ/Bảo hành.md").write_text(NGUOI_GO, "utf-8"), "Wiki/Cũ/Bảo hành.md"),
    "thêm tên gọi khác vào một trang": ({"Wiki/Hậu mãi.md": NGUOI_GO}, lambda w: (w / "Hậu mãi.md").write_text(f"---\naliases: [Bảo hành]\n---\n{NGUOI_GO}", "utf-8"), "Wiki/Hậu mãi.md"),
}


@pytest.mark.parametrize("ca", O_NGOAI)
def test_tep_vua_doi_tu_ngoai_thi_ghi_ngay_van_gop_vao_dung_tep_do(ba, dem_quet, ca):
    san, doi, dich = O_NGOAI[ca]
    for d, chu in san.items():
        viet(ba, d, chu)
    ghi_chu.dong_bo(ba.bo)
    doi(ba.goc / "Wiki")
    truoc = {p.relative_to(ba.goc).as_posix() for p in ba.goc.rglob("*.md")}
    kq = ghi_thang(ba, "Bảo hành", "Bảo hành mười hai tháng", trang_moi=True)
    assert {p.relative_to(ba.goc).as_posix() for p in ba.goc.rglob("*.md")} == truoc
    chu = (ba.goc / dich).read_text("utf-8")
    assert NGUOI_GO in chu and "Bảo hành mười hai tháng" in chu and (kq["moi"], kq["duong"]) == (False, dich)


def test_trang_vua_dua_ra_ngoai_wiki_thanh_ghi_chu_rieng_thi_zero_viet_trang_khac(ba, dem_quet):
    viet(ba, "Wiki/Bảo hành.md", NGUOI_GO)
    ghi_chu.dong_bo(ba.bo)
    (ba.goc / "Wiki/Bảo hành.md").rename(ba.goc / "Bảo hành.md")
    kq = ghi_thang(ba, "Bảo hành", "Bảo hành mười hai tháng", trang_moi=True)
    assert (kq["moi"], kq["duong"]) == (True, "Wiki/Bảo hành (Wiki).md") and (ba.goc / "Bảo hành.md").read_text("utf-8") == NGUOI_GO


def test_zero_chuyen_tep_bang_lenh_giua_hai_lan_ghi_thi_lan_sau_gop_vao_cho_moi(ba, dem_quet):
    viet(ba, "cs.txt", DOI_TRA)
    ghi(ba, "Đổi trả", y("Khách được đổi hàng trong 7 ngày", "đổi hàng trong vòng 7 ngày kể từ ngày nhận"))
    (ba.goc / "Wiki/Quy định").mkdir()
    (ba.goc / "Wiki/Đổi trả.md").rename(ba.goc / "Wiki/Quy định/Đổi trả.md")  # như `mv` trong Bash: Zero không được báo tệp nào đổi
    assert "Đã gộp vào trang [[Đổi trả]]" in ghi(ba, "Đổi trả", y("Phí đổi 30.000 đồng một lần", "Phí đổi mỗi lần là 30.000 đồng"))["chu"]
    chu = (ba.goc / "Wiki/Quy định/Đổi trả.md").read_text("utf-8")
    assert "trong 7 ngày" in chu and "30.000 đồng một lần" in chu and not (ba.goc / "Wiki/Đổi trả.md").exists()


def test_chi_quet_ca_thu_muc_khi_trang_can_ghi_khong_con_o_cho_cu(ba, dem_quet):
    ghi_chu.dong_bo(ba.bo)
    ghi_thang(ba, "Bảo hành", "Bảo hành mười hai tháng")
    p = ba.goc / "Wiki/Đổi trả.md"
    p.write_text(NGUOI_GO, "utf-8")
    dem_quet.clear()
    ghi_thang(ba, "Đổi trả", "Khách được đổi hàng trong bảy ngày")
    ghi_thang(ba, "Giờ mở cửa", "Quán mở cửa lúc sáu giờ sáng")
    assert dem_quet == []
    (ba.goc / "Wiki/Bảo hành.md").rename(ba.goc / "Wiki/Bảo hành máy.md")
    ghi_thang(ba, "Bảo hành", "Mang theo hoá đơn khi tới tiệm", trang_moi=True)
    ghi_thang(ba, "Bảo hành", "Bảo hành hai năm cho máy pha")
    assert dem_quet == [1]


def test_tep_nam_ngoai_chi_muc_cung_khong_bi_ghi_de(ba, dem_quet):
    p = ba.goc / "Wiki/~Nháp.md"  # tên này không vào chỉ mục, cũng như tệp OneDrive chưa tải về
    p.parent.mkdir()
    p.write_text(NGUOI_GO, "utf-8")
    assert ba.http.post("/api/wiki/xu-ly", json={"viec": "tao", "den": "~Nháp"}).status_code == 409
    assert not ghi_thang(ba, "~Nháp", "Bảo hành mười hai tháng")["moi"] and NGUOI_GO in p.read_text("utf-8")


def test_trang_wiki_trung_ten_ghi_chu_rieng_vua_chuyen_cho_thi_van_gop(ba, dem_quet):
    viet(ba, "Giá.md", "ghi chú riêng")
    ghi_thang(ba, "Giá", "Bạc xỉu bán ba mươi nghìn", trang_moi=True)
    (ba.goc / "Wiki/Món").mkdir()
    (ba.goc / "Wiki/Giá (Wiki).md").rename(ba.goc / "Wiki/Món/Giá (Wiki).md")
    assert ghi_thang(ba, "Giá", "Trà đào miễn phí thêm đá", trang_moi=True)["duong"] == "Wiki/Món/Giá (Wiki).md"
    assert "Bạc xỉu" in (ba.goc / "Wiki/Món/Giá (Wiki).md").read_text("utf-8")
