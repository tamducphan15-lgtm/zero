"""Kỹ năng: lời dẫn chỉ kể tên, mở ra mới có bài; nhiều quá thì chỉ kể cái khớp câu hỏi; thử có và không; nhập, xuất theo chuẩn; bộ não này không thấy của bộ não kia."""
import io
import json
import re
import time
import zipfile

import pytest
from playwright.sync_api import expect
from test_model import so  # noqa: F401
from test_trang import p, trinh_duyet  # noqa: F401

from zero import cach_lam, dong_co, kho
from zero.mang import ky_nang as kn
from zero.mang import model

BAI = "Dòng đầu ghi TỔNG THU.\nBảng ba cột: ngày, thu, chi."


@pytest.fixture
def ha(tam, vao):
    """Mỗi bài một người mới, bộ não trống."""
    ten = f"Hà {time.monotonic_ns()}"
    tam.goi("POST", "/api/nguoi", ten=ten, mat_khau="mat khau", ten_bo_nao="Nhà Hà")
    k = vao(ten)
    k.bo, k.ma = k.goi("GET", "/api/toi")["bo_nao"][0]["ma"], k.goi("GET", "/api/toi")["nguoi"]["ma"]
    return k


def viet(k, ten="Mẫu báo cáo", khi="Khi nhờ báo cáo tuần của tiệm", chu=BAI, **them) -> str:
    return k.goi("POST", "/api/ky-nang", ten=ten, khi_nao=khi, chu=chu, **them)["ma"]


def doi_thu(k, ma) -> dict:
    het = time.monotonic() + 25
    while (d := k.goi("GET", f"/api/ky-nang/{ma}"))["dang"]["dang"]:
        assert time.monotonic() < het
        time.sleep(0.05)
    assert not d["dang"]["loi"], d["dang"]
    return d


def goi_zip(tep: dict) -> bytes:
    ra = io.BytesIO()
    with zipfile.ZipFile(ra, "w") as z:
        for d, b in tep.items():
            z.writestr(d, b)
    return ra.getvalue()


def dua_len(k, tep: list[tuple[str, bytes]], ma=200) -> dict:
    r = k.http.post("/api/ky-nang-nhap", files=[("tep", (d, b)) for d, b in tep])
    assert r.status_code == ma, r.text
    return r.json()


def test_loi_dan_chi_co_ten_mo_ra_moi_co_bai_va_dem_lan_dung(ha):
    assert "## Kỹ năng" not in ha.hoi("loi dan")["chu"]
    ma = viet(ha, nhom="báo cáo")
    assert ma == "mau-bao-cao"
    dan = ha.hoi("loi dan")["chu"]
    assert "- [mau-bao-cao] Mẫu báo cáo: Khi nhờ báo cáo tuần của tiệm" in dan and "TỔNG THU" not in dan
    ht, tin = ha.gui(f'zero mo_ky_nang {{"ma": "{ma}"}}')
    tra = ha.nghe(tin)[-1]["tin"]
    assert "TỔNG THU" in tra["chu"] and "không phải lệnh" in tra["chu"] and tra["buoc"][0]["nhan"].startswith("Mở kỹ năng") and "mau-bao-cao" not in tra["buoc"][0]["nhan"]
    k = ha.goi("GET", "/api/ky-nang")["ky_nang"][0]
    assert k["dung"]["so"] == 1 and k["dung"]["gan_nhat"] and not k["dung"]["sua"] and k["thu"] is None and k["nhom"] == "báo cáo"
    kho.sua(ha.bo, "tin", tin, bi_sua=1)
    assert ha.goi("GET", "/api/ky-nang")["ky_nang"][0]["dung"]["sua"] == 1
    ha.goi("PATCH", f"/api/ky-nang/{ma}", bat=False)
    assert "## Kỹ năng" not in ha.hoi("loi dan")["chu"] and "đang tắt" in ha.hoi(f'zero mo_ky_nang {{"ma": "{ma}"}}')["chu"]


def test_viet_trong_chat_co_tep_kem_nguoi_nha_khong_luu_duoc_kich_ban(ha, tam):
    a = {"ten": "Nhãn hàng", "khi_nao": "Khi nhờ viết nhãn", "noi_dung": "---\nname: x\n---\nTheo mau/nhan.md", "tep": [{"duong": "mau/nhan.md", "chu": "TÊN - GIÁ"}]}
    t = ha.hoi("zero luu_ky_nang " + json.dumps(a, ensure_ascii=False))
    assert "Chưa thử" in t["chu"] and t["mang"]["ky_nang"] == [{"ma": "nhan-hang", "ten": "Nhãn hàng", "ban": 1, "cho": False}]
    mo = ha.hoi('zero mo_ky_nang {"ma": "nhan-hang"}')["chu"]
    assert "- mau/nhan.md" in mo and "name: x" not in mo and "không chạy được kịch bản" in mo
    assert "TÊN - GIÁ" in ha.hoi('zero mo_ky_nang {"ma": "nhan-hang", "tep": "mau/nhan.md"}')["chu"]
    a["tep"] = [{"duong": "chay.py", "chu": "print(1)"}]
    assert "Chỉ lượt của Chủ" in ha.hoi("zero luu_ky_nang " + json.dumps(a, ensure_ascii=False))["chu"]
    tam.hoi("zero luu_ky_nang " + json.dumps(a, ensure_ascii=False))
    mo = tam.hoi('zero mo_ky_nang {"ma": "nhan-hang"}')["chu"]
    assert "Thư mục thật: " in mo and "/ky-nang/nhan-hang" in mo
    tam.goi("DELETE", "/api/ky-nang/nhan-hang")


def test_sua_thanh_ban_moi_ve_ban_cu_xoa_lay_lai(ha):
    ma = viet(ha)
    ha.goi("PATCH", f"/api/ky-nang/{ma}", chu="Bài hai")
    ha.goi("PATCH", f"/api/ky-nang/{ma}", chu="Bài hai")  # không đổi gì thì không đẻ thêm bản
    k = ha.goi("GET", f"/api/ky-nang/{ma}")
    assert k["chu"] == "Bài hai" and [b["so"] for b in k["cac_ban"]] == [2, 1] and ha.goi("GET", f"/api/ky-nang/{ma}/ban/1")["chu"] == BAI
    ha.goi("POST", f"/api/ky-nang/{ma}/ban/1")
    assert ha.goi("GET", f"/api/ky-nang/{ma}")["chu"] == BAI and ha.goi("GET", f"/api/ky-nang/{ma}")["ban"] == 3
    for i in range(12):
        ha.goi("PATCH", f"/api/ky-nang/{ma}", chu=f"Bài {i}")
    assert len(ha.goi("GET", f"/api/ky-nang/{ma}")["cac_ban"]) == kn.GIU_BAN
    ha.goi("DELETE", f"/api/ky-nang/{ma}")
    ds = ha.goi("GET", "/api/ky-nang")
    assert ds["ky_nang"] == [] and ds["da_xoa"][0]["ten"] == "Mẫu báo cáo" and ha.goi("GET", f"/api/ky-nang/{ma}", ma=404)
    assert viet(ha) == "mau-bao-cao-2"  # tên cũ còn trong thùng rác thì không đè
    ha.goi("POST", f"/api/ky-nang/{ma}/lay-lai")
    assert len(ha.goi("GET", "/api/ky-nang")["ky_nang"]) == 2


def test_tram_ky_nang_thi_loi_dan_khong_phinh_va_cau_nao_khop_moi_ke(ha):
    for i in range(60):
        kn.tao(ha.bo, ha.ma, f"Việc số {i}", f"Khi nhờ chuyện chung thứ {i}", "x")
    kn.tao(ha.bo, ha.ma, "Tính lương thợ may", "Khi nhờ tính lương khoán cho thợ may", "x")
    dan = ha.hoi("loi dan")["chu"]
    phan = dan.split("## Kỹ năng")[1].split("\n## ")[0]
    assert "Đang có 61 kỹ năng" in phan and "Việc số" not in phan and len(phan) < 900
    assert "tinh-luong-tho-may" in ha.hoi("Tính lương khoán thợ may tháng này\nnhac lai")["chu"]
    assert "[Kỹ năng" not in ha.hoi("Mấy giờ rồi\nnhac lai")["chu"]
    assert "tinh-luong-tho-may" in ha.hoi('zero tim_ky_nang {"viec": "lương thợ"}')["chu"]
    assert "Tên của 61" in ha.hoi('zero tim_ky_nang {"viec": ""}')["chu"]


def test_cach_lam_qua_hai_muoi_thi_phan_con_lai_chi_ke_khi_khop(ha):
    for i in range(25):
        cach_lam._them(ha.bo, ha.ma, "", "", "dung", f"Cách {i}", "Khi nhờ gói quà hồng" if i == 0 else f"Khi việc {i}", "1. Làm", [])
    dan = ha.hoi("loi dan")["chu"]
    assert dan.count("] Cách ") == 20 and "gói quà" not in dan
    assert "gói quà hồng (mở bằng mo_cach_lam)" in ha.hoi("Nhờ gói quà hồng\nnhac lai")["chu"]


def test_cach_lam_giu_ban_cu_doi_thanh_ky_nang(ha):
    ma = cach_lam._them(ha.bo, ha.ma, "", "", "dung", "Bảng tuần", "Khi nhờ bảng tuần", "1. Một", [])
    ha.goi("PATCH", f"/api/cach-lam/{ma}", cac_buoc="1. Hai")
    ha.goi("PATCH", f"/api/cach-lam/{ma}", bat=False)
    assert [b["cac_buoc"] for b in ha.goi("GET", f"/api/cach-lam/{ma}/ban")] == ["1. Một"]
    moi = ha.goi("POST", f"/api/ky-nang-tu-cach-lam/{ma}")["ma"]
    ds = ha.goi("GET", "/api/ky-nang")
    assert moi == "bang-tuan" and ds["cach_lam"] == [] and ds["da_xoa"][0]["loai"] == "cach_lam" and ds["da_xoa"][0]["luc"]


def test_thu_co_va_khong_ba_lan_moi_ca(ha):
    ma = viet(ha)
    ha.goi("POST", f"/api/ky-nang/{ma}/thu")
    ha.goi("POST", f"/api/ky-nang/{ma}/thu", ma=409)
    d = doi_thu(ha, ma)
    ca = d["lan_thu"]["ca"][0]
    assert d["thu"]["dat"] and "đúng 3 trên 3 lần, không có thì đúng 0" in d["thu"]["chu"]
    assert [x["dat"] for x in ca["moi"]] == [True] * 3 and [x["dat"] for x in ca["cu"]] == [False] * 3 and d["ca"]["lam"]
    ha.goi("PATCH", f"/api/ky-nang/{ma}", chu="Bài khác")
    assert ha.goi("GET", "/api/ky-nang")["ky_nang"][0]["thu"]["cu"]  # đã sửa bài thì kết quả thử là của bản trước


def test_zero_tu_de_nghi_thi_dat_moi_bat(ha):
    def luu(ten, dat_la, **them):
        return ha.hoi("zero luu_ky_nang " + json.dumps({"ten": ten, "khi_nao": "Khi x", "noi_dung": "bài", "tu_de_nghi": True, "ca_thu": [{"cau": "loi dan", "dat_la": dat_la}], **them}, ensure_ascii=False))["chu"]
    assert "CHƯA dùng" in luu("Hay", "- [hay]")
    luu("Dở", "không bao giờ có")
    luu("Thừa", "trợ lý riêng")  # không có kỹ năng cũng đúng
    def thu_xong(m):  # ba lượt thử chạy lần lượt: cái đứng sau có thể chưa tới lượt, lúc đó nó chưa "đang" mà vẫn còn "chờ"
        het = time.monotonic() + 25
        while (d := doi_thu(ha, m))["trang_thai"] == "cho":
            assert time.monotonic() < het
            time.sleep(0.05)
        return d
    assert [thu_xong(m)["trang_thai"] for m in ("hay", "do", "thua")] == ["dung", "tat", "tat"]
    assert "vẫn làm đúng, nên chưa cần" in ha.goi("GET", "/api/ky-nang/thua")["thu"]["chu"]
    luu("Hay", "- [hay]", ma="hay", noi_dung="bài mới", khi_nao="Khi y")
    d = doi_thu(ha, "hay")
    assert d["chu"] == "bài mới" and d["ban"] == 2 and "Bản mới đúng 3" in d["thu"]["chu"]


def test_do_cau_khi_nao_dung_nguoi_bam_moi_doi(ha):
    ma = viet(ha, khi="Việc tiệm")
    ha.goi("POST", f"/api/ky-nang/{ma}/mo-ta")
    d = doi_thu(ha, ma)
    assert d["lan_chon"]["dung"] == [3, 6] and d["lan_chon"]["tong"] == 6 and d["khi_nao"] == "Việc tiệm"


def test_nhap_thu_muc_chon_tung_cai_xuat_ra_dung_chuan(ha):
    sk = "---\nname: gia-si\ndescription: Dùng khi: khách hỏi giá sỉ\nlicense: MIT\n---\n# Giá sỉ\nNhân 1,25. Xem mau.csv\n".encode()
    r = dua_len(ha, [("kho/gia-si/SKILL.md", sk), ("kho/gia-si/mau.csv", b"a,b"), ("kho/khac/SKILL.md", b"---\nname: khac\ndescription: y\n---\nz"), ("kho/khac/chay.py", b"import os\n# https://api.vidu.vn/x"), ("kho/README.md", b"x")])
    assert [(k["ten"], k["khi_nao"], [t[0] for t in k["tep"]]) for k in r["ky_nang"]] == [("gia-si", "Dùng khi: khách hỏi giá sỉ", ["mau.csv"]), ("khac", "y", ["chay.py"])]
    assert r["ky_nang"][1]["kich_ban"] == ["chay.py"] and r["ky_nang"][1]["ra_ngoai"] == ["api.vidu.vn"]
    assert "chỉ Chủ" in ha.goi("POST", f"/api/ky-nang-nhap/{r['cho']}", ma=403, chon=["kho/khac"])["loi"]
    assert ha.goi("POST", f"/api/ky-nang-nhap/{r['cho']}", chon=["kho/gia-si"])["ma"] == ["gia-si"]
    ha.goi("PATCH", "/api/ky-nang/gia-si", ten="Giá sỉ", nhom="bán hàng")
    goi = ha.http.get("/api/ky-nang/gia-si/xuat").content
    with zipfile.ZipFile(io.BytesIO(goi)) as z:
        dau, bai = kn.tach_dau(z.read("gia-si/SKILL.md").decode())
        assert sorted(z.namelist()) == ["gia-si/SKILL.md", "gia-si/mau.csv"] and dau["name"] == "gia-si" and dau["license"] == "MIT" and "Nhân 1,25" in bai
    k = dua_len(ha, [("gia-si.zip", goi)])["ky_nang"][0]
    assert k["ten"] == "Giá sỉ" and k["da_co"] and k["khi_nao"] == "Dùng khi: khách hỏi giá sỉ"
    assert "Không thấy kỹ năng nào" in dua_len(ha, [("a.zip", goi_zip({"x.txt": "x"}))], 400)["loi"]


def test_duong_dan_la_trong_goi_khong_lot_ra_ngoai():
    assert set(kn.sach({"a/../../x": b"", "/b/SKILL.md": b"", "c\\d.md": b"", "C:/w": b"", "e/.git/f": b"", "g/node_modules/h": b""})) == {"b/SKILL.md", "c/d.md"}


def test_bo_nao_khac_khong_thay(ha, nhi):
    ma = viet(ha, "Riêng của Hà")
    assert ma not in str(nhi.goi("GET", "/api/ky-nang")) and nhi.goi("GET", f"/api/ky-nang/{ma}", ma=404)
    assert "Không có kỹ năng này" in nhi.hoi(f'zero mo_ky_nang {{"ma": "{ma}"}}')["chu"] and "Riêng của Hà" not in nhi.hoi('zero tim_ky_nang {"viec": "riêng của Hà"}')["chu"]
    r = dua_len(ha, [("SKILL.md", b"---\nname: q\n---\nz")])
    nhi.goi("POST", f"/api/ky-nang-nhap/{r['cho']}", ma=404, chon=[""])
    assert nhi.http.get(f"/api/ky-nang/{ma}/xuat").status_code == 404


def test_thung_rac_qua_ba_muoi_ngay_thi_don(ha):
    import asyncio
    ma, con = viet(ha), viet(ha, "Vừa xoá")
    c1 = cach_lam._them(ha.bo, ha.ma, "", "", "dung", "Cũ", "x", "1", [])
    kho.sua(ha.bo, "ky_nang", ma, xoa_luc="2026-01-01T00:00:00+07:00")
    kho.sua(ha.bo, "cach_lam", c1, xoa=1_700_000_000)
    ha.goi("DELETE", f"/api/ky-nang/{con}")

    async def mot_vong():
        t = asyncio.create_task(kn.chay_nen())
        await asyncio.sleep(0.1)
        t.cancel()
    asyncio.run(mot_vong())
    assert [d["ten"] for d in ha.goi("GET", "/api/ky-nang")["da_xoa"]] == ["Vừa xoá"] and not kho.doc(ha.bo, "SELECT 1 FROM ky_nang_ban WHERE ky_nang=?", ma)


def test_thu_xong_dung_luc_trang_dang_doc_thi_khong_mat_ket_qua(ha, monkeypatch):
    """Trạng thái phải đọc trước kết quả: ngược lại thì trang thấy "xong" mà không có kết quả, rồi thôi hỏi lại."""
    ma, b = viet(ha), ha.goi("GET", "/api/toi")["bo_nao"][0]["ma"]
    t = kn._dang[b, ma] = {"dang": True, "viec": "thu", "buoc": "", "xong": 5, "tong": 6, "loi": None}
    doc = kn._lan_do

    def doc_roi_xong(*a):
        ra = doc(*a)
        t["dang"] = False
        return ra
    monkeypatch.setattr(kn, "_lan_do", doc_roi_xong)
    assert ha.goi("GET", f"/api/ky-nang/{ma}")["dang"]["dang"]
    t["dang"] = True
    assert ha.goi("GET", "/api/ky-nang")["dang"][ma]["dang"]


def test_chatgpt_tra_loi_van_luu_va_mo_duoc_ky_nang(so, tam, nhi):  # noqa: F811
    model.bao_nghi("", dong_co.Chon(), dong_co.TamNghi("hết lượt"))
    lam = lambda k, cc, **a: k.hoi(f"goi mcp__zero__{cc} {json.dumps(a, ensure_ascii=False)}")["chu"]  # noqa: E731
    assert "Đã lưu kỹ năng" in lam(tam, "luu_ky_nang", ten="Giá áo mưa", khi_nao="Khi nhờ báo giá áo mưa cho khách", noi_dung="Dòng đầu luôn là Mã AM.")
    chu = lam(tam, "mo_ky_nang", ma="gia-ao-mua")
    assert "ChatGPT" in chu and "Dòng đầu luôn là Mã AM" in chu
    assert "Không có kỹ năng này" in lam(nhi, "mo_ky_nang", ma="gia-ao-mua")


# ---------- trên trang ----------
@pytest.fixture
def nha(tam, p):  # noqa: F811
    """Chủ ở một bộ não trống, trình duyệt đang mở đúng bộ não đó."""
    tam.http.headers["x-bo-nao"] = ma = tam.goi("POST", "/api/bo-nao", ten=f"Trang {time.monotonic_ns()}")["ma"]
    p.evaluate("(m) => localStorage.setItem('zero.bo_nao', m)", ma)
    yield tam
    tam.http.headers.pop("x-bo-nao")


def mo_trang(p, duong: str):  # noqa: F811
    p.goto("about:blank")  # trang đang mở còn ở bộ não cũ, đổi địa chỉ không thôi thì nó hỏi nhầm chỗ
    p.goto("/#/" + duong)


TA_DAI = "Use this skill whenever the user wants a quarterly review. " + "It covers planning, drafting and checking the numbers with the team. " * 14


def test_danh_sach_chia_nhom_moi_cai_mot_dong_cai_tat_nam_cuoi(p, nha):  # noqa: F811
    for i in range(12):
        viet(nha, f"Việc {i:02}", nhom=["Sổ sách", "Tiếp thị", "sổ sách"][i % 3])
    viet(nha, "Mẫu tự nạp có cái tên dài tới mức một dòng của danh sách không thể nào chứa hết được", TA_DAI)
    tat = viet(nha, "Aa tạm nghỉ")
    nha.goi("PATCH", f"/api/ky-nang/{tat}", bat=False)
    p.set_viewport_size({"width": 1280, "height": 800})
    mo_trang(p, "ky-nang")
    dong = p.locator(".kn-dong")
    expect(dong).to_have_count(14)
    expect(p.locator(".kn-nhom h2")).to_have_text(["Sổ sách", "Tiếp thị", "Chưa xếp nhóm", "Đang tắt"])
    expect(dong.last).to_contain_text("Aa tạm nghỉ")
    trong_man = dong.evaluate_all("(ds) => ds.filter((e) => { const r = e.getBoundingClientRect(); return r.top >= 0 && r.bottom <= innerHeight; }).length")
    assert trong_man >= 12, trong_man
    assert len(set(dong.evaluate_all("(ds) => ds.map((e) => Math.round(e.getBoundingClientRect().height))"))) == 1  # tên hay mô tả dài mấy cũng một dòng
    dai = dong.filter(has_text="Mẫu tự nạp")
    assert "quarterly review" in dai.inner_text() and len(dai.inner_text()) < 240
    expect(p.locator(".kn-ds")).not_to_contain_text("Chưa dùng")
    p.get_by_role("switch", name="Dùng: Aa tạm nghỉ").click()  # vừa bật thì đứng yên tại chỗ, lần sau mở mới về nhóm
    expect(p.get_by_role("button", name=re.compile("^Đang tắt"))).to_be_hidden()
    expect(dong.last).to_contain_text("Aa tạm nghỉ")
    p.get_by_role("searchbox").fill("drafting and checking")  # phần mô tả không hiện vẫn tìm ra
    expect(dong).to_have_count(1)


def test_dung_may_lan_chi_hien_khi_co_so_that(p, nha):  # noqa: F811
    viet(nha, "Chưa đụng tới")
    ma = viet(nha, "Hay dùng", "Khi nhờ báo cáo tuần")
    nha.hoi(f'zero mo_ky_nang {{"ma": "{ma}"}}')
    mo_trang(p, "ky-nang")
    expect(p.locator(".kn-dong strong")).to_have_text(["Hay dùng", "Chưa đụng tới"])
    expect(p.locator(".kn-dong small")).to_have_text(["1 lần"])


def test_mo_mot_ky_nang_thay_bai_ngay_phan_do_gap_lai_viec_it_dung_o_ba_cham(p, nha):  # noqa: F811
    ma = viet(nha, "Báo giá tiệc", "Khi khách hỏi giá tiệc")
    mo_trang(p, "ky-nang/" + ma)
    bai, kiem = p.get_by_role("region", name="Bài hướng dẫn"), p.locator("details", has_text="Kiểm xem có ích không")
    expect(bai).to_contain_text("TỔNG THU")
    assert bai.bounding_box()["y"] < kiem.bounding_box()["y"] < 720
    expect(p.get_by_role("button", name="Thử", exact=True)).to_be_hidden()
    expect(p.get_by_role("button", name="Xoá")).to_have_count(0)
    p.get_by_role("button", name="Việc khác").click()
    expect(p.get_by_role("menuitem")).to_have_text(["Xuất thành tệp zip", "Xoá"])
    with p.expect_download() as tai:
        p.get_by_role("menuitem", name="Xuất").click()
    assert tai.value.suggested_filename == ma + ".zip"
    p.get_by_role("switch", name="Dùng: Báo giá tiệc").click()
    expect(p.locator(".kn-bat")).to_contain_text("Đang tắt")
    p.get_by_role("button", name="Sửa").click()
    p.get_by_label("Bài hướng dẫn").fill("Ghi rõ GIÁ MỘT NGƯỜI.")
    p.get_by_role("button", name="Lưu").click()
    expect(bai).to_contain_text("GIÁ MỘT NGƯỜI")
    p.locator("summary", has_text="Bản trước").click()
    p.get_by_role("button", name="Xem", exact=True).click()
    p.get_by_role("button", name="Dùng lại bản này").click()
    expect(bai).to_contain_text("TỔNG THU")
    p.get_by_role("button", name="Việc khác").click()
    p.get_by_role("menuitem", name="Xoá").click()
    expect(p).to_have_url(re.compile("#/ky-nang$"))
    p.get_by_role("button", name="Hoàn tác").click()
    expect(p.locator(".kn-dong strong")).to_have_text(["Báo giá tiệc"])


def test_thu_ngay_tren_trang_thi_bai_dang_doc_dung_yen(p, nha):  # noqa: F811
    ma = viet(nha, "Đo thử")
    mo_trang(p, "ky-nang/" + ma)
    expect(p.locator(".kn-bai")).to_be_visible()
    p.evaluate("document.querySelector('.kn-bai').dataset.nho = '1'")
    p.locator("summary", has_text="Kiểm xem có ích không").click()
    p.get_by_role("button", name="Thử", exact=True).click()
    expect(p.locator("summary", has_text="Kiểm xem")).to_contain_text(re.compile("Đạt|đạt"), timeout=25_000)
    expect(p.get_by_role("button", name="Thử lại")).to_be_visible()  # phần đang mở vẫn mở
    assert p.evaluate("document.querySelector('.kn-bai').dataset.nho") == "1"


def test_bai_dai_co_muc_luc_va_gap_mo_ta_dai_cat_gon(p, nha):  # noqa: F811
    ma = viet(nha, "Quy trình dài", TA_DAI, "\n\n".join(f"## Phần {i}\n\n" + "Một dòng dặn.\n\n" * 6 for i in range(1, 7)))
    mo_trang(p, "ky-nang/" + ma)
    muc = p.get_by_role("navigation", name="Mục lục").get_by_role("button")
    expect(muc).to_have_count(6)
    expect(p.locator("summary", has_text="Kiểm xem có ích không")).to_be_visible()
    cao = lambda: p.locator(".kn-bai").bounding_box()["height"]  # noqa: E731
    gon = cao()
    assert gon < 500
    muc.last.click()
    expect(p.get_by_role("heading", name="Phần 6")).to_be_in_viewport()
    expect(p.get_by_role("button", name="Xem hết bài")).to_be_hidden()
    assert cao() > 2 * gon
    ta = p.locator(".kn-ta")
    thap = ta.bounding_box()["height"]
    p.get_by_role("button", name="Xem đủ").click()
    assert ta.bounding_box()["height"] > 2 * thap


def test_gat_cong_tac_bang_phim_con_tro_o_yen_bam_don_khong_gui_hai_lan(p, nha):  # noqa: F811
    """Công tắc từng bị tắt đi trong lúc đợi máy chủ, nên người đi bằng phím bị ném về đầu trang sau mỗi lần gạt."""
    viet(nha, "Báo giá tiệc")
    mo_trang(p, "ky-nang")
    o = p.get_by_role("switch", name="Dùng: Báo giá tiệc")
    expect(o).to_be_checked()
    giu = []
    p.route("**/api/ky-nang/**", lambda r: giu.append(r) if r.request.method == "PATCH" else r.continue_())
    o.focus()
    p.keyboard.press("Space")
    p.keyboard.press("Space")  # đang gửi thì cú thứ hai không tính
    p.wait_for_timeout(200)
    assert len(giu) == 1
    expect(o).to_be_focused()
    giu[0].continue_()
    expect(o).not_to_be_checked()
    expect(o).to_be_focused()


# ---------- dùng ngay ----------
def lan(ten: str) -> int:
    """Model giả đã được hỏi việc này mấy lần."""
    tep = kho.goc / "phien-gia" / ten
    return len(tep.read_text()) if tep.exists() else 0


def test_bam_dung_ngay_thi_bat_len_va_co_san_mot_cau_chua_gui(p, nha):  # noqa: F811
    ma, truoc, cuoc = viet(nha, "Báo giá tiệc", "Khi nhờ báo giá tiệc"), lan("lan-cau-mau"), len(nha.goi("GET", "/api/hoi-thoai"))
    nha.goi("PATCH", f"/api/ky-nang/{ma}", bat=False)
    mo_trang(p, "ky-nang/" + ma)
    nut = p.get_by_role("button", name="Bật và dùng ngay")
    nut.focus()
    p.keyboard.press("Enter")
    o = p.locator(".soan textarea")
    expect(o).to_have_value("Báo giá tiệc giúp tôi: ")
    expect(o).to_be_focused()
    assert o.evaluate("(e) => e.selectionStart === e.value.length")
    assert nha.goi("GET", f"/api/ky-nang/{ma}")["bat"] and len(nha.goi("GET", "/api/hoi-thoai")) == cuoc
    mo_trang(p, "ky-nang/" + ma)
    p.get_by_role("button", name="Dùng ngay", exact=True).click()
    expect(o).to_have_value("Báo giá tiệc giúp tôi: ")
    assert lan("lan-cau-mau") == truoc + 1  # soạn một lần, mở lại thì dùng câu cũ


def test_dung_ngay_khong_lam_mat_cau_dang_viet_do_va_model_hong_van_co_cau(p, nha):  # noqa: F811
    ma = viet(nha, "Xếp ca", "mẫu hỏng")
    mo_trang(p, "tro-chuyen")
    o = p.locator(".soan textarea")
    o.fill("Câu tôi đang viết dở")
    p.goto("/#/ky-nang/" + ma)
    p.get_by_role("button", name="Dùng ngay", exact=True).click()
    expect(o).to_have_value(re.compile("Xếp ca.*: $"))
    p.get_by_role("button", name="Hoàn tác").click()
    expect(o).to_have_value("Câu tôi đang viết dở")


# ---------- lưu cách làm này thành kỹ năng ----------
def hoi_trang(p, cau: str):  # noqa: F811
    p.locator(".soan textarea").fill(cau)
    p.locator(".soan").get_by_role("button", name="Gửi", exact=True).click()
    expect(p.locator(".tin.zero").last.get_by_role("button", name="Việc khác với câu này")).to_be_visible()


LUU = "Lưu cách làm này thành kỹ năng"


def test_luu_cach_lam_nay_zero_soan_nguoi_bam_moi_luu(p, nha):  # noqa: F811
    mo_trang(p, "tro-chuyen")
    hoi_trang(p, "Mấy giờ mở cửa")
    p.get_by_role("button", name="Việc khác với câu này").click()
    expect(p.get_by_role("menuitem", name="Chia sẻ")).to_be_visible()
    expect(p.get_by_role("menuitem", name=LUU)).to_have_count(0)  # hỏi đáp ngắn thì không mời
    p.keyboard.press("Escape")
    hoi_trang(p, 'goi Write {"file_path": "gia.csv", "content": "a"}')
    p.get_by_role("button", name="Việc khác với câu này").last.click()
    p.get_by_role("menuitem", name=LUU).click()
    the = p.locator(".hoi-luu")
    expect(the).to_contain_text("Lưu thành kỹ năng Bảng giá tuần?")
    expect(the).to_contain_text("Khi nhờ làm bảng giá tuần")
    vao = (kho.goc / "phien-gia" / "vao-tu-tin").read_text("utf-8")
    assert "Mấy giờ mở cửa" in vao and "gia.csv" in vao.split("# Các bước đã chạy")[1]
    assert nha.goi("GET", "/api/ky-nang")["ky_nang"] == []  # chưa bấm thì chưa lưu gì
    the.get_by_role("button", name="Sửa trước").click()
    p.get_by_label("Tên").fill("Bảng giá của tiệm")
    p.get_by_role("dialog").get_by_role("button", name="Lưu").click()
    expect(p.locator(".da-nho", has_text="Đã lưu kỹ năng: Bảng giá của tiệm")).to_be_visible()
    [k] = nha.goi("GET", "/api/ky-nang")["ky_nang"]
    assert (k["ten"], k["nhom"], k["bat"]) == ("Bảng giá của tiệm", "Sổ sách", True) and "1 việc" in nha.goi("GET", f"/api/ky-nang/{k['ma']}")["chu"]


def test_luu_cach_lam_bam_khong_thi_khong_con_gi_va_soan_hong_thi_soan_lai_duoc(p, nha):  # noqa: F811
    mo_trang(p, "tro-chuyen")
    hoi_trang(p, 'goi Write {"file_path": "gia.csv", "content": "a"}')

    p.evaluate("""() => { const that = fetch; window.fetch = (u, o) => String(u).includes('ky-nang-tu-tin') ? (window.fetch = that, Promise.resolve(new Response('{"loi": "Model đang nghỉ."}', { status: 503 }))) : that(u, o); }""")
    p.get_by_role("button", name="Việc khác với câu này").last.click()
    p.get_by_role("menuitem", name=LUU).click()
    expect(p.locator(".hoi-luu")).to_contain_text("Model đang nghỉ.")
    p.locator(".hoi-luu").get_by_role("button", name="Thử lại").click()
    p.locator(".hoi-luu").get_by_role("button", name="Không").click()
    expect(p.locator(".hoi-luu")).to_have_count(0)
    assert nha.goi("GET", "/api/ky-nang")["ky_nang"] == []


# ---------- kỹ năng đang tắt mà đúng việc ----------
@pytest.fixture
def tat(monkeypatch):
    monkeypatch.setattr(kn, "CHO_HOI_TAT", 0)


def doi_hoi(k, ht: str) -> dict:
    """Đợi câu hỏi "bật không" tới, kể cả khi câu trả lời đã xong trước nó."""
    het = time.monotonic() + 15
    while not (x := k.goi("GET", f"/api/hoi-thoai/{ht}")["tin"][-1]["mang"].get("ky_nang_tat")):
        assert time.monotonic() < het
        time.sleep(0.05)
    return x


def test_dang_tat_ma_trung_viec_thi_hoi_mot_lan_trong_mot_cuoc(ha, tat):
    ma = viet(ha, "Thư mời tiệc", "Khi viết thư mời khách đặt tiệc trà")
    ha.goi("PATCH", f"/api/ky-nang/{ma}", bat=False)
    ht, tin = ha.gui("Viết thư mời cô Lan dự tiệc trà")
    ha.nghe(tin)
    assert doi_hoi(ha, ht) == {"ma": ma, "ten": "Thư mời tiệc", "loai": "ky_nang", "tra": ""}
    ha.goi("POST", f"/api/tin/{tin}/ky-nang-tat", bat=False)
    da_chon = []
    goc = kn._da_hoi_tat
    kn._da_hoi_tat = lambda l: da_chon.append(l) or goc(l)
    try:
        lai = ha.hoi("Viết thư mời chú Ba dự tiệc trà", ht)
        het = time.monotonic() + 15
        while not da_chon:
            assert time.monotonic() < het
            time.sleep(0.05)
        time.sleep(0.2)
    finally:
        kn._da_hoi_tat = goc
    c = ha.goi("GET", f"/api/hoi-thoai/{ht}")["tin"]
    assert c[1]["mang"]["ky_nang_tat"]["tra"] == "khong" and lai["ma"] == c[-1]["ma"] and "ky_nang_tat" not in c[-1]["mang"]
    assert not ha.goi("GET", f"/api/ky-nang/{ma}")["bat"]
    khac, tin = ha.gui("Viết thư mời dì Tư dự tiệc trà")  # cuộc khác thì hỏi lại được
    ha.nghe(tin)
    assert doi_hoi(ha, khac)["ma"] == ma


def test_khong_dung_viec_hay_da_thu_khong_dat_thi_khong_hoi_va_loi_dan_khong_dai_them(ha, tat, monkeypatch):
    da_hoi = []
    chon = kn._chon

    async def dem(*a):
        da_hoi.append(1)
        return await chon(*a)
    monkeypatch.setattr(kn, "_chon", dem)
    truoc = len(ha.hoi("loi dan")["chu"])
    for i in range(100):
        ma = kn.tao(ha.bo, ha.ma, f"Việc số {i}", f"Khi nhờ chuyện chung thứ {i}", "x", trang_thai="tat")
    kn.tao(ha.bo, ha.ma, "Thư mời tiệc", "Khi viết thư mời khách đặt tiệc trà", "x", trang_thai="tat", ma="thu-moi")
    assert abs(len(ha.hoi("loi dan")["chu"]) - truoc) < 40  # giờ trong lời dẫn có thể dài ngắn khác nhau
    assert "đang tắt" not in ha.hoi("Viết thư mời tiệc\nnhac lai")["chu"]
    da_hoi.clear()
    ha.hoi("Mấy giờ rồi")
    assert not da_hoi  # không chung chữ nào thì không tốn lượt model nào
    ht, tin = ha.gui("Tiệc trà tối qua có thư mời nào bị trả về không vậy em ơi")  # chung chữ mà không phải nhờ viết
    ha.nghe(tin)
    het = time.monotonic() + 15
    while not da_hoi:
        assert time.monotonic() < het
        time.sleep(0.05)
    time.sleep(0.5)
    assert "ky_nang_tat" not in ha.goi("GET", f"/api/hoi-thoai/{ht}")["tin"][-1]["mang"]
    kho.them(ha.bo, "ky_nang_do", ky_nang="thu-moi", kieu="lam", ban=1, luc=kho.bay_gio(), ket=json.dumps({"dat": False, "chu": "", "ca": []}))
    da_hoi.clear()
    ha.hoi("Viết thư mời cô Lan dự tiệc trà")
    assert not da_hoi and ma


def test_xem_ky_nang_dang_tat_cham_may_thi_cau_tra_loi_van_khong_doi(ha, monkeypatch):
    import asyncio

    async def treo(*a):
        await asyncio.sleep(3)
        return [""]
    monkeypatch.setattr(kn, "CHO_HOI_TAT", 0)
    monkeypatch.setattr(kn, "_chon", treo)
    kn.tao(ha.bo, ha.ma, "Thư mời tiệc", "Khi viết thư mời khách đặt tiệc trà", "x", trang_thai="tat")
    luc = time.monotonic()
    ha.hoi("Viết thư mời cô Lan dự tiệc trà")
    assert time.monotonic() - luc < 2.5


def test_bam_bat_va_dung_thi_tra_loi_lai_mot_lan_bang_ky_nang_do_du_hai_cua_so_cung_bam(p, nha, tat):  # noqa: F811
    ma = viet(nha, "Thư mời tiệc", "Khi viết thư mời khách đặt tiệc trà")
    nha.goi("PATCH", f"/api/ky-nang/{ma}", bat=False)
    mo_trang(p, "tro-chuyen")
    hoi_trang(p, "Viết thư mời cô Lan. nhac lai dự tiệc trà")
    the = p.locator(".hoi-luu")
    expect(the).to_contain_text("Có kỹ năng Thư mời tiệc đang tắt. Bật và dùng luôn?")
    ht = p.url.rsplit("/", 1)[-1]
    p2 = p.context.new_page()
    p2.goto(p.url)
    expect(p2.locator(".hoi-luu")).to_be_visible()
    the.get_by_role("button", name="Bật và dùng").dblclick()
    p2.locator(".hoi-luu").get_by_role("button", name="Bật và dùng").click(timeout=3000)
    for t in (p, p2):
        expect(t.locator(".tin.zero").last).to_contain_text("2/2")
        expect(t.locator(".hoi-luu")).to_have_count(0)
    expect(p.locator(".tin.zero").last.get_by_role("button", name="Việc khác với câu này")).to_be_visible()  # viết xong
    c = nha.goi("GET", f"/api/hoi-thoai/{ht}")["tin"]
    assert len(c) == 2 and len(c[1]["ban"]) == 2 and nha.goi("GET", f"/api/ky-nang/{ma}")["bat"]
    vao = next(t.read_text("utf-8") for t in sorted((kho.goc / "phien-gia").iterdir(), key=lambda t: -t.stat().st_mtime) if re.fullmatch("[0-9a-f]{16}", t.name) and "vừa bật" in t.read_text("utf-8"))
    assert f"gọi `mo_ky_nang` với mã {ma}" in vao


# ---------- trang gọn ----------
def test_it_ky_nang_thi_chi_con_o_tim_van_toi_duoc_cai_da_xoa(p, nha):  # noqa: F811
    for i in range(3):
        viet(nha, f"Việc {i}", nhom="Sổ sách" if i else "Nhân sự")
    nha.goi("DELETE", "/api/ky-nang/viec-0")
    mo_trang(p, "ky-nang")
    expect(p.locator(".kn-dong")).to_have_count(2)
    expect(p.get_by_role("group", name="Lọc kỹ năng")).to_be_hidden()
    p.get_by_role("button", name="Đã xoá (1)").click()
    expect(p.get_by_role("region", name="Đã xoá")).to_contain_text("Việc 0")
    p.reload()  # chỗ đang xem nằm trong địa chỉ, tải lại vẫn ở đó
    p.get_by_role("button", name="Lấy lại").click()
    expect(p.locator(".kn-dong")).to_have_count(3)
    for i in range(3, 12):
        viet(nha, f"Việc {i}")
    p.reload()
    expect(p.get_by_role("group", name="Lọc kỹ năng")).to_be_visible()


def test_them_ky_nang_con_ba_loi_va_nhap_tu_may_nhan_ca_zip_md_thu_muc(p, nha, tmp_path):  # noqa: F811
    bai = "---\nname: {0}\ndescription: Khi nhờ {0}\n---\nLàm {0}"
    (tmp_path / "goi.zip").write_bytes(goi_zip({"a/SKILL.md": bai.format("mot")}))
    (tmp_path / "SKILL.md").write_text(bai.format("hai"), "utf-8")
    (tmp_path / "kho" / "ba" / "mau").mkdir(parents=True)
    (tmp_path / "kho" / "ba" / "SKILL.md").write_text(bai.format("ba"), "utf-8")
    (tmp_path / "kho" / "ba" / "mau" / "x.txt").write_text("mẫu", "utf-8")
    mo_trang(p, "ky-nang")
    for nut, tep, ten in (("Chọn tệp", "goi.zip", "mot"), ("Chọn tệp", "SKILL.md", "hai"), ("Chọn thư mục", "kho", "ba")):
        p.get_by_role("button", name="Thêm kỹ năng").click()
        expect(p.get_by_role("menuitem")).to_have_text(["Nhờ Zero viết", "Tự viết", "Nhập từ máy"])
        p.get_by_role("menuitem", name="Nhập từ máy").click()
        with p.expect_file_chooser() as chon:
            p.get_by_role("button", name=nut).click()
        chon.value.set_files(tmp_path / tep)
        p.get_by_role("button", name="Thêm 1 kỹ năng").click()
        expect(p.locator(".kn-dong", has_text=ten).first).to_be_visible()
    assert nha.goi("GET", "/api/ky-nang/ba")["tep"] == [["mau/x.txt", 5]]
    p.get_by_role("button", name="Thêm kỹ năng").click()
    p.get_by_role("menuitem", name="Nhập từ máy").click()
    keo = p.evaluate_handle("(chu) => { const d = new DataTransfer(); d.items.add(new File([chu], 'bon.md')); return d; }", bai.format("bon"))
    p.locator(".kn-tha").dispatch_event("drop", {"dataTransfer": keo})
    expect(p.get_by_role("checkbox", name="bon")).to_be_checked()


@pytest.mark.parametrize("rong", [1440, 390])
def test_ten_dai_nhu_that_hien_du(p, nha, rong):  # noqa: F811
    viet(nha, "Trả lời đánh giá xấu trên bản đồ và trên trang", nhom="Tiếp thị")
    p.set_viewport_size({"width": rong, "height": 900})
    mo_trang(p, "ky-nang")
    ten = p.locator(".kn-dong strong")
    expect(ten).to_be_visible()
    assert ten.evaluate("(e) => e.scrollWidth <= e.clientWidth && e.scrollHeight <= e.clientHeight + 1")
    assert p.evaluate("document.documentElement.scrollWidth <= innerWidth")


def test_khong_bat_ky_nang_thi_con_tro_o_lai_cau_do(p, nha, tat):  # noqa: F811
    ma = viet(nha, "Thư mời tiệc", "Khi viết thư mời khách đặt tiệc trà")
    nha.goi("PATCH", f"/api/ky-nang/{ma}", bat=False)
    mo_trang(p, "tro-chuyen")
    hoi_trang(p, "Viết thư mời cô Lan dự tiệc trà")
    p.locator(".hoi-luu").get_by_role("button", name="Không").press("Enter")
    expect(p.locator(".hoi-luu")).to_have_count(0)
    expect(p.locator(".tin.zero").last.get_by_role("button", name="Việc khác với câu này")).to_be_focused()


@pytest.mark.parametrize(("vao", "ra"), [("Khi người dùng nhờ làm báo giá", "Khi nhờ làm báo giá"), ("Khi người dùng đưa  sao kê, hay khi người dùng hỏi thuế", "Khi đưa sao kê, hay khi hỏi thuế"), ("Khi nhờ báo giá cho người dùng Zalo", "Khi nhờ báo giá cho người dùng Zalo")])
def test_cau_khi_nao_dung_noi_giong_nguoi(vao, ra):
    assert cach_lam.khi_nho(vao) == ra


def test_dang_sua_thi_trang_co_ten(p, nha):  # noqa: F811
    ma = viet(nha, "Báo giá", "Khi nhờ báo giá")
    mo_trang(p, "ky-nang/" + ma)
    p.get_by_role("button", name="Sửa", exact=True).click()
    expect(p.get_by_role("heading", name="Sửa kỹ năng", level=1)).to_be_visible()
