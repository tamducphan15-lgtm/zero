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
