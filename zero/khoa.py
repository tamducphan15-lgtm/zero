"""Giữ khoá của ứng dụng: mã hoá khi cất, che khi hiện."""

import hashlib
import json
import os
from pathlib import Path

from cryptography.exceptions import InvalidTag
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
    """Không chìa nào mở được thì coi như chưa có khoá: ứng dụng đó hiện là cần nối lại, chứ không làm hỏng mọi lượt."""
    try:
        return mo(ban) if ban else {}
    except InvalidTag:
        return {}


def mo(ban: bytes) -> dict:
    """Như `giai`, nhưng ném lỗi khi đây không phải khoá do Zero cất."""
    for chia in (_chia(), *(p.read_bytes() for p in sorted(chia_cu().glob("*.bin")))):
        try:
            return json.loads(AESGCM(chia).decrypt(ban[:12], ban[12:], None))
        except InvalidTag:
            continue
    raise InvalidTag


def chia_cu() -> Path:
    """Chìa của các máy trước, theo bản sao lưu về đây khi khôi phục một trợ lý sang máy mới."""
    return kho.goc / "khoa-cu"


def nhan_chia(chia: bytes) -> None:
    if chia != _chia():
        chia_cu().mkdir(exist_ok=True)
        (chia_cu() / f"{hashlib.sha256(chia).hexdigest()[:12]}.bin").write_bytes(chia)


def che(vat, bi_mat):
    """Thay đúng các giá trị bí mật bằng dấu chấm, chữ khác giữ nguyên. Nhận chữ, danh sách, từ điển."""
    if isinstance(vat, str):
        for g in bi_mat:
            vat = vat.replace(g, "•••")
        return vat
    if isinstance(vat, dict):
        return {k: che(v, bi_mat) for k, v in vat.items()}
    return [che(v, bi_mat) for v in vat] if isinstance(vat, list) else vat
