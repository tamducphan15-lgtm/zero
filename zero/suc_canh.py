"""Lớp canh đang chạy hay đang hỏng: nhớ lý do bằng lời thường, tự thử lại ở phía sau, báo người khi hỏng và khi đã chạy lại. Trong lúc hỏng thì `chu_nha` vẫn chặn mọi việc gửi ra ngoài."""

import re
import threading
import time
from pathlib import Path

from . import kho, nhat_ky

CHO = (2, 5, 15, 30, 60)  # giây trước mỗi lần thử lại, sau đó cứ mỗi 60 giây
_LY_DO = (
    (r"PermissionError|WinError (?:5|32)\b", "một chương trình khác đang giữ tệp của lớp canh"),
    (r"No space left|Errno 28\b|WinError 112\b", "ổ đĩa hết chỗ"),
    (r"MemoryError", "máy hết bộ nhớ"),
    (r"can't open file|FileNotFoundError.*canh", "thiếu tệp của lớp canh"),
)
_khoa = threading.Lock()
_hong: dict[Path, dict] = {}  # thư mục trợ lý đang hỏng: {tu, ly_do, phien: các cuộc đã gặp}
_ke: dict[str, float] = {}  # cuộc đã gặp lúc hỏng mà trợ lý ở đó chưa được kể là đã chạy lại: hỏng từ lúc nào


def ly_do(loi: str) -> str:
    """Lời thường cho một lỗi máy."""
    return next((ly for mau, ly in _LY_DO if re.search(mau, loi)), "chương trình canh dừng giữa chừng vì lỗi")


def ghi_hong(nha: Path, buoc: str, vi_sao: str, chi_tiet: str, phien: str) -> None:
    """Vừa hỏng ở một bước. Lần đầu thì báo người và bắt đầu thử lại."""
    nhat_ky.log.error("Lớp canh hỏng ở bước %s, %s: %s", buoc, vi_sao, chi_tiet)
    with _khoa:
        moi = nha not in _hong
        h = _hong.setdefault(nha, {"tu": time.time(), "ly_do": vi_sao, "phien": set()})
        cuoc_moi = bool(phien) and phien not in h["phien"]
        h["phien"] |= {phien} if phien else set()
    if moi:
        threading.Thread(target=_thu_lai, args=(nha,), daemon=True).start()
    if moi or cuoc_moi:
        _bao(
            nha,
            [phien],
            "hong",
            "Lớp canh đang hỏng, Zero chưa gửi gì ra ngoài",
            f"Lý do: {vi_sao}. Zero đang tự thử lại, chạy lại thì báo ngay ở đây. Hỏi đáp và tài liệu vẫn dùng được.",
        )


def ghi_tot(nha: Path) -> None:
    """Lớp canh vừa trả lời đúng."""
    with _khoa:
        if not (h := _hong.pop(nha, None)):
            return
        _ke.update(dict.fromkeys(h["phien"], h["tu"]))
    nhat_ky.log.info("Lớp canh đã chạy lại, hỏng từ %s, %s", _gio(h["tu"]), h["ly_do"])
    _bao(
        nha,
        h["phien"] or [""],
        "moi",
        "Lớp canh đã chạy lại",
        f"Hỏng từ {_gio(h['tu'])} vì {h['ly_do']}. Giờ gửi được như thường. Việc nào lúc đó chưa gửi thì nhắn Zero làm lại.",
    )


def _thu_lai(nha: Path) -> None:
    from . import chu_nha
    from .mang import thu_muc

    lan = 0
    while nha in _hong:
        time.sleep(CHO[min(lan, len(CHO) - 1)])
        lan += 1
        if not (nha / "cong-viec").exists():  # trợ lý vừa bị bỏ
            with _khoa:
                _hong.pop(nha, None)
            return
        try:
            if b := _cua_ai(nha):
                thu_muc.giu(b)  # tệp canh thiếu hay bị sửa thì đặt lại
            if not chu_nha.cua(nha).tu_kiem():
                ghi_tot(nha)
        except Exception:
            nhat_ky.log.exception("Thử lại lớp canh lần %d chưa được", lan)


def _cua_ai(nha: Path) -> str:
    if nha.parent != kho.goc / "tro-ly":
        return ""
    from .mang import thu_muc

    return next((b for b in kho.moi_bo_nao() if thu_muc.cua_bo_nao(b) == nha), "")


def _bao(nha: Path, cac_phien, loai: str, tieu_de: str, chu: str) -> None:
    """Báo người của từng cuộc đã gặp. Cuộc của khách hay việc không thuộc cuộc nào thì báo người quản trợ lý."""
    from . import bao
    from .mang import thu_muc

    try:
        if not (b := _cua_ai(nha)):
            return
        for phien in cac_phien:
            if c := kho.mot(b, "SELECT nguoi FROM hoi_thoai WHERE ma=?", phien):
                bao.gui(b, c["nguoi"], loai, tieu_de, chu, hoi_thoai=phien, gop=f"canh-{phien}")
            else:
                thu_muc._bao(b, loai, tieu_de, chu, gop="canh")
    except Exception:
        nhat_ky.log.exception("Chưa báo được về lớp canh")


def _gio(luc: float) -> str:
    return time.strftime("%H:%M", time.localtime(luc))


def cau_hong(nha: Path) -> str:
    """Lời cho model lúc hỏng, kèm lý do nó phải nói lại cho người dùng."""
    vi_sao = _hong.get(nha, {}).get("ly_do")
    return f"lớp canh của Zero đang hỏng{f' ({vi_sao})' if vi_sao else ''} nên không gửi hay đổi gì ở ngoài. Zero đang tự thử lại. Nói đúng như vậy, kể cả lý do, để sẵn nội dung cho người dùng"


def ke_chay_lai(phien: str) -> str:
    """Câu này là câu đầu sau khi lớp canh chạy lại thì trợ lý ở cuộc này cần biết. Trống là không có gì để kể."""
    tu = _ke.pop(phien, None)
    return (
        f"Lớp canh hỏng từ {_gio(tu)} nay đã chạy lại. Gửi được như thường. Việc nào lúc đó chưa gửi mà người dùng vẫn cần thì làm lại."
        if tu
        else ""
    )


def dang_hong() -> bool:
    return bool(_hong)


def xem(nha: Path | None = None) -> dict:
    """Hỏng thì hỏng từ lúc nào, vì sao. Không nói trợ lý nào thì kể cái hỏng lâu nhất, cho trang Máy này."""
    h = _hong.get(nha) if nha else min(_hong.values(), key=lambda x: x["tu"], default=None)
    return {"hong": True, "tu": h["tu"], "ly_do": h["ly_do"]} if h else {"hong": False}
