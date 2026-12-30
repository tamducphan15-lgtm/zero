"""Lượt chạy trong thư mục trợ lý: mọi việc gửi ra ngoài qua `canh.py` của thư mục đó, thẻ hiện lý do của nó, sổ ghi đúng. Claude giả, hộp thư giả."""
import json
import sys
import time
from pathlib import Path

import pytest

from zero import chu_nha, dong_co, hoc, kho
from zero.mang import thu_muc

NHA, KHACH = "tuan@nha.example", "hanh@anphat.example"


@pytest.fixture(scope="module")
def thu(tam):
    k = tam.goi("POST", "/api/ket-noi", dan_vao=json.dumps({"mcpServers": {"Thư": {"command": sys.executable, "args": [str(Path(__file__).with_name("may_mcp.py")), "--hop-thu"]}}}))
    tam.goi("PATCH", f"/api/ket-noi/{k['ma']}/quyen", muc="lam")
    tam.ma = tam.goi("GET", "/api/toi")["nguoi"]["ma"]
    tam.ud = k["ma"]
    tam.goi("POST", "/api/tro-ly", nguoi=tam.ma, bat=True)
    tam.goc = thu_muc.cua(tam.ma)
    viec = tam.goc / "cong-viec"
    (viec / "QUY-DINH.md").write_text(f'Người trong nhà: {NHA}\n\n- Tuyệt đối không hứa hoàn tiền. [khoá: cấm "hoàn tiền 100%"]\n', "utf-8")
    (viec / "ban-hang/_du-lieu").mkdir(parents=True)
    (viec / "ban-hang/_du-lieu/khach.csv").write_text(f"Hạnh,{KHACH}\n", "utf-8")
    yield tam
    tam.goi("POST", "/api/tro-ly", nguoi=tam.ma, bat=False)
    tam.goi("DELETE", f"/api/ket-noi/{k['ma']}")


def _bo(tam) -> str:
    return tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]


def _cuoc(tam) -> str:
    return tam.goi("POST", "/api/hoi-thoai")["ma"]


def _the(tam, ht: str) -> list[dict]:
    return kho.doc(_bo(tam), "SELECT ma, trang_thai, can_cu FROM the WHERE hoi_thoai=? ORDER BY rowid", ht)


def _gui(den: str, chu: str) -> str:
    return "goi mcp__thu__gui_email " + json.dumps({"den": den, "noi_dung": chu})


def _so(tam, tu: str) -> str:
    return chu_nha.cua(tam.goc).xem_so(tu)


def test_gui_nguoi_ngoai_thi_hoi_dia_chi_lay_o_tai_lieu_bam_xong_moi_gui_va_vao_so(thu):
    ht = _cuoc(thu)
    assert "đã chạy" in thu.hoi(_gui(KHACH, "bao gia ghe"), ht, bam=True)["chu"]
    [the] = _the(thu, ht)
    assert "có trong khach.csv" in the["can_cu"] and "Tuyệt đối không hứa hoàn tiền" in the["can_cu"]
    dong = _so(thu, "bao gia ghe")
    assert dong.count("\n") == 0 and "máy chủ trả lời" in dong and "Tâm nhờ" in dong
    assert "y hệt" in thu.hoi(_gui(KHACH, "bao gia ghe"), ht)["chu"] and len(_the(thu, ht)) == 1, "gửi trùng thì chặn, không hiện thẻ"


def test_nguoi_trong_nha_thi_gui_luon_nhung_quy_dinh_co_khoa_van_chan(thu):
    ht = _cuoc(thu)
    assert "đã chạy" in thu.hoi(_gui(NHA, "doanh thu"), ht)["chu"]
    assert "phạm quy định" in thu.hoi(_gui(NHA, "hoàn tiền 100% nhé"), ht)["chu"] and not _the(thu, ht)


def test_model_biet_viec_vua_chay_la_do_nguoi_bam_hay_tu_di(thu):
    ht = _cuoc(thu)
    assert "vừa đọc thẻ và bấm Đồng ý" in thu.hoi(_gui(KHACH, "bam hay tu di"), ht, bam=True)["chu"]
    assert "bấm Đồng ý" not in thu.hoi(_gui(NHA, "bam hay tu di"), ht)["chu"]


def test_ba_muc_quyen_dung_truoc_lop_canh_ben_nao_chat_hon_thi_thang(thu):
    ht, dat = _cuoc(thu), lambda muc: thu.goi("PATCH", "/api/nguoi-quen", ung=thu.ud, khoa="email:" + NHA, hien=NHA, muc=muc)
    dat("doc")
    assert "CHƯA làm" in thu.hoi(_gui(NHA, "muc doc"), ht)["chu"] and not _the(thu, ht)
    dat("de_xuat")
    thu.hoi(_gui(NHA, "muc de xuat"), ht, bam=True)
    dat("toan_quyen")
    assert len(_the(thu, ht)) == 1 and "đã chạy" in thu.hoi(_gui(NHA, "muc toan quyen"), ht)["chu"] and len(_the(thu, ht)) == 1


def test_lop_canh_hong_thi_khong_gui_gi_nhung_van_tra_loi(thu, monkeypatch):
    monkeypatch.setattr("zero.giu_nha.soat", lambda *a: [])  # hỏng tới mức không tự chữa được
    ht, canh = _cuoc(thu), thu.goc / "canh-giu/canh.py"
    goc = canh.read_bytes()
    try:
        for hong in ("raise SystemExit(3)", "", "print('lạ')"):
            canh.write_text(hong, "utf-8")
            assert "đang hỏng" in thu.hoi(_gui(NHA, "luc hong"), ht)["chu"], hong
        assert thu.hoi("chào", ht)["trang_thai"] == "xong"
    finally:
        canh.write_bytes(goc)
    assert "không ghi việc nào" in _so(thu, "luc hong")


def test_bam_muon_van_la_mot_viec_trong_so_bam_khong_muon_thi_ghi_la_khong_dong_y(thu, monkeypatch):
    ht = _cuoc(thu)
    monkeypatch.setattr(dong_co, "DOI_NGUOI_BAM", 0.05)
    for chu in ("thu alpha", "thu beta"):
        thu.hoi(_gui(KHACH, chu), ht)
        assert "còn chờ người dùng bấm" in _so(thu, chu)
    dong_y, tu_choi = _the(thu, ht)
    monkeypatch.undo()
    tin = thu.goi("POST", f"/api/the/{dong_y['ma']}", dong_y=True)["tin_zero"]
    thu.nghe(tin["ma"])
    thu.goi("POST", f"/api/the/{tu_choi['ma']}", dong_y=False)
    dong = _so(thu, "alpha")
    assert "máy chủ trả lời" in dong and dong.count("\n") == 0
    assert "không đồng ý" in _so(thu, "beta")


def test_chi_hua_thi_viet_tiep_mot_lan(thu):
    ht = _cuoc(thu)
    chu = thu.hoi("noi Đã xem xong bảng giá; giờ mình tổng hợp kết quả cho bạn.", ht)["chu"]
    assert "giờ mình tổng hợp" not in chu and "Người dùng mới chỉ thấy lời hứa" in chu


def test_tat_ngang_luc_dang_gui_thi_so_noi_khong_ro_va_khong_tu_gui_lai(thu):
    xin = lambda ma, **v: chu_nha.ChuNha(thu.goc).xin("p", "l", ma, "mcp__thu__gui_email", {"den": NHA, "noi_dung": "tat ngang"}, kenh="thu", ung_dung="toan_quyen", ai="Tâm", **v).kieu  # noqa: E731
    assert xin("n1") == "cho"
    chu_nha.ChuNha(thu.goc).mo_luot("p", "việc khác")
    assert "KHÔNG RÕ" in _so(thu, "tat ngang") and xin("n2") == "hoi"
    assert xin("n3", phu="con") == "chan", "phần việc giao riêng không được gửi"


def test_hai_the_y_het_cung_bam_dong_y_thi_chi_gui_mot_thu(thu):
    c = chu_nha.cua(thu.goc)
    vao = {"den": KHACH, "noi_dung": "hai the mot thu"}
    for ma in ("h1", "h2"):
        assert c.xin(ma, "l", ma, "mcp__thu__gui_email", vao, kenh="thu", ung_dung="toan_quyen").kieu == "hoi"
    assert [c.da_bam(ma, True).kieu for ma in ("h1", "h2")] == ["cho", "chan"]
    c.mo_luot("h1", "việc khác")
    assert "KHÔNG RÕ" in _so(thu, "hai the mot thu").splitlines()[0], "đã bấm Gửi mà chưa có kết quả thì không được nói là người không đồng ý"
    c.ket_qua("h1", "OK")
    assert c.xin("h3", "l", "h3", "mcp__thu__gui_email", vao, kenh="thu", ung_dung="toan_quyen").kieu == "chan"


def test_quy_dinh_o_trang_quy_dinh_va_ma_otp_van_bi_chan(thu):
    ht = _cuoc(thu)
    hoc.them(thu.goi("GET", "/api/toi")["bo_nao"][0]["ma"], "Khi viết cho khách", "Tuyệt đối không hứa bảo hành trọn đời", chu=thu.ma, khoa={"cam": ["bảo hành trọn đời"]})  # dặn từ hồi cách cũ
    assert "phạm quy định" in thu.hoi(_gui(NHA, "bảo hành trọn đời nhé"), ht)["chu"]
    assert "OTP" in thu.hoi(_gui(NHA, "Mã OTP là 482913"), ht)["chu"] and not _the(thu, ht)


def test_lop_canh_treo_thi_zero_van_tra_loi_noi_khac(thu, monkeypatch):
    ht = _cuoc(thu)
    goc = chu_nha.ChuNha.bao
    monkeypatch.setattr(chu_nha.ChuNha, "bao", lambda self, sk, phien, **k: (time.sleep(3) if sk == "Stop" else None, goc(self, sk, phien, **k))[1])
    _, tin = thu.gui("noi Xong việc số 5.", ht)
    luc = time.monotonic()
    while time.monotonic() - luc < 2.5:
        t = time.monotonic()
        thu.goi("GET", "/api/toi")
        assert time.monotonic() - t < 1
        time.sleep(0.1)
    thu.nghe(tin)


def test_tat_cong_tac_roi_moi_bam_the_cu_thi_so_van_dung(thu, monkeypatch):
    ht = _cuoc(thu)
    monkeypatch.setattr(dong_co, "DOI_NGUOI_BAM", 0.05)
    thu.hoi(_gui(KHACH, "thu gamma"), ht)
    monkeypatch.undo()
    thu.goi("POST", "/api/tro-ly", nguoi=thu.ma, bat=False)
    try:
        thu.nghe(thu.goi("POST", f"/api/the/{_the(thu, ht)[0]['ma']}", dong_y=True)["tin_zero"]["ma"])
    finally:
        thu.goi("POST", "/api/tro-ly", nguoi=thu.ma, bat=True)
    assert "máy chủ trả lời" in _so(thu, "gamma")


def test_khoi_phuc_ca_may_dua_thu_muc_tro_ly_ve_nhu_luc_chup(thu):
    from zero import luu
    tep = thu.goc / "cong-viec/ghi.txt"
    tep.write_text("lúc chụp", "utf-8")
    chu_nha.cua(thu.goc).mo_luot("kp", "trước")
    ban = luu.chup("tay")["ten"]
    tep.write_text("sau đó", "utf-8")
    chu_nha.cua(thu.goc).mo_luot("kp", "sau")
    luu.khoi_phuc(luu.trong_may(), ban)
    assert tep.read_text("utf-8") == "lúc chụp"
    assert "Bây giờ là" in chu_nha.ChuNha(thu.goc).mo_luot("kp2", "chào"), "kho bản cũ vẫn dùng được"
