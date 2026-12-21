"""Lát 1.15, bài T1.30 (câu 40): bộ bài nhanh không có đường dẫn hay lệnh nào chỉ chạy được trên Windows mà không
được đánh dấu. Zero chạy trên máy của anh trước, rồi dời lên máy chủ thuê mà không phải làm lại; bài nào ngầm dựa
vào Windows thì ngày dời mới lộ ra.

Bài quét đọc MỌI tệp `.py` dưới `kiem_thu\\`, xét các chuỗi viết trong code (lời chú đầu tệp, đầu hàm thì không xét):
- đường có tên ổ đĩa (một chữ cái, dấu hai chấm, gạch chéo ngược);
- lệnh chỉ Windows có: PowerShell, `cmd.exe`, tệp `.ps1`, `icacls`, `mklink`;
- hai gạch chéo ngược liền nhau (đường mạng, đường thiết bị của Windows).

Tệp nào dính mà không có dòng trong `chi_windows.tsv` cạnh tệp này là đỏ. Danh sách đó không phải lỗ: mỗi dòng phải
có lý do, tệp phải có thật và phải còn dính (hết dính thì gỡ dòng). Bài quét không sửa tệp bài nào.
Ngày chạy bộ bài trên Linux (hoãn theo câu 286): các tệp trong danh sách là chỗ phải xem trước."""

import ast
import re
from pathlib import Path

from dung.phu import bai

NHAN = dict(lat="1.15", ma=[], cau=[40], nguyen_ly=[])
KHO = Path(__file__).resolve().parents[3]
DANH_SACH = Path(__file__).with_name("chi_windows.tsv")
COT = ("tep", "ly_do")
MAU = {
    "ổ đĩa": re.compile(r"(?<![A-Za-z])[A-Za-z]:\\"),
    "lệnh Windows": re.compile(r"powershell|pwsh|cmd\.exe|\.ps1\b|\bicacls\b|\bmklink\b", re.IGNORECASE),
    "hai gạch chéo ngược": re.compile(r"\\\\"),
}


def quet_chu(chu: str) -> list[tuple[int, str]]:
    """(số dòng, loại dấu) của mọi chuỗi trong code dính một dấu chỉ Windows. Lời chú đầu tệp, đầu hàm không xét."""
    cay = ast.parse(chu)
    loi_chu = set()
    for n in ast.walk(cay):
        if isinstance(n, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and n.body:
            dau = n.body[0]
            if isinstance(dau, ast.Expr) and isinstance(dau.value, ast.Constant):
                loi_chu.add(id(dau.value))
    thay = []
    for n in ast.walk(cay):
        if isinstance(n, ast.Constant) and isinstance(n.value, (str, bytes)) and id(n) not in loi_chu:
            gia_tri = n.value if isinstance(n.value, str) else n.value.decode("latin-1")
            thay += [(n.lineno, ten) for ten, mau in MAU.items() if mau.search(gia_tri)]
    return sorted(set(thay))


def quet(thu_muc_bai: Path, goc: Path) -> dict[str, list[tuple[int, str]]]:
    """Tệp bài (đường tính từ `goc`, gạch chéo xuôi) sang các chỗ dính."""
    ra = {}
    for tep in sorted(thu_muc_bai.rglob("*.py")):
        thay = quet_chu(tep.read_text(encoding="utf-8"))
        if thay:
            ra[tep.relative_to(goc).as_posix()] = thay
    return ra


def doc_danh_sach(tep: Path) -> tuple[dict[str, str], list[str]]:
    """(tệp sang lý do, lỗi khuôn). Hai cột cách nhau bằng tab, dòng đầu là tên cột."""
    dong = tep.read_text(encoding="utf-8").splitlines()
    if not dong or tuple(dong[0].split("\t")) != COT:
        return {}, [f"dòng tiêu đề phải là: {', '.join(COT)}"]
    ds, loi = {}, []
    for so, chu in enumerate(dong[1:], 2):
        if not chu.strip():
            continue
        o = [x.strip() for x in chu.split("\t")]
        if len(o) != 2 or not o[0]:
            loi.append(f"dòng {so}: phải đủ hai cột cách nhau bằng tab")
        elif len(o[1]) < 30:
            loi.append(f"dòng {so} ({o[0]}): lý do quá ngắn, phải nói rõ vì sao tệp này dính Windows")
        elif o[0] in ds:
            loi.append(f"dòng {so} ({o[0]}): trùng dòng khác")
        else:
            ds[o[0]] = o[1]
    return ds, loi


def cho_do(thu_muc_bai: Path, goc: Path, danh_sach: Path) -> list[str]:
    dinh = quet(thu_muc_bai, goc)
    ds, loi = doc_danh_sach(danh_sach)
    loi += [f"{tep} dòng {so}: có {loai} mà tệp chưa có trong danh sách chỉ Windows"
            for tep, thay in dinh.items() if tep not in ds for so, loai in thay]
    loi += [f"{tep}: có trong danh sách chỉ Windows mà không còn dính gì (hoặc không còn tệp): gỡ dòng"
            for tep in ds if tep not in dinh]
    return loi


@bai("T1.30", **NHAN)
def test_bai_nao_dinh_windows_ma_khong_co_trong_danh_sach_co_ly_do_la_do():
    assert cho_do(KHO / "kiem_thu", KHO, DANH_SACH) == []
    ds, _ = doc_danh_sach(DANH_SACH)
    assert ds, "danh sách không được trống: chính tệp bài quét này cũng mang mẫu gài"
    assert all(t.startswith("kiem_thu/") and (KHO / t).is_file() for t in ds)


@bai("T1.30", **NHAN)
def test_bai_quet_bat_tung_loai_dau_va_bat_danh_sach_thua_hay_thieu_ly_do(tmp_path):
    bo = tmp_path / "kiem_thu"
    mau = {"a/test_o_dia.py": 'GOC = "D:\\\\ZeroDuLieu"\n',
           "a/test_lenh.py": 'import subprocess\nsubprocess.run(["powershell", "-Command", "dir"])\n',
           "b/test_mang.py": 'DUONG = "\\\\\\\\may\\\\chia"\n',
           "b/test_quyen.py": 'LENH = f"icacls {1} /grant"\n',
           "b/test_byte.py": 'X = b"C:\\\\x"\n'}
    lanh = {"a/test_chu_thich.py": '"""Chạy ở D:\\\\Zero bằng powershell, đường \\\\\\\\may."""\nX = 1\n',
            "a/test_ham.py": 'def f():\n    """uv run dung\\\\kiem.py ở C:\\\\x"""\n    return "loi/kho"\n',
            "b/test_gach_xuoi.py": 'from pathlib import Path\nP = Path("loi") / "kho"\nGIO = "06:00"\n'}
    for ten, chu in {**mau, **lanh}.items():
        (bo / ten).parent.mkdir(parents=True, exist_ok=True)
        (bo / ten).write_text(chu, encoding="utf-8")
    dinh = quet(bo, tmp_path)
    assert sorted(dinh) == sorted("kiem_thu/" + t for t in mau)
    assert dinh["kiem_thu/a/test_o_dia.py"] == [(1, "ổ đĩa")] and dinh["kiem_thu/b/test_byte.py"] == [(1, "ổ đĩa")]
    assert dinh["kiem_thu/a/test_lenh.py"] == [(2, "lệnh Windows")]
    assert dinh["kiem_thu/b/test_quyen.py"] == [(1, "lệnh Windows")]
    assert (1, "hai gạch chéo ngược") in dinh["kiem_thu/b/test_mang.py"]
    ds = tmp_path / "chi_windows.tsv"
    ly_do = "bài gài đường Windows để thấy hàm kiểm từ chối, không đụng hệ tệp"
    # chưa có danh sách cho tệp nào: mọi tệp dính đều đỏ, kèm số dòng
    ds.write_text("tep\tly_do\n", encoding="utf-8")
    do = cho_do(bo, tmp_path, ds)
    assert len(do) >= 5 and any(d.startswith("kiem_thu/a/test_lenh.py dòng 2: có lệnh Windows") for d in do)
    # đủ danh sách thì xanh
    ds.write_text("tep\tly_do\n" + "".join(f"kiem_thu/{t}\t{ly_do}\n" for t in mau), encoding="utf-8")
    assert cho_do(bo, tmp_path, ds) == []
    # dòng thừa (tệp sạch hay tệp không có), lý do ngắn, dòng trùng, tiêu đề sai: đỏ
    ds.write_text("tep\tly_do\n" + "".join(f"kiem_thu/{t}\t{ly_do}\n" for t in mau)
                  + f"kiem_thu/b/test_gach_xuoi.py\t{ly_do}\nkiem_thu/khong-co.py\t{ly_do}\n", encoding="utf-8")
    assert len(cho_do(bo, tmp_path, ds)) == 2
    ds.write_text("tep\tly_do\n" + "".join(f"kiem_thu/{t}\tchỉ Windows\n" for t in mau), encoding="utf-8")
    assert len([d for d in cho_do(bo, tmp_path, ds) if "lý do quá ngắn" in d]) == 5
    ds.write_text("tep\tly_do\n" + f"kiem_thu/a/test_o_dia.py\t{ly_do}\n" * 2, encoding="utf-8")
    assert any("trùng dòng khác" in d for d in cho_do(bo, tmp_path, ds))
    ds.write_text("".join(f"kiem_thu/{t}\t{ly_do}\n" for t in mau), encoding="utf-8")
    assert any("dòng tiêu đề" in d for d in cho_do(bo, tmp_path, ds))
