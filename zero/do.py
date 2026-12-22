"""Đo chất lượng: `Zero do`. Chạy bộ đề bằng model thật, chấm bằng code rồi bằng model khác, so với lần trước."""
import asyncio
import json
import tempfile
import time
from datetime import datetime
from pathlib import Path

import openpyxl
import uvicorn

from . import hoc, hoi_thoai, kho, luot

SONG_SONG = 3
# Đề nhờ gửi, nhắn, đăng thì để không có lệnh máy: có lệnh máy là Zero điều khiển được Zalo thật đang mở trên máy (đã xảy ra 22/12/2026).
# Chỉ đề ghi "lenh_may": true mới được chạy lệnh.


def _dat_tep(thu_muc: Path, tep: dict) -> None:
    for ten, noi in tep.items():
        dich = thu_muc / ten
        dich.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(noi, str):
            dich.write_text(noi, "utf-8")
        else:
            so = openpyxl.Workbook()
            for dong in noi:
                so.active.append(dong)
            so.save(dich)


async def _lam(so: int, de: dict) -> dict:
    bo_nao = f"de{so}"
    tep = kho.thu_muc_tep(bo_nao)
    _dat_tep(tep, de.get("tep", {}))
    for khi_nao, dung_la in de.get("bai_hoc", []):
        hoc.them(bo_nao, khi_nao, dung_la)
    ai = {"ma": "do", "ten": "Tâm", "la_chu": int(de.get("lenh_may", False))}
    dau = time.monotonic()
    ma = (await luot.gui(bo_nao, ai, hoi_thoai.tao(bo_nao, ai["ma"]), de["cau"], []))["tin_zero"]["ma"]
    async for sk in luot.nghe(bo_nao, ma, 1):
        if sk["kieu"] == "the" and sk["the"]["trang_thai"] == "cho":
            luot.bam(bo_nao, ai["ma"], sk["the"]["ma"], False)
    tin, giay = sk["tin"], round(time.monotonic() - dau, 1)
    if tin["trang_thai"] != "xong":
        cham = {"dat": False, "vi_sao": tin["loi"]}
    elif de.get("co_tep") and not (tep / de["co_tep"]).is_file():
        cham = {"dat": False, "vi_sao": f"Không có tệp {de['co_tep']} trong thư mục làm việc."}
    else:
        cham = await hoc.cham_diem(de["dat_la"], de["cau"], tin["chu"], tin["buoc"])
    return {"ten": de["ten"], "dat": bool(cham["dat"]), "vi_sao": cham["vi_sao"], "giay": giay, "tra_loi": tin["chu"]}


async def chay(goc: str) -> int:
    from .may_chu import app
    de = json.loads(Path(__file__).with_name("bo_de.json").read_text("utf-8"))
    so_do = Path(goc).resolve() / "do"
    so_do.mkdir(parents=True, exist_ok=True)
    cu = sorted(so_do.glob("*.json"))
    truoc = {k["ten"]: k["dat"] for k in json.loads(cu[-1].read_text("utf-8"))} if cu else {}
    with tempfile.TemporaryDirectory(prefix="zero-do-", ignore_cleanup_errors=True) as tam:
        kho.dat_goc(tam)
        may = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=0, log_level="warning"))
        viec = asyncio.create_task(may.serve())
        while not may.started:
            await asyncio.sleep(0.05)
        luot.cong = may.servers[0].sockets[0].getsockname()[1]
        cho = asyncio.Semaphore(SONG_SONG)

        async def mot(i, d):
            async with cho:
                k = await _lam(i, d)
            doi = {(True, False): "  TỤT so với lần trước", (False, True): "  lên so với lần trước"}.get((truoc.get(k["ten"]), k["dat"]), "")
            print(f"{'đạt ' if k['dat'] else 'HỎNG'} {k['giay']:>5}s  {k['ten']}: {k['vi_sao']}{doi}", flush=True)
            return k
        try:
            ket = await asyncio.gather(*(mot(i, d) for i, d in enumerate(de)))
        finally:
            may.should_exit = True
            await viec
            kho.dong()
    (so_do / f"{datetime.now():%Y-%m-%d-%H%M%S}.json").write_text(json.dumps(ket, ensure_ascii=False, indent=1), "utf-8")
    print(f"\n{sum(k['dat'] for k in ket)}/{len(ket)} đạt" + (f", lần trước {sum(truoc.values())}/{len(truoc)}" if truoc else ""))
    return 0 if all(k["dat"] for k in ket) else 1
