"""Tệp đang sinh ra: đọc dần lời gọi công cụ ghi tệp lúc model còn đang viết, để trang thấy tên tệp và từng dòng ngay lúc đó."""
import json
import re
import time
from pathlib import Path

from . import kho

GHI = {"Write": ("file_path", "content"), "mcp__zero__ghi_van_ban": ("tep", "noi_dung"), "mcp__zero__ghi_bang": ("tep", ""), "Edit": ("file_path", ""), "NotebookEdit": ("notebook_path", ""),
       "mcp__zero__write_file": ("path", "content"), "mcp__zero__edit_file": ("path", ""), "mcp__zero__write_doc": ("path", "content"), "mcp__zero__edit_sheet": ("path", "")}
NHIP, TRAN_DONG, TRAN_O, TRAN_CHU = 0.2, 60, 8, 6000  # giây giữa hai lần báo; tệp dài hơn thì trang chỉ còn đếm dòng
_DONG = re.compile(r'\[(?:"(?:[^"\\]|\\.)*"|[^\[\]{}"])*\]')  # mảng trong cùng, chính là một dòng của bảng


NHIP_SOAN = 1.0  # giây giữa hai lần báo một lời gọi dài đã viết tới đâu


def tep_cua(cwd: Path, duong: str) -> dict | None:
    """Tệp này nằm ở đâu trong thư mục làm việc và đã có trước đó chưa. Tệp nháp ở ngoài không phải thứ người ta nhờ làm."""
    p, goc = kho.that(cwd / duong), kho.that(cwd)
    return {"duong": p.relative_to(goc).as_posix(), "moi": not p.exists()} if p.is_relative_to(goc) and p != goc else None


class DangGhi:
    def __init__(self, cwd: Path, ten: str):
        self.cwd, (self.o_ten, self.o_chu) = cwd, GHI[ten]
        self.tho, self.tep, self.so, self.vi, self.gui, self.luc = "", None, 0, 0, 0, 0.0

    def them(self, doan: str) -> dict | None:
        """Nhận thêm một đoạn. Trả về phần mới cho trang, trống là chưa có gì đáng báo."""
        self.tho += doan
        if time.monotonic() - self.luc < NHIP:
            return None
        self.luc, dau = time.monotonic(), not self.tep
        if dau:
            if not (m := re.search(rf'"{self.o_ten}"\s*:\s*("(?:[^"\\]|\\.)*")', self.tho)) or not (tep := tep_cua(self.cwd, json.loads(m[1]))):
                return None
            self.tep, self.vi = tep, m.end()
        moi = self._chu() if self.o_chu else self._hang()
        return {**self.tep, **moi, "so": self.so} if moi or dau else None

    def _hang(self) -> dict:
        ra = []
        for m in _DONG.finditer(self.tho, self.vi):
            self.vi = m.end()
            try:
                dong = json.loads(m[0])
            except ValueError:
                continue
            if dong:
                self.so += 1
                if self.so <= TRAN_DONG:
                    ra.append(["" if o is None else str(o)[:60] for o in dong[:TRAN_O]])
        return {"hang": ra} if ra else {}

    def _chu(self) -> dict:
        m = re.search(rf'"{self.o_chu}"\s*:\s*"((?:[^"\\]|\\u[0-9a-fA-F]{{4}}|\\[^u])*)', self.tho)
        chu = json.loads(f'"{m[1]}"', strict=False) if m else ""
        self.so, them = chu.count("\n") + 1, chu[self.gui:TRAN_CHU]
        self.gui = max(self.gui, len(chu[:TRAN_CHU]))
        return {"chu": them} if them else {}


def so_dong(ten: str, tham_so: dict, ket_qua: str) -> int:
    """Tệp vừa ghi có mấy dòng, theo chính lần đọc lại từ đĩa. 0 là không đếm được."""
    if ten in ("mcp__zero__ghi_bang", "mcp__zero__edit_sheet"):
        return int(m[1]) if (m := re.search(r'^- Trang ".*?": (\d+) dòng', ket_qua, re.M)) else 0
    return len([d for d in str(tham_so.get("content") or "").splitlines() if d.strip()]) if ten in ("Write", "mcp__zero__write_file") else 0
