#!/bin/bash
# Bộ cài cho macOS, Linux và WSL2. Chạy lại để cập nhật phần mặc định, dữ liệu giữ nguyên.
# --chuan-bi: phần cần quyền root trong WSL, do CAI-DAT-WINDOWS.bat gọi.
cd "$(dirname "$0")" || exit 1
# Trong WSL, bỏ chương trình của Windows ra khỏi PATH để không nhận nhầm claude bản Windows
if [ -n "$WSL_DISTRO_NAME" ]; then PATH="$(printf %s "$PATH" | tr : '\n' | grep -v '^/mnt/' | paste -sd: -)"; fi
export PATH="$HOME/.local/bin:$PATH"
CAN_BAN="2.1.345"

dung() { echo; echo "CHƯA CÀI ĐƯỢC: $1"; [ -t 0 ] && [ -z "$TRONG_WINDOWS" ] && read -rp "Nhấn Enter để đóng."; exit 1; }
root() { if [ "$(id -u)" = 0 ]; then "$@"; else sudo "$@"; fi; }

goi_linux() {
  local thieu=()
  for x in git python3 curl socat bwrap; do command -v $x >/dev/null || thieu+=("${x/bwrap/bubblewrap}"); done
  if command -v apt-get >/dev/null && ! python3 -c 'import ensurepip' 2>/dev/null; then thieu+=(python3-venv); fi
  if [ ${#thieu[@]} -gt 0 ]; then
    echo "Cài thêm: ${thieu[*]} (có thể hỏi mật khẩu máy)"
    if command -v apt-get >/dev/null; then root apt-get update -qq && root apt-get install -y -qq "${thieu[@]}" >/dev/null
    elif command -v dnf >/dev/null; then root dnf install -y -q "${thieu[@]}"
    elif command -v pacman >/dev/null; then root pacman -Sy --noconfirm --needed "${thieu[@]/python3/python}"
    else dung "không biết cách cài ${thieu[*]} trên bản Linux này."
    fi || dung "cài ${thieu[*]} bị lỗi."
  fi
  # Ubuntu mới chặn bwrap. Mở riêng cho bwrap theo hướng dẫn của Claude Code.
  if ! bwrap --ro-bind / / --unshare-user true 2>/dev/null && [ "$(sysctl -n kernel.apparmor_restrict_unprivileged_userns 2>/dev/null)" = 1 ]; then
    echo "Mở quyền cho sandbox (bwrap) trong AppArmor"
    printf 'abi <abi/4.0>,\ninclude <tunables/global>\n\nprofile bwrap /usr/bin/bwrap flags=(unconfined) {\n  userns,\n  include if exists <local/bwrap>\n}\n' |
      root tee /etc/apparmor.d/bwrap >/dev/null && root systemctl reload apparmor
  fi
}

if [ "$1" = "--chuan-bi" ]; then
  goi_linux
  if ! getent passwd 1000 >/dev/null; then
    useradd -m -u 1000 -s /bin/bash troly || dung "không tạo được người dùng trong Linux."
    grep -qs '^\[user\]' /etc/wsl.conf || printf '\n[user]\ndefault=troly\n' >> /etc/wsl.conf
  fi
  exit 0
fi

echo "=== CÀI TRỢ LÝ ==="
case "$(uname)" in
  Darwin)
    if ! xcode-select -p >/dev/null 2>&1; then
      echo "Máy cần Command Line Tools của Apple. Bấm Install trong cửa sổ vừa hiện, rồi chờ (5-15 phút)..."
      xcode-select --install >/dev/null 2>&1
      until xcode-select -p >/dev/null 2>&1; do sleep 5; done
    fi ;;
  Linux)
    if grep -qi microsoft /proc/version && ! uname -r | grep -qi wsl2; then dung "đang là WSL 1, cần WSL 2. Hãy chạy CAI-DAT-WINDOWS.bat."; fi
    goi_linux
    bwrap --ro-bind / / --unshare-user true 2>/dev/null || dung "sandbox (bwrap) không chạy được trên máy này." ;;
  *) dung "hệ điều hành này chưa được hỗ trợ. Trên Windows hãy chạy CAI-DAT-WINDOWS.bat." ;;
esac

du_ban() { [ "$(printf '%s\n%s\n' "$CAN_BAN" "$(claude --version 2>/dev/null | cut -d' ' -f1)" | sort -t. -k1,1n -k2,2n -k3,3n | head -1)" = "$CAN_BAN" ]; }
if ! command -v claude >/dev/null; then
  echo "Cài Claude Code..."
  curl -fsSL https://claude.ai/install.sh | bash || dung "không tải được Claude Code. Kiểm tra mạng rồi chạy lại."
fi
if ! du_ban; then echo "Cập nhật Claude Code..."; claude update; fi
du_ban || dung "cần Claude Code từ bản $CAN_BAN."

PY=python3; [ -x /usr/bin/python3 ] && PY=/usr/bin/python3
$PY -c 'import sys; sys.exit(sys.version_info < (3, 9))' || dung "cần Python từ bản 3.9."
$PY mac-dinh/cai-dat.py || dung "xem dòng báo lỗi phía trên."

if [ -z "$TRONG_WINDOWS" ]; then
  if [ "$(uname)" = Darwin ]; then echo "Mở bằng biểu tượng \"Tro ly\" ngoài màn hình."; else echo "Mở bằng lệnh: ${TRO_LY:-~/tro-ly-ai}/canh-giu/mo"; fi
  [ -t 0 ] && read -rp "Nhấn Enter để đóng."
fi
exit 0
