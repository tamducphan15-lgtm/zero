"""Dấu niêm trên ngữ cảnh người, nhịp hai (bản sửa thiết kế số 5, K24; phiên nối 1.9e): TỪNG tầng nhận
`NguCanhNguoi` kiểm dấu trước khi làm gì.

Bài tái hiện đúng đường vượt rào của báo cáo kiểm an toàn (NÊN SỬA 1, phần còn lại của L1, L2) và hai đường của điểm
C1 ở lượt kiểm hai: code cùng tiến trình dựng tay một ngữ cảnh mang đúng mã của Chủ kèm cấp chu, hay mã một Quản lý
thật kèm đúng cấp (mã nằm trong vết, không phải bí mật), rồi đưa cho tầng thật; hoặc đưa ngữ cảnh dựng tay qua
`theo_bo_nao` để nhận về một ngữ cảnh có dấu thật. Kèm bốn bài quét trên mọi thư mục sản phẩm."""

import ast
import dataclasses
import sqlite3
from pathlib import Path

import pytest

from dung.phu import bai
from kiem_thu.p01.nguoi.conftest import T0, gieo, ma, tai_may, vet_theo_bo_nao
from kiem_thu.p01.rac.test_quet_xoa_thang import NGOAI_SAN_PHAM
from loi.hop_dong.chung import TuChoi
from loi.hop_dong.m1_nguoi import NguCanhNguoi, kiem_dau

NHAN = dict(lat="1.9", ma=[], cau=[3, 4, 11], nguyen_ly=["P6"])
GOC = Path(__file__).resolve().parents[3]
TEP_DINH_NGHIA = "loi/hop_dong/m1_nguoi.py"
TEP_SO_NGUOI = "loi/nguoi/so.py"
CAY_GIA = "loi/hop_dong/gia/"


def _canh(s, tmp_path):
    """Sổ có thêm bộ não hai, một Quản lý THẬT có phiên web, Sổ vết thật của bộ não một, quyền xem, và một tệp cấu
    hình đã ghi lần đầu (lần ghi của bước cài đặt, không đòi người)."""
    from loi.kho import cau_hinh
    from loi.nguoi.xem import QuyenXem

    so = s.so
    s.hai = so.tao_bo_nao(s.anh, "Bộ não hai", T0)
    s.ql = gieo(s, "ql", "quan_ly", cua="web")
    s.phien_ql = so._kho.nd.execute("SELECT ma FROM phien WHERE nguoi = ?", (s.ql,)).fetchone()[0]
    s.vet_cua = vet_theo_bo_nao(s)
    s.vet_bn, s.xem = s.vet_cua(s.bo_nao), QuyenXem(so, s.vet_cua)
    s.ch = s.noi.cau_hinh  # tệp cấu hình của đúng gốc này: dấu niêm gắn với gốc (phiên nối 1.9f, điểm M2)
    cau_hinh.ghi_cau_hinh(s.ch, {"muc": "lan_dau"})
    return s


def _vuot_rao(s) -> dict:
    """Các ngữ cảnh mà người kiểm đã dùng để vượt rào. Không cái nào do Sổ người dựng từ sổ."""
    that = s.anh
    ql = dict(nguoi=s.ql, cap="quan_ly", bo_nao=s.bo_nao, cua="web", tai_may=False, phien=s.phien_ql)
    return {
        "dựng tay, đúng mã Chủ kèm cấp chu, mọi ô y như ngữ cảnh thật": dataclasses.replace(that, dau=None),
        "dựng tay, mã Chủ kèm cấp chu, phiên tự bịa": NguCanhNguoi(
            nguoi=s.chu, cap="chu", bo_nao=s.bo_nao, cua="web", tai_may=True, phien=ma("phien", 4242)),
        "dựng tay, mã một Quản lý thật kèm đúng cấp và đúng phiên": NguCanhNguoi(**ql),
        "dựng tay, mã Quản lý thật, dấu chép từ ngữ cảnh của Chủ": NguCanhNguoi(**ql, dau=that.dau),
        "dựng tay, mã Chủ, dấu bịa đúng dạng": dataclasses.replace(that, dau="a" * 64),
        "ngữ cảnh thật bị sửa ô bo_nao sau khi đóng dấu": dataclasses.replace(that, bo_nao=s.hai),
        "ngữ cảnh thật bị sửa ô tai_may sau khi đóng dấu": dataclasses.replace(that, tai_may=False),
        "ngữ cảnh thật bị sửa ô phien sau khi đóng dấu": dataclasses.replace(that, phien=ma("phien", 4243)),
        "ngữ cảnh thật bị sửa ô nguoi sau khi đóng dấu": dataclasses.replace(that, nguoi=s.ql),
    }


def _tang(s) -> dict:
    """Từng tầng nhận `NguCanhNguoi`, mỗi tầng một lời gọi với các tham số khác đều hợp lệ."""
    from loi.kho import cau_hinh, doi_khuon, kho_khoa, mo, rac
    from loi.nguoi.xem import ThuXem

    so, noi, xem, vet = s.so, s.noi, s.xem, s.vet_bn
    thu = ThuXem(loai="chat", bo_nao=s.bo_nao, cua_ai=s.ql)
    return {
        "mo.can_nguoi": lambda nc: mo.can_nguoi(nc),
        "mo.mo_kho": lambda nc: mo.mo_kho(noi, nc, "bo_nao", s.bo_nao),
        "mo.mo_he_thong": lambda nc: mo.mo_he_thong(noi, nc),
        "mo.mo_so_bo_nao": lambda nc: mo.mo_so_bo_nao(noi, nc, s.bo_nao),
        "mo.mo_rieng": lambda nc: mo.mo_rieng(noi, nc, nc.nguoi, tao=True),
        "rac.bo_vao_rac": lambda nc: rac.bo_vao_rac(noi, nc, ma=ma("rac", 1), loai="hoi_thoai",
                                                    cho_cu=ma("hoi_thoai", 1), nguoi_tao=nc.nguoi, luc=T0),
        "rac.lay_lai": lambda nc: rac.lay_lai(noi, nc, ma("rac", 1), T0),
        "rac.liet_ke_rac": lambda nc: rac.liet_ke_rac(noi, nc),
        "rac.don_rac": lambda nc: rac.don_rac(noi, nc, so._so_vet, T0),
        "kho_khoa.mo_kho_khoa": lambda nc: kho_khoa.mo_kho_khoa(noi, nc, tao=True),
        "kho_khoa.tao_chia": lambda nc: kho_khoa.tao_chia(noi, nc),
        "doi_khuon.khoi_phuc_truoc_doi": lambda nc: doi_khuon.khoi_phuc_truoc_doi(noi, nc, noi.he_thong, 2),
        "cau_hinh.ghi_cau_hinh, từ lần hai": lambda nc: cau_hinh.ghi_cau_hinh(s.ch, {"muc": "lan_sau"}, nguoi=nc),
        "SoVetThat.vi_sao": lambda nc: vet.vi_sao(nc, ma("viec", 1)),
        "SoVetThat.xoa_chu": lambda nc: vet.xoa_chu(nc, ma("vet", 1), T0, "chu_xoa"),
        "SoVetThat.rut_gon": lambda nc: vet.rut_gon(nc, T0),
        "QuyenXem.mo_xem": lambda nc: xem.mo_xem(nc, thu, T0),
        "QuyenXem.dat_cho_chu_xem": lambda nc: xem.dat_cho_chu_xem(nc, "hop_thu_cua_bai", True, T0),
        "SoNguoiThat.moi": lambda nc: so.moi(nc, "Người mới của bài", s.bo_nao, "thanh_vien", T0),
        "SoNguoiThat.dat_cap": lambda nc: so.dat_cap(nc, s.ql, s.bo_nao, "thanh_vien", T0),
        "SoNguoiThat.them_cua_vao": lambda nc: so.them_cua_vao(nc, s.chu, "khoa_ai", "khoa-moi-cua-bai", T0),
        "SoNguoiThat.cho_nhom_zalo": lambda nc: so.cho_nhom_zalo(nc, "nhom-cua-bai", s.bo_nao, T0),
        "SoNguoiThat.khoa_nguoi": lambda nc: so.khoa_nguoi(nc, s.ql, T0),
        "SoNguoiThat.thu_hoi_cua_vao": lambda nc: so.thu_hoi_cua_vao(nc, ma("cua_vao", 1), T0),
        "SoNguoiThat.tao_bo_nao": lambda nc: so.tao_bo_nao(nc, "Bộ não ba", T0),
        "SoNguoiThat.dat_bo_nao_mac_dinh": lambda nc: so.dat_bo_nao_mac_dinh(nc, s.hai, T0),
        "SoNguoiThat.theo_bo_nao": lambda nc: so.theo_bo_nao(nc, s.hai, T0),
    }


def _chup(s):
    """Mọi dòng của mọi bảng ở kho hệ thống và sổ bộ não một, byte của tệp cấu hình, và tên mọi tệp dưới gốc dữ liệu."""
    def het(nd):
        bang = [b for (b,) in nd.execute("SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name")]
        return {b: nd.execute(f"SELECT * FROM {b} ORDER BY 1").fetchall() for b in bang}

    tep = sorted(p.relative_to(s.goc).as_posix() for p in s.goc.rglob("*") if not p.name.endswith(("-wal", "-shm")))
    return het(s.so._kho.nd), het(s.vet_bn._kho.nd), s.ch.read_bytes(), tep


@bai("T1.1", **NHAN)
@pytest.mark.parametrize("kho", ["that", "thu"])
def test_ngu_canh_dung_tay_bi_tu_choi_o_tung_tang_vi_thieu_dau(kho, tao_so, tmp_path):
    """Kho thật lẫn kho thử. Trên kho thử cổng một ngăn mở cho Chủ ngồi tại máy, nên ở đó chỉ còn dấu niêm chặn."""
    s = _canh(tao_so(thu=kho == "thu"), tmp_path)
    tang, vuot, truoc = _tang(s), _vuot_rao(s), _chup(s)
    assert len(tang) == 27 and len(vuot) == 9
    for ten, goi in tang.items():
        for cach, nc in vuot.items():
            with pytest.raises(TuChoi, match="dấu niêm"):
                goi(nc)
            assert _chup(s) == truoc, (ten, cach)
    # Đối chứng: cùng đúng các lời gọi đó với ngữ cảnh Sổ người dựng từ sổ thì không tầng nào kêu về dấu, và các
    # tầng Chủ làm được thì chạy tới cùng. Vậy thứ chặn ở trên là dấu, không phải tham số sai của bài
    duoc = set()
    for ten, goi in tang.items():
        try:
            kq = goi(s.anh)
        except Exception as e:  # noqa: BLE001  từ chối vì lý do khác (cổng một ngăn, chưa có kho) không phải việc ở đây
            assert "dấu niêm" not in str(e), ten
        else:
            duoc.add(ten)
            if callable(getattr(kq, "dong", None)):
                kq.dong()
    assert duoc >= {"mo.can_nguoi", "mo.mo_kho", "mo.mo_he_thong", "mo.mo_so_bo_nao", "mo.mo_rieng",
                    "rac.liet_ke_rac", "cau_hinh.ghi_cau_hinh, từ lần hai", "SoVetThat.rut_gon",
                    "QuyenXem.dat_cho_chu_xem", "SoNguoiThat.tao_bo_nao", "SoNguoiThat.dat_bo_nao_mac_dinh",
                    "SoNguoiThat.theo_bo_nao", "SoNguoiThat.them_cua_vao"}, sorted(duoc)


@bai("T1.1", **NHAN)
def test_theo_bo_nao_khong_rua_ngu_canh_dung_tay_thanh_ngu_canh_co_dau(thu, tmp_path):
    """Điểm C1: `theo_bo_nao` đóng dấu ngữ cảnh trả ra, nên nếu nó nhận ngữ cảnh dựng tay thì thành chỗ xin dấu thật.
    Kho thử, Chủ ngồi tại máy: cổng một ngăn không chặn ai ở đây, chỉ còn dấu niêm."""
    s = _canh(thu, tmp_path)
    so = s.so
    nc_ql = so.nhan_dien("web", tai_may("ql-web"), T0)
    so._dat_vai(s.ql, s.hai, "thanh_vien", T0)
    mac_dinh = so._kho.nd.execute("SELECT nguoi, bo_nao, luc FROM bo_nao_mac_dinh ORDER BY 1").fetchall()
    gia = {"mã Chủ kèm cấp chu": dataclasses.replace(s.anh, dau=None),
           "mã Quản lý thật kèm đúng cấp": dataclasses.replace(nc_ql, dau=None),
           "Quản lý thật tự nâng cấp chu, giữ dấu cũ": dataclasses.replace(nc_ql, cap="chu"),
           "Quản lý thật đổi sang mã Chủ, giữ dấu cũ": dataclasses.replace(nc_ql, nguoi=s.chu, cap="chu")}
    for cach, nc in gia.items():
        for bo_nao in (s.bo_nao, s.hai):
            tra = []
            with pytest.raises(TuChoi, match="dấu niêm"):
                tra.append(so.theo_bo_nao(nc, bo_nao, T0))
            assert tra == [], cach  # không ngữ cảnh nào được trả lại
            with pytest.raises(TuChoi, match="dấu niêm"):
                so.dat_bo_nao_mac_dinh(nc, bo_nao, T0)
    assert so._kho.nd.execute("SELECT nguoi, bo_nao, luc FROM bo_nao_mac_dinh ORDER BY 1").fetchall() == mac_dinh
    # đối chứng: ngữ cảnh thật thì qua, và ngữ cảnh trả ra mang dấu thật của đúng các ô mới
    sang = so.theo_bo_nao(nc_ql, s.hai, T0)
    assert kiem_dau(sang).cap == "thanh_vien" and sang.bo_nao == s.hai and sang.nguoi == s.ql
    assert kiem_dau(so.theo_bo_nao(s.anh, s.hai, T0)).cap == "chu"
    so.dat_bo_nao_mac_dinh(nc_ql, s.hai, T0 + 1)
    assert so.bo_nao_mac_dinh(s.ql) == s.hai


@bai("T1.1", **NHAN)
def test_kho_khoa_tren_mot_kho_dung_tay_cung_kiem_dau(that):
    """Kho khoá xét lại người ở mỗi lần gọi bằng `can_nguoi`: một `Kho` dựng tay mang ngữ cảnh không dấu không qua."""
    from loi.kho import mo
    from loi.kho.kho_khoa import KhoKhoa

    nd = sqlite3.connect(":memory:")
    try:
        for nc in (dataclasses.replace(that.anh, dau=None), dataclasses.replace(that.anh, tai_may=False)):
            kho = mo.Kho(loai="khoa", cua="khoa", duong=that.noi.khoa, ma_nguoi=nc.nguoi, nd=nd, cap=nc.cap)
            with pytest.raises(TuChoi, match="dấu niêm"):
                KhoKhoa(kho, that.noi).mo(ma("khoa", 1))
            with pytest.raises(TuChoi, match="dấu niêm"):
                KhoKhoa(kho, that.noi).cat(ma=ma("khoa", 1), luc=T0, ket_noi="ket_noi_cua_bai", gia_tri="gia-tri-bia")
    finally:
        nd.close()


# ---------- bốn bài quét, trên mọi thư mục sản phẩm ----------


def _tep_san_pham():
    """Mọi tệp `.py` của sản phẩm, như bài quét của lát 1.7: mọi thư mục ở gốc kho trừ bài, lệnh, bản gốc, phiếu."""
    for tep in sorted(GOC.rglob("*.py")):
        phan = tep.relative_to(GOC).parts
        if phan[0] not in NGOAI_SAN_PHAM and not phan[0].startswith("."):
            yield "/".join(phan), tep.read_text(encoding="utf-8")


def _cac_ham(cay):
    """(tên đầy đủ, nút) của mọi hàm cấp module và mọi hàm của lớp cấp module."""
    for nut in cay.body:
        if isinstance(nut, (ast.FunctionDef, ast.AsyncFunctionDef)):
            yield nut.name, nut
        elif isinstance(nut, ast.ClassDef):
            for con in nut.body:
                if isinstance(con, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    yield f"{nut.name}.{con.name}", con


def _ten_duoc_goi(nut) -> set:
    return {n.func.id if isinstance(n.func, ast.Name) else n.func.attr for n in ast.walk(nut)
            if isinstance(n, ast.Call) and isinstance(n.func, (ast.Name, ast.Attribute))}


QUA_MO = {"can_nguoi", "mo_kho", "mo_he_thong", "mo_so_bo_nao", "mo_rieng"}  # hàm của `mo.py`, bài dưới giữ là có kiểm
TEN_LA_MA = {"loi/kho/noi.py::NoiDuLieu.so_rieng"}  # tham số `nguoi` ở đây là mã người, không phải ngữ cảnh


def _co_kiem(ham: dict, hat: set) -> set:
    """Tên các hàm của MỘT tệp có gọi phép kiểm dấu, thẳng hay qua hàm khác của chính tệp đó."""
    kin = set()
    while True:
        them = {t for t, nut in ham.items() if t not in kin
                and _ten_duoc_goi(nut) & (hat | {k.split(".")[-1] for k in kin})}
        if not them:
            return kin
        kin |= them


def _nhan_ngu_canh(ten: str, nut, duong: str) -> bool:
    """Hàm công khai nhận `NguCanhNguoi`: có tham số ghi kiểu đó; hoặc thân hàm xét `type(x) is NguCanhNguoi`; hoặc
    là hàm của tầng kho có tham số tên `nguoi`."""
    if ten.split(".")[-1].startswith("_"):
        return False
    than = [c for c in nut.body if not (isinstance(c, ast.Expr) and isinstance(c.value, ast.Constant))]
    if not than:  # chỉ có lời ghi và dấu ba chấm: dòng khai giao diện của hợp đồng (Protocol), không có code để chạy
        return False
    ts =nut.args.posonlyargs + nut.args.args + nut.args.kwonlyargs
    if any(t.annotation is not None and "NguCanhNguoi" in ast.unparse(t.annotation) for t in ts):
        return True
    if any(isinstance(n, ast.Compare) and any(isinstance(c, ast.Name) and c.id == "NguCanhNguoi" for c in n.comparators)
           for n in ast.walk(nut)):
        return True
    return duong.startswith("loi/kho/") and "nguoi" in {t.arg for t in ts} and f"{duong}::{ten}" not in TEN_LA_MA


def quet_thieu_kiem_dau(duong: str, nguon: str) -> tuple[list, list]:
    """(hàm công khai nhận ngữ cảnh mà không gọi phép kiểm dấu, mọi hàm công khai nhận ngữ cảnh) của một tệp."""
    ham = dict(_cac_ham(ast.parse(nguon)))
    kin = _co_kiem(ham, {"kiem_dau"} | (QUA_MO if duong != "loi/kho/mo.py" else set()))
    nhan = [t for t, nut in ham.items() if _nhan_ngu_canh(t, nut, duong)]
    return [f"{duong}::{t}" for t in nhan if t not in kin], [f"{duong}::{t}" for t in nhan]


@pytest.mark.cham  # phiên 1.11c: bài chậm, chỉ chạy ở tầng cuối lát để tầng ghi còn chỗ
@bai("T1.1", **NHAN)
def test_quet_ham_cong_khai_nhan_ngu_canh_ma_khong_kiem_dau():
    thieu, thay, gia = [], [], []
    for duong, nguon in _tep_san_pham():
        if duong.startswith(CAY_GIA):
            gia.append((duong, nguon))
        elif duong != TEP_DINH_NGHIA:
            a, b = quet_thieu_kiem_dau(duong, nguon)
            thieu, thay = thieu + a, thay + b
    assert thieu == []
    # Cây bản giả đứng ngoài luật này, đúng chữ bản gốc: bản giả không cầm hàm đóng dấu, ngữ cảnh của nó được trống
    # dấu "và chỉ dùng được với bản giả", nên hàm của bản giả không kiểm dấu được. Đổi lại, cây đó không được chạm
    # kho thật nào: không nhập tầng kho, Sổ vết thật, Sổ người thật, hay SQLite
    assert len(gia) >= 10
    for duong, nguon in gia:
        nhap = [n.module or "" if isinstance(n, ast.ImportFrom) else a.name for n in ast.walk(ast.parse(nguon))
                if isinstance(n, (ast.Import, ast.ImportFrom)) for a in n.names]
        assert not [m for m in nhap if m.split(".")[0] == "sqlite3"
                    or m.startswith(("loi.kho", "loi.vet", "loi.nguoi"))], duong
    # dòng khai giao diện (thân chỉ có lời ghi và dấu ba chấm) không tính; hàm có thân thật thì tính
    assert quet_thieu_kiem_dau("loi/moi/y.py", "class GD:\n    def f(self, nguoi: NguCanhNguoi):\n        ...\n") == ([], [])
    assert quet_thieu_kiem_dau("loi/moi/y.py", "class GD:\n    def f(self, nguoi: NguCanhNguoi):\n        return 1\n")[0]
    # bài quét phải thấy đủ các hàm bản gốc kê tên (NKT mục 2), không thì nó xanh vì không nhìn thấy gì
    mong = {"loi/kho/mo.py": ("can_nguoi", "mo_kho", "mo_he_thong", "mo_so_bo_nao", "mo_rieng"),
            "loi/kho/rac.py": ("bo_vao_rac", "lay_lai", "liet_ke_rac", "don_rac"),
            "loi/kho/kho_khoa.py": ("mo_kho_khoa", "tao_chia"), "loi/kho/doi_khuon.py": ("khoi_phuc_truoc_doi",),
            "loi/kho/cau_hinh.py": ("ghi_cau_hinh",),
            "loi/vet/so.py": ("SoVetThat.vi_sao", "SoVetThat.xoa_chu", "SoVetThat.rut_gon"),
            "loi/nguoi/xem.py": ("QuyenXem.mo_xem", "QuyenXem.dat_cho_chu_xem"),
            "loi/nguoi/so.py": tuple(f"SoNguoiThat.{t}" for t in (
                "moi", "dat_cap", "them_cua_vao", "cho_nhom_zalo", "khoa_nguoi", "thu_hoi_cua_vao", "tao_bo_nao",
                "dat_bo_nao_mac_dinh", "theo_bo_nao"))}
    assert {f"{d}::{t}" for d, cac in mong.items() for t in cac} <= set(thay), sorted(thay)
    # các hàm của `mo.py` mà tệp khác được coi là phép kiểm: chính chúng phải dẫn tới `kiem_dau`, không nhờ tên
    mo_py = dict(_cac_ham(ast.parse((GOC / "loi" / "kho" / "mo.py").read_text(encoding="utf-8"))))
    assert QUA_MO <= _co_kiem(mo_py, {"kiem_dau"}) and "kiem_dau" in _ten_duoc_goi(mo_py["can_nguoi"])
    # `mo_phien` nhận MÃ người, không nhận ngữ cảnh (điều phối quyết): nó không nằm trong các hàm phải kiểm dấu
    assert not [t for t in thay if t.endswith(".mo_phien")]
    # bài quét bắt được hàm thiếu kiểm, kể cả khi hàm chỉ ghi kiểu ở tham số hay chỉ xét kiểu trong thân
    mau = ("from loi.hop_dong.m1_nguoi import NguCanhNguoi, kiem_dau\n"
           "def ghi_kieu(nguoi: NguCanhNguoi):\n    return nguoi.cap\n"
           "def xet_kieu(nguoi):\n    if type(nguoi) is not NguCanhNguoi:\n        raise ValueError\n    return nguoi.cap\n"
           "def _trong(nguoi):\n    return kiem_dau(nguoi)\n"
           "def qua_ham_trong(nguoi: NguCanhNguoi | None = None):\n    return _trong(nguoi).cap\n"
           "class Lop:\n    def cua_lop(self, nguoi_bam: NguCanhNguoi):\n        return nguoi_bam.cap\n")
    assert quet_thieu_kiem_dau("loi/moi/x.py", mau)[0] == [
        "loi/moi/x.py::ghi_kieu", "loi/moi/x.py::xet_kieu", "loi/moi/x.py::Lop.cua_lop"]
    assert quet_thieu_kiem_dau("loi/kho/moi.py", "def xoa_het(noi, nguoi):\n    return nguoi.cap\n")[0] == [
        "loi/kho/moi.py::xoa_het"]


@bai("T1.1", **NHAN)
def test_quet_chi_so_nguoi_goi_ham_dong_dau():
    """Ngoài `loi\\nguoi\\so.py` và chính tệp định nghĩa, không tệp sản phẩm nào nhắc tới tên hàm đóng dấu, dù là
    gọi, nhập, hay viết tên nó trong một chuỗi."""
    nhac = sorted(duong for duong, nguon in _tep_san_pham() if "dong_dau" in nguon)
    assert nhac == [TEP_DINH_NGHIA, TEP_SO_NGUOI]
    # trong Sổ người: chỉ ở các chỗ dựng ngữ cảnh từ sổ (nhan_dien hai chỗ, theo_bo_nao, đường dựng Chủ đầu tiên)
    cay = ast.parse((GOC / TEP_SO_NGUOI).read_text(encoding="utf-8"))
    cho_goi = sorted(t for t, nut in _cac_ham(cay) for n in ast.walk(nut)
                     if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "dong_dau")
    assert cho_goi == ["SoNguoiThat.nhan_dien", "SoNguoiThat.nhan_dien", "SoNguoiThat.theo_bo_nao",
                       "dung_chu_dau_tien"]
    # `theo_bo_nao` kiểm dấu ngữ cảnh nhận vào TRƯỚC khi đóng dấu ngữ cảnh trả ra
    than = ast.unparse(dict(_cac_ham(cay))["SoNguoiThat.theo_bo_nao"])
    assert 0 < than.index("kiem_dau(") < than.index("dong_dau(")


@pytest.mark.cham  # phiên 1.11c: bài chậm, chỉ chạy ở tầng cuối lát để tầng ghi còn chỗ
@bai("T1.1", **NHAN)
def test_quet_tep_san_pham_khong_nhap_kiem_thu():
    def nhap(nguon: str) -> list:
        thay = []
        for n in ast.walk(ast.parse(nguon)):
            if isinstance(n, ast.Import):
                thay += [a.name for a in n.names]
            elif isinstance(n, ast.ImportFrom):
                thay.append(n.module or "")
            elif (isinstance(n, ast.Call) and isinstance(n.func, (ast.Name, ast.Attribute)) and n.args
                  and (n.func.id if isinstance(n.func, ast.Name) else n.func.attr) in ("import_module", "__import__")
                  and isinstance(n.args[0], ast.Constant)):
                thay.append(str(n.args[0].value))
        return [m for m in thay if m.split(".")[0] in ("kiem_thu", "conftest")]

    assert [(d, nhap(nguon)) for d, nguon in _tep_san_pham() if nhap(nguon)] == []
    assert nhap("import kiem_thu.conftest\n") and nhap("from kiem_thu.conftest import niem\n")
    assert nhap("import importlib\nimportlib.import_module('kiem_thu.conftest')\n")
    assert len(list(_tep_san_pham())) > 30  # bài có nhìn thấy cây sản phẩm


@pytest.mark.cham  # phiên 1.11c: bài chậm, chỉ chạy ở tầng cuối lát để tầng ghi còn chỗ
@bai("T1.1", **NHAN)
def test_quet_chua_tep_nao_goi_mo_phien():
    """`mo_phien` được gọi lúc chưa có ngữ cảnh nào, nên nó không kiểm dấu được: xác thực là việc của tầng đăng nhập
    (lát 1.11). Ngoài chỗ định nghĩa, chỉ tệp dưới `loi\\nguoi\\dang_nhap\\` và `loi\\may_chu\\` được gọi; hôm nay
    hai thư mục đó chưa có (lát 1.10, 1.11), tức là không tệp sản phẩm nào gọi."""
    duoc = ("loi/nguoi/dang_nhap/", "loi/may_chu/")
    goi = {d: "mo_phien" in _ten_duoc_goi(ast.parse(nguon)) for d, nguon in _tep_san_pham()}
    assert [d for d, co in goi.items() if co and not d.startswith(duoc)] == []
    dinh_nghia = [d for d, nguon in _tep_san_pham() if "def mo_phien(" in nguon]
    assert dinh_nghia == [TEP_SO_NGUOI]
    ham = dict(_cac_ham(ast.parse((GOC / TEP_SO_NGUOI).read_text(encoding="utf-8"))))["LoiDangNhap.mo_phien"]
    assert [t.arg for t in ham.args.args] == ["self", "nguoi", "dau_hieu", "thiet_bi", "luc"]
    assert all(t.annotation is None or "NguCanhNguoi" not in ast.unparse(t.annotation) for t in ham.args.args)


@pytest.mark.cham  # phiên 1.11c: bài chậm, chỉ chạy ở tầng cuối lát để tầng ghi còn chỗ
@bai("T1.1", **NHAN)
def test_quet_ham_hep_cua_loi_dang_nhap_chi_duoc_goi_duoi_tang_dang_nhap_va_loi_khoi_dong():
    """Phiên nối 1.9i: các hàm hẹp của lối đăng nhập (băm mật khẩu, bí mật hai lớp, mã dự phòng, sổ khoá tạm, đường
    dẫn cấp lại, hạn và thu hồi phiên, dòng vết đăng nhập) không xác thực ai, như `mo_phien`: ngoài chỗ định nghĩa,
    chỉ tệp dưới `loi\\nguoi\\dang_nhap\\` và `loi\\may_chu\\` được gọi. Tên hàm lấy từ chính lớp, hàm mới là tự vào."""
    import inspect

    from loi.nguoi.so import LoiDangNhap

    ten = {t for t, h in vars(LoiDangNhap).items() if inspect.isfunction(h) and not t.startswith("_")}
    assert len(ten) >= 15 and {"mo_phien", "so_mat_khau", "dat_mat_khau", "thu_hoi_phien", "ghi_dang_nhap"} <= ten
    duoc, sai, da_quet = ("loi/nguoi/dang_nhap/", "loi/may_chu/"), [], 0
    for d, nguon in _tep_san_pham():
        da_quet += 1
        goi = ten & _ten_duoc_goi(ast.parse(nguon))
        if goi and not d.startswith(duoc):
            sai.append((d, sorted(goi)))
        if d != TEP_SO_NGUOI:
            assert not [t for t in ten if f"def {t}(" in nguon and "LoiDangNhap" in nguon], d
    assert sai == [] and da_quet > 30
    # đồ bên trong (sổ kín theo danh tính, máy mã hoá, hàm mã hoá và giải mã) chỉ `so.py` nhắc tới
    kin = ("_SO_CUA_LOI", "_KHOA_CUA_LOI", "_may_ma_dang_nhap", "_ma_hoa_dang_nhap", "_giai_ma_dang_nhap")
    so_py = (GOC / TEP_SO_NGUOI).read_text(encoding="utf-8")
    assert all(k in so_py for k in kin)
    assert [(d, k) for d, nguon in _tep_san_pham() if d != TEP_SO_NGUOI for k in kin if k in nguon] == []
    # phép dò bắt được thứ nó nói là bắt
    assert ten & _ten_duoc_goi(ast.parse("ok = dang_nhap.so_mat_khau(nguoi, ham)\n")) == {"so_mat_khau"}
    cac = dict(_cac_ham(ast.parse((GOC / TEP_SO_NGUOI).read_text(encoding="utf-8"))))
    for t in ten:  # không hàm nào nhận ngữ cảnh người: chúng chạy lúc chưa có ngữ cảnh nào
        ham = cac[f"LoiDangNhap.{t}"]
        assert all(a.annotation is None or "NguCanhNguoi" not in ast.unparse(a.annotation) for a in ham.args.args), t
