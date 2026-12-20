"""T1.16, câu 237 và 248: kho thật và kho thử. Kho thử là kho mang dấu `thu` ghi lúc tạo VÀ đang nằm đúng ở đường thật
đã ghi lúc tạo; không nhận ra kho thử chỉ bằng tên thư mục. Kho mang dấu `that` thì mở ở đường nào cũng được, trừ gốc
mang tên kho thử.

Các bài dưới đây tái hiện đúng những đường người kiểm an toàn đã chạy (điểm L3): lối nối tên `ZeroDuLieu-thu` trỏ vào
dữ liệu thật, đổi tên hay chép thư mục dữ liệu thật, đường có đoạn hai chấm, tên viết hoa khác. Mọi dữ liệu nằm trong
`tmp_path`."""

import inspect
import shutil
import sqlite3
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from dung.phu import bai
from loi.hop_dong.chung import TuChoi

from .conftest import TEN_THU

NHAN = dict(lat="1.6", ma=["35.69"], cau=[237, 248], nguyen_ly=["P6"])
KHO_CODE = Path(__file__).resolve().parents[3] / "loi" / "kho"
LOAI = ["he_thong", "bo_nao", "rieng", "khoa"]
BO_NAO = "bo_nao_" + "0" * 25 + "1"
NGUOI = "nguoi_" + "0" * 25 + "1"


def _mo(loai, noi, ng, **k):
    from loi.kho import mo
    if loai == "he_thong":
        return mo.mo_he_thong(noi, ng, **k)
    if loai == "bo_nao":
        return mo.mo_so_bo_nao(noi, ng, BO_NAO, **k)
    if loai == "rieng":
        return mo.mo_rieng(noi, ng, NGUOI, **k)
    return mo._mo_khoa(noi, ng, **k)  # đúng lời gọi của `mo_kho_khoa`, lấy thẳng `Kho` (lối gạch dưới, 1.6g)


def _tep(noi, loai) -> Path:
    return {"he_thong": noi.he_thong, "khoa": noi.khoa, "bo_nao": noi.so_bo_nao(BO_NAO),
            "rieng": noi.so_rieng(NGUOI)}[loai]


def _tao_ca_bon(noi, ng) -> None:
    for loai in LOAI:
        _mo(loai, noi, ng, tao=True).dong()


def _dau(tep: Path) -> tuple:
    nd = sqlite3.connect(tep)
    try:
        return nd.execute("SELECT che_do, goc_luc_tao FROM ve_kho").fetchall()[0]
    finally:
        nd.close()


def _cay(goc: Path) -> list[str]:
    """Tên các tệp kho dưới một gốc, không kể tệp phụ `-wal`, `-shm` của SQLite."""
    return sorted(str(p.relative_to(goc)) for p in goc.rglob("*.sqlite"))


def _noi(goc: Path):
    from loi.kho.noi import NoiDuLieu
    # Bản sửa 5 (1.6c): kho khoá chỉ mở khi nơi dữ liệu có thư mục chìa, ngoài gốc. Mỗi gốc của bài một thư mục chìa,
    # đặt cạnh đường thật của gốc.
    chia = Path(str(goc.resolve()) + "-chia")
    chia.mkdir(mode=0o700, parents=True, exist_ok=True)
    return NoiDuLieu(goc, chia)


def _kho_that(tmp_path, ng, ten="du_lieu"):
    goc = tmp_path / "that" / ten
    goc.mkdir(mode=0o700, parents=True)
    noi = _noi(goc)
    _tao_ca_bon(noi, ng)
    return noi


@pytest.mark.parametrize("loai", LOAI)
@bai("T1.16", **NHAN)
def test_kho_tao_moi_o_goc_mang_ten_kho_thu_la_kho_thu_o_goc_khac_la_kho_that(noi, noi_thu, anh, loai):
    from loi.kho.mo import la_kho_thu
    for n, la_thu in ((noi_thu, True), (noi, False)):
        k = _mo(loai, n, anh, tao=True)
        assert la_kho_thu(k) is la_thu
        k.dong()
        assert _dau(_tep(n, loai)) == ("thu" if la_thu else "that", str(n.goc)), "dấu và gốc ghi đúng lúc tạo"
        k = _mo(loai, n, anh)  # mở lại, không tạo: vẫn đúng dấu đã ghi
        assert la_kho_thu(k) is la_thu
        k.dong()


@pytest.mark.parametrize("ten_that", ["du_lieu", "ZeroDuLieu"])
@bai("T1.16", **NHAN)
def test_loi_noi_ten_kho_thu_tro_vao_du_lieu_that_thi_khong_kho_nao_mo(tmp_path, anh, loi_noi, ten_that):
    """L3, đường 1: lối nối tên `ZeroDuLieu-thu` trỏ vào thư mục dữ liệu thật."""
    that = _kho_that(tmp_path, anh, ten_that)
    truoc = _cay(that.goc)
    noi_gia = tmp_path / "may" / TEN_THU
    noi_gia.parent.mkdir()
    loi_noi(noi_gia, that.goc)
    for loai in LOAI:
        for tao in (False, True):
            with pytest.raises(TuChoi):
                _mo(loai, _noi(noi_gia), anh, tao=tao)
    with pytest.raises(TuChoi):  # kho mới cũng không tạo được qua lối nối
        from loi.kho import mo
        mo.mo_so_bo_nao(_noi(noi_gia), anh, BO_NAO[:-1] + "2", tao=True)
    assert _cay(that.goc) == truoc
    for loai in LOAI:  # dữ liệu thật vẫn là kho thật, mở bằng đường thật thì bình thường
        assert _dau(_tep(that, loai)) == ("that", str(that.goc))
        _mo(loai, that, anh).dong()


@pytest.mark.parametrize("cach", ["doi_ten", "chep"])
@bai("T1.16", **NHAN)
def test_doi_ten_hay_chep_du_lieu_that_sang_thu_muc_ten_kho_thu_thi_khong_mo(tmp_path, anh, cach):
    """L3, đường 2: đổi tên thư mục dữ liệu thật thành `ZeroDuLieu-thu`, hay chép nó sang thư mục tên đó "để thử"."""
    from loi.kho import mo
    from loi.kho.loi import KhoLa
    that = _kho_that(tmp_path, anh)
    dich = tmp_path / "may" / TEN_THU
    dich.parent.mkdir()
    if cach == "doi_ten":
        that.goc.rename(dich)
    else:
        shutil.copytree(that.goc, dich)
    gia = _noi(dich)
    truoc = _cay(dich)
    for loai in LOAI:
        with pytest.raises(KhoLa):
            _mo(loai, gia, anh)
        with pytest.raises(KhoLa):
            _mo(loai, gia, anh, tao=True)
    with pytest.raises(KhoLa):  # tạo thêm kho mới trong gốc đó cũng không: kho hệ thống của gốc mang dấu thật
        mo.mo_so_bo_nao(gia, anh, BO_NAO[:-1] + "2", tao=True)
    assert _cay(dich) == truoc
    assert not (dich / "bo_nao" / (BO_NAO[:-1] + "2") / "so.sqlite").exists()
    if cach == "chep":  # bản gốc không bị đụng
        _mo("he_thong", that, anh).dong()


@bai("T1.16", **NHAN)
def test_duong_co_doan_hai_cham_thi_tu_choi_ca_voi_kho_that_lan_kho_thu(tmp_path, noi_thu, anh):
    """L3, đường 3: `...\\x\\..\\ZeroDuLieu-thu`, và chiều ngược: gốc kết thúc bằng `bo_nao\\..`."""
    _tao_ca_bon(noi_thu, anh)
    that = _kho_that(tmp_path, anh)
    (noi_thu.goc.parent / "x").mkdir()
    vong = [noi_thu.goc.parent / "x" / ".." / TEN_THU, noi_thu.goc / "bo_nao" / "..",
            that.goc.parent / ".." / "that" / that.goc.name, that.goc / "rieng" / ".."]
    for goc in vong:
        assert goc.is_dir(), "hệ điều hành vẫn mở được đường này, lõi phải tự từ chối"
        for loai in LOAI:
            for tao in (False, True):
                with pytest.raises(TuChoi):
                    _mo(loai, _noi(goc), anh, tao=tao)


@bai("T1.16", **NHAN)
def test_ten_viet_hoa_khac_khong_bien_kho_thu_thanh_kho_that_hay_nguoc_lai(tmp_path, noi_thu, anh):
    """L3, chiều ngược: kho thử mở bằng tên viết hoa khác (`ZERODULIEU-THU`) từng bị coi là kho thật."""
    from loi.kho.loi import KhongMo
    from loi.kho.mo import la_kho_thu
    _tao_ca_bon(noi_thu, anh)
    for ten in (TEN_THU.upper(), TEN_THU.lower()):
        goc = noi_thu.goc.parent / ten
        for loai in LOAI:
            with pytest.raises((TuChoi, KhongMo)) as e:  # Linux: thư mục tên đó không có, kho không mở
                _mo(loai, _noi(goc), anh)
            if sys.platform == "win32":
                assert goc.is_dir() and e.type is TuChoi
    # một kho thật nằm trong thư mục tên viết thường: là kho thật, tên gần giống không làm nó thành kho thử
    goc = tmp_path / "khac" / TEN_THU.lower()
    goc.mkdir(parents=True)
    k = _mo("he_thong", _noi(goc), anh, tao=True)
    assert la_kho_thu(k) is False
    k.dong()
    assert _dau(goc / "he_thong.sqlite") == ("that", str(goc))


@bai("T1.16", **NHAN)
def test_chep_hay_doi_kho_thu_sang_duong_khac_thi_khong_mo(tmp_path, noi_thu, anh):
    """Câu 237: dấu `thu` mà đường thật khác đường ghi lúc tạo thì `KhoLa`, kể cả khi thư mục cuối vẫn đúng tên."""
    from loi.kho.loi import KhoLa
    from loi.kho.mo import la_kho_thu
    _tao_ca_bon(noi_thu, anh)
    cung_ten = tmp_path / "may_khac" / TEN_THU
    khac_ten = tmp_path / "may_khac" / "du_lieu"
    cung_ten.parent.mkdir()
    shutil.copytree(noi_thu.goc, cung_ten)
    shutil.copytree(noi_thu.goc, khac_ten)
    for goc in (cung_ten, khac_ten):
        for loai in LOAI:
            with pytest.raises(KhoLa):
                _mo(loai, _noi(goc), anh)
    doi = noi_thu.goc.parent / "ten_khac"
    noi_thu.goc.rename(doi)
    for loai in LOAI:
        with pytest.raises(KhoLa):
            _mo(loai, _noi(doi), anh)
    doi.rename(noi_thu.goc)  # về đúng chỗ cũ thì lại là kho thử
    for loai in LOAI:
        k = _mo(loai, noi_thu, anh)
        assert la_kho_thu(k) is True
        k.dong()


@bai("T1.16", **NHAN)
def test_kho_that_doi_sang_duong_khac_van_mo_va_van_la_kho_that(tmp_path, anh):
    """Câu 248: đổi ổ, khôi phục sao lưu sang thư mục khác. Kho mang dấu thật mở ở đường nào cũng được, không cần
    lệnh xác nhận; đường ghi lúc tạo chỉ để ghi nhận, không so."""
    from loi.kho import mo
    from loi.kho.mo import la_kho_thu
    that = _kho_that(tmp_path, anh)
    cu = str(that.goc)
    k = _mo("bo_nao", that, anh)
    k.nd.execute("CREATE TABLE thu (x TEXT)")
    k.nd.execute("INSERT INTO thu VALUES ('con nguyen')")
    k.dong()
    moi = tmp_path / "o_khac" / "khoi_phuc" / "du"
    moi.parent.mkdir(parents=True)
    shutil.move(str(that.goc), str(moi))
    noi_moi = _noi(moi)
    for loai in LOAI:
        k = _mo(loai, noi_moi, anh)
        assert la_kho_thu(k) is False
        k.dong()
        assert _dau(_tep(noi_moi, loai)) == ("that", cu), "đường lúc tạo vẫn là đường cũ, không ai sửa"
    k = _mo("bo_nao", noi_moi, anh)
    assert k.nd.execute("SELECT x FROM thu").fetchall() == [("con nguyen",)]
    k.dong()
    ma_moi = BO_NAO[:-1] + "2"
    k = mo.mo_so_bo_nao(noi_moi, anh, ma_moi, tao=True)  # kho tạo thêm sau khi dời: vẫn thật, ghi đường mới
    assert la_kho_thu(k) is False
    k.dong()
    assert _dau(noi_moi.so_bo_nao(ma_moi)) == ("that", str(moi))


@pytest.mark.parametrize("cho", ["bo_nao", "bo_nao/" + BO_NAO, "rieng", "rieng/" + NGUOI])
@bai("T1.16", **NHAN)
def test_thu_muc_tren_duong_toi_tep_kho_la_loi_noi_thi_kho_khong_mo(tmp_path, noi_thu, anh, tao_nguoi, loi_noi, cho):
    """L3, ca người kiểm nêu mà chưa chạy: lối nối `ZeroDuLieu-thu\\bo_nao\\<mã>` trỏ sang bộ não thật cùng mã."""
    from loi.kho import mo
    from loi.kho.loi import KhongMo
    that = _kho_that(tmp_path, anh)
    truoc = _cay(that.goc)
    mo.mo_he_thong(noi_thu, anh, tao=True).dong()
    tu = noi_thu.goc / cho
    tu.parent.mkdir(exist_ok=True)
    loi_noi(tu, that.goc / cho)
    loai = cho.split("/")[0]
    for tao in (False, True):
        with pytest.raises(KhongMo):
            _mo(loai, noi_thu, anh, tao=tao)
    if "/" not in cho:  # tạo kho mới xuyên qua lối nối cũng không
        with pytest.raises(KhongMo):
            if loai == "bo_nao":
                mo.mo_so_bo_nao(noi_thu, anh, BO_NAO[:-1] + "2", tao=True)
            else:
                nhi = tao_nguoi("thanh_vien", nguoi=2)
                mo.mo_rieng(noi_thu, nhi, nhi.nguoi, tao=True)
    assert _cay(that.goc) == truoc, "không tệp nào được tạo trong dữ liệu thật qua lối nối"


@pytest.mark.parametrize("loai", ["bo_nao", "rieng", "khoa"])
@bai("T1.16", **NHAN)
def test_tep_kho_cua_kho_thu_va_kho_that_khong_chep_sang_nhau_ma_mo_duoc(tmp_path, noi_thu, anh, loai):
    from loi.kho.loi import KhoLa
    that = _kho_that(tmp_path, anh)
    _tao_ca_bon(noi_thu, anh)

    def chep(nguon: Path, dich: Path) -> None:
        for phu in ("", "-wal", "-shm"):
            dich.with_name(dich.name + phu).unlink(missing_ok=True)
        shutil.copy(nguon, dich)

    giu = tmp_path / "giu.sqlite"
    shutil.copy(_tep(that, loai), giu)
    chep(_tep(noi_thu, loai), _tep(that, loai))  # tệp của kho thử đặt vào gốc thật, cùng mã
    with pytest.raises(KhoLa):
        _mo(loai, that, anh)
    chep(giu, _tep(noi_thu, loai))  # tệp của kho thật đặt vào gốc thử, cùng mã
    with pytest.raises(KhoLa):
        _mo(loai, noi_thu, anh)


@bai("T1.16", **NHAN)
def test_kho_khac_dau_voi_kho_he_thong_cua_goc_thi_khong_mo_goc_chua_co_kho_he_thong_thi_khong_so(tmp_path, noi, anh):
    from loi.kho import mo
    from loi.kho.loi import KhoLa
    for loai in ("bo_nao", "rieng", "khoa"):  # gốc chưa có kho hệ thống: không có gì để so, kho vẫn tạo và mở được
        _mo(loai, noi, anh, tao=True).dong()
        _mo(loai, noi, anh).dong()
    mo.mo_he_thong(noi, anh, tao=True).dong()
    for loai in LOAI:
        _mo(loai, noi, anh).dong()
    # bài tự bỏ trigger rồi lật dấu của kho hệ thống: đường này chỉ code cầm thẳng tệp mới làm được
    nd = sqlite3.connect(noi.he_thong)
    for ten, in nd.execute("SELECT name FROM sqlite_master WHERE type = 'trigger' AND tbl_name = 've_kho'").fetchall():
        nd.execute(f"DROP TRIGGER {ten}")
    nd.execute("UPDATE ve_kho SET che_do = 'thu'")
    nd.commit()
    nd.close()
    for loai in LOAI:
        with pytest.raises(KhoLa):
            _mo(loai, noi, anh)
    ma_moi = BO_NAO[:-1] + "2"
    with pytest.raises(KhoLa):
        mo.mo_so_bo_nao(noi, anh, ma_moi, tao=True)
    assert not noi.so_bo_nao(ma_moi).exists()


@bai("T1.16", **NHAN)
def test_khong_hang_co_tham_so_bien_moi_truong_nao_noi_mot_duong_la_kho_thu(noi, anh, monkeypatch):
    from loi.kho import kho_khoa, mo, noi as tep_noi
    cho_phep = {"noi", "nguoi", "loai", "cua", "bo_nao", "cua_ai", "tao"}  # bản sửa 5: hết `thu_muc_doi`
    for ham in (mo.mo_kho, mo.mo_he_thong, mo.mo_so_bo_nao, mo.mo_rieng, kho_khoa.mo_kho_khoa):
        assert set(inspect.signature(ham).parameters) <= cho_phep, ham.__name__
    assert list(inspect.signature(mo.la_kho_thu).parameters) == ["kho"]
    # bản sửa 5 (1.6c): thêm đúng một ô là thư mục chìa, một đường dẫn, không phải cờ chế độ
    assert [f for f in tep_noi.NoiDuLieu.__dataclass_fields__] == ["goc", "thu_muc_chia"], \
        "nơi dữ liệu không mang cờ chế độ nào"
    assert list(inspect.signature(mo.mo_he_thong_cho_so_nguoi).parameters) == ["noi"]
    for t in sorted(KHO_CODE.rglob("*.py")):
        chu = t.read_text(encoding="utf-8")
        assert "environ" not in chu and "getenv" not in chu, t.name
    # hàm chỉ nhận `Kho` do `mo.py` mở: vật giống kho, hay một đường mang tên kho thử, không phải kho thử
    gia = SimpleNamespace(che_do="thu", duong=noi.goc.parent / TEN_THU / "he_thong.sqlite", loai="he_thong")
    with pytest.raises(TuChoi):
        mo.la_kho_thu(gia)
    for ten in ("ZERO_KHO_THU", "ZERO_THU", "ZERO_CHE_DO"):
        monkeypatch.setenv(ten, "thu")
    k = mo.mo_he_thong(noi, anh, tao=True)
    assert mo.la_kho_thu(k) is False
    k.dong()
