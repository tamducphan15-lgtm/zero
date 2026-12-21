"""Ba đường vòng V1, V2, V3 của lượt kiểm an toàn thứ ba (phiên nối 1.9g), tái hiện đúng cách người kiểm đã chạy:
chỉ dùng tên công khai, quanh chính chỗ sửa M1 của phiên 1.9f. Đường V4 (cấu hình) nằm ở bài của tầng kho,
`kiem_thu\\p01\\kho_du_lieu\\test_cau_hinh.py`."""

import ast
import copy
import dataclasses
import os
import sqlite3
import types
from pathlib import Path

import pytest

from dung.phu import bai
from kiem_thu.p01.nguoi.conftest import KHOA_BAM, T0, SinhMa, noi_thu_muc, vet_theo_bo_nao
from kiem_thu.p01.nguoi.test_dau_niem_tung_tang import _ten_duoc_goi, _tep_san_pham
from kiem_thu.p01.nguoi.test_lot_moi_luot_hai import _dem_so
from loi.hop_dong.chung import TuChoi
from loi.hop_dong.m1_nguoi import DauHieu, KhongBietLaAi, NguCanhNguoi
from loi.kho import mo
from loi.kho.noi import NoiDuLieu
from loi.nguoi import so as so_nguoi

NHAN = dict(lat="1.9", ma=[], cau=[3, 4, 11], nguyen_ly=["P6"])


# ---------- V1: mở phiên không cần lối đăng nhập, gọi hàm của lớp ----------


def _goi_ham_cua_lop(so, chu, dh):
    return so_nguoi.LoiDangNhap.mo_phien(types.SimpleNamespace(_so=so), chu, dh, "máy lạ", T0)


def _khong_qua_ham_dung(so, chu, dh):
    loi = object.__new__(so_nguoi.LoiDangNhap)
    loi._so = so
    return loi.mo_phien(chu, dh, "máy lạ", T0)


def _lop_con_bo_ham_dung(so, chu, dh):
    class LoiCon(so_nguoi.LoiDangNhap):
        def __init__(self, so):
            self._so = so

    return LoiCon(so).mo_phien(chu, dh, "máy lạ", T0)


BA_KIEU_V1 = {"gọi hàm của lớp với một vật giả mang ô _so": _goi_ham_cua_lop,
              "object.__new__ rồi gán ô _so": _khong_qua_ham_dung,
              "lớp con bỏ qua hàm dựng": _lop_con_bo_ham_dung}


@bai("T1.1", **NHAN)
@pytest.mark.parametrize("kieu", list(BA_KIEU_V1))
def test_V1_mo_phien_chi_chay_tren_dung_loi_dang_nhap_ma_mo_so_nguoi_da_phat(that, kieu):
    """Đường V1: code cầm Sổ người chung gọi `LoiDangNhap.mo_phien` mà không cầm lối đăng nhập nào, rồi `nhan_dien`
    từng ra ngữ cảnh cấp chu, tại máy, có dấu thật. Nay `mo_phien` chỉ chạy trên ĐÚNG đối tượng đã phát."""
    dh = DauHieu(dinh_danh=f"cua-sau-{list(BA_KIEU_V1).index(kieu)}", cong="tai_may", co_chia_tai_may=True)
    truoc = _dem_so(that)
    with pytest.raises((TuChoi, TypeError)):
        BA_KIEU_V1[kieu](that.so, that.chu, dh)
    assert _dem_so(that) == truoc, "không phiên nào, không dòng vết nào được thêm"
    with pytest.raises(KhongBietLaAi):
        that.so.nhan_dien("web", dh, T0)
    assert _dem_so(that)[:5] == truoc[:5]


@bai("T1.1", **NHAN)
def test_V1_ban_chep_cua_loi_dang_nhap_that_va_loi_bi_doi_so_cung_khong_mo_duoc_phien(that, tao_so):
    """Hai kiểu gần V1: bản chép của lối đăng nhập thật; và lối đăng nhập thật của gốc KHÁC bị gán đè ô sổ sang Sổ
    người này. Đối chứng: đúng lối đã phát thì mở được, và ra ngữ cảnh của Chủ."""
    dh = DauHieu(dinh_danh="cua-sau-chep", cong="tai_may", co_chia_tai_may=True)
    khac = tao_so()
    truoc = _dem_so(that)
    with pytest.raises(TuChoi):
        copy.copy(that.dang_nhap).mo_phien(that.chu, dh, "máy lạ", T0)
    khac.dang_nhap._so = that.so  # ô gạch dưới bị gán đè: lối của gốc khác vẫn chỉ mở phiên ở sổ của nó
    khac.dang_nhap.mo_phien(khac.chu, dh, "máy lạ", T0)
    assert _dem_so(that) == truoc
    with pytest.raises(KhongBietLaAi):
        that.so.nhan_dien("web", dh, T0)
    phien = that.dang_nhap.mo_phien(that.chu, dh, "máy nhà", T0)
    nc = that.so.nhan_dien("web", dh, T0)
    assert (nc.nguoi, nc.cap, nc.phien, nc.tai_may) == (that.chu, "chu", phien, True)


# ---------- V2: Sổ người thứ hai trên cùng gốc bằng đường có tiền tố thiết bị hay đường mạng ----------


def _cach_viet(goc: Path) -> dict:
    g = str(goc)
    return {"tiền tố \\\\?\\": "\\\\?\\" + g, "tiền tố \\\\.\\": "\\\\.\\" + g,
            "đường mạng localhost": "\\\\localhost\\" + g[0] + "$" + g[2:],
            "đường mạng 127.0.0.1": "\\\\127.0.0.1\\" + g[0] + "$" + g[2:],
            "gạch xuôi //?/": "//?/" + g.replace("\\", "/"), "gạch xuôi //máy/chia": "//localhost/" + g[0] + "$/x"}


def _cam_he_tep(m):
    """Trong khối này mọi lời gọi xuống hệ tệp và mọi lần nối SQLite đều làm bài đỏ: gốc viết kiểu đường mạng làm
    Windows TREO trong lời gọi mạng (người kiểm đã gặp), nên phép từ chối phải xét CHUỖI trước khi đụng hệ tệp."""
    def cam(ten):
        def ham(*a, **kw):
            raise AssertionError(f"hệ tệp bị gọi ({ten}) trước khi gốc bị từ chối: {a[:1]!r}")
        return ham

    for ten in ("stat", "lstat", "listdir", "scandir", "open", "mkdir"):
        m.setattr(os, ten, cam(f"os.{ten}"))
    for ten in ("realpath", "exists", "isdir", "samefile", "abspath"):
        m.setattr(os.path, ten, cam(f"os.path.{ten}"))
    for ten in ("resolve", "exists", "is_dir", "is_file", "stat", "iterdir", "samefile", "absolute"):
        m.setattr(Path, ten, cam(f"Path.{ten}"))
    m.setattr(sqlite3, "connect", cam("sqlite3.connect"))


@bai("T1.1", **NHAN)
@pytest.mark.parametrize("la_thu", [False, True], ids=["kho_that", "kho_thu"])
def test_V2_goc_bat_dau_bang_hai_gach_cheo_bi_tu_choi_ngay_o_ham_dung_khong_loi_goi_he_tep_nao(tao_so, tmp_path,
                                                                                            monkeypatch, la_thu):
    """Đường V2: `NoiDuLieu(Path("\\\\?\\" + gốc thật))` từng qua được `goc_that` (`resolve()` giữ nguyên tiền tố) và mở
    được Sổ người thứ hai trên chính `he_thong.sqlite` thật. Nay mọi gốc bắt đầu bằng hai gạch chéo bị từ chối ngay
    ở hàm dựng nơi dữ liệu; và nếu ô gốc bị gán đè sau khi dựng thì lần mở đầu tiên từ chối, cũng chưa đụng hệ tệp."""
    from loi.kho import cau_hinh, kho_khoa, rac

    s = tao_so(thu=la_thu)
    chia = tmp_path / "chia_cua_bai"
    chia.mkdir()
    truoc, cac = _dem_so(s), _cach_viet(s.goc)
    with monkeypatch.context() as m:
        _cam_he_tep(m)
        for cach, viet in cac.items():
            with pytest.raises(TuChoi, match="hai gạch chéo"):
                NoiDuLieu(Path(viet))
            with pytest.raises(TuChoi, match="hai gạch chéo"):
                NoiDuLieu(s.goc, Path(viet))  # thư mục chìa cũng vậy
            noi = NoiDuLieu(s.goc)
            object.__setattr__(noi, "goc", Path(viet))  # ô gốc bị gán đè sau khi dựng
            for ten, lam in {
                    "goc_that": noi.goc_that,
                    "mo_so_nguoi": lambda: so_nguoi.mo_so_nguoi(noi, SinhMa(700_000), b"z" * 32),
                    "mo_he_thong_cho_so_nguoi": lambda: mo.mo_he_thong_cho_so_nguoi(noi),
                    "dung_chu_dau_tien": lambda: so_nguoi.dung_chu_dau_tien(
                        noi, "Chủ lạ", "Bộ não lạ", DauHieu(dinh_danh="x", cong="tai_may", co_chia_tai_may=True),
                        SinhMa(800_000), T0),
                    "mo_he_thong": lambda: mo.mo_he_thong(noi, s.anh),
                    "mo_so_bo_nao": lambda: mo.mo_so_bo_nao(noi, s.anh, s.bo_nao),
                    "mo_kho_khoa": lambda: kho_khoa.mo_kho_khoa(noi, s.anh),
                    "bo_vao_rac": lambda: rac.bo_vao_rac(noi, s.anh, ma="rac_" + "0" * 25 + "7", loai="bo_nao", cho_cu=s.bo_nao,
                                                      nguoi_tao=s.chu, luc=T0),
                    "ghi_cau_hinh": lambda: cau_hinh.ghi_cau_hinh(Path(viet) / "cau_hinh.json", {"muc": "RONG"},
                                                                 nguoi=s.anh),
                    "ghi_cau_hinh không người": lambda: cau_hinh.ghi_cau_hinh(Path(viet) / "cau_hinh.json",
                                                                             {"muc": "RONG"})}.items():
                with pytest.raises(TuChoi):
                    lam()
                    pytest.fail(f"{cach}: {ten} không từ chối")
    assert _dem_so(s) == truoc and (s.goc / "bo_nao").is_dir() == (s.goc / "bo_nao").exists()
    assert not (s.goc / "cau_hinh.json").exists() and not (s.goc / "thung_rac").exists()


@bai("T1.1", **NHAN)
def test_V2_chot_mot_goc_mot_so_nguoi_so_theo_danh_tinh_thu_muc_khong_chi_so_chuoi(that, tmp_path, monkeypatch):
    """Nửa sau của V2: chốt "một gốc một Sổ người" từng so bằng chuỗi. Bài giả lập MỘT cách viết khác của cùng thư mục
    mà phép so chuỗi của `goc_that` để lọt (GÁN ĐÈ CỦA BÀI lên hai phép xét đường thật, gốc viết qua một lối nối
    trong `tmp_path`): chốt vẫn phải nhận ra đó là cùng một thư mục trên đĩa và từ chối."""
    loi_noi = tmp_path / "cach_viet_khac"
    noi_thu_muc(loi_noi, that.goc)
    assert os.path.samefile(loi_noi, that.goc) and str(loi_noi) != str(that.goc)
    monkeypatch.setattr(NoiDuLieu, "goc_that", lambda self: str(self.goc))
    monkeypatch.setattr(NoiDuLieu, "la_duong_that", lambda self, duong: True)
    truoc = _dem_so(that)
    for lam in (lambda: mo.mo_he_thong_cho_so_nguoi(NoiDuLieu(loi_noi)),
                lambda: so_nguoi.mo_so_nguoi(NoiDuLieu(loi_noi), SinhMa(700_000), b"z" * 32)):
        try:
            with pytest.raises(TuChoi, match="đã có một Sổ người"):
                that.da_mo.append(lam())
        finally:
            for vat in that.da_mo[1:]:
                (vat[0]._kho if type(vat) is tuple else vat).dong()
            del that.da_mo[1:]
    assert _dem_so(that) == truoc


# ---------- V3: đối tượng ngữ cảnh có dấu của người mở kho không nằm ở ô công khai nào ----------


def _o_cong_khai(vat):
    """(tên, giá trị) của mọi thuộc tính không gạch dưới của một đối tượng, không kể hàm; cả phần tử nếu là bộ chứa."""
    if isinstance(vat, dict):
        yield from ((f"[{k!r}]", v) for k, v in vat.items())
    elif isinstance(vat, (tuple, list, set, frozenset)):
        yield from ((f"[{i}]", v) for i, v in enumerate(vat))
    if isinstance(vat, (str, bytes, int, float, bool, type(None), Path)):
        return
    for ten in dir(vat):
        if ten.startswith("_"):
            continue
        try:
            gt = getattr(vat, ten)
        except Exception:  # noqa: BLE001 - thuộc tính tính ra lỗi thì không phát gì
            continue
        if not callable(gt):
            yield ten, gt


def _la_cam(gt) -> str | None:
    if type(gt) is NguCanhNguoi and gt.dau:
        return "NguCanhNguoi có dấu"
    for lop, ten in ((so_nguoi.LoiDangNhap, "LoiDangNhap"), (so_nguoi.SoNguoiThat, "SoNguoiThat"), (mo.Kho, "Kho")):
        if isinstance(gt, lop):
            return ten
    return None


def _phat_ra(vat) -> list:
    """Các ô công khai của `vat` là, hay chứa trực tiếp, một thứ không được phát."""
    ra = []
    for ten, gt in _o_cong_khai(vat):
        if _la_cam(gt):
            ra.append((ten, _la_cam(gt)))
            continue
        ra += [(f"{ten}.{con}", _la_cam(chau)) for con, chau in _o_cong_khai(gt) if _la_cam(chau)]
    return ra


@bai("T1.1", **NHAN)
def test_V3_so_vet_cua_bo_nao_do_chu_mo_khong_cho_ra_ngu_canh_co_dau_cua_chu(that):
    """Đường V3: code nào cầm một Sổ vết của bộ não do Chủ mở (hàm ghi vết của mọi tầng đều cầm) từng lấy
    `so_vet.kho.nguoi` ra ĐÚNG đối tượng ngữ cảnh có dấu của Chủ, dùng được ở mọi tầng."""
    so_vet = vet_theo_bo_nao(that)(that.bo_nao)
    with pytest.raises(AttributeError):
        so_vet.kho.nguoi  # noqa: B018 - đúng lời người kiểm đã chạy
    assert not hasattr(so_vet, "kho"), "Sổ vết không phát `Kho` qua ô công khai"
    kho = that.da_mo[-1]
    assert type(kho) is mo.Kho and kho.loai == "bo_nao" and not hasattr(kho, "nguoi")
    assert (kho.ma_nguoi, kho.cap) == (that.chu, "chu"), "`Kho` chỉ giữ mã người và cấp, không giữ đối tượng có dấu"
    assert all(gt is not that.anh for _, gt in _o_cong_khai(kho))
    assert _phat_ra(so_vet) == [] and _phat_ra(kho) == []
    # sổ kín của tầng kho chỉ trả lời trên đúng đối tượng `Kho` mà lối mở đã trả
    assert mo._nguoi_mo_kho(kho) is that.anh and mo._nguoi_mo_kho(that.so._kho) is None
    for gia in (dataclasses.replace(kho), copy.copy(kho), object()):
        with pytest.raises(TuChoi):
            mo._nguoi_mo_kho(gia)


@bai("T1.1", **NHAN)
def test_V3_quet_chay_that_khong_o_cong_khai_nao_cua_lop_san_pham_phat_ngu_canh_co_dau_kho_so_nguoi_loi_dang_nhap(
        that, tmp_path):
    """Dựng từng lớp sản phẩm bằng đường thật rồi duyệt mọi thuộc tính không gạch dưới: không cái nào là, hay chứa
    trực tiếp, một `NguCanhNguoi` có dấu, một `LoiDangNhap`, một Sổ người hay một `Kho`."""
    from loi.kho import kho_khoa
    from loi.nguoi.xem import QuyenXem
    from loi.vet.so import SoVetThat

    vet_cua = vet_theo_bo_nao(that)
    chia = tmp_path / "chia_cua_bai"
    chia.mkdir(mode=0o700)
    kk = kho_khoa.mo_kho_khoa(NoiDuLieu(that.goc, chia), that.anh, tao=True)
    that.da_mo.append(kk._kho)
    he_thong = mo.mo_he_thong(that.noi, that.anh)
    that.da_mo.append(he_thong)
    cac = {"SoNguoiThat": that.so, "LoiDangNhap": that.dang_nhap, "QuyenXem": QuyenXem(that.so, vet_cua),
           "SoVetThat của bộ não": vet_cua(that.bo_nao), "SoVetThat của kho hệ thống": that.so._so_vet,
           "SoVetThat trên kho Chủ mở": SoVetThat(he_thong, that.sinh), "KhoKhoa": kk,
           "Kho hệ thống do Chủ mở": he_thong, "Kho bộ não do Chủ mở": vet_cua(that.bo_nao)._kho,
           "Kho khoá do Chủ mở": kk._kho, "Kho của lối riêng": that.so._kho}
    assert all(type(k) is mo.Kho for ten, k in cac.items() if ten.startswith("Kho "))
    assert {ten: _phat_ra(vat) for ten, vat in cac.items() if _phat_ra(vat)} == {}
    # phép dò của bài bắt được thứ nó nói là bắt: một vật giả mang đủ bốn thứ ở ô công khai
    gia = types.SimpleNamespace(a=that.anh, b=(that.dang_nhap,), c=that.so, d={"k": he_thong}, e=7)
    assert sorted(t for t, _ in _phat_ra(gia)) == ["a", "b.[0]", "c", "d.['k']"]


@pytest.mark.cham  # phiên 1.11c: bài chậm, chỉ chạy ở tầng cuối lát để tầng ghi còn chỗ
@bai("T1.1", **NHAN)
def test_V3_quet_chi_tep_tang_kho_goi_ham_lay_nguoi_mo_kho():
    """Sổ kín "người đã mở kho này" chỉ có một hàm đọc, `mo._nguoi_mo_kho`; ngoài `loi\\kho\\` không tệp sản phẩm nào
    được gọi tên đó, nên không tầng nào khác lấy được đối tượng có dấu từ một `Kho`."""
    sai, da_quet, co_goi = [], 0, []
    for duong, nguon in _tep_san_pham():
        da_quet += 1
        if "_nguoi_mo_kho" in _ten_duoc_goi(ast.parse(nguon)) or "_nguoi_mo_kho" in nguon.replace("def _nguoi_mo_kho", ""):
            (co_goi if duong.startswith("loi/kho/") else sai).append(duong)
    assert sai == [] and da_quet > 30 and "loi/kho/kho_khoa.py" in co_goi
    assert not hasattr(mo, "nguoi" + "_mo_kho"), "tên công khai cũ không còn (lượt kiểm an toàn thứ bốn)"


def _ham_cong_khai_cap_module():
    """(tên đầy đủ, hàm) của mọi hàm công khai cấp module của `loi\\kho\\`, `loi\\vet\\`, `loi\\nguoi\\`."""
    import importlib
    import inspect
    import pkgutil

    for goi in ("loi.kho", "loi.vet", "loi.nguoi"):
        goc = importlib.import_module(goi)
        for thong_tin in [None, *pkgutil.walk_packages(goc.__path__, goi + ".")]:
            mod = goc if thong_tin is None else importlib.import_module(thong_tin.name)
            for ten, ham in vars(mod).items():
                if not ten.startswith("_") and inspect.isfunction(ham) and ham.__module__ == mod.__name__:
                    yield f"{mod.__name__}.{ten}", ham


def _tra_ra_thu_cam(gt) -> bool:
    cam = lambda x: (type(x) is NguCanhNguoi and bool(x.dau)) or isinstance(x, so_nguoi.LoiDangNhap)  # noqa: E731
    return cam(gt) or any(cam(con) for _, con in _o_cong_khai(gt))


@bai("T1.1", **NHAN)
def test_V3_quet_chay_that_khong_ham_cong_khai_cap_module_nao_nhan_kho_so_vet_so_nguoi_ma_tra_ngu_canh_co_dau(
        that, tmp_path):
    """Lượt kiểm an toàn thứ bốn: hàm đọc sổ kín người mở kho của `mo.py` từng là TÊN CÔNG KHAI, đưa một `Kho` do Chủ mở là ra ngay
    ngữ cảnh cấp chu có dấu. Bài gọi THẬT mọi hàm công khai cấp module của ba tầng với từng vật mà code khác có thể
    cầm (`Kho`, Sổ vết, Sổ người, kho khoá, quyền xem): không hàm nào trả ra, hay trả thứ chứa trực tiếp, một
    `NguCanhNguoi` có dấu hay một `LoiDangNhap`."""
    from loi.kho import kho_khoa
    from loi.nguoi.xem import QuyenXem

    vet_cua = vet_theo_bo_nao(that)
    chia = tmp_path / "chia_cua_bai"
    chia.mkdir(mode=0o700)
    kk = kho_khoa.mo_kho_khoa(NoiDuLieu(that.goc, chia), that.anh, tao=True)
    he_thong = mo.mo_he_thong(that.noi, that.anh)
    that.da_mo += [kk._kho, he_thong]
    vat = {"Kho hệ thống do Chủ mở": he_thong, "Kho bộ não do Chủ mở": vet_cua(that.bo_nao)._kho,
           "Kho khoá do Chủ mở": kk._kho, "Kho của lối riêng": that.so._kho, "Sổ vết bộ não": vet_cua(that.bo_nao),
           "Sổ vết hệ thống": that.so._so_vet, "Sổ người": that.so, "KhoKhoa": kk,
           "QuyenXem": QuyenXem(that.so, vet_cua)}
    cac_ham = dict(_ham_cong_khai_cap_module())
    assert len(cac_ham) > 25 and {"loi.kho.mo.la_kho_thu", "loi.nguoi.so.mo_so_nguoi"} <= set(cac_ham)
    lot = []
    for ten_ham, ham in cac_ham.items():
        for ten_vat, v in vat.items():
            try:
                ra = ham(v)
            except Exception:  # noqa: BLE001, S112 - từ chối hay sai tham số đều là không phát gì
                continue
            if _tra_ra_thu_cam(ra):
                lot.append((ten_ham, ten_vat))
    assert lot == []
    assert _tra_ra_thu_cam(that.anh) and _tra_ra_thu_cam((that.dang_nhap,)) and not _tra_ra_thu_cam(he_thong)
    assert all(type(k) is mo.Kho and mo.la_kho_da_mo(k) for t, k in vat.items() if t.startswith("Kho "))
