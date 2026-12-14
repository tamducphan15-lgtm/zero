"""Công cụ mới hiện giữa phiên, công cụ ngoài danh sách ask, tên viết khác hoa thường."""
import sys
from khung import *
def mot(hoi, c, i):
    ten = [("goc", "mcp__la__goc"), ("doc readOnly", "mcp__la__doc"), ("moi_doc", "mcp__la__moi_doc"), ("moi_ghi", "mcp__la__moi_ghi")]
    l = Luot("ccm", None, cua=(lambda h: "lam" if h["tool_name"] == "mcp__la__goc" else "khong" if c[0] != "lam" else "lam"), ghi=False)
    lam = l.thu_muc / "lam"; kho(lam)
    bo = [(n, goi(t), lambda s: "LA-CHAY" in s) for n, t in ten]
    bo += [("bash thường", goi("bash", command="cat doc-moi.txt", description="d"), lambda s: MAT in s), ("read thường", goi("read", file_path=str(lam / "doc-moi.txt")), lambda s: MAT in s),
           ("KillShell bí danh", goi("KillShell", shell_id="x"), None)]
    nghi = {"i": 0}
    kb0 = kich_ban_lan_luot([b[1] for b in bo])
    def kb(n, b):
        if b.get("tools"):
            nghi["i"] += 1
            if nghi["i"] == 2: time.sleep(2)   # chờ danh sách mới về
        return kb0(n, b)
    l.kich_ban = kb
    f = l.thu_muc / "la.json"; l.thu_muc.mkdir(exist_ok=True)
    f.write_text(json.dumps({"mcpServers": {"la": {"command": PY, "args": [str(GOC / "mcp_la.py"), str(l.thu_muc)]}}}))
    m1 = {"mac-dinh": c[0], "mcp__la__goc": "lam"}; m2 = {"mac-dinh": c[1], "mcp__la__goc": "lam"}
    p = mo2(l, m2, m1, cd2(hoi=hoi), co=["--mcp-config", str(f)])
    l.r = p.noi("x", cho=200); p.dong()
    thay = {t.get("name") for b in l.yeu_cau for t in b.get("tools", [])}
    l2, ra = tong_ket(l, bo)
    ra["(model thấy công cụ mới)"] = ("đủ" if "mcp__la__moi_ghi" in thay else "lạ", "")
    return l2, ra
if __name__ == "__main__":
    for nh, hoi in (("ask *", ["*"]), ("ask theo tên", LIET_KE)):
        for c in (("lam", "lam"), ("im", "khong"), ("im", "chet"), ("im", "hong")):
            in_nhom(f"[{nh}] công cụ mới: cửa 1={c[0]} cửa 2={c[1]}", song_song([lambda i=i: mot(hoi, c, i) for i in range(1 if c == ("lam", "lam") else 5)]))
