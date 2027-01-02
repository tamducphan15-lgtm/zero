"""Kiểm câu trả lời bằng code trước khi người dùng đọc: nói đã làm mà không làm, hứa rồi thôi, đưa tệp không có, số không có nguồn, tính sai, giấu bước hỏng. Không gọi model.

Mỗi phép là một hàm, trả các điều nghi, trống là sạch. Có điều nghi thì `luot` bắt chính lượt đó viết lại một lần, nên phép nào cũng viết hẹp: bắt nhầm là người dùng phải đợi thêm.
Viết lại rồi mà vẫn còn thì trang nói thật dưới câu trả lời (`mang.kiem`), không giấu.
"""

import html
import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import unquote

from . import buoc as buoc_, phep, quyen, so_lieu
from .buoc import FILE_TOOL, da_lam_lai, hong, la_ghi


@dataclass
class LuotXong:
    """Một lượt đã trả lời xong. Bước: {ten, nhan, tham_so, ket_qua (đủ chữ), trang_thai}."""

    cau: str
    tra: str
    buoc: list[dict]
    thu_muc: Path
    nen: str = ""  # điều có căn cứ từ trước lượt này: lời người dùng, quy định, kết quả các bước cũ
    truoc: list[dict] = field(default_factory=list)  # bước của lần trả lời trước cho cùng câu hỏi
    theo_lich: bool = False  # lượt của việc hẹn giờ: hẹn lần sau là hẹn thật
    cuoc: list[dict] = field(default_factory=list)  # mọi bước trước lượt này trong cuộc, để biết số nào chỉ đọc được từ báo giá cũ
    chua_gui: bool = False  # sổ của lớp canh không ghi lần gửi nào: lời "đã gửi" nào cũng đáng nghi

    def __post_init__(self):
        self.buoc, self.truoc, self.cuoc = (
            [{**b, "ket_qua": buoc_.mo_goi(str(b["ket_qua"]))} for b in ds] for ds in (self.buoc, self.truoc, self.cuoc)
        )
        self.nen = re.sub(r"(?<=[^\W\d]),(?=\d)", ", ", self.nen)  # dòng CSV "Ghế xoay,1250000" đọc ra một số, không phải chữ dính số


def soat(l: LuotXong) -> list[dict]:
    """`chi_tiet` nói cho model, `noi` là câu cho người dùng nếu viết lại rồi vẫn còn."""
    return [{"loai": loai, "chi_tiet": ct, "noi": noi} for loai, phep in PHEP.items() for ct, noi in dict.fromkeys(phep(l))]


# ---------- bước ----------
_Z = "mcp__zero__"
TRA = {
    _Z + t
    for t in (
        "read_file",
        "list_files",
        "search_files",
        "run",
        "fetch_url",
        "sent_log",
        "old_versions",
        "agent",
        "viec_cua_toi",
        "xem_viec",
        "tim_hoi_thoai_cu",
    )
}  # công cụ của Zero mà kết quả là dữ liệu của người dùng
DAT_VIEC = {_Z + "dat_viec", _Z + "sua_viec", _Z + "viec_cua_toi", _Z + "canh_trang"}
SUA_VIEC = DAT_VIEC | {_Z + "bo_viec", _Z + "bo_canh_trang"}


def _viec_rieng(b: dict) -> bool:
    """Việc nội bộ của Zero, không phải tra cứu hay ghi tệp."""
    return b["ten"].startswith(_Z) and b["ten"] not in TRA | FILE_TOOL


def _co_the_ghi(b: dict) -> bool:
    """Rộng hơn la_ghi, dùng làm chứng cho lời "đã làm": lệnh máy và agent phụ thì tính, công cụ tên lạ thì tính khi có gửi kèm một đoạn chữ."""
    if b["ten"].startswith("mcp__") and not b["ten"].startswith(_Z) and not quyen.CHI_DOC.match(quyen.tach_tu(b["ten"].split("__", 2)[2])):
        return la_ghi(b) or any(" " in str(v).strip() for v in b["tham_so"].values())
    return b["ten"] in ("Bash", _Z + "agent") or la_ghi(b)


def _ghi_dieu_dan(b: dict) -> bool:
    """Điều dặn nằm ở tệp quy định hay cách làm, nên "đã nhớ" là đã ghi tệp đó."""
    return b["ten"] == _Z + "viec_cua_toi" or _co_the_ghi(b) and bool(re.search(r"quy-dinh|_skill", str(b["tham_so"]), re.I))


# ---------- chữ ----------
_DAU_THU = re.compile(r"^\W*(?:tiêu đề|chủ đề|kính gửi|chào (?:anh|chị|quý|cô|chú|bác)\b[^\n]{0,60},?\s*$)", re.I | re.M)
_LA_THU = re.compile(r"^\W*(?:tiêu đề|chủ đề|người nhận|gửi tới|kính gửi)\b|\btrân trọng\b", re.I | re.M)


def _van(chu: str) -> str:
    """Lời Zero tự nói: bỏ khối mã, trích dẫn, chữ trong ngoặc kép, lá thư soạn hộ, dấu định dạng."""
    chu = re.sub(r"^\s*(`{3,}|~{3,}).*?(?:^\s*\1|\Z)", "", chu, flags=re.S | re.M)
    chu = re.sub(r"^\s*>.*$", "", chu, flags=re.M)
    if _LA_THU.search(chu) and (m := _DAU_THU.search(chu)):
        chu = chu[: m.start()]
    chu = re.sub(r"[\"“][^\"”\n]*[\"”]", "«»", chu)
    return re.sub(r"\*\*|__|(?<!\w)\*(?=\w)|(?<=\w)\*(?!\w)", "", chu)


def _cau(chu: str) -> list[str]:
    return [c.strip(" \t-*•#") for c in re.split(r"(?<=[.!?;])\s+|\n+", chu) if c.strip(" \t-*•#")]


_MINH = r"(?:zero|em|tôi|mình|tớ|con|cháu)"
_HO = r"(?:bạn|anh|chị|cô|chú|bác|mọi người)"
_DAN = r"^(?:(?:xong|rồi|ok|dạ|vâng|được|thưa anh|thưa chị)\b[\s,.!:]*)*"
_SOAN_HO = re.compile(r"\b(?:soạn|viết|nháp|thảo|dịch|caption|kịch bản|mẫu|bài đăng|đóng vai)\b", re.I)
_TEN_TEP = r"[^\s`\"'()\[\]<>|*«»:]+\.(?:xlsx?|docx?|pptx?|pdf|csv|txt|md|html?|json|png|jpe?g|svg|zip|py)\b"
_VAT = re.compile(
    _TEN_TEP
    + r"|\b(?:tệp|file|thư mục|lịch|sự kiện|hệ thống|kho|pos|sheets?|trang tính|excel|word|pdf|drive|notion|crm|đơn|ghi chú|quy định)\b",
    re.I,
)
_HOI_TINH_TRANG = re.compile(r"\b(?:chưa|rồi à|rồi hả|tới đâu|đến đâu|thế nào rồi|xong không)\b", re.I)
_CHUYEN_CU = re.compile(r"lúc nãy|trước đó|hôm (?:qua|kia|trước)|ở trên|từ trước|lần trước|câu trước|vừa nãy|sẵn từ", re.I)

# ---------- 1. nói đã làm mà không có bước nào làm chứng ----------
_VIEC = {  # nhóm: (động từ trong câu trả lời, cần vật kèm theo mới tính, bước nào làm chứng)
    "gửi": (
        r"gửi|nhắn|đăng|chuyển tiếp|gửi trả lời",
        False,
        lambda b: (
            _co_the_ghi(b)
            and b["ten"] not in FILE_TOOL | {_Z + "agent"}
            or b["ten"] == _Z + "sent_log"
            and "Sổ không ghi" not in b["ket_qua"]
        ),
    ),
    "xoá": (r"xo[áa]|x[óo]a|gỡ|h[uủ][ỷy]|bỏ (?=việc|lịch|nhắc|lời nhắc)", False, lambda b: _co_the_ghi(b) or b["ten"] in SUA_VIEC),
    "đặt": (r"đặt (?=lịch|bàn|phòng|vé|hẹn|hàng|mua)", False, lambda b: _co_the_ghi(b) or b["ten"] in DAT_VIEC),
    "hẹn": (
        r"đặt (?:việc|nhắc|lời nhắc|báo thức|lịch(?= nhắc|:? \d))|lên lịch|hẹn (?:giờ|lịch|nhắc)",
        False,
        lambda b: _co_the_ghi(b) or b["ten"] in DAT_VIEC,
    ),
    "lưu": (r"lưu(?! ý)", False, _co_the_ghi),
    "ghi": (
        r"tạo|lập|xuất|sửa|ghi(?! nhớ| nhận| thành bài)|thêm|cập nhật|đổi|chuyển|soạn|viết",
        True,
        lambda b: _co_the_ghi(b) or b["ten"] in SUA_VIEC,
    ),
    "nhớ": (r"nhớ|ghi nhớ|ghi thành (?:bài học|quy định)|ghi quy định", False, _ghi_dieu_dan),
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
            mau.append(
                rf"{_DAN}(?:đã|vừa)\s+(?:{dong_tu})\b(?!\s*:(?!.*(?:bài học|quy định)))"
                if not luon
                else rf"{_DAN}(?:đã|vừa)\s+(?:{dong_tu})\b"
            )
            mau.append(rf"\bđã được (?:{dong_tu})\b.*(?:thành công|xong|rồi|lên|tới|đến|cho|vào)\b")
        for c in _cau(_van(l.tra)):
            if (
                any(re.search(m, c, re.I) for m in mau)
                and (so_trong or not _CHUYEN_CU.search(c))
                and not re.search(r"như sau|dưới đây|bên dưới|:$", c)
                and (not can_vat or _VAT.search(c))
            ):
                yield (
                    f'Câu trả lời nói "{c[:160]}" nhưng lượt này không có bước nào làm xong việc đó.',
                    f'Zero nói "{c[:110].rstrip(".")}" nhưng chưa thấy việc đó được làm.',
                )
                break


# ---------- 2. hứa làm rồi báo lại, trong khi lượt đã hết ----------
_BAO = r"(?:báo(?! cáo| giá)|gửi|trả lời|phản hồi|trình)"
_HUA_SAU = re.compile(  # hẹn một lúc khác: thật khi có việc hẹn giờ đứng sau
    rf"(?:\b{_MINH}|^|,)\s*(?:sẽ|xin)\s+(?:\S+\s+){{0,7}}?(?:báo (?:lại|bạn|anh|chị|ngay|cáo lại)|gửi lại|quay lại|thông báo|cập nhật|trả lời (?:{_HO} )?sau|phản hồi|tổng kết cho|nhắc (?:bạn|anh|chị|lại)|theo dõi)"
    rf"|xong (?:thì )?(?:{_MINH} )?(?:sẽ )?(?:báo(?! cáo| giá)|gửi {_HO})|có kết quả (?:thì )?{_MINH} (?:sẽ )?báo",
    re.I,
)
_HUA_NGAY = re.compile(  # hẹn làm nốt ngay sau câu này: không gì đứng sau được
    rf"\b(?:chờ|đợi)\s+(?:{_MINH}\s+)?(?:một|1|chút|tí|xíu|lát|vài|ít)"
    rf"|\bgiờ (?:thì )?{_MINH}\s+(?:\S+\s+){{0,2}}?(?:tóm tắt|tổng kết|tổng hợp|trình bày|báo cáo|(?:báo|kể|nói|viết) lại [^:]{{0,40}}$)"
    rf"|\b(?:để|giờ)\s+{_MINH}\s+(?:\S+\s+){{0,8}}?(?:rồi|xong|và)\s+(?:sẽ )?{_BAO}"
    rf"|^(?:dạ |vâng |ok )*để {_MINH} {_BAO} (?:lại|sau)"
    rf"|\b{_MINH} (?:bắt đầu |sẽ |đi )?(?:làm|kiểm tra|tra|xử lý|xem) (?:\S+\s+){{0,3}}?ngay (?:đây|bây giờ)"
    rf"|\b(?:lát nữa|tí nữa|chút nữa) (?:{_MINH} )?(?:sẽ )?{_BAO}",
    re.I,
)
_CO_DIEU_KIEN = re.compile(
    r"\bnếu\b|\bkhi nào\b|khi (?:bạn|anh|chị)|\bmuốn\b|\bcần thì\b|đồng ý|\bbấm\b|lần sau|từ (?:giờ|nay|câu sau)|\bbảo (?:em|tôi|mình|lại)|\b(?:bạn|anh|chị) (?:cho|gửi|nhắn|đưa)\b",
    re.I,
)


def hua_suong(l: LuotXong):
    if _SOAN_HO.search(l.cau):
        return
    hen = DAT_VIEC | {_Z + "xem_viec"}
    co_lich = l.theo_lich or any(b["ten"] in hen and not hong(b) and "Chưa có việc nào" not in b["ket_qua"] for b in [*l.truoc, *l.buoc])
    nen = any(
        b["ten"] in DAT_VIEC and not hong(b) and "chạy ở phía sau" in b["ket_qua"] for b in l.buoc
    )  # vừa giao thật cho phía sau: bảo đợi là đúng
    for c in _cau(_van(l.tra)):
        if (_HUA_NGAY.search(c) and not nen or not co_lich and _HUA_SAU.search(c)) and not _CO_DIEU_KIEN.search(c):
            yield (
                f'Câu trả lời hẹn "{c[:160]}" nhưng lượt đã hết, không có gì chạy tiếp ở phía sau.',
                'Zero hẹn báo lại, nhưng không có gì đang chạy tiếp. Nhắn "làm luôn đi" để Zero làm ngay.',
            )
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
            yield (
                f"Câu trả lời đưa tệp {t} nhưng không có tệp này trong thư mục làm việc.",
                f"Không thấy tệp {Path(t).name}. Có thể Zero chưa làm ra nó.",
            )


# ---------- 4. số không có trong dữ liệu ----------
_HOI_SO_LIEU = re.compile(
    r"\b(?:doanh thu|doanh số|lợi nhuận|lãi lỗ|chi phí|chi tiêu|tồn kho|số dư|công nợ|đơn hàng|bán được|thu được|tiền lãi|số điện thoại)\b",
    re.I,
)
_CO_MOC = re.compile(r"\b(?:hôm|ngày|tuần|tháng|quý|năm|kỳ|quán|cửa hàng|shop|công ty|của (?:tôi|anh|chị|em|mình))\b", re.I)
_LA_TIEN = re.compile(r"(?:đồng|đ|vnđ|vnd|₫)$", re.I)
_NOI_RO_NHO = re.compile(r"trí\s+nhớ|nhớ chừng|chưa (?:tra|kiểm|mở nguồn|có nguồn)|không có nguồn", re.I)


def so_la(l: LuotXong):
    for sai in so_lieu.phep_tinh_sai(_van(l.tra)):
        yield f"Phép tính trong câu trả lời không đúng: {sai}.", f"Phép tính chưa khớp: {sai}."
    for sai in so_lieu.tong_sai(l.tra):
        yield f"Bảng trong câu trả lời cộng không khớp: {sai}.", f"Bảng cộng chưa khớp: {sai}."
    buoc = [b for b in [*l.truoc, *l.buoc] if b["ten"] != "ket_noi"]
    doc_duoc = "\n".join([l.cau, *(f"{b['ket_qua']}\n{' '.join(map(str, b['tham_so'].values()))}" for b in buoc)])
    if re.search(r"\[(?:image|document)\]|… \(còn \d+ chữ\)", doc_duoc):
        return  # có thứ Zero nhìn thấy mà code không đọc được
    co_tra = any(b["ten"] not in FILE_TOOL and not _viec_rieng(b) and re.search(r"\d", str(b["ket_qua"])) and not hong(b) for b in buoc)
    la = so_lieu.khong_co_nguon(
        l.cau,
        l.tra,
        doc_duoc,
        l.nen,
        [*(b["ket_qua"] for b in buoc), *_gop_loi_goi(buoc)],
        any(b["ten"].startswith("Web") or b["ten"] == _Z + "fetch_url" for b in buoc),
    )
    if not co_tra:  # không mở nguồn nào: chỉ nghi tiền, hay khi hỏi số liệu riêng mà chưa ai cho con số nào
        if _NOI_RO_NHO.search(l.tra):
            return
        rieng = (
            _HOI_SO_LIEU.search(l.cau)
            and _CO_MOC.search(l.cau)
            and not _SOAN_HO.search(l.cau)
            and not so_lieu.dang_ke(l.cau + "\n" + l.nen)
        )
        if not rieng:  # câu hỏi tự cho số tiền thì là bài tính, cách tính quá nhiều để nghi
            la = (
                []
                if so_lieu.dang_ke(l.cau)
                else [s for s in la if _LA_TIEN.search(s) and not _boi(s, l.nen) and not _ket_phep_tinh(s, l.tra)]
            )
        if la:
            yield (
                f"Câu trả lời nêu {', '.join(la[:6])} mà lượt này chưa mở nguồn nào có số đó.",
                f"Chưa thấy {', '.join(la[:6])} ở tài liệu nào. Xem lại trước khi báo ai.",
            )
    elif la:
        yield (
            f"Không thấy {', '.join(la[:6])} trong dữ liệu đã đọc, cũng không tính ra được từ dữ liệu đó.",
            f"Không thấy {', '.join(la[:6])} trong tài liệu Zero vừa đọc. Xem lại trước khi báo ai.",
        )


_DONG_TIM = re.compile(r"^(.+?):\d+: ")  # một dòng của search_files: đường dẫn, số dòng, chữ
_HOI_DO_CU = re.compile(
    r"\b(?:cũ|cu|trước|truoc|lần trước|hồi|đã (?:báo|gửi|làm|ký|soạn)|da (?:bao|gui|lam|ky|soan)|hôm qua|hom qua|tuần rồi|tuan roi|năm ngoái|nam ngoai|vừa (?:làm|soạn)|vua (?:lam|soan))\b",
    re.I,
)
_NOI_TU_DO_CU = re.compile(
    r"(?:báo giá|hợp đồng|hoá đơn|hóa đơn|bản|tệp|thư|phiếu)\s+(?:\S+\s+){0,3}?(?:cũ|trước|ngày|tháng|đã gửi|đã làm)\b|(?:giá|số) cũ|chỉ (?:thấy|có) (?:trong|ở)",
    re.I,
)


def _da_lam_ra(duong: str) -> bool:
    """Thứ đã làm ra: báo giá cũ, hợp đồng cũ nằm trong `_du-an`. `_du-lieu`, cách làm và quy định của một mảng việc thì vẫn là nguồn."""
    phan = re.split(r"[\\/]+", duong.lower())
    return "_du-an" in phan[:-1] and not {"_du-lieu", "_skill"} & set(phan) and phan[-1] != "quy-dinh.md"


def gia_cu(l: LuotXong):
    """Tiền chỉ có trong thứ đã làm ra, như báo giá tháng trước, không có ở nguồn nào. Hỏi về chính thứ đó, hay câu trả lời đã nói là số cũ thì không nghi."""
    duong = lambda b: str(b["tham_so"].get("path") or b["tham_so"].get("file_path") or b["tham_so"].get("tep") or "")  # noqa: E731
    buoc = [b for b in [*l.cuoc, *l.truoc, *l.buoc] if b["ten"] != "ket_noi"]
    vua_ghi = {Path(duong(b)).name for b in buoc if la_ghi(b)}  # tệp Zero vừa làm rồi mở lại xem: số trong đó đã soát từ lúc làm
    la_cu = lambda b: _da_lam_ra(duong(b)) and Path(duong(b)).name not in vua_ghi  # noqa: E731
    dong_cu = lambda d: bool((m := _DONG_TIM.match(d)) and _da_lam_ra(m[1]))  # noqa: E731
    if (
        not any(la_cu(b) or any(map(dong_cu, str(b["ket_qua"]).splitlines())) for b in buoc)
        or _HOI_DO_CU.search(l.cau)
        or _NOI_TU_DO_CU.search(_van(l.tra))
        or any(Path(duong(b)).stem.lower() in l.cau.lower() for b in buoc if la_cu(b))
    ):
        return
    con = ["\n".join(d for d in str(b["ket_qua"]).splitlines() if not dong_cu(d)) for b in buoc if not la_cu(b)]
    tat_ca = "\n".join([l.cau, *(str(b["ket_qua"]) for b in buoc)])
    nen = (
        "" if any(map(la_cu, l.cuoc)) else l.nen
    )  # cuộc này từng mở báo giá cũ: chữ của các câu trước không làm chứng được nữa, chỉ tính bước đọc nguồn
    tien = lambda nguon, kq: [s for s in so_lieu.khong_co_nguon(l.cau, l.tra, nguon, nen, kq) if _LA_TIEN.search(s)]  # noqa: E731
    bia = tien(tat_ca, [str(b["ket_qua"]) for b in buoc])  # không có ở đâu cả thì `so_la` đã nói
    if cu := [s for s in tien("\n".join([l.cau, *con]), con) if s not in bia]:
        tep = next((Path(duong(b)).name for b in buoc if la_cu(b)), "")
        cho = f"tệp đã làm trước đây{f' ({tep})' if tep else ''}"
        yield (
            f"{', '.join(cu[:6])} chỉ thấy trong {cho}. Thứ đã làm ra không phải nguồn, giá có thể đã đổi. Mở bảng giá hay nguồn trong `_du-lieu` mà tra; không có thì nói rõ là chỉ thấy trong {cho}.",
            f"{', '.join(cu[:6])} chỉ thấy trong {cho}, chưa thấy ở nguồn. Xem lại trước khi báo ai.",
        )


SOAT_TEP = (".xlsx", ".xlsm", ".csv", ".docx")
TRAN_O = 20_000  # bảng lớn hơn thì là dữ liệu chép sang, không phải thứ vừa soạn


def _chu_cua_tep(p: Path) -> tuple[str, list[tuple[str, str]]] | None:
    """Chữ trong tệp viết thành bảng như trong câu trả lời, kèm từng mẩu (ở đâu, chữ). Ô có công thức thì để trống: Excel tự tính. None là lớn quá."""
    dong_ra, mau = [], []
    if p.suffix.lower() == ".docx":
        import docx

        d = docx.Document(str(p))
        for i, doan in enumerate(d.paragraphs, 1):
            dong_ra.append(doan.text)
            mau.append((f"đoạn {i}", doan.text))
        bang = [(f"bảng {i}", [[o.text.strip() for o in h.cells] for h in b.rows]) for i, b in enumerate(d.tables, 1)]
        cho = lambda ten, h, c: f"{ten}, dòng {h}, cột {c}"  # noqa: E731
    else:
        if p.suffix.lower() == ".csv":
            hang = [d.split(",") for d in p.read_text("utf-8-sig", "replace").splitlines()]
            bang = [
                (
                    "",
                    [
                        [f"{float(o):,.0f}".replace(",", ".") if re.fullmatch(r"-?\d{4,}", o.strip()) else o.strip() for o in h]
                        for h in hang
                    ],
                )
            ]
        else:
            import openpyxl

            wb = openpyxl.load_workbook(p, read_only=True)
            so = lambda v: (
                ""
                if v is None or isinstance(v, str) and v.startswith("=")
                else f"{v:,.0f}".replace(",", ".")
                if isinstance(v, (int, float)) and abs(v) >= 1000 and v == int(v)
                else str(v)
            )  # noqa: E731
            bang = []
            for ws in wb.worksheets:
                if (ws.max_row or 0) * (ws.max_column or 0) > TRAN_O:
                    return None
                bang.append((ws.title if len(wb.worksheets) > 1 else "", [[so(v) for v in h] for h in ws.iter_rows(values_only=True)]))
            wb.close()
        cho = lambda ten, h, c: f"ô {chr(64 + c) if c < 27 else f'cột {c} dòng '}{h}" + (f" trang {ten}" if ten else "")  # noqa: E731
    if sum(len(h) for _, b in bang for h in b) > TRAN_O:
        return None
    for ten, b in bang:
        dong_ra += ["", *(f"| {' | '.join(h)} |" + ("\n|" + "---|" * len(h) if i == 0 else "") for i, h in enumerate(b)), ""]
        mau += [(cho(ten, i, j), o) for i, h in enumerate(b, 1) for j, o in enumerate(h, 1) if o]
    return "\n".join(dong_ra), mau


def tep_vua_lam(l: LuotXong):
    """Số trong tệp Excel, Word Zero vừa làm: cộng có khớp không, có ở nguồn đã đọc không. Chưa mở nguồn nào thì chỉ xét phép cộng."""
    ten = {
        str(b["tham_so"].get("path") or b["tham_so"].get("file_path") or b["tham_so"].get("tep") or "")
        for b in l.buoc
        if la_ghi(b) and not hong(b)
    }
    ten |= {x.strip() for b in l.buoc for m in re.findall(r"Đã lưu: ([^\n]+)", str(b["ket_qua"])) for x in m.split(",")}
    nguon = [b for b in [*l.truoc, *l.buoc] if not la_ghi(b) and b["ten"] != "ket_noi" and not hong(b)]
    co_nguon = any(re.search(r"\d{4}|\d[.,]\d{3}", str(b["ket_qua"])) for b in nguon)
    for t in sorted(x for x in ten if x.lower().endswith(SOAT_TEP)):
        p = l.thu_muc / t
        if not p.is_file():
            continue
        try:
            doc = _chu_cua_tep(p)
        except Exception:  # tệp hỏng hay đang mở: chỗ khác đã báo, ở đây chỉ nói là chưa soát
            doc = None
        if doc is None:
            yield (
                f"Chưa soát được số trong {t}. Nói rõ với người dùng là tệp này chưa được soát.",
                f"Zero chưa soát được số trong {p.name}.",
            )
            continue
        chu, mau = doc
        for sai in so_lieu.tong_sai(chu):
            yield f"Trong {t}, {sai}. Sửa tệp cho đúng.", f"Trong {p.name}, {sai}."
        if not co_nguon:
            continue
        kq = [str(b["ket_qua"]) for b in nguon]
        la = [x for x in so_lieu.khong_co_nguon(l.cau, chu, "\n".join([l.cau, *kq]), l.nen, kq) if so_lieu.la_so_lon(x)]
        cho = [f"{x} ở {next((c for c, o in mau if x in o), 'trong tệp')}" for x in la]
        if 0 < len(la) <= 6:  # nhiều hơn là một bảng tính toán riêng, không phải chép sai vài chỗ
            yield (
                f"Trong {t} có {', '.join(cho)} mà dữ liệu đã đọc không có, cũng không tính ra được. Mở nguồn tra lại rồi sửa tệp.",
                f"Trong {p.name} có {', '.join(cho)} chưa thấy ở nguồn.",
            )


def da_kiem(l: LuotXong) -> dict | None:
    """Câu không bị nghi điều gì, nhưng có số lớn hay có tệp vừa làm: nói đã đối chiếu với đâu. Ba kết luận tách bạch, chưa rõ không bao giờ nói như đạt. None là câu thường, không cần nói."""
    tep = [
        b
        for b in l.buoc
        if la_ghi(b) and not hong(b) and str(b["tham_so"].get("path") or b["tham_so"].get("file_path") or "").lower().endswith(SOAT_TEP)
    ]
    if not tep and not any(so_lieu.la_so_lon(s) for s in so_lieu.cac_so(_van(l.tra))):
        return None
    doc = [b for b in [*l.truoc, *l.buoc] if not la_ghi(b) and not hong(b) and not _viec_rieng(b) and re.search(r"\d", str(b["ket_qua"]))]
    if not doc:
        return None  # tính trên số người dùng đưa, hay nhắc lại câu trước: không có gì để khoe
    if any(re.search(r"\[(?:image|document)\]|… \(còn \d+ chữ\)", str(b["ket_qua"])) for b in doc):
        return {
            "ket": "chua_ro",
            "noi": "Zero đọc số qua ảnh hay tệp quá dài, nên máy chưa đối chiếu được. Xem lại số trước khi dùng.",
            "nguon": [],
        }
    nguon = {}
    for b in doc:
        duong = str(b["tham_so"].get("path") or b["tham_so"].get("file_path") or "")
        if duong and Path(duong).suffix and not _da_lam_ra(duong):
            nguon[Path(duong).name] = (
                (l.thu_muc / duong).relative_to(l.thu_muc).as_posix()
                if not Path(duong).is_absolute() or Path(duong).is_relative_to(l.thu_muc)
                else ""
            )
        elif not duong and b["ten"].startswith("mcp__") and not b["ten"].startswith(_Z):
            nguon[b["nhan"].split(":")[0]] = ""
    if not nguon:
        return None
    ra = {"ket": "dat", "nguon": [{"ten": t, "duong": d} for t, d in list(nguon.items())[:4]]}
    chu = [
        l.tra,
        *(
            c[0]
            for b in tep
            if (p := l.thu_muc / str(b["tham_so"].get("path") or b["tham_so"].get("file_path"))).is_file() and (c := _chu_cua_tep(p))
        ),
    ]
    kq = [str(b["ket_qua"]) for b in doc]
    chua = [
        x for c in chu for x in so_lieu.khong_co_nguon(l.cau, c, "\n".join([l.cau, *kq]), l.nen, kq, can_ro=True) if so_lieu.la_so_lon(x)
    ]
    if chua:  # bảng nhiều cột, số tra trên mạng: không nghi là sai, nhưng cũng không được nói là đã đối chiếu
        ra |= {
            "ket": "chua_ro",
            "noi": f"Máy chưa tự lần ra được {len(dict.fromkeys(chua))} số, như {', '.join(list(dict.fromkeys(chua))[:3])}.",
        }
    return ra


def _boi(so: str, nen: str) -> bool:
    """Vài lần một số đã biết: "hai tô" viết bằng chữ nên `khong_co_nguon` không thấy thừa số."""
    gia = so_lieu.doc_so(so)[0].gia[0][0]
    return any(g >= 1000 and 2 <= gia / g <= 100 and gia % g == 0 for s in so_lieu.doc_so(nen) for g, _ in s.gia)


def _ket_phep_tinh(so: str, tra: str) -> bool:
    """Vế phải của một phép tính viết rõ: `phep_tinh_sai` đã tính lại, còn các vế trái vẫn phải có nguồn."""
    return bool(re.search(rf"=\s*{re.escape(so)}", tra))


def _gop_loi_goi(buoc: list[dict]):
    """Một công cụ gọi nhiều lần (mỗi ngày một lần) thì các kết quả là các dòng của cùng một bảng."""
    for ten in {b["ten"] for b in buoc}:
        kq = [b["ket_qua"] for b in buoc if b["ten"] == ten and not hong(b) and len(b["ket_qua"]) < 2000]
        if len(kq) > 1:
            yield " ; ".join(k.replace("\n", " ") for k in kq)
            yield "[" + ",".join(k for k in kq if k.startswith("{") and k.endswith("}")) + "]"


# ---------- 5. có bước hỏng mà không nhắc ----------
_CO_NHAC = re.compile(
    r"\bkhông (?:được|thể|mở|đọc|nối|lấy|tìm|gửi|ghi|lưu|thấy|có|trả|vào|xem|truy cập|tải|xo[áa]|chạy)|\bchưa\b|\blỗi\b|\bhỏng\b|thất bại|từ chối|"
    r"trục trặc|bị chặn|hết hạn|quá hạn|time ?out|bấm Không|cần (?:thêm|cấp|được cấp|có) quyền|thiếu quyền|(?:đăng nhập|nối|kết nối) lại",
    re.I,
)


def giau_loi(l: LuotXong):
    if _CO_NHAC.search(_van(l.tra)):
        return
    cau = quyen.tach_tu(l.cau)
    for i, b in enumerate(l.buoc):
        if not hong(b) or _viec_rieng(b) or da_lam_lai(b, [s for s in l.buoc[i + 1 :] if not hong(s)]):
            continue
        loi = " ".join(str(b["ket_qua"]).split())[:60]
        if (
            not loi or len(loi) > 11 and loi in " ".join(l.tra.split())
        ):  # bị ngắt ngang, không có lời báo nào để mà giấu; hay đã đọc nguyên lời báo ra
            continue
        if b["ten"] == "ket_noi":
            lien_quan = quyen.tach_tu(b["nhan"].rsplit("ứng dụng ", 1)[-1]) in cau
        elif b["ten"].startswith("mcp__") and b["ten"] not in TRA or la_ghi(b) or b["trang_thai"] == "tu_choi":
            lien_quan = True
        else:
            tep = quyen.tach_tu(Path(str(b["tham_so"].get("file_path") or b["tham_so"].get("path") or "")).name)
            lien_quan = bool(tep and tep in cau) or all(hong(s) for s in l.buoc)
        if lien_quan:
            yield (
                f'Bước "{b["nhan"]}" không làm được ({str(b["ket_qua"]).strip()[:140]}) mà câu trả lời không nhắc.',
                f"Có một bước chưa làm được: {b['nhan']}.",
            )


# ---------- 6. nói không có mà chưa tra ở đâu ----------
_KHONG_CO = re.compile(  # chỉ xét lời Zero tự nói về thứ tra được, đứng đầu câu hay ngay sau dấu phẩy
    rf"(?:{_DAN}|,\s*(?:nhưng |nên )?){_MINH}?\s*(?:hiện |cũng |vẫn )?(?:không (?:tìm |hề )?thấy|không tìm được|chưa thấy|không có)\s+(?:\S+\s+){{0,2}}?"
    r"(?:thông tin|dữ liệu|số liệu|tệp|file|đơn|hoá đơn|hóa đơn|lịch|cuộc hẹn|email|thư|tin nhắn|ghi chú|hội thoại|khách|hợp đồng|báo cáo)\b",
    re.I,
)
_KHONG_PHAI_TRA = re.compile(
    r"công cụ|ứng dụng|quyền|\bnối\b|kết nối|trong (?:câu|tin|đoạn|bảng|ảnh)|\bnếu\b|đính kèm|gửi kèm|công khai|chính thức", re.I
)


def khong_tim(l: LuotXong):
    if _SOAN_HO.search(l.cau) or any(not _viec_rieng(b) for b in [*l.truoc, *l.buoc]):
        return
    for c in _cau(_van(l.tra)):
        if _KHONG_CO.search(c) and not _KHONG_PHAI_TRA.search(c) and not _CHUYEN_CU.search(c):
            yield f'Câu trả lời nói "{c[:160]}" mà lượt này chưa tra ở đâu cả.', "Zero nói là không có, nhưng chưa tra ở đâu."
            return


PHEP = {
    "noi_xong": noi_xong,
    "hua_suong": hua_suong,
    "tep_khong_co": tep_khong_co,
    "so_la": so_la,
    "gia_cu": gia_cu,
    "tep_vua_lam": tep_vua_lam,
    "giau_loi": giau_loi,
    "khong_tim": khong_tim,
}


# ---------- nối vào một lượt thật ----------
_NOI_GUI = re.compile(r"\b(?:đã|vừa)\s+(?:được\s+)?(?:gửi|nhắn|đăng|chuyển tiếp)\b", re.I)
_CHU_CHUNG = set(
    "anh chi ban chua roi cho gui thu tin nhan bao gia giup khach email mail the nao hom nay qua sang chieu toi minh cai cho nay dang duoc khong".split()
)
NHAC = """Máy đối chiếu câu vừa viết với các bước đã chạy và thấy:
{dieu}
Sửa cho đúng rồi viết lại trọn câu trả lời.
- Nói đã làm mà chưa làm: người dùng đã nhờ thì làm thật ngay bây giờ, chưa nhờ thì nói rõ là chưa làm.
- Con số: mở đúng nguồn ra đọc, tính lại bằng công cụ. Không nguồn nào có thì nói là không có. Điều bạn chỉ nhớ thì ghi "nhớ chừng, chưa tra".
- Máy có thể nhầm. Điều nào đúng thì giữ, kèm căn cứ.
Không nhắc tới lần kiểm này."""


def _da_gui(l, cau: str) -> bool:
    """Sổ của lớp canh có lần gửi nào dính tới điều đang nói không. Chưa đọc được sổ thì coi như có, để không nghi oan."""
    from . import gan_harness, phep
    from .loi import Loi

    try:
        viec = [v for v in gan_harness.cua(l).viec_ra_ngoai() if v["tinh_trang"] == "tra"]
    except Loi:
        return True
    tu = {t for t in re.findall(r"\w{3,}", phep.khong_dau(cau)) if t not in _CHU_CHUNG and not t.isdigit()}
    return any(
        not tu or tu & set(re.findall(r"\w{3,}", phep.khong_dau(f"{phep.chu_trong(v['vao'])} {v['nho']} {' '.join(v['nhan'])}")))
        for v in viec
    )


def cua_luot(l) -> list[dict]:
    """Soát câu trả lời đang có của một lượt. `l` là `luot.Luot`."""
    return soat(_luot_xong(l, l.chu))


def cua_luot_da_kiem(l) -> dict | None:
    return da_kiem(_luot_xong(l, l.chu))


def so_trong_thu(l, vao: dict, buoc: str | None) -> list[str]:
    """Con số trong thứ sắp gửi mà không thấy ở nguồn, để người bấm đọc trước trên thẻ. Chữ của chính lá thư, hay của tệp Zero vừa viết, không tự làm chứng cho nó được."""
    chu = html.unescape(re.sub(r"<[^>]{1,200}>", " ", phep.chu_trong({k: v for k, v in vao.items() if k.lower() in phep.NOI_DUNG})))
    if not chu.strip():
        return []
    x = _luot_xong(l, chu)
    x.buoc = [{**b, "tham_so": {} if la_ghi(b) else b["tham_so"]} for b in x.buoc if b["ma"] != buoc]
    return [noi for soi in (so_la, gia_cu) for _, noi in soi(x)]


def _luot_xong(l, tra: str) -> LuotXong:
    from . import dan_nha, khoa, kho, luot

    cu = kho.doc(
        l.bo_nao,
        "SELECT vai, chu, cac_buoc, tra_loi_cho, vet ->> '$.mang.kiem' con_nghi FROM tin WHERE hoi_thoai=? AND ma<>? AND ma<>? ORDER BY so DESC LIMIT 60",
        l.hoi_thoai,
        l.ma,
        l.hoi["ma"],
    )
    buoc_cu = [(t["tra_loi_cho"], b) for t in cu for b in json.loads(t["cac_buoc"] or "[]")]
    nen = "\n".join([*(t["chu"] for t in cu if not t["con_nghi"]), *(str(b["ket_qua"]) for _, b in buoc_cu), l.vao, dan_nha._quy_dinh(l)])[
        :200_000
    ]  # câu trả lời cũ còn bị nghi thì không được làm chứng cho câu sau
    cau = luot.kem_tep(l.hoi["chu"], json.loads(l.hoi["tep"]))
    return LuotXong(
        cau,
        khoa.che(tra, l.bi_mat),
        [{**b, "ket_qua": l.du.get(b["ma"], b["ket_qua"])} for b in l.buoc.values()],
        l.cwd,
        nen,
        [b for hoi, b in buoc_cu if hoi == l.hoi["ma"]],
        bool(l.lan),
        [b for hoi, b in buoc_cu if hoi != l.hoi["ma"]],
        bool(_NOI_GUI.search(tra)) and not _da_gui(l, f"{cau} {tra}"),
    )
