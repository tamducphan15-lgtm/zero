"""Thử Zalo Bot cho phiếu 0.6. Anh tự chạy, mã bot nằm trong biến môi trường ZALO_BOT_TOKEN.

  python thu_zalo_bot.py kiem              hỏi Zalo xem mã bot có đúng không
  python thu_zalo_bot.py nghe              nghe 10 phút, chỉ ghi, không trả lời
  python thu_zalo_bot.py nghe --tra-loi    nghe và trả lời đúng cuộc chat vừa nhắn

Không in mã bot, không ghi nội dung tin, tên người hay mã người đầy đủ.
Chỉ dùng thư viện có sẵn của Python.
"""
import argparse
import hashlib
import json
import os
import pathlib
import sys
import time
import urllib.error
import urllib.request

HANG = "https://bot-api.zaloplatforms.com"
KET_QUA = pathlib.Path(__file__).resolve().parent / "ket-qua"


def goc_goi():
    """Chỉ đổi được sang máy giả trên chính máy này, để diễn tập."""
    gia = os.environ.get("ZALO_BOT_MAY_GIA", "")
    return gia if gia.startswith("http://127.0.0.1:") else HANG


def goi(ma, ten, than=None, cho=40):
    yc = urllib.request.Request(
        f"{goc_goi()}/bot{ma}/{ten}",
        data=json.dumps(than or {}).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(yc, timeout=cho) as tra:
            return json.loads(tra.read().decode("utf-8"))
    except urllib.error.HTTPError as loi:
        try:
            return json.loads(loi.read().decode("utf-8"))
        except ValueError:
            return {"ok": False, "error_code": loi.code}
    except (urllib.error.URLError, TimeoutError, ValueError, OSError) as loi:
        # Không in nguyên lỗi: địa chỉ gọi có chứa mã bot.
        return {"ok": False, "error_code": 0, "description": type(loi).__name__}


def rut(ma_so):
    """Mã rút gọn: cùng người thì cùng mã, không lần ngược ra mã thật."""
    return hashlib.sha256(str(ma_so).encode()).hexdigest()[:6] if ma_so else None


def mo_ta(su_kien):
    tin = su_kien.get("message") or {}
    nguoi, chat = tin.get("from") or {}, tin.get("chat") or {}
    chu = tin.get("text") or tin.get("caption") or ""
    return {
        "su_kien": su_kien.get("event_name"),
        "loai_chat": chat.get("chat_type"),
        "ma_nguoi_gui": rut(nguoi.get("id")),
        "ma_chat": rut(chat.get("id")),
        "nguoi_khac_chat": bool(nguoi.get("id")) and nguoi.get("id") != chat.get("id"),
        "so_chu": len(chu),
        "co_chu_a_cong": "@" in chu,
        "cac_truong": sorted(tin),
    }


def kiem(ma):
    tra = goi(ma, "getMe")
    if not tra.get("ok"):
        print("KHÔNG ĐẠT. Zalo trả mã lỗi:", tra.get("error_code"), tra.get("description", ""))
        return 1
    bot = tra.get("result") or {}
    print("ĐẠT. Mã bot dùng được. Zalo trả về:")
    for khoa in sorted(bot):
        if khoa != "id":
            print("  ", khoa, "=", bot[khoa])
    return 0


def nghe(ma, phut, tra_loi):
    KET_QUA.mkdir(exist_ok=True)
    tep = KET_QUA / time.strftime("zalo-bot-%Y%m%d-%H%M%S.jsonl")
    het, so, da_thay, hong = time.time() + phut * 60, 0, set(), 0
    print(f"Đang nghe {phut} phút. Nhắn cho bot đi. Bấm Ctrl+C để dừng.")
    try:
        while time.time() < het:
            cho = max(1, min(30, int(het - time.time())))
            tra = goi(ma, "getUpdates", {"timeout": str(cho)}, cho + 10)
            if not tra.get("ok"):
                if tra.get("error_code") == 408:  # hết giờ chờ, không có tin mới
                    hong = 0
                    continue
                hong += 1
                print("Lỗi:", tra.get("error_code"), tra.get("description", ""))
                if tra.get("error_code") == 401 or hong >= 5:
                    print("Dừng. Kiểm lại mã bot, hoặc bot đã đặt webhook.")
                    return 1
                time.sleep(3)
                continue
            hong = 0
            ds = tra.get("result") or []
            for sk in ds if isinstance(ds, list) else [ds]:
                tin = sk.get("message") or {}
                if tin.get("message_id") in da_thay:
                    continue
                da_thay.add(tin.get("message_id"))
                so += 1
                dong = {"so": so, "luc": time.strftime("%H:%M:%S"), **mo_ta(sk)}
                with tep.open("a", encoding="utf-8") as f:
                    f.write(json.dumps(dong, ensure_ascii=False) + "\n")
                print(
                    f"[{so}] {dong['su_kien']} | {dong['loai_chat']} | người {dong['ma_nguoi_gui']}"
                    f" | chat {dong['ma_chat']} | có @: {'có' if dong['co_chu_a_cong'] else 'không'}"
                )
                print("     các trường:", ", ".join(dong["cac_truong"]))
                chat_id = (tin.get("chat") or {}).get("id")
                if tra_loi and chat_id and not (tin.get("from") or {}).get("is_bot"):
                    gui = goi(ma, "sendMessage", {
                        "chat_id": chat_id,
                        "text": f"Tin tự động từ bot thử: đã nhận tin số {so}, người gửi mã {dong['ma_nguoi_gui']}.",
                    })
                    print("     trả lời:", "được" if gui.get("ok") else f"lỗi {gui.get('error_code')}")
    except KeyboardInterrupt:
        pass
    print(f"Xong. Nhận {so} tin." + (f" Đã ghi: {tep}" if so else " Không ghi tệp nào."))
    return 0


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser()
    p.add_argument("viec", choices=["kiem", "nghe"])
    p.add_argument("--phut", type=float, default=10)
    p.add_argument("--tra-loi", action="store_true")
    a = p.parse_args()
    ma = os.environ.get("ZALO_BOT_TOKEN", "").strip()
    if not ma:
        print("Chưa có mã bot. Đặt biến ZALO_BOT_TOKEN trước, xem phieu\\anh-nop-ho-so.md.")
        return 2
    return kiem(ma) if a.viec == "kiem" else nghe(ma, a.phut, a.tra_loi)


if __name__ == "__main__":
    sys.exit(main())
