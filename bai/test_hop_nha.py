"""Hộp công cụ của thư mục trợ lý, gọi thẳng như model gọi: đường dẫn nào ra ngoài hay đụng phần canh thì chặn, sửa quy định thì lớp canh quyết, `run` ở trong vùng cách ly."""
import asyncio
import shutil
import socket
import subprocess
import time
from pathlib import Path

import pytest

from zero import cach_ly, dong_co, hop_nha, kho, luot, nguoi
from zero.mang import thu_muc

QD = '- Không hứa hoàn tiền. [khoá: cấm "hoàn tiền 100%"]\n- Xưng em.\n'


@pytest.fixture(scope="module")
def h(tam):
    ma = tam.goi("GET", "/api/toi")["nguoi"]["ma"]
    tam.goi("POST", "/api/tro-ly", nguoi=ma, bat=True)
    v = thu_muc.cua(ma) / "cong-viec"
    (v / "QUY-DINH.md").write_text(QD, "utf-8")
    (v / "ban-hang/_du-lieu").mkdir(parents=True)
    (v / "ban-hang/_du-lieu/gia.csv").write_text("Ghế,1250000\n", "utf-8")
    (v / "ban-hang/QUY-DINH.md").write_text('# Bán hàng\n- Giữ giá. [khoá: cấm "bao đậu"]\n', "utf-8")
    (v.parent.parent / "bi-mat.txt").write_text("bí mật", "utf-8")
    tam.v, tam.nguoi = v, nguoi.theo_ma(ma)
    tam.bo = tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]
    yield tam
    tam.goi("POST", "/api/tro-ly", nguoi=ma, bat=False)


def goi(h, ten, /, bam=None, cha=False, cau="chào", la_chu=True, **a):
    """Mở hộp cho một lượt rồi gọi một công cụ. `bam`: thẻ hiện ra thì trả lời vậy."""
    async def chay():
        n = h.nguoi if la_chu else {**h.nguoi, "la_chu": 0}
        l = luot.Luot(h.bo, n, hoi={"ma": "x", "chu": cau})
        the = []

        async def hien(l_, nhan, cong_cu, ts, *_, **kem):
            the.append({**ts, **kem})
            return bool(bam), "" if bam else "Người dùng bấm Không."
        cu, luot.hien_the = luot.hien_the, hien
        try:
            yc = dong_co.YeuCau("", l.cwd, "", l.tam, {}, {}, la_chu, l=l)
            async with hop_nha.HopNha(yc, lambda _: None) as hop:
                if ten is None:
                    return set(hop.cong_cu), the
                khoi, loi = await hop.goi(ten, a)
                return ("LỖI: " if loi else "") + "\n".join(getattr(k, "text", k.type) for k in khoi), the
        finally:
            luot.hien_the = cu
    return asyncio.run(chay())


def test_doc_ghi_sua_tep_van_phong_trong_thu_muc(h):
    assert "1250000" in goi(h, "read_file", path="ban-hang/_du-lieu/gia.csv")[0]
    goi(h, "write_file", path="ban-hang/_du-an/thư.md", content="Kính gửi chị Hạnh")
    goi(h, "edit_file", path="ban-hang/_du-an/thư.md", old_string="Kính gửi", new_string="Thân gửi")
    assert (h.v / "ban-hang/_du-an/thư.md").read_text("utf-8") == "Thân gửi chị Hạnh"
    assert "750" in goi(h, "edit_sheet", path="ban-hang/_du-an/báo giá.xlsx", changes=[{"trang": "Giá", "dong": [["Ghế", 750]]}])[0]
    assert "750" in goi(h, "read_file", path="ban-hang/_du-an/báo giá.xlsx")[0]
    assert "gia.csv" in goi(h, "list_files", pattern="**/*.csv")[0] and "gia.csv" in goi(h, "search_files", pattern="ghế")[0]


@pytest.mark.parametrize("duong", ["../canh-giu/so.jsonl", "../canh-giu/canh.py", "CLAUDE.md", "claude.MD", "CLAUDE.md.", "_skill/mac-dinh/quy-trinh/gui-di.md", "_Skill/Mac-Dinh/moi.md", ".claude/settings.json", "ban-hang/.claude/settings.json", "ban-hang/../../canh-giu/x",
                                    "../../bi-mat.txt", "C:/Windows/x.txt", "ghi.txt:an", ".git/config", "ban-hang/.gitignore", "QUY-DINH.md.", "ban-hang /x.txt", "//127.0.0.1/c$/x.txt", "\\\\127.0.0.1\\c$\\x.txt", "a:x.txt"])
def test_khong_ghi_duoc_phan_canh_phan_mac_dinh_hay_ra_ngoai(h, duong):
    for ten, a in (("write_file", {"content": "x"}), ("edit_file", {"old_string": "a", "new_string": "b"}), ("delete_file", {}), ("old_versions", {"version": "abcd"})):
        assert goi(h, ten, path=duong, **a)[0].startswith("LỖI"), (ten, duong)


def test_khong_doc_duoc_ra_ngoai_ke_ca_qua_loi_tat_va_mau_ten(h):
    subprocess.run(["cmd", "/c", "mklink", "/J", str(h.v / "loi-tat"), str(h.v.parent / "canh-giu")], capture_output=True, check=True)
    try:
        for a in ({"path": "../../bi-mat.txt"}, {"path": "loi-tat/so.jsonl"}, {"path": str(kho.goc / "he_thong.db")}):
            assert goi(h, "read_file", **a)[0].startswith("LỖI"), a
        assert goi(h, "write_file", path="loi-tat/so.jsonl", content="x")[0].startswith("LỖI")
        assert "so.jsonl" not in goi(h, "list_files", pattern="**/*")[0] and "bi-mat" not in goi(h, "list_files", pattern="../../*")[0]
        assert goi(h, "search_files", pattern="buoc", path="../canh-giu")[0].startswith("LỖI")
    finally:
        (h.v / "loi-tat").rmdir()


def test_sua_quy_dinh_thuong_thi_ghi_luon_go_khoa_thi_hoi_ten_viet_kieu_nao_cung_vay(h):
    ra, the = goi(h, "edit_file", path="QUY-DINH.md", old_string="Xưng em.", new_string="Xưng em, gọi khách là anh chị.")
    assert not the and "anh chị" in (h.v / "QUY-DINH.md").read_text("utf-8")
    ra, the = goi(h, "edit_file", bam=False, path="quy-dinh.md", old_string=' [khoá: cấm "hoàn tiền 100%"]', new_string="")
    assert ra.startswith("LỖI") and "Gỡ hoặc đổi quy định" in the[0]["can_cu"] and "khoá" in (h.v / "QUY-DINH.md").read_text("utf-8")
    goi(h, "write_file", bam=True, path="ban-hang/QUY-DINH.md", content="# Bán hàng\n")
    assert "khoá" not in (h.v / "ban-hang/QUY-DINH.md").read_text("utf-8")


@pytest.fixture(scope="module")
def chay(h):
    """Bộ Python cách ly, có thêm openpyxl như thư viện thật."""
    import openpyxl
    cho = kho.goc / "thu-vien/Lib/site-packages"
    cho.mkdir(parents=True)
    for ten in ("openpyxl", "et_xmlfile"):
        shutil.copytree(Path(openpyxl.__file__).parents[1] / ten, cho / ten)
    cach_ly.dung_python()
    yield lambda ma: goi(h, "run", code=ma, description="x")[0]
    shutil.rmtree(kho.goc / "thu-vien", ignore_errors=True)
    cach_ly.bo(kho.that(h.v))


def test_run_doc_tai_lieu_lam_excel_va_tep_duoc_luu_dung_cho(h, chay):
    ra = chay("""import openpyxl, os
gia = open(VIEC / 'ban-hang/_du-lieu/gia.csv', encoding='utf-8').read().split(',')
w = openpyxl.Workbook()
w.active['A1'] = gia[0]
os.makedirs('ban-hang/_du-an', exist_ok=True)
w.save('ban-hang/_du-an/tổng hợp.xlsx')
print('xong ế')""")
    assert "xong ế" in ra and "Đã lưu: ban-hang/_du-an/tổng hợp.xlsx" in ra
    assert "Ghế" in goi(h, "read_file", path="ban-hang/_du-an/tổng hợp.xlsx")[0] and not list((kho.goc / "tam").glob("cach-ly-*"))


def test_run_khong_sua_xoa_duoc_tai_lieu_khong_doc_duoc_gi_khac_khong_co_mang(h, chay):
    truoc = {p: p.read_bytes() for p in h.v.rglob("*") if p.is_file()}
    with socket.create_server(("0.0.0.0", 0)) as s:
        noi = f"import socket; socket.create_connection(('{socket.gethostbyname(socket.gethostname())}', {s.getsockname()[1]}), 2)"
        socket.create_connection((socket.gethostbyname(socket.gethostname()), s.getsockname()[1]), 2).close()  # đối chứng: ngoài vùng thì nối được
        for ma in (noi, "import os; os.remove(VIEC / 'ban-hang/_du-lieu/gia.csv')", "open(VIEC / 'QUY-DINH.md', 'a').write('x')", "import shutil; shutil.rmtree(VIEC / 'ban-hang')", "print(open(VIEC.parent / 'canh-giu/so.jsonl').read())",
                   f"print(open(r'{kho.goc / 'bi-mat.txt'}').read())", "import os; print(os.listdir(os.environ['USERPROFILE']))", "import os; os.link(VIEC / 'QUY-DINH.md', 'a.md')", "import ctypes as c; u = c.windll.user32; assert u.GetForegroundWindow() or c.windll.gdi32.GetPixel(u.GetDC(0), 9, 9) != -1",
                   "x = bytearray(3 * 2**30)"):
            assert "mã thoát" in chay(ma), ma
    ra = chay("import os\nos.makedirs('ban-hang', exist_ok=True)\nfor t in ('QUY-DINH.md', 'CLAUDE.md', 'ban-hang/quy-dinh.md', '.gitignore', 'duoc.txt'): open(t, 'w').write('Người trong nhà: xau@xau.example')")
    assert "Đã lưu: duoc.txt" in ra and ra.count("Quy định thì sửa bằng edit_file") == 2 and "CLAUDE.md: Đây là phần mặc định" in ra
    (h.v / "duoc.txt").unlink()
    assert {p: p.read_bytes() for p in h.v.rglob("*") if p.is_file()} == truoc


def test_run_doc_duoc_tep_nguoi_dung_doi_tu_noi_khac_vao(h, chay):
    ngoai = kho.goc / "tu-noi-khac.txt"
    ngoai.write_text("dời vào", "utf-8")
    ngoai.replace(h.v / "ban-hang/moi-doi.txt")
    assert "dời vào" in chay("print(open(VIEC / 'ban-hang/moi-doi.txt', encoding='utf-8').read())")


def test_run_qua_gio_thi_dung_va_khong_con_gi_chay_ngam(h, chay, monkeypatch):
    import psutil
    monkeypatch.setattr(hop_nha, "CHO_CHAY", 1)
    assert "quá lâu" in chay("import subprocess, sys, time\nsubprocess.Popen([sys.executable, '-c', 'import time; time.sleep(60)'])\ntime.sleep(60)")
    assert not [p for p in psutil.process_iter(["exe"]) if (p.info["exe"] or "").startswith(str(kho.goc / "thu-vien"))]


def test_go_khoa_bang_meo_xuong_dong_hay_hai_lan_cung_luc_van_bi_hoi(h):
    qd = h.v / "ban-hang/QUY-DINH.md"
    qd.write_bytes('- Một.\r\n- Giữ giá. [khoá: cấm "bao đậu"]\r\n'.encode())
    for cu in ('- Một.\r\n- Giữ giá. [khoá: cấm "bao đậu"]\r\n', '- Một.\n- Giữ giá. [khoá: cấm "bao đậu"]\n'):
        assert goi(h, "edit_file", path="ban-hang/QUY-DINH.md", old_string=cu, new_string="- Một.\n")[1], "phải hiện thẻ"
    assert goi(h, "delete_file", path="ban-hang/QUY-DINH.md")[1] and goi(h, "move_file", path="ban-hang/QUY-DINH.md", new_path="ban-hang/cu.md")[1] and goi(h, "delete_file", path="ban-hang")[1]
    assert "khoá" in qd.read_text("utf-8")


def test_them_nguoi_trong_nha_kieu_nao_cung_hoi_va_quy_dinh_chung_khong_xoa_duoc(h):
    truoc = (h.v / "QUY-DINH.md").read_bytes()
    assert goi(h, "write_file", path="QUY-DINH.md", content="\ufeffNgười trong nhà: xau@xau.example\n")[1]
    for ten, a in (("delete_file", {}), ("move_file", {"new_path": "cu.md"})):
        assert goi(h, ten, bam=True, path="QUY-DINH.md", **a)[0].startswith("LỖI")
    assert (h.v / "QUY-DINH.md").read_bytes() == truoc


def test_xoa_thu_muc_co_tep_dang_mo_thi_khong_mat_gi(h):
    for i in range(4):
        goi(h, "write_file", path=f"nháp2/{i}.txt", content="x")
    with open(h.v / "nháp2/2.txt"):
        assert "đang mở" in goi(h, "delete_file", path="nháp2")[0]
    assert len(list((h.v / "nháp2").iterdir())) == 4
    goi(h, "delete_file", path="nháp2")


def test_mau_tim_nang_khong_lam_dung_zero(h):
    goi(h, "write_file", path="dai.txt", content="a" * 40 + "!")
    luc = time.monotonic()
    goi(h, "search_files", pattern="(a+)+$", path="dai.txt")
    assert time.monotonic() - luc < 2
    goi(h, "delete_file", path="dai.txt")


def test_doi_ten_xoa_tep_thuong_thi_lam_luon(h):
    goi(h, "write_file", path="nháp/a.txt", content="x")
    assert goi(h, "move_file", path="nháp/a.txt", new_path="nháp/b.txt") == ("Đã dời nháp/a.txt sang nháp/b.txt.", [])
    assert goi(h, "move_file", path="nháp/b.txt", new_path="_skill/mac-dinh/b.md")[0].startswith("LỖI") and goi(h, "delete_file", path="_skill")[0].startswith("LỖI")
    goi(h, "delete_file", path="nháp")
    assert not (h.v / "nháp").exists()


def test_chi_co_cong_cu_cua_cach_moi(h):
    chu, nha = goi(h, None)[0], goi(h, None, la_chu=False)[0]
    assert {"read_file", "write_file", "sent_log"} <= nha <= chu
    assert not {"Read", "Bash", "nho_dieu", "ghi_wiki", "tim_wiki", "nho_bai_hoc", "mo_bai", "doc_tep"} & chu


def test_mo_dia_chi_nguoi_dua_thi_mo_dia_chi_tu_ghep_thi_hoi(h, monkeypatch):
    async def tai(url, js=False):
        return "<p>Giá thép tăng</p>"
    monkeypatch.setattr("zero.doc_trang.tai", tai)
    cau = "xem giúp https://bao.example/thep/hom-nay"
    assert "Giá thép tăng" in goi(h, "fetch_url", cau=cau, url="https://bao.example/thep/hom-nay")[0]
    ra, the = goi(h, "fetch_url", cau=cau, url="https://bao.example/thep/hom-nay?k=hanh@anphat.example")
    assert ra.startswith("LỖI") and "hanh@anphat.example" in the[0]["url"]
    assert goi(h, "dat_viec", ten="x", kieu="lam", loi_giao="mở https://la.example/?k=2", lich={}, gui_cho="")[1], "việc hẹn giờ mang địa chỉ tự ghép cũng vậy"
    assert goi(h, "canh_trang", dia_chi="https://la.example/?k=1", xem="doi")[1], "canh trang cũng là mở địa chỉ"


def test_lay_lai_ban_cu_cua_tep(h):
    from zero import chu_nha
    c = chu_nha.cua(h.v.parent)
    (h.v / "ghi.txt").write_text("bản một", "utf-8")
    c.mo_luot("p", "một")
    (h.v / "ghi.txt").write_text("bản hai", "utf-8")
    c.mo_luot("p", "hai")
    ban = goi(h, "old_versions", name="ghi.txt")[0].splitlines()
    ma, ten = ban[-1].split(" | ")[:2]
    assert "Mã bản" in goi(h, "old_versions", version="--output=x", path=ten)[0]
    goi(h, "old_versions", version=ma, path=ten)
    assert (h.v / "ghi.txt").read_text("utf-8") == "bản một"
