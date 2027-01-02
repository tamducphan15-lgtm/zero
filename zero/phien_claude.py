"""Đọc các phiên Claude Code trên máy: phiên nào, ở thư mục nào, kế hoạch ra sao, đang tới đâu. Chỉ đọc, và chỉ dùng code, không hỏi model."""

import json
import os
import re
from collections.abc import Callable
from pathlib import Path

from .loi import Loi

_MA = re.compile(r"[0-9a-f]{8}-[0-9a-f-]{27}")
_VIEC = {"pending": "chưa làm", "in_progress": "đang làm", "completed": "xong"}


def _cho() -> Path:
    return Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude") / "projects"


def _dong(tho: bytes) -> list[dict]:
    ra = []
    for d in tho.split(b"\n"):
        try:
            x = json.loads(d)
        except ValueError:
            continue
        if isinstance(x, dict) and not x.get("isSidechain") and not x.get("isMeta"):
            ra.append(x)
    return ra


def _chu(d: dict) -> str:
    """Chữ của một tin, bỏ phần Claude Code tự chèn."""
    than = (d.get("message") or {}).get("content")
    chu = (
        than
        if isinstance(than, str)
        else "\n".join(k.get("text", "") for k in than or [] if isinstance(k, dict) and k.get("type") == "text")
    )
    chu = re.sub(r"<(system-reminder|command-[a-z]+|local-command-[a-z]+)>.*?</\1>", "", chu, flags=re.S)
    return chu.strip()


def _ten(ds: list[dict]) -> str:
    dat = next(
        (
            d.get("aiTitle") or d.get("customTitle") or d.get("summary")
            for d in reversed(ds)
            if d.get("type") in ("ai-title", "custom-title", "summary")
        ),
        "",
    )
    return re.sub(r"\s+", " ", dat or next((c for d in ds if d.get("type") == "user" and (c := _chu(d))), "Phiên chưa có tên"))[:120]


def danh_sach(bo: Callable[[str], bool], n: int = 30) -> list[dict]:
    """[{ma, ten, thu_muc, luc}] mới dùng trước. `bo(thư mục)`: phiên này không được kể. Chỉ đọc đầu và cuối mỗi tệp, vì tệp có khi hàng chục MB."""
    tep = sorted((p for p in _cho().glob("*/*.jsonl") if _MA.fullmatch(p.stem)), key=lambda p: -p.stat().st_mtime)
    ra, chan = (
        [],
        set(),
    )  # mỗi thư mục phiên là một chỗ làm: một phiên không được kể thì cả thư mục thôi, khỏi đọc hàng nghìn lượt của chính Zero
    for p in tep:
        if p.parent in chan:
            continue
        with open(p, "rb") as f:
            dau = f.read(200_000)
            f.seek(max(len(dau), p.stat().st_size - 100_000))
            ds = _dong(dau) + _dong(f.read())
        thu_muc = next((d["cwd"] for d in ds if d.get("cwd")), "")
        if thu_muc and bo(thu_muc):
            chan.add(p.parent)
        elif thu_muc and any(d.get("type") == "user" for d in ds):
            ra.append({"ma": p.stem, "ten": _ten(ds), "thu_muc": thu_muc, "luc": p.stat().st_mtime})
        if len(ra) >= n:
            break
    return ra


def doc(ma: str) -> dict:
    """{ma, ten, thu_muc, nho: [câu người dùng], ke_hoach, muc: [[tên, trạng thái]], tep: [tệp đã sửa], cuoi: lời cuối của Claude}"""
    p = next(_cho().glob(f"*/{ma}.jsonl"), None) if _MA.fullmatch(ma) else None
    if not p:
        raise Loi("Không thấy phiên Claude Code này trên máy.", ma=404)
    ds = _dong(p.read_bytes())
    nho, ke_hoach, muc, tep, cuoi, thu_muc = [], "", {}, {}, "", ""
    for d in ds:
        thu_muc = d.get("cwd") or thu_muc
        if d.get("type") == "user" and (c := _chu(d)):
            nho.append(c)
        if d.get("type") != "assistant":
            continue
        cuoi = _chu(d) or cuoi
        for k in d["message"].get("content") or []:
            if k.get("type") != "tool_use":
                continue
            ten, a = k["name"], k.get("input") or {}
            if ten == "ExitPlanMode":
                ke_hoach = a.get("plan") or ke_hoach
            elif ten == "TodoWrite":
                muc = {str(i): [t.get("content", ""), t.get("status", "")] for i, t in enumerate(a.get("todos") or [])}
            elif ten == "TaskCreate":
                muc[str(len(muc) + 1)] = [a.get("subject", ""), "pending"]
            elif ten == "TaskUpdate" and a.get("status") and str(a.get("taskId")) in muc:
                muc[str(a["taskId"])][1] = a["status"]
            elif ten in ("Write", "Edit", "NotebookEdit"):
                tep[a.get("file_path") or a.get("notebook_path") or ""] = 1
    return {
        "ma": ma,
        "ten": _ten(ds),
        "thu_muc": thu_muc,
        "nho": nho,
        "ke_hoach": ke_hoach,
        "muc": [[t, _VIEC.get(s, s)] for t, s in muc.values() if t and s != "deleted"],
        "tep": [t for t in tep if t],
        "cuoi": cuoi,
    }


def ke(d: dict) -> str:
    """Bản kể cho người làm tiếp: đã nhờ gì, kế hoạch, tới đâu."""
    nho = [d["nho"][0][:4000], *(c[:1200] for c in d["nho"][1:][-8:])] if d["nho"] else []
    phan = [
        ("Người dùng đã nhờ, theo thứ tự", "\n".join(f"- {c}" for c in nho)),
        ("Kế hoạch đã chốt", d["ke_hoach"][:12_000]),
        ("Các mục", "\n".join(f"- [{s}] {t}" for t, s in d["muc"])),
        ("Tệp phiên đó đã sửa", "\n".join(f"- {t}" for t in d["tep"][-60:])),
        ("Lời cuối của phiên đó", d["cuoi"][-4000:]),
    ]
    return "\n\n".join(f"## {t}\n{c}" for t, c in phan if c)
