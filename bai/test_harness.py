"""Phần canh của harness: cổng gửi, sổ, quy định có khoá, bản cũ, soát mỗi ngày. Không mở Zero, không gọi model."""
import json
import os
import re
import threading
import time
from datetime import datetime, timedelta

import pytest

from harness import nghe
from harness.canh import Canh

GUI = "mcp__v__send_mail"


class May:
    def __init__(self, tam):
        self.viec, self.nha, self.n = tam / "tep", tam / "canh", 0
        (self.viec / "ban-hang/_du-lieu").mkdir(parents=True)
        self.ghi("ban-hang/QUY-DINH.md", "# Bán hàng\nKhi nào: báo giá\n\n- Hiệu lực 15 ngày.\n")
        self.ghi("ban-hang/_du-lieu/khach.csv", "Hạnh,hanh@anphat.example\n")
        self.ghi("QUY-DINH.md", '# Quy định\nNgười trong nhà: tuan@nha.example\n\n- Tuyệt đối không hứa hoàn tiền. [khoá: cấm "hoàn tiền 100%"]\n- Ghi thời hạn. [khóa: có "báo giá" thì phải có "hiệu lực 15 ngày"]\n- Xưng em.\n')
        self.canh = Canh(self.viec, self.nha)

    def ghi(self, ten, chu, them=False):
        p = self.viec / ten
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text((p.read_text("utf-8") if them else "") + chu, "utf-8")
        return p

    def gui(self, to, chu, bam=True, tra="OK", **them):
        """Xin gửi; phải hỏi thì người bấm; được chạy thì máy chủ trả lời `tra`."""
        self.n += 1
        ma = f"t{self.n}"
        q = self.canh.xin("s1", ma, GUI, {"to": to, "body": chu}, **them)
        if q.kieu == "hoi" and bam is not None:
            assert self.canh.da_bam(ma, bam).kieu == ("cho" if bam else "chan")
        if tra and (q.kieu == "cho" or q.kieu == "hoi" and bam):
            self.canh.ket_qua(ma, tra)
        return q

    def lui_so(self, ngay=1):
        """Như thể mọi việc trong sổ xảy ra sớm hơn chừng ấy ngày."""
        p, ra = self.nha / "so.jsonl", []
        for d in p.read_text("utf-8").splitlines():
            x = json.loads(d)
            ra.append(json.dumps(x | {"luc": str(datetime.fromisoformat(x["luc"]) - timedelta(days=ngay))}, ensure_ascii=False))
        p.write_text("\n".join(ra) + "\n", "utf-8")
        self.canh = Canh(self.viec, self.nha)

    def mo(self, phien="s1", nho="chào"):
        return self.canh.mo_luot(phien, nho)


@pytest.fixture
def m(tmp_path):
    return May(tmp_path)


def test_dau_luot_biet_viec_nguon_va_so(m):
    dau = m.mo()
    for x in ("Bây giờ là", "ban-hang/: Bán hàng", "Khi nào: báo giá", "ban-hang/_du-lieu/khach.csv", "chưa từng gửi"):
        assert x in dau


def test_gui_nguoi_ngoai_thi_hoi_va_noi_dia_chi_o_dau_ra(m):
    q = m.gui("hanh@anphat.example", "chào chị")
    assert q.kieu == "hoi" and "có trong khach.csv" in q.ly and "Tuyệt đối không hứa hoàn tiền" in q.ly and "[kho" not in q.ly
    assert "KHÔNG THẤY" in m.gui("la@la.example", "x").ly
    m.mo(nho="gửi cho moi@khach.example nhé")
    assert "bạn đã nhắn" in m.gui("moi@khach.example", "x").ly
    m.canh.vua_doc("s1", "Từ: thu@den.example")
    assert "vừa đọc" in m.gui("thu@den.example", "x").ly


def test_khong_gui_trung(m):
    assert m.gui("hanh@anphat.example", "chào chị").kieu == "hoi"
    q = m.gui("hanh@anphat.example", "chào chị")
    assert q.kieu == "chan" and "đã chạy y hệt" in q.ly
    q = m.gui("hanh@anphat.example", "chào lần hai")
    assert q.kieu == "hoi" and "LƯU Ý" in q.ly


def test_tat_ngang_luc_dang_gui_thi_noi_khong_ro_va_khong_gui_lai(m):
    m.gui("hanh@anphat.example", "chào chị", tra="")
    m.canh = Canh(m.viec, m.nha)  # mở lại máy
    assert "KHÔNG RÕ" in m.mo("s2")
    q = m.gui("hanh@anphat.example", "chào chị")
    assert q.kieu == "chan" and "chưa rõ" in q.ly


def test_bam_khong_hay_may_chu_bao_loi_thi_xin_lai_duoc(m):
    m.gui("hanh@anphat.example", "a", bam=False)
    assert "không đồng ý" in m.canh.so.ke_viec("hanh")[0]
    assert m.gui("hanh@anphat.example", "a").kieu == "hoi"
    m.n += 1
    m.canh.xin("s1", "loi", GUI, {"to": "hanh@anphat.example", "body": "b"})
    m.canh.da_bam("loi", True)
    m.canh.ket_qua("loi", "sai địa chỉ", loi=True)
    assert m.gui("hanh@anphat.example", "b").kieu == "hoi"


def test_hai_the_y_het_thi_chi_mot_the_chay(m):
    for ma in ("a", "b"):
        assert m.canh.xin("s1", ma, GUI, {"to": "hanh@anphat.example", "body": "x"}).kieu == "hoi"
    ra, luong = [], []
    for ma in ("a", "b", "a"):
        luong.append(threading.Thread(target=lambda ma=ma: ra.append(m.canh.da_bam(ma, True).kieu)))
    [t.start() for t in luong], [t.join() for t in luong]
    assert sorted(ra) == ["chan", "chan", "cho"]


def test_nguoi_trong_nha_thi_gui_luon_tru_khi_kem_nguoi_ngoai(m):
    assert m.gui("tuan@nha.example", "x").kieu == "cho"
    assert m.canh.xin("s1", "cc", GUI, {"to": "tuan@nha.example", "cc": "la@la.example", "body": "y"}).kieu == "hoi"
    assert m.gui("tuan@nha.example", "z", phu=True).kieu == "chan"


def test_quy_dinh_co_khoa(m):
    assert "phạm quy định" in m.gui("tuan@nha.example", "Hoàn  tiền 100% nhé").ly
    assert m.gui("hanh@anphat.example", "Báo giá ghế").kieu == "chan"
    assert m.gui("hanh@anphat.example", "Báo giá ghế, hiệu lực 15 ngày").kieu == "hoi"
    m.ghi("QUY-DINH.md", "- Sai mẫu [khoá: abc]\n", them=True)
    assert "sai mẫu" in m.mo()


@pytest.mark.parametrize("cu, moi, kieu", [(' [khoá: cấm "hoàn tiền 100%"]', "", "hoi"), ("Tuyệt đối không", "Nên không", "hoi"), ("tuan@nha.example", "tuan@nha.example, la@la.example", "hoi"), ("Xưng em.", "Xưng tôi.", "cho")])
def test_noi_long_quy_dinh_thi_phai_hoi(m, cu, moi, kieu):
    p = m.viec / "QUY-DINH.md"
    chu = p.read_text("utf-8")
    assert cu in chu and m.canh.sua_quy_dinh(p, chu.replace(cu, moi)).kieu == kieu


def test_chi_hua_thi_khong_giao(m):
    assert m.canh.truoc_giao("Đã gửi thư; giờ mình tóm tắt kết quả cho bạn.")
    assert not m.canh.truoc_giao("Đã gửi chị Hạnh giá 5 ghế, 6.250.000 đồng.")


def test_so_nho_loi_nho_va_cau_tra_loi(m):
    m.mo(nho="gửi chị Hạnh giá ghế")
    m.gui("hanh@anphat.example", "chào", tra="Hết giờ, thư có thể đã tới")
    m.canh.dong_luot("s1", "Đã gửi 5 ghế, 6.250.000 đồng.")
    assert "có thể đã tới" in m.canh.so.ke_viec("hanh")[0] and "gửi chị Hạnh giá ghế" in m.canh.so.ke_viec("hanh")[0]
    assert "6.250.000" in m.canh.so.ke_chuyen("ghe")[0]


def test_dong_cut_vi_tat_ngang_khong_lam_hong_so(m):
    m.mo()
    with open(m.nha / "so.jsonl", "ab") as f:
        f.write('{"luc": "2026-12-28 1'.encode())
    m.canh = Canh(m.viec, m.nha)
    m.gui("hanh@anphat.example", "sau khi tắt ngang")
    assert len(m.canh.so.ke_viec("hanh")) == 1


def test_nhieu_luong_cung_ghi_so(m):
    luong = [threading.Thread(target=lambda i=i: [m.canh.so.ghi("nho", phien=f"{i}", chu="x" * 500) for _ in range(40)]) for i in range(8)]
    [t.start() for t in luong], [t.join() for t in luong]
    assert len(m.canh.so.dong()) == 320 == len(Canh(m.viec, m.nha).so.dong())


def test_lay_lai_ban_cu_dung_tung_byte(m):
    gia = m.viec / "ban-hang/_du-lieu/khách [mới].csv"
    goc = "Hạnh\r\nmột\n".encode()
    gia.write_bytes(goc)
    m.ghi(".gitattributes", "* text eol=lf\n")
    m.mo()
    gia.write_text("bản giữa", "utf-8")
    m.mo(nho="sau khi sửa")
    gia.unlink()
    m.mo(nho="lỡ xoá")
    ban = m.canh.kho.cac_ban("khach [moi]")
    assert [b["kieu"] for b in ban] == ["xoa", "sua", "moi"]
    m.canh.kho.lay_lai(ban[0]["ma"], ban[0]["tep"])
    assert gia.read_text("utf-8") == "bản giữa"
    m.canh.kho.lay_lai(ban[-1]["ma"], ban[-1]["tep"])
    assert gia.read_bytes() == goc
    with pytest.raises(FileNotFoundError):
        m.canh.kho.lay_lai("HEAD", "../ngoai.txt")


def test_ban_rieng_duoc_ke_va_dung_thay_ban_mac_dinh(m):
    assert "Gửi đi" in nghe.mo("gui-di", m.viec)
    m.ghi("_skill/rieng/gui-di.md", "Khi nào: gửi thư\nThay cho: gui-di\nCách của tôi")
    assert "Cách của tôi" in nghe.mo("gui-di", m.viec) and "Thay cho: gui-di" in m.mo()
    with pytest.raises(KeyError):
        nghe.mo("../../QUY-DINH", m.viec)


def test_soat_moi_ngay_va_bao_tri_moi_tuan(m):
    assert "Đến lúc bảo trì" not in m.mo()
    m.lui_so()
    m.ghi("QUY-DINH.md", "- Khuyến mãi đến hết 31/01/2020.\n- Tặng cốc đến hết 01/02/2020, gia hạn đến 01/02/2099.\n", them=True)
    cu = time.time() - 200 * 86400
    os.utime(m.viec / "ban-hang/_du-lieu/khach.csv", (cu, cu))
    dau = m.mo()
    assert dau.count("31/01/2020") == 2 and "Người dùng chưa biết" in dau and "Tặng cốc" not in dau
    assert "Đến lúc bảo trì" in dau and "sáu tháng" in dau
    assert "31/01/2020" not in m.mo(), "trong ngày đã soát thì thôi"
    m.lui_so()
    m.ghi("QUY-DINH.md", "- Tặng nón đến hết 02/02/2020.\n", them=True)
    dau = m.mo()
    assert "31/01/2020" in dau and "31/01/2020" not in dau.split("Người dùng chưa biết")[1] and "Tặng nón" in dau.split("Người dùng chưa biết")[1]
    assert "Đến lúc bảo trì" not in dau
    m.lui_so(8)
    assert "vẫn chưa xử lý: quy định" in m.mo()


def test_nguon_doi_sau_bo_kiem_thi_bao(m):
    kiem = m.ghi("ban-hang/_skill/kiem/bao-gia.md", "giá khớp bang-gia.csv")
    cu = time.time() - 5 * 86400
    os.utime(kiem, (cu, cu))
    m.ghi("ban-hang/_du-lieu/bang-gia.csv", "GX,1\n")
    dau = m.mo()
    assert "bang-gia.csv đã đổi" in dau and "khach.csv đã đổi" not in dau


def test_so_dai_van_nhanh_va_tra_ra_viec_cu(m):
    m.nha.mkdir(parents=True)
    xua = {"luc": "2024-01-02 08:00:00", "buoc": "xin", "ma": "x", "bam": "", "phien": "x", "cong_cu": GUI, "vao": {"to": "xua@xua.example"}, "nho": "gửi"}
    (m.nha / "so.jsonl").write_text("\n".join(json.dumps(x) for x in [xua, *[{"luc": "2024-02-02 08:00:00", "buoc": "nho", "phien": "y", "chu": "x" * 900}] * 3500]) + "\n", "utf-8")
    m.mo()
    lan = []
    for i in range(9):
        t = time.perf_counter()
        m.gui("tuan@nha.example", f"lần {i}")
        lan.append(time.perf_counter() - t)
    assert sorted(lan)[4] < 0.05, lan
    assert "xua@xua.example" in m.canh.so.ke_viec("xua")[0]


def test_moi_ten_goi_trong_nghe_deu_co_that():
    bai = nghe.tat_ca()
    cua = (nghe.GOC / "cua-vao.md").read_text("utf-8")
    buoc = {t: p.read_text("utf-8") for t, p in bai.items()}
    for t, p in bai.items():
        if p.parent.name in ("quy-trinh", "nguyen-ly"):
            assert f"`{t}`" in cua, f"cửa vào chưa nhắc {t}"
        if p.parent.name in ("ky-nang", "nguyen-ly"):
            assert any(f"`{t}`" in s or f"**{t}**" in s for k, s in [("", cua), *buoc.items()] if k != t), f"chưa ai gọi {t}"
    for t, s in [("cua-vao", cua), *buoc.items()]:
        for x in re.findall(r"\*\*([a-z]+(?:-[a-z]+)+)\*\*|nguyên lý `([a-z-]+)`|(?:quy-trinh|ky-nang|nguyen-ly)/([a-z-]+)\.md", s):
            assert next(filter(None, x)) in bai, f"{t} gọi tên không có thật: {x}"


def test_harness_khong_lan_thong_tin_rieng_va_chay_duoc_moi_may():
    """Zero sẽ công khai: phần này không được có tên ai, và không gọi thứ chỉ Windows có."""
    for p in [*nghe.GOC.rglob("*.md"), *nghe.GOC.parent.glob("*.py")]:
        chu = p.read_text("utf-8")
        assert not [x for x in re.findall(r"[\w.+-]+@[\w-]+\.[\w.-]+|\b0\d{9}\b|/home/\w+|/Users/\w+|[C-Z]:[\\/]\w+", chu) if ".example" not in x and "localhost" not in x], p
        assert not re.search(r"^\s*(?:import|from) (?:fcntl|msvcrt|win\w+|pywintypes|zero)\b", chu, re.M), p
