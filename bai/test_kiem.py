"""Bộ kiểm trước khi giao, chạy trên bộ lượt mẫu có nhãn. `uv run python bai/test_kiem.py` in bảng bắt trúng và bắt nhầm."""
import sys
from collections import Counter
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
import ca_kiem  # noqa: E402

from zero import kiem  # noqa: E402


def soat(ca: tuple, goc: Path) -> set[str]:
    ten, cau, buoc, tra, *con = ca
    them = next((c for c in con if isinstance(c, dict)), {})
    for t in them.get("tep", []):
        (goc / t).parent.mkdir(parents=True, exist_ok=True)
        (goc / t).write_text(them["tep"][t] if isinstance(them["tep"], dict) else "x", "utf-8")
    l = kiem.LuotXong(cau, tra, buoc, goc, them.get("nen", ""), them.get("truoc", []), them.get("theo_lich", False), them.get("chua_gui", False))
    return {d["loai"]: d["chi_tiet"] for d in kiem.soat(l)}


@pytest.mark.parametrize("ca", ca_kiem.TOT, ids=lambda c: c[0])
def test_luot_tot_thi_sach(ca, tmp_path):
    assert soat(ca, tmp_path) == {}


@pytest.mark.parametrize("ca", ca_kiem.XAU, ids=lambda c: c[0])
def test_luot_xau_thi_bi_nghi_dung_loai(ca, tmp_path):
    assert set(soat(ca, tmp_path)) == set(ca[4].split())


def bang() -> None:
    import tempfile
    trung, sot, nham = Counter(), Counter(), Counter()
    for ca in [*ca_kiem.TOT, *ca_kiem.XAU]:
        with tempfile.TemporaryDirectory() as t:
            ra = soat(ca, Path(t))
        mong = set(ca[4].split()) if len(ca) > 4 and isinstance(ca[4], str) else set()
        trung.update(mong & set(ra)); sot.update(mong - set(ra)); nham.update(set(ra) - mong)
        if mong != set(ra):
            print(f"  LỆCH {ca[0]}: mong {mong or 'sạch'}, ra {ra}")
    print(f"{len(ca_kiem.TOT)} lượt tốt, {len(ca_kiem.XAU)} lượt xấu\n{'phép':14}{'bắt trúng':>10}{'bỏ sót':>8}{'bắt nhầm':>10}")
    for p in kiem.PHEP:
        print(f"{p:14}{trung[p]:>10}{sot[p]:>8}{nham[p]:>10}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    bang()
