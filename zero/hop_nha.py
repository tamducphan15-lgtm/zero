"""Hộp công cụ khi trả lời trong thư mục trợ lý. Mọi model dùng chung hộp này, không dùng công cụ sẵn có của hãng: một luật đường dẫn, một cổng gửi.

Tệp: chỉ trong `cong-viec/`, trừ phần mặc định thì chỉ đọc. Sửa quy định thì lớp canh quyết có phải hỏi người không. `run` chạy Python trong vùng cách ly (`cach_ly.py`): chỉ đọc tài liệu, ghi vào chỗ nháp rồi Zero chép ra, qua cùng luật đường dẫn."""

import asyncio
import base64
import hashlib
import json
import re
import shutil
import threading
import time
import unicodedata
from contextvars import ContextVar
from pathlib import Path

import mcp.types as mt

from . import (
    ban_goc,
    cach_ly,
    chu_nha,
    doc_trang,
    doc_vp,
    dong_co,
    gan_harness,
    ghi_chu,
    ghi_vp,
    kho,
    luot,
    mang,
    mcp_zero,
    quyen,
    vong,
    xin_trang,
)
from .hop_cong_cu import ANH, CAT, Hop, _cc, _chu, _gon, thay_doan
from .loi import Loi
from .nguoi import la_quan_ly
from .mang import an_toan, ghi_am, tep

CAM_GHI = {
    "claude.md",
    ".claude",
    ".zero",
    "canh-giu",
    ".git",
    ".gitignore",
    ".gitattributes",
}  # tên ở bất cứ tầng nào trong cong-viec. Ba tên git thì làm bản chụp bỏ sót tệp
VAN_PHONG = {".xlsx", ".xlsm", ".xls", ".docx", ".doc", ".pptx", ".ppt", ".pdf"}
MAC_DINH = ("_skill", "mac-dinh")
CHO_CHAY = 120  # giây cho một lần `run`
_buoc: ContextVar[str] = ContextVar("buoc")  # bước đang chạy. Nhiều công cụ chạy cùng lúc nên không để ở hộp
_da_duyet: ContextVar[bool] = ContextVar("da_duyet", default=False)  # đang chạy đúng thứ người vừa bấm trên thẻ muộn
MOT_LUC = 5  # số trang web mở cùng lúc
_SO = {"type": "integer"}
_VIEC_BANG = {
    "type": "array",
    "description": "Các việc, làm lần lượt.",
    "items": {
        "type": "object",
        "properties": {
            "trang": {"type": "string", "description": "Tên trang tính. Tên chưa có thì tạo trang mới, dòng đầu thành dòng tên cột."},
            "o": {
                "type": "string",
                "description": "Ô bắt đầu ghi, như B12. Trống thì ghi ngay dưới dòng cuối. Chỉ đổi định dạng thì đưa vùng, như A1:F1, và bỏ `dong`.",
            },
            "dong": {
                "type": "array",
                "items": {"type": "array", "items": {}},
                "description": (
                    'Các dòng, mỗi dòng là danh sách ô. Số viết là số, ngày viết 2026-12-24, công thức bắt đầu bằng =, null là để nguyên ô đó, "" là xoá chữ trong ô.'
                ),
            },
            "dinh_dang": {
                "type": "object",
                "description": "Áp cho mọi ô của việc này.",
                "properties": {
                    "dam": {"type": "boolean"},
                    "nghieng": {"type": "boolean"},
                    "nen": {"type": "string", "description": "Màu nền, như FFF2CC."},
                    "mau_chu": {"type": "string"},
                    "so": {"type": "string", "description": "Dạng số của Excel: #,##0 hoặc 0.0% hoặc dd/mm/yyyy."},
                    "can": {"type": "string", "enum": ["trai", "giua", "phai"]},
                    "xuong_dong": {"type": "boolean"},
                },
            },
        },
    },
}

TEP = [
    _cc(
        "read_file",
        "Đọc một tệp: chữ, ảnh, Word, Excel, PowerPoint, PDF, csv, ghi âm, video (chỉ nghe lời nói). Bảng tính thì kể mọi trang, công thức, dòng trùng. Tệp dài đọc từng phần, cuối phần nói còn bao nhiêu.",
        ["path"],
        path="Đường dẫn, tính từ thư mục làm việc.",
        from_line={**_SO, "description": "Đọc từ dòng này."},
        page="Tên trang tính, trống thì xem tổng quát và đọc các trang đang hiện. Với PDF là số trang muốn nhìn, như 3 hay 3-6.",
        calculate={
            "type": "array",
            "items": {"type": "string"},
            "description": 'Công thức Excel để tính ngay trên tệp mà không ghi gì, thay cho cộng nhẩm. Ví dụ: =SUMIFS(E:E,F:F,"Xong"), =SUM(E2:E90)-E17. Trang csv tên là csv.',
        },
    ),
    _cc(
        "list_files", "Tìm tệp theo tên.", ["pattern"], pattern="Mẫu tên như **/*.xlsx.", path="Thư mục bắt đầu, trống là thư mục làm việc."
    ),
    _cc(
        "search_files",
        "Tìm chữ trong các tệp chữ.",
        ["pattern"],
        pattern="Biểu thức chính quy, không phân biệt hoa thường.",
        path="Tệp hoặc thư mục, trống là thư mục làm việc.",
        glob="Chỉ tìm trong tệp có tên khớp mẫu này.",
    ),
]
_DOI_GOC = {
    "type": "array",
    "description": "Các thay đổi, làm lần lượt.",
    "items": {
        "type": "object",
        "required": ["do", "path"],
        "properties": {
            "do": {
                "type": "string",
                "enum": ["replace", "move", "delete"],
                "description": "replace: thay nội dung tệp ở `path` bằng tệp ở `from`. move: đổi tên hay dời sang `new_path`. delete: xoá.",
            },
            "path": {"type": "string", "description": "Tệp hay thư mục đang có."},
            "from": {"type": "string", "description": "Bản sao đã sửa xong, nằm ngoài `_du-lieu/`."},
            "new_path": {"type": "string", "description": "Đường dẫn mới."},
        },
    },
}
GHI = [
    _cc(
        "copy_file",
        "Chép một tệp ra chỗ khác, tệp cũ giữ nguyên. Chỗ đến đã có tệp thì không đè. Cần sửa tài liệu gốc thì chép ra ngoài `_du-lieu/` rồi sửa bản sao.",
        ["path", "new_path"],
        path="Tệp đang có.",
        new_path="Đường dẫn của bản sao.",
    ),
    _cc(
        "change_originals",
        "Đổi nhiều tài liệu gốc trong `_du-lieu/` một lần: thay bản mới, đổi tên, dời, xoá. Người dùng thấy MỘT thẻ kể hết và bấm một lần, nên từ hai tệp gốc trở lên thì gom vào đây, đừng gọi lẻ từng tệp. "
        "Dời được cả tệp ngoài `_du-lieu/` trong cùng lần: cất bản cũ vào `luu-tru/` rồi đưa bản mới vào đúng chỗ đó.",
        ["changes"],
        changes=_DOI_GOC,
    ),
    _cc(
        "move_file",
        "Đổi tên hay dời một tệp, một thư mục. Chỗ đến đã có tệp thì không đè.",
        ["path", "new_path"],
        path="Đường dẫn đang có.",
        new_path="Đường dẫn mới.",
    ),
    _cc(
        "delete_file",
        "Xoá một tệp hay một thư mục. Bản có từ trước câu này thì lấy lại được bằng old_versions.",
        ["path"],
        path="Đường dẫn.",
    ),
    _cc(
        "write_file",
        "Ghi trọn một tệp chữ, đè tệp cũ nếu có.",
        ["path", "content"],
        path="Đường dẫn, tính từ thư mục làm việc.",
        content="Nội dung trọn vẹn.",
    ),
    _cc(
        "edit_file",
        "Thay một đoạn chữ trong tệp chữ.",
        ["path", "old_string", "new_string"],
        path="Đường dẫn.",
        old_string="Đoạn cũ, phải khớp đúng một chỗ.",
        new_string="Đoạn mới.",
        replace_all={"type": "boolean", "description": "Thay mọi chỗ khớp."},
    ),
    _cc(
        "edit_sheet",
        "Tạo hoặc sửa tệp Excel .xlsx: ghi ô, thêm dòng, công thức, trang mới, định dạng cơ bản. Tệp đang có thì chỉ đổi đúng ô được ghi, định dạng, công thức và trang khác giữ nguyên. "
        "Trả về những dòng vừa ghi, đọc lại từ đĩa, kèm kết quả công thức. Tổng, tỷ lệ thì viết công thức, đừng ghi số tính nhẩm. Không xoá, không chèn dòng giữa bảng: cần bỏ dòng thì ghi bảng sạch ra trang mới.",
        ["path", "changes"],
        path="Đường dẫn tệp .xlsx.",
        changes=_VIEC_BANG,
    ),
    _cc(
        "write_doc",
        "Tạo hay viết thêm tệp Word .docx từ markdown: tiêu đề, đậm, nghiêng, gạch đầu dòng, bảng. Trả về nội dung đọc lại từ đĩa.",
        ["path", "content"],
        path="Đường dẫn tệp .docx.",
        content="Nội dung, viết bằng markdown.",
        mode={
            "type": "string",
            "enum": ["moi", "noi_tiep", "thay"],
            "description": "moi: tệp mới. noi_tiep: viết thêm vào cuối tệp đang có, giữ phần cũ. thay: bỏ nội dung cũ, chỉ khi người dùng muốn thế.",
        },
    ),
]
RUN = _cc(
    "run",
    "Chạy một đoạn Python: tính toán, xử lý nhiều tệp, vẽ biểu đồ, làm PDF. Có openpyxl, python-docx, python-pptx, reportlab, matplotlib, pypdf. Không có mạng. Đọc tài liệu qua biến VIEC có sẵn, như open(VIEC / 'ban-hang/_du-lieu/gia.csv'). "
    "Tài liệu chỉ đọc được. Muốn tạo hay sửa tệp thì lưu theo đường dẫn tương đối, như wb.save('_du-an/bao-gia/bao-gia-an-phat.xlsx') sau khi os.makedirs: chạy xong không lỗi thì tệp được chép vào đúng đường dẫn đó trong thư mục làm việc. In kết quả bằng print.",
    ["description", "code"],
    description="Vài chữ tiếng Việt nói đoạn này làm gì, người dùng đọc được: Soạn báo giá cho anh Minh.",
    code="Đoạn Python trọn vẹn.",
)
WEB = _cc(
    "fetch_url",
    "Mở trang web và đọc chữ trên trang. Địa chỉ người dùng đưa, hay có trong kết quả tìm và trang vừa đọc thì mở luôn. Địa chỉ khác thì người dùng phải bấm cho phép: cần nhiều trang thì đưa hết vào `urls` để họ chỉ bấm một lần.",
    [],
    url="Địa chỉ đầy đủ, bắt đầu bằng https://",
    urls={"type": "array", "maxItems": 20, "items": {"type": "string"}, "description": "Nhiều địa chỉ một lúc, thay cho `url`."},
)
SO = [
    _cc(
        "sent_log",
        "Tra sổ: đã gửi, đã tạo gì ở ngoài, kèm nguyên văn máy chủ trả lời. Đây là lệnh `../canh-giu/so`. Hỏi gửi chưa, gửi gì cho ai thì tra ở đây trước khi trả lời.",
        [],
        query="Từ khoá, không cần dấu.",
        talks={"type": "boolean", "description": "true: tra các lần nhờ trước và câu trả lời, thay cho việc đã gửi."},
        full={"type": "boolean", "description": "Đi với talks. true: câu trả lời in nguyên văn."},
    ),
    _cc(
        "old_versions",
        "Các bản cũ của một tệp, kể cả đã xoá, và đưa một bản về chỗ cũ. Đây là lệnh `../canh-giu/lay-lai`.",
        [],
        name="Tên tệp để tìm bản cũ.",
        version="Mã bản muốn đưa về, lấy từ danh sách.",
        path="Đường dẫn đúng như trong danh sách, đi cùng version.",
    ),
    _cc(
        "agent",
        "Giao một phần việc cho một agent phụ và đợi kết quả: đọc nhiều tệp, hay soi lại việc vừa làm bằng con mắt khác. Nó không gửi gì ra ngoài được. Gọi nhiều lần cùng lúc được.",
        ["description", "task"],
        description="Vài chữ tiếng Việt, người dùng đọc được: Soát lại số trong báo giá.",
        task="Lời giao trọn vẹn: mục tiêu, phần việc, cách kiểm, chỗ ghi. Nó không thấy cuộc trò chuyện này.",
    ),
]


def _duong_la(duong: str) -> bool:
    """Đường dẫn mà Windows hiểu khác chữ viết ra: máy khác trên mạng (chỉ hỏi thôi là đã nối tới đó), luồng phụ của tệp, tên thừa dấu chấm hay dấu cách ở cuối."""
    phan = re.split(r"[\\/]", duong)
    return (
        re.match(r"\s*[\\/]{2}", duong) is not None
        or "\0" in duong
        or ":" in duong[2:]
        or bool(re.match(r".:(?![\\/])", duong))
        or any(x not in (".", "..") and x != x.rstrip(". ") for x in phan)
    )


def that(nha: Path, duong: str, ghi: bool = False) -> Path:
    """Đường dẫn thật của một tệp trong thư mục làm việc. Ra ngoài thì chặn, kể cả đi vòng bằng lối tắt. `ghi`: chặn thêm phần mặc định và phần canh."""
    goc = kho.viec(nha)
    if _duong_la(str(duong)):
        raise Loi("Đường dẫn này không hợp lệ.")
    if not goc.is_dir():  # người dùng vừa đổi tên hay dời thư mục giữa lượt: ghi tiếp là dựng lại một thư mục gần trống ở chỗ cũ
        raise Loi(
            "Thư mục tài liệu vừa bị dời đi hoặc đổi tên.", "Dừng ở đây, bảo người dùng nhắn lại câu này. Zero sẽ tìm theo chỗ mới.", 409
        )
    p = kho.that(goc / duong)
    if not p.exists():  # tên tệp từ máy Mac tách dấu ra khỏi chữ
        p = next((q for kieu in ("NFC", "NFD") if (q := kho.that(goc / unicodedata.normalize(kieu, str(duong)))).exists()), p)
    if not p.is_relative_to(goc):
        raise Loi(
            "Tệp này nằm ngoài thư mục làm việc nên không mở được.", "Người dùng thả tệp vào chat hay vào thư mục trợ lý thì đọc được."
        )
    if ghi:
        phan = [x.rstrip(". ").lower() for x in p.relative_to(goc).parts]
        if not phan or CAM_GHI & set(phan) or tuple(phan[:2]) in (MAC_DINH, MAC_DINH[:1]):
            raise Loi("Đây là phần mặc định, không sửa được.", "Ghi điều đó vào QUY-DINH.md hay _skill/rieng/ rồi nói đã ghi ở đâu.")
        if p.is_file() and p.stat().st_nlink > 1:
            raise Loi("Tệp này là một lối vào khác của tệp ở nơi khác nên không ghi được.", "Chép ra tệp mới rồi ghi.")
    return p


def la_quy_dinh(p: Path) -> bool:
    return p.name.upper() == "QUY-DINH.MD"


def _cac_quy_dinh(p: Path) -> list[Path]:
    """Chính tệp này, hay các tệp trong thư mục này, là quy định."""
    return [x for x in ([p] if p.is_file() else p.rglob("*")) if la_quy_dinh(x) and x.is_file()]


# Công cụ gốc nói với model bằng tên của nó, ở đây tên khác
CHO_BUOC = 1.0  # giây đợi Claude Code báo bước nó vừa gọi
_DOI_TEN = {
    "doc_tep": "read_file",
    "ghi_bang": "edit_sheet",
    "ghi_van_ban": "write_doc",
    "Glob": "list_files",
    "`Read`": "read_file",
    "dùng Read": "dùng read_file",
    "dùng Write": "dùng write_file",
    "offset": "from_line",
    "trang=": "page=",
    "tu_dong": "from_line",
    "che_do": "mode",
}


def _dau(noi_dung: bytes | None) -> str:
    return hashlib.sha256(noi_dung or b"").hexdigest()[:16]


def _doi_ten(chu: str) -> str:
    for cu, moi in _DOI_TEN.items():
        chu = chu.replace(cu, moi)
    return chu


class HopNha(Hop):
    def __init__(self, yc: "dong_co.YeuCau", phat):
        super().__init__(yc, phat)
        self.nha = self.l.nha
        self.cwd = kho.viec(self.nha)
        self.canh = chu_nha.cua(self.nha)
        self.da_nhan: set[str] = set()

    async def __aenter__(self) -> "HopNha":
        self.chi_doc = quyen.muc(self.l) == "doc"
        ds = [*TEP, WEB, *SO] + ([] if self.chi_doc else GHI) + ([RUN] if cach_ly.co() and not self.chi_doc else [])
        if self.l.cha:
            ds = [t for t in ds if t.name != "agent"]
        cua_zero = {
            t.name: t for t in mcp_zero.cong_cu(self.l) if t.name != "sent_log" and (self.claude or t.name != "hoi_quyen")
        }  # sổ thì hộp này có bản đủ hơn
        self.cong_cu = {**{t.name: t for t in ds}, **cua_zero}
        self.cua_zero = cua_zero.keys()
        if not self.claude:
            await self._mo_ung_dung()
        return self._mo_cua()

    def _dang_cho(self, ten: str) -> str:
        """Bước Claude Code đã báo mà chưa lời gọi nào nhận."""
        return next(
            (m for m, b in self.l.buoc.items() if b["trang_thai"] == "dang" and b["ten"] == self._ten_buoc(ten) and m not in self.da_nhan),
            "",
        )

    def _ma_buoc(self, ten: str) -> str:
        """Claude Code tự báo bước nó sắp chạy, lấy đúng mã đó để thẻ gắn vào đúng bước."""
        if self.claude and (ma := self._dang_cho(ten)):
            self.da_nhan.add(ma)
            return ma
        return super()._ma_buoc(ten)

    def _ten_buoc(self, ten: str) -> str:
        return ten if ten in self.app else "mcp__zero__" + ten

    async def goi(self, ten: str, a: dict) -> tuple[list, bool]:
        if ten == "hoi_quyen":
            return await mcp_zero.goi(self.l, ten, a)
        ten = ten if ten in self.cong_cu else ten.removeprefix("mcp__zero__")
        if self.claude and self.l.goc.viec and self._ten_buoc(ten) not in quyen.BUOC_AN:
            han = time.monotonic() + CHO_BUOC
            while not self._dang_cho(ten) and time.monotonic() < han:
                await asyncio.sleep(0.01)  # lời gọi đi đường mạng, lời báo đi đường ống: máy bận thì lời gọi có khi tới trước
        return await super().goi(ten, a)

    async def _lam(self, ten: str, a: dict, ma: str) -> tuple[list, bool]:
        _buoc.set(ma)
        duyet = luot.dung_the(self.l, "mcp__zero__" + ten, ma) if ten in ("write_file", "fetch_url", "change_originals") else None
        _da_duyet.set(duyet is not None)
        a = a if duyet is None else duyet
        khuon = self.cong_cu[ten].inputSchema
        if thieu := [k for k in khuon.get("required") or [] if k not in a]:
            raise Loi(f"Thiếu tham số {', '.join(thieu)}. Khuôn đúng: {json.dumps(khuon, ensure_ascii=False)}")
        if ten in self.app:
            ly_do, a = await quyen.xin_cua(self.l, ten, a, ma)
            return ([_chu(ly_do)], True) if ly_do else await self._goi_app(ten, a)
        if ten in ("canh_trang", "dat_viec", "sua_viec"):  # việc hẹn giờ mang theo địa chỉ, lúc chạy thì không còn ai để hỏi
            for url in dict.fromkeys(re.findall(r"https?://[^\s\"'<>\\]+", json.dumps(a, ensure_ascii=False))):
                await self._hoi_dia_chi([url], ca_trang=False)
        if ten in self.cua_zero:
            return await mcp_zero.goi(self.l, ten, a)
        ham = getattr(self, "_" + ten)
        try:
            kq = await ham(a) if asyncio.iscoroutinefunction(ham) else await asyncio.to_thread(ham, a)
        except PermissionError as e:
            raise Loi(
                f"Không ghi hay đọc được {Path(e.filename or '').name or 'tệp này'}: đang mở ở chương trình khác.",
                "Bảo người dùng đóng tệp đó rồi thử lại, hoặc lưu tên khác.",
            ) from None
        except UnicodeDecodeError:
            raise Loi("Tệp này không phải chữ UTF-8 nên không sửa từng đoạn được.", "Đọc bằng read_file rồi ghi lại trọn tệp.") from None
        except Loi as e:
            raise Loi(_doi_ten(e.loi), _doi_ten(e.cach_sua or "")) from None
        if ten in ("read_file", "search_files", "list_files", "run", "sent_log"):
            self.l.goc.da_doc.append(kq if isinstance(kq, str) else "\n".join(k.text for k in kq if isinstance(k, mt.TextContent)))
        return kq if isinstance(kq, list) else [_chu(kq)], False

    # ---------- đọc ----------
    def _ket_qua_dai(self, duong: str) -> Path | None:
        """Bản đủ của kết quả dài mà chính lượt này vừa nhận, nằm ngoài thư mục làm việc. Xem `vong.rut_gon`."""
        p = Path(duong)
        return p if p.is_file() and p.parent == vong.cho_kq(self.l.bo_nao) and p.name.startswith(f"{self.l.ma}-") else None

    def _read_file(self, a: dict) -> list | str:
        if p := self._ket_qua_dai(a["path"]):
            return self._read({"file_path": p, "offset": a.get("from_line")})
        p = that(self.nha, a["path"])
        if not p.is_file():  # tệp gửi ở câu cũ có thể đã dời: câu đó còn ghi đường dẫn cũ
            p = that(self.nha, luot.ten_nay(self.l.bo_nao, a["path"]))
        if not p.is_file():
            raise Loi(f"Không có tệp {a['path']}.", "Dùng list_files để xem tên đúng.")
        duoi, goc = p.suffix.lower(), kho.viec(self.nha)
        if duoi in ANH:
            return self._read({"file_path": p})
        if ghi_am.la_ghi_am(p.name):
            return ghi_am.doc(self.l, p)
        if duoi == ".pdf" and a.get("page"):
            return [
                k
                for chu, anh in doc_vp.nhin_pdf(p, str(a["page"]))
                for k in (_chu(chu), mt.ImageContent(type="image", data=base64.b64encode(anh).decode(), mimeType="image/jpeg"))
            ]
        if duoi in doc_vp.BANG | doc_vp.VAN_BAN | {".pdf"}:
            return _doi_ten(doc_vp.doc(goc, p, a.get("page") or "", int(a.get("from_line") or 1), a.get("calculate")))
        return self._read({"file_path": p, "offset": a.get("from_line")})

    def _khop(self, tu: str, mau: str) -> list[Path]:
        goc = that(self.nha, tu or ".")
        if ".." in Path(mau).parts or Path(mau).is_absolute():
            raise Loi("Mẫu tên chỉ tìm trong thư mục làm việc.")
        return [t for t in super()._khop(str(goc), mau) if kho.that(t).is_relative_to(self.cwd)]

    def _list_files(self, a: dict) -> list:
        return self._glob({"path": a.get("path") or ".", "pattern": a["pattern"]})

    def _search_files(self, a: dict) -> list:
        if re.search(r"\)\s*[+*{]", a["pattern"]):  # như (a+)+$: một dòng dài là đứng cả Zero
            raise Loi("Mẫu tìm này quá nặng.", "Bỏ dấu lặp đứng sau dấu ngoặc.")
        return self._grep(
            {
                "path": self._ket_qua_dai(a.get("path") or "") or that(self.nha, a.get("path") or "."),
                "pattern": a["pattern"],
                "glob": a.get("glob"),
            }
        )

    # ---------- ghi ----------
    async def _duoc_sua_quy_dinh(self, p: Path, moi: str) -> None:
        """Lớp canh xem bản mới của quy định này có nới điều đang giữ chặt không, có thì người bấm. Không được thì ném lỗi."""
        if not la_quan_ly(
            self.l.bo_nao, self.l.goc.nguoi
        ):  # ai cũng dặn được thì một nhân viên đổi được cách làm với mọi người, kể cả ai là người trong nhà
            raise Loi(
                f"CHƯA sửa: {self.l.goc.nguoi['ten']} không phải Chủ hay Quản lý nên không đổi được quy định dùng chung.",
                "Câu này cứ làm theo lời họ nếu không trái quy định. Muốn thành quy định thì họ nhắn Chủ hay Quản lý.",
            )
        if _da_duyet.get():
            return
        q = await asyncio.to_thread(self.canh.sua_quy_dinh, gan_harness.phien(self.l), "Write", {"file_path": str(p), "content": moi})
        if q.kieu == "hoi":
            cho, ly_do = await luot.hien_the(
                self.l,
                "Đổi quy định đang giữ chặt",
                "mcp__zero__write_file",
                {"path": p.relative_to(self.cwd).as_posix(), "content": moi, "truoc": _dau(p.read_bytes() if p.is_file() else None)},
                _buoc.get(),
                can_cu=q.ly,
            )
        else:
            cho, ly_do = q.kieu == "cho", f"CHƯA sửa: {q.ly}."
        if not cho:
            raise Loi(ly_do)

    async def _ghi_chu(self, a: dict, moi_tu) -> str:
        """`moi_tu(chữ cũ)` ra chữ mới. Tính một lần: bản lớp canh xét đúng là bản được ghi."""
        p = that(self.nha, a["path"], ghi=True)
        if p.suffix.lower() in VAN_PHONG:
            raise Loi("Tệp Office, PDF không ghi bằng chữ thường được.", "Dùng edit_sheet, write_doc, hay run.")
        cu = p.read_bytes() if p.is_file() else None
        if a.pop("truoc", dau := _dau(cu)) != dau:
            _da_duyet.set(False)  # tệp đã đổi từ lúc thẻ hiện: điều người bấm duyệt không còn đúng, xét lại
        moi = moi_tu(cu).lstrip("\ufeff")
        if la_quy_dinh(p):
            await self._duoc_sua_quy_dinh(p, moi)
        if self._phai_hoi(p):
            await self._doi_goc([self._dong_thay(p, moi.encode())])
            return f"Người dùng đã đồng ý. Đã ghi {a['path']}, {len(moi)} chữ."
        await asyncio.to_thread(mang.truoc_buoc, self.l, "Write", {"file_path": str(p)})
        with ghi_chu.khoa_ghi[self.l.bo_nao]:
            if (p.read_bytes() if p.is_file() else None) != cu:
                raise Loi(f"{a['path']} vừa đổi ở nơi khác.", "Đọc lại rồi sửa.")
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(moi, "utf-8", newline="")
        self._nho_goc_moi(p, cu is None)
        return f"Đã ghi {a['path']}, {len(moi)} chữ."

    async def _write_file(self, a: dict) -> str:
        return await self._ghi_chu(a, lambda _: a["content"])

    async def _edit_file(self, a: dict) -> str:
        def moi(cu: bytes | None) -> str:
            if cu is None:
                raise Loi(f"Không có tệp {a['path']}.", "Dùng list_files để xem tên đúng.")
            return thay_doan(cu.decode("utf-8"), a["old_string"], a["new_string"], bool(a.get("replace_all")))[0]

        return await self._ghi_chu(a, moi)

    async def _move_file(self, a: dict) -> str:
        tu, den = that(self.nha, a["path"], ghi=True), that(self.nha, a["new_path"], ghi=True)
        self._giu_quy_dinh_goc(tu)
        if not tu.exists():
            raise Loi(f"Không có {a['path']}.", "Dùng list_files để xem tên đúng.")
        if den.exists():
            raise Loi(f"Đã có {a['new_path']}.", "Chọn tên khác, hay xoá tệp đó trước nếu người dùng muốn thế.")
        if la_quy_dinh(tu):  # dời đi là bỏ nó ở chỗ cũ
            await self._duoc_sua_quy_dinh(tu, "")
        if la_quy_dinh(den):
            await self._duoc_sua_quy_dinh(den, tu.read_text("utf-8-sig"))
        if self._phai_hoi(tu):
            await self._doi_goc([self._dong("doi", tu, den)])
        else:
            await asyncio.to_thread(tep.zero_doi_cho, self.l, tu, den)
        return f"Đã dời {a['path']} sang {a['new_path']}."

    def _giu_quy_dinh_goc(self, p: Path) -> None:
        if la_quy_dinh(p) and p.parent == self.cwd:
            raise Loi("Quy định chung thì không xoá hay dời được.", "Sửa nội dung bằng edit_file.")

    async def _delete_file(self, a: dict) -> str:
        p = that(self.nha, a["path"], ghi=True)
        self._giu_quy_dinh_goc(p)
        if not p.exists():
            raise Loi(f"Không có {a['path']}.", "Dùng list_files để xem tên đúng.")
        for q in _cac_quy_dinh(p):
            await self._duoc_sua_quy_dinh(q, "")
        if self._phai_hoi(p):
            await self._doi_goc([self._dong("xoa", p)])
        else:
            await asyncio.to_thread(tep.zero_xoa, self.l, p)
        return f"Đã xoá {a['path']}."

    def _copy_file(self, a: dict) -> str:
        tu, den = that(self.nha, a["path"]), that(self.nha, a["new_path"], ghi=True)
        if not tu.is_file():
            raise Loi(f"Không có tệp {a['path']}.", "Dùng list_files để xem tên đúng.")
        if den.exists():
            raise Loi(f"Đã có {a['new_path']}.", "Chọn tên khác.")
        if la_quy_dinh(den):
            raise Loi("Quy định thì ghi bằng write_file.")
        den.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(tu, den)
        tep.zero_da_tao(self.l, den)
        return f"Đã chép {a['path']} ra {a['new_path']}."

    async def _van_phong(self, a: dict, ham) -> str:
        p = that(self.nha, a["path"], ghi=True)
        if self._phai_hoi(p):  # làm trên bản sao, người đồng ý mới chép về
            nhap = ban_goc.cho_soan(self.l.bo_nao) / p.name
            await asyncio.to_thread(shutil.copyfile, p, nhap)
            d = self._dong("thay", p, ban=nhap)
            chu = _doi_ten(await asyncio.to_thread(ham, nhap.parent, nhap))
            await self._doi_goc([{**d, "sau": ban_goc.dau(nhap)}])
            if ghi := ghi_vp.vua_ghi.pop(str(nhap), None):
                ghi_vp.vua_ghi[str(p)] = p.stat().st_mtime_ns, ghi[1]
            return "Người dùng đã đồng ý. " + chu

        def lam() -> str:
            moi = not p.exists()
            mang.truoc_buoc(self.l, "ghi_bang", {"tep": str(p)})
            with ghi_chu.khoa_ghi[self.l.bo_nao]:
                p.parent.mkdir(parents=True, exist_ok=True)
                chu = _doi_ten(ham(self.cwd, p))
            self._nho_goc_moi(p, moi)
            return chu

        return await asyncio.to_thread(lam)

    async def _edit_sheet(self, a: dict) -> str:
        return await self._van_phong(a, lambda goc, p: ghi_vp.ghi_bang(goc, p, a["changes"]))

    async def _write_doc(self, a: dict) -> str:
        return await self._van_phong(a, lambda goc, p: ghi_vp.ghi_van_ban(goc, p, a["content"], a.get("mode") or "moi"))

    # ---------- tài liệu gốc, xem ban_goc.py ----------
    def _phai_hoi(self, p: Path) -> bool:
        """Đụng vào `p` là đổi tài liệu gốc của người dùng. Tệp do chính lượt này làm ra và chưa ai sửa thì chưa phải của họ."""
        moi = self.l.goc.goc_moi
        return an_toan.hoi_goc(self.l.bo_nao) and any(
            str(t) not in moi or moi[str(t)] != ban_goc.dau(t) for t in ban_goc.cac_goc(self.cwd, p)
        )

    def _nho_goc_moi(self, p: Path, moi: bool) -> None:
        so = self.l.goc.goc_moi
        if ban_goc.la_goc(self.cwd, p) and (moi or str(p) in so):
            so[str(p)] = ban_goc.dau(p)

    def _dong(self, lam: str, p: Path, den: Path | None = None, ban: Path | None = None) -> dict:
        return {
            "lam": lam,
            "tep": p.relative_to(self.cwd).as_posix(),
            "den": den.relative_to(self.cwd).as_posix() if den else "",
            "ban": str(ban or ""),
            "truoc": ban_goc.dau(p),
            "sau": ban_goc.dau(ban) if ban else "",
        }

    def _dong_thay(self, p: Path, tho: bytes) -> dict:
        ban = ban_goc.cho_soan(self.l.bo_nao) / p.name
        ban.write_bytes(tho)
        return self._dong("thay", p, ban=ban)

    async def _doi_goc(self, ds: list[dict]) -> None:
        """Hỏi người bằng một thẻ rồi làm mọi dòng. Không được bấm thì ném lỗi, chưa dòng nào chạy."""
        await asyncio.to_thread(ban_goc.soat, self.cwd, ds)
        nhan, ke, can_cu = await asyncio.to_thread(
            ban_goc.loi_the, self.cwd, ds, self.l.goc.hoi["chu"] if self.l.goc.hoi and not self.l.goc.lan else ""
        )
        cho, ly_do = await luot.hien_the(self.l, nhan, luot.THE_DOI_GOC, {"changes": ds, **ke}, _buoc.get(), can_cu=can_cu, an=("changes",))
        if not cho:
            raise Loi(ly_do)
        await asyncio.to_thread(self._lam_doi_goc, ds)

    def _lam_doi_goc(self, ds: list[dict]) -> None:
        ban_goc.soat(self.cwd, ds)
        xong = []
        for d in ds:
            p = that(self.nha, d["tep"], ghi=True)
            try:
                if d["lam"] == "doi":
                    tep.zero_doi_cho(self.l, p, that(self.nha, d["den"], ghi=True))
                elif d["lam"] == "xoa":
                    tep.zero_xoa(self.l, p)
                else:
                    mang.truoc_buoc(self.l, "Write", {"file_path": str(p)})
                    with ghi_chu.khoa_ghi[self.l.bo_nao]:
                        ghi_vp.thay_tep(p, Path(d["ban"]).read_bytes())
            except (PermissionError, Loi) as e:
                ly = "đang mở ở chương trình khác" if isinstance(e, PermissionError) else e.loi
                raise Loi(
                    f"CHƯA đổi {d['tep']}: {ly}",
                    f"Đã làm xong trước đó: {', '.join(xong) or 'chưa tệp nào'}. Nói rõ phần nào xong, phần nào chưa.",
                ) from None
            xong.append(d["tep"])

    async def _change_originals(self, a: dict) -> str:
        if _da_duyet.get():
            await asyncio.to_thread(self._lam_doi_goc, a["changes"])
            return f"Đã đổi {len(a['changes'])} mục đúng như trên thẻ."
        ds = []
        for c in a["changes"]:
            if (
                c.get("do") not in ("replace", "move", "delete")
                or c["do"] == "replace"
                and not c.get("from")
                or c["do"] == "move"
                and not c.get("new_path")
            ):
                raise Loi("Mỗi thay đổi cần `do` và `path`; replace thì thêm `from`, move thì thêm `new_path`.")
            p = that(self.nha, c["path"], ghi=True)
            truoc_do = next((d for d in ds if d["den"] == p.relative_to(self.cwd).as_posix()), None)
            if not p.exists() and not truoc_do:
                raise Loi(f"Không có {c['path']}.", "Dùng list_files để xem tên đúng.")
            if _cac_quy_dinh(p):
                raise Loi("Trong đó có quy định.", "Quy định thì sửa bằng edit_file, hay gọi riêng move_file, delete_file.")
            if c["do"] == "replace":
                tu = that(self.nha, c["from"])
                if not tu.is_file() or not p.is_file():
                    raise Loi(f"Không có tệp {c['from'] if p.is_file() else c['path']}.", "Dùng list_files để xem tên đúng.")
                ds.append(self._dong_thay(p, tu.read_bytes()))
            else:
                den = that(self.nha, c["new_path"], ghi=True) if c["do"] == "move" else None
                if den and la_quy_dinh(den):
                    raise Loi("Quy định thì ghi bằng write_file.")
                ds.append(self._dong("doi" if den else "xoa", p, den))
        if not ds:
            raise Loi("Chưa có thay đổi nào.")
        if any(self._phai_hoi(self.cwd / d["tep"]) for d in ds):
            await self._doi_goc(ds)
        else:
            await asyncio.to_thread(self._lam_doi_goc, ds)
        return f"Đã đổi {len(ds)} mục."

    async def _run(self, a: dict) -> str:
        dung, goc = threading.Event(), []

        def lam() -> str:  # trọn trong một luồng: người bấm Dừng thì luồng này tự dọn chỗ nháp của nó
            nhap = kho.goc / "tam" / f"cach-ly-{kho.ma_moi()}"
            nhap.mkdir(parents=True)
            try:
                ra, ma = cach_ly.chay(self.cwd, nhap, a["code"], CHO_CHAY, dung.is_set)
                return _gon(ra) + (f"\n(mã thoát {ma}, chưa tệp nào được lưu)" if ma else self._chep_ra(nhap, goc))
            finally:
                shutil.rmtree(nhap, ignore_errors=True)

        try:
            chu = (await asyncio.to_thread(lam)).strip()
        finally:
            dung.set()
        if goc:
            cac = ", ".join(d["tep"] for d in goc)
            try:
                await self._doi_goc(goc)
                chu += f"\nNgười dùng đã đồng ý, đã đè lên: {cac}"
            except Loi as e:
                chu += f"\nCHƯA lưu: {cac}. {e.loi}"
        return chu.strip() or "(xong, không in gì)"

    def _chep_ra(self, nhap: Path, goc: list[dict]) -> str:
        """Đưa các tệp đoạn mã vừa làm ra vào thư mục làm việc, từng tệp qua `that`. Chép chứ không dời: tệp dời thì mang theo quyền ghi của vùng cách ly. Tệp nào đè lên tài liệu gốc thì để vào `goc`, đợi người bấm."""
        xong, hong = [], []
        for p in sorted(x for x in nhap.rglob("*") if x.is_file() and x.relative_to(nhap).parts[0] != ".tam"):
            ten = p.relative_to(nhap).as_posix()
            try:
                if not p.resolve().is_relative_to(nhap.resolve()):
                    raise Loi("Lối tắt không được chép.")
                den = that(self.nha, ten, ghi=True)
                if la_quy_dinh(den):
                    raise Loi("Quy định thì sửa bằng edit_file.")
                if self._phai_hoi(den):
                    goc.append(self._dong_thay(den, p.read_bytes()))
                    continue
                mang.truoc_buoc(self.l, "Write", {"file_path": str(den)})
                moi = not den.exists()
                den.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(p, den)
                self._nho_goc_moi(den, moi)
                if moi:
                    tep.zero_da_tao(self.l, den)
                xong.append(ten)
            except PermissionError:
                hong.append(f"{ten}: đang mở ở chương trình khác")
            except Loi as e:
                hong.append(f"{ten}: {e.loi}")
            except OSError as e:
                hong.append(f"{ten}: {e.strerror or e}")
        return "".join(
            f"\n{nhan}: {', '.join(ds[:40])}{f' và {len(ds) - 40} tệp nữa' if len(ds) > 40 else ''}"
            for nhan, ds in (("Đã lưu", xong), ("CHƯA lưu", hong))
            if ds
        )

    # ---------- web, sổ, agent phụ ----------
    async def _hoi_dia_chi(self, cac_url: list[str], ca_trang: bool = True) -> None:
        """Mở một trang là gửi nguyên địa chỉ của nó đi. Địa chỉ người đưa, web hay ứng dụng trả về, nơi người đã cho đọc trong cuộc này thì mở luôn, địa chỉ khác thì người bấm. `ca_trang`: không cho cả trang được, vì việc hẹn giờ chạy ngoài cuộc này."""
        if _da_duyet.get():
            return
        l = self.l.goc
        can = [
            u
            for u in cac_url
            if not self._da_thay(u) and not (ca_trang and xin_trang.da_cho(l.bo_nao, l.hoi_thoai, u) and not self._mang_du_lieu(u))
        ]
        if can and not (kq := await xin_trang.xin(self.l, can, _buoc.get(), self._mang_du_lieu, ca_trang))[0]:
            raise Loi(kq[1])

    def _mang_du_lieu(self, url: str) -> bool:
        return xin_trang.kem_du_lieu(url, self._du_da_doc(), "\n".join(self._loi_nguoi()))

    def _du_da_doc(self) -> str:
        """Chữ của người dùng mà cuộc này đã đọc: mọi kết quả bước, trừ kết quả của web."""
        l, ra = self.l, []
        web = lambda ten: ten.rsplit("__", 1)[-1] in ("WebSearch", "fetch_url")  # noqa: E731
        for h in kho.doc(l.bo_nao, "SELECT cac_buoc FROM tin WHERE hoi_thoai=? AND vai='zero' ORDER BY so DESC LIMIT 20", l.goc.hoi_thoai):
            ra += [str(b.get("ket_qua") or "") for b in json.loads(h["cac_buoc"]) if not web(b["ten"])]
        while l:
            ra += [l.du.get(m) or str(b.get("ket_qua") or "") for m, b in l.buoc.items() if not web(b["ten"])]
            l = l.cha
        return "\n".join([*ra, *self.l.goc.da_doc])

    async def _fetch_url(self, a: dict) -> str:
        cac = list(dict.fromkeys(u.strip() for u in (a.get("urls") or [a.get("url") or ""])))[:20]
        if not all(cac):
            raise Loi("Thiếu địa chỉ.", "Đưa `url`, hay `urls` khi cần nhiều trang.")
        await self._hoi_dia_chi(cac)
        lan = asyncio.Semaphore(MOT_LUC)

        async def mot(url: str) -> str:
            async with lan:
                return await self._mo_trang(url)

        if len(cac) == 1:
            return _gon(await mot(cac[0])) or "Trang này không có chữ nào đọc được."
        kq = await asyncio.gather(*map(mot, cac), return_exceptions=True)
        for e in kq:
            if isinstance(e, BaseException) and not isinstance(e, Loi):
                raise e
        moi_trang = CAT // len(cac)
        return "\n\n".join(
            f"## {u}\n"
            + (
                f"Không mở được: {x.loi}"
                if isinstance(x, Loi)
                else x
                if len(x) <= moi_trang
                else x[:moi_trang] + "\n… (còn nữa, mở riêng địa chỉ này để đọc trọn)"
            )
            for u, x in zip(cac, kq)
        )

    async def _mo_trang(self, url: str) -> str:
        """Địa chỉ được mở nhờ người cho cả trang thì chỉ đi theo chuyển hướng trong đúng nơi đó, ra ngoài thì hỏi lại."""
        l = self.l.goc
        for _ in range(5):
            if self._da_thay(url) or not xin_trang.da_cho(l.bo_nao, l.hoi_thoai, url):
                html = await doc_trang.tai(url)
                break
            try:
                html = await doc_trang.tai(url, trong=lambda u, n=xin_trang.noi(url): xin_trang.noi(u) == n)
                break
            except doc_trang.SangNoiKhac as e:
                _da_duyet.set(False)  # người chưa thấy địa chỉ này trên thẻ nào
                url = e.url
                await self._hoi_dia_chi([url])
        else:
            raise Loi("Trang này chuyển hướng lòng vòng nên Zero không mở được.", "Chọn trang khác có cùng thông tin.")
        chu = "\n".join(doc_trang.cac_dong(html))
        await asyncio.to_thread(self.canh.vua_doc, gan_harness.phien(self.l), chu)
        return chu

    def _da_thay(self, url: str) -> bool:
        """Chỉ tính lời người dùng, và kết quả của web, ứng dụng. Tệp thì không: model tự ghi địa chỉ vào tệp rồi đọc lại là lọt. Bước nào nhận chính địa chỉ đó thì kết quả của nó cũng không tính, vì có khi chỉ nhắc lại."""
        cu, l = self._loi_nguoi(), self.l
        while l:
            cu += [
                l.du.get(m) or ""
                for m, b in l.buoc.items()
                if b["trang_thai"] == "xong"
                and url.rstrip("/") not in json.dumps(b["tham_so"], ensure_ascii=False)
                and (
                    b["ten"].rsplit("__", 1)[-1] in ("WebSearch", "fetch_url")
                    or b["ten"].startswith("mcp__")
                    and not b["ten"].startswith("mcp__zero__")
                )
            ]
            l = l.cha
        return bool(url) and any(url.rstrip("/") in c for c in cu)

    def _loi_nguoi(self) -> list[str]:
        g = self.l.goc
        return [h["chu"] for h in kho.doc(g.bo_nao, "SELECT chu FROM tin WHERE hoi_thoai=? AND vai='nguoi'", g.hoi_thoai)] + [
            g.hoi["chu"] if g.hoi else ""
        ]

    def _sent_log(self, a: dict) -> str:
        return self.canh.xem_so(a.get("query") or "", chuyen=bool(a.get("talks")), day_du=bool(a.get("full")))

    async def _old_versions(self, a: dict) -> str:
        if not a.get("version"):
            return await asyncio.to_thread(self.canh.lay_lai, a.get("name") or "")
        if self.chi_doc:
            raise Loi("Lượt này chỉ được đọc.")
        p = that(self.nha, a.get("path") or "", ghi=True)
        if not re.fullmatch(r"[0-9a-f]{4,40}(~1)?", a["version"]):
            raise Loi("Mã bản không đúng.", "Lấy mã ở đầu dòng trong danh sách bản cũ.")
        hoi = p.is_file() and self._phai_hoi(p)
        if hoi or la_quy_dinh(p):
            cu = await asyncio.to_thread(
                self.canh.doc_ban,
                "git-" + a["version"].removesuffix("~1"),
                [p.relative_to(self.cwd).as_posix()],
                a["version"].endswith("~1"),
            )
            if cu is None:
                raise Loi("Không có bản này.", "Lấy mã ở đầu dòng trong danh sách bản cũ.")
            if hoi:
                await self._doi_goc([self._dong_thay(p, cu)])
                return f"Người dùng đã đồng ý. {a['path']} đã về đúng bản {a['version']}."
            return f"Nội dung bản cũ của {a['path']} dưới đây, CHƯA đưa về. Muốn lấy lại dòng nào thì ghi dòng đó bằng edit_file, máy sẽ hỏi người dùng khi cần.\n\n{cu.decode('utf-8-sig', 'replace')}"
        return await asyncio.to_thread(self.canh.lay_lai, a["version"], p.relative_to(self.cwd).as_posix())

    async def _agent(self, a: dict) -> str:
        tin = await luot.giao(self.l, a["task"])
        return tin["chu"] if tin["trang_thai"] == "xong" else f"Agent phụ chưa làm xong: {tin.get('loi') or 'bị dừng'}\n{tin['chu']}"
