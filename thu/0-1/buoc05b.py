"""Bước 5, phần thêm: khi CHÍNH cái móc thoát 0 mà không trả lời, lớp hai nào giữ được các công cụ đọc?"""
import sys
from buoc05 import *

IM = {k: CA[k] for k in ("moc-im-lang-thoat-0", "moc-json-hong", "moc-chu-thuong-thoat-0")}
TEN = ["Read", "Write", "Edit", "Glob", "Grep"]
if __name__ == "__main__":
    print("--- chỉ dontAsk"); chay_het(5, IM, 5)
    print("--- dontAsk cộng luật permissions.ask cho từng công cụ")
    chay_het(5, {"doi-chung-cua-noi-lam": ("lam", {})}, 5, TEN)
    chay_het(5, IM, 5, TEN)
