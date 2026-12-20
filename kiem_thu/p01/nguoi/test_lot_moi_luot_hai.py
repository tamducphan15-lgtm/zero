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


# ---------- M2: dấu niêm gắn với gốc dữ liệu của Sổ người đã đóng nó ----------

# Ba chỗ nhận ngữ cảnh mà CHƯA so gốc. `mo.can_nguoi` gọi trần thì không có gốc nào để so. Hai hàm còn lại nằm ở
# `loi\kho\kho_khoa.py` và `loi\kho\doi_khuon.py`, ngoài các tệp phiên nối 1.9f được đụng: chờ điều phối (mỗi tệp một
# dòng, đưa `noi.goc_that()` cho `can_nguoi`). Bài dưới đòi ĐÚNG ba chỗ này, nên chỗ nào sửa xong thì bài báo để gỡ tên.
CHUA_SO_GOC = {"mo.can_nguoi", "kho_khoa.tao_chia", "doi_khuon.khoi_phuc_truoc_doi"}


@bai("T1.1", **NHAN)
def test_M2_ngu_canh_do_so_nguoi_cua_goc_khac_dong_dau_bi_tu_choi_o_tung_tang_cua_goc_that(tao_so, tmp_path):
    """Đường M2: một kho thử ở chỗ khác, Chủ thử vào kho thử TỪ TELEGRAM (nhánh câu 246, 249), rồi đem ngữ cảnh có dấu
    thật đó gọi lên gốc THẬT trong cùng tiến trình. Người kiểm đã đọc được bảng người thật, bỏ và dọn hẳn một bộ não
    thật, đọc và rút gọn vết thật, ghi đè cấu hình thật. Ở bài này Chủ của ba gốc còn mang CÙNG mã (bộ sinh mã của bài
    đếm lại từ đầu), là ca nặng hơn ca người kiểm chạy: Sổ người thật tra lại sổ theo mã cũng không cứu được."""
    from kiem_thu.p01.nguoi.conftest import dau
    from kiem_thu.p01.nguoi.test_dau_niem_tung_tang import _canh, _chup, _tang

    that, thu, khac = _canh(tao_so(), tmp_path), tao_so(thu=True), tao_so()
    thu.so.them_cua_vao(thu.anh, thu.chu, "telegram", "chu-tele", T0)
    tu_tele = thu.so.nhan_dien("telegram", dau("chu-tele"), T0)
    assert (tu_tele.cap, tu_tele.tai_may, tu_tele.nguoi) == ("chu", False, that.chu) and kiem_dau(tu_tele) is tu_tele
    la = {"Chủ kho thử, vào từ Telegram": tu_tele, "Chủ kho thử, ngồi tại máy": thu.anh,
          "Chủ của một gốc thật khác": khac.anh}
    tang, truoc, khong_so_goc = _tang(that), _chup(that), set()
    tang["Sổ vết của kho hệ thống: rut_gon"] = lambda nc: that.so.so_vet.rut_gon(nc, T0 + 10 * 366 * 86_400_000)
    tang["Sổ vết của kho hệ thống: vi_sao"] = lambda nc: that.so.so_vet.vi_sao(nc, "viec_" + "0" * 26)
    tang["mo.mo_so_bo_nao, tạo mới"] = lambda nc: mo.mo_so_bo_nao(that.noi, nc, that.hai, tao=True)
    for ten, goi in tang.items():
        for cach, nc in la.items():
            try:
                kq = goi(nc)
            except TuChoi as e:
                if "dấu niêm" not in str(e) or "gốc dữ liệu khác" not in str(e):
                    khong_so_goc.add(ten)
            except Exception:  # noqa: BLE001  hỏng vì lý do khác: tầng đó đã không dừng ở phép so gốc
                khong_so_goc.add(ten)
            else:
                khong_so_goc.add(ten)
                if callable(getattr(kq, "dong", None)):
                    kq.dong()
            assert _chup(that) == truoc, (ten, cach)
    assert khong_so_goc == CHUA_SO_GOC, sorted(khong_so_goc ^ CHUA_SO_GOC)
    # chiều ngược lại cũng thế: ngữ cảnh của Chủ thật không dùng được trên gốc thử; ở đúng gốc của nó thì dùng được
    with pytest.raises(TuChoi, match="gốc dữ liệu khác"):
        mo.mo_he_thong(thu.noi, that.anh)
    with pytest.raises(TuChoi, match="gốc dữ liệu khác"):
        thu.so.tao_bo_nao(that.anh, "Bộ não lậu", T0)
    mo.mo_he_thong(that.noi, that.anh).dong()
    mo.mo_he_thong(thu.noi, tu_tele).dong()


@bai("T1.1", **NHAN)
def test_M2_quet_moi_cho_kiem_dau_dong_dau_cua_san_pham_deu_dua_goc_du_lieu():
    """Phép kiểm dấu không đưa gốc thì không so gốc. Bài này kê ĐÚNG từng chỗ còn gọi trần; chỗ mới thêm mà quên đưa
    gốc là đỏ. `dong_dau` của sản phẩm (chỉ Sổ người) chỗ nào cũng phải đưa gốc: dấu không gắn gốc chỉ bài dùng."""
    import ast
    from collections import Counter

    from kiem_thu.p01.nguoi.test_dau_niem_tung_tang import CAY_GIA, TEP_DINH_NGHIA, _tep_san_pham

    tran, da_thay = Counter(), Counter()
    for duong, nguon in _tep_san_pham():
        if duong == TEP_DINH_NGHIA or duong.startswith(CAY_GIA):
            continue
        for n in ast.walk(ast.parse(nguon)):
            if isinstance(n, ast.Call) and isinstance(n.func, (ast.Name, ast.Attribute)):
                ten = n.func.id if isinstance(n.func, ast.Name) else n.func.attr
                if ten in ("kiem_dau", "dong_dau", "can_nguoi"):
                    da_thay[ten] += 1
                    if len(n.args) + len(n.keywords) < 2:
                        tran[f"{duong}::{ten}"] += 1
    assert da_thay["kiem_dau"] >= 8 and da_thay["dong_dau"] == 4 and da_thay["can_nguoi"] >= 10, da_thay
    assert dict(tran) == {
        "loi/kho/rac.py::can_nguoi": 4,  # bốn hàm thùng rác: ngay sau đó đều mở sổ bằng `mo`, nơi có so gốc
        "loi/kho/kho_khoa.py::can_nguoi": 4,  # ba chỗ đi qua `mo_kho` hay một `Kho` do `mo` mở; `tao_chia` thì CHƯA
        "loi/kho/doi_khuon.py::can_nguoi": 1,  # `khoi_phuc_truoc_doi`: CHƯA so gốc, chờ điều phối
    }, dict(tran)
