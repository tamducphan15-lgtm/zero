"""Đo phần tự nhớ bằng model thật trên câu mẫu: uv run python dung/do_tri_nho.py [model ...]. Không đụng dữ liệu của ai, sổ nằm ở thư mục tạm."""
import asyncio
import sys
import tempfile
import time
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent.parent / "bai")]
sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
from ca_tri_nho import BEN, THUONG  # noqa: E402
from zero import hoi_thoai, kho  # noqa: E402
from zero.mang import tri_nho  # noqa: E402

AI = {"ma": "do", "ten": "Bình"}


async def mot(cho, model, cau):
    if not tri_nho.dang_xem(cau):
        return None, 0
    async with cho:
        dau, bo = time.monotonic(), kho.ma_moi()
        hoi = hoi_thoai.them_tin(bo, hoi_thoai.tao(bo, "do"), "nguoi", cau)
        for d in await tri_nho.nhat(bo, AI, hoi, model):
            tri_nho._ghi_mot(bo, "do", hoi, "", d)
        return [f"{d['loai']} {d['ten']}: {d['chu']}" for d in tri_nho.tat_ca(bo, "do")["dieu"]], time.monotonic() - dau


async def do(model):
    cho = asyncio.Semaphore(6)
    ben, thuong = await asyncio.gather(asyncio.gather(*(mot(cho, model, c) for c, _ in BEN)), asyncio.gather(*(mot(cho, model, c) for c in THUONG)))
    dung = 0
    for (cau, phai), (ra, _) in zip(BEN, ben):
        co = any(phai.lower() in d.lower() for d in ra or [])
        dung += co
        if not co or len(ra) > 1:
            print(("SÓT  " if not co else "nhiều"), cau, "->", "bị lọc" if ra is None else ra)
    for cau, (ra, _) in zip(THUONG, thuong):
        if ra:
            print("THỪA ", cau[:80], "->", ra)
    giay = sorted(g for _, g in (*ben, *thuong) if g)
    print(f"{model}: nhớ đúng {dung}/{len(BEN)}, câu thường bị nhớ thừa {sum(bool(r) for r, _ in thuong)}/{len(THUONG)}, câu thường phải gọi model {sum(r is not None for r, _ in thuong)}/{len(THUONG)}, "
          f"một lần gọi giữa {giay[len(giay) // 2]:.1f}s, lâu nhất {giay[-1]:.1f}s")

with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tam:
    kho.dat_goc(tam)
    for m in sys.argv[1:] or [tri_nho.MODEL_NHE]:
        asyncio.run(do(m))
    kho.dong()
