"""Zero tắt thì người canh làm gì, và lần nào tắt cũng còn lý do. Phần cần tiến trình và cửa sổ thật nằm ở dung/thu_canh.py và dung/thu_cap_nhat.py."""
import os
import time
from pathlib import Path

import pytest

from zero import canh, kho, khoi_dong, may

GOC = Path(__file__).parents[1]


@pytest.mark.parametrize("ma, co_y, duong_ve, mo_duoc, lan, viec", [
    (75, True, False, True, 1, ("ban_tren_dia", 0)),    # xin mở lại sau cập nhật
    (75, True, True, True, 1, ("ban_tren_dia", 0)),     # cũng vậy: đường về còn đó là cho bản sắp mở
    (0, True, False, True, 1, ("nghi", 0)),             # bấm Tắt Zero
    (0, False, False, True, 1, ("mo_lai", 1)),          # cửa sổ bị đóng, Ctrl+C: tắt êm nhưng không ai xin
    (1, False, False, True, 3, ("mo_lai", 5)),
    (0xC0000005, False, False, True, 5, ("mo_lai", 20)),
    (15, False, False, True, 6, ("thoi", 0)),
    (1, False, True, False, 1, ("ve_ban_cu", 0)),       # bản vừa cập nhật mở không lên
    (3, False, True, True, 1, ("ve_ban_cu", 0)),
    (1, False, False, False, 1, ("khong_mo_duoc", 0)),  # bấm mở mà lỗi ngay: nói liền, không thử đi thử lại
])
def test_zero_tat_thi_lam_gi(ma, co_y, duong_ve, mo_duoc, lan, viec):
    assert canh.quyet(ma, co_y, duong_ve, mo_duoc, lan) == viec


def test_vong_lap_zero_cmd_cu_doc_tiep_dung_cho():
    """`Zero.cmd` của bản 4d7ef65 đợi Zero ở byte 294. Cập nhật thay tệp dưới chân nó, cmd đọc tiếp tệp mới từ đúng byte đó."""
    than = (GOC / "Zero.cmd").read_bytes()
    assert than.isascii() and than.count(b"\r\n") == than.count(b"\n")
    assert than[292:].startswith(b"\r\nset ZERO_MO_LAI=1\r\n:mo\r\n")


@pytest.fixture
def lan_chay(tam, monkeypatch):
    """Người canh vừa mở Zero này. Trả về hàm giả một lần tắt rồi mở lại, và hàm đọc chuông."""
    class May:
        should_exit = False
    monkeypatch.setattr(khoi_dong, "may", May())
    monkeypatch.setattr(khoi_dong, "_ma", 0)
    monkeypatch.setattr(may, "luc_dang_nhap", lambda: 0)
    monkeypatch.setenv("ZERO_TU_MO", "1")
    (kho.goc / "lan_chay.json").unlink(missing_ok=True)

    def mo() -> None:
        canh.mo_so(kho.goc)
        canh.mo_so(kho.goc, os.getpid(), 7801)
    mo()
    cu = len(tam.goi("GET", "/api/bao")["ds"])
    mo.chuong = lambda: [b["chu"] for b in tam.goi("GET", "/api/bao")["ds"]][: len(tam.goi("GET", "/api/bao")["ds"]) - cu]
    yield mo
    (kho.goc / "lan_chay.json").unlink(missing_ok=True)


def test_cua_so_bi_dong_thi_lan_sau_chuong_noi_ro(lan_chay):
    khoi_dong.ghi_ly_do("cửa sổ bị đóng")
    canh.chot(kho.goc, "đoán từ ngoài")
    lan_chay()
    khoi_dong.bao_lan_tat()
    khoi_dong.bao_lan_tat()
    chu, = lan_chay.chuong()
    assert chu == f"Zero đã tắt lúc {time.localtime().tm_hour}:{time.strftime('%M')} vì cửa sổ bị đóng, và đã tự mở lại sau 1 giây."


def test_bi_giet_nhieu_lan_thi_gop_mot_dong(lan_chay):
    for ma in (15, 1):
        canh.chot(kho.goc, f"bị tắt ngang, mã {ma}")
        lan_chay()
    khoi_dong.bao_lan_tat()
    chu, = lan_chay.chuong()
    assert "tắt 2 lần" in chu and "mã 1," in chu


def test_nguoi_canh_cung_chet_thi_van_biet_lan_truoc_tat_ngang(lan_chay, monkeypatch):
    monkeypatch.delenv("ZERO_TU_MO")
    lan_chay()
    khoi_dong.bao_lan_tat()
    chu, = lan_chay.chuong()
    assert "không kịp ghi lý do" in chu and "được mở lại lúc" in chu


def test_tat_theo_windows_thi_khong_bao(lan_chay, monkeypatch):
    canh.chot(kho.goc, "bị tắt ngang")
    monkeypatch.setattr(may, "luc_dang_nhap", lambda: time.time() + 1)
    lan_chay()
    khoi_dong.bao_lan_tat()
    assert not lan_chay.chuong() and not canh.doc(kho.goc)["chua_bao"]


def test_bam_tat_zero_chi_chu_duoc_va_khong_bao_la_tat_ngoai_y_muon(tam, nhi, lan_chay):
    nhi.goi("POST", "/api/may-nay/tat", ma=403)
    assert not khoi_dong.may.should_exit
    tam.goi("POST", "/api/may-nay/tat")
    assert khoi_dong.may.should_exit and khoi_dong.ma_thoat() == 0
    khoi_dong.ghi_ly_do("cửa sổ bị đóng")  # lý do đầu tiên là lý do thật
    lan = canh.chot(kho.goc, "đoán")
    assert lan["co_y"] and lan["vi_sao"] == "Chủ bấm Tắt Zero"
    assert canh.quyet(khoi_dong.ma_thoat(), lan["co_y"], False, True, 1)[0] == "nghi"
    lan_chay()
    khoi_dong.bao_lan_tat()
    assert not lan_chay.chuong()


def test_cap_nhat_xong_thi_xin_mo_lai(lan_chay):
    khoi_dong.mo_lai()
    assert khoi_dong.may.should_exit and canh.quyet(khoi_dong.ma_thoat(), canh.doc(kho.goc)["co_y"], True, True, 1)[0] == "ban_tren_dia"


def test_moi_thu_muc_du_lieu_mot_nguoi_canh(tmp_path):
    mot = may.khoa_mot(tmp_path)
    assert mot and may.khoa_mot(Path(str(tmp_path).upper())) is None
    khac = may.khoa_mot(tmp_path / "khac")
    assert khac
    may.nha_khoa(mot)
    lai = may.khoa_mot(tmp_path)
    assert lai
    for x in (khac, lai):
        may.nha_khoa(x)


def test_biet_luc_vao_windows():
    assert 0 < may.luc_dang_nhap() < time.time()
