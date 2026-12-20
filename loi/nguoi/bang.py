"""Bảng của Sổ người trong kho hệ thống: ghi một dòng, đọc lại dòng qua đúng hợp đồng M1.

Tệp này không nối SQLite và không tạo bảng: nó làm việc trên kết nối của một `Kho` đã mở bằng `loi.kho.mo`. Mọi bảng
ở đây do bước đổi khuôn 0002 của kho hệ thống tạo (bản sửa 5); tệp này không mang khuôn bảng nào. Kho thật hay kho
thử cũng không hỏi ở đây: chỉ hàm của tầng kho nói.

Luật do chính kho giữ, không dựa vào code gọi: đúng một dòng `nguoi` có `la_chu` (dòng thứ hai bị từ chối, và ô
`la_chu` không sửa được sau khi ghi); một định danh ở một cửa chỉ thuộc một dòng `cua_vao` còn hiệu lực; một người một
vai trong một bộ não; một nhóm Zalo Bot đúng một bộ não; mỗi người mỗi hãng nhiều nhất một gói đang dùng.

Hai bảng ngoài hợp đồng M1, có từ lát 1.9 vì hợp đồng chưa có chỗ: `bo_nao_mac_dinh` (bộ não mặc định của từng
người, mã 12.12) và `cho_chu_xem` (người có email, lịch cá nhân tự bật cho chủ hệ thống xem từng kết nối).

Năm bảng nữa ngoài hợp đồng M1, do bước đổi khuôn 0004 tạo (phiên nối 1.9i, bản sửa 6), của tầng đăng nhập: `mat_khau`,
`hai_lop`, `ma_du_phong`, `khoa_tam`, `cap_lai`. Tệp này không đọc, không ghi năm bảng đó: chỉ các hàm hẹp của lối
đăng nhập ở `so.py` làm, vì băm mật khẩu và bí mật hai lớp phải được mã hoá trước khi cất và không được ra khỏi Sổ
người ở dạng đọc được. Không bảng nào trong năm bảng có cột chứa mật khẩu, bí mật, mã hay địa chỉ ở dạng đọc được.
"""

import dataclasses
import json

from loi.hop_dong.chung import kiem, nhan, xuat
from loi.hop_dong.m1_nguoi import BoNao, CuaVao, Goi, ModelBoNao, Nguoi, NhomZaloBot, Phien, Vai
from loi.hop_dong.ngan import KiemNgan

KIEU_BANG = (Nguoi, CuaVao, NhomZaloBot, BoNao, Vai, Goi, Phien, ModelBoNao, KiemNgan)
_DUNG_SAI = {"nguoi": ("la_chu", "hai_lop"), "goi": ("dang_dung",), "kiem_ngan": ("phieu_0_2", "doc_doi_chieu")}
_LONG = {"vai": ("bat_tat", "truc_kenh"), "kiem_ngan": ("ket_qua_bai",),
         "model_bo_nao": ("model_chinh", "day_du_phong", "tran_api_thang")}  # ô lồng, cất dạng JSON


def _cot(kieu) -> tuple[str, ...]:
    return tuple(f.name for f in dataclasses.fields(kieu))


def them(nd, ban_ghi):
    """Ghi một dòng mới, sau khi dòng đã qua hàm kiểm của hợp đồng. Trả lại chính bản ghi."""
    ten, tho = type(ban_ghi).TEN, xuat(kiem(ban_ghi))
    for o in _LONG.get(ten, ()):
        if tho[o] is not None:
            tho[o] = json.dumps(tho[o], sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    for o in _DUNG_SAI.get(ten, ()):
        tho[o] = int(tho[o])
    nd.execute(f"INSERT INTO {ten} ({', '.join(tho)}) VALUES ({', '.join('?' * len(tho))})", list(tho.values()))
    return ban_ghi


def doc(nd, kieu, dieu_kien: str = "", tham_so: tuple = ()) -> list:
    """Các dòng của một bảng theo thứ tự ghi, dựng lại bằng `nhan` của hợp đồng: dòng hỏng thì từ chối, không trả ra."""
    ten, cot = kieu.TEN, _cot(kieu)
    lenh = f"SELECT {', '.join(cot)} FROM {ten}" + (f" WHERE {dieu_kien}" if dieu_kien else "") + " ORDER BY rowid"
    ra = []
    for hang in nd.execute(lenh, tham_so).fetchall():
        d = dict(zip(cot, hang))
        for o in _DUNG_SAI.get(ten, ()):
            d[o] = {0: False, 1: True}.get(d[o], d[o])
        for o in _LONG.get(ten, ()):
            if d[o] is not None:
                d[o] = json.loads(d[o])
        ra.append(nhan(kieu, d))
    return ra


def mot(nd, kieu, dieu_kien: str, tham_so: tuple = ()):
    """Dòng duy nhất khớp điều kiện, hoặc trống."""
    cac = doc(nd, kieu, dieu_kien, tham_so)
    return cac[0] if len(cac) == 1 else None
