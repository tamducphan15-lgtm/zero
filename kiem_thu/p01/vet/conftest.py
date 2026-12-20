"""Đồ dùng chung cho bài của lát 1.8: nơi dữ liệu tạm trong `tmp_path`, người bịa, Sổ vết thật trên một sổ bộ não,
và thế giới giả có Sổ vết thật cắm vào. Khoá, mật khẩu trong bài đều là chuỗi bịa đúng dạng, không có thật."""

import itertools
import sys
from pathlib import Path

import pytest

from loi.hop_dong.m1_nguoi import NguCanhNguoi

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "gia"))  # để nhập được `bo_bai_hop_dong`

T0 = 1_800_000_000_000  # mili giây, giờ bịa của bài
GIO_XEM = T0 + 7_000  # giờ mà đồng hồ bịa của bài đưa cho Sổ vết khi `vi_sao` ghi dòng vết xem


def ma(bang: str, so: int) -> str:
    return f"{bang}_{so:026d}"


def nguoi_bia(cap: str = "chu", bo_nao: str | None = None, nguoi: int = 1) -> NguCanhNguoi:
    bo_nao = bo_nao or ma("bo_nao", 1)
    if cap == "khach":
        return NguCanhNguoi(nguoi=ma("khach", nguoi), cap="khach", bo_nao=bo_nao, cua="zalo_oa", tai_may=False,
                            phien=ma("hoi_thoai", nguoi))
    return NguCanhNguoi(nguoi=ma("nguoi", nguoi), cap=cap, bo_nao=bo_nao, cua="web", tai_may=cap == "chu",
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
    nd = so_vet.kho.nd
    (so,) = nd.execute("SELECT thu_tu FROM vet ORDER BY thu_tu LIMIT 1 OFFSET ?", (thu_tu,)).fetchone()
    nd.execute(f"UPDATE vet SET {cot} = ? WHERE thu_tu = ?", (gia_tri, so))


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
    from loi.vet.so import SoVetThat

    dem, da_mo = itertools.count(1), []

    def tao(**kw):
        kho = mo.mo_so_bo_nao(noi, anh, anh.bo_nao, tao=not noi.so_bo_nao(anh.bo_nao).exists())
        da_mo.append(kho)
        kw.setdefault("gio", lambda: GIO_XEM)
        return SoVetThat(kho, lambda bang: ma(bang, next(dem)), **kw)

    yield tao
    for kho in da_mo:
        kho.dong()


@pytest.fixture
def so_vet(mo_so):
    return mo_so()


@pytest.fixture
def tao_the_gioi_that(tmp_path):
    """Hàm tạo thế giới giả có Sổ vết THẬT (mỗi lần gọi một thư mục dữ liệu mới). Hai chỗ thế giới giả sờ ruột Sổ
    vết giả được cấp lại ở đây: `lam_hong_vet` sửa thẳng tệp sổ; `van_tay_so` đọc `dong`, `tin_bao` của bản thật."""
    from loi.hop_dong.gia.the_gioi import tao_the_gioi
    from loi.kho import mo
    from loi.kho.noi import NoiDuLieu
    from loi.vet.so import SoVetThat

    dem, da_mo = itertools.count(1), []

    def tao(**kw):
        goc = tmp_path / f"the_gioi_{next(dem)}"
        goc.mkdir(mode=0o700)

        def so_vet(tg):
            kho = mo.mo_so_bo_nao(NoiDuLieu(goc), nguoi_bia("chu", tg.bo_nao), tg.bo_nao, tao=True)
            da_mo.append(kho)
            return SoVetThat(kho, tg.ma, gio=lambda: tg.dong_ho.luc_nay())  # giờ của đồng hồ giả của thế giới

        tg = tao_the_gioi(so_vet=so_vet, **kw)
        tg.lam_hong_vet = lambda thu_tu: sua_len(tg.so_vet, thu_tu)
        tg.goc_du_lieu = goc
        return tg

    yield tao
    for kho in da_mo:
        kho.dong()
