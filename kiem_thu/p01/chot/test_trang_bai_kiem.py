"""Lát 1.15, trang bài kiểm (câu 82, 100; P4, C7.6): một trang cho thấy bài nào xanh, bài nào đỏ, chạy lúc nào, mất
bao lâu. Trang đọc kết quả lần chạy `uv run dung\\kiem.py lat <lát>` gần nhất, do lệnh kiểm ghi ra một tệp; không
model nào chấm, không ai gõ tay kết quả. Chỉ Chủ xem. Bài đỏ đứng trước."""

import json
import re
import subprocess
from pathlib import Path

import pytest

from dung import kiem
from dung.phu import bai

from .conftest import MK_HAI, Khach, bat_cong_tac, chu_tai_may, dat_tep_ket_qua, moi

NHAN = dict(lat="1.15", ma=[], cau=[82, 100], nguyen_ly=["P4", "C7.6"])
KHO = Path(__file__).resolve().parents[3]
TRANG = KHO / "web" / "trang" / "bai-kiem"
MAU = {"lat": "1.15", "dat": False, "luc": 1_800_000_000_000, "tong_giay": 12.5, "tran": 600,
       "dem": {"xanh": 1, "do": 1, "bo_qua": 1},
       "cho_do": ["bảng phủ: câu 40: bài T1.30 chưa có"],
       "bai": [{"ten": "kiem_thu/p01/a/test_a.py::test_hong", "kq": "do", "giay": 0.5},
               {"ten": "kiem_thu/p01/a/test_a.py::test_bo", "kq": "bo_qua", "giay": 0.0},
               {"ten": "kiem_thu/p01/a/test_a.py::test_duoc", "kq": "xanh", "giay": 2.25}]}


@bai("T1.38", **NHAN)
def test_lenh_kiem_ghi_ket_qua_lan_chay_lat_ra_tep_bai_do_dung_truoc(tmp_path):
    gio = {"kiem_thu/p01/a/test_a.py::test_duoc": 2.25, "kiem_thu/p01/a/test_a.py::test_hong": 0.5,
           "kiem_thu/p01/a/test_a.py::test_bo": 0.0, "kiem_thu/p01/b/test_b.py::test_treo (đang chạy khi hết giờ)": 9.0}
    kq_bai = {"kiem_thu/p01/a/test_a.py::test_duoc": "xanh", "kiem_thu/p01/a/test_a.py::test_hong": "do",
              "kiem_thu/p01/a/test_a.py::test_bo": "bo_qua"}
    kq = kiem.KetQua("lat", False, 1, 12.5, 600, gio, [], "", kq_bai=kq_bai)
    tep = tmp_path / "thu" / "kiem" / "nhat-ky" / "ket-qua-lat.json"
    assert kiem.ghi_ket_qua_lat(kq, "1.15", False, 1_800_000_000_000, ["bảng phủ: câu 40: bài T1.30 chưa có"], tep) is True
    d = json.loads(tep.read_text(encoding="utf-8"))
    assert (d["lat"], d["dat"], d["luc"], d["tong_giay"], d["tran"]) == ("1.15", False, 1_800_000_000_000, 12.5, 600)
    assert d["cho_do"] == ["bảng phủ: câu 40: bài T1.30 chưa có"]
    assert [b["kq"] for b in d["bai"]] == ["do", "do", "bo_qua", "xanh"], "bài đỏ đứng trước, rồi bỏ qua, rồi xanh"
    assert d["bai"][0]["ten"].endswith("(đang chạy khi hết giờ)") and d["bai"][0]["giay"] == 9.0  # đỏ, chậm nhất trước
    assert d["dem"] == {"xanh": 1, "do": 2, "bo_qua": 1}
    assert set(d["bai"][0]) == {"ten", "kq", "giay"}
    # ghi đè lần trước bằng một lần ghi trọn; không ghi được thì trả sai chứ không làm hỏng lệnh kiểm
    kq2 = kiem.KetQua("lat", True, 0, 1.0, 600, {"x::y": 1.0}, [], "", kq_bai={"x::y": "xanh"})
    assert kiem.ghi_ket_qua_lat(kq2, "1.15", True, 1_800_000_000_001, [], tep) is True
    assert json.loads(tep.read_text(encoding="utf-8"))["dem"] == {"xanh": 1, "do": 0, "bo_qua": 0}
    assert [p.name for p in tep.parent.iterdir()] == ["ket-qua-lat.json"]
    (tmp_path / "tep-chan").write_text("x", encoding="utf-8")
    assert kiem.ghi_ket_qua_lat(kq2, "1.15", True, 1, [], tmp_path / "tep-chan" / "con" / "a.json") is False
    # chỗ ghi thật nằm trong thư mục nhật ký mà git bỏ qua: chạy tầng lat không làm bẩn kho
    that = kiem.TEP_KET_QUA.relative_to(KHO).as_posix()
    bo_qua = subprocess.run(["git", "check-ignore", "-q", that], cwd=KHO, capture_output=True)
    assert bo_qua.returncode == 0, f"{that} phải nằm trong chỗ git bỏ qua"


@pytest.mark.cham  # mở một lượt pytest con
@bai("T1.38", **NHAN)
def test_lenh_kiem_doc_duoc_bai_nao_xanh_do_bo_qua_tu_mot_luot_chay_that(tmp_path):
    bo = tmp_path / "bai"
    bo.mkdir()
    (bo / "test_ba_bai.py").write_text(
        "import pytest\n\n\ndef test_duoc():\n    assert 1 + 1 == 2\n\n\ndef test_hong():\n    assert 1 + 1 == 3\n\n\n"
        "@pytest.mark.skip(reason='bài gài')\ndef test_bo():\n    pass\n\n\n@pytest.fixture\ndef don_hong():\n    yield\n"
        "    raise RuntimeError('dọn hỏng do bài gài')\n\n\ndef test_don_hong(don_hong):\n    pass\n", encoding="utf-8")
    kq = kiem.chay_pytest("lat", duong_bai=bo, tran=60)
    assert kq.dat is False
    theo_ten = {n.split("::")[-1]: k for n, k in kq.kq_bai.items()}
    assert theo_ten == {"test_duoc": "xanh", "test_hong": "do", "test_bo": "bo_qua", "test_don_hong": "do"}
    assert set(kq.kq_bai) == set(kq.gio_bai)


def _trang_tinh() -> tuple[str, str, str]:
    return tuple((TRANG / t).read_text(encoding="utf-8") for t in ("index.html", "bai-kiem.js", "bai-kiem.css"))


@bai("T1.38", **NHAN)
def test_trang_bai_kiem_la_trang_ky_thuat_theo_bang_bien_chung_bai_do_truoc():
    html, js, css = _trang_tinh()
    assert "cho_ky_thuat" in "\n".join(html.splitlines()[:5]), "trang cho người làm phần mềm: khai ở năm dòng đầu"
    assert 'lang="vi"' in html and 'name="viewport"' in html
    assert 'href="/mau.css"' in html and 'href="/trang/dang-nhap/trang.css"' in html
    assert '<script type="module" src="/trang/bai-kiem/bai-kiem.js"></script>' in html
    assert "<script>" not in html and "style=" not in html
    nhac = re.findall(r'(?:href|src)="([^"#]+)"', html)
    assert nhac and all(n.startswith("/") and not n.startswith("//") for n in nhac), nhac
    assert not re.search(r"#[0-9a-fA-F]{3,8}\b|rgba?\(", css) and "@media (max-width: 600px)" in css
    assert not re.search(r"\b\d+px\b", re.sub(r"@media[^{]*\{", "", css).replace("1px solid", "")), "cỡ, khoảng cách lấy từ biến"
    assert "innerHTML" not in js and not re.search(r"https?://", js) and "/bai-kiem/ket-qua" in js
    # bốn điều trang phải cho thấy: xanh hay đỏ, chạy lúc nào, mất bao lâu, và trạng thái trống, không được xem
    for ma in ("bk-luc", "bk-lau", "bk-dem", "bk-ds", "bk-trong", "khong-xem", "bk-cho-do"):
        assert f'id="{ma}"' in html, ma
    assert "Chỉ Chủ" in html and "uv run dung\\kiem.py lat" in html
    assert "Chưa có lần chạy nào" in html
    for chu in ("Đỏ", "Xanh", "Bỏ qua"):
        assert chu in js
    assert "\u2014" not in html + js + css and "\u2013" not in html + js + css


@pytest.mark.cham  # dựng cả máy chủ có đăng nhập: chạy ở tầng lat
@bai("T1.38", **NHAN)
def test_chi_chu_xem_duoc_ket_qua_bai_kiem_trang_la_tep_tinh_o_hai_cong(tk, tmp_path):
    tep = tmp_path / "ket-qua-lat.json"
    dat_tep_ket_qua(tk, tep)
    nha = chu_tai_may(tk)
    # chưa chạy lần nào: trang nói rõ là chưa có, không báo lỗi
    tl = nha.goi("GET", "/bai-kiem/ket-qua")
    assert tl.status_code == 200 and tl.json() == {"co": False} and tl.headers["cache-control"] == "no-store"
    tep.write_text(json.dumps(MAU, ensure_ascii=False), encoding="utf-8")
    tl = nha.goi("GET", "/bai-kiem/ket-qua")
    assert tl.status_code == 200 and tl.json() == {"co": True, **MAU}
    # tệp hỏng hay sai khuôn: coi như chưa có, không lộ nội dung tệp, không hỏng máy chủ
    for hong in ("{khong phai json", json.dumps([1, 2]), json.dumps({"lat": "1.15"}), json.dumps({**MAU, "bai": "x"})):
        tep.write_text(hong, encoding="utf-8")
        assert nha.goi("GET", "/bai-kiem/ket-qua").json() == {"co": False}, hong
    # ô lạ trong tệp không được đưa ra trang; bài sai khuôn bị bỏ
    tep.write_text(json.dumps({**MAU, "bi_mat": "khong-dua-ra", "bai": [*MAU["bai"], {"ten": 5}, "x"]}), encoding="utf-8")
    assert nha.goi("GET", "/bai-kiem/ket-qua").json() == {"co": True, **MAU}
    # chỉ Chủ: người chưa vào, Thành viên, Quản lý đều bị từ chối
    tl = Khach(tk).goi("GET", "/bai-kiem/ket-qua")
    assert tl.status_code == 403 and "test_hong" not in tl.text
    bat_cong_tac(nha)
    for ten, cap in (("Chị Nhi", "thanh_vien"), ("Anh Cường", "quan_ly")):
        _, kh = moi(tk, nha, ten, cap, MK_HAI)
        tl = kh.goi("GET", "/bai-kiem/ket-qua")
        assert tl.status_code == 403 and "test_hong" not in tl.text
    # trang là tệp tĩnh ở cả hai cổng, không mang dữ liệu; mọi tệp nó nạp đều có
    for cong in ("ngoai", "tai_may"):
        kh = Khach(tk, cong)
        tl = kh.goi("GET", "/bai-kiem")
        assert tl.status_code == 200 and tl.text == (TRANG / "index.html").read_text(encoding="utf-8")
        assert "test_hong" not in tl.text
        for n in re.findall(r'(?:href|src)="([^"#]+)"', tl.text):
            assert kh.goi("GET", n).status_code == 200, n
