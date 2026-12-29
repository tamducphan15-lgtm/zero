"""Phần canh của harness: cổng gửi, sổ, quy định có khoá, thông tin nhạy cảm, soát mỗi ngày. Không mở Zero, không gọi model."""
import json
import re
import threading
import time
from datetime import datetime, timedelta

import pytest

from harness import chu, nghe
from harness.canh import Canh

GUI = "mcp__v__send_mail"


class May:
    def __init__(self, tam):
        self.nha, self.n = tam / "canh", 0
        self.muc = {"email:tuan@nha.example": "toan_quyen"}  # người dùng đã chọn trên trang
        self.tep = {"khach.csv": "Hạnh,hanh@anphat.example"}
        self.quy_dinh = ['- Tuyệt đối không hứa hoàn tiền. [khoá: cấm "hoàn tiền 100%"]', '- Ghi thời hạn. [khoá: có "báo giá" thì phải có "hiệu lực 15 ngày"]', "- Xưng em."]
        self.canh = Canh(self.nha)

    def tim_tep(self, chu):
        return next((t for t, c in self.tep.items() if chu in c), "")

    def xin(self, vao, ma=None, cong_cu=GUI, luot=None, **them):
        self.n += 1
        return self.canh.xin("s1", luot or f"l{self.n}", ma or f"t{self.n}", cong_cu, vao, kenh="v", muc_cua=self.muc.get, quy_dinh=self.quy_dinh, tim_tep=self.tim_tep, **them)

    def gui(self, to, chu, bam=True, tra="OK", **them):
        """Xin gửi; phải hỏi thì người bấm; được chạy thì máy chủ trả lời `tra`."""
        q = self.xin({"to": to, "body": chu}, **them)
        ma = f"t{self.n}"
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
        self.canh = Canh(self.nha)

    def mo(self, phien="s1", nho="chào", **them):
        return self.canh.mo_luot(phien, nho, self.quy_dinh, **them)


@pytest.fixture
def m(tmp_path):
    return May(tmp_path)


def test_dau_luot_ke_viec_vua_gui_cua_chinh_nguoi_do(m):
    assert m.mo() == "", "chưa có gì đáng nói thì không nói"
    m.gui("hanh@anphat.example", "chào", ai="lan")
    assert "hanh@anphat.example" in m.mo(ai="lan") and "hanh@" not in m.mo(ai="tuan")
    assert m.canh.so.ke_viec("hanh", "lan") and not m.canh.so.ke_viec("hanh", "tuan")
    assert "đã gửi tới địa chỉ này" in m.gui("hanh@anphat.example", "thư nữa", ai="lan").ly
    assert "đã gửi tới địa chỉ này" not in m.gui("hanh@anphat.example", "thư khác", ai="tuan").ly, "không kể việc của người khác"


def test_the_kem_khuyen_nghi(m):
    assert m.gui("hanh@anphat.example", "chào chị").ly.startswith("Nên gửi")
    assert m.gui("la@la.example", "chào").ly.startswith("Nên xem kỹ")


@pytest.mark.parametrize("chu, kieu, noi", [("Thẻ của em: 4111 1111 1111 1111", "chan", "số thẻ"), ("Mã OTP là 482913", "chan", "OTP"), ("CCCD 079123456789", "hoi", "căn cước"), ("Lương tháng 12: 15.000.000", "hoi", "lương"),
                                            ("mật khẩu email: abc123", "hoi", "mật khẩu"), ("Mật khẩu wifi: 88888888", "cho", ""), ("Số lượng 15.000.000 cái", "cho", ""), ("Chuyển vào 0071000123456 giúp em", "cho", ""), ("Tổng 17.400.000đ", "cho", "")])
def test_thong_tin_nhay_cam_thi_khong_tu_gui_ke_ca_nguoi_toan_quyen(m, chu, kieu, noi):
    q = m.gui("tuan@nha.example", chu)
    assert q.kieu == kieu and noi in q.ly


def test_gui_nguoi_ngoai_thi_hoi_va_noi_dia_chi_o_dau_ra(m):
    q = m.gui("hanh@anphat.example", "chào chị")
    assert q.kieu == "hoi" and "có trong khach.csv" in q.ly and "Tuyệt đối không hứa hoàn tiền" in q.ly and "[kho" not in q.ly
    assert "KHÔNG THẤY" in m.gui("la@la.example", "x").ly
    m.mo(nho="gửi cho moi@khach.example nhé")
    assert "bạn đã nhắn" in m.gui("moi@khach.example", "x").ly
    m.canh.vua_doc("s1", "Từ: thu@den.example")
    assert "vừa đọc" in m.gui("thu@den.example", "x").ly


def test_model_tu_goi_lai_thi_chan_nguoi_nho_lai_thi_hoi(m):
    assert m.gui("hanh@anphat.example", "chào chị", luot="a").kieu == "hoi"
    assert m.gui("hanh@anphat.example", "chào chị", luot="a").kieu == "chan"
    q = m.gui("hanh@anphat.example", "chào chị", luot="b")
    assert q.kieu == "hoi" and "đã làm y hệt" in q.ly
    q = m.gui("hanh@anphat.example", "chào lần hai")
    assert q.kieu == "hoi" and "đã gửi tới địa chỉ này" in q.ly


def test_viec_hen_gio_moi_ngay_gui_mot_cau_giong_nhau_thi_khong_tinh_la_trung(m):
    for ngay in range(3):
        assert m.gui("tuan@nha.example", "Nhắc nộp báo cáo", lich=True, luot=f"ngay{ngay}").kieu == "cho"
    assert m.gui("tuan@nha.example", "Nhắc nộp báo cáo", lich=True, luot="ngay2").kieu == "chan"


def test_viec_hen_gio_da_duyet_thi_gui_ca_noi_chua_chon_muc_nhung_van_theo_muc_da_chon(m):
    m.muc = {"email:mai@k.example": "de_xuat"}
    xin = lambda **v: m.xin({**v, "body": "x"}, lich=True, da_duyet=True, ung_dung="toan_quyen").kieu  # noqa: E731
    assert (xin(to="moi@k.example"), xin(), xin(to="mai@k.example")) == ("cho", "cho", "hoi")


def test_tat_ngang_luc_dang_gui_thi_noi_khong_ro_va_khong_tu_gui_lai(m):
    m.gui("tuan@nha.example", "chào anh", tra="")
    m.canh = Canh(m.nha)  # mở lại máy
    assert "KHÔNG RÕ" in m.mo("s2")
    q = m.gui("tuan@nha.example", "chào anh", bam=None)
    assert q.kieu == "hoi" and "không rõ xong chưa" in q.ly, "cả người Toàn quyền cũng phải hỏi"


def test_bam_khong_hay_may_chu_bao_loi_thi_xin_lai_duoc(m):
    m.gui("hanh@anphat.example", "a", bam=False)
    assert "không đồng ý" in m.canh.so.ke_viec("hanh")[0]
    q = m.gui("hanh@anphat.example", "a")
    assert q.kieu == "hoi" and "LƯU Ý" not in q.ly
    m.xin({"to": "hanh@anphat.example", "body": "b"}, ma="loi")
    m.canh.da_bam("loi", True)
    m.canh.ket_qua("loi", "sai địa chỉ", loi=True)
    assert "y hệt" not in m.gui("hanh@anphat.example", "b").ly


def test_hai_the_y_het_thi_chi_mot_the_chay(m):
    for ma in ("a", "b"):
        assert m.xin({"to": "hanh@anphat.example", "body": "x"}, ma=ma).kieu == "hoi"
    ra = []
    luong = [threading.Thread(target=lambda ma=ma: ra.append(m.canh.da_bam(ma, True).kieu)) for ma in ("a", "b", "a")]
    [t.start() for t in luong], [t.join() for t in luong]
    assert sorted(ra) == ["chan", "chan", "cho"]


HANH, TUAN = "hanh@anphat.example", "tuan@nha.example"


@pytest.mark.parametrize("ung_dung, muc, to, kieu", [
    ("de_xuat", {}, HANH, "hoi"), ("toan_quyen", {}, HANH, "hoi"),  # chưa ai từng gửi cho chị Hạnh
    ("toan_quyen", {HANH: "de_xuat"}, HANH, "hoi"), ("de_xuat", {TUAN: "toan_quyen"}, TUAN, "cho"),  # mức của người thắng
    ("de_xuat", {TUAN: "toan_quyen"}, [TUAN, HANH], "hoi"), ("toan_quyen", {TUAN: "toan_quyen", HANH: "doc"}, [TUAN, HANH], "chan"),
    ("doc", {TUAN: "toan_quyen"}, TUAN, "chan"), ("toan_quyen", {HANH: "doc"}, HANH, "chan"),
])
def test_bang_muc_ung_dung_gap_muc_nguoi(m, ung_dung, muc, to, kieu):
    m.muc = {"email:" + k: v for k, v in muc.items()}
    assert m.xin({"to": to, "body": "x"}, ung_dung=ung_dung).kieu == kieu


def test_ung_dung_toan_quyen_thi_gui_luon_cho_nguoi_da_tung_bam_gui_ma_thoi(m):
    m.canh.vua_doc("s1", f"Từ: {HANH}")
    assert m.xin({"to": HANH, "body": "a"}, ung_dung="toan_quyen").kieu == "hoi", "vừa nhắn tới một câu thì chưa phải người quen"
    m.gui(HANH, "b", bam=True)
    assert m.xin({"to": HANH, "body": "c"}, ung_dung="toan_quyen").kieu == "cho"


def test_xoa_va_chi_tien_thi_luon_hoi_viec_khong_gui_ai_thi_theo_ung_dung(m):
    assert m.xin({"to": TUAN, "body": "x"}, ung_dung="toan_quyen", luon_hoi=True).kieu == "hoi"
    for muc, kieu in (("toan_quyen", "cho"), ("de_xuat", "hoi")):
        assert m.xin({"sheet": "Doanh thu", "row": ["1"], "muc": muc}, cong_cu="mcp__v__append_row", ung_dung=muc).kieu == kieu


@pytest.mark.parametrize("cong_cu, vao, noi, chua_ro", [
    ("sendMessage", {"chat_id": 84912345678, "text": "x"}, {"v:84912345678"}, False),
    ("send_sms", {"phone": "+84 912 345 678", "text": "x"}, {"dt:912345678"}, False), ("send_sms", {"phone": "0912.345.678", "text": "x"}, {"dt:912345678"}, False),
    ("reply", {"thread_id": "18c", "body": "x"}, set(), True), ("reply", {"threadId": "18c", "to": "a@a.example", "body": "x"}, {"email:a@a.example"}, True),
    ("send_mail", {"replyTo": TUAN, "message": {"toRecipients": "la@la.example"}}, {"email:la@la.example"}, False),
    ("send_mail", {"message": {"toRecipients": [{"emailAddress": {"address": "La@La.example", "name": "La"}}], "body": {"content": "gửi " + TUAN}}}, {"email:la@la.example"}, False),
    ("sendMessage", {"from": TUAN, "chat_id": 999}, {"v:999"}, False), ("send_email", {"to": f"Tuấn <{TUAN}>, la@la.example", "cc": "", "body": "x"}, {"email:" + TUAN, "email:la@la.example"}, False),
    ("send_message", {"text": "x"}, set(), True), ("post_to_page", {"page_id": "1", "message": "x"}, set(), True), ("create_event", {"title": "Họp", "attendees": [HANH]}, {"email:" + HANH}, False),
    ("create_event", {"title": "Họp", "description": "gọi " + HANH}, set(), False), ("send", {"to": [{"name": "Lan"}]}, {"v:?"}, True),
])
def test_nhan_ra_noi_nhan_moi_kenh(cong_cu, vao, noi, chua_ro):
    ra, ro = chu.nguoi_nhan("mcp__v__" + cong_cu, vao, "v")
    assert (set(ra), ro) == (noi, chua_ro)


@pytest.mark.parametrize("ten, vao, chua_ro", [("hop_thu_moi", {}, False), ("moi_hop", {}, True), ("nhan_tin", {"chu": "x"}, True), ("dang_nhap", {}, False), ("dang_bai", {"chu": "x"}, True), ("dong_bo_so", {}, False)])
def test_ten_viec_khong_dau_khong_bi_hieu_nham_la_gui(ten, vao, chua_ro):
    assert chu.nguoi_nhan(f"mcp__v__{ten}", vao, "v") == ({}, chua_ro)


def test_viec_khong_gui_cho_ai_o_toan_quyen_thi_lam_lai_khong_hoi(m):
    for _ in range(2):
        assert m.xin({}, cong_cu="mcp__v__dong_bo_so", ung_dung="toan_quyen").kieu == "cho"
        m.canh.ket_qua(f"t{m.n}", "xong")


def test_nguoi_dang_bi_cam_ma_chinh_nguoi_dung_nho_thi_hoi_rieng_lan_nay(m):
    m.muc = {"email:" + HANH: "doc"}
    q = m.xin({"to": HANH, "body": "x"}, co_nguoi=True, ung_dung="toan_quyen")
    assert q.kieu == "hoi" and "ở Chỉ đọc" in q.ly
    assert m.xin({"to": HANH, "body": "y"}).kieu == "chan" == m.xin({"to": HANH, "body": "z"}, co_nguoi=True, ung_dung="doc").kieu


def test_thu_qua_lai_cung_tieu_de_voi_nguoi_toan_quyen_thi_khong_hoi_lai(m):
    for i in range(3):
        assert m.xin({"to": TUAN, "subject": "Re: Lịch họp", "body": f"câu {i}"}).kieu == "cho"
        m.canh.ket_qua(f"t{m.n}", "đã gửi")


def test_agent_phu_khong_gui_duoc(m):
    assert m.gui("tuan@nha.example", "z", phu=True).kieu == "chan"


def test_quy_dinh_co_khoa(m):
    assert "phạm quy định" in m.gui("tuan@nha.example", "Hoàn  tiền 100% nhé").ly
    assert m.gui("hanh@anphat.example", "Báo giá ghế").kieu == "chan"
    assert m.gui("hanh@anphat.example", "Báo giá ghế, hiệu lực 15 ngày").kieu == "hoi"


def test_so_nho_loi_nho_va_cau_tra_loi(m):
    m.mo(nho="gửi chị Hạnh giá ghế")
    m.gui("hanh@anphat.example", "chào", tra="Hết giờ, thư có thể đã tới")
    m.canh.dong_luot("s1", "Đã gửi 5 ghế, 6.250.000 đồng.")
    assert "có thể đã tới" in m.canh.so.ke_viec("hanh")[0] and "gửi chị Hạnh giá ghế" in m.canh.so.ke_viec("hanh")[0]


def test_dong_cut_vi_tat_ngang_khong_lam_hong_so(m):
    m.mo()
    with open(m.nha / "so.jsonl", "ab") as f:
        f.write('{"luc": "2026-12-28 1'.encode())
    m.canh = Canh(m.nha)
    m.gui("hanh@anphat.example", "sau khi tắt ngang")
    assert len(m.canh.so.ke_viec("hanh")) == 1


def test_nhieu_luong_cung_ghi_so(m):
    luong = [threading.Thread(target=lambda i=i: [m.canh.so.ghi("nho", phien=f"{i}", chu="x" * 500) for _ in range(40)]) for i in range(8)]
    [t.start() for t in luong], [t.join() for t in luong]
    assert len(m.canh.so.dong()) == 320 == len(Canh(m.nha).so.dong())


def test_soat_moi_ngay_va_bao_tri_moi_tuan(m):
    m.quy_dinh += ["- Khuyến mãi đến hết 31/01/2020.", "- Tặng cốc đến hết 01/02/2020, gia hạn đến 01/02/2099."]
    dau = m.mo()
    assert dau.count("31/01/2020") == 2 and "Người dùng chưa biết" in dau and "Tặng cốc" not in dau and "Đến lúc bảo trì" not in dau
    assert "31/01/2020" not in m.mo(), "trong ngày đã soát thì thôi"
    m.lui_so()
    m.quy_dinh.append("- Tặng nón đến hết 02/02/2020.")
    dau = m.mo()
    assert "31/01/2020" not in dau.split("Người dùng chưa biết")[1].split("Đến lúc")[0] and "Tặng nón" in dau.split("Người dùng chưa biết")[1]
    assert "quá hạn mà chưa xử lý: Khuyến mãi" in dau
    m.lui_so()
    assert "Đến lúc bảo trì" not in m.mo(), "mỗi tuần nhắc một lần"
    m.lui_so(8)
    m.quy_dinh = [f"- Điều {i}." for i in range(41)]
    assert "41 quy định" in m.mo()


def test_so_dai_van_nhanh_va_tra_ra_viec_cu(m, tmp_path):
    """So với chính một sổ ngắn trên cùng máy, xen kẽ từng lần: máy đang bận thì cả hai cùng chậm."""
    ngan = May(tmp_path / "ngan")
    m.nha.mkdir(parents=True)
    xua = {"luc": "2024-01-02 08:00:00", "buoc": "xin", "ma": "x", "bam": "", "phien": "x", "cong_cu": GUI, "vao": {"to": "xua@xua.example"}, "nho": "gửi"}
    (m.nha / "so.jsonl").write_text("\n".join(json.dumps(x) for x in [xua, *[{"luc": "2024-02-02 08:00:00", "buoc": "nho", "phien": "y", "chu": "x" * 900}] * 3500]) + "\n", "utf-8")
    lan = {m: [], ngan: []}
    for x in lan:
        x.gui("tuan@nha.example", "lần đầu còn phải đọc cả sổ")
    for i in range(15):
        for x, ds in lan.items():
            t = time.perf_counter()
            x.gui("tuan@nha.example", f"lần {i}")
            ds.append(time.perf_counter() - t)
    dai, vua = sorted(lan[m])[7], sorted(lan[ngan])[7]
    assert dai < vua * 2 + 0.005, (dai, vua)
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
