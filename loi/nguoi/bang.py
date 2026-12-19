"""Bảng của Sổ người trong kho hệ thống: khuôn bảng, ghi một dòng, đọc lại dòng qua đúng hợp đồng M1.

Tệp này không nối SQLite: nó làm việc trên kết nối của một `Kho` đã mở bằng `loi.kho.mo`. Khuôn đầu của kho hệ thống
chưa có các bảng này nên chúng được bảo đảm lúc mở sổ (`CREATE TABLE IF NOT EXISTS`), như `loi.kho.rac` và
`loi.vet.so` đã làm; đưa vào tệp đổi khuôn là việc của một lát kho.

Luật do chính kho giữ, không dựa vào code gọi: đúng một dòng `nguoi` có `la_chu` (dòng thứ hai bị từ chối, và ô
`la_chu` không sửa được sau khi ghi); một định danh ở một cửa chỉ thuộc một dòng `cua_vao` còn hiệu lực; một người một
vai trong một bộ não; một nhóm Zalo Bot đúng một bộ não; mỗi người mỗi hãng nhiều nhất một gói đang dùng.

Hai bảng ngoài hợp đồng M1, do lát 1.9 thêm vì hợp đồng chưa có chỗ: `bo_nao_mac_dinh` (bộ não mặc định của từng
người, mã 12.12) và `cho_chu_xem` (người có email, lịch cá nhân tự bật cho chủ hệ thống xem từng kết nối).
"""

import dataclasses
import json

from loi.hop_dong.chung import kiem, nhan, xuat
from loi.hop_dong.m1_nguoi import BoNao, CuaVao, Goi, ModelBoNao, Nguoi, NhomZaloBot, Phien, Vai
from loi.hop_dong.ngan import KiemNgan

TEN_KHO_THU = "ZeroDuLieu-thu"  # trang Nền kỹ thuật chỉ định kho thử bằng đúng tên thư mục dữ liệu này

_DAU = "ma TEXT PRIMARY KEY, luc_tao INTEGER NOT NULL, ban INTEGER NOT NULL"
_KHUON = (
    f"""CREATE TABLE IF NOT EXISTS nguoi ({_DAU}, ten TEXT NOT NULL, trang_thai TEXT NOT NULL, luc_nghi INTEGER,
    han_xoa_rieng INTEGER, la_chu INTEGER NOT NULL CHECK (la_chu IN (0, 1)), hai_lop INTEGER NOT NULL,
    luc_thay_bao_xem INTEGER) STRICT""",
    "CREATE UNIQUE INDEX IF NOT EXISTS nguoi_dung_mot_chu ON nguoi (la_chu) WHERE la_chu = 1",
    """CREATE TRIGGER IF NOT EXISTS nguoi_khong_doi_chu BEFORE UPDATE OF la_chu ON nguoi
    WHEN NEW.la_chu IS NOT OLD.la_chu BEGIN SELECT RAISE(ABORT, 'nguoi.la_chu: không sửa được sau khi ghi'); END""",
    f"""CREATE TABLE IF NOT EXISTS cua_vao ({_DAU}, nguoi TEXT NOT NULL, loai TEXT NOT NULL,
    dinh_danh TEXT NOT NULL, luc_thu_hoi INTEGER, bo_nao_dang_chon TEXT) STRICT""",
    "CREATE UNIQUE INDEX IF NOT EXISTS cua_vao_mot_chu ON cua_vao (loai, dinh_danh) WHERE luc_thu_hoi IS NULL",
    f"""CREATE TABLE IF NOT EXISTS nhom_zalo_bot ({_DAU}, ma_nhom TEXT NOT NULL, bo_nao TEXT NOT NULL,
    nguoi_cho_phep TEXT NOT NULL, luc INTEGER NOT NULL, luc_bo INTEGER) STRICT""",
    "CREATE UNIQUE INDEX IF NOT EXISTS nhom_zalo_bot_mot_bo_nao ON nhom_zalo_bot (ma_nhom) WHERE luc_bo IS NULL",
    f"""CREATE TABLE IF NOT EXISTS bo_nao ({_DAU}, ten TEXT NOT NULL, chu TEXT NOT NULL,
    thu_muc TEXT NOT NULL) STRICT""",
    f"""CREATE TABLE IF NOT EXISTS vai ({_DAU}, nguoi TEXT NOT NULL, bo_nao TEXT NOT NULL, cap TEXT NOT NULL,
    bat_tat TEXT NOT NULL, truc_kenh TEXT NOT NULL, UNIQUE (nguoi, bo_nao)) STRICT""",
    f"""CREATE TABLE IF NOT EXISTS goi ({_DAU}, nguoi TEXT NOT NULL, hang TEXT NOT NULL, ten TEXT NOT NULL,
    dang_dung INTEGER NOT NULL, ngan TEXT NOT NULL, thu_muc TEXT NOT NULL, trang_thai TEXT NOT NULL,
    het_han_khoang INTEGER) STRICT""",
    "CREATE UNIQUE INDEX IF NOT EXISTS goi_mot_dang_dung ON goi (nguoi, hang) WHERE dang_dung = 1",
    f"""CREATE TABLE IF NOT EXISTS phien ({_DAU}, nguoi TEXT NOT NULL, van_tay_phien TEXT NOT NULL UNIQUE,
    thiet_bi TEXT NOT NULL, luc_cuoi INTEGER NOT NULL, luc_thu_hoi INTEGER) STRICT""",
    f"""CREATE TABLE IF NOT EXISTS model_bo_nao ({_DAU}, bo_nao TEXT, nguoi TEXT, model_chinh TEXT, muc_nghi TEXT,
    day_du_phong TEXT, tran_api_thang TEXT) STRICT""",
    f"""CREATE TABLE IF NOT EXISTS kiem_ngan ({_DAU}, luc INTEGER NOT NULL, van_tay_code TEXT NOT NULL,
    ket_qua_bai TEXT NOT NULL, phieu_0_2 INTEGER NOT NULL, doc_doi_chieu INTEGER NOT NULL, ky TEXT NOT NULL) STRICT""",
    """CREATE TABLE IF NOT EXISTS bo_nao_mac_dinh (nguoi TEXT PRIMARY KEY, bo_nao TEXT NOT NULL,
    luc INTEGER NOT NULL) STRICT""",
    """CREATE TABLE IF NOT EXISTS cho_chu_xem (nguoi TEXT NOT NULL, ket_noi TEXT NOT NULL, bat INTEGER NOT NULL,
    luc INTEGER NOT NULL, PRIMARY KEY (nguoi, ket_noi)) STRICT""",
)
KIEU_BANG = (Nguoi, CuaVao, NhomZaloBot, BoNao, Vai, Goi, Phien, ModelBoNao, KiemNgan)
_DUNG_SAI = {"nguoi": ("la_chu", "hai_lop"), "goi": ("dang_dung",), "kiem_ngan": ("phieu_0_2", "doc_doi_chieu")}
_LONG = {"vai": ("bat_tat", "truc_kenh"), "kiem_ngan": ("ket_qua_bai",),
         "model_bo_nao": ("model_chinh", "day_du_phong", "tran_api_thang")}  # ô lồng, cất dạng JSON


def la_kho_thu(kho) -> bool:
    """Kho thử là kho nằm ngay trong thư mục dữ liệu mang đúng tên `ZeroDuLieu-thu`. Mọi kho khác là kho thật.
    Không có cờ, tham số hay tệp nào khác làm một kho thành kho thử."""
    return kho.duong.parent.name == TEN_KHO_THU


def bao_dam(nd) -> None:
    for lenh in _KHUON:
        nd.execute(lenh)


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
