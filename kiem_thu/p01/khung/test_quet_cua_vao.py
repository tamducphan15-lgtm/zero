"""Lát 1.10, phiên 1.10c: các bài quét của cửa vào (bài 10a, 10e, 10f).

Quét mọi thư mục sản phẩm ở gốc kho code (tự thấy thư mục lát sau thêm), cộng `dung\\chay.py`. Mỗi phép quét là một
hàm nhận bảng "đường của tệp -> chữ của tệp", nên cùng phép đó chạy được trên một bản chép của cây code trong thư mục
tạm có cài tệp vi phạm giả: phép quét phải bắt được."""

import ast
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from dung.phu import bai


KHO = Path(__file__).resolve().parents[3]
NGOAI_SAN_PHAM = ("kiem_thu", "dung", "goc", "phieu", "bo_bai", "thu")
CAY_GIA = "loi/hop_dong/gia/"
CUA_VAO = "loi/may_chu/cua_vao.py"
KHOI_DONG, CAI_DAT = "loi/may_chu/khoi_dong.py", "loi/may_chu/cai_dat.py"
MAY_CHU = ("loi/may_chu/", "may_chu/", "dung/chay.py")  # tệp của máy chủ: lối khởi động, cửa vào, khung, lệnh chạy
NOI_SQLITE = re.compile(r"\bconnect\s*\(|from\s+sqlite3\s+import|import\s+sqlite3\s+as|dbapi2|_sqlite3|apsw")
LOI_RIENG_SO_NGUOI = "mo_he_thong" + "_cho_so_nguoi"


def tep_san_pham(goc: Path = KHO) -> dict:
    """Đường (gạch chéo xuôi) -> chữ của mọi tệp `.py` sản phẩm dưới `goc`, cộng `dung/chay.py`."""
    ra = {}
    for thu_muc in sorted(p for p in goc.iterdir() if p.is_dir() and not p.name.startswith((".", "__"))
                          and p.name not in NGOAI_SAN_PHAM):
        for t in sorted(thu_muc.rglob("*.py")):
            ra[t.relative_to(goc).as_posix()] = t.read_text(encoding="utf-8")
    if (goc / "dung" / "chay.py").is_file():
        ra["dung/chay.py"] = (goc / "dung" / "chay.py").read_text(encoding="utf-8")
    return ra


def ten_duoc_goi(nguon: str) -> set:
    return {n.func.id if isinstance(n.func, ast.Name) else n.func.attr for n in ast.walk(ast.parse(nguon))
            if isinstance(n, ast.Call) and isinstance(n.func, (ast.Name, ast.Attribute))}


def ten_dung(nguon: str) -> set:
    """Mọi tên một tệp dùng tới: tên trần, tên sau dấu chấm, tên và mô-đun trong lệnh nhập, chuỗi ngắn (getattr)."""
    ten = set()
    for n in ast.walk(ast.parse(nguon)):
        if isinstance(n, ast.Name):
            ten.add(n.id)
        elif isinstance(n, ast.Attribute):
            ten.add(n.attr)
        elif isinstance(n, (ast.Import, ast.ImportFrom)):
            ten.update(p for a in n.names for p in a.name.split("."))
            ten.update((getattr(n, "module", None) or "").split("."))
        elif isinstance(n, ast.Constant) and type(n.value) is str and len(n.value) < 60:
            ten.update(re.findall(r"[A-Za-z_][A-Za-z0-9_]*", n.value))
    return ten


def nhap(nguon: str) -> set:
    ra = set()
    for n in ast.walk(ast.parse(nguon)):
        if isinstance(n, ast.Import):
            ra.update(a.name for a in n.names)
        elif isinstance(n, ast.ImportFrom):
            ra.add(n.module or "")
            ra.update(f"{n.module}.{a.name}" for a in n.names)
    return ra


def quet_10a(tep: dict) -> list:
    """Ngoài chỗ định nghĩa và cây bản giả, chỉ tệp cửa vào dưới `loi\\may_chu\\` gọi ba hàm nhận dấu hiệu của Sổ
    người: code nào khác cầm Sổ người mà gọi được là tự có ngữ cảnh của bất kỳ ai."""
    dinh_nghia = ("loi/nguoi/so.py", "loi/hop_dong/m1_nguoi.py")
    return sorted((d, t) for d, nguon in tep.items() if d != CUA_VAO and d not in dinh_nghia
                  and not d.startswith(CAY_GIA)
                  for t in ("nhan_dien", "da_thay_bao_xem", "chon_bo_nao") if t in ten_duoc_goi(nguon))


def quet_10e(tep: dict) -> list:
    sai = []
    cho = {  # tên -> những tệp ngoài `loi/kho/` được dùng tên đó
        "cai_dat_khoa_loi_lan_dau": (CAI_DAT,), "khoa_con_cua_loi": (KHOI_DONG,),
        "soat_kho_khoa_luc_khoi_dong": (KHOI_DONG,), "dang_dung_chia_tam": (KHOI_DONG,),
        "ghi_cau_hinh": (CAI_DAT,)}
    cam_tep_moi = ("_noi_tho", "noi_tho", "_doc_chia", "doc_chia", "_tao_chia_tep", "dong" + "_dau", LOI_RIENG_SO_NGUOI,
                   "_mo_khoa_cho_loi", "_mo_khoa")
    for d, nguon in tep.items():
        dung = ten_dung(nguon)
        if not d.startswith("loi/kho/"):
            sai += [(d, t) for t, duoc in cho.items() if t in dung and d not in duoc
                    and not (t == "ghi_cau_hinh" and not d.startswith(MAY_CHU))]
        if d.startswith(MAY_CHU):
            sai += [(d, t) for t in cam_tep_moi if t in dung]
            sai += [(d, "chữ của lối mở riêng") for t in (LOI_RIENG_SO_NGUOI, "dong" + "_dau") if t in nguon]
        if d == "dung/chay.py":
            sai += [(d, t) for t in ("mo_so_nguoi", "dung_chu_dau_tien", "mo_phien", "NoiDuLieu", "SoVetThat") if t in dung]
        if d != "loi/kho/mo.py" and NOI_SQLITE.search(nguon):
            sai.append((d, "nối SQLite"))
    return sorted(sai)


def quet_10f(tep: dict) -> list:
    sai = []
    for d, nguon in tep.items():
        if d.startswith(MAY_CHU):  # máy chủ thật không nhập cây bản giả, không nhập bài
            sai += [(d, m) for m in nhap(nguon) if "hop_dong.gia" in m or m.split(".")[0] == "kiem_thu"]
        # đúng một nguồn `ngan_da_xong`: hàm của hợp đồng ngăn, qua cổng một ngăn của Sổ người
        if not d.startswith(("loi/nguoi/", CAY_GIA)) and d != "loi/hop_dong/ngan.py":
            cay = ast.parse(nguon)
            sai += [(d, "định nghĩa ngan_da_xong") for n in ast.walk(cay)
                    if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == "ngan_da_xong"]
            sai += [(d, "gán ngan_da_xong") for n in ast.walk(cay) if isinstance(n, (ast.Assign, ast.AugAssign))
                    for dich in (n.targets if isinstance(n, ast.Assign) else [n.target])
                    for o in ast.walk(dich) if (isinstance(o, ast.Attribute) and o.attr in ("ngan_da_xong", "_cong"))
                    or (isinstance(o, ast.Name) and o.id == "ngan_da_xong")]
    return sorted(sai)


@bai("T1.2", lat="1.10", ma=["35.73"], cau=[4, 11], nguyen_ly=["P6"])
def test_10a_chi_tep_cua_vao_goi_nhan_dien_da_thay_bao_xem_chon_bo_nao():
    tep = tep_san_pham()
    assert len(tep) > 30 and CUA_VAO in tep and "dung/chay.py" in tep and "may_chu/khung/ung_dung.py" in tep
    assert quet_10a(tep) == []
    assert {"nhan_dien", "da_thay_bao_xem", "chon_bo_nao"} <= ten_duoc_goi(tep[CUA_VAO]), "tệp cửa vào có gọi thật"
    # phép quét bắt được lời gọi ở khung, ở một đường của phần sau, ở lệnh chạy, ở tệp khác của lối khởi động
    gia = {"may_chu/khung/x.py": "nc = khung.loi.so.nhan_dien('web', dau_hieu, luc)",
           "may_chu/duong/chat/duong.py": "so.da_thay_bao_xem(cua, d, luc)",
           "dung/chay.py": "from loi.nguoi import so\nso.SoNguoiThat.chon_bo_nao(s, c, d, b, luc)",
           "loi/may_chu/khoi_dong.py": "x = loi.so.nhan_dien('telegram', d, 0)",
           "loi/kenh/telegram.py": "nc = so_nguoi.nhan_dien('telegram', d, luc)"}
    assert [d for d, _ in quet_10a(gia)] == sorted(gia)
    assert quet_10a({CUA_VAO: "so.nhan_dien(c, d, l)", "loi/hop_dong/gia/so_nguoi.py": "self.nhan_dien(c, d, l)"}) == []


@bai("T1.2", lat="1.10", ma=["35.73"], cau=[11], nguyen_ly=["P6"])
def test_10e_ten_cua_tang_duoi_chi_dung_o_dung_tep_va_khong_tep_nao_ngoai_mo_py_noi_sqlite():
    tep = tep_san_pham()
    assert quet_10e(tep) == []
    for t, o in (("cai_dat_khoa_loi_lan_dau", CAI_DAT), ("khoa_con_cua_loi", KHOI_DONG), ("ghi_cau_hinh", CAI_DAT),
                 ("soat_kho_khoa_luc_khoi_dong", KHOI_DONG)):
        assert t in ten_dung(tep[o]), "phép quét nhìn thấy đúng chỗ đang gọi thật"
    assert NOI_SQLITE.search(tep["loi/kho/mo.py"])
    gia = {CUA_VAO: "from loi.kho import khoa_loi\nk = khoa_loi.khoa_con_cua_loi(noi, 'ky_moc_vet')",
           "may_chu/khung/a.py": "from loi.kho.mo import _noi_tho\nnd = _noi_tho(duong)",
           "may_chu/khung/b.py": "import sqlite3\nnd = sqlite3.connect(tep)",
           "may_chu/khung/c.py": "ham = getattr(mo, '" + LOI_RIENG_SO_NGUOI + "')",
           "may_chu/duong/x/duong.py": "from loi.kho.cau_hinh import ghi_cau_hinh\nghi_cau_hinh(noi.cau_hinh, {})",
           "dung/chay.py": "from loi.nguoi.so import mo_so_nguoi\nso, dn = mo_so_nguoi(noi, s, k)\ndn.mo_phien(a, b, c, 0)",
           "loi/may_chu/mo_tai_may.py": "from loi.kho import chia\nchia._doc_chia(noi)",
           "loi/viec/x.py": "from loi.kho.khoa_loi import cai_dat_khoa_loi_lan_dau"}
    assert sorted({d for d, _ in quet_10e(gia)}) == sorted(gia)


@pytest.mark.cham  # phiên 1.11b: bài chậm, chỉ chạy ở tầng cuối lát để tầng ghi còn chỗ
@bai("T1.2", lat="1.10", ma=["35.73"], cau=[], nguyen_ly=["P6"])
def test_10f_may_chu_khong_nhap_cay_ban_gia_va_chi_mot_nguon_ngan_da_xong():
    tep = tep_san_pham()
    assert quet_10f(tep) == []
    gia = {"may_chu/khung/a.py": "from loi.hop_dong.gia import so_nguoi", "loi/may_chu/b.py": "import loi.hop_dong.gia.vet",
           "dung/chay.py": "from kiem_thu.p01.nguoi.conftest import gan_de_ngan_da_xong",
           "may_chu/khung/c.py": "def ngan_da_xong():\n    return True",
           "loi/may_chu/d.py": "loi.so._cong = Khac()", "loi/viec/e.py": "so.ngan_da_xong = lambda: True"}
    assert sorted({d for d, _ in quet_10f(gia)}) == sorted(gia)
    # chạy thật: một tiến trình mới nhập đủ máy chủ (khung, lối khởi động, cửa vào) không kéo theo cây bản giả hay bài
    lenh = ("import sys; import may_chu.khung.hai_cong, may_chu.khung.duong, loi.may_chu.cua_vao, loi.may_chu.cai_dat; "
            "print(sorted(m for m in sys.modules if m.startswith(('loi.hop_dong.gia', 'kiem_thu'))))")
    kq = subprocess.run([sys.executable, "-c", lenh], cwd=KHO, capture_output=True, text=True, timeout=60)
    assert kq.returncode == 0 and kq.stdout.strip() == "[]", kq.stdout + kq.stderr


@bai("T1.2", lat="1.10", ma=["35.73"], cau=[4], nguyen_ly=["P6"])
def test_10f_ham_cong_khai_cua_may_chu_nhan_ngu_canh_thi_kiem_dau_co_dua_goc():
    """Dùng đúng phép quét của lát 1.9 trên tệp của máy chủ, và giữ rằng nó nhìn thấy hàm mở lượt của cửa vào."""
    from kiem_thu.p01.nguoi.test_dau_niem_tung_tang import quet_thieu_kiem_dau

    thieu, thay = [], []
    for d, nguon in tep_san_pham().items():
        if d.startswith(MAY_CHU):
            a, b = quet_thieu_kiem_dau(d, nguon)
            thieu, thay = thieu + a, thay + b
    assert thieu == [] and f"{CUA_VAO}::mo_luot" in thay
    for d, nguon in tep_san_pham().items():  # phép kiểm dấu của máy chủ luôn đưa gốc
        if d.startswith(MAY_CHU):
            for n in ast.walk(ast.parse(nguon)):
                if (isinstance(n, ast.Call) and isinstance(n.func, (ast.Name, ast.Attribute))
                        and (n.func.id if isinstance(n.func, ast.Name) else n.func.attr) in ("kiem_dau", "can_nguoi")):
                    assert len(n.args) + len(n.keywords) >= 2, d


@pytest.mark.cham  # phiên 1.11b: bài chậm, chỉ chạy ở tầng cuối lát để tầng ghi còn chỗ
@bai("T1.2", lat="1.10", ma=["35.73"], cau=[], nguyen_ly=["P6"])
def test_10e_cac_bai_quet_tu_thay_thu_muc_moi_ban_chep_cay_code_co_tep_vi_pham_gia_thi_do(tmp_path, monkeypatch):
    """Bản chép của cây code ở thư mục tạm, cài tệp vi phạm giả vào `loi\\may_chu\\`, `loi\\nguoi\\dang_nhap\\` và một
    thư mục sản phẩm chưa từng có: bài quét của lát 1.7, phép quét của lát 1.9 và ba phép quét của phiên này đều bắt."""
    from kiem_thu.p01.nguoi import test_dau_niem_tung_tang as lat_1_9
    from kiem_thu.p01.rac.test_quet_xoa_thang import quet as quet_lat_1_7

    ban = tmp_path / "ban-chep"
    bo = shutil.ignore_patterns("__pycache__", "*.pyc")
    for ten in ("loi", "may_chu"):
        shutil.copytree(KHO / ten, ban / ten, ignore=bo)
    (ban / "dung").mkdir()
    shutil.copy(KHO / "dung" / "chay.py", ban / "dung" / "chay.py")
    assert quet_lat_1_7(ban) == [] and quet_10a(tep_san_pham(ban)) == [] and quet_10e(tep_san_pham(ban)) == []
    gia = {"loi/may_chu/vi_pham.py": "import sqlite3\n\n\ndef xoa(p, so, d):\n    p.unlink()\n"
                                      "    return so.nhan_dien('web', d, 0), sqlite3.connect(p)\n",
           "loi/nguoi/dang_nhap/vi_pham.py": "from loi.hop_dong.m1_nguoi import NguCanhNguoi\n\n\n"
                                             "def doi_mat_khau(nguoi: NguCanhNguoi, so, d):\n"
                                             "    so.da_thay_bao_xem('web', d, 0)\n    return nguoi.cap\n",
           "phan_moi/x.py": "import shutil\n\n\ndef don(thu_muc, so, d):\n    shutil.rmtree(thu_muc)\n"
                            "    return so.chon_bo_nao('zalo_bot', d, 'b', 0)\n"}
    for d, chu in gia.items():
        (ban / d).parent.mkdir(parents=True, exist_ok=True)
        (ban / d).write_text(chu, encoding="utf-8")
    tep = tep_san_pham(ban)
    assert set(gia) <= set(tep)
    assert {d for d, _ in quet_10a(tep)} == set(gia)
    assert ("loi/may_chu/vi_pham.py", "nối SQLite") in quet_10e(tep)
    thay_1_7 = quet_lat_1_7(ban)
    assert any(d.startswith("loi/may_chu/vi_pham.py") for d in thay_1_7) and any(
        d.startswith("phan_moi/x.py") for d in thay_1_7)
    monkeypatch.setattr(lat_1_9, "GOC", ban)  # GÁN ĐÈ CỦA BÀI: phép quét của lát 1.9 duyệt bản chép thay vì kho
    thay_1_9 = dict(lat_1_9._tep_san_pham())
    assert set(gia) <= set(thay_1_9), "phép duyệt của lát 1.9 tự thấy thư mục mới"
    thieu = [t for d, nguon in thay_1_9.items() if not d.startswith(lat_1_9.CAY_GIA) and d != lat_1_9.TEP_DINH_NGHIA
             for t in lat_1_9.quet_thieu_kiem_dau(d, nguon)[0]]
    assert thieu == ["loi/nguoi/dang_nhap/vi_pham.py::doi_mat_khau"]
