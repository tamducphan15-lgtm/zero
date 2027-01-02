"""Phía Zero của việc mở và tắt: ghi lý do mỗi lần tắt cho người canh (`canh.py`) và cho lần mở sau, xin mở lại sau khi cập nhật, tắt hẳn bằng nút.
Mở cùng máy: xem `may.dat_mo_cung`."""

import asyncio
import os
import time

from . import bao, canh, kho, luot, nguoi, nhat_ky
from . import may as he_may

may = None  # máy chủ đang chạy, `__main__` đặt vào
_ma = 0


# ---------- tắt ----------
GO_CUA = 30  # giây


def ghi_ly_do(vi_sao: str, co_y: bool = False) -> None:
    """Ghi ngay lúc biết mình sắp tắt: vài giây nữa có thể không kịp. Lý do đầu tiên là lý do thật."""
    lan = canh.doc(kho.goc)
    if lan and not lan["chot"] and not lan["vi_sao"]:
        canh.ghi(kho.goc, lan | {"vi_sao": vi_sao, "luc": time.time(), "co_y": co_y})
        nhat_ky.ghi("", "Zero sắp tắt", vi_sao, loi=not co_y)


def nghe_lenh_tat() -> None:
    """Uvicorn tắt êm khi nhận tín hiệu rồi phát lại tín hiệu đó. Nhận nốt ở đây để còn kịp ghi mã thoát."""
    he_may.nghe_tat(lambda vi_sao, theo_may: ghi_ly_do(vi_sao, co_y=theo_may))


def _tat(ma: int, vi_sao: str) -> None:
    global _ma
    _ma = ma
    ghi_ly_do(vi_sao, co_y=True)
    may.should_exit = True


async def giu_cong() -> None:
    """Trên Windows, một kết nối rớt đúng lúc (hay gặp khi máy vừa thức dậy) làm Python đóng luôn cổng nghe: Zero còn chạy mà không trang nào vào được. Cứ nửa phút tự gõ cửa mình, đóng rồi thì mở lại, lượt đang chạy không mất."""
    while True:
        await asyncio.sleep(GO_CUA)
        if not may or may.should_exit or not may.started:
            continue
        try:
            _, ghi = await asyncio.wait_for(asyncio.open_connection("127.0.0.1", may.config.port), 5)
            ghi.close()
        except ConnectionRefusedError:
            c = may.config
            moi = await asyncio.get_running_loop().create_server(
                lambda: c.http_protocol_class(config=c, server_state=may.server_state, app_state=may.lifespan.state),
                "127.0.0.1",
                c.port,
                backlog=c.backlog,
            )
            may.servers.append(moi)
            nhat_ky.ghi("", "Mở lại cổng nghe", f"cổng {c.port} đã bị đóng ngoài ý muốn", loi=True)
        except (TimeoutError, OSError):
            pass  # máy đang bận hay vừa thức: lần sau gõ lại


def mo_lai() -> None:
    """Tắt êm rồi để người canh mở lại."""
    _tat(canh.MA_MO_LAI, "mở lại sau khi cập nhật")


def tat() -> None:
    """Tắt hẳn, người canh cũng nghỉ."""
    _tat(0, "Chủ bấm Tắt Zero")


def ma_thoat() -> int:
    return _ma


def bao_lan_tat() -> None:
    """Zero vừa mở: kể cho Chủ, một dòng chuông, những lần tắt ngoài ý muốn chưa kể. Tắt vì Windows đăng xuất hay tắt máy thì chỉ vào nhật ký."""
    lan = canh.doc(kho.goc)
    if not lan or lan["pid"] != os.getpid() or not lan["chua_bao"]:
        return
    chu_ = kho.mot("", "SELECT ma FROM nguoi WHERE la_chu=1")
    vao_may = he_may.luc_dang_nhap()
    ke = [x for x in lan["chua_bao"] if x["thoi"] or x["luc"] > vao_may]
    if ke and chu_ and (nao := nguoi.bo_nao_cua(chu_["ma"])):
        cuoi, gio = (
            ke[-1],
            lambda t: time.strftime("%H:%M" if time.time() - t < 43200 else "%H:%M ngày %d/%m", time.localtime(t)).removeprefix("0"),
        )
        tu_mo = bool(os.environ.get("ZERO_TU_MO"))
        dau = "Zero đã tắt" if len(ke) == 1 else f"Zero đã tắt {len(ke)} lần, lần cuối"
        duoi = f"đã tự mở lại sau {max(1, round(time.time() - cuoi['luc']))} giây" if tu_mo else f"được mở lại lúc {gio(time.time())}"
        cau = f"{dau} lúc {gio(cuoi['luc'])} vì {cuoi['vi_sao'].rstrip('.')}, và {duoi}."
        bao.gui(
            nao[0]["ma"],
            chu_["ma"],
            "ket_qua",
            "Zero vừa tự mở lại" if tu_mo else "Lần trước Zero tắt ngoài ý muốn",
            cau,
            viec="may-nay/",
            ma=f"tat-{cuoi['luc']:.3f}",
        )
        nhat_ky.ghi("", "Mở lại", cau)
    elif not ke:
        nhat_ky.ghi("", "Mở lại", "Lần trước Zero tắt theo máy (đăng xuất, tắt máy hay khởi động lại).")
    if chu_:
        canh.ghi(kho.goc, canh.doc(kho.goc) | {"chua_bao": []})


# ---------- mở cùng máy ----------
dang_bat = he_may.dang_mo_cung


def dat(bat: bool) -> None:
    he_may.dat_mo_cung(bat, luot.cong, kho.goc)
    nhat_ky.ghi("", f"Mở cùng {he_may.TEN}", "bật" if bat else "tắt")
