"""Nối Zero với tài khoản Claude ngay trên trang: cài Claude Code nếu máy chưa có, rồi mở trang đăng nhập của Anthropic. Người dùng không phải mở cửa sổ lệnh.

Mật khẩu và mã đăng nhập đi thẳng giữa trình duyệt và Anthropic, Zero không thấy. Zero chỉ chạy `claude auth login` rồi đợi nó xong."""

import asyncio
import re
import shutil
import subprocess

from fastapi import APIRouter, Depends

from .. import dong_co, goc_zero, mang, may as he_may, nhat_ky
from ..duong import chi_chu
from ..loi import Loi

router = APIRouter(prefix="/api/claude", dependencies=[Depends(chi_chu)])
HAN_CAI, HAN_VAO = 600, 600
_dang = {"buoc": "", "url": "", "loi": ""}  # buoc: cai | vao | "" là không làm gì
_viec: asyncio.Task | None = None


async def _chay(lenh: list[str], han: float, nghe=lambda chu: None) -> tuple[int, str]:
    p = await asyncio.create_subprocess_exec(
        *lenh,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        env=dong_co.bien_moi_truong(goc_zero.bien_dang_nhap()),
        creationflags=he_may.AN,
        **he_may.NHOM,
    )
    cay, ra = dong_co.CayTienTrinh(p.pid), ""
    try:
        async with asyncio.timeout(han):
            while khuc := await p.stdout.read(4096):
                ra += khuc.decode("utf-8", "replace")
                nghe(ra)
            return await p.wait(), ra
    except TimeoutError:
        return -1, ra
    finally:
        cay.giet()


async def _lam() -> None:
    _dang.update(url="", loi="")
    try:
        try:
            lenh = dong_co.lenh_claude()
        except Loi:
            _dang["buoc"] = "cai"
            ma, ra = await _chay(
                [shutil.which("powershell"), "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", he_may.CAI_CLAUDE]
                if he_may.WIN
                else ["/bin/sh", "-c", he_may.CAI_CLAUDE],
                HAN_CAI,
            )
            nhat_ky.ghi("", "Cài Claude Code", ra[-1500:], loi=bool(ma))
            try:
                lenh = dong_co.lenh_claude()
            except Loi:
                raise Loi("Chưa cài được Claude vào máy.", "Kiểm tra mạng rồi bấm Thử lại.") from None
        _dang["buoc"] = "vao"

        def nghe(ra: str) -> None:  # trình duyệt không tự mở thì trang có sẵn đường này để bấm
            if u := re.search(r"https://[^\s\x1b]+", ra):
                _dang["url"] = u[0]

        ma, ra = await _chay([*lenh, "auth", "login", "--claudeai"], HAN_VAO, nghe)
        if ma:
            _dang["loi"] = "Quá mười phút chưa đăng nhập xong. Bấm để thử lại." if ma == -1 else "Đăng nhập chưa xong. Bấm để thử lại."
            nhat_ky.ghi("", "Đăng nhập Claude", re.sub(r"https?://\S+", "(địa chỉ)", ra)[-800:], loi=True)
        else:
            goc_zero.dung_claude_rieng()
            if m := mang.tat_ca().get("model"):
                m._thoi_nghi("", "claude")  # câu đang dở chạy lại ngay thì tới đúng Claude, không sang máy dự phòng
    except Loi as e:
        _dang["loi"] = f"{e.loi} {e.cach_sua or ''}".strip()
    except OSError as e:
        _dang["loi"] = f"Không chạy được chương trình cài: {e}"
    finally:
        _dang["buoc"] = ""


@router.post("/dang-nhap")
async def _vao():
    global _viec
    if not _viec or _viec.done():
        _dang["buoc"] = "vao"
        _viec = asyncio.create_task(_lam())
    return _dang


@router.get("/dang-nhap")
async def _xem():
    return {**_dang, "san_sang": not _dang["buoc"] and (await dong_co.kiem_claude())["san_sang"]}
