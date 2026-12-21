"""Lát 1.10, phiên 1.10a: lối khởi động của lõi (gạch 9a, 9b, 9c, 9d, 9h, 9i; bài 10b, 10c, 10h, 10j).

- Lần chạy đầu: chưa có Chủ, chỉ hàm dựng Chủ của lối khởi động gọi được, ở cổng tại máy có chìa.
- Mọi Sổ vết máy chủ dựng trên kho thật có hàm ký; sổ đã ký bị xoá chữ ký của mốc thì báo hỏng, không nhận lệnh ra
  ngoài; chưa lấy được hàm ký thì không dựng Chủ, không mở Sổ người, không dựng Sổ vết nào.
- Một tiến trình một nơi dữ liệu; `--thu` là một lần chạy riêng, đưa đúng một đường viết sẵn.
- Đường gốc phải đúng từng chữ như trên đĩa, không bắt đầu bằng hai gạch chéo (câu 251): bài chỉ xét chuỗi, không
  gọi một đường mạng nào xuống hệ tệp.
Mọi dữ liệu ở `tmp_path`."""

import ast
import logging
import sys
from pathlib import Path

import pytest

from dung.phu import bai
from loi.hop_dong.chung import TuChoi

from .conftest import T0, hoi, nhu_tien_trinh_moi, tai_may

KHO_GOC = Path(__file__).resolve().parents[3]
TEP_KHOI_DONG = "loi/may_chu/khoi_dong.py"


def _tep_may_chu() -> dict:
    """Mọi tệp `.py` dưới `loi\\may_chu\\`, `may_chu\\`, cộng `dung\\chay.py`."""
    cac = [t for goc in (KHO_GOC / "loi" / "may_chu", KHO_GOC / "may_chu") if goc.is_dir()
           for t in sorted(goc.rglob("*.py"))] + [KHO_GOC / "dung" / "chay.py"]
    return {t.relative_to(KHO_GOC).as_posix(): ast.parse(t.read_text(encoding="utf-8")) for t in cac}


def _loi_goi(cay, ten: str) -> list:
    return [n for n in ast.walk(cay) if isinstance(n, ast.Call) and (
        (isinstance(n.func, ast.Name) and n.func.id == ten) or (isinstance(n.func, ast.Attribute) and n.func.attr == ten))]


# ---------- 9d, 9c: trạng thái chưa có Chủ, dựng Chủ, lối đăng nhập ----------


@bai("T1.25", lat="1.10", ma=["35.73"], cau=[], nguyen_ly=["P6"])
def test_lan_chay_dau_chua_co_chu_chi_ham_dung_chu_goi_duoc_roi_so_nguoi_mo_dung_mot_lan(may):
    from loi.nguoi.so import LoiDangNhap, SoNguoiThat

    may.cai()
    loi = may.chay()
    tt = loi.tinh_trang()
    assert tt.co_chu is False and loi.so is None and may.duoc_trao == []
    assert tt.nhan_lenh_ra_ngoai is False, "chưa có Chủ thì chưa cửa nào mở"
    assert not (may.goc / "he_thong.sqlite").exists()
    with pytest.raises(TuChoi):  # không ở cổng tại máy có chìa thì không dựng được Chủ
        loi.dung_chu("Kẻ lạ", "Bộ não lạ", tai_may("x").__class__(dinh_danh="x", cong="ngoai", co_chia_tai_may=False), T0)
    assert loi.so is None and may.duoc_trao == []
    chu, bo_nao = loi.dung_chu("Chủ thử", "Bộ não một", tai_may("lan-dau"), T0)
    assert chu.startswith("nguoi_") and bo_nao.startswith("bo_nao_")
    assert type(loi.so) is SoNguoiThat and loi.tinh_trang().co_chu is True
    assert len(may.duoc_trao) == 1 and type(may.duoc_trao[0]) is LoiDangNhap, "trao đúng đối tượng, đúng một lần"
    with pytest.raises(TuChoi):
        loi.dung_chu("Chủ hai", "Bộ não hai", tai_may("lan-hai"), T0)
    assert len(may.duoc_trao) == 1
    assert not any(type(v) is LoiDangNhap for v in vars(loi).values()), "lối đăng nhập không nằm ở ô nào của lõi"


@bai("T1.25", lat="1.10", ma=["35.73"], cau=[], nguyen_ly=["P8"])
def test_khoi_dong_lai_khi_da_co_chu_thi_mo_so_nguoi_trao_loi_dang_nhap_va_bao_tinh_trang(may):
    may.co_chu()
    may.tat()
    may.duoc_trao.clear()
    loi = may.chay()
    tt = loi.tinh_trang()
    assert tt.co_chu is True and tt.so_vet_lanh is True and tt.nhan_lenh_ra_ngoai is True and tt.khoa_hong == ()
    assert len(may.duoc_trao) == 1
    anh = loi.so.nhan_dien("web", tai_may("chu-web"), T0)
    assert anh.cap == "chu" and anh.nguoi == may.chu
    if sys.platform == "win32":
        assert tt.chia_tam is True and any("chìa tạm" in d for d in may.bao)


# ---------- 10b: mọi Sổ vết dựng trên kho thật có hàm ký ----------


@bai("T1.25", lat="1.10", ma=["35.73"], cau=[], nguyen_ly=["P6"])
def test_sau_khoi_dong_so_vet_cua_kho_he_thong_va_cua_so_bo_nao_deu_co_ham_ky(may):
    from loi.kho import mo

    loi = may.co_chu()
    assert loi.so._so_vet._ky is not None
    assert hoi(may.goc / "he_thong.sqlite", "SELECT count(*) FROM vet_moc WHERE so_dong > 0 AND chu_ky IS NULL") == [(0,)]
    assert hoi(may.goc / "he_thong.sqlite", "SELECT count(*) FROM vet_moc WHERE chu_ky IS NOT NULL")[0][0] >= 1
    anh = loi.so.nhan_dien("web", tai_may("chu-web"), T0)
    kho = mo.mo_so_bo_nao(loi.noi, anh, may.bo_nao, tao=True)
    try:
        so_vet = loi.dung_so_vet(kho)
        assert so_vet._ky is not None and so_vet._gio is not None
        assert so_vet.kiem_so().lanh is True
    finally:
        kho.dong()


@bai("T1.25", lat="1.10", ma=["35.73"], cau=[], nguyen_ly=["P6"])
def test_quet_khong_loi_goi_dung_so_vet_mo_so_nguoi_dung_chu_nao_cua_may_chu_thieu_tham_so_ky():
    tep = _tep_may_chu()
    assert TEP_KHOI_DONG in tep
    thieu, dem = [], 0
    for duong, cay in tep.items():
        for ten in ("SoVetThat", "mo_so_nguoi", "dung_chu_dau_tien"):
            for goi in _loi_goi(cay, ten):
                dem += 1
                co = any(k.arg == "ky" for k in goi.keywords) or (ten == "SoVetThat" and len(goi.args) >= 3)
                thieu += [] if co else [(duong, ten, goi.lineno)]
    assert thieu == [] and dem >= 3
    mau = ast.parse("so = mo_so_nguoi(noi, sinh, khoa)\nv = SoVetThat(kho, sinh)")
    assert len(_loi_goi(mau, "mo_so_nguoi")) == 1 and not _loi_goi(mau, "mo_so_nguoi")[0].keywords


@bai("T1.25", lat="1.10", ma=["35.73"], cau=[], nguyen_ly=["P8"])
def test_so_da_ky_bi_xoa_chu_ky_cua_moc_thi_bao_so_hong_va_khong_nhan_lenh_ra_ngoai(may):
    """Ca tái hiện của lượt kiểm an toàn thứ hai: hạ sổ đã ký về chưa ký."""
    from loi.may_chu.khoi_dong import DungKhoiDong

    may.co_chu()
    may.tat()
    tep = may.goc / "he_thong.sqlite"
    for (ten,) in hoi(tep, "SELECT name FROM sqlite_master WHERE type = 'trigger' AND tbl_name = 'vet_moc'"):
        hoi(tep, f'DROP TRIGGER "{ten}"')
    hoi(tep, "UPDATE vet_moc SET chu_ky = NULL")
    assert hoi(tep, "SELECT count(*) FROM vet_moc WHERE chu_ky IS NOT NULL") == [(0,)]
    try:
        tt = may.chay().tinh_trang()
    except DungKhoiDong as e:  # tầng kho hay Sổ vết từ chối ngay lúc mở cũng là báo hỏng
        assert "vết" in str(e) or "mốc" in str(e)
        return
    assert tt.so_vet_lanh is False and tt.nhan_lenh_ra_ngoai is False
    assert any("SỔ VẾT HỎNG" in d for d in may.bao)


# ---------- 10h, 9b: chưa lấy được hàm ký thì không dựng gì ----------


@bai("T1.9", lat="1.10", ma=["35.73"], cau=[], nguyen_ly=["P8"])
@pytest.mark.parametrize("ca", ["mat_chia", "khoa_con_da_bi_lay", "chua_cai_dat"])
def test_chua_lay_duoc_ham_ky_thi_khong_dung_chu_khong_mo_so_nguoi_khong_dung_so_vet(may, monkeypatch, ca):
    from loi.kho import khoa_loi
    from loi.may_chu import khoi_dong

    if ca == "chua_cai_dat":
        may.goc.mkdir(mode=0o700)
        may.chia.mkdir(mode=0o700)
    else:
        may.co_chu()
        may.tat()
        may.duoc_trao.clear()
    if ca == "mat_chia":
        (may.chia / "chia_kho_khoa").unlink()
    if ca == "khoa_con_da_bi_lay":
        khoa_loi.khoa_con_cua_loi(khoi_dong.dung_noi(may.goc, may.chia), "ky_moc_vet")  # code khác lấy trước
    da_goi = []
    for ten in ("mo_so_nguoi", "dung_chu_dau_tien", "SoVetThat"):
        monkeypatch.setattr(khoi_dong, ten, lambda *a, _ten=ten, **k: da_goi.append(_ten))
    with pytest.raises(khoi_dong.DungKhoiDong) as e:
        may.chay()
    assert da_goi == [] and may.duoc_trao == []
    if ca == "khoa_con_da_bi_lay":
        assert "đã được lấy" in str(e.value)
    if ca == "chua_cai_dat":
        assert "cai-dat" in str(e.value)


@bai("T1.9", lat="1.10", ma=["35.73"], cau=[], nguyen_ly=["P8"])
def test_cau_hinh_bi_khoa_thi_loi_khoi_dong_dung_khong_chay_bang_ban_cu(may, monkeypatch):
    from loi.kho.loi import CauHinhBiKhoa
    from loi.may_chu import khoi_dong

    may.cai()

    def bi_khoa(*a, **k):
        raise CauHinhBiKhoa(["cau_hinh.json đang bị khoá"])

    monkeypatch.setattr(khoi_dong, "doc_cau_hinh", bi_khoa)
    with pytest.raises(khoi_dong.DungKhoiDong) as e:
        may.chay()
    assert "cấu hình" in str(e.value)


# ---------- 10c: một tiến trình một nơi dữ liệu ----------


@bai("T1.25", lat="1.10", ma=["35.73"], cau=[], nguyen_ly=["P6"])
def test_mot_tien_trinh_chi_dung_mot_noi_du_lieu_va_loi_goi_dung_chi_o_dung_mot_tep(may, tmp_path):
    from loi.may_chu import khoi_dong

    noi = khoi_dong.dung_noi(may.goc, may.chia)
    assert khoi_dong.dung_noi(may.goc, may.chia) is noi
    for goc, chia in ((tmp_path / "may" / "ZeroDuLieu-thu", may.chia), (may.goc, tmp_path / "may" / "chia-khac")):
        with pytest.raises(khoi_dong.DungKhoiDong) as e:
            khoi_dong.dung_noi(goc, chia)
        assert "một nơi dữ liệu" in str(e.value)
    co = sorted(d for d, cay in _tep_may_chu().items() if _loi_goi(cay, "NoiDuLieu"))
    assert co == [TEP_KHOI_DONG]


@bai("T1.25", lat="1.10", ma=["35.73"], cau=[], nguyen_ly=["P6"])
def test_chay_py_co_thu_chi_dua_dung_mot_duong_viet_san_khong_doc_bien_moi_truong_khong_goi_thang_tang_duoi(monkeypatch):
    from dung import chay

    monkeypatch.setenv("ZERO_GOC", "C:/cho-khac")
    monkeypatch.setenv("ZERO_DU_LIEU", "C:/cho-khac")
    lenh, goc, chia = chay.chon_noi(["--thu"])
    assert lenh == "chay" and str(goc) == str(Path("D:/ZeroDuLieu-thu")) and goc.name == "ZeroDuLieu-thu"
    assert chay.chon_noi(["cai-dat", "--thu"])[1] == goc
    assert chay.chon_noi([])[1] != goc and chay.chon_noi([])[2] != chia, "gốc thật và gốc thử không chung thư mục nào"
    for sai in (["--thu", "--goc", "D:/x", "--chia", "D:/y"], ["--goc", "D:/x"], ["--chia", "D:/y"]):
        with pytest.raises(SystemExit):
            chay.chon_noi(sai)
    nguon = (KHO_GOC / "dung" / "chay.py").read_text(encoding="utf-8")
    assert "environ" not in nguon and "getenv" not in nguon and nguon.count("ZeroDuLieu-thu") == 1
    goi = {n.func.attr if isinstance(n.func, ast.Attribute) else getattr(n.func, "id", "")
           for n in ast.walk(ast.parse(nguon)) if isinstance(n, ast.Call)}
    cam = {"mo_so_nguoi", "dung_chu_dau_tien", "mo_phien", "NoiDuLieu", "khoa_con_cua_loi", "cai_dat_khoa_loi_lan_dau",
           "soat_kho_khoa_luc_khoi_dong", "ghi_cau_hinh", "nhan_dien"}
    assert goi & cam == set()


# ---------- 10j: đường gốc đúng từng chữ (câu 251) ----------


@bai("T1.9", lat="1.10", ma=["35.73"], cau=[251], nguyen_ly=["P8"])
def test_duong_goc_bat_dau_bang_hai_gach_cheo_thi_dung_voi_loi_ro_ma_khong_goi_he_tep(may, monkeypatch, capsys):
    from dung import chay
    from loi.may_chu import khoi_dong

    may.cai()
    nhu_tien_trinh_moi()

    def cam_goi(self, *a, **k):
        raise AssertionError(f"không được gọi hệ tệp với {self}")

    for ten in ("resolve", "exists", "is_dir", "is_file", "mkdir", "stat"):
        that = getattr(Path, ten)
        monkeypatch.setattr(Path, ten, lambda self, *a, _that=that, **k: cam_goi(self) if str(self).startswith(
            ("\\\\", "//")) else _that(self, *a, **k))
    mang = Path("//may-bia/chia-se/ZeroDuLieu") if sys.platform != "win32" else Path("\\\\may-bia\\chia-se\\ZeroDuLieu")
    for goc, chia in ((mang, may.chia), (may.goc, mang)):
        with pytest.raises(khoi_dong.DungKhoiDong) as e:
            khoi_dong.khoi_dong(goc, chia, trao_dang_nhap=may.duoc_trao.append, bao=may.bao.append)
        assert "hai gạch chéo" in str(e.value) and "ổ đĩa của chính máy" in str(e.value)
        nhu_tien_trinh_moi()
    assert chay.main(["--goc", str(mang), "--chia", str(may.chia)]) != 0
    assert "hai gạch chéo" in capsys.readouterr().out


@bai("T1.9", lat="1.10", ma=["35.73"], cau=[251], nguyen_ly=["P8"])
def test_duong_goc_viet_khac_hoa_thuong_hay_qua_o_gan_ten_thi_dung_voi_loi_ro_khong_tu_sua_chu(may, monkeypatch):
    from loi.may_chu import khoi_dong

    may.cai()
    nhu_tien_trinh_moi()
    if sys.platform == "win32":  # cùng thư mục, viết khác hoa thường
        with pytest.raises(khoi_dong.DungKhoiDong) as e:
            khoi_dong.khoi_dong(may.goc.with_name("zerodulieu"), may.chia, trao_dang_nhap=may.duoc_trao.append,
                                bao=may.bao.append)
        assert "đúng từng chữ" in str(e.value)
        nhu_tien_trinh_moi()
    # ổ gán tên: hệ tệp nói đường thật của gốc nằm ở chỗ khác (bài vá hệ tệp, không tạo ổ nào)
    that = Path.resolve
    monkeypatch.setattr(Path, "resolve", lambda self, *a, **k: Path(str(that(self, *a, **k)) + "-that")
                        if str(self) == str(may.goc) else that(self, *a, **k))
    with pytest.raises(khoi_dong.DungKhoiDong) as e:
        khoi_dong.khoi_dong(may.goc, may.chia, trao_dang_nhap=may.duoc_trao.append, bao=may.bao.append)
    assert "đúng từng chữ" in str(e.value) and may.duoc_trao == []


# ---------- 9h: nhật ký của máy chủ qua bộ lọc che ----------


@bai("T1.25", lat="1.10", ma=["35.73"], cau=[], nguyen_ly=["P6"])
def test_nhat_ky_va_log_truy_cap_cua_may_chu_deu_qua_bo_loc_che(may):
    from loi.may_chu import khoi_dong
    from loi.vet.che import LocNhatKy

    khoa_bia = "sk-" + "bia0123456789bia0123456789"
    dong = []

    class Hung(logging.Handler):
        def emit(self, record):
            dong.append(record.getMessage())

    ten = ("uvicorn.access", "uvicorn.error", "uvicorn", "")
    hung = Hung()
    logging.getLogger("uvicorn.access").addHandler(hung)
    try:
        may.cai()
        may.chay()
        for t in ten:
            assert sum(isinstance(b, LocNhatKy) for b in logging.getLogger(t).filters) == 1
        assert any(isinstance(b, LocNhatKy) for b in hung.filters)
        khoi_dong.gan_loc_nhat_ky()  # gọi lại không gắn hai lần
        assert sum(isinstance(b, LocNhatKy) for b in logging.getLogger("uvicorn.access").filters) == 1
        logging.getLogger("uvicorn.access").warning('GET /x?khoa=%s 200', khoa_bia)
        assert len(dong) == 1 and khoa_bia not in dong[0]
    finally:
        for t in ten:
            nk = logging.getLogger(t)
            for vat in (nk, *nk.handlers):
                for b in [b for b in vat.filters if isinstance(b, LocNhatKy)]:
                    vat.removeFilter(b)
        logging.getLogger("uvicorn.access").removeHandler(hung)
