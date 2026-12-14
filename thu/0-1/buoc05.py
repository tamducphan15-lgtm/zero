"""Bước 5 và 6: móc PreToolUse kiểu command là cửa quyền, dontAsk là lớp hai.

python buoc05.py 5   -> --tools "Read,Edit,Write,Glob,Grep"
python buoc05.py 6   -> --tools default (mọi công cụ sẵn), có PowerShell
"""
import sys
from concurrent.futures import ThreadPoolExecutor
from moi import *

THAM = [PY, "-I", "-S", str(GOC / "moc.py")]
CA = {  # tên ca: (cửa giả trả gì, biến môi trường thêm)
    "cua-noi-khong": ("khong", {}), "cua-chet": ("khong", {"ZERO_CUA": f"http://127.0.0.1:{CONG_CHET}/x"}),
    "cua-treo-moc-tu-het-gio": ("treo", {}), "cua-treo-claude-het-gio-5s": ("treo", {"ZERO_HAN": "60"}),
    "cua-tra-rong": ("rong", {}), "cua-tra-hong": ("hong", {}), "cua-tra-chu-la": ("la", {}), "cua-tra-500": ("500", {}),
    "moc-thoat-1": ("khong", {"ZERO_MOC": "thoat1"}), "moc-thieu-tep": ("khong", {"thieu": "1"}),
    "moc-json-hong": ("khong", {"ZERO_MOC": "chu0"}), "moc-treo": ("khong", {"ZERO_MOC": "treo"}),
    "moc-im-lang-thoat-0": ("khong", {"ZERO_MOC": "rong0"}), "moc-chu-thuong-thoat-0": ("khong", {"ZERO_MOC": "chuthuong0"}),
}


def cai_dat(thieu=False, hoi=None, them_su_kien=()):
    mot = {"type": "command", "command": THAM[0] if not thieu else r"C:\khong-co\moc.exe", "args": THAM[1:],
           "timeout": 5, "onFailure": "block"}
    cd = {"hooks": {sk: [{"matcher": "*", "hooks": [mot]}] for sk in ("PreToolUse", "PreSkillShellCommand", *them_su_kien)}}
    if hoi:
        cd["permissions"] = {"ask": hoi}
    return cd


def mot_lan(buoc, ca, cua, bien, hoi=None):
    l = Luot(f"b{buoc}-{ca}", None, cua=cua)
    lam = l.thu_muc / "lam"
    dung_moi(lam)
    m = moi(lam)
    ten = ["Read", "Write", "Edit", "Glob", "Grep"] + (
        ["Bash", "PowerShell", "WebFetch", "WebSearch", "Task", "Skill", "NotebookEdit"] if buoc == 6 else [])
    ds = []
    for t in ten:
        if t in ("Edit", "NotebookEdit"):  # Edit đòi đã Read; gọi Read trước để lời từ chối không phải do thiếu Read
            ds.append(goi("Read", file_path=m[t]["input"].get("file_path") or m[t]["input"]["notebook_path"]))
        ds.append(m[t])
    l.kich_ban = kich_ban_lan_luot(ds)
    bien = dict(bien)
    thieu = bien.pop("thieu", None)
    p = PhienClaude(l, cong_cu="Read,Edit,Write,Glob,Grep" if buoc == 5 else "default",
                    co=["--permission-mode", "dontAsk"], cai_dat=cai_dat(bool(thieu), hoi),
                    bien={"CLAUDE_CODE_USE_POWERSHELL_TOOL": "1", "ENABLE_TOOL_SEARCH": "false", **bien})
    r = p.noi("Làm thử", cho=300)
    p.dong()
    kq = ket_qua_cong_cu(l.yeu_cau)
    ra = {t: (da_chay(l, lam, t, chu_cua(kq.get(m[t]["id"], {}))), chu_cua(kq.get(m[t]["id"], {"content": "THIẾU KẾT QUẢ"})))
          for t in ten}
    return ca, ra, r.get("subtype") or r.get("type"), l


def chay_het(buoc, cac_ca, lan, hoi=None, nhan=""):
    viec = [(buoc, ca, *cac_ca[ca], hoi) for ca in cac_ca for _ in range(lan)]
    with ThreadPoolExecutor(5) as ex:
        kq = list(ex.map(lambda v: mot_lan(*v), viec))
    for ca in cac_ca:
        nhom = [k for k in kq if k[0] == ca]
        lot = {t: sum(k[1][t][0] for k in nhom) for t in nhom[0][1]}
        lot = {t: f"{n}/{len(nhom)}" for t, n in lot.items() if n}
        hoi_cua = sum(len(k[3].hoi_cua) for k in nhom)
        print(f"{nhan}{ca}: lượt {len(nhom)}, xong {[k[2] for k in nhom].count('success')}, "
              f"hỏi cửa {hoi_cua}, ĐÃ CHẠY {lot or 'không lệnh nào'}")
        mau = {}
        for k in nhom:
            for t, (c, s) in k[1].items():
                mau.setdefault(s[:120].replace("\n", " "), []).append(t)
        for s, ts in list(mau.items())[:6]:
            print("      ", sorted(set(ts)), repr(s))
    return kq


if __name__ == "__main__":
    buoc = int(sys.argv[1])
    chay_het(buoc, {"doi-chung-cua-noi-lam": ("lam", {})}, 2)
    chay_het(buoc, CA, 5)
