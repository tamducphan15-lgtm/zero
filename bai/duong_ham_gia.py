"""Tailscale và cloudflared giả cho bài kiểm: đọc kịch bản ở tệp JSON (biến GIA_HAM), ghi lại mọi lần được gọi. Không mở gì ra mạng."""
import json
import os
import sys
import time

TEP = os.environ["GIA_HAM"]
kb = json.load(open(TEP, encoding="utf-8"))
ten, lenh = sys.argv[1], sys.argv[2:]
with open(TEP + ".so", "a", encoding="utf-8") as f:
    f.write(json.dumps({"ten": ten, "lenh": lenh, "ma": os.environ.get("TUNNEL_TOKEN", "")}) + "\n")
if ten == "tailscale":
    if lenh[:2] == ["status", "--json"]:
        print(json.dumps(kb["status"]))
    elif lenh[:3] == ["serve", "status", "--json"]:
        print(json.dumps(kb.get("serve", {})))
    elif "off" not in lenh and kb.get("can_bat"):
        print("Serve is not enabled on your tailnet.\nTo enable, visit:\n\n  https://login.tailscale.com/f/serve?node=abc\n")
        sys.exit(1)
    sys.exit(0)
for dong in kb["dong"]:
    print(dong, file=sys.stderr, flush=True)
if kb.get("tat"):
    sys.exit(1)
time.sleep(120)
