"""T1.23, bài quét: ngoài `loi\\kho\\`, không tệp code nào được xoá thẳng dữ liệu của người (`unlink`, `rmtree`,
`os.remove`, `DELETE FROM`). Muốn bỏ thứ gì của người thì gọi `loi.kho.rac`."""

import re
from pathlib import Path

from dung.phu import bai

NHAN = dict(lat="1.7", ma=[], cau=[72], nguyen_ly=["P8"])
KHO = Path(__file__).resolve().parents[3]
# Thư mục không phải code sản phẩm: bài kiểm, lệnh chạy, bản gốc, phiếu, nháp thử sống, môi trường.
NGOAI_SAN_PHAM = ("kiem_thu", "dung", "goc", "phieu", "bo_bai", "thu")
DUOC_XOA = ("loi", "kho")  # chỗ duy nhất được xoá
CAM = re.compile(r"\bunlink\s*\(|\brmtree\b|\bos\s*\.\s*remove\b|\bos\s*\.\s*rmdir\b|\.rmdir\s*\(|\bremovedirs\b"
                 r"|DELETE\s+FROM|DROP\s+TABLE|\bTRUNCATE\b|\bsend2trash\b", re.IGNORECASE)


def quet(goc: Path) -> list[str]:
    """Mọi dòng code sản phẩm dưới `goc`, ngoài `loi\\kho\\`, có lời gọi xoá thẳng."""
    thay = []
    for tep in sorted(goc.rglob("*")):
        phan = tep.relative_to(goc).parts
        if (not tep.is_file() or tep.suffix not in (".py", ".sql") or phan[0] in NGOAI_SAN_PHAM
                or phan[0].startswith(".") or phan[:2] == DUOC_XOA):
            continue
        for so, dong in enumerate(tep.read_text(encoding="utf-8").splitlines(), 1):
            if CAM.search(dong):
                thay.append(f"{tep.relative_to(goc).as_posix()}:{so}: {dong.strip()}")
    return thay


@bai("T1.23", **NHAN)
def test_ngoai_loi_kho_khong_tep_nao_xoa_thang_du_lieu_cua_nguoi():
    assert (KHO / "loi" / "kho" / "rac.py").is_file()
    assert quet(KHO) == []


@bai("T1.23", **NHAN)
def test_bai_quet_bat_duoc_tung_kieu_xoa_thang(tmp_path):
    mau = {"loi/viec/a.py": "p.unlink()", "may_chu/duong/b.py": "shutil.rmtree(thu_muc)",
           "kenh/c.py": "import os\nos.remove(duong)", "nao/d.py": 'nd.execute("delete from ghi_chu WHERE ma=?")',
           "loi/vet/e.py": "p.unlink(missing_ok=True)", "viec/f.py": "from shutil import rmtree",
           "loi/tri_nho/g.sql": "DELETE FROM tri_nho;", "khach/h.py": "thu_muc.rmdir()",
           "loi/hop_dong/gia/i.py": "os . remove(x)", "may/k.py": 'nd.execute("DROP TABLE hoi_thoai")'}
    lanh = {"loi/kho/rac.py": "p.unlink()\nshutil.rmtree(x)", "kiem_thu/p01/x.py": "p.unlink()",
            "dung/y.py": "shutil.rmtree(x)", "loi/viec/z.py": "bo_vao_rac(noi, nguoi)\n# unlinked = 1",
            ".venv/lib/w.py": "os.remove(x)", "thu/0-1/v.py": "p.unlink()"}
    for ten, chu in {**mau, **lanh}.items():
        (tmp_path / ten).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / ten).write_text(chu, encoding="utf-8")
    thay = quet(tmp_path)
    assert sorted({d.split(":")[0] for d in thay}) == sorted(mau)
