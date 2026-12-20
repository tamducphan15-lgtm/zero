"""T1.36: kho khoá, tệp chìa, `khoa_tai_may` và thư mục dữ liệu chỉ cho tài khoản chạy lõi, SYSTEM và nhóm quản trị;
có thêm ai thì lõi không mở kho. Chép `khoa.sqlite` đi nơi khác mà không có chìa thì không giải được khoá nào.
Thiếu thư viện hay thiếu chìa thì từ chối lưu (30.20).

Phần thử bằng quyền thật: bài `test_quyen_that_*` cấp quyền đọc cho nhóm Everyone trên tệp, thư mục trong `tmp_path`.
Phần thử bằng danh sách quyền giả: bài `test_danh_sach_gia_*` đưa danh sách vào hàm thuần `nguoi_la`.

CHƯA PHỦ: cách giữ chìa theo tài khoản của Windows (phiếu 1.6 mục 3 điểm 6) chưa viết, xem bàn giao 1.6. Trên Windows
các bài về mã hoá ở đây thay hai hàm `goi`, `boc` của `loi.kho.chia` bằng bản giả (`giu_chia_gia`), chỉ để thử phần
mã hoá, phạm vi bộ não và phần từ chối; bài `test_windows_chua_co_cach_giu_chia_thi_tu_choi_luu` giữ sự thật hiện tại.
"""

import base64
import shutil
import sqlite3
import sys
from pathlib import Path

import pytest

from dung.phu import bai
from loi.hop_dong.chung import TuChoi, loi_cua
from loi.hop_dong.m6_cong_cu import Khoa

from .conftest import ma_kho_khoa

NHAN = dict(lat="1.6", ma=["30.20"], cau=[219], nguyen_ly=["P6", "C8.3"])
BI_MAT = "sk-bi-mat-bia-de-thu-0123456789"
TOI, SYSTEM, QUAN_TRI = "S-1-5-21-1-2-3-1001", "S-1-5-18", "S-1-5-32-544"
DAU_GIA = b"CHIA-GIA-CHI-DE-THU\n"


@pytest.fixture(autouse=True)
def giu_chia_gia(monkeypatch):
    """Windows chưa có cách giữ chìa thật: thay bằng bản giả đảo bit, không phải cách giữ chìa."""
    if sys.platform == "win32":
        from loi.kho import chia
        monkeypatch.setattr(chia, "goi", lambda tho: DAU_GIA + bytes(b ^ 0x5A for b in tho))
        monkeypatch.setattr(chia, "boc", lambda da_goi: bytes(b ^ 0x5A for b in da_goi[len(DAU_GIA):]))
    return monkeypatch


def _kho_co_chia(noi, anh):
    from loi.kho import kho_khoa
    kho_khoa.mo_kho_khoa(noi, anh, tao=True).dong()
    kho_khoa.tao_chia(noi, anh)
    return kho_khoa.mo_kho_khoa(noi, anh)


def _cat(kk, tao_ma, so=1, bo_nao=1, gia_tri=BI_MAT):
    return kk.cat(ma=tao_ma("khoa", so), luc=1_800_000_000_000, ket_noi="zalo_oa",
                  bo_nao=tao_ma("bo_nao", bo_nao) if bo_nao else None, gia_tri=gia_tri)


# ---------- quyền tệp: danh sách giả ----------


def _q(ai, cho=True, mat_na=0x120089):
    from loi.kho.quyen_tep import Quyen
    return Quyen(ai=ai, cho=cho, mat_na=mat_na)


@pytest.mark.parametrize("la", ["S-1-1-0", "S-1-5-32-545", "S-1-5-11", "S-1-5-21-1-2-3-1002", "S-1-5-21-9-9-9-500",
                                "S-1-5-32-546", "S-1-5-7", "khong_ro:5", "khac", "gid:100", "uid:0"])
@bai("T1.36", **NHAN)
def test_danh_sach_gia_co_nguoi_ngoai_thi_bi_chi_ra(la):
    from loi.kho.quyen_tep import nguoi_la
    ds = (_q(SYSTEM), _q(QUAN_TRI), _q(TOI), _q(la))
    assert [q.ai for q in nguoi_la(ds, TOI)] == [la]


@bai("T1.36", **NHAN)
def test_danh_sach_gia_chi_co_tai_khoan_chay_loi_system_quan_tri_thi_sach():
    from loi.kho.quyen_tep import nguoi_la
    assert nguoi_la((_q(SYSTEM), _q(QUAN_TRI), _q(TOI)), TOI) == ()
    assert nguoi_la((_q(TOI),), TOI) == ()
    # dòng cấm và dòng không cho quyền gì không làm ai "có quyền"
    assert nguoi_la((_q(TOI), _q("S-1-1-0", cho=False), _q("S-1-5-32-545", mat_na=0)), TOI) == ()
    # tài khoản chạy lõi là người khác thì chính "tôi" cũ thành người lạ
    assert [q.ai for q in nguoi_la((_q(TOI), _q(SYSTEM)), "S-1-5-21-1-2-3-1002")] == [TOI]
    assert nguoi_la((_q("uid:1000"),), "uid:1000") == ()


# ---------- quyền tệp: quyền thật trong tmp_path ----------


@bai("T1.36", **NHAN)
def test_quyen_that_thu_muc_du_lieu_moi_tao_la_sach_va_doc_duoc(noi, anh):
    from loi.kho import quyen_tep
    _kho_co_chia(noi, anh).dong()
    noi.khoa_tai_may.write_bytes(b"chia tai may bia")
    toi = quyen_tep.tai_khoan_chay_loi()
    for tep in (noi.goc, noi.khoa, noi.chia, noi.khoa_tai_may):
        ds = quyen_tep.doc_quyen(tep)
        assert ds, tep.name
        assert quyen_tep.nguoi_la(ds, toi) == (), f"{tep.name}: {ds}"
    assert quyen_tep.soat_noi(noi) == ()


@pytest.mark.parametrize("dich", ["khoa", "chia", "khoa_tai_may", "goc"])
@bai("T1.36", **NHAN)
def test_quyen_that_cap_them_cho_everyone_thi_khong_kho_nao_mo(noi, anh, mo_rong, dich):
    from loi.kho import kho_khoa, mo, quyen_tep
    from loi.kho.loi import QuyenTepLa
    _kho_co_chia(noi, anh).dong()
    mo.mo_he_thong(noi, anh, tao=True).dong()
    mo.mo_so_bo_nao(noi, anh, anh.bo_nao, tao=True).dong()
    mo.mo_rieng(noi, anh, anh.nguoi, tao=True).dong()
    noi.khoa_tai_may.write_bytes(b"chia tai may bia")
    tep = getattr(noi, dich)
    mo_rong(tep)
    assert quyen_tep.nguoi_la(quyen_tep.doc_quyen(tep), quyen_tep.tai_khoan_chay_loi())
    cac_lan = (lambda: kho_khoa.mo_kho_khoa(noi, anh), lambda: mo.mo_he_thong(noi, anh),
               lambda: mo.mo_so_bo_nao(noi, anh, anh.bo_nao), lambda: mo.mo_rieng(noi, anh, anh.nguoi))
    for lan in cac_lan:
        with pytest.raises(QuyenTepLa) as e:
            lan()
        assert any(tep.name in dong for dong in e.value.loi), e.value.loi  # lời báo nói rõ tệp nào, cho ai


@bai("T1.36", **NHAN)
def test_quyen_that_so_cua_bo_nao_bi_mo_rong_thi_chinh_so_do_khong_mo(noi, anh, mo_rong):
    from loi.kho import mo
    from loi.kho.loi import QuyenTepLa
    mo.mo_so_bo_nao(noi, anh, anh.bo_nao, tao=True).dong()
    mo_rong(noi.so_bo_nao(anh.bo_nao))
    with pytest.raises(QuyenTepLa):
        mo.mo_so_bo_nao(noi, anh, anh.bo_nao)


# ---------- chìa ----------


# Bản sửa 5: bài này đang giữ sự thật hiện tại của phần giữ chìa (câu 235, làm ngay trước lát 1.10 theo câu 240).
@bai("T1.36", lat="1.6", ma=["30.20"], cau=[219, 235, 240], nguyen_ly=["P6", "C8.3"])
def test_windows_chua_co_cach_giu_chia_thi_tu_choi_luu(noi, anh, tao_ma, giu_chia_gia):
    """Sự thật hiện tại, không phải đích: phần giữ chìa theo tài khoản Windows chưa viết thì kho khoá từ chối lưu,
    không cất chìa hay khoá ở dạng đọc được. Linux thì tệp chìa quyền 600."""
    from loi.kho import chia, kho_khoa
    from loi.kho.loi import ThieuChia
    giu_chia_gia.undo()
    kho_khoa.mo_kho_khoa(noi, anh, tao=True).dong()
    if sys.platform != "win32":
        kho_khoa.tao_chia(noi, anh)
        assert noi.chia.stat().st_mode & 0o777 == 0o600 and len(chia._doc_chia(noi.chia, "that", str(noi.goc), ma_kho_khoa(noi))) == 32
        return
    with pytest.raises(ThieuChia):
        kho_khoa.tao_chia(noi, anh)
    assert not noi.chia.exists()
    kk = kho_khoa.mo_kho_khoa(noi, anh)
    with pytest.raises(ThieuChia):
        _cat(kk, tao_ma)
    assert kk._nd.execute("SELECT count(*) FROM khoa").fetchone()[0] == 0
    kk.dong()


@bai("T1.36", **NHAN)
def test_tao_chia_khong_de_chia_dang_co_chi_anh_tao(noi, anh, tao_nguoi, tao_ma):
    from loi.kho import kho_khoa
    with pytest.raises(TuChoi):
        kho_khoa.mo_kho_khoa(noi, tao_nguoi("quan_ly", nguoi=2), tao=True)  # chỉ anh tạo kho khoá
    kk = _kho_co_chia(noi, anh)
    _cat(kk, tao_ma)
    truoc = noi.chia.read_bytes()
    for ai in (anh, tao_nguoi("quan_ly", nguoi=2)):
        with pytest.raises(TuChoi):
            kho_khoa.tao_chia(noi, ai)
    assert noi.chia.read_bytes() == truoc
    assert kk.mo(tao_ma("khoa", 1)) == BI_MAT
    kk.dong()


# ---------- cất và mở khoá ----------


@bai("T1.36", **NHAN)
def test_cat_roi_mo_lai_dung_tren_dia_chi_co_ban_ma_hoa(noi, anh, tao_ma):
    kk = _kho_co_chia(noi, anh)
    bg = _cat(kk, tao_ma)
    assert isinstance(bg, Khoa) and loi_cua(bg) == [] and BI_MAT not in bg.ban_ma_hoa
    assert kk.mo(bg.ma) == BI_MAT
    _cat(kk, tao_ma, gia_tri="gia-tri-nhap-lai")  # nhập lại đúng khoá đó
    assert kk.mo(bg.ma) == "gia-tri-nhap-lai"
    _cat(kk, tao_ma, gia_tri=BI_MAT)
    kk._nd.execute("PRAGMA wal_checkpoint(TRUNCATE)")
    kk.dong()
    for tep in noi.goc.rglob("*"):
        if tep.is_file():
            nd = tep.read_bytes()
            assert BI_MAT.encode() not in nd and base64.b64encode(BI_MAT.encode()) not in nd, tep.name
    dong = sqlite3.connect(noi.khoa).execute("SELECT ban_ma_hoa FROM khoa").fetchall()
    assert len(dong) == 1 and not dong[0][0].startswith(("plain", "enc:"))
    base64.b64decode(dong[0][0], validate=True)


@bai("T1.36", **NHAN)
def test_chep_khoa_sqlite_di_noi_khac_khong_co_chia_thi_khong_giai_duoc_khoa_nao(noi, anh, tao_ma, tmp_path):
    from loi.kho import kho_khoa
    from loi.kho.loi import ThieuChia
    from loi.kho.noi import NoiDuLieu
    kk = _kho_co_chia(noi, anh)
    for so in (1, 2, 3):
        _cat(kk, tao_ma, so=so)
    kk._nd.execute("PRAGMA wal_checkpoint(TRUNCATE)")
    kk.dong()
    cho_khac = NoiDuLieu(tmp_path / "cho_khac", tmp_path / "chia_cho_khac")  # bản sửa 5: thư mục chìa riêng, rỗng
    cho_khac.goc.mkdir(mode=0o700)
    cho_khac.thu_muc_chia.mkdir(mode=0o700)
    shutil.copy(noi.khoa, cho_khac.khoa)
    kk2 = kho_khoa.mo_kho_khoa(cho_khac, anh)
    for so in (1, 2, 3):
        with pytest.raises(ThieuChia) as e:
            kk2.mo(tao_ma("khoa", so))
        assert BI_MAT not in str(e.value)
    with pytest.raises(ThieuChia):  # thiếu chìa thì từ chối lưu
        _cat(kk2, tao_ma, so=4)
    assert set(kk2.soat()) == {tao_ma("khoa", s) for s in (1, 2, 3)}
    kk2.dong()
    with pytest.raises(TuChoi):  # kho đã có khoá mà mất chìa: không lặng lẽ làm chìa mới
        kho_khoa.tao_chia(cho_khac, anh)
    assert not cho_khac.chia.exists()
    nd = sqlite3.connect(cho_khac.khoa)
    assert nd.execute("SELECT count(*) FROM khoa").fetchone()[0] == 3
    nd.close()


@bai("T1.36", **NHAN)
def test_thieu_thu_vien_ma_hoa_thi_tu_choi_luu_khong_cat_dang_chu_thuong(noi, anh, tao_ma, monkeypatch):
    from loi.kho.loi import KhongMaHoaDuoc
    kk = _kho_co_chia(noi, anh)
    monkeypatch.setitem(sys.modules, "cryptography.hazmat.primitives.ciphers.aead", None)
    with pytest.raises(KhongMaHoaDuoc) as e:
        _cat(kk, tao_ma)
    assert BI_MAT not in str(e.value)
    assert kk._nd.execute("SELECT count(*) FROM khoa").fetchone()[0] == 0
    kk.dong()


@pytest.mark.parametrize("xau", ["", "   ", None, 12, b"bytes"])
@bai("T1.36", **NHAN)
def test_gia_tri_rong_hay_sai_kieu_khong_duoc_cat_de_len_khoa_dang_co(noi, anh, tao_ma, xau):
    kk = _kho_co_chia(noi, anh)
    _cat(kk, tao_ma)
    with pytest.raises(TuChoi):
        _cat(kk, tao_ma, gia_tri=xau)
    assert kk.mo(tao_ma("khoa", 1)) == BI_MAT
    kk.dong()


@bai("T1.36", **NHAN)
def test_khoa_cua_bo_nao_nao_chi_luot_cua_bo_nao_do_mo_duoc(noi, anh, tao_nguoi, tao_ma):
    from loi.kho import kho_khoa
    from loi.kho.loi import KhongGiaiDuoc
    kk = _kho_co_chia(noi, anh)
    _cat(kk, tao_ma, so=1, bo_nao=1)
    _cat(kk, tao_ma, so=2, bo_nao=None)  # khoá chung của cả hệ thống
    with pytest.raises(TuChoi):  # anh đang ở bộ não 1 thì không cất khoá cho bộ não 2
        _cat(kk, tao_ma, so=3, bo_nao=2)
    kk.dong()
    o_2 = kho_khoa.mo_kho_khoa(noi, tao_nguoi("quan_ly", bo_nao=2, nguoi=2))
    with pytest.raises(TuChoi):
        o_2.mo(tao_ma("khoa", 1))
    with pytest.raises(TuChoi):  # bản sửa 5 (điểm L4): khoá chung chỉ cấp chu mở, Quản lý của bộ não nào cũng không
        o_2.mo(tao_ma("khoa", 2))
    anh_o_2 = kho_khoa.mo_kho_khoa(noi, tao_nguoi("chu", bo_nao=2))
    assert anh_o_2.mo(tao_ma("khoa", 2)) == BI_MAT  # anh đang ở bộ não nào cũng mở được khoá chung
    with pytest.raises(TuChoi):  # nhưng khoá của bộ não 1 thì anh đang ở bộ não 2 cũng không mở
        anh_o_2.mo(tao_ma("khoa", 1))
    anh_o_2.dong()
    with pytest.raises(TuChoi):  # khoá chung chỉ anh cất
        _cat(o_2, tao_ma, so=4, bo_nao=None)
    with pytest.raises(TuChoi):
        o_2.mo(tao_ma("khoa", 99))
    # dời dòng sang bộ não 2 ngay trong tệp: bản mã hoá gắn với dòng cũ nên không giải được
    o_2._nd.execute("UPDATE khoa SET bo_nao = ? WHERE ma = ?", (tao_ma("bo_nao", 2), tao_ma("khoa", 1)))
    with pytest.raises(KhongGiaiDuoc) as e:
        o_2.mo(tao_ma("khoa", 1))
    assert BI_MAT not in str(e.value)
    assert o_2.soat() == (tao_ma("khoa", 1),)
    o_2.dong()


# ---------- thư mục chìa nằm ngoài gốc dữ liệu (bản sửa 5; mục NÊN SỬA 11 của báo cáo kiểm an toàn) ----------


@pytest.mark.parametrize("cho", ["trung", "trong", "trong_sau", "bao_goc", "tuong_doi", "chuoi", "hoa_khac"])
@bai("T1.36", **NHAN)
def test_thu_muc_chia_trung_hay_nam_trong_goc_du_lieu_thi_tu_choi(tmp_path, cho):
    from loi.kho.noi import NoiDuLieu
    goc = tmp_path / "du_lieu"
    goc.mkdir(mode=0o700)
    chia = {"trung": goc, "trong": goc / "chia", "trong_sau": goc / "bo_nao" / "chia", "bao_goc": tmp_path,
            "tuong_doi": Path("chia"), "chuoi": str(tmp_path / "chia"),
            "hoa_khac": Path(str(goc).upper()) / "chia"}[cho]
    if cho == "hoa_khac" and sys.platform != "win32":
        pytest.skip("chỉ Windows coi tên viết hoa khác là cùng một thư mục")
    with pytest.raises(TuChoi):
        NoiDuLieu(goc, chia)
    assert NoiDuLieu(goc, tmp_path / "chia").chia == tmp_path / "chia" / "chia_kho_khoa"


@bai("T1.36", **NHAN)
def test_thu_muc_chia_qua_loi_noi_hay_doan_hai_cham_vao_goc_du_lieu_thi_kho_khoa_khong_mo(noi, anh, tmp_path, loi_noi):
    from loi.kho import kho_khoa, mo
    from loi.kho.noi import NoiDuLieu
    kho_khoa.mo_kho_khoa(noi, anh, tao=True).dong()
    trong = noi.goc / "an"
    trong.mkdir(mode=0o700)
    noi_tat = tmp_path / "chia_noi"
    loi_noi(noi_tat, trong)  # tên ở ngoài gốc, ruột ở trong gốc
    (tmp_path / "x").mkdir()
    hai_cham = tmp_path / "x" / ".." / noi.goc.name / "an"
    ngoai = tmp_path / "chia_ngoai"
    ngoai.mkdir(mode=0o700)
    noi_ngoai = tmp_path / "chia_noi_ngoai"
    loi_noi(noi_ngoai, ngoai)  # lối nối trỏ ra ngoài gốc cũng không nhận: thư mục chìa phải là đường thật
    for chia in (noi_tat, hai_cham, noi_ngoai):
        gia = NoiDuLieu(noi.goc, chia)
        for lan in (lambda: kho_khoa.mo_kho_khoa(gia, anh), lambda: mo._mo_khoa(gia, anh),
                    lambda: kho_khoa.tao_chia(gia, anh)):
            with pytest.raises(TuChoi):
                lan()
    assert list(trong.iterdir()) == [] and list(ngoai.iterdir()) == [], "không tệp chìa nào sinh ra"


@bai("T1.36", **NHAN)
def test_thu_muc_chia_de_trong_hay_chua_co_thi_kho_khoa_khong_mo_cac_kho_khac_van_mo(tmp_path, anh):
    from loi.kho import kho_khoa, mo
    from loi.kho.loi import KhongCoThuMucChia, KhongMo
    from loi.kho.noi import NoiDuLieu
    assert issubclass(KhongCoThuMucChia, KhongMo)
    goc = tmp_path / "du_lieu"
    goc.mkdir(mode=0o700)
    trong = NoiDuLieu(goc)
    assert trong.thu_muc_chia is None and trong.chia is None
    chua_co = NoiDuLieu(goc, tmp_path / "chia_chua_co")
    for n in (trong, chua_co):
        for tao in (True, False):
            with pytest.raises(KhongCoThuMucChia):
                kho_khoa.mo_kho_khoa(n, anh, tao=tao)
            with pytest.raises(KhongCoThuMucChia):
                mo._mo_khoa(n, anh, tao=tao)
        with pytest.raises(KhongCoThuMucChia):
            kho_khoa.tao_chia(n, anh)
    assert list(goc.iterdir()) == [] and not (tmp_path / "chia_chua_co").exists(), "lõi không tự tạo thư mục chìa"
    for n in (trong, chua_co):  # ba loại kho kia không cần chìa
        mo.mo_he_thong(n, anh, tao=n is trong).dong()
        mo.mo_so_bo_nao(n, anh, anh.bo_nao, tao=n is trong).dong()
        mo.mo_rieng(n, anh, anh.nguoi, tao=n is trong).dong()


@bai("T1.36", **NHAN)
def test_tep_chia_o_thu_muc_chia_chep_ca_goc_du_lieu_khong_mang_theo_chia(noi, anh, tao_ma, tmp_path):
    """Mục NÊN SỬA 11: tệp chìa từng nằm ngay dưới gốc dữ liệu, sao lưu cả thư mục dữ liệu là sao luôn chìa. Nay chép
    nguyên gốc dữ liệu đi nơi khác thì không khoá nào giải được."""
    from loi.kho import kho_khoa
    from loi.kho.loi import ThieuChia
    from loi.kho.noi import NoiDuLieu
    kk = _kho_co_chia(noi, anh)
    _cat(kk, tao_ma)
    kk._nd.execute("PRAGMA wal_checkpoint(TRUNCATE)")
    kk.dong()
    assert noi.chia == noi.thu_muc_chia / "chia_kho_khoa" and noi.chia.is_file()
    assert not noi.chia.is_relative_to(noi.goc) and [p.name for p in noi.thu_muc_chia.iterdir()] == ["chia_kho_khoa"]
    da_goi = noi.chia.read_bytes()
    for tep in sorted(noi.goc.rglob("*")):
        assert "chia" not in tep.name, tep
        if tep.is_file():
            assert da_goi not in tep.read_bytes() and da_goi[-32:] not in tep.read_bytes(), tep.name
    ban = tmp_path / "sao_luu" / "du_lieu"
    shutil.copytree(noi.goc, ban)
    chia_rong = tmp_path / "sao_luu_chia"
    chia_rong.mkdir(mode=0o700)
    kk2 = kho_khoa.mo_kho_khoa(NoiDuLieu(ban, chia_rong), anh)
    with pytest.raises(ThieuChia) as e:
        kk2.mo(tao_ma("khoa", 1))
    assert BI_MAT not in str(e.value)
    assert kk2.soat() == (tao_ma("khoa", 1),)
    kk2.dong()
    kk3 = kho_khoa.mo_kho_khoa(noi, anh)  # ở chỗ cũ, có chìa, vẫn mở được
    assert kk3.mo(tao_ma("khoa", 1)) == BI_MAT
    kk3.dong()


# ---------- ai mở, ai cất (bản sửa 5; điểm L4 của báo cáo kiểm an toàn; token cá nhân theo câu 94) ----------

LUC = 1_800_000_000_000
TOKEN_X = "token-ca-nhan-bia-cua-nguoi-x-0123"
X = 5  # người X: Thành viên của bộ não 1, chủ tài khoản của một token cá nhân


def _cat_cho(kk, tao_ma, so, *, bo_nao=1, chu=None, ket_noi="gmail", gia_tri=BI_MAT):
    return kk.cat(ma=tao_ma("khoa", so), luc=LUC, ket_noi=ket_noi, gia_tri=gia_tri,
                  bo_nao=tao_ma("bo_nao", bo_nao) if bo_nao else None,
                  chu_tai_khoan=tao_ma("nguoi", chu) if chu else None)


def _kho_ba_khoa(noi, anh, tao_nguoi, tao_ma):
    """Khoá 1: khoá chung của cả hệ thống. Khoá 2: khoá của bộ não 1. Khoá 3: token cá nhân của X, chính X cất."""
    from loi.kho import kho_khoa
    kk = _kho_co_chia(noi, anh)
    _cat_cho(kk, tao_ma, 1, bo_nao=None, ket_noi="hang_model")
    _cat_cho(kk, tao_ma, 2, ket_noi="zalo_oa")
    kk.dong()
    cua_x = kho_khoa.mo_kho_khoa(noi, tao_nguoi("thanh_vien", nguoi=X))
    _cat_cho(cua_x, tao_ma, 3, chu=X, gia_tri=TOKEN_X)
    return cua_x


def _dong_khoa(noi):
    nd = sqlite3.connect(noi.khoa)
    try:
        return nd.execute("SELECT ma, ket_noi, bo_nao, chu_tai_khoan, ban_ma_hoa FROM khoa ORDER BY ma").fetchall()
    finally:
        nd.close()


def _thu(noi, nguoi, lam):
    """Mở kho khoá bằng ngữ cảnh `nguoi` rồi làm `lam`. Bị chặn ở bước mở hay ở bước làm đều ném ra ngoài."""
    from loi.kho import kho_khoa
    kk = kho_khoa.mo_kho_khoa(noi, nguoi)
    try:
        return lam(kk)
    finally:
        kk.dong()


@bai("T1.36", **NHAN)
def test_l4_ngu_canh_khach_khong_doc_khoa_chung_khong_doc_khong_ghi_de_token_cua_nguoi_khac(noi, anh, tao_nguoi,
                                                                                            tao_ma):
    """Đúng ba việc người kiểm an toàn đã chạy được bằng một ngữ cảnh cấp khach của bộ não (điểm L4): đọc khoá chung
    của cả hệ thống; đọc token gắn `chu_tai_khoan` của người X; ghi đè token đó bằng giá trị khác, cùng mã."""
    from loi.kho import kho_khoa, mo
    cua_x = _kho_ba_khoa(noi, anh, tao_nguoi, tao_ma)
    truoc = _dong_khoa(noi)
    khach = tao_nguoi("khach", bo_nao=1, nguoi=9)
    cac_viec = (lambda kk: kk.mo(tao_ma("khoa", 1)),  # đọc khoá chung
                lambda kk: kk.mo(tao_ma("khoa", 2)),  # đọc khoá của bộ não
                lambda kk: kk.mo(tao_ma("khoa", 3)),  # đọc token cá nhân của X
                lambda kk: _cat_cho(kk, tao_ma, 3, chu=X, gia_tri="token-cua-ke-khac"),  # ghi đè token của X
                lambda kk: _cat_cho(kk, tao_ma, 8, gia_tri="khoa-moi-cua-khach"),  # cất khoá mới
                lambda kk: _cat_cho(kk, tao_ma, 8, chu=9, gia_tri="khoa-moi-cua-khach"),
                lambda kk: kk.soat())
    for viec in cac_viec:
        with pytest.raises(TuChoi) as e:
            _thu(noi, khach, viec)
        assert BI_MAT not in str(e.value) and TOKEN_X not in str(e.value)
    with pytest.raises(TuChoi):  # cấp khach không mở kho khoá, kể cả để tạo
        kho_khoa.mo_kho_khoa(noi, khach, tao=True)
    try:  # cầm được kho trần của `mo.py` thì cũng không dựng được kho khoá trên đó
        tran = mo._mo_khoa(noi, khach)
    except TuChoi:
        tran = None
    if tran is not None:
        with pytest.raises(TuChoi):
            kho_khoa.KhoKhoa(tran, noi)
        tran.dong()
    assert _dong_khoa(noi) == truoc, "không dòng nào bị đổi, không dòng nào thêm"
    assert cua_x.mo(tao_ma("khoa", 3)) == TOKEN_X
    cua_x.dong()


@pytest.mark.parametrize("cap", ["quan_ly", "thanh_vien", "chi_hoi"])
@bai("T1.36", **NHAN)
def test_khoa_chung_chi_cap_chu_mo_thanh_vien_chi_hoi_quan_ly_bi_tu_choi(noi, anh, tao_nguoi, tao_ma, cap):
    _kho_ba_khoa(noi, anh, tao_nguoi, tao_ma).dong()
    truoc = _dong_khoa(noi)
    for bo_nao in (1, 2):
        ai = tao_nguoi(cap, bo_nao=bo_nao, nguoi=4)
        with pytest.raises(TuChoi) as e:
            _thu(noi, ai, lambda kk: kk.mo(tao_ma("khoa", 1)))
        assert BI_MAT not in str(e.value)
        with pytest.raises(TuChoi):  # và không cất, không cất đè khoá chung
            _thu(noi, ai, lambda kk: _cat_cho(kk, tao_ma, 1, bo_nao=None, ket_noi="hang_model", gia_tri="de"))
    assert _dong_khoa(noi) == truoc
    for bo_nao in (1, 2):  # anh đang ở bộ não nào cũng mở được khoá chung
        assert _thu(noi, tao_nguoi("chu", bo_nao=bo_nao), lambda kk: kk.mo(tao_ma("khoa", 1))) == BI_MAT


@bai("T1.36", **NHAN)
def test_token_ca_nhan_chi_luot_cua_chinh_chu_tai_khoan_mo_duoc(noi, anh, tao_nguoi, tao_ma):
    """Câu 94: email, lịch cá nhân chỉ chủ tài khoản. Anh, Quản lý, người khác cùng bộ não đều không mở được token
    của X; chính X đang ở bộ não khác cũng không."""
    cua_x = _kho_ba_khoa(noi, anh, tao_nguoi, tao_ma)
    nguoi_khac = (anh, tao_nguoi("quan_ly", nguoi=2), tao_nguoi("thanh_vien", nguoi=6), tao_nguoi("chi_hoi", nguoi=7),
                  tao_nguoi("thanh_vien", bo_nao=2, nguoi=X), tao_nguoi("chu", bo_nao=2))
    for ai in nguoi_khac:
        with pytest.raises(TuChoi) as e:
            _thu(noi, ai, lambda kk: kk.mo(tao_ma("khoa", 3)))
        assert TOKEN_X not in str(e.value), ai
    assert cua_x.mo(tao_ma("khoa", 3)) == TOKEN_X
    # người cùng bộ não vẫn mở được khoá của bộ não (không gắn chủ tài khoản); bộ não khác thì không
    assert _thu(noi, tao_nguoi("thanh_vien", nguoi=6), lambda kk: kk.mo(tao_ma("khoa", 2))) == BI_MAT
    with pytest.raises(TuChoi):
        _thu(noi, tao_nguoi("quan_ly", bo_nao=2, nguoi=2), lambda kk: kk.mo(tao_ma("khoa", 2)))
    cua_x.dong()


@bai("T1.36", **NHAN)
def test_cat_khong_bao_gio_ghi_de_dong_co_san_cua_nguoi_khac(noi, anh, tao_nguoi, tao_ma):
    cua_x = _kho_ba_khoa(noi, anh, tao_nguoi, tao_ma)
    truoc = _dong_khoa(noi)
    quan_ly, ban = tao_nguoi("quan_ly", nguoi=2), tao_nguoi("thanh_vien", nguoi=6)
    for ai in (anh, quan_ly, ban, tao_nguoi("chi_hoi", nguoi=7)):
        de = (lambda kk: _cat_cho(kk, tao_ma, 3, chu=X, gia_tri="de-len-token-cua-x"),  # đúng dòng của X
              lambda kk: _cat_cho(kk, tao_ma, 3, gia_tri="de"),  # cùng mã, bỏ chủ tài khoản
              lambda kk: _cat_cho(kk, tao_ma, 3, chu=int(ai.nguoi[-2:]), gia_tri="de"),  # cùng mã, nhận là của mình
              lambda kk: _cat_cho(kk, tao_ma, 7, chu=X, gia_tri="dat-token-vao-ten-x"))  # dòng mới mang tên X
        for viec in de:
            with pytest.raises(TuChoi):
                _thu(noi, ai, viec)
    assert _dong_khoa(noi) == truoc
    assert cua_x.mo(tao_ma("khoa", 3)) == TOKEN_X
    _cat_cho(cua_x, tao_ma, 3, chu=X, gia_tri="x-tu-nhap-lai")  # chính chủ tài khoản thì nhập lại được
    assert cua_x.mo(tao_ma("khoa", 3)) == "x-tu-nhap-lai"
    cua_x.dong()


@bai("T1.36", **NHAN)
def test_cat_khoa_cua_bo_nao_doi_quan_ly_hoac_chu_dang_o_bo_nao_do_hoac_chinh_chu_tai_khoan(noi, anh, tao_nguoi,
                                                                                         tao_ma):
    _kho_ba_khoa(noi, anh, tao_nguoi, tao_ma).dong()
    truoc = _dong_khoa(noi)
    khong_duoc = (tao_nguoi("thanh_vien", nguoi=6), tao_nguoi("chi_hoi", nguoi=7),  # không phải Quản lý
                  tao_nguoi("quan_ly", bo_nao=2, nguoi=2), tao_nguoi("chu", bo_nao=2))  # đang ở bộ não khác
    for ai in khong_duoc:
        for so in (2, 10):  # cất đè khoá của bộ não, và cất khoá mới của bộ não
            with pytest.raises(TuChoi):
                _thu(noi, ai, lambda kk: _cat_cho(kk, tao_ma, so, ket_noi="zalo_oa", gia_tri="khong-duoc"))
    assert _dong_khoa(noi) == truoc
    quan_ly, ban = tao_nguoi("quan_ly", nguoi=2), tao_nguoi("thanh_vien", nguoi=6)
    _thu(noi, quan_ly, lambda kk: _cat_cho(kk, tao_ma, 10, ket_noi="pos", gia_tri="khoa-quan-ly-cat"))
    _thu(noi, anh, lambda kk: _cat_cho(kk, tao_ma, 11, ket_noi="ads", gia_tri="khoa-anh-cat"))
    _thu(noi, ban, lambda kk: _cat_cho(kk, tao_ma, 12, chu=6, gia_tri="token-cua-chinh-ban"))  # chính chủ tài khoản
    assert _thu(noi, ban, lambda kk: kk.mo(tao_ma("khoa", 10))) == "khoa-quan-ly-cat"
    assert _thu(noi, ban, lambda kk: kk.mo(tao_ma("khoa", 12))) == "token-cua-chinh-ban"
    with pytest.raises(TuChoi):
        _thu(noi, quan_ly, lambda kk: kk.mo(tao_ma("khoa", 12)))


@pytest.mark.parametrize("bo_nao", [None, 1])
@bai("T1.36", **NHAN)
def test_dong_khoa_cua_loi_ham_mo_cong_khai_tu_choi_voi_moi_nguoi(noi, anh, tao_nguoi, tao_ma, bo_nao):
    """Dòng `ket_noi` là loi (khoá của lõi): hàm mở và hàm cất công khai từ chối với mọi ngữ cảnh, kể cả cấp chu.
    Bài tự ghi một dòng loi mã hoá đúng cách thẳng vào tệp, vì chưa có lối riêng của lõi (phiên nối 1.6e)."""
    from loi.kho import kho_khoa
    kk = _kho_co_chia(noi, anh)
    ma_loi, bi_mat_goc = tao_ma("khoa", 20), "bi-mat-goc-bia-cua-loi-0123456789"
    ma_bo_nao = tao_ma("bo_nao", bo_nao) if bo_nao else None
    so = bytes(range(kho_khoa.DAI_SO_NGAU_NHIEN))
    ban_ma = so + kho_khoa._may_ma(kk._chia()).encrypt(so, bi_mat_goc.encode(),
                                                      kho_khoa._gan_voi(ma_loi, "loi", ma_bo_nao, None))
    kk._nd.execute("INSERT INTO khoa (ma, luc_tao, ban, ket_noi, bo_nao, chu_tai_khoan, ban_ma_hoa) "
                  "VALUES (?, ?, ?, 'loi', ?, NULL, ?)",
                  (ma_loi, LUC, Khoa.BAN, ma_bo_nao, base64.b64encode(ban_ma).decode("ascii")))
    kk.dong()
    truoc = _dong_khoa(noi)
    for cap in ("chu", "quan_ly", "thanh_vien", "chi_hoi"):
        for o in (1, 2):
            ai = tao_nguoi(cap, bo_nao=o, nguoi=1 if cap == "chu" else 4)
            with pytest.raises(TuChoi) as e:
                _thu(noi, ai, lambda kk: kk.mo(ma_loi))
            assert bi_mat_goc not in str(e.value)
            for so_moi in (20, 21):  # cất đè dòng loi, và cất một dòng loi mới
                with pytest.raises(TuChoi):
                    _thu(noi, ai, lambda kk: _cat_cho(kk, tao_ma, so_moi, bo_nao=bo_nao, ket_noi="loi", gia_tri="de"))
    assert _dong_khoa(noi) == truoc


@bai("T1.36", **NHAN)
def test_soat_chi_ke_khoa_ma_nguoi_dang_dung_duoc_mo(noi, anh, tao_nguoi, tao_ma):
    _kho_ba_khoa(noi, anh, tao_nguoi, tao_ma).dong()
    noi.chia.rename(noi.chia.with_name("chia_da_mat"))  # mất chìa: khoá nào cũng phải nhập lại
    ke = lambda ai: set(_thu(noi, ai, lambda kk: kk.soat()))  # noqa: E731
    assert ke(anh) == {tao_ma("khoa", 1), tao_ma("khoa", 2)}  # token cá nhân của X không kê cho anh
    assert ke(tao_nguoi("thanh_vien", nguoi=X)) == {tao_ma("khoa", 2), tao_ma("khoa", 3)}
    assert ke(tao_nguoi("quan_ly", bo_nao=2, nguoi=2)) == set()
    assert ke(tao_nguoi("chu", bo_nao=2)) == {tao_ma("khoa", 1)}


# ---------- quyền tệp: chủ của tệp, và các tệp đi kèm (bản sửa 5; mục NÊN SỬA 10) ----------

CHU_LA = "S-1-5-21-9-9-9-1002" if sys.platform == "win32" else "uid:4242"


@bai("T1.36", **NHAN)
def test_chu_cua_tep_chi_duoc_la_tai_khoan_chay_loi_system_nhom_quan_tri():
    from loi.kho.quyen_tep import chu_la
    for chu in (TOI, SYSTEM, QUAN_TRI):
        assert chu_la(chu, TOI) is False
    for chu in ("S-1-5-21-1-2-3-1002", "S-1-1-0", "S-1-5-32-545", "khong_ro:chu", "", None, "uid:0"):
        assert chu_la(chu, TOI) is True, chu
    assert chu_la("uid:1000", "uid:1000") is False and chu_la("uid:0", "uid:1000") is True


def _dung_du_kho(noi, anh):
    from loi.kho import kho_khoa, mo
    _kho_co_chia(noi, anh).dong()
    mo.mo_he_thong(noi, anh, tao=True).dong()
    mo.mo_so_bo_nao(noi, anh, anh.bo_nao, tao=True).dong()
    mo.mo_rieng(noi, anh, anh.nguoi, tao=True).dong()
    return {"khoa": lambda: kho_khoa.mo_kho_khoa(noi, anh), "he_thong": lambda: mo.mo_he_thong(noi, anh),
            "bo_nao": lambda: mo.mo_so_bo_nao(noi, anh, anh.bo_nao), "rieng": lambda: mo.mo_rieng(noi, anh, anh.nguoi)}


def _khong_mo_vi(tep, cac_lan, chu=""):
    from loi.kho.loi import QuyenTepLa
    for ten, lan in cac_lan.items():
        with pytest.raises(QuyenTepLa) as e:
            lan()
        assert any(dong.startswith(f"{tep}: ") and chu in dong for dong in e.value.loi), (ten, e.value.loi)


@pytest.mark.parametrize("dich", ["goc", "khoa", "chia", "thu_muc_chia", "he_thong"])
@bai("T1.36", **NHAN)
def test_chu_cua_tep_la_tai_khoan_khac_thi_kho_khong_mo_du_danh_sach_quyen_sach(noi, anh, monkeypatch, dich):
    """Mục NÊN SỬA 10: tệp do tài khoản khác làm chủ mà danh sách quyền sạch thì trước đây vẫn qua. Đổi chủ thật cần
    quyền riêng của máy, nên bài thay kết quả đọc chủ của đúng một tệp; danh sách quyền vẫn là bản đọc thật."""
    from loi.kho import quyen_tep
    cac_lan = _dung_du_kho(noi, anh)
    toi, tep = quyen_tep.tai_khoan_chay_loi(), getattr(noi, dich)
    chu_that = quyen_tep.doc_chu(tep)
    assert quyen_tep.chu_la(chu_that, toi) is False, chu_that
    assert quyen_tep.nguoi_la(quyen_tep.doc_quyen(tep), toi) == ()
    that = quyen_tep.doc_chu_va_quyen
    monkeypatch.setattr(quyen_tep, "doc_chu_va_quyen",
                        lambda duong: (CHU_LA, that(duong)[1]) if duong == tep else that(duong))
    if dich == "he_thong":
        cac_lan = {"he_thong": cac_lan["he_thong"]}
    _khong_mo_vi(tep, cac_lan, chu=CHU_LA)
    assert any("chủ" in dong for dong in quyen_tep.soat_noi(noi, [tep]))


@pytest.mark.parametrize("dich", ["thung_rac", "cau_hinh", "cau_hinh_truoc", "thu_muc_chia", "khoa-wal", "khoa-shm",
                                  "khoa.truoc", "he_thong-wal", "he_thong-shm", "he_thong.truoc"])
@bai("T1.36", **NHAN)
def test_quyen_that_tep_di_kem_bi_mo_rong_thi_kho_khong_mo(noi, anh, mo_rong, dich):
    """Mục NÊN SỬA 10: tệp `-wal`, `-shm`, bản `.truoc-*`, thư mục `thung_rac`, `cau_hinh.json`, thư mục chìa chưa
    từng được xét. Tệp đi kèm của kho khoá và các thứ ở gốc chặn mọi kho; tệp đi kèm của một kho chặn chính kho đó."""
    from loi.kho import cau_hinh, kho_khoa, mo, quyen_tep
    cac_lan = _dung_du_kho(noi, anh)
    giu = None
    if dich in ("thung_rac", "thu_muc_chia"):
        tep = getattr(noi, dich)
        tep.mkdir(mode=0o700, exist_ok=True)
    elif dich.startswith("cau_hinh"):
        cau_hinh.ghi_cau_hinh(noi.cau_hinh, {"cong": 1})
        cau_hinh.ghi_cau_hinh(noi.cau_hinh, {"cong": 2}, nguoi=anh)
        tep = noi.cau_hinh if dich == "cau_hinh" else cau_hinh.cac_ban(noi.cau_hinh)[1]
    else:
        ten_kho, duoi = dich[:-4] if dich[-4] == "-" else dich[:-6], dich[-4:] if dich[-4] == "-" else ".truoc-0002"
        kho = getattr(noi, ten_kho)
        tep = kho.with_name(kho.name + duoi)
        if duoi == ".truoc-0002":
            tep.write_bytes(b"ban sao bia truoc khi doi khuon")
        else:  # tệp -wal, -shm chỉ còn khi có kết nối đang mở
            giu = kho_khoa.mo_kho_khoa(noi, anh) if ten_kho == "khoa" else mo.mo_he_thong(noi, anh)
            (giu._nd if ten_kho == "khoa" else giu.nd).execute("CREATE TABLE IF NOT EXISTS bia_cua_bai (x TEXT)")
        if ten_kho == "he_thong":
            cac_lan = {"he_thong": cac_lan["he_thong"]}
    assert tep.exists(), tep
    assert quyen_tep.soat_noi(noi, [noi.he_thong]) == ()
    mo_rong(tep)
    try:
        _khong_mo_vi(tep, cac_lan)
    finally:
        if giu is not None:
            giu.dong()
