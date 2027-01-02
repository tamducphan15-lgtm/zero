"""Tệp đã đọc ở câu trước mà sau đó bị sửa: báo cho model ở câu này, để nó không trả lời theo số cũ còn nằm trong hội thoại."""

import asyncio
import re
from datetime import datetime
from pathlib import Path

from .. import kho

# Dấu của tệp lúc trả lời, theo từng cuộc
BANG = ["CREATE TABLE tep_da_doc(hoi_thoai TEXT NOT NULL, duong TEXT NOT NULL, dau TEXT NOT NULL, PRIMARY KEY(hoi_thoai, duong))"]
_THAM_SO = ("tep", "file_path", "notebook_path", "path", "duong")
# Dòng khớp của công cụ tìm chữ: `đường/dẫn.csv:12: ...`. Rồi tên tệp trong lệnh máy
_DONG_KHOP = re.compile(r"^((?:[A-Za-z]:)?[^:\n]+?\.\w{2,5})(?:[:-]\d+[:-]|$)", re.M)
_TRONG_LENH = re.compile(r"[^\s\"'|;&<>()=]+\.\w{2,5}\b|(?<=\")[^\"|;&<>]+\.\w{2,5}(?=\")|(?<=')[^'|;&<>]+\.\w{2,5}(?=')")


def _tep_cua(b: dict) -> list[str]:
    """Các tệp mà một bước đã đọc hay nhắc tới."""
    ts, kq = b.get("tham_so") or {}, str(b.get("ket_qua") or "")
    ra = [str(ts[k]) for k in _THAM_SO if ts.get(k)]
    if b["ten"] == "Bash":
        ra += _TRONG_LENH.findall(str(ts.get("command") or ""))
    if b["ten"] in ("mcp__zero__search_files", "Grep"):
        ra += _DONG_KHOP.findall(kq)
    return ra


def _dau(bo_nao: str, ten: str) -> tuple[str, str] | None:
    """(đường dẫn, dấu của nội dung đang có): giờ sửa tới phần tỷ giây và cỡ. Không phải tệp thì trống. Tệp của trợ lý thì đường dẫn tính từ thư mục của nó, để thư mục đổi tên hay dời đi vẫn còn đúng."""
    try:
        goc = kho.thu_muc_tep(bo_nao)
        p = kho.that(goc / Path(ten))
        st = p.stat()
        return (
            (p.relative_to(goc).as_posix() if p.is_relative_to(goc) else str(p), f"{st.st_mtime_ns:x}-{st.st_size:x}")
            if p.is_file()
            else None
        )
    except (OSError, ValueError):
        return None


def _nho(l) -> None:
    """Dấu của mọi tệp lượt này đã đụng tới, chụp lúc viết xong: chính Zero sửa thì đã nằm trong dấu này."""
    thay = dict(
        d
        for b in l.buoc.values()
        for ten in _tep_cua({**b, "ket_qua": l.du.get(b["ma"]) or b.get("ket_qua")})
        if (d := _dau(l.bo_nao, ten))
    )
    for duong, dau in thay.items():
        kho.ghi(l.bo_nao, "INSERT OR REPLACE INTO tep_da_doc(hoi_thoai, duong, dau) VALUES(?,?,?)", l.hoi_thoai, duong, dau)


async def truoc_giao(l) -> None:
    if l.hoi_thoai and l.buoc:
        await asyncio.to_thread(_nho, l)


def da_doi(bo_nao: str, hoi_thoai: str) -> list[tuple[str, datetime]]:
    """(tệp, giờ sửa) của những tệp Zero đã đọc trong cuộc này mà nay nội dung đã khác lúc trả lời."""
    ra = []
    for h in kho.doc(bo_nao, "SELECT duong, dau FROM tep_da_doc WHERE hoi_thoai=? ORDER BY rowid DESC LIMIT 200", hoi_thoai):
        if (nay := _dau(bo_nao, h["duong"])) and nay[1] != h["dau"]:
            ra.append((nay[0], datetime.fromtimestamp(int(nay[1].split("-")[0], 16) / 1e9)))
    return ra


def kem_cau(l) -> str:
    ds = da_doi(l.bo_nao, l.hoi_thoai) if l.hoi_thoai else []
    if not ds:
        return ""
    return (
        "[Tệp đã bị sửa SAU lần Zero đọc ở các câu trước trong cuộc này: "
        + "; ".join(f"{t} (sửa lúc {luc:%H:%M %d/%m/%Y})" for t, luc in ds[:12])
        + (f"; và {len(ds) - 12} tệp khác" if len(ds) > 12 else "")
        + ". Số liệu lấy từ các tệp này ở những câu trước đã cũ. Câu này có dùng tới thì đọc lại tệp rồi mới trả lời, và nói rõ số nào đã khác lần trước.]\n"
    )
