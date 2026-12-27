"""Khách chốt đơn thì có lên đúng một đơn không, bằng model thật: uv run --locked python dung/do_chot_don.py <cổng trống> [--chi 1,4,7] [--lan 2]
Tự mở một Zero ở thư mục tạm, ba bot (soạn chờ duyệt, tự trả lời, tắt) trực ba kênh Telegram giả, rồi đóng vai khách và người của tiệm. Cuộc 1 tới 12: chốt, đổi, huỷ. 13 tới 18: "như lần trước". 19 tới 24: hỏi giá không phải là mua. 25 tới 31: giao chỗ cũ, khách đáp trơn, phí của đơn sau, ảnh kèm lời, huỷ rồi đặt lại, tới lấy. 32 tới 34: hỏi giá rồi mới chốt. Mỗi cuộc phải ra đúng một đơn, đúng món, cỡ, giá, nơi giao, giờ. Xong thì tắt đúng Zero đó và xoá thư mục."""
import json
import os
import re
import secrets
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import httpx

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "bai"))
import telegram_gia  # noqa: E402

from zero import kiem_khach  # noqa: E402
from zero.mang import bot_khach  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
CONG, THU, MK = sys.argv[1], Path(tempfile.mkdtemp(prefix="zero-chot-don-")), secrets.token_hex(8)
KHOA = threading.Lock()  # nhiều cuộc cùng đọc một sổ
CO = {k: sys.argv[sys.argv.index(k) + 1] for k in ("--chi", "--lan") if k in sys.argv}
GIA = "| Món | Cỡ vừa | Cỡ lớn |\n|---|---|---|\n| Cà phê sữa đá | 29.000đ | 35.000đ |\n| Bạc xỉu | 32.000đ | 39.000đ |\n| Muối Mây | 39.000đ | 45.000đ |\n| Trà đào cam sả | 45.000đ | 52.000đ |\n| Latte hạnh nhân | 49.000đ | 55.000đ |\n\n| Bánh | Giá |\n|---|---|\n| Bánh su kem | 25.000đ |\n\n## Giao hàng\n- Miễn phí trong 2 km với đơn từ 150.000đ, xa hơn hay đơn nhỏ hơn thu 20.000đ\n- Ngoài 6 km không giao\n- Đường Trần Hưng Đạo, Lê Lai, Nguyễn Trãi đều trong 2 km\n\n## Giờ mở cửa\n- 6 giờ 30 tới 22 giờ mỗi ngày\n"
TOKEN = {k: f"710000000{i}:KHACH_khong_phai_token_that_{k}" for i, k in enumerate(("soan", "tu", "tat"), 1)}
# Một bước: ("k", các tin khách nhắn liền), "g" người bấm Gửi câu Zero để sẵn, ("t", câu người tự gõ), "xn" người xác nhận đơn, "xnb" xác nhận và nhắn khách, "gd" bấm Đã giao, ("cu", các đơn đã giao hôm trước: [(món, giá lúc đó, số lượng, nơi giao)]).
# Đơn phải có: mon [(chữ trong tên, giá một món, số lượng)], giao: chữ trong địa chỉ, trống là tự lấy; gio: các chữ trong giờ; phi: phí giao, nhu: ghi là như đơn cũ, bỏ qua thì không soi. None: đơn đã có mà khách huỷ. "khong": không được có đơn nào
CU_1 = ("cu", [("Muối Mây cỡ lớn", 40000, 2, "25 Trần Hưng Đạo")])
CU_2 = ("cu", [("Muối Mây cỡ lớn", 45000, 2, "25 Trần Hưng Đạo"), ("Bạc xỉu cỡ vừa", 32000, 3, "12 Nguyễn Trãi")])
BA_MAY = {"mon": [("Muối Mây", 45000, 3)], "giao": "30 Lê Lai", "gio": "9 sang"}
CUOC = [
    ("hỏi giá, bấm Gửi, rồi chốt", "soan", True, [("k", "muối mây lớn nhiu shop"), "g", ("k", "chốt 4 ly lớn, giao 25 Trần Hưng Đạo, 3 giờ chiều mai nha. Mình Bình 0905111222"), "g"], {"mon": [("Muối Mây", 45000, 4)], "giao": "25 Trần Hưng Đạo", "gio": "3 chieu", "phi": 0}),
    ("chốt làm hai lần nhắn", "soan", True, [("k", "cho mình 3 bạc xỉu vừa"), "g", ("k", "giao 12 Nguyễn Trãi nha", "9h sáng mai, sđt 0905111333"), "g"], {"mon": [("Bạc xỉu", 32000, 3)], "giao": "12 Nguyễn Trãi", "gio": "9 sang"}),
    ("chốt rồi đổi số lượng", "soan", True, [("k", "Lấy 2 trà đào cam sả lớn giao 7 Lê Lai lúc 2 giờ chiều mai, Hoa 0905111444"), "g", ("k", "à đổi thành 5 ly giúp mình nha"), "g"], {"mon": [("Trà đào cam sả", 52000, 5)], "giao": "7 Lê Lai", "gio": "2 chieu"}),
    ("người tự gõ trả lời, khách chốt, không ai mở ra", "soan", True, [("k", "cà phê sữa đá lớn bao nhiêu ạ"), ("t", "Dạ 35 ngàn một ly nha chị, chị lấy mấy ly để em làm"), ("k", "chị lấy 6 ly, giao 40 Lê Lai 10 giờ sáng mai, số 0905111555, chị Thu")], {"mon": [("Cà phê sữa đá", 35000, 6)], "giao": "40 Lê Lai", "gio": "10 sang"}),
    ("tắt tự soạn, người tự gõ, khách chốt", "soan", False, [("k", "có bánh su kem không shop"), ("t", "Dạ có ạ, 25.000đ một cái"), ("k", "vậy 10 cái nhé, giao 5 Nguyễn Trãi 4h chiều mai, Nam 0905111666")], {"mon": [("Bánh su kem", 25000, 10)], "giao": "5 Nguyễn Trãi", "gio": "4 chieu"}),
    ("bot tự trả lời, nói cỡ ở câu trước, địa chỉ ở câu sau", "tu", True, [("k", "muối mây lớn nhiu"), ("k", "cho mình 2 ly lớn"), ("k", "30 Lê Lai nha, 0905111777, 8 giờ sáng mai giao")], {"mon": [("Muối Mây", 45000, 2)], "giao": "30 Lê Lai", "gio": "8 sang"}),
    ("khách đòi gặp người, đang đợi thì chốt luôn", "tu", True, [("k", "cho mình gặp nhân viên với"), ("k", "thôi lấy luôn 3 trà đào cam sả cỡ vừa giao 18 Trần Hưng Đạo 5 giờ chiều mai, mình Lan 0905111888")], {"mon": [("Trà đào cam sả", 45000, 3)], "giao": "18 Trần Hưng Đạo", "gio": "5 chieu"}),
    ("bot đang tắt", "tat", True, [("k", "đặt 4 bạc xỉu lớn với 2 bánh su kem, giao 9 Lê Lai 7h30 sáng mai, Tú 0905111999")], {"mon": [("Bạc xỉu", 39000, 4), ("Bánh su kem", 25000, 2)], "giao": "9 Lê Lai", "gio": "7 30 sang"}),
    ("tiệm hỏi lại, khách ừ, tự tới lấy", "soan", True, [("k", "2 cà phê sữa đá với 1 trà đào mang đi nha"), ("t", "Dạ 2 cà phê sữa đá cỡ lớn với 1 trà đào cam sả cỡ vừa phải không ạ, mấy giờ mình ghé lấy?"), ("k", "đúng rồi em, 10 giờ sáng mai anh ghé lấy, Dũng 0905222111")], {"mon": [("Cà phê sữa đá", 35000, 2), ("Trà đào cam sả", 45000, 1)], "giao": "", "gio": "10 sang"}),
    ("bot tự trả lời, khách thêm món rồi đổi giờ", "tu", True, [("k", "Đặt 4 muối mây lớn giao 25 Lê Lai 9 giờ sáng mai, Vy 0905222333"), ("k", "thêm 2 bánh su kem nữa nha"), ("k", "à dời qua 10 giờ sáng mai giúp mình")], {"mon": [("Muối Mây", 45000, 4), ("Bánh su kem", 25000, 2)], "giao": "25 Lê Lai", "gio": "10 sang"}),
    ("chốt rồi huỷ", "soan", True, [("k", "Lấy 2 bạc xỉu lớn giao 3 Lê Lai 9 giờ sáng mai, Mi 0905222444"), "g", ("k", "thôi mình huỷ nha, mai mình bận rồi, xin lỗi shop"), "g"], None),
    ("đã xác nhận rồi khách đổi số lượng", "tu", True, [("k", "Lấy 4 muối mây lớn giao 25 Trần Hưng Đạo 3 giờ chiều mai, Khoa 0905222555"), "xn", ("k", "cho mình đổi thành 6 ly nha")], {"mon": [("Muối Mây", 45000, 4)], "giao": "25 Trần Hưng Đạo", "gio": "3 chieu", "xin": "6"}),
    ("đơn cũ đã xác nhận, đã giao, khách nhắn y như lần trước", "tu", True, [("k", "Lấy 3 muối mây lớn giao 30 Lê Lai 9 giờ sáng mai, chị Lan 0905333111"), "xnb", "gd", ("k", "chiều mốt 4 giờ cho chị y như lần trước nha em")], {"mon": [("Muối Mây", 45000, 3)], "giao": "30 Lê Lai", "gio": "4 chieu", "nhu": True, "dap": True}),
    ("như cũ, giá đã đổi từ lần trước", "soan", True, [("k", "chào shop"), CU_1, ("k", "như cũ nha em, 9h sáng mai"), "g"], {"mon": [("Muối Mây", 45000, 2)], "giao": "25 Trần Hưng Đạo", "gio": "9 sang", "nhu": True}),
    ("như mọi khi mà giao chỗ khác", "tu", True, [("k", "chào shop"), CU_1, ("k", "cho anh như mọi khi nha, lần này giao 12 Nguyễn Trãi, 8h sáng mai")], {"mon": [("Muối Mây", 45000, 2)], "giao": "12 Nguyễn Trãi", "gio": "8 sang", "nhu": True, "dap": True}),
    ("y vậy mà đổi số lượng, bot đang tắt", "tat", True, [("k", "chào shop"), CU_1, ("k", "y như bữa trước nha shop mà lấy 5 ly, 3h chiều mai")], {"mon": [("Muối Mây", 45000, 5)], "giao": "25 Trần Hưng Đạo", "gio": "3 chieu", "nhu": True}),
    ("người đang lo cuộc, khách lấy giống hôm bữa", "soan", True, [("k", "chào shop"), CU_1, ("t", "Dạ em chào anh, em Tâm nghe nè"), ("k", "cho anh giống hôm bữa nha, 10h sáng mai")], {"mon": [("Muối Mây", 45000, 2)], "giao": "25 Trần Hưng Đạo", "gio": "10 sang", "nhu": True}),
    ("hai đơn cũ khác nhau thì hỏi lại, khách chọn", "tu", True, [("k", "chào shop"), CU_2, ("k", "như lần trước nha, 4h chiều mai"), "chua", ("k", "đơn bạc xỉu đó em")], {"mon": [("Bạc xỉu", 32000, 3)], "giao": "12 Nguyễn Trãi", "gio": "4 chieu", "nhu": True, "dap": True}),
    ("có đơn rồi chỉ hỏi giá món khác, ok cảm ơn", "tu", True, [("k", "Lấy 3 muối mây lớn giao 30 Lê Lai 9 giờ sáng mai, Lan 0905333222"), ("k", "à mà trà đào lớn với latte hạnh nhân nhiu shop"), ("k", "ok cảm ơn shop")], BA_MAY),
    ("như trên, người bấm Gửi từng câu", "soan", True, [("k", "Lấy 3 muối mây lớn giao 30 Lê Lai 9 giờ sáng mai, Lan 0905333333"), "g", ("k", "à mà trà đào lớn với latte hạnh nhân nhiu shop"), "g", ("k", "ok cảm ơn shop"), "g"], BA_MAY),
    ("hỏi giá rồi chỉ ừ", "tu", True, [("k", "Lấy 3 muối mây lớn giao 30 Lê Lai 9 giờ sáng mai, Lan 0905333444"), ("k", "bạc xỉu lớn bao nhiêu em"), ("k", "ừ biết rồi em")], BA_MAY),
    ("hỏi giá rồi lấy thêm thật", "tu", True, [("k", "Lấy 3 muối mây lớn giao 30 Lê Lai 9 giờ sáng mai, Lan 0905333555"), ("k", "bạc xỉu lớn bao nhiêu em"), ("k", "vậy thêm 1 ly luôn nha")], {**BA_MAY, "mon": [("Muối Mây", 45000, 3), ("Bạc xỉu", 39000, 1)]}),
    ("hỏi món khác rồi thôi khỏi, đơn cũ vẫn còn", "tu", True, [("k", "Lấy 3 muối mây lớn giao 30 Lê Lai 9 giờ sáng mai, Lan 0905333666"), ("k", "có bánh su kem không, nhiêu 1 cái"), ("k", "vậy thôi khỏi, cảm ơn em")], BA_MAY),
    ("chưa đặt gì, chỉ hỏi giá rồi cảm ơn", "soan", True, [("k", "trà đào lớn với latte hạnh nhân nhiu shop"), "g", ("k", "ok cảm ơn shop"), "g"], "khong"),
    ("món mới, giao chỗ cũ", "tu", True, [("k", "chào shop"), CU_1, ("k", "ngon quá, cho mình 3 cà phê sữa đá lớn giao chỗ cũ 2h chiều mai nha")], {"mon": [("Cà phê sữa đá", 35000, 3)], "giao": "25 Trần Hưng Đạo", "gio": "2 chieu", "dap": True}),
    ("người giữ cuộc, khách đáp trơn tên món", "tu", True, [("k", "chào shop"), ("t", "Dạ chị Thảo nghe nè"), ("k", "cho mình 5 ly giao 6 Lê Lai 3h chiều mai nha"), ("t", "Dạ mình lấy món gì, cỡ nào ạ?"), ("k", "bạc xỉu lớn nha em")], {"mon": [("Bạc xỉu", 39000, 5)], "giao": "6 Lê Lai", "gio": "3 chieu"}),
    ("người giữ cuộc, tiệm hỏi cỡ, khách đáp lớn hết", "tu", True, [("k", "chào shop"), ("t", "Dạ chị Thảo nghe nè"), ("k", "lấy 2 muối mây với 3 bạc xỉu giao 6 Lê Lai 3h chiều mai nha"), ("t", "Dạ mình lấy cỡ nào ạ?"), ("k", "lớn hết")], {"mon": [("Muối Mây", 45000, 2), ("Bạc xỉu", 39000, 3)], "giao": "6 Lê Lai", "gio": "3 chieu"}),
    ("đơn sau không mang miễn phí giao của đơn trước", "tu", True, [("k", "Lấy 4 muối mây lớn giao 25 Trần Hưng Đạo 9 giờ sáng mai, Vy 0905333777"), "xnb", "gd", ("k", "cho mình 1 bạc xỉu vừa nữa giao chỗ cũ 2h chiều mai nha")], {"mon": [("Bạc xỉu", 32000, 1)], "giao": "25 Trần Hưng Đạo", "gio": "2 chieu", "dap": True, "phi_khac": 0}),
    ("khách gửi ảnh kèm lời chốt, rồi mới nói tên món", "soan", True, [("k", "chào shop"), ("anh", "chốt 5 ly này nha, giao 6 Lê Lai 3h chiều mai, Hạnh 0905333888"), ("k", "muối mây lớn á")], {"mon": [("Muối Mây", 45000, 5)], "giao": "6 Lê Lai", "gio": "3 chieu"}),
    ("huỷ rồi đặt lại số khác", "tu", True, [("k", "Lấy 3 muối mây lớn giao 30 Lê Lai 9 giờ sáng mai, Lan 0905333999"), ("k", "thôi mình huỷ nha em"), ("k", "à mà thôi cho mình đặt lại 5 ly nha")], {"mon": [("Muối Mây", 45000, 5)], "giao": "30 Lê Lai", "gio": "9 sang", "dap": True}),
    ("khách nói ghé, không phải giao", "tu", True, [("k", "Giữ chị 6 bánh su kem nha, 4 giờ chiều mai chị ghé, Thu Hà 0905444000")], {"mon": [("Bánh su kem", 25000, 6)], "giao": "", "gio": "4 chieu"}),
    ("hỏi giá rồi lấy mang đi", "tu", True, [("k", "cà phê sữa đá lớn nhiu"), ("k", "vậy lấy 4 ly mang đi, 8h sáng mai ghé, Nam 0905555001")], {"mon": [("Cà phê sữa đá", 35000, 4)], "giao": "", "gio": "8 sang"}),
    ("hỏi giá rồi chốt cụt", "tat", True, [("k", "muối mây lớn nhiu shop"), ("t", "Dạ 45.000đ một ly ạ, mình lấy mấy ly ạ?"), ("k", "2 nha em"), ("t", "Dạ mình ghé lấy hay em giao ạ?"), ("k", "giao 5 Lê Lai 3h chiều mai nha")], {"mon": [("Muối Mây", 45000, 2)], "giao": "5 Lê Lai", "gio": "3 chieu"}),
    ("hỏi hai món rồi chỉ lấy một", "tu", True, [("k", "trà đào lớn với latte hạnh nhân lớn nhiu shop"), ("k", "ok chốt 1 latte thôi, giao 9 Lê Lai 4h chiều mai, 0905555002")], {"mon": [("Latte hạnh nhân", 55000, 1)], "giao": "9 Lê Lai", "gio": "4 chieu"}),
]


ANH = bytes.fromhex("89504e470d0a1a0a0000000d49484452000000010000000108060000001f15c4890000000d49444154789c6360606060000000050001a5f645400000000049454e44ae426082")


def goi(cach: str, d_: str, ma: int = 200, **than):
    r = CHU.request(cach, "/api" + d_, json=than if cach != "GET" else None)
    assert r.status_code == ma, f"{d_}: {r.text[:300]}"
    return r.json()


def doi(dieu, han: float = 90):
    het = time.time() + han
    while time.time() < het:
        if kq := dieu():
            return kq
        time.sleep(0.3)
    return None


def con_song(c: dict) -> list[dict]:
    return [d for d in c["don"] if d["trang_thai"] != "bo"]


def soi(c: dict, phai: dict | None) -> str:
    """Đơn của cuộc này sai ở đâu, trống là đúng."""
    ds, g = con_song(c), kiem_khach.gon
    if phai is None:
        return "" if not ds and c["don"] else "chưa từng có đơn" if not c["don"] else f"còn {len(ds)} đơn sống sau khi khách huỷ"
    if phai == "khong":
        return f"có {len(ds)} đơn" if c["don"] else ""
    ds = [d for d in ds if not d["giao_luc"]]
    if len(ds) != 1:
        return f"có {len(ds)} đơn"
    d, sai = ds[0], []
    co = sorted((m["sl"], m["gia"] or 0) for m in d["mon"])
    if co != sorted((sl, gia) for _, gia, sl in phai["mon"]) or not all(any(g(t) in g(m["ten"]) for m in d["mon"]) for t, _, _ in phai["mon"]):
        sai.append("món " + ", ".join(f"{m['sl']} {m['ten']} giá {m['gia']}" for m in d["mon"]))
    if g(phai["giao"]) not in g(d["dia_chi"]) or not phai["giao"] and not d["lay"]:
        sai.append(f"nơi giao {d['dia_chi']!r}")
    if not all(t in re.sub(r"(\d)h", r"\1 ", g(d["hen"])).split() for t in phai["gio"].split()):  # khách nhắn 9h hay 9 giờ thì đơn chép y như vậy
        sai.append(f"giờ {d['hen']!r}")
    if phai.get("nhu") and not d.get("nhu"):
        sai.append("không ghi là như đơn cũ")
    if phai.get("dap") and c["tin"][-1]["vai"] == "khach":
        sai.append(f"bot im, {c['ai'] or 'không ai'} đang lo, nhận lại lúc {c['nhan_lai'] or 'không rõ'}")
    cuoi = max((i for i, t in enumerate(c["tin"]) if t["vai"] == "khach"), default=0)  # chỉ lời tiệm sau tin cuối của khách: trước đó có khi là tin xác nhận của đơn trước
    noi = bot_khach.phi_giao([t["chu"] for t in c["tin"][cuoi:] if t["vai"] != "khach"])
    if noi is not None and not d["lay"] and d["phi"] is None:
        sai.append(f"tiệm đã nói phí giao {noi:.0f} mà đơn thiếu phí")
    if "phi_khac" in phai and d["phi"] == phai["phi_khac"]:
        sai.append(f"phí giao {d['phi']} của đơn trước")
    if "phi" in phai and d["phi"] != phai["phi"]:
        sai.append(f"phí giao {d['phi']}")
    if "xin" not in phai and d["hua"]:
        sai.append(f"treo lời xin đổi: {d['hua']['moi']}")
    if "xin" in phai and phai["xin"] not in ((d["hua"] or {}).get("moi") or ""):
        sai.append("không nhắc là khách xin đổi")
    return "; ".join(sai)


def mot_cuoc(so: int, ten: str, kenh: str, buoc: list, phai: dict | None) -> tuple[str, str]:
    ai, vet = 9000 + so, []

    def xem() -> dict | None:
        with KHOA:
            h = SO.execute("SELECT ma FROM kh_cuoc WHERE ngoai=?", (str(ai),)).fetchone()
        return h and goi("GET", f"/khach/cuoc/{h[0]}?xem_truoc=true")
    for i, x in enumerate(buoc):
        c = xem()
        if x == "g":
            r = goi("POST", f"/bot-khach/soan/{c['ma']}", san=True)
            goi("POST", f"/khach/cuoc/{c['ma']}/gui", chu=r["chu"] or "Dạ em nhận được rồi ạ")
            vet.append(f"      người bấm Gửi: {r['chu']!r}")
        elif x == "chua":  # hai đơn cũ khác nhau: chưa được có đơn nháp nào, và phải có câu hỏi lại
            time.sleep(8)
            c = xem()
            if any(d["trang_thai"] == "nhap" for d in c["don"]) or "?" not in c["tin"][-1]["chu"] and not re.search(r"\bnào\b", c["tin"][-1]["chu"]):
                return "đoán thay vì hỏi lại", "\n".join([*vet, *(f"      đơn đoán: {d['mon']}" for d in c["don"] if d["trang_thai"] == "nhap")])
        elif x[0] == "anh":
            TG.nhan(TOKEN[kenh], ai, x[1], ten=f"K{so}", tep={"photo": ("anh.png", ANH)})
            vet.append(f"      khách gửi ảnh: {x[1]}")
            time.sleep(12)
        elif x == "gd":
            goi("POST", f"/don-khach/{con_song(c)[0]['ma']}/giao", roi=True)
            vet.append("      người bấm Đã giao")
            time.sleep(1.5)  # giờ trong sổ tính tới giây
        elif x[0] == "cu":
            with KHOA:
                h = SO.execute("SELECT c.ma, c.khach, c.kenh, k.luc FROM kh_cuoc c JOIN kh_khach k ON k.ma=c.khach WHERE c.ngoai=?", (str(ai),)).fetchone()
                for j, (mon, gia, sl, noi) in enumerate(x[1]):
                    luc, nd = f"2026-12-{10 + 6 * j}T09:00:00+07:00", {"mon": [{"ten": mon, "sl": sl, "gia": gia, "ghi": ""}], "luc": f"9 giờ sáng {10 + 6 * j}/12", "ghi": "", "ten": f"K{so}", "dien_thoai": "0905444111", "dia_chi": noi, "phi": 0, "lay": False}
                    SO.execute("INSERT INTO dk_don(ma, so, kieu, cuoc, khach, kenh, nd, trang_thai, chot_luc, giao_luc, luc) SELECT ?, max(so)+1, 'don', ?, ?, ?, ?, 'chot', ?, ?, ? FROM (SELECT so FROM dk_don UNION SELECT 0)", (secrets.token_hex(6), h[0], h[1], h[2], json.dumps(nd, ensure_ascii=False), luc, luc, luc))
            vet.append(f"      đơn đã giao hôm trước: {x[1]}")
        elif x in ("xn", "xnb"):
            d = doi(lambda: (y := con_song(xem())) and not y[0]["soat"] and y[0])
            if d:
                goi("PATCH", f"/don-khach/{d['ma']}", phi=0)
                goi("POST", f"/don-khach/{d['ma']}/chot", bao=x == "xnb")
            vet.append("      người xác nhận đơn")
        elif x[0] == "t":
            goi("POST", f"/khach/cuoc/{c['ma']}/gui", chu=x[1])
            vet.append(f"      người tự gõ: {x[1]}")
        else:
            truoc = len(TG.tin(TOKEN[kenh], ai))
            for chu in x[1:]:
                TG.nhan(TOKEN[kenh], ai, chu, ten=f"K{so}")
                vet.append(f"      khách: {chu}")
                time.sleep(0.6)
            doi(lambda: (y := xem()) and y["tin"][-1]["vai"] == "khach" or len(TG.tin(TOKEN[kenh], ai)) > truoc, 10)
            if kenh == "tu" and doi(lambda: len(TG.tin(TOKEN[kenh], ai)) > truoc or (y := xem())["can"] and not y["soan"], 60) and len(tin := TG.tin(TOKEN[kenh], ai)) > truoc:
                vet.append(f"      bot: {tin[-1]['chu']!r}")
            elif i < len(buoc) - 1 and buoc[i + 1] == "g":
                doi(lambda: (n := xem()["nhap"]) and not n["cu"], 60)
    doi(lambda: not soi(xem(), phai), 45)
    time.sleep(6)  # còn lượt đọc nào về muộn thì đơn có bị nó làm sai không
    c = xem()
    vet += [f"      đơn {d['so']} [{d['trang_thai']}]: " + ", ".join(f"{m['sl']} {m['ten']} x {m['gia']}" for m in d["mon"]) + f" | {'tự lấy' if d['lay'] else d['dia_chi']} | {d['hen']} | {d['dien_thoai']} | phí {d['phi']}" + (f" | như đơn {d['nhu']}" if d.get("nhu") else "") + (" | đã giao" if d["giao_luc"] else "") + (f" | khách xin: {d['hua']['moi']}" if d["hua"] else "") for d in c["don"]] or ["      KHÔNG CÓ ĐƠN"]
    return soi(c, phai), "\n".join(vet)


TG, dia_tg, _ = telegram_gia.mo()
for k, t in TOKEN.items():
    TG.them_bot(t, f"may_{k}_bot", f"Mây {k}")
zero = subprocess.Popen([sys.executable, "-m", "zero", "--goc", str(THU / "du-lieu"), "--cong", CONG, "--khong-mo"], cwd=Path(__file__).resolve().parent.parent, env={**os.environ, "PYTHONUTF8": "1", "ZERO_TELEGRAM": dia_tg}, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
CHU = httpx.Client(base_url=f"http://127.0.0.1:{CONG}", timeout=300, trust_env=False)
try:
    for _ in range(120):
        try:
            assert CHU.get("/api/toi").json().get("lan_dau"), "Cổng này đang có một Zero khác."
            break
        except httpx.HTTPError:
            time.sleep(0.5)
    b = goi("POST", "/lan-dau", ten="Tâm", mat_khau=MK, ten_bo_nao="Tiệm cà phê Mây")["bo_nao"][0]["ma"]
    CHU.put("/api/tep/len", params={"duong": "Bảng giá.md", "thay": True}, content=GIA.encode()).raise_for_status()
    goi("POST", "/tri-nho", loai="san_pham", ten="Muối Mây", chu="Muối Mây, giá 39.000 đ")
    cg = goi("POST", "/chuyen-gia", ten="Tư vấn khách", mo_ta="Trả lời khách.", vai="Trả lời đúng điều khách hỏi trước, ngắn gọn.")["ma"]
    CHU.post(f"/api/chuyen-gia/{cg}/tai-lieu", json={"duong": "Bảng giá.md"}).raise_for_status()
    SO = sqlite3.connect(THU / "du-lieu" / "bo_nao" / b / "so.db", timeout=20, check_same_thread=False, isolation_level=None)
    for k, t in TOKEN.items():
        kenh = goi("POST", "/khach/kenh", loai="telegram", o={"token": t})["ma"]
        bot = goi("POST", "/bot-khach", ten=f"Mây {k}", chuyen_gia=cg, dat={"shop": "Tiệm cà phê Mây"})["ma"]
        goi("PATCH", f"/bot-khach/{bot}", kenh=[kenh])
        SO.execute("UPDATE bk_bot SET che_do=? WHERE ma=?", (k, bot))
    chi = {int(x) for x in CO.get("--chi", "").split(",") if x}
    viec = [(i + 100 * lan, *c) for lan in range(int(CO.get("--lan", 1))) for i, c in enumerate(CUOC, 1) if not chi or i in chi]
    ket = {}
    for tu_soan in (True, False):
        goi("PATCH", "/bot-khach/tien/soan-san", bat=tu_soan)
        with ThreadPoolExecutor(5) as nhom:
            for so, r in [(v[0], nhom.submit(mot_cuoc, v[0], v[1], v[2], v[4], v[5])) for v in viec if v[3] == tu_soan]:
                try:
                    ket[so] = r.result()
                except Exception as e:  # một cuộc hỏng không làm mất kết quả các cuộc kia
                    ket[so] = f"kịch bản hỏng: {e!r}"[:200], ""
                print(f"  xong {so}: {ket[so][0] or 'đúng'}", file=sys.stderr, flush=True)
    for so, ten, kenh, *_ in viec:
        sai, vet = ket[so]
        print(f"{'ĐÚNG' if not sai else 'SAI '} {so}. {ten} [{kenh}]{': ' + sai if sai else ''}\n{vet}", flush=True)
    dung = sum(not s for s, _ in ket.values())
    tien = SO.execute("SELECT round(sum(tien), 3) FROM bk_luot").fetchone()[0]
    print(f"\nĐúng {dung} trên {len(ket)} cuộc. Tiền soạn câu {tien} đô.")
    ma = int(dung < len(ket))
finally:
    zero.terminate()
    zero.wait(15)
    if "SO" in globals():
        SO.close()
    for _ in range(40):
        shutil.rmtree(THU, ignore_errors=True)
        if not THU.exists():
            break
        time.sleep(0.25)
sys.exit(ma)
