#!/bin/sh
# Cài Zero trên Mac và Linux. Mở Terminal rồi dán một dòng:
#   curl -fsSL https://raw.githubusercontent.com/tamducphan15-lgtm/zero/main/cai.sh | sh
# Tự cài uv nếu máy chưa có, lấy Zero về, tạo biểu tượng rồi mở. Không cần quyền quản trị. Chạy lại lúc nào cũng được, dữ liệu giữ nguyên.
set -eu
KHO="${ZERO_KHO:-https://github.com/tamducphan15-lgtm/zero.git}"
if [ "$(uname)" = Darwin ]; then NHA="${ZERO_NHA:-$HOME/Library/Application Support/Zero-ma}"; else NHA="${ZERO_NHA:-$HOME/.local/share/zero-ma}"; fi
PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:$PATH"; export PATH
noi() { printf '  %s\n' "$1"; }
hong() { printf '\n  Chưa cài được Zero. %s\n\n' "$1" >&2; exit 1; }
printf '\n  Cài Zero, trợ lý AI chạy trên máy của bạn\n\n'
if ! command -v git >/dev/null 2>&1 || { [ "$(uname)" = Darwin ] && ! xcode-select -p >/dev/null 2>&1; }; then
  [ "$(uname)" = Darwin ] && { xcode-select --install >/dev/null 2>&1 || true; hong 'Máy cần bộ công cụ của Apple. Bấm Install ở hộp vừa hiện, đợi xong rồi chạy lại.'; }
  hong 'Máy chưa có git. Cài bằng trình quản lý gói của máy, ví dụ: sudo apt install git, rồi chạy lại.'
fi
if ! command -v uv >/dev/null 2>&1; then noi 'Đang cài uv, chương trình lo phần Python...'; curl -LsSf https://astral.sh/uv/install.sh | sh >/dev/null 2>&1 || hong 'Cài uv không xong. Xem https://docs.astral.sh/uv rồi chạy lại.'; fi
if [ -d "$NHA/.git" ]; then noi 'Đang lấy bản mới...'; git -C "$NHA" pull -q --ff-only || hong 'Lấy bản mới không xong. Kiểm tra mạng rồi chạy lại.'
else noi 'Đang tải Zero...'; git clone -q "$KHO" "$NHA" || hong 'Tải Zero không xong. Kiểm tra mạng rồi chạy lại.'; fi
cd "$NHA"
noi 'Đang chuẩn bị thư viện, lần đầu mất vài phút...'
uv sync --locked -q --no-dev || hong 'Chuẩn bị thư viện không xong. Kiểm tra mạng rồi chạy lại.'
uv run --locked --no-dev python -m zero.cai_dat || hong 'Tạo biểu tượng không xong.'
[ -n "${ZERO_KHONG_MO:-}" ] || sh zero.sh
printf '\n  Xong. Zero đang mở trong trình duyệt. Lần sau mở bằng biểu tượng Zero.\n\n'
