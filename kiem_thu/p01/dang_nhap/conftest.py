"""Đồ dùng cho bài của lõi đăng nhập (lát 1.11, phiên 1.11a). Sổ người thật trong `tmp_path` lấy từ đồ dùng của lát
1.9; máy có lối khởi động thật lấy từ đồ dùng của lát 1.10. Tên người, mật khẩu, địa chỉ, giờ đều do bài bịa."""

from kiem_thu.p01.khung.conftest import _moi_bai_mot_tien_trinh, may  # noqa: F401 - đồ dùng của pytest
from kiem_thu.p01.nguoi.conftest import T0, dau, tao_so, that, thu, xong  # noqa: F401 - đồ dùng của pytest
from loi.hop_dong.m1_nguoi import KhongBietLaAi, NguCanhNguoi
from loi.nguoi.dang_nhap import TangDangNhap, ThamSoBam
from loi.nguoi.dang_nhap.mat_khau import bam

# CHỖ CẤU HÌNH CỦA BÀI: scrypt nhẹ để bộ bài không chậm. Bản thật dùng `THAM_SO_THAT` (n = 2^15, r = 8, p = 1); một
# bài riêng băm và so bằng tham số thật.
NHE = ThamSoBam(n=2 ** 4, r=1, p=1)
MK = "mat-khau-bia-cua-bai-so-1"  # mật khẩu bịa của Chủ thử
TEN_CHU = "Chủ thử"  # tên `dung_so` của lát 1.9 đặt cho Chủ
PHUT, GIO, NGAY = 60_000, 3_600_000, 86_400_000


def tang_cua(s, co_mat_khau: bool = True) -> TangDangNhap:
    """Tầng đăng nhập trên Sổ người thật của `s`, đã được trao lối đăng nhập; Chủ có sẵn mật khẩu `MK`."""
    t = TangDangNhap(s.noi.goc_that(), tham_so_bam=NHE)
    t.nhan_loi(s.dang_nhap)
    if co_mat_khau:
        s.dang_nhap.dat_mat_khau(s.chu, bam(MK, NHE), T0)
    return t


def vao(t, ten=TEN_CHU, mk=MK, luc=T0, dia_chi="203.0.113.5", cong="ngoai", chia=False, **kw):
    return t.dang_nhap(ten, mk, dia_chi=dia_chi, cong=cong, co_chia_tai_may=chia, luc=luc, **kw)


def nguoi_cua(s, ma_phien: str, luc: int):
    """Ngữ cảnh mà cửa web nhận ra từ một mã phiên thô, hoặc trống khi phiên không còn dùng được."""
    try:
        ra = s.so.nhan_dien("web", dau(ma_phien), luc)
    except KhongBietLaAi:
        return None
    return ra if type(ra) is NguCanhNguoi else None


def so_phien(s) -> int:
    return s.so._kho.nd.execute("SELECT COUNT(*) FROM phien").fetchone()[0]


def trong_tep(*goc, tim: bytes) -> list:
    """Tên các tệp dưới các thư mục `goc` có chứa chuỗi byte `tim`."""
    return [t.name for g in goc for t in sorted(g.rglob("*")) if t.is_file() and tim in t.read_bytes()]


# ---------- đường tài khoản qua web (phiên 1.11c) ----------

import asyncio  # noqa: E402
from types import SimpleNamespace  # noqa: E402

import httpx  # noqa: E402
import pytest  # noqa: E402

CHIA_BIA = b"chia-bia-cua-bai-khong-phai-chia-that"  # chìa tại máy bịa của bài
CONG_BIA = {"tai_may": 45001, "ngoai": 45002}  # chỉ là chữ ở tiêu đề Host của khách thử, không mở cổng
TEN_WEB = "Anh Chủ"  # tên đăng nhập bịa của Chủ tạo qua web
MK_HAI = "mat-khau-bia-cua-bai-so-2"
MK_BA = "mat-khau-bia-cua-bai-so-3"


class Khach:
    """Một trình duyệt giả: nhớ bánh giữa các yêu cầu, gọi thẳng ứng dụng của một cổng ngay trong luồng của bài."""

    def __init__(self, k, cong: str = "ngoai"):
        self.k, self.cong, self.banh = k, cong, {}

    def goi(self, pt, duong, **kw):
        td = dict(kw.pop("headers", {}))
        if self.banh:
            td["Cookie"] = "; ".join(f"{ten}={gt}" for ten, gt in self.banh.items())

        async def chay():
            vt = httpx.ASGITransport(app=self.k.ung[self.cong], client=("127.0.0.1", 50123))
            async with httpx.AsyncClient(transport=vt, base_url=f"http://127.0.0.1:{CONG_BIA[self.cong]}") as kh:
                return await kh.request(pt, duong, headers=td, **kw)

        tl = asyncio.run(chay())
        for dong in tl.headers.get_list("set-cookie"):
            ten, _, gt = dong.split(";")[0].partition("=")
            if gt.strip('"') and "max-age=0" not in dong.lower():
                self.banh[ten.strip()] = gt
            else:
                self.banh.pop(ten.strip(), None)
        return tl

    def vao(self, ten, mat_khau, **them):
        return self.goi("POST", "/tai-khoan/dang-nhap", json={"ten": ten, "mat_khau": mat_khau, **them})

    def lay_dau_tai_may(self) -> None:
        """Lấy dấu tại máy đúng lối thật: xin mã bằng lời chứng của chìa rồi đổi mã."""
        from loi.may_chu.mo_tai_may import TEN_DAU, chung

        luc = self.k.gio()
        ma = self.goi("POST", "/tai-may/xin-ma", json={"luc": luc, "chung": chung(CHIA_BIA, luc)}).json()["ma"]
        assert self.goi("POST", "/tai-may/doi-ma", json={"ma": ma}).status_code == 200 and TEN_DAU in self.banh

    def da_thay(self) -> None:
        assert self.goi("POST", "/vao/da-thay-bao-xem").status_code == 200


@pytest.fixture
def tk(may):
    """Một máy trong `tmp_path` đã cài đặt, lối khởi động thật, MỘT tầng đăng nhập (băm nhẹ) nối sẵn, cửa vào thật và
    hai ứng dụng của khung với đường tài khoản thật. Chưa có Chủ: bài tự tạo qua đường web (`co_chu`)."""
    from loi.may_chu import khoi_dong
    from loi.may_chu.cua_vao import CuaVao
    from loi.may_chu.mo_tai_may import LoiMoTaiMay
    from may_chu.khung.khai import gom_bang
    from may_chu.khung.ung_dung import Khung, cua_vao_web, dung_hai_ung_dung

    may.cai()
    k = SimpleNamespace(may=may, gio=khoi_dong.gio_may)
    may.loi = k.loi = khoi_dong.khoi_dong_co_dang_nhap(may.goc, may.chia, bao=may.bao.append, tham_so_bam=NHE)
    k.tang = k.loi.dang_nhap
    k.ung = dung_hai_ung_dung(Khung(k.loi, LoiMoTaiMay(CHIA_BIA, gio=k.gio), cua_vao_web(CuaVao(k.loi, gio=k.gio))),
                              gom_bang())
    return k


def co_chu(k, ten=TEN_WEB, mk=MK) -> Khach:
    """Tạo Chủ lần đầu qua đường web, ở cổng tại máy có dấu. Trả trình duyệt giả của máy nhà (đã có dấu tại máy)."""
    may_nha = Khach(k, "tai_may")
    may_nha.lay_dau_tai_may()
    tl = may_nha.goi("POST", "/tai-khoan/tao-chu", json={"ten": ten, "mat_khau": mk, "ten_bo_nao": "Bộ não nhà"})
    assert tl.status_code == 200, tl.text
    return may_nha
