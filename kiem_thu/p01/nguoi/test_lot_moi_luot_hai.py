"""Đường vượt rào mới của lượt kiểm an toàn thứ hai, phần của Sổ người và dấu niêm (phiên nối 1.9f): M1 (ngữ cảnh có
dấu thật của Chủ lấy bằng hàm công khai), M2 (dấu không gắn với gốc dữ liệu), M4 (dấu nằm trong chữ in ra). Mỗi bài
đi lại đúng đường người kiểm đã chạy rồi đòi bị chặn. M3 ở `kho_du_lieu\\test_cau_hinh.py`, M5 ở
`vet\\test_rut_gon_vet.py`."""

import copy
import dataclasses
import logging

import pytest

from dung.phu import bai
from kiem_thu.p01.nguoi.conftest import T0
from loi.hop_dong.chung import TuChoi, xuat
from loi.hop_dong.m1_nguoi import NguCanhNguoi, kiem_dau
from loi.kho import mo

NHAN = dict(lat="1.9", ma=[], cau=[3, 4, 11], nguyen_ly=["P6"])


@bai("T1.1", **NHAN)
def test_M4_dau_khong_hien_trong_chu_in_ra_va_ban_dung_lai_tu_chu_do_khong_dung_duoc(that, caplog):
    """Đường M4: `repr(ngữ cảnh)` hay một dòng nhật ký `"lượt hỏng với %r"` từng mang đủ dấu, dựng lại `NguCanhNguoi`
    từ đúng dòng chữ đó thì qua `kiem_dau` và mở được kho hệ thống."""
    nc = that.anh
    assert kiem_dau(nc) is nc and len(nc.dau) == 64
    for chu in (repr(nc), str(nc), f"{nc}", f"lượt hỏng với {nc!r}", repr((nc, [nc])), repr({"nguoi": nc})):
        assert nc.dau not in chu and "dau=" not in chu
    with caplog.at_level(logging.ERROR, logger="zero.bai"):
        logging.getLogger("zero.bai").error("lượt hỏng với %r", nc)
    assert nc.dau not in caplog.text and nc.nguoi in caplog.text
    # bản dựng lại: từ chữ in ra (không còn dấu), từ dữ liệu thô của `xuat` (còn ô dau), và mọi kiểu bản chép
    o = {f.name: getattr(nc, f.name) for f in dataclasses.fields(nc)}
    dung_lai = {"từ chữ in ra": NguCanhNguoi(**{k: v for k, v in o.items() if k != "dau"}),
                "từ dữ liệu thô của xuat": NguCanhNguoi(**{**o, "dau": xuat(nc)["dau"]}),
                "dataclasses.replace": dataclasses.replace(nc), "copy": copy.copy(nc), "deepcopy": copy.deepcopy(nc)}
    for ten, gia in dung_lai.items():
        assert gia is not nc and (gia == nc or ten == "từ chữ in ra")
        for goi in (lambda g=gia: kiem_dau(g), lambda g=gia: mo.can_nguoi(g),
                    lambda g=gia: mo.mo_he_thong(that.noi, g), lambda g=gia: that.so.tao_bo_nao(g, "Bộ não lậu", T0)):
            with pytest.raises(TuChoi, match="dấu niêm"):
                goi()
    assert kiem_dau(nc) is nc and mo.can_nguoi(nc) is nc  # ngữ cảnh thật, đúng đối tượng Sổ người trả, vẫn dùng được
