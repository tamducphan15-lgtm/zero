"""Zero gọi mỗi người đúng cách họ đã chọn, một kiểu ở mọi trang và mọi lời máy chủ viết. Chưa chọn thì "anh chị"."""
import ast
import json
import re
from pathlib import Path

import pytest
from playwright.sync_api import expect
from test_trang import p, trinh_duyet  # noqa: F401

from zero import kho, xung_ho

GOC = Path(__file__).resolve().parents[1]
CUNG = re.compile(r"anh[ ]chị", re.I)
# Chỗ được viết sẵn "anh chị": tệp → (mấy chỗ, vì sao)
DE_NGUYEN = {
    "web/js/xung-ho.js": (3, "chính cách gọi mặc định"),
    "zero/xung_ho.py": (1, "chính cách gọi mặc định"),
    "web/js/cua.js": (4, "màn đăng nhập, chưa biết là ai"),
    "web/manifest.json": (1, "lúc cài, chưa biết là ai"),
    "web/js/goi-y.js": (3, "câu hỏi cách gọi, chỉ hỏi người chưa chọn, và phép so với mặc định"),
    "web/js/cai-dat.js": (4, "ô chọn cách gọi: từ khoá tìm, chữ mờ, và lời nói để trống thì ra gì"),
    "web/js/chay-buoc.js": (1, "nhãn ở hằng số, thay lúc vẽ"),
    "web/js/tep/xem.js": (2, "nhãn ở hằng số, thay lúc vẽ"),
    "web/js/chinh.js": (1, "câu ở trang chỉ Chủ mở được, thay lúc vẽ"),
    "web/js/khung-khach.js": (1, "nói với khách của tiệm"),
    "zero/mang/kenh_web.py": (2, "nói với khách của tiệm"),
    "zero/mang/chia_se.py": (1, "người ngoài mở liên kết"),
    "zero/mang/don_khach.py": (1, "danh sách từ xã giao của khách"),
    "zero/ghi_chu.py": (1, "danh sách từ bỏ qua"),
    "zero/hoc.py": (1, "danh sách từ bỏ qua"),
}


def _chu_js(chu: str) -> str:
    """Bỏ chú thích, và lời giới thiệu sau nút (i): khai sẵn ở `ta`, `cach`, nút đó tự thay lúc vẽ."""
    chu = re.sub(r"^\s*//.*$|(?<=[;{}),]) // .*$|/\*.*?\*/", "", chu, flags=re.M)
    chuoi = r'"(?:[^"\\\n]|\\.)*"'
    return re.sub(rf"\bta: {chuoi}|\bcach: \[(?:\s*{chuoi},?)*\s*\]", "", chu)


def _chu_py(chu: str) -> str:
    cay = ast.parse(chu)
    ghi_chu = {id(n.body[0].value) for n in ast.walk(cay) if isinstance(n, ast.Module | ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef) and n.body and isinstance(n.body[0], ast.Expr)}
    return "\n".join(n.value for n in ast.walk(cay) if isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in ghi_chu)


def test_khong_noi_nao_viet_san_anh_chi():
    dem = {}
    for t in [*(GOC / "web").rglob("*"), *(GOC / "zero").rglob("*.py")]:
        if t.suffix in (".js", ".html", ".json", ".py") and "vendor" not in t.parts:
            chu = t.read_text(encoding="utf-8")
            if so := len(CUNG.findall(_chu_py(chu) if t.suffix == ".py" else _chu_js(chu) if t.suffix == ".js" else chu)):
                dem[t.relative_to(GOC).as_posix()] = so
    assert dem == {t: so for t, (so, _) in DE_NGUYEN.items()}, "Gọi người dùng bằng anh() ở web/js/xung-ho.js hay zero/xung_ho.py. Đúng là nói với người khác thì ghi vào DE_NGUYEN kèm lý do."


@pytest.fixture
def dat_goi(tam):
    yield lambda goi: tam.goi("PUT", "/api/toi", goi=goi)
    tam.goi("PUT", "/api/toi", goi="")


I = "Trang này để làm gì"  # noqa: E741
NOI = [  # (trang, chữ phải thấy, có mở nút (i) không)
    ("bo-nao", "Chỉ {x} hỏi chéo được", False),
    ("viec", "Việc Zero làm thay {x}: làm ngay", True),
    ("cua-toi", "Việc {x} tự làm, lịch hẹn", True),
    ("tri-nho", "Điều Zero tự nhớ khi {x} nói ra", True),
    ("bai-hoc", "và điều Zero rút ra khi bị sửa. Điều về {x} thì ở Trí nhớ", True),
    ("team", "có người kiểm riêng, {x} nhận kết quả", True),
    ("quy-trinh", "thì dừng chờ {x}.", True),
    ("su-kien", "Zero tự làm việc {x} dặn sẵn", True),
    ("ky-nang", "kèm một bản mẫu {x} ưng ý", True),
    ("tep", "Điều về {x} thì cứ nói trong trò chuyện", True),
    ("nguoi", "mật khẩu của {x}, và những máy", True),
    ("cai-dat", "là tên {x} gọi khi trò chuyện", False),
]


@pytest.mark.parametrize("goi", ["anh", "chị", "bạn", "Nhiên", ""])
def test_moi_trang_goi_dung_cach_da_chon(p, dat_goi, goi):  # noqa: F811
    dat_goi(goi)
    x = goi or "anh chị"
    p.route("**/api/bang-viec/dem", lambda r: r.fulfill(json={"chay": 0, "can": 3, "toi": None}))
    p.reload()
    expect(p.locator(".soan textarea")).to_have_attribute("placeholder", f"Hôm nay Zero giúp gì cho {x}?")
    ten = {"anh": "anh Tâm", "chị": "chị Tâm", "Nhiên": "Nhiên"}.get(goi, "Tâm")
    expect(p.locator(".chao-ban h1")).to_have_text(re.compile(f", {ten}$"))
    expect(p.locator('.muc[data-trang="viec"]')).to_have_accessible_name(f"Việc: 3 việc cần {x}")
    for trang, chu, co_i in NOI:
        p.goto("/#/" + trang)
        cau = p.get_by_text(re.compile(re.escape(chu.format(x=x)))).locator("visible=true").first
        if co_i:
            p.get_by_role("button", name=I).click()
            cau = p.locator(".o-i:popover-open")
            expect(cau).to_contain_text(chu.format(x=x))
            p.keyboard.press("Escape")
        else:
            expect(cau).to_be_visible()
        if goi:
            con = p.evaluate("[...document.querySelectorAll('body *')].flatMap((e) => [...[...e.childNodes].filter((n) => n.nodeType === 3).map((n) => n.data), e.title, e.ariaLabel]).filter((t) => /anh chị/i.test(t || '') && !/Để trống thì Zero gọi là/.test(t))")
            assert con == [], trang


@pytest.mark.parametrize("goi", ["anh", "Nhiên", ""])
def test_loi_may_chu_goi_dung_cach_da_chon(tam, nhi, dat_goi, goi):
    dat_goi(goi)
    x = goi or "anh chị"
    hoa = x[0].upper() + x[1:]
    la = nhi.goi("GET", "/api/toi")["bo_nao"][0]["ma"]
    assert tam.http.get("/api/viec", headers={"x-bo-nao": la}).json()["loi"] == f"{hoa} không ở trong bộ não này."
    assert tam.goi("GET", "/api/du-an/khong-co", ma=404)["loi"] == f"Không có dự án này, hoặc {x} chưa được mời."
    assert tam.goi("GET", "/api/van-phong")[0]["mo_ta"] == f"Trợ lý của {x}"
    _, ma = tam.gui('goi mcp__pos__xoa_don {"don": "7"}')
    with tam.http.stream("GET", f"/api/tin/{ma}/dong?tu=1") as r:
        next(d for d in r.iter_lines() if json.loads(d)["kieu"] == "the")
    assert tam.goi("GET", "/api/linh-vat")["buoc"] == f"Đợi {x} bấm"
    tam.nghe(ma, bam=False)


def test_loi_moi_goi_theo_nguoi_duoc_moi_khong_theo_nguoi_moi(tam, nhi, dat_goi):
    dat_goi("anh")
    nhi.goi("PUT", "/api/toi", goi="chị")
    try:
        bo, n = tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"], nhi.goi("GET", "/api/toi")["nguoi"]["ma"]
        tam.goi("POST", f"/api/bo-nao/{bo}/nguoi", nguoi=n, vao=True)
        tam.goi("POST", "/api/du-an", ten="Tết", nguoi=[n])
        assert nhi.http.get("/api/bao", headers={"x-bo-nao": bo}).json()["ds"][0]["tieu_de"] == "Tâm mời chị vào dự án Tết"
    finally:
        nhi.goi("PUT", "/api/toi", goi="")
        tam.goi("POST", f"/api/bo-nao/{bo}/nguoi", nguoi=n, vao=False)


CACH_GOI = [  # (gõ vào, Zero gọi là, tự xưng, gọi kèm tên ở lời chào)
    ("anh", "anh", "em", "anh Tâm"), ("chị", "chị", "em", "chị Tâm"), ("Chị", "chị", "em", "chị Tâm"), ("ANH", "anh", "em", "anh Tâm"), ("cô", "cô", "cháu", "cô Tâm"), ("sếp", "sếp", "em", "sếp Tâm"),
    ("cô Ba", "cô Ba", "cháu", "cô Ba"), ("Cô Ba", "cô Ba", "cháu", "cô Ba"), ("Bống", "Bống", "mình", "Bống"), ("bạn", "bạn", "mình", "Tâm"), ("Tâm", "Tâm", "mình", "Tâm"), ("", "", "", "Tâm")]


@pytest.mark.parametrize("go, goi, xung, chao", CACH_GOI, ids=[f"{i}-{c[0]}" for i, c in enumerate(CACH_GOI)])
def test_biet_danh_viet_dung_va_xung_dung(tam, dat_goi, go, goi, xung, chao):
    dat_goi(go)
    assert tam.goi("GET", "/api/toi")["nguoi"]["goi"] == goi and xung_ho.tu_xung(goi) == xung


def test_loi_chao_goi_kem_ten_dung(p):  # noqa: F811
    ra = p.evaluate("(ds) => import('/web/js/xung-ho.js').then((m) => ds.map((goi) => m.xungTen({ goi, ten: 'Tâm' })))", [c[1] for c in CACH_GOI])
    assert ra == [c[3] for c in CACH_GOI]


def test_cach_goi_da_luu_viet_hoa_tu_truoc_cung_ra_dung(tam, dat_goi):
    n = tam.goi("GET", "/api/toi")["nguoi"]["ma"]
    kho.sua("", "nguoi", n, goi="Chị")
    assert tam.goi("GET", "/api/toi")["nguoi"]["goi"] == "chị" and xung_ho.anh(n) == "chị"
