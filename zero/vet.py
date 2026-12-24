"""Vết của một lượt: chạy bằng gì, tốn bao nhiêu, hỏng vì đâu. Code ghi hết, không hỏi model."""
import hashlib
import json
import subprocess
from functools import cache
from pathlib import Path

from . import kho
from .loi import Loi

TOKEN = ("token_vao", "token_dem", "token_ghi_dem", "token_ra")


def dau(chu: str) -> str:
    return hashlib.sha256(chu.encode()).hexdigest()[:8]


@cache
def ban() -> str:
    """Bản code đang chạy: mã commit, thêm dấu của chính các tệp code khi có chỗ sửa chưa commit."""
    goc = Path(__file__).parent

    def git(*lenh):
        return subprocess.run(["git", *lenh], cwd=goc, capture_output=True, text=True, creationflags=subprocess.CREATE_NO_WINDOW).stdout.strip()
    try:
        ma, sua = git("rev-parse", "--short", "HEAD"), git("status", "--porcelain", "--", ".")
    except OSError:
        ma, sua = "", "x"
    return f"{ma or 'khong-git'}+{dau(''.join(p.read_text('utf-8') for p in sorted(goc.rglob('*.py'))))}" if sua or not ma else ma


def tu_ket(ket: dict) -> dict:
    """Số liệu trong dòng kết quả của Claude Code. `tien_phien` cộng dồn từ đầu phiên, kể cả các lần chạy trước của phiên đó (đo 24/12/2026, bản 2.1.354)."""
    u = ket.get("usage") or {}
    ghi, dem = u.get("cache_creation_input_tokens") or 0, u.get("cache_read_input_tokens") or 0
    return {"token_vao": (u.get("input_tokens") or 0) + ghi + dem, "token_dem": dem, "token_ghi_dem": ghi, "token_ra": u.get("output_tokens") or 0,
            "tien_phien": ket.get("total_cost_usd"), "phien": ket.get("session_id")}


def cong(vet: dict, them: dict, bo_nao: str = "", hoi_thoai: str = "", noi_phien: str | None = None) -> None:
    """Cộng một lần gọi model vào vết của lượt. `noi_phien` là phiên cũ được nối tiếp: chỉ tính phần tiền tăng thêm. Không biết phần cũ thì để tiền trống, không đoán."""
    if them.get("cat_cut"):  # model viết tới giới hạn một lần trả lời thì dừng, câu còn dở
        vet["cat_cut"] = True
    for k in TOKEN:
        vet[k] = vet.get(k, 0) + (them.get(k) or 0)
    if (tong := them.get("tien_phien")) is None:  # chỉ Claude Code báo tiền
        return
    da_tinh = vet.setdefault("tien_phien", {})
    truoc = da_tinh.get(them["phien"], _da_tinh(bo_nao, hoi_thoai, noi_phien) if noi_phien else 0)
    da_tinh[them["phien"]] = tong
    if truoc is not None:
        vet["tien"] = round(vet.get("tien", 0) + tong - truoc, 6)


def _da_tinh(bo_nao: str, hoi_thoai: str, phien: str) -> float | None:
    t = kho.mot(bo_nao, "SELECT vet FROM tin WHERE hoi_thoai=? AND instr(vet, ?)>0 ORDER BY so DESC LIMIT 1", hoi_thoai, f'"{phien}": ') if hoi_thoai else None
    return t and json.loads(t["vet"]).get("tien_phien", {}).get(phien)


# ---------- hỏng vì đâu ----------
def nguon(e: Loi, vet: dict) -> str:
    """model: Claude trả lời dở. ha_tang: mạng, hết lượt, máy chủ Claude, Claude Code chưa cài, chưa đăng nhập hay tắt ngang. Còn lại là zero."""
    from .dong_co import TamNghi  # dong_co cũng dùng tệp này
    if isinstance(e, TamNghi) or e.loai == "mang" or e.loai == "zero" and e.ma == 503:
        return "ha_tang"
    return e.loai if e.loai != "model" or vet.keys() & {"token_ra", "lap"} else "ha_tang"  # Claude chưa kịp trả dòng kết quả nào


def _ung_dung_hong(buoc: list[dict]) -> bool:
    """Ứng dụng đã nối không làm được một bước, và không bước nào sau đó làm lại được."""
    from . import kiem
    return any(b["ten"].startswith("mcp__") and not b["ten"].startswith("mcp__zero__") and b["trang_thai"] != "tu_choi" and kiem.hong(b)
               and not kiem.da_lam_lai(b, [s for s in buoc[i + 1:] if not kiem.hong(s)]) for i, b in enumerate(buoc))


def chot(l, trang_thai: str, tat_may: bool) -> None:
    l.vet["ban"] = ban()
    if l.thu:  # lượt chạy thử không vào sổ tin, nhưng vẫn tốn tiền
        from .mang import chi_phi
        chi_phi.ghi_nen(l.bo_nao, "Chạy thử bài học, bộ đề", l.vet.get("dong_co", ""), l.vet)
    if trang_thai == "loi":
        l.vet.setdefault("nguon_loi", "ha_tang" if tat_may else "zero")
    if trang_thai == "xong" or l.vet.get("nguon_loi") == "model":
        if _ung_dung_hong(list(l.buoc.values())):
            l.vet["nguon_loi"] = "ung_dung"
