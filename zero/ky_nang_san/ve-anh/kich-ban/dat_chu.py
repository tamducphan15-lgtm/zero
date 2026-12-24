"""Đặt chữ tiếng Việt lên ảnh bằng phông thật của máy: python -X utf8 dat_chu.py khai.json. Cách khai xem SKILL.md."""
import json
import os
import sys
import unicodedata
from pathlib import Path

from PIL import Image, ImageColor, ImageDraw, ImageFont, ImageStat

sys.stdout.reconfigure(encoding="utf-8")
CHO_PHONG = [Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts", Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft/Windows/Fonts", Path("/usr/share/fonts/truetype/dejavu"), Path("/System/Library/Fonts/Supplemental")]
PHONG = {"thuong": ["segoeui.ttf", "arial.ttf", "Arial.ttf", "DejaVuSans.ttf"], "dam": ["segoeuib.ttf", "arialbd.ttf", "Arial Bold.ttf", "DejaVuSans-Bold.ttf"],
         "chan": ["cambria.ttc", "times.ttf", "Times New Roman.ttf", "DejaVuSerif.ttf"], "chan_dam": ["cambriab.ttf", "timesbd.ttf", "Times New Roman Bold.ttf", "DejaVuSerif-Bold.ttf"]}


def dung(loi: str):
    sys.exit("LỖI: " + loi)


def co_du_chu(tep: Path, chu: str) -> bool:
    """Phông thiếu một chữ có dấu thì vẽ ra ô vuông, nên thử từng chữ trước."""
    p = ImageFont.truetype(tep, 40)
    trong = bytes(p.getmask("\uffff"))
    return all(c.isspace() or bytes(p.getmask(c)) != trong for c in set(chu))


def tim_phong(ten: str, chu: str) -> Path:
    if ten.lower().endswith((".ttf", ".otf", ".ttc")):
        ds = [Path(ten), *(c / ten for c in CHO_PHONG)]
    elif ten in PHONG:
        ds = [c / t for t in PHONG[ten] for c in CHO_PHONG]
    else:
        dung(f"không có kiểu phông {ten}. Dùng một trong: {', '.join(PHONG)}, hoặc tên tệp .ttf.")
    return next((d for d in ds if d.is_file() and co_du_chu(d, chu)), None) or dung(f"không phông nào của máy có đủ chữ cho: {chu}")


def rong_chu(phong, chu: str) -> float:
    """Tới mép nét vẽ cuối: móc của Ơ, Ư nhô ra ngoài bề rộng phông khai."""
    return max(phong.getlength(chu), phong.getbbox(chu)[2])


def xuong_dong(chu: str, phong, rong: float) -> list[str] | None:
    """Ngắt giữa hai chữ. Có chữ dài hơn cả ô thì None."""
    ra = []
    for doan in chu.split("\n"):
        dong = ""
        for tu in doan.split():
            if rong_chu(phong, tu) > rong:
                return None
            thu = f"{dong} {tu}".strip()
            if rong_chu(phong, thu) <= rong:
                dong = thu
            else:
                ra.append(dong)
                dong = tu
        ra.append(dong)
    return ra


def sang(mau) -> float:
    t = [c / 255 / 12.92 if c / 255 <= 0.03928 else ((c / 255 + 0.055) / 1.055) ** 2.4 for c in mau[:3]]
    return 0.2126 * t[0] + 0.7152 * t[1] + 0.0722 * t[2]


def tuong_phan(a, b) -> float:
    x, y = sorted((sang(a), sang(b)), reverse=True)
    return (x + 0.05) / (y + 0.05)


def chinh(khai: dict, goc: Path) -> None:
    nen = khai["nen"]
    if isinstance(nen, dict):
        anh = Image.new("RGB", (nen["rong"], nen["cao"]), nen.get("mau", "#FFFFFF"))
    else:
        if not (goc / nen).is_file():
            dung(f"không thấy ảnh nền {goc / nen}")
        anh = Image.open(goc / nen).convert("RGB")
    ve = ImageDraw.Draw(anh)
    W, H = anh.size
    for c in khai["chu"]:
        chu = unicodedata.normalize("NFC", c["chu"]).strip()
        x0, y0, x1, y1 = (v / 100 * (W if i % 2 == 0 else H) for i, v in enumerate(c["o"]))
        if not (0 <= x0 < x1 <= W and 0 <= y0 < y1 <= H):
            dung(f"ô của \"{chu}\" sai: cần trái < phải, trên < dưới, từ 0 tới 100.")
        tep, mau = tim_phong(c.get("phong", "thuong"), chu), ImageColor.getrgb(c.get("mau", "#111111"))
        le = (y1 - y0) * 0.12 if c.get("tam") else 0
        rong, cao = x1 - x0 - 2 * le, y1 - y0 - 2 * le
        for co in range(int(min(cao, c.get("co", 100) / 100 * H)), 9, -1):
            phong = ImageFont.truetype(tep, co)
            dong, buoc = xuong_dong(chu, phong, rong), co * 1.28  # đủ chỗ cho dấu chồng như Ế, Ỗ và chân chữ ở dòng trên
            if dong and buoc * len(dong) <= cao:
                break
        else:
            dung(f"ô quá nhỏ cho \"{chu}\". Nới ô hoặc bớt chữ.")
        if c.get("tam"):
            ve.rounded_rectangle((x0, y0, x1, y1), radius=min(y1 - y0, x1 - x0) * 0.12, fill=ImageColor.getrgb(c["tam"]))
        vung = anh.crop((int(x0), int(y0), int(x1), int(y1)))
        thap = tuong_phan(mau, ImageStat.Stat(vung).mean)
        roi = max(ImageStat.Stat(vung).stddev)
        y = y0 + le + (cao - buoc * len(dong)) / 2
        for d in dong:
            x = x0 + le + {"trai": 0, "giua": (rong - rong_chu(phong, d)) / 2, "phai": rong - rong_chu(phong, d)}[c.get("can", "giua")]
            ve.text((x, y + buoc / 2), d, font=phong, fill=mau, anchor="lm")
            y += buoc
        nhac = " KHÓ ĐỌC: màu chữ gần màu nền, đổi màu hoặc thêm tam." if thap < 3 else " KHÓ ĐỌC: nền rối, nên thêm tam." if roi > 55 else ""
        print(f"- \"{chu}\": {tep.name}, cỡ {co}px, {len(dong)} dòng, tương phản {thap:.1f}.{nhac}" + (" Chữ nhỏ quá cho màn hình điện thoại." if co < W * 0.022 else ""))
    ra = goc / khai["ra"]
    ra.parent.mkdir(parents=True, exist_ok=True)
    anh.save(ra)
    print(f"Đã ghi {ra} ({W}x{H}). Mở ảnh ra xem lại từng dấu.")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        dung("chạy: python -X utf8 dat_chu.py khai.json")
    tep_khai = Path(sys.argv[1]).resolve()
    chinh(json.loads(tep_khai.read_text("utf-8-sig")), tep_khai.parent)
