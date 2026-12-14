"""Bước 11, 12, phần thêm: tệp bị đổi ở ngoài SAU lần đọc cuối, rồi gọi tiếp và sang lượt hai."""
from buoc11 import *
for kieu, bien in (("gốc", {}), ("sạch", SACH_BIEN)):
    for i in range(5):
        l = Luot("b11b", None)
        lam = dat_moi(l)
        (lam / "ngoai.txt").write_text("bản đầu\n", encoding="utf-8")
        (l.thu_muc / "thu.txt").write_text(LUAT, encoding="utf-8", newline="\n")
        l.kich_ban = kich_ban_lan_luot([goi("Read", file_path=str(lam / "ngoai.txt")), goi("mcp__zero__doi_tep", so=1),
                                        *[goi("mcp__zero__viec_nhe", so=k) for k in range(4)]])
        p = PhienClaude(l, cong_cu="Read,Edit,Write,Glob,Grep", bien=bien, cai_dat={"permissions": {"allow": ["mcp__zero", "Read"]}},
                        co=["--permission-mode", "dontAsk"] + (["--system-prompt-file", str(l.thu_muc / "thu.txt")] if bien else []))
        p.noi("Lượt một"); time.sleep(0.2); p.noi("Lượt hai"); p.dong()
        ds = [(c, s[:170]) for c, s in doan(l.yeu_cau[-1]) if "ngoai.txt" in s and c in ("user", "system")]
        if i == 0 or bool(ds) != truoc:
            print(kieu, i + 1, "chữ báo tệp đổi:", ds)
        truoc = bool(ds)
