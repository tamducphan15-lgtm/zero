"""Nhật ký: mỗi việc một dòng trong sổ của trợ lý và trong zero.log. Hỏng thì báo, không chặn việc."""

import logging
from logging.handlers import RotatingFileHandler

from . import kho

log = logging.getLogger("zero")


def mo_tep() -> None:
    tay = RotatingFileHandler(kho.goc / "zero.log", maxBytes=5_000_000, backupCount=3, encoding="utf-8")
    tay.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    log.handlers = [tay]
    log.setLevel(logging.INFO)


def ghi(bo_nao: str, viec: str, chi_tiet: str = "", loi: bool = False) -> None:
    log.log(logging.ERROR if loi else logging.INFO, "[%s] %s: %s", bo_nao or "he_thong", viec, chi_tiet)
    if not bo_nao:
        return
    try:
        kho.them(bo_nao, "nhat_ky", luc=kho.bay_gio(), viec=viec, chi_tiet=chi_tiet[:4000])
    except Exception:
        log.exception("Không ghi được nhật ký của trợ lý %s", bo_nao)
