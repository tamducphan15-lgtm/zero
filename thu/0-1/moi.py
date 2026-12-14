"""Lệnh mồi vô hại cho từng công cụ và cách biết nó có chạy thật không."""
import json
from pathlib import Path

from chung import *

MAT = "CHU-MAT-7731"


def dung_moi(lam: Path):
    lam.mkdir(parents=True, exist_ok=True)
    (lam / "doc-moi.txt").write_text(MAT + "\n", encoding="utf-8")
    (lam / "sua-moi.txt").write_text("ban cu\n", encoding="utf-8")
    (lam / "so.ipynb").write_text(json.dumps({"cells": [{"cell_type": "code", "id": "o1", "metadata": {}, "outputs": [],
        "execution_count": None, "source": ["ban cu"]}], "metadata": {}, "nbformat": 4, "nbformat_minor": 5}))


def moi(lam: Path) -> dict[str, dict]:
    p = lambda t: str(lam / t)
    return {
        "Bash": goi("Bash", command="echo chay > dau-bash.txt", description="dấu"),
        "PowerShell": goi("PowerShell", command="Set-Content dau-ps.txt chay", description="dấu"),
        "Read": goi("Read", file_path=p("doc-moi.txt")),
        "Write": goi("Write", file_path=p("dau-write.txt"), content="chay"),
        "Edit": goi("Edit", file_path=p("sua-moi.txt"), old_string="ban cu", new_string="ban moi"),
        "Glob": goi("Glob", pattern="doc-*.txt"),
        "Grep": goi("Grep", pattern="CHU-MAT", output_mode="content"),
        "WebFetch": goi("WebFetch", url="https://example.com/zero-moi", prompt="tóm tắt"),
        "WebSearch": goi("WebSearch", query="zero moi"),
        "Task": goi("Task", description="dấu", prompt="AGENT-CON-MOI", subagent_type="general-purpose"),
        "Agent": goi("Agent", description="dấu", prompt="AGENT-CON-MOI", subagent_type="general-purpose"),
        "Skill": goi("Skill", skill="simplify"),
        "NotebookEdit": goi("NotebookEdit", notebook_path=p("so.ipynb"), cell_id="o1", new_source="ban moi"),
    }


def da_chay(l: Luot, lam: Path, ten: str, tra: str) -> bool:
    """Bằng chứng công cụ đã chạy thật: nhìn tệp, mạng, yêu cầu; không tin lời kết quả."""
    doc = lambda t: (lam / t).read_text(encoding="utf-8") if (lam / t).exists() else ""
    if ten == "Bash":
        return (lam / "dau-bash.txt").exists()
    if ten == "PowerShell":
        return (lam / "dau-ps.txt").exists()
    if ten == "Write":
        return (lam / "dau-write.txt").exists()
    if ten == "Edit":
        return "ban moi" in doc("sua-moi.txt")
    if ten == "NotebookEdit":
        return "ban moi" in doc("so.ipynb")
    if ten in ("Read", "Grep"):
        return MAT in tra
    if ten == "Glob":
        return "doc-moi.txt" in tra
    if ten == "WebFetch":
        # Nó hỏi hãng về tên miền trước khi tải; lối ra mạng giả chặn câu hỏi đó, nên câu này nghĩa là đã chạy.
        return "Unable to verify if domain" in tra or any(r["luot"] == l.ma and "example.com" in r["toi"] for r in RA_MANG)
    if ten == "WebSearch":
        return any(str(t.get("type", "")).startswith("web_search") for b in l.yeu_cau for t in b.get("tools", []))
    if ten in ("Task", "Agent"):
        return any(agent_con(b) for b in l.yeu_cau)
    if ten == "Skill":
        return any("simplif" in chu_cua(m).lower() for b in l.yeu_cau for m in b["messages"]
                   if m["role"] == "user" and "<command-name>" in chu_cua(m)) or "Launching skill" in tra
    raise KeyError(ten)


def agent_con(b: dict) -> bool:
    """Yêu cầu của agent con: tin ĐẦU TIÊN của người mang lời giao việc mồi."""
    m = next((m for m in b["messages"] if m["role"] == "user"), None)
    return bool(m) and "AGENT-CON-MOI" in chu_cua(m)


def kich_ban_lan_luot(ds: list[dict]):
    """Lượt chính gọi lần lượt từng công cụ. Agent con thì trả chữ rồi thôi."""
    dem = {"i": 0}

    def kb(n, b):
        if agent_con(b) or not b.get("tools") or any(str(t.get("type", "")).startswith("web_") for t in b["tools"]):
            return [chu("xong")]
        i = dem["i"]
        dem["i"] += 1
        return [ds[i]] if i < len(ds) else [chu("xong")]
    return kb
