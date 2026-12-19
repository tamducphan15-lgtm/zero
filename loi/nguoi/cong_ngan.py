"""Cổng một ngăn (câu 219, 220): `ngan_da_xong()` của Sổ người. Ở lát 1.9 hàm này LUÔN sai.

Hàm đúng khi đủ cả ba điều: kho hệ thống có dòng `kiem_ngan` mới nhất ký đúng bằng khoá của lõi và nội dung nói đã đạt;
vân tay code trong dòng khớp code đang chạy; và lượt tự thử ngăn của lần khởi động này đạt. Hôm nay hai nguồn còn
thiếu nằm cứng trong tệp này:

- `_khoa_cua_loi()` trả trống: phần giữ chìa của kho khoá chưa có, nên lõi chưa có khoá để kiểm chữ ký.
- `_tu_thu_cua_lan_khoi_dong()` trả bản "chưa có": lượt tự thử ngăn thật là việc của Phần 14.

Không có tham số, cờ, biến của hệ điều hành hay tệp cài đặt nào được đọc ở đây. Phần 14 thay hai hàm trên bằng bản
thật; chỗ gọi không đổi. Tệp này không ghi `kiem_ngan`: chỉ lệnh kiểm ngăn của Phần 14 ghi.

`xet_kiem_ngan` là phần thuần của phép xét, để bài chứng minh từng nhánh bằng dữ liệu bịa: thiếu khoá, ký sai, vân tay
code lệch, thiếu lượt tự thử đạt, dòng hỏng đều ra sai. Lỗi nào trong lúc xét cũng ra sai, không bao giờ ra đúng.
"""

import hashlib
import hmac
import json
from pathlib import Path

from loi.hop_dong.chung import TuChoi, nhan, xuat
from loi.hop_dong.ngan import KiemNgan
from loi.kho.mo import Kho

_COT = ("ma", "luc_tao", "ban", "luc", "van_tay_code", "ket_qua_bai", "phieu_0_2", "doc_doi_chieu", "ky")
KHOA_NGAN_NHAT = 32  # byte


class TuThuChuaCo:
    """Bản của `TuThuNgan` trước Phần 14: chưa có lượt tự thử ngăn nào."""

    def ket_qua(self) -> str:
        return "chua_co"


def _khoa_cua_loi() -> bytes | None:
    """Khoá của lõi để kiểm chữ ký `kiem_ngan`. Lát 1.9: chưa có nguồn khoá, luôn trống."""
    return None


def _tu_thu_cua_lan_khoi_dong():
    """`TuThuNgan` của lần khởi động này. Trước Phần 14: bản chưa có."""
    return TuThuChuaCo()


def chu_ky_kiem_ngan(dong: KiemNgan, khoa: bytes) -> str:
    """HMAC-SHA-256 của mọi ô trong dòng trừ `ky`, viết thành JSON có khoá xếp thứ tự."""
    tho = xuat(dong)
    tho.pop("ky")
    chu = json.dumps(tho, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hmac.new(khoa, chu.encode("utf-8"), hashlib.sha256).hexdigest()


def van_tay_code_dang_chay() -> str:
    """Vân tay của code lõi đang chạy: SHA-256 trên tên và nội dung mọi tệp `.py` dưới thư mục `loi`."""
    goc = Path(__file__).resolve().parents[1]
    bam = hashlib.sha256()
    for tep in sorted(goc.rglob("*.py"), key=lambda p: p.relative_to(goc).as_posix()):
        bam.update(tep.relative_to(goc).as_posix().encode("utf-8") + b"\0" + tep.read_bytes() + b"\0")
    return bam.hexdigest()


def xet_kiem_ngan(dong_tho, khoa, van_tay_dang_chay, ket_qua_tu_thu) -> bool:
    """Đúng chỉ khi: dòng đúng hợp đồng, ký đúng bằng `khoa`, nội dung nói đã đạt, vân tay code khớp bản đang chạy,
    và lượt tự thử của lần khởi động này đạt."""
    try:
        if type(khoa) is not bytes or len(khoa) < KHOA_NGAN_NHAT or not isinstance(dong_tho, dict):
            return False
        dong = nhan(KiemNgan, dong_tho)
        if not hmac.compare_digest(dong.ky.encode("utf-8"), chu_ky_kiem_ngan(dong, khoa).encode("utf-8")):
            return False
        if type(van_tay_dang_chay) is not str or not hmac.compare_digest(
                dong.van_tay_code.encode("utf-8"), van_tay_dang_chay.encode("utf-8")):
            return False
        if dong.phieu_0_2 is not True or dong.doc_doi_chieu is not True:
            return False
        if not all(bai.ket_qua == "dat" for bai in dong.ket_qua_bai):
            return False
        return type(ket_qua_tu_thu) is str and ket_qua_tu_thu == "dat"
    except Exception:  # lỗi nào khi xét cũng là chưa xong
        return False


class CongNgan:
    """Cổng một ngăn trên một kho hệ thống đã mở."""

    __slots__ = ("_kho",)

    def __init__(self, kho):
        if type(kho) is not Kho or kho.loai != "he_thong":
            raise TuChoi("cổng một ngăn: cần kho hệ thống đã mở")
        self._kho = kho

    def ngan_da_xong(self) -> bool:
        try:
            ket_qua = _tu_thu_cua_lan_khoi_dong().ket_qua()
            khoa = _khoa_cua_loi()
            hang = self._kho.nd.execute(
                f"SELECT {', '.join(_COT)} FROM kiem_ngan ORDER BY luc DESC, rowid DESC LIMIT 1").fetchone()
            if hang is None or khoa is None:
                return False
            tho = dict(zip(_COT, hang))
            for o in ("phieu_0_2", "doc_doi_chieu"):
                tho[o] = {0: False, 1: True}.get(tho[o], tho[o])
            tho["ket_qua_bai"] = json.loads(tho["ket_qua_bai"])
            return xet_kiem_ngan(tho, khoa, van_tay_code_dang_chay(), ket_qua) is True
        except Exception:  # mất bảng, dòng hỏng, đọc không được: chưa xong
            return False
