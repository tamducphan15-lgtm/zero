"""Mở Zero: `uv run dung\\chay.py [cai-dat | mo | cuu-mat-khau <tên> | cuu-hai-lop <tên>] [--thu | --goc <đường> --chia <đường>]`.

Tệp này chỉ đọc cờ, chọn đúng MỘT gốc dữ liệu và MỘT thư mục chìa, rồi gọi vào `loi\\may_chu\\`. Nó không mở kho, không
lấy khoá, không dựng nơi dữ liệu. Không đọc đường nào từ cấu hình hay biến của hệ điều hành.

- Không cờ: gốc thật và thư mục chìa thật của máy anh.
- `--thu`: đúng một đường của gốc thử, viết sẵn ở dưới, kèm thư mục chìa riêng của nó. Một lần chạy riêng: không
  tiến trình nào cầm cả gốc thật lẫn gốc thử. Kho có phải kho thử không do tầng kho quyết, không do cờ này.
- `--goc` và `--chia` (phải đủ cả hai, không đi cùng `--thu`): chạy thử bằng tay trên hai thư mục khác.
- `cai-dat`: bước cài đặt tại máy, chạy một lần trước lần mở đầu tiên.
- Không lệnh (hay `chay`): chạy máy chủ, đứng chờ ở cổng tại máy và cổng ngoài tới khi anh bấm Ctrl+C.
- `mo`: khi máy chủ đang chạy, mở Zero trong trình duyệt của máy này với dấu tại máy (đọc chìa tại máy, đổi lấy mã
  dùng một lần). Chạy với đúng các cờ gốc dữ liệu của lần chạy máy chủ.
- `cuu-mat-khau <tên đăng nhập>`: lệnh cứu tại máy khi quên mật khẩu. Mật khẩu mới được HỎI (gõ không hiện), không
  nhận qua dòng lệnh. `cuu-hai-lop <tên đăng nhập>`: tắt xác thực hai lớp của người đó khi mất điện thoại và hết mã
  dự phòng. Tên có khoảng trắng thì để trong ngoặc kép. Cả hai gọi hàm cứu có sẵn của tầng đăng nhập.
"""

import argparse
import sys
from pathlib import Path

KHO_CODE = Path(__file__).resolve().parents[1]
GOC_THAT, CHIA_THAT = Path("D:/ZeroDuLieu"), Path("D:/ZeroChia")
GOC_THU, CHIA_THU = Path("D:/ZeroDuLieu-thu"), Path("D:/ZeroChia-thu")


LENH_CUU = ("cuu-mat-khau", "cuu-hai-lop")


def _doc_co(argv):
    doc = argparse.ArgumentParser(prog="chay.py", description="Mở Zero, cài đặt lần đầu, hoặc cứu tài khoản tại máy.")
    doc.add_argument("lenh", nargs="?", choices=("chay", "cai-dat", "mo", *LENH_CUU), default="chay")
    doc.add_argument("ten", nargs="?", help="tên đăng nhập, chỉ cho hai lệnh cứu")
    doc.add_argument("--thu", action="store_true", help="dùng gốc dữ liệu thử")
    doc.add_argument("--goc", help="gốc dữ liệu khác, viết đúng từng chữ như trên đĩa")
    doc.add_argument("--chia", help="thư mục chìa đi cùng --goc, nằm ngoài gốc dữ liệu")
    co = doc.parse_args(argv)
    if (co.goc is None) != (co.chia is None):
        doc.error("--goc và --chia phải đi cùng nhau")
    if co.thu and co.goc is not None:
        doc.error("--thu không đi cùng --goc, --chia: mỗi lần chạy một gốc")
    if co.ten is not None and co.lenh not in LENH_CUU:
        doc.error("chỉ hai lệnh cứu nhận tên đăng nhập")
    return co


def chon_noi(argv) -> tuple[str, Path, Path]:
    """(lệnh, gốc dữ liệu, thư mục chìa) theo cờ. Cờ sai thì dừng với lời của bộ đọc cờ."""
    co = _doc_co(argv)
    if co.thu:
        return co.lenh, GOC_THU, CHIA_THU
    if co.goc is not None:
        return co.lenh, Path(co.goc), Path(co.chia)
    return co.lenh, GOC_THAT, CHIA_THAT


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    lenh, goc, chia = chon_noi(argv)
    if str(KHO_CODE) not in sys.path:
        sys.path.insert(0, str(KHO_CODE))
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    if lenh == "cai-dat":
        from loi.may_chu import cai_dat

        return cai_dat.chay(goc, chia)
    if lenh == "mo":
        from loi.may_chu import mo_tai_may

        return mo_tai_may.mo(goc, chia)
    from loi.may_chu import khoi_dong

    if lenh in LENH_CUU:
        return khoi_dong.cuu(goc, chia, lenh, _doc_co(argv).ten)
    return khoi_dong.chay(goc, chia)


if __name__ == "__main__":
    raise SystemExit(main())
