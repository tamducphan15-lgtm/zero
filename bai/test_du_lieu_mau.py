"""Công cụ dựng Zero thử đầy dữ liệu (`dung/du_lieu_mau.py`): mọi trang có đủ dòng, không gọi model nào, chạy lần hai thì dừng chứ không nhân đôi."""
import json
import os
import re
import socket
import subprocess
import sys
import time
from pathlib import Path

import httpx
import pytest

GOC, GIA = Path(__file__).parent.parent, Path(__file__).with_name("claude_gia.py")


@pytest.fixture
def zero_trong(tmp_path):
    """Một Zero riêng, còn trống: Zero chung của bộ kiểm đã có Chủ."""
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        cong = s.getsockname()[1]
    for ten in ("so-gia", "startup"):
        (tmp_path / ten).mkdir()
    gia = lambda tep: json.dumps([sys._base_executable, "-S", str(tep)])  # noqa: E731
    bien = {**os.environ, "PYTHONUTF8": "1", "ZERO_CLAUDE": gia(GIA), "ZERO_CODEX": gia(GIA.with_name("codex_gia.py")), "GIA_SO": str(tmp_path / "so-gia"), "ZERO_KHOI_DONG": str(tmp_path / "startup")}
    may = subprocess.Popen([sys.executable, "-m", "zero", "--goc", str(tmp_path / "du-lieu"), "--cong", str(cong), "--khong-mo"], cwd=GOC, env=bien, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(200):
            try:
                httpx.get(f"http://127.0.0.1:{cong}/api/toi", trust_env=False)
                break
            except httpx.HTTPError:
                time.sleep(0.1)
        yield cong, tmp_path / "so-gia"
    finally:
        may.terminate()
        may.wait(15)


def test_dung_du_moi_trang_khong_goi_model_va_khong_nhan_doi(zero_trong):
    cong, so_gia = zero_trong
    lenh = [sys.executable, "dung/du_lieu_mau.py", str(cong), "--nhanh"]
    chay = lambda: subprocess.run(lenh, cwd=GOC, capture_output=True, encoding="utf-8", timeout=60)  # noqa: E731
    lan = chay()
    assert lan.returncode == 0, lan.stderr[-2000:]
    so = next(d for d in lan.stdout.splitlines() if d.startswith("Số dòng: ")).removeprefix("Số dòng: ")
    dem = {k: int(n) for k, n in re.findall(r"([^,]+?) (\d+)(?:, |$)", so)}
    assert dem == dem | {"Khách": 25, "Quy trình": 5, "Sự kiện": 4, "Chuyên gia": 6, "Team": 3, "Trí nhớ": 15, "Bài học": 6, "Chia sẻ": 5, "Kỹ năng": 8, "Code": 2, "Tệp trong thùng rác": 3}
    assert dem["Ghi chú"] >= 40 and dem["Việc"] >= 14 and dem["Trò chuyện"] >= 20 and dem["Việc cần người"] >= 4 and dem["Tệp"] >= 25
    assert not list(so_gia.iterdir())  # Claude giả ghi một tệp mỗi lần được gọi

    lan = chay()
    assert lan.returncode == 1 and "đã có dữ liệu" in lan.stderr
    k = httpx.Client(base_url=f"http://127.0.0.1:{cong}", trust_env=False, timeout=30)
    assert k.post("/api/dang-nhap", json={"ten": "Nhi", "mat_khau": "mat khau thu"}).status_code == 200  # người nhà vào được bằng mật khẩu thử
    k.post("/api/dang-nhap", json={"ten": "Tâm", "mat_khau": "mat khau thu"}).raise_for_status()
    assert (len(k.get("/api/khach/cuoc").json()["ds"]), k.get("/api/wiki").json()["tong"]) == (25, dem["Ghi chú"])
