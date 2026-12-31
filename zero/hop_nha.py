"""Hộp công cụ khi trả lời trong thư mục trợ lý. Mọi model dùng chung hộp này, không dùng công cụ sẵn có của hãng: một luật đường dẫn, một cổng gửi.

Tệp: chỉ trong `cong-viec/`, trừ phần mặc định thì chỉ đọc. Sửa quy định thì lớp canh quyết có phải hỏi người không. `run` chạy Python trong vùng cách ly (`cach_ly.py`): chỉ đọc tài liệu, ghi vào chỗ nháp rồi Zero chép ra, qua cùng luật đường dẫn."""
import asyncio
import base64
import hashlib
import json
import re
import shutil
import threading
import unicodedata
from contextvars import ContextVar
from pathlib import Path

import mcp.types as mt

from . import cach_ly, chu_nha, doc_trang, doc_vp, dong_co, gan_harness, ghi_chu, ghi_vp, kho, luot, mang, mcp_zero, quyen, vong
from .hop_cong_cu import ANH, Hop, _cc, _chu, _gon, thay_doan
from .loi import Loi
from .nguoi import la_quan_ly
from .mang import ghi_am, tep

CAM_GHI = {"claude.md", ".claude", ".zero", "canh-giu", ".git", ".gitignore", ".gitattributes"}  # tên ở bất cứ tầng nào trong cong-viec. Ba tên git thì làm bản chụp bỏ sót tệp
VAN_PHONG = {".xlsx", ".xlsm", ".xls", ".docx", ".doc", ".pptx", ".ppt", ".pdf"}
MAC_DINH = ("_skill", "mac-dinh")
CHO_CHAY = 120  # giây cho một lần `run`
_buoc: ContextVar[str] = ContextVar("buoc")  # bước đang chạy. Nhiều công cụ chạy cùng lúc nên không để ở hộp
_da_duyet: ContextVar[bool] = ContextVar("da_duyet", default=False)  # đang chạy đúng thứ người vừa bấm trên thẻ muộn
_SO = {"type": "integer"}
_VIEC_BANG = {"type": "array", "description": "Các việc, làm lần lượt.", "items": {"type": "object", "properties": {
    "trang": {"type": "string", "description": "Tên trang tính. Tên chưa có thì tạo trang mới, dòng đầu thành dòng tên cột."},
    "o": {"type": "string", "description": "Ô bắt đầu ghi, như B12. Trống thì ghi ngay dưới dòng cuối. Chỉ đổi định dạng thì đưa vùng, như A1:F1, và bỏ `dong`."},
    "dong": {"type": "array", "items": {"type": "array", "items": {}}, "description": (
        "Các dòng, mỗi dòng là danh sách ô. Số viết là số, ngày viết 2026-12-24, công thức bắt đầu bằng =, null là để nguyên ô đó, \"\" là xoá chữ trong ô.")},
    "dinh_dang": {"type": "object", "description": "Áp cho mọi ô của việc này.", "properties": {
        "dam": {"type": "boolean"}, "nghieng": {"type": "boolean"}, "nen": {"type": "string", "description": "Màu nền, như FFF2CC."}, "mau_chu": {"type": "string"},
        "so": {"type": "string", "description": "Dạng số của Excel: #,##0 hoặc 0.0% hoặc dd/mm/yyyy."}, "can": {"type": "string", "enum": ["trai", "giua", "phai"]}, "xuong_dong": {"type": "boolean"}}}}}}

TEP = [
    _cc("read_file", "Đọc một tệp: chữ, ảnh, Word, Excel, PowerPoint, PDF, csv, ghi âm, video (chỉ nghe lời nói). Bảng tính thì kể mọi trang, công thức, dòng trùng. Tệp dài đọc từng phần, cuối phần nói còn bao nhiêu.", ["path"], path="Đường dẫn, tính từ thư mục làm việc.",
        from_line={**_SO, "description": "Đọc từ dòng này."}, page="Tên trang tính, trống thì xem tổng quát và đọc các trang đang hiện. Với PDF là số trang muốn nhìn, như 3 hay 3-6.",
        calculate={"type": "array", "items": {"type": "string"}, "description": "Công thức Excel để tính ngay trên tệp mà không ghi gì, thay cho cộng nhẩm. Ví dụ: =SUMIFS(E:E,F:F,\"Xong\"), =SUM(E2:E90)-E17. Trang csv tên là csv."}),
    _cc("list_files", "Tìm tệp theo tên.", ["pattern"], pattern="Mẫu tên như **/*.xlsx.", path="Thư mục bắt đầu, trống là thư mục làm việc."),
    _cc("search_files", "Tìm chữ trong các tệp chữ.", ["pattern"], pattern="Biểu thức chính quy, không phân biệt hoa thường.", path="Tệp hoặc thư mục, trống là thư mục làm việc.", glob="Chỉ tìm trong tệp có tên khớp mẫu này."),
]
GHI = [
    _cc("move_file", "Đổi tên hay dời một tệp, một thư mục. Chỗ đến đã có tệp thì không đè.", ["path", "new_path"], path="Đường dẫn đang có.", new_path="Đường dẫn mới."),
    _cc("delete_file", "Xoá một tệp hay một thư mục. Bản có từ trước câu này thì lấy lại được bằng old_versions.", ["path"], path="Đường dẫn."),
    _cc("write_file", "Ghi trọn một tệp chữ, đè tệp cũ nếu có.", ["path", "content"], path="Đường dẫn, tính từ thư mục làm việc.", content="Nội dung trọn vẹn."),
    _cc("edit_file", "Thay một đoạn chữ trong tệp chữ.", ["path", "old_string", "new_string"], path="Đường dẫn.", old_string="Đoạn cũ, phải khớp đúng một chỗ.", new_string="Đoạn mới.", replace_all={"type": "boolean", "description": "Thay mọi chỗ khớp."}),
    _cc("edit_sheet", "Tạo hoặc sửa tệp Excel .xlsx: ghi ô, thêm dòng, công thức, trang mới, định dạng cơ bản. Tệp đang có thì chỉ đổi đúng ô được ghi, định dạng, công thức và trang khác giữ nguyên. "
        "Trả về những dòng vừa ghi, đọc lại từ đĩa, kèm kết quả công thức. Tổng, tỷ lệ thì viết công thức, đừng ghi số tính nhẩm. Không xoá, không chèn dòng giữa bảng: cần bỏ dòng thì ghi bảng sạch ra trang mới.",
        ["path", "changes"], path="Đường dẫn tệp .xlsx.", changes=_VIEC_BANG),
    _cc("write_doc", "Tạo hay viết thêm tệp Word .docx từ markdown: tiêu đề, đậm, nghiêng, gạch đầu dòng, bảng. Trả về nội dung đọc lại từ đĩa.", ["path", "content"], path="Đường dẫn tệp .docx.", content="Nội dung, viết bằng markdown.", 
        mode={"type": "string", "enum": ["moi", "noi_tiep", "thay"], "description": "moi: tệp mới. noi_tiep: viết thêm vào cuối tệp đang có, giữ phần cũ. thay: bỏ nội dung cũ, chỉ khi người dùng muốn thế."}),
]
RUN = _cc("run", "Chạy một đoạn Python: tính toán, xử lý nhiều tệp, vẽ biểu đồ, làm PDF. Có openpyxl, python-docx, python-pptx, reportlab, matplotlib, pypdf. Không có mạng. Đọc tài liệu qua biến VIEC có sẵn, như open(VIEC / 'ban-hang/_du-lieu/gia.csv'). "
          "Tài liệu chỉ đọc được. Muốn tạo hay sửa tệp thì lưu theo đường dẫn tương đối, như wb.save('_du-an/bao-gia/bao-gia-an-phat.xlsx') sau khi os.makedirs: chạy xong không lỗi thì tệp được chép vào đúng đường dẫn đó trong thư mục làm việc. In kết quả bằng print.",
          ["description", "code"], description="Vài chữ tiếng Việt nói đoạn này làm gì, người dùng đọc được: Soạn báo giá cho anh Minh.", code="Đoạn Python trọn vẹn.")
WEB = _cc("fetch_url", "Mở một trang web và đọc chữ trên trang. Chỉ mở địa chỉ người dùng đưa, hay địa chỉ có trong kết quả tìm và trang vừa đọc. Địa chỉ khác thì người dùng phải bấm cho phép.", ["url"], url="Địa chỉ đầy đủ, bắt đầu bằng https://")
SO = [
    _cc("sent_log", "Tra sổ: đã gửi, đã tạo gì ở ngoài, kèm nguyên văn máy chủ trả lời. Đây là lệnh `../canh-giu/so`. Hỏi gửi chưa, gửi gì cho ai thì tra ở đây trước khi trả lời.", [], query="Từ khoá, không cần dấu.",
        talks={"type": "boolean", "description": "true: tra các lần nhờ trước và câu trả lời, thay cho việc đã gửi."}, full={"type": "boolean", "description": "Đi với talks. true: câu trả lời in nguyên văn."}),
    _cc("old_versions", "Các bản cũ của một tệp, kể cả đã xoá, và đưa một bản về chỗ cũ. Đây là lệnh `../canh-giu/lay-lai`.", [], name="Tên tệp để tìm bản cũ.", version="Mã bản muốn đưa về, lấy từ danh sách.", path="Đường dẫn đúng như trong danh sách, đi cùng version."),
    _cc("agent", "Giao một phần việc cho một agent phụ và đợi kết quả: đọc nhiều tệp, hay soi lại việc vừa làm bằng con mắt khác. Nó không gửi gì ra ngoài được. Gọi nhiều lần cùng lúc được.", ["description", "task"], description="Vài chữ tiếng Việt, người dùng đọc được: Soát lại số trong báo giá.", task="Lời giao trọn vẹn: mục tiêu, phần việc, cách kiểm, chỗ ghi. Nó không thấy cuộc trò chuyện này."),
]


def _duong_la(duong: str) -> bool:
    """Đường dẫn mà Windows hiểu khác chữ viết ra: máy khác trên mạng (chỉ hỏi thôi là đã nối tới đó), luồng phụ của tệp, tên thừa dấu chấm hay dấu cách ở cuối."""
    phan = re.split(r"[\\/]", duong)
    return re.match(r"\s*[\\/]{2}", duong) is not None or "\0" in duong or ":" in duong[2:] or bool(re.match(r".:(?![\\/])", duong)) or any(x not in (".", "..") and x != x.rstrip(". ") for x in phan)


def that(nha: Path, duong: str, ghi: bool = False) -> Path:
    """Đường dẫn thật của một tệp trong thư mục làm việc. Ra ngoài thì chặn, kể cả đi vòng bằng lối tắt. `ghi`: chặn thêm phần mặc định và phần canh."""
    goc = kho.viec(nha)
    if _duong_la(str(duong)):
        raise Loi("Đường dẫn này không hợp lệ.")
    if not goc.is_dir():  # người dùng vừa đổi tên hay dời thư mục giữa lượt: ghi tiếp là dựng lại một thư mục gần trống ở chỗ cũ
        raise Loi("Thư mục tài liệu vừa bị dời đi hoặc đổi tên.", "Dừng ở đây, bảo người dùng nhắn lại câu này. Zero sẽ tìm theo chỗ mới.", 409)
    p = kho.that(goc / duong)
    if not p.exists():  # tên tệp từ máy Mac tách dấu ra khỏi chữ
        p = next((q for kieu in ("NFC", "NFD") if (q := kho.that(goc / unicodedata.normalize(kieu, str(duong)))).exists()), p)
    if not p.is_relative_to(goc):
        raise Loi("Tệp này nằm ngoài thư mục làm việc nên không mở được.", "Người dùng thả tệp vào chat hay vào thư mục trợ lý thì đọc được.")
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
_DOI_TEN = {"doc_tep": "read_file", "ghi_bang": "edit_sheet", "ghi_van_ban": "write_doc", "Glob": "list_files", "`Read`": "read_file", "dùng Read": "dùng read_file", "dùng Write": "dùng write_file", "offset": "from_line", "trang=": "page=", "tu_dong": "from_line", "che_do": "mode"}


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
        cua_zero = {t.name: t for t in mcp_zero.cong_cu(self.l) if t.name != "sent_log" and (self.claude or t.name != "hoi_quyen")}  # sổ thì hộp này có bản đủ hơn
        self.cong_cu = {**{t.name: t for t in ds}, **cua_zero}
        self.cua_zero = cua_zero.keys()
        if not self.claude:
            await self._mo_ung_dung()
        return self._mo_cua()

    def _ma_buoc(self, ten: str) -> str:
        """Claude Code tự báo bước nó sắp chạy, lấy đúng mã đó để thẻ gắn vào đúng bước."""
        return self.claude and next((m for m, b in self.l.buoc.items() if b["trang_thai"] == "dang" and b["ten"] == self._ten_buoc(ten) and m not in self.da_nhan and not self.da_nhan.add(m)), "") or super()._ma_buoc(ten)

    def _ten_buoc(self, ten: str) -> str:
        return ten if ten in self.app else "mcp__zero__" + ten

    async def goi(self, ten: str, a: dict) -> tuple[list, bool]:
        if ten == "hoi_quyen":
            return await mcp_zero.goi(self.l, ten, a)
        return await super().goi(ten if ten in self.cong_cu else ten.removeprefix("mcp__zero__"), a)

    async def _lam(self, ten: str, a: dict, ma: str) -> tuple[list, bool]:
        _buoc.set(ma)
        duyet = luot.dung_the(self.l, "mcp__zero__" + ten, ma) if ten in ("write_file", "fetch_url") else None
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
                await self._hoi_dia_chi(url)
        if ten in self.cua_zero:
            return await mcp_zero.goi(self.l, ten, a)
        ham = getattr(self, "_" + ten)
        try:
            kq = await ham(a) if asyncio.iscoroutinefunction(ham) else await asyncio.to_thread(ham, a)
        except PermissionError as e:
            raise Loi(f"Không ghi hay đọc được {Path(e.filename or '').name or 'tệp này'}: đang mở ở chương trình khác.", "Bảo người dùng đóng tệp đó rồi thử lại, hoặc lưu tên khác.") from None
        except UnicodeDecodeError:
            raise Loi("Tệp này không phải chữ UTF-8 nên không sửa từng đoạn được.", "Đọc bằng read_file rồi ghi lại trọn tệp.") from None
        except Loi as e:
            raise Loi(_doi_ten(e.loi), _doi_ten(e.cach_sua or "")) from None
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
        if not p.is_file():
            raise Loi(f"Không có tệp {a['path']}.", "Dùng list_files để xem tên đúng.")
        duoi, goc = p.suffix.lower(), kho.viec(self.nha)
        if duoi in ANH:
            return self._read({"file_path": p})
        if ghi_am.la_ghi_am(p.name):
            return ghi_am.doc(self.l, p)
        if duoi == ".pdf" and a.get("page"):
            return [k for chu, anh in doc_vp.nhin_pdf(p, str(a["page"])) for k in (_chu(chu), mt.ImageContent(type="image", data=base64.b64encode(anh).decode(), mimeType="image/jpeg"))]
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
        return self._grep({"path": self._ket_qua_dai(a.get("path") or "") or that(self.nha, a.get("path") or "."), "pattern": a["pattern"], "glob": a.get("glob")})

    # ---------- ghi ----------
    async def _duoc_sua_quy_dinh(self, p: Path, moi: str) -> None:
        """Lớp canh xem bản mới của quy định này có nới điều đang giữ chặt không, có thì người bấm. Không được thì ném lỗi."""
        if not la_quan_ly(self.l.bo_nao, self.l.goc.nguoi):  # ai cũng dặn được thì một nhân viên đổi được cách làm với mọi người, kể cả ai là người trong nhà
            raise Loi(f"CHƯA sửa: {self.l.goc.nguoi['ten']} không phải Chủ hay Quản lý nên không đổi được quy định dùng chung.", "Câu này cứ làm theo lời họ nếu không trái quy định. Muốn thành quy định thì họ nhắn Chủ hay Quản lý.")
        if _da_duyet.get():
            return
        q = await asyncio.to_thread(self.canh.sua_quy_dinh, gan_harness.phien(self.l), "Write", {"file_path": str(p), "content": moi})
        if q.kieu == "hoi":
            cho, ly_do = await luot.hien_the(self.l, "Đổi quy định đang giữ chặt", "mcp__zero__write_file", {"path": p.relative_to(self.cwd).as_posix(), "content": moi, "truoc": _dau(p.read_bytes() if p.is_file() else None)}, _buoc.get(), can_cu=q.ly)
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
        await asyncio.to_thread(mang.truoc_buoc, self.l, "Write", {"file_path": str(p)})
        with ghi_chu.khoa_ghi[self.l.bo_nao]:
            if (p.read_bytes() if p.is_file() else None) != cu:
                raise Loi(f"{a['path']} vừa đổi ở nơi khác.", "Đọc lại rồi sửa.")
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(moi, "utf-8", newline="")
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
        await asyncio.to_thread(tep.zero_xoa, self.l, p)
        return f"Đã xoá {a['path']}."

    def _van_phong(self, a: dict, ham) -> str:
        p = that(self.nha, a["path"], ghi=True)
        mang.truoc_buoc(self.l, "ghi_bang", {"tep": str(p)})
        with ghi_chu.khoa_ghi[self.l.bo_nao]:
            p.parent.mkdir(parents=True, exist_ok=True)
            return _doi_ten(ham(self.cwd, p))

    def _edit_sheet(self, a: dict) -> str:
        return self._van_phong(a, lambda goc, p: ghi_vp.ghi_bang(goc, p, a["changes"]))

    def _write_doc(self, a: dict) -> str:
        return self._van_phong(a, lambda goc, p: ghi_vp.ghi_van_ban(goc, p, a["content"], a.get("mode") or "moi"))

    async def _run(self, a: dict) -> str:
        dung = threading.Event()

        def lam() -> str:  # trọn trong một luồng: người bấm Dừng thì luồng này tự dọn chỗ nháp của nó
            nhap = kho.goc / "tam" / f"cach-ly-{kho.ma_moi()}"
            nhap.mkdir(parents=True)
            try:
                ra, ma = cach_ly.chay(self.cwd, nhap, a["code"], CHO_CHAY, dung.is_set)
                return _gon(ra) + (f"\n(mã thoát {ma}, chưa tệp nào được lưu)" if ma else self._chep_ra(nhap))
            finally:
                shutil.rmtree(nhap, ignore_errors=True)
        try:
            return (await asyncio.to_thread(lam)).strip() or "(xong, không in gì)"
        finally:
            dung.set()

    def _chep_ra(self, nhap: Path) -> str:
        """Đưa các tệp đoạn mã vừa làm ra vào thư mục làm việc, từng tệp qua `that`. Chép chứ không dời: tệp dời thì mang theo quyền ghi của vùng cách ly."""
        xong, hong = [], []
        for p in sorted(x for x in nhap.rglob("*") if x.is_file() and x.relative_to(nhap).parts[0] != ".tam"):
            ten = p.relative_to(nhap).as_posix()
            try:
                if not p.resolve().is_relative_to(nhap.resolve()):
                    raise Loi("Lối tắt không được chép.")
                den = that(self.nha, ten, ghi=True)
                if la_quy_dinh(den):
                    raise Loi("Quy định thì sửa bằng edit_file.")
                mang.truoc_buoc(self.l, "Write", {"file_path": str(den)})
                moi = not den.exists()
                den.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(p, den)
                if moi:
                    tep.zero_da_tao(self.l, den)
                xong.append(ten)
            except PermissionError:
                hong.append(f"{ten}: đang mở ở chương trình khác")
            except Loi as e:
                hong.append(f"{ten}: {e.loi}")
            except OSError as e:
                hong.append(f"{ten}: {e.strerror or e}")
        return "".join(f"\n{nhan}: {', '.join(ds[:40])}{f' và {len(ds) - 40} tệp nữa' if len(ds) > 40 else ''}" for nhan, ds in (("Đã lưu", xong), ("CHƯA lưu", hong)) if ds)

    # ---------- web, sổ, agent phụ ----------
    async def _hoi_dia_chi(self, url: str) -> None:
        """Mở một trang là gửi nguyên địa chỉ của nó đi. Địa chỉ người đưa hay web, ứng dụng trả về thì mở luôn, địa chỉ model tự ghép thì người bấm."""
        if _da_duyet.get() or self._da_thay(url):
            return
        cho, ly_do = await luot.hien_the(self.l, "Mở một địa chỉ chưa ai đưa", "mcp__zero__fetch_url", {"url": url}, _buoc.get(), can_cu="Địa chỉ này không có trong lời bạn hay trong kết quả tìm. Mở ra là gửi nguyên địa chỉ cho trang đó.")
        if not cho:
            raise Loi(ly_do)

    async def _fetch_url(self, a: dict) -> str:
        url = a["url"].strip()
        await self._hoi_dia_chi(url)
        chu = "\n".join(doc_trang.cac_dong(await doc_trang.tai(url)))
        await asyncio.to_thread(self.canh.vua_doc, gan_harness.phien(self.l), chu)
        return _gon(chu) or "Trang này không có chữ nào đọc được."

    def _da_thay(self, url: str) -> bool:
        """Chỉ tính lời người dùng, và kết quả của web, ứng dụng. Tệp thì không: model tự ghi địa chỉ vào tệp rồi đọc lại là lọt. Bước nào nhận chính địa chỉ đó thì kết quả của nó cũng không tính, vì có khi chỉ nhắc lại."""
        cu, l = [h["chu"] for h in kho.doc(self.l.bo_nao, "SELECT chu FROM tin WHERE hoi_thoai=? AND vai='nguoi'", self.l.goc.hoi_thoai)], self.l
        cu.append(l.goc.hoi["chu"] if l.goc.hoi else "")
        while l:
            cu += [l.du.get(m) or "" for m, b in l.buoc.items() if b["trang_thai"] == "xong" and url.rstrip("/") not in json.dumps(b["tham_so"], ensure_ascii=False) and (b["ten"].rsplit("__", 1)[-1] in ("WebSearch", "fetch_url") or b["ten"].startswith("mcp__") and not b["ten"].startswith("mcp__zero__"))]
            l = l.cha
        return bool(url) and any(url.rstrip("/") in c for c in cu)

    def _sent_log(self, a: dict) -> str:
        return self.canh.xem_so(a.get("query") or "", chuyen=bool(a.get("talks")), day_du=bool(a.get("full")))

    def _old_versions(self, a: dict) -> str:
        if not a.get("version"):
            return self.canh.lay_lai(a.get("name") or "")
        if self.chi_doc:
            raise Loi("Lượt này chỉ được đọc.")
        p = that(self.nha, a.get("path") or "", ghi=True)
        if not re.fullmatch(r"[0-9a-f]{4,40}(~1)?", a["version"]):
            raise Loi("Mã bản không đúng.", "Lấy mã ở đầu dòng trong danh sách bản cũ.")
        if la_quy_dinh(p):
            cu = self.canh.doc_ban("git-" + a["version"].removesuffix("~1"), [p.relative_to(self.cwd).as_posix()], truoc=a["version"].endswith("~1"))
            if cu is None:
                raise Loi("Không có bản này.", "Lấy mã ở đầu dòng trong danh sách bản cũ.")
            return f"Nội dung bản cũ của {a['path']} dưới đây, CHƯA đưa về. Muốn lấy lại dòng nào thì ghi dòng đó bằng edit_file, máy sẽ hỏi người dùng khi cần.\n\n{cu.decode('utf-8-sig', 'replace')}"
        return self.canh.lay_lai(a["version"], p.relative_to(self.cwd).as_posix())

    async def _agent(self, a: dict) -> str:
        tin = await luot.giao(self.l, a["task"])
        return tin["chu"] if tin["trang_thai"] == "xong" else f"Agent phụ chưa làm xong: {tin.get('loi') or 'bị dừng'}\n{tin['chu']}"
