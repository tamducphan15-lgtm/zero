"""Tệp của bộ não trên trang: duyệt, tìm, xem, sửa, tải lên, tải về; không lần xoá hay ghi đè nào làm mất thứ cũ."""
import _winapi
import io
import json
import os
import re
import threading
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from pathlib import Path
from urllib.parse import quote

import docx
import openpyxl
import pptx
import pytest
from openpyxl.styles import Font
from PIL import Image
from pptx.util import Inches, Pt
from test_model import so  # noqa: F401

from zero import dong_co, kho, luot
from zero.mang import model
from zero.mang import tep as mang_tep


def goi(k, cach: str, duong: str, ma: int = 200, /, **than):
    """Như `Khach.goi`, mà thân gửi đi có thể mang tên `duong`, `ma`."""
    tra = k.http.request(cach, duong, json=than if cach != "GET" else None)
    assert tra.status_code == ma, tra.text
    return tra.json()


def _nao(k) -> str:
    return goi(k, "GET", "/api/toi")["bo_nao"][0]["ma"]


@pytest.fixture(scope="session")
def nao(tam):
    return _nao(tam)


@pytest.fixture
def o(tam, nao, request):
    """Thư mục riêng của từng bài, để các bài không thấy tệp của nhau."""
    p = kho.thu_muc_tep(nao) / re.sub(r"\W", "_", request.node.name)
    p.mkdir()
    return p


def mo(k, duong: str, ma: int = 200) -> dict:
    return goi(k, "GET", f"/api/tep/mo?duong={quote(duong)}", ma)


def ban(k, duong: str) -> list[dict]:
    return goi(k, "GET", f"/api/tep/ban?duong={quote(duong)}")


# ---------- duyệt, tạo, đổi chỗ ----------
def test_tao_doi_ten_chuyen_cho_va_cac_ban_truoc_di_theo(tam, o):
    a = o.name
    goi(tam, "POST", "/api/tep/tao", duong=f"{a}/Sổ tay", thu_muc=True)
    d = goi(tam, "POST", "/api/tep/tao", duong=f"{a}/ý tưởng.md")["duong"]
    (o / "ý tưởng.md").write_text("một", "utf-8")
    goi(tam, "PUT", "/api/tep/chu", duong=d, chu="hai", moc=mo(tam, d)["moc"])
    assert "Đã có" in goi(tam, "POST", "/api/tep/tao", 409, duong=d)["loi"]
    moi = goi(tam, "POST", "/api/tep/doi-ten", duong=d, ten="Ý tưởng.md")["duong"]  # chỉ đổi chữ hoa vẫn đổi được
    assert [x[0] for x in mo(tam, a)["muc"] if not x[1]] == ["Ý tưởng.md"]
    [ve] = goi(tam, "POST", "/api/tep/chuyen", duong=[moi], toi=f"{a}/Sổ tay")["duong"]
    [ve_thu_muc] = [goi(tam, "POST", "/api/tep/doi-ten", duong=f"{a}/Sổ tay", ten="Sổ cũ")["duong"]]
    assert ve == f"{a}/Sổ tay/Ý tưởng.md" and mo(tam, f"{ve_thu_muc}/Ý tưởng.md")["chu"] == "hai"
    assert ban(tam, f"{ve_thu_muc}/Ý tưởng.md") and not ban(tam, ve)


@pytest.mark.parametrize("ten", ["a/b", "con", "nul.txt", "a:b", "hỏi?", "chấm.", ""])
def test_ten_windows_khong_nhan_thi_noi_ro(tam, nao, ten):
    p = kho.thu_muc_tep(nao) / "ten-thu.txt"
    p.write_text("x", "utf-8")
    assert "tên" in goi(tam, "POST", "/api/tep/doi-ten", 400, duong="ten-thu.txt", ten=ten)["loi"]


def test_chuyen_khong_de_len_thu_da_co_va_khong_vao_chinh_no(tam, o):
    (o / "a").mkdir()
    (o / "a/x.txt").write_text("trong", "utf-8")
    (o / "x.txt").write_text("ngoài", "utf-8")
    (o / "y.txt").write_text("y", "utf-8")
    goi(tam, "POST", "/api/tep/chuyen", 409, duong=[f"{o.name}/y.txt", f"{o.name}/x.txt"], toi=f"{o.name}/a")
    assert (o / "a/x.txt").read_text("utf-8") == "trong" and (o / "y.txt").exists()  # vướng một tệp thì không tệp nào bị chuyển dở
    goi(tam, "POST", "/api/tep/chuyen", 400, duong=[f"{o.name}/a"], toi=f"{o.name}/a")
    goi(tam, "POST", "/api/tep/xoa", 400, duong=[""])


# ---------- thùng rác ----------
def test_xoa_roi_lay_lai_ca_thu_muc_va_trung_ten(tam, o):
    (o / "cũ/con").mkdir(parents=True)
    (o / "cũ/con/a.txt").write_text("quý", "utf-8")
    [ma] = goi(tam, "POST", "/api/tep/xoa", duong=[f"{o.name}/cũ"])["ma"]
    assert not (o / "cũ").exists() and goi(tam, "GET", "/api/tep/rac")[0]["duong"] == f"{o.name}/cũ"
    (o / "cũ").mkdir()
    assert goi(tam, "POST", "/api/tep/lay-lai", ma=[ma])["duong"] == [f"{o.name}/cũ-2"]
    assert (o / "cũ-2/con/a.txt").read_text("utf-8") == "quý" and all(r["ma"] != ma for r in goi(tam, "GET", "/api/tep/rac"))


def test_thung_rac_giu_du_30_ngay(tam, nao, o):
    for ten, ngay in (("mới", 29), ("cũ", 31)):
        (o / ten).write_text("x", "utf-8")
        [ma] = goi(tam, "POST", "/api/tep/xoa", duong=[f"{o.name}/{ten}"])["ma"]
        kho.ghi(nao, "UPDATE tep_rac SET luc=? WHERE ma=?", (datetime.now().astimezone() - timedelta(days=ngay)).isoformat(timespec="seconds"), ma)
    mang_tep.don_rac()
    assert [r["duong"] for r in goi(tam, "GET", "/api/tep/rac") if r["duong"].startswith(o.name)] == [f"{o.name}/mới"]


# ---------- sửa ----------
def test_sua_giu_ban_truoc_va_quay_di_quay_lai_duoc(tam, o):
    d = f"{o.name}/a.txt"
    (o / "a.txt").write_text("bản một", "utf-8")
    m = goi(tam, "PUT", "/api/tep/chu", duong=d, chu="bản hai", moc=mo(tam, d)["moc"])["moc"]
    for i in range(5):  # tự lưu liên tục lúc gõ không đẻ ra năm bản
        m = goi(tam, "PUT", "/api/tep/chu", duong=d, chu=f"bản hai {i}", moc=m)["moc"]
    [b1] = ban(tam, d)
    assert goi(tam, "GET", f"/api/tep/ban/{b1['ma']}")["chu"] == "bản một"
    truoc = goi(tam, "POST", f"/api/tep/ban/{b1['ma']}/lay-lai")["truoc"]
    assert (o / "a.txt").read_text("utf-8") == "bản một"
    goi(tam, "POST", f"/api/tep/ban/{truoc}/lay-lai")
    assert (o / "a.txt").read_text("utf-8") == "bản hai 4"


def test_hai_noi_cung_sua_thi_khong_mat_chu_cua_ai(tam, o):
    d = f"{o.name}/a.md"
    (o / "a.md").write_text("gốc", "utf-8")
    m = mo(tam, d)["moc"]
    goi(tam, "PUT", "/api/tep/chu", duong=d, chu="của máy tính", moc=m)
    lech = goi(tam, "PUT", "/api/tep/chu", 409, duong=d, chu="của điện thoại", moc=m)
    assert lech["kia"]["chu"] == "của máy tính" and (o / "a.md").read_text("utf-8") == "của máy tính"
    goi(tam, "PUT", "/api/tep/chu", duong=d, chu="của điện thoại")  # chọn giữ bản của mình
    chu = [goi(tam, "GET", f"/api/tep/ban/{b['ma']}")["chu"] for b in ban(tam, d)]
    assert (o / "a.md").read_text("utf-8") == "của điện thoại" and chu == ["của máy tính", "gốc"]
    goi(tam, "POST", "/api/tep/ban", duong=d, chu="phần tôi đang gõ")  # chọn lấy bản kia: phần đang gõ vẫn được cất
    assert goi(tam, "GET", f"/api/tep/ban/{ban(tam, d)[0]['ma']}")["chu"] == "phần tôi đang gõ"
    (o / "a.md").unlink()
    assert goi(tam, "PUT", "/api/tep/chu", 409, duong=d, chu="x", moc=m)["kia"]["moc"] is None


@pytest.mark.parametrize("ma,dong", [("utf-8", "\n"), ("utf-8-sig", "\r\n"), ("utf-16", "\r\n"), ("cp1258", "\n")])
def test_luu_giu_bang_ma_va_kieu_xuong_dong(tam, o, ma, dong):
    d = f"{o.name}/a.txt"
    (o / "a.txt").write_bytes(f"Giá đường{dong}hết".encode(ma) if ma != "cp1258" else "Giá đ".encode(ma) + b"\nh")
    t = mo(tam, d)
    assert "\r" not in t["chu"]
    goi(tam, "PUT", "/api/tep/chu", duong=d, chu=t["chu"] + "\nthêm", moc=t["moc"])
    tho = (o / "a.txt").read_bytes()
    assert tho.decode(ma).endswith(f"{dong}thêm".replace("ê", "ê")) and (dong == "\r\n") == ("\r\n" in tho.decode(ma))


def test_tep_dang_mo_o_excel_thi_noi_ro(tam, o):
    p = o / "a.txt"
    p.write_text("x", "utf-8")
    with open(p, "rb"):
        assert "đang mở ở chương trình khác" in goi(tam, "POST", "/api/tep/xoa", 409, duong=[f"{o.name}/a.txt"])["loi"]
    assert p.exists()


def test_so_ban_co_tran(tam, nao, o, monkeypatch):
    monkeypatch.setattr(mang_tep, "SO_BAN", 3)
    for i in range(6):
        mang_tep.ghi_tep(nao, f"{o.name}/a.txt", f"lần {i}")
    ds = ban(tam, f"{o.name}/a.txt")
    assert [goi(tam, "GET", f"/api/tep/ban/{b['ma']}")["chu"] for b in ds] == ["lần 4", "lần 3", "lần 2"]
    goi(tam, "POST", f"/api/tep/ban/{ds[-1]['ma']}/lay-lai")  # bản cũ nhất, đúng lúc đã chạm trần
    assert (o / "a.txt").read_text("utf-8") == "lần 2"
    assert len(list((kho.goc / "bo_nao" / nao / "ban_cu").iterdir())) == kho.mot(nao, "SELECT count(*) n FROM tep_ban")["n"]


# ---------- tải lên, tải về ----------
def _len(k, duong: str, tho: bytes, thay: bool = False) -> str:
    r = k.http.put(f"/api/tep/len?duong={quote(duong)}&thay={int(thay)}", content=tho)
    assert r.status_code == 200, r.text
    return r.json()["duong"]


def test_tai_len_ca_thu_muc_va_trung_ten(tam, o):
    d = f"{o.name}/ảnh/hè/a.bin"
    tho = bytes(range(256)) * 9000
    assert _len(tam, d, tho) == d and (o / "ảnh/hè/a.bin").read_bytes() == tho
    assert goi(tam, "POST", "/api/tep/co-chua", duong=[d, f"{o.name}/khác"]) == [d]
    assert _len(tam, d, b"moi") == f"{o.name}/ảnh/hè/a-2.bin" and (o / "ảnh/hè/a.bin").read_bytes() == tho
    _len(tam, d, b"thay", thay=True)
    assert (o / "ảnh/hè/a.bin").read_bytes() == b"thay" and len(ban(tam, d)) == 1
    assert _len(tam, f"{o.name}/hỏi?.txt", b"x") == f"{o.name}/hỏi_.txt"
    assert _len(tam, f"{o.name}/con/aux.txt", b"x") == f"{o.name}/_con/_aux.txt"


def test_tai_ve_thu_muc_la_zip(tam, o):
    (o / "con").mkdir()
    (o / "con/tiếng Việt.txt").write_text("đủ dấu", "utf-8")
    (o / "a.txt").write_text("a", "utf-8")
    r = tam.http.get(f"/api/tep/tai?duong={quote(o.name)}")
    with zipfile.ZipFile(io.BytesIO(r.content)) as z:
        assert z.testzip() is None and z.read(f"{o.name}/con/tiếng Việt.txt").decode() == "đủ dấu"
    r = tam.http.get(f"/api/tep/tai?duong={quote(o.name + '/a.txt')}")
    assert r.content == b"a" and r.headers["content-disposition"].startswith("attachment")


# ---------- tìm ----------
def _tim(k, q: str, trong: str) -> list[str]:
    return [t["duong"] for t in goi(k, "GET", f"/api/tep/tim?q={quote(q)}&trong={trong}")["thay"]]


def test_duong_that_dung_ca_khi_thu_muc_dang_duoc_tao(tmp_path):
    def mot(i: int) -> bool:
        p = kho.that(tmp_path / f"Cũ/{i // 5}/ghi {i}.md")
        p.parent.mkdir(parents=True, exist_ok=True)
        return p.is_relative_to(tmp_path)
    with ThreadPoolExecutor(6) as nhom:
        assert all(nhom.map(mot, range(1500)))


def test_tep_bi_giu_mot_lat_thi_doi_roi_ghi_bi_giu_han_thi_bao(tam, o):
    (o / "a.txt").write_text("cũ", "utf-8")
    giu = open(o / "a.txt", "rb")  # như trình quét virus đang đọc
    threading.Timer(0.3, giu.close).start()
    assert tam.http.put("/api/tep/len", params={"duong": f"{o.name}/a.txt", "thay": 1}, content=b"moi").status_code == 200 and (o / "a.txt").read_bytes() == b"moi"
    with open(o / "a.txt", "rb"):
        assert "đang mở ở chương trình khác" in tam.http.put("/api/tep/len", params={"duong": f"{o.name}/a.txt", "thay": 1}, content=b"nua").json()["loi"]
    assert (o / "a.txt").read_bytes() == b"moi"


def test_tai_ca_thu_muc_vao_bo_nao_moi_giu_gio_sua_va_doc_duoc_ngay(tam):
    moi = tam.goi("POST", "/api/bo-nao", ten="Từ thư mục")["ma"]
    dau = {"X-Bo-Nao": moi}
    for duong, luc in (("Ghi chú/Xưởng may.md", 1_700_000_000), ("Ghi chú/tương lai.md", 9e9)):
        assert tam.http.put("/api/tep/len", params={"duong": duong, "luc": luc}, content="Giao vải sáng thứ Ba.".encode(), headers=dau).status_code == 200
    goc = kho.thu_muc_tep(moi)
    assert int((goc / "Ghi chú/Xưởng may.md").stat().st_mtime) == 1_700_000_000 and (goc / "Ghi chú/tương lai.md").stat().st_mtime < time.time() + 5
    assert "Xưởng may" in str(tam.http.get("/api/wiki", params={"q": "xuong may"}, headers=dau).json()["ds"])
    tam.goi("DELETE", f"/api/bo-nao/{moi}")


def test_tim_theo_ten_va_noi_dung_khong_can_dau(tam, o):
    (o / "Báo giá tháng 11.txt").write_text("Đơn của chị Hạnh, giao thứ Sáu", "utf-8")
    d = docx.Document()
    d.add_paragraph("Hợp đồng thuê kho Bình Tân")
    d.save(o / "hd.docx")
    wb = openpyxl.Workbook()
    wb.active["A1"] = "Xưởng gỗ Tân Phú"
    wb.save(o / "gia.xlsx")
    assert _tim(tam, "bao gia 11", "ten") == [f"{o.name}/Báo giá tháng 11.txt"]
    assert _tim(tam, "chi hanh", "chu") == [f"{o.name}/Báo giá tháng 11.txt"]
    assert _tim(tam, "thue kho", "chu") == [f"{o.name}/hd.docx"] and _tim(tam, "xuong go", "chu") == [f"{o.name}/gia.xlsx"]
    (o / "hd.docx").unlink()
    assert not _tim(tam, "thue kho", "chu")


def test_doan_trich_khong_cat_giua_chu_bang_thi_noi_dung_trang_dong(tam, o):
    (o / "Ghi.md").write_text("Nguyên liệu gồm một ly cà phê phin thật thơm và pha đậm rồi thêm kem muối đánh bông, rắc bột ca cao lên trên mặt ly trước khi mang ra cho khách ngồi ngoài hiên, ngày nắng thì bớt kem một chút cho đỡ ngán", "utf-8")
    (o / "Khách.csv").write_text("Tên,Món\nChị Thu,Bạc xỉu\nAnh Dũng,Cà phê muối\n", "utf-8")
    wb = openpyxl.Workbook()
    wb.active.title = "Doanh thu"
    for hang in (["Ngày", "Món", "Số ly"], [datetime(2026, 12, 1), "Bạc xỉu", 20], [datetime(2026, 12, 1), "Cà phê muối", 19]):
        wb.active.append(hang)
    wb.save(o / "thu.xlsx")
    doan = {x["duong"].rsplit("/", 1)[-1]: x["doan"] for x in tam.goi("GET", "/api/tep/tim?trong=chu&q=muoi")["thay"] if x["duong"].startswith(o.name)}
    assert doan["thu.xlsx"] == "Trang Doanh thu, dòng 3: 01/12/2026, Cà phê muối, 19" and doan["Khách.csv"] == "Dòng 3: Anh Dũng, Cà phê muối"
    chu = (o / "Ghi.md").read_text("utf-8")
    assert doan["Ghi.md"].startswith("… ") and doan["Ghi.md"].endswith(" …") and set(doan["Ghi.md"].strip("… ").split()) <= set(chu.split())


def _pdf(*trang: str | None) -> bytes:
    """PDF nhỏ nhất đọc được: mỗi trang một dòng chữ không dấu, None là trang chỉ có một tấm ảnh."""
    vat = ["<</Type/Catalog/Pages 2 0 R>>", f"<</Type/Pages/Count {len(trang)}/Kids[{' '.join(f'{5 + 2 * i} 0 R' for i in range(len(trang)))}]>>", "<</Type/Font/Subtype/Type1/BaseFont/Helvetica>>",
           "<</Type/XObject/Subtype/Image/Width 1/Height 1/ColorSpace/DeviceGray/BitsPerComponent 8/Length 1>>stream\n0\nendstream"]
    for i, t in enumerate(trang):
        ve = "100 0 0 100 0 0 cm /A Do" if t is None else f"BT /F 12 Tf 50 700 Td ({t}) Tj ET"
        vat += [f"<</Type/Page/Parent 2 0 R/MediaBox[0 0 600 800]/Resources<</Font<</F 3 0 R>>/XObject<</A 4 0 R>>>>/Contents {6 + 2 * i} 0 R>>", f"<</Length {len(ve)}>>stream\n{ve}\nendstream"]
    ra, cho = b"%PDF-1.4\n", []
    for i, v in enumerate(vat, 1):
        cho.append(len(ra))
        ra += f"{i} 0 obj{v}endobj\n".encode()
    return ra + (f"xref\n0 {len(vat) + 1}\n0000000000 65535 f \n" + "".join(f"{c:010d} 00000 n \n" for c in cho) + f"trailer<</Size {len(vat) + 1}/Root 1 0 R>>\nstartxref\n{len(ra)}\n%%EOF").encode()


def test_zero_tim_trong_moi_tep_ke_ca_pdf(tam, o):
    (o / "hop-dong.pdf").write_bytes(_pdf("Dieu khoan chung", "Phi gui xe 1.200.000 moi thang", None))
    (o / "quet.pdf").write_bytes(_pdf(None))
    (o / "hong.pdf").write_bytes(b"%PDF-1.4 cut")
    d = docx.Document()
    d.add_paragraph("Biên bản: khách xin giảm phí thuê kho")
    d.save(o / "bb.docx")
    tim_ = lambda tu: tam.hoi("zero tim_trong_tep " + json.dumps({"tu_khoa": tu}))["chu"]
    dau = tim_("phí gửi xe hằng tháng")
    assert f"[{o.name}/hop-dong.pdf, trang 2, sửa " in dau and "1.200.000" in dau and "bb.docx" not in dau
    assert f"[{o.name}/bb.docx, sửa " in tim_("giam phi kho") and "(khớp ở tên tệp)" in tim_("quet")
    assert "Không tệp nào" in tim_("phuong tien van chuyen")
    assert _tim(tam, "gui xe", "chu") == [f"{o.name}/hop-dong.pdf"]
    doc = lambda ten: tam.hoi("zero doc_tep " + json.dumps({"tep": f"{o.name}/{ten}"}))["chu"]
    assert "[Trang 2]\nPhi gui xe" in doc("hop-dong.pdf") and "[Trang 3] chỉ có ảnh" in doc("hop-dong.pdf")
    assert "chỉ có ảnh chụp (1 trang)" in doc("quet.pdf") and "hỏng hoặc có mật khẩu" in doc("hong.pdf")
    from zero import doc_vp
    ds = doc_vp.nhin_pdf(o / "hop-dong.pdf", "2-3")
    assert [chu for chu, _ in ds] == ["Trang 2 trên 3.", "Trang 3 trên 3."] and Image.open(io.BytesIO(ds[0][1])).size == (1125, 1500)
    nhin = lambda trang: tam.hoi("zero doc_tep " + json.dumps({"tep": f"{o.name}/hop-dong.pdf", "trang": trang}))["chu"]
    assert "Trang 3 trên 3." in nhin("3") and "không có trang 4" in nhin("4")


# ---------- xem ----------
def _anh() -> io.BytesIO:
    b = io.BytesIO()
    Image.new("RGB", (30, 20), "red").save(b, "PNG")
    b.seek(0)
    return b


def test_excel_nhieu_trang_o_gop_va_dang_so(tam, o):
    wb = openpyxl.Workbook()
    a = wb.active
    a.title = "Đơn"
    a["A1"] = "ĐƠN HÀNG"
    a["A1"].font = Font(bold=True)
    a.merge_cells("A1:C1")
    a.append(["Lan", datetime(2026, 11, 3), 1234567.5])
    a["B2"].number_format, a["C2"].number_format = "dd/mm/yyyy", '#,##0.0" đ"'
    a["C3"] = "=C2*2"
    for i in range(4, 250):
        a.cell(i, 1, i)
    wb.create_sheet("Phí")["A1"] = 2026
    wb.save(o / "a.xlsx")
    xem = lambda **k: goi(tam, "GET", f"/api/tep/bang?duong={quote(o.name + '/a.xlsx')}" + "".join(f"&{t}={quote(str(v))}" for t, v in k.items()))  # noqa: E731
    t = xem()
    assert [s["ten"] for s in t["trang"]] == ["Đơn", "Phí"] and t["hang"][0] == [1, [["ĐƠN HÀNG", "d", 3, 1], 0, 0]]
    assert [x and x[0] for x in t["hang"][1][1]] == ["Lan", "03/11/2026", "1.234.567,5 đ"] and t["hang"][2][1][2][0] == "2469135"
    assert t["tiep"] == 201 and xem(tu=201)["hang"][-1][0] == 249 and xem(tu=201)["tiep"] == 0
    assert xem(trang="Phí")["hang"][0][1][0] == ["2026", "pt"]


def test_word_giu_tieu_de_danh_sach_bang_va_anh(tam, o):
    d = docx.Document()
    d.add_heading("Hợp đồng", 1)
    p = d.add_paragraph("Bên A ")
    p.add_run("đậm").bold = True
    d.add_paragraph("một", style="List Number")
    d.add_paragraph("hai", style="List Number")
    b = d.add_table(2, 2)
    b.cell(0, 0).merge(b.cell(0, 1)).text = "gộp"
    d.add_picture(_anh())
    d.save(o / "a.docx")
    k = goi(tam, "GET", f"/api/tep/word?duong={quote(o.name + '/a.docx')}")["khoi"]
    assert k[0]["bac"] == 1 and k[1]["chu"][1] == ["đậm", "d"] and [x["muc"] for x in k[2:4]] == ["1.", "2."]
    assert k[4]["bang"][0][0]["gop"] == [2, 1] and len(k[4]["bang"][0]) == 1
    anh = k[5]["chu"][0][0]
    r = tam.http.get(f"/api/tep/trong?duong={quote(o.name + '/a.docx')}&ten={quote(anh)}")
    assert r.headers["content-type"] == "image/png" and r.content.startswith(b"\x89PNG")
    goi(tam, "GET", f"/api/tep/trong?duong={quote(o.name + '/a.docx')}&ten=word/document.xml", 404)


def test_powerpoint_giu_cho_dung_cua_tung_o(tam, o):
    t = pptx.Presentation()
    s = t.slides.add_slide(t.slide_layouts[1])
    s.shapes.title.text, s.placeholders[1].text = "Kế hoạch", "Ý một"
    c = s.shapes.add_textbox(Inches(5), Inches(0), Inches(5), Inches(1))
    c.text = "góc phải"
    c.text_frame.paragraphs[0].runs[0].font.size = Pt(30)
    s.shapes.add_picture(_anh(), 0, 0, Inches(1))
    s.notes_slide.notes_text_frame.text = "nhớ cười"
    t.save(o / "a.pptx")
    k = goi(tam, "GET", f"/api/tep/slide?duong={quote(o.name + '/a.pptx')}")
    [trang] = k["trang"]
    goc = next(h for h in trang["hinh"] if h.get("doan") and h["doan"][0]["chu"][0][0] == "góc phải")
    assert goc["o"][0] == 50 and goc["doan"][0]["co"] == 30 and trang["ghi"] == "nhớ cười"
    assert trang["hinh"][1]["doan"][0]["cham"] and any("anh" in h for h in trang["hinh"])


@pytest.mark.parametrize("duoi,duong", [("xlsx", "bang"), ("docx", "word"), ("pptx", "slide")])
def test_tep_office_hong_thi_noi_ro(tam, o, duoi, duong):
    (o / f"a.{duoi}").write_bytes(b"khong phai zip")
    assert "Không mở được" in goi(tam, "GET", f"/api/tep/{duong}?duong={quote(o.name)}/a.{duoi}", 400)["loi"]


def test_html_chay_trong_hop_con_pdf_thi_khong(tam, o):
    for ten in ("a.html", "a.pdf"):
        (o / ten).write_bytes(b"%PDF-1.4")
    dau = [tam.http.get(f"/api/tep?duong_dan={quote(o.name)}/{t}").headers.get("content-security-policy") for t in ("a.html", "a.pdf")]
    assert dau == ["sandbox allow-scripts", None]


def test_dem_va_loc_theo_loai_o_moi_thu_muc(tam, o):
    truoc = goi(tam, "GET", "/api/tep/loai")
    (o / "Ảnh cũ").mkdir()
    for ten in ("a.png", "Ảnh cũ/b.JPG", "..png", "gia.csv", "la.xyz"):
        (o / ten).write_bytes(b"x")
    sau = goi(tam, "GET", "/api/tep/loai?loai=anh")
    assert sau["tong"] - truoc["tong"] == 5 and {k: n - truoc["dem"][k] for k, n in sau["dem"].items() if n != truoc["dem"][k]} == {"anh": 3, "bang": 1, "khac": 1, "thu_muc": 1}
    assert {m[4] for m in sau["muc"] if m[4].startswith(o.name)} == {f"{o.name}/a.png", f"{o.name}/..png", f"{o.name}/Ảnh cũ/b.JPG"} and len(sau["muc"]) == sau["dem"]["anh"]


def test_dem_loai_di_qua_moi_thu_muc_mot_lan_va_khong_theo_loi_tat(tam, nao, o, tmp_path, monkeypatch):
    """Trang Tệp hỏi số đếm mỗi lần mở, kho lớn thì đi hai lượt là chậm gấp đôi."""
    (tmp_path / "ngoai.png").write_bytes(b"x")
    (o / "trong").mkdir()
    (o / "trong" / "a.png").write_bytes(b"x")
    _winapi.CreateJunction(str(tmp_path), str(o / "loi-tat"))
    da_di, that = [], os.scandir
    monkeypatch.setattr(mang_tep.os, "scandir", lambda p: da_di.append(str(p)) or that(p))
    ra = goi(tam, "GET", "/api/tep/loai?loai=anh")
    assert [m[4] for m in ra["muc"] if m[4].startswith(o.name)] == [f"{o.name}/trong/a.png"] and [Path(d).name for d in da_di if o.name in d] == [o.name, "trong"]
    assert [Path(t.path).name for t in kho.cac_tep(o)] == ["a.png"]


# ---------- kín giữa các bộ não ----------
def test_nguoi_khac_khong_dung_toi_duoc(tam, nhi, nao, o):
    (o / "kín.txt").write_text("bí mật kín đáo", "utf-8")
    d, b_nhi = f"{o.name}/kín.txt", _nao(nhi)
    m = mang_tep.ghi_tep(nao, d, "bí mật kín đáo hai")
    [bn] = ban(tam, d)
    [rac] = [mang_tep.vao_thung_rac(nao, goi(tam, "POST", "/api/tep/tao", duong=f"{o.name}/r.txt")["duong"])]
    that = str(kho.thu_muc_tep(nao) / d)
    for duong in (that, f"../../{nao}/tep/{d}", "../so.db", "C:/Windows/win.ini"):
        goi(nhi, "GET", f"/api/tep/mo?duong={quote(duong)}", 403)
        goi(nhi, "GET", f"/api/tep/tai?duong={quote(duong)}", 403)
        goi(nhi, "PUT", "/api/tep/chu", 403, duong=duong, chu="x")
        goi(nhi, "POST", "/api/tep/xoa", 403, duong=[duong])
        goi(nhi, "POST", "/api/tep/chuyen", 403, duong=[duong], toi="")
    mo(nhi, d, 404)
    goi(nhi, "GET", f"/api/tep/ban/{bn['ma']}", 404)
    goi(nhi, "POST", f"/api/tep/ban/{bn['ma']}/lay-lai", 404)
    goi(nhi, "POST", "/api/tep/lay-lai", 404, ma=[rac])
    assert not _tim(nhi, "bi mat kin dao", "chu") and not _tim(nhi, o.name, "ten") and all(r["ma"] != rac for r in goi(nhi, "GET", "/api/tep/rac"))
    assert nhi.http.get(f"/api/tep/mo?duong={quote(d)}&bo_nao={nao}").status_code in (403, 404)
    assert (kho.thu_muc_tep(b_nhi) / _len(nhi, that, b"x")).is_file()  # dấu lạ trong tên đổi thành gạch dưới, tệp rơi vào bộ não của chính Nhi
    assert mo(tam, d)["moc"] == m


# ---------- Zero sửa tệp trong lượt ----------
def test_zero_ghi_de_trong_luot_thi_hoan_tac_duoc(tam, o):
    d = f"{o.name}/tin.docx"
    x = docx.Document()
    x.add_paragraph("bản của tôi")
    x.save(o / "tin.docx")
    cu = (o / "tin.docx").read_bytes()
    lenh = "zero ghi_van_ban " + json.dumps({"tep": d, "noi_dung": "bản của Zero", "che_do": "thay"}, ensure_ascii=False)
    tin = tam.hoi(lenh)
    if (o / "tin.docx").read_bytes() == cu:
        pytest.fail(tin["chu"])
    [k] = tin["mang"]["tep"]
    assert k["duong"] == d
    goi(tam, "POST", f"/api/tep/ban/{k['ban']}/lay-lai")
    assert (o / "tin.docx").read_bytes() == cu


class _Luot:
    """Phần của một lượt mà móc trước bước dùng tới."""
    thu = False

    def __init__(self, bo_nao, ma):
        self.bo_nao, self.ma, self.cwd, self.vet = bo_nao, ma, kho.thu_muc_tep(bo_nao), {}
        self.buoc, self.chu = {}, ""

    def ke(self, ten, du):
        self.vet.setdefault("mang", {})[ten] = du


def test_claude_ghi_de_thi_ban_truoc_nam_san_duoi_cau_tra_loi(tam, o):
    (o / "a.txt").write_text("cũ", "utf-8")
    [k] = tam.hoi(f"goi Write {json.dumps({'file_path': str(o / 'a.txt'), 'content': 'x'})}")["mang"]["tep"]
    assert k["duong"] == f"{o.name}/a.txt" and goi(tam, "GET", f"/api/tep/ban/{k['ban']}")["chu"] == "cũ"


def test_sua_nhieu_lan_trong_mot_luot_thi_hoan_tac_ve_truoc_ca_luot(tam, nao, o):
    p = o / "a.txt"
    p.write_text("cũ", "utf-8")
    l = _Luot(nao, "t1")
    l.chia = "chia-thu-tep"
    luot.dang_chay["thu-tep"] = l
    try:
        goi(tam, "POST", "/api/truoc-buoc/chia-thu-tep", tool_name="Edit", tool_input={"file_path": str(p)})
        p.write_text("Zero lần một", "utf-8")
        goi(tam, "POST", "/api/truoc-buoc/chia-thu-tep", tool_name="Write", tool_input={"file_path": str(p)})
        p.write_text("Zero lần hai", "utf-8")
        goi(tam, "POST", "/api/truoc-buoc/chia-thu-tep", tool_name="Write", tool_input={"file_path": str(kho.goc / "zero.db")})
    finally:
        del luot.dang_chay["thu-tep"]
    [k] = l.vet["mang"]["tep"]
    goi(tam, "POST", f"/api/tep/ban/{k['ban']}/lay-lai")
    assert p.read_text("utf-8") == "cũ"


def test_chatgpt_tra_loi_thay_thi_van_hoan_tac_duoc(tam, o, so):  # noqa: F811
    p = o / "a.txt"
    p.write_text("cũ", "utf-8")
    model.bao_nghi("", dong_co.Chon(), dong_co.TamNghi("hết lượt"))
    try:
        ghi = f"goi Write {json.dumps({'file_path': str(p), 'content': 'của ChatGPT'}, ensure_ascii=False)}"
        [k] = tam.hoi(ghi)["mang"]["tep"]
        chay = tam.hoi('goi Bash ' + json.dumps({"command": f"rm '{p.as_posix()}'", "description": "Dọn"}, ensure_ascii=False))["mang"]["tep"]
    finally:
        model._nghi.clear()
    assert not p.exists() and [x["duong"] for x in chay] == [k["duong"]]
    assert goi(tam, "POST", "/api/tep/lay-lai", ma=[chay[0]["rac"]]) and p.read_text("utf-8") == "của ChatGPT"
    goi(tam, "POST", f"/api/tep/ban/{k['ban']}/lay-lai")
    assert p.read_text("utf-8") == "cũ"


def test_lenh_may_doi_hay_xoa_tep_cung_quay_lai_duoc(tam, nao, o):
    for t in ("sửa.txt", "xoá.txt", "đọc.txt", "con/trong.txt"):
        (o / t).parent.mkdir(exist_ok=True)
        (o / t).write_text("cũ " + t, "utf-8")
    l = _Luot(nao, "t2")
    mang_tep.truoc_buoc(l, "Bash", {"command": f"cd {o.name} && echo mới > sửa.txt; rm xoá.txt; cat đọc.txt; rm -rf {o.name}/con"})
    (o / "sửa.txt").write_text("mới", "utf-8")
    (o / "xoá.txt").unlink()
    (o / "con/trong.txt").unlink()
    (o / "con").rmdir()
    mang_tep.sau_luot(l, "xong")
    ke = {k["duong"].removeprefix(o.name + "/"): k for k in l.vet["mang"]["tep"]}
    assert ke.keys() == {"sửa.txt", "xoá.txt", "con/trong.txt"} and not ban(tam, f"{o.name}/đọc.txt")
    goi(tam, "POST", f"/api/tep/ban/{ke['sửa.txt']['ban']}/lay-lai")
    goi(tam, "POST", "/api/tep/lay-lai", ma=[ke["xoá.txt"]["rac"], ke["con/trong.txt"]["rac"]])
    assert [(o / t).read_text("utf-8") for t in ("sửa.txt", "xoá.txt", "con/trong.txt")] == ["cũ sửa.txt", "cũ xoá.txt", "cũ con/trong.txt"]


def test_tep_moi_do_lenh_may_lam_ra_thi_ke_la_moi(nao, o):
    l = _Luot(nao, "t3")
    l.chu, l.buoc = "", {"1": {"tham_so": {"content": "wb.save('Lương tháng 12.xlsx')"}}, "2": {"tham_so": {}, "tep": {"duong": f"{o.name}/đã kể.txt"}}}
    mang_tep.truoc_buoc(l, "Bash", {"command": "python lap.py"})
    for t in ("Lương tháng 12.xlsx", "đã kể.txt", "của người khác.txt"):
        (o / t).write_text("x", "utf-8")
    mang_tep.sau_luot(l, "xong")
    assert l.vet["mang"]["tep"] == [{"duong": f"{o.name}/Lương tháng 12.xlsx", "moi": True}]


# ---------- hỏi về tệp đang mở ----------
def test_hoi_canh_tep_dang_mo_thi_zero_biet_tep_nao(tam, nhi, o):
    (o / "thư.md").write_text("x", "utf-8")
    ht = goi(tam, "POST", "/api/hoi-thoai")["ma"]
    hoi = lambda k, ht, **trang: k.nghe(goi(k, "POST", f"/api/hoi-thoai/{ht}/tin", chu="nhac lai", trang=trang)["tin_zero"]["ma"])[-1]["tin"]  # noqa: E731
    tin = hoi(tam, ht, tep_mo={"duong": f"{o.name}/thư.md", "doan": "đoạn đang bôi"})
    assert f"{o.name}/thư.md" in tin["chu"] and "đoạn đang bôi" in tin["chu"]
    assert goi(tam, "GET", f"/api/hoi-thoai/{ht}")["tin"][0]["chu"] == "nhac lai"  # người dùng vẫn chỉ thấy câu mình gõ
    moi = lambda: goi(tam, "POST", "/api/hoi-thoai")["ma"]  # noqa: E731
    assert "đang mở sẵn" not in hoi(tam, moi(), tep_mo={"duong": f"{o.name}/không có.md"})["chu"]
    khac = hoi(nhi, goi(nhi, "POST", "/api/hoi-thoai")["ma"], tep_mo={"duong": str(o / "thư.md")})
    assert "đang mở sẵn" not in khac["chu"]


def test_nam_nghin_tep_van_mo_nhanh(tam, o):
    with ThreadPoolExecutor(16) as nhom:
        list(nhom.map(lambda i: (o / f"tệp {i}.txt").touch(), range(5000)))
    nhanh_nhat = 9
    for _ in range(5):  # lần nhanh nhất trong năm lần: đo Zero, không đo máy đang bận việc khác
        dau = time.perf_counter()
        assert len(mo(tam, o.name)["muc"]) == 5000
        nhanh_nhat = min(nhanh_nhat, time.perf_counter() - dau)
    assert nhanh_nhat < 0.5


def test_mo_excel_vao_dung_trang_vua_ghi_va_trang_co_bieu_do(tam, o):
    from openpyxl.chart import BarChart, Reference

    from zero import ghi_vp
    dau = lambda ten: goi(tam, "GET", f"/api/tep/bang?duong={quote(o.name + '/' + ten)}")["ten"]  # noqa: E731
    ghi_vp.ghi_bang(o, o / "so.xlsx", [{"trang": "Dữ liệu", "dong": [["Món", "Ly"], ["Trà", 5]]}, {"trang": "Tổng", "dong": [["Cộng", 5]]}])
    ghi_vp.ghi_bang(o, o / "so.xlsx", [{"trang": "Tổng", "dong": [["Thêm", 6]]}])
    assert dau("so.xlsx") == "Tổng"
    wb = openpyxl.load_workbook(o / "so.xlsx")  # người ta tự sửa bằng Excel: về trang đầu như trước
    wb.save(o / "so.xlsx")
    assert dau("so.xlsx") == "Dữ liệu"
    b = wb.create_sheet("Theo món")
    for d in (["Món", "Ly"], ["Trà", 5], ["Bạc xỉu", 7]):
        b.append(d)
    hinh = BarChart()
    hinh.add_data(Reference(b, min_col=2, min_row=1, max_row=3), titles_from_data=True)
    b.add_chart(hinh, "D2")
    wb.save(o / "so.xlsx")
    assert dau("so.xlsx") == "Theo món"
