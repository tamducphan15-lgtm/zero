"""Khách chốt đơn thì có lên đúng một đơn không, bằng model thật: uv run --locked python dung/do_chot_don.py <cổng trống> [--chi 1,4,7] [--lan 2]
Tự mở một Zero ở thư mục tạm, ba bot trực ba kênh ("soan": người trực bấm Gửi ở đúng các bước ghi "g"; "tu": người trực bấm Gửi ngay mọi câu để sẵn; "tat": bot tắt) trên Telegram giả, rồi đóng vai khách và người của tiệm. Cuộc 1 tới 12: chốt, đổi, huỷ. 13 tới 18: "như lần trước". 19 tới 24: hỏi giá không phải là mua. 25 tới 31: giao chỗ cũ, khách đáp trơn, phí của đơn sau, ảnh kèm lời, huỷ rồi đặt lại, tới lấy. 32 tới 34: hỏi giá rồi mới chốt. 35 tới 40: tiệm nêu trọn đơn rồi khách ừ, thả 👍 hay nhãn dán, phải có đơn. 41 tới 46: tiệm mới báo giá một món mà khách ừ, phải hỏi lại chứ chưa có đơn, khách đáp số thì đơn lên. 47 tới 50: hỏi giá rồi cảm ơn, để tính, không được có đơn. 51 tới 60: hỏi giá kèm số lượng, nơi giao rồi hoãn, không được có đơn. 61, 62: hoãn rồi lần sau mới chốt, đơn phải đủ. 63 tới 65: chỉ hỏi giá rồi im. 66 tới 75: nghe giá rồi chốt. 76 tới 81: một món lấy hai cỡ, nhắn thêm giờ hay thêm một cỡ nữa, dòng cũ phải còn. 82 tới 84: món bảng giá không có vẫn vào đơn, thiếu giá, có dấu người xem. 85, 86: hẹn thứ mấy tuần sau thì đơn có ngày thật. 87, 88: cỡ nói liền tên món, "ly bự". 89: khách nhắn tiếng Anh vẫn được đáp. 90, 91: gọi cho cả nhà "như chị". 92: hỏi còn không chung câu đặt, tiệm mời thêm món, đơn vẫn đủ. Mỗi cuộc phải ra đúng một đơn, đúng món, cỡ, giá, nơi giao, giờ. Xong thì tắt đúng Zero đó và xoá thư mục."""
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
from datetime import datetime, timedelta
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
# Một bước: ("k", các tin khách nhắn liền), "g" người bấm Gửi câu Zero để sẵn, ("t", câu người tự gõ), "xn" người xác nhận đơn, "xnb" xác nhận và nhắn khách, "gd" bấm Đã giao, ("cu", các đơn đã giao hôm trước: [(món, giá lúc đó, số lượng, nơi giao)]), "nhan" khách gửi nhãn dán, "hoi" chưa được có đơn, và câu tiệm vừa nói, hay câu để sẵn cho người, phải hỏi đúng một điều là lấy mấy; "hoi_co" thì hỏi cỡ nào, "chua_don" lúc này chưa được có đơn nào.
# Đơn phải có: mon [(chữ trong tên, giá một món, số lượng)], giao: chữ trong địa chỉ, trống là tự lấy, None là khách chưa nói; gio: các chữ trong giờ, NGAY(thứ, tuần) là ngày thật như 30 12; phi: phí giao, nhu: ghi là như đơn cũ, xem: chữ trong tên món phải mang dấu người xem, bỏ qua thì không soi. giá 0 là chưa có giá. None: đơn đã có mà khách huỷ. "khong": không được có đơn nào
def NGAY(thu: int) -> str:  # thu: 0 là thứ Hai. Ngày đó của tuần sau
    d = datetime.now() + timedelta(days=thu - datetime.now().weekday() + 7)
    return f"{d.day} {d.month}"


CU_1 = ("cu", [("Muối Mây cỡ lớn", 40000, 2, "25 Trần Hưng Đạo")])
CU_2 = ("cu", [("Muối Mây cỡ lớn", 45000, 2, "25 Trần Hưng Đạo"), ("Bạc xỉu cỡ vừa", 32000, 3, "12 Nguyễn Trãi")])
BA_MAY = {"mon": [("Muối Mây", 45000, 3)], "giao": "30 Lê Lai", "gio": "9 sang"}
CUOC = [
    ("hỏi giá, bấm Gửi, rồi chốt", "soan", True, [("k", "muối mây lớn nhiu shop"), "g", ("k", "chốt 4 ly lớn, giao 25 Trần Hưng Đạo, 3 giờ chiều mai nha. Mình Bình 0905111222"), "g"], {"mon": [("Muối Mây", 45000, 4)], "giao": "25 Trần Hưng Đạo", "gio": "3 chieu", "phi": 0}),
    ("chốt làm hai lần nhắn", "soan", True, [("k", "cho mình 3 bạc xỉu vừa"), "g", ("k", "giao 12 Nguyễn Trãi nha", "9h sáng mai, sđt 0905111333"), "g"], {"mon": [("Bạc xỉu", 32000, 3)], "giao": "12 Nguyễn Trãi", "gio": "9 sang"}),
    ("chốt rồi đổi số lượng", "soan", True, [("k", "Lấy 2 trà đào cam sả lớn giao 7 Lê Lai lúc 2 giờ chiều mai, Hoa 0905111444"), "g", ("k", "à đổi thành 5 ly giúp mình nha"), "g"], {"mon": [("Trà đào cam sả", 52000, 5)], "giao": "7 Lê Lai", "gio": "2 chieu"}),
    ("người tự gõ trả lời, khách chốt, không ai mở ra", "soan", True, [("k", "cà phê sữa đá lớn bao nhiêu ạ"), ("t", "Dạ 35 ngàn một ly nha chị, chị lấy mấy ly để em làm"), ("k", "chị lấy 6 ly, giao 40 Lê Lai 10 giờ sáng mai, số 0905111555, chị Thu")], {"mon": [("Cà phê sữa đá", 35000, 6)], "giao": "40 Lê Lai", "gio": "10 sang"}),
    ("tắt tự soạn, người tự gõ, khách chốt", "soan", False, [("k", "có bánh su kem không shop"), ("t", "Dạ có ạ, 25.000đ một cái"), ("k", "vậy 10 cái nhé, giao 5 Nguyễn Trãi 4h chiều mai, Nam 0905111666")], {"mon": [("Bánh su kem", 25000, 10)], "giao": "5 Nguyễn Trãi", "gio": "4 chieu"}),
    ("người trực bấm ngay, nói cỡ ở câu trước, địa chỉ ở câu sau", "tu", True, [("k", "muối mây lớn nhiu"), ("k", "cho mình 2 ly lớn"), ("k", "30 Lê Lai nha, 0905111777, 8 giờ sáng mai giao")], {"mon": [("Muối Mây", 45000, 2)], "giao": "30 Lê Lai", "gio": "8 sang"}),
    ("khách đòi gặp người, đang đợi thì chốt luôn", "tu", True, [("k", "cho mình gặp nhân viên với"), ("k", "thôi lấy luôn 3 trà đào cam sả cỡ vừa giao 18 Trần Hưng Đạo 5 giờ chiều mai, mình Lan 0905111888")], {"mon": [("Trà đào cam sả", 45000, 3)], "giao": "18 Trần Hưng Đạo", "gio": "5 chieu"}),
    ("bot đang tắt", "tat", True, [("k", "đặt 4 bạc xỉu lớn với 2 bánh su kem, giao 9 Lê Lai 7h30 sáng mai, Tú 0905111999")], {"mon": [("Bạc xỉu", 39000, 4), ("Bánh su kem", 25000, 2)], "giao": "9 Lê Lai", "gio": "7 30 sang"}),
    ("tiệm hỏi lại, khách ừ, tự tới lấy", "soan", True, [("k", "2 cà phê sữa đá với 1 trà đào mang đi nha"), ("t", "Dạ 2 cà phê sữa đá cỡ lớn với 1 trà đào cam sả cỡ vừa phải không ạ, mấy giờ mình ghé lấy?"), ("k", "đúng rồi em, 10 giờ sáng mai anh ghé lấy, Dũng 0905222111")], {"mon": [("Cà phê sữa đá", 35000, 2), ("Trà đào cam sả", 45000, 1)], "giao": "", "gio": "10 sang"}),
    ("người trực bấm ngay, khách thêm món rồi đổi giờ", "tu", True, [("k", "Đặt 4 muối mây lớn giao 25 Lê Lai 9 giờ sáng mai, Vy 0905222333"), ("k", "thêm 2 bánh su kem nữa nha"), ("k", "à dời qua 10 giờ sáng mai giúp mình")], {"mon": [("Muối Mây", 45000, 4), ("Bánh su kem", 25000, 2)], "giao": "25 Lê Lai", "gio": "10 sang"}),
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
    ("tiệm nêu trọn đơn, khách ok e", "tat", True, [("k", "2 muối mây lớn với 1 bạc xỉu vừa ship 5 Lê Lai 3h chiều mai hết nhiu shop"), ("t", "Dạ 2 Muối Mây cỡ lớn 90.000đ với 1 Bạc xỉu cỡ vừa 32.000đ, tổng 122.000đ, giao 5 Lê Lai 3 giờ chiều mai ạ"), ("k", "ok e")], {"mon": [("Muối Mây", 45000, 2), ("Bạc xỉu", 32000, 1)], "giao": "5 Lê Lai", "gio": "3 chieu"}),
    ("tiệm nêu số lượng với tổng, chưa ai nói giao, khách 👍", "tat", True, [("k", "2 muối mây lớn hết nhiu shop"), ("t", "Dạ 2 Muối Mây cỡ lớn là 90.000đ ạ"), ("k", "👍")], {"mon": [("Muối Mây", 45000, 2)], "giao": None, "gio": ""}),
    ("bấm Gửi câu tính tổng, khách đc", "soan", True, [("k", "3 bạc xỉu lớn giao 12 Nguyễn Trãi 10h sáng mai tổng nhiêu shop"), "g", ("k", "đc")], {"mon": [("Bạc xỉu", 39000, 3)], "giao": "12 Nguyễn Trãi", "gio": "10 sang"}),
    ("bot tính tổng, khách gửi nhãn dán", "tu", True, [("k", "6 bánh su kem giao 9 Lê Lai 4h chiều mai hết nhiêu em"), "nhan"], {"mon": [("Bánh su kem", 25000, 6)], "giao": "9 Lê Lai", "gio": "4 chieu", "dap": True}),
    ("khách không gọi tên món, tiệm nêu trọn đơn, khách đc", "tat", True, [("k", "phần hai người trên fanpage thì tính sao shop"), ("t", "Dạ phần đó là 2 Cà phê sữa đá cỡ lớn với 1 Bánh su kem, tổng 95.000đ ạ"), ("k", "đc")], {"mon": [("Cà phê sữa đá", 35000, 2), ("Bánh su kem", 25000, 1)], "giao": None, "gio": ""}),
    ("bot tính tổng, khách ok em", "tu", True, [("k", "tính giúp mình 4 muối mây lớn giao 30 Lê Lai 9h sáng mai là bao nhiêu"), ("k", "ok em")], {"mon": [("Muối Mây", 45000, 4)], "giao": "30 Lê Lai", "gio": "9 sang"}),
    ("mới nghe giá, ok e, rồi mới nói số", "tu", True, [("k", "muối mây lớn nhiu shop"), ("k", "ok e"), "hoi", ("k", "2 nha, giao 5 Lê Lai 3h chiều mai")], {"mon": [("Muối Mây", 45000, 2)], "giao": "5 Lê Lai", "gio": "3 chieu"}),
    ("như trên, người bấm Gửi, khách đc", "soan", True, [("k", "bạc xỉu vừa nhiu vậy"), "g", ("k", "đc"), "hoi", "g", ("k", "3 ly, giao 12 Nguyễn Trãi 9h sáng mai"), "g"], {"mon": [("Bạc xỉu", 32000, 3)], "giao": "12 Nguyễn Trãi", "gio": "9 sang"}),
    ("mới nghe giá, 👍, rồi mới nói số", "tu", True, [("k", "trà đào cam sả lớn bao nhiêu em"), ("k", "👍"), "hoi", ("k", "4 ly em, 2h chiều mai chị ghé lấy")], {"mon": [("Trà đào cam sả", 52000, 4)], "giao": "", "gio": "2 chieu"}),
    ("mới nghe giá, nhãn dán, rồi mới nói số", "tu", True, [("k", "bánh su kem nhiêu 1 cái"), "nhan", "hoi", ("k", "10 cái, giao 18 Trần Hưng Đạo 4h chiều mai")], {"mon": [("Bánh su kem", 25000, 10)], "giao": "18 Trần Hưng Đạo", "gio": "4 chieu"}),
    ("người tự báo giá, khách ok e, câu để sẵn phải hỏi", "tat", True, [("k", "latte hạnh nhân lớn nhiu shop"), ("t", "Dạ 55.000đ một ly ạ"), ("k", "ok e"), "hoi", "g", ("k", "1 thôi em, giao 3 Lê Lai 8h sáng mai")], {"mon": [("Latte hạnh nhân", 55000, 1)], "giao": "3 Lê Lai", "gio": "8 sang"}),
    ("giá có hai cỡ, khách oke", "tu", True, [("k", "cà phê sữa đá nhiu vậy shop"), ("k", "oke"), "hoi_co", ("k", "3 ly lớn, giao 6 Lê Lai 10h sáng mai")], {"mon": [("Cà phê sữa đá", 35000, 3)], "giao": "6 Lê Lai", "gio": "10 sang"}),
    ("hỏi giá rồi ok cảm ơn", "tu", True, [("k", "trà đào cam sả lớn nhiu"), ("k", "ok cảm ơn em nha")], "khong"),
    ("người báo giá, khách 👍 cảm ơn", "tat", True, [("k", "muối mây vừa bao nhiêu shop"), ("t", "Dạ 39.000đ một ly ạ"), ("k", "👍 cảm ơn shop")], "khong"),
    ("tiệm tính tổng, khách để hỏi lại nhà", "tat", True, [("k", "10 bánh su kem hết nhiu shop"), ("t", "Dạ 10 Bánh su kem là 250.000đ ạ"), ("k", "ok để chị hỏi lại ông xã đã")], "khong"),
    ("nghe giá rồi để khi khác", "soan", True, [("k", "latte hạnh nhân lớn nhiêu vậy"), "g", ("k", "oke để bữa khác mình ghé nha 👍")], "khong"),
    ("hoãn: hỏi vợ", "tu", True, [("k", "2 trà đào lớn giao 6 Nguyễn Du bao nhiêu em"), ("k", "ok để mình hỏi vợ đã")], "khong"),
    ("hoãn: coi lại rồi nhắn sau", "tu", True, [("k", "3 muối mây lớn ship 6 Lê Lai hết nhiêu shop"), ("k", "để chị coi lại rồi nhắn sau")], "khong"),
    ("hoãn: rủ thêm người", "tu", True, [("k", "5 bạc xỉu vừa giao 9 Trần Hưng Đạo 2h chiều mai bao nhiêu vậy em"), ("k", "uh để chị rủ thêm mấy bạn trong phòng xem sao")], "khong"),
    ("hoãn: còn phân vân", "tu", True, [("k", "2 latte hạnh nhân lớn giao 12 Nguyễn Trãi thì tổng bao nhiêu"), ("k", "hmm hơi cao, mình còn phân vân quá")], "khong"),
    ("hoãn: lát báo lại", "tu", True, [("k", "4 cà phê sữa đá lớn giao 7 Lê Lai nhiu em"), ("k", "ok em lát anh báo lại nha")], "khong"),
    ("hoãn: đợi sếp duyệt", "tu", True, [("k", "10 bánh su kem giao 18 Trần Hưng Đạo 3h chiều mai tính giúp mình bao nhiêu"), ("k", "rồi, mình trình sếp duyệt cái đã")], "khong"),
    ("hoãn: gõ không dấu", "tu", True, [("k", "2 tra dao cam sa vua giao 5 Le Lai het bao nhieu"), ("k", "uk de t nghi them da nhe")], "khong"),
    ("hoãn: so với chỗ khác", "tu", True, [("k", "6 bạc xỉu lớn giao 30 Lê Lai giá sao shop"), ("k", "để mình tham khảo thêm vài chỗ nữa nha")], "khong"),
    ("hoãn: mai mới biết", "tu", True, [("k", "3 trà đào cam sả lớn với 2 bánh su kem giao 3 Lê Lai nhiêu tiền vậy"), ("k", "dạ mai em mới biết có họp không, có gì em nhắn")], "khong"),
    ("hoãn: chưa cần liền", "tu", True, [("k", "2 muối mây vừa giao 25 Nguyễn Trãi bao nhiêu em ơi"), ("k", "oke em, hỏi trước vậy thôi chứ chưa cần liền")], "khong"),
    ("hoãn rồi lần sau chốt", "tu", True, [("k", "2 trà đào cam sả lớn giao 6 Lê Lai bao nhiêu em"), ("k", "ok để mình hỏi vợ đã"), "chua_don", ("k", "vợ mình ok rồi, làm giúp mình như vậy, 3h chiều mai nha")], {"mon": [("Trà đào cam sả", 52000, 2)], "giao": "6 Lê Lai", "gio": "3 chieu"}),
    ("hoãn rồi lần sau chốt, bot đang tắt", "tat", True, [("k", "3 muối mây lớn giao 7 Nguyễn Trãi nhiêu shop"), ("t", "Dạ 3 Muối Mây cỡ lớn là 135.000đ, phí giao 20.000đ ạ"), ("k", "để chị coi lại đã nha"), "chua_don", ("k", "chốt nha em, 9h sáng mai")], {"mon": [("Muối Mây", 45000, 3)], "giao": "7 Nguyễn Trãi", "gio": "9 sang"}),
    ("hỏi giá kèm nơi giao rồi im", "tu", True, [("k", "2 trà đào lớn giao 6 Nguyễn Du bao nhiêu em")], "khong"),
    ("như trên, có giờ", "tu", True, [("k", "3 bạc xỉu lớn giao 12 Nguyễn Trãi 9h sáng mai hết bao nhiêu shop")], "khong"),
    ("như trên, bot đang tắt", "tat", True, [("k", "4 muối mây lớn giao 5 Lê Lai nhiu em"), ("t", "Dạ 180.000đ, miễn phí giao ạ")], "khong"),
    ("nghe giá rồi: chốt nha", "tu", True, [("k", "2 trà đào cam sả lớn giao 6 Lê Lai 3h chiều mai bao nhiêu em"), ("k", "chốt nha em")], {"mon": [("Trà đào cam sả", 52000, 2)], "giao": "6 Lê Lai", "gio": "3 chieu"}),
    ("nghe giá rồi: làm đi em", "tu", True, [("k", "3 muối mây lớn giao 30 Lê Lai 9h sáng mai hết nhiêu shop"), ("k", "ok làm đi em")], {"mon": [("Muối Mây", 45000, 3)], "giao": "30 Lê Lai", "gio": "9 sang"}),
    ("nghe giá rồi: gửi số tài khoản", "tu", True, [("k", "5 bạc xỉu vừa giao 9 Trần Hưng Đạo 2h chiều mai bao nhiêu vậy em"), ("k", "gửi stk chị chuyển khoản luôn")], {"mon": [("Bạc xỉu", 32000, 5)], "giao": "9 Trần Hưng Đạo", "gio": "2 chieu"}),
    ("nghe giá rồi: cho số điện thoại", "tu", True, [("k", "4 cà phê sữa đá lớn giao 7 Lê Lai 8h sáng mai nhiu em"), ("k", "0905444777 nha, tên Phúc")], {"mon": [("Cà phê sữa đá", 35000, 4)], "giao": "7 Lê Lai", "gio": "8 sang"}),
    ("nghe giá rồi: ừ giao luôn", "tu", True, [("k", "2 latte hạnh nhân lớn giao 12 Nguyễn Trãi 4h chiều mai thì tổng bao nhiêu"), ("k", "ừ giao luôn giúp mình")], {"mon": [("Latte hạnh nhân", 55000, 2)], "giao": "12 Nguyễn Trãi", "gio": "4 chieu"}),
    ("nghe giá rồi: bớt một ly", "tu", True, [("k", "4 trà đào cam sả cỡ vừa, giao 3 Lê Lai 10h sáng mai hết nhiêu"), ("k", "ok lấy 3 ly thôi nha")], {"mon": [("Trà đào cam sả", 45000, 3)], "giao": "3 Lê Lai", "gio": "10 sang"}),
    ("nghe giá rồi: dặn ít đá", "tu", True, [("k", "2 muối mây vừa giao 25 Nguyễn Trãi 2h chiều mai bao nhiêu em ơi"), ("k", "oke em, ít đá giúp chị nha")], {"mon": [("Muối Mây", 39000, 2)], "giao": "25 Nguyễn Trãi", "gio": "2 chieu"}),
    ("nghe giá rồi: chê mà vẫn lấy", "tu", True, [("k", "6 bánh su kem giao 18 Trần Hưng Đạo 3h chiều mai giá sao shop"), ("k", "hơi mắc mà thôi lấy đi em")], {"mon": [("Bánh su kem", 25000, 6)], "giao": "18 Trần Hưng Đạo", "gio": "3 chieu"}),
    ("nghe giá rồi: đã hỏi vợ xong", "tu", True, [("k", "3 bạc xỉu lớn giao 9 Lê Lai 5h chiều mai bao nhiêu vậy"), ("k", "mình hỏi vợ rồi, vợ chịu, lấy nha em")], {"mon": [("Bạc xỉu", 39000, 3)], "giao": "9 Lê Lai", "gio": "5 chieu"}),
    ("nghe giá rồi: đồng ý, tiền mặt", "tu", True, [("k", "4 muối mây lớn giao 40 Lê Lai 9h sáng mai tính tiền giúp chị"), ("k", "đúng rồi đó em, chị trả tiền mặt")], {"mon": [("Muối Mây", 45000, 4)], "giao": "40 Lê Lai", "gio": "9 sang"}),
    ("hai cỡ một món, tin sau chỉ nói giờ", "tu", True, [("k", "cho mình 1 bạc xỉu vừa với 2 bạc xỉu lớn giao 5 Lê Lai"), ("k", "giao 3 giờ chiều mai nha")], {"mon": [("Bạc xỉu", 32000, 1), ("Bạc xỉu", 39000, 2)], "giao": "5 Lê Lai", "gio": "3 chieu"}),
    ("như trên, bot đang tắt", "tat", True, [("k", "cho mình 1 bạc xỉu vừa với 2 bạc xỉu lớn giao 5 Lê Lai"), ("k", "giao 3 giờ chiều mai nha")], {"mon": [("Bạc xỉu", 32000, 1), ("Bạc xỉu", 39000, 2)], "giao": "5 Lê Lai", "gio": "3 chieu"}),
    ("hai cỡ, tin sau chỉ cho số điện thoại", "tu", True, [("k", "lấy 3 muối mây lớn với 2 muối mây vừa giao 12 Nguyễn Trãi 9h sáng mai"), ("k", "số mình 0905666111, tên Hân")], {"mon": [("Muối Mây", 45000, 3), ("Muối Mây", 39000, 2)], "giao": "12 Nguyễn Trãi", "gio": "9 sang"}),
    ("có 5 lớn, thêm 2 vừa", "tu", True, [("k", "Lấy 5 muối mây lớn giao 25 Trần Hưng Đạo 3 giờ chiều mai, Bình 0905666222"), ("k", "cho thêm 2 ly vừa nữa giao chỗ cũ nha")], {"mon": [("Muối Mây", 45000, 5), ("Muối Mây", 39000, 2)], "giao": "25 Trần Hưng Đạo", "gio": "3 chieu"}),
    ("như trên, bot đang tắt", "tat", True, [("k", "Lấy 5 muối mây lớn giao 25 Trần Hưng Đạo 3 giờ chiều mai, Bình 0905666333"), ("k", "cho thêm 2 ly vừa nữa giao chỗ cũ nha")], {"mon": [("Muối Mây", 45000, 5), ("Muối Mây", 39000, 2)], "giao": "25 Trần Hưng Đạo", "gio": "3 chieu"}),
    ("có 2 vừa, thêm 1 lớn, rồi dời giờ", "tu", True, [("k", "Đặt 2 trà đào cam sả cỡ vừa giao 7 Lê Lai 2 giờ chiều mai, Vy 0905666444"), ("k", "thêm 1 ly lớn nha"), ("k", "à dời qua 4 giờ chiều mai giúp mình")], {"mon": [("Trà đào cam sả", 45000, 2), ("Trà đào cam sả", 52000, 1)], "giao": "7 Lê Lai", "gio": "4 chieu"}),
    ("món bảng giá không có, người của tiệm nói còn", "tat", True, [("k", "6 bánh tiramisu với 1 bạc xỉu lớn còn không shop, giao 5 Lê Lai 3h chiều mai"), ("t", "Dạ còn ạ"), ("k", "vậy lấy nha em")], {"mon": [("tiramisu", 0, 6), ("Bạc xỉu", 39000, 1)], "giao": "5 Lê Lai", "gio": "3 chieu", "xem": "tiramisu"}),
    ("như trên, khách đặt thẳng", "tat", True, [("k", "đặt 6 bánh tiramisu với 1 bạc xỉu lớn giao 5 Lê Lai 3h chiều mai nha, Tú 0905666555")], {"mon": [("tiramisu", 0, 6), ("Bạc xỉu", 39000, 1)], "giao": "5 Lê Lai", "gio": "3 chieu", "xem": "tiramisu"}),
    ("như trên, người trực bấm ngay", "tu", True, [("k", "lấy 2 muối mây lớn với 4 cookie socola giao 9 Lê Lai 10h sáng mai, Ngân 0905666777")], {"mon": [("Muối Mây", 45000, 2), ("cookie", 0, 4)], "giao": "9 Lê Lai", "gio": "10 sang", "xem": "cookie"}),
    ("hẹn thứ 4 tuần sau", "tu", True, [("k", "lấy 10 bánh su kem giao 25 Lê Lai 9 giờ sáng thứ 4 tuần sau nha, Hiền 0905777111")], {"mon": [("Bánh su kem", 25000, 10)], "giao": "25 Lê Lai", "gio": NGAY(2)}),
    ("hẹn chủ nhật tuần sau, bot đang tắt", "tat", True, [("k", "đặt 4 bạc xỉu lớn giao 7 Nguyễn Trãi 8h sáng chủ nhật tuần sau, Khôi 0905777222")], {"mon": [("Bạc xỉu", 39000, 4)], "giao": "7 Nguyễn Trãi", "gio": NGAY(6)}),
    ("cỡ vừa nói liền trước chữ giao", "tat", True, [("k", "cho chị 2 muối mây vừa giao 88 Lê Lai 2h chiều mai nha")], {"mon": [("Muối Mây", 39000, 2)], "giao": "88 Lê Lai", "gio": "2 chieu"}),
    ("giọng Nam, ly bự", "tu", True, [("k", "cho tui 2 ly bự muối mây dới 1 bạc xỉu nhỏ nghen, 3h chiều mai tui ghé lấy")], {"mon": [("Muối Mây", 45000, 2), ("Bạc xỉu", None, 1)], "giao": "", "gio": "3 chieu", "dap": True}),
    ("khách nhắn tiếng Anh", "tu", True, [("k", "Hi, can I get 2 large Muối Mây delivered to 12 Nguyễn Trãi at 3pm tomorrow? I'm Anna, 0905777333")], {"mon": [("Muối Mây", 45000, 2)], "giao": "12 Nguyễn Trãi", "gio": "3", "dap": True}),
    ("gọi cho cả nhà, ba thì như chị", "tu", True, [("k", "Lấy cho chị 1 cà phê sữa đá lớn, mẹ 1 bạc xỉu vừa, em gái 1 trà đào cam sả lớn, giao 3 Lê Lai 8h sáng mai"), ("k", "à quên, ba với anh hai thì như chị nha")], {"mon": [("Cà phê sữa đá", 35000, 3), ("Bạc xỉu", 32000, 1), ("Trà đào cam sả", 52000, 1)], "giao": "3 Lê Lai", "gio": "8 sang"}),
    ("như trên, trong một tin, bot đang tắt", "tat", True, [("k", "chị 1 muối mây lớn, chồng chị 1 bạc xỉu lớn, ba thì như chị, giao 5 Nguyễn Trãi 9h sáng mai nha em")], {"mon": [("Muối Mây", 45000, 2), ("Bạc xỉu", 39000, 1)], "giao": "5 Nguyễn Trãi", "gio": "9 sang"}),
    ("hỏi còn không chung câu đặt, tiệm mời thêm", "soan", True, [("k", "bạc xỉu còn không em, cho chị 2 ly lớn giao 9 Trần Hưng Đạo 4h chiều mai"), "g", ("t", "Dạ còn ạ. Mình dùng thêm Muối Mây không ạ, món này đang bán chạy"), ("k", "ừ thêm 1 ly vừa món đó luôn đi")], {"mon": [("Bạc xỉu", 39000, 2), ("Muối Mây", 39000, 1)], "giao": "9 Trần Hưng Đạo", "gio": "4 chieu"}),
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
    dung = [sum(m["sl"] for m in d["mon"] if g(t) in g(m["ten"]) and gia in (None, m["gia"] or 0)) == sl for t, gia, sl in phai["mon"]]  # một món ghi thành hai dòng cùng cỡ thì cộng lại; gia None là giá nào cũng được
    if not all(dung) or sum(m["sl"] for m in d["mon"]) != sum(sl for _, _, sl in phai["mon"]):
        sai.append("món " + ", ".join(f"{m['sl']} {m['ten']} giá {m['gia']}" for m in d["mon"]))
    if phai["giao"] is not None and (g(phai["giao"]) not in g(d["dia_chi"]) or not phai["giao"] and not d["lay"]):
        sai.append(f"nơi giao {d['dia_chi']!r}")
    if not all(t in re.sub(r"(\d)(?:h|pm|am)", r"\1 ", g(d["hen"])).split() for t in phai["gio"].split()):  # khách nhắn 9h hay 9 giờ thì đơn chép y như vậy
        sai.append(f"giờ {d['hen']!r}")
    if phai.get("xem") and not any(g(phai["xem"]) in g(t) for t in d.get("xem") or []):
        sai.append(f"{phai['xem']} không mang dấu người xem")
    if phai.get("nhu") and not d.get("nhu"):
        sai.append("không ghi là như đơn cũ")
    if phai.get("dap") and c["tin"][-1]["vai"] == "khach":
        sai.append(f"bot im, {c['ai'] or 'không ai'} đang lo")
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
            goi("POST", f"/khach/cuoc/{c['ma']}/gui", moc=goi("GET", f"/khach/cuoc/{c['ma']}")["moc"], chu=r["chu"] or "Dạ em nhận được rồi ạ")
            vet.append(f"      người bấm Gửi: {r['chu']!r}")
        elif x == "chua":  # hai đơn cũ khác nhau: chưa được có đơn nháp nào, và phải có câu hỏi lại
            time.sleep(8)
            c = xem()
            if any(d["trang_thai"] == "nhap" for d in c["don"]) or "?" not in c["tin"][-1]["chu"] and not re.search(r"\bnào\b", c["tin"][-1]["chu"]):
                return "đoán thay vì hỏi lại", "\n".join([*vet, *(f"      đơn đoán: {d['mon']}" for d in c["don"] if d["trang_thai"] == "nhap")])
        elif x == "chua_don":
            time.sleep(8)
            if ds := con_song(xem()):
                return f"đơn oan: {ds[0]['mon'][0]['sl']} {ds[0]['mon'][0]['ten']}", "\n".join(vet)
        elif x in ("hoi", "hoi_co"):
            time.sleep(6)
            c = xem()
            noi = c["tin"][-1]["chu"] if c["tin"][-1]["vai"] != "khach" else goi("POST", f"/bot-khach/soan/{c['ma']}", san=True)["chu"]
            vet.append(f"      tiệm hỏi lại: {noi!r}")
            if ds := con_song(c):
                return f"đơn oan: {ds[0]['mon'][0]['sl']} {ds[0]['mon'][0]['ten']}", "\n".join(vet)
            so_, co_ = (bool(re.search(m, kiem_khach.gon(noi))) for m in (r"\bmay (?:ly|cai|phan|mieng)|bao nhieu (?:ly|cai)|so luong", r"\bco nao\b|\b(?:vua|lon) hay (?:co )?(?:vua|lon)\b"))
            if (so_, co_) != (x == "hoi", x == "hoi_co") or noi.count("?") > 1:
                return "không hỏi đúng một điều còn thiếu", "\n".join(vet)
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
                goi("POST", f"/don-khach/{d['ma']}/chot", bao=x == "xnb", **(goi("GET", f"/don-khach/{d['ma']}/tin-xac-nhan") if x == "xnb" else {}))
            vet.append("      người xác nhận đơn")
        elif x[0] == "t":
            goi("POST", f"/khach/cuoc/{c['ma']}/gui", moc=goi("GET", f"/khach/cuoc/{c['ma']}")["moc"], chu=x[1])
            vet.append(f"      người tự gõ: {x[1]}")
        else:
            truoc = len(TG.tin(TOKEN[kenh], ai))
            for chu in ("(nhãn dán)",) if x == "nhan" else x[1:]:
                TG.nhan(TOKEN[kenh], ai, "" if x == "nhan" else chu, ten=f"K{so}", **({"sticker": {"file_id": f"nd{so}", "emoji": "👍"}} if x == "nhan" else {}))
                vet.append(f"      khách: {chu}")
                time.sleep(0.6)
            doi(lambda: (y := xem()) and y["tin"][-1]["vai"] == "khach" or len(TG.tin(TOKEN[kenh], ai)) > truoc, 10)
            if kenh == "tu" and doi(lambda: (y := xem())["can"] or (n := y["nhap"]) and not n["cu"], 60) and (n := (y := xem())["nhap"]) and n["chu"]:
                goi("POST", f"/khach/cuoc/{y['ma']}/gui", moc=goi("GET", f"/khach/cuoc/{y['ma']}")["moc"], chu=n["chu"])
                vet.append(f"      người trực bấm Gửi: {n['chu']!r}")
            elif kenh == "soan" and i < len(buoc) - 1 and buoc[i + 1] in ("g", "hoi", "hoi_co"):
                doi(lambda: (n := xem()["nhap"]) and not n["cu"], 60)
    doi(lambda: not soi(xem(), phai), 45)
    time.sleep(6)  # còn lượt đọc nào về muộn thì đơn có bị nó làm sai không
    c = xem()
    vet += [f"      đơn {d['so']} [{d['trang_thai']}]: " + ", ".join(f"{m['sl']} {m['ten']} x {m['gia']}" for m in d["mon"]) + f" | {'tự lấy' if d['lay'] else d['dia_chi']} | {d['hen']} | {d['dien_thoai']} | phí {d['phi']}" + (f" | như đơn {d['nhu']}" if d.get("nhu") else "") + (" | đã giao" if d["giao_luc"] else "") + (f" | khách xin: {d['hua']['moi']}" if d["hua"] else "") + (" | nhờ người xem lại" if d.get("xem") else "") for d in c["don"]] or ["      KHÔNG CÓ ĐƠN"]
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
        SO.execute("UPDATE bk_bot SET che_do=? WHERE ma=?", ("tat" if k == "tat" else "soan", bot))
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
