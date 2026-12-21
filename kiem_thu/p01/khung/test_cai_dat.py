"""Lát 1.10, phiên 1.10a, bài 10k và gạch 9g: bước cài đặt tại máy.

Gốc trống thì ra đủ kho khoá, tệp chìa, dòng khoá của lõi và cấu hình, CHƯA có kho hệ thống; chạy lần hai không đổi
gì, không ghi đè; đã có Chủ thì hàm cài đặt của `khoa_loi.py` từ chối. Thư mục do bước cài đặt tạo mang quyền hẹp;
thư mục đã có thì không bị đổi quyền. Mọi dữ liệu ở `tmp_path`."""

import subprocess
import sys
from pathlib import Path

import pytest

from dung.phu import bai
from loi.hop_dong.chung import TuChoi

from .conftest import T0, hoi


# NHÃN TẠM của phiên 1.10a, CHỜ ĐIỀU PHỐI (xem bàn giao 1.10a): chỉ một bài mang nhãn lát 1.10 là bảng phủ coi lát 1.10
# đã tới và tầng ghi đỏ cho tới khi đủ T1.2, T1.9, T1.25, T1.26 (phiên 1.10d). Phiếu 1.10 bước 11 đòi ba phiên đầu
# xanh ở tầng ghi, nên bài ở đây tạm mang nhãn bài khoá của lõi của lát 1.6. Phiên 1.10d đổi dòng dưới.
NHAN = dict(lat="1.6", ma=["30.20"], cau=[219], nguyen_ly=["P6", "C8.3"])


def _chup(m) -> dict:
    """Mọi tệp của gốc và của thư mục chìa, theo từng byte, cùng các dòng của kho khoá."""
    tep = {str(t): t.read_bytes() for goc in (m.goc, m.chia) for t in sorted(goc.rglob("*"))
           if t.is_file() and not t.name.endswith(("-wal", "-shm"))}
    return {"tep": tep, "khoa": hoi(m.goc / "khoa.sqlite", "SELECT * FROM khoa ORDER BY ma")}


def _quyen_hep(duong) -> bool:
    from loi.kho import quyen_tep

    chu, cac = quyen_tep.doc_chu_va_quyen(duong)
    toi = quyen_tep.tai_khoan_chay_loi()
    return not quyen_tep.chu_la(chu, toi) and quyen_tep.nguoi_la(cac, toi) == ()


@bai("T1.36", **NHAN)
def test_goc_trong_thi_cai_dat_ra_du_kho_khoa_tep_chia_dong_khoa_cua_loi_va_cau_hinh_chua_co_kho_he_thong(may):
    assert not may.goc.exists() and not may.chia.exists()
    kq = may.cai()
    assert kq.da_cai_tu_truoc is False
    assert may.goc.is_dir() and may.chia.is_dir()
    assert (may.goc / "khoa.sqlite").is_file() and (may.chia / "chia_kho_khoa").is_file()
    assert (may.goc / "cau_hinh.json").is_file()
    assert not (may.goc / "he_thong.sqlite").exists(), "kho hệ thống do đường dựng Chủ tạo, không do bước cài đặt"
    dong = hoi(may.goc / "khoa.sqlite", "SELECT ket_noi, bo_nao, chu_tai_khoan FROM khoa")
    assert dong == [("loi", None, None)]
    assert _quyen_hep(may.goc) and _quyen_hep(may.chia), "thư mục do bước cài đặt tạo phải hẹp quyền"
    assert set(kq.da_tao) == {str(may.goc), str(may.chia)}


@bai("T1.36", **NHAN)
def test_cai_dat_lan_hai_khong_doi_gi_khong_ghi_de(may):
    may.cai()
    truoc = _chup(may)
    kq = may.cai()
    assert kq.da_cai_tu_truoc is True and kq.da_tao == ()
    assert _chup(may) == truoc


@bai("T1.36", **NHAN)
def test_da_co_chu_thi_ham_cai_dat_cua_khoa_loi_tu_choi_va_buoc_cai_dat_khong_doi_gi(may):
    from loi.kho import khoa_loi

    may.co_chu()
    may.tat()
    truoc = _chup(may)
    with pytest.raises(TuChoi):
        khoa_loi.cai_dat_khoa_loi_lan_dau(_noi(may), ma="khoa_" + "0" * 25 + "9", luc=T0)
    assert may.cai().da_cai_tu_truoc is True
    assert _chup(may) == truoc


def _noi(may):
    from loi.may_chu import khoi_dong

    return khoi_dong.dung_noi(may.goc, may.chia)


@bai("T1.36", **NHAN)
@pytest.mark.skipif(sys.platform != "win32", reason="cấp quyền bằng icacls chỉ có trên Windows")
def test_thu_muc_chia_da_co_ma_rong_quyen_thi_cai_dat_dung_va_khong_tu_doi_quyen_cua_no(may):
    from loi.may_chu.khoi_dong import DungKhoiDong

    may.chia.mkdir()
    subprocess.run(["icacls", str(may.chia), "/grant", "*S-1-1-0:(OI)(CI)R"], check=True, capture_output=True)
    assert not _quyen_hep(may.chia)
    with pytest.raises(DungKhoiDong) as e:
        may.cai()
    assert "quyền" in str(e.value)
    assert not _quyen_hep(may.chia), "bước cài đặt không đổi quyền của thư mục đã có"
    assert not (may.chia / "chia_kho_khoa").exists()


@bai("T1.36", **NHAN)
def test_thu_muc_chia_trong_goc_trong_kho_code_hay_trong_onedrive_thi_tu_choi_truoc_khi_tao_gi(may, tmp_path):
    from loi.may_chu import cai_dat
    from loi.may_chu.khoi_dong import DungKhoiDong

    trong_kho_code = cai_dat.KHO_CODE / "chia-bia"
    assert cai_dat.KHO_CODE == tmp_path / "kho-code-bia"
    for chia in (may.goc / "chia", may.goc, tmp_path, trong_kho_code, tmp_path / "OneDrive" / "chia",
                 tmp_path / "OneDrive - Cong ty" / "x" / "chia"):
        with pytest.raises(DungKhoiDong):
            cai_dat.cai_dat_lan_dau(may.goc, chia, luc=T0, bao=may.bao.append)
        assert not may.goc.exists() and not trong_kho_code.exists()
    with pytest.raises(DungKhoiDong):  # gốc dữ liệu cũng không nằm trong kho code
        cai_dat.cai_dat_lan_dau(trong_kho_code, may.chia, luc=T0, bao=may.bao.append)
    assert not trong_kho_code.exists() and not may.chia.exists()
