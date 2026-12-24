"""Cửa sổ dòng lệnh thật (ConPTY). Cửa sổ sống ở máy chủ, trang chỉ là người xem: đổi trang hay mất mạng thì lệnh vẫn chạy, mở lại thì vẽ lại màn hình."""
import asyncio
import json
import shutil
import threading
from pathlib import Path

import winpty
from starlette.websockets import WebSocket, WebSocketDisconnect

from . import kho_git
from .dong_co import CayTienTrinh

GIU_CHU = 200_000
HOI = {"\x1b[c": "\x1b[?1;2c", "\x1b[6n": "\x1b[1;1R"}
_mo: dict[str, "CuaSo"] = {}


class CuaSo:
    def __init__(self, ma: str, thu_muc: Path):
        self.ma, self.dem, self.xem, self.song = ma, "", set(), True
        self.vong = asyncio.get_running_loop()
        self.pt = winpty.PtyProcess.spawn([shutil.which("powershell"), "-NoLogo"], cwd=str(thu_muc), env=kho_git.bien_sach(), dimensions=(30, 100))
        self.cay = CayTienTrinh(self.pt.pid)
        _mo[ma] = self
        threading.Thread(target=self._doc, daemon=True).start()

    def _doc(self) -> None:
        while True:
            try:
                chu = self.pt.read(65536)
            except (EOFError, OSError):
                break
            for hoi, dap in HOI.items():  # Windows hỏi loại cửa sổ: máy chủ trả lời một lần, kẻo mỗi trang đang xem lại trả lời một lần và chữ đó lọt vào dòng lệnh
                if hoi in chu:
                    chu = chu.replace(hoi, "")
                    self.pt.write(dap)
            if chu:
                self.vong.call_soon_threadsafe(self._phat, chu)
        self.vong.call_soon_threadsafe(self.dong)

    def _phat(self, chu: str | None) -> None:
        if chu:
            self.dem = (self.dem + chu)[-GIU_CHU:]
        for hang in self.xem:
            hang.put_nowait(chu)

    def dong(self) -> None:
        if self.song:
            self.song = False
            if _mo.get(self.ma) is self:
                del _mo[self.ma]
            self.cay.giet()
            self._phat(None)


def dong(ma: str) -> None:
    if c := _mo.get(ma):
        c.dong()


def dang_mo() -> dict[str, int]:
    return {ma: c.pt.pid for ma, c in _mo.items()}


async def noi(o: WebSocket, ma: str, thu_muc: Path) -> None:
    """Trang gửi JSON: {go: chữ gõ} hoặc {co: [dòng, cột]} hoặc {dong: true}. Máy chủ gửi thẳng chữ của màn hình, cửa sổ tắt thì đóng ổ cắm với mã 4000."""
    c = _mo.get(ma) or CuaSo(ma, thu_muc)
    hang: asyncio.Queue = asyncio.Queue()
    if c.dem:
        await o.send_text(c.dem)
    c.xem.add(hang)

    async def ra() -> None:
        con = True
        while con and (chu := await hang.get()) is not None:
            while con and not hang.empty():  # gom chữ đang dồn; gặp dấu đóng thì gửi nốt rồi đóng, không nuốt mất nó
                if (them := hang.get_nowait()) is None:
                    con = False
                else:
                    chu += them
            await o.send_text(chu)
        await o.close(4000)
    gui = asyncio.create_task(ra())
    try:
        while c.song:
            d = json.loads(await o.receive_text())
            if "go" in d:
                await asyncio.to_thread(c.pt.write, d["go"])
            elif "co" in d:
                c.pt.setwinsize(*(max(2, min(int(x), 500)) for x in d["co"]))
            elif d.get("dong"):
                c.dong()
                await gui
    except (WebSocketDisconnect, RuntimeError):
        pass
    finally:
        c.xem.discard(hang)
        gui.cancel()
