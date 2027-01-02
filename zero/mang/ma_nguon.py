"""Trang Code: mỗi phiên là một hội thoại làm trong một thư mục mã, có mốc trước mỗi lượt đổi tệp, cây làm việc riêng, ba mức quyền, cửa sổ dòng lệnh, và GitHub.

Phiên dùng lại trọn khung trò chuyện: hội thoại `loai='code'`, `dung_luot` đổi thư mục làm và mức quyền của lượt. Git ở `zero/kho_git.py`, cửa sổ lệnh ở `zero/cua_so_lenh.py`."""

import asyncio
import os
import shutil
import threading
from collections import defaultdict
from pathlib import Path
from urllib.parse import urlparse

import mcp.types as mt
from fastapi import APIRouter, Depends, WebSocket

from .. import bao, cua_so_lenh, hoi_thoai, kho, kho_git, luot, nguoi, nhat_ky, phien_claude, viec_nen
from ..duong import ai, bo, can, chi_chu, tu_may_nay, tuy
from ..loi import Loi
from ..xung_ho import anh
from . import tep

# thu_muc: nơi làm thật. goc: thư mục người chọn, khác thu_muc khi có cây làm việc riêng. nhanh: nhánh của cây riêng. mang_sang: chuyện của phiên Claude Code vừa nhận, kể ở câu đầu rồi xoá.
# nhac: điều vừa xảy ra ngoài cuộc trò chuyện mà Zero cần biết ở câu tới. pr, ci, ci_ma, lan_sua, tu_sua: đề xuất gộp trên GitHub, kiểm tra tự động, đã tự sửa mấy lần, câu đang tự sửa.
BANG = [
    """
    CREATE TABLE ma_phien(hoi_thoai TEXT PRIMARY KEY, goc TEXT NOT NULL, thu_muc TEXT NOT NULL, nhanh TEXT NOT NULL DEFAULT '', muc TEXT NOT NULL DEFAULT 'toan_quyen',
        mang_sang TEXT NOT NULL DEFAULT '', nhac TEXT NOT NULL DEFAULT '', pr INTEGER, pr_url TEXT NOT NULL DEFAULT '', ci TEXT NOT NULL DEFAULT '', ci_ma TEXT NOT NULL DEFAULT '',
        lan_sua INTEGER NOT NULL DEFAULT 0, tu_sua TEXT NOT NULL DEFAULT '');
    CREATE TABLE ma_moc(so INTEGER PRIMARY KEY AUTOINCREMENT, hoi_thoai TEXT NOT NULL, tin TEXT NOT NULL DEFAULT '', vi TEXT NOT NULL, cay TEXT NOT NULL, luc TEXT NOT NULL);
    CREATE INDEX ma_moc_theo_phien ON ma_moc(hoi_thoai, so);
    """,
    "ALTER TABLE ma_moc ADD COLUMN ve_so INTEGER",
    "ALTER TABLE ma_moc ADD COLUMN ten TEXT NOT NULL DEFAULT ''",
]  # ve_so: mốc cất ngay trước khi trả về, và đã trả về mốc nào
MUC = {
    "doc": "chỉ xem và lập kế hoạch, không đổi tệp nào, không chạy lệnh",
    "de_xuat": "làm trong thư mục này, gửi hay đẩy gì ra ngoài thì hỏi trước",
    "toan_quyen": "tự làm hết trong thư mục này",
}
SUA_NHIEU_NHAT, NHIP = 3, 60
GIU_MOC = 30 * 86400  # giây: phiên đã xoá mà cây riêng còn tệp chưa lưu thì mốc của nó nằm lại chừng này
router = APIRouter(prefix="/api/ma-nguon")
_khoa: dict[str, threading.RLock] = defaultdict(threading.RLock)  # mỗi phiên một lần đụng git


# ---------- sổ ----------
def lay(bo_nao: str, nguoi: str, ma: str) -> dict:
    p = kho.mot(
        bo_nao,
        "SELECT p.*, h.ten FROM ma_phien p JOIN hoi_thoai h ON h.ma=p.hoi_thoai WHERE p.hoi_thoai=? AND h.nguoi=? AND h.an=0",
        ma,
        nguoi,
    )
    if not p:
        raise Loi("Không có phiên code này.", ma=404)
    if not Path(p["thu_muc"]).is_dir():
        raise Loi(f"Không thấy thư mục {p['thu_muc']}.", "Trả thư mục về chỗ cũ, hoặc xoá phiên này rồi mở phiên mới.", 409)
    return p


def _bong(bo_nao: str, ma: str) -> Path:
    return kho.goc / "bo_nao" / bo_nao / "moc_code" / f"{ma}.git"


def chup(bo_nao: str, p: dict, vi: str, tin: str = "") -> dict:
    """Cất một mốc, trả về dòng mốc. Y hệt mốc ngay trước thì dùng lại mốc đó, trừ khi là mốc của một lượt mới."""
    with _khoa[p["hoi_thoai"]]:
        cay = kho_git.chup(_bong(bo_nao, p["hoi_thoai"]), Path(p["thu_muc"]))
        cuoi = kho.mot(bo_nao, "SELECT * FROM ma_moc WHERE hoi_thoai=? ORDER BY so DESC LIMIT 1", p["hoi_thoai"])
        if cuoi and cuoi["cay"] == cay and not tin:
            return cuoi
        kho.them(bo_nao, "ma_moc", hoi_thoai=p["hoi_thoai"], tin=tin, vi=vi, cay=cay, luc=kho.bay_gio())
        return kho.mot(bo_nao, "SELECT * FROM ma_moc WHERE hoi_thoai=? ORDER BY so DESC LIMIT 1", p["hoi_thoai"])


def kiem_thu_muc(thu_muc: str) -> Path:
    """Thư mục mở phiên được, đường dẫn thật. Không được thì nói rõ vì sao và nên chọn gì."""
    goc = Path(thu_muc.strip().strip('"'))
    if not thu_muc.strip() or not goc.is_absolute() or not goc.is_dir():
        raise Loi(f"Không thấy thư mục {thu_muc or 'nào được chọn'}.", "Chọn lại thư mục.", 404)
    goc = kho.that(goc)
    if (
        goc.parent == goc
        or goc == Path.home()
        or Path(os.environ.get("SYSTEMROOT", "/usr")) in (goc, *goc.parents)
        or kho.cua_zero(goc)
        or any(v.is_relative_to(goc) for v in kho.viec_that())
    ):  # ở trong hay ôm cả thư mục trợ lý đều không được: lệnh máy viết đường dẫn tương đối là đọc sang
        vi_sao = (
            "là chỗ Zero giữ dữ liệu và tài liệu của các trợ lý"
            if kho.cua_zero(goc)
            else "là của hệ máy"
            if Path(os.environ.get("SYSTEMROOT", "/usr")) in (goc, *goc.parents)
            else "rộng quá, có nhiều thứ không phải mã"
        )
        raise Loi(
            f"Thư mục này {vi_sao} nên Zero không viết code ở đây.",
            "Chọn thư mục của riêng một dự án, ví dụ một thư mục con trong Documents, Desktop hoặc ổ D.",
        )
    return goc


def tao(bo_nao: str, nguoi: str, thu_muc: str, ten: str = "", cay: bool = False, muc: str = "toan_quyen", mang_sang: str = "") -> str:
    goc = kiem_thu_muc(thu_muc)
    if muc not in MUC:
        raise Loi("Không có mức này.")
    ma = hoi_thoai.tao(bo_nao, nguoi, loai="code", ten=ten.strip()[:120] or goc.name)
    noi, nhanh = goc, ""
    try:
        if cay:
            if not kho_git.la_kho(goc):
                raise Loi(
                    "Thư mục này chưa có bản git nào nên chưa làm trên bản nháp riêng được.",
                    "Bỏ chọn bản nháp riêng, vẫn có mốc để quay lại.",
                    409,
                )
            tren = Path(kho_git.goc_kho(goc))
            nhanh, dich = kho_git.ten_nhanh(ten or goc.name, ma), kho.goc / "cay_code" / ma
            kho_git.mo_cay(tren, dich, nhanh)
            noi = dich / goc.relative_to(kho.that(tren))
        kho.them(bo_nao, "ma_phien", hoi_thoai=ma, goc=str(goc), thu_muc=str(noi), nhanh=nhanh, muc=muc, mang_sang=mang_sang)
    except BaseException:
        kho.ghi(bo_nao, "DELETE FROM hoi_thoai WHERE ma=?", ma)
        raise
    chup(bo_nao, lay(bo_nao, nguoi, ma), "dau")
    return ma


def xoa(bo_nao: str, nguoi: str, ma: str) -> str:
    """Bỏ phiên. Trả về lời báo khi còn thứ chưa lưu trong cây riêng nên phải để lại."""
    p = kho.mot(
        bo_nao, "SELECT p.* FROM ma_phien p JOIN hoi_thoai h ON h.ma=p.hoi_thoai WHERE p.hoi_thoai=? AND h.nguoi=? AND h.an=0", ma, nguoi
    )
    if not p:
        raise Loi("Không có phiên code này.", ma=404)
    if _dang_chay(ma):
        raise Loi("Zero đang làm trong phiên này.", "Bấm Dừng rồi xoá lại.", 409)
    con = ""
    if p["nhanh"]:
        con = kho_git.bo_cay(Path(p["goc"]), kho.goc / "cay_code" / ma, p["nhanh"])
    hoi_thoai.doi(bo_nao, nguoi, ma, an=1)
    if not con:
        shutil.rmtree(_bong(bo_nao, ma), ignore_errors=True)
    return con


def _dang_chay(ma: str) -> bool:
    return any(l.hoi_thoai == ma for l in luot.dang_chay.values())


# ---------- lượt ----------
def dung_luot(l) -> None:
    if l.cha:
        if getattr(l.cha, "ma_nguon", None):
            l.cwd, l.bien = l.cha.cwd, l.cha.bien
        return
    if not l.hoi_thoai or not (p := kho.mot(l.bo_nao, "SELECT * FROM ma_phien WHERE hoi_thoai=?", l.hoi_thoai)):
        return
    l.ma_nguon, l.cwd, l.quyen = (
        p,
        kho.that(Path(p["thu_muc"])),
        p["muc"] if nguoi.co_may(l.nguoi) else "doc",
    )  # vào từ xa thì chỉ đọc mã và lập kế hoạch
    bien = kho_git.bien_sach()
    l.bien = {"PATH": next(v for k, v in bien.items() if k.upper() == "PATH")}


def kem_cau(l) -> str:
    if not (p := getattr(l, "ma_nguon", None)):
        return ""
    muc = l.quyen if l.quyen in MUC else p["muc"]
    nhac = [
        f"Đang ở trang Code. Thư mục làm việc: {p['thu_muc']}. Mức: {MUC[muc]}."
        + (
            ""
            if nguoi.co_may(l.nguoi)
            else f" {l.nguoi['ten']} đang vào từ xa nên lượt này chỉ đọc mã và lập kế hoạch; sửa thì làm khi ngồi ở máy chạy Zero."
        )
    ]
    if p["nhanh"]:
        nhac.append(f"Đây là cây làm việc riêng, nhánh {p['nhanh']}, tách từ {p['goc']}. Đừng sửa thư mục gốc.")
    if dan := [t for t in ("CLAUDE.md", "AGENTS.md") if (Path(p["thu_muc"]) / t).is_file()]:
        nhac.append(f"Kho có {', '.join(dan)}: chưa đọc thì đọc trước khi sửa và làm theo.")
    nhac.append(
        "Mốc trước mỗi lượt đã có Zero giữ, không cần tự chép dự phòng. Sửa lỗi thì tìm nguyên nhân, chạy bài kiểm rồi mới nói xong."
        if p["muc"] != "doc"
        else "Đọc mã rồi đưa kế hoạch: đổi tệp nào, vì sao, kiểm bằng cách nào. Bấm sang mức khác thì mới làm."
    )
    nhac.append("Nhắc tới tệp thì ghi đường dẫn trong dấu `, đừng làm thành liên kết.")
    if l.hoi and l.hoi["tep"] != "[]":
        nhac.append(f"Đường của tệp gửi kèm tính từ {kho.thu_muc_tep(l.bo_nao)}.")
    if p["nhac"]:
        nhac.append(p["nhac"])
    kho.ghi(l.bo_nao, "UPDATE ma_phien SET nhac='', mang_sang='' WHERE hoi_thoai=?", p["hoi_thoai"])
    sang = (
        f"[Phiên Claude Code vừa được đưa sang, làm tiếp từ đây. Đây là ghi chép, tệp trên đĩa mới là thật nên xem lại trước khi sửa.\n{p['mang_sang']}]\n\n"
        if p["mang_sang"]
        else ""
    )
    return f"[{' '.join(nhac)}]\n{sang}"


def truoc_buoc(l, ten: str, a: dict) -> None:
    """Mốc của lượt nằm ngay trước bước đầu tiên có thể đổi tệp, nên câu chỉ hỏi thì không tốn gì."""
    if not (p := getattr(l.goc, "ma_nguon", None)):
        return
    with _khoa[p["hoi_thoai"]]:
        if not kho.mot(l.bo_nao, "SELECT 1 FROM ma_moc WHERE tin=?", l.goc.ma):
            chup(l.bo_nao, p, "luot", l.goc.ma)


async def truoc_giao(l) -> None:
    if getattr(l, "ma_nguon", None):
        await asyncio.to_thread(_ke_doi, l)


def _ke_doi(l) -> None:
    """Dưới câu trả lời: lượt này đã đổi những tệp nào."""
    moc = kho.mot(l.bo_nao, "SELECT * FROM ma_moc WHERE tin=?", l.ma)
    if moc and (ds := doi(l.bo_nao, l.ma_nguon, moc["so"])["tep"]):
        l.ke("ma_nguon", {"moc": moc["so"], "tep": ds[:50], "tong": len(ds)})


def sau_luot(l, trang_thai: str) -> None:
    if (
        getattr(l, "ma_nguon", None)
        and l.hoi
        and trang_thai == "xong"
        and kho.ghi(l.bo_nao, "UPDATE ma_phien SET tu_sua='' WHERE hoi_thoai=? AND tu_sua=?", l.hoi_thoai, l.hoi["ma"])
    ):
        viec_nen.chay_nen(_day_sau_khi_sua(l.bo_nao, l.nguoi, l.hoi_thoai))


# ---------- mốc và khác biệt ----------
def _moc(bo_nao: str, ma: str, so: int | None) -> dict:
    """Trống là mốc đầu tiên của phiên."""
    m = kho.mot(bo_nao, "SELECT * FROM ma_moc WHERE hoi_thoai=? AND so=ifnull(?, so) ORDER BY so LIMIT 1", ma, so)
    if not m:
        raise Loi("Mốc này không còn nữa.", ma=404)
    return m


def doi(bo_nao: str, p: dict, tu: int | None) -> dict:
    """Từ một mốc tới bây giờ thư mục đã đổi gì."""
    with _khoa[p["hoi_thoai"]]:
        m, bong, thu_muc = _moc(bo_nao, p["hoi_thoai"], tu), _bong(bo_nao, p["hoi_thoai"]), Path(p["thu_muc"])
        nay = kho_git.chup(bong, thu_muc)
        return {"tu": m["so"], "nay": nay, "tep": kho_git.cac_tep_doi(bong, thu_muc, m["cay"], nay)}


def ve(bo_nao: str, p: dict, so: int) -> dict:
    """Trả thư mục về một mốc. Lúc này cũng được cất lại, nên đổi ý thì quay lại được."""
    if _dang_chay(p["hoi_thoai"]):
        raise Loi("Zero đang làm trong phiên này.", "Đợi xong hoặc bấm Dừng rồi làm lại.", 409)
    with _khoa[p["hoi_thoai"]]:
        m, truoc = _moc(bo_nao, p["hoi_thoai"], so), chup(bo_nao, p, "truoc_khi_ve")
        kho_git.ve(_bong(bo_nao, p["hoi_thoai"]), Path(p["thu_muc"]), truoc["cay"], m["cay"])
        kho.ghi(bo_nao, "UPDATE ma_moc SET ve_so=? WHERE so=?", m["so"], truoc["so"])
    kho.ghi(
        bo_nao,
        "UPDATE ma_phien SET nhac=? WHERE hoi_thoai=?",
        f"Người dùng vừa trả các tệp về như lúc {m['luc'][:16].replace('T', ' ')}: đọc lại tệp trước khi sửa tiếp.",
        p["hoi_thoai"],
    )
    return {"truoc": truoc["so"]}


def da_ve(bo_nao: str, ma: str) -> dict[str, str]:
    """Câu trả lời nào có thay đổi đang bị trả lại, từ lúc nào. Trả về rồi đổi ý thì thôi không tính nữa."""
    ds, bo_, luc_do = kho.doc(bo_nao, "SELECT so, tin, vi, luc, ve_so FROM ma_moc WHERE hoi_thoai=? ORDER BY so", ma), {}, {}
    for m in ds:
        luc_do[m["so"]] = bo_
        if m["ve_so"] in luc_do:
            bo_ = luc_do[m["ve_so"]] | {x["tin"]: m["luc"] for x in ds if x["tin"] and m["ve_so"] <= x["so"] <= m["so"]}
    return bo_


# ---------- GitHub ----------
def day(bo_nao: str, p: dict, loi: str) -> dict:
    """Lưu thay đổi thành một bản, đẩy nhánh riêng, mở đề xuất gộp nếu máy có gh. Đang đứng ở nhánh chính thì tách nhánh trước."""
    noi = Path(p["thu_muc"])
    with _khoa[p["hoi_thoai"]]:
        t = kho_git.tinh_trang(noi)
        if not t["git"]:
            raise Loi("Thư mục này chưa phải kho git nên chưa đẩy lên được.", "Nhờ Zero tạo kho git cho thư mục này trước.", 409)
        if t["nhanh"] in ("", t["chinh"]):
            t["nhanh"] = kho_git.ten_nhanh(p["ten"], p["hoi_thoai"])
            kho_git.git(noi, "switch", "-c", t["nhanh"])
        kho_git.luu_ban(noi, loi)
        if not t["xa"]:
            raise Loi(
                "Đã lưu thành một bản trên máy, nhưng kho này chưa nối tới nơi nào để đẩy lên.",
                "Tạo kho trên GitHub rồi nhờ Zero nối vào.",
                409,
            )
        kho_git.git(noi, "push", "-q", "-u", "origin", t["nhanh"], cho=1800)
        if not kho_git.lenh_gh():
            return {
                "nhanh": t["nhanh"],
                "pr": None,
                "ghi_chu": "Đã đẩy nhánh lên. Máy chưa có chương trình gh nên Zero chưa mở được đề xuất gộp và chưa theo dõi được kiểm tra tự động.",
            }
        if not p["pr"]:
            url = kho_git.gh(
                noi, "pr", "create", "--head", t["nhanh"], "--base", t["chinh"], "--title", loi.splitlines()[0][:120], "--body", loi
            ).splitlines()[-1]
            p |= {"pr": int(url.rstrip("/").rsplit("/", 1)[-1]), "pr_url": url}
        kho.ghi(bo_nao, "UPDATE ma_phien SET pr=?, pr_url=?, ci='dang' WHERE hoi_thoai=?", p["pr"], p["pr_url"], p["hoi_thoai"])
        return {"nhanh": t["nhanh"], "pr": p["pr"], "ghi_chu": f"Đã đẩy nhánh {t['nhanh']} lên. Zero đang theo dõi kiểm tra tự động."}


def gop(bo_nao: str, p: dict) -> str:
    """Gộp vào bản chính. Trang đã hỏi người trước khi gọi vào đây."""
    if _dang_chay(p["hoi_thoai"]):
        raise Loi("Zero đang làm trong phiên này.", "Đợi xong rồi gộp.", 409)
    noi, goc = Path(p["thu_muc"]), Path(p["goc"])
    with _khoa[p["hoi_thoai"]]:
        if p["pr"]:
            kho_git.gh(noi, "pr", "merge", str(p["pr"]), "--merge", cho=300)
            kho.ghi(bo_nao, "UPDATE ma_phien SET ci='gop' WHERE hoi_thoai=?", p["hoi_thoai"])
            return "Đã gộp vào bản chính trên GitHub."
        if not p["nhanh"]:
            raise Loi("Phiên này làm thẳng trong thư mục gốc nên không có nhánh nào để gộp.", ma=409)
        t, tren = kho_git.tinh_trang(noi), kho_git.tinh_trang(goc)
        if t["sua"]:
            kho_git.luu_ban(noi, p["ten"])
        if tren["nhanh"] != tren["chinh"] or tren["sua"]:
            raise Loi(
                f"Thư mục gốc đang ở nhánh {tren['nhanh'] or 'không tên'}, còn {tren['sua']} tệp chưa lưu.",
                f"Lưu xong và về nhánh {tren['chinh']} ở {goc} rồi gộp lại.",
                409,
            )
        try:
            kho_git.git(goc, "merge", "--no-ff", "-m", f"Gộp {p['nhanh']}: {p['ten']}", p["nhanh"], cho=1800)
        except Loi as e:
            kho_git.git(goc, "merge", "--abort", bo_loi=True)
            raise Loi(
                f"Chưa gộp được, thư mục gốc giữ nguyên. {e.loi}",
                "Nhờ Zero đưa bản chính mới nhất vào nhánh này, sửa chỗ trùng rồi gộp lại.",
                409,
            ) from None
        return f"Đã gộp vào nhánh {tren['chinh']} ở {goc}."


async def chay_nen() -> None:
    while True:
        await asyncio.sleep(NHIP)
        for b in kho.moi_bo_nao():
            for p in kho.doc(
                b,
                "SELECT p.*, h.ten, h.nguoi FROM ma_phien p JOIN hoi_thoai h ON h.ma=p.hoi_thoai WHERE p.pr IS NOT NULL AND h.an=0 AND p.ci NOT IN ('gop', 'bo')",
            ):
                try:
                    await xem_kiem_tra(b, p)
                except Loi as e:
                    nhat_ky.log.warning("Chưa xem được kiểm tra tự động của %s: %s", p["ten"], e.loi)
                except Exception:
                    nhat_ky.log.exception("Theo dõi kiểm tra tự động hỏng")


async def xem_kiem_tra(bo_nao: str, p: dict) -> None:
    """Một lần xem. Đỏ thì mở lượt sửa kèm nhật ký, sửa xong tự đẩy lên; ba lần vẫn đỏ thì gọi người."""
    from .. import nguoi

    noi, ma = Path(p["thu_muc"]), p["hoi_thoai"]
    k = await asyncio.to_thread(kho_git.kiem_tra, noi, p["pr"])
    moi = {"MERGED": "gop", "CLOSED": "bo"}.get(k["pr"], k["trang_thai"])
    if (moi, k["ma"]) == (p["ci"], p["ci_ma"]):
        return
    if moi == "do" and (
        _dang_chay(ma) or k["ma"] != await asyncio.to_thread(kho_git.git, noi, "rev-parse", "HEAD")
    ):  # đợi lượt đang chạy xong; hay GitHub còn báo cho bản trước bản vừa đẩy
        return
    kho.ghi(bo_nao, "UPDATE ma_phien SET ci=?, ci_ma=? WHERE hoi_thoai=?", moi, k["ma"], ma)
    if moi == "xanh":
        kho.ghi(bo_nao, "UPDATE ma_phien SET lan_sua=0 WHERE hoi_thoai=?", ma)
        bao.gui(
            bo_nao,
            p["nguoi"],
            "ket_qua",
            f"Kiểm tra xanh: {p['ten']}",
            f"Đề xuất gộp số {p['pr']} đã qua hết kiểm tra tự động. Muốn gộp thì mở phiên và bấm Gộp.",
            viec=f"code/{ma}",
        )
    elif moi == "do":
        ten = ", ".join(t["ten"] for t in k["truot"])
        if p["lan_sua"] >= SUA_NHIEU_NHAT or p["muc"] == "doc":
            bao.gui(
                bo_nao,
                p["nguoi"],
                "can_quyet",
                f"Kiểm tra vẫn đỏ: {p['ten']}",
                f"Trượt ở {ten}. "
                + (
                    "Phiên đang ở mức Lập kế hoạch nên Zero chưa sửa."
                    if p["muc"] == "doc"
                    else f"Zero đã sửa {p['lan_sua']} lần chưa được."
                ),
                viec=f"code/{ma}",
            )
            return
        log = await asyncio.to_thread(kho_git.nhat_ky_do, noi, k["truot"])
        t = await luot.gui(
            bo_nao,
            nguoi.theo_ma(p["nguoi"]),
            ma,
            f"Kiểm tra tự động trên GitHub đang đỏ ở: {ten}. Tìm nguyên nhân từ nhật ký dưới đây, sửa, chạy bài kiểm liên quan ở máy cho qua. "
            f"Đừng tự đẩy lên, sửa xong Zero đẩy. Lỗi do máy của GitHub chứ không do mã thì nói rõ và đừng sửa gì.\n\nNhật ký:\n```\n{log or 'không lấy được nhật ký'}\n```",
            [],
        )
        kho.ghi(bo_nao, "UPDATE ma_phien SET lan_sua=lan_sua+1, tu_sua=? WHERE hoi_thoai=?", t["tin_nguoi"]["ma"], ma)


async def _day_sau_khi_sua(bo_nao: str, n: dict, ma: str) -> None:
    p = lay(bo_nao, n["ma"], ma)
    try:
        if (await asyncio.to_thread(kho_git.tinh_trang, Path(p["thu_muc"])))["sua"]:
            await asyncio.to_thread(day, bo_nao, p, "Sửa cho kiểm tra tự động qua")
        else:
            bao.gui(
                bo_nao,
                n["ma"],
                "can_quyet",
                f"Kiểm tra vẫn đỏ: {p['ten']}",
                "Zero đã xem nhưng không đổi tệp nào. Mở phiên để đọc lý do.",
                viec=f"code/{ma}",
            )
    except Loi as e:
        bao.gui(bo_nao, n["ma"], "hong", f"Sửa xong mà chưa đẩy lên được: {p['ten']}", e.loi, viec=f"code/{ma}")


# ---------- đưa phiên Claude Code sang (câu 78) ----------
def _cua_noi_khac(bo_nao: str):
    """Phiên Claude Code nào không được kể ở trợ lý này: các lượt của chính Zero (mọi trợ lý đứng chung một chỗ để chạy), và kho mã mà trợ lý khác đang làm."""
    khac = {
        kho.that(Path(t))
        for p in kho.goc.glob("bo_nao/*/so.db")
        if p.parent.name != bo_nao
        for h in kho.doc(p.parent.name, "SELECT goc, thu_muc FROM ma_phien")
        for t in h.values()
    } | {kho.that(kho.goc), *kho.viec_that()}

    def bo(thu_muc: str) -> bool:
        p = kho.that(Path(thu_muc))
        return any(p.is_relative_to(x) for x in khac)

    return bo


def nhan_phien(bo_nao: str, nguoi: str, ma: str) -> dict:
    d = phien_claude.doc(ma)
    if _cua_noi_khac(bo_nao)(d["thu_muc"]):
        raise Loi("Không thấy phiên Claude Code này trên máy.", ma=404)
    return {
        "ma": tao(bo_nao, nguoi, d["thu_muc"], d["ten"], mang_sang=phien_claude.ke(d)),
        **{k: d[k] for k in ("ten", "thu_muc", "ke_hoach", "muc", "tep", "cuoi")},
        "nho": d["nho"][:1] + d["nho"][1:][-3:],
    }


CONG_CU = [
    mt.Tool(
        name="nhan_phien_claude_code",
        description="Đưa một phiên Claude Code đang có trên máy sang Zero để làm tiếp: nhận lời đã nhờ, kế hoạch, đang tới đâu. Bỏ trống `ma` để xem danh sách phiên gần đây. "
        "Chỉ dùng khi người dùng bảo đưa phiên sang.",
        inputSchema={"type": "object", "properties": {"ma": {"type": "string", "description": "Mã phiên lấy từ danh sách."}}},
    )
]
CHI_CHU = {"nhan_phien_claude_code"}
NHAN = {"nhan_phien_claude_code": ("Đưa phiên Claude Code sang", "")}


def goi(l, ten: str, a: dict) -> str:
    if not a.get("ma"):
        return (
            "\n".join(f"- [{x['ma']}] {x['ten']} · {x['thu_muc']}" for x in phien_claude.danh_sach(_cua_noi_khac(l.bo_nao), 15))
            or "Máy này chưa có phiên Claude Code nào."
        )
    d = nhan_phien(l.bo_nao, l.nguoi["ma"], a["ma"])
    return f"Đã đưa sang thành một phiên ở trang Code: [mở phiên](#/code/{d['ma']}). Kể ngắn cho người dùng phiên đó đang tới đâu, rồi bảo họ mở phiên để làm tiếp.\n\n{phien_claude.ke(phien_claude.doc(a['ma']))[:12_000]}"


# ---------- đường web ----------
def _o_may(n: dict = Depends(chi_chu)) -> None:
    """Sửa mã, đẩy, gộp chỉ khi ngồi ở máy chạy Zero (câu 83). Từ xa thì xem và nhờ lập kế hoạch."""
    if not nguoi.co_may(n):
        raise Loi(
            "Việc này chỉ làm được khi ngồi ở máy chạy Zero.",
            f"Từ xa {anh(n)} vẫn xem mã, xem thay đổi và nhờ Zero lập kế hoạch được.",
            403,
        )


def _p(ma: str, n: dict = Depends(chi_chu), b: str = Depends(bo)) -> dict:
    return lay(b, n["ma"], ma)


@router.get("")
def xem(n: dict = Depends(chi_chu), b: str = Depends(bo)):
    ds = kho.doc(
        b,
        "SELECT p.hoi_thoai ma, h.ten, h.luc, p.goc, p.nhanh, p.muc, p.pr, p.ci FROM ma_phien p JOIN hoi_thoai h ON h.ma=p.hoi_thoai WHERE h.nguoi=? AND h.an=0 ORDER BY h.luc DESC, h.rowid DESC",
        n["ma"],
    )
    return {
        "phien": [{**p, "dang_chay": _dang_chay(p["ma"])} for p in ds],
        "goc": list(dict.fromkeys(p["goc"] for p in ds))[:8],
        "gh": bool(kho_git.lenh_gh()),
    }


@router.get("/thu-muc-git")
def xem_git(duong: str, n: dict = Depends(chi_chu)):
    try:
        return kho_git.tinh_trang(kiem_thu_muc(duong))
    except Loi as e:
        return {"git": False, "loi": e.loi, "cach_sua": e.cach_sua}


@router.post("", dependencies=[Depends(_o_may)])
def tao_phien(
    thu_muc: str = can(),
    ten: str | None = tuy(),
    cay: bool | None = tuy(),
    muc: str | None = tuy(),
    n: dict = Depends(chi_chu),
    b: str = Depends(bo),
):
    return {"ma": tao(b, n["ma"], thu_muc, ten or "", bool(cay), muc or "toan_quyen")}


@router.get("/claude")
def ds_claude(n: dict = Depends(chi_chu), b: str = Depends(bo)):
    return phien_claude.danh_sach(_cua_noi_khac(b))


@router.post("/claude", dependencies=[Depends(_o_may)])
def nhan_claude(phien: str = can(), n: dict = Depends(chi_chu), b: str = Depends(bo)):
    return nhan_phien(b, n["ma"], phien)


@router.get("/{ma}")
def mo_phien(p: dict = Depends(_p), b: str = Depends(bo)):
    moc = kho.doc(
        b,
        "SELECT m.so, m.vi, m.ten, m.luc, m.tin, ifnull(n.chu, '') cau FROM ma_moc m LEFT JOIN tin t ON t.ma=m.tin LEFT JOIN tin n ON n.ma=t.tra_loi_cho WHERE m.hoi_thoai=? ORDER BY m.so DESC LIMIT 100",
        p["hoi_thoai"],
    )
    return {
        **{k: p[k] for k in ("goc", "thu_muc", "muc", "ten", "pr", "pr_url", "ci", "lan_sua")},
        "ma": p["hoi_thoai"],
        "cay": bool(p["nhanh"]),
        "cho_nhan": bool(p["mang_sang"]),
        **kho_git.tinh_trang(Path(p["thu_muc"])),
        "gh": bool(kho_git.lenh_gh()),
        "moc": [{**m, "cau": m["cau"][:120]} for m in moc],
        "da_ve": da_ve(b, p["hoi_thoai"]),
    }


@router.patch("/{ma}", dependencies=[Depends(_o_may)])
def sua_phien(ma: str, ten: str | None = tuy(), muc: str | None = tuy(), n: dict = Depends(chi_chu), b: str = Depends(bo)):
    lay(b, n["ma"], ma)
    if ten and ten.strip():
        hoi_thoai.doi(b, n["ma"], ma, ten=ten.strip()[:120])
    if muc:
        if muc not in MUC:
            raise Loi("Không có mức này.")
        kho.ghi(b, "UPDATE ma_phien SET muc=? WHERE hoi_thoai=?", muc, ma)
    return {}


@router.delete("/{ma}", dependencies=[Depends(_o_may)])
def xoa_phien(ma: str, n: dict = Depends(chi_chu), b: str = Depends(bo)):
    cua_so_lenh.dong(ma)
    return {"con": xoa(b, n["ma"], ma)}


@router.get("/{ma}/doi")
def xem_doi(tu: int | None = None, p: dict = Depends(_p), b: str = Depends(bo)):
    return doi(b, p, tu)


@router.get("/{ma}/khac")
def xem_khac(tu: int, nay: str, tep: str, p: dict = Depends(_p), b: str = Depends(bo)):
    if not nay.isalnum():
        raise Loi("Mã không đúng.")
    return {"khac": kho_git.khac(_bong(b, p["hoi_thoai"]), Path(p["thu_muc"]), _moc(b, p["hoi_thoai"], tu)["cay"], nay, tep)}


@router.post("/{ma}/moc", dependencies=[Depends(_o_may)])
def dat_moc(p: dict = Depends(_p), b: str = Depends(bo)):
    return {"so": chup(b, p, "nguoi")["so"]}


@router.patch("/{ma}/moc", dependencies=[Depends(_o_may)])
def ten_moc(so: int = can(), ten: str = can(), p: dict = Depends(_p), b: str = Depends(bo)):
    kho.ghi(b, "UPDATE ma_moc SET ten=? WHERE hoi_thoai=? AND so=?", ten.strip()[:80], p["hoi_thoai"], so)
    return {}


@router.post("/{ma}/ve", dependencies=[Depends(_o_may)])
def ve_moc(moc: int = can(), p: dict = Depends(_p), b: str = Depends(bo)):
    return ve(b, p, moc)


@router.post("/{ma}/day", dependencies=[Depends(_o_may)])
def day_len(loi: str = can(), p: dict = Depends(_p), b: str = Depends(bo)):
    if not loi.strip():
        raise Loi("Chưa viết đã đổi gì.")
    return day(b, p, loi.strip())


@router.post("/{ma}/gop", dependencies=[Depends(_o_may)])
def gop_vao(p: dict = Depends(_p), b: str = Depends(bo)):
    return {"ghi_chu": gop(b, p)}


# ---------- tệp ----------
def _tep(p: dict, duong: str) -> Path:
    goc = kho.that(Path(p["thu_muc"]))
    t = kho.that(goc / duong)
    if not t.is_relative_to(goc) or ".git" in t.relative_to(goc).parts:
        raise Loi("Tệp này nằm ngoài thư mục của phiên.", ma=403)
    return t


@router.get("/{ma}/tep")
def mo_tep(duong: str = "", p: dict = Depends(_p)):
    t = _tep(p, duong)
    if t.is_dir():
        with os.scandir(t) as ds:
            con = sorted(
                ((e.is_dir(follow_symlinks=False), e.name) for e in ds if e.name not in kho.BO_QUA), key=lambda x: (not x[0], x[1].lower())
            )
        return {"con": [{"ten": ten, "thu_muc": tm} for tm, ten in con]}
    if not t.is_file():
        raise Loi(f"Không thấy tệp {duong}.", ma=404)
    if t.stat().st_size > tep.TRAN_CHU or not tep._la_chu(tho := t.read_bytes()):
        raise Loi("Tệp này không phải chữ, hoặc lớn quá để sửa trên trang.", "Mở bằng chương trình trên máy.", 415)
    return {"chu": tep._giai(tho)[0].replace("\r\n", "\n"), "moc": tep.moc(t)}


@router.put("/{ma}/tep", dependencies=[Depends(_o_may)])
def luu_tep(ten: str = can(), chu: str = can(), moc: str | None = tuy(), p: dict = Depends(_p)):
    t = _tep(p, ten)
    with tep._sua():
        ma, crlf = "utf-8", False
        if t.exists():
            if tep.moc(t) != moc:
                raise Loi("Tệp này vừa được sửa ở nơi khác.", "Chép phần đang gõ ra, mở lại tệp rồi dán vào.", 409)
            cu, ma = tep._giai(t.read_bytes())
            crlf = "\r\n" in cu
        t.parent.mkdir(parents=True, exist_ok=True)
        tam = t.with_name(f"~${kho.ma_moi()}")
        try:
            tam.write_bytes(tep._ma_hoa(chu, ma, crlf))
            kho.doi_cho(tam, t)
        finally:
            tam.unlink(missing_ok=True)
        return {"moc": tep.moc(t)}


@router.websocket("/{ma}/lenh")
async def _lenh(o: WebSocket, ma: str):
    """Chỉ Chủ, và chỉ khi mở Zero từ chính máy này (câu 83)."""
    try:
        goc = o.headers.get("origin")
        if (
            not tu_may_nay(o) or goc and urlparse(goc).netloc != o.headers.get("host")
        ):  # trang web lạ mở trong cùng trình duyệt cũng không vào được
            raise Loi("Cửa sổ lệnh chỉ mở được trên chính máy này.", ma=403)
        n = chi_chu(ai(o))
        p = lay(bo(o, n), n["ma"], ma)
    except Loi:
        await o.close(1008)
        return
    await o.accept()
    await cua_so_lenh.noi(o, ma, Path(p["thu_muc"]))
