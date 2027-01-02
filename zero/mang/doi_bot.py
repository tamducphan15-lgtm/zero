"""Bot khách của bản trước nằm chung trợ lý với người trong nhà: lúc mở Zero thì dời sang một trợ lý loại khách mới, chỉ có đúng tài liệu bot đang đọc.

Chép trước, đổi chỗ sau cùng: trợ lý mới nằm khuất (như trong thùng rác) tới khi đủ đồ. Hỏng hay tắt máy giữa chừng thì bot cũ vẫn chạy như chưa có gì, lần mở sau bỏ bản dở và làm lại. Bản cũ còn nguyên trên đĩa."""

import asyncio
import json
import re
import shutil
from pathlib import Path

from .. import bao, kho, nhat_ky
from . import khach, thu_muc, viec_khach

BANG_CHUNG = [
    "CREATE TABLE db_doi(tu TEXT PRIMARY KEY, sang TEXT NOT NULL, xong INTEGER NOT NULL DEFAULT 0, luc TEXT NOT NULL)"
]  # trợ lý nào đã dời bot sang trợ lý nào. xong 0: đang chép dở
_BANG = ("kh_", "bk_", "dk_")  # hộp thư, bot, đơn
_NGUOI_NHA = re.compile(
    r"người trong nhà|^- Riêng ", re.I
)  # địa chỉ thư của người nhà, lời dặn của riêng một người: không phải chuyện của lượt khách


def khach_xoa(b: str, ma: str, _cuoc: list[str]) -> None:
    """Khách xin xoá thì bản chép cũ ở trợ lý trước khi dời cũng phải hết."""
    h = kho.mot("", "SELECT tu FROM db_doi WHERE sang=? AND xong=1", b)
    if h and (kho.goc / "bo_nao" / h["tu"] / "so.db").is_file() and kho.mot(h["tu"], "SELECT 1 FROM kh_khach WHERE ma=?", ma):
        khach.xoa_khach(h["tu"], ma)


def chuyen(tu: str) -> str:
    """Dời mọi bot, kênh, cuộc chat, đơn ở trợ lý này sang một trợ lý khách mới. Trả mã trợ lý mới, trống là không có gì phải dời."""
    cu = kho.mot("", "SELECT * FROM bo_nao WHERE ma=? AND xoa_luc=''", tu)
    do = kho.mot("", "SELECT * FROM db_doi WHERE tu=?", tu)
    if do and do["xong"]:
        return ""
    if cu and do and khach.dat(tu, "doi_sang") == do["sang"]:
        return _dua_ra(cu, do["sang"])
    if not cu or cu["loai"] == "khach" or not kho.mot(tu, "SELECT 1 FROM bk_bot WHERE xoa=0 UNION SELECT 1 FROM kh_kenh WHERE xoa=0"):
        return ""
    if do:
        _bo_ban_do(do["sang"])
    moi, bot = kho.ma_moi(), kho.doc(tu, "SELECT * FROM bk_bot WHERE xoa=0 ORDER BY rowid")
    ten = next((s for x in bot if (s := json.loads(x["dat"]).get("shop"))), cu["ten"])
    with kho.mo() as con:
        con.execute("INSERT OR REPLACE INTO db_doi(tu, sang, luc) VALUES(?,?,?)", (tu, moi, kho.bay_gio()))
        con.execute(
            "INSERT INTO bo_nao(ma, ten, luc, loai, xoa_luc) VALUES(?,?,?,'khach',?)",
            (moi, f"Khách của {ten}"[:60], kho.bay_gio(), kho.bay_gio()),
        )
        con.execute(
            "INSERT INTO vai(nguoi, bo_nao, vai, thu) SELECT v.nguoi, ?, v.vai, (SELECT max(thu) + 1 FROM vai WHERE nguoi=v.nguoi) FROM vai v WHERE v.bo_nao=?",
            (moi, tu),
        )
    thu_muc.chuyen(moi, "", moi=True)
    viec = {
        x["ma"]: _chep_nguon(tu, moi, x) for x in sorted(bot, key=lambda x: not json.loads(x["dat"]).get("viec"))
    }  # việc có sẵn chép trước, bot kiểu cũ ghi thêm vào sau
    _chep_so(tu, moi, viec)
    return _dua_ra(cu, moi)


def _dua_ra(cu: dict, moi: str) -> str:
    """Trợ lý mới đã đủ đồ: hiện ra cho mọi người, và báo chuông một dòng."""
    with kho.mo() as con:
        con.execute("UPDATE bo_nao SET xoa_luc='' WHERE ma=?", (moi,))
        con.execute("UPDATE db_doi SET xong=1 WHERE tu=?", (cu["ma"],))
    ten = kho.mot("", "SELECT ten FROM bo_nao WHERE ma=?", moi)["ten"]
    nhat_ky.ghi(moi, "Dời bot khách sang trợ lý riêng", cu["ten"])
    for n in khach.quan_ly(moi):
        bao.gui(
            moi,
            n,
            "can_quyet",
            "Bot khách nay ở một trợ lý riêng",
            f"Trợ lý {ten} chỉ có tài liệu bot đang đọc, nên khách không hỏi ra được chuyện khác trong trợ lý {cu['ten']}. Kênh, cuộc chat, đơn đã sang đủ, bot vẫn như trước.",
            viec="khach",
            ma=f"bot-doi-nha-{moi}-{n}",
        )
    return moi


def _bo_ban_do(moi: str) -> None:
    for lenh in ("DELETE FROM vai WHERE bo_nao=?", "DELETE FROM bo_nao WHERE ma=? AND xoa_luc<>''"):
        kho.ghi("", lenh, moi)


def _chep_nguon(tu: str, moi: str, bot: dict) -> str:
    """Tệp nguồn và quy định của một bot, đúng đường dẫn cũ để dòng Nguồn còn trỏ đúng. Trả việc mà bot sẽ đọc ở trợ lý mới."""
    a, b = (thu_muc.nha(x) / "cong-viec" for x in (tu, moi))
    chung = "\n".join(d for d in thu_muc.doc(a / "QUY-DINH.md").splitlines() if not _NGUOI_NHA.search(d))
    if chung.strip():
        (b / "QUY-DINH.md").write_text(chung + "\n", "utf-8")
    viec = json.loads(bot["dat"]).get("viec") or ""
    if viec and viec_khach.con(tu, viec):
        cac = [*viec_khach.cac_tep(tu, viec), f"{viec}/QUY-DINH.md"]
        (b / viec).mkdir(parents=True, exist_ok=True)
    else:  # bot lập trước 30/12/2026 đọc tài liệu của một chuyên gia
        viec, cac = viec_khach.chon(moi, "moi"), []
        for h in kho.doc(tu, "SELECT duong FROM rieng_tep WHERE chu=? ORDER BY luc, rowid", bot["chuyen_gia"]):
            if (a / h["duong"]).exists():
                cac += (
                    [Path(t.path).relative_to(a).as_posix() for t in kho.cac_tep(a / h["duong"])]
                    if (a / h["duong"]).is_dir()
                    else [h["duong"]]
                )
        cg = kho.mot(tu, "SELECT vai FROM chuyen_gia WHERE ma=?", bot["chuyen_gia"]) or {"vai": ""}
        dong = [" ".join(d.split()) for d in cg["vai"].splitlines() if d.strip()] + [
            f"{h['khi_nao'].rstrip('.:')}: {h['dung_la']}"
            for h in kho.doc(tu, "SELECT khi_nao, dung_la FROM bai_hoc WHERE nguoi=? AND bat=1 AND xoa=0 ORDER BY rowid", bot["chuyen_gia"])
        ]
        p = b / viec / "QUY-DINH.md"
        san = thu_muc.doc(p).rstrip().splitlines()
        nguon = thu_muc.tach_nguon(san)[2]
        cho = len(san) if nguon is None else nguon
        p.write_text("\n".join([*san[:cho], "", *(f"- {d.lstrip('-* ')}" for d in dong), "", *san[cho:]]).rstrip() + "\n", "utf-8")
    for d in cac:
        if (a / d).is_file() and Path(d).suffix.lower() in viec_khach.DOC_DUOC:
            den = b / d if d.startswith(("_du-an/", "_du-lieu/")) else b / viec / "_du-lieu" / d
            den.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(a / d, den)
    for h in kho.doc(tu, "SELECT hoi, dap FROM bk_hoc WHERE bot=? AND bat=1 ORDER BY rowid", bot["ma"]):
        viec_khach.day(moi, viec, " ".join(h["hoi"].split())[:200].strip(" .?"), h["dap"])
    return viec


def _chep_so(tu: str, moi: str, viec: dict[str, str]) -> None:
    """Kênh, khách, tin, bot, đơn sang sổ mới rồi mới tắt ở sổ cũ, trong một giao dịch giữ sổ cũ: tin khách tới giữa lúc chép thì đợi rồi vào sổ cũ khi kênh đã tắt, kênh kéo lại ở trợ lý mới."""
    with kho.mo(tu) as a:
        a.execute("UPDATE kh_kenh SET bat=bat")  # giữ quyền ghi từ đây
        with kho.mo(moi) as b:
            for (bang,) in b.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND substr(name, 1, 3) IN (?,?,?)", _BANG
            ).fetchall():
                cot = [h["name"] for h in b.execute(f"PRAGMA table_info({bang})")]
                b.execute(f"DELETE FROM {bang}")
                b.executemany(
                    f"INSERT INTO {bang}({','.join(cot)}) VALUES({','.join('?' * len(cot))})",
                    [tuple(h) for h in a.execute(f"SELECT {','.join(cot)} FROM {bang}")],
                )
            for ma, v in viec.items():
                b.execute("UPDATE bk_bot SET chuyen_gia='', dat=json_set(dat, '$.viec', ?) WHERE ma=?", (v, ma))
            b.execute("DELETE FROM bk_nhap WHERE kem<>''")  # câu để sẵn dựa vào tệp ở chỗ cũ: khách còn đợi thì soạn lại
        if (cu := kho.goc / "bo_nao" / tu / "khach").is_dir():
            shutil.copytree(cu, kho.goc / "bo_nao" / moi / "khach", dirs_exist_ok=True)
        a.execute("UPDATE kh_kenh SET xoa=1 WHERE xoa=0")
        a.execute("UPDATE bk_bot SET xoa=1 WHERE xoa=0")
        a.execute(
            "INSERT OR REPLACE INTO kh_dat(khoa, gia) VALUES('doi_sang', ?)", (json.dumps(moi),)
        )  # từ đây bản mới là bản đang dùng, tắt máy ngay sau dòng này thì lần mở sau chỉ còn việc đưa nó ra


async def chay_nen() -> None:
    for b in kho.moi_bo_nao():
        try:
            await asyncio.to_thread(chuyen, b)
        except Exception:
            nhat_ky.log.exception("Chưa dời được bot khách sang trợ lý riêng")
