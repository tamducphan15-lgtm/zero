"""Chi phí: mỗi ngày tốn bao nhiêu, vì nguồn nào, ai làm, việc gì, model nào; gói Claude còn bao nhiêu; đặt trần và nhắc mốc; ba chỗ tốn nhất kèm cách bớt.

Số của từng câu trả lời nằm sẵn trong `tin.vet`. Lời gọi model chạy nền không thuộc câu nào thì ghi vào sổ `cp_nen`. Bot khách có sổ riêng `bk_luot`, ở đây chỉ cộng vào. Tiền là giá bán lẻ do Claude Code báo; máy khác chỉ báo số chữ, không báo tiền thì không đoán."""

import asyncio
import json
import re
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta

from fastapi import APIRouter, Depends

from .. import bao, kho, nguoi, nhat_ky, viec_nen
from ..duong import bo, chi_chu, tuy
from ..loi import Loi
from . import don_khach, model, tro_chuyen

BANG_CHUNG = [
    """
    CREATE TABLE cp_nen(so INTEGER PRIMARY KEY AUTOINCREMENT, nao TEXT NOT NULL, viec TEXT NOT NULL, may TEXT NOT NULL, model TEXT NOT NULL, token_vao INTEGER NOT NULL, token_dem INTEGER NOT NULL,
        token_ra INTEGER NOT NULL, tien REAL, luc TEXT NOT NULL);
    CREATE INDEX cp_nen_theo_luc ON cp_nen(luc);
    CREATE TABLE cp_han(loai TEXT PRIMARY KEY, dung REAL NOT NULL, het_han REAL NOT NULL, luc TEXT NOT NULL, da_nhac INTEGER NOT NULL DEFAULT 0);
    CREATE TABLE cp_dat(ten TEXT PRIMARY KEY, gia TEXT NOT NULL);
    """
]
# cp_han: phần đã dùng của gói Claude trong từng cửa sổ, do chính Claude Code báo. cp_dat: ngay, thang là trần tính bằng đô; phanh là chạm trần thì tắt Zero tự làm việc nền; nhac là các mốc đã nhắc
HAN = {
    "five_hour": "Cửa sổ 5 giờ",
    "seven_day": "Cả tuần",
    "seven_day_opus": "Cả tuần, riêng Opus",
    "seven_day_sonnet": "Cả tuần, riêng Sonnet",
}
MOC, MOC_GOI = (50, 80, 100), (80, 95)
VIEC = {
    don_khach.LOI_DOI: "Xem câu trả lời khách có đổi đơn không",
    tro_chuyen.LOI_TEN: "Đặt tên cuộc trò chuyện",
    tro_chuyen.LOI_GOI_Y: "Gợi ý câu tiếp theo",
}
NGUON = {
    "chat": "Trò chuyện",
    "telegram": "Telegram",
    "lich": "Việc theo lịch",
    "giao": "Phần việc giao",
    "team": "Phòng cũ",
    "code": "Trang Code",
    "khach": "Bot khách",
    "soan": "Soạn sẵn cho khách",
    "nen": "Việc nền",
}
router = APIRouter()


# ---------- ghi ----------
def ghi_nen(bo_nao: str, viec: str, may: str, v: dict) -> None:
    """Một lời gọi model chạy nền. `viec` là lời dẫn của việc đó, hay tên việc."""
    if not v.get("token_vao") and not v.get("tien"):
        return
    kho.them(
        "",
        "cp_nen",
        nao=bo_nao,
        viec=VIEC.get(viec) or (viec if len(viec) < 60 else "Việc nền khác"),
        may=may,
        model=v.get("model") or "",
        token_vao=v.get("token_vao", 0),
        token_dem=v.get("token_dem", 0),
        token_ra=v.get("token_ra", 0),
        tien=v.get("tien"),
        luc=kho.bay_gio(),
    )


def ghi_han(tin: dict) -> None:
    """Claude Code báo gói tháng đã dùng tới đâu, ở đầu mỗi lượt."""
    for loai, c in (tin.get("unifiedWindows") or {}).items():
        dung, het = c.get("utilization"), c.get("resetsAt")
        if loai not in HAN or dung is None or not het:
            continue
        cu = kho.mot("", "SELECT * FROM cp_han WHERE loai=?", loai)
        da = cu["da_nhac"] if cu and cu["het_han"] == het else 0
        moc = max((m for m in MOC_GOI if dung * 100 >= m > da), default=0)
        kho.ghi(
            "",
            "INSERT OR REPLACE INTO cp_han(loai, dung, het_han, luc, da_nhac) VALUES(?,?,?,?,?)",
            loai,
            dung,
            het,
            kho.bay_gio(),
            moc or da,
        )
        if moc:
            _nhac(
                f"Gói Claude đã dùng {dung:.0%} {HAN[loai].lower()}",
                f"Có lượt lại lúc {datetime.fromtimestamp(het):%H:%M ngày %d/%m}. Việc nặng thì để sau giờ đó, hoặc bật máy dự phòng ở trang Model.",
            )


def _nhac(tieu_de: str, chu: str) -> None:
    chu_ = kho.mot("", "SELECT ma FROM nguoi WHERE la_chu=1")
    if chu_ and (nao := nguoi.bo_nao_cua(chu_["ma"])):
        bao.gui(nao[0]["ma"], chu_["ma"], "nhac", tieu_de, chu, viec="chi-phi/")


def sau_luot(l, trang_thai: str) -> None:
    viec_nen.chay_nen(asyncio.to_thread(xem_tran))


# ---------- trần ----------
def dat() -> dict:
    d = {h["ten"]: json.loads(h["gia"]) for h in kho.doc("", "SELECT * FROM cp_dat")}
    return {"ngay": d.get("ngay"), "thang": d.get("thang"), "phanh": bool(d.get("phanh")), "nhac": d.get("nhac", {})}


def _ghi_dat(ten: str, gia) -> None:
    kho.ghi("", "INSERT OR REPLACE INTO cp_dat(ten, gia) VALUES(?,?)", ten, json.dumps(gia))


def xem_tran() -> None:
    """Qua một mốc thì nhắc đúng một lần cho mốc cao nhất. Chạm trần mà có bật phanh thì tắt Zero tự làm việc nền ở mọi trợ lý."""
    d, nay = dat(), date.today()
    for ky, tu, ten in (("ngay", nay, "hôm nay"), ("thang", nay.replace(day=1), "tháng này")):
        if not d[ky]:
            continue
        khoa, tien = f"{ky} {tu} {d[ky]}", tong_tien(tu)
        moc = max((m for m in MOC if tien * 100 >= m * d[ky] and m > d["nhac"].get(khoa, 0)), default=0)
        if not moc:
            continue
        d["nhac"] = {k: v for k, v in d["nhac"].items() if k.split()[0] != ky} | {khoa: moc}
        _ghi_dat("nhac", d["nhac"])
        phanh = moc == 100 and d["phanh"]
        if phanh:
            for b in kho.moi_bo_nao():
                kho.ghi(b, "INSERT INTO bv_dat(ten, gia) VALUES('che_do', 'tat') ON CONFLICT(ten) DO UPDATE SET gia='tat'")
                nhat_ky.ghi(b, "Tắt Zero tự làm việc nền", "chạm trần chi phí")
        _nhac(
            f"Chi phí {ten} đã tới {moc}% mức trần",
            f"Đã tốn {_do(tien)} trên trần {_do(d[ky])}."
            + (" Đã tắt Zero tự làm việc nền ở mọi trợ lý, bật lại ở trang Việc. Trò chuyện và lời nhắc vẫn chạy." if phanh else ""),
        )


def _do(tien: float) -> str:
    return f"{tien:.2f}".replace(".", ",") + " đô"


# ---------- cộng ----------
def tong_tien(tu: date) -> float:
    cau = sum(
        kho.mot(
            b,
            "SELECT (SELECT ifnull(sum(json_extract(vet, '$.tien')), 0) FROM tin WHERE vai='zero' AND luc>=?) + (SELECT ifnull(sum(tien), 0) FROM bk_luot WHERE luc>=?) t",
            tu.isoformat(),
            tu.isoformat(),
        )["t"]
        for b in kho.moi_bo_nao()
    )
    return cau + kho.mot("", "SELECT ifnull(sum(tien), 0) t FROM cp_nen WHERE luc>=?", tu.isoformat())["t"]


def _cac_luot(bo_nao: str, tu: str) -> list[dict]:
    """Mọi câu trả lời và lời gọi nền của một trợ lý từ ngày đó, cùng một khuôn."""
    ds = kho.doc(
        bo_nao,
        """SELECT substr(t.luc, 1, 10) ngay, json_extract(t.vet, '$.tien') tien, ifnull(json_extract(t.vet, '$.token_vao'), 0) vao, ifnull(json_extract(t.vet, '$.token_dem'), 0) dem,
            ifnull(json_extract(t.vet, '$.token_ra'), 0) ra, ifnull(json_extract(t.vet, '$.model'), '') model, h.loai, h.ma hoi_thoai, h.ten cuoc, v.ma viec, v.ten ten_viec, t.chu LIKE ? im,
            EXISTS(SELECT 1 FROM tg_di WHERE loai='tra' AND khoa=t.ma) tg, (SELECT count(*) FROM json_each(t.cac_buoc) WHERE value ->> '$.ten' IN ('Read', 'Grep', 'Glob')) mo_tep
        FROM tin t LEFT JOIN ban_cat k ON k.ma=t.hoi_thoai JOIN hoi_thoai h ON h.ma=ifnull(k.cuoc, t.hoi_thoai) LEFT JOIN lan_chay c ON c.ma=t.lan LEFT JOIN viec v ON v.ma=c.viec
        WHERE t.vai='zero' AND t.trang_thai<>'dang' AND t.luc>=? AND json_extract(t.vet, '$.token_vao')>0""",
        "Không có gì mới%",
        tu,
    )
    for x in ds:
        x["nguon"] = "lich" if x["viec"] else {"nen": "giao", "": "telegram" if x["tg"] else "chat"}.get(x["loai"], x["loai"])
    khach_ = {"vao": 0, "dem": 0, "ra": 0, "nguon": "khach", "hoi_thoai": "", "cuoc": "Bot khách", "viec": "", "im": 0}
    ds += [
        {
            **khach_,
            "ngay": x["luc"][:10],
            "tien": x["tien"],
            "model": x["model"],
            "ten_viec": {"doc": "Đọc tin khách tìm đơn", "ho": "Soạn sẵn câu trả lời khách"}.get(
                x["ket"], "Bot trả lời và chạy bộ đề, bản trước"
            ),
            **({"nguon": "soan", "cuoc": "Soạn sẵn cho khách"} if x["ket"] == "ho" else {}),
        }
        for x in kho.doc(bo_nao, "SELECT luc, tien, model, ket FROM bk_luot WHERE luc>=? AND (tien>0 OR model<>'')", tu)
    ]
    return ds + [
        {
            "ngay": x["luc"][:10],
            "tien": x["tien"],
            "vao": x["token_vao"],
            "dem": x["token_dem"],
            "ra": x["token_ra"],
            "model": x["model"] or x["may"],
            "nguon": "nen",
            "hoi_thoai": "",
            "cuoc": "",
            "viec": "",
            "ten_viec": x["viec"],
            "im": 0,
        }
        for x in kho.doc("", "SELECT * FROM cp_nen WHERE nao=? AND luc>=?", bo_nao, tu)
    ]


def _nhom(ds: list[dict], khoa) -> list[dict]:
    ra: dict = defaultdict(Counter)
    for x in ds:
        if k := khoa(x):
            ra[k].update(tien=x["tien"] or 0, vao=x["vao"], ra=x["ra"], lan=1)
    return [
        {"ten": k, "tien": round(c["tien"], 4), "chu": c["vao"] + c["ra"], "lan": c["lan"]}
        for k, c in sorted(ra.items(), key=lambda x: (-x[1]["tien"], -x[1]["vao"]))
    ]


def tong_hop(bo_nao: str, ngay: int) -> dict:
    """`tong` và `bo_nao` tính cả máy; phần còn lại là của trợ lý đang mở."""
    tu = date.today() - timedelta(days=ngay - 1)
    ds = _cac_luot(bo_nao, tu.isoformat())
    theo_ngay = {x["ten"]: x for x in _nhom(ds, lambda x: x["ngay"])}
    cac_nao = []
    for b in kho.doc("", "SELECT ma, ten FROM bo_nao WHERE xoa_luc=''"):
        x = _nhom(ds if b["ma"] == bo_nao else _cac_luot(b["ma"], tu.isoformat()), lambda _: b["ten"])
        cac_nao += x
    ngoai = _nhom(
        [
            {**dict(x), "vao": x["token_vao"], "ra": x["token_ra"]}
            for x in kho.doc(
                "", "SELECT * FROM cp_nen WHERE luc>=? AND nao NOT IN (SELECT ma FROM bo_nao WHERE xoa_luc='')", tu.isoformat()
            )
        ],
        lambda _: "Không thuộc trợ lý nào",
    )
    khong_tien = [x for x in ds if x["tien"] is None]
    return {
        "tu": tu.isoformat(),
        "tong": round(sum(x["tien"] or 0 for x in ds), 4),
        "lan": len(ds),
        "vao": sum(x["vao"] for x in ds),
        "dem": sum(x["dem"] for x in ds),
        "ra": sum(x["ra"] for x in ds),
        "khong_tien": {"lan": len(khong_tien), "chu": sum(x["vao"] + x["ra"] for x in khong_tien)},
        "ca_may": round(sum(x["tien"] for x in cac_nao + ngoai), 4),
        "ngay": [
            {"ngay": (n := (tu + timedelta(days=i)).isoformat()), **{k: theo_ngay.get(n, {}).get(k, 0) for k in ("tien", "chu", "lan")}}
            for i in range(ngay)
        ],
        "nguon": _nhom(ds, lambda x: NGUON.get(x["nguon"], x["nguon"])),
        "viec": _nhom(ds, lambda x: x["ten_viec"])[:12],
        "model": _nhom(ds, lambda x: x["model"] or "không rõ"),
        "bo_nao": sorted(cac_nao + ngoai, key=lambda x: -x["tien"]),
        "ton": ton_nhat(ds, ngay),
    }


def _doi_model(cac: list[dict]) -> dict:
    """Quá nửa tiền của chỗ này nằm ở một model Claude đắt hơn model dùng hằng ngày thì nói ra: đó là cách bớt nhanh nhất."""
    gia: Counter = Counter()
    for x in cac:
        gia[x["model"]] += x["tien"] or 0
    nang, tien = gia.most_common(1)[0]
    if not re.search(r"fable|opus", nang) or tien * 2 < sum(gia.values()):
        return {}
    re_hon = model.CLAUDE[1]["ten"]
    moi_cau = f"{tien / sum(x['model'] == nang for x in cac):.2f}".replace(".", ",")
    return {
        "doi": re_hon,
        "cach": f"Phần lớn chạy {model.ten_ngan(nang)}, khoảng {moi_cau} đô một câu. Việc hằng ngày thì {re_hon} đủ giỏi và rẻ hơn nhiều.",
    }


def ton_nhat(ds: list[dict], ngay: int) -> list[dict]:
    """Ba chỗ tốn nhất: một việc theo lịch, một cuộc trò chuyện, hay một loại việc nền. Mỗi chỗ một cách bớt, chọn theo số đo của chính nó."""
    cum: dict = defaultdict(list)
    for x in ds:
        cum[
            ("viec", x["viec"], x["ten_viec"])
            if x["viec"]
            else ("nen", "", x["ten_viec"])
            if x["nguon"] == "nen"
            else (x["nguon"], x["hoi_thoai"], x["cuoc"])
        ].append(x)
    tong, ra = sum(x["tien"] or 0 for x in ds), []
    for (loai, ma, ten), cac in sorted(cum.items(), key=lambda c: -sum(x["tien"] or 0 for x in c[1]))[:3]:
        tien, n = sum(x["tien"] or 0 for x in cac), len(cac)
        if tien <= 0:
            continue
        gom = f"{n} lượt"
        doc, im = sum(x["vao"] for x in cac) // n, sum(bool(x["im"]) for x in cac)
        if loai == "viec":
            cach = (
                f"{im} trong {n} lần chạy không có gì mới. Giãn lịch ra, hoặc đổi sang chạy khi có sự kiện."
                if im * 2 > n
                else f"Chạy {n} lần trong {ngay} ngày. Giãn lịch ra nếu không cần dày như vậy."
                if n > 2 * ngay
                else "Ghi rõ trong lời giao chỉ đọc nguồn nào, để mỗi lần khỏi đọc rộng."
                if doc > 150_000
                else "Ghi rõ trong lời giao cần tới đâu thì dừng, để mỗi lần khỏi làm dư."
            )
        elif loai == "nen":
            cach = f"Chạy {n} lần phía sau, dùng model nhẹ rồi. Phần này giảm khi số câu hỏi và tài liệu mới giảm."
        elif loai == "khach":
            gom = ", ".join(f"{ten_viec.lower()} {so} lượt" for ten_viec, so in Counter(x["ten_viec"] for x in cac).most_common())
            cach = "Khách nhắn nhiều thì phần này tăng. Đặt trần mỗi tháng ở trang Khách, thẻ Bot soạn sẵn."
        elif loai == "soan":
            gom = f"{n} câu, chừng {_do(tien / n)} một câu"
            cach = "Zero soạn sẵn cho từng khách đang đợi. Muốn bớt thì tắt Tự soạn sẵn ở trang Khách, thẻ Bot soạn sẵn: chỉ soạn khi bấm."
        elif loai == "code":
            cach = (
                "Tách mỗi việc một phiên. Phiên dài thì câu nào cũng phải đọc lại cả phiên."
                if n > 12
                else "Nói rõ tệp nào cần sửa ngay từ đầu, để Zero khỏi đọc cả kho."
                if sum(x["mo_tep"] for x in cac) > 6 * n
                else "Phiên mới nào cũng phải đọc phần dặn dò từ đầu. Việc nhỏ cùng một chỗ thì nhắn tiếp trong phiên đang mở."
            )
        else:
            cach = (
                "Cuộc này dài nên câu nào cũng phải đọc lại từ đầu. Xong một chuyện thì mở cuộc mới."
                if n > 12 or doc > 200_000
                else "Cuộc mới nào cũng phải đọc phần dặn dò từ đầu. Còn cùng một chuyện thì hỏi tiếp trong cuộc đang mở."
            )
        ra.append(
            {
                "ten": ten or "Cuộc chưa có tên",
                "loai": NGUON["lich" if loai == "viec" else loai] if loai in NGUON or loai == "viec" else loai,
                "tien": round(tien, 4),
                "phan": round(tien * 100 / tong) if tong else 0,
                "lan": n,
                "gom": gom[0].upper() + gom[1:],
                "cach": cach,
                **(_doi_model(cac) if loai not in ("nen", "khach", "soan") else {}),
                "mo": f"#/viec/{ma}"
                if loai == "viec"
                else f"#/code/{ma}"
                if loai == "code"
                else "#/khach/bot"
                if loai in ("khach", "soan")
                else f"#/tro-chuyen/{ma}"
                if ma
                else "",
            }
        )
    return ra


# ---------- đường web ----------
@router.get("/api/chi-phi")
def xem(ngay: int = 30, n: dict = Depends(chi_chu), b: str = Depends(bo)):
    nay = date.today()
    return {
        **tong_hop(b, max(1, min(ngay, 366))),
        "dat": {k: v for k, v in dat().items() if k != "nhac"},
        "hom_nay": round(tong_tien(nay), 4),
        "thang_nay": round(tong_tien(nay.replace(day=1)), 4),
        "goi": [
            {
                "ten": HAN[h["loai"]],
                "dung": h["dung"],
                "het_han": h["het_han"],
                "luc": h["luc"],
                "da_qua": h["het_han"] < datetime.now().timestamp(),
            }
            for h in kho.doc("", "SELECT * FROM cp_han ORDER BY loai")
        ],
    }


@router.put("/api/chi-phi/tran")
def dat_tran(ngay: float | None = tuy(), thang: float | None = tuy(), phanh: bool | None = tuy(), n: dict = Depends(chi_chu)):
    if any(x is not None and not 0 < x < 100_000 for x in (ngay, thang)):
        raise Loi("Mức trần phải lớn hơn 0. Không muốn đặt trần thì để trống.")
    for ten, gia in (("ngay", ngay), ("thang", thang), ("phanh", bool(phanh))):
        _ghi_dat(ten, gia)
    xem_tran()
    return {k: v for k, v in dat().items() if k != "nhac"}
