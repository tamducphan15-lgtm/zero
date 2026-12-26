"""Người dùng, mật khẩu, phiên đăng nhập, bộ não của từng người."""
import base64
import hashlib
import hmac
import re
import secrets
import sqlite3
import time
import unicodedata

from . import kho, xung_ho
from .loi import Loi

HAN_PHIEN = 90 * 86400
CHO_KHI_SAI = 1.0


def _bam(mat_khau: str, muoi: bytes) -> bytes:
    return hashlib.scrypt(mat_khau.encode(), salt=muoi, n=2**14, r=8, p=1)


def bam_mat_khau(mat_khau: str) -> str:
    if len(mat_khau) < 4:
        raise Loi("Mật khẩu cần ít nhất 4 ký tự.", ma=400)
    muoi = secrets.token_bytes(16)
    return base64.b64encode(muoi + _bam(mat_khau, muoi)).decode()


def dung_mat_khau(mat_khau: str, cat: str) -> bool:
    goc = base64.b64decode(cat)
    return hmac.compare_digest(goc[16:], _bam(mat_khau, goc[:16]))


def chua_co_ai() -> bool:
    return not kho.mot("", "SELECT 1 FROM nguoi LIMIT 1")


def tao(ten: str, mat_khau: str, ten_bo_nao: str, la_chu: bool) -> dict:
    ten = (ten or "").strip()
    if not ten:
        raise Loi("Chưa có tên.", ma=400)
    ma, bo_nao, luc, bam = kho.ma_moi(), kho.ma_moi(), kho.bay_gio(), bam_mat_khau(mat_khau)
    try:
        with kho.mo() as con:
            con.execute("BEGIN IMMEDIATE")
            if la_chu and con.execute("SELECT 1 FROM nguoi LIMIT 1").fetchone():
                raise Loi("Máy này đã có Chủ rồi, hãy đăng nhập.", ma=409)
            con.execute("INSERT INTO nguoi(ma, ten, mat_khau, la_chu, luc) VALUES(?,?,?,?,?)", (ma, ten, bam, int(la_chu), luc))
            con.execute("INSERT INTO bo_nao(ma, ten, luc) VALUES(?,?,?)", (bo_nao, (ten_bo_nao or "").strip() or f"Bộ não của {ten}", luc))
            con.execute("INSERT INTO vai(nguoi, bo_nao, vai) VALUES(?,?,'quan_ly')", (ma, bo_nao))
    except sqlite3.IntegrityError:
        raise Loi(f"Đã có người tên {ten}.", "Chọn tên khác.", 409) from None
    kho.thu_muc_tep(bo_nao)
    return {"ma": ma, "ten": ten, "la_chu": la_chu, "goi": ""}


def _theo_ten(ten: str) -> list[dict]:
    """Người có tên này. Gõ đúng từng chữ thì đúng người đó, không thì so không kể hoa thường, rồi không kể dấu."""
    ds, ten = kho.doc("", "SELECT * FROM nguoi"), unicodedata.normalize("NFC", ten or "").strip()
    return next((co for so in (str, str.casefold, kho.bo_dau) if (co := [n for n in ds if so(n["ten"]) == so(ten)])), [])


def dang_nhap(ten: str, mat_khau: str) -> dict:
    co = _theo_ten(ten)
    if len(co) > 1:
        raise Loi("Có mấy người tên giống nhau, chỉ khác dấu.", "Gõ tên đủ dấu, đúng chữ hoa chữ thường.", 403)
    n = co[0] if co else None
    if not n or not dung_mat_khau(mat_khau or "", n["mat_khau"]):
        time.sleep(CHO_KHI_SAI)
        raise Loi("Sai tên hoặc mật khẩu.", "Tên là tên gọi đặt lúc tạo tài khoản, gõ không dấu cũng được.", 403)
    return n


def mo_phien(nguoi: str) -> str:
    chia = secrets.token_urlsafe(32)
    kho.ghi("", "DELETE FROM phien WHERE het_han<?", time.time())
    kho.them("", "phien", bam=hashlib.sha256(chia.encode()).hexdigest(), nguoi=nguoi, het_han=time.time() + HAN_PHIEN)
    return chia


def _goi_dung(n: dict | None) -> dict | None:
    return n and {**n, "goi": xung_ho.chuan(n["goi"], n["ten"])}  # cách gọi đã lưu từ trước có thể còn viết hoa


def theo_phien(chia: str) -> dict | None:
    return _goi_dung(kho.mot("", "SELECT n.ma, n.ten, n.la_chu, n.goi FROM phien p JOIN nguoi n ON n.ma=p.nguoi WHERE p.bam=? AND p.het_han>?",
                   hashlib.sha256((chia or "").encode()).hexdigest(), time.time()))


def theo_ma(ma: str) -> dict | None:
    return _goi_dung(kho.mot("", "SELECT ma, ten, la_chu, goi FROM nguoi WHERE ma=?", ma))


def co_may(n: dict) -> bool:
    """Được chạy lệnh trên máy: là Chủ, và không phải đang vào từ ngoài (câu 83). `tu_xa` do `duong.ai` ghi vào lúc nhận lời gọi."""
    return bool(n["la_chu"]) and not n.get("tu_xa")


def dong_phien(chia: str) -> None:
    kho.ghi("", "DELETE FROM phien WHERE bam=?", hashlib.sha256((chia or "").encode()).hexdigest())


def bo_nao_cua(nguoi: str) -> list[dict]:
    """Bộ não người này vào được, theo thứ tự họ xếp. Đứng đầu là mặc định. rieng: trong đó chỉ có mình họ."""
    return [{**b, "rieng": b["rieng"] == 1} for b in kho.doc("", "SELECT b.ma, b.ten, (SELECT COUNT(*) FROM vai k WHERE k.bo_nao=b.ma) rieng FROM vai v JOIN bo_nao b ON b.ma=v.bo_nao WHERE v.nguoi=? AND b.xoa_luc='' ORDER BY v.thu, b.luc, b.rowid", nguoi)]


def doi_mat_khau(nguoi: str, cu: str, moi: str) -> None:
    if not dung_mat_khau(cu or "", kho.mot("", "SELECT mat_khau FROM nguoi WHERE ma=?", nguoi)["mat_khau"]):
        time.sleep(CHO_KHI_SAI)
        raise Loi("Mật khẩu cũ không đúng.", ma=403)
    kho.sua("", "nguoi", nguoi, mat_khau=bam_mat_khau(moi))


def doi_goi(nguoi: str, goi: str) -> str:
    """Zero gọi người này là gì. Trống là về mặc định."""
    goi = " ".join(unicodedata.normalize("NFC", goi).split())
    if len(goi) > 20 or not re.fullmatch(r"[^\W\d_]*( [^\W\d_]+)*", goi):
        raise Loi("Tên gọi chỉ gồm chữ, nhiều nhất 20 ký tự.", "Ví dụ: anh, chị, cô, sếp.")
    goi = xung_ho.chuan(goi, theo_ma(nguoi)["ten"])
    kho.sua("", "nguoi", nguoi, goi=goi)
    return goi


def danh_sach() -> list[dict]:
    return [{**n, "la_chu": bool(n["la_chu"]), "bo_nao": bo_nao_cua(n["ma"])}
            for n in kho.doc("", "SELECT ma, ten, la_chu, luc FROM nguoi ORDER BY luc, rowid")]


def xoa(ma: str) -> None:
    """Chỉ gỡ lối vào. Bộ não và tệp của người đó còn nguyên trên máy."""
    n = kho.mot("", "SELECT la_chu FROM nguoi WHERE ma=?", ma)
    if not n:
        raise Loi("Không có người này.", ma=404)
    if n["la_chu"]:
        raise Loi("Không xoá được Chủ.", ma=400)
    kho.ghi("", "DELETE FROM nguoi WHERE ma=?", ma)
