"""Đồ dùng chung cho bài của lát 1.7: nơi dữ liệu tạm trong `tmp_path`, người bịa, một bộ não có sổ và thư mục tệp."""

import pytest

from kiem_thu.conftest import ngu_canh
from loi.hop_dong.m1_nguoi import NguCanhNguoi

T0 = 1_800_000_000_000  # mili giây, giờ bịa của bài


def ma(bang: str, so: int) -> str:
    return f"{bang}_{so:026d}"


@pytest.fixture
def tao_ma():
    return ma


@pytest.fixture
def tao_nguoi():
    def tao(cap: str = "chu", bo_nao: int = 1, nguoi: int = 1) -> NguCanhNguoi:
        if cap == "khach":
            return ngu_canh(nguoi=ma("khach", nguoi), cap="khach", bo_nao=ma("bo_nao", bo_nao), cua="zalo_oa",
                                tai_may=False, phien=ma("hoi_thoai", nguoi))
        return ngu_canh(nguoi=ma("nguoi", nguoi), cap=cap, bo_nao=ma("bo_nao", bo_nao), cua="web",
                            tai_may=cap == "chu", phien=ma("phien", nguoi))

    return tao


@pytest.fixture
def anh(tao_nguoi):
    return tao_nguoi("chu")


@pytest.fixture
def nhi(tao_nguoi):
    return tao_nguoi("thanh_vien", nguoi=2)


@pytest.fixture
def cuong(tao_nguoi):
    return tao_nguoi("thanh_vien", nguoi=3)


@pytest.fixture
def quan_ly(tao_nguoi):
    return tao_nguoi("quan_ly", nguoi=4)


@pytest.fixture
def noi(tmp_path):
    from loi.kho.noi import NoiDuLieu

    goc = tmp_path / "du_lieu"
    goc.mkdir(mode=0o700)
    return NoiDuLieu(goc)


def dung_bo_nao(noi, anh, so: int):
    """Một bộ não có sổ, bảng `hoi_thoai` bịa (bảng thật do lát của nó thêm) và thư mục `tep\\`."""
    from loi.kho import mo

    bn = ma("bo_nao", so)
    k = mo.mo_so_bo_nao(noi, anh, bn, tao=True)
    k.nd.execute("CREATE TABLE hoi_thoai (ma TEXT PRIMARY KEY, ten TEXT NOT NULL) STRICT")
    for i in (1, 2, 3):
        k.nd.execute("INSERT INTO hoi_thoai VALUES (?, ?)", (ma("hoi_thoai", i), f"chat {i}"))
    k.dong()
    tep = noi.goc / "bo_nao" / bn / "tep"
    (tep / "ghi_chu").mkdir(parents=True)
    (tep / "ghi_chu" / "a.md").write_text("ghi chú a", encoding="utf-8")
    (tep / "ghi_chu" / "b.md").write_text("ghi chú b dài hơn", encoding="utf-8")
    (tep / "tai_lieu" / "con").mkdir(parents=True)
    (tep / "tai_lieu" / "bao_gia.txt").write_text("báo giá", encoding="utf-8")
    (tep / "tai_lieu" / "con" / "x.bin").write_bytes(b"\x00" * 1000)
    return bn


@pytest.fixture
def bn(noi, anh):
    return dung_bo_nao(noi, anh, 1)


@pytest.fixture
def tep(noi, bn):
    return noi.goc / "bo_nao" / bn / "tep"


@pytest.fixture
def mo_vet(noi, anh):
    """`mo_vet(bn)`, hoặc `mo_vet(None)` cho kho hệ thống: Sổ vết THẬT dựng trên một `Kho` do `mo.py` mở trong
    `tmp_path`. `don_rac` chỉ nhận Sổ vết thật trên đúng sổ đang dọn (phiên ngắn so gốc của lát 1.7), nên bài không
    còn đưa bản giả. Kho của sổ đóng khi bài xong."""
    from loi.kho import mo
    from loi.vet.so import SoVetThat

    dem, da_mo = iter(range(1, 10_000)), []

    def tao(bo_nao, noi=noi, nguoi=anh):
        kho = mo.mo_so_bo_nao(noi, nguoi, bo_nao) if bo_nao else mo.mo_he_thong(noi, nguoi)
        da_mo.append(kho)
        kho.nd.execute("PRAGMA synchronous=OFF")  # chỉ để bài chạy nhanh
        return SoVetThat(kho, lambda bang: ma(bang, next(dem)))

    yield tao
    for kho in da_mo:
        kho.dong()


@pytest.fixture
def so_vet(mo_vet, bn):
    """Sổ vết thật trên sổ của bộ não một."""
    return mo_vet(bn)


def doc_vet(so_vet) -> list:
    """Mọi dòng vết đang nằm trong kho của sổ, theo thứ tự ghi (Sổ vết thật không có thuộc tính `dong`)."""
    from kiem_thu.p01.vet.conftest import doc_vet as doc

    return list(doc(so_vet))


@pytest.fixture
def dong_rac(noi, anh):
    """Đọc thẳng bảng `rac` của một sổ: `dong_rac(bn)` hoặc `dong_rac(None)` cho kho hệ thống."""
    from loi.kho import mo

    def doc(bo_nao, cot="ma, trang_thai"):
        k = mo.mo_so_bo_nao(noi, anh, bo_nao) if bo_nao else mo.mo_he_thong(noi, anh)
        try:
            return k.nd.execute(f"SELECT {cot} FROM rac ORDER BY ma").fetchall()
        finally:
            k.dong()

    return doc
