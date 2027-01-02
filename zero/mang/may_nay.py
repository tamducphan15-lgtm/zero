"""Máy này: RAM, CPU, ổ đĩa, chương trình Zero đang mở, dọn chương trình còn sót và tệp tạm quá hạn.

Chỉ dừng được chương trình có tên trong sổ `mn_ct`, tức là do chính Zero mở ra trong một lượt và còn sống sau khi lượt xong. Nhận ra bằng số hiệu kèm giờ bắt đầu, nên số hiệu cũ rơi vào chương trình khác thì không nhầm."""

import asyncio
import os
import shutil
import time
from datetime import datetime
from pathlib import Path

import psutil
from fastapi import APIRouter, Depends

from .. import bao, cua_so_lenh, kho, khoi_dong, luot, may as he_may, nguoi, nhat_ky, suc_canh
from ..duong import can, chi_chu
from . import ma_nguon

BANG_CHUNG = [
    "CREATE TABLE mn_ct(pid INTEGER NOT NULL, tao REAL NOT NULL, ten TEXT NOT NULL, nao TEXT NOT NULL, tin TEXT NOT NULL, luc TEXT NOT NULL, PRIMARY KEY(pid, tao))"
]
GIU_KQ, GIU_TAM = 3 * 86400, 86400  # giây: kết quả dài của công cụ, tệp tạm khác
HET_CHO = 10 * 2**30  # ổ dữ liệu còn ít hơn chừng này thì báo
router = APIRouter()


# ---------- sổ chương trình ----------
def ghi_so(pid: list[int], l=None) -> None:
    """Các chương trình còn sống khi một lượt hay một lệnh máy đã xong."""
    for p in pid:
        try:
            ct = psutil.Process(p)
            if ct.name().lower() != "conhost.exe":
                kho.ghi(
                    "",
                    "INSERT OR IGNORE INTO mn_ct(pid, tao, ten, nao, tin, luc) VALUES(?,?,?,?,?,?)",
                    p,
                    ct.create_time(),
                    ct.name(),
                    l.bo_nao if l else "",
                    l.ma if l else "",
                    kho.bay_gio(),
                )
        except psutil.Error:
            pass


def _con_song() -> list[tuple[dict, psutil.Process]]:
    ra = []
    for h in kho.doc("", "SELECT * FROM mn_ct ORDER BY luc"):
        try:
            ct = psutil.Process(h["pid"])
            if ct.create_time() == h["tao"]:
                ra.append((h, ct))
                continue
        except psutil.AccessDenied:
            continue
        except psutil.NoSuchProcess:
            pass
        kho.ghi("", "DELETE FROM mn_ct WHERE pid=? AND tao=?", h["pid"], h["tao"])
    return ra


def con_sot() -> list[dict]:
    cua_so, ra = he_may.co_cua_so(), []
    for h, ct in _con_song():
        try:
            with ct.oneshot():
                ra.append(
                    {
                        "pid": h["pid"],
                        "ten": h["ten"],
                        "lenh": " ".join(ct.cmdline())[:300],
                        "ram": ct.memory_info().rss,
                        "luc": h["luc"],
                        "co_cua_so": h["pid"] in cua_so,
                    }
                )
        except psutil.Error:
            ra.append({"pid": h["pid"], "ten": h["ten"], "lenh": "", "ram": 0, "luc": h["luc"], "co_cua_so": h["pid"] in cua_so})
    return ra


def dung(pid: list[int]) -> int:
    so = 0
    for h, ct in _con_song():
        if h["pid"] not in pid:
            continue
        try:
            nhom = [*ct.children(recursive=True), ct] if ct.is_running() else []  # cha vừa bị dừng thì con cũng đã dừng theo
            for x in nhom:
                try:
                    x.kill()
                except psutil.NoSuchProcess:
                    pass
            so += not psutil.wait_procs(nhom, timeout=5)[1]  # Windows trả lời trước khi chương trình tắt hẳn
            nhat_ky.ghi("", "Dừng chương trình còn sót", f"{h['ten']} {h['pid']}")
        except psutil.Error as e:
            nhat_ky.ghi("", "Không dừng được chương trình", f"{h['ten']} {h['pid']}: {e}", loi=True)
    return so


# ---------- tệp tạm ----------
def tep_tam() -> list[dict]:
    """Thứ Zero tự sinh ra và đã quá hạn. Chỉ nhìn trong thư mục dữ liệu, không đụng tệp của người dùng."""
    nay, ra = time.time(), []

    def them(p: Path, loai: str, han: float) -> None:
        try:
            m = p.stat()
            if nay - m.st_mtime > han:
                ra.append(
                    {
                        "duong": p.relative_to(kho.goc).as_posix(),
                        "loai": loai,
                        "luc": m.st_mtime,
                        "co": sum(t.stat().st_size for t in p.rglob("*") if t.is_file()) if p.is_dir() else m.st_size,
                    }
                )
        except OSError:
            pass  # vừa có nơi khác dọn

    for p in kho.goc.glob("tam/kq/*/*"):
        them(p, "Kết quả dài của công cụ", GIU_KQ)
    for p in kho.goc.glob("tam/*"):
        if p.name != "kq" and p.name not in luot.dang_chay:
            them(p, "Tệp tạm của một câu trả lời", GIU_TAM)
    for p in kho.goc.glob("bo_nao/*/tam/*"):
        them(p, "Tệp tải lên dở", GIU_TAM)
    for p in kho.goc.glob("bo_nao/*/moc_code/*.git"):
        if not kho.mot(p.parts[-3], "SELECT 1 FROM ma_phien p JOIN hoi_thoai h ON h.ma=p.hoi_thoai WHERE h.ma=? AND h.an=0", p.stem):
            them(p, "Mốc của phiên code đã xoá", ma_nguon.GIU_MOC)
    return sorted(ra, key=lambda x: -x["co"])


def don(duong: list[str]) -> dict:
    """Chỉ dọn thứ vẫn còn trong danh sách lúc này."""
    so, co = 0, 0
    for x in tep_tam():
        if x["duong"] in duong:
            p = kho.goc / x["duong"]
            shutil.rmtree(p, onexc=_go_chi_doc) if p.is_dir() else p.unlink(missing_ok=True)
            if not p.exists():
                so, co = so + 1, co + x["co"]
    nhat_ky.ghi("", "Dọn tệp tạm", f"{so} món, {co} byte")
    return {"so": so, "co": co}


def _go_chi_doc(ham, duong: str, _) -> None:
    """Tệp trong kho git là chỉ đọc, Windows không cho xoá thẳng."""
    try:
        os.chmod(duong, 0o600)
        ham(duong)
    except OSError:
        pass


# ---------- sức khoẻ ----------
def suc_khoe() -> dict:
    ram, minh, nhan = (
        psutil.virtual_memory(),
        psutil.Process(),
        {p: "Cửa sổ lệnh của một phiên code" for p in cua_so_lenh.dang_mo().values()},
    )
    con = []
    for ct in minh.children(recursive=True):
        try:
            with ct.oneshot():
                if ct.name().lower() != "conhost.exe":
                    con.append(
                        {
                            "pid": ct.pid,
                            "ten": ct.name(),
                            "ram": ct.memory_info().rss,
                            "lau": time.time() - ct.create_time(),
                            "viec": nhan.get(ct.pid, ""),
                        }
                    )
        except psutil.Error:
            pass
    # Ngoài Windows, hệ máy gắn nhiều ổ chỉ đọc lúc nào cũng đầy (gói snap, ổ hệ thống của Mac): kể ra thì trang báo sắp đầy oan
    dia, cac_o = [], [o for o in psutil.disk_partitions() if he_may.WIN or "ro" not in o.opts.split(",") and os.path.isdir(o.mountpoint)]
    o_du_lieu = max((o.mountpoint for o in cac_o if kho.goc.is_relative_to(o.mountpoint)), key=len, default="")
    for o in cac_o:
        try:
            d = shutil.disk_usage(o.mountpoint)
            dia.append({"o": o.mountpoint.rstrip("\\"), "tong": d.total, "con": d.free, "du_lieu": o.mountpoint == o_du_lieu})
        except OSError:
            pass  # ổ đĩa quang trống
    return {
        "ram": {"tong": ram.total, "dung": ram.total - ram.available},
        "cpu": psutil.cpu_percent(interval=0.4),
        "dia": dia,
        "bat_may": psutil.boot_time(),
        "zero": {
            "ram": minh.memory_info().rss + sum(c["ram"] for c in con),
            "tu": minh.create_time(),
            "con": sorted(con, key=lambda c: -c["ram"]),
        },
    }


async def chay_nen() -> None:
    khoi_dong.bao_lan_tat()
    while True:
        await asyncio.sleep(1800)
        con = shutil.disk_usage(kho.goc).free
        chu_ = kho.mot("", "SELECT ma FROM nguoi WHERE la_chu=1")
        if con < HET_CHO and chu_ and (nao := nguoi.bo_nao_cua(chu_["ma"])):
            bao.gui(
                nao[0]["ma"],
                chu_["ma"],
                "hong",
                f"Ổ {kho.goc.drive} sắp hết chỗ",
                f"Chỉ còn {con / 2**30:.1f} GB. Đầy ổ thì Zero không lưu được gì.".replace(".", ",", 1),
                viec="may-nay/",
                ma=f"dia-{datetime.now():%Y%m%d}",
            )


@router.get("/api/may-nay")
def xem(n: dict = Depends(chi_chu)):
    return {**suc_khoe(), "con_sot": con_sot(), "canh": suc_canh.xem(), "tu_mo_lai": bool(os.environ.get("ZERO_CMD"))}


@router.post("/api/may-nay/dung")
def dung_ct(pid: list[int] = can(), n: dict = Depends(chi_chu)):
    return {"so": dung(pid)}


@router.post("/api/may-nay/tat")
def tat_zero(n: dict = Depends(chi_chu)):
    khoi_dong.tat()
    return {}


@router.get("/api/may-nay/tam")
def xem_tam(n: dict = Depends(chi_chu)):
    return tep_tam()


@router.post("/api/may-nay/tam")
def don_tam(tep: list[str] = can(), n: dict = Depends(chi_chu)):
    return don(tep)
