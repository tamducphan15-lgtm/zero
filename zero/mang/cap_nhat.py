"""Cập nhật Zero bằng nút. Bản mới được tải ra chỗ riêng, chạy trọn bài kiểm, mở thử trên bản sao dữ liệu; đạt mới chuyển. Chuyển xong mà không mở được thì tự về bản cũ.

Đường về không dựa vào code mới: trước khi chuyển, bản cũ viết sẵn `ve-ban-cu.cmd` ở gốc kho mã. `Zero.cmd` thấy Zero tắt vì lỗi mà tệp đó còn thì chạy nó, bỏ nó, rồi mở lại. Bản mới mở được thì tự xoá tệp đó."""
import asyncio
import json
import os
import shutil
import subprocess
import threading
import time
from pathlib import Path

import httpx
from fastapi import APIRouter, Depends

from .. import bao, kho, kho_git, khoi_dong, luot, luu, nguoi, nhat_ky, tien_bo
from ..duong import can, chi_chu
from ..loi import Loi

GOC_MA = Path(__file__).resolve().parents[2]
CHO_MO = 90  # giây: bản mới phải trả lời được trong chừng này
router = APIRouter(prefix="/api/cap-nhat")
_viec: dict = {"dang": False, "buoc": "", "loi": "", "cach_sua": "", "san": ""}  # san: mã bản đã kiểm đạt, đang đợi người bấm chuyển


def _so() -> Path:
    return kho.goc / "cap_nhat.json"


def _doc() -> dict:
    return json.loads(_so().read_text("utf-8")) if _so().exists() else {}


def _ghi(d: dict) -> None:
    tam = _so().with_suffix(".dang")
    tam.write_text(json.dumps(d, ensure_ascii=False), "utf-8")
    kho.doi_cho(tam, _so())


# ---------- có bản mới không ----------
def dich(ma: Path) -> str:
    """Bản sẽ chuyển sang: đầu nhánh ở nơi tải về, không có nơi đó thì đầu nhánh chính của kho trên máy."""
    git = lambda *d: kho_git.git(ma, *d, bo_loi=True)  # noqa: E731
    if "origin" in git("remote").split():
        kho_git.git(ma, "fetch", "-q", "origin", cho=120)
    chinh = kho_git.ban_chinh(ma)
    return git("rev-parse", "--verify", "-q", "@{u}") or git("rev-parse", "--verify", "-q", f"refs/remotes/origin/{chinh}") or git("rev-parse", "--verify", "-q", f"refs/heads/{chinh}")


def tinh_hinh(ma: Path = GOC_MA) -> dict:
    """{nay, den, moi: [tên từng thay đổi], ly_do}. Có `ly_do` là chưa chuyển được."""
    if not kho_git.la_kho(ma):
        return {"nay": "", "den": "", "moi": [], "ly_do": "Zero trên máy này không cài từ kho mã nên không tự cập nhật được."}
    ten = lambda m: kho_git.git(ma, "log", "-1", "--format=%h, %cd", "--date=format:%d/%m/%Y %H:%M", m)  # noqa: E731
    nay, den = kho_git.git(ma, "rev-parse", "HEAD"), dich(ma)
    ra = {"nay": ten("HEAD"), "den": den, "moi": [], "ly_do": ""}
    if not den or den == nay or kho_git.git(ma, "merge-base", nay, den, bo_loi=True) == den:
        return ra | {"den": ""}
    if kho_git.git(ma, "merge-base", nay, den, bo_loi=True) != nay:
        return ra | {"ly_do": "Bản đang chạy có thay đổi riêng, không nối thẳng sang bản mới được. Nhờ người viết code gộp trước."}
    if n := len(kho_git.git(ma, "status", "--porcelain", "--untracked-files=no").splitlines()):
        ra["ly_do"] = f"Thư mục {ma} có {n} tệp mã đang sửa dở. Lưu hoặc bỏ phần đó trước."
    return ra | {"moi": kho_git.git(ma, "log", "--format=%s", "--no-merges", f"{nay}..{den}").splitlines()[:30]}


# ---------- kiểm ----------
def _lenh_kiem() -> list[list[str]]:
    return json.loads(os.environ["ZERO_KIEM_BAN"]) if os.environ.get("ZERO_KIEM_BAN") else [["uv", "run", "--locked", "pytest", "-q", "bai"], ["uv", "run", "--locked", "python", "-m", "zero", "kiem"]]


def kiem(den: str, ma: Path = GOC_MA, buoc=lambda chu: None) -> None:
    """Tải bản mới ra chỗ riêng, chạy bài kiểm, rồi cho nó mở một bản sao của các sổ. Hỏng ở đâu thì ném lỗi ở đó, bản đang chạy không bị đụng."""
    cho = kho.goc / "tam" / f"cap-nhat-{kho.ma_moi()}"
    try:
        buoc("Đang lấy bản mới")
        kho_git.git(ma, "worktree", "add", "-q", "--detach", str(cho / "ma"), den, cho=300)
        luu.trai_so(luu.chup("truoc_cap_nhat", chi_so=True)["ten"], cho / "du_lieu")
        for lenh, ten in zip(_lenh_kiem(), ("Đang chạy bài kiểm, mất vài phút", "Đang mở thử trên bản sao dữ liệu")):
            buoc(ten)
            p = subprocess.run([*lenh, *(["--goc", str(cho / "du_lieu")] if ten.startswith("Đang mở") else [])], cwd=cho / "ma", env=kho_git.bien_sach() | {"PYTHONUTF8": "1", "UV_CACHE_DIR": str(ma / ".uv-cache")}, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                               stderr=subprocess.STDOUT, timeout=3600, creationflags=subprocess.CREATE_NO_WINDOW)
            if p.returncode:
                chu = p.stdout.decode("utf-8", "replace").strip()
                nhat_ky.ghi("", "Bản mới không đạt", chu[-4000:], loi=True)
                raise Loi(f"Bản mới chưa đạt nên Zero giữ bản đang chạy. {ten.removeprefix('Đang ').split(',')[0].capitalize()} thì hỏng: {chu[-600:]}", "Báo người viết code. Toàn bộ chữ nằm trong zero.log.", 409)
    except subprocess.TimeoutExpired:
        raise Loi("Bài kiểm của bản mới chạy quá một giờ nên đã dừng. Zero giữ bản đang chạy.", ma=409) from None
    finally:
        kho_git.git(ma, "worktree", "remove", "--force", str(cho / "ma"), bo_loi=True)
        shutil.rmtree(cho, ignore_errors=True)
        kho_git.git(ma, "worktree", "prune", bo_loi=True)


# ---------- chuyển và đường về ----------
def _tep_ve(ma: Path) -> Path:
    return ma / "ve-ban-cu.cmd"


def chuyen(den: str, ma: Path = GOC_MA) -> None:
    """Chụp trọn dữ liệu, viết sẵn đường về, rồi đưa mã sang bản mới. Zero đang chạy vẫn là bản cũ cho tới khi mở lại."""
    if ly_do := tinh_hinh(ma)["ly_do"]:
        raise Loi(ly_do, ma=409)
    tu = kho_git.git(ma, "rev-parse", "HEAD")
    ban = luu.chup("truoc_cap_nhat")["ten"]
    _ghi({"trang_thai": "chuyen", "tu": tu, "den": den, "ban": ban, "luc": kho.bay_gio()})
    _tep_ve(ma).write_text(f'@echo off\r\ngit -C "{ma}" reset -q --hard {tu}\r\n', "utf-8", newline="")
    try:
        kho_git.git(ma, "merge", "-q", "--ff-only", den, cho=300)
    except BaseException:
        kho_git.git(ma, "reset", "-q", "--hard", tu)
        _tep_ve(ma).unlink(missing_ok=True)
        _so().unlink(missing_ok=True)
        raise


def luc_mo(ma: Path = GOC_MA) -> str:
    """Gọi lúc Zero vừa mở, trước khi đụng tới dữ liệu. Trả về "moi" khi đây là lần mở đầu của bản mới, "ve_cu" khi vừa phải quay về."""
    d = _doc()
    if d.get("trang_thai") != "chuyen":
        return ""
    if kho_git.git(ma, "rev-parse", "HEAD", bo_loi=True) == d["tu"]:
        luu.tra_so(d["ban"])  # bản mới có thể đã đổi khuôn của sổ
        _tep_ve(ma).unlink(missing_ok=True)
        _ghi(d | {"trang_thai": "ve_cu"})
        return "ve_cu"
    return "moi"


def canh_ban_moi(dia_chi: str, ma: Path = GOC_MA) -> None:
    """Bản mới trả lời được thì bỏ đường về. Quá hạn thì tắt ngang, `Zero.cmd` đưa về bản cũ."""
    def canh() -> None:
        han = time.monotonic() + CHO_MO
        while time.monotonic() < han:
            try:
                if httpx.get(dia_chi + "/api/toi", timeout=5).status_code in (200, 401) and httpx.get(dia_chi, timeout=5).status_code == 200:
                    _tep_ve(ma).unlink(missing_ok=True)
                    _ghi(_doc() | {"trang_thai": "xong"})
                    return
            except httpx.HTTPError:
                pass
            time.sleep(0.5)
        nhat_ky.log.error("Bản mới không trả lời trong %s giây, về bản cũ", CHO_MO)
        os._exit(3)
    threading.Thread(target=canh, daemon=True).start()


async def chay_nen() -> None:
    """Kể cho Chủ lần cập nhật vừa rồi ra sao, một lần."""
    await asyncio.sleep(2)
    for _ in range(CHO_MO):
        d = _doc()
        if d.get("trang_thai") in ("xong", "ve_cu") and not d.get("da_bao"):
            chu_ = kho.mot("", "SELECT ma FROM nguoi WHERE la_chu=1")
            if chu_ and (nao := nguoi.bo_nao_cua(chu_["ma"])):
                xong = d["trang_thai"] == "xong"
                bao.gui(nao[0]["ma"], chu_["ma"], "ket_qua" if xong else "hong", "Đã sang bản mới" if xong else "Đã về bản cũ", "Zero mở được và đang chạy bản mới." if xong else "Bản mới không mở được trên máy này. Dữ liệu và chương trình đã trở lại như trước khi cập nhật.", viec="cai-dat/")
            _ghi(d | {"da_bao": True})
            return
        if d.get("trang_thai") != "chuyen":
            return
        await asyncio.sleep(1)


# ---------- đường web ----------
@router.get("")
def xem(n: dict = Depends(chi_chu)):
    return {**tinh_hinh(), "viec": _viec, "tu_mo_lai": bool(os.environ.get("ZERO_CMD")), "truoc": {k: v for k, v in _doc().items() if k in ("trang_thai", "luc")} or None}


@router.post("/kiem")
async def bat_dau_kiem(n: dict = Depends(chi_chu)):
    if _viec["dang"]:
        raise Loi("Đang kiểm bản mới rồi.", ma=409)
    t = await asyncio.to_thread(tinh_hinh)
    if t["ly_do"] or not t["den"]:
        raise Loi(t["ly_do"] or "Đang là bản mới nhất.", ma=409)
    _viec.update(dang=True, buoc="", loi="", cach_sua="", san="")

    async def lam() -> None:
        try:
            await asyncio.to_thread(kiem, t["den"], GOC_MA, lambda chu: _viec.update(buoc=chu))
            _viec["san"] = t["den"]
        except Loi as e:
            _viec.update(loi=e.loi, cach_sua=e.cach_sua or "")
        except Exception as e:
            nhat_ky.log.exception("Kiểm bản mới hỏng")
            _viec.update(loi=f"Chưa kiểm được bản mới: {type(e).__name__}: {e}")
        finally:
            _viec.update(dang=False, buoc="")
    tien_bo.chay_nen(lam())
    return _viec


@router.post("/chuyen")
async def bam_chuyen(den: str = can(), n: dict = Depends(chi_chu)):
    if not den or den != _viec["san"]:
        raise Loi("Bản này chưa qua bài kiểm.", "Bấm Kiểm bản mới trước.", 409)
    if luot.dang_chay:
        raise Loi("Đang có câu trả lời chạy dở.", "Đợi xong hoặc bấm Dừng rồi chuyển.", 409)
    await asyncio.to_thread(chuyen, den)
    _viec["san"] = ""
    tu_mo = bool(os.environ.get("ZERO_CMD"))
    if tu_mo:
        khoi_dong.mo_lai()
    return {"tu_mo_lai": tu_mo}
