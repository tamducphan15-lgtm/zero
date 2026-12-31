#!/bin/sh
# Cài Zero trên Mac và Linux. Mở Terminal rồi dán một dòng:
#   curl -fsSL https://raw.githubusercontent.com/tamducphan15-lgtm/zero/main/cai.sh | sh
# Tự cài uv nếu máy chưa có, lấy Zero về, tạo biểu tượng rồi mở. Không cần quyền quản trị. Chạy lại lúc nào cũng được, dữ liệu giữ nguyên.
set -eu
KHO="${ZERO_KHO:-https://github.com/tamducphan15-lgtm/zero.git}"
# Mọi thứ nằm trong một thư mục Zero: ngoài cùng là tài liệu, phần của máy ở he-thong. Đặt sẵn biến ZERO_NHA là thư mục đó thì không hỏi. Mac không để trong Documents: chương trình tự mở cùng máy không được vào đó.
if [ "$(uname)" = Darwin ]; then CU="$HOME/Library/Application Support/Zero-ma"; SAN="$HOME/Zero"; else CU="$HOME/.local/share/zero-ma"; SAN="$HOME/Documents/Zero"; [ -d "$HOME/Documents" ] || SAN="$HOME/Zero"; fi
PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:$PATH"; export PATH
noi() { printf '  %s\n' "$1"; }
hong() { printf '\n  Chưa cài được Zero. %s\n\n' "$1" >&2; exit 1; }
printf '\n  Cài Zero, trợ lý AI chạy trên máy của bạn\n\n'
if [ -d "${ZERO_NHA:-}/.git" ]; then NHA="$ZERO_NHA"
elif [ -n "${ZERO_NHA:-}" ]; then NHA="$ZERO_NHA/he-thong/ma"
elif [ -d "$CU/.git" ]; then NHA="$CU"; noi "Máy này đã có Zero ở $CU"
else
  noi "Zero và tài liệu của bạn sẽ nằm trong một thư mục: $SAN"
  CHON=''; if (: </dev/tty) 2>/dev/null; then printf '  Bấm Enter để dùng chỗ này, hoặc gõ chỗ khác: '; read -r CHON </dev/tty || CHON=''; fi
  case "$CHON" in '') ;; /*/Zero|/Zero) SAN="$CHON" ;; /*) SAN="${CHON%/}/Zero" ;; *) hong 'Cần đường dẫn đầy đủ, bắt đầu bằng dấu /. Chạy lại rồi gõ lại.' ;; esac
  NHA="$SAN/he-thong/ma"
fi
HT="$(dirname "$NHA")"; CONG="$HT/du-lieu/cong-cu"
if [ "$(basename "$HT")" = he-thong ]; then UV_PYTHON_INSTALL_DIR="$CONG/python"; PATH="$CONG:$PATH"; export UV_PYTHON_INSTALL_DIR PATH; fi
mkdir -p "$HT"
if ! command -v git >/dev/null 2>&1 || { [ "$(uname)" = Darwin ] && ! xcode-select -p >/dev/null 2>&1; }; then
  [ "$(uname)" = Darwin ] && { xcode-select --install >/dev/null 2>&1 || true; hong 'Máy cần bộ công cụ của Apple. Bấm Install ở hộp vừa hiện, đợi xong rồi chạy lại.'; }
  hong 'Máy chưa có git. Cài bằng trình quản lý gói của máy, ví dụ: sudo apt install git, rồi chạy lại.'
fi
if ! command -v uv >/dev/null 2>&1; then noi 'Đang cài uv, chương trình lo phần Python...'; [ -z "${UV_PYTHON_INSTALL_DIR:-}" ] || { UV_UNMANAGED_INSTALL="$CONG"; export UV_UNMANAGED_INSTALL; }; curl -LsSf https://astral.sh/uv/install.sh | sh >/dev/null 2>&1 || hong 'Cài uv không xong. Xem https://docs.astral.sh/uv rồi chạy lại.'; fi
if [ -d "$NHA/.git" ]; then noi 'Đang lấy bản mới...'; git -C "$NHA" pull -q --ff-only || hong 'Lấy bản mới không xong. Kiểm tra mạng rồi chạy lại.'
else noi 'Đang tải Zero...'; git clone -q "$KHO" "$NHA" || hong 'Tải Zero không xong. Kiểm tra mạng rồi chạy lại.'; fi
cd "$NHA"
noi 'Đang chuẩn bị thư viện, lần đầu mất vài phút...'
uv sync --locked -q --no-dev || hong 'Chuẩn bị thư viện không xong. Kiểm tra mạng rồi chạy lại.'
uv run --locked --no-dev python -m zero.cai_dat || hong 'Tạo biểu tượng không xong.'
[ -n "${ZERO_KHONG_MO:-}" ] || sh zero.sh
printf '\n  Xong. Zero đang mở trong trình duyệt. Lần sau mở bằng biểu tượng Zero.\n\n'
