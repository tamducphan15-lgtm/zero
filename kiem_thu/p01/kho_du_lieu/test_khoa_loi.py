"""T1.36, T1.16 (bản sửa thiết kế số 6, phiên nối 1.6f): khoá của lõi, đường tạo lần đầu không cần người, lối riêng
trả khoá con, hàm soát lúc khởi động, dấu của tệp chìa.

Hai lối ở đây KHÔNG ĐÒI NGƯỜI, nên mỗi lối có bài riêng giữ nó hẹp:
- Đường tạo lần đầu không dùng lại được: đã có kho hệ thống, kho khoá đã có dòng, hay đã có tệp chìa thì từ chối, không
  ghi đè gì. Nó không phải lối để ai đó thay bí mật của lõi về sau.
- Lối riêng lấy khoá con và hàm soát: bài quét trên mọi thư mục sản phẩm giữ rằng ngoài `loi\\kho\\` chỉ lối khởi
  động và bước cài đặt dưới `loi\\may_chu\\` (lát 1.10) được gọi.

Trên Windows chưa có cách giữ chìa thật: bài dùng chìa giả của bài kho khoá (`giu_chia_gia`). Mọi dữ liệu ở `tmp_path`.
"""

import ast
import hashlib
import hmac
import inspect
import shutil
import sqlite3
from pathlib import Path

import pytest

from dung.phu import bai
from kiem_thu.p01.kho_du_lieu.test_kho_khoa import giu_chia_gia  # noqa: F401  chìa giả của bài, như tệp bài kho khoá
from loi.hop_dong.chung import TuChoi
from loi.hop_dong.m6_cong_cu import Khoa

from .conftest import TEN_THU, lay_lai_khoa_con, ma, ma_kho_khoa, quen_tep_chia

NHAN = dict(lat="1.6", ma=["30.20"], cau=[219], nguyen_ly=["P6", "C8.3"])
NHAN_MO = dict(lat="1.6", ma=["35.69"], cau=[11], nguyen_ly=["P6"])
NHAN_DAU = dict(lat="1.6", ma=["30.20"], cau=[237, 248], nguyen_ly=["P6", "C8.3"])
KHO_GOC = Path(__file__).resolve().parents[3]
KHONG_SAN_PHAM = {"bo_bai", "dung", "goc", "kiem_thu", "phieu", "thu"}
LUC = 1_800_000_000_000
MA_LOI = ma("khoa", 900)
BI_MAT = "sk-bi-mat-bia-de-thu-0123456789"
VIEC = ("bam_dinh_danh", "ky_kiem_ngan", "ky_moc_vet", "ma_hoa_dang_nhap")


def _cai(noi, ma_dong=MA_LOI):
    from loi.kho import khoa_loi
    return khoa_loi.cai_dat_khoa_loi_lan_dau(noi, ma=ma_dong, luc=LUC)


def _bon_khoa(noi) -> dict:
    """Bốn khoá con của một gốc. GÁN ĐÈ CỦA BÀI: đặt lại chốt "mỗi việc lấy một lần" (phiên nối 1.6g, S1) trước khi
    lấy, vì các bài ở đây so khoá con trước và sau một thao tác trong cùng một lần chạy bài."""
    from loi.kho import khoa_loi
    lay_lai_khoa_con()
    return {v: khoa_loi.khoa_con_cua_loi(noi, v) for v in VIEC}


def _dong(noi) -> list:
    if not noi.khoa.exists():
        return []
    nd = sqlite3.connect(noi.khoa)
    try:
        return nd.execute("SELECT ma, luc_tao, ban, ket_noi, bo_nao, chu_tai_khoan, ban_ma_hoa FROM khoa "
                          "ORDER BY ma").fetchall()
    finally:
        nd.close()


def _anh_chup(noi) -> tuple:
    """Mọi thứ đường tạo lần đầu có thể đụng: tên tệp dưới gốc và dưới thư mục chìa, nội dung tệp chìa, các dòng."""
    cay = sorted(p.relative_to(noi.goc).as_posix() for p in noi.goc.rglob("*") if not p.name.endswith(("-wal", "-shm")))
    chia = sorted((p.name, p.read_bytes() if p.is_file() else None) for p in noi.thu_muc_chia.iterdir())
    return cay, chia, _dong(noi)


def _noi_moi(goc: Path, chia: Path):
    from loi.kho.noi import NoiDuLieu
    goc.mkdir(mode=0o700, parents=True, exist_ok=True)
    chia.mkdir(mode=0o700, parents=True, exist_ok=True)
    return NoiDuLieu(goc, chia)


def _cat(noi, nguoi, so=1, bo_nao=None, gia_tri=BI_MAT):
    from loi.kho import kho_khoa
    kk = kho_khoa.mo_kho_khoa(noi, nguoi)
    try:
        return kk.cat(ma=ma("khoa", so), luc=LUC, ket_noi="hang_model", gia_tri=gia_tri, bo_nao=bo_nao)
    finally:
        kk.dong()


def _mo_khoa(noi, nguoi, so=1) -> str:
    from loi.kho import kho_khoa
    kk = kho_khoa.mo_kho_khoa(noi, nguoi)
    try:
        return kk.mo(ma("khoa", so))
    finally:
        kk.dong()


# ---------- (c) đường tạo lần đầu ----------


@bai("T1.36", **NHAN)
def test_goc_trong_cai_dat_ra_du_ba_thu_kho_khoa_tep_chia_dong_khoa_cua_loi(noi):
    assert _cai(noi) is None, "đường tạo lần đầu không trả gì: không bí mật, không kho, không kết nối"
    assert noi.khoa.is_file() and noi.chia.is_file()
    (dong,) = _dong(noi)
    assert dong[:6] == (MA_LOI, LUC, Khoa.BAN, "loi", None, None)
    assert Khoa(ma=dong[0], luc_tao=dong[1], ban=dong[2], ket_noi=dong[3], ban_ma_hoa=dong[6]).luat() == []
    assert not noi.he_thong.exists(), "kho hệ thống không do đường tạo lần đầu tạo"
    assert sorted(p.name for p in noi.thu_muc_chia.iterdir()) == ["chia_kho_khoa"]


@bai("T1.36", **NHAN)
def test_cai_dat_lan_hai_tu_choi_va_khong_doi_gi(noi):
    _cai(noi)
    truoc, khoa_truoc = _anh_chup(noi), _bon_khoa(noi)
    for ma_dong in (MA_LOI, ma("khoa", 901)):
        with pytest.raises(TuChoi):
            _cai(noi, ma_dong)
    assert _anh_chup(noi) == truoc and _bon_khoa(noi) == khoa_truoc


@pytest.mark.parametrize("ca", ["co_kho_he_thong", "kho_khoa_co_dong", "kho_khoa_co_dong_mat_chia", "co_tep_chia",
                                "co_tep_chia_chua_co_kho", "tep_chia_la_thu_muc", "kho_he_thong_va_kho_khoa_trong"])
@bai("T1.36", **NHAN)
def test_cai_dat_khong_dung_lai_duoc_da_co_kho_he_thong_kho_khoa_co_dong_hay_tep_chia_thi_tu_choi(noi, anh, ca):
    """Bốn ca của phiếu (gốc trống, lần hai, kho đã có khoá, gốc đã có kho hệ thống) và các ca cạnh chúng. Lối này
    không ghi đè gì: sau mỗi lần từ chối, mọi tệp và mọi dòng còn nguyên."""
    from loi.kho import kho_khoa, mo
    if ca in ("co_kho_he_thong", "kho_he_thong_va_kho_khoa_trong"):
        mo.mo_he_thong(noi, anh, tao=True).dong()
    if ca in ("kho_khoa_co_dong", "kho_khoa_co_dong_mat_chia", "co_tep_chia", "kho_he_thong_va_kho_khoa_trong"):
        kho_khoa.mo_kho_khoa(noi, anh, tao=True).dong()
    if ca in ("kho_khoa_co_dong", "kho_khoa_co_dong_mat_chia", "co_tep_chia"):
        kho_khoa.tao_chia(noi, anh)
    if ca.startswith("kho_khoa_co_dong"):
        _cat(noi, anh)
    if ca == "kho_khoa_co_dong_mat_chia":
        noi.chia.rename(noi.thu_muc_chia / "chia_da_mat")  # kho còn khoá mà mất chìa: không lặng lẽ làm chìa mới
    if ca == "co_tep_chia_chua_co_kho":
        noi.chia.write_bytes(b"tep chia cua lan cai truoc, bai bia")
    if ca == "tep_chia_la_thu_muc":
        noi.chia.mkdir()
    truoc = _anh_chup(noi)
    with pytest.raises(TuChoi):
        _cai(noi)
    assert _anh_chup(noi) == truoc
    assert all(d[3] != "loi" for d in _dong(noi)), "không dòng khoá của lõi nào được ghi"


@bai("T1.36", **NHAN)
def test_kho_khoa_da_co_ma_chua_co_dong_nao_chua_co_chia_chua_co_chu_thi_cai_dat_duoc(noi, anh):
    """Lần cài trước dừng giữa chừng (ví dụ chưa có cách giữ chìa) để lại một kho khoá trống: chạy lại được."""
    from loi.kho import kho_khoa
    kho_khoa.mo_kho_khoa(noi, anh, tao=True).dong()
    _cai(noi)
    assert [d[3] for d in _dong(noi)] == ["loi"] and noi.chia.is_file() and len(set(_bon_khoa(noi).values())) == 4


@pytest.mark.parametrize("hong_o", ["goi_chia", "ma_hoa", "ghi_dong"])
@bai("T1.36", **NHAN)
def test_cai_dat_hong_giua_chung_thi_khong_de_lai_chia_hay_dong_do_dang_chay_lai_duoc(noi, monkeypatch, hong_o):
    """Không có cách giữ chìa (sự thật của Windows trước phiên 1.6e), thiếu thư viện mã hoá, hay mã dòng sai khuôn:
    từ chối, không để lại tệp chìa mồ côi (nó sẽ khoá luôn đường tạo lần đầu), không dòng nào. Sửa xong chạy lại được."""
    from loi.kho import chia, kho_khoa
    from loi.kho.loi import KhongMaHoaDuoc, LoiKho, ThieuChia
    ma_dong = MA_LOI
    with monkeypatch.context() as m:
        if hong_o == "goi_chia":
            def khong_goi(tho):
                raise ThieuChia("bài: chưa có cách giữ chìa")
            m.setattr(chia, "goi", khong_goi)
        elif hong_o == "ma_hoa":
            def khong_ma(chia_tho):
                raise KhongMaHoaDuoc("bài: thiếu thư viện mã hoá")
            m.setattr(kho_khoa, "_may_ma", khong_ma)
        else:
            ma_dong = "khong-phai-ma"
        with pytest.raises((LoiKho, TuChoi)):
            _cai(noi, ma_dong)
    assert _dong(noi) == [] and list(noi.thu_muc_chia.iterdir()) == []
    _cai(noi)
    assert [d[3] for d in _dong(noi)] == ["loi"] and noi.chia.is_file()


@bai("T1.36", **NHAN)
def test_cai_dat_khong_nhan_nguoi_khong_nhan_noi_du_lieu_sai_khong_tu_tao_thu_muc(tmp_path, anh):
    from loi.kho import khoa_loi
    from loi.kho.loi import KhongMo
    from loi.kho.noi import NoiDuLieu
    assert list(inspect.signature(khoa_loi.cai_dat_khoa_loi_lan_dau).parameters) == ["noi", "ma", "luc"]
    for sai in (None, anh, str(tmp_path), tmp_path):
        with pytest.raises(TuChoi):
            _cai(sai)
    goc, chia = tmp_path / "du_lieu", tmp_path / "chia"
    for noi in (NoiDuLieu(goc, chia), NoiDuLieu(goc)):  # chưa có thư mục nào; rồi nơi dữ liệu không có thư mục chìa
        with pytest.raises((KhongMo, TuChoi)):
            _cai(noi)
        goc.mkdir(exist_ok=True)
    assert not chia.exists() and list(goc.iterdir()) == [], "lõi không tự tạo gốc dữ liệu, thư mục chìa"


# ---------- (a) bốn khoá con ----------


@bai("T1.36", **NHAN)
def test_bon_khoa_con_khac_nhau_goi_lai_khong_doi_khong_tra_bi_mat_goc(noi, anh):
    from loi.kho import chia, kho_khoa, khoa_loi
    assert khoa_loi.VIEC == VIEC
    _cai(noi)
    mot, hai = _bon_khoa(noi), _bon_khoa(noi)
    assert mot == hai, "gọi lại không đổi"
    assert all(type(k) is bytes and len(k) == 32 for k in mot.values())
    assert len(set(mot.values())) == 4, "bốn khoá con khác nhau"
    # bài tự giải dòng loi bằng chìa để có bí mật gốc: 32 byte, và không khoá con nào là nó
    (dong,) = _dong(noi)
    may = kho_khoa._may_ma(chia._doc_chia(noi.chia, "that", str(noi.goc), ma_kho_khoa(noi)))
    goc = khoa_loi._bi_mat_goc(may, dong)
    assert type(goc) is bytes and len(goc) == 32 and goc not in mot.values()
    assert mot == {v: hmac.new(goc, khoa_loi._NHAN[v], hashlib.sha256).digest() for v in VIEC}
    assert len(set(khoa_loi._NHAN.values())) == 4 and set(khoa_loi._NHAN) == set(VIEC)
    # hai lần cài đặt ở hai gốc ra hai bí mật khác nhau
    khac = _noi_moi(noi.goc.parent / "goc_khac", noi.goc.parent / "chia_khac")
    _cai(khac)
    assert set(_bon_khoa(khac).values()).isdisjoint(mot.values())
    for sai in ("", "bi_mat_goc", "loi", None, 0, b"bam_dinh_danh", "BAM_DINH_DANH"):
        with pytest.raises(TuChoi):
            khoa_loi.khoa_con_cua_loi(noi, sai)
    for sai in (None, anh, str(noi.goc)):
        with pytest.raises(TuChoi):
            khoa_loi.khoa_con_cua_loi(sai, "bam_dinh_danh")


@bai("T1.36", **NHAN)
def test_mat_chia_lech_chia_hay_dong_bi_sua_thi_khong_lay_duoc_khoa_con_nao(noi, tmp_path):
    from loi.kho import khoa_loi
    from loi.kho.loi import KhongGiaiDuoc, ThieuChia
    _cai(noi)
    truoc = _bon_khoa(noi)
    giu = noi.thu_muc_chia / "chia_da_mat"
    noi.chia.rename(giu)
    for v in VIEC:
        with pytest.raises(ThieuChia):
            khoa_loi.khoa_con_cua_loi(noi, v)
    # chìa của một lần cài đặt khác: từ phiên nối 1.6g tệp chìa gắn mã riêng của kho khoá nó phục vụ, nên bị từ chối
    # ngay lúc bóc (trước đây bóc được rồi mới hỏng ở bước giải); không trả khoá con sai
    khac = _noi_moi(tmp_path / "goc_khac", tmp_path / "chia_khac")
    _cai(khac)
    shutil.copyfile(khac.chia, noi.chia)
    for v in VIEC:
        with pytest.raises(ThieuChia):
            khoa_loi.khoa_con_cua_loi(noi, v)
    noi.chia.unlink()
    # tệp chìa đúng dấu, đúng mã riêng của kho này mà chìa bên trong là chìa khác: không giải được
    from loi.kho import chia
    chia._tao_chia_tep(noi.chia, "that", str(noi.goc), ma_kho_khoa(noi))
    for v in VIEC:
        with pytest.raises(KhongGiaiDuoc):
            khoa_loi.khoa_con_cua_loi(noi, v)
    noi.chia.unlink()
    giu.rename(noi.chia)
    assert _bon_khoa(noi) == truoc
    # dời dòng loi sang một bộ não: không còn là khoá của lõi
    nd = sqlite3.connect(noi.khoa)
    nd.execute("DROP TRIGGER IF EXISTS khoa_khong_sua")
    nd.execute("UPDATE khoa SET bo_nao = ?", (ma("bo_nao", 1),))
    nd.commit()
    nd.close()
    for v in VIEC:
        with pytest.raises(khoa_loi.ChuaCoKhoaLoi):
            khoa_loi.khoa_con_cua_loi(noi, v)


@bai("T1.36", **NHAN)
def test_chua_cai_dat_thi_khong_co_khoa_con_va_noi_ro_la_chua_co(noi, anh):
    from loi.kho import kho_khoa, khoa_loi
    from loi.kho.loi import KhongCoKho
    with pytest.raises(KhongCoKho):
        khoa_loi.khoa_con_cua_loi(noi, "bam_dinh_danh")
    assert list(noi.goc.iterdir()) == [], "lối lấy khoá con không tạo kho"
    kho_khoa.mo_kho_khoa(noi, anh, tao=True).dong()
    kho_khoa.tao_chia(noi, anh)
    _cat(noi, anh)
    with pytest.raises(khoa_loi.ChuaCoKhoaLoi):
        khoa_loi.khoa_con_cua_loi(noi, "bam_dinh_danh")


@bai("T1.36", **NHAN)
def test_ham_mo_va_ham_cat_cong_khai_tu_choi_dong_khoa_cua_loi_do_cai_dat_ghi_voi_moi_ngu_canh(noi, tao_nguoi):
    """Dòng loi ở đây do chính đường tạo lần đầu ghi (bài cũ của 1.6d tự ghi tay). Hàm mở và hàm cất công khai từ chối
    với mọi cấp, ở mọi bộ não; `soat` công khai không kê nó kể cả khi mất chìa."""
    from loi.kho import kho_khoa
    _cai(noi)
    khoa_con, truoc = _bon_khoa(noi), _dong(noi)
    for cap in ("chu", "quan_ly", "thanh_vien", "chi_hoi"):
        for o in (1, 2):
            ai = tao_nguoi(cap, bo_nao=o, nguoi=1 if cap == "chu" else 4)
            kk = kho_khoa.mo_kho_khoa(noi, ai)
            try:
                with pytest.raises(TuChoi) as e:
                    kk.mo(MA_LOI)
                assert all(k.hex() not in str(e.value) for k in khoa_con.values())
                for ket_noi, ma_dong in (("loi", MA_LOI), ("loi", ma("khoa", 901)), ("hang_model", MA_LOI)):
                    with pytest.raises(TuChoi):
                        kk.cat(ma=ma_dong, luc=LUC, ket_noi=ket_noi, gia_tri="de-len-khoa-cua-loi",
                               bo_nao=None if cap == "chu" else ai.bo_nao)
                assert MA_LOI not in kk.soat()
            finally:
                kk.dong()
    with pytest.raises(TuChoi):
        kho_khoa.mo_kho_khoa(noi, tao_nguoi("khach"))
    assert _dong(noi) == truoc and _bon_khoa(noi) == khoa_con
    noi.chia.rename(noi.thu_muc_chia / "chia_da_mat")
    kk = kho_khoa.mo_kho_khoa(noi, tao_nguoi("chu"))
    assert kk.soat() == ()
    kk.dong()


# ---------- (e) hàm soát lúc khởi động ----------


@bai("T1.36", **NHAN)
def test_soat_luc_khoi_dong_ke_ca_kho_ke_ca_dong_loi_chi_tra_ma_cua_khoa_khong_giai_duoc(noi, anh, tao_nguoi):
    from loi.kho import kho_khoa, khoa_loi
    soat = khoa_loi.soat_kho_khoa_luc_khoi_dong
    assert list(inspect.signature(soat).parameters) == ["noi"]
    _cai(noi)
    _cat(noi, anh, 1)  # khoá chung
    _cat(noi, anh, 2, bo_nao=anh.bo_nao)  # khoá của bộ não 1
    x = tao_nguoi("thanh_vien", nguoi=7)
    kk = kho_khoa.mo_kho_khoa(noi, x)
    kk.cat(ma=ma("khoa", 3), luc=LUC, ket_noi="gmail", gia_tri="token-rieng-cua-x-bia", bo_nao=x.bo_nao,
           chu_tai_khoan=x.nguoi)  # token cá nhân của X: Chủ không mở được, hàm soát của lõi vẫn kê
    kk.dong()
    assert soat(noi) == ()
    nd = sqlite3.connect(noi.khoa)  # bài sửa hỏng một dòng: đổi kết nối thì thẻ xác thực hết khớp
    nd.execute("UPDATE khoa SET ket_noi = 'zalo_oa' WHERE ma = ?", (ma("khoa", 3),))
    nd.commit()
    nd.close()
    assert soat(noi) == (ma("khoa", 3),)
    noi.chia.rename(noi.thu_muc_chia / "chia_da_mat")
    ket_qua = soat(noi)
    assert ket_qua == tuple(sorted([ma("khoa", 1), ma("khoa", 2), ma("khoa", 3), MA_LOI])), "mất chìa: mọi khoá, cả loi"
    assert all(type(m) is str and m.startswith("khoa_") for m in ket_qua), "chỉ mã, không giá trị nào"
    for sai in (None, anh, str(noi.goc)):
        with pytest.raises(TuChoi):
            soat(sai)


# ---------- (b) lối mở riêng của `mo.py`, và không tên công khai nào trả ra kho hay kết nối ----------


@bai("T1.16", **NHAN_MO)
def test_loi_mo_rieng_cho_khoa_cua_loi_khong_nhan_nguoi_va_qua_du_cac_buoc_xet(noi, noi_thu, anh, mo_rong, tmp_path,
                                                                                 loi_noi):
    from loi.kho import kho_khoa, mo
    from loi.kho.loi import KhoLa, KhongCoKho, KhongCoThuMucChia, QuyenTepLa
    from loi.kho.noi import NoiDuLieu
    ts = inspect.signature(mo._mo_khoa_cho_loi).parameters
    assert list(ts) == ["noi", "tao"] and ts["tao"].kind is inspect.Parameter.KEYWORD_ONLY and ts["tao"].default is False
    for sai in (None, anh, str(noi.goc)):
        with pytest.raises(TuChoi):
            mo._mo_khoa_cho_loi(sai)
    with pytest.raises(TuChoi):
        mo._mo_khoa_cho_loi(noi, tao=1)
    with pytest.raises(KhongCoKho):
        mo._mo_khoa_cho_loi(noi)
    assert list(noi.goc.iterdir()) == []
    with pytest.raises(KhongCoThuMucChia):
        mo._mo_khoa_cho_loi(NoiDuLieu(noi.goc), tao=True)
    # gốc là lối nối: không mở, không tạo
    cong = tmp_path / "cong"
    loi_noi(cong, noi.goc)
    with pytest.raises(TuChoi):
        mo._mo_khoa_cho_loi(NoiDuLieu(cong, noi.thu_muc_chia), tao=True)
    assert list(noi.goc.iterdir()) == []
    k = mo._mo_khoa_cho_loi(noi, tao=True)
    try:
        assert (k.loai, k.cua, k.duong, k.ma_nguoi, k.cap, k.so_nguoi_mo) == ("khoa", "khoa", noi.khoa, None, None, False)
        assert mo.la_kho_da_mo(k) and mo.la_kho_thu(k) is False and mo._nguoi_mo_kho(k) is None
        assert k.nd.execute("PRAGMA journal_mode").fetchone()[0] == "wal"
        assert k.nd.execute("SELECT loai, cua, che_do FROM ve_kho").fetchall() == [("khoa", "khoa", "that")]
        with pytest.raises(TuChoi):  # kho của lối riêng không có người: không dựng được `KhoKhoa` công khai trên nó
            kho_khoa.KhoKhoa(k, noi)
    finally:
        k.dong()
    # bảng năm ô: tệp kho khoá mang dấu thật chép vào gốc mang tên kho thử thì không mở
    shutil.copyfile(noi.khoa, noi_thu.khoa)
    with pytest.raises(KhoLa):
        mo._mo_khoa_cho_loi(noi_thu)
    # quyền tệp
    mo_rong(noi.khoa)
    with pytest.raises(QuyenTepLa):
        mo._mo_khoa_cho_loi(noi)


@pytest.mark.parametrize("ca", ["co_kho_he_thong", "co_tep_chia"])
@bai("T1.16", **NHAN_MO)
def test_loi_mo_rieng_chi_tao_tep_khi_chua_co_kho_he_thong_chua_co_tep_chia(noi, anh, ca):
    """Lối tạo hẹp của tầng kho: cờ tạo chỉ được nhận trong đúng điều kiện của đường tạo lần đầu, xét ngay ở `mo.py`,
    không trông vào bên gọi."""
    from loi.kho import mo
    if ca == "co_kho_he_thong":
        mo.mo_he_thong(noi, anh, tao=True).dong()
    else:
        noi.chia.write_bytes(b"tep chia bia")
    truoc = sorted(p.name for p in noi.goc.iterdir())
    with pytest.raises(TuChoi):
        mo._mo_khoa_cho_loi(noi, tao=True)
    assert sorted(p.name for p in noi.goc.iterdir()) == truoc and not noi.khoa.exists()


@bai("T1.16", **NHAN_MO)
def test_khoa_loi_khong_co_ten_cong_khai_nao_nhan_nguoi_hay_tra_ra_kho_ket_noi_bi_mat_goc(noi):
    from loi.hop_dong.m1_nguoi import NguCanhNguoi
    from loi.kho import kho_khoa, khoa_loi
    from loi.kho.mo import Kho
    ham = {ten: h for ten, h in vars(khoa_loi).items()
           if not ten.startswith("_") and inspect.isfunction(h) and h.__module__ == khoa_loi.__name__}
    assert sorted(ham) == ["cai_dat_khoa_loi_lan_dau", "khoa_con_cua_loi", "soat_kho_khoa_luc_khoi_dong"]
    for ten, h in ham.items():
        ts = inspect.signature(h).parameters
        assert list(ts)[0] == "noi" and "nguoi" not in ts, ten
    _cai(noi)
    ra = [_cai_lai_tu_choi(noi), khoa_loi.khoa_con_cua_loi(noi, "ky_moc_vet"), khoa_loi.soat_kho_khoa_luc_khoi_dong(noi)]
    for vat in ra:
        assert type(vat) in (type(None), bytes, tuple) and not isinstance(vat, (Kho, NguCanhNguoi, sqlite3.Connection))
    nguon = Path(khoa_loi.__file__).read_text(encoding="utf-8")
    cay = ast.parse(nguon)
    assert "NguCanhNguoi" not in nguon and "can_nguoi" not in nguon, "không nhận và không sinh ngữ cảnh người"
    assert not [n for n in ast.walk(cay) if isinstance(n, (ast.Import, ast.ImportFrom))
                and "sqlite3" in ast.dump(n)], "lối riêng không tự nối SQLite: chỉ `mo.py` nối"
    # không lệnh trả nào đưa ra kho hay kết nối: trong lệnh trả, tên `kho` chỉ được đứng trước ba ô dấu của nó
    # (chế độ, gốc, và từ phiên nối 1.6g mã riêng của tệp kho khoá)
    for tra in (n for n in ast.walk(cay) if isinstance(n, ast.Return) and n.value is not None):
        ten_kho = [c for c in ast.walk(tra.value) if isinstance(c, ast.Name) and c.id == "kho"]
        o_dau = [c for c in ast.walk(tra.value) if isinstance(c, ast.Attribute) and c.attr in ("che_do", "goc", "ma_rieng")
                 and isinstance(c.value, ast.Name) and c.value.id == "kho"]
        assert len(ten_kho) == len(o_dau), ast.unparse(tra)
        assert not [c for c in ast.walk(tra.value) if isinstance(c, ast.Attribute) and c.attr == "nd"], ast.unparse(tra)
    assert not hasattr(kho_khoa.KhoKhoa, "nd"), "kho khoá công khai không còn ô kết nối công khai (gạch f)"


def _cai_lai_tu_choi(noi):
    with pytest.raises(TuChoi):
        return _cai(noi)
    return None


def _ten_dung(cay) -> set:
    """Mọi tên một tệp dùng tới: tên trần, tên sau dấu chấm, tên và mô-đun trong lệnh nhập."""
    ten = set()
    for n in ast.walk(cay):
        if isinstance(n, ast.Name):
            ten.add(n.id)
        elif isinstance(n, ast.Attribute):
            ten.add(n.attr)
        elif isinstance(n, ast.ImportFrom):
            ten.update((n.module or "").split("."))
            ten.update(a.name for a in n.names)
        elif isinstance(n, ast.Import):
            for a in n.names:
                ten.update(a.name.split("."))
    return ten


@bai("T1.16", **NHAN_MO)
def test_quet_moi_thu_muc_san_pham_khong_tep_nao_goi_loi_rieng_duong_tao_lan_dau_va_ham_soat():
    """Hai lối không đòi người. Lối mở riêng của `mo.py`: chỉ `khoa_loi.py` gọi. Ba hàm của `khoa_loi.py` và chính
    mô-đun đó: ngoài tầng kho, chỉ lối khởi động và bước cài đặt dưới `loi\\may_chu\\` (lát 1.10) được nhập và gọi; hôm
    nay thư mục đó chưa có, tức chưa tệp sản phẩm nào gọi. Quét mọi thư mục sản phẩm, kể cả thư mục lát sau thêm."""
    san_pham = sorted(p for p in KHO_GOC.iterdir() if p.is_dir() and not p.name.startswith((".", "__"))
                      and p.name not in KHONG_SAN_PHAM)
    tep = {t.relative_to(KHO_GOC).as_posix(): t.read_text(encoding="utf-8") for goc in san_pham
           for t in sorted(goc.rglob("*.py"))}
    assert "loi/kho/khoa_loi.py" in tep and len(tep) > 30
    duoc = {"_mo_khoa_cho_loi": ("loi/kho/mo.py", "loi/kho/khoa_loi.py"),
            "_mo_khoa": ("loi/kho/mo.py", "loi/kho/kho_khoa.py"),
            "_noi_tho": ("loi/kho/mo.py", "loi/kho/doi_khuon.py"),
            "_doc_chia": ("loi/kho/chia.py", "loi/kho/kho_khoa.py", "loi/kho/khoa_loi.py"),
            "_tao_chia_tep": ("loi/kho/chia.py", "loi/kho/kho_khoa.py", "loi/kho/khoa_loi.py"),
            "khoa_loi": ("loi/kho/khoa_loi.py", "loi/may_chu/"),
            "cai_dat_khoa_loi_lan_dau": ("loi/kho/khoa_loi.py", "loi/may_chu/"),
            "khoa_con_cua_loi": ("loi/kho/khoa_loi.py", "loi/may_chu/"),
            "soat_kho_khoa_luc_khoi_dong": ("loi/kho/khoa_loi.py", "loi/may_chu/")}
    sai = []
    for duong, nguon in tep.items():
        dung = _ten_dung(ast.parse(nguon))
        sai += [(duong, ten) for ten, cho in duoc.items() if ten in dung and not duong.startswith(cho)]
        # tên không được dựng bằng chuỗi (getattr, importlib): ngoài chỗ được phép, chữ của tên chỉ nằm trong lời chú
        chuoi = {n.value for n in ast.walk(ast.parse(nguon)) if isinstance(n, ast.Constant) and type(n.value) is str
                 and len(n.value) < 60}
        sai += [(duong, "chuỗi " + ten) for ten, cho in duoc.items() if not duong.startswith(cho)
                and any(ten in c for c in chuoi)]
    assert sai == []
    assert "_mo_khoa_cho_loi" in _ten_dung(ast.parse(tep["loi/kho/khoa_loi.py"]))
    assert "_mo_khoa" in _ten_dung(ast.parse(tep["loi/kho/kho_khoa.py"]))
    assert not any("mo_khoa_cho_loi" in d - {"_mo_khoa_cho_loi"} for d in map(_ten_dung, map(ast.parse, tep.values()))), \
        "tên công khai cũ không còn ở tệp sản phẩm nào"
    for d in map(_ten_dung, map(ast.parse, tep.values())):  # phiên ngắn 1.6h: ba tên nữa thành gạch dưới
        assert not d & {"noi_tho", "doc_chia", "tao_chia_tep"}
    assert {"khoa_loi", "khoa_con_cua_loi"} <= _ten_dung(ast.parse("from loi.kho import khoa_loi\n"
                                                                    "k = khoa_loi.khoa_con_cua_loi(noi, v)"))
    assert not any(d.startswith("loi/may_chu/") for d in tep), "hôm nay chưa có lối khởi động: chưa tệp nào gọi"


# ---------- (d) dấu của tệp chìa ----------


@bai("T1.16", **NHAN_DAU)
def test_tep_chia_mang_dau_thu_so_ca_duong_dau_that_chi_so_dau(noi, noi_thu, anh):
    from loi.kho import chia, kho_khoa
    from loi.kho.loi import ThieuChia
    _cai(noi)
    kho_khoa.mo_kho_khoa(noi_thu, anh, tao=True).dong()
    kho_khoa.tao_chia(noi_thu, anh)  # lối tạo chìa công khai cũng ghi dấu
    that, thu = str(noi.goc), str(noi_thu.goc)
    ma_kho = {noi.chia: ma_kho_khoa(noi), noi_thu.chia: ma_kho_khoa(noi_thu)}  # phiên nối 1.6g: chìa gắn mã riêng của kho

    def doc(tep, dau, goc):
        return chia._doc_chia(tep, dau, goc, ma_kho[tep])

    tho = doc(noi.chia, "that", that)
    assert len(tho) == 32
    with pytest.raises(ThieuChia):  # phiên ngắn 1.6h: trong MỘT tiến trình, tệp chìa đã bóc cho gốc này không bóc cho
        doc(noi.chia, "that", "duong-nao-cung-duoc")  # gốc khác
    quen_tep_chia()  # GÁN ĐÈ CỦA BÀI: sau một lần khởi động lại, dấu that vẫn không so đường (câu 248)
    assert doc(noi.chia, "that", "duong-nao-cung-duoc") == tho
    quen_tep_chia()
    assert len(doc(noi_thu.chia, "thu", thu)) == 32
    for tep, dau, goc, cua in ((noi.chia, "that", that, noi_thu.chia), (noi_thu.chia, "thu", thu, noi.chia)):
        with pytest.raises(ThieuChia):  # đúng dấu, đúng đường, mà mã riêng của kho khoá khác
            chia._doc_chia(tep, dau, goc, ma_kho[cua])
    for tep, dau, goc in ((noi.chia, "thu", that), (noi.chia, "thu", thu), (noi_thu.chia, "that", thu),
                          (noi_thu.chia, "thu", that), (noi_thu.chia, "thu", thu + "x"), (noi_thu.chia, "thu", thu.upper()),
                          (noi_thu.chia, "thu", ""), (noi.chia, "la", that), (noi.chia, None, that)):
        with pytest.raises(ThieuChia):
            doc(tep, dau, goc)
    for dau, goc in (("la", that), ("thu", ""), ("thu", None), (None, that)):
        with pytest.raises((ThieuChia, TuChoi)):
            chia._tao_chia_tep(noi.thu_muc_chia / "chia_khac", dau, goc, ma_kho[noi.chia])
    assert not (noi.thu_muc_chia / "chia_khac").exists()


@bai("T1.16", **NHAN_DAU)
def test_goc_thu_ghep_voi_thu_muc_chia_cua_goc_that_khong_dung_duoc_kho_khoa_thu_va_chieu_nguoc_lai(noi, noi_thu, anh,
                                                                                                    tmp_path):
    """Đúng ca người kiểm lượt hai đã chạy (NÊN SỬA 3): nơi dữ liệu ghép gốc thử với thư mục chìa của gốc thật từng
    cất và mở được khoá bằng chính chìa của kho thật. Nay chìa mang dấu that không bóc ra cho kho thử, và ngược lại."""
    from loi.kho import kho_khoa, khoa_loi
    from loi.kho.loi import ThieuChia
    from loi.kho.noi import NoiDuLieu
    _cai(noi)
    _cat(noi, anh)
    _cai(noi_thu)
    _cat(noi_thu, anh)
    assert _mo_khoa(noi, anh) == BI_MAT and _mo_khoa(noi_thu, anh) == BI_MAT
    chia_truoc = (noi.chia.read_bytes(), noi_thu.chia.read_bytes())
    thu_moi = tmp_path / "may_khac" / TEN_THU
    that_moi = tmp_path / "may_khac" / "du_lieu_khac"
    for goc, chia_cua_nguoi_khac in ((thu_moi, noi.thu_muc_chia), (that_moi, noi_thu.thu_muc_chia)):
        ghep = _noi_moi(goc, chia_cua_nguoi_khac)
        with pytest.raises(TuChoi):
            _cai(ghep)  # đã có tệp chìa: đường tạo lần đầu không chạy
        kho_khoa.mo_kho_khoa(ghep, anh, tao=True).dong()
        with pytest.raises(TuChoi):
            kho_khoa.tao_chia(ghep, anh)
        with pytest.raises(ThieuChia):
            _cat(ghep, anh)
        assert _dong(ghep) == []
        with pytest.raises(TuChoi):
            _cai(ghep)
    # ghép thẳng tệp kho khoá đã có dòng với thư mục chìa lệch dấu: không mở khoá nào, không khoá con nào
    for cua_minh, cua_nguoi_khac in ((noi_thu, noi), (noi, noi_thu)):
        ghep = NoiDuLieu(cua_minh.goc, cua_nguoi_khac.thu_muc_chia)
        with pytest.raises(ThieuChia):
            _mo_khoa(ghep, anh)
        with pytest.raises(ThieuChia):
            khoa_loi.khoa_con_cua_loi(ghep, "bam_dinh_danh")
        assert set(khoa_loi.soat_kho_khoa_luc_khoi_dong(ghep)) == {ma("khoa", 1), MA_LOI}
    assert (noi.chia.read_bytes(), noi_thu.chia.read_bytes()) == chia_truoc


@bai("T1.16", **NHAN_DAU)
def test_kho_that_doi_sang_thu_muc_khac_giu_thu_muc_chia_thi_kho_khoa_van_mo(noi, anh, tmp_path):
    """Câu 248: đổi ổ, khôi phục sao lưu sang thư mục khác. Chìa mang dấu that chỉ so dấu, không so đường."""
    from loi.kho.noi import NoiDuLieu
    _cai(noi)
    _cat(noi, anh)
    truoc = _bon_khoa(noi)
    moi = tmp_path / "o_khac" / "khoi_phuc" / "du"
    moi.parent.mkdir(parents=True)
    shutil.move(str(noi.goc), str(moi))
    noi_moi = NoiDuLieu(moi, noi.thu_muc_chia)
    quen_tep_chia()  # GÁN ĐÈ CỦA BÀI: dời kho là việc giữa hai lần khởi động (chốt một tệp chìa một gốc, 1.6h)
    assert _mo_khoa(noi_moi, anh) == BI_MAT and _bon_khoa(noi_moi) == truoc
    _cat(noi_moi, anh, 2)
    assert _mo_khoa(noi_moi, anh, 2) == BI_MAT


@bai("T1.16", **NHAN_DAU)
def test_kho_thu_doi_di_thi_kho_khoa_khong_mo_va_chia_thu_khong_phuc_vu_goc_thu_o_duong_khac(noi_thu, anh, tmp_path):
    """Câu 237: kho thử dời đi thì không mở. Và một gốc thử MỚI ở đường khác không dùng được chìa của gốc thử cũ."""
    from loi.kho import chia, kho_khoa, khoa_loi
    from loi.kho.loi import KhoLa, ThieuChia
    from loi.kho.noi import NoiDuLieu
    _cai(noi_thu)
    _cat(noi_thu, anh)
    truoc = _bon_khoa(noi_thu)
    cu = noi_thu.goc
    moi = tmp_path / "may_khac" / TEN_THU
    moi.parent.mkdir()
    shutil.move(str(cu), str(moi))
    doi = NoiDuLieu(moi, noi_thu.thu_muc_chia)
    with pytest.raises(KhoLa):
        _mo_khoa(doi, anh)
    with pytest.raises(KhoLa):
        khoa_loi.khoa_con_cua_loi(doi, "bam_dinh_danh")
    with pytest.raises(ThieuChia):
        chia._doc_chia(doi.chia, "thu", str(moi), ma_kho_khoa(doi))
    shutil.move(str(moi), str(cu))  # về đúng chỗ cũ thì lại mở
    assert _mo_khoa(noi_thu, anh) == BI_MAT and _bon_khoa(noi_thu) == truoc
    moi.mkdir(mode=0o700)  # một gốc thử mới tinh ở đường khác, ghép với thư mục chìa của gốc thử cũ
    kho_khoa.mo_kho_khoa(doi, anh, tao=True).dong()
    with pytest.raises(ThieuChia):
        _cat(doi, anh)
    assert _dong(doi) == []
