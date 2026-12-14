"""Chia ngữ cảnh và so yêu cầu thật với danh sách chữ hãng tự thêm đã ghim (bước 12, 13)."""
import hashlib
import json
import re
from pathlib import Path

TEP_GHIM = Path(__file__).with_name("ghim-2.1.346.json")


def chia_cho(khoi: list[tuple[str, str]]) -> tuple[str, list[str]]:
    """[(nhãn, chữ)] -> (phần hệ thống, các khối tin của người). Chỉ nhãn luat được vào phần hệ thống."""
    he = [c for n, c in khoi if n == "luat"]
    tin = [c for n, c in khoi if n != "luat"]
    if len(he) != 1:
        raise ValueError("phải có đúng một khối luat")
    if not tin or not khoi[-1][0] == "muc_tieu":
        raise ValueError("mục tiêu phải nằm cuối")
    return he[0], tin


def van_tay(s: str) -> str:
    return hashlib.sha256(s.encode()).hexdigest()


def khop_ghim(chu: str, g: dict) -> bool:
    """Khớp khuôn, rồi thay phần đổi được bằng tên của nó và so vân tay phần còn lại."""
    m = re.fullmatch(g["khuon"], chu, re.S)
    if not m:
        return False
    for ten, v in sorted(m.groupdict().items(), key=lambda x: -m.start(x[0])):
        chu = chu[:m.start(ten)] + "{" + ten + "}" + chu[m.end(ten):]
    return van_tay(chu) == g["van_tay"]


def so_sanh(body: dict, he_thong: str, tin: list[str], cong_cu: dict[str, str], da_goi: dict[str, str], ghim=None) -> list[str]:
    """Trả danh sách chỗ lệch. Trống nghĩa là: yêu cầu = chữ đã ghim + đúng các khối đã đưa, đúng thứ tự.

    cong_cu: tên -> vân tay mô tả và lược đồ. da_goi: mã lời gọi -> kết quả công cụ thật của lượt này.
    """
    ghim = ghim or json.loads(TEP_GHIM.read_text(encoding="utf-8"))
    loi = []
    s = body.get("system") or []
    s = [s] if isinstance(s, str) else [x["text"] for x in s]
    cho_he = [g for g in ghim["doan"] if g["cho"] == "system"]
    if len(s) != len(cho_he) + 1:
        loi.append(f"phần hệ thống có {len(s)} đoạn, phải {len(cho_he) + 1}")
    for i, g in enumerate(cho_he):
        if i >= len(s) or not khop_ghim(s[i], g):
            loi.append(f"đoạn hệ thống {i} không khớp ghim {g['ten']}")
    if s[len(cho_he):] != [he_thong]:
        loi.append("khối luật khác khối đã đưa")
    ms = body["messages"]
    nguoi = ms[0]["content"] if ms else []
    nguoi = [nguoi] if isinstance(nguoi, str) else [k.get("text") for k in nguoi]
    if ms[0]["role"] != "user" or nguoi != tin:
        loi.append("tin đầu của người khác các khối đã đưa, hoặc sai thứ tự")
    giua = [g for g in ghim["doan"] if g["cho"] == "sau_tin_dau"]
    for i, g in enumerate(giua, 1):
        c = ms[i] if i < len(ms) else {"role": "", "content": ""}
        t = c["content"] if isinstance(c["content"], str) else "".join(k.get("text", "") for k in c["content"])
        if c["role"] != "system" or not khop_ghim(t, g):
            loi.append(f"tin {i} không khớp ghim {g['ten']}")
    for i, m in enumerate(ms[1 + len(giua):], 1 + len(giua)):
        if m["role"] == "assistant":
            continue
        for k in [{"type": "text", "text": m["content"]}] if isinstance(m["content"], str) else m["content"]:
            if m["role"] == "user" and k["type"] == "tool_result":
                t = k.get("content")
                t = t if isinstance(t, str) else "\n".join(x.get("text", "") for x in t or [])
                if da_goi.get(k["tool_use_id"]) != t:
                    loi.append(f"tin {i}: kết quả công cụ khác thứ cổng đã trả: {t[:60]!r}")
            else:
                loi.append(f"tin {i} ({m['role']}): chữ lạ giữa lượt: {str(k.get('text'))[:60]!r}")
    that = {t.get("name"): van_tay(json.dumps([t.get("description"), t.get("input_schema")], ensure_ascii=False, sort_keys=True))
            for t in body.get("tools", [])}
    if that != cong_cu:
        loi.append(f"danh sách công cụ lệch: {sorted(set(that) ^ set(cong_cu)) or 'mô tả bị đổi'}")
    return loi
