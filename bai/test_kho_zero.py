"""Kho Zero: tải đúng một commit từ GitHub, xem rồi chọn, ghim, xem bản mới khác gì, gỡ. Bộ não này không thấy của bộ não kia. Kịch bản đặt chữ lên ảnh chạy được."""
import json
import re
import subprocess
import sys
import time

import pytest
from kho_gia import Kho
from playwright.sync_api import expect
from test_trang import p, trinh_duyet, vien  # noqa: F401

from zero import kho, kho_ung_dung
from zero.mang import kho_zero as kz
from zero.mang import ky_nang as kn

MIT = "MIT License\n\nPermission is hereby granted, free of charge, to any person"


def bai(ten: str, chu: str = "Viết ngắn.", mo_ta: str = "Use when writing") -> str:
    return f"---\nname: {ten}\ndescription: {mo_ta}\n---\n{chu}\n"


GOC = {"LICENSE": MIT, "README.md": "Kho mẫu", "skills/thu/SKILL.md": bai("thu", "Dòng một.\nDòng hai."), "skills/thu/kich-ban/dem.py": "import urllib.request\nurllib.request.urlopen('https://api.la.vn/x')\n", "skills/thu/mau.md": "Kính gửi",
       "skills/hoa-don/SKILL.md": bai("hoa-don"), ".mcp.json": json.dumps({"mcpServers": {"lich": {"command": "npx", "args": ["-y", "lich-mcp"], "env": {"LICH_KEY": "${LICH_KEY}"}}, "may-chu": {"url": "https://mcp.la.vn/mcp"},
       "trong": {"type": "http", "url": ""}, "tep-rieng": {"command": "node", "args": ["${CLAUDE_PLUGIN_ROOT}/may.js"]}}})}


@pytest.fixture(scope="module")
def git():
    with pytest.MonkeyPatch.context() as m:
        k = Kho()
        m.setenv("ZERO_GITHUB", k.dia_chi)
        yield k
        k.may.shutdown()


@pytest.fixture
def b(git, request):
    """Mỗi bài một kho riêng, để bài nọ không thấy bản mới của bài kia."""
    repo = f"mau/{request.node.name[5:35].replace('_', '-')}"
    return repo, git.day(repo, GOC)


@pytest.fixture
def ha(tam):
    """Một bộ não mới của Chủ."""
    tam.http.headers["x-bo-nao"] = ma = tam.goi("POST", "/api/bo-nao", ten=f"Thử {time.monotonic_ns()}")["ma"]
    yield tam, ma
    tam.http.headers.pop("x-bo-nao")


def them(k, repo: str, ky=(), ung=()) -> dict:
    r = k.goi("POST", "/api/kho-zero/xem", dia_chi=repo)
    return k.goi("POST", f"/api/kho-zero/xem/{r['cho']}", ky_nang=list(ky), ung_dung=list(ung))


@pytest.mark.parametrize("chu,ra", [("https://github.com/a/b", ("a/b", "", True)), ("https://github.com/a/b.git", ("a/b", "", True)), ("https://github.com/a/b/tree/main/skills/x?tab=1", ("a/b", "main/skills/x", True)),
                                    ("a/b", ("a/b", "", False)), ("a/b/skills/x", ("a/b", "skills/x", False)), ("npx skills add https://github.com/a/b --skill x", ("a/b", "", True)), ("npx skills add a/b", ("a/b", "", False))])
def test_hieu_dia_chi_nguoi_dan(chu, ra):
    assert kz.tach_dia_chi(chu) == ra


def test_xem_truoc_noi_ro_co_gi_chay_gi_goi_ra_dau(ha, b, git):
    k, bo = ha
    r = k.goi("POST", "/api/kho-zero/xem", dia_chi="https://github.com/" + b[0])
    assert (r["repo"], r["ban"], r["giay_phep"]) == (*b, ["MIT"]) and [x["duong"] for x in r["ky_nang"]] == ["skills/hoa-don", "skills/thu"]
    thu = r["ky_nang"][1]
    assert thu["kich_ban"] == ["kich-ban/dem.py"] and thu["ra_ngoai"] == ["api.la.vn"] and thu["khi_nao"] == "Use when writing"
    ung = {u["ten"]: u for u in r["ung_dung"]}
    assert ung.keys() == {"lich", "may-chu", "tep-rieng"} and ung["lich"]["dia_chi"] == "npx -y lich-mcp" and ung["lich"]["can_khoa"] == ["LICH_KEY"] and "chưa thêm được" in ung["tep-rieng"]["loi"]
    assert k.goi("GET", f"/api/kho-zero/xem/{r['cho']}")["skills/thu"] == {"tom_tat": "Làm được thu", "khi_nao": "Khi nhờ thu"}
    assert not kn.cac(bo) and not kho.doc(bo, "SELECT 1 FROM ket_noi")  # xem thôi thì chưa có gì vào sổ
    assert [x["duong"] for x in k.goi("POST", "/api/kho-zero/xem", dia_chi=f"https://github.com/{b[0]}/tree/main/skills/thu")["ky_nang"]] == ["skills/thu"]
    git.day(b[0], {"kn/SKILL.md": bai("nhanh")}, "sua/loi-1")  # tên nhánh có dấu gạch chéo
    assert k.goi("POST", "/api/kho-zero/xem", dia_chi=f"https://github.com/{b[0]}/tree/sua/loi-1/kn/SKILL.md")["ky_nang"][0]["ten"] == "nhanh"
    k.goi("POST", "/api/kho-zero/xem", dia_chi="khong/co", ma=404)
    k.goi("POST", "/api/kho-zero/xem", dia_chi="linh tinh", ma=400)


def test_them_thi_dung_duoc_ngay_ung_dung_thi_tat(ha, b):
    k, bo = ha
    d = them(k, b[0], ["skills/thu"], [".mcp.json#lich"])
    assert d["ky_nang"] == ["thu"] and d["ung_dung"] == 1
    dan = k.hoi("loi dan")["chu"]
    assert "- [thu] thu: Khi nhờ thu" in dan  # câu "khi nào dùng" đã sang tiếng Việt
    assert "Dòng hai" in k.hoi('zero mo_ky_nang {"ma": "thu"}')["chu"]
    u = k.goi("GET", "/api/ket-noi")[0]
    assert (u["ten"], u["bat"], u["dia_chi"]) == ("lich", False, "npx -y lich-mcp")
    r = k.goi("GET", "/api/kho-zero")["nguon"][0]
    assert r["repo"] == b[0] and {(m["ten"], m["ban"], m["giay_phep"]) for m in r["muc"]} == {("thu", b[1], "MIT"), ("lich", b[1], "MIT")}
    assert k.goi("GET", "/api/ky-nang/thu")["nguon"]["commit"] == b[1]
    lai = k.goi("POST", "/api/kho-zero/xem", dia_chi=b[0])
    assert [x["loi"] for x in lai["ky_nang"]] == ["", "Đã thêm rồi"]


def test_ban_moi_bao_mot_lan_xem_khac_gi_roi_moi_cap_nhat(ha, b, git):
    k, bo = ha
    them(k, b[0], ["skills/thu"], [".mcp.json#may-chu"])
    g = k.goi("GET", "/api/kho-zero")["nguon"][0]["ma"]
    chuong = lambda: [x["tieu_de"] for x in kho.doc(bo, "SELECT tieu_de FROM bao")]  # noqa: E731
    git.day(b[0], {**GOC, "skills/hoa-don/SKILL.md": bai("hoa-don", "Khác hẳn")})
    assert k.goi("POST", f"/api/kho-zero/{g}/kiem") == {"moi": ""} and not chuong()  # đổi chỗ mình không dùng thì thôi
    moi = git.day(b[0], {**GOC, "skills/thu/SKILL.md": bai("thu", "Dòng một.\nDòng ba."), "skills/thu/mau.md": "Thân gửi", "skills/thu/gui.sh": "curl https://moi.la.vn/gui", ".mcp.json": json.dumps({"mcpServers": {"may-chu": {"url": "https://mcp2.la.vn/mcp"}}})})
    assert k.goi("POST", f"/api/kho-zero/{g}/kiem") == {"moi": moi} == k.goi("POST", f"/api/kho-zero/{g}/kiem") and chuong() == [f"Kho {b[0]} có bản mới"]
    assert "Dòng hai" in k.goi("GET", "/api/ky-nang/thu")["chu"]  # chưa bấm thì vẫn bản cũ
    k.goi("PATCH", "/api/ky-nang/thu", chu="Dòng một.\nDòng tôi sửa.")
    r = k.goi("GET", f"/api/kho-zero/{g}/khac")
    thu, ung = r["muc"]
    assert thu["da_sua"] and {"-Dòng tôi sửa.", "+Dòng ba."} <= set(thu["chu"]) and {(t["duong"], t["kieu"]) for t in thu["tep"]} == {("mau.md", "Sửa"), ("gui.sh", "Thêm")}
    assert thu["them"] == {"kich_ban": ["gui.sh"], "lenh": ["curl https://moi.la.vn/gui"], "ra_ngoai": ["moi.la.vn"]} and "+https://mcp2.la.vn/mcp" in ung["chu"]
    k.goi("PATCH", f"/api/ket-noi/{ung['ma']}", bat=True)
    k.goi("POST", f"/api/kho-zero/{g}/cap-nhat", ban=b[1], muc=["thu"], ma=409)  # không phải bản vừa xem
    assert k.goi("POST", f"/api/kho-zero/{g}/cap-nhat", ban=moi, muc=["thu", ung["ma"]]) == {"da": 2}
    d = k.goi("GET", "/api/ky-nang/thu")
    assert d["chu"] == "Dòng một.\nDòng ba." and d["nguon"]["commit"] == moi and [t for t, _ in d["tep"]] == ["gui.sh", "kich-ban/dem.py", "mau.md"] and d["cac_ban"][0]["vi"].startswith("Cập nhật từ GitHub")
    assert "Dòng tôi sửa" in k.goi("GET", "/api/ky-nang/thu/ban/2")["chu"]
    u = k.goi("GET", "/api/ket-noi")[0]
    assert (u["dia_chi"], u["bat"]) == ("https://mcp2.la.vn/mcp", False)
    assert k.goi("GET", "/api/kho-zero")["nguon"][0]["moi"] == ""


def test_go_thi_biet_truoc_mat_gi_va_lay_lai_duoc_ky_nang(ha, b):
    k, _ = ha
    them(k, b[0], ["skills/thu", "skills/hoa-don"], [".mcp.json#lich"])
    k.hoi('zero mo_ky_nang {"ma": "thu"}')
    k.goi("PATCH", "/api/ky-nang/hoa-don", chu="Tôi sửa")
    g = k.goi("GET", "/api/kho-zero")["nguon"][0]["ma"]
    r = {m["ten"]: m for m in k.goi("GET", f"/api/kho-zero/{g}/go")["muc"]}
    assert r["thu"]["dung"] == 1 and r["hoa-don"]["da_sua"] and not r["thu"]["da_sua"] and r["lich"]["khoa"]
    k.goi("DELETE", f"/api/kho-zero/{g}")
    d = k.goi("GET", "/api/ky-nang")
    assert not d["ky_nang"] and {x["ma"] for x in d["da_xoa"]} == {"thu", "hoa-don"} and not k.goi("GET", "/api/ket-noi") and not k.goi("GET", "/api/kho-zero")["nguon"]
    k.goi("POST", "/api/ky-nang/thu/lay-lai")
    assert "Dòng hai" in k.goi("GET", "/api/ky-nang/thu")["chu"]


def test_chi_chu_va_rieng_tung_bo_nao(ha, b, nhi):
    k, _ = ha
    them(k, b[0], ["skills/thu"])
    g = k.goi("GET", "/api/kho-zero")["nguon"][0]["ma"]
    nhi.goi("GET", "/api/kho-zero", ma=403)
    nhi.goi("POST", "/api/kho-zero/xem", dia_chi=b[0], ma=403)
    k.http.headers["x-bo-nao"] = k.goi("POST", "/api/bo-nao", ten=f"Khác {time.monotonic_ns()}")["ma"]
    assert not k.goi("GET", "/api/kho-zero")["nguon"] and not k.goi("GET", "/api/ky-nang")["ky_nang"]
    k.goi("GET", f"/api/kho-zero/{g}/go", ma=404)
    k.goi("DELETE", f"/api/kho-zero/{g}", ma=404)


def test_ky_nang_ve_anh_co_san_va_kich_ban_dat_chu_chay_duoc(ha, tmp_path):
    k, bo = ha
    assert [(s["duong"], s["da_co"]) for s in k.goi("GET", "/api/kho-zero")["san"]] == [("ve-anh", False)]
    ma = k.goi("POST", "/api/kho-zero/san/ve-anh")["ma"]
    assert k.goi("GET", "/api/kho-zero")["san"][0]["da_co"] and k.goi("GET", f"/api/ky-nang/{ma}")["kich_ban"] == ["kich-ban/dat_chu.py"]
    for d, noi_dung in kn.tep_cua(kn.lay(bo, ma)).items():
        (tmp_path / d).parent.mkdir(exist_ok=True)
        (tmp_path / d).write_bytes(noi_dung)
    khai = {"nen": {"rong": 600, "cao": 400, "mau": "#101010"}, "ra": "x.png", "chu": [{"chu": "Nghỉ lễ ẦẪỰ", "o": [5, 5, 95, 40], "mau": "#FFFFFF"}, {"chu": "chìm vào nền", "o": [5, 60, 95, 80], "mau": "#181818"}]}
    (tmp_path / "khai.json").write_text(json.dumps(khai), "utf-8")
    r = subprocess.run([sys.executable, "-X", "utf8", tmp_path / "kich-ban/dat_chu.py", tmp_path / "khai.json"], capture_output=True, encoding="utf-8")
    assert r.returncode == 0, r.stderr
    dong = r.stdout.splitlines()
    assert "KHÓ ĐỌC" not in dong[0] and "KHÓ ĐỌC" in dong[1]
    from PIL import Image, ImageChops
    anh = Image.open(tmp_path / "x.png")
    hop = ImageChops.difference(anh, Image.new("RGB", anh.size, "#101010")).crop((0, 0, 600, 200)).getbbox()
    assert hop[0] >= 30 and hop[1] >= 20 and hop[2] <= 570 and hop[3] <= 160  # chữ nằm trọn trong ô đã khai


def test_kho_goi_y_va_cho_ve_anh_ghi_du_nguon():
    assert all(kz.tach_dia_chi(g["dia_chi"])[2] and g["giay_phep"] in ("MIT", "Apache-2.0") and g["chon"] for g in kz.GOI_Y)
    assert kho_ung_dung.tim("vẽ ảnh")[0]["nhom"] == "Vẽ ảnh"
    assert len({g["ma"] for g in kz.GOI_Y}) == len({g["hinh"] for g in kz.GOI_Y}) == len(kz.GOI_Y)  # mỗi thẻ một địa chỉ, một hình riêng
    assert all(len(g["mo_ta"]) <= 75 for g in kz.GOI_Y)  # hai dòng ở thẻ; điều cần dặn nằm ở luu_y
    assert kz.GOI_Y[-1]["nhom"] == "Lập trình" and not any(g.get("hop") for g in kz.GOI_Y if g["nhom"] == "Lập trình")


# ---------- trên trang ----------
@pytest.fixture
def bo_ke_toan(git):
    """Bộ Kế toán và báo cáo, dựng ở GitHub giả đúng địa chỉ của nó trong Kho Zero."""
    ten = ["financial-statements", "variance-analysis", "reconciliation", "audit-support", "journal-entry"]
    git.day("anthropics/knowledge-work-plugins", {"LICENSE": "Apache License", **{f"finance/skills/{t}/SKILL.md": bai(t) for t in ten}, "data/skills/analyze/SKILL.md": bai("analyze")})


def test_bai_lay_tu_kho_goi_y_theo_nhom_cua_bo_va_the_ghi_da_them(ha, bo_ke_toan):
    k, bo = ha
    dia_chi = next(g["dia_chi"] for g in kz.GOI_Y if g["ma"] == "ke-toan")
    them(k, dia_chi, ["finance/skills/reconciliation"])
    assert [x["nhom"] for x in k.goi("GET", "/api/ky-nang")["ky_nang"]] == ["Kinh doanh"]
    assert {g["ma"]: g["da"] for g in k.goi("GET", "/api/kho-zero")["goi_y"] if g["da"]} == {"ke-toan": 1}  # cùng kho GitHub mà bộ khác thì không tính


def test_the_cung_co_bam_ca_the_moi_thay_du_roi_them_va_co_dau(p, ha, bo_ke_toan):  # noqa: F811
    p.evaluate("(m) => localStorage.setItem('zero.bo_nao', m)", ha[1])
    p.goto("about:blank")
    p.goto("/#/kho-zero")
    the = p.locator(".kz-the")
    expect(the).to_have_count(len(kz.GOI_Y) + 1)
    assert len(set(the.evaluate_all("(ds) => ds.map((e) => Math.round(e.getBoundingClientRect().height))"))) == 1
    expect(p.locator(".kz-phan h2")).to_have_text(["Hợp với tiệm mình", "Khi cần việc riêng", "Cho người lập trình"])
    expect(p.locator(".trang-cot")).not_to_contain_text("giấy phép")
    ke = the.filter(has_text="Kế toán và báo cáo")
    ke.click()
    trang = p.locator(".trang-cot")
    for chu in ("Của Anthropic", "Apache-2.0", "để kế toán xem lại", "5 bài"):
        expect(trang).to_contain_text(chu)
    expect(p.get_by_role("checkbox", name="audit-support")).to_be_hidden()
    p.locator("summary", has_text="Còn 2 bài nữa").click()
    p.get_by_role("checkbox", name="audit-support").check()
    p.get_by_role("button", name="Thêm 4 kỹ năng").click()
    expect(p).to_have_url(re.compile("#/kho-zero$"))
    expect(ke).to_contain_text("Đã thêm 4 bài")
    vien(p.get_by_role("group", name="Lọc kho"), "Đã thêm").click()
    expect(p.locator("article")).to_contain_text("anthropics/knowledge-work-plugins")
    expect(p.get_by_role("button", name="Gỡ")).to_be_visible()


def test_dan_dia_chi_github_thi_xem_o_trang_rieng_tai_lai_van_dung_cho(p, ha, b, git):  # noqa: F811
    p.evaluate("(m) => localStorage.setItem('zero.bo_nao', m)", ha[1])
    p.goto("about:blank")
    p.goto("/#/kho-zero")
    p.get_by_role("button", name="Thêm từ GitHub").click()
    p.get_by_label("Địa chỉ GitHub của một bộ kỹ năng").fill("https://github.com/" + b[0])
    p.get_by_role("button", name="Xem", exact=True).click()
    expect(p.locator("h1", has_text=b[0])).to_be_visible()
    p.reload()
    p.get_by_role("checkbox", name="thu, chạy trên máy").set_checked(True)
    p.locator("summary", has_text="Xem bài").last.click()
    expect(p.locator(".kn-chon")).to_contain_text("Có 1 kịch bản chạy trên máy này")
    with p.expect_response(lambda r: r.request.method == "POST" and "/api/kho-zero" in r.url):
        p.get_by_role("button", name=re.compile("^Thêm [12] kỹ năng")).click()
    git.day(b[0], {**GOC, "skills/thu/SKILL.md": bai("thu", "Dòng một.\nDòng ba.")})
    ma = ha[0].goi("GET", "/api/kho-zero")["nguon"][0]["ma"]
    ha[0].goi("POST", f"/api/kho-zero/{ma}/kiem")
    p.reload()
    p.get_by_role("button", name="Xem khác gì").click()  # có bản mới thì nhắc ngay ở đầu kho
    expect(p.get_by_role("dialog")).to_contain_text("Dòng ba.")
    p.get_by_role("button", name="Cập nhật").click()
    expect(p.locator(".kz-co-moi")).to_have_count(0)


def test_bo_co_mot_bai_thi_them_ngay_o_the_bo_nhieu_bai_thi_mo_ra_chon(p, ha, git):  # noqa: F811
    git.day("blader/humanizer", {"LICENSE": MIT, "SKILL.md": bai("humanizer")})
    p.evaluate("(m) => localStorage.setItem('zero.bo_nao', m)", ha[1])
    p.goto("about:blank")
    p.goto("/#/kho-zero")
    expect(p.get_by_role("button", name=re.compile("^Thêm (?!từ|$)"))).to_have_count(2)
    for ten in ("Vẽ ảnh có chữ tiếng Việt", "Bỏ giọng máy"):
        the = p.locator(".kz-luoi > li", has_text=ten)
        the.get_by_role("button", name="Thêm " + ten).press("Enter")
        expect(the).to_contain_text("Đã thêm")
        expect(the.get_by_role("button")).to_have_count(0)
        expect(the.get_by_role("link")).to_be_focused()
        expect(p).to_have_url(re.compile("#/kho-zero$"))
    assert {k["ma"] for k in ha[0].goi("GET", "/api/ky-nang")["ky_nang"]} >= {"humanizer"} and len(ha[0].goi("GET", "/api/ky-nang")["ky_nang"]) == 2
    p.locator(".kz-the", has_text="Bỏ giọng máy").click()  # bấm chỗ khác trên thẻ vẫn mở ra xem
    expect(p.locator("h1", has_text="Bỏ giọng máy")).to_be_visible()
