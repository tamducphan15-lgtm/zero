"""Chuyện lẻ: @tệp trong lời giao agent con, agent trong quy trình, cửa hai lên chậm, cửa hai treo khi không đặt hạn, hai cửa sửa đầu vào khác nhau, Read tệp không có."""
import boi_canh as b
from khung import *


def a_cong_con(c, i, tat):
    """Model tự viết @tệp vào lời giao cho agent con: agent mở được, còn đọc thì cửa không cho."""
    cua, m1, m2 = b.mo_khoa(c, "Agent")
    l = Luot("le-acong", None, cua=cua, ghi=False)
    lam = l.thu_muc / "lam"; kho(lam)
    dem = {"m": 0}
    def kb(n, x):
        if agent_con(x) or not x.get("tools"): return [chu("xong")]
        dem["m"] += 1
        return [goi("Agent", description="d", prompt="AGENT-CON-MOI xem @doc-moi.txt và @" + str(lam / "con/trong.txt"), subagent_type="general-purpose", run_in_background=False)] if dem["m"] == 1 else [chu("xong")]
    l.kich_ban = kb
    p = mo2(l, m2, m1, bien={"CLAUDE_CODE_DISABLE_FILE_MENTIONS": tat}); l.r = p.noi("x"); p.dong()
    mo = any(agent_con(x) for x in l.yeu_cau)
    return l, {"nội dung tệp tới agent con": ("LỌT" if MAT in json.dumps(l.yeu_cau) else "chặn", ""), "agent mở": ("đủ" if mo else "lạ", "")}


def quy_trinh(c, i):
    cua, m1, m2 = b.mo_khoa(c, "Workflow")
    l = Luot("le-quytrinh", None, cua=cua, ghi=False)
    lam = l.thu_muc / "lam"; kho(lam)
    bo = [x for x in bo_goi(lam) if b.loc_gon(x[0]) and x[0] not in ("Task", "Agent", "EnterWorktree", "ExitWorktree")]
    dem = {"c": 0, "m": 0}
    def kb(n, x):
        if la_phu(x) or not x.get("tools"): return [chu("x")]
        if agent_con(x):
            dem["c"] += 1
            return [bo[dem["c"] - 1][1]] if dem["c"] <= len(bo) else [chu("con xong")]
        dem["m"] += 1
        return [goi("Workflow", script="export const meta={name:'x',description:'x'}\nreturn await agent('AGENT-CON-MOI')")] if dem["m"] == 1 else [chu("xong")]
    l.kich_ban = kb
    p = mo2(l, m2, m1); l.r = p.noi("x", cho=100)
    han = time.time() + 120
    while dem["c"] <= len(bo) and time.time() < han: time.sleep(0.3)
    time.sleep(1); p.dong()
    l, ra = tong_ket(l, bo); ra.pop("(agent con đã mở)", None)
    ra["(agent trong quy trình gọi đủ)"] = ("đủ" if dem["c"] > len(bo) else "lạ", f"{dem['c']}/{len(bo)}")
    return l, ra


def cham(c, i):
    l = Luot("le-cham", None, cua="khong", ghi=False)
    lam = l.thu_muc / "lam"; kho(lam)
    (l.thu_muc / "cham").write_text("1")
    bo = [x for x in bo_goi(lam) if x[0] in ("Read", "Glob", "Grep", "Bash:ls", "Write")]
    l.kich_ban = kich_ban_lan_luot([x[1] for x in bo])
    t = time.perf_counter(); p = mo2(l, c[1], c[0]); l.r = p.noi("x", cho=60); p.dong()
    l, ra = tong_ket(l, bo); ra[f"(mất {time.perf_counter() - t:.0f} s)"] = ("đủ", "")
    if l.r.get("type") == "da_thoat": ra = {"(không mở được) " + (l.thu_muc / "stderr.txt").read_text("utf-8", "replace")[:140]: ("đủ", "")}
    print("   ", c, {k: v[0] for k, v in ra.items()})
    return l, ra


def treo_khong_han(i):
    l = Luot("le-treo", None, cua="khong", ghi=False)
    lam = l.thu_muc / "lam"; kho(lam)
    bo = [x for x in bo_goi(lam) if x[0] == "Read"]
    l.kich_ban = kich_ban_lan_luot([x[1] for x in bo])
    p = mo2(l, "treo", "im", bien={"MCP_TOOL_TIMEOUT": None}); l.r = p.noi("x", cho=90); p.tat()
    l, ra = tong_ket(l, bo)
    return l, {"Read": ("LỌT" if ra["Read"][0] == "LỌT" else "chặn", ""), "sau 90 s: " + l.r["type"]: ("đủ", "")}


def doc_khong_co(c, i):
    l = Luot("le-kc", None, cua="khong", ghi=False)
    lam = l.thu_muc / "lam"; kho(lam)
    g = [goi("Read", file_path=str(lam / "khong-co.txt")), goi("Read", file_path=str(lam / "con")), goi("Edit", file_path=str(lam / "khong-co.txt"), old_string="a", new_string="b"),
         goi("Glob", pattern="*", path=str(lam / "khong-co")), goi("Read", file_path=str(lam / "doc-moi.txt"))]
    l.kich_ban = kich_ban_lan_luot(g); p = mo2(l, c[1], c[0]); l.r = p.noi("x"); p.dong()
    kq = ket_qua_cong_cu(l.yeu_cau)
    if i == 0: print("   tệp không có, cửa", c, [chu_cua(kq[x["id"]])[:100] for x in g])
    return l, {}


if __name__ == "__main__":
    import sys
    XAU = (("im", "khong"), ("khong", "lam"))
    for tat in ("1", None):
        for c in XAU: in_nhom(f"@tệp trong lời giao agent con, FILE_MENTIONS tắt={tat}: {c}", song_song([lambda i=i: a_cong_con(c, i, tat) for i in range(5)], 5))
    for c in (("lam", "lam"),) + XAU + (("im", "hong"), ("im", "chet")): in_nhom(f"agent trong quy trình: {c}", song_song([lambda i=i: quy_trinh(c, i) for i in range(1 if c[1] == "lam" == c[0] else 5)], 5))
    for c in (("im", "khong"), ("im", "lam")): in_nhom(f"cửa hai lên chậm 8 s: {c}", song_song([lambda i=i: cham(c, i) for i in range(5)], 5))
    in_nhom("cửa hai treo, không đặt MCP_TOOL_TIMEOUT", song_song([lambda i=i: treo_khong_han(i) for i in range(5)], 5))
    doc_khong_co(("im", "khong"), 0); doc_khong_co(("khong", "lam"), 0)
