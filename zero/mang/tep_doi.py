"""Tệp đã đọc ở câu trước mà sau đó bị sửa: báo cho model ở câu này, để nó không trả lời theo số cũ còn nằm trong hội thoại."""
import asyncio
import re
from datetime import datetime
from pathlib import Path

from .. import kho
from ..ghi_chu import tim_trang

# Dấu của tệp lúc trả lời, theo từng cuộc
BANG = ["CREATE TABLE tep_da_doc(hoi_thoai TEXT NOT NULL, duong TEXT NOT NULL, dau TEXT NOT NULL, PRIMARY KEY(hoi_thoai, duong))"]
_THAM_SO = ("tep", "file_path", "notebook_path", "path", "duong")
# Đầu mỗi đoạn của tim_trong_tep, tên trang của tim_wiki, dòng khớp của Grep, tên tệp trong lệnh máy
_TRONG_KQ = {"mcp__zero__tim_trong_tep": r"^\[([^\]\n]+?)(?:, trang \d+)?, sửa ", "Grep": r"^((?:[A-Za-z]:)?[^:\n]+?\.\w{2,5})(?:[:-]\d+[:-]|$)"}
_TRONG_LENH = re.compile(r"[^\s\"'|;&<>()=]+\.\w{2,5}\b|(?<=\")[^\"|;&<>]+\.\w{2,5}(?=\")|(?<=')[^'|;&<>]+\.\w{2,5}(?=')")


def _tep_cua(bo_nao: str, b: dict) -> list[str]:
    """Các tệp mà một bước đã đọc hay nhắc tới."""
    ts, kq = b.get("tham_so") or {}, str(b.get("ket_qua") or "")
    ra = [str(ts[k]) for k in _THAM_SO if ts.get(k)]
    if b["ten"] == "Bash":
        ra += _TRONG_LENH.findall(str(ts.get("command") or ""))
    if mau := _TRONG_KQ.get(b["ten"]):
        ra += re.findall(mau, kq, re.M)
    if b["ten"] == "mcp__zero__tim_wiki":
        ra += [t["duong"] for ten in re.findall(r"^\[\[([^\]]+)\]\] \(sửa ", kq, re.M) if (t := tim_trang(bo_nao, ten))]
    return ra


def _dau(bo_nao: str, ten: str) -> tuple[str, str] | None:
    """(đường dẫn thật, dấu của nội dung đang có): giờ sửa tới phần tỷ giây và cỡ. Không phải tệp thì trống."""
    try:
        p = kho.that(kho.thu_muc_tep(bo_nao) / Path(ten))
        st = p.stat()
        return (str(p), f"{st.st_mtime_ns:x}-{st.st_size:x}") if p.is_file() else None
    except (OSError, ValueError):
        return None


def _nho(l) -> None:
    """Dấu của mọi tệp lượt này đã đụng tới, chụp lúc viết xong: chính Zero sửa thì đã nằm trong dấu này."""
    thay = dict(d for b in l.buoc.values() for ten in _tep_cua(l.bo_nao, {**b, "ket_qua": l.du.get(b["ma"]) or b.get("ket_qua")}) if (d := _dau(l.bo_nao, ten)))
    for duong, dau in thay.items():
        kho.ghi(l.bo_nao, "INSERT OR REPLACE INTO tep_da_doc(hoi_thoai, duong, dau) VALUES(?,?,?)", l.hoi_thoai, duong, dau)


async def truoc_giao(l) -> None:
    if l.hoi_thoai and l.buoc:
        await asyncio.to_thread(_nho, l)


def da_doi(bo_nao: str, hoi_thoai: str) -> list[tuple[str, datetime]]:
    """(tệp, giờ sửa) của những tệp Zero đã đọc trong cuộc này mà nay nội dung đã khác lúc trả lời."""
    goc, ra = kho.thu_muc_tep(bo_nao), []
    for h in kho.doc(bo_nao, "SELECT duong, dau FROM tep_da_doc WHERE hoi_thoai=? ORDER BY rowid DESC LIMIT 200", hoi_thoai):
        if (nay := _dau(bo_nao, h["duong"])) and nay[1] != h["dau"]:
            p = Path(h["duong"])
            ra.append((p.relative_to(goc).as_posix() if p.is_relative_to(goc) else str(p), datetime.fromtimestamp(p.stat().st_mtime)))
    return ra


def kem_cau(l) -> str:
    ds = da_doi(l.bo_nao, l.hoi_thoai) if l.hoi_thoai else []
    if not ds:
        return ""
    return ("[Tệp đã bị sửa SAU lần Zero đọc ở các câu trước trong cuộc này: " + "; ".join(f"{t} (sửa lúc {luc:%H:%M %d/%m/%Y})" for t, luc in ds[:12])
            + (f"; và {len(ds) - 12} tệp khác" if len(ds) > 12 else "")
            + ". Số liệu lấy từ các tệp này ở những câu trước đã cũ. Câu này có dùng tới thì đọc lại tệp rồi mới trả lời, và nói rõ số nào đã khác lần trước.]\n")
