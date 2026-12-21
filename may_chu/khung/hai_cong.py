"""Hai máy chủ trong một tiến trình, mỗi cổng một ứng dụng (phiếu 1.10, bước 2). Cả hai chỉ nghe ở 127.0.0.1: cổng tại
máy và cổng ngoài (đường hầm của tên miền trỏ vào cổng ngoài, Phần 13)."""

import asyncio
import socket
import sys

import uvicorn

from loi.may_chu.khoi_dong import DungKhoiDong, gan_loc_nhat_ky
from loi.may_chu.mo_tai_may import CONG_NGOAI, CONG_TAI_MAY
from may_chu.khung.khai import CONG, ThieuKhai, gom_bang
from may_chu.khung.ung_dung import Khung, dung_hai_ung_dung


class HaiCong:
    """`mo()` chiếm hai cổng, `phuc_vu()` đứng chờ tới khi có người dừng (Ctrl+C, hay `dung()` từ luồng khác)."""

    def __init__(self, loi, loi_mo, *, cong=(CONG_TAI_MAY, CONG_NGOAI), thu_muc_duong=None, ten_mien=(), cua_vao=None):
        try:
            bang = gom_bang(thu_muc_duong)
            self.ung_dung = dung_hai_ung_dung(Khung(loi, loi_mo, cua_vao), bang, ten_mien)
        except ThieuKhai as e:
            raise DungKhoiDong(f"bảng khai đường thiếu hay sai, máy chủ không mở cổng nào: {e}") from None
        self._xin = dict(zip(CONG, cong))
        self.cong, self._o, self._may = {}, {}, {}

    def mo(self) -> dict:
        """Chiếm hai cổng ở 127.0.0.1 (số 0 là cổng trống bất kỳ, cho bài). Trả tên cổng -> số cổng thật."""
        try:
            for ten in CONG:
                o = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                self._o[ten] = o
                if sys.platform == "win32":
                    o.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
                else:
                    o.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                o.bind(("127.0.0.1", self._xin[ten]))
                self.cong[ten] = o.getsockname()[1]
        except OSError as e:
            self._dong()
            raise DungKhoiDong(f"không chiếm được cổng {self._xin[ten]} ở 127.0.0.1 ({type(e).__name__}: {e}). Có "
                               "chương trình khác, hay một Zero khác, đang dùng cổng đó") from None
        for ten in CONG:
            self._may[ten] = uvicorn.Server(uvicorn.Config(
                self.ung_dung[ten], host="127.0.0.1", port=self.cong[ten], log_config=None, log_level="info",
                lifespan="off", ws="websockets-sansio", proxy_headers=False, server_header=False, timeout_graceful_shutdown=3))
        gan_loc_nhat_ky()
        return dict(self.cong)

    def _dong(self) -> None:
        for o in self._o.values():
            try:
                o.close()
            except OSError:
                pass
        self._o = {}

    def san_sang(self) -> bool:
        return bool(self._may) and all(m.started for m in self._may.values())

    def dung(self) -> None:
        for m in self._may.values():
            m.should_exit = True

    def phuc_vu(self) -> None:
        """Đứng chờ ở cả hai cổng. Một bên dừng thì bên kia dừng theo."""

        async def mot(ten):
            try:
                await self._may[ten].serve(sockets=[self._o[ten]])
            finally:
                self.dung()

        async def ca_hai():
            await asyncio.gather(*(mot(ten) for ten in CONG))

        try:
            asyncio.run(ca_hai())
        finally:
            self._dong()
