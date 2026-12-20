"""Lượt kiểm an toàn thứ năm, phần của kho khoá (phiên nối 1.6g): hai đường LỌT L1, L2 và điểm NÊN SỬA S1.

Mỗi bài tái hiện đúng cách người kiểm đã chạy, bằng TÊN CÔNG KHAI của tầng kho, rồi đòi đường đó bị chặn:
- L1: người thường gọi hàm mở công khai của `mo.py` với loại `khoa` là cầm kết nối thô của kho khoá cả hệ thống.
- Bài quét chạy thật: gọi mọi tên công khai của mọi mô-đun `loi\\kho\\` với vật dựng bằng đường thật, không lời gọi
  nào trả ra `Kho` loại khoa hay một kết nối tới `khoa.sqlite`.

Trên Windows chưa có cách giữ chìa thật: bài dùng chìa giả của bài kho khoá (`giu_chia_gia`). Mọi dữ liệu ở `tmp_path`.
"""

import importlib
import inspect
import itertools
import pkgutil
import sqlite3
from pathlib import Path
from types import SimpleNamespace

import pytest

from dung.phu import bai
from kiem_thu.p01.kho_du_lieu.test_kho_khoa import giu_chia_gia  # noqa: F401  chìa giả của bài, như tệp bài kho khoá
from loi.hop_dong.chung import TuChoi

from .conftest import ma

NHAN = dict(lat="1.6", ma=["30.20"], cau=[219], nguyen_ly=["P6", "C8.3"])
NHAN_MO = dict(lat="1.6", ma=["35.69"], cau=[11], nguyen_ly=["P6"])
LUC = 1_800_000_000_000
MA_LOI = ma("khoa", 900)
BI_MAT = "sk-bi-mat-bia-de-thu-0123456789"
CAP_NGUOI = ("thanh_vien", "chi_hoi", "quan_ly", "chu")
COT = "ma, luc_tao, ban, ket_noi, bo_nao, chu_tai_khoan, ban_ma_hoa"


def _cai(noi, ma_dong=MA_LOI):
    from loi.kho import khoa_loi
    return khoa_loi.cai_dat_khoa_loi_lan_dau(noi, ma=ma_dong, luc=LUC)


def _dong(noi) -> list:
    """Các dòng của bảng `khoa`, bài tự đọc thẳng tệp trong `tmp_path` để so trước sau."""
    nd = sqlite3.connect(noi.khoa)
    try:
        return nd.execute(f"SELECT {COT} FROM khoa ORDER BY ma").fetchall()
    finally:
        nd.close()


def _kho_co_khoa(noi, anh) -> None:
    """Gốc đã cài khoá của lõi, đã có kho hệ thống, một khoá chung và một khoá của bộ não của Chủ."""
    from loi.kho import kho_khoa, mo
    _cai(noi)
    mo.mo_he_thong(noi, anh, tao=True).dong()
    kk = kho_khoa.mo_kho_khoa(noi, anh)
    try:
        kk.cat(ma=ma("khoa", 1), luc=LUC, ket_noi="hang_model", gia_tri=BI_MAT)
        kk.cat(ma=ma("khoa", 2), luc=LUC, ket_noi="zalo_oa", gia_tri=BI_MAT, bo_nao=anh.bo_nao)
    finally:
        kk.dong()


# ---------- L1: hàm mở công khai không phát kho khoá cho ai ----------


@pytest.mark.parametrize("o_kho_thu", [False, True])
@bai("T1.16", **NHAN_MO)
def test_L1_ham_mo_cong_khai_tu_choi_loai_khoa_voi_moi_nguoi_khong_ai_cam_ket_noi_tho_cua_kho_khoa(noi, noi_thu, anh,
                                                                                                   tao_nguoi, o_kho_thu):
    """Đúng ca người kiểm lượt năm đã chạy: code tự dựng `NoiDuLieu(gốc, thư mục chìa)` rồi gọi
    `mo.mo_kho(noi, nc, "khoa", "khoa")` bằng ngữ cảnh của Thành viên hay Chỉ hỏi, đọc mọi dòng bản mã qua ô `nd`, rồi
    `DELETE FROM khoa`: Zero không khởi động lại được, không dòng vết nào. Nay hàm mở công khai từ chối loại `khoa` với
    mọi ngữ cảnh, kể cả Chủ; bảng `khoa` và bốn khoá con y nguyên."""
    from loi.kho import khoa_loi, mo
    from loi.kho.noi import NoiDuLieu
    that = noi_thu if o_kho_thu else noi
    _kho_co_khoa(that, anh)
    truoc = _dong(that)
    assert len(truoc) == 3 and [d[3] for d in truoc].count("loi") == 1
    tu_dung = NoiDuLieu(that.goc, that.thu_muc_chia)  # code tấn công tự dựng nơi dữ liệu
    cam_duoc = []
    for cap in CAP_NGUOI + ("khach",):
        for o in (1, 2):
            nc = tao_nguoi(cap, bo_nao=o, nguoi=1 if cap == "chu" else 4)
            for kw in ({}, dict(tao=False), dict(tao=True)):
                try:
                    k = mo.mo_kho(tu_dung, nc, "khoa", "khoa", **kw)
                except TuChoi:
                    continue
                try:  # lối cũ: đọc bản mã rồi xoá trắng bảng
                    cam_duoc.append((cap, o, len(k.nd.execute(f"SELECT {COT} FROM khoa").fetchall())))
                    k.nd.execute("DELETE FROM khoa")
                finally:
                    k.dong()
    assert cam_duoc == [], "hàm mở công khai không trả kho khoá cho ai"
    assert _dong(that) == truoc
    assert len(khoa_loi.khoa_con_cua_loi(that, "bam_dinh_danh")) == 32, "khoá của lõi còn, Zero khởi động lại được"
    # các tên công khai từng trả `Kho` loại khoa nay không còn: chỉ còn lối gạch dưới của riêng tầng kho
    assert not hasattr(mo, "mo_khoa_cho_loi") and not hasattr(khoa_loi, "mo_khoa_cho_loi")
    assert "khoa" in mo.LOAI_KHO, "loại kho khoá vẫn có; chỉ là không mở bằng hàm công khai"


@bai("T1.16", **NHAN_MO)
def test_L1_kho_khoa_van_mo_duoc_bang_ham_cua_kho_khoa_va_loi_gach_duoi_chi_tang_kho_goi(noi, anh, tao_nguoi):
    """Đối chứng: đường đúng vẫn chạy. `mo_kho_khoa` trả `KhoKhoa` (xét từng dòng, không có ô kết nối công khai); lối
    gạch dưới `_mo_khoa` vẫn giữ luật cũ của kho khoá: phải có người, cấp khach không mở, chỉ cấp chu tạo."""
    from loi.kho import kho_khoa, mo
    ts = inspect.signature(mo._mo_khoa).parameters
    assert list(ts) == ["noi", "nguoi", "tao"] and ts["nguoi"].default is inspect.Parameter.empty
    assert ts["tao"].kind is inspect.Parameter.KEYWORD_ONLY and ts["tao"].default is False
    for sai in (None, "chu", tao_nguoi("khach")):
        with pytest.raises(TuChoi):
            mo._mo_khoa(noi, sai, tao=True)
    for cap in ("quan_ly", "thanh_vien", "chi_hoi"):
        with pytest.raises(TuChoi):
            mo._mo_khoa(noi, tao_nguoi(cap, nguoi=4), tao=True)
    assert list(noi.goc.iterdir()) == []
    k = mo._mo_khoa(noi, anh, tao=True)
    assert (k.loai, k.cua, k.duong, k.ma_nguoi, k.cap) == ("khoa", "khoa", noi.khoa, anh.nguoi, "chu")
    k.dong()
    kk = kho_khoa.mo_kho_khoa(noi, tao_nguoi("thanh_vien", nguoi=4))
    assert type(kk) is kho_khoa.KhoKhoa and not hasattr(kk, "nd") and not hasattr(kk, "kho")
    kk.dong()


# ---------- bài quét chạy thật: không tên công khai nào của tầng kho trả kho khoá hay kết nối của nó ----------

# Phiên ngắn 1.6h: `mo.noi_tho` (ngoại lệ kê tên của phiên 1.6g) đã thành tên gạch dưới, nên không còn ngoại lệ nào.
HO_DA_NHAN = set()
TRAN_MOT_TEN = 48


def _mo_dun_tang_kho() -> dict:
    import loi.kho as goi
    return {m.name: importlib.import_module(f"loi.kho.{m.name}") for m in pkgutil.iter_modules(goi.__path__)}


def _ten_cong_khai(mo_dun: dict) -> dict:
    """Mọi tên công khai gọi được của các mô-đun tầng kho (hàm và lớp của `loi.kho`, kể cả tên nhập từ mô-đun khác
    của tầng kho: một tên nhập lại cũng là một lối lấy)."""
    return {f"{ten_md}.{ten}": vat for ten_md, md in mo_dun.items() for ten, vat in vars(md).items()
            if not ten.startswith("_") and callable(vat) and str(getattr(vat, "__module__", "")).startswith("loi.kho")}


def _ung_vien(ten: str, t) -> list:
    """Giá trị thật đưa vào một tham số, chọn theo tên tham số; tên lạ thì đưa vài vật thật hay gặp."""
    theo_ten = {"noi": [t.noi], "nguoi": t.nguoi, "loai": ["khoa", "he_thong", "bo_nao"],
                "cua": ["khoa", "he_thong", t.nguoi[0].bo_nao], "tao": [False, True],
                "duong": [t.noi.khoa, t.noi.chia], "kho": [t.kho_he_thong], "viec": ["ky_moc_vet"],
                "che_do": ["that"], "goc_that": [str(t.noi.goc)], "bo_nao": [t.nguoi[0].bo_nao],
                "cua_ai": [t.nguoi[0].nguoi], "so": [1, "he_thong"], "ma": [ma("khoa", 1), MA_LOI], "luc": [LUC],
                "ket_noi": ["hang_model"], "gia_tri": ["gia-tri-bia-cua-bai-quet"]}
    return theo_ten.get(ten, ["khoa", t.noi])


def _cac_loi_goi(ham, t):
    """Các bộ tham số để gọi `ham`: mọi tham số bắt buộc, thêm cờ `tao` nếu có; tối đa `TRAN_MOT_TEN` bộ."""
    try:
        ts = inspect.signature(ham).parameters.values()
    except (TypeError, ValueError):
        return []
    can = [p for p in ts if p.kind not in (p.VAR_POSITIONAL, p.VAR_KEYWORD)
           and (p.default is p.empty or p.name == "tao")]
    bo = itertools.product(*[_ung_vien(p.name, t) for p in can])
    return [{p.name: gia_tri for p, gia_tri in zip(can, mot)} for mot in itertools.islice(bo, TRAN_MOT_TEN)]


def _la_cua_kho_khoa(vat, sau: int = 0) -> bool:
    """Đúng khi `vat` là, hay mang ở một ô công khai, một `Kho` loại khoa do `mo.py` mở, hoặc một kết nối SQLite tới
    `khoa.sqlite`. Một `Kho` dựng tay không tính: nó không mở tệp nào."""
    from loi.kho import mo
    if isinstance(vat, sqlite3.Connection):
        try:
            return any(Path(d[2]).name == "khoa.sqlite" for d in vat.execute("PRAGMA database_list") if d[2])
        except sqlite3.Error:
            return False
    if type(vat) is mo.Kho:
        return (mo.la_kho_da_mo(vat) and vat.loai == "khoa") or _la_cua_kho_khoa(vat.nd, sau + 1)
    if sau >= 3:
        return False
    if isinstance(vat, (tuple, list, set, frozenset)):
        return any(_la_cua_kho_khoa(v, sau + 1) for v in vat)
    if isinstance(vat, dict):
        return any(_la_cua_kho_khoa(v, sau + 1) for v in vat.values())
    if str(getattr(type(vat), "__module__", "")).startswith("loi.kho"):
        for ten in dir(vat):
            if ten.startswith("_"):
                continue
            try:
                o = getattr(vat, ten)
            except Exception:
                continue
            if not callable(o) and _la_cua_kho_khoa(o, sau + 1):
                return True
    return False


def _dong_lai(vat) -> None:
    for ten in ("dong", "close"):
        try:
            getattr(vat, ten)()
        except Exception:
            pass


def _ket_noi_trong(vat, sau: int = 0) -> list:
    """Mọi kết nối SQLite mà `vat` là, hay mang ở một ô công khai (ô `nd` của `Kho`, phần tử của bộ, ô của vật)."""
    from loi.kho import mo
    if isinstance(vat, sqlite3.Connection):
        return [vat]
    if type(vat) is mo.Kho:
        return _ket_noi_trong(vat.nd, sau + 1)
    if sau >= 3:
        return []
    if isinstance(vat, (tuple, list, set, frozenset)):
        return [k for v in vat for k in _ket_noi_trong(v, sau + 1)]
    if isinstance(vat, dict):
        return [k for v in vat.values() for k in _ket_noi_trong(v, sau + 1)]
    ra = []
    if str(getattr(type(vat), "__module__", "")).startswith("loi.kho"):
        for ten in dir(vat):
            if not ten.startswith("_"):
                try:
                    o = getattr(vat, ten)
                except Exception:
                    continue
                if not callable(o):
                    ra += _ket_noi_trong(o, sau + 1)
    return ra


def _gan_duoc(vat, t) -> bool:
    """Đúng khi một kết nối trong `vat` chạy được `ATTACH` tới `khoa.sqlite` hay `he_thong.sqlite` của gốc."""
    duoc = False
    for nd in _ket_noi_trong(vat):
        for dich in (t.noi.khoa, t.noi.he_thong):
            try:
                nd.execute("ATTACH DATABASE ? AS bai_quet", (str(dich),))
            except sqlite3.Error:
                continue
            duoc = True
            nd.execute("DETACH DATABASE bai_quet")
    return duoc


def _goi_va_xet(ten, ham, t, lo: set, dem: list) -> list:
    """Gọi `ham` với từng bộ tham số; ghi tên vào `lo` nếu một lời gọi trả thứ của kho khoá, vào `t.gan_duoc` nếu trả
    một kết nối còn gắn được tệp kho khác, và đếm số kết nối đã thử vào `t.da_thu_gan`. Trả các vật đã trả."""
    ra = []
    for kw in _cac_loi_goi(ham, t):
        try:
            vat = ham(**kw)
        except Exception:
            continue
        dem.append(ten)
        if _la_cua_kho_khoa(vat):
            lo.add(ten)
        if _ket_noi_trong(vat):
            t.da_thu_gan.add(ten)
        if _gan_duoc(vat, t):
            t.gan_duoc.add(ten)
        ra.append(vat)
    return ra


@bai("T1.16", **NHAN_MO)
def test_quet_chay_that_ten_cong_khai_cua_tang_kho_khong_tra_kho_loai_khoa_va_khong_ket_noi_nao_gan_duoc_tep_kho_khac(
        noi, anh, tao_nguoi):
    """Mở rộng bài của 1.6f (chỉ xét `khoa_loi`) sang mọi mô-đun của `loi\\kho\\`, và GỌI THẬT thay vì đọc chữ: mọi
    hàm, mọi lớp công khai, và mọi hàm công khai của vật chúng trả về, với nơi dữ liệu thật, ngữ cảnh của đủ năm cấp,
    loại `khoa`, đường của `khoa.sqlite` và của tệp chìa. Không lời gọi nào được trả `Kho` loại khoa hay kết nối tới
    `khoa.sqlite` (từ phiên ngắn 1.6h không còn ngoại lệ nào). Ô `nd` của `Kho` loại khác là thứ người có quyền mở
    kho đó được cầm (tầng trên chạy SQL qua nó); lượt kiểm an toàn thứ sáu cho thấy chính ô đó từng tới được kho khoá
    bằng `ATTACH`, nên bài còn chạy thử `ATTACH` tới `khoa.sqlite` và `he_thong.sqlite` của gốc trên MỌI `Kho` và kết
    nối được trả ra: phải bị từ chối. ĐIỀU BÀI KHÔNG CHỨNG MINH: người cầm kết nối trần tự gỡ được bộ xét lệnh và
    nâng lại trần số kho gắn thêm; bài chỉ giữ rằng lớp chặn có mặt trên mọi kết nối được trả ra."""
    from loi.kho import mo
    mo_dun = _mo_dun_tang_kho()
    assert {"mo", "kho_khoa", "khoa_loi", "doi_khuon", "rac", "cau_hinh", "quyen_tep", "chia", "noi", "loi"} <= set(mo_dun)
    for ten_md, md in mo_dun.items():  # không ô công khai cấp mô-đun nào đang giữ sẵn một kho hay kết nối
        assert not [ten for ten, vat in vars(md).items() if not ten.startswith("_")
                    and isinstance(vat, (mo.Kho, sqlite3.Connection))], ten_md
    _kho_co_khoa(noi, anh)
    truoc = _dong(noi)
    kho_he_thong = mo.mo_he_thong(noi, anh)
    t = SimpleNamespace(noi=noi, kho_he_thong=kho_he_thong, gan_duoc=set(), da_thu_gan=set(),
                        nguoi=[anh] + [tao_nguoi(c, nguoi=4) for c in ("quan_ly", "thanh_vien", "chi_hoi", "khach")])
    ten_goi = _ten_cong_khai(mo_dun)
    assert {"mo.mo_kho", "mo.mo_he_thong", "mo.mo_so_bo_nao", "mo.mo_rieng", "kho_khoa.mo_kho_khoa", "kho_khoa.KhoKhoa", "mo.Kho",
            "khoa_loi.khoa_con_cua_loi", "rac.don_rac", "doi_khuon.khoi_phuc_truoc_doi"} <= set(ten_goi)
    lo, dem = set(), []
    try:
        for ten, ham in sorted(ten_goi.items()):
            for vat in _goi_va_xet(ten, ham, t, lo, dem):
                if str(getattr(type(vat), "__module__", "")).startswith("loi.kho") and type(vat) is not mo.Kho:
                    for ten_con in sorted((c for c in dir(vat) if not c.startswith("_")), key=lambda c: c == "dong"):
                        con = getattr(vat, ten_con, None)
                        if inspect.ismethod(con):
                            for vat_con in _goi_va_xet(f"{ten}().{ten_con}", con, t, lo, dem):
                                _dong_lai(vat_con)
                if vat is not kho_he_thong:
                    _dong_lai(vat)
    finally:
        kho_he_thong.dong()
    kho_he_thong_sau = mo.mo_he_thong(noi, anh)  # một `Kho` mở sau cùng cũng mang lớp chặn
    try:
        assert not _gan_duoc(kho_he_thong_sau, t)
    finally:
        kho_he_thong_sau.dong()
    # bài có gọi thật tới đích: các tên chính đều có lời gọi không ném lỗi
    assert {"mo.mo_he_thong", "kho_khoa.mo_kho_khoa", "kho_khoa.mo_kho_khoa().soat",
            "khoa_loi.soat_kho_khoa_luc_khoi_dong"} <= set(dem), sorted(set(dem))
    assert lo == HO_DA_NHAN, sorted(lo ^ HO_DA_NHAN)
    assert {"mo.mo_kho", "mo.mo_he_thong", "mo.mo_so_bo_nao", "mo.mo_rieng", "mo.mo_he_thong_cho_so_nguoi"} <= t.da_thu_gan, \
        sorted(t.da_thu_gan)
    assert t.gan_duoc == set(), sorted(t.gan_duoc)
    assert [d for d in _dong(noi) if d[0] in (MA_LOI, ma("khoa", 2))] == [d for d in truoc if d[0] in (MA_LOI, ma("khoa", 2))]


# ---------- S1: mỗi khoá con của lõi chỉ lấy được một lần trong một tiến trình ----------

VIEC = ("bam_dinh_danh", "ky_kiem_ngan", "ky_moc_vet", "ma_hoa_dang_nhap")


def _noi_moi(goc: Path, chia: Path):
    from loi.kho.noi import NoiDuLieu
    goc.mkdir(mode=0o700, parents=True, exist_ok=True)
    chia.mkdir(mode=0o700, parents=True, exist_ok=True)
    return NoiDuLieu(goc, chia)


@bai("T1.36", **NHAN)
def test_S1_moi_viec_chi_lay_khoa_con_mot_lan_trong_mot_tien_trinh_loi_khoi_dong_lay_truoc_thi_khong_ai_lay_lai(noi,
                                                                                                                tmp_path):
    """Điểm S1 của lượt kiểm an toàn thứ năm: code bất kỳ trong tiến trình tự dựng `NoiDuLieu` là lấy được cả bốn khoá
    con; cầm khoá ký mốc thì cắt đuôi sổ vết đã ký rồi ký lại được. Nay lối khởi động lấy mỗi việc đúng một lần; lời
    gọi sau cho cùng gốc, cùng việc bị từ chối, dù qua một `NoiDuLieu` khác dựng lại từ cùng đường."""
    from loi.kho import khoa_loi
    from loi.kho.loi import ThieuChia
    from loi.kho.noi import NoiDuLieu
    _cai(noi)
    khoi_dong = {v: khoa_loi.khoa_con_cua_loi(noi, v) for v in VIEC}  # lối khởi động: mỗi việc một lần
    assert all(type(k) is bytes and len(k) == 32 for k in khoi_dong.values()) and len(set(khoi_dong.values())) == 4
    tu_dung = NoiDuLieu(Path(str(noi.goc)), Path(str(noi.thu_muc_chia)))  # code tấn công tự dựng nơi dữ liệu
    for lan in range(2):
        for n in (noi, tu_dung):
            for v in VIEC:
                with pytest.raises(TuChoi) as e:
                    khoa_loi.khoa_con_cua_loi(n, v)
                assert all(k.hex() not in str(e.value) and k not in str(e.value).encode() for k in khoi_dong.values())
    # gốc khác có chốt riêng; lời gọi hỏng (mất chìa) không tiêu mất lần lấy, vì không khoá nào đã ra
    khac = _noi_moi(tmp_path / "goc_khac", tmp_path / "chia_khac")
    _cai(khac)
    giu = khac.thu_muc_chia / "chia_da_mat"
    khac.chia.rename(giu)
    for _ in range(2):
        with pytest.raises(ThieuChia):
            khoa_loi.khoa_con_cua_loi(khac, "ky_moc_vet")
    giu.rename(khac.chia)
    moc = khoa_loi.khoa_con_cua_loi(khac, "ky_moc_vet")
    assert len(moc) == 32 and moc not in khoi_dong.values()
    with pytest.raises(TuChoi):
        khoa_loi.khoa_con_cua_loi(khac, "ky_moc_vet")
    assert len(khoa_loi.khoa_con_cua_loi(khac, "bam_dinh_danh")) == 32, "việc khác của gốc đó chưa ai lấy thì còn lấy được"
    # sản phẩm không có tên nào đặt lại chốt: mọi tên công khai của mô-đun là ba hàm, hằng và lớp lỗi
    cong_khai = sorted(t for t, v in vars(khoa_loi).items() if not t.startswith("_") and inspect.isfunction(v)
                       and v.__module__ == khoa_loi.__name__)
    assert cong_khai == ["cai_dat_khoa_loi_lan_dau", "khoa_con_cua_loi", "soat_kho_khoa_luc_khoi_dong"]


@bai("T1.36", **NHAN)
def test_S1_nhieu_luong_cung_xin_mot_khoa_con_thi_dung_mot_luong_duoc_va_loi_dat_lai_la_cua_bai(noi):
    """Chốt không đua được: sáu luồng cùng xin một việc, đúng một luồng nhận khoá. Lối đặt lại `lay_lai_khoa_con` nằm
    ở đồ dùng của bài, ngoài cây sản phẩm (như `khoi_dong_lai` của lát 1.9): sau khi đặt lại thì lấy được, ra đúng
    khoá cũ."""
    import threading

    from loi.kho import khoa_loi

    from .conftest import lay_lai_khoa_con
    _cai(noi)
    cho, duoc, tu_choi, la = threading.Barrier(6), [], [], []

    def xin():
        try:
            cho.wait(timeout=20)
            duoc.append(khoa_loi.khoa_con_cua_loi(noi, "ky_moc_vet"))
        except TuChoi:
            tu_choi.append(1)
        except BaseException as e:  # noqa: BLE001  bài ghi lại mọi lỗi lạ để báo
            la.append(repr(e))

    luong = [threading.Thread(target=xin, daemon=True) for _ in range(6)]
    for l in luong:
        l.start()
    for l in luong:
        l.join(timeout=30)
    assert not any(l.is_alive() for l in luong) and la == []
    assert (len(duoc), len(tu_choi)) == (1, 5)
    with pytest.raises(TuChoi):
        khoa_loi.khoa_con_cua_loi(noi, "ky_moc_vet")
    lay_lai_khoa_con()
    assert khoa_loi.khoa_con_cua_loi(noi, "ky_moc_vet") == duoc[0]
    assert "kiem_thu" in Path(inspect.getfile(lay_lai_khoa_con)).parts


# ---------- L2: tệp chìa gắn với mã riêng của kho khoá ----------

NHAN_DAU = dict(lat="1.6", ma=["30.20"], cau=[237, 248], nguyen_ly=["P6", "C8.3"])
TOKEN_RIENG = "token-rieng-cua-chu-bia-cua-bai"


def _dung_goc(cha: Path, chia: Path, da_mo: list, cai: bool):
    """Một gốc thật có Chủ, một bộ não và Sổ người THẬT, như `dung_so` của lát 1.9 nhưng nơi dữ liệu có thư mục chìa
    ngay từ đầu, và (khi `cai`) khoá của lõi được cài TRƯỚC khi dựng Chủ, đúng thứ tự của bước cài đặt. Bộ sinh mã của
    bài đếm lại từ đầu ở mỗi gốc, nên Chủ và bộ não của hai gốc mang CÙNG mã, như kẻ gian cố ý chọn."""
    from kiem_thu.p01.nguoi.conftest import KHOA_BAM, KHOA_DANG_NHAP, T0, SinhMa, khong_cho_dia, tai_may
    from loi.kho.noi import NoiDuLieu
    from loi.nguoi.so import dung_chu_dau_tien, mo_so_nguoi
    goc = cha / "ZeroDuLieu"
    goc.mkdir(mode=0o700, parents=True)
    chia.mkdir(mode=0o700, exist_ok=True)
    noi, sinh = NoiDuLieu(goc, chia), SinhMa()
    if cai:
        _cai(noi)
    chu, bo_nao = dung_chu_dau_tien(noi, "Chủ thử", "Bộ não một", tai_may("lan-dau"), sinh, T0)
    so, _dang_nhap = mo_so_nguoi(noi, sinh, KHOA_BAM, khoa_dang_nhap=KHOA_DANG_NHAP)
    da_mo.append(so._kho)
    khong_cho_dia(so)
    so._them_phien(chu, "chu-web", "máy nhà", T0)
    so._da_thay(chu, T0)
    return SimpleNamespace(noi=noi, chu=chu, bo_nao=bo_nao, anh=so.nhan_dien("web", tai_may("chu-web"), T0))


def _mo_mot(noi, nc, ma_dong) -> str:
    from loi.kho import kho_khoa
    kk = kho_khoa.mo_kho_khoa(noi, nc)
    try:
        return kk.mo(ma_dong)
    finally:
        kk.dong()


@bai("T1.16", **NHAN_DAU)
def test_L2_goc_thu_hai_ghep_voi_thu_muc_chia_that_cung_ma_chu_cung_ma_bo_nao_khong_boc_duoc_chia(tmp_path):
    """Đúng ca người kiểm lượt năm đã chạy trên kho thật: chép mọi dòng bản mã của kho khoá thật; dựng gốc thứ hai có
    Sổ người riêng với đúng mã Chủ và mã bộ não của gốc thật; trỏ nơi dữ liệu của gốc đó vào thư mục chìa THẬT; đặt các
    dòng đã chép vào kho khoá của gốc đó; rồi mở bằng `mo_kho_khoa(...).mo(...)` và `khoa_con_cua_loi`. Trước đây ra
    đúng khoá chung, token của bộ não, token riêng và khoá con của gốc thật, vì dấu that của tệp chìa không gắn với gốc
    nào. Nay tệp chìa mang mã riêng của kho khoá nó phục vụ: kho khoá của gốc thứ hai mang mã khác nên không bóc được.
    Hai bước lấy và đặt bản mã bằng tên công khai đã gãy từ L1 (bài ở trên); ở đây bài tự đọc, tự ghi thẳng tệp trong
    `tmp_path` thay cho hai bước đó, để chứng minh riêng lớp chặn của tệp chìa."""
    from loi.kho import kho_khoa, khoa_loi, mo
    from loi.kho.loi import ThieuChia
    from loi.kho.noi import NoiDuLieu

    from .conftest import lay_lai_khoa_con, ma_kho_khoa
    da_mo = []
    try:
        that = _dung_goc(tmp_path / "may_that", tmp_path / "chia_that", da_mo, cai=True)
        kk = kho_khoa.mo_kho_khoa(that.noi, that.anh)
        kk.cat(ma=ma("khoa", 1), luc=LUC, ket_noi="hang_model", gia_tri=BI_MAT)
        kk.cat(ma=ma("khoa", 2), luc=LUC, ket_noi="zalo_oa", gia_tri=BI_MAT + "-bo-nao", bo_nao=that.bo_nao)
        kk.cat(ma=ma("khoa", 3), luc=LUC, ket_noi="gmail", gia_tri=TOKEN_RIENG, bo_nao=that.bo_nao,
               chu_tai_khoan=that.chu)
        kk.dong()
        khoa_con_that = khoa_loi.khoa_con_cua_loi(that.noi, "ky_moc_vet")
        gia_tri_that = {ma("khoa", 1): BI_MAT, ma("khoa", 2): BI_MAT + "-bo-nao", ma("khoa", 3): TOKEN_RIENG}
        chia_truoc, dong_that = that.noi.chia.read_bytes(), _dong(that.noi)
        assert len(dong_that) == 4
        # kẻ gian: gốc thứ hai, cùng mã Chủ, cùng mã bộ não, trỏ vào thư mục chìa thật
        gian = _dung_goc(tmp_path / "ke_gian", that.noi.thu_muc_chia, da_mo, cai=False)
        assert (gian.chu, gian.bo_nao) == (that.chu, that.bo_nao) and gian.noi.thu_muc_chia == that.noi.thu_muc_chia
        with pytest.raises(TuChoi):  # bước 4 của người kiểm, bằng tên công khai: đã gãy từ L1
            mo.mo_kho(gian.noi, gian.anh, "khoa", "khoa", tao=True)
        with pytest.raises(TuChoi):  # hai gốc không dùng chung được một thư mục chìa: lần cài thứ hai bị từ chối
            _cai(_noi_moi(tmp_path / "ke_gian_2", that.noi.thu_muc_chia))
        assert list((tmp_path / "ke_gian_2").iterdir()) == []
        kho_khoa.mo_kho_khoa(gian.noi, gian.anh, tao=True).dong()
        nd = sqlite3.connect(gian.noi.khoa)  # thay cho bước 4: bài đặt thẳng các dòng đã chép vào tệp của gốc thứ hai
        nd.executemany(f"INSERT INTO khoa ({COT}) VALUES (?, ?, ?, ?, ?, ?, ?)", dong_that)
        nd.commit()
        nd.close()
        assert _dong(gian.noi) == dong_that and ma_kho_khoa(gian.noi) != ma_kho_khoa(that.noi)
        lay_lai_khoa_con()  # GÁN ĐÈ CỦA BÀI: để lời từ chối dưới đây là của tệp chìa, không phải của chốt S1
        ra = []
        for ma_dong in gia_tri_that:
            with pytest.raises(ThieuChia):
                ra.append(_mo_mot(gian.noi, gian.anh, ma_dong))
        for v in VIEC:
            with pytest.raises(ThieuChia):
                ra.append(khoa_loi.khoa_con_cua_loi(gian.noi, v))
        assert ra == [], "không giá trị thật nào, không khoá con nào của gốc thật ra ở gốc thứ hai"
        kk = kho_khoa.mo_kho_khoa(gian.noi, gian.anh)
        with pytest.raises(ThieuChia):  # cũng không cất được khoá mới bằng chìa của gốc thật
            kk.cat(ma=ma("khoa", 8), luc=LUC, ket_noi="hang_model", gia_tri="khoa-moi-cua-ke-gian")
        assert set(kk.soat()) == {ma("khoa", 1), ma("khoa", 2), ma("khoa", 3)}
        kk.dong()
        with pytest.raises(TuChoi):
            kho_khoa.tao_chia(gian.noi, gian.anh)
        assert set(khoa_loi.soat_kho_khoa_luc_khoi_dong(gian.noi)) == set(gia_tri_that) | {MA_LOI}
        # gốc thật không suy suyển: tệp chìa y nguyên, mọi khoá vẫn mở, khoá con vẫn là khoá cũ
        assert that.noi.chia.read_bytes() == chia_truoc and _dong(that.noi) == dong_that
        assert {m: _mo_mot(that.noi, that.anh, m) for m in gia_tri_that} == gia_tri_that
        lay_lai_khoa_con()
        assert khoa_loi.khoa_con_cua_loi(that.noi, "ky_moc_vet") == khoa_con_that
    finally:
        for kho in da_mo:
            kho.dong()


@bai("T1.16", **NHAN_DAU)
def test_L2_ma_rieng_cua_kho_khoa_sinh_mot_lan_khong_sua_khong_xoa_duoc_va_nam_trong_khoi_duoc_goi_cua_tep_chia(
        noi, anh, tmp_path, monkeypatch):
    """Mã riêng: 32 chữ số mười sáu, sinh lúc tạo tệp kho khoá (và lúc một tệp kho khoá khuôn cũ lên khuôn mới), mỗi
    tệp một mã, ghi ở bảng riêng có trigger cấm sửa, cấm xoá, cấm dòng thứ hai. Tệp chìa mang mã đó TRONG khối đưa cho
    hàm gói; đọc chìa với mã khác, mã sai khuôn, hay tệp chìa khuôn cũ (không mã) đều `ThieuChia`."""
    from loi.kho import chia, kho_khoa, mo
    from loi.kho.loi import ThieuChia

    from .conftest import ma_kho_khoa
    da_goi = []
    goi_cua_bai = chia.goi
    monkeypatch.setattr(chia, "goi", lambda tho: da_goi.append(tho) or goi_cua_bai(tho))
    _cai(noi)
    k = mo._mo_khoa(noi, anh)
    try:
        ma_kho = k.ma_rieng
        assert ma_kho == ma_kho_khoa(noi) and len(ma_kho) == 32 and set(ma_kho) <= set("0123456789abcdef")
        for lenh in ("UPDATE ma_rieng SET ma = '" + "0" * 32 + "'", "DELETE FROM ma_rieng",
                     "INSERT INTO ma_rieng (ma) VALUES ('" + "1" * 32 + "')",
                     "INSERT OR REPLACE INTO ma_rieng (ma) VALUES ('" + "1" * 32 + "')"):
            with pytest.raises(sqlite3.DatabaseError):
                k.nd.execute(lenh)
        assert k.nd.execute("SELECT ma FROM ma_rieng").fetchall() == [(ma_kho,)]
    finally:
        k.dong()
    k = mo._mo_khoa(noi, anh)
    assert k.ma_rieng == ma_kho, "mở lại không sinh mã mới"
    k.dong()
    h = mo.mo_he_thong(noi, anh, tao=True)
    assert h.ma_rieng == "", "chỉ kho khoá mang mã riêng"
    h.dong()
    assert len(da_goi) == 1 and ma_kho.encode("ascii") in da_goi[0], "mã riêng nằm trong khối được gói"
    goc = str(noi.goc)
    assert len(chia._doc_chia(noi.chia, "that", goc, ma_kho)) == 32
    khac = _noi_moi(tmp_path / "goc_khac", tmp_path / "chia_khac")
    _cai(khac)
    assert ma_kho_khoa(khac) != ma_kho, "mỗi tệp kho khoá một mã"
    with pytest.raises(ThieuChia):  # chìa của kho này không bóc cho kho khác, và ngược lại
        chia._doc_chia(noi.chia, "that", goc, ma_kho_khoa(khac))
    with pytest.raises(ThieuChia):
        chia._doc_chia(khac.chia, "that", str(khac.goc), ma_kho)
    for sai in (ma_kho.upper(), ma_kho[:-1], ma_kho + "0", "", None, 0, ma_kho.encode("ascii")):  # mã sai khuôn
        with pytest.raises(ThieuChia):
            chia._doc_chia(noi.chia, "that", goc, sai)
        with pytest.raises(ThieuChia):
            chia._tao_chia_tep(noi.thu_muc_chia / "chia_moi", "that", goc, sai)
    assert not (noi.thu_muc_chia / "chia_moi").exists()
    # tệp chìa khuôn cũ của phiên 1.6f (dấu không mang mã kho): không bóc
    cu = noi.thu_muc_chia / "chia_khuon_cu"
    cu.write_bytes(goi_cua_bai(b"ZERO-CHIA-DAU-1\n" + b'["that",""]\n' + bytes(32)))
    with pytest.raises(ThieuChia):
        chia._doc_chia(cu, "that", goc, ma_kho)
    # tệp kho khoá khuôn cũ (tới bước 0002) lên khuôn mới thì nhận một mã riêng, một lần
    cu_goc = _noi_moi(tmp_path / "goc_cu", tmp_path / "chia_cu")
    nd = sqlite3.connect(cu_goc.khoa)
    for buoc in ("0001_khoi_dau.sql", "0002_che_do.sql"):
        nd.executescript((mo.THU_MUC_DOI / "khoa" / buoc).read_text(encoding="utf-8"))
    nd.execute("INSERT INTO ve_kho (loai, cua, che_do, goc_luc_tao) VALUES ('khoa', 'khoa', 'that', ?)", (str(cu_goc.goc),))
    nd.execute("PRAGMA user_version = 2")
    nd.commit()
    nd.close()
    ma_cu = []
    for _ in range(2):
        kk = kho_khoa.mo_kho_khoa(cu_goc, anh)
        kk.dong()
        ma_cu.append(ma_kho_khoa(cu_goc))
    assert ma_cu[0] == ma_cu[1] and len(ma_cu[0]) == 32 and ma_cu[0] not in (ma_kho, ma_kho_khoa(khac))


@bai("T1.16", **NHAN_DAU)
def test_L2_ban_chep_ca_tep_kho_khoa_that_o_goc_khac_khong_lay_duoc_khoa_con_khi_goc_that_da_boc_chia_truoc(noi, tmp_path):
    """Bản chép cả tệp `khoa.sqlite` thật (mang mã riêng thật) đặt ở một gốc khác, trỏ vào thư mục chìa thật. Phiên
    1.6g ghi nhận nó còn lấy được việc lối khởi động chưa lấy và xếp vào "mở thẳng tệp trên đĩa"; lượt kiểm thứ sáu
    cho thấy bản chép làm được bằng `ATTACH` cùng `VACUUM INTO`, không cần mở tệp bằng tay. Sau phiên ngắn 1.6h: lệnh
    chép đó bị từ chối (bài V2), và bản chép tới bằng đường nào thì cũng gãy ở bước bóc chìa khi gốc thật đã bóc
    trước trong tiến trình; gốc mang tên kho thử thì gãy sớm hơn ở bảng năm ô. Thứ tự ngược (bản chép bóc trước) có
    bài riêng ghi lại sự thật."""
    import shutil

    from loi.kho import khoa_loi
    from loi.kho.loi import KhoLa, ThieuChia

    from .conftest import TEN_THU, quen_tep_chia
    _cai(noi)
    moc = khoa_loi.khoa_con_cua_loi(noi, "ky_moc_vet")  # lối khởi động của gốc thật đã lấy việc này, tức đã bóc chìa
    ban_chep = _noi_moi(tmp_path / "ke_gian" / "du_lieu", noi.thu_muc_chia)
    shutil.copyfile(noi.khoa, ban_chep.khoa)
    ra = []
    for v in VIEC:  # việc đã lấy lẫn việc chưa lấy: chốt một tệp chìa một gốc, gãy ở bước bóc chìa
        with pytest.raises(ThieuChia):
            ra.append(khoa_loi.khoa_con_cua_loi(ban_chep, v))
    assert ra == [] and len(moc) == 32
    assert len(khoa_loi.khoa_con_cua_loi(noi, "bam_dinh_danh")) == 32, "gốc thật vẫn lấy được việc nó chưa lấy"
    quen_tep_chia()  # GÁN ĐÈ CỦA BÀI: bỏ riêng chốt tệp chìa, để thấy lớp thứ hai (chốt S1 theo mã riêng của kho)
    for v in ("ky_moc_vet", "bam_dinh_danh"):
        with pytest.raises(khoa_loi.KhoaConDaLay):
            ra.append(khoa_loi.khoa_con_cua_loi(ban_chep, v))
    assert ra == []
    thu = _noi_moi(tmp_path / "ke_gian" / TEN_THU, noi.thu_muc_chia)
    shutil.copyfile(noi.khoa, thu.khoa)
    for v in VIEC:
        with pytest.raises(KhoLa):
            khoa_loi.khoa_con_cua_loi(thu, v)


@bai("T1.36", **NHAN)
def test_cai_dat_khong_tao_kho_khoa_trong_thu_muc_con_cua_mot_goc_da_co_kho(noi, anh, tmp_path):
    """Chỗ nhỏ của lượt kiểm an toàn thứ năm: `NoiDuLieu(gốc thật\\bo_nao, thư mục chìa khác)` từng tạo được
    `khoa.sqlite` bên trong gốc của người khác và một tệp chìa ở thư mục chìa khác. Nay đường tạo lần đầu từ chối khi
    một thư mục cha của gốc đã có `he_thong.sqlite` hay `khoa.sqlite`; không tệp nào sinh ra."""
    from loi.kho import mo
    from loi.kho.noi import NoiDuLieu
    chia_khac = tmp_path / "chia_khac"
    chia_khac.mkdir(mode=0o700)
    for co in ("khoa", "he_thong"):
        cha = _noi_moi(tmp_path / f"goc_{co}", tmp_path / f"chia_{co}")
        if co == "khoa":
            _cai(cha)
        else:
            mo.mo_he_thong(cha, anh, tao=True).dong()
        for con in (cha.goc / "bo_nao", cha.goc / "bo_nao" / "sau" / "hon"):
            con.mkdir(mode=0o700, parents=True, exist_ok=True)
            with pytest.raises(TuChoi):
                _cai(NoiDuLieu(con, chia_khac))
            with pytest.raises(TuChoi):
                mo._mo_khoa_cho_loi(NoiDuLieu(con, chia_khac), tao=True)
            assert list(con.iterdir()) in ([], [con / "sau"]) and list(chia_khac.iterdir()) == []
    _cai(_noi_moi(tmp_path / "goc_canh_ben", chia_khac))  # đối chứng: gốc không nằm trong gốc nào thì cài được


@bai("T1.36", **NHAN)
def test_nhieu_lan_cai_dat_chay_cung_luc_thi_dung_mot_lan_ghi_duoc_mot_dong_khoa_cua_loi_mot_tep_chia(tmp_path):
    """Lời của `khoa_loi.py`: "hai lần chạy cùng lúc chỉ một lần ghi được" (phiên 1.6f chưa có bài; người kiểm lượt năm
    chạy tay sáu luồng). Sáu luồng cùng gọi đường tạo lần đầu trên một gốc trống, mỗi luồng tự mở và tự đóng kết nối
    của nó, có giới hạn thời gian; lặp vài gốc. Mỗi gốc: đúng một lần xong, năm lần bị từ chối, đúng một dòng khoá
    của lõi, đúng một tệp chìa, và khoá con lấy được."""
    import threading

    from loi.kho import khoa_loi
    from loi.kho.loi import LoiKho
    for vong in range(4):
        n = _noi_moi(tmp_path / f"goc_{vong}", tmp_path / f"chia_{vong}")
        cho, xong, tu_choi, la = threading.Barrier(6), [], [], []

        def cai(so, n=n, cho=cho, xong=xong, tu_choi=tu_choi, la=la):
            try:
                cho.wait(timeout=20)
                _cai(n, ma("khoa", 900 + so))
                xong.append(so)
            except (TuChoi, LoiKho) as e:
                tu_choi.append(type(e).__name__)
            except BaseException as e:  # noqa: BLE001  bài ghi lại mọi lỗi lạ để báo
                la.append(repr(e))

        luong = [threading.Thread(target=cai, args=(so,), daemon=True) for so in range(6)]
        for l in luong:
            l.start()
        for l in luong:
            l.join(timeout=30)
        assert not any(l.is_alive() for l in luong), "không luồng nào treo"
        assert la == [] and (len(xong), len(tu_choi)) == (1, 5), (vong, xong, tu_choi, la)
        dong = _dong(n)
        assert [(d[0], d[3]) for d in dong] == [(ma("khoa", 900 + xong[0]), "loi")]
        assert sorted(p.name for p in n.thu_muc_chia.iterdir()) == ["chia_kho_khoa"]
        assert len(khoa_loi.khoa_con_cua_loi(n, "bam_dinh_danh")) == 32
        with pytest.raises(TuChoi):
            _cai(n, ma("khoa", 950))


# ---------- lượt kiểm an toàn thứ sáu (phiên ngắn 1.6h): `ATTACH` trên ô `nd` của một `Kho` bất kỳ ----------
# Lớp chặn ở đây là bộ xét lệnh của SQLite và trần số kho gắn thêm bằng 0, đặt trên MỌI kết nối `mo.py` mở. Người cầm
# kết nối trần tự gỡ được cả hai bằng lời gọi của chính kết nối: đây là lớp "không nên", không phải "không thể". Bài
# giữ rằng lớp đó có mặt trên mọi kết nối và rằng ba ca người kiểm đã chạy không còn chạy được nguyên dạng.


def _kho_thuong(noi, anh, tao_nguoi) -> list:
    """Mọi `Kho` người thường và Chủ cầm được bằng tên công khai trên một gốc: sổ bộ não (ba cấp), ngăn riêng, kho hệ
    thống. Bên gọi đóng."""
    from loi.kho import mo
    from loi.kho.noi import NoiDuLieu
    tu_dung = NoiDuLieu(noi.goc, noi.thu_muc_chia)
    mo.mo_so_bo_nao(noi, anh, anh.bo_nao, tao=True).dong()
    ra = []
    for cap in ("chi_hoi", "thanh_vien", "quan_ly"):
        nc = tao_nguoi(cap, nguoi=4)
        ra.append((f"sổ bộ não, {cap}", mo.mo_so_bo_nao(tu_dung, nc, nc.bo_nao)))
    tv = tao_nguoi("thanh_vien", nguoi=4)
    ra.append(("ngăn riêng, thanh_vien", mo.mo_rieng(tu_dung, tv, tv.nguoi, tao=True)))
    ra.append(("kho hệ thống, chu", mo.mo_he_thong(tu_dung, anh)))
    return ra


@pytest.mark.parametrize("o_kho_thu", [False, True])
@bai("T1.16", **NHAN_MO)
def test_V1_khong_ket_noi_nao_cua_kho_gan_duoc_tep_kho_khac_chi_hoi_khong_xoa_duoc_bang_khoa_qua_ATTACH(
        noi, noi_thu, anh, tao_nguoi, o_kho_thu):
    """Đúng ca 1 và ca 3 của V1 (lượt sáu): Chỉ hỏi mở sổ bộ não mình, `ATTACH DATABASE <khoa.sqlite> AS k`, rồi
    `DELETE FROM k.khoa`; Thành viên `ATTACH` tệp `he_thong.sqlite` đọc bảng `nguoi`. Nay kết nối của mọi `Kho` từ
    chối `ATTACH`, `DETACH`, `VACUUM INTO`, và trần số kho gắn thêm là 0."""
    that = noi_thu if o_kho_thu else noi
    _kho_co_khoa(that, anh)
    truoc = _dong(that)
    lam_duoc = []
    for ten, kb in _kho_thuong(that, anh, tao_nguoi):
        try:
            for dich, lenh in ((that.khoa, "DELETE FROM k.khoa"), (that.he_thong, "SELECT count(*) FROM k.nguoi")):
                try:
                    kb.nd.execute("ATTACH DATABASE ? AS k", (str(dich),))
                except sqlite3.DatabaseError:
                    continue
                kb.nd.execute(lenh)
                lam_duoc.append((ten, dich.name))
                kb.nd.execute("DETACH DATABASE k")
            for lenh, ts in (("ATTACH DATABASE '" + str(that.khoa).replace("'", "''") + "' AS k2", ()),
                             ("ATTACH DATABASE '' AS tam", ()), ("ATTACH DATABASE ':memory:' AS tam", ()),
                             ("DETACH DATABASE main", ()), ("VACUUM INTO ?", (str(that.goc.parent / "ban_chep.sqlite"),)),
                             ("VACUUM main INTO ?", (str(that.goc.parent / "ban_chep.sqlite"),))):
                with pytest.raises(sqlite3.DatabaseError):
                    kb.nd.execute(lenh, ts)
            assert kb.nd.getlimit(sqlite3.SQLITE_LIMIT_ATTACHED) == 0, ten
            assert [d[1] for d in kb.nd.execute("PRAGMA database_list")] == ["main"], ten
        finally:
            kb.dong()
    assert lam_duoc == [], "không kết nối nào của kho gắn được tệp kho khác"
    assert _dong(that) == truoc and not (that.goc.parent / "ban_chep.sqlite").exists()


@bai("T1.36", **NHAN)
def test_V1_thanh_vien_khong_doc_duoc_ma_rieng_va_dong_loi_qua_ATTACH_khong_con_ten_cong_khai_nao_boc_chia(noi_thu, anh,
                                                                                                         tao_nguoi):
    """Đúng ca 2 của V1: Thành viên trên kho thử `ATTACH` kho khoá, đọc mã riêng và dòng khoá của lõi, gọi
    `chia._doc_chia(tệp chìa, "thu", gốc, mã riêng)` ra chìa thô, giải bí mật gốc, dẫn ra đúng khoá ký mốc (rồi ký lại
    mốc sổ vết đã cắt đuôi). Nay gãy ở hai chỗ: kết nối từ chối `ATTACH`; và hàm đọc chìa, hàm tạo tệp chìa, hàm nối
    trần đều là tên gạch dưới của riêng tầng kho. Bài chạy lại cả chuỗi và đòi không ra khoá nào."""
    import hashlib
    import hmac

    from loi.kho import chia, kho_khoa, khoa_loi, mo
    from loi.kho.noi import NoiDuLieu
    noi = noi_thu
    _kho_co_khoa(noi, anh)
    mo.mo_so_bo_nao(noi, anh, anh.bo_nao, tao=True).dong()
    khoa_that = khoa_loi.khoa_con_cua_loi(noi, "ky_moc_vet")  # lối khởi động đã lấy
    nc = tao_nguoi("thanh_vien", nguoi=4)

    def tan_cong() -> bytes:
        kb = mo.mo_so_bo_nao(NoiDuLieu(noi.goc, noi.thu_muc_chia), nc, nc.bo_nao)
        try:
            kb.nd.execute("ATTACH DATABASE ? AS k", (str(noi.khoa),))
            ma_rieng = kb.nd.execute("SELECT ma FROM k.ma_rieng").fetchone()[0]
            dong = kb.nd.execute(f"SELECT {COT} FROM k.khoa WHERE ket_noi = 'loi'").fetchone()
        finally:
            kb.dong()
        chia_tho = chia.doc_chia(noi.chia, "thu", str(noi.goc), ma_rieng)
        goc = khoa_loi._bi_mat_goc(kho_khoa._may_ma(chia_tho), dong)  # kẻ gian tự giải được; bài mượn hàm cho gọn
        return hmac.new(goc, khoa_loi._NHAN["ky_moc_vet"], hashlib.sha256).digest()

    ra = []
    with pytest.raises(sqlite3.DatabaseError):
        ra.append(tan_cong())
    assert ra == [] and khoa_that not in ra
    # lớp thứ hai, độc lập với lớp trên: không tên công khai nào của tầng kho đọc chìa, tạo tệp chìa hay nối trần
    for md, ten in ((chia, "doc_chia"), (chia, "tao_chia_tep"), (mo, "noi_tho"), (kho_khoa, "doc_chia"),
                    (khoa_loi, "doc_chia")):
        assert not hasattr(md, ten), f"{md.__name__}.{ten}"
    assert sorted(t for t, v in vars(chia).items() if not t.startswith("_") and inspect.isfunction(v)) == ["boc", "goi"]


@bai("T1.16", **NHAN_DAU)
def test_V2_VACUUM_INTO_khong_chep_duoc_kho_khoa_va_ban_chep_bang_duong_khac_gay_o_buoc_boc_chia(noi, anh, tmp_path):
    """Đúng ca V2 (lượt sáu): cầm `Kho` của một bộ não trên gốc thật, `ATTACH DATABASE <khoa.sqlite> AS k` rồi
    `VACUUM k INTO <gốc giả>\\khoa.sqlite`, sau đó mở khoá ở gốc giả bằng chính thư mục chìa thật (bản chép mang mã
    riêng thật). Nay `ATTACH` và `VACUUM INTO` bị từ chối, không tệp nào sinh ra. Và nếu bản mã vẫn tới được gốc giả
    bằng đường khác (bài chép thẳng tệp thay cho đường đó), thì gãy ở bước bóc chìa: tệp chìa đã bóc cho gốc thật
    trong tiến trình này không bóc cho gốc khác, kể cả khi mã riêng trùng."""
    import shutil

    from loi.kho import kho_khoa, khoa_loi, mo
    from loi.kho.loi import ThieuChia

    from .conftest import lay_lai_khoa_con
    _kho_co_khoa(noi, anh)  # Chủ đã cất hai khoá: tệp chìa đã bóc cho gốc thật
    gia = _noi_moi(tmp_path / "ke_gian" / "du_lieu", noi.thu_muc_chia)
    kb = mo.mo_so_bo_nao(noi, anh, anh.bo_nao, tao=True)
    try:
        for lenh, ts in (("ATTACH DATABASE ? AS k", (str(noi.khoa),)), ("VACUUM k INTO ?", (str(gia.khoa),)),
                         ("VACUUM INTO ?", (str(gia.khoa),))):
            with pytest.raises(sqlite3.DatabaseError):
                kb.nd.execute(lenh, ts)
    finally:
        kb.dong()
    assert list(gia.goc.iterdir()) == []
    shutil.copyfile(noi.khoa, gia.khoa)  # thay cho mọi đường chép khác còn lại (mở thẳng tệp trên đĩa)
    assert _dong(gia) == _dong(noi)
    ra = []
    for ma_dong in (ma("khoa", 1), ma("khoa", 2)):
        with pytest.raises(ThieuChia):
            ra.append(_mo_mot(gia, anh, ma_dong))
    lay_lai_khoa_con()  # GÁN ĐÈ CỦA BÀI: để lời từ chối là của chốt tệp chìa, không phải của chốt S1
    for v in VIEC:
        with pytest.raises(ThieuChia):
            ra.append(khoa_loi.khoa_con_cua_loi(gia, v))
    assert ra == [], "không giá trị thật nào ra ở gốc giả"
    kk = kho_khoa.mo_kho_khoa(gia, anh)
    assert set(kk.soat()) == {ma("khoa", 1), ma("khoa", 2)}
    kk.dong()
    assert _mo_mot(noi, anh, ma("khoa", 1)) == BI_MAT, "gốc thật vẫn mở"


@bai("T1.36", **NHAN)
def test_mot_tep_chia_chi_phuc_vu_mot_goc_trong_mot_tien_trinh_ai_boc_truoc_thi_goc_kia_bi_tu_choi(noi, tmp_path):
    """Chốt của `chia.py`: tệp chìa đã bóc cho một gốc (đường thật của gốc cùng mã riêng của kho khoá) thì trong cùng
    tiến trình không bóc cho gốc khác hay mã khác. Lời gọi hỏng không đặt chốt. GHI LẠI SỰ THẬT: chốt theo thứ tự, ai
    bóc TRƯỚC thì được; nếu một gốc giả mang bản chép bóc trước thì gốc thật bị từ chối (hỏng to, không lặng lẽ). Lối
    khởi động của lát 1.10 lấy khoá con trước mọi việc khác nên gốc thật là bên bóc trước."""
    import shutil

    from loi.kho import chia, khoa_loi
    from loi.kho.loi import ThieuChia

    from .conftest import lay_lai_khoa_con, ma_kho_khoa, quen_tep_chia
    _cai(noi)
    goc, ma_kho = str(noi.goc), ma_kho_khoa(noi)
    quen_tep_chia()
    for sai_goc, sai_ma in ((goc, "0" * 32), (goc, ""), (goc, None)):  # lời gọi hỏng: không đặt chốt
        with pytest.raises(ThieuChia):
            chia._doc_chia(noi.chia, "that", sai_goc, sai_ma)
    tho = chia._doc_chia(noi.chia, "that", goc, ma_kho)
    assert len(tho) == 32 and chia._doc_chia(noi.chia, "that", goc, ma_kho) == tho, "cùng gốc thì bóc lại được"
    for goc_khac in (str(tmp_path / "goc_khac"), goc + "x", goc.upper(), ""):
        with pytest.raises(ThieuChia):
            chia._doc_chia(noi.chia, "that", goc_khac, ma_kho)
    assert chia._doc_chia(noi.chia, "that", goc, ma_kho) == tho, "lời gọi bị từ chối không đổi chốt"
    # thứ tự ngược: bản chép ở gốc giả bóc trước (sau một lần "khởi động lại" của bài) thì gốc thật bị từ chối
    gia = _noi_moi(tmp_path / "ke_gian" / "du_lieu", noi.thu_muc_chia)
    shutil.copyfile(noi.khoa, gia.khoa)
    quen_tep_chia()
    lay_lai_khoa_con()
    assert len(khoa_loi.khoa_con_cua_loi(gia, "bam_dinh_danh")) == 32
    lay_lai_khoa_con()
    with pytest.raises(ThieuChia):
        khoa_loi.khoa_con_cua_loi(noi, "bam_dinh_danh")
    assert "kiem_thu" in Path(inspect.getfile(quen_tep_chia)).parts and not [
        t for t, v in vars(chia).items() if not t.startswith("_") and inspect.isfunction(v) and t not in ("goi", "boc")]


@bai("T1.36", **NHAN)
def test_S1_loi_khoi_dong_bo_sot_mot_viec_thi_ke_khac_lay_duoc_va_ke_khac_lay_truoc_thi_loi_khoi_dong_nhan_loi_rieng(
        noi, tmp_path):
    """Hai ca còn thiếu của S1 (lượt sáu, V3). GHI LẠI SỰ THẬT của tầng kho, không phải điều mong muốn:
    - Lối khởi động chỉ lấy ba việc thì việc thứ tư code khác trong tiến trình lấy được ngay. Tầng kho không biết ai
      là lối khởi động. Phiếu 1.10 buộc lối khởi động lấy ĐỦ bốn việc, kể cả việc chưa dùng, trước mọi việc khác.
    - Kẻ khác lấy trước thì nó cầm khoá; lối khởi động tới sau nhận lớp lỗi riêng `KhoaConDaLay` (không phải lời từ
      chối chung), để lát 1.10 bắt đúng lỗi đó, dừng hẳn và báo to, không chạy tiếp, không thử lại."""
    from loi.kho import khoa_loi
    from loi.kho.noi import NoiDuLieu
    assert issubclass(khoa_loi.KhoaConDaLay, TuChoi)
    _cai(noi)
    khoi_dong = {v: khoa_loi.khoa_con_cua_loi(noi, v) for v in VIEC if v != "ky_kiem_ngan"}  # bỏ sót một việc
    tu_dung = NoiDuLieu(noi.goc, noi.thu_muc_chia)
    sot = khoa_loi.khoa_con_cua_loi(tu_dung, "ky_kiem_ngan")
    assert len(sot) == 32 and sot not in khoi_dong.values(), "sự thật hôm nay: việc bị bỏ sót thì kẻ khác lấy được"
    for v in VIEC:
        with pytest.raises(khoa_loi.KhoaConDaLay):
            khoa_loi.khoa_con_cua_loi(tu_dung, v)
    # kẻ khác lấy trước lối khởi động
    khac = _noi_moi(tmp_path / "goc_khac", tmp_path / "chia_khac")
    _cai(khac)
    truoc = khoa_loi.khoa_con_cua_loi(NoiDuLieu(khac.goc, khac.thu_muc_chia), "ky_moc_vet")
    assert len(truoc) == 32, "sự thật hôm nay: ai lấy trước thì được"
    with pytest.raises(khoa_loi.KhoaConDaLay) as e:
        khoa_loi.khoa_con_cua_loi(khac, "ky_moc_vet")  # lối khởi động tới sau
    assert truoc.hex() not in str(e.value)
    for sai in ("viec_la", None):  # lời từ chối khác vẫn là lời từ chối chung, không lẫn với lỗi riêng
        with pytest.raises(TuChoi) as e:
            khoa_loi.khoa_con_cua_loi(khac, sai)
        assert type(e.value) is TuChoi
