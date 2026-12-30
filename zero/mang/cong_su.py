"""Quyền quản lý một bộ não, và bản ghi cấu hình bot khách: mỗi bot kiểu trước trỏ tới một dòng `chuyen_gia` giữ tên, lời dặn và tài liệu riêng của nó. Trang Chuyên gia và việc giao cho chuyên gia đã bỏ."""
import hashlib

from fastapi import APIRouter, Depends

from .. import bao, hoc, kho, tai_lieu
from ..duong import ai, bo, can
from ..loi import Loi
from . import tri_nho

# muc: mức suy luận riêng, trống là theo bộ não. nhan: các nhãn, JSON. bo: 1 là ở thùng rác. cho: mã người đề xuất khi còn đợi Quản lý duyệt.
# rieng_tep: tài liệu của một chuyên gia hay một phòng Team, xem tai_lieu.py. rieng_doan: các đoạn chữ đã đọc sẵn của từng tệp.
# phong_nguoi: ai được vào phòng Team nào. phong_con: phiên riêng làm phần việc của phòng nào. Hai bảng này để ở đây vì hội thoại, trí nhớ, bài học cùng cần, dù mảng team có hay không.
# cg_ban.kieu: cu (bản trước của một lần sửa) | de_nghi (bản sửa đang đợi)
BANG = ["""CREATE TABLE chuyen_gia(ma TEXT PRIMARY KEY, ten TEXT NOT NULL, mo_ta TEXT NOT NULL DEFAULT '', vai TEXT NOT NULL DEFAULT '', muc TEXT NOT NULL DEFAULT '',
    anh TEXT NOT NULL DEFAULT '', nhan TEXT NOT NULL DEFAULT '[]', bo INTEGER NOT NULL DEFAULT 0, luc TEXT NOT NULL)""", """
    ALTER TABLE chuyen_gia ADD COLUMN ghim INTEGER NOT NULL DEFAULT 0;
    ALTER TABLE chuyen_gia ADD COLUMN bo_luc TEXT NOT NULL DEFAULT '';
    ALTER TABLE chuyen_gia ADD COLUMN cho TEXT NOT NULL DEFAULT '';
    CREATE TABLE cg_ban(ma TEXT PRIMARY KEY, chuyen_gia TEXT NOT NULL, kieu TEXT NOT NULL, ban TEXT NOT NULL, nguoi TEXT NOT NULL, vi_sao TEXT NOT NULL DEFAULT '', luc TEXT NOT NULL);
    CREATE INDEX cg_ban_theo_ai ON cg_ban(chuyen_gia)""", """
    CREATE TABLE rieng_tep(chu TEXT NOT NULL, duong TEXT NOT NULL, luc TEXT NOT NULL, PRIMARY KEY(chu, duong));
    CREATE TABLE phong_nguoi(phong TEXT NOT NULL, nguoi TEXT NOT NULL, luc TEXT NOT NULL, PRIMARY KEY(phong, nguoi));
    CREATE TABLE rieng_doan(duong TEXT PRIMARY KEY, moc TEXT NOT NULL, doan TEXT NOT NULL)""",
    "CREATE TABLE phong_con(con TEXT PRIMARY KEY, phong TEXT NOT NULL)"]


# ---------- sổ ----------
def lay(bo_nao: str, ma: str) -> dict | None:
    return ma and kho.mot(bo_nao, "SELECT * FROM chuyen_gia WHERE ma=?", ma) or None


def tim(bo_nao: str, ten: str, trong: list[dict] | None = None) -> dict | None:
    """Theo mã hay theo tên, không kể dấu và hoa thường."""
    return next((c for c in (danh_sach(bo_nao) if trong is None else trong) if ten == c["ma"] or kho.bo_dau(ten.strip()) == kho.bo_dau(c["ten"])), None)


def danh_sach(bo_nao: str) -> list[dict]:
    return kho.doc(bo_nao, "SELECT * FROM chuyen_gia WHERE bo=0 AND cho='' ORDER BY rowid")


def them(bo_nao: str, ten: str, mo_ta: str = "", vai: str = "", **cot) -> str:
    ma = kho.ma_moi()
    kho.them(bo_nao, "chuyen_gia", ma=ma, ten=ten, mo_ta=mo_ta, vai=vai, luc=kho.bay_gio(), **cot)
    return ma


def ten(bo_nao: str, ma: str) -> str:
    return (lay(bo_nao, ma) or {"ten": ""})["ten"]


def gon(bo_nao: str, ma: str) -> dict | None:
    """Đủ để trang vẽ tên và ảnh. `anh` là dấu của ảnh, tải ở /api/chuyen-gia/<mã>/anh."""
    c = lay(bo_nao, ma)
    return c and {"ma": ma, "ten": c["ten"], "anh": c["anh"] and hashlib.md5(c["anh"].encode()).hexdigest()[:8]}


def la_quan_ly(bo_nao: str, n: dict) -> bool:
    return bool(n["la_chu"] or kho.mot("", "SELECT 1 FROM vai WHERE nguoi=? AND bo_nao=? AND vai='quan_ly'", n["ma"], bo_nao))


def bao_quan_ly(bo_nao: str, n: dict, tieu_de: str, chu: str, **kem) -> None:
    """Báo mọi Quản lý của bộ não, trừ chính người đang nhờ."""
    for v in kho.doc("", "SELECT v.nguoi, v.vai, n.la_chu FROM vai v JOIN nguoi n ON n.ma=v.nguoi WHERE v.bo_nao=?", bo_nao):
        if v["nguoi"] != n["ma"] and (v["la_chu"] or v["vai"] == "quan_ly"):
            bao.gui(bo_nao, v["nguoi"], "can_quyet", tieu_de, chu, **kem)


# ---------- tài liệu riêng của bot khách ----------
router = APIRouter(prefix="/api/chuyen-gia")


def quan(n: dict = Depends(ai), b: str = Depends(bo)) -> dict:
    if not la_quan_ly(b, n):
        raise Loi("Chỉ Quản lý của bộ não này làm được việc này.", ma=403)
    return n


def _co(b: str, ma: str) -> dict:
    c = lay(b, ma)
    if not c:
        raise Loi("Không có chuyên gia này.", ma=404)
    return c


@router.get("/{ma}/rieng")
def _rieng(ma: str, n: dict = Depends(ai), b: str = Depends(bo)):
    """Bài học là của chuyên gia nên ai cũng thấy; điều nhớ là lời từng người nói riêng nên chỉ mình họ thấy."""
    _co(b, ma)
    return xem_rieng(b, ma, tri_nho.so_rieng(ma, n["ma"]))


def xem_rieng(b: str, chu: str, so: str) -> dict:
    return {"tai_lieu": tai_lieu.cac(b, chu), "bai_hoc": hoc.cua(b, chu), "dieu": tri_nho.tat_ca(b, so)["dieu"]}


@router.post("/{ma}/tai-lieu")
def _them_tai_lieu(ma: str, duong: str = can(), n: dict = Depends(quan), b: str = Depends(bo)):
    _co(b, ma)
    tai_lieu.them(b, ma, duong)
    return tai_lieu.cac(b, ma)


@router.post("/{ma}/tai-lieu/bo")
def _bo_tai_lieu(ma: str, duong: str = can(), n: dict = Depends(quan), b: str = Depends(bo)):
    tai_lieu.bo(b, ma, duong)
    return tai_lieu.cac(b, ma)
