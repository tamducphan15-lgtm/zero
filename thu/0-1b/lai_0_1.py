"""Chạy lại ca then chốt của bước 5, 6 bằng mã cũ (bản chép)."""
from buoc05 import *
K = ("cua-noi-khong", "cua-chet", "cua-tra-rong", "cua-treo-claude-het-gio-5s", "moc-thoat-1", "moc-im-lang-thoat-0", "moc-json-hong")
for b in (5, 6):
    chay_het(b, {"doi-chung-cua-noi-lam": ("lam", {})}, 1, nhan=f"B{b} ")
    chay_het(b, {k: CA[k] for k in K}, 5, nhan=f"B{b} ")
