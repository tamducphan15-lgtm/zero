"""Đo dòng nghĩ bằng phiên viết thật (haiku): uv run --locked python dung/do_dong_nghi.py [tệp ghi kết quả]
Đưa từng đoạn nghĩ thật trong `bai/mau_nghi.json` qua đúng đường của một lượt, in dòng người đợi sẽ thấy cạnh đoạn gốc để đọc và chấm bằng mắt. Không nhịp đợi: in cả những dòng mà lượt thật bỏ qua vì chưa tới lượt hiện."""
import asyncio
import json
import sys
import tempfile
import time
from pathlib import Path

GOC = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(GOC))
from zero import dich_nghi, dong_co, kho, luot  # noqa: E402

GOI = {"ten": "Tâm", "minh": "em", "goi": "anh"}


async def mot_cau(c: dict) -> list[dict]:
    ra = []
    den = asyncio.Event()
    nhan: list[str] = []

    def ke(chu: str) -> None:
        nhan.append(chu)
    n = dich_nghi.NguoiDich("", ke, cau=c["cau"])
    goc_doi = n._doi

    async def doi(p):
        k = await goc_doi(p)
        asyncio.get_running_loop().call_soon(den.set)
        return k
    n._doi = doi
    for doan in c["nghi"]:
        gui, thang = [c for c in luot.HET_CAU.split(doan) if len(c) > 12], []
        if not ra and gui and dich_nghi.nen_dua_thang(dich_nghi.don(gui[0], **GOI)):
            thang.append(gui.pop(0))
        ra += [{"cau": c["ten"], "goc": doan, "hien": dich_nghi.don(x, **GOI), "qua": "thẳng"} for x in thang]
        if gui:
            nhan.clear()
            den.clear()
            dau = time.monotonic()
            n.them(" ".join(gui))
            await asyncio.wait_for(den.wait(), 30)
            await asyncio.sleep(0)
            y = dich_nghi.don(dich_nghi.ngan(nhan[0]), **GOI) if nhan else ""
            ra.append({"cau": c["ten"], "goc": doan, "hien": y if y and dich_nghi.sach(y) else "", "bi_loc": y, "qua": "viết lại", "giay": round(time.monotonic() - dau, 1)})
    n.dong()
    return ra


async def chinh() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tam:
        kho.goc = Path(tam)
        dong_co._bao_so = lambda *a: print("Tiền quy đổi:", a[-1].get("tien"), "đô") if a[0] == "chi_phi" else None
        ket = [d for ds in await asyncio.gather(*map(mot_cau, json.loads((GOC / "bai" / "mau_nghi.json").read_text("utf-8")))) for d in ds]
        await asyncio.sleep(0.5)
    for i, d in enumerate(ket):
        print(f"{i:3} {d['cau']} [{d['qua']}{' ' + str(d['giay']) + 's' if 'giay' in d else ''}] {d['hien'] or '(bỏ) ' + d.get('bi_loc', '')}")
    if len(sys.argv) > 1:
        Path(sys.argv[1]).write_text(json.dumps(ket, ensure_ascii=False, indent=1), "utf-8")


if __name__ == "__main__":
    asyncio.run(chinh())
