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

# Hở ĐÃ NHẬN, có tên trong danh sách hở của bản sửa thiết kế số 6 (nhóm 1, hạn Phần 14, dòng "Nối thẳng tệp SQLite;
# `noi_tho` cùng `doc_chia`"): hàm nối trần nhận một đường tệp bất kỳ. Bài kê đích danh, không lặng lẽ bỏ qua.
HO_DA_NHAN = {"mo.noi_tho"}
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
    theo_ten = {"noi": [t.noi], "nguoi": t.nguoi, "loai": ["khoa"], "cua": ["khoa"], "tao": [False, True],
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


def _goi_va_xet(ten, ham, t, lo: set, dem: list) -> list:
    """Gọi `ham` với từng bộ tham số; ghi tên vào `lo` nếu một lời gọi trả thứ của kho khoá. Trả các vật đã trả."""
    ra = []
    for kw in _cac_loi_goi(ham, t):
        try:
            vat = ham(**kw)
        except Exception:
            continue
        dem.append(ten)
        if _la_cua_kho_khoa(vat):
            lo.add(ten)
        ra.append(vat)
    return ra


@bai("T1.16", **NHAN_MO)
def test_quet_chay_that_khong_ten_cong_khai_nao_cua_tang_kho_tra_kho_loai_khoa_hay_ket_noi_toi_khoa_sqlite(noi, anh,
                                                                                                           tao_nguoi):
    """Mở rộng bài của 1.6f (chỉ xét `khoa_loi`) sang mọi mô-đun của `loi\\kho\\`, và GỌI THẬT thay vì đọc chữ: mọi
    hàm, mọi lớp công khai, và mọi hàm công khai của vật chúng trả về, với nơi dữ liệu thật, ngữ cảnh của đủ năm cấp,
    loại `khoa`, đường của `khoa.sqlite` và của tệp chìa. Không lời gọi nào được trả `Kho` loại khoa hay kết nối tới
    `khoa.sqlite`, trừ đúng các hở đã nhận kê tên ở `HO_DA_NHAN`. Ô `nd` của `Kho` loại khác là thứ người có quyền mở
    kho đó được cầm (tầng trên chạy SQL qua nó), không thuộc bài này."""
    from loi.kho import mo
    mo_dun = _mo_dun_tang_kho()
    assert {"mo", "kho_khoa", "khoa_loi", "doi_khuon", "rac", "cau_hinh", "quyen_tep", "chia", "noi", "loi"} <= set(mo_dun)
    for ten_md, md in mo_dun.items():  # không ô công khai cấp mô-đun nào đang giữ sẵn một kho hay kết nối
        assert not [ten for ten, vat in vars(md).items() if not ten.startswith("_")
                    and isinstance(vat, (mo.Kho, sqlite3.Connection))], ten_md
    _kho_co_khoa(noi, anh)
    truoc = _dong(noi)
    kho_he_thong = mo.mo_he_thong(noi, anh)
    t = SimpleNamespace(noi=noi, kho_he_thong=kho_he_thong,
                        nguoi=[anh] + [tao_nguoi(c, nguoi=4) for c in ("quan_ly", "thanh_vien", "chi_hoi", "khach")])
    ten_goi = _ten_cong_khai(mo_dun)
    assert {"mo.mo_kho", "mo.mo_he_thong", "mo.noi_tho", "kho_khoa.mo_kho_khoa", "kho_khoa.KhoKhoa", "mo.Kho",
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
    # bài có gọi thật tới đích: các tên chính đều có lời gọi không ném lỗi
    assert {"mo.mo_he_thong", "mo.noi_tho", "kho_khoa.mo_kho_khoa", "kho_khoa.mo_kho_khoa().soat",
            "khoa_loi.soat_kho_khoa_luc_khoi_dong"} <= set(dem), sorted(set(dem))
    assert lo == HO_DA_NHAN, sorted(lo ^ HO_DA_NHAN)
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
