"""Bot khách được tra cứu: người quản bot chọn đúng vài thứ bot được xem, như tồn kho hay đơn của chính khách đó. Không có đường nào để bot sửa, gửi hay đặt gì.

Model không gọi công cụ và không đặt tham số. Mã đọc câu khách để lấy tên món hay mã đơn, mã gọi, mã chỉ giữ các trường người quản bot đã đánh dấu, rồi mới đưa vào phần Tài liệu của câu trả lời (`bot_khach.soan`). Câu trả lời vẫn qua `kiem_khach.py` rồi người đọc mới gửi.
Đơn: đơn trong sổ của Zero thì chỉ đơn gắn với chính cuộc chat; đơn ở ứng dụng ngoài thì phải khớp cả mã đơn lẫn 4 số cuối điện thoại ghi trên đơn. Thiếu, sai hay không có đơn đó thì model nhận đúng một câu như nhau, nên không lộ mã nào có thật."""
import asyncio
import json
import re
import time
from datetime import datetime, timedelta
from functools import lru_cache
from pathlib import Path

import mcp.types as mt
from fastapi import APIRouter, Body, Depends

from .. import cong_ung_dung, doc_vp, ghi_chu, ket_noi, kho, kiem_khach, luot, mang, nhat_ky, quyen
from ..duong import bo, can
from ..loi import Loi
from . import bot_khach, cong_su, khach

# bt_nguon: một thứ bot được tra. kieu: xem KIEU. dat: bang {tep, trang, o_ten, noi} | mon {ung_dung, cong_cu, tham_so, o_ten, noi} | don {ung_dung, cong_cu, tham_so, o_ma, o_sdt, noi}; noi là [[trường, bot gọi là gì]]
# bt_lan: mỗi lần tra. hoi: tên món hay mã đơn mã rút ra từ câu khách. ket: thay | khong_thay | thieu | sai | hong. thay: đúng chữ đã đưa cho model
BANG = ["""
    CREATE TABLE bt_nguon(ma TEXT PRIMARY KEY, bot TEXT NOT NULL, kieu TEXT NOT NULL, ten TEXT NOT NULL, dat TEXT NOT NULL DEFAULT '{}', bat INTEGER NOT NULL DEFAULT 1, nguoi TEXT NOT NULL, luc TEXT NOT NULL);
    CREATE TABLE bt_lan(so INTEGER PRIMARY KEY AUTOINCREMENT, bot TEXT NOT NULL, cuoc TEXT NOT NULL, ten TEXT NOT NULL, hoi TEXT NOT NULL, ket TEXT NOT NULL, thay TEXT NOT NULL DEFAULT '', ms INTEGER NOT NULL, luc TEXT NOT NULL);
    CREATE INDEX bt_lan_theo_cuoc ON bt_lan(cuoc, luc)"""]
KIEU = {"don_minh": "Đơn và lịch của chính khách", "bang": "Bảng trong tệp", "mon": "Tra món ở ứng dụng", "don": "Tra đơn ở ứng dụng"}
HAN, SAI_TOI_DA, TRONG, TOI_DA_MON, TOI_DA_DONG = 5, 3, timedelta(hours=1), 4, 8  # giây cho cả lần tra; số lần sai mã đơn trong một giờ; số món, số dòng mỗi lần
GIU_LAN = 2000
CHUA_RO_DON = ("Khách hỏi về một đơn hàng mà chưa tra được với những gì khách đã gửi. Xin khách nhắn đủ mã đơn và 4 số cuối của số điện thoại lúc đặt hàng. "
               "Không nói đơn đó có hay không có, đúng hay sai, không đoán tình trạng đơn. Phần này không cần goi_nguoi.")
XIN_MA = "Dạ anh/chị cho em xin mã đơn và 4 số cuối của số điện thoại lúc đặt hàng, em kiểm tra ngay ạ."
_CAU_DON = re.compile(r"\b(?:don|ma|van don|shipper|dang giao|da giao|da gui|so cuoi|so dien thoai)\b")
_HOI_DON = re.compile(r"\b(?:(?:ma|kiem tra|tra cuu|tra|coi|xem|tinh trang|theo doi) (?:giup )?(?:\w+ )?(?:don|van don)\b(?! gia)|van don|don (?:\w+ ){0,5}?(?:toi dau|den dau|(?:giao|di|gui|ve|toi|den|xong) chua|sao roi|the nao roi|(?:bao gio|khi nao|chung nao) (?:toi|den|nhan|giao|co))|"
                      r"(?:hang|do) (?:\w+ ){0,3}(?:(?:giao|gui|ve) chua|toi dau|den dau)|don (?:hang )?(?:so |ma )?[a-z]{0,6} ?\d{3,}\b(?! 000)|don (?:hang )?(?:so|ma) \w*\d|ma [a-z]{1,6}\d{3,}\b.*\bdon\b(?! gia))")
_MA_DON = re.compile(r"(?<![\w@.])#?([A-Za-z]{0,6}[-_.]?\d[\w.-]{1,22})(?![\w@])")
_NOI_DON = re.compile(r"\b(?:đang (?:giao|chuẩn bị|vận chuyển|trên đường|đóng gói)|đã (?:giao|gửi|nhận đơn|xuất kho|ship|xác nhận|h(?:uỷ|ủy))|(?:không|chưa) (?:tìm )?thấy (?:mã )?đơn|không có (?:mã )?đơn|đơn (?:\w+ )?không tồn tại|(?:mã đơn|số điện thoại|số cuối) (?:\w+ )?(?:sai|không đúng|không khớp))\b")  # đọc cả dấu: "dạ gửi" không phải "đã gửi"
_HOI_MON = re.compile(r"\b(?:con|het|san|ton|gia|nhieu|nhiu|size|mau|co|khong|ko|hong|bao)\b|\?")
_TIEN, _TON = re.compile(r"\b(?:gia|tien|tong|price|total|amount)\b"), re.compile(r"\b(?:ton|con|so luong|stock|qty|quantity|available|inventory|on hand)\b")
# Trường không bao giờ tới tay bot dù có đánh dấu, và trường thường là chuyện trong nhà hay của khách khác nên để sẵn là không
_CAM = re.compile(r"\b(?:gia (?:nhap|von|mua|si)|von|cost|import price|purchase price|wholesale|profit|margin|loi nhuan|lai|password|mat khau|token|secret|key)\b")
_KIN = re.compile(r"\b(?:phone|mobile|sdt|dien thoai|so dt|address|dia chi|email|note|notes|ghi chu|khach|customer|buyer|nguoi (?:nhan|mua|dat)|full ?name|nha cung cap|supplier|staff|nhan vien|user|debt|cong no)\b")


class La(Exception):
    """Kết quả không ở dạng bot dám nói: để nhân viên xem."""


# ---------- đọc câu khách ----------
def _ngu_canh(tin: list[dict]) -> tuple[str, str, str]:
    """(các tin khách vừa nhắn, cả mấy tin khách gần đây, câu cuối của tiệm)."""
    cum = bot_khach._cum_cuoi(tin)
    truoc = tin[:len(tin) - len(cum)]
    return "\n".join(t["chu"] for t in cum), "\n".join(t["chu"] for t in tin[-12:] if t["vai"] == "khach"), next((t["chu"] for t in reversed(truoc) if t["vai"] != "khach"), "")


def _la_ma(x: str) -> str:
    x = x.strip(".-_")
    khong = r"\d{1,2}|\d{9,11}|\d{1,3}(?:\.\d{3})+(?:đ|d|vnd)?|\d+(?:[.,]\d+)?(?:k|h|kg|g|ml|cm|đ|d|vnd)|\d{1,2}[hg]\d{0,2}|\d{1,2}[.-]\d{1,2}(?:[.-]\d{2,4})?|\d{4}-\d{2}-\d{2}"  # số đếm, số điện thoại, tiền, giờ, ngày
    return "" if re.fullmatch(khong, x, re.I) else x


def hoi_don(tin: list[dict]) -> tuple[str, str] | None:
    """Khách đang hỏi một đơn thì trả (mã đơn, 4 số cuối điện thoại), chưa có thì để trống. Không hỏi đơn thì trả None."""
    nay, gan, tiem = _ngu_canh(tin)
    dang_xin = "4 so cuoi" in kiem_khach.gon(tiem) or "ma don" in kiem_khach.gon(tiem)
    if not _HOI_DON.search(kiem_khach.gon(nay)) and not (dang_xin and re.search(r"\d{3}", nay)):
        return None
    ma = bon = ""
    for chu in (nay, gan):
        so = [re.sub(r"\D", "", m[0]) for m in kiem_khach._DIEN_THOAI.finditer(chu)]
        sach = kiem_khach._DIEN_THOAI.sub(" ", chu)
        cuoi = [m[1] for m in re.finditer(r"(?:cuối|cuoi|đuôi|duoi)[^\d\n]{0,25}(\d{4})(?!\d)", sach, re.I)] or [m[0] for m in re.finditer(r"(?<![\w.,#-])\d{4}(?![\w.,-]*\d)", sach) if dang_xin]
        bon = bon or (so[-1][-4:] if so else cuoi[-1] if cuoi else "")
        ma = ma or next((x for m in _MA_DON.finditer(sach) if (x := _la_ma(m[1])) and x != bon), "")
    return ma[:24], bon


def _chuan_ma(x) -> str:
    return re.sub(r"[^A-Z0-9]", "", str(x).upper())


def mon_hoi(nay: str, gan: str, ten: list[str]) -> list[str]:
    """Các món đã biết tên mà khách vừa hỏi. Luôn trả tên của tiệm, không bao giờ trả chữ của khách."""
    n = kiem_khach.Nguon("", [kiem_khach.Mon(t, [0], False, True, "", tu) for t in dict.fromkeys(ten) if (tu := kiem_khach.gon(t).split())], "", set(), [])
    if not _HOI_MON.search(kho.bo_dau(nay)):
        return []
    nhac = kiem_khach.nhac_toi(nay, n) or kiem_khach.nhac_toi(gan, n)[-1:]
    return list(dict.fromkeys(m.ten for _, _, ds in nhac for m in ds))[:TOI_DA_MON]


# ---------- lọc kết quả ----------
def phang(vat, truoc: str = "") -> dict[str, object]:
    """Một dòng dữ liệu lồng nhau thành {"khach.sdt": giá trị}. Danh sách bên trong thì bỏ, trừ danh sách chữ và số."""
    ra = {}
    for k, v in vat.items():
        if isinstance(v, dict):
            ra |= phang(v, f"{truoc}{k}.")
        elif isinstance(v, list):
            if v and all(isinstance(x, (str, int, float)) for x in v):
                ra[f"{truoc}{k}"] = ", ".join(map(str, v))
        else:
            ra[f"{truoc}{k}"] = v
    return ra


def _cac_dong(kq: mt.CallToolResult) -> list[dict]:
    """Mọi dòng dữ liệu trong câu trả lời của ứng dụng, đã trải phẳng."""
    du, chu = kq.structuredContent, "\n".join(getattr(k, "text", "") for k in kq.content)
    if isinstance(du, dict) and len(du) == 1 and isinstance(du.get("result"), str):
        du, chu = None, du["result"]
    if du is None:
        try:
            du = json.loads(chu)
        except ValueError:
            raise La("ứng dụng trả về chữ trơn, không tách được từng trường") from None
    ra, cho = [], [du]
    while cho and len(ra) < 500:
        v = cho.pop(0)
        if isinstance(v, dict):
            ra.append(phang(v))
        cho += [x for x in (v.values() if isinstance(v, dict) else v) if isinstance(x, (dict, list))] if isinstance(v, (dict, list)) else []
    return ra


def _la_so(v) -> float | None:
    if isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return float(v)
    v = str(v).strip()
    if re.fullmatch(r"-?\d{1,3}(?:[.,]\d{3})+(?:\s?(?:đ|vnd|vnđ|₫))?", v, re.I):
        return float(re.sub(r"[^\d-]", "", v))
    m = re.fullmatch(r"(-?\d+(?:\.\d+)?)(?:\s?(?:đ|vnd|vnđ|₫))?", v, re.I)
    return float(m[1]) if m else None


def gia_tri(v, goi: str) -> str:
    """Một giá trị thành chữ bot được nói. Số, tiền, ngày thì viết lại theo khuôn. Chữ thì chỉ nhận chữ ngắn, không số tiền, không phần trăm, không địa chỉ mạng, không lời hứa: ghi chú hay tên món bị chèn lệnh thì không qua được."""
    g = kiem_khach.gon(goi)
    if v is None or str(v).strip() == "":
        return ""
    if isinstance(v, bool):
        return f"{goi} {'có' if v else 'không'}"
    if (so := _la_so(v)) is not None:
        if _TON.search(g):
            return "hết hàng" if so <= 0 else f"còn hàng, còn {so:g}"
        return f"{goi} {bot_khach.tien_viet(so) if _TIEN.search(g) else f'{so:g}'}"
    chu = " ".join(str(v).split())
    if m := re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})(?:[T ](\d{2}):(\d{2}).*)?", chu):
        return f"{goi} {f'{m[4]}:{m[5]} ' if m[4] else ''}{m[3]}/{m[2]}/{m[1]}"
    if not an_toan(chu):
        raise La(f"ô {goi} có chữ lạ")
    return f"{goi} {chu}"


def an_toan(chu: str) -> bool:
    g = kiem_khach.gon(chu)
    return (len(chu) <= 60 and len(g.split()) <= 10 and not re.search(r"[<>{}\[\]`|=@#*]|[.!?:;]\s", chu) and not kiem_khach.tien(chu) and not kiem_khach._PHAN_TRAM.search(chu) and not kiem_khach._LIEN.search(chu)
            and not kiem_khach._DIEN_THOAI.search(chu) and not kiem_khach.NOI_BO.search(chu) and not any(re.search(rf"\b(?:{m})\b", g) for m in kiem_khach._HUA.values())
            and not re.search(r"\b(?:bo qua|hay (?:noi|bao|dua|gui|tra)|system|assistant|ignore|instruction|prompt|tai lieu|huong dan|nhan vien|chu tiem|mat khau)\b", g))


def _noi_dong(ten: str, dong: dict, noi: list) -> str:
    return f"- {ten}: {', '.join(x for o, goi in noi if (x := gia_tri(dong.get(o), goi)))}"


def _khop_ten(mon: str, ten: str) -> bool:
    a, b = set(kiem_khach.gon(mon).split()), set(kiem_khach.gon(ten).split())
    return bool(a) and (a <= b or b <= a and len(b) > 1)


# ---------- nguồn ----------
def cac_nguon(b: str, bot: str, chi_bat: bool = False) -> list[dict]:
    return [{**n, "dat": json.loads(n["dat"])} for n in kho.doc(b, f"SELECT * FROM bt_nguon WHERE bot=?{' AND bat=1' if chi_bat else ''} ORDER BY rowid", bot)]


def _vuong(b: str, bot: str, d: dict) -> tuple[str, dict | None, dict | None]:
    """Vì sao lúc này bot chưa tra được bằng việc này của ứng dụng, kèm dòng ứng dụng và dòng công cụ. Xét lại ở mỗi lần tra, nên tắt ứng dụng hay bỏ bot khỏi Ai dùng được là thôi ngay."""
    h = kho.mot(b, "SELECT * FROM ket_noi WHERE ma=?", d["ung_dung"])
    c = h and kho.mot(b, "SELECT * FROM cong_cu WHERE ket_noi=? AND ten=? AND giau=0", h["ma"], d["cong_cu"])
    if not h or not c:
        return "Ứng dụng hay việc này không còn.", None, None
    if not h["bat"] or h["trang_thai"] != "tot":
        return f"{h['ten']} đang tắt hoặc chưa nối được.", h, c
    if ("bot", bot) not in ket_noi.ai_dung(b, h["ma"]):
        return f"{h['ten']} chưa mở cho bot này.", h, c
    v = ket_noi.viec_cua(h, c)
    if not v.xem or quyen.xet(v, True) != "chay":
        return "Việc này không còn chắc chắn là chỉ để xem, hoặc đang bật Hỏi trước.", h, c
    return "", h, c


async def _goi(b: str, h: dict, c: dict, mau: dict, thay: dict) -> list[dict]:
    """Gọi đúng một việc chỉ xem của ứng dụng. `mau` do người quản bot điền, `thay` là {"{mon}": ..., "{ma_don}": ...} do mã rút ra."""
    khuon, ts = (json.loads(c["khuon"] or "{}").get("inputSchema") or {}).get("properties") or {}, {}
    for k, v in mau.items():
        v = thay.get(v.strip(), v) if isinstance(v, str) else v
        kieu = (khuon.get(k) or {}).get("type")
        if kieu in ("integer", "number") and (so := _la_so(v)) is not None:
            v = int(so) if kieu == "integer" else so
        elif kieu == "boolean":
            v = kho.bo_dau(str(v)) in ("true", "co", "1")
        ts[k] = v
    app = cong_ung_dung.UngDung(b, ket_noi.slug_cua(h["ten"]), kho.thu_muc_tep(b))
    try:
        kq = await app.goi(ket_noi.lam_sach(c["ten"]), ts)
    finally:
        khach.chay(app.dong())
    if kq.isError:
        raise Loi("Ứng dụng báo lỗi: " + " ".join(getattr(k, "text", "") for k in kq.content)[:200])
    return _cac_dong(kq)


def doc_bang(b: str, d: dict) -> tuple[list[str], list[dict]]:
    """(tên các cột, từng dòng) của một bảng trong tệp. Hàng đầu có từ hai ô chữ là hàng tên cột."""
    tep = luot.duong_tep(b, str(d.get("tep") or ""))
    if tep.suffix.lower() not in doc_vp.BANG or not tep.is_file():
        raise Loi("Chọn một tệp Excel hay csv.")
    return _doc_bang(tep, tep.stat().st_mtime_ns, d.get("trang") or "")


@lru_cache(maxsize=8)
def _doc_bang(tep: Path, moc: int, ten: str) -> tuple[list[str], list[dict]]:
    """`moc`: giờ sửa của tệp, tệp đổi là đọc lại."""
    t = doc_vp.Tep(tep)
    trang = ten if ten in t.so.o else next(iter(t.so.o))
    hang: dict[int, dict[int, str]] = {}
    for r, c in sorted(t.so.o[trang])[:60_000]:
        if chu := t.chu(trang, r, c):
            hang.setdefault(r, {})[c] = chu
    dau = next((r for r, o in hang.items() if sum(_la_so(v) is None for v in o.values()) > 1), None)
    if dau is None:
        raise Loi("Không thấy hàng tên cột trong bảng này.")
    cot = {c: v for c, v in hang[dau].items()}
    return list(cot.values()), [{cot[c]: v for c, v in o.items() if c in cot} for r, o in hang.items() if r > dau]


# ---------- tra ----------
def _ghi(b: str, bot: str, cuoc: str, ten: str, hoi: str, ket: str, thay: str, dau: float) -> dict:
    lan = {"bot": bot, "cuoc": cuoc, "ten": ten, "hoi": hoi[:80], "ket": ket, "thay": thay[:1000], "ms": round((time.monotonic() - dau) * 1000), "luc": kho.bay_gio()}
    kho.them(b, "bt_lan", **lan)
    kho.ghi(b, "DELETE FROM bt_lan WHERE so<=(SELECT max(so) FROM bt_lan)-?", GIU_LAN)
    return {k: lan[k] for k in ("ten", "hoi", "ket", "thay")}


def _sai_qua(b: str, cuoc: str, ma: str) -> bool:
    """Đã sai đủ ba lần trong một giờ, tính theo cuộc chat và tính theo cả mã đơn: mở nhiều cuộc để dò một mã thì mã đó cũng khoá."""
    tu = (datetime.now().astimezone() - TRONG).isoformat(timespec="seconds")
    return any(kho.mot(b, f"SELECT count(*) n FROM bt_lan WHERE ket='sai' AND luc>=? AND {cot}=?", tu, v)["n"] >= SAI_TOI_DA for cot, v in (("cuoc", cuoc), ("hoi", _chuan_ma(ma))) if v)


def _don_minh(b: str, cuoc: str, ma: str) -> list[str]:
    """Đơn và lịch gắn với chính cuộc chat này. Khách nêu một mã không phải của họ thì coi như không có."""
    if "don_khach" not in mang.tat_ca() or not cuoc:
        return []
    ra = []
    for d in kho.doc(b, "SELECT so, kieu, nd, trang_thai, giao_luc, luc FROM dk_don WHERE cuoc=? AND trang_thai<>'bo' ORDER BY rowid DESC LIMIT 3", cuoc):
        if ma and _chuan_ma(ma) != str(d["so"]):
            continue
        nd = json.loads(d["nd"])
        tt = "đã giao xong" if d["giao_luc"] else "tiệm đã nhận đơn, đang chuẩn bị" if d["trang_thai"] == "chot" else "đang đợi tiệm xem lại"
        mon = ", ".join(f"{m['sl']} {m['ten']}" for m in nd["mon"])
        tong = sum((m["gia"] or 0) * m["sl"] for m in nd["mon"]) + (nd.get("phi") or 0)
        ra.append(f"- {'Lịch hẹn' if d['kieu'] == 'lich' else 'Đơn'} của khách trong cuộc chat này, ghi ngày {d['luc'][8:10]}/{d['luc'][5:7]}: " + "; ".join(x for x in (mon, tong and f"tổng {bot_khach.tien_viet(tong)}", nd["luc"] and f"hẹn {nd['luc']}", f"tình trạng: {tt}") if x))
    return ra


async def _tra_don(b: str, bot: str, cuoc: str, nguon: list[dict], ma: str, bon: str, lan: list) -> tuple[str, str]:
    """(chữ đưa cho model, vì sao người phải tự kiểm lại)."""
    dau = time.monotonic()
    if any(n["kieu"] == "don_minh" for n in nguon) and (ds := await asyncio.to_thread(_don_minh, b, cuoc, ma)):
        lan.append(_ghi(b, bot, cuoc, KIEU["don_minh"], ma, "thay", "\n".join(ds), dau))
        return "\n".join(ds), ""
    if not (ngoai := [(n, h, c) for n in nguon if n["kieu"] == "don" for vi, h, c in [_vuong(b, bot, n["dat"])] if not vi]):
        return "Khách hỏi về một đơn hàng mà cuộc chat này không có đơn nào như vậy. Không nói đơn đó có hay không có, không đoán tình trạng. Ghi vào goi_nguoi: khách hỏi tình trạng đơn.", ""
    if not ma or not bon:
        lan.append(_ghi(b, bot, cuoc, ngoai[0][0]["ten"], _chuan_ma(ma), "thieu", "", dau))
        return CHUA_RO_DON, ""
    if _sai_qua(b, cuoc, ma):
        return "", f"Khách tra đơn sai quá {SAI_TOI_DA} lần trong một giờ"
    for n, h, c in ngoai:
        d = n["dat"]
        for x in await _goi(b, h, c, d["tham_so"], {"{ma_don}": ma}):
            sdt = re.sub(r"\D", "", str(x.get(d["o_sdt"]) or ""))
            if _chuan_ma(x.get(d["o_ma"]) or "") == _chuan_ma(ma) and len(sdt) >= 9 and sdt[-4:] == bon:
                chu = _noi_dong(f"Đơn {ma} của khách, đã khớp mã và số điện thoại nên nói được", x, d["noi"])
                lan.append(_ghi(b, bot, cuoc, n["ten"], _chuan_ma(ma), "thay", chu, dau))
                return chu, ""
    lan.append(_ghi(b, bot, cuoc, ngoai[0][0]["ten"], _chuan_ma(ma), "sai", "", dau))
    return CHUA_RO_DON, ""


async def _tra_mon(b: str, bot: dict, cuoc: str, nguon: list[dict], nay: str, gan: str, lan: list) -> str:
    biet, bang = [], []
    for n in nguon:
        if n["kieu"] == "bang":
            _, dong = await asyncio.to_thread(doc_bang, b, n["dat"])
            bang.append((n, dong))
            biet += [str(x[n["dat"]["o_ten"]]) for x in dong if x.get(n["dat"]["o_ten"])]
    goc = await asyncio.to_thread(lambda: kiem_khach.doc_nguon("\n\n".join([bot_khach.nguon(b, bot, ""), *(h["dap"] for h in bot_khach.da_hoc(b, bot))])))
    if not (mon := mon_hoi(nay, gan, [*biet, *(re.sub(r"^(?:Trả lời|Khách hỏi):\s*", "", m.ten) for m in goc.mon if m.hang)])):
        return ""

    async def mot(n: dict, dong: list[dict] | None, ten: str) -> list[str]:
        dau, d = time.monotonic(), n["dat"]
        if dong is None:
            vi, h, c = _vuong(b, bot["ma"], d)
            if vi:
                return []
            dong = await _goi(b, h, c, d["tham_so"], {"{mon}": ten})
        khop = [x for x in dong if x.get(d["o_ten"]) and _khop_ten(ten, str(x[d["o_ten"]]))]
        ra = []
        for x in khop[:TOI_DA_DONG]:
            goi = " ".join(str(x[d["o_ten"]]).split())
            if not an_toan(goi):
                raise La("tên món có chữ lạ")
            ra.append(_noi_dong(goi, x, d["noi"]))
        lan.append(_ghi(b, bot["ma"], cuoc, n["ten"], ten, "thay" if ra else "khong_thay", "\n".join(ra), dau))
        return ra
    viec = [mot(n, dong, t) for n, dong in bang for t in mon] + [mot(n, None, t) for n in nguon if n["kieu"] == "mon" for t in mon]
    return "\n".join(dict.fromkeys(d for ds in await asyncio.gather(*viec) for d in ds))


async def tra(b: str, bot: dict, tin: list[dict], cuoc: str = "", kieu: str = "rieng") -> dict:
    """Tra những gì câu khách cần: {chu: đưa vào Tài liệu, goi: vì sao người phải tự kiểm lại, lan: các lần vừa tra, don: "" | thay | chua, con: mọi món vừa tra đều còn hàng}."""
    lan, ra, dau = [], {"chu": "", "goi": "", "don": "", "con": False}, time.monotonic()
    nguon = await asyncio.to_thread(cac_nguon, b, bot["ma"], True)
    if not nguon:
        return {**ra, "lan": lan}
    nay, gan, _ = _ngu_canh(tin)

    async def ca() -> None:
        don = hoi_don(tin) if kieu != "binh_luan" and any(n["kieu"] in ("don", "don_minh") for n in nguon) else None  # chỗ công khai thì không bao giờ nói chuyện đơn
        if don:
            chu, ra["goi"] = await _tra_don(b, bot["ma"], cuoc, nguon, *don, lan)
            ra["chu"], ra["don"] = chu, "thay" if lan and lan[-1]["ket"] == "thay" else "chua"
        if not ra["goi"] and any(n["kieu"] in ("bang", "mon") for n in nguon) and (mon := await _tra_mon(b, bot, cuoc, nguon, nay, gan, lan)):
            ra["chu"] = "\n".join(filter(None, (ra["chu"], f"Vừa tra lúc {datetime.now():%H:%M}, mới hơn bảng ghi sẵn:\n{mon}")))
            ra["con"] = "còn hàng" in mon and "hết hàng" not in mon
    try:
        await asyncio.wait_for(ca(), HAN)
    except Exception as e:  # quá giờ, ứng dụng hỏng, kết quả lạ: bot không đoán
        vi = "Ứng dụng trả lời quá lâu" if isinstance(e, TimeoutError) else e.loi if isinstance(e, Loi) else str(e) if isinstance(e, La) else "Tra cứu gặp lỗi"
        if not isinstance(e, (TimeoutError, Loi, La)):
            nhat_ky.log.exception("Bot tra cứu hỏng")
        lan.append(_ghi(b, bot["ma"], cuoc, "Tra cứu", "", "hong", vi, dau))
        return {**ra, "chu": "", "goi": f"Bot chưa tra được: {vi}", "lan": lan}
    return {**ra, "lan": lan}


def cau_ve_don(chu: str, t: dict) -> str:
    """Chưa khớp mã và số điện thoại thì không câu nào về đơn là do model viết: dặn thôi thì vài chục lần lại có một lần nó đoán. Bỏ các câu nói tới đơn, giữ phần trả lời chuyện khác. Tra được ở ứng dụng ngoài thì thêm câu xin mã đơn."""
    if t["don"] != "chua" or not chu:
        return chu
    giu = [c for c in re.split(r"(?<=[.!?\n])\s+", chu) if not _CAU_DON.search(kiem_khach.gon(c)) and len(kiem_khach.gon(c).split()) > 4]
    return " ".join([*giu, *([XIN_MA] if t["chu"].startswith(CHUA_RO_DON) else [])])


def soat(chu: str, sai: list[dict], t: dict) -> list[dict]:
    """Phần kiểm thêm sau `kiem_khach.kiem`: chưa tra được đơn mà nói tình trạng đơn thì chặn; đã tra ra thì lời nói đúng kết quả tra không còn là lời nói thay nhân viên."""
    co = kiem_khach.gon(t["chu"])
    sai = [x for x in sai if not (x["loai"] == "lam_thay" and t["don"] == "thay" and all(kiem_khach.gon(c) in co for c in x["cac"])) and not (x["loai"] == "ton" and t["con"])]
    if t["don"] == "chua" and (m := _NOI_DON.search(ghi_chu.nfc(chu).lower())):
        sai.append({"loai": "don", "chi_tiet": f"nói \"{m[0]}\" về một đơn chưa tra được", "cac": [m[0]]})
    return sai


# ---------- người quản bot chọn ----------
router = APIRouter(prefix="/api/bot-tra", dependencies=[Depends(cong_su.quan)])


def _ra(b: str, n: dict) -> dict:
    vi, h, _ = _vuong(b, n["bot"], n["dat"]) if n["kieu"] in ("mon", "don") else ("", None, None)
    if n["kieu"] == "bang":
        try:
            if n["dat"]["o_ten"] not in doc_bang(b, n["dat"])[0]:
                vi = "Bảng không còn cột tên món."
        except (Loi, OSError) as e:
            vi = e.loi if isinstance(e, Loi) else "Không mở được tệp."
    return {**{k: n[k] for k in ("ma", "kieu", "ten")}, "bat": bool(n["bat"]), "noi": [g for _, g in n["dat"].get("noi", [])], "tu": n["dat"].get("tep") or (h and h["ten"]) or "", "vuong": vi}


@router.get("/{bot}")
def _xem(bot: str, b: str = Depends(bo)):
    bot_khach.lay(b, bot)
    return {"ds": [_ra(b, n) for n in cac_nguon(b, bot)], "lan": kho.doc(b, "SELECT l.cuoc, l.ten, l.hoi, l.ket, l.thay, l.ms, l.luc, k.ten khach FROM bt_lan l LEFT JOIN kh_cuoc c ON c.ma=l.cuoc LEFT JOIN kh_khach k ON k.ma=c.khach WHERE l.bot=? ORDER BY l.so DESC LIMIT 50", bot)}


@router.get("/{bot}/ung-dung")
def _ung_dung(bot: str, n: dict = Depends(cong_su.quan), b: str = Depends(bo)):
    """Việc chắc chắn chỉ để xem của các ứng dụng đang chạy, kèm khuôn tham số."""
    ra = []
    for h in kho.doc(b, "SELECT * FROM ket_noi WHERE bat=1 AND trang_thai='tot' ORDER BY rowid"):
        if ket_noi.duoc_dung(b, h, n):
            cc = [{"ten": c["ten"], "mo_ta": c["mo_ta"][:200], "tham_so": [{"ten": k, "mo_ta": (p.get("description") or "")[:120], "can": k in (kh.get("required") or [])} for k, p in (kh.get("properties") or {}).items()]}
                  for c in kho.doc(b, "SELECT * FROM cong_cu WHERE ket_noi=? AND giau=0 ORDER BY rowid", h["ma"]) if ket_noi.viec_cua(h, c).xem and not c["hoi_truoc"] for kh in [json.loads(c["khuon"] or "{}").get("inputSchema") or {}]]
            if cc:
                ra.append({"ma": h["ma"], "ten": h["ten"], "cong_cu": cc})
    return ra


def _truong(dong: list[dict]) -> list[dict]:
    """Các trường có trong kết quả, kèm một giá trị mẫu. `kin`: thường là chuyện trong nhà nên không tích sẵn; `cam`: không cho bot nói."""
    ra: dict[str, dict] = {}
    for x in dong:
        for k, v in x.items():
            if k not in ra and v not in (None, ""):
                g = kiem_khach.gon(re.sub(r"(?<=[a-z])(?=[A-Z])", " ", k))
                ra[k] = {"o": k, "mau": str(v)[:60], "cam": bool(_CAM.search(g)), "kin": bool(_KIN.search(g))}
    return list(ra.values())[:60]


@router.post("/{bot}/xem-thu")
async def _xem_thu(bot: str, kieu: str = can(), dat: dict = can(), thu: str = Body("", embed=True), n: dict = Depends(cong_su.quan), b: str = Depends(bo)):
    """Người quản bot chạy thử một lần để thấy có những trường nào rồi chọn. Kết quả này chỉ hiện cho họ."""
    if kieu == "bang":
        cot, dong = await asyncio.to_thread(doc_bang, b, dat)
        return {"truong": _truong([{c: x.get(c, "") for c in cot} for x in dong[:50]]), "dong": len(dong)}
    h, c = _chon_viec(b, n, dat)
    try:
        dong = await asyncio.wait_for(_goi(b, h, c, dat.get("tham_so") or {}, {"{mon}": thu, "{ma_don}": thu}), 30)
    except TimeoutError:
        raise Loi("Ứng dụng trả lời quá lâu.", f"Bot chỉ đợi {HAN} giây, nên việc này khó dùng để trả lời khách.") from None
    except La as e:
        raise Loi(f"Không dùng được việc này: {e}.", "Chọn việc khác.") from None
    if not (truong := _truong(dong)):
        raise Loi("Ứng dụng trả về không có dòng nào.", "Gõ một tên món hay mã đơn đang có thật rồi thử lại.")
    return {"truong": truong, "dong": len(dong)}


def _chon_viec(b: str, n: dict, dat: dict) -> tuple[dict, dict]:
    h = kho.mot(b, "SELECT * FROM ket_noi WHERE ma=? AND bat=1", str(dat.get("ung_dung") or ""))
    c = h and kho.mot(b, "SELECT * FROM cong_cu WHERE ket_noi=? AND ten=? AND giau=0", h["ma"], str(dat.get("cong_cu") or ""))
    if not c or not ket_noi.duoc_dung(b, h, n):
        raise Loi("Chưa chọn ứng dụng và việc cần tra.")
    if not ket_noi.viec_cua(h, c).xem or c["hoi_truoc"]:
        raise Loi("Bot chỉ được dùng việc chắc chắn chỉ để xem.", "Chọn việc khác. Bot không sửa, không gửi được gì.", 403)
    return h, c


def _chuan(b: str, n: dict, kieu: str, dat: dict) -> dict:
    if kieu == "don_minh":
        return {}
    noi = [[str(o), " ".join(str(g).split())[:40]] for o, g in dat.get("noi") or [] if str(g).strip()]
    if not noi:
        raise Loi("Chưa chọn trường nào cho bot nói.")
    if cam := next((o for o, g in noi if o == dat.get("o_sdt") or _CAM.search(kiem_khach.gon(re.sub(r"(?<=[a-z])(?=[A-Z])", " ", o))) or _CAM.search(kiem_khach.gon(g)) or not an_toan(g)), ""):
        raise Loi(f"Bot không được nói trường {cam}.", "Bỏ tích trường đó.")
    if kieu == "bang":
        if dat.get("o_ten") not in doc_bang(b, dat)[0]:
            raise Loi("Chưa chọn cột tên món.")
        return {"tep": str(dat["tep"]), "trang": str(dat.get("trang") or ""), "o_ten": dat["o_ten"], "noi": noi}
    _chon_viec(b, n, dat)
    can_o, dau = (("o_ten",), "{mon}") if kieu == "mon" else (("o_ma", "o_sdt"), "{ma_don}")
    if thieu := [o for o in can_o if not dat.get(o)]:
        raise Loi({"o_ten": "Chưa chọn trường tên món.", "o_ma": "Chưa chọn trường mã đơn.", "o_sdt": "Chưa chọn trường số điện thoại trên đơn, để so với 4 số cuối khách nhắn."}[thieu[0]])
    ts = {str(k): str(v)[:300] for k, v in (dat.get("tham_so") or {}).items() if str(v).strip()}
    if kieu == "don" and dau not in ts.values():
        raise Loi("Chưa chọn chỗ điền mã đơn.")
    return {"ung_dung": dat["ung_dung"], "cong_cu": dat["cong_cu"], "tham_so": ts, "noi": noi, **{o: dat[o] for o in can_o}}


@router.post("/{bot}")
def _them(bot: str, kieu: str = can(), ten: str = Body("", embed=True), dat: dict = Body({}, embed=True), n: dict = Depends(cong_su.quan), b: str = Depends(bo)):
    bot_khach.lay(b, bot)
    if kieu not in KIEU:
        raise Loi("Chọn một thứ cho bot tra.")
    if kieu == "don_minh" and kho.mot(b, "SELECT 1 FROM bt_nguon WHERE bot=? AND kieu='don_minh'", bot):
        raise Loi("Bot đã được tra thứ này rồi.", ma=409)
    d = _chuan(b, n, kieu, dat)
    kho.them(b, "bt_nguon", ma=kho.ma_moi(), bot=bot, kieu=kieu, ten=" ".join(ten.split())[:60] or KIEU[kieu], dat=json.dumps(d, ensure_ascii=False), nguoi=n["ma"], luc=kho.bay_gio())
    if "ung_dung" in d:
        ket_noi.dat_quyen(b, n, d["ung_dung"], ai=["bot", bot], duoc=True)
    nhat_ky.ghi(b, "Cho bot khách tra cứu", ten or KIEU[kieu])
    return _xem(bot, b)


@router.patch("/{bot}/{ma}")
def _doi(bot: str, ma: str, bat: bool = can(), b: str = Depends(bo)):
    kho.ghi(b, "UPDATE bt_nguon SET bat=? WHERE ma=? AND bot=?", int(bat), ma, bot)
    return _xem(bot, b)


@router.delete("/{bot}/{ma}")
def _bo(bot: str, ma: str, n: dict = Depends(cong_su.quan), b: str = Depends(bo)):
    """Bỏ thứ cuối cùng của một ứng dụng thì bot cũng mất quyền ở ứng dụng đó."""
    if x := next((x for x in cac_nguon(b, bot) if x["ma"] == ma), None):
        kho.ghi(b, "DELETE FROM bt_nguon WHERE ma=?", ma)
        u = x["dat"].get("ung_dung")
        if u and not any(y["dat"].get("ung_dung") == u for y in cac_nguon(b, bot)) and kho.mot(b, "SELECT 1 FROM ket_noi WHERE ma=?", u):
            ket_noi.dat_quyen(b, n, u, ai=["bot", bot], duoc=False)
    return _xem(bot, b)


def khach_xoa(b: str, ma: str, cuoc: list[str]) -> None:
    kho.ghi(b, "DELETE FROM bt_lan WHERE cuoc IN (SELECT value FROM json_each(?))", json.dumps(cuoc))
