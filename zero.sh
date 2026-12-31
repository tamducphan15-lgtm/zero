#!/bin/sh
# Mở Zero trên Mac và Linux. Thả người canh (zero/canh.py) chạy ngầm rồi thoát ngay.
cd "$(dirname "$0")" || exit 1
PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:$PATH"; export PATH
UV_NO_DEV=1; export UV_NO_DEV
HT="$(dirname "$PWD")"  # Zero gom trong một thư mục: tệp tạm và Python tải về cũng nằm trong he-thong
if [ "$(basename "$HT")" = he-thong ]; then
  mkdir -p "$HT/tam"; TMPDIR="$HT/tam"; UV_PYTHON_INSTALL_DIR="$HT/du-lieu/cong-cu/python"; PATH="$HT/du-lieu/cong-cu:$PATH"; export TMPDIR UV_PYTHON_INSTALL_DIR PATH
fi
if ! command -v uv >/dev/null 2>&1; then cat zero/thieu-uv.txt; exit 1; fi
uv run --locked python -m zero.canh "$@" && exit 0
[ -f ve-ban-cu.sh ] && sh ve-ban-cu.sh && rm -f ve-ban-cu.sh && ZERO_MO_LAI=1 exec sh zero.sh "$@"
echo "Zero không mở được. Gửi dòng lỗi ở trên cho người viết code. Dữ liệu vẫn còn nguyên."
exit 1
