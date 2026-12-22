"""Giữ khoá của ứng dụng: mã hoá khi cất, che khi hiện."""
import json
import os

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from . import kho


def _chia() -> bytes:
    tep = kho.goc / "khoa.bin"
    try:
        with open(tep, "xb") as f:
            f.write(AESGCM.generate_key(256))
    except FileExistsError:
        pass
    return tep.read_bytes()


def ma_hoa(bi_mat: dict) -> bytes:
    so = os.urandom(12)
    return so + AESGCM(_chia()).encrypt(so, json.dumps(bi_mat).encode(), None)


def giai(ban: bytes | None) -> dict:
    return json.loads(AESGCM(_chia()).decrypt(ban[:12], ban[12:], None)) if ban else {}


def che(vat, bi_mat):
    """Thay đúng các giá trị bí mật bằng dấu chấm, chữ khác giữ nguyên. Nhận chữ, danh sách, từ điển."""
    if isinstance(vat, str):
        for g in bi_mat:
            vat = vat.replace(g, "•••")
        return vat
    if isinstance(vat, dict):
        return {k: che(v, bi_mat) for k, v in vat.items()}
    return [che(v, bi_mat) for v in vat] if isinstance(vat, list) else vat
