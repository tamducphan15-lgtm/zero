"""Mọi thứ của Zero nằm trong một thư mục (`may.goc_zero`): ngoài cùng là tài liệu từng trợ lý, phần của máy trong `he-thong`. Tệp này giữ đồ của các công cụ đi kèm ở trong đó, và kể những gì buộc phải nằm ngoài. Gỡ Zero ở `go_zero`.

`<dữ liệu>/cong-cu` giữ Python và uv bộ cài tải về, chỗ lưu riêng của Claude Code, đồ npm và uv tải cho ứng dụng đã nối. Không vào bản sao lưu: tải lại, đăng nhập lại là có."""

import json
import os
import sys
import time
from contextlib import suppress
from pathlib import Path

from . import cach_ly, cai_dat, cho_de, kho, may

DOC_TRUOC = "DOC-TRUOC.txt"
GIU_TAM = 3 * 86400  # giây: tệp tạm cũ hơn thì dọn
LOI_DOC = """Mọi thứ của Zero trên máy này nằm trong thư mục này.

CỦA BẠN: mỗi trợ lý một thư mục mang đúng tên. Cứ mở, thêm, sửa, bớt tài liệu trong đó.

CỦA MÁY: thư mục he-thong. Đừng sửa, đổi tên hay xoá gì trong đó.
  he-thong\\ma        phần mềm Zero
  he-thong\\du-lieu   cuộc trò chuyện, sổ đã gửi, ứng dụng đã nối, bản sao lưu
  he-thong\\tam       tệp tạm

Mở Zero: bấm biểu tượng Zero. Mất biểu tượng thì mở he-thong\\ma, bấm đúp Zero.cmd.
Dời Zero sang chỗ khác: mở Zero, vào trang Máy này.
Thôi dùng Zero: vào trang Máy này bấm Tắt Zero, rồi xoá thư mục he-thong. Tài liệu của bạn nằm ngoài nên vẫn còn.
"""


# ---------- đồ của các công cụ đi kèm ----------
def _cong_cu() -> Path | None:
    """Trống là Zero cài kiểu cũ, hay mở để thử với thư mục dữ liệu khác: công cụ dùng chỗ lưu quen của máy."""
    return kho.goc / "cong-cu" if may.goc_zero() and kho.goc == Path(may.cho_du_lieu_quen()).resolve() else None


def _dau_rieng(cc: Path) -> Path:
    return cc / "claude" / "zero-dung-rieng.txt"


def claude_rieng() -> bool:
    return bool(cc := _cong_cu()) and _dau_rieng(cc).is_file()


def bien_cong_cu() -> dict[str, str]:
    """Biến môi trường để Claude Code, npm, uv ghi vào trong Zero. Máy đã đặt sẵn chỗ lưu cho Claude Code thì theo máy."""
    if not (cc := _cong_cu()):
        return {}
    ra = {"npm_config_cache": str(cc / "npm"), "UV_CACHE_DIR": str(cc / "uv")}
    return ra | bien_dang_nhap() if claude_rieng() else ra


def bien_dang_nhap() -> dict[str, str]:
    """Đăng nhập Claude từ trang của Zero thì vào thẳng chỗ lưu riêng, `.claude` của người dùng để yên."""
    return {"CLAUDE_CONFIG_DIR": str(cc / "claude")} if (cc := _cong_cu()) and "CLAUDE_CONFIG_DIR" not in os.environ else {}


def dung_claude_rieng() -> None:
    """Từ giờ Claude Code của Zero dùng chỗ lưu riêng. Gọi lúc cài mới, hay khi vừa đăng nhập xong ở chỗ đó."""
    if (cc := _cong_cu()) and bien_dang_nhap():
        (cc / "claude").mkdir(parents=True, exist_ok=True)
        _dau_rieng(cc).write_text("Zero giữ đăng nhập và các phiên Claude Code của mình ở đây.\n", "utf-8")


# ---------- giữ cho gọn ----------
def giu_gon() -> None:
    """Mỗi lần mở Zero: tờ giải thích ở ngoài cùng còn đúng, tệp tạm cũ dọn đi."""
    if not (goc := may.goc_zero()) or not _cong_cu():
        return
    chu = LOI_DOC if may.WIN else LOI_DOC.replace("\\", "/").replace("Zero.cmd", may.TEP_MO)
    if not (p := goc / DOC_TRUOC).is_file() or p.read_text("utf-8-sig", "replace") != chu:
        p.write_text(chu, "utf-8-sig", newline="\r\n" if may.WIN else "\n")
    with suppress(OSError):
        for x in (goc / may.HE_THONG / "tam").iterdir():
            if time.time() - x.lstat().st_mtime > GIU_TAM:
                cho_de.xoa_cay(x) if x.is_dir() and not may.la_loi_noi(x) else x.unlink()


# ---------- những gì nằm ngoài ----------
def tai_lieu() -> list[tuple[Path, Path]]:
    """(thư mục trợ lý trong dữ liệu, thư mục tài liệu người dùng thấy) của mọi trợ lý, kể cả đang ở thùng rác."""
    return [(p, that) for p in sorted((kho.goc / "tro-ly").glob("*")) if (that := cho_de.thu_muc_that(p))]


def _vung_cach_ly() -> list[Path]:
    goi = Path(os.environ.get("LOCALAPPDATA", "")) / "Packages"
    return (
        [
            p
            for nha in (kho.goc / "tro-ly").glob("*")
            if (p := goi / cach_ly.ten_vung(cho_de.thu_muc_that(nha) or nha / "cong-viec")).is_dir()
        ]
        if may.WIN
        else []
    )


def ban_cai() -> bool:
    """Đúng là bản cài cho người dùng, không phải kho mã đang viết hay Zero mở để thử. Chỉ bản này mới có nút dời, nút gỡ."""
    return may.MA.name == "ma" and kho.goc == Path(may.cho_du_lieu_quen()).resolve()


def ngoai_le() -> list[dict]:
    """[{ten, vi_sao, duong: [...], go}] mọi thứ liên quan tới Zero mà nằm ngoài thư mục Zero. `go`: nút Gỡ Zero có dọn không."""
    goc, nha = may.goc_zero(), Path.home()
    trong = [goc] if goc else [may.MA, kho.goc]
    ngoai = lambda p: not any(Path(p).is_relative_to(t) for t in trong)  # noqa: E731
    sao = kho.mot("", "SELECT gia FROM sl_dat WHERE ten='ngoai'")
    claude = [
        p
        for p in (
            nha / ".local/bin" / ("claude.exe" if may.WIN else "claude"),
            nha / ".local/share/claude",
            Path(os.environ.get("LOCALAPPDATA", nha / "Library/Caches")) / "claude-cli-nodejs",
        )
        if p.exists()
    ]
    uv, python = os.environ.get("UV"), sys.base_prefix
    ds = [
        ("Biểu tượng Zero", "Để ở nơi máy tìm biểu tượng", cai_dat.bieu_tuong(may.MA), True),
        (f"Tự mở cùng {may.TEN}", "Máy đòi để ở đó", [may.tep_mo_cung()] if may.tep_mo_cung().exists() else [], True),
        ("Vùng chạy mã khoá kín", "Windows giữ chỗ cho mã trợ lý viết ra, để mã đó không đọc được gì khác", _vung_cach_ly(), True),
        ("Tài liệu trợ lý để ở chỗ khác", "Nơi bạn đã chọn", [that for _, that in tai_lieu() if ngoai(that)], True),
        ("Bản sao lưu ra ngoài", "Nơi bạn đã chọn, để máy hỏng vẫn còn", [Path(json.loads(sao["gia"])["thu_muc"])] if sao else [], False),
        ("Chương trình Claude Code", "Chương trình và nhật ký tạm ở chỗ của hãng, việc khác cũng dùng được", claude, False),
        (
            "Đăng nhập và phiên của Claude Code",
            "Zero đang dùng chung với Claude Code trên máy",
            [] if claude_rieng() else [Path(os.environ.get("CLAUDE_CONFIG_DIR") or nha / ".claude")],
            False,
        ),
        ("ChatGPT qua Codex", "Đăng nhập chung với Codex trên máy", [p for p in [nha / ".codex"] if p.is_dir()], False),
        ("Python và uv của máy", "Có sẵn từ trước, chương trình khác cũng dùng", [Path(p) for p in (python, uv) if p and ngoai(p)], False),
    ]
    return [{"ten": t, "vi_sao": v, "duong": [str(p) for p in d], "go": g} for t, v, d, g in ds if d]
