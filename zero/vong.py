"""Canh từng bước của một lượt: làm đi làm lại mà không ra gì mới thì nhắc rồi dừng, kết quả quá dài thì ra tệp cho model tra."""

import json
import re
import time
from pathlib import Path

from . import buoc, kho
from .loi import Loi

NHAC, DUNG = 3, 5  # lần thứ mấy thì nhắc, thì dừng
CACH_QUANG = 20.0  # giây: hỏi lại sau chừng này là đang đợi, không phải lặp
DAI, DAU, CUOI = 25_000, 4000, 2000  # chữ. Quá 50.000 chữ thì Claude Code tự ghi ra tệp nhưng không cho xem đầu cuối
_DOI = re.compile(r"\bsleep\b|start-sleep|\btimeout\s+/t", re.I)
_DA_GHI = re.compile(r"^Error: result \([\d,]+ characters.*?exceeds maximum allowed tokens\. Output has been saved to (.+?\.\w+)\.\s", re.S)


def cho_kq(bo_nao: str) -> Path:
    """Đường dẫn giống nhau giữa các lượt, vì nó nằm trong lời dẫn của Claude Code: đổi mỗi lượt là mất bộ nhớ đệm."""
    return kho.goc / "tam" / "kq" / bo_nao


def dem(l, ma: str, ten: str, tham_so: dict, kq: str, hong: bool, ms: float = 0) -> int:
    """Bước này đã ra y hệt mấy lần. Mỗi bước tính một lần dù được báo từ hai nơi. Hỏi lại cách quãng, hay sau khi đợi, thì đếm lại từ đầu; riêng lỗi thì đợi bao lâu cũng đếm tiếp."""
    if ma in l.lap_ma:
        return l.lap_ma[ma]
    khoa, nay = (ten, json.dumps(tham_so, sort_keys=True, ensure_ascii=False), kq, hong), time.monotonic()
    lan, luc = l.lap.get(khoa, (0, nay))
    if ten == "Bash" and _DOI.search(str(tham_so.get("command"))):
        l.lap = {k: v for k, v in l.lap.items() if k[-1]}
        lan = 0
    else:
        if not lan and not hong and buoc.la_ghi({"ten": ten, "tham_so": tham_so, "ket_qua": kq}):
            l.lap.clear()  # vừa đổi được thứ gì đó: xem lại chỗ cũ là hợp lý
        lan = 1 if not hong and nay - ms / 1000 - luc > CACH_QUANG else lan + 1
        l.lap[khoa] = lan, nay
    l.lap_ma[ma] = lan
    return lan


def loi_nhac(lan: int) -> str:
    return (
        ""
        if lan < NHAC
        else (
            f"Zero nhắc: đã gọi y hệt {lan} lần, kết quả không đổi. Đừng gọi lại như vậy nữa: đổi tham số, dùng công cụ khác, hoặc dừng và nói rõ kẹt ở đâu. "
            "Đang đợi ứng dụng làm xong thì gọi `doi` rồi mới hỏi lại."
        )
    )


async def canh(l, luong):
    """Luồng sự kiện của Claude, đứt ngang khi lặp tới lần thứ năm."""
    l.lap, l.lap_ma, goi = {}, {}, {}
    try:
        async for sk in luong:
            yield sk
            if sk[0] == "goi":
                goi[sk[1]] = sk[2], sk[3]
            elif sk[0] == "kq" and l.chuyen == "xin":
                return  # model nhanh vừa giao lại việc: thôi nghe nó, để model chính làm
            elif sk[0] == "kq" and sk[1] in goi and (lan := dem(l, sk[1], *goi[sk[1]], sk[2], sk[3])) >= DUNG:
                nhan = l.buoc.get(sk[1], {}).get("nhan") or goi[sk[1]][0]
                l.vet["lap"] = lan  # bị cắt ngang nên không có dòng kết quả của Claude, để vet.py biết đây không phải lỗi mạng
                raise Loi(
                    f'Zero dừng vì làm đi làm lại một bước mà không ra gì mới. Kẹt ở bước "{nhan}", {lan} lần đều trả về: {re.sub(r"\s+", " ", sk[2]).strip()[:200] or "trống"}',
                    "Nhắn cho Zero cách khác, hoặc xem lại chỗ đó rồi bấm Thử lại.",
                    loai="model",
                )
    finally:
        await luong.aclose()


def rut_gon(l, ten: str, kq: str) -> str | None:
    """Bản ngắn đưa cho model, trống là để nguyên. Có dòng "… (còn N chữ)" nên phép kiểm số biết là mình không thấy hết."""
    if san := _DA_GHI.match(kq):
        tep = Path(san[1])
        try:
            kq = tep.read_text("utf-8")
        except OSError:
            return None
    elif len(kq) <= DAI:
        return None
    else:
        tep = cho_kq(l.bo_nao) / f"{l.ma}-{len(l.lap_ma)}-{ten.rsplit('__', 1)[-1][:40]}.txt"
        tep.parent.mkdir(parents=True, exist_ok=True)
        tep.write_text(kq, "utf-8", newline="")
    return (
        f"[Kết quả dài {len(kq)} chữ, {kq.count(chr(10)) + 1} dòng nên dưới đây chỉ có đoạn đầu và đoạn cuối. Bản đủ ở: {tep}\n"
        f"Cần dòng nào thì {'Grep trong tệp đó, hoặc Read với offset, limit' if l.ma_nguon else 'search_files với path là tệp đó, hoặc read_file với from_line'}. Đừng kết luận về cả danh sách khi mới xem hai đoạn này.]\n"
        f"{kq[:DAU]}\n\n… (còn {len(kq) - DAU - CUOI} chữ) …\n\n{kq[-CUOI:]}"
    )


def don(l) -> None:
    for t in cho_kq(l.bo_nao).glob(f"{l.ma}-*"):
        t.unlink(missing_ok=True)
