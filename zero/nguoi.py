"""Người dùng, mật khẩu, phiên đăng nhập, trợ lý của từng người."""

import base64
import contextlib
import hashlib
import hmac
import re
import secrets
import sqlite3
import time
import unicodedata

from . import kho, may, xung_ho
from .loi import Loi

HAN_PHIEN = 90 * 86400
CHO_KHI_SAI = 1.0
SAI_TOI_DA, KHOA_SAI = 8, 300  # sai chừng này lần liền thì nghỉ chừng này giây
_sai: dict[str, list[float]] = {}  # tên gõ vào -> các lúc sai
_ma_quen: dict[str, tuple[str, float]] = {}  # người -> (mã đặt lại, hết hạn)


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


def _ten_sach(ten: str) -> str:
    ten = " ".join(unicodedata.normalize("NFC", ten or "").split())
    if not ten:
        raise Loi("Chưa có tên.", ma=400)
    if len(ten) > 60:
        raise Loi("Tên dài quá, nhiều nhất 60 ký tự.")
    return ten


def _tron(ten: str) -> str:
    """Tên đăng nhập bỏ hết dấu, khoảng trắng và hoa thường."""
    return re.sub(r"[^a-z0-9]+", "", kho.bo_dau(ten or ""))


def _dang_nhap_moi(dang_nhap: str, ten: str) -> str:
    """Tên đăng nhập cho người sắp lập. Không đặt thì lấy từ tên, bỏ dấu viết liền."""
    dn = (dang_nhap or "").strip() or _tron(ten)
    if not re.fullmatch(r"[A-Za-z0-9._-]{1,60}", dn) or not _tron(dn):
        raise Loi("Tên đăng nhập viết liền, không dấu, chỉ gồm chữ và số.", "Ví dụ: hung, lan2.")
    if any(_tron(n["dang_nhap"]) == _tron(dn) for n in kho.doc("", "SELECT dang_nhap FROM nguoi")):
        raise Loi(f"Đã có người dùng tên đăng nhập {dn}.", "Thêm họ hoặc số vào sau, ví dụ " + dn + "2.", 409)
    return dn


def tao(ten: str, mat_khau: str, ten_bo_nao: str, la_chu: bool, dang_nhap: str = "") -> dict:
    from .mang import thu_muc  # nó cần tệp này

    if la_chu and not chua_co_ai():
        raise Loi("Máy này đã có Chủ rồi, hãy đăng nhập.", ma=409)
    ten = _ten_sach(ten)
    dang_nhap = _dang_nhap_moi(dang_nhap, ten)
    ma, bo_nao, luc, bam = kho.ma_moi(), kho.ma_moi(), kho.bay_gio(), bam_mat_khau(mat_khau)
    try:
        with kho.mo() as con:
            con.execute("BEGIN IMMEDIATE")
            if la_chu and con.execute("SELECT 1 FROM nguoi LIMIT 1").fetchone():
                raise Loi("Máy này đã có Chủ rồi, hãy đăng nhập.", ma=409)
            con.execute(
                "INSERT INTO nguoi(ma, ten, dang_nhap, mat_khau, la_chu, luc) VALUES(?,?,?,?,?,?)",
                (ma, ten, dang_nhap, bam, int(la_chu), luc),
            )
            con.execute("INSERT INTO bo_nao(ma, ten, luc) VALUES(?,?,?)", (bo_nao, (ten_bo_nao or "").strip() or "Của tôi", luc))
            con.execute("INSERT INTO vai(nguoi, bo_nao, vai) VALUES(?,?,'quan_ly')", (ma, bo_nao))
    except sqlite3.IntegrityError:
        raise Loi(f"Đã có người tên {ten}.", "Thêm họ hay biệt danh để phân biệt.", 409) from None
    with contextlib.suppress(Loi):  # đã vào nhật ký. Người thì đã lập xong, lần dùng đầu tiên dựng lại và nói rõ nếu vẫn hỏng
        thu_muc.chuyen(bo_nao, moi=True)
    return theo_ma(ma)


def la_quan_ly(bo_nao: str, n: dict) -> bool:
    return bool(n["la_chu"] or kho.mot("", "SELECT 1 FROM vai WHERE nguoi=? AND bo_nao=? AND vai='quan_ly'", n["ma"], bo_nao))


def _theo_ten(ten: str) -> list[dict]:
    """Người có tên đăng nhập này. Gõ đúng từng chữ thì đúng người đó, không thì so không kể hoa thường, rồi không kể dấu và khoảng trắng."""
    ds, ten = kho.doc("", "SELECT * FROM nguoi"), unicodedata.normalize("NFC", ten or "").strip()
    return next(
        (co for so in (str, str.casefold, kho.bo_dau, _tron) if (co := [n for n in ds if so(ten) and so(n["dang_nhap"]) == so(ten)])), []
    )


def _ten_khoa(ten: str, tu_ngoai: bool) -> str:
    """Đếm riêng người ở ngoài và người ngồi ở máy, để người lạ gõ sai mãi cũng không khoá được Chủ trên máy của họ."""
    return ("ngoài " if tu_ngoai else "") + (_tron(ten) or kho.bo_dau(ten or "").strip())


def _dem_sai(khoa: str) -> None:
    _sai[khoa] = [t for t in _sai.get(khoa, []) if t > time.monotonic() - KHOA_SAI] + [time.monotonic()]
    time.sleep(CHO_KHI_SAI)


def _dang_khoa(khoa: str) -> None:
    if len([t for t in _sai.get(khoa, []) if t > time.monotonic() - KHOA_SAI]) >= SAI_TOI_DA:
        raise Loi(
            "Sai nhiều lần liền nên Zero tạm khoá chỗ này năm phút.",
            "Đợi rồi thử lại. Quên mật khẩu thì đặt lại trên chính máy chạy Zero.",
            429,
        )


def dang_nhap(ten: str, mat_khau: str, tu_ngoai: bool = False) -> dict:
    khoa = _ten_khoa(ten, tu_ngoai)
    _dang_khoa(khoa)
    co = _theo_ten(ten)
    if len(co) > 1:
        raise Loi("Có mấy tên đăng nhập giống nhau, chỉ khác dấu.", "Gõ tên đủ dấu, đúng chữ hoa chữ thường.", 403)
    n = co[0] if co else None
    if not n or not dung_mat_khau(mat_khau or "", n["mat_khau"]):
        _dem_sai(khoa)
        raise Loi("Sai tên hoặc mật khẩu.", "Tên ở đây là tên đăng nhập đặt lúc tạo tài khoản, gõ không dấu cũng được.", 403)
    return n


def mo_phien(nguoi: str) -> str:
    chia = secrets.token_urlsafe(32)
    kho.ghi("", "DELETE FROM phien WHERE het_han<?", time.time())
    kho.them("", "phien", bam=hashlib.sha256(chia.encode()).hexdigest(), nguoi=nguoi, het_han=time.time() + HAN_PHIEN)
    return chia


def _goi_dung(n: dict | None) -> dict | None:
    return n and {**n, "goi": xung_ho.chuan(n["goi"], n["ten"])}  # cách gọi đã lưu từ trước có thể còn viết hoa


def theo_phien(chia: str) -> dict | None:
    return _goi_dung(
        kho.mot(
            "",
            "SELECT n.ma, n.ten, n.la_chu, n.goi, n.dang_nhap, n.hoi_ten FROM phien p JOIN nguoi n ON n.ma=p.nguoi WHERE p.bam=? AND p.het_han>?",
            hashlib.sha256((chia or "").encode()).hexdigest(),
            time.time(),
        )
    )


def theo_ma(ma: str) -> dict | None:
    return _goi_dung(kho.mot("", "SELECT ma, ten, la_chu, goi, dang_nhap, hoi_ten FROM nguoi WHERE ma=?", ma))


def co_may(n: dict) -> bool:
    """Được chạy lệnh trên máy: là Chủ, và không phải đang vào từ ngoài (câu 83). `tu_xa` do `duong.ai` ghi vào lúc nhận lời gọi."""
    return bool(n["la_chu"]) and not n.get("tu_xa")


def dong_phien(chia: str) -> None:
    kho.ghi("", "DELETE FROM phien WHERE bam=?", hashlib.sha256((chia or "").encode()).hexdigest())


def bo_nao_cua(nguoi: str) -> list[dict]:
    """Trợ lý người này vào được, theo thứ tự họ xếp. Đứng đầu là mặc định. rieng: trong đó chỉ có mình họ."""
    return [
        {**b, "rieng": b["rieng"] == 1}
        for b in kho.doc(
            "",
            "SELECT b.ma, b.ten, b.loai, b.hinh, b.mau, (SELECT COUNT(*) FROM vai k WHERE k.bo_nao=b.ma) rieng FROM vai v JOIN bo_nao b ON b.ma=v.bo_nao WHERE v.nguoi=? AND b.xoa_luc='' ORDER BY v.thu, b.luc, b.rowid",
            nguoi,
        )
    ]


def doi_mat_khau(nguoi: str, cu: str, moi: str, giu: str = "") -> None:
    """Đổi xong thì mọi thiết bị khác phải đăng nhập lại, trừ chỗ vừa đổi (`giu`)."""
    if not dung_mat_khau(cu or "", kho.mot("", "SELECT mat_khau FROM nguoi WHERE ma=?", nguoi)["mat_khau"]):
        time.sleep(CHO_KHI_SAI)
        raise Loi("Mật khẩu cũ không đúng.", ma=403)
    kho.sua("", "nguoi", nguoi, mat_khau=bam_mat_khau(moi))
    kho.ghi("", "DELETE FROM phien WHERE nguoi=? AND bam<>?", nguoi, hashlib.sha256(giu.encode()).hexdigest())


def quen(ten: str) -> None:
    """Hiện mã sáu số trên màn hình của máy chạy Zero. Ai mở được máy đó thì vốn đã mở được mọi dữ liệu nằm trên nó."""
    co = _theo_ten(ten)
    if len(co) != 1:
        raise Loi("Không có tên đăng nhập này.", "Gõ đúng tên đăng nhập lúc tạo tài khoản, đủ dấu.", 404)
    ma = f"{secrets.randbelow(10**6):06d}"
    _ma_quen[co[0]["ma"]] = (ma, time.monotonic() + 600)
    may.hien_chu(
        f"Mã đặt lại mật khẩu Zero cho {co[0]['ten']}: {ma}\n\nGõ mã này vào trang Zero trong 10 phút. Không phải bạn bấm Quên mật khẩu thì đóng cửa sổ này lại."
    )


def dat_lai(ten: str, ma_so: str, moi: str) -> dict:
    co = _theo_ten(ten)
    n = co[0] if len(co) == 1 else None
    khoa = "quen " + (n["ma"] if n else "")
    _dang_khoa(khoa)
    ma, han = _ma_quen.get(n["ma"], ("", 0)) if n else ("", 0)
    if not ma or time.monotonic() > han or not hmac.compare_digest(ma, re.sub(r"\D", "", ma_so)):
        _dem_sai(khoa)
        raise Loi("Mã không đúng hoặc đã hết hạn.", "Bấm Quên mật khẩu để lấy mã mới.", 403)
    kho.sua("", "nguoi", n["ma"], mat_khau=bam_mat_khau(moi))
    _ma_quen.pop(n["ma"], None)
    _sai.pop(_ten_khoa(ten, False), None)
    kho.ghi("", "DELETE FROM phien WHERE nguoi=?", n["ma"])
    return theo_ma(n["ma"])


def doi_goi(nguoi: str, goi: str) -> str:
    """Zero gọi người này là gì. Trống là về mặc định."""
    goi = " ".join(unicodedata.normalize("NFC", goi).split())
    if len(goi) > 20 or not re.fullmatch(r"[^\W\d_]*( [^\W\d_]+)*", goi):
        raise Loi("Tên gọi chỉ gồm chữ, nhiều nhất 20 ký tự.", "Ví dụ: anh, chị, cô, sếp.")
    goi = xung_ho.chuan(goi, theo_ma(nguoi)["ten"])
    kho.sua("", "nguoi", nguoi, goi=goi)
    return goi


def doi_ten(ma: str, ten: str) -> str:
    """Đổi tên hiện trên trang và tên Zero gọi. Tên đăng nhập giữ nguyên."""
    from .mang import thu_muc  # nó cần tệp này

    ten, n = _ten_sach(ten), theo_ma(ma)
    goi = n["goi"]
    if goi and goi.lower() not in xung_ho.TIENG:  # từng chọn gọi bằng tên cũ, như "hung" hay "anh hung"
        goi = re.sub(rf"(?i)(?<!\S){re.escape(n['ten'])}$", lambda _: ten, goi)
    try:
        kho.sua("", "nguoi", ma, ten=ten, goi=goi, hoi_ten=0)
    except sqlite3.IntegrityError:
        raise Loi(f"Đã có người tên {ten}.", "Thêm họ hay biệt danh để phân biệt.", 409) from None
    if ten != n["ten"]:
        for b in bo_nao_cua(ma):
            if thu_muc.cua_bo_nao(b["ma"]) and thu_muc.ten_nguoi(b["ma"]) == ten:  # tên nằm trong lời dặn của trợ lý
                with contextlib.suppress(Loi):  # đã vào nhật ký, lần mở Zero sau ghi lại
                    thu_muc.dung(b["ma"])
    return ten


def danh_sach() -> list[dict]:
    return [
        {**n, "la_chu": bool(n["la_chu"]), "bo_nao": bo_nao_cua(n["ma"])}
        for n in kho.doc("", "SELECT ma, ten, dang_nhap, la_chu, luc FROM nguoi ORDER BY luc, rowid")
    ]


def xoa(ma: str) -> None:
    """Chỉ gỡ lối vào. Trợ lý và tệp của người đó còn nguyên trên máy."""
    n = kho.mot("", "SELECT la_chu FROM nguoi WHERE ma=?", ma)
    if not n:
        raise Loi("Không có người này.", ma=404)
    if n["la_chu"]:
        raise Loi("Không xoá được Chủ.", ma=400)
    kho.ghi("", "DELETE FROM nguoi WHERE ma=?", ma)
