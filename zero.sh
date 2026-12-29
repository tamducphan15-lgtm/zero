#!/bin/sh
# Mở Zero trên Mac và Linux. Thả người canh (zero/canh.py) chạy ngầm rồi thoát ngay.
cd "$(dirname "$0")" || exit 1
PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:$PATH"; export PATH
UV_NO_DEV=1; export UV_NO_DEV
if ! command -v uv >/dev/null 2>&1; then cat zero/thieu-uv.txt; exit 1; fi
uv run --locked python -m zero.canh "$@" && exit 0
[ -f ve-ban-cu.sh ] && sh ve-ban-cu.sh && rm -f ve-ban-cu.sh && ZERO_MO_LAI=1 exec sh zero.sh "$@"
echo "Zero không mở được. Gửi dòng lỗi ở trên cho người viết code. Dữ liệu vẫn còn nguyên."
exit 1
