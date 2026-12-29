"""Chỗ Zero gọi vào hệ harness. Mỗi bộ não một phần canh, sổ nằm cạnh dữ liệu của bộ não đó, ngoài thư mục làm việc."""
from harness import canh
from harness.chu import nguoi_nhan  # noqa: F401, để nơi gọi khỏi biết bên trong harness có gì

from . import kho


def cua(bo_nao: str) -> canh.Canh:
    return canh.cua(kho.thu_muc_tep(bo_nao), kho.goc / "bo_nao" / bo_nao / "canh")


def phien(l) -> str:
    """Một cuộc trò chuyện là một phiên. Phần việc giao xuống tính vào cuộc đã giao nó."""
    return l.goc.hoi_thoai or l.goc.ma
