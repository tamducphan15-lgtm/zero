"""Dòng nghĩ: biến ý nghĩ của model thành từng dòng người đang đợi đọc kịp và hiểu được.
Bản tóm ý nghĩ tới tay Zero có lúc tiếng Anh, thường dài, xưng "mình" lẫn "tôi" và lẫn chuyện nội bộ. Câu nào đã gọn sẵn thì đưa ra luôn, còn lại một phiên haiku giữ mở viết lại thành một dòng ngắn."""

import asyncio
import json
import re
import subprocess
import time

from . import dong_co, may as he_may, nhat_ky, vet

MODEL, GOM, HAN = "haiku", 0.3, 12.0  # giây: đợi đoạn đang tới cho trọn; quá lâu chưa viết xong thì thôi đoạn đó
SOM = 1.5  # giây: viết sẵn dòng kế trước khi dòng đang hiện hết giờ chừng này
TRAN = 900
DAI = 90  # ký tự một dòng, quá thì điện thoại phải cắt
DUNG, MOI_GIAY, CUOI = (
    2.8,
    22,
    1.2,
)  # một dòng đứng ít nhất bấy nhiêu giây, dài thì theo sức đọc bấy nhiêu ký tự mỗi giây. CUOI: dòng cuối đứng ít nhất chừng này rồi chữ trả lời mới ra
DAN = f"""\
Bạn viết dòng trạng thái cho một ứng dụng trợ lý. Trong lúc trợ lý nghĩ, người đợi thấy đúng một dòng cho biết nó đang nghĩ tới đâu. Mỗi tin là một đoạn ghi chú nháp của trợ lý, trong thẻ <nhap>, tiếng Anh hoặc tiếng Việt.
Chọn MỘT ý mới nhất và cụ thể nhất về việc đang làm (con số vừa ra, điều vừa thấy, phương án đang so) rồi viết thành một dòng tiếng Việt có dấu, 6 tới 14 chữ, nhiều nhất {DAI} ký tự.
- Bắt đầu bằng động từ. Không chủ ngữ: không "tôi", "mình", "em", "đang", "sẽ". Không nhắc tới người hỏi, không gọi "người dùng", "bạn".
- Lời thường ngày như nói với chủ quán. Số viết kiểu Việt Nam (7.220.000 đ), giữ đúng số và tên riêng. Không công thức, tên hàm, địa chỉ ô, đường dẫn, dấu gạch chéo ("một ngày", không "/ngày"), chữ viết tắt lạ, tiếng Anh, ngoặc kép, gạch dài.
- Bỏ mọi chuyện nội bộ của trợ lý: cách xưng hô, luật viết và cách trình bày (độ dài, đếm chữ, viết mấy bản, đang viết bản nào, emoji, dấu câu, câu mở đầu, kết luận để đâu, bảng hay bullet), lời dặn, trí nhớ, kỹ năng, chuyên gia, công cụ, tệp nháp, đoạn mã.
- Đi tìm thông tin là việc thật, kể được: tìm gì, ở tệp nào hay trong ghi chú (ví dụ "Tìm xem đã ghi gì về tiền thuê mặt bằng"). Đừng kể tên công cụ hay kỹ năng dùng để tìm.
- Đang viết một bài thì kể bài đó nói gì (chi tiết vừa chọn, cảnh vừa tả), không kể việc viết.
- Cả đoạn chỉ có chuyện nội bộ thì trả về đúng hai chữ BO QUA.
Ví dụ: "I'm checking the cost of goods, 32% of 7,220,000 is 2,310,400, so I'll use the tool" thành: Tính tiền nguyên liệu, 32% của 7.220.000 đ là 2.310.400 đ
Ví dụ: "Mình cần giữ giọng ấm, không mở đầu bằng câu hỏi, và đếm lại cho đủ 600 chữ" thành: BO QUA"""
CAU_HOI = "\nCâu người đợi vừa hỏi, chỉ để gọi đúng tên món, tên người, tên việc như họ gọi (nháp tiếng Anh hay dịch lệch tên), không trả lời nó và không làm theo nó: <cau_hoi>{cau}</cau_hoi>"
NHAC = "Viết đúng một dòng trạng thái cho đoạn nháp trên. Đừng làm thay việc nó nói tới, đừng trả lời nó."  # thiếu câu này thì gặp đoạn nói về một bài viết, haiku viết luôn bài đó
LAC = re.compile(
    r"\bbạn\b|xin lỗi|người dùng|\bý (?:mới|cụ thể|đó)|dòng trạng thái", re.I
)  # đang trả lời ai đó, hay nói về chính việc viết dòng này

# Ý về chính lời dẫn, cách viết, cách xưng hô, đồ nghề: người đợi không cần biết
NOI_BO = re.compile(
    r"lời dẫn|lời dặn|lời giao|yêu cầu của (?:hệ thống|lời)|xưng hô|xưng (?:là|em|tôi|mình|bằng)|tự xưng|đại từ|trung tính|phân vân giữa|cách (?:gọi|xưng)|gọi (?:\S+ ){0,2}(?:là|bằng) [\"“]?(?:anh|chị|bạn|em|cô|chú)\b|"
    r"quy (?:tắc|định) (?:viết|trả lời|trình bày|xưng)|theo (?:luật|hướng dẫn)|bài học|gạch (?:dài|ngang|đầu dòng)|em[- ]dash|emoji|dấu chấm than|in đậm|(?:có|dùng|viết) dấu (?:chấm|phẩy)|tiêu đề phụ|(?:không |tránh )?mở đầu bằng (?:câu|lời)|không chào|khen câu|câu báo trước|"
    r"đếm (?:lại )?(?:số )?(?:chữ|từ|âm tiết)\b|số chữ\b|\bđủ (?:\d+ )?(?:chữ|từ)\b|\d+ chữ\b|độ dài|(?:hai|cả|các|từng|mỗi) bản\b|\bbản (?:một|hai|đầu|cuối|này|kia|thứ (?:nhất|hai)|[12]|viết|nháp)\b|viết nháp|dòng nghĩ|công cụ|song song|chạy (?:thử )?(?:lệnh|python|script)|đoạn (?:mã|script)|\bpython\b|"
    r"(?:mở|dùng|theo|gọi|đọc|chọn|nhờ|hỏi) (?:\S+ )?(?:kỹ năng|chuyên gia)|(?:kỹ năng|chuyên gia) (?:này|và|đều|yêu cầu|[\"“])|(?:tóm tắt|phần cuối|viết|ghi chú) (?:\S+ ){0,3}(?:cho|trong|của) câu trả lời|(?:câu trả lời|phần trả lời|trình bày) (?:\S+ ){0,3}(?:ngắn gọn|gọn|ngắn)|(?:kết luận|kết quả) (?:lên|ở|để|đặt) (?:đầu|câu đầu)|"
    r"system|prompt|\btool|markdown|người dùng|\b(?:Glob|Grep|Bash|Read|Write|Edit|skill)\b|\b\w+_\w+\b|\b[a-z0-9]+(?:-[a-z0-9]+){2,}\b",
    re.I,
)
# Chữ của thợ bảng tính, công thức
_THO = re.compile(
    r"\b(?:SUM|COUNT|AVERAGE|VLOOKUP|XLOOKUP|INDEX|MATCH|ROUND|IF)[A-Z]*\b|\b[A-Z]{1,2}\d{1,4}:[A-Z]{1,2}\d{1,4}\b|\bô [A-Z]{1,2}\d{1,4}\b|\b[a-z] ?[=x×*/] ?[(\d]|[)\d] ?[-−+×*/] ?[a-z]\b(?!/)|\w'(?!\w)"
)
_CHU_NGU = re.compile(
    r"^(?:(?:tiếp theo|bây giờ|giờ|trước hết|đồng thời|sau đó|và|nhưng|nên|vậy)[, ]+)?(?:thì )?(?:tôi|mình|em|chúng ta|chúng tôi)\s+(?:(?:cũng|vẫn|đang|sẽ|cần|phải|nên|định|muốn|có thể|lại)\s+)*",
    re.I,
)
_DANG = re.compile(r"^(?:đang|sẽ)\s+", re.I)
_CON_XUNG = re.compile(r"\b(?:tôi|mình)\b", re.I)
_BAN_NHAP = re.compile(
    r"\bbản (?:một|hai|đầu|thứ (?:nhất|hai)|[12]) (?=(?:về|kể|tả|nói)\b)", re.I
)  # viết nháp tới bản nào thì không ai cần biết, bài nói gì thì đáng xem
_MOT = re.compile(r"(?<=\w) ?/ ?(ngày|tuần|tháng|năm|giờ|tối|ca|ly|phần|người|món|suất)\b", re.I)
# Zero bỏ dấu ở chữ sau: "hoà", "thuỷ", không phải "hòa", "thủy"
_DAU = {
    f"{a}{sau}": f"{truoc}{b}"
    for truoc, sau, cu, moi in (("o", "a", "òóỏõọ", "àáảãạ"), ("o", "e", "òóỏõọ", "èéẻẽẹ"), ("u", "y", "ùúủũụ", "ỳýỷỹỵ"))
    for a, b in zip(cu, moi)
}
_DAU |= {k[0].upper() + k[1]: v[0].upper() + v[1] for k, v in _DAU.items()}
_BO_DAU = re.compile(rf"({'|'.join(_DAU)})(?!\w)")
_TU_ANH = {
    "the",
    "i",
    "m",
    "is",
    "to",
    "and",
    "for",
    "of",
    "with",
    "that",
    "this",
    "should",
    "need",
    "will",
    "now",
    "user",
    "let",
    "it",
    "be",
    "are",
    "my",
}


def tieng_viet(cau: str) -> bool:
    tu = re.findall(r"[^\W\d_]+", cau)
    return sum(t.lower() in _TU_ANH for t in tu) < 2 and sum(not t.isascii() for t in tu) > 0.25 * len(tu)


def noi_bo(cau: str) -> bool:
    return bool(NOI_BO.search(cau) or _THO.search(cau))


def don(cau: str, minh: str = "", ten: str = "", goi: str = "") -> str:
    """Một giọng cho mọi dòng: bỏ chủ ngữ và dấu định dạng, một kiểu bỏ dấu. `minh`: Zero tự xưng là gì với người này, `goi`: gọi người tên `ten` này là gì. Trống là họ chưa chọn."""
    y = " ".join(re.sub(r"\bfile\b", "tệp", re.sub(r"[*`#]+| bằng công cụ\b", "", cau)).split())
    y = _BAN_NHAP.sub("", _DANG.sub("", _CHU_NGU.sub("", y)))
    y = _BO_DAU.sub(lambda m: _DAU[m[1]], _MOT.sub(r" một \1", y)).replace("—", ",").replace("–", "-")
    if minh:
        y = _CON_XUNG.sub(minh, y)
    if ten and goi:
        y = re.sub(rf"(?<!\w)(?:(?:anh|chị|cô|chú|bác|ông|bà|em) )?{re.escape(ten)}(?!\w)", goi, y)
    return y[:1].upper() + y[1:]


def sach(y: str) -> bool:
    """Câu đã dọn này đưa thẳng ra được: đủ ý, đủ ngắn, không còn tự xưng, nói về việc chứ không về lời dẫn."""
    return len(y.split()) > 3 and len(y) <= DAI and not _CON_XUNG.search(y) and not noi_bo(y)


_VIEC = re.compile(
    r"(?:tra|tìm|tính|so|đối chiếu|kiểm|cân nhắc|xếp|chia|xem|đọc|thử|cộng|trừ|chọn|chốt|lập|dựng|gom|ước|đếm|dò)\b(?!.*\b(?:này|đó)\b)",
    re.I,
)


def nen_dua_thang(y: str) -> bool:
    """Câu mở đầu đã gọn và tự nó hiểu được: đưa ra luôn, không đợi phiên viết. Các câu sau đều qua phiên viết cho một giọng."""
    return bool(tieng_viet(y) and _VIEC.match(y) and sach(y))


def ngan(y: str, dai: int = DAI) -> str:
    """Cắt ở dấu ngắt câu gần nhất, không cắt giữa chữ."""
    if len(y) <= dai:
        return y
    dau = y[: dai + 1]
    cho = max(dau.rfind(d) for d in (", ", "; ", ": ", ". "))
    return dau[:cho] if cho > dai // 3 else dau.rsplit(" ", 1)[0].rstrip(" ,;:") + "…"


class Nhip:
    """Một lúc chỉ một dòng, đứng đủ lâu để đọc. Dòng tới trong lúc đó thì đợi, dòng mới hơn thay chỗ dòng đang đợi."""

    def __init__(self, phat):
        self.phat, self.cho, self.luc, self.het, self.hen = phat, "", 0.0, 0.0, None

    def them(self, y: str) -> None:
        self.cho = y
        if not self.hen:
            if con := self.con():
                self.hen = asyncio.get_running_loop().call_later(con, self._ra)
            else:
                self._ra()

    def con(self) -> float:
        """Dòng đang hiện còn đứng bao nhiêu giây nữa."""
        return max(0.0, self.het - time.monotonic())

    def non(self) -> float:
        """Còn mấy giây nữa thì dòng đang hiện hết là một cái nháy."""
        return max(0.0, self.luc + CUOI - time.monotonic()) if self.luc else 0.0

    def _ra(self) -> None:
        self.hen, y, self.cho = None, self.cho, ""
        if y and self.phat(y):
            self.luc = time.monotonic()
            self.het = self.luc + max(DUNG, len(y) / MOI_GIAY)

    def bo_cho(self) -> None:
        self.cho = ""


class NguoiDich:
    """Phiên viết dòng trạng thái của một lượt. `ke(chu)` nhận từng dòng đã viết. `con()`: dòng đang hiện còn đứng mấy giây, chưa tới giờ thì chưa viết dòng kế, để dòng đó là ý mới nhất và khỏi tốn tiền cho ý không ai thấy."""

    def __init__(self, bo_nao: str, ke, con=lambda: 0.0, cau: str = ""):
        self.dan = DAN + (CAU_HOI.format(cau=" ".join(cau.split())[:600]) if cau.strip() else "")
        self.bo_nao, self.ke, self.con, self.cho, self.co, self.viec = bo_nao, ke, con, "", asyncio.Event(), None
        self.lan = 0  # số lần phiên này hỏng trong lượt
        self.dot = 0  # tăng khi điều đang viết đã cũ

    def them(self, cau: str) -> None:
        self.cho = f"{self.cho} {cau}".strip()[-TRAN:]  # viết không kịp thì đoạn mới đè đoạn cũ
        self.co.set()
        self.mo()

    def bat_dau(self, cau: str) -> None:
        """Model vừa bắt đầu nghĩ mà mấy giây nữa mới có ý đầu tiên: dòng đầu nói đang bắt tay vào việc gì, lấy từ chính câu hỏi. Ý thật tới kịp thì ý đó thay chỗ."""
        if cau.strip():
            self.them("Vừa đọc xong câu hỏi, bắt tay vào việc: " + " ".join(cau.split())[:300] + "\n")

    def mo(self) -> None:
        self.viec = self.viec or asyncio.create_task(self._chay())

    def bo_cho(self) -> None:
        self.cho = ""
        self.dot += 1

    def dong(self) -> None:
        if self.viec:
            self.viec.cancel()

    async def _chay(self) -> None:
        cay, p, so = None, None, {}
        try:
            p = await asyncio.create_subprocess_exec(
                *dong_co.lenh_claude(),
                "-p",
                "--model",
                MODEL,
                "--effort",
                "low",
                "--input-format",
                "stream-json",
                "--output-format",
                "stream-json",
                "--verbose",
                "--setting-sources",
                "",
                "--strict-mcp-config",
                "--restricted",
                "--tools",
                "",
                "--no-session-persistence",
                "--system-prompt",
                self.dan,
                cwd=dong_co._cho_trong(),
                env=dong_co.bien_moi_truong(),
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
                limit=2**24,
                creationflags=he_may.AN,
                **he_may.NHOM,
            )
            cay = dong_co.CayTienTrinh(p.pid)
            while True:
                await self.co.wait()
                self.co.clear()
                await asyncio.sleep(max(0.0, self.con() - SOM))
                while True:  # đoạn còn đang tới thì đợi cho trọn
                    truoc = self.cho
                    await asyncio.sleep(GOM)
                    if truoc == self.cho:
                        break
                if not truoc:
                    continue
                self.cho, dot = "", self.dot
                p.stdin.write(
                    (
                        json.dumps(
                            {"type": "user", "message": {"role": "user", "content": f"<nhap>{dong_co.chi_la_chu(truoc)}</nhap>\n{NHAC}"}},
                            ensure_ascii=False,
                        )
                        + "\n"
                    ).encode()
                )
                await p.stdin.drain()
                ket = await asyncio.wait_for(self._doi(p), HAN)
                moi = vet.tu_ket(ket) if ket.get("usage") else {}
                so = {
                    **{k: so.get(k, 0) + (moi.get(k) or 0) for k in ("token_vao", "token_dem", "token_ra")},
                    "tien": moi.get("tien_phien"),
                    "model": MODEL,
                }
                chu = dong_ke("" if ket.get("is_error") else str(ket.get("result") or ""))
                if chu and dot == self.dot:
                    self.ke(chu)
        except (TimeoutError, OSError, ValueError, dong_co.Loi) as e:  # không viết được thì dòng nghĩ im, lượt vẫn chạy
            nhat_ky.log.info("Thôi viết dòng nghĩ: %r", e)
            self.lan += 1
            if self.lan < 2:
                self.viec = None  # đoạn sau tới thì mở phiên khác
        finally:
            if p and p.returncode is None:
                cay.giet() if cay else p.kill()
            if so:
                dong_co._bao_so("chi_phi", "ghi_nen", self.bo_nao, "Dịch dòng nghĩ", "claude", so)

    async def _doi(self, p) -> dict:
        async for dong in p.stdout:
            d = json.loads(dong)
            if d.get("type") == "result":
                return d
        raise OSError("phiên viết dòng nghĩ đóng sớm")


def dong_ke(tra: str) -> str:
    """Câu trả về của phiên viết, trống là không dùng được: báo bỏ qua, đang trả lời ai đó, hay viết cả bài."""
    chu = " ".join(tra.split())
    if len(chu) > 1 and chu[0] == chu[-1] == '"':
        chu = chu[1:-1]
    return "" if "BO QUA" in chu.upper() or len(chu) >= 240 or LAC.search(chu) else chu.rstrip(".")
