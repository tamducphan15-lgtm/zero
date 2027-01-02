"""Chữ cho Telegram: markdown thành HTML mà Telegram nhận, bảng thành dòng đọc được, cắt tin dài mà không vỡ thẻ. Hàm thuần, không gọi mạng."""

import json
import re
from html import escape, unescape
from pathlib import Path

from .xung_ho import anh

DAI = 3900  # Telegram nhận 4096 chữ một tin, chừa chỗ cho dòng thêm vào thẻ sau khi bấm
_RAO = re.compile(r"^ {0,3}(`{3,}|~{3,})\s*([^\s`]*)")
_DE = re.compile(r"^ {0,3}#{1,6}\s+(.*?)\s*#*\s*$")
_KE = re.compile(r"^ {0,3}([-*_])(\s*\1){2,}\s*$")
_MUC = re.compile(r"^(\s*)([-*+•]|\d{1,9}[.)])\s+(.*)$")
_NGAN = re.compile(r"^\s*\|?\s*:?-+:?\s*(\|\s*:?-+:?\s*)+\|?\s*$|^\s*\|\s*:?-+:?\s*\|\s*$")
_MA = re.compile(r"(`+)(.+?)(?<!`)\1(?!`)", re.S)
LIEN_KET = re.compile(r"!?\[((?:[^\[\]]|\[[^\]]*\])*)\]\(\s*(?:<([^<>\n]+)>|((?:[^()\n]|\([^()\n]*\))+?))(?:\s+\"[^\"\n]*\")?\s*\)")


# ---------- markdown thành HTML ----------
def _dong(chu: str) -> str:
    """Chữ trong một dòng: mã và liên kết rút ra trước, phần còn lại thoát ký tự rồi mới đậm, nghiêng, gạch."""
    giu: list[str] = []

    def cat(html: str) -> str:
        giu.append(html)
        return f"\x00{len(giu) - 1}\x00"

    def lien_ket(m) -> str:
        nhan, dich = m[1].strip(), (m[2] or m[3]).strip()
        if re.match(r"https?://|mailto:|tel:", dich, re.I):
            return cat(f'<a href="{escape(dich)}">{_dong(nhan) or escape(dich)}</a>')
        return cat(f"<b>{_dong(nhan) or escape(Path(dich).name)}</b>")  # tệp: bot gửi kèm ngay dưới

    chu = chu.replace("\x00", "")
    chu = _MA.sub(lambda m: cat(f"<code>{escape(m[2].strip() or m[2], quote=False)}</code>"), chu)
    chu = LIEN_KET.sub(lien_ket, chu)
    chu = re.sub(r"\\([\\`*_{}\[\]()#+\-.!|~>])", lambda m: cat(escape(m[1], quote=False)), chu)
    chu = re.sub(r"<br\s*/?>", "\n", chu)
    chu = escape(chu, quote=False)
    chu = re.sub(r"(\*\*|(?<!\w)__)(?=\S)(.+?)(?<=\S)\1", r"<b>\2</b>", chu, flags=re.S)
    chu = re.sub(r"~~(?=\S)(.+?)(?<=\S)~~", r"<s>\1</s>", chu, flags=re.S)
    chu = re.sub(
        r"(?<![\w*])\*(?=[^\s*])([^*<>]+?)(?<=[^\s*])\*(?![\w*])|(?<!\w)_(?=\S)([^_<>]+?)(?<=\S)_(?!\w)",
        lambda m: f"<i>{m[1] or m[2]}</i>",
        chu,
    )
    while "\x00" in chu:
        chu = re.sub(r"\x00(\d+)\x00", lambda m: giu[int(m[1])], chu)
    return chu


def _o(dong: str) -> list[str]:
    return [o.strip().replace("\\|", "|") for o in re.split(r"(?<!\\)\|", re.sub(r"(?<!\\)\|$", "", dong.strip().removeprefix("|")))]


def _bang(dong: list[str]) -> str:
    """Bảng hai cột: mỗi hàng một dòng. Nhiều cột hơn: ô đầu là tên, các ô sau kèm tên cột, vì màn điện thoại không đủ chỗ cho bảng."""
    dau, hang = _o(dong[0]), [_o(d) for d in dong[2:]]
    if len(dau) <= 2:
        ra = [f"<i>{': '.join(_dong(o) for o in dau if o)}</i>"] if any(dau) else []
        return "\n".join(ra + [f"• {_dong(h[0])}" + (f": <b>{_dong(h[1])}</b>" if len(h) > 1 and h[1] else "") for h in hang])
    return "\n\n".join(
        f"<b>{_dong(h[0]) or '•'}</b>\n" + "\n".join(f"{_dong(t)}: {_dong(o)}" if t else _dong(o) for t, o in zip(dau[1:], h[1:]) if o)
        for h in hang
    )


def _khoi_rieng(loai: str, chu: str) -> str:
    """Biểu đồ, biểu mẫu của trang (web/js/the-hien.js) thành chữ đọc được. Trống là khối mã thường."""
    if loai not in ("bieu-do", "bieu-mau", "viec-tiep"):
        return ""
    try:
        d = json.loads(chu)
        if loai == "viec-tiep":
            return "<i>Có thể nhắn tiếp:</i>\n" + "\n".join(f"• {escape(str(x['cau']), quote=False)}" for x in d[:3])
        dau = f"<b>{escape(str(d.get('tieu_de') or ''), quote=False)}</b>\n" if d.get("tieu_de") else ""
        if loai == "bieu-mau":
            return (
                dau
                + "\n".join(
                    f"• {escape(str(o['ten']), quote=False)}"
                    + (f" ({escape(', '.join(map(str, o['chon'])), quote=False)})" if o.get("chon") else "")
                    for o in d["o"]
                )
                + "\n<i>Nhắn lại các mục trên trong một tin.</i>"
            )
        dv = str(d.get("don_vi") or "")
        return dau + "\n".join(
            f"• {escape(str(n), quote=False)}: "
            + ", ".join(
                escape(
                    (f"{c.get('ten')} " if len(d["chuoi"]) > 1 else "")
                    + (f"{c['so'][i]:,}".replace(",", ".") if isinstance(c["so"][i], int) else str(c["so"][i]))
                    + (f" {dv}" if dv else ""),
                    quote=False,
                )
                for c in d["chuoi"]
            )
            for i, n in enumerate(d["nhan"])
        )
    except (ValueError, KeyError, IndexError, TypeError, AttributeError):
        return ""


def html(chu: str) -> str:
    """Cả câu trả lời thành HTML, các khối cách nhau một dòng trống."""
    d, ra, i = (chu or "").replace("\r\n", "\n").split("\n"), [], 0
    while i < len(d):
        if m := _RAO.match(d[i]):
            j = next((k for k in range(i + 1, len(d)) if re.fullmatch(rf" {{0,3}}{m[1][0]}{{{len(m[1])},}}\s*", d[k])), len(d))
            ra.append(_khoi_rieng(m[2], chr(10).join(d[i + 1 : j])) or f"<pre>{escape(chr(10).join(d[i + 1 : j]), quote=False)}</pre>")
            i = j + 1
        elif not d[i].strip() or _KE.match(d[i]):
            i += 1
        elif m := _DE.match(d[i]):
            ra.append(f"<b>{re.sub('</?b>', '', _dong(m[1]))}</b>")
            i += 1
        elif "|" in d[i] and i + 1 < len(d) and _NGAN.match(d[i + 1]):
            j = next((k for k in range(i + 2, len(d)) if "|" not in d[k] or not d[k].strip()), len(d))
            ra.append(_bang(d[i:j]))
            i = j
        elif d[i].lstrip().startswith(">"):
            j = next((k for k in range(i, len(d)) if not d[k].lstrip().startswith(">")), len(d))
            ra.append(f"<blockquote>{_dong(chr(10).join(re.sub(r'^ *> ?', '', x) for x in d[i:j]))}</blockquote>")
            i = j
        else:
            khoi = []
            while (
                i < len(d)
                and d[i].strip()
                and not _RAO.match(d[i])
                and not _DE.match(d[i])
                and not _KE.match(d[i])
                and not d[i].lstrip().startswith(">")
                and not ("|" in d[i] and i + 1 < len(d) and _NGAN.match(d[i + 1]))
            ):
                m = _MUC.match(d[i])
                khoi.append(f"{'   ' * (len(m[1]) // 2)}{m[2] if m[2][0].isdigit() else '•'} {_tich(m[3])}" if m else d[i].strip())
                i += 1
            ra.append(_dong("\n".join(khoi)))
    return "\n\n".join(k for k in ra if k.strip())


def _tich(chu: str) -> str:
    return re.sub(r"^\[([ xX])\]\s+", lambda m: "☐ " if m[1] == " " else "☑ ", chu)


def tran(ban: str) -> str:
    """Bản không định dạng, dùng khi Telegram không nhận HTML."""
    return unescape(re.sub(r"<[^>]+>", "", ban))


# ---------- cắt tin dài ----------
def do_dai(chu: str) -> int:
    """Telegram đếm theo UTF-16."""
    return len(chu.encode("utf-16-le")) // 2


def cat(ban: str, tran_: int = DAI) -> list[str]:
    """Cắt ở chỗ xuống đoạn, không có thì xuống dòng, rồi mới tới khoảng trắng. Thẻ đang mở thì đóng lại ở tin này và mở lại ở tin sau."""
    vien = re.findall(r"<[^>]+>|&#?\w+;|[\s\S]", ban)
    ra, mo, dau = [], [], 0
    while dau < len(vien):
        dai, i, the, cho = 0, dau, list(mo), {}
        while i < len(vien):
            v = vien[i]
            if len(v) > 1 and v[0] == "<":
                the.pop() if v[1] == "/" else the.append(v)
            else:
                dai += do_dai(unescape(v))
                if dai > tran_:
                    break
                if v == "\n" and vien[i - 1] == "\n" and not the:
                    cho["doan"] = i + 1, list(the)
                elif v == "\n":
                    cho["dong"] = i + 1, list(the)
                elif v == " ":
                    cho["trang"] = i + 1, list(the)
            i += 1
        else:
            cho = {"doan": (i, [])}
        nua = dau + (i - dau) // 3
        cuoi, sau = next((cho[k] for k in ("doan", "dong", "trang") if k in cho and (k == "doan" or cho[k][0] > nua)), (i, the))
        doan = "".join(mo) + "".join(vien[dau:cuoi]).strip("\n") + "".join(f"</{re.match(r'</?([a-z]+)', t)[1]}>" for t in reversed(sau))
        if tran(doan).strip():
            ra.append(doan)
        dau, mo = max(cuoi, dau + 1), sau
    return ra


# ---------- các loại tin ----------
def lien_ket_tep(chu: str) -> list[str]:
    """Đường dẫn các tệp mà câu trả lời dẫn tới, mỗi tệp một lần. Ví dụ nằm trong khối mã thì không tính."""
    chu = re.sub(r"(`{3,}|~{3,})[\s\S]*?(\1|$)", "", chu)
    dich = ((m[2] or m[3]).strip() for m in LIEN_KET.finditer(_MA.sub("", chu)))
    return list(dict.fromkeys(re.sub(r"^file:/+", "", d) for d in dich if not re.match(r"(?!file:)[a-z][a-z0-9+.-]+:", d, re.I)))


_TEN_O = {
    "thay_doi": "Thay đổi",
    "url": "Địa chỉ",
    "urls": "Các địa chỉ",
    "command": "Lệnh",
    "description": "Mô tả",
    "file_path": "Tệp",
    "noi_dung": "Nội dung",
    "to": "Gửi cho",
    "subject": "Tiêu đề",
    "body": "Nội dung",
    "content": "Nội dung",
    "message": "Nội dung",
    "text": "Nội dung",
    "cc": "Đồng gửi",
    "attachments": "Tệp kèm",
    "attachment": "Tệp kèm",
    "files": "Tệp kèm",
}


def _gia_o(k: str, v) -> str:
    if isinstance(v, list) and v and all(isinstance(x, str) for x in v):
        return (
            "\n".join(v)
            if k == "urls"
            else ", ".join(x.replace("\\", "/").rsplit("/", 1)[-1] if _TEN_O.get(k) == "Tệp kèm" else x for x in v)
        )
    return v if isinstance(v, str) else json.dumps(v, ensure_ascii=False, indent=2)


def the(nhan: str, tham_so: dict, can_cu: str = "") -> list[str]:
    """Thẻ hỏi: đủ mọi chữ sẽ gửi, dài quá thì thành nhiều tin, nút nằm ở tin cuối. `can_cu`: điều lớp canh nói, dòng nào đáng lo thì đứng trên thư, như thẻ trên trang."""
    lo = [d.removeprefix("LƯU Ý: ") for d in can_cu.split("\n") if re.match(r"LƯU Ý|.*KHÔNG THẤY", d)]
    o = [
        f"<b>{escape(_TEN_O.get(k, k.replace('_', ' ')), quote=False)}:</b>\n{escape(_gia_o(k, v), quote=False)}"
        for k, v in tham_so.items()
        if v not in ("", None, [])
    ]
    biet = ["<b>Nên biết trước khi bấm:</b>\n" + "\n".join("• " + escape(d[:1].upper() + d[1:], quote=False) for d in lo)] if lo else []
    return cat("\n\n".join([f"<b>Zero hỏi trước khi làm</b>\n{escape(nhan, quote=False)}", *biet, *o]))


def da_bam(trang_thai: str, ten: str, luc: str | None) -> str:
    gio = f" lúc {luc[11:16]}" if luc else ""
    return (
        "\n\n<b>"
        + {"dong_y": f"✅ {escape(ten)} đã đồng ý{gio}.", "khong": f"✖️ {escape(ten)} đã bấm Không{gio}. Việc này không làm."}.get(
            trang_thai, "Đã hết hạn, việc này chưa làm. Cần thì nhắn Zero làm lại."
        )
        + "</b>"
    )


_DAU = {"dang": "▸", "xong": "✓", "loi": "✗", "tu_choi": "✗"}


def tien_do(l) -> str:
    """Tin tiến độ của lượt đang chạy: vài bước cuối và đang ở khúc nào."""
    if not l.vao_viec:
        return "Đang xếp hàng, làm ngay sau câu trước."
    dau = f"Đang đợi {anh(l.nguoi)} bấm" if any(t["trang_thai"] == "cho" for t in l.the.values()) else "Zero đang làm"
    buoc = list(l.buoc.values())
    dong = [f"{_DAU[b['trang_thai']]} {escape(b['nhan'][:90], quote=False)}" for b in buoc[-4:]]
    return f"<i>{dau}…</i>" + (f"\n… {len(buoc) - 4} bước trước" if len(buoc) > 4 else "") + "".join("\n" + d for d in dong)
