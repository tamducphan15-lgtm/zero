"""Người nhà nhờ Zero làm với Excel, Word: đọc đúng, tính đúng, sửa mà không phá tệp, và chỉ trong thư mục của mình."""
import io
import json
import zipfile
from datetime import datetime

import docx
import openpyxl
import pytest
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Font, PatternFill

from zero import kho

DON = [("D01", 1, "Lan", 10, 55000, "Xong"), ("D02", 3, "Mai", 5, 55000, "Huỷ"), ("D03", 10, "Bình", 7, 60000, "Xong"), ("D03", 10, "Bình", 7, 60000, "Xong"),
       ("D04", 15, "Mai", 9, "55000", "Xong")]
THAT = 10 * 55000 + 7 * 60000 + 9 * 55000  # bỏ dòng huỷ, dòng trùng; số ghi bằng chữ vẫn là tiền


@pytest.fixture
def don(nhi):
    """Tệp bẩn đã nằm trong thư mục của Nhi: hai trang, một trang ẩn, ô gộp, dòng trùng, số ghi bằng chữ, biểu đồ, công thức chưa có số."""
    wb = openpyxl.Workbook()
    a = wb.active
    a.title = "Đơn hàng"
    a["A1"] = "ĐƠN THÁNG 11"
    a.merge_cells("A1:G1")
    a.append(["Mã", "Ngày", "Khách", "SL", "Đơn giá", "Trạng thái", "Tiền"])
    for i, (ma, ngay, *con) in enumerate(DON, 3):
        a.append([ma, datetime(2026, 11, ngay), *con, f"=D{i}*E{i}"])
        a.cell(i, 2).number_format, a.cell(i, 7).number_format = "dd/mm/yyyy", "#,##0"
    a["A2"].font, a["A2"].fill = Font(bold=True, name="Arial"), PatternFill("solid", fgColor="FFE0B2")
    ve = BarChart()
    ve.add_data(Reference(a, min_col=7, min_row=2, max_row=7), titles_from_data=True)
    a.add_chart(ve, "I3")
    b = wb.create_sheet("Chi phí")
    for d in (["Khoản", "Tiền"], ["Điện", 850000], ["Thuê", 3000000], ["Tổng", "=SUM(B2:B3)"]):
        b.append(d)
    wb.create_sheet("Cũ").sheet_state = "hidden"
    tep = io.BytesIO()
    wb.save(tep)
    return nhi.http.post("/api/tep", files={"tep": ("don.xlsx", tep.getvalue())}).json()["duong_dan"]


def lam(khach, cong_cu: str, **ts) -> str:
    """Zero gọi công cụ, trả về điều công cụ nói."""
    tin = khach.hoi(f"zero {cong_cu} {json.dumps(ts, ensure_ascii=False)}")
    assert tin["trang_thai"] == "xong", tin
    return tin["buoc"][0]["ket_qua"]


def tep_that(khach, duong: str):
    return kho.thu_muc_tep(khach.goi("GET", "/api/toi")["bo_nao"][0]["ma"]) / duong


def test_doc_excel_ban_thay_du_thu_lam_tinh_sai(nhi, don):
    ra = lam(nhi, "read_file", path=don)
    for co in ('"Đơn hàng"', "ô gộp A1:G1", '"Cũ": trống; ĐANG ẨN', "3\tD01\t01/11/2026\tLan\t10\t55000\tXong\t550000", "G3:G7 như G3 =D3*E3", "số ghi bằng chữ: E7",
               "dòng trùng hoàn toàn: 6 giống 5", "Zero tính", "B4 =SUM(B2:B3) ra 3850000"):
        assert co in ra, co
    assert nhi.hoi(f'zero read_file {{"path": "{don}"}}')["buoc"][0]["nhan"] == "Đọc " + don.rsplit("/", 1)[-1]


def test_tinh_tren_tep_dung_va_ham_la_thi_noi_khong_tinh_duoc(nhi, don):
    ra = lam(nhi, "read_file", path=don, calculate=['=SUMIFS(G3:G7,F3:F7,"Xong")-G6', "SUM('Chi phí'!B:B)", "=XIRR(G3:G7,B3:B7)", "=G3/0"])
    assert f"ra {THAT}" in ra and "ra 7700000" in ra and "không tính được, hàm XIRR" in ra and "ra #DIV/0!" in ra


def test_tep_dai_doc_tung_phan_noi_ro_con_bao_nhieu(nhi):
    dong = "\n".join(["ma;tien", *(f"0{i};{i}000" for i in range(1, 1501))])
    tep = nhi.http.post("/api/tep", files={"tep": ("dài.csv", dong.encode("utf-8-sig"))}).json()["duong_dan"]
    ra = lam(nhi, "read_file", path=tep, calculate=["=SUM(B:B)", "=COUNTA(A:A)-1"])
    assert f"ra {sum(range(1, 1501)) * 1000}" in ra and "ra 1500" in ra
    dau = lam(nhi, "read_file", path=tep)
    assert "… còn " in kho.mot(nhi.goi("GET", "/api/toi")["bo_nao"][0]["ma"], "SELECT chu FROM tin WHERE vai='zero' ORDER BY so DESC LIMIT 1")["chu"]
    assert "2\t01\t1000" in dau  # mã có số 0 ở đầu không bị mất số 0
    assert "1501\t01500\t1500000" in lam(nhi, "read_file", path=tep, page="csv", from_line=1490)


def test_them_dong_tong_ma_phan_con_lai_cua_tep_con_nguyen(nhi, don):
    truoc = tep_that(nhi, don).read_bytes()
    ra = lam(nhi, "edit_sheet", path=don, changes=[{"dong": [["Tổng", None, None, None, None, None, '=SUMIFS(G3:G7,F3:F7,"Xong")-G6']], "dinh_dang": {"dam": True}},
                                             {"trang": "Chi phí", "o": "B2", "dong": [[900000]]}])
    assert f"8\tTổng\t\t\t\t\t\t{THAT}" in ra and "B4 =SUM(B2:B3) ra 3900000" in ra
    sau = tep_that(nhi, don).read_bytes()
    a, b = zipfile.ZipFile(io.BytesIO(truoc)), zipfile.ZipFile(io.BytesIO(sau))
    dung = {"xl/worksheets/sheet1.xml", "xl/worksheets/sheet2.xml", "xl/styles.xml", "xl/workbook.xml"}
    assert set(a.namelist()) == set(b.namelist()) and all(a.read(n) == b.read(n) for n in a.namelist() if n not in dung)  # biểu đồ, trang khác y nguyên từng byte
    cu, moi, so = openpyxl.load_workbook(io.BytesIO(truoc)), openpyxl.load_workbook(io.BytesIO(sau)), openpyxl.load_workbook(io.BytesIO(sau), data_only=True)
    for t in cu:
        for o in (o for d in t for o in d if (t.title, o.coordinate) != ("Chi phí", "B2")):
            n = moi[t.title][o.coordinate]
            assert (n.value, n.number_format, n.font.b, n.font.name, n.fill.fgColor.rgb) == (o.value, o.number_format, o.font.b, o.font.name, o.fill.fgColor.rgb)
    assert (so["Đơn hàng"]["G8"].value, moi["Đơn hàng"]["G8"].font.b, moi["Đơn hàng"]["G8"].number_format) == (THAT, True, "#,##0")
    assert so["Chi phí"]["B4"].value == 3900000 and moi["Cũ"].sheet_state == "hidden"  # tổng đổi theo, xem trên điện thoại vẫn có số


def test_tao_excel_moi_nhieu_trang(nhi):
    ra = lam(nhi, "edit_sheet", path="bao-cao/chi tiêu.xlsx", changes=[
        {"trang": "Chi", "dong": [["Ngày", "Khoản", "Tiền"], ["2026-12-01", "Chợ", 350000], ["2026-12-02", "Điện", 850000], [None, "Tổng", "=SUM(C2;C3)"]], "dinh_dang": {"so": "#,##0"}},
        {"trang": "Tóm tắt", "dong": [["Tổng chi"], ["=Chi!C4"]]}])
    assert "Đã tạo" in ra and "2\t01/12/2026\tChợ\t350000" in ra and "2\t1200000" in ra and "Dạng số ở Chi!A1 đọc lại từ đĩa: #,##0" in ra
    wb = openpyxl.load_workbook(tep_that(nhi, "bao-cao/chi tiêu.xlsx"))
    assert wb.sheetnames == ["Chi", "Tóm tắt"] and wb["Chi"]["A2"].value == datetime(2026, 12, 1) and wb["Chi"].freeze_panes == "A2"


def test_word_tao_viet_them_va_khong_de_mat_tep_cu(nhi):
    md = "# Thông báo\n\nKính gửi **chị Lan**:\n\n- nghỉ Tết\n\n| Món | Giá |\n|---|---:|\n| Phở | 55.000 |"
    assert "| Phở | 55.000 |" in lam(nhi, "write_doc", path="thong-bao.docx", content=md)
    assert "Đã có tệp" in lam(nhi, "write_doc", path="thong-bao.docx", content="khác")
    assert "viết thêm" in lam(nhi, "write_doc", path="thong-bao.docx", content="Đoạn thêm", mode="noi_tiep")
    tl = docx.Document(str(tep_that(nhi, "thong-bao.docx")))
    assert tl.paragraphs[0].style.name == "Heading 1" and tl.tables[0].cell(1, 1).text == "55.000" and tl.paragraphs[-1].text == "Đoạn thêm"
    assert any(r.bold and r.text == "chị Lan" for p in tl.paragraphs for r in p.runs)
    assert "# Thông báo" in lam(nhi, "read_file", path="thong-bao.docx")


def test_doc_powerpoint(nhi):
    from pptx import Presentation
    tl = Presentation()
    s = tl.slides.add_slide(tl.slide_layouts[1])
    s.shapes.title.text, s.placeholders[1].text = "Kế hoạch Tết", "Nghỉ từ 28"
    s.notes_slide.notes_text_frame.text = "nhớ nói chậm"
    tep = io.BytesIO()
    tl.save(tep)
    duong = nhi.http.post("/api/tep", files={"tep": ("k.pptx", tep.getvalue())}).json()["duong_dan"]
    ra = lam(nhi, "read_file", path=duong)
    assert "## Trang chiếu 1\nKế hoạch Tết\nNghỉ từ 28\n[Ghi chú] nhớ nói chậm" in ra


@pytest.mark.parametrize("cong_cu,ts,noi", [
    ("read_file", {"path": "../so.db"}, "ngoài thư mục làm việc"), ("edit_sheet", {"path": "C:/Windows/x.xlsx", "changes": [{"dong": [[1]]}]}, "ngoài thư mục làm việc"),
    ("write_doc", {"path": "../../x.docx", "content": "x"}, "ngoài thư mục làm việc"), ("read_file", {"path": "khong-co.xlsx"}, "Không có tệp khong-co.xlsx"),
    ("edit_sheet", {"path": "a.csv", "changes": [{"dong": [[1]]}]}, "chỉ ghi tệp .xlsx"), ("edit_sheet", {"path": "{don}", "changes": [{"o": "C1", "dong": [["x"]]}]}, "nằm trong ô gộp A1:G1"),
    ("read_file", {"path": "{don}", "page": "Tháng 12"}, "Các trang: Đơn hàng, Chi phí, Cũ")])
def test_khong_lam_duoc_thi_noi_ly_do(nhi, don, cong_cu, ts, noi):
    assert noi in lam(nhi, cong_cu, **{**ts, "path": ts["path"].replace("{don}", don)})
