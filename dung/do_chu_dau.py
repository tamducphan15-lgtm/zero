"""Đo câu hỏi hằng ngày: bao lâu thì có chữ, bao lâu thì có đáp số, và giây nằm ở đâu.
uv run --locked python dung/do_chu_dau.py <cổng> [cổng khác] [--lap 3] [--cau tên] [--hoi "câu khác"] [--ghi tệp.json]
Zero thử ở các cổng đó phải vừa đổ dữ liệu bằng du_lieu_mau.py. Đưa hai cổng thì hỏi xen kẽ hai bản, đổi bản hỏi trước ở mỗi vòng. Model thật.
"Có chữ" là chữ đầu của câu trả lời, không tính câu báo trước mà trang đã xoá. "Đáp số" là lúc chữ trên màn đã có đúng điều được hỏi, đối chiếu với tệp và sổ mẫu.
Mỗi vòng model là quãng từ lúc hỏi, hay từ kết quả bước trước, tới bước kế hay tới chữ: đợi máy chủ, nghĩ và viết lời gọi đều nằm trong đó."""
import argparse
import json
import re
import statistics as st
import sys
import time
from datetime import datetime, timedelta

import httpx

sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
_QUA = datetime.now() - timedelta(days=1)
_LY = 140 + (_QUA.day * 37 + _QUA.month * 11) % 95  # đúng công thức `_doanh_thu` ở du_lieu_mau.py
CAU = {  # tên: (câu hỏi, các mẩu mà đáp số phải có đủ)
    "hôm qua": ("Hôm qua bán được bao nhiêu?", [f"{_LY * 38_300:,}".replace(",", r"\.")]),
    "khách đợi": ("Khách nào đang đợi?", ["Hoa Nắng", "Phúc", "Quốc Bảo", "Ngọc", "Minh Thư"]),
    "còn nợ ai": ("Còn nợ ai?", [r"12\.000\.000"]),
    "hôm nay": ("Hôm nay tôi có gì?", ["đổi tiền lẻ"]),
    "nợ một nhà": ("Nợ bên Tín Phát bao nhiêu?", [r"\d\.\d{3}\.\d{3}"]),
    "giá một món": ("Muối Mây giá bao nhiêu?", [r"39\.000"]),
    "đơn sáng mai": ("Sáng mai có đơn nào phải giao?", ["Quốc Bảo", r"\b25\b"]),
    "quy định": ("Nhân viên muốn nghỉ thì phải báo trước mấy ngày?", [r"(?i)một ngày|1 ngày"]),
}


def vao(cong: int) -> httpx.Client:
    h = httpx.Client(base_url=f"http://127.0.0.1:{cong}", timeout=300, trust_env=False)
    h.post("/api/dang-nhap", json={"ten": "Tâm", "mat_khau": "mat khau thu"}).raise_for_status()  # tài khoản của dữ liệu mẫu
    return h


def hoi(h: httpx.Client, cau: str, can: list[str]) -> dict:
    ht = h.post("/api/hoi-thoai", json={}).raise_for_status().json()["ma"]
    dau, chu, vong, dang, luc = time.monotonic(), "", [], set(), 0.0
    ra = {"buoc_dau": None, "chu_dau": None, "dap": None, "cong_cu": 0.0, "buoc": []}
    gio = lambda: time.monotonic() - dau
    ma = h.post(f"/api/hoi-thoai/{ht}/tin", json={"chu": cau, "tep": []}).raise_for_status().json()["tin_zero"]["ma"]
    da = set()
    with h.stream("GET", f"/api/tin/{ma}/dong?tu=1") as r:
        for d in r.iter_lines():
            if not d.strip():
                continue
            s, nay = json.loads(d), gio()
            match s["kieu"]:
                case "buoc":
                    b = s["buoc"]
                    if b["trang_thai"] == "dang" and b["ma"] not in da:
                        if not dang:
                            vong.append(round(nay - luc, 1))
                        da.add(b["ma"])
                        dang.add(b["ma"])
                        ra["buoc_dau"] = ra["buoc_dau"] or nay
                        luc_goi = nay
                    if b["trang_thai"] == "dang":
                        luc_goi = nay  # tham số viết xong ở lần báo cuối, từ đó mới là giờ của công cụ
                    elif b["ma"] in dang:
                        dang.discard(b["ma"])
                        ra["buoc"].append(b["nhan"])
                        if not dang:
                            ra["cong_cu"] += nay - luc_goi
                            luc = nay
                case "chu":
                    if ra["chu_dau"] is None:
                        ra["chu_dau"] = nay
                        vong.append(round(nay - luc, 1))
                    chu += s["them"]
                case "chu_moi":
                    chu, ra["chu_dau"], ra["dap"] = "", None, None
                case "chu_sua":
                    chu = s["chu"]
                case "kiem" if "het_viet" not in ra:
                    ra["het_viet"] = nay
                case "xong":
                    tin = s["tin"]
                    break
            if ra["dap"] is None and chu and all(re.search(c, chu) for c in can):
                ra["dap"] = nay
    het = gio()
    return {**ra, "xong": het, "het_viet": ra.get("het_viet", het), "vong": vong, "tra": tin["chu"], "chu": len(re.findall(r"\w[\w.,]*", tin["chu"])), "trang_thai": tin["trang_thai"],
            "kiem": (tin["kiem"] or {}).get("ket_qua"), "ma": ma, "dung": all(re.search(c, tin["chu"]) for c in can)}


def giua(ds: list, truong: str) -> float | None:
    so = [d[truong] for d in ds if d[truong] is not None]
    return st.median(so) if so else None


def viet(x) -> str:
    return "  -  " if x is None else f"{x:5.1f}"


def main() -> None:
    d = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    d.add_argument("cong", nargs="+", type=int)
    d.add_argument("--lap", type=int, default=3)
    d.add_argument("--cau", action="append", help="chỉ hỏi câu có tên này, ghi nhiều lần được")
    d.add_argument("--hoi", action="append", help="hỏi câu này thay cho tám câu sẵn, không đối chiếu đáp số")
    d.add_argument("--ghi", help="ghi mọi số đo và câu trả lời ra tệp này")
    v = d.parse_args()
    cau = {c[:13]: (c, []) for c in v.hoi} if v.hoi else {k: c for k, c in CAU.items() if not v.cau or k in v.cau}
    may, kq = {c: vao(c) for c in v.cong}, {c: {k: [] for k in cau} for c in v.cong}
    for h in may.values():
        hoi(h, "Chào", [])  # lần đầu ghi bộ nhớ đệm của hãng, không tính
    for lan in range(v.lap):
        for k, (chu, can) in cau.items():
            for c in v.cong[::-1] if lan % 2 else v.cong:
                r = hoi(may[c], chu, can)
                kq[c][k].append(r)
                print(f"{c} {k:<13} bước đầu {viet(r['buoc_dau'])} chữ đầu {viet(r['chu_dau'])} đáp số {viet(r['dap'])} hết viết {viet(r['het_viet'])} xong {viet(r['xong'])} công cụ {r['cong_cu']:.1f} vòng {r['vong']} "
                      f"{r['chu']} chữ{'' if r['dung'] else ' THIẾU ĐÁP SỐ'} {r['trang_thai']} {r['kiem'] or ''} | {'; '.join(r['buoc'])}")
                if v.ghi:
                    with open(v.ghi, "w", encoding="utf-8") as f:
                        json.dump(kq, f, ensure_ascii=False, indent=1)
    print("\nTrung vị, giây")
    for c in v.cong:
        print(f"Cổng {c}\n{'câu':<14}{'bước đầu':>9}{'chữ đầu':>9}{'đáp số':>9}{'xong':>7}{'lần gọi':>9}{'vòng':>6}{'số chữ':>8}  đúng")
        for k, ds in kq[c].items():
            print(f"{k:<14}{viet(giua(ds, 'buoc_dau')):>9}{viet(giua(ds, 'chu_dau')):>9}{viet(giua(ds, 'dap')):>9}{viet(giua(ds, 'xong')):>7}{st.median(len(x['buoc']) for x in ds):>9.0f}{st.median(len(x['vong']) for x in ds):>6.0f}"
                  f"{st.median(x['chu'] for x in ds):>8.0f}  {sum(x['dung'] for x in ds)}/{len(ds)}")
        print(f"{'cả bộ':<14}" + "".join(f"{viet(st.median(giua(ds, t) for ds in kq[c].values() if giua(ds, t) is not None)):>{r}}" for t, r in (("buoc_dau", 9), ("chu_dau", 9), ("dap", 9), ("xong", 7))))


if __name__ == "__main__":
    main()
