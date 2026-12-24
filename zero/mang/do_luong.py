"""Đo lường: trang Chất lượng (đúng bao nhiêu, sai vì đâu, tốn bao nhiêu) và bộ đề riêng của bộ não, lấy từ chính các câu đã bị sửa."""
import asyncio
import json
from collections import Counter, defaultdict
from datetime import date, timedelta

from fastapi import APIRouter, Depends

from .. import do, hoc, hoi_thoai, kho, kiem, luot, nguoi, nhat_ky, quyen, vet
from ..duong import ai, bo, can
from ..loi import Loi

SO_TUAN, DU_CAU, TUAN_LOI = 8, 20, 4
BANG = ["""
    CREATE TABLE loi_luot(tin TEXT PRIMARY KEY, nguoi TEXT NOT NULL, nguon TEXT NOT NULL, loi TEXT NOT NULL, luc TEXT NOT NULL);
    CREATE TABLE de(ma TEXT PRIMARY KEY, nguoi TEXT NOT NULL, hoi TEXT NOT NULL UNIQUE, cau TEXT NOT NULL, truoc TEXT NOT NULL, dat_la TEXT NOT NULL, luc TEXT NOT NULL);
    CREATE TABLE lan_do(so INTEGER PRIMARY KEY AUTOINCREMENT, de TEXT NOT NULL REFERENCES de(ma) ON DELETE CASCADE, luc TEXT NOT NULL, dat INTEGER NOT NULL, vi_sao TEXT NOT NULL,
        tra_loi TEXT NOT NULL, ban TEXT NOT NULL, dan TEXT NOT NULL, model TEXT NOT NULL);
    """]
router = APIRouter()
_dang_do: dict[str, dict] = {}
_nen: set[asyncio.Task] = set()


async def chay_nen() -> None:
    await asyncio.to_thread(vet.ban)  # gọi git một lần lúc mở, để không câu trả lời nào phải chờ


def sau_luot(l, trang_thai: str) -> None:
    """Bấm Thử lại thì câu hỏng bị xoá khỏi hội thoại, nên lỗi được chép riêng ra đây."""
    if trang_thai == "loi":
        loi = kho.mot(l.bo_nao, "SELECT loi, luc FROM tin WHERE ma=?", l.ma)
        kho.them(l.bo_nao, "loi_luot", tin=l.ma, nguoi=l.nguoi["ma"], nguon=l.vet["nguon_loi"], loi=loi["loi"] or "", luc=loi["luc"])


# ---------- bảng điểm ----------
def _tuan(ngay: str) -> date:
    d = date.fromisoformat(ngay)
    return d - timedelta(days=d.weekday())


def _tram(phan: int, tong: int) -> int | None:
    return round(phan * 100 / tong) if tong >= DU_CAU else None


def _theo_tuan(bo_nao: str, cua: str) -> list[dict]:
    """Mỗi tuần một dòng. Số nào chưa đủ câu để nói thì để trống, không phải 0."""
    dau = _tuan(date.today().isoformat()) - timedelta(weeks=SO_TUAN - 1)
    d = {dau + timedelta(weeks=i): Counter() for i in range(SO_TUAN)}
    for t in kho.doc(bo_nao, """SELECT substr(t.luc, 1, 10) ngay, t.trang_thai, t.bi_sua, json_extract(t.kiem, '$.ket_qua') kiem, t.vet FROM tin t JOIN hoi_thoai h ON h.ma=t.hoi_thoai
            WHERE t.vai='zero' AND t.trang_thai<>'dang' AND t.luc>=? AND (?='' OR h.nguoi=?)""", dau.isoformat(), cua, cua):
        o, v = d[_tuan(t["ngay"])], json.loads(t["vet"])
        chan, xong, sua = t["kiem"] in ("da_sua", "con_nghi"), int(t["trang_thai"] == "xong"), bool(t["bi_sua"])  # đếm bằng số: Counter trống nhận True thì giữ nguyên True
        o.update(cau=xong, sua=xong * sua, chan=xong * chan, dung_ngay=xong * (not sua and not chan), vao=v.get("token_vao", 0), dem=v.get("token_dem", 0))
        if "tien" in v:
            o.update(tien=v["tien"], dung_co_tien=xong * (not sua and t["kiem"] != "con_nghi"))
    return [{"tu": t.isoformat(), "cau": o["cau"], **{k: _tram(o[k], o["cau"]) for k in ("dung_ngay", "sua", "chan")},
             "dem": _tram(o["dem"], o["vao"]) if o["cau"] >= DU_CAU else None, "tien": round(o["tien"] / o["dung_co_tien"], 3) if o["dung_co_tien"] >= DU_CAU else None} for t, o in d.items()]


def _vi_dau(bo_nao: str, cua: str) -> dict:
    """Bốn tuần gần nhất: câu hỏng theo nguồn, công cụ hay hỏng, điều bộ kiểm hay bắt."""
    tu = (date.today() - timedelta(weeks=TUAN_LOI)).isoformat()
    hong = kho.doc(bo_nao, """SELECT nguon, loi, luc FROM loi_luot WHERE luc>=? AND (?='' OR nguoi=?)
        UNION ALL SELECT ifnull(json_extract(t.vet, '$.nguon_loi'), 'khong_ro'), ifnull(t.loi, ''), t.luc FROM tin t JOIN hoi_thoai h ON h.ma=t.hoi_thoai
            WHERE t.vai='zero' AND t.luc>=? AND (?='' OR h.nguoi=?) AND t.ma NOT IN (SELECT tin FROM loi_luot)
                AND (t.trang_thai='loi' OR t.trang_thai='xong' AND json_extract(t.vet, '$.nguon_loi')='ung_dung') ORDER BY luc DESC""", tu, cua, cua, tu, cua, cua)
    nguon = defaultdict(list)
    for x in hong:
        nguon[x["nguon"]].append(x["loi"])
    cc: dict[str, dict] = {}
    for b in kho.doc(bo_nao, """SELECT b.value ->> '$.ten' ten, b.value ->> '$.nhan' nhan, b.value ->> '$.trang_thai' trang_thai, substr(b.value ->> '$.ket_qua', 1, 600) ket_qua
            FROM tin t JOIN hoi_thoai h ON h.ma=t.hoi_thoai, json_each(t.cac_buoc) b WHERE t.vai='zero' AND t.trang_thai<>'dang' AND t.luc>=? AND (?='' OR h.nguoi=?)""", tu, cua, cua):
        c = cc.setdefault(b["nhan"] if b["ten"] == "ket_noi" else b["ten"], {"ten": b["nhan"] if b["ten"] == "ket_noi" else "", "cong_cu": b["ten"], "tong": 0, "hong": 0, "loi": ""})
        c["tong"] += 1
        if b["trang_thai"] != "tu_choi" and kiem.hong(b):
            c["hong"], c["loi"] = c["hong"] + 1, b["ket_qua"].strip()[:200]
    hay = sorted((c for c in cc.values() if c["hong"] >= 2), key=lambda c: -c["hong"])[:3]
    bat = Counter(x["loai"] for x in kho.doc(bo_nao, """SELECT DISTINCT t.ma, d.value ->> '$.loai' loai FROM tin t JOIN hoi_thoai h ON h.ma=t.hoi_thoai, json_each(t.kiem, '$.dieu') d
        WHERE json_extract(t.kiem, '$.ket_qua') IN ('da_sua', 'con_nghi') AND t.luc>=? AND (?='' OR h.nguoi=?)""", tu, cua, cua))
    return {"hong": [{"nguon": n, "so": len(ds), "gan_nhat": ds[0][:200]} for n, ds in sorted(nguon.items(), key=lambda x: -len(x[1]))],
            "cong_cu": [{"ten": c["ten"] or quyen.nhan_buoc(bo_nao, c["cong_cu"], {}), "hong": c["hong"], "tong": c["tong"], "loi": c["loi"]} for c in hay],
            "bat": [{"loai": k, "so": n} for k, n in bat.most_common() if k != "model"]}


def _bo_de_chung() -> dict | None:
    """Lần đo trọn bộ đề gần nhất bằng `Zero do`."""
    lan = next((x for x in reversed(do.cac_lan(kho.goc)) if x.get("du")), None)
    if not lan:
        return None
    nhom = {t: [k for k in lan["de"] if k["kin"] == kin and k["dat"] is not None] for t, kin in (("thuong", False), ("kin", True))}
    return {**{k: lan[k] for k in ("luc", "ban", "dan", "model", "so_sanh", "tien")}, **{t: {"dat": sum(k["dat"] for k in ds), "tong": len(ds)} for t, ds in nhom.items()},
            "truot": [k["ten"] for k in lan["de"] if k["dat"] is False]}


# ---------- bộ đề của bộ não ----------
def _cac_de(bo_nao: str, cua: str) -> list[dict]:
    ra = []
    for d in kho.doc(bo_nao, "SELECT * FROM de WHERE ?='' OR nguoi=? ORDER BY rowid DESC", cua, cua):
        lan = kho.doc(bo_nao, "SELECT luc, dat, vi_sao, tra_loi, ban, dan, model FROM lan_do WHERE de=? ORDER BY so DESC LIMIT 2", d["ma"])
        ra.append({**{k: d[k] for k in ("ma", "cau", "dat_la", "luc")}, "lan": lan[0] if lan else None, "truoc": lan[1] if len(lan) > 1 else None})
    return ra


def them_de(bo_nao: str, nguoi_: str, ma_tin: str) -> dict:
    """Từ câu trả lời lại sau khi bị sửa: câu hỏi cũ, đoạn nói trước đó, và lời sửa làm tiêu chí. Sửa thêm lần nữa thì tiêu chí dày thêm."""
    tin = hoi_thoai.lay_tin(bo_nao, nguoi_, ma_tin)
    sai = kho.mot(bo_nao, "SELECT * FROM tin WHERE hoi_thoai=? AND vai='zero' AND bi_sua=1 AND so<=? ORDER BY so DESC LIMIT 1", tin["hoi_thoai"], tin["so"])
    loi = [kho.mot(bo_nao, "SELECT loi FROM tai_pham WHERE tin=? AND bai_hoc=? ORDER BY rowid DESC LIMIT 1", ma_tin, b["ma"])["loi"] if b["lan"] else b["dung_la"] for b in hoc.cua_tin(bo_nao, [ma_tin]).get(ma_tin, [])]
    if c := json.loads(tin["vet"]).get("sua_cach"):
        loi.append(c["dung_la"])
    if not sai or not loi:
        raise Loi("Chỉ câu đã được sửa mới thành đề được.", ma=409)
    hoi = hoi_thoai.lay_tin(bo_nao, nguoi_, sai["tra_loi_cho"])
    cu = kho.mot(bo_nao, "SELECT * FROM de WHERE hoi=?", hoi["ma"])
    dat_la = "\n".join(dict.fromkeys([*(cu["dat_la"].split("\n") if cu else []), *(d for x in loi for d in x.split("\n"))]))
    ma = cu["ma"] if cu else kho.ma_moi()
    if cu:
        kho.sua(bo_nao, "de", ma, dat_la=dat_la)
    else:
        kho.them(bo_nao, "de", ma=ma, nguoi=nguoi_, hoi=hoi["ma"], cau=luot.kem_tep(hoi["chu"], json.loads(hoi["tep"])), dat_la=dat_la, luc=kho.bay_gio(),
                 truoc=hoi_thoai.ke_lai(bo_nao, tin["hoi_thoai"], hoi["ma"])[-6000:])
    return next(d for d in _cac_de(bo_nao, nguoi_) if d["ma"] == ma)


async def _do_mot(bo_nao: str, d: dict, t: dict) -> None:
    try:
        cau = f"[Hội thoại trước đó, chép lại]\n{d['truoc']}\n\n[Câu cần trả lời bây giờ]\n{d['cau']}" if d["truoc"] else d["cau"]
        tra, buoc, v = await luot.chay_thu(bo_nao, nguoi.theo_ma(d["nguoi"]), cau)
        c = await do.cham(d["dat_la"], d["truoc"], d["cau"], tra, buoc, v.get("model"))
        kho.them(bo_nao, "lan_do", de=d["ma"], luc=kho.bay_gio(), dat=int(c["dat"]), vi_sao=c["vi_sao"], tra_loi=tra, ban=v["ban"], dan=v["dan"], model=v.get("model") or "")
        t["dat"] += bool(c["dat"])
    except Loi as e:
        t["loi"] = f"{e.loi} {e.cach_sua or ''}".strip()
    finally:
        t["xong"] += 1


async def _do_het(bo_nao: str, ds: list[dict], t: dict) -> None:
    cho = asyncio.Semaphore(3)

    async def mot(d):
        async with cho:
            await _do_mot(bo_nao, d, t)
    try:
        await asyncio.gather(*map(mot, ds))
    finally:
        t["dang"] = False
        nhat_ky.ghi(bo_nao, "Chạy bộ đề của bộ não", f"{t['dat']}/{t['tong']} đạt. {t['loi'] or ''}")


def _cua(n: dict) -> str:
    """Chủ thấy cả bộ não, người khác chỉ thấy phần của mình."""
    return "" if n["la_chu"] else n["ma"]


@router.get("/api/chat-luong")
def chat_luong(n: dict = Depends(ai), b: str = Depends(bo)):
    return {"du_cau": DU_CAU, "tuan": _theo_tuan(b, _cua(n)), **_vi_dau(b, _cua(n)), "chung": _bo_de_chung() if n["la_chu"] else None, "de": _cac_de(b, _cua(n)), "dang_do": _dang_do.get(b)}


@router.post("/api/de")
def tao_de(tin: str = can(), n: dict = Depends(ai), b: str = Depends(bo)):
    return them_de(b, n["ma"], tin)


@router.delete("/api/de/{ma}")
def xoa_de(ma: str, n: dict = Depends(ai), b: str = Depends(bo)):
    if not kho.ghi(b, "DELETE FROM de WHERE ma=? AND (?='' OR nguoi=?)", ma, _cua(n), _cua(n)):
        raise Loi("Không có đề này.", ma=404)
    return {}


@router.post("/api/de/chay")
async def chay_de(n: dict = Depends(ai), b: str = Depends(bo)):
    if (_dang_do.get(b) or {}).get("dang"):
        raise Loi("Bộ đề đang chạy rồi.", ma=409)
    ds = kho.doc(b, "SELECT * FROM de WHERE ?='' OR nguoi=?", _cua(n), _cua(n))
    if not ds:
        raise Loi("Chưa có đề nào để chạy.", ma=409)
    t = _dang_do[b] = {"dang": True, "tong": len(ds), "xong": 0, "dat": 0, "loi": None}
    v = asyncio.get_running_loop().create_task(_do_het(b, ds, t))
    _nen.add(v)
    v.add_done_callback(_nen.discard)
    return t
