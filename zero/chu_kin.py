"""Khoá, mật khẩu lẫn trong chữ và trong tên tệp: nhận ra, che đi."""

import os
import re
import zipfile
from pathlib import Path

from . import kho

CHU = {
    ".md",
    ".txt",
    ".csv",
    ".json",
    ".html",
    ".htm",
    ".xml",
    ".yml",
    ".yaml",
    ".ini",
    ".cfg",
    ".conf",
    ".toml",
    ".env",
    ".log",
    ".sql",
    ".py",
    ".js",
    ".ts",
    ".ps1",
    ".bat",
    ".sh",
    ".rtf",
    ".url",
}
TRAN_DOC = 5_000_000

_TEN_KIN = re.compile(
    r"^\.env|^\.mcp|^id_(rsa|dsa|ecdsa|ed25519)|\.(pem|key|p12|pfx|kdbx|ppk|jks)$|^khoa\.bin$|^\.credentials|"
    r"mat[ _-]?khau|password|passwd",
    re.I,
)
_TEN_NGHI = re.compile(r"api[ _-]?key|secret|credential|private[ _-]?key|(?<![a-z])tokens?(?![a-z])", re.I)
_CHU_KIN = re.compile(
    r"""-----BEGIN[A-Z ]*PRIVATE\ KEY-----[^-]*(?:-----END[A-Z ]*PRIVATE\ KEY-----)?
    |\b\d{8,12}:[A-Za-z0-9_-]{34,}|\bsk-[A-Za-z0-9_-]{20,}|\bgh[pousr]_[A-Za-z0-9]{30,}|\bgithub_pat_\w{30,}|\bAIza[\w-]{35}|\bxox[abprs]-[\w-]{10,}|\bAKIA[0-9A-Z]{16}
    |\bya29\.[\w-]{20,}|\bEAA[A-Za-z0-9]{60,}|\bGOCSPX-[\w-]{20,}|\beyJ[\w-]{10,}\.eyJ[\w-]{10,}\.[\w-]{10,}
    |(?:mật\ khẩu|mat\ khau|password|passwd|\bpass\b|\bmk\b)[^\n:=]{0,24}?["'*`]*\s*(?:[:=]|\blà\b)\s*["'*`]*(?P<mk>(?=[^\s"'<>{}$•*`\\]*\d)[^\s"'<>{}$•*`\\]{6,})
    |(?:api[ _-]?key|secret|access[ _-]?key|token|client[ _-]?secret)["'*`]*\s*[:=]\s*["'*`]*(?P<kh>(?=[\w./+-]*\d)(?=[\w./+-]*[A-Za-z])[\w./+-]{16,}=*)""",
    re.I | re.X,
)


_MOI = re.compile(
    r"-----begin|\d{8,12}:[a-z0-9_-]{34}|sk-|gh[pousr]_|github_pat|aiza|xox|akia|ya29|eaa|gocspx|eyj|m[aậ]t kh[aẩ]u|pass|mk|api|secret|access|token"
)


def chu_kin(chu: str) -> bool:
    """Trong chữ có khoá hay mật khẩu. Mẫu đầy đủ mất cỡ hai giây một MB, nên chỉ thử ở chỗ có từ mồi: nhánh nào của mẫu cũng bắt đầu đúng từ đó."""
    thap = chu.lower()
    if len(thap) != len(chu):  # vài chữ nước ngoài đổi độ dài khi viết thường, vị trí không còn khớp
        return bool(_CHU_KIN.search(chu))
    return any(_CHU_KIN.match(chu, m.start()) for m in _MOI.finditer(thap))


def ten_kin(ten: str) -> bool:
    """Ghi chú .md tên nhắc tới token, khoá thì thường là bài viết về nó: để chữ bên trong quyết."""
    gon = kho.bo_dau(ten)
    return bool(_TEN_KIN.search(gon) or not gon.endswith(".md") and _TEN_NGHI.search(gon))


def che_kin(chu: str) -> str:
    """Thay chỗ giống khoá, mật khẩu bằng dấu chấm, chữ quanh nó giữ nguyên."""

    def thay(m: re.Match) -> str:
        g = m["mk"] or m["kh"]
        return m[0].replace(g, "•••") if g else "•••"

    return _CHU_KIN.sub(thay, chu) if chu_kin(chu) else chu


def co_kin(duong: Path) -> bool:
    """Tệp này có vẻ chứa khoá hay mật khẩu: xem tên, rồi xem chữ bên trong nếu là tệp chữ, Word hay Excel đời mới."""
    if ten_kin(duong.name):
        return True
    duoi = duong.suffix.lower()
    if duoi in CHU or not duoi:
        with open(duong, "rb") as f:
            return chu_kin(f.read(min(TRAN_DOC, os.fstat(f.fileno()).st_size)).decode("utf-8", "replace"))
    if duoi in (".docx", ".xlsx"):
        try:
            with zipfile.ZipFile(duong) as z:
                return any(
                    chu_kin(re.sub(r"<[^>]+>", "", re.sub(r"</(?:w:p|si)>", "\n", z.read(t).decode("utf-8", "replace"))))
                    for t in z.namelist()
                    if re.fullmatch(r"word/document\.xml|xl/sharedStrings\.xml", t)
                )
        except (zipfile.BadZipFile, OSError):
            return False
    return False
