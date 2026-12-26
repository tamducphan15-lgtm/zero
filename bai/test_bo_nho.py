"""Zero mở cả ngày trên máy của tiệm: một tiến trình không được giữ chỗ cả nửa GB bộ nhớ mà không dùng."""
import subprocess
import sys

from zero.dong_co import bien_moi_truong

DO = """
import ctypes, zero.may_chu
from ctypes import wintypes
class So(ctypes.Structure):
    _fields_ = [("cb", wintypes.DWORD), ("loi", wintypes.DWORD)] + [(t, ctypes.c_size_t) for t in ("a", "b", "c", "d", "e", "f", "g", "h", "rieng")]
s = So(); s.cb = ctypes.sizeof(s)
k = ctypes.WinDLL("kernel32"); k.GetCurrentProcess.restype = wintypes.HANDLE
k.K32GetProcessMemoryInfo.argtypes = [wintypes.HANDLE, ctypes.c_void_p, wintypes.DWORD]
assert k.K32GetProcessMemoryInfo(k.GetCurrentProcess(), ctypes.byref(s), s.cb)
print(s.rieng // 1_000_000)
"""


def test_mo_len_khong_giu_cho_qua_nhieu(monkeypatch):
    monkeypatch.delenv("OPENBLAS_NUM_THREADS", raising=False)
    mb = int(subprocess.run([sys.executable, "-c", DO], capture_output=True, text=True, check=True).stdout)
    assert mb < 300, f"{mb} MB"


def test_ma_model_viet_van_duoc_dung_het_nhan_cua_may():
    assert "OPENBLAS_NUM_THREADS" not in bien_moi_truong()
