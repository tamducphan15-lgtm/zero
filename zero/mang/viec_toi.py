"""Phần của người, không phải của Zero: việc họ tự làm, lịch hẹn, thói quen. Mỗi mục là một dòng `vt_muc` của đúng một người, không ai khác xem được, kể cả Chủ.

Nhắc giờ không qua AI: một vòng nền so đồng hồ, mỗi lần nhắc có một khoá cố định nên tắt máy lúc nào cũng chỉ một lời nhắc.
Mọi thay đổi đi qua `_ghi`, giữ bản trước ở `vt_doi` để hoàn tác."""

import asyncio
import json
import re
import time
from datetime import date, datetime, timedelta

import mcp.types as mt
from fastapi import APIRouter, Body, Depends

from .. import bao, kho, lich, luot, nguoi, nhat_ky, quyen, telegram, theo_lich
from ..duong import ai, bo, can
from ..loi import Loi
from . import su_kien

BANG = [
    """
    CREATE TABLE vt_muc(ma TEXT PRIMARY KEY, nguoi TEXT NOT NULL, loai TEXT NOT NULL, ten TEXT NOT NULL, ghi_chu TEXT NOT NULL DEFAULT '', sao INTEGER NOT NULL DEFAULT 0, han TEXT, lap TEXT NOT NULL DEFAULT '',
        buoc TEXT NOT NULL DEFAULT '[]', nhac_truoc INTEGER, nhac_luc TEXT, thu TEXT NOT NULL DEFAULT '[]', nghi INTEGER NOT NULL DEFAULT 0, xong_luc TEXT, giao TEXT NOT NULL DEFAULT '',
        doi INTEGER NOT NULL DEFAULT 0, xoa INTEGER NOT NULL DEFAULT 0, luc TEXT NOT NULL);
    CREATE INDEX vt_muc_theo_nguoi ON vt_muc(nguoi, xoa);
    CREATE TABLE vt_xong(muc TEXT NOT NULL REFERENCES vt_muc(ma) ON DELETE CASCADE, ngay TEXT NOT NULL, PRIMARY KEY(muc, ngay));
    CREATE TABLE vt_doi(ma TEXT PRIMARY KEY, nguoi TEXT NOT NULL, muc TEXT NOT NULL, doi INTEGER NOT NULL, truoc TEXT NOT NULL, luc TEXT NOT NULL);
    CREATE TABLE vt_sach(nguoi TEXT NOT NULL, ngay TEXT NOT NULL, PRIMARY KEY(nguoi, ngay));
    CREATE TABLE vt_cai(nguoi TEXT PRIMARY KEY, mung INTEGER NOT NULL DEFAULT 1, lich_ngoai TEXT NOT NULL DEFAULT '{}');
""",
    """
    INSERT OR IGNORE INTO vt_muc(ma, nguoi, loai, ten, ghi_chu, han, lap, nhac_truoc, nhac_luc, xong_luc, xoa, luc)
        SELECT ma, nguoi, 'viec', ten, CASE WHEN trim(loi_giao)=trim(ten) THEN '' ELSE loi_giao END,
            substr(CASE WHEN k='mot_lan' THEN lich ->> '$.luc' WHEN lap THEN ifnull(lan_toi, nay) ELSE lan_toi END, 1, 16),
            CASE WHEN lap THEN lich ELSE '' END,
            CASE WHEN bat=1 THEN 0 END,
            CASE WHEN bat=1 AND xoa=0 THEN substr(lan_toi, 1, 16) END,
            CASE WHEN k='mot_lan' AND (lan_toi IS NULL OR bat=0 AND lan_toi<nay) THEN lich ->> '$.luc' WHEN k='lam_ngay' AND lan_toi IS NULL THEN substr(luc, 1, 19) END,
            xoa, luc
        FROM (SELECT *, lich ->> '$.kieu' k, lich ->> '$.kieu' IN ('ngay', 'tuan', 'thang', 'moi') lap, strftime('%Y-%m-%dT%H:%M:%S', 'now', 'localtime') nay FROM viec WHERE kieu='nhac');
    UPDATE bao SET viec='cua-toi/' || viec WHERE viec IN (SELECT ma FROM viec WHERE kieu='nhac');
    UPDATE viec SET xoa=1, bat=0 WHERE kieu='nhac';
""",
]
# Bước hai (1/2027): lời nhắc từng nằm ở cả bảng `viec`, dồn hết về `vt_muc`. Dòng cũ cất đi chứ không xoá, nên lùi bản cũng không reo hai lần.
# loai: viec | hen | thoi_quen. han: giờ máy, "2026-12-25" hoặc "2026-12-25T15:00". lap: lịch của `lich.py` (ngay, tuan, thang, moi), thêm {kieu: nam}. nhac_truoc: số phút, trống là không nhắc; nhac_luc: lần nhắc tới.
# thu: các thứ phải làm của thói quen, trống là mọi ngày. nghi: số ngày được nghỉ mỗi tháng mà không đứt chuỗi. doi: đếm lần sửa. vt_sach: ngày làm hết mọi việc.
NHIP = 2
TRE = timedelta(minutes=2)
LOAI = {"viec": "Việc", "hen": "Lịch hẹn", "thoi_quen": "Thói quen"}
NHAC_HEN = 30  # phút, khi người đặt hẹn không nói nhắc trước bao lâu
GIU_XONG = 7  # ngày còn hiện việc đã xong
GIU_DOI = 30


def _nay() -> datetime:
    return theo_lich.dong_ho()


# ---------- ngày giờ, lặp ----------
def _luc(chu, nay: datetime) -> str:
    chu = str(chu).strip()
    try:
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", chu):
            if date.fromisoformat(chu) < nay.date():
                raise Loi(f"Ngày {date.fromisoformat(chu):%d/%m/%Y} đã qua rồi. Hôm nay là {nay:%d/%m/%Y}.", "Chọn ngày khác.")
            return chu
        luc = datetime.fromisoformat(chu)
    except ValueError:
        raise Loi("Ngày giờ viết sai. Viết như 2026-12-24 hoặc 2026-12-24T15:00.") from None
    luc = luc.astimezone().replace(tzinfo=None) if luc.tzinfo else luc
    if luc <= nay:
        raise Loi(f"{lich.noi_luc(luc)} đã qua rồi. Bây giờ là {lich.noi_luc(nay)}.", "Chọn giờ khác.")
    return luc.isoformat(timespec="minutes")


def _chuan_lap(l: dict | None, nay: datetime) -> dict | None:
    if not l or not l.get("kieu"):
        return None
    l = {"gio": "08:00", **{k: v for k, v in l.items() if v not in (None, "")}}
    if l["kieu"] == "nam":
        gio = lich.chuan({"kieu": "ngay", "gio": l["gio"]}, nay)["gio"]
        try:
            d = date(2024, int(l.get("thang") or 0), int(l.get("ngay") or 0))
        except (TypeError, ValueError):
            raise Loi("Lặp mỗi năm thì cần đủ ngày và tháng.") from None
        return {"kieu": "nam", "ngay": d.day, "thang": d.month, "gio": gio}
    if l["kieu"] not in ("ngay", "tuan", "thang", "moi"):
        raise Loi("Lặp theo một trong: ngay, tuan, thang, nam, moi.")
    return lich.chuan(l, nay)


def _lan_toi(lap: dict, sau: datetime, truoc: datetime | None = None) -> str:
    """Lần đầu tiên sau `sau`. `truoc`: lần hẹn vừa rồi, để việc lặp theo phút không trôi nhịp."""
    if lap["kieu"] != "nam":
        return lich.lan_toi(lap, sau, truoc).isoformat(timespec="minutes")
    for nam in range(sau.year, sau.year + 9):
        try:
            luc = datetime.fromisoformat(f"{nam}-{lap['thang']:02}-{lap['ngay']:02}T{lap['gio']}")
        except ValueError:
            continue  # 29 tháng 2 của năm không nhuận
        if luc > sau:
            return luc.isoformat(timespec="minutes")


def _loi_lap(lap: dict) -> str:
    return f"{lich.noi_gio(lap['gio'])}, ngày {lap['ngay']}/{lap['thang']} mỗi năm" if lap["kieu"] == "nam" else lich.bang_loi(lap)


def _nhac(r: dict, nay: datetime) -> str | None:
    """Lần nhắc tới. Đặt hẹn sát giờ quá, không còn kịp nhắc trước, thì nhắc đúng giờ."""
    if r["loai"] == "thoi_quen" or r["nhac_truoc"] is None or "T" not in (r["han"] or "") or r["xong_luc"]:
        return None
    han = datetime.fromisoformat(r["han"])
    luc = han - timedelta(minutes=r["nhac_truoc"])
    return None if han <= nay else (luc if luc > nay else han).isoformat(timespec="minutes")


def noi_han(han: str) -> str:
    if "T" in han:
        return lich.noi_luc(datetime.fromisoformat(han))
    d = date.fromisoformat(han)
    return f"{lich.THU[d.weekday()]}, {d:%d/%m/%Y}"


# ---------- đọc ----------
def _lay(bo_nao: str, nguoi_: str, ma: str) -> dict:
    r = kho.mot(bo_nao, "SELECT * FROM vt_muc WHERE ma=? AND nguoi=?", ma, nguoi_)
    if not r:
        raise Loi("Không có mục này.", ma=404)
    return r


CHO_LAM = timedelta(minutes=15)  # vừa nhắc xong đã ghi Trễ thì không ai kịp làm


def ra(bo_nao: str, r: dict) -> dict:
    nay = _nay()
    d = {k: r[k] for k in ("ma", "loai", "ten", "ghi_chu", "han", "nhac_truoc", "xong_luc")} | {
        "sao": bool(r["sao"]),
        "lap": json.loads(r["lap"]) if r["lap"] else None,
        "buoc": json.loads(r["buoc"]),
        "thu": json.loads(r["thu"]),
    }
    d["lap_chu"] = _loi_lap(d["lap"]) if d["lap"] else ""
    d["qua"] = (
        bool(r["han"])
        and not r["xong_luc"]
        and (datetime.fromisoformat(r["han"]) + CHO_LAM <= nay if "T" in r["han"] else date.fromisoformat(r["han"]) < nay.date())
    )
    if r["loai"] == "thoi_quen":
        ngay = {x["ngay"] for x in kho.doc(bo_nao, "SELECT ngay FROM vt_xong WHERE muc=?", r["ma"])}
        bay = [nay.date() - timedelta(days=i) for i in range(6, -1, -1)]
        d["tuan"] = [
            {"ngay": x.isoformat(), "thu": x.weekday(), "xong": x.isoformat() in ngay, "can": not d["thu"] or x.weekday() in d["thu"]}
            for x in bay
        ]
    if r["giao"]:
        v = kho.mot(bo_nao, "SELECT * FROM viec WHERE ma=?", r["giao"])
        lan = v and kho.mot(bo_nao, "SELECT * FROM lan_chay WHERE viec=? ORDER BY rowid DESC LIMIT 1", r["giao"])
        d["zero"] = {
            "trang_thai": ("chua_lam" if lan["trang_thai"] == "xong" and theo_lich.chua_dong_y(bo_nao, lan["ma"]) else lan["trang_thai"])
            if lan
            else "doi",
            "hoi_thoai": (v or {}).get("hoi_thoai") or "",
            "tin": (lan or {}).get("tin") or "",
        }
    return d


def _mo_cua(bo_nao: str, nguoi_: str) -> list[dict]:
    return kho.doc(
        bo_nao, "SELECT * FROM vt_muc WHERE nguoi=? AND xoa=0 AND xong_luc IS NULL ORDER BY han IS NULL, han, sao DESC, rowid", nguoi_
    )


def tat_ca(bo_nao: str, nguoi_: str) -> dict:
    nay = _nay()
    ds, cu = [ra(bo_nao, r) for r in _mo_cua(bo_nao, nguoi_)], (nay - timedelta(days=GIU_XONG)).isoformat()
    xong = kho.doc(bo_nao, "SELECT * FROM vt_muc WHERE nguoi=? AND xoa=0 AND xong_luc>? ORDER BY xong_luc DESC LIMIT 50", nguoi_, cu)
    lap = kho.doc(
        bo_nao,
        "SELECT m.ma, m.ten FROM vt_xong x JOIN vt_muc m ON m.ma=x.muc WHERE m.nguoi=? AND m.xoa=0 AND m.loai='viec' AND m.lap<>'' AND x.ngay=?",
        nguoi_,
        f"{nay:%Y-%m-%d}",
    )
    return {
        "nay": nay.isoformat(timespec="minutes"),
        **{k: [d for d in ds if d["loai"] == k] for k in LOAI},
        "xong": [ra(bo_nao, r) for r in xong],
        "lap_xong": lap,
        "cai": _cai(bo_nao, nguoi_),
        "thanh_tich": thanh_tich(bo_nao, nguoi_),
    }


def _cai(bo_nao: str, nguoi_: str) -> dict:
    c = kho.mot(bo_nao, "SELECT mung, lich_ngoai FROM vt_cai WHERE nguoi=?", nguoi_) or {"mung": 1, "lich_ngoai": "{}"}
    return {"mung": bool(c["mung"]), "lich_ngoai": json.loads(c["lich_ngoai"])}


# ---------- đổi ----------
def _cot(t: dict, r: dict, nay: datetime) -> dict:
    """Trường người hay model đưa vào thành cột. `r` là mục đang có, mục mới thì chỉ có loại."""
    c: dict = {}
    if t.get("ten") is not None:
        c["ten"] = " ".join(str(t["ten"]).split())[:200]
        if not c["ten"]:
            raise Loi("Chưa ghi tên.")
    if t.get("ghi_chu") is not None:
        c["ghi_chu"] = str(t["ghi_chu"]).strip()[:4000]
    if t.get("sao") is not None:
        c["sao"] = int(bool(t["sao"]))
    if t.get("buoc") is not None:
        c["buoc"] = json.dumps(
            [
                {"ten": str(b["ten"] if isinstance(b, dict) else b).strip()[:200], "xong": bool(isinstance(b, dict) and b.get("xong"))}
                for b in t["buoc"][:50]
                if str(b["ten"] if isinstance(b, dict) else b).strip()
            ],
            ensure_ascii=False,
        )
    if r["loai"] == "thoi_quen":
        if t.get("thu") is not None:
            thu = sorted({int(x) for x in t["thu"] if str(x).isdigit() and int(x) < 7})
            c["thu"] = json.dumps(thu if len(thu) < 7 else [])
        return c
    if "lap" in t:
        lap = _chuan_lap(t["lap"], nay)
        c["lap"] = json.dumps(lap) if lap else ""
        if lap and not t.get("luc") and not t.get("sau_phut"):
            c["han"] = _lan_toi(lap, nay)
    if t.get("sau_phut"):
        t = {
            **t,
            "luc": (nay + timedelta(minutes=lich._so(t["sau_phut"], "sau_phut", 1, 60 * 24 * 366), seconds=30)).isoformat(
                timespec="minutes"
            ),
        }
    if t.get("luc") is not None:
        c["han"] = t["luc"] and (t["luc"] if t["luc"] == r.get("han") else _luc(t["luc"], nay)) or None
        lap = json.loads(c.get("lap", r.get("lap")) or "{}")
        if c["han"] and lap and "T" not in c["han"]:
            c["han"] = _lan_toi(lap, nay if lap["kieu"] == "moi" else datetime.fromisoformat(c["han"] + "T00:00") - timedelta(seconds=1))
    han = c.get("han", r.get("han"))
    if r["loai"] == "hen" and "T" not in (han or ""):
        raise Loi("Lịch hẹn cần đủ ngày và giờ.", "Viết như 2026-12-25T15:00.")
    if (n := t.get("nhac_truoc")) is not None:
        c["nhac_truoc"] = None if n == "" or int(n) < 0 else min(int(n), 60 * 24 * 14)
    elif not r.get("ma"):
        c["nhac_truoc"] = NHAC_HEN if r["loai"] == "hen" else 0
    return c


def _ghi(bo_nao: str, nguoi_: str, ma: str, cot: dict, them: str = "", bot: str = "") -> str:
    """Đổi một mục, trả về mã để hoàn tác. `them`, `bot`: ngày đánh dấu xong thêm vào hay bỏ đi."""
    nay, doi = _nay(), kho.ma_moi()
    with kho.mo(bo_nao) as con:
        con.execute("BEGIN IMMEDIATE")
        cu = con.execute("SELECT * FROM vt_muc WHERE ma=?", (ma,)).fetchone()
        truoc = {"muc": dict(cu), "xong": [x[0] for x in con.execute("SELECT ngay FROM vt_xong WHERE muc=?", (ma,))]} if cu else {}
        r = {
            **(
                dict(cu)
                if cu
                else {"ma": ma, "nguoi": nguoi_, "han": None, "nhac_truoc": None, "xong_luc": None, "doi": 0, "luc": kho.bay_gio()}
            ),
            **cot,
        }
        r["doi"] += 1
        if not cu or {"han", "nhac_truoc", "xong_luc", "xoa"} & cot.keys():
            r["nhac_luc"] = _nhac(r, nay)
        con.execute(
            f"INSERT INTO vt_muc({','.join(r)}) VALUES({','.join('?' * len(r))}) ON CONFLICT(ma) DO UPDATE SET {','.join(f'{k}=excluded.{k}' for k in r)}",
            list(r.values()),
        )
        if them:
            con.execute("INSERT OR IGNORE INTO vt_xong(muc, ngay) VALUES(?, ?)", (ma, them))
        if bot:
            con.execute("DELETE FROM vt_xong WHERE muc=? AND ngay=?", (ma, bot))
        con.execute(
            "INSERT INTO vt_doi(ma, nguoi, muc, doi, truoc, luc) VALUES(?, ?, ?, ?, ?, ?)",
            (doi, nguoi_, ma, r["doi"], json.dumps(truoc, ensure_ascii=False), kho.bay_gio()),
        )
    return doi


def hoan_tac(bo_nao: str, nguoi_: str, doi: str) -> dict:
    """Trả mục về như trước lần đổi đó. Mục đã bị sửa tiếp thì thôi, để không đè lên thứ mới hơn. Hoàn tác xong lại có mã để làm lại."""
    d = kho.mot(bo_nao, "SELECT * FROM vt_doi WHERE ma=? AND nguoi=?", doi, nguoi_)
    if not d:
        raise Loi("Không còn bản trước để hoàn tác.", ma=404)
    nay_co = _lay(bo_nao, nguoi_, d["muc"])
    if nay_co["doi"] != d["doi"]:
        raise Loi("Mục này đã đổi tiếp sau đó nên không hoàn tác được nữa.", "Mở trang Của tôi để sửa.", 409)
    truoc = json.loads(d["truoc"])
    lai = _ghi(
        bo_nao,
        nguoi_,
        d["muc"],
        {k: v for k, v in truoc["muc"].items() if k not in ("ma", "nguoi", "doi", "luc", "nhac_luc")} if truoc else {"xoa": 1},
    )
    if truoc:
        with kho.mo(bo_nao) as con:
            con.execute("DELETE FROM vt_xong WHERE muc=?", (d["muc"],))
            con.executemany("INSERT INTO vt_xong(muc, ngay) VALUES(?, ?)", [(d["muc"], n) for n in truoc["xong"]])
    _xem_sach(bo_nao, nguoi_)
    return {"doi": lai, "muc": ra(bo_nao, _lay(bo_nao, nguoi_, d["muc"]))}


def them(bo_nao: str, nguoi_: str, t: dict) -> tuple[dict, str]:
    """(mục, mã hoàn tác). Mã trống là đã có sẵn một mục y hệt, thường vì lượt chạy lại."""
    if t.get("loai") not in LOAI:
        raise Loi("Loại là viec, hen hoặc thoi_quen.")
    c = {"loai": t["loai"], **_cot({"ten": "", **t}, {"loai": t["loai"]}, _nay())}
    for r in _mo_cua(bo_nao, nguoi_):
        if (
            r["loai"] == c["loai"]
            and r["ten"].casefold() == c["ten"].casefold()
            and r["lap"] == c.get("lap", "")
            and (r["lap"] or r["han"] == c.get("han"))
        ):
            return r, ""
    ma = kho.ma_moi()
    doi = _ghi(bo_nao, nguoi_, ma, c)
    _xem_sach(bo_nao, nguoi_)
    return _lay(bo_nao, nguoi_, ma), doi


def sua(bo_nao: str, nguoi_: str, ma: str, t: dict) -> tuple[dict, str]:
    r = _lay(bo_nao, nguoi_, ma)
    c = _cot(t, r, _nay())
    doi = _ghi(bo_nao, nguoi_, ma, c) if c else ""
    _xem_sach(bo_nao, nguoi_)
    return _lay(bo_nao, nguoi_, ma), doi


def dat_xoa(bo_nao: str, nguoi_: str, ma: str, xoa: bool) -> str:
    _lay(bo_nao, nguoi_, ma)
    doi = _ghi(bo_nao, nguoi_, ma, {"xoa": int(xoa)})
    _xem_sach(bo_nao, nguoi_)
    return doi


def xong(bo_nao: str, nguoi_: str, ma: str, co: bool = True, ngay: str = "") -> tuple[dict, str, list[str]]:
    """Đánh dấu xong hay bỏ dấu: (mục, mã hoàn tác, lời chúc mừng). Mục lặp thì xong lần này và dời sang lần sau."""
    r, nay = _lay(bo_nao, nguoi_, ma), _nay()
    hom = f"{nay:%Y-%m-%d}"
    if r["loai"] == "thoi_quen":
        ngay = ngay or hom
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", ngay) or not hom >= ngay >= f"{nay - timedelta(days=30):%Y-%m-%d}":
            raise Loi("Chỉ đánh dấu được trong 30 ngày vừa rồi.")
        return r, _ghi(bo_nao, nguoi_, ma, {}, **{"them" if co else "bot": ngay}), _mung(bo_nao, nguoi_)
    if co and r["xong_luc"] or not co and not r["xong_luc"]:
        return r, "", []
    if co and r["lap"]:
        lap = json.loads(r["lap"])
        han = datetime.fromisoformat(r["han"])
        doi = _ghi(
            bo_nao,
            nguoi_,
            ma,
            {
                "han": _lan_toi(lap, max(nay, han), han),
                "buoc": json.dumps([{**b, "xong": False} for b in json.loads(r["buoc"])], ensure_ascii=False),
            },
            them=hom,
        )
    else:
        doi = _ghi(
            bo_nao,
            nguoi_,
            ma,
            {"xong_luc": nay.isoformat(timespec="seconds") if co else None},
            **({"them": hom} if co else {"bot": r["xong_luc"][:10]}),
        )
    return _lay(bo_nao, nguoi_, ma), doi, _mung(bo_nao, nguoi_)


def xong_tu_nhac(bo_nao: str, nguoi_: str, khoa: str) -> str:
    """Bấm Xong trên lời nhắc ở chuông hay Telegram. Bấm lại, hay mục đã dời, thì không đụng gì."""
    ma, _, lan = khoa.partition("/")
    r = _lay(bo_nao, nguoi_, ma)
    if r["xoa"]:
        return "Mục này đã bị xoá."
    if r["xong_luc"] or _gon_han(r["han"]) != lan.rsplit("-", 1)[-1]:
        return "Đã ghi nhận." if r["loai"] == "hen" or r["xong_luc"] or "moi" in r["lap"] else "Mục này đã xong hoặc đã đổi giờ."
    return " ".join([f"Xong: {r['ten']}.", *(f"{m}!" for m in xong(bo_nao, nguoi_, ma)[2])])


# ---------- ngày sạch, thành tích ----------
def _dem_viec(bo_nao: str, nguoi_: str) -> int:
    return kho.mot(bo_nao, "SELECT count(*) n FROM vt_xong x JOIN vt_muc m ON m.ma=x.muc WHERE m.nguoi=? AND m.loai='viec'", nguoi_)["n"]


def _xem_sach(bo_nao: str, nguoi_: str) -> bool:
    """Hôm nay đã sạch việc chưa: làm ít nhất một thứ, không còn việc tới hạn hay thói quen nào chưa làm. Trả về có vừa sạch không."""
    nay = _nay()
    hom = f"{nay:%Y-%m-%d}"
    lam = kho.mot(
        bo_nao, "SELECT count(*) n FROM vt_xong x JOIN vt_muc m ON m.ma=x.muc WHERE m.nguoi=? AND m.xoa=0 AND x.ngay=?", nguoi_, hom
    )["n"]
    con = kho.mot(
        bo_nao,
        "SELECT count(*) n FROM vt_muc WHERE nguoi=? AND loai='viec' AND xoa=0 AND xong_luc IS NULL AND lap NOT LIKE '%moi%' AND substr(han, 1, 10)<=?",
        nguoi_,
        hom,
    )["n"]
    quen = kho.doc(
        bo_nao,
        "SELECT thu FROM vt_muc m WHERE nguoi=? AND loai='thoi_quen' AND xoa=0 AND NOT EXISTS (SELECT 1 FROM vt_xong WHERE muc=m.ma AND ngay=?)",
        nguoi_,
        hom,
    )
    if lam and not con and not any(not (thu := json.loads(q["thu"])) or nay.weekday() in thu for q in quen):
        return bool(kho.ghi(bo_nao, "INSERT OR IGNORE INTO vt_sach(nguoi, ngay) VALUES(?, ?)", nguoi_, hom))
    kho.ghi(bo_nao, "DELETE FROM vt_sach WHERE nguoi=? AND ngay=?", nguoi_, hom)
    return False


def _mung(bo_nao: str, nguoi_: str) -> list[str]:
    return ["Hôm nay sạch việc"] if _xem_sach(bo_nao, nguoi_) and _cai(bo_nao, nguoi_)["mung"] else []


def thanh_tich(bo_nao: str, nguoi_: str) -> dict:
    hom = f"{_nay():%Y-%m-%d}"
    return {
        "viec": _dem_viec(bo_nao, nguoi_),
        "hom_nay_sach": bool(kho.mot(bo_nao, "SELECT 1 FROM vt_sach WHERE nguoi=? AND ngay=?", nguoi_, hom)),
    }


def chi_giu(con, nguoi_: str) -> None:
    """Bản xuất của một trợ lý chỉ mang sổ của người bấm xuất, sổ của người khác ở lại."""
    for bang in ("vt_muc", "vt_doi", "vt_sach", "vt_cai"):
        con.execute(f"DELETE FROM {bang} WHERE nguoi<>?", (nguoi_,))
    con.execute("DELETE FROM vt_xong WHERE muc NOT IN (SELECT ma FROM vt_muc)")


# ---------- nhắc ----------
def _gon_han(han: str | None) -> str:
    return re.sub(r"\D", "", han or "")


def _cach(phut: int) -> str:
    return f"{phut} phút" if phut < 60 or phut % 60 and phut < 1440 else f"{phut // 60} giờ" if phut < 1440 else f"{phut // 1440} ngày"


def _sang_lan_moi(bo_nao: str, nay: datetime) -> None:
    """Việc lặp mà lần trước không ai bấm Xong: tới lần sau vẫn nhắc. Lỡ nhiều lần lúc máy tắt thì chỉ nói lần gần nhất; lặp theo phút thì bỏ hẳn lần lỡ."""
    for r in kho.doc(
        bo_nao,
        "SELECT * FROM vt_muc WHERE loai='viec' AND lap<>'' AND xoa=0 AND xong_luc IS NULL AND han<?",
        (nay - TRE).isoformat(timespec="minutes"),
    ):
        lap, han, nhac_luc = json.loads(r["lap"]), datetime.fromisoformat(r["han"]), None
        if lap["kieu"] == "moi":
            toi = _lan_toi(lap, nay, han)
            nhac_luc = _nhac({**r, "han": toi}, nay)
        else:
            toi, truoc = "", timedelta(minutes=r["nhac_truoc"] or 0)
            while datetime.fromisoformat(ke := _lan_toi(lap, han)) - truoc <= nay:
                toi, han = ke, datetime.fromisoformat(ke)
            if not toi:
                continue
            if r["nhac_truoc"] is not None:
                nhac_luc = nay.isoformat(timespec="minutes")
        kho.ghi(bo_nao, "UPDATE vt_muc SET han=?, nhac_luc=? WHERE ma=? AND doi=? AND han=?", toi, nhac_luc, r["ma"], r["doi"], r["han"])


def nhac(bo_nao: str) -> None:
    """Ngó đồng hồ một lần. Giờ hẹn đã qua lúc máy tắt thì vẫn nói, nói là đã lỡ."""
    nay = _nay()
    _sang_lan_moi(bo_nao, nay)
    for r in kho.doc(bo_nao, "SELECT * FROM vt_muc WHERE nhac_luc<=? AND xoa=0 AND xong_luc IS NULL", nay.isoformat(timespec="seconds")):
        if bo_nao not in [b["ma"] for b in nguoi.bo_nao_cua(r["nguoi"])]:
            kho.ghi(bo_nao, "UPDATE vt_muc SET nhac_luc=NULL WHERE ma=?", r["ma"])
            continue
        han, khoa = datetime.fromisoformat(r["han"]), f"{r['ma']}/{r['doi']}-{_gon_han(r['han'])}"
        con = round((han - nay).total_seconds() / 60)
        if nay - han > TRE:
            dau = "Đã lỡ" if r["loai"] == "hen" else "Chưa làm"
        else:
            dau = f"Còn {_cach(con)}" if con > 0 else "Tới giờ"
        tre = ". Lúc đó Zero đang tắt." if nay - han > TRE else ""
        bao.gui(
            bo_nao,
            r["nguoi"],
            "nhac",
            f"{dau}: {r['ten']}",
            f"{lich.noi_luc(han)}{tre}" + (f"\n{r['ghi_chu']}" if r["ghi_chu"] else ""),
            viec=f"cua-toi/{khoa}",
            ma=f"nhac-{khoa}",
        )
        kho.ghi(bo_nao, "UPDATE vt_muc SET nhac_luc=NULL WHERE ma=? AND nhac_luc=?", r["ma"], r["nhac_luc"])
    for r in kho.doc(
        bo_nao,
        "SELECT * FROM vt_muc WHERE loai='hen' AND lap<>'' AND xoa=0 AND nhac_luc IS NULL AND han<?",
        (nay - TRE).isoformat(timespec="minutes"),
    ):
        r["han"] = _lan_toi(json.loads(r["lap"]), nay)  # hẹn lặp đã qua thì sang lần sau, không cần ai bấm
        kho.ghi(bo_nao, "UPDATE vt_muc SET han=?, nhac_luc=? WHERE ma=? AND doi=?", r["han"], _nhac(r, nay), r["ma"], r["doi"])


async def chay_nen() -> None:
    don = 0.0
    while True:
        for b in await asyncio.to_thread(kho.moi_bo_nao):
            try:
                await asyncio.to_thread(nhac, b)
                if time.time() - don > 3600:
                    cu = (datetime.now().astimezone() - timedelta(days=GIU_DOI)).isoformat(timespec="seconds")
                    kho.ghi(b, "DELETE FROM vt_doi WHERE luc<?", cu)
            except Exception:
                nhat_ky.log.exception("Ngó lời nhắc hỏng")
        don = time.time() if time.time() - don > 3600 else don
        await asyncio.sleep(NHIP)


# ---------- giao cho Zero, lấy về ----------
def giao(bo_nao: str, nguoi_: str, ma: str) -> dict:
    r = _lay(bo_nao, nguoi_, ma)
    if r["loai"] != "viec" or r["xong_luc"]:
        raise Loi("Chỉ giao được việc chưa xong.")
    if r["giao"]:
        return r
    buoc = [b["ten"] for b in json.loads(r["buoc"]) if not b["xong"]]
    loi_giao = (
        f"Làm giúp việc này: {r['ten']}"
        + (f"\nGhi chú: {r['ghi_chu']}" if r["ghi_chu"] else "")
        + ("\nCác bước còn lại: " + "; ".join(buoc) if buoc else "")
        + (f"\nHạn: {noi_han(r['han'])}" if r["han"] else "")
        + "\nPhần nào chỉ người mới làm được, như gọi điện hay đi tới nơi, thì chuẩn bị sẵn những gì giúp được và nói rõ còn lại gì."
    )
    v = theo_lich.dat(
        bo_nao, nguoi_, ten=f"Làm giúp: {r['ten']}"[:100], loi_giao=loi_giao, kieu="lam", lich={"kieu": "mot_lan", "sau_phut": 1}
    )
    _ghi(bo_nao, nguoi_, ma, {"giao": v["ma"]})
    return _lay(bo_nao, nguoi_, ma)


async def lay_ve(bo_nao: str, nguoi_: str, ma: str) -> dict:
    """Lấy lại việc đã giao: việc của Zero cất đi, đang chạy dở thì dừng."""
    r = _lay(bo_nao, nguoi_, ma)
    if r["giao"]:
        v = kho.mot(bo_nao, "SELECT * FROM viec WHERE ma=? AND nguoi=?", r["giao"], nguoi_)
        if v and not v["xoa"]:
            theo_lich.dat_xoa(bo_nao, nguoi_, v["ma"], True)
            await asyncio.gather(
                *(
                    luot.dung(c["tin"])
                    for c in kho.doc(bo_nao, "SELECT tin FROM lan_chay WHERE viec=? AND trang_thai='dang'", v["ma"])
                    if c["tin"]
                )
            )
        _ghi(bo_nao, nguoi_, ma, {"giao": ""})
    return _lay(bo_nao, nguoi_, ma)


# ---------- lịch của ứng dụng khác, chỉ đọc ----------
_TEN_LICH = re.compile(
    r"(?:list|find|search|get|liet ke|xem|tim)\b.*(?:\bevents?\b|su kien|lich hen)|\bevents?\b.*\b(?:list|find|search)\b", re.I
)
_TU, _DEN = (
    {"timemin", "starttime", "startdate", "from", "fromdate", "start", "tu", "tungay", "timerangestart", "startdatetime"},
    {"timemax", "endtime", "enddate", "to", "todate", "end", "den", "denngay", "timerangeend", "enddatetime"},
)
_nho_lich: dict[tuple[str, str], tuple[float, str, list]] = {}
GIU_LICH = 300


def _xem_duoc(c: dict) -> bool:
    """Tên nói rõ là liệt kê sự kiện, ứng dụng không tự khai là có sửa, và không phải việc làm thật."""
    khai = (json.loads(c["khuon"] or "{}").get("annotations") or {}).get("readOnlyHint")
    return bool(_TEN_LICH.search(quyen.tach_tu(c["ten"]))) and khai is not False and not c["hoi_truoc"] and not quyen.lam_that(c["ten"])


def cac_lich(bo_nao: str, n: dict) -> list[dict]:
    """Những ứng dụng đang nối mà người này dùng được, có một việc xem lịch."""
    ra_ = []
    for h in kho.doc(bo_nao, "SELECT * FROM ket_noi WHERE bat=1 ORDER BY ten"):
        ung = [
            c
            for c in kho.doc(bo_nao, "SELECT * FROM cong_cu WHERE ket_noi=?", h["ma"])
            if _xem_duoc(c) and not quyen.goi_thang(bo_nao, n, h, c)
        ]
        if ung:
            c = min(ung, key=lambda c: (not re.search(r"list|liet", c["ten"], re.I), len(c["ten"])))
            ra_.append({"ung_dung": h["ma"], "ten": h["ten"], "cong_cu": c["ten"]})
    return ra_


def _tham_so_lich(khuon: dict, tu: datetime, den: datetime) -> dict:
    ra_ = {}
    for ten, p in ((khuon or {}).get("properties") or {}).items():
        gon = re.sub(r"[^a-z]", "", ten.lower())
        if gon in _TU | _DEN:
            luc = tu if gon in _TU else den
            ra_[ten] = (
                f"{luc:%Y-%m-%d}"
                if p.get("format") == "date" or "date" in gon and "time" not in gon and "time" not in str(p.get("format", ""))
                else luc.isoformat(timespec="seconds")
            )
        elif gon in ("calendarid", "calendar"):
            ra_[ten] = "primary"
        elif gon in ("maxresults", "limit", "pagesize"):
            ra_[ten] = 100
        elif gon == "singleevents":
            ra_[ten] = True
    return ra_


def _moc_lich(v) -> str:
    """Giờ của một sự kiện lịch, về giờ máy. Cả ngày thì chỉ có ngày."""
    v = v.get("dateTime") or v.get("date_time") or v.get("date") if isinstance(v, dict) else v
    try:
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(v)):
            return str(v)
        luc = datetime.fromisoformat(str(v))
        return (luc.astimezone().replace(tzinfo=None) if luc.tzinfo else luc).isoformat(timespec="minutes")
    except ValueError:
        return ""


async def lich_ngoai(bo_nao: str, nguoi_: str) -> dict:
    d = _cai(bo_nao, nguoi_)["lich_ngoai"]
    if not d:
        return {"ten": "", "ds": []}
    h, c = (
        kho.mot(bo_nao, "SELECT * FROM ket_noi WHERE ma=?", d["ung_dung"]),
        kho.mot(bo_nao, "SELECT * FROM cong_cu WHERE ket_noi=? AND ten=?", d["ung_dung"], d["cong_cu"]),
    )
    if (
        not c or not _xem_duoc(c) or quyen.goi_thang(bo_nao, nguoi.theo_ma(nguoi_), h, c)
    ):  # xét trước bản nhớ: vừa mất quyền thì thôi thấy ngay
        raise Loi(f"{d['ten']} không còn cho xem lịch.", "Chọn lại ở cuối trang Của tôi.")
    co = _nho_lich.get((bo_nao, nguoi_))
    if co and time.monotonic() - co[0] < GIU_LICH and co[1] == json.dumps(d):
        return {"ten": d["ten"], "ds": co[2]}
    nay = _nay().replace(hour=0, minute=0, second=0, microsecond=0).astimezone()
    kq = await su_kien.goi_ung_dung(
        bo_nao,
        nguoi_,
        {**d, "tham_so": {}},
        None,
        tham_so=_tham_so_lich(json.loads(c["khuon"] or "{}").get("inputSchema") or {}, nay, nay + timedelta(days=30)),
    )
    if kq.isError:
        raise Loi(f"{d['ten']} chưa trả lời được lịch.", " ".join(getattr(k, "text", "") for k in kq.content)[:200])
    ds = []
    for v in su_kien.cac_hang(kq):
        tu = next((m for k in ("start", "start_time", "startTime", "start_date", "bat_dau", "begin") if (m := _moc_lich(v.get(k)))), "")
        if tu >= f"{nay:%Y-%m-%d}":
            link = str(v.get("htmlLink") or v.get("html_link") or v.get("link") or "")
            ds.append(
                {
                    "ten": str(next((v[k] for k in ("summary", "title", "subject", "name", "ten") if v.get(k)), "Không có tên"))[:200],
                    "han": tu,
                    "link": link if link.startswith("https://") else "",
                }
            )
    ds = sorted(ds, key=lambda x: x["han"])[:100]
    _nho_lich[(bo_nao, nguoi_)] = (time.monotonic(), json.dumps(d), ds)
    return {"ten": d["ten"], "ds": ds}


# ---------- đường web ----------
router = APIRouter()


@router.get("/api/cua-toi")
def _ds(n: dict = Depends(ai), b: str = Depends(bo)):
    return tat_ca(b, n["ma"])


@router.post("/api/cua-toi")
def _them(t: dict = Body(), n: dict = Depends(ai), b: str = Depends(bo)):
    r, doi = them(b, n["ma"], t)
    return {"muc": ra(b, r), "doi": doi}


@router.patch("/api/cua-toi/cai")
def _dat_cai(t: dict = Body(), n: dict = Depends(ai), b: str = Depends(bo)):
    c = _cai(b, n["ma"])
    if "mung" in t:
        c["mung"] = bool(t["mung"])
    if "lich_ngoai" in t:
        c["lich_ngoai"] = next((x for x in cac_lich(b, n) if x["ung_dung"] == t["lich_ngoai"]), {})
    kho.ghi(
        b,
        "INSERT OR REPLACE INTO vt_cai(nguoi, mung, lich_ngoai) VALUES(?, ?, ?)",
        n["ma"],
        int(c["mung"]),
        json.dumps(c["lich_ngoai"], ensure_ascii=False),
    )
    return c


@router.get("/api/cua-toi/lich-ngoai")
async def _lich_ngoai(n: dict = Depends(ai), b: str = Depends(bo)):
    return await lich_ngoai(b, n["ma"])


@router.get("/api/cua-toi/cac-lich")
def _cac_lich(n: dict = Depends(ai), b: str = Depends(bo)):
    return cac_lich(b, n)


@router.post("/api/cua-toi/nhac")
def _xong_nhac(khoa: str = can(), n: dict = Depends(ai), b: str = Depends(bo)):
    chu = xong_tu_nhac(b, n["ma"], khoa)
    bao.da_doc(b, n["ma"], f"nhac-{khoa}")
    return {"chu": chu}


@router.post("/api/cua-toi/hoan-tac/{doi}")
def _hoan_tac(doi: str, n: dict = Depends(ai), b: str = Depends(bo)):
    return hoan_tac(b, n["ma"], doi)


@router.patch("/api/cua-toi/{ma}")
def _sua(ma: str, t: dict = Body(), n: dict = Depends(ai), b: str = Depends(bo)):
    r, doi = sua(b, n["ma"], ma, t)
    return {"muc": ra(b, r), "doi": doi}


@router.delete("/api/cua-toi/{ma}")
def _xoa(ma: str, n: dict = Depends(ai), b: str = Depends(bo)):
    return {"doi": dat_xoa(b, n["ma"], ma, True)}


@router.post("/api/cua-toi/{ma}/xong")
def _xong(ma: str, t: dict = Body({}), n: dict = Depends(ai), b: str = Depends(bo)):
    r, doi, mung = xong(b, n["ma"], ma, bool(t.get("co", True)), str(t.get("ngay") or ""))
    return {"muc": ra(b, r), "doi": doi, "mung": mung}


@router.post("/api/cua-toi/{ma}/giao")
def _giao(ma: str, n: dict = Depends(ai), b: str = Depends(bo)):
    return ra(b, giao(b, n["ma"], ma))


@router.post("/api/cua-toi/{ma}/lay-ve")
async def _lay_ve(ma: str, n: dict = Depends(ai), b: str = Depends(bo)):
    return ra(b, await lay_ve(b, n["ma"], ma))


# ---------- công cụ trong chat ----------
def _o(mo_ta: str, loai: str = "string", **them_) -> dict:
    return {"type": loai, "description": mo_ta, **them_}


CONG_CU = [
    mt.Tool(
        name="viec_cua_toi",
        description=(
            "Sổ riêng của NGƯỜI DÙNG: việc họ tự làm, lịch hẹn của họ, thói quen của họ. Nơi duy nhất giữ lời nhắc. Dùng cho: 'nhắc tôi ...', 'mai 3 giờ chiều hẹn thợ', 'thêm việc gọi ngân hàng', 'xong việc ... rồi', 'dời hẹn ...', "
            "'hôm nay tập thể dục rồi', 'hôm nay tôi có gì'. Ở đây Zero chỉ ghi và nhắc. Việc mà ZERO phải tự làm khi tới giờ (lập báo cáo, tóm tắt, theo dõi, kiểm tra) thì là `dat_viec`, không phải công cụ này."
        ),
        inputSchema={
            "type": "object",
            "required": ["lam"],
            "properties": {
                "lam": _o(
                    "xem: mọi mục đang có và việc vừa xong, kèm ghi chú, bước đã xong, bước còn lại. them: thêm mục mới. sua: đổi tên, dời giờ, sửa. xong: đánh dấu đã làm. chua_xong: bỏ dấu. bo: xoá mục.",
                    enum=["xem", "them", "sua", "xong", "chua_xong", "bo"],
                ),
                "loai": _o(
                    "viec: điều cần làm một lần hoặc lặp, có hoặc không có hạn. hen: có mặt ở đâu, gặp ai, vào giờ nào. thoi_quen: điều muốn đều đặn mỗi ngày hay vài ngày một tuần để giữ chuỗi, không nhắc giờ. "
                    "Muốn được nhắc mỗi ngày thì là viec có lap.",
                    enum=list(LOAI),
                ),
                "ten": _o("Tên mục, ngắn, bỏ chữ 'nhắc tôi' và phần giờ. Khi sửa, đánh dấu, bỏ: tên hoặc vài chữ trong tên mục đang có."),
                "ma": _o("Mã mục, khi có mấy mục tên giống nhau."),
                "ten_moi": _o("Khi sua: tên mới."),
                "luc": _o(
                    "Ngày giờ theo giờ ở đây: 2026-12-25T15:00, hoặc chỉ ngày 2026-12-25 khi người dùng không nói giờ. hen luôn cần giờ. Muốn được nhắc thì phải có giờ."
                ),
                "sau_phut": _o("Bao nhiêu phút nữa, dùng thay luc khi người dùng nói 'lát nữa', '15 phút nữa'.", "integer"),
                "nhac_truoc": _o(
                    "Nhắc trước bao nhiêu phút. Người dùng không nói thì bỏ trống: hẹn nhắc trước 30 phút, việc nhắc đúng giờ. -1 là không nhắc.",
                    "integer",
                ),
                "lap": _o(
                    "Chỉ khi lặp lại. kieu ngay: {kieu, gio}. tuan: {kieu, thu: [0 là thứ Hai ... 6 là Chủ nhật], gio}. thang: {kieu, ngay, gio}. nam: {kieu, ngay, thang, gio}. moi: {kieu, phut}, cứ mấy phút một lần, ít nhất 5. Thôi lặp thì {}.",
                    "object",
                    properties={
                        "kieu": {"type": "string", "enum": ["ngay", "tuan", "thang", "nam", "moi"]},
                        "phut": {"type": "integer"},
                        "gio": {"type": "string"},
                        "thu": {"type": "array", "items": {"type": "integer"}},
                        "ngay": {"type": "integer"},
                        "thang": {"type": "integer"},
                    },
                ),
                "sao": _o("Việc quan trọng.", "boolean"),
                "ghi_chu": _o("Địa chỉ, số điện thoại, điều cần mang theo."),
                "buoc": _o("Các bước nhỏ, nếu người dùng kể ra.", "array", items={"type": "string"}),
                "thu": _o(
                    "Với thoi_quen: các thứ phải làm, 0 là thứ Hai ... 6 là Chủ nhật. Trống là mọi ngày.",
                    "array",
                    items={"type": "integer"},
                ),
                "ngay": _o("Khi xong một thói quen của hôm trước: ngày đó, 2026-12-24."),
            },
        },
    )
]
NHAN = {"viec_cua_toi": ("Ghi vào sổ của bạn", "ten")}
GHI = {"viec_cua_toi"}


def mot_dong(r: dict, ma: bool = False) -> str:
    """Một mục bằng lời, dùng cho biên nhận và cho model."""
    chu = f"{LOAI[r['loai']]}: {r['ten']}"
    if r["loai"] == "thoi_quen":
        thu = json.loads(r["thu"])
        chu += ", " + (", ".join(lich.THU[t] for t in thu) if thu else "mỗi ngày")
    elif r["lap"]:
        chu += f", {_loi_lap(json.loads(r['lap']))}, lần tới {noi_han(r['han'])}"
    elif r["han"]:
        chu += f", {noi_han(r['han'])}"
    if r["loai"] != "thoi_quen" and "T" in (r["han"] or ""):
        chu += (
            ", không nhắc"
            if r["nhac_truoc"] is None
            else f", nhắc trước {_cach(r['nhac_truoc'])}"
            if r["nhac_truoc"]
            else ", nhắc đúng giờ"
        )
    return (f"[{r['ma']}] " if ma else "") + chu


def _ca_muc(r: dict, dau: str = "") -> str:
    """Một mục đủ như trên trang Của tôi, để model và người soát không nói ngược với sổ."""
    buoc = json.loads(r["buoc"])
    kem = {
        "bước đã xong": "; ".join(b["ten"] for b in buoc if b["xong"]),
        "bước còn lại": "; ".join(b["ten"] for b in buoc if not b["xong"]),
        "ghi chú": " ".join(r["ghi_chu"].split()),
    }
    return mot_dong(r, True) + dau + "".join(f"\n  {ten}: {chu}" for ten, chu in kem.items() if chu)


def _tim(bo_nao: str, nguoi_: str, a: dict, ds: list[dict]) -> list[dict]:
    if a.get("ma"):
        return [r for r in ds if r["ma"] == a["ma"]]
    if a.get("loai") in LOAI and any(r["loai"] == a["loai"] for r in ds):
        ds = [r for r in ds if r["loai"] == a["loai"]]
    can_ = " ".join(kho.bo_dau(str(a.get("ten") or "")).split())
    ten = {r["ma"]: " ".join(kho.bo_dau(r["ten"]).split()) for r in ds}
    if not can_:
        return []
    if y := [r for r in ds if ten[r["ma"]] == can_]:
        return y
    if y := [r for r in ds if can_ in ten[r["ma"]] or ten[r["ma"]] in can_]:
        return y
    tu = set(can_.split())
    diem = {r["ma"]: len(tu & set(ten[r["ma"]].split())) / min(len(tu), len(set(ten[r["ma"]].split()))) for r in ds}
    cao = max(diem.values(), default=0)
    return [r for r in ds if diem[r["ma"]] == cao] if cao >= 0.6 else []


def goi(l, ten: str, a: dict) -> str:
    b, ai_, lam = l.bo_nao, l.nguoi["ma"], a["lam"]
    mo_cua, dong_nguoi = _mo_cua(b, ai_), bool(l.tg and ":" in l.tg["chat"])
    if dong_nguoi and lam == "xem":
        return "Đang ở chỗ nhiều người thấy nên không đọc sổ riêng ra đây. Bảo người dùng hỏi trong khung chat riêng với Zero hoặc mở trang Của tôi."
    if lam == "xem":
        hom = f"{_nay():%Y-%m-%d}"
        xong_nay = {x["muc"] for x in kho.doc(b, "SELECT muc FROM vt_xong WHERE ngay=?", hom)}
        vua = kho.doc(
            b,
            "SELECT * FROM vt_muc WHERE nguoi=? AND xoa=0 AND xong_luc>? ORDER BY xong_luc DESC LIMIT 20",
            ai_,
            (_nay() - timedelta(days=GIU_XONG)).isoformat(),
        )
        return (
            "\n".join(
                [
                    *(
                        _ca_muc(
                            r,
                            (" (quá hạn)" if r["han"] and r["loai"] == "viec" and r["han"][:10] < hom else "")
                            + (" (hôm nay đã làm)" if r["ma"] in xong_nay else ""),
                        )
                        for r in mo_cua[:100]
                    ),
                    *(_ca_muc(r, f" (đã xong {noi_han(r['xong_luc'][:10])})") for r in vua),
                ]
            )
            or "Sổ đang trống."
        )
    if lam == "them":
        r, doi = them(b, ai_, {k: v for k, v in a.items() if k not in ("ma", "ten_moi", "ngay")})
        if not doi:
            return f"Đã có sẵn, không thêm lần nữa: {mot_dong(r)}."
        _ke(l, doi, "Đã thêm", r)
        them_ = (
            " Mục này không có giờ nên sẽ không nhắc: nói điều đó nếu người dùng muốn được nhắc."
            if r["loai"] == "viec" and "T" not in (r["han"] or "")
            else ""
        )
        if r["nhac_luc"]:
            them_ = " Zero nhắc ở chuông trên trang" + (
                " và Telegram." if telegram.chat_cua(b, ai_) else ". Người này chưa gắn Telegram nên đừng nói sẽ nhắn Telegram."
            )
        elif r["loai"] == "thoi_quen":
            them_ = " Thói quen chỉ hiện trên trang Của tôi, không nhắn nhắc."
        return f"Đã ghi. {mot_dong(r)}.{them_} Nói lại đúng thứ, ngày, giờ này."
    ds = (
        mo_cua
        if lam != "chua_xong"
        else kho.doc(
            b, "SELECT * FROM vt_muc WHERE nguoi=? AND xoa=0 AND (xong_luc IS NOT NULL OR loai='thoi_quen') ORDER BY xong_luc DESC", ai_
        )
    )
    ung = _tim(b, ai_, a, ds)
    if len(ung) != 1:
        return ("Có mấy mục giống vậy, hỏi người dùng muốn mục nào rồi gọi lại với ma:\n" if ung else "Không có mục nào khớp. ") + (
            "" if dong_nguoi and not ung else "\n".join(mot_dong(r, True) for r in (ung or ds)[:20]) if ung or ds else "Sổ đang trống."
        )
    r, mung = ung[0], []
    if lam == "sua":
        r, doi = sua(
            b,
            ai_,
            r["ma"],
            {
                **{k: v for k, v in a.items() if k in ("luc", "sau_phut", "lap", "nhac_truoc", "sao", "ghi_chu", "buoc", "thu")},
                **({"ten": a["ten_moi"]} if a.get("ten_moi") else {}),
            },
        )
        chu = "Đã sửa"
        if not doi:
            return "Chưa có gì để đổi. Đưa phần cần đổi: luc, lap, ten_moi, nhac_truoc..."
    elif lam == "bo":
        doi, chu = dat_xoa(b, ai_, r["ma"], True), "Đã bỏ"
    else:
        r, doi, mung = xong(b, ai_, r["ma"], lam == "xong", str(a.get("ngay") or ""))
        chu = "Đã xong" if lam == "xong" else "Đã bỏ dấu xong"
        if not doi:
            return f"Mục này vốn đã như vậy: {mot_dong(r)}."
    _ke(l, doi, chu, r, mung)
    return f"{chu}. {mot_dong(r)}." + (f" Vừa đạt: {'; '.join(mung)}. Chúc một câu ngắn." if mung else "")


def _ke(l, doi: str, chu: str, r: dict, mung: list[str] = []) -> None:
    l.ke(
        "viec_toi",
        [
            *(l.vet.get("mang", {}).get("viec_toi") or []),
            {
                "doi": doi,
                "ma": r["ma"],
                "loai": r["loai"],
                "chu": chu,
                "dong": mot_dong(r),
                "mung": mung,
                "nhac": chu in ("Đã thêm", "Đã sửa") and r["loai"] != "thoi_quen" and len(r["han"] or "") > 10,
            },
        ],
    )
