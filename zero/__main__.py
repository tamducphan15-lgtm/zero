"""Mở Zero: `uv run python -m zero`. Thêm `do` là chạy bộ đề chất lượng, `kiem` là mở thử mọi sổ rồi thôi (dùng trước khi cập nhật)."""
import argparse
import asyncio
import gc
import os
import sys
import threading

import uvicorn

from . import canh, kho, khoi_dong, luot, luu, nhat_ky, vet


def _giu_so_truoc_ban_moi() -> None:
    """Mã khác lần trước thì sổ sắp được nâng cấp: chụp các sổ trước đã."""
    if (kho.goc / "he_thong.db").exists() and next((b["ban_code"] for b in luu.trong_may().cac_ban()), "") != vet.ban():
        luu.chup("mo", chi_so=True)


def _kiem(goc: str) -> int:
    """Mở và nâng cấp mọi sổ ở `goc`, dựng cả ứng dụng web, không chạy việc nào."""
    kho.dat_goc(goc)
    nao = kho.moi_bo_nao()
    for b in ["", *nao]:
        kho.doc(b, "SELECT count(*) FROM sqlite_master")
    from .may_chu import app
    print(f"Mở được {len(nao)} bộ não, {len(app.routes)} đường.")
    return 0


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    d = argparse.ArgumentParser(prog="zero", parents=[canh.lua_chon()])
    d.add_argument("viec", nargs="?", choices=["chay", "do", "kiem"], default="chay")
    d.add_argument("--de", action="append", metavar="TÊN", help="chỉ đo các đề có tên chứa chữ này, ghi nhiều lần được")
    d.add_argument("--lap", type=int, default=1, metavar="K", help="mỗi đề chạy K lần để thấy đề nào lúc đạt lúc không")
    d.add_argument("--cham", action="store_true", help="đo chính người soát bằng các câu trả lời cài lỗi sẵn")
    v = d.parse_args()
    if v.viec == "do":
        from . import do
        return asyncio.run(do.do_nguoi_soat(v.goc) if v.cham else do.chay(v.goc, v.de, v.lap))
    if v.viec == "kiem":
        return _kiem(v.goc)
    dia_chi = f"http://127.0.0.1:{v.cong}"
    if canh.dang_mo(v.cong):
        print(f"Zero đang mở sẵn ở {dia_chi}")
        if not v.khong_mo:
            canh.mo_trinh_duyet(v.cong)
        return 0
    kho.dat_goc(v.goc)
    nhat_ky.mo_tep()
    canh.mo_so(kho.goc, os.getpid(), v.cong)
    ma = 1
    try:
        ma = _chay(v, dia_chi)
    except BaseException as e:
        khoi_dong.ghi_ly_do(f"lỗi: {type(e).__name__}: {e}")
        if not isinstance(e, SystemExit):
            nhat_ky.log.exception("Zero tắt vì lỗi")
        raise
    finally:
        nhat_ky.ghi("", "Zero đã tắt", f"mã {ma}", loi=bool(ma) and ma != canh.MA_MO_LAI)
    return ma


def _chay(v: argparse.Namespace, dia_chi: str) -> int:
    from .mang import cap_nhat
    luot.cong = v.cong
    if (vua := cap_nhat.luc_mo()) == "ve_cu":
        print("Bản mới không mở được trên máy này nên Zero đã về bản cũ, dữ liệu giữ nguyên.", flush=True)
    _giu_so_truoc_ban_moi()
    luot.don_sau_khi_tat()
    from .may_chu import app
    print(f"Zero đang chạy ở {dia_chi}\nDữ liệu ở {kho.goc}", flush=True)
    if not v.khong_mo and not os.environ.get("ZERO_MO_LAI"):
        threading.Timer(1.5, canh.mo_trinh_duyet, [v.cong]).start()
    if vua == "moi":
        cap_nhat.canh_ban_moi(dia_chi)
    khoi_dong.may = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=v.cong, log_level="warning", server_header=False, headers=[("Server", "zero")], timeout_graceful_shutdown=3))
    khoi_dong.nghe_lenh_tat()
    gc.collect()
    gc.freeze()  # mã và thư viện sống tới lúc tắt: đừng rà lại chúng mỗi lần Python dọn bộ nhớ, vì lúc dọn thì mọi lời gọi đứng đợi
    khoi_dong.may.run()
    return khoi_dong.ma_thoat() or int(not khoi_dong.may.started)


if __name__ == "__main__":
    sys.exit(main())
