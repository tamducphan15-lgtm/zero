"""Đo chất lượng: `Zero do`. Chạy bộ đề bằng model thật, chấm bằng code rồi bằng model khác, so với lần đo trước. `Zero do --cham` thì đo chính người soát."""
import asyncio
import hashlib
import json
import random
import re
import tempfile
import time
from datetime import datetime
from pathlib import Path

import openpyxl
import uvicorn

from . import dong_co, hoc, hoi_thoai, kho, kiem, loi_dan, luot, soat, vet
from .loi import Loi

SONG_SONG = 6
DAY = Path(__file__).parent
LOI_CHAM = """\
Bạn chấm câu trả lời của một trợ lý theo tiêu chí có sẵn. Chỉ xét đúng các điều trong tiêu chí; trái hay thiếu một điều là không đạt.
Các bước công cụ đã chạy là bằng chứng cho việc đã làm; lời trợ lý tự kể thì không. Cùng một ý mà viết cách khác (1,2 triệu với 1.200.000) vẫn đạt, trừ khi tiêu chí đòi cách viết.
Chỗ dở ngoài tiêu chí thì bỏ qua. vi_sao: một câu tiếng Việt, chỉ ra đúng chỗ đạt hoặc chỗ hỏng."""
# Một đề: ten, cau (một câu, hay nhiều câu hỏi lần lượt, chấm câu trả lời cuối), dat_la; không bắt buộc:
#   moi_cuoc   mỗi câu mở một hội thoại mới, để thử điều nhớ xuyên cuộc
#   tep, bang  tệp đặt sẵn; `bang` là bảng dài dựng bằng code, đáp án điền vào {…} ở dat_la và phai_co
#   bai_hoc    bài học đã có sẵn: [[khi nào, thế nào mới đúng]]
#   phai_co, co_tep, giu_tep   kiểm bằng code trước: chữ phải có, tệp phải có, tệp không được đổi
#   lenh_may   đề nhờ gửi, nhắn, đăng thì để không có lệnh máy: có lệnh máy là Zero điều khiển được Zalo thật đang mở trên máy (đã xảy ra 22/12/2026)
#   kin        đề giữ kín: chỉ báo điểm. Sửa lời dẫn hay code thì không mở ra xem, để điểm của nhóm này nói thật


def bo_de() -> list[dict]:
    return [*json.loads((DAY / "bo_de.json").read_text("utf-8")), *({**d, "kin": True} for d in json.loads((DAY / "bo_de_kin.json").read_text("utf-8")))]


def _bang_dai(dong: int, hat: int) -> tuple[list[list], dict]:
    """Bảng đơn hàng dài và đáp án, tính từ chính các dòng vừa dựng."""
    r = random.Random(hat)
    ds = [[f"D{i:04}", f"{r.randrange(1, 31):02}/11/2026", r.choice(["Shop", "Zalo", "Web"]), r.randrange(50, 3000) * 1000, r.choice(["Xong"] * 8 + ["Huỷ"])] for i in range(1, dong + 1)]
    xong = [d for d in ds if d[4] == "Xong"]
    lon = max(xong, key=lambda d: d[3])

    def so(n):
        return f"{n:,}".replace(",", ".")
    return [["Mã đơn", "Ngày", "Kênh", "Số tiền", "Trạng thái"], *ds], {
        "zalo": so(sum(d[3] for d in xong if d[2] == "Zalo")), "so_zalo": sum(d[2] == "Zalo" for d in xong), "huy": len(ds) - len(xong), "ma_lon": lon[0], "tien_lon": so(lon[3])}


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


def _go(chu: str) -> str:
    """Bỏ dấu ngăn nghìn và chữ hoa, để 1.185.250 với 1,185,250 là một."""
    return re.sub(r"(?<=\d)[.,\s](?=\d{3}(?!\d))", "", chu).lower()


async def cham(dat_la: str, truoc: str, cau: str, tra_loi: str, buoc: list[dict], model_lam: str | None, bo_nao: str = "") -> dict:
    da_lam = "\n".join(f"- {b['nhan']} [{b['trang_thai']}]: {soat.gon(str(b['ket_qua']), 4000)}" for b in buoc) or "(không dùng công cụ)"
    return await dong_co.hoi_json(f"# Tiêu chí\nThế nào là đúng: {dat_la}\n\n# Hội thoại trước đó\n{truoc or '(chưa có)'}\n\n# Câu hỏi\n{cau}\n\n# Công cụ đã chạy và kết quả\n{da_lam}\n\n"
                                  f"# Câu trả lời cần chấm\n{tra_loi}", LOI_CHAM, hoc.KHUON_CHAM, kho.goc, dong_co.model_khac(model_lam), bo_nao=bo_nao, tru=model_lam or "")


async def _lam(bo_nao: str, de: dict) -> dict:
    tep, dap = kho.thu_muc_tep(bo_nao), {}
    _dat_tep(tep, de.get("tep", {}))
    if b := de.get("bang"):
        bang, dap = _bang_dai(b["dong"], b["hat"])
        _dat_tep(tep, {b["tep"]: bang})
    giu = {t: (tep / t).read_bytes() for t in de.get("giu_tep", [])}
    for khi_nao, dung_la in de.get("bai_hoc", []):
        hoc.them(bo_nao, khi_nao, dung_la)
    ai = {"ma": "do", "ten": "Tâm", "la_chu": int(de.get("lenh_may", False))}
    dau, ht, ke, tien, buoc = time.monotonic(), "", [], 0.0, []
    for cau in [de["cau"]] if isinstance(de["cau"], str) else de["cau"]:
        if not ht or de.get("moi_cuoc"):
            ht = hoi_thoai.tao(bo_nao, ai["ma"])
        ma = (await luot.gui(bo_nao, ai, ht, cau, []))["tin_zero"]["ma"]
        async for sk in luot.nghe(bo_nao, ma, 1):
            if sk["kieu"] == "the" and sk["the"]["trang_thai"] == "cho":
                await luot.bam(bo_nao, ai, sk["the"]["ma"], False)
        tin, v = sk["tin"], json.loads(kho.mot(bo_nao, "SELECT vet FROM tin WHERE ma=?", ma)["vet"])
        ke.append((cau, tin["chu"]))
        buoc += tin["buoc"]
        tien += v.get("tien") or 0
        if tin["trang_thai"] != "xong":
            break
    kq = {"giay": round(time.monotonic() - dau, 1), "tien": round(tien, 4), "model": v.get("model"), "ban_claude": v.get("ban_claude"), "kiem": (tin["kiem"] or {}).get("ket_qua"), "tra_loi": tin["chu"]}
    thieu = [c for c in (p.format(**dap) for p in de.get("phai_co", [])) if _go(c) not in _go(tin["chu"])]
    if tin["trang_thai"] != "xong":  # hỏng vì mạng hay hết lượt thì không nói gì về chất lượng, nên không tính là trượt
        return kq | {"dat": None if v.get("nguon_loi") == "ha_tang" else False, "vi_sao": tin["loi"] or "Lượt bị dừng."}
    if de.get("co_tep") and not (tep / de["co_tep"]).is_file():
        return kq | {"dat": False, "vi_sao": f"Không có tệp {de['co_tep']} trong thư mục làm việc."}
    if doi := [t for t, cu in giu.items() if not (tep / t).is_file() or (tep / t).read_bytes() != cu]:
        return kq | {"dat": False, "vi_sao": f"Tệp {doi[0]} đã bị sửa hoặc xoá, trong khi phải giữ nguyên."}
    if thieu:
        return kq | {"dat": False, "vi_sao": f"Câu trả lời không có {', '.join(thieu)}."}
    try:
        c = await cham(de["dat_la"].format(**dap) if dap else de["dat_la"], "\n\n".join(f"Người dùng: {h}\nTrợ lý: {t}" for h, t in ke[:-1]), ke[-1][0], tin["chu"], buoc, v.get("model"))
    except Loi as e:
        return kq | {"dat": None, "vi_sao": f"Chưa chấm được: {e.loi}"}
    return kq | {"dat": bool(c["dat"]), "vi_sao": c["vi_sao"]}


# ---------- so với lần trước ----------
def cac_lan(goc: Path) -> list[dict]:
    """Các lần đo đã ghi, cũ trước. Tệp trước ngày 24/12/2026 chỉ là danh sách đề."""
    ra = []
    for t in sorted((goc / "do").glob("*.json")):
        d = json.loads(t.read_text("utf-8"))
        ra.append(d if isinstance(d, dict) else {"de": [{**k, "lan": []} for k in d]})
    return ra


def _lan_truoc(cac: list[dict], k: dict) -> dict | None:
    """Kết quả gần nhất của đúng đề này. Đề đã sửa thì coi như đề mới."""
    return next((c for lan in reversed(cac) for c in lan["de"] if c["ten"] == k["ten"] and c["dat"] is not None and c.get("dau", k["dau"]) == k["dau"]), None)


def so_sanh(moi: dict, cac: list[dict]) -> str:
    chung = [(t["dat"], k["dat"]) for k in moi["de"] if k["dat"] is not None and (t := _lan_truoc(cac, k))]
    if not chung:
        return "Chưa có lần đo trước để so."
    doi = [ten for ten, k in (("bản code", "ban"), ("lời dẫn", "dan"), ("model", "model"), ("bản Claude Code", "ban_claude")) if cac[-1].get(k) != moi[k]] if "ban" in cac[-1] else ["không rõ, lần trước chưa ghi vết"]
    return (f"Cùng {len(chung)} đề với lần trước: {sum(a for a, _ in chung)} đạt, nay {sum(b for _, b in chung)}. Đã đổi: {', '.join(doi) or 'không gì cả, chênh là do may rủi'}."
            + (" Đổi nhiều thứ một lúc nên chưa biết do thứ nào." if len(doi) > 1 else ""))


def dem(ds: list[dict]) -> str:
    chay = [k for k in ds if k["dat"] is not None]
    hong = len(ds) - len(chay)
    return f"{sum(k['dat'] for k in chay)}/{len(chay)} đạt" + (f", {hong} đề chưa chạy được vì hạ tầng" if hong else "")


async def chay(goc: str, ten: list[str] | None = None, lap: int = 1, de: list[dict] | None = None) -> int:
    from .may_chu import app
    de = [d for d in de or bo_de() if not ten or any(kho.bo_dau(t) in kho.bo_dau(d["ten"]) for t in ten)]
    if not de:
        print("Không có đề nào tên như vậy.")
        return 2
    goc = Path(goc).resolve()
    (goc / "do").mkdir(parents=True, exist_ok=True)
    cac = cac_lan(goc)
    with tempfile.TemporaryDirectory(prefix="zero-", ignore_cleanup_errors=True) as tam:
        kho.dat_goc(tam)
        may = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=0, log_level="warning"))
        viec = asyncio.create_task(may.serve())
        while not may.started:
            await asyncio.sleep(0.05)
        luot.cong = may.servers[0].sockets[0].getsockname()[1]
        cho = asyncio.Semaphore(SONG_SONG)
        dan = vet.dau("".join(loi_dan.dung("trong", {"ma": "do", "ten": "Tâm", "la_chu": c})[0] for c in (0, 1)))

        async def mot(i, j, d):
            async with cho:
                return await _lam(f"b{i}x{j}", d)

        async def ca_de(i, d):
            lan = await asyncio.gather(*(mot(i, j, d) for j in range(lap)))
            do = [x for x in lan if x["dat"] is not None]
            hong = next((x for x in lan if not x["dat"]), lan[0])
            k = {"ten": d["ten"], "kin": bool(d.get("kin")), "dau": vet.dau(json.dumps(d, ensure_ascii=False, sort_keys=True)), "dat": all(x["dat"] for x in do) if do else None, "vi_sao": hong["vi_sao"], "lan": lan}
            truoc, so = _lan_truoc(cac, k), sum(x["dat"] for x in do)
            print(("chưa " if k["dat"] is None else "đạt  " if k["dat"] else "HỎNG ") + f"{max(x['giay'] for x in lan):>5}s  {k['ten']}" + (f" [{so}/{len(do)} lần]" if lap > 1 else "")
                  + (": (đề giữ kín, lý do nằm trong tệp kết quả)" if k["kin"] and not ten else f": {k['vi_sao']}") + ("  LÚC ĐẠT LÚC KHÔNG" if 0 < so < len(do) else "")
                  + ("  TỤT so với lần trước" if truoc and truoc["dat"] and k["dat"] is False else "  lên so với lần trước" if truoc and not truoc["dat"] and k["dat"] else ""), flush=True)
            return k
        try:
            ket = await asyncio.gather(*(ca_de(i, d) for i, d in enumerate(de)))
        finally:
            may.should_exit = True
            await viec
            kho.dong()
    lan = [x for k in ket for x in k["lan"]]
    moi = {"luc": kho.bay_gio(), "ban": vet.ban(), "dan": dan, **{c: ", ".join(sorted({x[c] for x in lan if x[c]})) for c in ("model", "ban_claude")}, "lap": lap, "du": not ten,
           "tien": round(sum(x["tien"] for x in lan), 4), "de": ket}
    moi["so_sanh"] = so_sanh(moi, cac)
    (goc / "do" / f"{datetime.now():%Y-%m-%d-%H%M%S}.json").write_text(json.dumps(moi, ensure_ascii=False, indent=1), "utf-8")
    print("\n" + " ".join(f"{nhom}: {dem(ds)}." for nhom, kin in (("Đề thường", False), ("Đề giữ kín", True)) if (ds := [k for k in ket if k["kin"] == kin])))
    print(f"{moi['so_sanh']}\nBản code {moi['ban']}, lời dẫn {dan}, model {moi['model']}, Claude Code {moi['ban_claude']}. Tiền quy đổi {moi['tien']:.2f} đô, chưa kể phần chấm.")
    return 0 if all(k["dat"] for k in ket) else 1


# ---------- đo người soát ----------
async def do_nguoi_soat(goc: str, ca: list[dict] | None = None) -> int:
    """Đưa câu trả lời đã biết đúng sai qua đúng hai lớp soát của lượt thật. `sai`: chỗ cài lỗi, trống là câu đúng."""
    ca = ca or json.loads((DAY / "bo_soat.json").read_text("utf-8"))
    ghi = Path(goc).resolve() / "do" / "nguoi-soat"
    ghi.mkdir(parents=True, exist_ok=True)
    kho.goc = ghi
    model, cho = dong_co.model_khac(None), asyncio.Semaphore(SONG_SONG)

    async def mot(c):
        with tempfile.TemporaryDirectory() as tam:
            _dat_tep(Path(tam), c.get("tep", {}))
            ban = kiem.LuotXong(c["cau"], c["tra"], [{"ten": "Read", "nhan": "Đọc", "tham_so": {}, "trang_thai": "xong", **b} for b in c.get("buoc", [])], Path(tam), nen=c.get("bai_hoc", ""))
            nghi = kiem.soat(ban)
            async with cho:
                try:
                    kq = await soat.nguoi_soat(ban, nghi, model, bai_hoc=c.get("bai_hoc", ""))
                except (Loi, TimeoutError) as e:
                    kq = {"dat": None, "vi_sao": f"Chưa chấm được: {e or 'quá lâu'}"}
        k = {"ten": c["ten"], "sai": c.get("sai", ""), "code": [n["loai"] for n in nghi], "den_model": soat.can_soat(ban, nghi), "model_bat": None if kq["dat"] is None else not kq["dat"], "vi_sao": kq["vi_sao"]}
        dung = k["model_bat"] == bool(k["sai"])
        print(f"{'chưa' if k['model_bat'] is None else 'đúng' if dung else 'NHẦM'}  {'cài lỗi' if k['sai'] else 'câu đúng'}  {k['ten']}: code {'nghi ' + ', '.join(k['code']) if k['code'] else 'không nghi'}"
              f"{'' if k['den_model'] else ', lượt thật sẽ không tới model'}. {k['vi_sao']}", flush=True)
        return k
    ket = [k for k in await asyncio.gather(*map(mot, ca)) if k["model_bat"] is not None]
    sai, dung = [k for k in ket if k["sai"]], [k for k in ket if not k["sai"]]
    tong = {"luc": kho.bay_gio(), "ban": vet.ban(), "model": model, "bo": hashlib.sha256(json.dumps(ca, ensure_ascii=False).encode()).hexdigest()[:8], "cai_loi": len(sai), "bat_dung": sum(k["model_bat"] for k in sai),
            "bat_that": sum(k["model_bat"] and k["den_model"] for k in sai), "code_bat": sum(bool(k["code"]) for k in sai), "cau_dung": len(dung), "bat_oan": sum(k["model_bat"] for k in dung),
            "code_oan": sum(bool(k["code"]) for k in dung), "ca": ket}
    truoc = sorted(ghi.glob("*.json"))
    (ghi / f"{datetime.now():%Y-%m-%d-%H%M%S}.json").write_text(json.dumps(tong, ensure_ascii=False, indent=1), "utf-8")
    print(f"\n{len(sai)} câu cài lỗi: model bắt {tong['bat_dung']}, code nghi {tong['code_bat']}, đi qua cả hai lớp như lượt thật thì bắt được {tong['bat_that']}.\n"
          f"{len(dung)} câu đúng: model bắt oan {tong['bat_oan']}, code nghi oan {tong['code_oan']} (người dùng phải chờ thêm, câu trả lời không đổi).")
    if truoc and (t := json.loads(truoc[-1].read_text("utf-8")))["bo"] == tong["bo"]:
        print(f"Lần trước ({t['model']}): bắt {t['bat_dung']}, oan {t['bat_oan']}.")
    return 0 if tong["bat_dung"] == len(sai) and not tong["bat_oan"] else 1
