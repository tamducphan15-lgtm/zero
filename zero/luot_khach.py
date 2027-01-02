"""Lượt trả lời khách: một lượt agent-harness chạy trong thư mục của trợ lý, đọc đúng cửa vào và quy định ở đó, với hộp công cụ chỉ có đọc.

Hộp chỉ mở được quy định, cách làm mặc định, và các tệp nguồn nơi gọi đưa vào. Mọi thứ khác coi như không có: tệp nhân viên thả vào trò chuyện, sản phẩm làm cho khách khác, sổ đã gửi, mạng. Ứng dụng ngoài thì chỉ có những việc tra mà người quản lý đã bật (`mang/tra_khach.py`).
Lời khách không vào sổ của lớp canh: sổ đó người trong nhà tra được từ trò chuyện, và xoá dữ liệu khách phải xoá hết được."""

import asyncio
import inspect
import json
import re
import shutil
from collections.abc import Callable
from dataclasses import dataclass, field, replace
from datetime import datetime
from pathlib import Path

import mcp.types as mt

from . import dan_nha, dong_co, kho, vet
from .hop_cong_cu import Hop, _chu
from .hop_nha import TEP, HopNha, la_quy_dinh, that
from .loi import Loi

TRAN_BUOC = 14  # lần gọi công cụ trong một lượt. Trả lời một khách thường ba tới năm lần
THU = ("Hai", "Ba", "Tư", "Năm", "Sáu", "Bảy", "Chủ nhật")


@dataclass
class Viec:
    """Một lượt khách. `tep`: đường dẫn → chữ của các tệp nguồn được mở. `kin`: các tệp đang đợi người xem lại. `cong_cu`: [(mt.Tool, hàm(a) -> chữ, thường hay async)] riêng của lượt.
    `tra`: công cụ nộp kết quả. `xet(a, da_doc)` trả lý do phải sửa, trống là nhận; chỉ bắt sửa một lần."""

    b: str
    nha: Path
    dan: str
    cau: str
    tra: mt.Tool
    xet: Callable[[dict, set[str]], str] = lambda a, da_doc: ""
    tep: dict[str, str] = field(default_factory=dict)
    kin: list[str] = field(default_factory=list)
    cong_cu: list[tuple[mt.Tool, Callable]] = field(default_factory=list)
    model: str = "sonnet"


class HopKhach(HopNha):
    def __init__(self, yc: "dong_co.YeuCau", phat, v: Viec):
        Hop.__init__(self, yc, phat)
        self.v, self.nha, self.cwd = v, v.nha, kho.viec(v.nha)
        self.da_doc: set[str] = set()
        self.nop: dict | None = None
        self.so_buoc = self.so_nop = 0

    async def __aenter__(self) -> "HopKhach":
        self.rieng = {t.name: ham for t, ham in self.v.cong_cu}
        self.cong_cu = {t.name: t for t in [*(TEP if self.v.tep or self.v.kin else []), *(t for t, _ in self.v.cong_cu), self.v.tra]}
        return self._mo_cua()

    async def goi(self, ten: str, a: dict) -> tuple[list, bool]:
        return await Hop.goi(self, ten.removeprefix("mcp__zero__"), a)

    def _ma_buoc(self, ten: str) -> str:
        return Hop._ma_buoc(self, ten)

    async def _lam(self, ten: str, a: dict, ma: str) -> tuple[list, bool]:
        khuon = self.cong_cu[ten].inputSchema
        if thieu := [k for k in khuon.get("required") or [] if k not in a]:
            raise Loi(f"Thiếu tham số {', '.join(thieu)}. Khuôn đúng: {json.dumps(khuon, ensure_ascii=False)}")
        if ten == self.v.tra.name:
            return await self._nop(a)
        self.so_buoc += 1
        if self.so_buoc > TRAN_BUOC:
            raise Loi(f"Đã tra đủ {TRAN_BUOC} lần.", f"Gọi {self.v.tra.name} với điều đã biết.")
        ham = self.rieng.get(ten) or getattr(self, "_" + ten)
        kq = await ham(a) if inspect.iscoroutinefunction(ham) else await asyncio.to_thread(ham, a)
        return kq if isinstance(kq, list) else [_chu(kq)], False

    async def _nop(self, a: dict) -> tuple[list, bool]:
        self.so_nop += 1
        sai = await asyncio.to_thread(self.v.xet, a, self.da_doc)
        if sai and self.so_nop == 1:
            return [_chu(f"CHƯA nhận. {sai}\nSửa rồi gọi {self.v.tra.name} lần nữa, đủ mọi ô.")], True
        self.nop = a
        return [_chu("Đã nhận. Dừng ở đây, không viết gì thêm.")], False

    # ---------- chỉ các tệp được mở ----------
    def _ten_duoc(self, p: Path) -> str:
        """Đường dẫn của tệp nếu lượt này được mở, trống là không."""
        if not p.is_relative_to(self.cwd):
            return ""
        ten = p.relative_to(self.cwd).as_posix()
        return (
            ten
            if ten in self.v.tep
            or ten == "CLAUDE.md"
            or ten.startswith("_skill/mac-dinh/")
            or la_quy_dinh(p)
            and any(p.parent == self.cwd / d for x in self.v.tep for d in Path(x).parents)
            else ""
        )

    def _ket_qua_dai(self, duong: str) -> None:
        return None

    def _read_file(self, a: dict) -> list | str:
        p = that(self.nha, a["path"])
        ten = self._ten_duoc(p)
        if not ten or not p.is_file():  # tệp đã dời đi thì không theo: chỗ mới có khi không phải chỗ khách được xem
            if p.is_relative_to(self.cwd) and p.relative_to(self.cwd).as_posix() in self.v.kin:
                raise Loi("Tệp này đang đợi người của tiệm xem lại nên chưa đọc được.", "Coi như tài liệu chưa có điều đó.")
            raise Loi(f"Không có tệp {a['path']}.", "Dùng list_files để xem tên đúng.")
        kq = super()._read_file(a)
        self.da_doc.add(ten)
        return kq

    def _khop(self, tu: str, mau: str) -> list[Path]:
        return [t for t in super()._khop(tu, mau) if self._ten_duoc(kho.that(t))]

    def _search_files(self, a: dict) -> list:
        p = that(self.nha, a.get("path") or ".")
        if p.is_file() and not self._ten_duoc(p):
            raise Loi(f"Không có tệp {a['path']}.", "Dùng list_files để xem tên đúng.")
        kq = super()._search_files(a)
        self.da_doc |= {ten for ten in self.v.tep if re.search(rf"^{re.escape(ten)}:\d+: ", kq[0].text, re.M)}
        return kq


def cua_vao(nha: Path) -> str:
    """Cửa vào của trợ lý kèm quy định chung, đúng tệp mà lượt trò chuyện đọc. Khoá trong quy định là cho máy, model chỉ cần lời."""
    from . import chu_nha

    return dan_nha._tep(nha / "cong-viec" / "CLAUDE.md").replace(
        "@QUY-DINH.md", chu_nha.KHOA.sub("", dan_nha._tep(nha / "cong-viec" / "QUY-DINH.md"))[: dan_nha.TRAN_QUY_DINH]
    )


def bay_gio(nay: datetime | None = None) -> str:
    nay = nay or datetime.now()
    return f"Bây giờ là {nay:%H:%M}, {'' if nay.weekday() == 6 else 'thứ '}{THU[nay.weekday()]}, {nay:%d/%m/%Y}."


async def chay(v: Viec, vao_vet: dict) -> tuple[dict, set[str]]:
    """Chạy lượt, trả (kết quả đã nộp, các tệp nguồn thật sự đã đọc). Máy chính nghỉ thì sang máy dự phòng của trợ lý. `vao_vet` nhận token, tiền, và model đã làm."""
    from .mang import thu_muc

    await asyncio.to_thread(thu_muc.giu, v.b)
    tam, loi = kho.goc / "tam" / f"khach-{kho.ma_moi()}", None
    try:
        async for chon in dong_co._lan_luot_nhe(v.b, v.model, ""):
            hop: list[HopKhach] = []

            def mo(yc, phat):
                hop.append(HopKhach(yc, phat, v))  # noqa: B023
                return hop[-1]  # noqa: B023

            yc = dong_co.YeuCau(v.cau, kho.viec(v.nha), v.dan, tam, {}, {}, hop=mo)
            try:
                async for kieu, *d in dong_co.chay(replace(yc, chon=chon)):
                    if kieu == "vet" and "token_ra" in d[0]:
                        vet.cong(vao_vet, d[0])
            except (dong_co.TamNghi, dong_co.ChuaDung) as e:
                if not hop or hop[-1].nop is None:
                    loi = loi or e
                    dong_co.bao_nghi(v.b, chon, e)
                    continue
            vao_vet["model"] = chon.model
            if hop[-1].nop is None:
                raise Loi("Model chạy xong mà chưa đưa câu trả lời.", "Bấm Zero soạn để thử lại.", 503, "model")
            return hop[-1].nop, hop[-1].da_doc
    finally:
        shutil.rmtree(tam, ignore_errors=True)
    raise loi or Loi("Không có model nào làm được việc này lúc này.", ma=503)
