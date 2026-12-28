"""Đọc thư mục làm việc của người dùng. Không mở tệp còn nằm trên mây, không đi vào kho mã, không đi quá trần."""
import contextlib
import os
import re
import zipfile
from pathlib import Path
from typing import NamedTuple

TRAN_TEP = 20_000
CO_TREN_MAY = 0x400000 | 0x1000  # Windows đánh dấu tệp chưa tải về. Máy khác không có dấu này


class Tep(NamedTuple):
    duong: Path
    ten: str  # tính từ gốc, luôn dùng dấu /
    co: int
    sua: float


class Cay(NamedTuple):
    goc: Path
    tep: list[Tep]
    muc: list[str]
    thieu: bool  # thư mục quá lớn nên chưa xem hết

    def quy_dinh(self) -> list[Tep]:
        """Quy định chung trước, việc con sau."""
        return sorted((t for t in self.tep if t.duong.name == "QUY-DINH.md" and "luu-tru" not in t.ten.split("/")), key=lambda t: (t.ten.count("/"), t.ten))

    def nguon(self) -> list[Tep]:
        return [t for t in self.tep if "_du-lieu" in t.ten.split("/")[:-1] and "luu-tru" not in t.ten.split("/")]

    def rieng(self) -> list[Tep]:
        """Cách làm và bộ kiểm riêng của người dùng."""
        return [t for t in self.tep if "_skill" in t.ten.split("/")[:-1] and t.ten.endswith(".md") and not t.duong.name.startswith("gop-y")]


def xem(goc: Path) -> Cay:
    """Theo từng tầng, nên thư mục quá lớn thì phần thiếu là phần nằm sâu, không phải quy định ở gốc."""
    tep, muc, tang = [], [], [("", goc)]
    while tang:
        ke = []
        for dau, p in tang:
            try:
                ds = sorted(os.scandir(p), key=lambda e: e.name)
            except OSError:
                continue
            if dau and any(e.name == ".git" for e in ds):
                continue
            for e in ds:
                if e.name[0] in ".~" or e.name in ("node_modules", "__pycache__"):
                    continue
                with contextlib.suppress(OSError):
                    if e.is_dir(follow_symlinks=False):
                        muc.append(dau + e.name)
                        ke.append((dau + e.name + "/", Path(e.path)))
                    elif e.is_file(follow_symlinks=False):
                        if len(tep) >= TRAN_TEP:
                            return Cay(goc, tep, muc, True)
                        s = e.stat(follow_symlinks=False)
                        if not getattr(s, "st_file_attributes", 0) & CO_TREN_MAY:
                            tep.append(Tep(Path(e.path), dau + e.name, s.st_size, s.st_mtime))
        tang = ke
    return Cay(goc, tep, muc, False)


def doc(p: Path) -> str:
    try:
        return p.read_text("utf-8-sig", "replace")
    except OSError:
        return ""


def co_chu(t: Tep, chu: str) -> bool:
    """Tệp này có đoạn chữ đó không, đọc được cả bên trong Excel và Word."""
    with contextlib.suppress(OSError, zipfile.BadZipFile):
        if t.co > 20_000_000:
            return False
        if t.duong.suffix.lower() in (".xlsx", ".docx"):
            with zipfile.ZipFile(t.duong) as z:
                return any(chu in z.read(n).decode("utf-8", "replace").lower() for n in z.namelist() if n.endswith((".xml", ".rels")))
        return chu in t.duong.read_bytes().decode("utf-8", "replace").lower()
    return False


def dau_bai(chu: str) -> str:
    """Các dòng đầu nói cách làm này dùng khi nào."""
    return " ".join(" ".join(d.split())[:140] for d in chu.splitlines()[:12] if re.match(r"(?i)(khi nào|thay cho|dựa trên|description)\s*:", d))
