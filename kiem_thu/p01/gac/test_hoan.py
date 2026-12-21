"""Bài của tệp hoãn `dung\\hoan.tsv` (phiên 1.2d): hoãn có ghi sổ thì không đỏ, được đếm và in; sổ sai là đỏ."""

from pathlib import Path

from dung import gac, kiem, phu
from dung.phu import bai

KHO = Path(__file__).resolve().parents[3]
N12 = dict(lat="1.2", ma=[], cau=[90], nguyen_ly=["F15", "F17"])
N14 = dict(lat="1.2", ma=[], cau=[90, 82], nguyen_ly=["F17"])

TIEU_DE = "loai\tma\tlat\tly_do\tcau_cho_phep\tnang_cap\n"
BAI_MOT = '@bai("T1.1", lat="1.1", ma=[], cau=[1], nguyen_ly=["P3"])\ndef test_mot():\n    pass\n'
BAI_K = '@bai("K01.5", lat="1.2", ma=["01.5"], cau=[], nguyen_ly=[])\ndef test_k():\n    pass\n'


def co(loi: list[str], *chu: str) -> bool:
    return any(all(c in d for c in chu) for d in loi)


def hoan(kho, *dong: str, tieu_de: str = TIEU_DE, ghi_git: bool = False) -> None:
    """Ghi tệp hoãn của kho mẫu. Mỗi dòng: "loai ma lat", lý do, câu cho phép, nâng cấp tự điền.

    `ghi_git`: ghi tệp vào git bằng một lần ghi riêng của điều phối, cần khi bài gọi cả tầng lat (tầng lat xét phạm vi).
    """
    than = ""
    for d in dong:
        if "\t" in d or not d:
            than += d + "\n"
        else:
            loai, ma, lat = (d.split(" ") + [""])[:3]
            than += f"{loai}\t{ma}\t{lat}\tgác phần an toàn\t4\tsau bản dùng thử\n"
    kho.ghi("dung/hoan.tsv", tieu_de + than)
    if ghi_git:
        kho.git("add", "dung/hoan.tsv")
        if kho.git("diff", "--cached", "--name-only").strip():
            kho.git("commit", "-q", "-m", "Dieu phoi: tep hoan", "--", "dung/hoan.tsv")


def bang(kho, lat: str = "1.2") -> phu.BaoCao:
    return phu.bao_cao(kho.goc, kho.duong / "kiem_thu", lat)


def ho(kho, lat: str = "1.2") -> list[str]:
    """Ba phần của tầng lat mà tệp hoãn đụng tới: luật của tệp hoãn, bảng phủ, nhãn của lát. Không hỏi git nên nhanh."""
    return (gac.kiem_hoan(kho.duong) + [f"bảng phủ: {d}" for d in bang(kho, lat).do]
            + gac.nhan_cua_lat(kho.goc, kho.duong / "kiem_thu", lat))


@bai("T1.14", **N14)
def test_khong_co_tep_hoan_hay_chi_co_tieu_de_thi_nhu_truoc(kho):
    assert gac.kiem_hoan(kho.duong) == [] and bang(kho).hoan == []  # tệp vắng mặt: không hoãn gì
    assert ", 0 mục hoãn, 0 chỗ đỏ." in phu.in_bao_cao(bang(kho))
    hoan(kho, ghi_git=True)
    assert gac.gac_ghi(kho.duong) == [] and gac.gac_lat(kho.duong, "1.2") == []
    assert bang(kho).hoan == [] and phu.in_hoan_cua_lat(bang(kho)) == []
    kho.thay(kho.bai, "cau=[1, 2, 3]", "cau=[1, 2]")  # không có dòng hoãn thì vẫn đỏ như trước
    assert co(ho(kho), "lát 1.2: câu 3") and co(ho(kho), "bảng phủ: câu 3")


@bai("T1.14", **N14)
def test_hoan_ca_lat_thi_lat_sau_khong_do(kho):
    kho.thay(kho.bai, BAI_MOT, "")  # lát 1.1 không có bài nào
    loi = gac.gac_lat(kho.duong, "1.2")
    assert co(loi, "lát 1.1", "T1.1", "chưa có") and co(loi, "câu 1", "T1.1") and co(loi, "P3", "T1.1")
    assert co(gac.nhan_cua_lat(kho.goc, kho.duong / "kiem_thu", "1.1"), "câu 1")
    hoan(kho, "lat 1.1 1.1", ghi_git=True)
    assert gac.gac_ghi(kho.duong) == [] and gac.gac_lat(kho.duong, "1.2") == []
    assert gac.nhan_cua_lat(kho.goc, kho.duong / "kiem_thu", "1.1") == []  # mọi câu, mã của dòng lát không đòi nhãn
    bc = bang(kho)
    assert bc.do == [] and [(h.loai, h.ma) for h in bc.hoan] == [("lat", "1.1")]
    assert ", 1 mục hoãn, 0 chỗ đỏ." in phu.in_bao_cao(bc)
    assert phu.in_hoan_cua_lat(bc) == []  # dòng hoãn của lát 1.1 không in ở lát 1.2
    assert co(phu.in_hoan_cua_lat(bang(kho, "1.1")), "lat 1.1", "gác phần an toàn", "câu 4", "sau bản dùng thử")
    hoan(kho, "lat 1.3 1.3")  # lát chưa tới: chưa đếm, và không che được chỗ hở của lát 1.1
    assert bang(kho).hoan == [] and co(ho(kho), "T1.1", "chưa có")


@bai("T1.14", **N14)
def test_hoan_mot_cau_mot_ma_nguyen_ly_cua_lat_dang_lam(kho, capsys):
    kho.thay(kho.bai, "cau=[1, 2, 3]", "cau=[1, 2]")
    kho.thay(kho.bai, 'nguyen_ly=["F15", "C11.1"]', 'nguyen_ly=["C11.1"]')
    loi = ho(kho)
    assert co(loi, "lát 1.2: câu 3") and co(loi, "bảng phủ: câu 3") and co(loi, "lát 1.2: F15") and co(loi, "bảng phủ: F15")
    hoan(kho, "cau 3 1.2")
    loi = ho(kho)
    assert not co(loi, "câu 3") and co(loi, "lát 1.2: F15") and co(loi, "bảng phủ: F15")  # hoãn câu nào chỉ tha câu đó
    hoan(kho, "cau 3 1.2", "nguyen_ly F15")  # cột lat để trống: áp cho mọi lát
    assert ho(kho) == []
    bc = bang(kho)
    assert len(bc.hoan) == 2 and ", 2 mục hoãn, 0 chỗ đỏ." in phu.in_bao_cao(bc)
    dong = phu.in_hoan_cua_lat(bc)
    assert len(dong) == 2 and co(dong, "cau 3", "gác phần an toàn") and co(dong, "nguyen_ly F15", "mọi lát")
    capsys.readouterr()
    kiem.gac(kho.duong, "1.2")  # lệnh `kiem.py lat 1.2` in bảng phủ rồi in danh sách mục hoãn của lát
    ra = capsys.readouterr().out
    assert "2 mục hoãn" in ra and "cau 3" in ra and "nguyen_ly F15" in ra and "gác phần an toàn" in ra
    kho.thay(kho.bai, "cau=[1, 2]", "cau=[1]")  # câu 2 không có dòng hoãn
    assert co(ho(kho), "câu 2")


@bai("T1.14", **N14)
def test_hoan_mot_ma_tinh_nang_hay_mot_bai_cua_lat_dang_lam(kho):
    kho.thay(kho.bai, BAI_K, "")
    loi = ho(kho)
    assert co(loi, "mã LỚN 01.5", "phép thử riêng") and co(loi, "mã 01.5", "chưa có bài") and co(loi, "K01.5", "bài chưa có")
    hoan(kho, "bai K01.5 1.2")  # hoãn bài: chỉ tha việc bài chưa có, mã 01.5 vẫn phải có bài mang nhãn
    loi = ho(kho)
    assert not co(loi, "K01.5") and co(loi, "mã LỚN 01.5", "phép thử riêng") and co(loi, "mã 01.5", "chưa có bài")
    hoan(kho, "tinh_nang 01.5 1.2")  # hoãn mã tính năng: tha nhãn ma, phép thử riêng, và bài K của chính mã đó
    assert ho(kho) == []
    assert [(h.loai, h.ma, h.lat) for h in bang(kho).hoan] == [("tinh_nang", "01.5", "1.2")]
    kho.thay(kho.bai, '@bai("T1.2", lat="1.2", ma=["01.1", "01.2"], cau=[1, 2, 3], nguyen_ly=["F15", "C11.1"])\n'
             "def test_hai():\n    pass\n", "")
    hoan(kho, "tinh_nang 01.5 1.2", "bai T1.2 1.2")  # bài hoãn thì nhãn nó phải mang cũng chưa đòi ở bảng phủ
    loi = ho(kho)
    assert not co(loi, "T1.2") and not co(loi, "bảng phủ: câu") and not co(loi, "bảng phủ: F15")
    assert co(loi, "lát 1.2: câu 2") and co(loi, "mã 01.1")  # nhưng câu và mã của dòng lát thì vẫn đòi


@bai("T1.14", **N14)
def test_dong_hoan_sai_khuon_thieu_cau_cho_phep_tro_ma_khong_co_hay_trung_la_do(kho):
    kho.thay(kho.bai, "cau=[1, 2, 3]", "cau=[1, 2]")
    hoan(kho, "cau\t3\t1.2\tgác\t\tsau", ghi_git=True)  # thiếu câu cho phép: đỏ, và dòng hỏng không tha được gì
    loi = gac.gac_lat(kho.duong, "1.2")
    assert co(loi, "hoãn", "dòng 2", "cau_cho_phep") and co(loi, "câu 3", "chưa có bài gắn nhãn")
    assert co(gac.gac_ghi(kho.duong), "hoãn", "dòng 2", "cau_cho_phep")  # tầng ghi cũng đỏ
    for dong, chu in (
        ("cau\t3\t1.2\tgác\t4\t", "nang_cap"),
        ("cau\t3\t1.2\t\t4\tsau", "ly_do"),
        ("cau\t3\t1.2\tgác\t4", "6 cột"),
        ("cau\t3\t1.2\tgác\t4\tsau\tthừa", "6 cột"),
        ("câu\t3\t1.2\tgác\t4\tsau", "loai"),
        ("cau\t3\t1.2\tgác\t99\tsau", "câu 99 không có"),
        ("cau\t3\t1.2\tgác\tcâu 4\tsau", "cau_cho_phep"),
        ("cau\t3\t1.2\tgác\t,\tsau", "cau_cho_phep"),
        ("cau\t77\t1.2\tgác\t4\tsau", "77"),
        ("cau\t4\t1.2\tgác\t4\tsau", "không thuộc lát 1.2"),
        ("cau\t3\t9.9\tgác\t4\tsau", "lát 9.9"),
        ("nguyen_ly\tP99\t\tgác\t4\tsau", "P99"),
        ("tinh_nang\t99.9\t\tgác\t4\tsau", "99.9"),
        ("tinh_nang\t01.5\t1.3\tgác\t4\tsau", "không thuộc lát 1.3"),
        ("bai\tT9.9\t\tgác\t4\tsau", "T9.9"),
        ("bai\tT1.2\t1.1\tgác\t4\tsau", "không thuộc lát 1.1"),
        ("lat\t9.9\t9.9\tgác\t4\tsau", "9.9"),
        ("lat\t1.3\t1.2\tgác\t4\tsau", "trùng cột ma"),
    ):
        hoan(kho, dong)
        assert co(gac.kiem_hoan(kho.duong), "hoãn", "dòng 2", chu), dong
    hoan(kho, "cau 3 1.2", tieu_de="loai\tma\tlat\tly_do\tnang_cap\tcau_cho_phep\n")
    assert co(gac.kiem_hoan(kho.duong), "hoãn", "dòng tiêu đề") and co(ho(kho), "câu 3", "chưa có bài")
    kho.ghi("dung/hoan.tsv", "")
    assert co(gac.kiem_hoan(kho.duong), "hoãn", "dòng tiêu đề")
    hoan(kho, "cau 3 1.2")
    assert gac.kiem_hoan(kho.duong) == []
    hoan(kho, "cau 3 1.2", "cau 3 1.2")  # trùng dòng
    assert co(gac.kiem_hoan(kho.duong), "dòng 3", "trùng", "dòng 2")
    hoan(kho, "cau 3", "cau 3 1.2")  # dòng áp mọi lát đã trùm dòng của một lát
    assert co(gac.kiem_hoan(kho.duong), "dòng 3", "trùng", "dòng 2")
    hoan(kho, "cau 3 1.2", "lat 1.2 1.2")  # dòng hoãn cả lát đã trùm dòng của lát đó
    assert co(gac.kiem_hoan(kho.duong), "dòng 2", "trùng", "dòng 3")


@bai("T1.14", **N14)
def test_hoan_thua_la_do(kho):
    for dong in ("cau 3 1.2", "cau 3", "nguyen_ly F15 1.2", "tinh_nang 01.5 1.2", "bai T1.2 1.2", "bai K01.5", "lat 1.1 1.1",
                 "lat 1.2 1.2"):
        hoan(kho, dong)  # kho mẫu đủ bài, đủ nhãn: dòng nào cũng thừa
        assert co(gac.kiem_hoan(kho.duong), "dòng 2", "hoãn thừa", "gỡ dòng"), dong
    hoan(kho, "lat 1.3 1.3", "cau 4 1.3")  # lát 1.3 chưa có bài nào: hoãn cả lát thì được, thêm dòng câu của nó là trùng
    assert co(gac.kiem_hoan(kho.duong), "dòng 3", "trùng")
    hoan(kho, "lat 1.3 1.3")
    assert gac.kiem_hoan(kho.duong) == [] and gac.gac_ghi(kho.duong) == []
    kho.thay(kho.bai, "cau=[1, 2, 3]", "cau=[1, 2]")
    hoan(kho, "cau 3 1.2")
    assert gac.kiem_hoan(kho.duong) == []
    kho.thay(kho.bai, "cau=[1, 2]", "cau=[1, 2, 3]")  # bài đã mang nhãn câu 3 mà dòng hoãn còn đó
    assert co(gac.gac_ghi(kho.duong), "dòng 2", "cau 3", "hoãn thừa", "gỡ dòng")


def _mo_lat(kho):
    kho.ghi("phieu/dang-lam.md", "Đang làm: `phieu-1-2-lat-hai.md`\n")
    kho.git("add", "-A")
    kho.git("commit", "-q", "-m", "dieu phoi mo lat")


@bai("T1.12", **N12)
def test_tep_hoan_la_tep_cua_dieu_phoi_phien_cua_lat_sua_la_do(kho):
    assert gac.cua_dieu_phoi("dung/hoan.tsv") and not gac.cua_dieu_phoi("dung/hoan.py")
    _mo_lat(kho)
    hoan(kho, "lat 1.3 1.3")
    kho.ghi("phieu/so-tien-do.md", "sổ\n")
    assert gac.kiem_pham_vi(kho.duong) == [] and gac.gac_ghi(kho.duong) == []  # lần ghi chỉ gồm tệp điều phối: qua
    kho.ghi("loi/a.py", "A = 2\n")
    loi = gac.gac_ghi(kho.duong)  # trộn với code của lát: đỏ
    assert co(loi, "phạm vi", "điều phối", "dung/hoan.tsv") and not co(loi, "loi/a.py")
    kho.git("add", "dung/hoan.tsv", "phieu")  # tách ra: lần ghi của điều phối đi trước
    assert gac.kiem_pham_vi(kho.duong) == []
    kho.thay(kho.phieu, "- `loi\\a.py`, `loi\\b.py`", "- `loi\\a.py`, `loi\\b.py`, `dung\\`")  # mục 7 có nêu cũng không cho
    kho.git("add", "phieu")
    kho.git("commit", "-q", "-m", "Dieu phoi: hoan lat 1.3, noi muc 7")
    assert gac.gac_lat(kho.duong, "1.2") == []  # code của lát chưa ghi, tệp hoãn do điều phối ghi: xanh
    kho.thay(kho.bai, "cau=[1, 2, 3]", "cau=[1, 2]")
    hoan(kho, "lat 1.3 1.3", "cau 3 1.2")  # phiên của lát tự hoãn câu của mình
    kho.git("add", "-A")
    kho.git("commit", "-q", "-m", "1.2: tu hoan cau 3")
    loi = gac.gac_lat(kho.duong, "1.2")
    assert co(loi, "lần ghi của lát 1.2", "điều phối", "dung/hoan.tsv") and not co(loi, "câu 3")


@bai("T1.14", **N14)
def test_tep_hoan_cua_kho_that_dung_khuon_va_bang_phu_that_in_so_muc_hoan():
    assert gac.kiem_hoan(KHO) == []
    hang, loi = phu.doc_hoan(KHO / "dung" / "hoan.tsv")
    assert loi == []
    bc = phu.bao_cao(KHO / "goc", KHO / "kiem_thu", "1.2", hang)
    assert bc.do == [] and len(bc.hoan) <= len(hang)
    assert f", {len(bc.hoan)} mục hoãn, 0 chỗ đỏ." in phu.in_bao_cao(bc)
