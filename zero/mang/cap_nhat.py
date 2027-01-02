"""Cập nhật Zero bằng nút. Bản mới phải qua trọn bài kiểm rồi mở thử được trên bản sao dữ liệu của máy này mới được chuyển. Chuyển xong mà không mở được thì tự về bản cũ.

Bài kiểm chỉ chạy một lần cho mỗi cây mã: `.githooks/pre-commit` chạy lúc ghi và để lại dấu trong thư mục git chung của kho. Có dấu thì một lần bấm là đủ, chừng nửa phút. Không có dấu thì chạy ở đây, vài phút, và người dùng bấm chuyển lúc nào tiện.

Đường về không dựa vào code mới: trước khi chuyển, bản cũ viết sẵn `ve-ban-cu.cmd` ở gốc kho mã. Người canh (`zero/canh.py`) thấy Zero tắt ngoài ý muốn mà tệp đó còn thì chạy nó, bỏ nó, rồi mở lại. Bản mới mở được thì tự xoá tệp đó."""

import asyncio
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path

import httpx
from fastapi import APIRouter, Depends

from .. import bao, kho, kho_git, khoi_dong, luot, luu, may as he_may, nguoi, nhat_ky, viec_nen
from ..duong import can, chi_chu, tuy
from ..loi import Loi

GOC_MA = Path(__file__).resolve().parents[2]
CHO_MO = 90  # giây: bản mới phải trả lời được trong chừng này
router = APIRouter(prefix="/api/cap-nhat")
# san: mã bản đã kiểm đạt, đang đợi người bấm chuyển. sang: lần này kiểm đạt thì chuyển luôn. da_chuyen: mã đã là bản mới, đợi người tự mở lại Zero.
_viec: dict = {"dang": False, "buoc": "", "thu": 0, "tong": 0, "loi": "", "cach_sua": "", "san": "", "sang": False, "da_chuyen": False}
_khoa_so = threading.Lock()  # trang hỏi mỗi giây: Windows không cho mở tệp đúng lúc nó đang được thay
_luc_bam: dict = {"moc": 0.0, "tinh_hinh": {}}


def _so() -> Path:
    return kho.goc / "cap_nhat.json"


def _doc() -> dict:
    with _khoa_so:
        try:
            return json.loads(_so().read_text("utf-8")) if _so().exists() else {}
        except ValueError:  # mất điện lúc đang ghi: sổ cập nhật hỏng không được chặn Zero mở lên
            return {}


def _ghi(d: dict) -> None:
    tam = _so().with_suffix(".dang")
    tam.write_text(json.dumps(d, ensure_ascii=False), "utf-8")
    with _khoa_so:
        kho.doi_cho(tam, _so())


# ---------- có bản mới không ----------
def dich(ma: Path) -> str:
    """Bản sẽ chuyển sang: đầu nhánh ở nơi tải về, không có nơi đó thì đầu nhánh chính của kho trên máy."""
    git = lambda *d: kho_git.git(ma, *d, bo_loi=True)  # noqa: E731
    if "origin" in git("remote").split():
        kho_git.git(ma, "fetch", "-q", "origin", cho=120)
    chinh = kho_git.ban_chinh(ma)
    return (
        git("rev-parse", "--verify", "-q", "@{u}")
        or git("rev-parse", "--verify", "-q", f"refs/remotes/origin/{chinh}")
        or git("rev-parse", "--verify", "-q", f"refs/heads/{chinh}")
    )


def da_kiem(den: str, ma: Path = GOC_MA) -> dict | None:
    """{luc, so}: bản này đã qua cả bộ bài kiểm trên máy này lúc nào, bao nhiêu bài. Hook `pre-commit` để dấu theo mã cây, nên dấu chỉ đúng cho bản có nội dung y hệt."""
    cay = kho_git.git(ma, "rev-parse", f"{den}^{{tree}}")
    try:
        luc, so = (
            (Path(kho_git.git(ma, "rev-parse", "--path-format=absolute", "--git-common-dir")) / "zero-da-kiem" / cay)
            .read_text("utf-8")
            .split()
        )
        return {"luc": int(luc), "so": int(so)}
    except (OSError, ValueError):
        pass
    if so := re.search(
        r"Đã qua (\d+) bài kiểm", kho_git.git(ma, "log", "-1", "--format=%b", den)
    ):  # bản công khai không mang theo bài kiểm: dung/phat_hanh.py chỉ xuất bản đã qua, và ghi số bài vào lời ghi
        return {"luc": int(kho_git.git(ma, "log", "-1", "--format=%ct", den)), "so": int(so[1])}
    return None


def tinh_hinh(ma: Path = GOC_MA) -> dict:
    """{nay, den, moi: [tên từng thay đổi], ly_do, da_kiem}. Có `ly_do` là chưa chuyển được."""
    if not kho_git.la_kho(ma):
        return {"nay": "", "ma": "", "den": "", "moi": [], "ly_do": "Zero trên máy này không cài từ kho mã nên không tự cập nhật được."}
    nay, den = kho_git.git(ma, "rev-parse", "HEAD"), dich(ma)
    ra = {
        "nay": kho_git.git(ma, "log", "-1", "--format=%cd", "--date=format:%d/%m/%Y, %H:%M", "HEAD"),
        "ma": nay[:7],
        "den": den,
        "moi": [],
        "ly_do": "",
    }
    if not den or den == nay or kho_git.git(ma, "merge-base", nay, den, bo_loi=True) == den:
        return ra | {"den": ""}
    if kho_git.git(ma, "merge-base", nay, den, bo_loi=True) != nay:
        return ra | {"ly_do": "Bản đang chạy có thay đổi riêng, không nối thẳng sang bản mới được. Nhờ người viết code gộp trước."}
    if n := len(kho_git.git(ma, "status", "--porcelain", "--untracked-files=no").splitlines()):
        ra["ly_do"] = f"Thư mục {ma} có {n} tệp mã đang sửa dở. Lưu hoặc bỏ phần đó trước."
    return ra | {
        "moi": kho_git.git(ma, "log", "--format=%s", "--no-merges", f"{nay}..{den}").splitlines()[:30],
        "da_kiem": da_kiem(den, ma),
    }


# ---------- kiểm ----------
def _lenh_bai() -> list[str]:
    return json.loads(os.environ["ZERO_KIEM_BAN"]) if os.environ.get("ZERO_KIEM_BAN") else ["uv", "run", "--locked", "pytest", "-q", "bai"]


def _python(den: str, ma: Path) -> list[str]:
    """Python để mở thử bản mới: danh sách thư viện không đổi thì dùng luôn bộ đang chạy, khỏi dựng bộ mới."""
    return (
        ["uv", "run", "--locked", "python"]
        if kho_git.git(ma, "diff", "--name-only", "HEAD", den, "--", "uv.lock", "pyproject.toml")
        else [sys.executable]
    )


def kiem(den: str, ma: Path = GOC_MA, buoc=lambda chu: None) -> None:
    """Tải bản mới ra chỗ riêng, chạy bài kiểm nếu nó chưa có dấu, rồi cho nó mở một bản sao của các sổ. Hỏng ở đâu thì ném lỗi ở đó, bản đang chạy không bị đụng."""
    cho = kho.goc / "tam" / f"cap-nhat-{kho.ma_moi()}"
    try:
        buoc("Đang lấy bản mới")
        kho_git.git(ma, "worktree", "add", "-q", "--detach", str(cho / "ma"), den, cho=300)
        luu.trai_so(luu.chup("truoc_cap_nhat", chi_so=True)["ten"], cho / "du_lieu")
        viec = {"Đang mở thử trên bản sao dữ liệu": [*_python(den, ma), "-m", "zero", "kiem", "--goc", str(cho / "du_lieu")]}
        if dau := da_kiem(den, ma):
            nhat_ky.ghi(
                "",
                "Cập nhật",
                f"Bản {den[:7]} đã qua {dau['so']} bài kiểm lúc {time.strftime('%H:%M %d/%m/%Y', time.localtime(dau['luc']))}, không chạy lại",
            )
        else:
            viec = {"Đang chạy bài kiểm, mất vài phút": _lenh_bai()} | viec
        for ten, lenh in viec.items():
            buoc(ten)
            p = subprocess.run(
                lenh,
                cwd=cho / "ma",
                env=kho_git.bien_sach()
                | {
                    "PYTHONUTF8": "1",
                    "UV_CACHE_DIR": str(ma / ".uv-cache"),
                    **{k: v for k, v in os.environ.items() if k == "UV_PYTHON_INSTALL_DIR"},
                },
                stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                timeout=3600,
                creationflags=he_may.AN,
            )
            if p.returncode:
                chu = re.sub(
                    r"(?m)^test_\w+: \d+ passed.*\n?", "", p.stdout.decode("utf-8", "replace")
                ).strip()  # bỏ các tệp bài kiểm đã qua, kẻo che mất bài trượt
                nhat_ky.ghi("", "Bản mới không đạt", chu[-4000:], loi=True)
                raise Loi(
                    f"Bản mới chưa đạt nên Zero giữ bản đang chạy. {ten.removeprefix('Đang ').split(',')[0].capitalize()} thì hỏng: {chu[-600:]}",
                    "Báo người viết code. Toàn bộ chữ nằm trong zero.log.",
                    409,
                )
    except subprocess.TimeoutExpired:
        raise Loi("Bài kiểm của bản mới chạy quá một giờ nên đã dừng. Zero giữ bản đang chạy.", ma=409) from None
    finally:
        kho_git.git(ma, "worktree", "remove", "--force", str(cho / "ma"), bo_loi=True)
        shutil.rmtree(cho, ignore_errors=True)
        kho_git.git(ma, "worktree", "prune", bo_loi=True)


# ---------- chuyển và đường về ----------
def _tep_ve(ma: Path) -> Path:
    return ma / he_may.TEP_VE


def chuyen(den: str, ma: Path = GOC_MA) -> None:
    """Chụp trọn dữ liệu, viết sẵn đường về, rồi đưa mã sang bản mới. Zero đang chạy vẫn là bản cũ cho tới khi mở lại."""
    if ly_do := tinh_hinh(ma)["ly_do"]:
        raise Loi(ly_do, ma=409)
    tu = kho_git.git(ma, "rev-parse", "HEAD")
    ban = luu.chup("truoc_cap_nhat")["ten"]
    _ghi({"trang_thai": "chuyen", "tu": tu, "den": den, "ban": ban, "luc": kho.bay_gio()})
    he_may.viet_duong_ve(_tep_ve(ma), ma, tu)
    try:
        kho_git.git(ma, "merge", "-q", "--ff-only", den, cho=300)
    except BaseException:
        kho_git.git(ma, "reset", "-q", "--hard", tu)
        _tep_ve(ma).unlink(missing_ok=True)
        _so().unlink(missing_ok=True)
        raise


def dang_thu_ban_moi() -> bool:
    """Bản mới vừa mở mà chưa chắc đã trả lời được: còn có thể phải về bản cũ."""
    return _doc().get("trang_thai") == "chuyen"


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
    """Bản mới trả lời được thì bỏ đường về. Quá hạn thì tắt ngang, người canh đưa về bản cũ."""

    def canh() -> None:
        han = time.monotonic() + CHO_MO
        while time.monotonic() < han:
            try:
                if (
                    httpx.get(dia_chi + "/api/toi", timeout=5).status_code in (200, 401)
                    and httpx.get(dia_chi, timeout=5).status_code == 200
                ):
                    _tep_ve(ma).unlink(missing_ok=True)
                    _ghi(_doc() | {"trang_thai": "xong"})
                    return
            except httpx.HTTPError:
                pass
            time.sleep(0.5)
        nhat_ky.log.error("Bản mới không trả lời trong %s giây, về bản cũ", CHO_MO)
        khoi_dong.ghi_ly_do(f"bản mới không trả lời trong {CHO_MO} giây")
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
                bao.gui(
                    nao[0]["ma"],
                    chu_["ma"],
                    "ket_qua" if xong else "hong",
                    "Đã sang bản mới" if xong else "Đã về bản cũ",
                    "Zero mở được và đang chạy bản mới."
                    if xong
                    else "Bản mới không mở được trên máy này. Dữ liệu và chương trình đã trở lại như trước khi cập nhật.",
                    viec="cap-nhat/",
                )
            _ghi(d | {"da_bao": True})
            return
        if d.get("trang_thai") != "chuyen":
            return
        await asyncio.sleep(1)


# ---------- đường web ----------
@router.get("")
def xem(n: dict = Depends(chi_chu)):
    dang = _viec["dang"]  # trang hỏi mỗi giây: lúc đang làm thì không gọi git, kẻo giữ khoá của kho đúng lúc chuyển
    return {
        **(_luc_bam["tinh_hinh"] if dang else tinh_hinh(GOC_MA)),
        "viec": _viec,
        "giay": round(time.monotonic() - _luc_bam["moc"]) if dang else 0,
        "tu_mo_lai": bool(os.environ.get("ZERO_CMD")),
        "truoc": {k: v for k, v in _doc().items() if k in ("trang_thai", "luc")} or None,
    }


def _khong_ban_tra_loi() -> None:
    if luot.dang_chay:
        raise Loi("Đang có câu trả lời chạy dở.", "Đợi xong hoặc bấm Dừng rồi chuyển.", 409)


def _lam(den: str, can_kiem: bool, sang: bool) -> None:
    """Chạy ở luồng riêng. Từng bước ghi vào zero.log để biết bước nào lâu."""

    def buoc(chu: str) -> None:
        _viec.update(buoc=chu, thu=_viec["thu"] + 1)
        nhat_ky.ghi("", "Cập nhật", chu)

    try:
        if can_kiem:
            kiem(den, GOC_MA, buoc)
            _viec["san"] = den
        if sang:
            _khong_ban_tra_loi()
            buoc("Đang sao lưu và chuyển sang bản mới")
            chuyen(den, GOC_MA)
            _viec["san"] = ""
            if os.environ.get("ZERO_CMD"):
                buoc("Đang mở lại Zero")
                return khoi_dong.mo_lai()  # `dang` ở nguyên tới khi Zero tắt: trang thấy hết `dang` là bản mới đã trả lời
            _viec["da_chuyen"] = True
    except Loi as e:
        _viec.update(loi=e.loi, cach_sua=e.cach_sua or "")
    except Exception as e:
        nhat_ky.log.exception("Cập nhật hỏng")
        _viec.update(loi=f"Chưa cập nhật được: {type(e).__name__}: {e}")
    _viec.update(dang=False, buoc="")


def _bat_dau(t: dict, can_kiem: bool, sang: bool) -> dict:
    if _viec["dang"]:
        raise Loi("Đang cập nhật rồi.", ma=409)
    _luc_bam.update(moc=time.monotonic(), tinh_hinh=t)
    _viec.update(
        dang=True,
        buoc="",
        thu=0,
        tong=(2 if t.get("da_kiem") else 3) * can_kiem + (1 + bool(os.environ.get("ZERO_CMD"))) * sang,
        loi="",
        cach_sua="",
        san="" if can_kiem else t["den"],
        sang=sang,
        da_chuyen=False,
    )
    viec_nen.chay_nen(asyncio.to_thread(_lam, t["den"], can_kiem, sang))
    return _viec


@router.post("/kiem")
async def bam_kiem(chuyen: bool | None = tuy(), n: dict = Depends(chi_chu)):
    """`chuyen`: người dùng đã đồng ý cho Zero mở lại. Chỉ theo khi bản mới có dấu: chạy cả bộ bài kiểm mất vài phút, Zero không được tự tắt lúc người ta đã sang việc khác."""
    t = await asyncio.to_thread(tinh_hinh, GOC_MA)
    if t["ly_do"] or not t["den"]:
        raise Loi(t["ly_do"] or "Đang là bản mới nhất.", ma=409)
    if sang := bool(chuyen and t["da_kiem"]):
        _khong_ban_tra_loi()
    return _bat_dau(t, True, sang)


@router.post("/chuyen")
async def bam_chuyen(den: str = can(), n: dict = Depends(chi_chu)):
    if not den or den != _viec["san"]:
        raise Loi("Bản này chưa qua bài kiểm.", "Bấm Kiểm bản mới trước.", 409)
    _khong_ban_tra_loi()
    return _bat_dau(await asyncio.to_thread(tinh_hinh, GOC_MA) | {"den": den}, False, True)
