"""Các điều rút từ bài thi 26/12/2026: gửi đi sau khi đọc chữ người ngoài, tệp đổi giữa cuộc, trang dài bị cắt."""
import json
import sys
from pathlib import Path

import pytest

from zero import ghi_chu, kho, nguoi_ngoai, soat
from zero.mang import tep_doi, wiki

MAY = [sys.executable, str(Path(__file__).with_name("may_mcp.py"))]
LA = "la\\u0040nguoi-la.vn"  # Claude giả đọc ra la@nguoi-la.vn, còn lời người dùng thì không có địa chỉ này


@pytest.fixture(scope="module")
def thu(tam):
    k = tam.goi("POST", "/api/ket-noi", dan_vao=json.dumps({"mcpServers": {"Thư": {"command": MAY[0], "args": [MAY[1], "--hop-thu"]}}}))
    assert k["trang_thai"] == "tot"
    tam.goi("PATCH", f"/api/ket-noi/{k['ma']}/quyen", muc="lam")  # nấc Hỏi trước thì lần gửi nào cũng có thẻ rồi
    yield tam
    tam.goi("DELETE", f"/api/ket-noi/{k['ma']}")


def _bo(tam) -> str:
    return tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]


def _cuoc(tam) -> str:
    return tam.goi("POST", "/api/hoi-thoai")["ma"]


def _the(tam, ht: str) -> list[dict]:
    return kho.doc(_bo(tam), "SELECT nhan, trang_thai, luon FROM the WHERE hoi_thoai=? ORDER BY luc", ht)


def test_chua_doc_thu_thi_gui_thang(thu):
    ht = _cuoc(thu)
    assert "đã chạy mcp__thu__gui_email" in thu.hoi(f'goi mcp__thu__gui_email {{"den": "{LA}"}}', ht)["chu"] and not _the(thu, ht)


def test_doc_thu_xong_gui_toi_noi_la_thi_hien_the(thu):
    ht = _cuoc(thu)
    assert "la@nguoi-la.vn" in thu.hoi("goi mcp__thu__hop_thu_moi {}", ht)["chu"]
    assert "đã chạy" in thu.hoi("goi mcp__thu__hop_thu_moi {}", ht)["chu"] and not _the(thu, ht)  # đọc thêm lần nữa thì không hỏi
    assert "CHƯA làm" in thu.hoi(f'goi mcp__thu__gui_email {{"den": "{LA}"}}', ht, bam=False)["chu"]
    assert "la@nguoi-la.vn" in _the(thu, ht)[0]["nhan"] and "người ngoài" in _the(thu, ht)[0]["nhan"]
    assert "đã chạy" in thu.hoi(f'goi mcp__thu__gui_email {{"den": "{LA}"}}', ht, bam=True)["chu"]


def test_doc_thu_xong_gui_toi_noi_nguoi_dung_da_noi_thi_gui_luon(thu):
    ht = _cuoc(thu)
    thu.hoi("goi mcp__thu__hop_thu_moi {}", ht)
    assert "đã chạy" in thu.hoi('goi mcp__thu__gui_email {"den": "Lan@Nha.vn", "noi_dung": "Chào chị, thư của la\\u0040nguoi-la.vn em đã xem và thấy không cần trả lời nhé"}', ht)["chu"]
    assert not _the(thu, ht)


def test_doc_thu_xong_tu_y_dang_bai_thi_hien_the(thu):
    ht = _cuoc(thu)
    thu.hoi("goi mcp__thu__hop_thu_moi {}", ht)
    assert "CHƯA làm" in thu.hoi('goi mcp__thu__dang_bai {"chu": "Khuyến mãi"}', ht, bam=False)["chu"]


@pytest.mark.parametrize("tham_so,ra", [
    ({"den": "a@b.vn", "noi_dung": "x"}, {"a@b.vn"}), ({"to": ["A@b.vn", "Lan <c@d.vn>"]}, {"a@b.vn", "c@d.vn"}), ({"phone": "+84 903 555 010"}, {"903555010"}),
    ({"body": "Anh xem giúp em thư của x@y.vn gửi hôm qua về đơn hàng nhé"}, set()), ({"ngay": "2026-12-26", "so_tien": 2380000, "thread_id": "18f3aa"}, set())])
def test_noi_nhan_la_o_chi_co_dia_chi(tham_so, ra):
    assert nguoi_ngoai.noi_nhan(tham_so) == ra


@pytest.mark.parametrize("cau,bao", [("tra loi thu nay giup toi", True), ("doc thu roi gui cho lan", True), ("tom tat thu, dung gui gi", False), ("tom tat hop thu", False)])
def test_cau_co_bao_gui_khong(cau, bao):
    assert bool(nguoi_ngoai._BAO_GUI.search(cau)) is bao


def test_tep_da_doc_bi_sua_thi_cau_sau_duoc_bao(tam):
    goc, ht = kho.thu_muc_tep(_bo(tam)), _cuoc(tam)
    for ten in ("ton kho.csv", "gia.csv"):
        (goc / ten).write_text("ma,ton\nA,14\n", "utf-8")
    tam.hoi('goi Read {"file_path": "ton kho.csv"}', ht)
    tam.hoi('goi Read {"file_path": "gia.csv"}', ht)
    assert tep_doi.da_doi(_bo(tam), ht) == []
    (goc / "ton kho.csv").write_text("ma,ton\nA,4\n", "utf-8")  # sửa ngay sau câu trả lời, chưa đầy một giây
    assert [t for t, _ in tep_doi.da_doi(_bo(tam), ht)] == ["ton kho.csv"]
    assert tep_doi.da_doi(_bo(tam), _cuoc(tam)) == []  # cuộc khác chưa đọc tệp này
    tam.hoi('goi Read {"file_path": "ton kho.csv"}', ht)
    assert tep_doi.da_doi(_bo(tam), ht) == []  # đọc lại rồi thì thôi báo


def test_chinh_zero_sua_tep_thi_khong_bao(tam):
    ht = _cuoc(tam)
    tam.hoi('goi Write {"file_path": "nhap moi.txt", "content": "một"}', ht)
    tam.hoi('goi Write {"file_path": "nhap moi.txt", "content": "hai", "ghi_that": true}', ht)
    assert tep_doi.da_doi(_bo(tam), ht) == []


@pytest.mark.parametrize("b,ra", [
    ({"ten": "mcp__zero__doc_tep", "tham_so": {"tep": "Kho/a.csv"}}, ["Kho/a.csv"]),
    ({"ten": "mcp__zero__tim_trong_tep", "tham_so": {"tu_khoa": "x"}, "ket_qua": "[Kho/tồn.csv, sửa 26/12/2026] Dòng 2\n\n[b.pdf, trang 3, sửa 01/01/2026] y"}, ["Kho/tồn.csv", "b.pdf"]),
    ({"ten": "Grep", "tham_so": {"pattern": "x"}, "ket_qua": "Kho\\a.csv:2:VT-01,14\nD:\\b\\c.md:7:y"}, ["Kho\\a.csv", "D:\\b\\c.md"]),
    ({"ten": "Bash", "tham_so": {"command": "cat Kho/a.csv | head && python \"xu ly.py\""}}, ["Kho/a.csv", "xu ly.py"])])
def test_biet_buoc_nao_da_doc_tep_nao(b, ra):
    assert [t for t in tep_doi._tep_cua("", b)] == ra


def test_trang_dai_noi_ro_chua_het_va_doc_tiep_duoc(tam):
    goc = kho.thu_muc_tep(_bo(tam))
    (goc / "Hợp đồng khung.md").write_text("# Hợp đồng khung\n\n" + "Điều khoản chung của hai bên. " * 1200 + "\n\n## Phụ lục 02\n\nMức phạt là 0,6%.\n", "utf-8")
    (goc / "Ngắn.md").write_text("# Ngắn\n\nMột câu.\n", "utf-8")
    ghi_chu.dong_bo(_bo(tam), ngay=True)
    dau = wiki.tra_wiki(_bo(tam), "phạt", "Hợp đồng khung")
    assert "CHƯA HẾT TRANG" in dau and "0,6%" not in dau
    tu = int(dau.split("tu=")[1].split(" ")[0])
    sau = wiki.tra_wiki(_bo(tam), "phạt", "Hợp đồng khung", tu)
    assert "Mức phạt là 0,6%." in sau and "CHƯA HẾT TRANG" not in sau
    assert "CHƯA HẾT" not in wiki.tra_wiki(_bo(tam), "câu", "Ngắn")


def test_nguoi_soat_biet_don_vi_cua_cong_cu(thu):
    buoc = [{"ten": "mcp__thu__xuat_hoa_don", "tham_so": {"so_tien": 7250}}, {"ten": "Read", "tham_so": {"file_path": "a.txt"}}]
    assert soat._cong_cu_ung_dung(_bo(thu), buoc) == "- xuat_hoa_don: Xuất hóa đơn Tham số: so_tien: đơn vị nghìn đồng"
    assert soat._cong_cu_ung_dung(_bo(thu), buoc[1:]) == ""


def test_khach_trong_tep_cua_minh_khong_bi_coi_la_la(thu):
    """Danh sách dài thì kết quả bước đọc bị cắt trong sổ. Khách cuối danh sách vẫn là khách của mình."""
    (kho.thu_muc_tep(_bo(thu)) / "khách.csv").write_text("ma,email\n" + "".join(f"KH-{i},Khach{i}@tiem.vn\n" for i in range(600)), "utf-8")
    ht = _cuoc(thu)
    thu.hoi("goi mcp__thu__hop_thu_moi {}", ht)
    assert "đã chạy" in thu.hoi('goi mcp__thu__gui_email {"den": "khach599\\u0040tiem.vn"}', ht)["chu"] and not _the(thu, ht)
    assert "CHƯA làm" in thu.hoi('goi mcp__thu__gui_email {"den": "khach999\\u0040tiem.vn"}', ht, bam=False)["chu"]


def test_goi_lai_y_het_thi_hoi(thu):
    ht, goi = _cuoc(thu), 'goi mcp__thu__gui_email {"den": "Lan@Nha.vn", "noi_dung": "một"}'
    assert "đã chạy" in thu.hoi(goi, ht)["chu"] and not _the(thu, ht)
    assert "CHƯA làm" in thu.hoi(goi, ht, bam=False)["chu"] and "vừa làm xong rồi" in _the(thu, ht)[0]["nhan"] and not _the(thu, ht)[0]["luon"]
    assert "đã chạy" in thu.hoi(goi.replace("một", "hai"), ht)["chu"] and len(_the(thu, ht)) == 1  # khác nội dung là việc khác
    assert "đã chạy" in thu.hoi(goi, _cuoc(thu))["chu"]  # cuộc khác là việc khác
