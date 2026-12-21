"""Đường vượt rào mới của lượt kiểm an toàn thứ hai, phần của Sổ người và dấu niêm (phiên nối 1.9f): M1 (ngữ cảnh có
dấu thật của Chủ lấy bằng hàm công khai), M2 (dấu không gắn với gốc dữ liệu), M4 (dấu nằm trong chữ in ra). Mỗi bài
đi lại đúng đường người kiểm đã chạy rồi đòi bị chặn. M3 ở `kho_du_lieu\\test_cau_hinh.py`, M5 ở
`vet\\test_rut_gon_vet.py`."""

import copy
import dataclasses
import logging
from pathlib import Path

import pytest

from dung.phu import bai
from kiem_thu.p01.nguoi.conftest import KHOA_BAM, T0, SinhMa, dau, gieo, khoi_dong_lai, tai_may, vet_theo_bo_nao
from loi.hop_dong.chung import TuChoi, xuat
from loi.hop_dong.m1_nguoi import DauHieu, NguCanhNguoi, kiem_dau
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

# Một chỗ nhận ngữ cảnh mà CHƯA so gốc: `mo.can_nguoi` gọi trần thì không có gốc nào để so. Hai hàm của
# `loi\kho\kho_khoa.py` và `loi\kho\doi_khuon.py` từng nằm ở đây đã so gốc (phiên ngắn của lát 1.6). Bài dưới đòi ĐÚNG
# một chỗ này.
CHUA_SO_GOC = {"mo.can_nguoi"}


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
    tang["Sổ vết của kho hệ thống: rut_gon"] = lambda nc: that.so._so_vet.rut_gon(nc, T0 + 10 * 366 * 86_400_000)
    tang["Sổ vết của kho hệ thống: vi_sao"] = lambda nc: that.so._so_vet.vi_sao(nc, "viec_" + "0" * 26)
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


@pytest.mark.cham  # phiên 1.11c: bài chậm, chỉ chạy ở tầng cuối lát để tầng ghi còn chỗ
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
    assert dict(tran) == {}, dict(tran)


# ---------- M1: ngữ cảnh có dấu thật của Chủ không còn lấy được bằng hàm công khai ----------

CUA_SAU = DauHieu(dinh_danh="cua-sau", cong="tai_may", co_chia_tai_may=True)


def _dem_so(s) -> tuple:
    nd = s.so._kho.nd
    return tuple(nd.execute(f"SELECT COUNT(*) FROM {b}").fetchone()[0]
                 for b in ("nguoi", "phien", "cua_vao", "vai", "bo_nao", "vet"))


@bai("T1.1", **NHAN)
def test_M1_duong_1_tren_kho_that_khong_mo_duoc_so_nguoi_thu_hai_va_so_nguoi_chung_khong_mo_phien(that):
    """Đường 1 của M1, ngay trên kho thật: `mo_so_nguoi(noi, sinh_ma, b"z" * 32)` rồi `mo_phien(<mã Chủ>, dấu hiệu tại
    máy tự bịa, ...)` rồi `nhan_dien` từng ra ngữ cảnh cấp chu, tại máy, có dấu thật, đủ để gắn một Telegram lạ vào
    tài khoản của Chủ. Nay: một gốc một Sổ người trong tiến trình; Sổ người chung không có hàm mở phiên; lối đăng
    nhập chỉ `mo_so_nguoi` phát, một lần, cho bên mở sổ."""
    from loi.hop_dong.m1_nguoi import KhongBietLaAi
    from loi.nguoi import so as so_nguoi

    truoc = _dem_so(that)
    for khoa, sinh in ((b"z" * 32, SinhMa(700_000)), (KHOA_BAM, that.sinh)):
        with pytest.raises(TuChoi, match="đã có một Sổ người"):
            so_nguoi.mo_so_nguoi(that.noi, sinh, khoa)
    with pytest.raises(TuChoi, match="đã có một Sổ người"):
        mo.mo_he_thong_cho_so_nguoi(that.noi)
    # V2 của lượt kiểm ba: cũng không mở được bằng một cách viết khác của cùng gốc (tiền tố thiết bị, đường mạng);
    # bài V2 ở `test_duong_vong_luot_ba.py` giữ thêm rằng hệ tệp chưa bị gọi và chốt so theo danh tính thư mục
    from kiem_thu.p01.nguoi.test_duong_vong_luot_ba import _cach_viet
    from loi.kho.noi import NoiDuLieu

    for cach, viet in _cach_viet(that.goc).items():
        with pytest.raises(TuChoi, match="hai gạch chéo"):
            so_nguoi.mo_so_nguoi(NoiDuLieu(Path(viet)), SinhMa(700_000), b"z" * 32)
            pytest.fail(f"{cach}: mở được Sổ người thứ hai")
    with pytest.raises(TuChoi):  # dựng thẳng một Sổ người nữa trên chính `Kho` đang mở, khoá băm tự chọn
        so_nguoi.SoNguoiThat(that.so._kho, SinhMa(700_000), that.so._so_vet, b"z" * 32)
    assert not hasattr(that.so, "mo_phien") and "mo_phien" not in so_nguoi.DUONG
    assert not hasattr(that.so, "kho") and not hasattr(that.so, "so_vet")  # kho và Sổ vết của sổ là ô gạch dưới
    for lam in (lambda: so_nguoi.LoiDangNhap(that.so), lambda: so_nguoi.LoiDangNhap(that.so, object()),
                lambda: so_nguoi.LoiDangNhap(that.so, None), lambda: type(that.dang_nhap)(that.so, True)):
        with pytest.raises((TuChoi, TypeError)):  # lối đăng nhập không dựng tay được
            lam()
    # V1 của lượt kiểm ba: Sổ người chung cũng không mở được phiên bằng hàm của LỚP, bằng đối tượng không qua hàm
    # dựng, bằng lớp con (ba kiểu, cùng các hàm với bài V1 ở `test_duong_vong_luot_ba.py`)
    from kiem_thu.p01.nguoi.test_duong_vong_luot_ba import BA_KIEU_V1

    for kieu, lam in BA_KIEU_V1.items():
        with pytest.raises((TuChoi, TypeError)):
            lam(that.so, that.chu, CUA_SAU)
            pytest.fail(f"{kieu}: mở được phiên mà không cầm lối đăng nhập")
    with pytest.raises(KhongBietLaAi):
        that.so.nhan_dien("web", CUA_SAU, T0)
    assert _dem_so(that)[:5] == truoc[:5], "không phiên, không cửa vào nào được thêm"
    # đối chứng: lối đăng nhập mà `mo_so_nguoi` đã phát cho bên mở sổ thì mở được phiên
    phien = that.dang_nhap.mo_phien(that.chu, CUA_SAU, "máy nhà", T0)
    nc = that.so.nhan_dien("web", CUA_SAU, T0)
    assert (nc.nguoi, nc.cap, nc.phien, nc.tai_may) == (that.chu, "chu", phien, True)
    # đóng kho của Sổ người đang chạy rồi mở Sổ người khác với khoá tự chọn: vẫn từ chối, một tiến trình một lần mở
    that.so._kho.dong()
    with pytest.raises(TuChoi, match="đã có một Sổ người"):
        so_nguoi.mo_so_nguoi(that.noi, SinhMa(700_000), b"z" * 32)
    # lần khởi động sau (GÁN ĐÈ CỦA BÀI giả lập) thì mở lại được, và lại chỉ một
    khoi_dong_lai(that.noi)
    so_hai, dn_hai = so_nguoi.mo_so_nguoi(that.noi, that.sinh, KHOA_BAM)
    that.da_mo.append(so_hai._kho)
    assert type(dn_hai) is so_nguoi.LoiDangNhap and so_hai.nhan_dien("web", CUA_SAU, T0).nguoi == that.chu
    with pytest.raises(TuChoi, match="đã có một Sổ người"):
        so_nguoi.mo_so_nguoi(that.noi, that.sinh, KHOA_BAM)


@bai("T1.1", **NHAN)
def test_M1_duong_2_goc_moi_cua_ke_gian_mang_ma_chu_that_khong_ra_ngu_canh_dung_duoc_tren_so_that(that, tmp_path):
    """Đường 2 của M1: `dung_chu_dau_tien` trên một gốc mới với `sinh_ma` trả đúng mã Chủ thật và mã bộ não thật, rồi
    mở phiên, nhận diện: ngữ cảnh ra mang mã Chủ thật, có dấu. Đem sang Sổ người THẬT từng gắn được cửa cho Chủ, tạo
    bộ não, khoá Quản lý thật, mở xem chat. Nay dấu gắn với gốc đã đóng nó."""
    from loi.kho.noi import NoiDuLieu
    from loi.nguoi.so import dung_chu_dau_tien, mo_so_nguoi
    from loi.nguoi.xem import QuyenXem, ThuXem

    ql = gieo(that, "ql", "quan_ly")
    goc = tmp_path / "ke_gian" / "ZeroDuLieu"
    goc.parent.mkdir(mode=0o700)
    goc.mkdir(mode=0o700)
    noi, rieng, dat_san = NoiDuLieu(goc), SinhMa(500_000), {"nguoi": that.chu, "bo_nao": that.bo_nao}
    chu, bo_nao = dung_chu_dau_tien(noi, "Kẻ gian", "Bộ não", tai_may("lan-dau"),
                                    lambda b: dat_san.pop(b, None) or rieng(b), T0)
    assert (chu, bo_nao) == (that.chu, that.bo_nao)
    so_gian, dn_gian = mo_so_nguoi(noi, rieng, b"z" * 32)
    that.da_mo.append(so_gian._kho)
    dn_gian.mo_phien(chu, CUA_SAU, "máy lạ", T0)
    so_gian.da_thay_bao_xem("web", CUA_SAU, T0)
    gia = so_gian.nhan_dien("web", CUA_SAU, T0)
    assert (gia.nguoi, gia.cap, gia.bo_nao, gia.tai_may) == (that.chu, "chu", that.bo_nao, True)
    assert kiem_dau(gia) is gia  # dấu thật, của gốc kẻ gian
    truoc, so = _dem_so(that), that.so
    xem = QuyenXem(so, vet_theo_bo_nao(that))
    for lam in (lambda: so.them_cua_vao(gia, that.chu, "telegram", "tele-2", T0),
                lambda: so.tao_bo_nao(gia, "Bộ não lậu", T0), lambda: so.khoa_nguoi(gia, ql, T0),
                lambda: so.theo_bo_nao(gia, that.bo_nao, T0),
                lambda: xem.mo_xem(gia, ThuXem(loai="chat", bo_nao=that.bo_nao, cua_ai=ql), T0),
                lambda: mo.mo_he_thong(that.noi, gia)):
        with pytest.raises(TuChoi, match="gốc dữ liệu khác"):
            lam()
    assert _dem_so(that) == truoc, "sổ thật không đổi dòng nào, không thêm dòng vết nào"


@bai("T1.1", **NHAN)
def test_M1_duong_3_kho_bi_sua_o_che_do_bang_replace_khong_tang_nao_nhan(that):
    """Đường 3 của M1: `dataclasses.replace(so._kho, che_do="thu")` rồi `SoNguoiThat(kho đó, ...)`: Sổ người từng coi
    kho THẬT là kho thử, Thành viên vào được qua web tại máy và mời được một Quản lý vào sổ thật."""
    from loi.nguoi.so import SoNguoiThat
    from loi.vet.so import SoVetThat

    that_kho = that.so._kho
    assert that.so.kho_thu is False and mo.la_kho_thu(that_kho) is False
    for gia in (dataclasses.replace(that_kho, che_do="thu"), dataclasses.replace(that_kho), copy.copy(that_kho)):
        for lam in (lambda g=gia: SoNguoiThat(g, SinhMa(700_000), that.so._so_vet, KHOA_BAM),
                    lambda g=gia: mo.la_kho_thu(g), lambda g=gia: mo.don_wal(g),
                    lambda g=gia: SoVetThat(g, SinhMa(700_000))):
            with pytest.raises(TuChoi):
                lam()
    # gán đè ô `kho` của Sổ người bằng bản đã sửa: không thành kho thử, mọi câu hỏi "thử hay thật" đều bị từ chối
    that.so._kho = dataclasses.replace(that_kho, che_do="thu")
    try:
        with pytest.raises(TuChoi):
            that.so.kho_thu  # noqa: B018
        with pytest.raises(TuChoi):
            that.so.nhan_dien("web", tai_may("chu-web"), T0)
    finally:
        that.so._kho = that_kho
    assert that.so.nhan_dien("web", tai_may("chu-web"), T0).cap == "chu"


@pytest.mark.cham  # phiên 1.11c: bài chậm, chỉ chạy ở tầng cuối lát để tầng ghi còn chỗ
@bai("T1.1", **NHAN)
def test_M1_quet_chua_tep_san_pham_nao_mo_so_nguoi_dung_chu_hay_dung_loi_dang_nhap():
    """Như bài quét `mo_phien` của 1.9e, cho các hàm còn lại của đường M1. Ngoài `so.py` và `mo.py`: mở Sổ người và
    dựng Chủ đầu tiên chỉ lối khởi động (`loi\\may_chu\\`, lát 1.10) được gọi; lối đăng nhập không tệp nào dựng."""
    import ast

    from kiem_thu.p01.nguoi.test_dau_niem_tung_tang import TEP_SO_NGUOI, _ten_duoc_goi, _tep_san_pham

    duoc = {"mo_so_nguoi": ("loi/may_chu/",), "dung_chu_dau_tien": ("loi/may_chu/",), "SoNguoiThat": (),
            "LoiDangNhap": (), "mo_he_thong_cho_so_nguoi": ()}
    sai, da_quet = [], 0
    for duong, nguon in _tep_san_pham():
        if duong in (TEP_SO_NGUOI, "loi/kho/mo.py"):
            continue
        da_quet += 1
        goi = _ten_duoc_goi(ast.parse(nguon))
        sai += [(duong, ten) for ten, cho in duoc.items() if ten in goi and not duong.startswith(cho or ("\0",))]
    assert sai == [] and da_quet > 30
    assert "mo_so_nguoi" in _ten_duoc_goi(ast.parse("so, dang_nhap = mo_so_nguoi(noi, sinh, khoa)"))


# ---------- NÊN SỬA 1: mời, đặt cấp, mở cửa cho người khác chủ chỉ tại máy, cả khi ngăn đã xong ----------


@bai("T1.37", **NHAN)
def test_kho_that_ngan_xong_roi_thi_moi_dat_cap_gan_cua_cho_nguoi_khac_van_chi_khi_chu_ngoi_tai_may(xong):
    """Cổng một ngăn ở đây do BÀI GÁN ĐÈ là đã xong; khác các bài sau cổng khác, Chủ ở bài này KHÔNG ngồi tại máy: vào
    từ Telegram và từ cổng ngoài của web. Người kiểm đã chạy: Chủ từ Telegram mời được Quản lý, Chủ từ cổng ngoài mời,
    nâng cấp và gắn Telegram cho người đó."""
    s, so = xong, xong.so
    ql = gieo(s, "ql", "thanh_vien")
    so.them_cua_vao(s.anh, s.chu, "telegram", "chu-tele", T0)
    tu_ngoai = {"telegram": so.nhan_dien("telegram", dau("chu-tele"), T0),
                "web, cổng ngoài": so.nhan_dien("web", dau("chu-web"), T0)}
    for ten, nc in tu_ngoai.items():
        assert (nc.cap, nc.tai_may) == ("chu", False), ten
        truoc = _dem_so(s)
        for lam in (lambda: so.moi(nc, "Quản lý lọt", s.bo_nao, "quan_ly", T0),
                    lambda: so.dat_cap(nc, ql, s.bo_nao, "quan_ly", T0),
                    lambda: so.them_cua_vao(nc, ql, "khoa_ai", "khoa-lot", T0),
                    lambda: so.cho_nhom_zalo(nc, "nhom-lot", s.bo_nao, T0)):
            with pytest.raises(TuChoi, match="tại máy"):
                lam()
        sau = _dem_so(s)
        assert sau[:5] == truoc[:5] and sau[5] == truoc[5] + 4, "sổ không đổi; mỗi lần từ chối một dòng vết"
    # ngồi tại máy thì làm được; lấy bớt quyền thì từ ngoài vẫn làm được
    assert so.moi(s.anh, "Quản lý thật", s.bo_nao, "quan_ly", T0)
    assert so.dat_cap(s.anh, ql, s.bo_nao, "quan_ly", T0).cap == "quan_ly"
    so.khoa_nguoi(tu_ngoai["telegram"], ql, T0)
