"""Hợp đồng cho ngăn (câu 219, 220). Chỉ khai: không có cách chạy ở ngăn nào trong tệp này.

Trước Phần 14 chỉ có một ngăn là `chung` (tài khoản chạy lõi). Hằng `NGAN` có sẵn mọi tên của bảng tài khoản
ở mục 3 trang Nền kỹ thuật, `NGAN_CHO` ghi mỗi loại lượt chạy ở ngăn nào khi đã có ngăn, để Phần 14 thêm cách
chạy ở `loi\\ngan_rieng\\` mà không sửa hợp đồng. Tên theo mẫu (ngăn của người thêm sau, ngăn trình duyệt của
một bộ não) theo luật đóng `ngan_cua`, `ngan_hop_le`: không có cách nào thêm tên vào hằng lúc chạy.
"""

import re
from dataclasses import dataclass
from types import MappingProxyType
from typing import TYPE_CHECKING, Protocol

from loi.hop_dong.chung import (BanGhi, Chu, Chu0, DungSai, GiaTri, Gio, Khoang, SoDau, TuChoi, VanTay, chon, ds1, ma,
                                ma_dung)

if TYPE_CHECKING:
    from loi.hop_dong.m1_nguoi import NguCanhNguoi

BAN = 1

NGAN_CHUNG = "chung"
NGAN = (NGAN_CHUNG, "zero-anh", "zero-nhi", "zero-cuong", "zero-codex", "zero-grok", "zero-gemini", "zero-lenh",
        "zero-api", "zero-web", "zero-cong")
MAU_NGAN = MappingProxyType({"nguoi": "zero-ng-", "web_bo_nao": "zero-web-"})
_BANG_CUA_MAU = {"nguoi": "nguoi", "web_bo_nao": "bo_nao"}
_TEN_THEO_MAU = re.compile(r"zero-(ng|web)-[0-9a-hjkmnp-tv-z]{10}")

LOAI_LUOT = ("claude_goi", "claude_api", "chatgpt_goi", "grok_goi", "gemini_goi", "lenh_may", "mcp_tu_viet",
             "bai_kiem_code", "mo_tep_la", "trinh_duyet", "trinh_duyet_bo_nao", "cong_khai", "bam_go")
# Hai dấu thay cho tên ngăn: lấy `goi.ngan` của tài khoản `chon_nguon` trả; lấy `ngan_cua("web_bo_nao", bo_nao)`.
THEO_GOI = "theo_goi"
THEO_BO_NAO = "theo_bo_nao"
# Loại lượt nào chạy ở ngăn nào khi đã có ngăn. Gói Claude của anh, Nhi, Cường ở zero-anh, zero-nhi, zero-cuong;
# gói ChatGPT, Grok, Gemini ở zero-codex, zero-grok, zero-gemini; người thêm sau ở `ngan_cua("nguoi", mã người)`.
# Model qua openrouter và tai_cho do lõi gọi HTTP, không mở tiến trình, nên không có loại lượt.
NGAN_CHO = MappingProxyType({
    "claude_goi": THEO_GOI, "chatgpt_goi": THEO_GOI, "grok_goi": THEO_GOI, "gemini_goi": THEO_GOI,
    "claude_api": "zero-api",
    "lenh_may": "zero-lenh", "mcp_tu_viet": "zero-lenh", "bai_kiem_code": "zero-lenh", "mo_tep_la": "zero-lenh",
    "trinh_duyet": "zero-web", "trinh_duyet_bo_nao": THEO_BO_NAO,
    "cong_khai": "zero-cong", "bam_go": NGAN_CHUNG})
# `chay` nhận `LenhMay` với hai loại lượt này, `LuotCoDinh` với mọi loại lượt còn lại.
LUOT_LENH_MAY = ("lenh_may", "bai_kiem_code")
# Kết quả tự thử ngăn của lần khởi động: đạt, không đạt, chưa có.
KET_QUA_TU_THU = ("dat", "khong_dat", "chua_co")
_MA_BAI = re.compile(r"T14\.[0-9]+")


def ngan_cua(kieu: str, ma_cua_no: str) -> str:
    """Tên ngăn theo mẫu: tiền tố của `MAU_NGAN` cộng 10 chữ cuối của ULID trong mã, viết thường. Dài nhiều nhất 19."""
    if kieu not in MAU_NGAN:
        raise TuChoi(f"ngan_cua: kiểu {kieu!r} không có trong {tuple(MAU_NGAN)}")
    if not ma_dung(ma_cua_no, _BANG_CUA_MAU[kieu]):
        raise TuChoi(f"ngan_cua: mã phải là {_BANG_CUA_MAU[kieu]}_ và 26 chữ ULID")
    return MAU_NGAN[kieu] + ma_cua_no[-10:].lower()


def ngan_hop_le(ten) -> bool:
    """Đúng khi tên nằm trong `NGAN`, hoặc đúng dạng `ngan_cua` sinh ra."""
    return type(ten) is str and (ten in NGAN or bool(_TEN_THEO_MAU.fullmatch(ten)))


def ngan_chay_duoc(ten, co_ngan) -> bool:
    """Tên ngăn có chạy được không. Sai khi `ngan_hop_le` sai; chưa có ngăn thì chỉ `chung`."""
    if not ngan_hop_le(ten):
        return False
    return ten == NGAN_CHUNG or co_ngan is True


@dataclass(frozen=True, kw_only=True)
class KetQuaBai(GiaTri):
    TEN = "KetQuaBai"

    ma_bai: Chu  # khớp T14\.[0-9]+
    ket_qua: chon("dat", "khong_dat")

    def luat(self):
        return [] if _MA_BAI.fullmatch(self.ma_bai) else ["ma_bai: phải là mã bài của Phần 14, dạng T14.<số>"]


@dataclass(frozen=True, kw_only=True)
class KiemNgan(BanGhi):
    """Dòng chứng nhận ngăn đã xong. Chỉ `dung\\kiem.py ngan` ghi (Phần 14)."""

    TEN = "kiem_ngan"
    CO_CHE = "M1"
    BAN = BAN
    KHO = "he_thong"

    luc: Gio
    van_tay_code: VanTay
    ket_qua_bai: ds1(KetQuaBai)
    phieu_0_2: DungSai  # đạt hay không
    doc_doi_chieu: DungSai  # sạch hay không
    ky: VanTay  # HMAC-SHA-256 bằng khoá của lõi


@dataclass(frozen=True, kw_only=True)
class LenhMay(GiaTri):
    """Lệnh cho loại lượt lenh_may, bai_kiem_code."""

    TEN = "LenhMay"

    dong_lenh: ds1(Chu)  # chương trình và từng tham số, không nối thành một chuỗi
    thu_muc: Chu  # thư mục việc
    gio_cho: Khoang
    ma_luot: ma("lan_goi")


@dataclass(frozen=True, kw_only=True)
class LuotCoDinh(GiaTri):
    """Mọi loại lượt khác: bên gọi không đưa dòng lệnh, đường dẫn chương trình hay biến môi trường.

    `loi\\ngan\\` tự dựng dòng lệnh cố định theo loại lượt, tự dựng môi trường từ trống, tự đặt khoá API rồi quên.
    Không kiểu nào của hợp đồng mang khoá hay biến môi trường.
    """

    TEN = "LuotCoDinh"

    ma_luot: Chu  # ma[lan_chay]; mo_tep_la, trinh_duyet, mcp_tu_viet: ma[lan_goi]; cong_khai: mã lần khởi động
    thu_muc_luot: Chu  # thư mục của lượt, đã có sẵn tệp cài đặt, tệp MCP, tệp lời nhắc
    gio_cho: Khoang


@dataclass(frozen=True, kw_only=True)
class KetQuaChay(GiaTri):
    TEN = "KetQuaChay"

    ma_thoat: SoDau
    ra: Chu0
    loi: Chu0
    het_gio: DungSai


class TuThuNgan(Protocol):
    """Kết quả lượt tự thử ngăn của lần khởi động này. Trước Phần 14 chưa có lượt tự thử."""

    def ket_qua(self) -> str:
        """Một giá trị trong KET_QUA_TU_THU."""
        ...


class GiaoDienNgan(Protocol):
    """Chỗ duy nhất mở tiến trình. Bản giả (lát 1.5) và bản thật (`loi\\ngan\\`) cùng theo."""

    def ngan_da_xong(self) -> bool:
        """Đúng khi có dòng `kiem_ngan` ký đúng, vân tay code khớp bản đang chạy, và lượt tự thử đạt.

        Không tham số, cài đặt, biến môi trường nào làm nó đúng. Trước Phần 14 luôn sai.
        """
        ...

    def chay(self, ngan: str, loai_luot: str, cho_ai: "NguCanhNguoi", lenh: LenhMay | LuotCoDinh) -> KetQuaChay:
        """Chạy một lượt ở một ngăn. `ngan` phải bằng ngăn `NGAN_CHO` chỉ ra; `lenh` là `LenhMay` với
        `LUOT_LENH_MAY`, là `LuotCoDinh` với loại lượt còn lại. Lượt là "của anh" khi `cho_ai.cap` là chu;
        tiến trình của hệ thống (cong_khai, bai_kiem_code do lõi tự mở) mang ngữ cảnh của người có la_chu.
        Khi `ngan_da_xong()` sai: lượt của anh chạy ở `chung`; lượt khác TuChoi, không bao giờ chạy tạm.
        """
        ...


KIEU = (KiemNgan, KetQuaBai, LenhMay, LuotCoDinh, KetQuaChay)
