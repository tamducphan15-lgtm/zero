"""Chữ của cách làm việc trước ngày 31/12/2026 không còn hiện cho người dùng: dò chữ trong mã của trang và máy chủ, rồi mở từng trang thật mà đọc."""
import re
from pathlib import Path

from test_trang import p, trinh_duyet  # noqa: F401
from test_xung_ho import _chu_js, _chu_py

GOC = Path(__file__).parent.parent
CU = re.compile(r"bộ não|\bwiki\b|trí nhớ|chuyên gia|phòng ai\b|kho zero|văn phòng 3d|gõ `?\[\[|@tên", re.I)
DE_NGUYEN = {  # tệp → vì sao chữ đó còn trong mã mà người dùng không gặp
    "zero/so_cu.py": "bảng của sổ cũ",
    "zero/mang/thu_muc.py": "tên thư mục Wiki mà người dùng từng có, chép sang trợ lý",
    "zero/dich_nghi.py": "lọc ý nghĩ của model nói về đồ nghề của nó",
    "web/js/chinh.js": "địa chỉ trang cũ dẫn sang trang thay nó",
    "web/js/mang/tro_ly.js": "từ khoá để người quen gọi bộ não vẫn tìm ra trang Trợ lý",
}


def test_chu_trong_ma_khong_con_ten_goi_cu():
    con = {}
    for t in [*GOC.glob("web/js/**/*.js"), *GOC.glob("web/*.html"), *GOC.glob("zero/**/*.py")]:
        ten = t.relative_to(GOC).as_posix()
        if "/ngoai/" in ten or ten in DE_NGUYEN:
            continue
        chu = t.read_text("utf-8")
        chu = _chu_py(chu) if t.suffix == ".py" else _chu_js(chu) + "".join(re.findall(r"\bta: .*|\bcach: .*", chu)) if t.suffix == ".js" else chu
        if thay := CU.findall(chu):
            con[ten] = thay
    assert con == {}


def test_moi_trang_mo_ra_khong_con_ten_goi_cu(p):  # noqa: F811
    trang = p.evaluate("import('/web/js/mang.js').then((m) => m.gop.trang.map((t) => t.ma))")
    chinh = re.findall(r'\{ ma: "([\w-]+)"', (GOC / "web/js/chinh.js").read_text("utf-8"))
    assert len({*trang, *chinh}) > 20
    for ma in sorted({*trang, *chinh}):
        p.goto("/#/" + ma)
        p.wait_for_function("document.querySelector('.trang-cuon')?.innerText.trim() || document.querySelector('.soan textarea')")
        p.wait_for_load_state("networkidle")
        assert not (thay := CU.findall(p.evaluate("document.body.innerText"))), (ma, thay)
