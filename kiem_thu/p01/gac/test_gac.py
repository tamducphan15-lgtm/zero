"""Bài của bộ gác chống lệch: T1.10 vân tay, T1.11 phiếu, T1.12 phạm vi, T1.14 nhãn của lát."""

import os
from pathlib import Path

from dung import gac, phieu
from dung.phu import bai

KHO = Path(__file__).resolve().parents[3]
N10 = dict(lat="1.2", ma=[], cau=[90, 199], nguyen_ly=["F17"])
N11 = dict(lat="1.2", ma=[], cau=[90, 82, 105], nguyen_ly=["F17"])
N12 = dict(lat="1.2", ma=[], cau=[90], nguyen_ly=["F15", "F17"])
N14 = dict(lat="1.2", ma=[], cau=[90, 82], nguyen_ly=["F17"])


def co(loi: list[str], *chu: str) -> bool:
    return any(all(c in d for c in chu) for d in loi)


# ---------- T1.10: vân tay bản gốc ----------


@bai("T1.10", **N10)
def test_kho_that_qua_bo_gac():
    """Chỗ nối bộ gác vào tầng ghi và tầng lat: bài này chạy bộ gác trên chính kho thật."""
    lat = os.environ.get("ZERO_LAT")
    assert (gac.gac_lat(KHO, lat) if lat else gac.gac_ghi(KHO)) == []


@bai("T1.10", **N10)
def test_kho_mau_xanh(kho):
    assert gac.gac_ghi(kho.duong) == []
    assert gac.gac_lat(kho.duong, "1.2") == []


@bai("T1.10", **N10)
def test_sua_mot_chu_trong_goc_la_do(kho):
    kho.thay("goc/phong-van.md", "không dùng ở lát hai", "không dùng ở lát ba")
    loi = gac.gac_ghi(kho.duong)
    assert co(loi, "vân tay", "phong-van.md")


@bai("T1.10", **N10)
def test_them_bot_tep_goc_va_mat_ban_van_tay_la_do(kho):
    kho.ghi("goc/la.md", "tệp lạ\n")
    assert co(gac.kiem_van_tay_goc(kho.goc), "la.md")
    (kho.goc / "la.md").unlink()
    (kho.goc / "bai-theo-ma.tsv").unlink()
    assert co(gac.kiem_van_tay_goc(kho.goc), "bai-theo-ma.tsv")
    (kho.goc / "van-tay.txt").unlink()
    assert co(gac.kiem_van_tay_goc(kho.goc), "van-tay.txt")


# ---------- T1.11: khuôn phiếu, câu trích, câu đã sửa, dòng danh mục, số mục ----------


@bai("T1.11", **N11)
def test_phieu_thieu_muc_hay_sai_ten_muc_la_do(kho):
    van = kho.doc(kho.phieu)
    dau, _, sau = van.partition("## 9. Không làm trong lát này")
    kho.ghi("phieu/phieu-1-2-lat-hai.md", dau + "## 10." + sau.split("## 10.", 1)[1])
    assert co(gac.kiem_phieu(kho.phieu, kho.goc), "mục 9")
    kho.ghi("phieu/phieu-1-2-lat-hai.md", van.replace("## 8. Bài kiểm phải xanh", "## 8. Bài kiểm nên xanh"))
    assert co(gac.kiem_phieu(kho.phieu, kho.goc), "mục 8")
    kho.ghi("phieu/phieu-1-2-lat-hai.md", van.replace("\nLàm lát hai.\n", "\n"))
    assert co(gac.kiem_phieu(kho.phieu, kho.goc), "mục 1", "trống")


@bai("T1.11", **N11)
def test_cau_trich_khac_mot_chu_la_do(kho):
    assert gac.kiem_phieu(kho.phieu, kho.goc) == []  # gạch dài, gạch nối đã đổi thành gạch ngắn: vẫn khớp
    kho.thay(kho.phieu, "> 3. **Câu ba**: mới, sửa câu 2.", "> 3. **Câu ba**: mới, sửa câu 1.")
    assert co(gac.kiem_phieu(kho.phieu, kho.goc), "mục 4", "câu 3")


@bai("T1.11", **N11)
def test_trich_nguyen_ly_khac_mot_chu_hoac_cat_giua_dong_la_do(kho):
    kho.thay(kho.phieu, "> Hiện tượng: sai dần sau 20-50 bước.", "> Hiện tượng: sai dần sau 20-50 buớc.")
    assert co(gac.kiem_phieu(kho.phieu, kho.goc), "mục 5", "không nằm nguyên")
    kho.thay(kho.phieu, "sau 20-50 buớc.", "sau 20-50")
    assert co(gac.kiem_phieu(kho.phieu, kho.goc), "mục 5", "không nằm nguyên")


@bai("T1.11", **N11)
def test_trich_cau_da_sua_ma_thieu_cau_sua_no_la_do(kho):
    kho.thay(kho.phieu, "> 3. **Câu ba**: mới, sửa câu 2.\n\n", "")
    loi = gac.kiem_phieu(kho.phieu, kho.goc)
    assert co(loi, "câu 2", "thiếu câu 3")


@bai("T1.11", **N11)
def test_dong_danh_muc_thieu_hay_khac_mot_chu_la_do(kho):
    van = kho.doc(kho.phieu)
    kho.thay(kho.phieu, "| 01.2 | NHỎ | Ô soạn tự giãn theo chữ | Giãn. | đang bật | a.py:3 |\n", "")
    assert co(gac.kiem_phieu(kho.phieu, kho.goc), "mục 6", "01.2")
    kho.ghi("phieu/phieu-1-2-lat-hai.md", van.replace("| 01.5 | LỚN | Nút Dừng |", "| 01.5 | LỚN | Nút dừng |"))
    assert co(gac.kiem_phieu(kho.phieu, kho.goc), "mục 6", "01.5")
    kho.ghi("phieu/phieu-1-2-lat-hai.md", van.replace("| 01.5 | LỚN |", "| 01.9 | LỚN |"))
    assert co(gac.kiem_phieu(kho.phieu, kho.goc), "mục 6", "01.9")


@bai("T1.11", **N11)
def test_so_muc_tro_toi_muc_khong_co_la_do(kho):
    van = kho.doc(kho.phieu)
    for them, chu in (("Xem mục 12 nhé.", "mục 12"), ("Theo mục 5 của phiếu 1.9.", "phiếu 1.9"),
                      ("Đọc `goc\\phong-van.md` mục 7.", "phong-van.md")):
        kho.ghi("phieu/phieu-1-2-lat-hai.md", van.replace("Làm lát hai.", "Làm lát hai. " + them))
        assert co(gac.kiem_phieu(kho.phieu, kho.goc), chu), them
    kho.ghi("phieu/phieu-1-2-lat-hai.md", van.replace("Làm lát hai.", "Làm theo mục 3 và mục 11 của phiếu 1.2."))
    assert gac.kiem_phieu(kho.phieu, kho.goc) == []


@bai("T1.11", **N11)
def test_phieu_py_tu_kem_cau_sua_va_chep_dung_tung_chu(kho):
    assert phieu.cau_kem(kho.goc, [2]) == [2, 3]
    assert phieu.muc_4(kho.goc, [1, 2]) == gac.tach_muc(kho.doc(kho.phieu))[4][1].strip("\n")
    assert phieu.muc_5(kho.goc, ["F15", "C11.1"]) == gac.tach_muc(kho.doc(kho.phieu))[5][1].strip("\n")
    assert phieu.sinh(kho.duong, "1.2") == (kho.doc(kho.phieu), [])
    kho.phieu.unlink()
    moi, loi = phieu.sinh(kho.duong, "1.2")
    assert loi == [] and "> 3. **Câu ba**" in moi and "| 01.2 | NHỎ | Ô soạn tự giãn theo chữ |" in moi
    assert gac.kiem_khuon(moi) == []


@bai("T1.11", **N11)
def test_phieu_cua_lat_chua_toi_chi_bao_toi_lat_thi_do(kho):
    kho.ghi("phieu/phieu-1-3-lat-ba.md", kho.doc(kho.phieu).replace("Câu ba**: mới", "Câu ba**: cũ"))
    assert gac.gac_ghi(kho.duong) == []  # bài đang mang nhãn lát lớn nhất là 1.2, lát 1.3 chưa tới
    assert co(gac.phieu_chua_toi(kho.duong), "phieu-1-3-lat-ba.md", "câu 3")
    assert co(gac.gac_ghi(kho.duong, "1.3"), "phieu-1-3-lat-ba.md", "câu 3")
    kho.ghi("phieu/phieu-9-9-la.md", "không có mục nào\n")  # lát không có trong danh sách: xét luôn
    assert co(gac.gac_ghi(kho.duong), "phieu-9-9-la.md", "thiếu mục 1")


@bai("T1.11", **N11)
def test_phieu_py_sinh_lai_phieu_that_khong_doi_chu_nao():
    for lat in ("1.1", "1.2"):
        assert phieu.sinh(KHO, lat) == (gac.doc(gac.tep_phieu(KHO / "phieu", lat)), []), lat


# ---------- T1.12: phạm vi tệp ----------


@bai("T1.12", **N12)
def test_sua_tep_ngoai_pham_vi_la_do(kho):
    kho.ghi("phieu/dang-lam.md", "Đang làm: `phieu-1-2-lat-hai.md`\n")
    kho.git("add", "-A")
    kho.git("commit", "-q", "-m", "dieu phoi mo lat")
    kho.ghi("loi/a.py", "A = 2\n")
    kho.ghi("kiem_thu/p01/moi/test_b.py", "")
    kho.ghi("phieu/ban-giao-1-2.md", "bàn giao\n")
    assert gac.kiem_pham_vi(kho.duong) == []
    kho.ghi("dung/la.py", "x = 1\n")  # tệp mới, chưa add
    assert co(gac.gac_ghi(kho.duong), "phạm vi", "dung/la.py")
    kho.git("add", "-A")  # đã add
    assert co(gac.kiem_pham_vi(kho.duong), "dung/la.py")
    kho.git("rm", "-q", "--cached", "dung/la.py")
    (kho.duong / "dung" / "la.py").unlink()
    kho.thay("goc/phong-van.md", "Câu bốn", "Câu bon")  # sửa tệp đã có, chưa add
    assert co(gac.kiem_pham_vi(kho.duong), "goc/phong-van.md")
    kho.ghi("phieu/ban-giao-1-3.md", "bàn giao của lát khác\n")
    assert co(gac.kiem_pham_vi(kho.duong), "ban-giao-1-3.md")


@bai("T1.12", **N12)
def test_pham_vi_theo_lat_tinh_ca_lan_ghi_cua_lat(kho):
    assert gac.kiem_pham_vi(kho.duong) == []  # không có dang-lam.md, không nêu lát: không có phiếu đang làm
    kho.ghi("dung/la.py", "x = 1\n")
    kho.git("add", "-A")
    kho.git("commit", "-q", "-m", "1.2: lam ngoai pham vi")
    kho.ghi("thu/x.txt", "x")
    kho.git("add", "-A")
    kho.git("commit", "-q", "-m", "Dieu phoi ghi so")  # lần ghi của điều phối không tính cho lát
    loi = gac.kiem_pham_vi(kho.duong, "1.2")
    assert co(loi, "dung/la.py") and not co(loi, "thu/x.txt")
    assert gac.pham_vi(kho.doc(kho.phieu)) == ["loi/a.py", "loi/b.py", "kiem_thu/p01/"]


# ---------- T1.14: lát báo xong mà còn mục chưa có bài gắn nhãn ----------


@bai("T1.14", **N14)
def test_lat_con_bai_chua_co_la_do(kho):
    kho.thay(kho.bai, '@bai("T1.2", lat="1.2", ma=["01.1", "01.2"], cau=[1, 2, 3], nguyen_ly=["F15", "C11.1"])\n'
             "def test_hai():\n    pass\n", "")
    assert co(gac.gac_lat(kho.duong, "1.2"), "T1.2", "chưa có")


@bai("T1.14", **N14)
def test_cau_hay_nguyen_ly_chua_co_bai_gan_nhan_la_do(kho):
    kho.thay(kho.bai, "cau=[1, 2, 3]", "cau=[1, 2]")
    assert co(gac.gac_lat(kho.duong, "1.2"), "câu 3")
    kho.thay(kho.bai, 'nguyen_ly=["F15", "C11.1"]', 'nguyen_ly=["C11.1"]')
    assert co(gac.gac_lat(kho.duong, "1.2"), "F15")


@bai("T1.14", **N14)
def test_ma_lon_chua_co_phep_thu_rieng_la_do(kho):
    kho.thay(kho.bai, 'ma=["01.1", "01.2"]', 'ma=["01.1", "01.5"]')  # hai mã LỚN chung một bài
    assert co(gac.nhan_cua_lat(kho.goc, kho.duong / "kiem_thu", "1.2"), "01.1", "phép thử riêng")
    kho.thay(kho.bai, '@bai("K01.5", lat="1.2", ma=["01.5"], cau=[], nguyen_ly=[])\ndef test_k():\n    pass\n', "")
    loi = gac.gac_lat(kho.duong, "1.2")
    assert co(loi, "01.5", "phép thử riêng") and co(loi, "K01.5")


# ---------- 1.2b: nguyên văn dòng danh mục ----------


@bai("T1.11", **N11)
def test_dong_danh_muc_phai_dung_nguyen_van_goc_tinh_nang(kho):
    van = kho.doc(kho.phieu)
    for cu, moi, ma in (("| Gõ rồi gửi. |", "| Gõ rồi gửi |", "01.1"), ("| Giãn. | đang bật |", "| Giãn. | đã tắt |", "01.2"),
                        ("| a.py:2 |", "| a.py:9 |", "01.5")):
        assert cu in van
        kho.ghi("phieu/phieu-1-2-lat-hai.md", van.replace(cu, moi))
        assert co(gac.kiem_phieu(kho.phieu, kho.goc), "mục 6", ma, "nguyên văn"), ma
    kho.ghi("phieu/phieu-1-2-lat-hai.md", van)
    assert gac.kiem_phieu(kho.phieu, kho.goc) == []  # gạch dài của danh mục đã đổi thành gạch ngắn: vẫn khớp
    kho.thay("goc/tinh-nang/01-tro-chuyen.md", "| 01.2 | NHỎ | Ô soạn tự giãn theo chữ | Giãn. | đang bật | a.py:3 |\n", "")
    assert co(gac.kiem_phieu(kho.phieu, kho.goc), "mục 6", "01.2", "goc/tinh-nang")


@bai("T1.11", **N11)
def test_phieu_py_sinh_muc_6_tu_goc_tinh_nang(kho):
    van = kho.doc(kho.phieu)
    assert gac.dong_danh_muc(kho.goc)["01.5"] == "| 01.5 | LỚN | Nút Dừng | Bấm là dừng - ngay. | đang bật | a.py:2 |"
    hong = van.replace("| Gõ rồi gửi. |", "| Gõ. |").replace(
        "| 01.2 | NHỎ | Ô soạn tự giãn theo chữ | Giãn. | đang bật | a.py:3 |\n", "| 01.7 | NHỎ | Không thuộc lát nào | Thừa. | đang bật | a.py:4 |\n")
    kho.ghi("phieu/phieu-1-2-lat-hai.md", hong)
    assert phieu.sinh(kho.duong, "1.2") == (van, [])  # sửa dòng sai, bỏ mã thừa, thêm mã thiếu, giữ chữ ngoài bảng
    kho.phieu.unlink()
    moi, loi = phieu.sinh(kho.duong, "1.2")
    assert loi == []
    for dong in ("| 01.1 | LỚN | Gõ và gửi tin | Gõ rồi gửi. | đang bật | a.py:1 |",
                 "| 01.2 | NHỎ | Ô soạn tự giãn theo chữ | Giãn. | đang bật | a.py:3 |"):
        assert dong in moi


# ---------- 1.2b: tệp của điều phối ----------


def _mo_lat(kho):
    kho.ghi("phieu/dang-lam.md", "Đang làm: `phieu-1-2-lat-hai.md`\n")
    kho.git("add", "-A")
    kho.git("commit", "-q", "-m", "dieu phoi mo lat")


@bai("T1.12", **N12)
def test_lan_ghi_chi_gom_tep_cua_dieu_phoi_thi_tang_ghi_cho_qua(kho):
    _mo_lat(kho)
    kho.ghi("phieu/so-tien-do.md", "sổ\n")
    kho.ghi("phieu/dang-lam.md", "Đang làm: `phieu-1-2-lat-hai.md`\n\nghi chú\n")
    kho.ghi("phieu/phieu-1-3-lat-ba.md", kho.doc(kho.phieu))
    kho.ghi("dung/van_tay_duyet.txt", "x\n")
    kho.ghi(".gitattributes", "* text=auto\n")
    kho.ghi("goc/la.md", "thêm\n")
    kho.ghi_van_tay()
    assert gac.kiem_pham_vi(kho.duong) == []  # mọi thay đổi đều là tệp của điều phối
    kho.ghi("dung/la.py", "x = 1\n")  # tệp ngoài phạm vi, chưa add
    kho.git("add", "phieu", "goc", ".gitattributes", "dung/van_tay_duyet.txt")
    assert gac.kiem_pham_vi(kho.duong) == []  # lần ghi (phần đã add) chỉ gồm tệp của điều phối
    kho.git("add", "-A")  # lần ghi lẫn tệp khác: xét hết theo mục 7
    loi = gac.kiem_pham_vi(kho.duong)
    assert co(loi, "dung/la.py") and co(loi, "phieu/so-tien-do.md") and co(loi, "goc/la.md")


@bai("T1.12", **N12)
def test_lan_ghi_cua_lat_dung_tep_dieu_phoi_thi_tang_lat_do(kho):
    kho.ghi("phieu/so-tien-do.md", "sổ\n")
    kho.git("add", "-A")
    kho.git("commit", "-q", "-m", "Dieu phoi ghi so")
    assert gac.kiem_pham_vi(kho.duong, "1.2") == []  # lần ghi của điều phối không tính cho lát
    kho.ghi("phieu/so-tien-do.md", "sổ, lát tự sửa\n")
    kho.ghi("loi/a.py", "A = 3\n")
    kho.git("add", "-A")
    kho.git("commit", "-q", "-m", "1.2: lam va sua so")
    loi = gac.kiem_pham_vi(kho.duong, "1.2")
    assert co(loi, "lần ghi của lát 1.2", "điều phối", "phieu/so-tien-do.md") and not co(loi, "loi/a.py")
    assert co(gac.gac_lat(kho.duong, "1.2"), "điều phối", "phieu/so-tien-do.md")


@bai("T1.12", **N12)
def test_pham_vi_theo_phieu_da_ghi_va_nhan_ban_giao_thu_muc_thu_cua_phien_noi(kho):
    _mo_lat(kho)
    kho.ghi("phieu/ban-giao-1-2b.md", "bàn giao phiên nối\n")
    kho.ghi("thu/1-2b/chay.py", "")
    kho.ghi("loi/a.py", "A = 5\n")
    assert gac.kiem_pham_vi(kho.duong) == [] and gac.kiem_pham_vi(kho.duong, "1.2") == []
    kho.ghi("thu/1-3b/chay.py", "")
    assert co(gac.kiem_pham_vi(kho.duong), "thu/1-3b/chay.py")
    (kho.duong / "thu/1-3b/chay.py").unlink()
    kho.ghi("dung/la.py", "x = 1\n")
    kho.thay(kho.phieu, "- `loi\\a.py`, `loi\\b.py`", "- `loi\\a.py`, `loi\\b.py`, `dung\\la.py`, `phieu\\`")  # tự nới mục 7
    loi = gac.kiem_pham_vi(kho.duong, "1.2")
    assert co(loi, "dung/la.py") and co(loi, "phieu-1-2-lat-hai.md")


# ---------- luật mới về tệp của điều phối: cả phieu\ trừ bàn giao, bo_bai\ và thu\ không phải code của lát ----------


def _noi_muc_7(kho, them: str):
    """Điều phối nới mục 7 của phiếu rồi ghi vào git: tệp `them` thành tệp lát được đụng."""
    kho.thay(kho.phieu, "- `loi\\a.py`, `loi\\b.py`", "- `loi\\a.py`, `loi\\b.py`, " + them)
    kho.git("add", "-A")
    kho.git("commit", "-q", "-m", "dieu phoi noi muc 7")


@bai("T1.12", **N12)
def test_moi_tep_duoi_phieu_la_cua_dieu_phoi_tru_ban_giao_cua_lat(kho):
    for tep in ("phieu/sua-thiet-ke-3.md", "phieu/kiem-sua-thiet-ke-3.md", "phieu/bao-cao-0-10.md",
                "phieu/anh-nop-ho-so.md", "phieu/so-tien-do.md", "phieu/phieu-1-3-lat-ba.md", "goc/phong-van.md"):
        assert gac.cua_dieu_phoi(tep), tep
    for tep in ("phieu/ban-giao-1-2.md", "phieu/ban-giao-1-2b.md", "loi/a.py", "bo_bai/cua_a/a1.jsonl", "thu/1-2b/chay.py"):
        assert not gac.cua_dieu_phoi(tep), tep
    _mo_lat(kho)
    kho.ghi("phieu/sua-thiet-ke-3.md", "bản sửa\n")
    kho.ghi("phieu/kiem-sua-thiet-ke-3.md", "lượt kiểm\n")
    kho.ghi("phieu/bao-cao-0-10.md", "báo cáo\n")
    assert gac.kiem_pham_vi(kho.duong) == []  # trước đây ba tệp này bị coi là ngoài mục 7
    kho.git("add", "-A")
    kho.git("commit", "-q", "-m", "dieu phoi ghi ban sua")
    kho.ghi("phieu/ban-giao-1-3.md", "bàn giao của lát khác\n")  # bàn giao thuộc lát, không phải tệp của điều phối
    assert co(gac.kiem_pham_vi(kho.duong), "ban-giao-1-3.md", "mục 7")
    (kho.duong / "phieu/ban-giao-1-3.md").unlink()
    kho.ghi("phieu/ban-giao-1-2.md", "bàn giao của đúng lát\n")
    assert gac.kiem_pham_vi(kho.duong) == []


@bai("T1.12", **N12)
def test_lan_ghi_chi_gom_bo_bai_thu_va_tep_dieu_phoi_thi_tang_ghi_cho_qua(kho):
    _mo_lat(kho)
    kho.ghi("bo_bai/cua_a/a1.jsonl", "{}\n")  # phiên viết bài kiểm
    assert gac.kiem_pham_vi(kho.duong) == []
    kho.ghi("thu/kiem-cua-a/chay.py", "")  # phiên thử, kể cả thư mục thử không mang mã lát
    kho.ghi("thu/1-3b/chay.py", "")
    assert gac.kiem_pham_vi(kho.duong) == []
    kho.ghi("phieu/kiem-bo-bai-cua-a.md", "lượt kiểm\n")  # lẫn với tệp của điều phối vẫn cho qua
    assert gac.kiem_pham_vi(kho.duong) == [] and gac.gac_ghi(kho.duong) == []
    kho.git("add", "-A")
    kho.ghi("dung/la.py", "x = 1\n")  # tệp ngoài mục 7 nhưng chưa add: không thuộc lần ghi này
    assert gac.kiem_pham_vi(kho.duong) == []
    kho.git("add", "-A")  # vào lần ghi rồi: xét mục 7, không còn được cho qua
    loi = gac.kiem_pham_vi(kho.duong)
    assert co(loi, "dung/la.py") and co(loi, "bo_bai/cua_a/a1.jsonl") and co(loi, "thu/kiem-cua-a/chay.py")


@bai("T1.12", **N12)
def test_lan_ghi_cua_lat_dung_tep_dieu_phoi_hay_bo_bai_thi_tang_lat_do(kho):
    _noi_muc_7(kho, "`phieu\\`, `bo_bai\\`")  # mục 7 có nêu cũng không cho lát ghi vào hai nơi này
    kho.ghi("phieu/kiem-sua-thiet-ke-3.md", "lát tự viết lượt kiểm\n")
    kho.ghi("bo_bai/cua_a/a1.jsonl", "{}\n")
    kho.ghi("phieu/ban-giao-1-2.md", "bàn giao\n")
    kho.ghi("thu/1-2b/chay.py", "")
    kho.ghi("loi/a.py", "A = 3\n")
    kho.git("add", "-A")
    kho.git("commit", "-q", "-m", "1.2: lam, tu kiem, sua bo bai")
    loi = gac.kiem_pham_vi(kho.duong, "1.2")
    assert co(loi, "lần ghi của lát 1.2", "điều phối", "phieu/kiem-sua-thiet-ke-3.md")
    assert co(loi, "lần ghi của lát 1.2", "bo_bai/cua_a/a1.jsonl")
    assert len(loi) == 2  # bàn giao, thư mục thử của đúng lát và code trong mục 7 vẫn thuộc lát
    assert co(gac.gac_lat(kho.duong, "1.2"), "lần ghi của lát 1.2", "bo_bai/cua_a/a1.jsonl")
    kho.ghi("thu/kiem-cua-a/chay.py", "")
    kho.ghi("thu/1-3b/chay.py", "")
    kho.git("add", "-A")
    kho.git("commit", "-q", "-m", "1.2: ghi vao thu muc thu cua nguoi khac")
    loi = gac.kiem_pham_vi(kho.duong, "1.2")
    assert co(loi, "thu/kiem-cua-a/chay.py", "mục 7") and co(loi, "thu/1-3b/chay.py", "mục 7") and len(loi) == 4


@bai("T1.12", **N12)
def test_lan_ghi_tron_tep_dieu_phoi_voi_code_cua_lat_thi_tang_ghi_do(kho):
    _mo_lat(kho)
    _noi_muc_7(kho, "`phieu\\`")  # mục 7 có nêu phieu\ thì lần ghi trộn vẫn đỏ
    kho.ghi("phieu/sua-thiet-ke-3.md", "bản sửa\n")
    kho.ghi("loi/a.py", "A = 4\n")
    loi = gac.kiem_pham_vi(kho.duong)  # chưa add gì: lần ghi là mọi tệp đang đổi
    assert co(loi, "điều phối", "phieu/sua-thiet-ke-3.md") and not co(loi, "loi/a.py")
    kho.git("add", "-A")
    loi = gac.gac_ghi(kho.duong)
    assert co(loi, "phạm vi", "điều phối", "phieu/sua-thiet-ke-3.md") and not co(loi, "loi/a.py")
    kho.git("reset", "-q")
    kho.git("add", "phieu")  # tách ra: lần ghi của điều phối đi trước, code của lát ở lại
    assert gac.kiem_pham_vi(kho.duong) == []
    kho.git("commit", "-q", "-m", "dieu phoi ghi ban sua")
    assert gac.kiem_pham_vi(kho.duong) == []  # còn lại chỉ code trong mục 7
