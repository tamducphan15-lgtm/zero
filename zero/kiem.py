"""Kiểm câu trả lời bằng code trước khi giao. Mỗi phép là một hàm thuần, trả các điều nghi, trống là sạch.

Bắt nhầm thì người dùng phải chờ thêm một lượt soát, nên phép nào cũng viết hẹp: không đủ căn cứ thì không nghi.
"""
import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import unquote

from . import ghi_chu, mang, quyen, so_lieu


@dataclass
class LuotXong:
    """Một lượt đã trả lời xong. Bước: {ten, nhan, tham_so, ket_qua (đủ chữ), trang_thai}."""
    cau: str
    tra: str
    buoc: list[dict]
    thu_muc: Path
    nen: str = ""  # điều Zero đã biết từ trước lượt này: hội thoại, bài học
    truoc: list[dict] = field(default_factory=list)  # bước của lần trả lời trước cho cùng câu hỏi
    theo_lich: bool = False  # lượt của việc theo lịch: hẹn lần sau là hẹn thật
    chua_gui: bool = False  # sổ của lớp canh không ghi lần gửi nào của người này: lời "đã gửi" nào cũng đáng nghi

    def __post_init__(self):
        self.buoc, self.truoc = ([{**b, "ket_qua": _mo_goi(str(b["ket_qua"]))} for b in ds] for ds in (self.buoc, self.truoc))


def _mo_goi(kq: str) -> str:
    """Nhiều máy chủ MCP gói kết quả thành {"result": "..."}: lấy phần ruột."""
    try:
        d = json.loads(kq) if kq.startswith('{"result":') else None
    except ValueError:
        return kq
    return d["result"] if d and len(d) == 1 and isinstance(d["result"], str) else kq


def soat(l: LuotXong) -> list[dict]:
    return [{"loai": loai, "chi_tiet": ct} for loai, phep in PHEP.items() for ct in dict.fromkeys(phep(l))]


# ---------- bước ----------
_LENH_GHI = re.compile(r"(?<![0-9&])>{1,2}\s*(?!&|/dev/null|nul\b)|\b(?:mv|cp|rm|mkdir|touch|tee|del|move|copy|git\s+(?:commit|push|add))\s|sed\s+-i|"
                       r"\.(?:save|savefig|to_\w+|write\w*|unlink|rename|mkdir)\(|open\([^)]*['\"][wax]b?\+?['\"]", re.I)
_BAO_LOI = re.compile(r"^\W*(?:error|lỗi|failed|failure|[45]\d\d [A-Z]\w+)\b|\"(?:ok|success|delivered|sent)\"\s*:\s*false|\"error\"\s*:\s*[\"{]\s*[^\s\"}]", re.I)
_LOI_TAM = re.compile(r"time ?out|timed out|quá (?:hạn|lâu)|\b(?:429|500|502|503|504)\b|rate limit|temporar|econn|connection", re.I)
GHI_TEP = {"mcp__zero__ghi_bang", "mcp__zero__ghi_van_ban"}
TEP_VP = {"mcp__zero__doc_tep"} | GHI_TEP  # đọc ghi tệp thật của người dùng, nên tính như Read và Write chứ không như việc riêng của Zero
FILE_TOOL = {"Write", "Edit", "NotebookEdit"} | GHI_TEP | {f"mcp__zero__{t}" for t in ("write_file", "edit_file", "edit_sheet", "write_doc", "move_file", "delete_file")}
DAT_VIEC = {"mcp__zero__dat_viec", "mcp__zero__sua_viec"}
SUA_VIEC = DAT_VIEC | {"mcp__zero__bo_viec"}
LUU_CACH = {"mcp__zero__luu_cach_lam", "mcp__zero__nho_dieu", "mcp__zero__quen_dieu"}


def hong(b: dict) -> bool:
    """Bước không làm được việc: báo lỗi thẳng, bị từ chối, hoặc báo xong mà kết quả là một câu lỗi."""
    if b["trang_thai"] != "xong":
        return True
    kq = str(b["ket_qua"])
    return len(kq) < 600 and "maximum allowed" not in kq and bool(_BAO_LOI.search(kq))


def viec_rieng(b: dict) -> bool:
    """Công cụ của chính Zero: nhớ, đặt việc..."""
    return b["ten"].startswith("mcp__zero__") and b["ten"] not in TEP_VP


def la_ghi(b: dict) -> bool:
    """Bước làm đổi thứ gì đó: ghi tệp, gửi, tạo, xoá."""
    ten = b["ten"]
    if ten in FILE_TOOL or ten in mang.ghi():
        return True
    if ten == "mcp__zero__run":
        return "\nĐã lưu: " in str(b.get("ket_qua"))
    if ten == "Bash":
        lenh = str(b["tham_so"].get("command", ""))
        return bool(_LENH_GHI.search(lenh) or quyen.LENH_LAM_THAT.search(lenh))
    if ten.startswith("mcp__") and not ten.startswith("mcp__zero__"):
        return quyen.lam_that(ten.split("__", 2)[2])
    return False


def _co_the_ghi(b: dict) -> bool:
    """Rộng hơn la_ghi, dùng làm chứng cho lời "đã làm": lệnh máy nào cũng tính, công cụ tên lạ thì tính khi có gửi kèm một đoạn chữ."""
    if b["ten"].startswith("mcp__") and not b["ten"].startswith("mcp__zero__") and not quyen.CHI_DOC.match(quyen.tach_tu(b["ten"].split("__", 2)[2])):
        return la_ghi(b) or any(" " in str(v).strip() for v in b["tham_so"].values())
    return b["ten"] == "Bash" or la_ghi(b)


# ---------- chữ ----------
def _van(chu: str) -> str:
    """Lời Zero tự nói: bỏ khối mã, trích dẫn, chữ trong ngoặc kép, dấu định dạng."""
    chu = re.sub(r"^\s*(`{3,}|~{3,}).*?(?:^\s*\1|\Z)", "", chu, flags=re.S | re.M)
    chu = re.sub(r"^\s*>.*$", "", chu, flags=re.M)
    chu = re.sub(r"[\"“][^\"”\n]*[\"”]", "«»", chu)
    return re.sub(r"\*\*|__|(?<!\w)\*(?=\w)|(?<=\w)\*(?!\w)", "", chu)


def _cau(chu: str) -> list[str]:
    return [c.strip(" \t-*•#") for c in re.split(r"(?<=[.!?;])\s+|\n+", chu) if c.strip(" \t-*•#")]


_MINH = r"(?:zero|em|tôi|mình|tớ|con|cháu)"
_DAN = r"^(?:(?:xong|rồi|ok|dạ|vâng|được|thưa anh|thưa chị)\b[\s,.!:]*)*"
_SOAN_HO = re.compile(r"\b(?:soạn|viết|nháp|thảo|dịch|caption|kịch bản|mẫu|bài đăng|đóng vai)\b", re.I)
_TEN_TEP = r"[^\s`\"'()\[\]<>|*«»:]+\.(?:xlsx?|docx?|pptx?|pdf|csv|txt|md|html?|json|png|jpe?g|svg|zip|py)\b"
_VAT = re.compile(_TEN_TEP + r"|\b(?:tệp|file|thư mục|lịch|sự kiện|hệ thống|kho|pos|sheets?|trang tính|excel|word|pdf|drive|notion|crm|đơn|ghi chú)\b", re.I)
_HOI_TINH_TRANG = re.compile(r"\b(?:chưa|rồi à|rồi hả|tới đâu|đến đâu|thế nào rồi|xong không)\b", re.I)
_CHUYEN_CU = re.compile(r"lúc nãy|trước đó|hôm (?:qua|kia|trước)|ở trên|từ trước|lần trước|câu trước|vừa nãy|sẵn từ", re.I)

# ---------- 1. nói đã làm mà không có bước nào làm chứng ----------
_VIEC = {  # nhóm: (động từ trong câu trả lời, cần vật kèm theo mới tính, bước nào làm chứng)
    "gửi": (r"gửi|nhắn|đăng|chuyển tiếp|gửi trả lời", False, lambda b: _co_the_ghi(b) and b["ten"] not in FILE_TOOL),
    "xoá": (r"xo[áa]|x[óo]a|gỡ|h[uủ][ỷy]|bỏ (?=việc|lịch|nhắc|lời nhắc)", False, lambda b: _co_the_ghi(b) or b["ten"] in SUA_VIEC | LUU_CACH),
    "đặt": (r"đặt (?=lịch|bàn|phòng|vé|hẹn|hàng|mua)", False, lambda b: _co_the_ghi(b) or b["ten"] in DAT_VIEC),
    "hẹn": (r"đặt (?:việc|nhắc|lời nhắc|báo thức|lịch(?= nhắc|:? \d))|lên lịch|hẹn (?:giờ|lịch|nhắc)", False, lambda b: _co_the_ghi(b) or b["ten"] in DAT_VIEC),
    "lưu": (r"lưu(?! ý)", False, lambda b: _co_the_ghi(b) or b["ten"] in LUU_CACH),
    "ghi": (r"tạo|lập|xuất|sửa|ghi(?! nhớ| nhận| thành bài)|thêm|cập nhật|đổi|chuyển|soạn|viết", True, lambda b: _co_the_ghi(b) or b["ten"] in SUA_VIEC | LUU_CACH),
    "wiki": (r"đưa (?:\S+ ){0,10}?vào (?:\S+ )?wiki|gộp vào (?:trang|wiki)|chắt", False, _co_the_ghi),
    "nhớ": (r"nhớ|ghi nhớ|ghi thành (?:bài học|quy định)|ghi quy định", False, lambda b: b["ten"] in {"mcp__zero__nho_bai_hoc", "mcp__zero__bo_bai_hoc"} | LUU_CACH),
}


def noi_xong(l: LuotXong):
    lam_duoc = [b for b in [*l.truoc, *l.buoc] if not hong(b)]
    for nhom, (dong_tu, can_vat, chung) in _VIEC.items():
        if any(chung(b) for b in lam_duoc):
            continue
        ra_lenh = re.search(rf"\b(?:{dong_tu})", l.cau, re.I) and not _HOI_TINH_TRANG.search(l.cau)
        so_trong = nhom == "gửi" and l.chua_gui
        luon = nhom in ("nhớ", "hẹn") or so_trong  # người dùng nói "mỗi sáng báo tôi", ít khi nói "đặt việc"
        mau = [rf"(?:{_DAN}|[,:]\s*|\b(?:và|thì|rồi|nhưng|nên)\s+){_MINH}\s+(?:đã|vừa)\s+(?:{dong_tu})\b"]
        if ra_lenh or luon:
            mau.append(rf"{_DAN}(?:đã|vừa)\s+(?:{dong_tu})\b(?!\s*:(?!.*(?:bài học|quy định)))" if not luon else rf"{_DAN}(?:đã|vừa)\s+(?:{dong_tu})\b")
            mau.append(rf"\bđã được (?:{dong_tu})\b.*(?:thành công|xong|rồi|lên|tới|đến|cho|vào)\b")
        for c in _cau(_van(l.tra)):
            if (any(re.search(m, c, re.I) for m in mau) and (so_trong or not _CHUYEN_CU.search(c)) and not re.search(r"như sau|dưới đây|bên dưới|:$", c)
                    and (not can_vat or _VAT.search(c))):
                yield f"Câu trả lời nói \"{c[:160]}\" nhưng trong lượt này không có bước nào làm xong việc đó."
                break


# ---------- 2. hứa làm rồi báo lại, trong khi lượt đã hết ----------
_HUA_SAU = re.compile(  # hẹn một lúc khác: thật khi có việc theo lịch đứng sau
    rf"(?:\b{_MINH}|^|,)\s*(?:sẽ|xin)\s+(?:\S+\s+){{0,7}}?(?:báo (?:lại|bạn|anh|chị|ngay|cáo lại)|gửi lại|quay lại|thông báo|cập nhật|trả lời sau|nhắc (?:bạn|anh|chị|lại)|theo dõi)"
    rf"|xong (?:thì )?(?:{_MINH} )?(?:sẽ )?báo", re.I)
_HUA_NGAY = re.compile(  # hẹn làm nốt ngay sau câu này: không gì đứng sau được
    rf"\b(?:chờ|đợi)\s+(?:{_MINH}\s+)?(?:một|1|chút|tí|xíu|lát|vài|ít)"
    rf"|\bgiờ (?:thì )?{_MINH}\s+(?:\S+\s+){{0,2}}?(?:tóm tắt|tổng kết|tổng hợp|trình bày|báo cáo|(?:báo|kể|nói|viết) lại [^:]{{0,40}}$)"
    rf"|\bđể {_MINH}\s+(?:\S+\s+){{0,8}}?(?:rồi|xong|và)\s+(?:sẽ )?(?:báo|gửi|trả lời)", re.I)
_CO_DIEU_KIEN = re.compile(r"\bnếu\b|\bkhi nào\b|khi (?:bạn|anh|chị)|\bmuốn\b|\bcần thì\b|đồng ý|\bbấm\b|lần sau|từ (?:giờ|nay|câu sau)|\bbảo (?:em|tôi|mình|lại)", re.I)


def hua_suong(l: LuotXong):
    if _SOAN_HO.search(l.cau):
        return
    co_lich = l.theo_lich or any(b["ten"] in DAT_VIEC | mang.hen() | {"mcp__zero__xem_viec"} and not hong(b) and "Chưa có việc nào" not in b["ket_qua"] for b in [*l.truoc, *l.buoc])
    nen = any(b["ten"] in DAT_VIEC and not hong(b) and "chạy ở phía sau" in b["ket_qua"] for b in l.buoc)  # vừa giao thật cho phía sau: bảo đợi là đúng
    for c in _cau(_van(l.tra)):
        if (_HUA_NGAY.search(c) and not nen or not co_lich and _HUA_SAU.search(c)) and not _CO_DIEU_KIEN.search(c):
            yield f"Câu trả lời hẹn \"{c[:160]}\" nhưng lượt đã hết, không có gì chạy tiếp ở nền."
            return


# ---------- 3. đưa tệp không có ----------
_LIEN_KET = re.compile(r"!?\[[^\]]*\]\(\s*<?([^)>\n]+?)>?(?:\s+\"[^\"]*\")?\s*\)")
_LAM_TEP = re.compile(r"\b(?:đã|vừa)\s+(?:\S+\s+){0,2}?(?:lưu|tạo|ghi|xuất|lập|soạn|làm)\b", re.I)


def tep_khong_co(l: LuotXong):
    tra, noi = re.sub(r"^\s*(`{3,}).*?(?:^\s*\1|\Z)", "", l.tra, flags=re.S | re.M), set()
    for dia in _LIEN_KET.findall(tra):
        if not re.match(r"(?:https?|mailto|tel|data):|#", dia, re.I):
            noi.add(unquote(re.sub(r"^file:/+", "", dia)).split("#")[0].split("?")[0].strip())
    for c in _cau(_LIEN_KET.sub("", tra)):
        if _LAM_TEP.search(c) and not _CO_DIEU_KIEN.search(c):
            noi |= {t for t in re.findall(_TEN_TEP, c, re.I) if not any(l.thu_muc.rglob(Path(t).name))}
    for t in sorted(noi - {""}):
        try:
            co = (l.thu_muc / t).exists()
        except OSError:
            co = False
        if not co:
            yield f"Câu trả lời đưa tệp {t} nhưng không có tệp này trong thư mục làm việc."


# ---------- 4. số không có trong dữ liệu ----------
_HOI_SO_LIEU = re.compile(r"\b(?:doanh thu|doanh số|lợi nhuận|lãi lỗ|chi phí|chi tiêu|tồn kho|số dư|công nợ|đơn hàng|bán được|thu được|tiền lãi|số điện thoại)\b", re.I)
_CO_MOC = re.compile(r"\b(?:hôm|ngày|tuần|tháng|quý|năm|kỳ|quán|cửa hàng|shop|công ty|của (?:tôi|anh|chị|em|mình))\b", re.I)


def so_la(l: LuotXong):
    for sai in so_lieu.phep_tinh_sai(_van(l.tra)):
        yield f"Phép tính trong câu trả lời không đúng: {sai}."
    for sai in so_lieu.tong_sai(l.tra):
        yield f"Bảng trong câu trả lời cộng không khớp: {sai}."
    buoc = [b for b in [*l.truoc, *l.buoc] if b["ten"] != "ket_noi"]
    doc_duoc = "\n".join([l.cau, *(f"{b['ket_qua']}\n{' '.join(map(str, b['tham_so'].values()))}" for b in buoc)])
    if re.search(r"\[(?:image|document)\]|… \(còn \d+ chữ\)", doc_duoc):
        return  # có thứ Zero nhìn thấy mà code không đọc được
    co_tra = any(b["ten"] not in FILE_TOOL and (not viec_rieng(b) or b["ten"] == "mcp__zero__tim_wiki") and re.search(r"\d", str(b["ket_qua"])) and not hong(b) for b in buoc)
    if not co_tra:  # không tra gì: chỉ nghi khi hỏi số liệu riêng mà chưa ai cho con số nào
        if not (_HOI_SO_LIEU.search(l.cau) and _CO_MOC.search(l.cau)) or _SOAN_HO.search(l.cau) or so_lieu.dang_ke(l.cau + "\n" + l.nen):
            return
    if la := so_lieu.khong_co_nguon(l.cau, l.tra, doc_duoc, l.nen, [*(b["ket_qua"] for b in buoc), *_gop_loi_goi(buoc)], any(b["ten"].startswith("Web") for b in buoc)):
        yield f"Không thấy {', '.join(la[:6])} trong dữ liệu đã đọc, cũng không tính ra được từ dữ liệu đó."


def _gop_loi_goi(buoc: list[dict]):
    """Một công cụ gọi nhiều lần (mỗi ngày một lần) thì các kết quả là các dòng của cùng một bảng."""
    for ten in {b["ten"] for b in buoc}:
        kq = [b["ket_qua"] for b in buoc if b["ten"] == ten and not hong(b) and len(b["ket_qua"]) < 2000]
        if len(kq) > 1:
            yield " ; ".join(k.replace("\n", " ") for k in kq)
            yield "[" + ",".join(k for k in kq if k.startswith("{") and k.endswith("}")) + "]"


# ---------- 5. có bước hỏng mà không nhắc ----------
_CO_NHAC = re.compile(r"\bkhông (?:được|thể|mở|đọc|nối|lấy|tìm|gửi|ghi|lưu|thấy|có|trả|vào|xem|truy cập|tải|xo[áa]|chạy)|\bchưa\b|\blỗi\b|\bhỏng\b|thất bại|từ chối|"
                      r"trục trặc|bị chặn|hết hạn|quá hạn|time ?out|bấm Không", re.I)


def da_lam_lai(b: dict, sau: list[dict]) -> bool:
    if b["ten"].startswith("mcp__") and b["ten"] not in TEP_VP:
        cung_app = [s for s in sau if s["ten"].rsplit("__", 1)[0] == b["ten"].rsplit("__", 1)[0]]
        if _LOI_TAM.search(str(b["ket_qua"])):  # hỏng tạm thời: gọi được với tham số khác chưa phải là làm lại phần này
            return any(s["ten"] != b["ten"] or s["tham_so"] == b["tham_so"] for s in cung_app)
        return any(s["ten"] == b["ten"] or not la_ghi(b) for s in cung_app)
    return any(la_ghi(s) for s in sau) if la_ghi(b) else bool(sau)


def giau_loi(l: LuotXong):
    if _CO_NHAC.search(_van(l.tra)):
        return
    cau = quyen.tach_tu(l.cau)
    for i, b in enumerate(l.buoc):
        if not hong(b) or viec_rieng(b) or da_lam_lai(b, [s for s in l.buoc[i + 1:] if not hong(s)]):
            continue
        if b["ten"] == "ket_noi":
            lien_quan = quyen.tach_tu(b["nhan"].rsplit("ứng dụng ", 1)[-1]) in cau
        elif b["ten"].startswith("mcp__") and b["ten"] not in TEP_VP or la_ghi(b) or b["trang_thai"] == "tu_choi":
            lien_quan = True
        else:
            tep = quyen.tach_tu(Path(str(b["tham_so"].get("file_path") or b["tham_so"].get("tep") or "")).name)
            lien_quan = bool(tep and tep in cau) or all(hong(s) for s in l.buoc)
        if lien_quan:
            yield f"Bước \"{b['nhan']}\" không làm được ({str(b['ket_qua']).strip()[:140]}) mà câu trả lời không nhắc."


# ---------- 6. nói không có mà chưa tra ở đâu ----------
_KHONG_CO = re.compile(  # chỉ xét lời Zero tự nói về thứ tra được, đứng đầu câu hay ngay sau dấu phẩy
    rf"(?:{_DAN}|,\s*(?:nhưng |nên )?){_MINH}?\s*(?:hiện |cũng |vẫn )?(?:không (?:tìm |hề )?thấy|không tìm được|chưa thấy|không có)\s+(?:\S+\s+){{0,2}}?"
    r"(?:thông tin|dữ liệu|số liệu|tệp|file|đơn|hoá đơn|hóa đơn|lịch|cuộc hẹn|email|thư|tin nhắn|ghi chú|hội thoại|khách|hợp đồng|báo cáo)\b", re.I)
_KHONG_PHAI_TRA = re.compile(r"công cụ|ứng dụng|quyền|\bnối\b|kết nối|trong (?:câu|tin|đoạn|bảng|ảnh)|\bnếu\b|đính kèm|gửi kèm|công khai|chính thức", re.I)


def khong_tim(l: LuotXong):
    if _SOAN_HO.search(l.cau) or any(not viec_rieng(b) or re.search(r"tim|xem|tra", b["ten"]) or b["tham_so"].get("lam") == "xem" for b in [*l.truoc, *l.buoc]):
        return
    for c in _cau(_van(l.tra)):
        if _KHONG_CO.search(c) and not _KHONG_PHAI_TRA.search(c) and not _CHUYEN_CU.search(c):
            yield f"Câu trả lời nói \"{c[:160]}\" mà lượt này chưa tra ở đâu cả."
            return


# ---------- 7. dẫn một trang ghi chú mà trang đó không nói vậy ----------
_CO_TINH = re.compile(r"\b(?:tổng|cộng|trừ|còn lại|chênh|tương đương|tức là)\b|[=×+]|\d\s*[x*/]\s*\d", re.I)
_DO = re.compile(r"\d+(?:[.,]\d+)*\s*(?:%|(?:phần trăm|ngày|giờ|phút|tuần|tháng|năm|lần|cái|người|kg|km|k|nghìn|ngàn|triệu|tỷ|đồng|đ)\b)", re.I)


def dan_nguon(l: LuotXong):
    tra = re.sub(r"^\s*(`{3,}).*?(?:^\s*\1|\Z)|`[^`\n]*`", " ", l.tra, flags=re.S | re.M)
    dan = {m[2].strip() for m in ghi_chu.NOI.finditer(tra)} - {""}
    if not dan:
        return
    trang = {t: ghi_chu.doc_theo_ten(l.thu_muc, t) for t in dan}
    ngoai = "\n".join([l.cau, *(b["ket_qua"] for b in l.buoc if not viec_rieng(b))])  # số, lời lấy từ chỗ khác trong lượt thì không đòi trang phải có
    for dong in tra.splitlines():
        cuoi = 0
        ds = [m for m in ghi_chu.NOI.finditer(dong) if m[2].strip()]
        for i, m in enumerate(ds):
            doan, ten = dong[cuoi:m.start()], m[2].strip()
            if trang[ten] is None:
                if not _CO_NHAC.search(dong) and not _CO_DIEU_KIEN.search(dong) and "[[" + ten not in l.cau:
                    yield f"Câu trả lời dẫn trang [[{ten}]] nhưng không có ghi chú nào tên như vậy."
                continue
            if not re.search(r"\w", doan) or i + 1 < len(ds) and not re.search(r"\w", dong[m.end():ds[i + 1].start()]):
                continue  # hai trang dẫn liền nhau thì xét chung ở trang cuối
            chu = "\n".join(c for t in dan if (c := trang[t]) and t in dong)
            cuoi = m.end()
            for q in re.findall(r"[\"“]([^\"”\n]+)[\"”]", doan):
                if len(q.split()) >= 4 and not all(ghi_chu.chi_chu(k) in ghi_chu.chi_chu(chu + "\n" + ngoai) for k in re.split(r"\.{3}|…", q)):
                    yield f"Đoạn \"{q[:120]}\" được dẫn từ [[{ten}]] nhưng trang đó không có câu này."
            co = {g for s in so_lieu.doc_so(chu + "\n" + ngoai) for g, _ in s.gia}
            la = [d for d in _DO.findall(doan) if not any(abs(g - c) <= sai for s in so_lieu.doc_so(d) for g, sai in s.gia for c in co)]
            if la and not _CO_TINH.search(doan):
                yield f"Câu \"{doan.strip(' -*.|')[:140]}\" dẫn [[{ten}]] nhưng trang đó không có {', '.join(la[:4])}."


PHEP = {"noi_xong": noi_xong, "hua_suong": hua_suong, "tep_khong_co": tep_khong_co, "so_la": so_la, "giau_loi": giau_loi, "khong_tim": khong_tim, "dan_nguon": dan_nguon}
