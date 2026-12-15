"""Đồ dùng chung của các bản giả: mã tất định, con trỏ, kho trong bộ nhớ. Không số ngẫu nhiên, không giờ máy."""

import dataclasses

from loi.hop_dong.chung import ConTro, TuChoi, kiem, van_tay_cua

_CHU_ULID = "0123456789ABCDEFGHJKMNPQRSTVWXYZ"
VAN_TAY_TAM = "0" * 64  # chỗ giữ tạm trước khi tính vân tay thật của dòng


class SinhMa:
    """Mã theo số đếm, đúng khuôn tên bảng, gạch dưới, 26 chữ ULID. Chạy lại ra đúng mã cũ."""

    def __init__(self):
        self._so = 0

    def __call__(self, bang: str) -> str:
        self._so += 1
        n, chu = self._so, ""
        for _ in range(26):
            n, du = divmod(n, 32)
            chu = _CHU_ULID[du] + chu
        return f"{bang}_{chu}"


def con_tro(ban_ghi, kieu=ConTro):
    """Con trỏ tới một bản ghi có thật: loại là tên bảng, vân tay tính trên cả dòng."""
    return kieu(loai=type(ban_ghi).TEN, ma=ban_ghi.ma, van_tay=van_tay_cua(ban_ghi))


def truong_cua(gia_tri) -> dict:
    return {f.name: getattr(gia_tri, f.name) for f in dataclasses.fields(gia_tri)}


def luu(kho: dict, ban_ghi):
    """Kiểm theo hợp đồng rồi mới ghi; sai thì kho không đổi."""
    kho[ban_ghi.ma] = kiem(ban_ghi)
    return ban_ghi


def moi(kho: dict, kieu, ma: str, luc: int, /, **truong):
    return luu(kho, kieu(ma=ma, luc_tao=luc, ban=kieu.BAN, **truong))


def lay(kho: dict, ma, ten: str):
    if type(ma) is not str or ma not in kho:
        raise TuChoi(f"{ten}: không có dòng {ma!r}")
    return kho[ma]


def doi(kho: dict, ban_ghi, **thay):
    return luu(kho, dataclasses.replace(ban_ghi, **thay))
