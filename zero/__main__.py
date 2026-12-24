"""Mở Zero: `uv run python -m zero`. Thêm `do` là chạy bộ đề chất lượng."""
import argparse
import asyncio
import os
import sys
import threading
import webbrowser

import httpx
import uvicorn

from . import kho, luot, nhat_ky


def _dang_mo(dia_chi: str) -> bool:
    try:
        return httpx.get(dia_chi, timeout=3).headers.get("server") == "zero"
    except httpx.HTTPError:
        return False


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    d = argparse.ArgumentParser(prog="zero")
    d.add_argument("viec", nargs="?", choices=["chay", "do"], default="chay")
    d.add_argument("--goc", default=os.environ.get("ZERO_GOC", r"D:\ZeroDuLieu"), help="thư mục dữ liệu")
    d.add_argument("--cong", type=int, default=7801)
    d.add_argument("--de", action="append", metavar="TÊN", help="chỉ đo các đề có tên chứa chữ này, ghi nhiều lần được")
    d.add_argument("--lap", type=int, default=1, metavar="K", help="mỗi đề chạy K lần để thấy đề nào lúc đạt lúc không")
    d.add_argument("--cham", action="store_true", help="đo chính người soát bằng các câu trả lời cài lỗi sẵn")
    d.add_argument("--khong-mo", action="store_true", help="không tự mở trình duyệt")
    v = d.parse_args()
    if v.viec == "do":
        from . import do
        return asyncio.run(do.do_nguoi_soat(v.goc) if v.cham else do.chay(v.goc, v.de, v.lap))
    dia_chi = f"http://127.0.0.1:{v.cong}"
    if _dang_mo(dia_chi):
        print(f"Zero đang mở sẵn ở {dia_chi}")
        if not v.khong_mo:
            webbrowser.open(dia_chi)
        return 0
    kho.dat_goc(v.goc)
    nhat_ky.mo_tep()
    kho.sao_luu()
    luot.cong = v.cong
    luot.don_sau_khi_tat()
    from .may_chu import app
    print(f"Zero đang chạy ở {dia_chi}\nDữ liệu ở {kho.goc}\nĐóng cửa sổ này là tắt Zero.", flush=True)
    if not v.khong_mo:
        threading.Timer(1.5, webbrowser.open, [dia_chi]).start()
    uvicorn.run(app, host="127.0.0.1", port=v.cong, log_level="warning", server_header=False, headers=[("Server", "zero")],
                timeout_graceful_shutdown=3)
    return 0


if __name__ == "__main__":
    sys.exit(main())
