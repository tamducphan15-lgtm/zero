"""Đồ dùng chung cho bài của lát 1.8: nơi dữ liệu tạm trong `tmp_path`, người bịa, Sổ vết thật trên một sổ bộ não,
và thế giới giả có Sổ vết thật cắm vào. Khoá, mật khẩu trong bài đều là chuỗi bịa đúng dạng, không có thật."""

import functools
import itertools
import sys
from pathlib import Path

import pytest

from kiem_thu.conftest import ngu_canh, niem
from loi.hop_dong.m1_nguoi import NguCanhNguoi

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "gia"))  # để nhập được `bo_bai_hop_dong`

T0 = 1_800_000_000_000  # mili giây, giờ bịa của bài
GIO_XEM = T0 + 7_000  # giờ mà đồng hồ bịa của bài đưa cho Sổ vết khi `vi_sao` ghi dòng vết xem


def ma(bang: str, so: int) -> str:
    return f"{bang}_{so:026d}"


def nguoi_bia(cap: str = "chu", bo_nao: str | None = None, nguoi: int = 1) -> NguCanhNguoi:
    bo_nao = bo_nao or ma("bo_nao", 1)
    if cap == "khach":
        return ngu_canh(nguoi=ma("khach", nguoi), cap="khach", bo_nao=bo_nao, cua="zalo_oa", tai_may=False,
                            phien=ma("hoi_thoai", nguoi))
    return ngu_canh(nguoi=ma("nguoi", nguoi), cap=cap, bo_nao=bo_nao, cua="web", tai_may=cap == "chu",
                        phien=ma("phien", nguoi))


def dong_moi(loai="xem", **kw):
    """Một `DongVetMoi` đủ ô bắt buộc; bài đổi ô nào thì đưa ô đó."""
    from loi.hop_dong.chung import Ai
    from loi.hop_dong.m8_vet import DongVetMoi

    mac_dinh = dict(nguoi=Ai(loai="nguoi", ma=ma("nguoi", 1)), cua="web", ban_hien_chuong=0, ban_cong_cu=0,
                    noi_dung_da_che=f"Dòng vết loại {loai}")
    return DongVetMoi(loai=loai, **{**mac_dinh, **kw})


def sua_len(so_vet, thu_tu: int, cot: str = "noi_dung_da_che", gia_tri="đã bị sửa sau khi ghi") -> None:
    """Sửa lén thẳng vào tệp sổ, không qua Sổ vết: dòng thứ `thu_tu` tính từ 0, theo thứ tự ghi."""
    nd = so_vet._kho.nd
    (so,) = nd.execute("SELECT thu_tu FROM vet ORDER BY thu_tu LIMIT 1 OFFSET ?", (thu_tu,)).fetchone()
    nd.execute(f"UPDATE vet SET {cot} = ? WHERE thu_tu = ?", (gia_tri, so))


def doc_vet(so_vet) -> tuple:
    """Mọi dòng đang nằm trong sổ, theo thứ tự ghi, đúng như đang cất: bài đọc thẳng bảng qua kết nối của kho, vì
    Sổ vết thật không còn đường đọc cả sổ không xét người (phiên nối 1.8d bỏ `dong`, `tin_bao`)."""
    from loi.vet import so

    return tuple(so._dung(h[1:])[0] for h in so_vet._kho.nd.execute(so._DOC_VET + " ORDER BY thu_tu").fetchall())


def doc_tin_bao(so_vet) -> dict:
    """Mọi tin báo đang nằm trong kho của sổ, theo mã: bài đọc thẳng bảng qua kết nối của kho."""
    from loi.hop_dong.chung import nhan
    from loi.hop_dong.m8_vet import TinBao
    from loi.vet import so

    cac = so_vet._kho.nd.execute(so._DOC_TIN + " ORDER BY thu_tu").fetchall()
    return {h[0]: nhan(TinBao, dict(zip(so._COT_TIN, h))) for h in cac}


def doc_moc(so_vet):
    """Dòng mốc cuối đang cất: (số dòng, thứ tự cuối, vân tay cuối, chữ ký, số dòng đã bỏ chữ), hoặc trống."""
    return so_vet._kho.nd.execute(
        "SELECT so_dong, thu_tu_cuoi, van_tay_cuoi, chu_ky, so_da_xoa FROM vet_moc WHERE so = 1").fetchone()


def lam_rong(nd, bang: str, giu: str = "0", bien=()) -> str:
    """Bài không xoá dòng: cất bảng thật sang tên khác rồi dựng lại bảng cùng khuôn, chỉ chép các dòng khớp `giu`
    (mặc định không dòng nào). Trả tên bảng đã cất."""
    (sql,) = nd.execute("SELECT sql FROM sqlite_master WHERE type = 'table' AND name = ?", (bang,)).fetchone()
    cat = f"{bang}_cat_{nd.execute('SELECT count(*) FROM sqlite_master').fetchone()[0]}"
    nd.execute(f"ALTER TABLE {bang} RENAME TO {cat}")
    nd.execute(sql)
    nd.execute(f"INSERT INTO {bang} SELECT * FROM {cat} WHERE {giu}", bien)
    return cat


@functools.cache
def lop_so_bai():
    """Lớp bọc của bài quanh Sổ vết thật: cấp lại hai thuộc tính `dong`, `tin_bao` mà bài và thế giới giả đọc, bằng
    cách đọc bảng qua kết nối của kho. Mọi hàm khác là của bản thật, không đổi."""
    from loi.vet.so import SoVetThat

    class SoVetCuaBai(SoVetThat):
        dong = property(doc_vet)
        tin_bao = property(doc_tin_bao)

    return SoVetCuaBai


def byte_cua_kho(goc: Path) -> bytes:
    """Mọi byte của mọi tệp dưới thư mục dữ liệu, kể cả tệp WAL: để tìm khoá giả còn sót ở bất cứ đâu."""
    return b"\n".join(p.read_bytes() for p in sorted(goc.rglob("*")) if p.is_file())


@pytest.fixture
def anh():
    return nguoi_bia("chu")


@pytest.fixture
def noi(tmp_path):
    from loi.kho.noi import NoiDuLieu

    goc = tmp_path / "du_lieu"
    goc.mkdir(mode=0o700)
    return NoiDuLieu(goc)


@pytest.fixture
def mo_so(noi, anh):
    """`mo_so()` mở thêm một Sổ vết thật trên cùng tệp sổ của bộ não 1; mọi kho được đóng khi bài xong. Sổ nhận
    sẵn một đồng hồ bịa (`gio`) luôn trả `GIO_XEM`; bài cần sổ không có đồng hồ thì gọi `mo_so(gio=None)`."""
    from loi.kho import mo

    dem, da_mo = itertools.count(1), []

    def tao(**kw):
        kho = mo.mo_so_bo_nao(noi, anh, anh.bo_nao, tao=not noi.so_bo_nao(anh.bo_nao).exists())
        da_mo.append(kho)
        kw.setdefault("gio", lambda: GIO_XEM)
        return lop_so_bai()(kho, lambda bang: ma(bang, next(dem)), **kw)

    yield tao
    for kho in da_mo:
        kho.dong()


@pytest.fixture
def so_vet(mo_so):
    return mo_so()


@pytest.fixture
def tao_the_gioi_that(tmp_path):
    """Hàm tạo thế giới giả có Sổ vết THẬT (mỗi lần gọi một thư mục dữ liệu mới). Hai chỗ thế giới giả sờ ruột Sổ
    vết giả được cấp lại ở đây: `lam_hong_vet` sửa thẳng tệp sổ; `van_tay_so` đọc `dong`, `tin_bao`, mà bản thật
    không còn hai thuộc tính đó, nên Sổ vết cắm vào là lớp bọc của bài (`lop_so_bai`)."""
    from loi.hop_dong.gia.the_gioi import tao_the_gioi
    from loi.kho import mo
    from loi.kho.noi import NoiDuLieu

    dem, da_mo = itertools.count(1), []

    def tao(**kw):
        goc = tmp_path / f"the_gioi_{next(dem)}"
        goc.mkdir(mode=0o700)

        def so_vet(tg):
            kho = mo.mo_so_bo_nao(NoiDuLieu(goc), nguoi_bia("chu", tg.bo_nao), tg.bo_nao, tao=True)
            da_mo.append(kho)
            return lop_so_bai()(kho, tg.ma, gio=lambda: tg.dong_ho.luc_nay())  # giờ của đồng hồ giả của thế giới

        tg = tao_the_gioi(niem=niem, so_vet=so_vet, **kw)
        tg.lam_hong_vet = lambda thu_tu: sua_len(tg.so_vet, thu_tu)
        tg.goc_du_lieu = goc
        return tg

    yield tao
    for kho in da_mo:
        kho.dong()
