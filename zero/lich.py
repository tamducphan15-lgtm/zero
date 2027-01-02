"""Lịch của một việc: kiểm lời đặt, tính lần tới, nói thành lời. Hàm thuần, giờ máy, giờ nào cũng do nơi gọi đưa vào."""

import calendar
import re
from datetime import datetime, timedelta

from .loi import Loi

THU = ["thứ Hai", "thứ Ba", "thứ Tư", "thứ Năm", "thứ Sáu", "thứ Bảy", "Chủ nhật"]
PHUT_IT_NHAT = 5
# khuôn lịch cho công cụ của Zero
KHUON = {
    "type": "object",
    "required": ["kieu"],
    "description": "Lịch, theo giờ máy. Zero tự tính lần tới.",
    "properties": {
        "kieu": {
            "type": "string",
            "enum": ["lam_ngay", "mot_lan", "ngay", "tuan", "thang", "moi", "su_kien"],
            "description": "lam_ngay: bắt đầu ngay ở phía sau, người dùng khỏi đợi, xong thì tự báo. mot_lan: một lần, kèm luc hoặc sau_phut. ngay: mỗi ngày, kèm gio. tuan: các thứ trong tuần, kèm thu, gio. "
            "thang: mỗi tháng, kèm ngay, gio. moi: cứ mấy phút một lần, kèm phut. su_kien: mỗi khi có chuyện từ ngoài, kèm khi.",
        },
        "luc": {"type": "string", "description": "Ngày giờ, viết 2026-12-24T15:00."},
        "sau_phut": {"type": "integer", "description": "Bao nhiêu phút nữa. Dùng thay luc khi người dùng nói 'lát nữa', '15 phút nữa'."},
        "gio": {"type": "string", "description": "Giờ trong ngày, viết 07:00 hay 21:30."},
        "thu": {
            "type": "array",
            "items": {"type": "integer"},
            "description": "0 là thứ Hai, 1 là thứ Ba, ... 5 là thứ Bảy, 6 là Chủ nhật.",
        },
        "ngay": {"type": "integer", "description": "Ngày trong tháng, 1 tới 31. Ngày cuối tháng thì 31."},
        "phut": {"type": "integer", "description": "Số phút giữa hai lần, ít nhất 5."},
        "khi": {"type": "string", "description": "Chuyện gì xảy ra thì chạy, vài chữ. Ví dụ: có đơn mới."},
    },
}


def chuan(l: dict, nay: datetime) -> dict:
    """Lời đặt lịch thành đúng một trong các khuôn. Sai thì nói rõ sai gì để người, hay model, sửa được ngay."""
    kieu = l.get("kieu") if isinstance(l, dict) else None
    if kieu == "mot_lan":
        if l.get("sau_phut"):
            luc = nay + timedelta(minutes=_so(l["sau_phut"], "sau_phut", 1, 60 * 24 * 366))
        else:
            try:
                luc = datetime.fromisoformat(str(l.get("luc") or "").strip())
            except ValueError:
                raise Loi("Thiếu ngày giờ, hoặc viết sai. Viết như 2026-12-24T15:00.") from None
            luc = luc.astimezone().replace(tzinfo=None) if luc.tzinfo else luc
        if luc <= nay:
            raise Loi(f"{noi_luc(luc)} đã qua rồi. Bây giờ là {noi_luc(nay)}.", "Chọn giờ khác.")
        return {"kieu": kieu, "luc": luc.isoformat(timespec="seconds")}
    if kieu == "ngay":
        return {"kieu": kieu, "gio": _gio(l)}
    if kieu == "tuan":
        thu = l.get("thu")
        if not isinstance(thu, list) or not thu:
            raise Loi("Chưa chọn thứ nào trong tuần.")
        return {"kieu": kieu, "thu": sorted({_so(t, "thứ", 0, 6) for t in thu}), "gio": _gio(l)}
    if kieu == "thang":
        return {"kieu": kieu, "ngay": _so(l.get("ngay"), "ngày trong tháng", 1, 31), "gio": _gio(l)}
    if kieu == "moi":
        return {"kieu": kieu, "phut": _so(l.get("phut"), "số phút giữa hai lần", PHUT_IT_NHAT, 60 * 24 * 31)}
    if kieu == "su_kien":
        return {"kieu": kieu, "khi": str(l.get("khi") or "").strip()[:200]}
    if kieu == "lam_ngay":
        return {"kieu": kieu}
    raise Loi("Chưa rõ lịch. Chọn một trong: lam_ngay, mot_lan, ngay, tuan, thang, moi, su_kien.")


def _so(vat, ten: str, tu: int, den: int) -> int:
    try:
        so = int(vat)
    except (TypeError, ValueError):
        so = tu - 1
    if not tu <= so <= den:
        raise Loi(f"Phần {ten} phải là số từ {tu} tới {den}.")
    return so


def _gio(l: dict) -> str:
    m = re.fullmatch(r"(\d{1,2}):(\d{2})(?::\d{2})?", str(l.get("gio") or "").strip())
    if not m or int(m[1]) > 23 or int(m[2]) > 59:
        raise Loi("Thiếu giờ, hoặc viết sai. Viết như 07:00 hay 21:30.")
    return f"{int(m[1]):02}:{m[2]}"


def lan_toi(l: dict, sau: datetime, truoc: datetime | None = None) -> datetime | None:
    """Lần chạy đầu tiên sau `sau`, trống là không còn lần nào. `truoc` là lần hẹn vừa rồi của việc lặp theo phút, để nhịp không trôi."""
    kieu = l["kieu"]
    if kieu == "su_kien":
        return None
    if kieu == "lam_ngay":
        return None if truoc else sau
    if kieu == "mot_lan":
        luc = datetime.fromisoformat(l["luc"])
        return luc if luc > sau else None
    if kieu == "moi":
        nhip = timedelta(minutes=l["phut"])
        return sau + nhip if truoc is None or truoc > sau else truoc + ((sau - truoc) // nhip + 1) * nhip
    gio = datetime.strptime(l["gio"], "%H:%M").time()
    if kieu == "thang":
        nam, thang = sau.year, sau.month
        while True:
            luc = datetime.combine(datetime(nam, thang, min(l["ngay"], calendar.monthrange(nam, thang)[1])), gio)
            if luc > sau:
                return luc
            nam, thang = (nam, thang + 1) if thang < 12 else (nam + 1, 1)
    thu = l["thu"] if kieu == "tuan" else range(7)
    ung = (datetime.combine(sau.date() + timedelta(days=i), gio) for i in range(8))
    return next(luc for luc in ung if luc > sau and luc.weekday() in thu)


def mot_lan(l: dict) -> bool:
    """Chạy xong một lần là hết việc."""
    return l["kieu"] in ("mot_lan", "lam_ngay")


def noi_gio(gio: str) -> str:
    """Giờ cho người đọc, cùng kiểu với `web/js/ngay-gio.js`: "07:00" trong sổ là "7:00"."""
    return gio.removeprefix("0")


def noi_luc(luc: datetime) -> str:
    return f"{noi_gio(f'{luc:%H:%M}')} {THU[luc.weekday()]}, {luc:%d/%m/%Y}"


def bang_loi(l: dict) -> str:
    kieu = l["kieu"]
    if kieu == "su_kien":
        return f"Khi {l['khi'] or 'có sự kiện'}"
    if kieu == "lam_ngay":
        return "Làm ngay, chạy phía sau"
    if kieu == "mot_lan":
        return "Một lần, " + noi_luc(datetime.fromisoformat(l["luc"]))
    if kieu == "moi":
        gio, le = divmod(l["phut"], 60)
        return f"Cứ {gio} giờ một lần" if not le else f"Cứ {l['phut']} phút một lần"
    if kieu == "thang":
        cuoi = ", tháng không có ngày đó thì ngày cuối tháng" if l["ngay"] > 28 else ""
        return f"{noi_gio(l['gio'])}, ngày {l['ngay']} mỗi tháng{cuoi}"
    thu = l["thu"] if kieu == "tuan" else list(range(7))
    if len(thu) == 7:
        return f"{noi_gio(l['gio'])} mỗi ngày"
    lien = len(thu) > 2 and thu[-1] - thu[0] == len(thu) - 1
    return f"{noi_gio(l['gio'])} " + (f"{THU[thu[0]]} tới {THU[thu[-1]]}" if lien else ", ".join(THU[t] for t in thu)) + " mỗi tuần"
