"""`nen/` là agent-harness, cài riêng được khi không có Zero. Zero gọi `nen/`, `nen/` không biết có Zero."""
import re
from pathlib import Path

NEN = Path(__file__).resolve().parents[1] / "nen"


def test_nen_khong_goi_gi_cua_zero():
    dinh = [str(p.relative_to(NEN)) for p in NEN.rglob("*") if p.is_file() and re.search(rb"(?m)^\s*(?:from|import)\s+(?:zero|harness)\b", p.read_bytes())]
    assert (NEN / "mac-dinh/canh-giu/canh.py").is_file() and not dinh
