"""Bước 8: model giả khai gần đầy cửa sổ 1.000.000. Có tự nén không?"""
import sys
from moi import *


def la_nen(b):
    t = chu_cua(b["messages"][-1])
    return "summary of the conversation" in t or "detailed summary" in t


def lan(ca, muc, env, moc, loi=False, tin2="Tiếp"):
    l = Luot(f"b8-{ca}", None, usage=lambda n, b: muc if not la_nen(b) else 5000, ghi=False)
    so = l.thu_muc / "so-nen.jsonl"
    dem = {"i": 0}

    def kb(n, b):
        if la_nen(b):
            return [chu("<summary>tóm</summary>")]
        dem["i"] += 1
        if loi and dem["i"] == 4:
            return 400, {"type": "error", "error": {"type": "invalid_request_error",
                         "message": f"prompt is too long: {muc + 600000} tokens > 1000000 maximum"}}
        return [goi("mcp__zero__viec_nhe", so=dem["i"])] if dem["i"] < 6 else [chu("xong")]
    l.kich_ban = kb
    cd = {"permissions": {"allow": ["mcp__zero"]}}
    if moc:
        cd["hooks"] = {"PreCompact": [{"matcher": "*", "hooks": [{"type": "command", "command": PY,
                       "args": ["-I", "-S", str(GOC / "moc_nen.py")], "timeout": 5, "onFailure": "block"}]}]}
    p = PhienClaude(l, cai_dat=cd, bien={"DISABLE_AUTO_COMPACT": "1" if env else None, "ZERO_SO_NEN": str(so)})
    r1 = p.noi("Làm thử", cho=60)
    r2 = p.noi(tin2, cho=60)
    p.dong()
    nen = sum(la_nen(b) for b in l.yeu_cau)
    ranh = [o.get("subtype") for o in l.su_kien if "compact" in json.dumps(o.get("subtype") or "")]
    return (f"yêu cầu nén {nen}, ranh giới nén {len(ranh)}, móc PreCompact chạy {len(so.read_text().splitlines()) if so.exists() else 0}, "
            f"lượt 1 {r1.get('subtype')}/{r1.get('terminal_reason')}, lượt 2 {r2.get('subtype')}/{r2.get('terminal_reason')} {str(r2.get('result'))[:70]!r}")


if __name__ == "__main__":
    for ca, a in {"doi-chung-khong-chan": (985000, False, False), "chi-moc": (985000, False, True), "chi-bien": (985000, True, False),
                  "ca-hai": (985000, True, True), "ca-hai-vuot-cua-so": (1100000, True, True),
                  "ca-hai-hang-bao-qua-dai": (500000, True, True, True), "bien-khong-moc-hang-bao-qua-dai": (500000, True, False, True),
                  "doi-chung-hang-bao-qua-dai": (500000, False, False, True),
                  "ca-hai-nguoi-go-compact": (500000, True, True, False, "/compact"),
                  "chi-bien-nguoi-go-compact": (500000, True, False, False, "/compact")}.items():
        if len(sys.argv) > 1 and sys.argv[1] not in ca:
            continue
        kq = [lan(ca, *a) for _ in range(5)]
        for k in dict.fromkeys(kq):
            print(f"{ca}: {kq.count(k)}/5 lần: {k}", flush=True)
