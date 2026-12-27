"""Đổ vào một Zero thử vừa mở dữ liệu như một tiệm thật đã dùng vài tuần: uv run --locked python dung/du_lieu_mau.py <cổng> [--nhanh]
Zero thử phải còn trống, nghe ở 127.0.0.1:<cổng>. Đã có người dùng thì dừng, không nhân đôi. Không có --nhanh thì hỏi thêm vài câu bằng model thật.
Người, việc, tệp, khách đều đi qua đường web như người dùng bấm. Thẳng vào sổ chỉ có thứ không đường nào tạo được: giờ trong quá khứ, câu trả lời cũ, đơn bot lên, lần chạy đã xong.
Hai phiên Code nằm ở thư mục `<dữ liệu>-code` cạnh thư mục dữ liệu, vì Zero không cho viết code trong chỗ nó giữ dữ liệu. Xong thì xoá cả hai."""
import argparse
import csv
import io
import json
import math
import struct
import sys
import time
import wave
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from pathlib import Path

import httpx
import psutil

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from du_lieu_mau_chu import (  # noqa: E402
    BAI_HOC,
    CAU_THAT,
    CHUYEN_GIA,
    CODE,
    CUA_TOI,
    CUOC,
    DU_AN,
    KHACH,
    KY_NANG,
    QUY_TRINH,
    SU_KIEN,
    TEAM,
    TRI_NHO,
    VAN_BAN,
    VIEC_CU,
    VIEC_TOI,
    WIKI,
)

from zero import hoc, kho, khoa  # noqa: E402
from zero.mang import bot_khach, don_khach  # noqa: E402

MAT_KHAU = "mat khau thu"  # giá trị thử, chỉ dùng cho Zero thử
CHU, NGUOI_NHA, TEN_NAO = "Tâm", "Nhi", "Tiệm cà phê Mây"
MODEL = "claude-sonnet-5-6"
NAY = datetime.now().astimezone()


def dung_lai(chu: str):
    print(chu, file=sys.stderr)
    raise SystemExit(1)


def luc(gio: float) -> str:
    """Bấy nhiêu giờ trước. Giờ âm là sắp tới."""
    return (NAY - timedelta(hours=gio)).isoformat(timespec="seconds")


def chu_so(d) -> str:
    return json.dumps(d, ensure_ascii=False)


class Zero:
    def __init__(self, cong: int):
        self.http = httpx.Client(base_url=f"http://127.0.0.1:{cong}", timeout=300, trust_env=False)
        self.bo = ""

    def goi(self, cach: str, duong: str, /, **than):
        r = self.http.request(cach, duong, json=than if cach != "GET" else None)
        if r.status_code != 200:
            dung_lai(f"{cach} {duong}: {r.status_code} {r.text[:400]}")
        return r.json()

    def len(self, duong: str, tho: bytes, gio: float = 1) -> str:
        """Tải một tệp lên, giờ sửa lùi về trước."""
        r = self.http.put("/api/tep/len", params={"duong": duong, "luc": NAY.timestamp() - gio * 3600}, content=tho)
        if r.status_code != 200:
            dung_lai(f"Không tải lên được {duong}: {r.text[:300]}")
        return r.json()["duong"]


def tim_du_lieu(cong: int) -> Path:
    """Thư mục dữ liệu của Zero đang nghe ở cổng này, đọc từ dòng lệnh của chính nó."""
    pid = next((k.pid for k in psutil.net_connections("tcp") if k.status == psutil.CONN_LISTEN and k.laddr.port == cong), None)
    if not pid:
        dung_lai(f"Không có Zero nào ở cổng {cong}.")
    lenh = psutil.Process(pid).cmdline()
    if "--goc" not in lenh:
        dung_lai("Zero ở cổng này không mở bằng --goc nên không phải Zero thử. Dừng lại, chưa đổi gì.")
    return Path(psutil.Process(pid).cwd(), lenh[lenh.index("--goc") + 1]).resolve()


# ---------- tệp ----------
def _excel(cac_trang: dict[str, list[list]]) -> bytes:
    from openpyxl import Workbook
    from openpyxl.styles import Font
    so = Workbook()
    so.remove(so.active)
    for ten, hang in cac_trang.items():
        t = so.create_sheet(ten)
        for h in hang:
            t.append(h)
        for o in t[1]:
            o.font = Font(bold=True)
        for c in "ABCDEFG":
            t.column_dimensions[c].width = 18
    ra = io.BytesIO()
    so.save(ra)
    return ra.getvalue()


def _word(tua: str, doan: list[str]) -> bytes:
    from docx import Document
    d, ra = Document(), io.BytesIO()
    d.add_heading(tua, 0)
    for x in doan:
        d.add_heading(x[3:], 2) if x.startswith("## ") else d.add_paragraph(x)
    d.save(ra)
    return ra.getvalue()


def _slide(tua: str, cac: list[tuple[str, str]]) -> bytes:
    from pptx import Presentation
    p, ra = Presentation(), io.BytesIO()
    dau = p.slides.add_slide(p.slide_layouts[0])
    dau.shapes.title.text, dau.placeholders[1].text = tua, TEN_NAO
    for t, chu in cac:
        s = p.slides.add_slide(p.slide_layouts[1])
        s.shapes.title.text, s.placeholders[1].text = t, chu
    p.save(ra)
    return ra.getvalue()


def _anh(chu: str, mau: tuple, dang: str = "PNG", co: tuple = (1200, 800)) -> bytes:
    from PIL import Image, ImageDraw, ImageFont
    a, ra = Image.new("RGB", co, mau), io.BytesIO()
    ve, r = ImageDraw.Draw(a), co[1] // 4
    for i in range(6):
        ve.ellipse((co[0] // 2 - r + i * 14, co[1] // 2 - r - i * 10, co[0] // 2 + r - i * 14, co[1] // 2 + r - i * 34), fill=tuple(max(0, m - 18 * i) for m in mau), outline=(255, 255, 255))
    ve.text((40, co[1] - 100), chu, fill="white", font=ImageFont.truetype("arial.ttf", 48))
    a.save(ra, dang)
    return ra.getvalue()


def _tieng() -> bytes:
    ra = io.BytesIO()
    with wave.open(ra, "wb") as w:
        w.setparams((1, 2, 8000, 0, "NONE", ""))
        w.writeframes(b"".join(struct.pack("<h", int(6000 * math.sin(i * 0.35) * (1 - i / 16000))) for i in range(16000)))
    return ra.getvalue()


def _csv(hang: list[list]) -> bytes:
    ra = io.StringIO()
    csv.writer(ra).writerows(hang)
    return ra.getvalue().encode("utf-8-sig")


def _doanh_thu(thang: int) -> bytes:
    hang = [["Ngày", "Số ly", "Tiền mặt", "Chuyển khoản", "Tổng"]]
    for n in range(1, max(NAY.day, 8) if thang == NAY.month else 29):  # tháng này thì tới hôm qua
        ly = 140 + (n * 37 + thang * 11) % 95
        mat, ck = ly * 13_500, ly * 24_800
        hang.append([f"{n:02}/{thang:02}/{NAY.year - (thang > NAY.month)}", ly, mat, ck, mat + ck])
    mon = [["Món", "Số ly", "Doanh thu"], *[[t, 300 + i * 137 % 900, (300 + i * 137 % 900) * g] for i, (t, g) in enumerate([("Cà phê sữa đá", 29_000), ("Bạc xỉu", 32_000), ("Trà đào cam sả", 45_000), ("Latte hạnh nhân", 55_000), ("Muối Mây", 39_000)])]]
    return _excel({"Theo ngày": hang, "Theo món": mon})


def cac_tep() -> list[tuple[str, bytes]]:
    nau, xanh, hong_ = (122, 84, 58), (62, 104, 92), (168, 96, 104)
    hop_dong = lambda ben: _word("Hợp đồng", [f"Bên A: {TEN_NAO}. Bên B: {ben}.", "## Điều 1. Nội dung", "Bên B cung cấp hàng hoá đúng chất lượng, đúng số lượng đã thoả thuận trong từng đơn đặt hàng.", "## Điều 2. Thanh toán", "Thanh toán trong 7 ngày kể từ ngày nhận hoá đơn, bằng chuyển khoản.", "## Điều 3. Hiệu lực", "Hợp đồng có hiệu lực 12 tháng, tự gia hạn nếu hai bên không có ý kiến khác."])  # noqa: E731
    return [
        ("Kế toán/Doanh thu tháng 11.xlsx", _doanh_thu(11)), ("Kế toán/Doanh thu tháng 12.xlsx", _doanh_thu(12)),
        ("Kế toán/Sổ chi hằng ngày.csv", _csv([["Ngày", "Khoản", "Số tiền", "Người chi"], *[[f"{n:02}/12", k, 45_000 * (n % 7 + 1), "Nhi" if n % 2 else "Tâm"] for n, k in enumerate(["Đá viên", "Sữa tươi", "Giấy in hoá đơn", "Tiền điện", "Ống hút giấy", "Sửa máy xay", "Cà phê hạt", "Hoa tươi để bàn"] * 3, 1)]])),
        ("Kế toán/Công nợ nhà cung cấp quý 4 năm nay, bản đã đối chiếu với kế toán ngày 20.xlsx", _excel({"Công nợ": [["Nhà cung cấp", "Đầu kỳ", "Phát sinh", "Đã trả", "Còn nợ"], ["Cà phê Cầu Đất", 18_500_000, 42_000_000, 48_500_000, 12_000_000], ["Sữa Bảo Lộc", 6_200_000, 21_750_000, 27_950_000, 0], ["Bao bì Tín Phát", 0, 9_840_000, 5_000_000, 4_840_000]]})),
        ("Kế toán/Hoá đơn điện tháng 12.pdf", _anh("Hoá đơn tiền điện: 4.318.600 đ", (90, 100, 120), "PDF", (900, 1260))),
        ("Thực đơn/Bảng giá.csv", _csv([["Món", "Cỡ vừa", "Cỡ lớn"], ["Cà phê sữa đá", 29_000, 35_000], ["Bạc xỉu", 32_000, 39_000], ["Muối Mây", 39_000, 45_000], ["Trà đào cam sả", 45_000, 52_000], ["Latte hạnh nhân", 55_000, 62_000]])),
        ("Thực đơn/Thực đơn mùa đông.docx", _word("Thực đơn mùa đông", ["Bốn món nóng, bán từ 01/12 tới hết tháng 2.", "## Ca cao quế", "Ca cao nguyên chất, sữa tươi, một thanh quế. 49.000 đ.", "## Trà gừng mật ong", "Gừng già đập dập, mật ong rừng. 39.000 đ."])),
        ("Thực đơn/Thực đơn treo tường.pdf", _anh("Thực đơn Tiệm cà phê Mây", nau, "PDF", (900, 1260))), ("Thực đơn/Trang thực đơn.html", VAN_BAN["html"].encode()), ("Thực đơn/Định lượng.txt", VAN_BAN["dinh_luong"].encode()),
        ("Ảnh/Quầy pha chế.jpg", _anh("Quầy pha chế", nau, "JPEG")), ("Ảnh/Muối Mây.png", _anh("Muối Mây", hong_)), ("Ảnh/Mặt tiền ban đêm.jpg", _anh("Mặt tiền ban đêm", (40, 44, 78), "JPEG", (800, 1200))),
        ("Ảnh/Trà đào.webp", _anh("Trà đào cam sả", (196, 128, 62), "WEBP")), ("Ảnh/Góc đọc sách.jpg", _anh("Góc đọc sách", xanh, "JPEG", (1600, 700))), ("Ảnh/logo.svg", VAN_BAN["svg"].encode()),
        ("Nhân sự/Lịch ca tuần này.xlsx", _excel({"Lịch ca": [["Ca", "Hai", "Ba", "Tư", "Năm", "Sáu", "Bảy", "Chủ nhật"], ["Sáng 6h30", "Nhi", "Nhi", "Khoa", "Nhi", "Khoa", "Nhi", "Khoa"], ["Chiều 14h", "Vy", "Khoa", "Vy", "Vy", "Nhi", "Vy, Khoa", "Vy, Nhi"]]})),
        ("Nhân sự/Nội quy.docx", _word("Nội quy nhân viên", ["Áp dụng cho mọi ca từ ngày 01/10.", "## Giờ giấc", "Có mặt trước ca 10 phút. Nghỉ thì báo trước một ngày.", "## Vệ sinh", "Rửa tay trước khi vào quầy. Lau máy pha sau mỗi ca."])),
        ("Nhân sự/Bảng lương mẫu.xlsx", _excel({"Tháng 12": [["Tên", "Số giờ", "Lương giờ", "Thưởng", "Thực nhận"], ["Khoa", 168, 27_000, 500_000, 5_036_000], ["Vy", 142, 25_000, 300_000, 3_850_000]]})),
        ("Hợp đồng/Thuê mặt bằng.docx", hop_dong("Bà Nguyễn Thị Hồng Hạnh")), ("Hợp đồng/Cung cấp cà phê Cầu Đất.docx", hop_dong("Hợp tác xã Cầu Đất")), ("Hợp đồng/Phụ lục giá 2027.pdf", _anh("Phụ lục giá 2027", (84, 92, 88), "PDF", (900, 1260))),
        ("Tiếp thị/Kế hoạch quý 1.pptx", _slide("Kế hoạch quý 1", [("Mục tiêu", "Tăng khách buổi chiều 20%\nBa món mới mỗi tháng"), ("Việc chính", "Bài đăng mỗi tuần 4 bài\nThẻ tích điểm 10 ly tặng 1"), ("Ngân sách", "12.000.000 đ một tháng")])),
        ("Tiếp thị/Lịch đăng bài.csv", _csv([["Ngày", "Chủ đề", "Trạng thái"], *[[f"{n:02}/01", t, "Nháp"] for n, t in ((2, "Muối Mây trở lại"), (4, "Chuyện người rang cà phê"), (7, "Góc đọc sách mới"))]])), ("Tiếp thị/Bài đăng nháp.txt", VAN_BAN["bai_dang"].encode()),
        ("Tiếp thị/Tiếng chuông cửa.wav", _tieng()), ("Danh sách khách quen.csv", _csv([["Tên", "Món hay gọi", "Số lần ghé"], *[[k["ten"], "Bạc xỉu", i % 9 + 2] for i, k in enumerate(KHACH)]])), ("Việc cần hỏi luật sư.txt", VAN_BAN["luat_su"].encode()), ("cau-hinh-may-in.json", b'{"may": "XP-80", "kho_giay": 80, "so_ban": 2}\n'),
        ("Nháp/Bảng giá cũ 2024.csv", _csv([["Món", "Giá"], ["Cà phê sữa đá", 25_000]])), ("Nháp/Ảnh mờ.jpg", _anh("Ảnh mờ", (150, 150, 150), "JPEG", (400, 300))), ("Nháp/Ghi vội.txt", "Hỏi lại giá ống hút giấy.\n".encode()),
    ]


# ---------- trò chuyện ----------
def nhet_tin(z: Zero, ht: str, tin: list[str], gio: float, nguoi: str = "", lan: str | None = None, ai: dict | None = None, kiem: dict | None = None, hong: str = "") -> str:
    """Câu cũ vào sổ, mỗi câu cách nhau vài phút, câu cuối cách đây `gio` giờ. `N:` là người, `Z:` là Zero, `Z@tên:` là một chuyên gia. Trả về mã câu cuối của Zero."""
    cuoi, truoc = "", ""
    with kho.mo(z.bo) as con:
        for i, t in enumerate(tin):
            dau, chu = t.split(":", 1)
            la_nguoi, ma, khi = dau == "N", kho.ma_moi(), luc(gio + (len(tin) - 1 - i) * 0.04)
            hong_nay = hong if i == len(tin) - 1 else ""
            vet = ({"nguoi": nguoi} if nguoi else {}) if la_nguoi else {"dong_co": "claude", "model": MODEL, "token_vao": 9_000 + i * 700, "token_dem": 7_000, "token_ra": 60 + len(chu) // 3, "tien": round(0.006 + len(chu) / 60_000, 4), **({"ai": ai[dau[2:]]} if "@" in dau else {})}
            con.execute("INSERT INTO tin(ma, hoi_thoai, vai, chu, trang_thai, loi, ms, luc, tra_loi_cho, lan, vet, kiem) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
                        (ma, ht, "nguoi" if la_nguoi else "zero", chu.strip(), "loi" if hong_nay else "xong", hong_nay or None, None if la_nguoi else 2_400 + len(chu) * 9, khi, None if la_nguoi else truoc, lan, chu_so(vet), chu_so(kiem) if kiem and i == len(tin) - 1 else None))
            truoc, cuoi = (ma, cuoi) if la_nguoi else (truoc, ma)
        con.execute("UPDATE hoi_thoai SET luc=? WHERE ma=?", (luc(gio), ht))
    return cuoi


def tro_chuyen(z: Zero, cg: dict, nhi: str) -> dict[str, tuple[str, str]]:
    """{tên cuộc: (mã, câu cuối của Zero)}"""
    da, ra = {}, {}
    for d in DU_AN:
        da[d["ten"]] = z.goi("POST", "/api/du-an", **{**d, "chuyen_gia": cg.get(d["chuyen_gia"], ""), "nguoi": [nhi] if d["nguoi"] else []})["ma"]
    for c in sorted(CUOC, key=lambda c: -c["gio"]):
        ht = z.goi("POST", f"/api/du-an/{da[c['du_an']]}/cuoc" if "du_an" in c else f"/api/chuyen-gia/{cg[c['cg']]}/cuoc" if "cg" in c else "/api/hoi-thoai")["ma"]
        z.goi("PATCH", f"/api/hoi-thoai/{ht}", ten=c["ten"])
        ra[c["ten"]] = ht, nhet_tin(z, ht, c["tin"], c["gio"], ai=cg, hong=c.get("hong", ""))
        z.goi("PATCH", f"/api/cuoc/{ht}", da_doc=not c.get("moi"), **{k: True for k in ("ghim", "cat") if c.get(k)})
        if c.get("rac"):
            z.goi("DELETE", f"/api/hoi-thoai/{ht}")
    ht, tin = ra["Bảng giá Tết"]  # thẻ đang chờ bấm: bấm Đồng ý thì Zero chỉ ghi một tệp trong thư mục làm việc
    lam = {"noi_dung": "Tạo tệp Thực đơn/Bảng giá Tết.csv gồm ba cột Món, Giá thường, Giá Tết. Giá Tết bằng giá thường cộng 5.000 đ, lấy giá thường ở Thực đơn/Bảng giá.csv."}
    kho.them(z.bo, "the", ma=(the := kho.ma_moi()), tin=tin, hoi_thoai=ht, nhan="Ghi bảng giá Tết vào thư mục Thực đơn", cong_cu="xin_phep", tham_so=chu_so(lam), trang_thai="cho_muon", luc=luc(0.4), du=khoa.ma_hoa(lam))
    kho.them(z.bo, "bao", ma=kho.ma_moi(), nguoi=z.toi, loai="can_quyet", tieu_de="Cần bấm: Ghi bảng giá Tết", chu="Zero soạn xong bảng giá Tết, bấm Đồng ý thì mới ghi tệp.", hoi_thoai=ht, tin=tin, the=the, luc=luc(0.4))
    return ra


# ---------- việc ----------
def lan_cu(z: Zero, viec: str, ten: str, giao: str, gio: float, ket: str, hong: str = "", kiem: dict | None = None) -> None:
    """Một lần chạy đã qua của một việc, kèm cuộc trò chuyện của việc đó và một dòng ở chuông."""
    ht = kho.mot(z.bo, "SELECT hoi_thoai FROM viec WHERE ma=?", viec)["hoi_thoai"]
    if not ht:
        ht = z.goi("POST", "/api/hoi-thoai")["ma"]
        z.goi("PATCH", f"/api/hoi-thoai/{ht}", ten=ten)
        kho.sua(z.bo, "viec", viec, hoi_thoai=ht)
    lan = kho.ma_moi()
    tin = nhet_tin(z, ht, ["N:" + giao, "Z:" + ket], gio, lan=lan, kiem=kiem)
    kho.them(z.bo, "lan_chay", ma=lan, viec=viec, tin=tin, hen_luc=luc(gio)[:19], luc=luc(gio), trang_thai="hong" if hong else "xong", loi=hong or None, da_dem=1)
    kho.them(z.bo, "bao", ma=kho.ma_moi(), nguoi=z.toi, loai="hong" if hong else "ket_qua", tieu_de=("Không làm được: " if hong else "") + ten, chu=hong or ket.split("\n")[0], hoi_thoai=ht, tin=tin, viec=viec, da_doc=int(gio > 20), luc=luc(gio))
    z.goi("PATCH", f"/api/cuoc/{ht}", da_doc=gio > 5)


def viec(z: Zero, cg: dict) -> None:
    for v in VIEC_TOI:
        cu = v.get("lan", [])
        ma = z.goi("POST", "/api/viec", **{k: x for k, x in v.items() if k not in ("lan", "tat", "cg")}, chuyen_gia=cg.get(v.get("cg"), ""))["ma"]
        for gio, ket in cu:
            lan_cu(z, ma, v["ten"], v["loi_giao"], gio, ket)
        if v.get("tat"):
            z.goi("PATCH", f"/api/viec/{ma}", bat=False)
    for v in VIEC_CU:
        ma = z.goi("POST", "/api/viec", ten=v["ten"], loi_giao=v["giao"], kieu="lam", lich={"kieu": "mot_lan", "sau_phut": 60 * 24})["ma"]
        kho.sua(z.bo, "viec", ma, bat=0, lan_toi=None, lich=chu_so({"kieu": "mot_lan", "luc": luc(v["gio"])[:19]}), luc=luc(v["gio"] + 2))
        lan_cu(z, ma, v["ten"], v["giao"], v["gio"], v["ket"], v.get("hong", ""), v.get("kiem"))
    kho.them(z.bo, "goi_y", ma=kho.ma_moi(), nguoi=z.toi, ten="Đặt thêm sữa tươi trước cuối tuần", loi_giao="Xem sổ chi và lịch ca, ước lượng số sữa tươi cần cho thứ Bảy và Chủ nhật rồi viết danh sách đặt hàng.",
             vi_sao="Hai cuối tuần liền tiệm hết sữa trước 8 giờ tối, theo sổ chi hằng ngày.", nguon="Sổ chi hằng ngày", khoa="sua cuoi tuan", luc=luc(3))


def quy_trinh(z: Zero, cg: dict) -> None:
    ma = [z.goi("POST", "/api/quy-trinh", ten=q["ten"], mo_ta=q["mo_ta"], buoc=[{**b, "chuyen_gia": cg.get(b.get("chuyen_gia"), "")} for b in q["buoc"]])["ma"] for q in QUY_TRINH]
    buoc = json.loads(kho.mot(z.bo, "SELECT buoc FROM quy_trinh WHERE ma=?", ma[1])["buoc"])  # một lần đã chạy trọn
    v, lan = kho.ma_moi(), kho.ma_moi()
    kho.them(z.bo, "viec", ma=v, nguoi=z.toi, ten=QUY_TRINH[1]["ten"], loi_giao="Tuần từ 15 tới 21 tháng 12.", kieu="lam", lich='{"kieu": "lam_ngay"}', bat=0, quy_trinh=ma[1], luc=luc(30))
    kho.them(z.bo, "lan_chay", ma=lan, viec=v, hen_luc=luc(30)[:19], luc=luc(30), trang_thai="xong", da_dem=1)
    for i, b in enumerate(buoc):
        ht = kho.ma_moi()
        kho.them(z.bo, "hoi_thoai", ma=ht, nguoi=z.toi, ten=f"{QUY_TRINH[1]['ten']}: {b['ten']}", loai="nen", luc=luc(30))
        tin = nhet_tin(z, ht, [f"N:{b['giao'] or b['ten']}", f"Z:{QUY_TRINH[1]['ket'][i]}"], 29.5 - i * 0.1, lan=lan)
        kho.them(z.bo, "qt_buoc", ma=kho.ma_moi(), lan=lan, thu=i + 1, chang=i, buoc=chu_so(b), trang_thai="xong", hoi_thoai=ht, tin=tin, luc=luc(29.6 - i * 0.1), xong_luc=luc(29.5 - i * 0.1))
    z.goi("POST", f"/api/quy-trinh/{ma[0]}/chay", dau_vao="Bài giới thiệu ca cao quế, bản nháp ở Tiếp thị/Bài đăng nháp.txt.")  # bước đầu là duyệt nên dừng ngay ở đó, chưa gọi model


def su_kien(z: Zero) -> None:
    for s in SU_KIEN:
        r = z.goi("POST", "/api/su-kien", loai="webhook", **{k: s[k] for k in ("ten", "lam", "dich", "loc") if k in s})
        if s.get("tat"):
            z.goi("PATCH", f"/api/su-kien/{r['ma']}", bat=False)
        for t in s.get("tin", []):
            z.goi("POST", httpx.URL(r["dia_chi"]).path, **t)
    # Canh trang thì lúc tạo Zero phải ra mạng xem ngay, nên vào thẳng sổ. Bảy ngày nữa mới tới lần xem kế
    kho.them(z.bo, "sk_nguon", ma=kho.ma_moi(), nguoi=z.toi, loai="trang", ten="Giá cà phê nhân ở trang chợ nông sản", lam="bao", canh=chu_so({"url": "https://example.com/gia-ca-phe", "xem": "gia", "chu": "", "mon": "cà phê nhân", "muc": 95_000, "phut": 720}),
             moc=chu_so({"chu": "98.500 đ/kg"}), toi=time.time() + 7 * 86400, xem_luc=luc(2), luc=luc(260))


def cua_toi(z: Zero) -> None:
    for m in CUA_TOI:
        t = {k: v for k, v in m.items() if k not in ("sau", "gio", "tre", "xong", "ngay")}
        if "sau" in m:
            t["luc"] = (NAY + timedelta(days=m["sau"])).strftime("%Y-%m-%d") + (f"T{m['gio']}" if "gio" in m else "")
        ma = z.goi("POST", "/api/cua-toi", **t)["muc"]["ma"]
        if "tre" in m:
            kho.sua(z.bo, "vt_muc", ma, han=(NAY - timedelta(days=m["tre"])).strftime("%Y-%m-%d") + (f"T{m['gio']}" if "gio" in m else ""), nhac_luc=None, luc=luc(m["tre"] * 24 + 30))
        for n in m.get("ngay", []):
            z.goi("POST", f"/api/cua-toi/{ma}/xong", ngay=(NAY - timedelta(days=n)).strftime("%Y-%m-%d"))
        if m.get("xong"):
            z.goi("POST", f"/api/cua-toi/{ma}/xong")


# ---------- chuyên gia, team ----------
def chuyen_gia(z: Zero) -> dict[str, str]:
    ra = {}
    for c in CHUYEN_GIA:
        ra[c["ten"]] = ma = z.goi("POST", "/api/chuyen-gia", **{k: c[k] for k in ("ten", "mo_ta", "vai", "nhan")})["ma"]
        if c.get("ghim"):
            z.goi("PATCH", f"/api/chuyen-gia/{ma}", ghim=True)
        for d in c.get("tai_lieu", []):
            z.goi("POST", f"/api/chuyen-gia/{ma}/tai-lieu", duong=d)
    return ra


def team(z: Zero, cg: dict, nhi: str) -> None:
    for t in TEAM:
        p = z.goi("POST", "/api/team", ten=t["ten"], muc_dich=t["muc_dich"], cach=t["cach"], truong=cg[t["cg"][0]], chuyen_gia=[cg[c] for c in t["cg"]], nguoi=[nhi] if t["nhi"] else [])["ma"]
        nhet_tin(z, p, t["tin"], t["gio"], nguoi=z.toi, ai=cg)
        for v in t.get("viec", []):  # giao qua trang thì team gọi model làm ngay
            ma = kho.ma_moi()
            kho.them(z.bo, "phong_viec", ma=ma, phong=p, nguoi=z.toi, de=v["de"], trang_thai=v["sao"], ket=v["ket"], luc=luc(v["gio"] + 1), xong_luc=luc(v["gio"]) if v["sao"] == "xong" else "")
            for i, (ai, giao, tieu_chi) in enumerate(v["phan"], 1):
                kho.them(z.bo, "phong_phan", ma=kho.ma_moi(), viec=ma, so=i, chuyen_gia=cg[ai], giao=giao, tieu_chi=tieu_chi, can="[]" if i == 1 else "[1]", trang_thai="dat", lan=int(i == 2), nhan_xet="Khớp các tiêu chí.")


# ---------- khách ----------
def khach(z: Zero, tu_van: str) -> None:
    kenh = z.goi("POST", "/api/khach/kenh", loai="web", o={"ten_mien": "tiemcaphemay.vn", "loi_chao": "Dạ Mây chào anh chị, anh chị cần em giúp gì ạ?"})
    bot = z.goi("POST", "/api/bot-khach", ten="Bé Mây", chuyen_gia=tu_van, dat={"shop": TEN_NAO})["ma"]
    kho.sua(z.bo, "bk_bot", bot, xoa=1)  # chưa có bot thì tin khách mẫu không làm Zero đọc ra đơn: đơn mẫu tự ghi ở dưới, khỏi gọi model
    goc, z_khach, cac = f"/s/khung/{kenh['ngoai']}", httpx.Client(base_url=z.http.base_url, timeout=60, trust_env=False), []

    def nhan(k: dict) -> None:
        phien = z_khach.post(goc + "/vao").json()["phien"]
        ma = ""
        for i, t in enumerate(k["tin"]):
            vai, chu = t.split(":", 1)
            if vai == "K":
                z_khach.post(goc + "/tin", json={"chu": chu, "ma_tin": f"t{i}"}, headers={"X-Phien": phien}).raise_for_status()
                ma = ma or kho.mot(z.bo, "SELECT ma FROM kh_cuoc ORDER BY rowid DESC LIMIT 1")["ma"]
            elif vai == "T":
                z.goi("POST", f"/api/khach/cuoc/{ma}/gui", chu=chu)
            else:
                kho.them(z.bo, "kh_tin", ma=kho.ma_moi(), cuoc=ma, vai="bot", chu=chu, vet=chu_so({"bot": "Bé Mây", "model": "haiku"}), luc=kho.bay_gio())
                kho.sua(z.bo, "kh_cuoc", ma, cho_luc="")
        cac.append((k, ma))
    for i, k in enumerate(sorted(KHACH, key=lambda k: -k["gio"])):
        if i % 5 == 0:
            z.goi("GET", "/api/khach/cuoc")  # như người đang mở Hộp thư: khỏi reo chuông từng tin
        nhan(k)
    for k, ma in cac:
        ho_so = kho.mot(z.bo, "SELECT khach FROM kh_cuoc WHERE ma=?", ma)["khach"]
        z.goi("PATCH", f"/api/khach/ho-so/{ho_so}", ten=k["ten"], **k.get("ho_so", {}))
        if k.get("nhan") or k.get("ghim"):
            z.goi("PATCH", f"/api/khach/cuoc/{ma}", nhan=k.get("nhan", []), ghim=bool(k.get("ghim")))
        if k.get("ghi"):
            z.goi("POST", f"/api/khach/ho-so/{ho_so}/ghi-chu", chu=k["ghi"])
        for d in k.get("don", []):
            nd = {"mon": [{"ten": t, "sl": sl, "gia": g, "ghi": ""} for t, sl, g in d["mon"]], "luc": don_khach._ngay(d["luc"]), "ten": k["ten"], "dien_thoai": k.get("ho_so", {}).get("dien_thoai", ""), "dia_chi": d.get("toi", ""), "ghi": d.get("ghi", ""), "phi": d.get("phi"), "lay": not d.get("toi")}
            ma_don = don_khach._them(z.bo, d.get("kieu", "don"), kho.mot(z.bo, "SELECT * FROM kh_cuoc WHERE ma=?", ma), nd)
            if d["sao"] in ("chot", "giao"):
                z.goi("POST", f"/api/don-khach/{ma_don}/chot", bao=False, van_nhan=True)  # dựng lúc khuya thì giờ hẹn trong dữ liệu mẫu đã qua: vẫn xác nhận, kẻo công cụ chỉ chạy được ban ngày
            if d["sao"] in ("giao", "bo"):
                z.goi("POST", f"/api/don-khach/{ma_don}/{d['sao']}", **({"roi": True} if d["sao"] == "giao" else {}))
            if d["sao"] == "chot":
                kho.sua(z.bo, "dk_don", ma_don, bao_nd=chu_so(nd))  # tiệm đã báo khách trong đoạn chat
            kho.sua(z.bo, "dk_don", ma_don, luc=luc(k["gio"]), **({"chot_luc": luc(k["gio"])} if d["sao"] != "nhap" else {}))
        tin = kho.doc(z.bo, "SELECT ma, vai FROM kh_tin WHERE cuoc=? ORDER BY so", ma)
        gio_tin = [k["gio"] + (len(tin) - 1 - i) * 0.05 for i in range(len(tin))]
        for t, g in zip(tin, gio_tin):
            kho.sua(z.bo, "kh_tin", t["ma"], luc=luc(g))
        cho = next((g for i, g in enumerate(gio_tin) if all(t["vai"] == "khach" for t in tin[i:])), None)
        if cho is None:
            z.goi("GET", f"/api/khach/cuoc/{ma}")  # đã trả lời thì đã đọc
        elif k.get("nhap"):
            bot_khach.dat_nhap(z.bo, ma, k["nhap"], bot=bot)
        kho.sua(z.bo, "kh_cuoc", ma, luc=luc(k["gio"]), cho_luc=luc(cho) if cho is not None else "", can=k.get("can", ""))
        kho.sua(z.bo, "kh_khach", ho_so, luc=luc(gio_tin[0]))
        kho.them(z.bo, "bk_luot", bot=bot, cuoc=ma, ket="gui", model="haiku", ms=3_900, tien=0.0004, luc=luc(k["gio"]))
    kho.sua(z.bo, "bk_bot", bot, xoa=0)
    z.goi("PATCH", f"/api/bot-khach/{bot}", kenh=[kenh["ma"]], che_do="soan")


# ---------- kiến thức ----------
def wiki(z: Zero) -> None:
    for i, (thu_muc, ten, chu, noi) in enumerate(WIKI):
        z.len(f"Wiki/{thu_muc}/{ten}.md", (chu.strip() + ("\n\n## Liên quan\n\n" + "\n".join(f"- [[{n}]]" for n in noi) if noi else "") + "\n").encode(), gio=i * 17 % 500 + 2)


def bai_hoc(z: Zero) -> None:
    for b in BAI_HOC:
        ma = hoc.them(z.bo, b["khi_nao"], b["dung_la"], b["sai_gi"], b["cau_hoi"])["ma"]
        kho.sua(z.bo, "bai_hoc", ma, luc=luc(b["gio"]))
        if "dat" in b:
            kho.them(z.bo, "lan_thu", ma=kho.ma_moi(), bai_hoc=ma, luc=luc(b["gio"] - 1), tra_loi="Doanh thu hôm qua là 7.245.000 đ.", dat=int(b["dat"]), vi_sao=b["vi_sao"])
        if b.get("tat"):
            z.goi("PATCH", f"/api/bai-hoc/{ma}", bat=False)


def ky_nang(z: Zero) -> None:
    for k in KY_NANG:
        ma = z.goi("POST", "/api/ky-nang", **{x: k[x] for x in ("ten", "khi_nao", "chu", "nhom")})["ma"]
        if k.get("tat"):
            z.goi("PATCH", f"/api/ky-nang/{ma}", bat=False)


def chia_se(z: Zero, cuoc: dict) -> None:
    tao = lambda **t: z.goi("POST", "/api/chia-se", **t)["ma"]  # noqa: E731
    tao(duong="Thực đơn/Trang thực đơn.html", ten="Thực đơn gửi khách đặt tiệc", so_ngay=90, dia_chi="thuc-don")
    tao(duong="Kế toán/Doanh thu tháng 12.xlsx", ten="Doanh thu tháng 12 cho kế toán", so_ngay=7, mat_khau=MAT_KHAU, song=False)
    tao(tin=cuoc["Kế hoạch mở quán thứ hai ở Đà Lạt"][1], het_cuoc=True, ten="Kế hoạch mở quán thứ hai ở Đà Lạt, bản gửi anh em góp vốn đọc trước buổi họp")
    z.goi("PATCH", f"/api/chia-se/{tao(duong='Thực đơn/Thực đơn mùa đông.docx', ten='Thực đơn mùa đông')}", bat=False)
    het = tao(duong="Ảnh/Mặt tiền ban đêm.jpg", so_ngay=1)
    kho.sua("", "chia_se", het, het_han=time.time() - 86400, luot_xem=14, xem_cuoi=luc(30))


def code(z: Zero, goc: Path) -> None:
    for c in CODE:
        cho, tep = goc.with_name(goc.name + "-code") / c["thu_muc"], list(c["tep"].items())

        def ghi(ten: str, chu: str) -> None:
            cho.mkdir(parents=True, exist_ok=True)
            (cho / ten).write_text(chu, "utf-8", newline="\n")
        for t in tep[:-1]:
            ghi(*t)
        ma = z.goi("POST", "/api/ma-nguon", thu_muc=str(cho), ten=c["ten"])["ma"]
        ghi(*tep[-1])  # tệp cuối có sau khi mở phiên, để thẻ Thay đổi có thứ để xem
        nhet_tin(z, ma, c["tin"], c["gio"])


# ---------- câu hỏi thật ----------
def hoi_that(z: Zero) -> None:
    def hoi(c: tuple[str, str]) -> str:
        ht = z.goi("POST", "/api/hoi-thoai")["ma"]
        tin = z.goi("POST", f"/api/hoi-thoai/{ht}/tin", chu=c[1])["tin_zero"]["ma"]
        cuoi = {}
        with z.http.stream("GET", f"/api/tin/{tin}/dong?tu=1") as r:
            for dong in r.iter_lines():
                cuoi = json.loads(dong)
                if cuoi["kieu"] == "the" and cuoi["the"]["trang_thai"] == "cho":  # mọi câu đều chỉ cần chữ và tệp trong bộ não
                    z.goi("POST", f"/api/the/{cuoi['the']['ma']}", dong_y=False)
        t = cuoi["tin"]
        return f"  {c[0]}: {t['trang_thai']}, {(t['ms'] or 0) / 1000:.0f} giây, {len(t['chu'])} chữ" + (f", {t['loi']}" if t["loi"] else "")
    with ThreadPoolExecutor(3) as nhom:
        for d in nhom.map(hoi, CAU_THAT):
            print(d, flush=True)


def dem(z: Zero) -> dict[str, int]:
    """Mỗi trang đang có bao nhiêu dòng, hỏi lại qua đường web."""
    xem = lambda d: z.goi("GET", d)  # noqa: E731
    bang, ct, kn, don = xem("/api/bang-viec"), xem("/api/cua-toi"), xem("/api/ky-nang"), z.http.get("/api/don-khach", params={"loc": ""}).json()
    return {"Trò chuyện": len(xem("/api/hoi-thoai")), "Đã cất": len(xem("/api/hoi-thoai?kho=cat")), "Thùng rác trò chuyện": len(xem("/api/hoi-thoai?kho=rac")), "Dự án": len(xem("/api/du-an")["ds"]),
            "Việc": len(bang["viec"]), "Việc cần người": len(bang["can"]), "Việc đã xong": len(bang["xong"]), "Quy trình": len(xem("/api/quy-trinh")), "Sự kiện": len(xem("/api/su-kien")),
            "Của tôi": sum(len(ct[k]) for k in ("viec", "hen", "thoi_quen", "xong")), "Chuyên gia": len(xem("/api/chuyen-gia")["ds"]), "Team": len(xem("/api/team")["ds"]), "Khách": len(xem("/api/khach/cuoc")["ds"]), "Đơn và lịch": len(don["ds"]),
            "Ghi chú": xem("/api/wiki")["tong"], "Tệp": sum(1 for t in kho.cac_tep(kho.thu_muc_tep(z.bo)) if not t.name.endswith(".md")), "Tệp trong thùng rác": len(xem("/api/tep/rac")), "Trí nhớ": kho.mot(z.bo, "SELECT count(*) n FROM dieu WHERE xoa_luc=''")["n"],
            "Bài học": len(xem("/api/bai-hoc")), "Chia sẻ": len(xem("/api/chia-se")["ds"]), "Kỹ năng": len(kn["ky_nang"]), "Code": len(xem("/api/ma-nguon")["phien"]), "Chuông": len(xem("/api/bao")["ds"])}


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    d = argparse.ArgumentParser(description="Đổ dữ liệu mẫu vào một Zero thử còn trống")
    d.add_argument("cong", type=int)
    d.add_argument("--nhanh", action="store_true", help="không hỏi model thật")
    v, dau = d.parse_args(), time.time()
    if v.cong == 7801:
        dung_lai("Cổng 7801 là Zero đang dùng thật. Mở một Zero thử ở cổng khác.")
    z = Zero(v.cong)
    try:
        trong = z.http.get("/api/toi").json().get("lan_dau")
    except httpx.HTTPError:
        dung_lai(f"Không có Zero nào ở cổng {v.cong}.")
    if not trong:
        dung_lai("Zero này đã có dữ liệu nên dừng lại, không thêm gì. Muốn dựng lại thì mở Zero với một thư mục dữ liệu mới.")
    goc = tim_du_lieu(v.cong)
    kho.dat_goc(goc)

    t = z.goi("POST", "/api/lan-dau", ten=CHU, mat_khau=MAT_KHAU, ten_bo_nao=TEN_NAO)
    z.bo, z.toi = t["bo_nao"][0]["ma"], t["nguoi"]["ma"]
    nhi = z.goi("POST", "/api/nguoi", ten=NGUOI_NHA, mat_khau=MAT_KHAU, ten_bo_nao="Sổ của Nhi")["ma"]
    for i, (ten, tho) in enumerate(cac_tep()):
        z.len(ten, tho, gio=i * 23 % 600 + 1)
    z.goi("POST", "/api/tep/xoa", duong=["Nháp/Bảng giá cũ 2024.csv", "Nháp/Ảnh mờ.jpg", "Nháp/Ghi vội.txt"])
    wiki(z)
    z.goi("POST", "/api/wiki/hom-nay", chu="Máy xay kêu to, gọi anh Lực qua xem.")
    cg = chuyen_gia(z)
    khach(z, cg["Tư vấn khách"])  # trước khi Nhi vào chung bộ não, để chuông của Nhi không đầy tin khách
    z.goi("POST", f"/api/bo-nao/{z.bo}/nguoi", nguoi=nhi, vao=True)
    cuoc = tro_chuyen(z, cg, nhi)
    team(z, cg, nhi)
    viec(z, cg)
    quy_trinh(z, cg)
    su_kien(z)
    cua_toi(z)
    for i, x in enumerate(TRI_NHO):
        kho.sua(z.bo, "dieu", z.goi("POST", "/api/tri-nho", **x)["ma"], luc=luc(i * 31 + 5))
    bai_hoc(z)
    ky_nang(z)
    chia_se(z, cuoc)
    code(z, goc)
    het = time.time() + 20
    while not any(c["kieu"] == "buoc" for c in z.goi("GET", "/api/bang-viec")["can"]):  # quy trình vừa chạy tới bước duyệt
        if time.time() > het:
            dung_lai("Quy trình chưa dừng ở bước duyệt sau 20 giây.")
        time.sleep(0.2)
    print(f"Dựng xong dữ liệu mẫu sau {time.time() - dau:.0f} giây.", flush=True)
    if not v.nhanh:
        print("Hỏi model thật:", flush=True)
        hoi_that(z)
        print(f"Tất cả hết {time.time() - dau:.0f} giây.")
    print("Số dòng: " + ", ".join(f"{k} {n}" for k, n in dem(z).items()))
    print(f"Mở http://127.0.0.1:{v.cong}, đăng nhập {CHU} (Chủ) hoặc {NGUOI_NHA}, mật khẩu thử của cả hai: {MAT_KHAU}\nDữ liệu ở {goc}, thư mục của phiên Code ở {goc}-code. Xoá cả hai khi xong.")


if __name__ == "__main__":
    main()
