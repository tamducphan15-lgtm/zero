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
