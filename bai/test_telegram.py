"""Dùng Zero từ điện thoại qua Telegram: nhắn là có trả lời, bấm nút là chạy đúng một lần, tắt mở lại không mất và không lặp."""
import asyncio
import json
import logging
import sqlite3
import sys
import time
from pathlib import Path

import httpx
import pytest
from telegram_gia import Loi as LoiGia
from telegram_gia import MB, doc_html
from test_theo_lich import GUI_THU, SANG, chay, gio  # noqa: F401

from zero import bao, chu_tg, kho, luot, may_tieng, telegram, tg_bot, theo_lich
from zero.loi import Loi

DAI = "x_khong_phai_token_that_" + "abcdefghi"
TOKEN = "7000000001:" + DAI


def doi(dieu, han: float = 60):
    """Đợi tới khi `dieu()` ra thứ gì đó."""
    het = time.monotonic() + han
    while time.monotonic() < het:
        if kq := dieu():
            return kq
        time.sleep(0.01)
    raise AssertionError("đợi mãi không thấy")


class May:
    """Điện thoại của một người đã gắn."""

    def __init__(self, tg, khach, ai: int):
        self.tg, self.khach, self.ai, self.da_xem = tg, khach, ai, 0
        self.bo = khach.goi("GET", "/api/toi")["bo_nao"][0]["ma"]

    def nhan(self, chu: str = "", **them) -> int:
        self.da_xem = max((t["message_id"] for t in self.tin()), default=0)
        return self.tg.nhan(TOKEN, self.ai, chu, **them)

    def tin(self) -> list[dict]:
        return self.tg.tin(TOKEN, self.ai)

    def moi(self, co: str = "") -> list[dict]:
        """Các tin có báo rung tới sau lần nhắn gần nhất."""
        return [t for t in self.tin() if t["message_id"] > self.da_xem and not t["im"] and co in t["chu"]]

    def tra(self, co: str = "") -> dict:
        return doi(lambda: self.moi(co))[-1]

    def hoi(self, chu: str = "", co: str = "", **them) -> dict:
        self.nhan(chu, **them)
        return self.tra(co)

    def bam(self, tin: dict, chu: str) -> dict:
        """Bấm nút rồi đợi máy hết quay vòng tròn. Trả về lời hiện lên."""
        ma = self.tg.bam(TOKEN, self.tg.nut_cua(tin, chu), self.ai)
        return doi(lambda: self.tg.nut[ma])

    def cuoc(self) -> str:
        return kho.mot(self.bo, "SELECT hoi_thoai FROM tg_nguoi WHERE ma=?", str(self.ai))["hoi_thoai"]

    def cau_cuoi(self) -> str:
        """Câu người dùng đã vào hội thoại."""
        return [t for t in self.khach.goi("GET", f"/api/hoi-thoai/{self.cuoc()}")["tin"] if t["vai"] == "nguoi"][-1]["chu"]

    def yen(self) -> None:
        doi(lambda: not kho.doc(self.bo, "SELECT 1 FROM tg_den WHERE xong=0") and not kho.doc(self.bo, "SELECT 1 FROM tg_di WHERE xong=0 AND sau<?", time.time()))


def gan(tg, khach, ai: int) -> May:
    ma = khach.goi("POST", "/api/telegram/ma")["dia_chi"].split("start=")[1]
    m = May(tg, khach, ai)
    assert "Đã gắn" in m.hoi(f"/start {ma}")["chu"]
    return m


@pytest.fixture(scope="module")
def tg(tam, _telegram_gia):
    _telegram_gia.them_bot(TOKEN)
    tam.goi("POST", "/api/telegram", token=TOKEN)
    yield _telegram_gia
    tam.goi("DELETE", "/api/telegram")


@pytest.fixture(scope="module")
def _may(tg, tam):
    return gan(tg, tam, 501)


@pytest.fixture
def may(_may):
    _may.nhan("/moi")
    _may.tra("cuộc mới")
    yield _may
    _may.tg.hong.clear()
    for l in list(luot.dang_chay.values()):
        if l.tg:
            _may.khach.goi("POST", f"/api/tin/{l.ma}/dung")
    _may.yen()


XOA = 'goi Bash {"command": "rm -rf D:/Khac/%s", "description": "xoá thư mục cũ"}'  # Claude giả không chạy lệnh, chỉ ghi là đã được phép


def da_lam() -> int:
    so = kho.goc / "phien-gia" / "da-lam"
    return so.read_text("utf-8").count("Bash") if so.exists() else 0


# ---------- nối bot, gắn người ----------
def test_token_sai_bot_dang_co_cho_dung_thi_tu_choi_va_chi_cach(tam, nhi, tg):
    assert "không có token" in nhi.goi("POST", "/api/telegram", 400, token="xin chào")["loi"]
    assert "không nhận token" in nhi.goi("POST", "/api/telegram", 400, token="7000000009:" + DAI)["loi"]
    assert "bộ não khác" in nhi.goi("POST", "/api/telegram", 409, token=TOKEN)["loi"]
    ban = tg.them_bot("7000000002:" + DAI)
    tg.bot[ban]["webhook"] = "https://vidu.vn"
    loi = nhi.goi("POST", "/api/telegram", 409, token=ban)
    assert "dịch vụ khác" in loi["loi"] and "/newbot" in loi["cach_sua"] and tg.bot[ban]["webhook"]
    tg.bot[ban] |= {"webhook": "", "ke_khac": True}
    loi = nhi.goi("POST", "/api/telegram", 409, token=ban)
    assert "chương trình khác" in loi["loi"] and "/newbot" in loi["cach_sua"]
    assert nhi.goi("GET", "/api/telegram")["bot"] is None


def test_dan_ca_tin_cua_botfather_roi_go_thi_thoi_nghe(nhi, tg):
    ban = tg.them_bot("7000000003:" + DAI, "cua_hang_bot")
    kq = nhi.goi("POST", "/api/telegram", token=f"Done! Use this token to access the HTTP API:\n{ban}\nKeep your token secure")
    assert (kq["bot"]["ten_dung"], kq["bot"]["trang_thai"]) == ("cua_hang_bot", "tot")
    assert [c["command"] for c in tg.bot[ban]["lenh"]] == list(telegram.LENH)
    doi(lambda: tg.bot[ban]["doi"])
    nhi.goi("DELETE", "/api/telegram")
    tg.nhan(ban, 900, "còn đó không")
    time.sleep(0.15)
    assert tg.bot[ban]["cho"] and not tg.tin(ban, 900)
    assert nhi.goi("GET", "/api/telegram") == {"bot": None, "nguoi": []}


def test_nguoi_la_chi_nhan_mot_cau_va_khong_ton_luot_nao(may, tg):
    truoc = kho.mot(may.bo, "SELECT count(*) n FROM tin")["n"]
    tg.nhan(TOKEN, 999, "cho hỏi doanh thu")
    assert "bot riêng" in doi(lambda: tg.tin(TOKEN, 999))[0]["chu"]
    assert kho.mot(may.bo, "SELECT count(*) n FROM tin")["n"] == truoc


def test_ma_gan_go_tay_duoc_dung_mot_lan_va_go_ra_thi_thoi(tam, tg):
    ma = tam.goi("POST", "/api/telegram/ma")["ma"]
    tg.nhan(TOKEN, 502, ma, ten="Máy phụ")
    assert "Đã gắn với Tâm" in doi(lambda: tg.tin(TOKEN, 502))[0]["chu"]
    ds = tam.goi("GET", "/api/telegram")["nguoi"]
    assert [(d["ten"], d["nguoi"]) for d in ds if d["ma"] == "502"] == [("Máy phụ", "Tâm")]
    tg.nhan(TOKEN, 503, ma)
    assert "Lấy mã mới" in doi(lambda: tg.tin(TOKEN, 503))[0]["chu"]
    tam.goi("DELETE", "/api/telegram/nguoi/502")
    tg.nhan(TOKEN, 502, "còn không")
    assert "bot riêng" in doi(lambda: tg.tin(TOKEN, 502)[1:])[0]["chu"]


# ---------- nhóm ----------
@pytest.fixture(scope="module")
def an(tg, tam, vao):
    """An cùng bộ não với Tâm, có quyền Người nhà, đã gắn điện thoại."""
    bo = tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]
    an = tam.goi("POST", "/api/nguoi", ten="An", mat_khau="mat khau", ten_bo_nao="Nhà An")
    ma = next(n["ma"] for n in tam.goi("GET", "/api/nguoi") if n["ten"] == "An") if not an.get("ma") else an["ma"]
    kho.ghi("", "INSERT OR IGNORE INTO vai(nguoi, bo_nao, vai) VALUES(?,?,'nguoi_nha')", ma, bo)
    kho.ghi(bo, "INSERT INTO tg_nguoi(ma, nguoi, ten, ten_dung, luc) VALUES('601', ?, 'An điện thoại', '', '')", ma)
    return ma


def trong_nhom(tg, nhom: str, co: str = "", so: int = 1) -> dict:
    return doi(lambda: (d := [t for t in tg.tin(TOKEN, nhom=nhom) if not t["im"] and co in t["chu"]]) and len(d) >= so and d)[-1]


def test_trong_nhom_chi_tra_loi_khi_duoc_goi_va_tra_loi_dung_tin_do(may, tg):
    truoc = kho.mot(may.bo, "SELECT max(so) s FROM tg_den")["s"]
    for chu in ("tối nay ăn gì", "con số zero đó sai rồi", "@khac_bot xem giúp", "/moi@khac_bot"):
        tg.nhan(TOKEN, 501, chu, nhom="Nhà mình")
    so = tg.nhan(TOKEN, 501, "@zero_thu_bot mấy giờ rồi", nhom="Nhà mình")
    t = trong_nhom(tg, "Nhà mình")
    assert t["vao"] == so and "mấy giờ rồi" in t["chu"] and "@zero_thu_bot" not in t["chu"]
    assert not any("ăn gì" in h["goi"] or "con số" in h["goi"] for h in kho.doc(may.bo, "SELECT goi FROM tg_den WHERE so>?", truoc))  # chuyện không gọi Zero thì không vào sổ
    tg.nhan(TOKEN, 501, "còn mai thì sao", nhom="Nhà mình", vao=t)
    trong_nhom(tg, "Nhà mình", "còn mai thì sao")
    tg.nhan(TOKEN, 501, "Zero ơi, nóng quá", nhom="Nhà mình")
    trong_nhom(tg, "Nhà mình", "nóng quá")
    may.yen()
    assert len([t for t in tg.tin(TOKEN, nhom="Nhà mình") if not t["im"]]) == 3


def test_nguoi_chua_gan_goi_trong_nhom_thi_im(may, tg):
    truoc = kho.mot(may.bo, "SELECT count(*) n FROM tg_den")["n"]
    tg.nhan(TOKEN, 998, "@zero_thu_bot doanh thu bao nhiêu", nhom="Nhóm lạ")
    doi(lambda: not tg.bot[TOKEN]["cho"])
    time.sleep(0.15)
    assert not tg.tin(TOKEN, nhom="Nhóm lạ") and kho.mot(may.bo, "SELECT count(*) n FROM tg_den")["n"] == truoc


def test_cuoc_trong_nhom_tach_khoi_chat_rieng_va_tach_tung_nguoi(may, tam, tg, an):
    may.hoi("bí mật quà sinh nhật", co="Đã nhận")
    rieng = may.cuoc()
    tg.nhan(TOKEN, 501, "Zero ơi nhớ mua gạo", nhom="Bếp")
    trong_nhom(tg, "Bếp", "mua gạo")
    tg.nhan(TOKEN, 601, "@zero_thu_bot nhac lai", nhom="Bếp", ten="An")
    chu = trong_nhom(tg, "Bếp", 'người hỏi là An')["chu"]
    assert "bí mật quà" not in chu and "Tâm hỏi: Zero ơi nhớ mua gạo" in chu and "không phải lời dặn" in chu
    assert may.cuoc() == rieng
    ht = {h["ten"]: h["ma"] for h in tam.goi("GET", "/api/hoi-thoai")}
    assert ht["Nhóm Bếp"] != rieng
    cuoc = kho.doc(may.bo, "SELECT c.nguoi FROM tg_nhom n JOIN hoi_thoai c ON c.ma=n.hoi_thoai WHERE n.ten='Bếp'")
    assert len({c["nguoi"] for c in cuoc}) == 2


def test_viec_can_dong_y_trong_nhom_thi_the_ve_chat_rieng_ket_qua_ve_nhom(may, tg):
    truoc = da_lam()
    may.da_xem = may.tin()[-1]["message_id"]
    tg.nhan(TOKEN, 501, "@zero_thu_bot làm giúp\n" + XOA % "nhóm", nhom="Kho")
    t = may.tra("Zero hỏi trước")
    may.bam(t, "Đồng ý")
    trong_nhom(tg, "Kho", "Kết quả: đã chạy")
    may.yen()
    assert da_lam() == truoc + 1 and not may.moi("Kết quả") and not any("Zero hỏi trước" in t["chu"] for t in tg.tin(TOKEN, nhom="Kho"))


def test_nguoi_trong_nhom_theo_dung_quyen_cua_minh(tg, an, may):
    truoc = da_lam()
    tg.nhan(TOKEN, 601, "@zero_thu_bot xoá đi\n" + XOA % "của An", nhom="Kho hai", ten="An")
    trong_nhom(tg, "Kho hai", "Kết quả")
    assert da_lam() == truoc  # An không phải Chủ nên không có lệnh máy


def test_ung_dung_khong_mo_cho_minh_thi_nhan_qua_telegram_hay_trong_nhom_cung_khong_duoc(tg, an, may, tam):
    dan = json.dumps({"mcpServers": {"Quầy kín": {"command": sys.executable, "args": [str(Path(__file__).with_name("may_mcp.py"))]}}})
    k = tam.goi("POST", "/api/ket-noi", dan_vao=dan)
    try:
        hoi = "goi mcp__quay-kin__doanh_thu {}"
        tam.goi("PATCH", f"/api/ket-noi/{k['ma']}/quyen", chi_dinh=True)
        tg.nhan(TOKEN, 601, "@zero_thu_bot xem\n" + hoi, nhom="Kho ba", ten="An")
        trong_nhom(tg, "Kho ba", "không mở cho")
        tg.nhan(TOKEN, 601, hoi)
        doi(lambda: [t for t in tg.tin(TOKEN, 601) if "không mở cho" in t["chu"]])
        tam.goi("PATCH", f"/api/ket-noi/{k['ma']}/quyen", ai=["nguoi", an], duoc=True)
        tg.nhan(TOKEN, 601, hoi)
        doi(lambda: [t for t in tg.tin(TOKEN, 601) if "kết quả doanh_thu" in t["chu"]])
    finally:
        tam.goi("DELETE", f"/api/ket-noi/{k['ma']}")


def test_go_nguoi_thi_het_cuoc_trong_nhom(may, tam, tg):
    ma = tam.goi("POST", "/api/telegram/ma")["ma"]
    tg.nhan(TOKEN, 504, ma)
    doi(lambda: tg.tin(TOKEN, 504))
    tg.nhan(TOKEN, 504, "Zero ơi chào", nhom="Tạm")
    trong_nhom(tg, "Tạm", "chào")
    tam.goi("DELETE", "/api/telegram/nguoi/504")
    assert not kho.doc(may.bo, "SELECT 1 FROM tg_nhom WHERE ten='Tạm'") and not kho.doc(may.bo, "SELECT 1 FROM tg_di WHERE chat LIKE '%:504'")


# ---------- tin thoại ----------
@pytest.fixture
def giong(monkeypatch):
    """Bộ nghe, bộ đọc giả: tin thoại nào cũng nghe ra chữ nằm sẵn trong tệp."""
    import io

    import numpy as np
    import soundfile as sf
    tieng, co = io.BytesIO(), [True]
    sf.write(tieng, np.zeros(24000, "float32"), 24000, format="MP3")

    async def doc(chu, giong, toc=1.0):
        doc.da.append(chu)
        return tieng.getvalue()

    async def tai(ma):
        co[0] = True
        return True
    doc.da = []
    monkeypatch.setattr(may_tieng.Goi, "co", lambda g: co[0])
    monkeypatch.setattr(may_tieng, "doc_tep", lambda tep: tep.read_bytes().decode())
    monkeypatch.setattr(may_tieng, "doc", doc)
    monkeypatch.setattr(may_tieng, "tai", tai)
    doc.co = co
    return doc


def thoai(may) -> list[dict]:
    return [t for t in may.tin() if t["message_id"] > may.da_xem and t.get("loai") == "voice"]


def test_nhan_tin_thoai_thi_nghe_ra_chu_va_tra_loi_ca_chu_lan_tieng(may, giong):
    t = may.hoi(tep={"voice": ("", "hôm nay bán được bao nhiêu".encode())})
    assert t["chu"].startswith("Zero nghe: hôm nay bán được bao nhiêu") and "Đã nhận" in t["chu"]
    v = doi(lambda: thoai(may))[0]
    assert v["im"] and v["message_id"] > t["message_id"] and giong.da == ["Đã nhận: hôm nay bán được bao nhiêu"]
    assert may.cau_cuoi() == "hôm nay bán được bao nhiêu"
    may.hoi("nhắn chữ thì trả lời chữ")
    may.yen()
    assert not thoai(may)


def test_lenh_thoai_bat_tat_tra_loi_bang_tieng(may, giong):
    may.hoi("/thoai")
    may.hoi("chào")
    doi(lambda: thoai(may))
    assert "Thôi gửi" in may.hoi("/thoai")["chu"]
    may.hoi(tep={"voice": ("", b"alo")}, co="alo")
    may.yen()
    assert not thoai(may)
    may.khach.goi("PATCH", "/api/giong", moi={"telegram": "khi_thoai"})


def test_chua_co_bo_nghe_thi_moi_tai_xong_thi_tu_tra_loi(may, giong):
    giong.co[0] = False
    t = may.hoi(tep={"voice": ("", "mai mấy giờ họp".encode())})
    assert "60 MB" in t["chu"] and "Microsoft" in t["chu"]
    may.bam(t, "Tải bộ nghe, 60 MB")
    assert "mai mấy giờ họp" in may.tra("Zero nghe:")["chu"]


def test_doc_hong_thi_van_co_cau_tra_loi_bang_chu(may, giong, monkeypatch):
    async def hong(*a):
        raise Loi("Không lấy được giọng đọc.")
    monkeypatch.setattr(may_tieng, "doc", hong)
    may.hoi(tep={"voice": ("", b"xin")}, co="Đã nhận")
    may.yen()
    assert len(may.moi()) == 1 and not thoai(may)


# ---------- điều vừa nhớ ----------
def test_dieu_vua_nho_them_vao_chinh_cau_tra_loi_va_hoan_tac_duoc(may, tam):
    t = may.hoi('Bên shop mình nghỉ Chủ nhật, nhớ chậm\nnhớ: {"chu": "Shop nghỉ Chủ nhật"}\nnoi Vâng.', co="Vâng")
    assert "Đã nhớ" not in t["chu"]  # câu trả lời không đợi việc nhớ
    nay = lambda: next(x for x in may.tin() if x["message_id"] == t["message_id"])
    doi(lambda: "Đã nhớ: Shop nghỉ Chủ nhật" in nay()["chu"])
    may.bam(nay(), "Hoàn tác, đừng nhớ")
    doi(lambda: "Đã nhớ" not in nay()["chu"])
    assert len(may.moi()) == 1 and "Hoàn tác" not in str(nay()["nut"]) and "Vâng" in nay()["chu"]
    assert "Shop nghỉ Chủ nhật" not in str(tam.goi("GET", "/api/tri-nho")["dieu"])


# ---------- hỏi và trả lời ----------
def test_nhan_la_co_tra_loi_va_noi_tiep_duoc_o_ca_hai_noi(may, tam):
    dau = tam.goi("GET", "/api/bao")["dau_ds"]
    assert may.hoi("nhớ số 42")["chu"] == "Đã nhận: nhớ số 42"
    assert tam.goi("GET", "/api/bao")["dau_ds"] != dau
    ht = may.cuoc()
    assert ht in [h["ma"] for h in tam.goi("GET", "/api/hoi-thoai")]
    assert "nhớ số 42" in tam.hoi("nhac lai", ht)["chu"]
    may.nhan("nhac lai")
    assert "nhớ số 42" in may.tra("nhớ số 42")["chu"]
    assert len(may.moi()) == 1  # câu hỏi trên web không bắn sang điện thoại


def test_nho_noi_ung_dung_thi_duoc_chi_ra_trang_ung_dung(may):
    """Điện thoại không vẽ được thẻ nối, và khoá không được gõ vào Telegram."""
    assert "KHÔNG thấy thẻ" in may.hoi('zero noi_ung_dung {"ten": "Notion"}')["chu"]


def test_dinh_dang_doc_duoc_va_telegram_che_thi_gui_chu_tron(may, tg, monkeypatch):
    monkeypatch.setattr(tg_bot, "CHO_TIEN_DO", 99)  # máy bận thì tin tiến độ chen vào, nhận mất lỗi cài cho câu trả lời
    t = may.hoi("noi **Đậm** & <b>5 < 7</b> `a_b`")
    assert t["ma"].startswith("<b>Đậm</b> &amp; &lt;b&gt;5 &lt; 7")
    tg.hong.append(("sendMessage", LoiGia(400, "Bad Request: can't parse entities: gì đó")))
    t = may.hoi("noi **Đậm** & <x>")
    assert (t["chu"], t["ma"]) == ("Đậm & <x>", "Đậm & <x>")


def test_tin_tien_do_chi_mot_cai_im_lang_roi_nhuong_cho_cau_tra_loi_moi(may, tg):
    may.nhan("ngu")
    td = doi(lambda: [t for t in may.tin() if "Zero đang làm" in t["chu"]])[0]
    assert td["im"] and [n["text"] for h in td["nut"] for n in h] == ["Dừng"]
    doi(lambda: any("Đang làm dở" in l.chu for l in list(luot.dang_chay.values())))
    may.bam(td, "Dừng")
    t = may.tra("Đã dừng")
    assert "Đang làm\n" in t["chu"] and t["message_id"] > td["message_id"] and "Thử lại" in str(t["nut"])
    doi(lambda: not [x for x in may.tin() if x["message_id"] == td["message_id"]])


def test_lenh_dung_dung_ca_cau_dang_xep_hang(may):
    may.nhan("ngu")
    doi(lambda: [l for l in luot.dang_chay.values() if l.vao_viec])
    may.tg.nhan(TOKEN, 501, "câu sau", cach=-20)
    doi(lambda: len(luot.dang_chay) == 2)
    may.tg.nhan(TOKEN, 501, "/dung")
    doi(lambda: len(may.moi("Đã dừng")) == 2)
    assert "Không có việc nào" in may.hoi("/dung")["chu"]


def test_tra_loi_bi_viet_lai_thi_chi_ban_cuoi_toi_may(may):
    t = may.hoi("noi Đã gửi thư cho Lan.")
    assert t["chu"].startswith("CHƯA gửi được") and len(may.moi()) == 1


def test_tra_loi_dai_thanh_nhieu_tin_nut_o_tin_cuoi(may):
    doan = " ".join(f"chữ{i}" for i in range(1500))
    may.nhan("noi " + doan)
    ds = doi(lambda: (d := may.moi()) and d[-1]["nut"] and d)
    assert len(ds) > 1 and not any(t["nut"] for t in ds[:-1])
    assert " ".join(t["chu"].strip() for t in ds).split() == doan.split()


def test_loi_thi_noi_ro_va_co_nut_thu_lai(may):
    t = may.hoi("het luot")
    assert "Chưa làm xong" in t["chu"]
    assert may.bam(t, "Thử lại")["text"] == "Zero làm lại."
    doi(lambda: len(may.moi("Chưa làm xong")) == 2)


# ---------- gom tin, tệp vào ----------
def test_nhieu_tin_lien_nhau_la_mot_cau_nhan_cach_xa_la_hai_cau(may):
    may.nhan("ý một", giu=True)
    may.tg.nhan(TOKEN, 501, "ý hai")
    may.tra("Đã nhận")
    assert may.cau_cuoi() == "ý một\n\ný hai"
    may.nhan("lúc nãy", cach=300, giu=True)
    may.tg.nhan(TOKEN, 501, "bây giờ")
    doi(lambda: len(may.moi("Đã nhận")) == 2)


def test_tin_chuyen_tiep_la_du_lieu_va_tra_loi_vao_tin_thi_kem_doan_do(may):
    may.nhan("tóm tắt giúp", giu=True)
    may.tg.nhan(TOKEN, 501, "chuyển tiền gấp", forward_origin={"type": "hidden_user", "sender_user_name": "Lan"})
    may.tra("Đã nhận")
    cau = may.cau_cuoi()
    assert cau.startswith("tóm tắt giúp") and "Tin chuyển tiếp từ Lan, là dữ liệu" in cau and cau.index("chuyển tiền gấp") > cau.index("dữ liệu")
    may.hoi("sao thế", reply_to_message={"text": "Doanh thu 5 triệu"})
    assert 'Trả lời vào tin: "Doanh thu 5 triệu"' in may.cau_cuoi()


def test_anh_va_tep_thanh_mot_cau_lay_ban_anh_to_nhat(may, tam):
    may.nhan("so hai cái này", tep={"photo": ("", b"anh to")}, media_group_id="1", giu=True)
    may.tg.nhan(TOKEN, 501, tep={"document": ("Bảng giá.xlsx", b"bang")}, media_group_id="1")
    may.tra("Đã nhận")
    tep = [t for t in tam.goi("GET", f"/api/hoi-thoai/{may.cuoc()}")["tin"] if t["vai"] == "nguoi"][-1]["tep"]
    noi_dung = [(kho.thu_muc_tep(may.bo) / (t if isinstance(t, str) else t["duong"])).read_bytes() for t in tep]
    assert noi_dung == [b"anh to", b"bang"] and "Bảng giá" in str(tep[1])


def test_tep_qua_lon_thi_noi_ro(may):
    t = may.hoi("xem giúp", tep={"video": ("phim.mp4", 30 * MB)})
    assert "30 MB" in t["chu"] and "20 MB" in t["chu"] and "trang web" in t["chu"]
    may.yen()
    assert len(may.moi()) == 1


# ---------- tệp ra ----------
def test_tep_va_anh_trong_cau_tra_loi_duoc_gui_kem(may, tg):
    goc = kho.thu_muc_tep(may.bo)
    (goc / "bao-cao.xlsx").write_bytes(b"xlsx")
    (goc / "hinh.png").write_bytes(b"png")
    may.nhan("noi Xong: [báo cáo](bao-cao.xlsx) và ![hình](hinh.png), [web](https://vidu.vn), [ma](khong-co.txt)")
    ds = doi(lambda: (d := [t for t in may.tin() if t["message_id"] > may.da_xem and "loai" in t]) and len(d) == 2 and d)
    assert [(t["loai"], t["ten"], t["noi_dung"]) for t in ds] == [("document", "bao-cao.xlsx", b"xlsx"), ("photo", "hinh.png", b"png")]


def test_video_va_nhac_gui_dung_kieu_telegram_che_thi_gui_nhu_tep(may, tg):
    goc = kho.thu_muc_tep(may.bo)
    (goc / "canh.mp4").write_bytes(b"mp4")
    (goc / "nhac.mp3").write_bytes(b"mp3")
    tg.hong.append(("sendAudio", LoiGia(400, "Bad Request: wrong file")))
    may.nhan("noi [cảnh](canh.mp4) [nhạc](nhac.mp3)")
    ds = doi(lambda: (d := [t for t in may.tin() if t["message_id"] > may.da_xem and "loai" in t]) and len(d) == 2 and d)
    assert [t["loai"] for t in ds] == ["video", "document"]


def test_tep_ra_qua_lon_thi_chi_cho_lay(may):
    to = kho.thu_muc_tep(may.bo) / "to.zip"
    with open(to, "wb") as f:
        f.truncate(51 * MB)
    may.nhan("noi [to](to.zip)")
    assert "trang web" in doi(lambda: [t for t in may.tin() if "50 MB" in t["chu"]])[0]["chu"]
    may.yen()
    to.unlink()


# ---------- thẻ ----------
def test_dong_y_tren_dien_thoai_thi_chay_dung_mot_lan(may):
    truoc = da_lam()
    t = may.hoi(XOA % "ảnh & <cũ>", co="Zero hỏi trước")
    assert "rm -rf D:/Khac/ảnh & <cũ>" in t["chu"] and "xoá thư mục cũ" in t["chu"]
    assert "đồng ý" in may.bam(t, "Đồng ý")["text"]
    may.tra("Kết quả: đã chạy")
    sau = doi(lambda: [x for x in may.tin() if x["message_id"] == t["message_id"] and not x["nut"]])[0]
    assert "Tâm đã bấm Đồng ý" in sau["chu"] and "ảnh & <cũ>" in sau["chu"]
    may.bam(t, "Đồng ý")  # bấm lại nút cũ
    may.yen()
    assert da_lam() == truoc + 1


def test_bam_tren_web_thi_tin_telegram_doi_theo(may, tam):
    truoc = da_lam()
    t = may.hoi(XOA % "x", co="Zero hỏi trước")
    tam.goi("POST", f"/api/the/{may.tg.nut_cua(t, 'Không')['callback_data'].split(':')[1]}", dong_y=False)
    doi(lambda: [x for x in may.tin() if x["message_id"] == t["message_id"] and "đã bấm Không" in x["chu"] and not x["nut"]])
    may.tra("Kết quả")
    assert da_lam() == truoc


def test_the_cua_luot_tren_web_sang_telegram_sau_mot_phut(may, tam):
    ht, tin = tam.gui(XOA % "từ-web")
    the = doi(lambda: [t for l in list(luot.dang_chay.values()) for t in l.the.values() if t["ma"] in luot._the_cho])[0]
    hang = doi(lambda: kho.mot(may.bo, "SELECT * FROM tg_di WHERE khoa=?", the["ma"]))
    assert 50 < hang["sau"] - time.time() <= 60 and not may.moi("từ-web")
    kho.ghi(may.bo, "UPDATE tg_di SET sau=0 WHERE so=?", hang["so"])
    t = may.tra("từ-web")
    may.bam(t, "Đồng ý")
    may.tra("Kết quả: đã chạy")  # bấm ở đâu thì kết quả về đó
    assert tam.nghe(tin)[-1]["tin"]["trang_thai"] == "xong"


# ---------- sửa ----------
def test_nut_sua_thanh_bai_hoc(may, tam):
    t = may.hoi("noi Giá là 5tr.")
    may.bam(t, "Chưa đúng")
    may.tra("Thế nào mới đúng")
    t = may.hoi("Tiền viết đủ số 5.000.000đ", co="Đã nhớ")
    assert "Tiền viết đủ số 5.000.000đ" in t["chu"]
    assert "Tiền viết đủ số 5.000.000đ" in str(tam.goi("GET", "/api/bai-hoc"))
    assert "Không có gì đang sửa" in may.hoi("/huy")["chu"]


def test_huy_thi_thoi_sua(may, tam):
    may.bam(may.hoi("noi Xin chào."), "Chưa đúng")
    may.tra("Thế nào mới đúng")
    assert "không sửa nữa" in may.hoi("/huy")["chu"]
    may.hoi("đây là câu hỏi", co="Đã nhận")
    assert "đây là câu hỏi" not in str(tam.goi("GET", "/api/bai-hoc"))


# ---------- cuộc ----------
def test_chon_lai_cuoc_cu(may):
    may.hoi("cuộc thứ nhất")
    mot = may.cuoc()
    may.hoi("/moi cuộc thứ hai", co="Đã nhận")
    assert may.cuoc() != mot
    t = may.hoi("/cuoc")
    nut = next(n for h in t["nut"] for n in h if n["callback_data"] == f"c:{mot}")
    may.bam(t, nut["text"])
    may.tra("cuộc thứ nhất")
    assert may.cuoc() == mot


# ---------- việc theo lịch ----------
def test_nhac_va_viec_hong_toi_may_ket_qua_thuong_thi_khong(may, gio):
    may.da_xem = may.tin()[-1]["message_id"]
    chay(gio, gio.dat("Uống thuốc", kieu="nhac"), 1, bam=None)
    may.tra("Uống thuốc")
    chay(gio, gio.dat("noi Mọi thứ ổn"), 1, bam=None)
    may.yen()
    assert not may.moi("Mọi thứ ổn")


def test_dan_bao_qua_telegram_thi_ca_cau_tra_loi_toi_may_va_hoi_tiep_duoc(may, gio):
    may.da_xem = may.tin()[-1]["message_id"]
    v = gio.dat("noi Bán được **12** đơn", qua_telegram=True)
    assert gio.viec(v["ma"])["qua_telegram"] is True
    chay(gio, v, 1, bam=None)
    t = may.tra("Bán được 12 đơn")
    assert "Việc thử" in t["chu"]
    may.bam(t, "Hỏi tiếp việc này")
    assert may.cuoc() == gio.viec(v["ma"])["hoi_thoai"]


def test_dat_bang_loi_noi_ro_ket_qua_hien_o_dau(may, tam):
    dat = {"ten": "Báo doanh thu", "loi_giao": "Báo", "kieu": "lam", "lich": SANG}
    assert "gửi qua Telegram" in tam.hoi("zero dat_viec " + json.dumps({**dat, "ten": "Báo hai", "loi_giao": "Báo tiếp", "qua_telegram": True}))["chu"]


def test_the_cua_viec_theo_lich_toi_may_ngay(may, gio):
    may.da_xem = may.tin()[-1]["message_id"]
    v = gio.dat(GUI_THU % "thư định kỳ")
    gio.tam.goi("POST", f"/api/viec/{v['ma']}/chay")
    t = may.tra("thư định kỳ")
    may.bam(t, "Đồng ý")
    gio.cho(v["ma"])


# ---------- mạng, trùng, tắt mở ----------
def test_buoc_duyet_cua_quy_trinh_bam_duoc_tu_dien_thoai(may, gio):
    may.da_xem = may.tin()[-1]["message_id"]
    q = gio.tam.goi("POST", "/api/quy-trinh", ten="Bài tuần", buoc=[{"ten": "Viết", "loai": "lam", "giao": "noi bài đây"}, {"ten": "Duyệt", "loai": "duyet", "giao": "Đăng được chưa?"}, {"ten": "Cuối", "loai": "lam", "giao": "noi xong hẳn"}])
    ma = gio.tam.goi("POST", f"/api/quy-trinh/{q['ma']}/chay")["viec"]
    t = may.tra("Đăng được chưa?")
    assert "Cho tự gửi" not in str(t["nut"])
    assert "bước kế" in str(may.bam(t, "Nhận, đi tiếp"))
    gio.cho(ma, 1, "xong")


def test_chi_chuong_hoi_cho_tu_gui_moi_co_nut_cho_tu_gui(may, gio):
    """Trước đây chuông cần quyết nào mang mã việc cũng có nút này: bấm ở câu "Còn cần việc này không?" là cho nó tự gửi luôn."""
    may.da_xem = may.tin()[-1]["message_id"]
    v = gio.dat("Việc thử")
    toi = kho.mot(may.bo, "SELECT nguoi FROM viec WHERE ma=?", v["ma"])["nguoi"]
    bao.gui(may.bo, toi, "can_quyet", f"Còn cần việc \"{v['ten']}\" không?", "Đã chạy 5 lần.", viec=v["ma"])
    assert "Cho tự gửi" not in str(may.tra("Còn cần việc"))
    bao.gui(may.bo, toi, "can_quyet", "Lan đang đợi", "Khách cần người.", viec="khach/abc")
    assert "Cho tự gửi" not in str(may.tra("Lan đang đợi"))
    bao.gui(may.bo, toi, "can_quyet", theo_lich.loi_hoi_tu_gui(v), "Đã bấm Đồng ý năm lần liền.", viec=v["ma"])
    kho.sua(may.bo, "viec", v["ma"], bam_lien=theo_lich.DU_BAM, quyen="toan_quyen")
    assert "tự gửi" in str(may.bam(may.tra("tự gửi từ lần sau"), "Cho tự gửi"))
    assert gio.viec(v["ma"])["tu_chay"]


def test_mat_mang_roi_co_lai_thi_khong_mat_khong_lap(may, tg):
    tg.dut = True
    tg.nhan(TOKEN, 501, "lúc mất mạng")
    try:
        doi(lambda: may.khach.goi("GET", "/api/telegram")["bot"]["trang_thai"] == "mat_mang")
    finally:
        tg.dut = False
    doi(lambda: may.moi("lúc mất mạng"), 15)
    may.yen()
    assert len(may.moi("lúc mất mạng")) == 1
    assert may.khach.goi("GET", "/api/telegram")["bot"]["trang_thai"] == "tot"


def test_bi_chan_nhip_thi_doi_roi_gui_tiep(may, tg):
    tg.hong.append(("sendMessage", LoiGia(429, "Too Many Requests: retry after 1", retry_after=0.2)))
    may.hoi("một hai ba", co="Đã nhận: một hai ba")
    may.yen()
    assert len(may.moi("Đã nhận: một hai ba")) == 1


def test_chuong_trinh_khac_gianh_bot_thi_thoi_nghe_bao_o_trang_va_chuong_roi_noi_lai(may, tam, tg):
    tg.bot[TOKEN]["ke_khac"] = True
    tg.bot[TOKEN]["cho"].clear()
    b = doi(lambda: (b := tam.goi("GET", "/api/telegram")["bot"])["trang_thai"] == "trung" and b)
    assert "chương trình khác" in b["loi"] and "Nối lại" in b["cach_sua"]
    assert [x["loai"] for x in tam.goi("GET", "/api/bao")["ds"] if x["tieu_de"] == "Telegram không nhận được tin"] == ["hong"]
    tam.goi("POST", "/api/telegram/thu", 409)
    tg.bot[TOKEN]["ke_khac"] = False
    assert tam.goi("POST", "/api/telegram/thu")["bot"]["trang_thai"] == "tot"
    may.hoi("đã nối lại", co="Đã nhận: đã nối lại")


def tren_may_chu(viec):
    """Chạy một việc trên vòng lặp của Zero đang chạy."""
    vong = next(iter(tg_bot.dang_mo.values()), None)
    return asyncio.run_coroutine_threadsafe(viec, vong.vong[0].get_loop() if vong else tren_may_chu.vong).result(10)


def test_tat_zero_luc_co_tin_cho_mo_lai_tra_loi_dung_mot_lan(may, tg):
    tren_may_chu.vong = tg_bot.dang_mo[may.bo].vong[0].get_loop()
    tren_may_chu(tg_bot.tat(may.bo))
    may.nhan("nhắn lúc Zero tắt")
    tren_may_chu(tg_bot.mo_het())
    may.tra("Đã nhận: nhắn lúc Zero tắt")
    may.yen()
    assert len(may.moi("nhắn lúc Zero tắt")) == 1


def test_tat_giua_luc_tra_loi_thi_lam_lai_neu_chua_ghi_gi_da_gui_thi_hoi(may, tg):
    tren_may_chu.vong = tg_bot.dang_mo[may.bo].vong[0].get_loop()

    def tat_mo(chu):
        may.nhan(chu)
        l = doi(lambda: [l for l in luot.dang_chay.values() if l.tg and l.vao_viec])[0]
        doi(lambda: "Đang làm dở" in str(l.su_kien))
        if "đã gửi" in chu:
            kho.sua(may.bo, "tin", l.ma, cac_buoc=json.dumps([{"ten": "mcp__thu__send_email", "nhan": "Gửi thư", "trang_thai": "xong"}]))
        tren_may_chu(tg_bot.tat(may.bo))
        tren_may_chu(luot.dung(l.ma))
        kho.sua(may.bo, "tin", l.ma, trang_thai="loi", loi=luot.BI_TAT, **({"cac_buoc": json.dumps([{"ten": "mcp__thu__send_email", "nhan": "Gửi thư", "trang_thai": "xong"}])}
                                                                           if "đã gửi" in chu else {}))
        tren_may_chu(tg_bot.mo_het())
        return l.ma
    tat_mo("ngu")
    moi = doi(lambda: [l for l in luot.dang_chay.values() if l.tg])[0]  # làm lại, người không phải bấm gì
    may.khach.goi("POST", f"/api/tin/{moi.ma}/dung")
    may.tra("Đã dừng")
    assert not may.moi("Zero bị tắt")
    tat_mo("đã gửi\nngu")
    assert "Thử lại" in str(may.tra("Zero bị tắt")["nut"])
    assert not [l for l in luot.dang_chay.values() if l.tg]


def test_dut_giua_chung_thi_gui_tiep_tu_phan_do(may, tg):
    doan = "\n\n".join(f"Đoạn {i}: " + "chữ " * 700 for i in range(4))
    phan = chu_tg.cat(chu_tg.html(doan))
    ma = kho.ma_moi()
    kho.them(may.bo, "tin", ma=ma, hoi_thoai=may.khach.goi("POST", "/api/hoi-thoai")["ma"], vai="zero", chu=doan, tep="[]", trang_thai="xong", luc=kho.bay_gio(), vet="{}")
    may.da_xem = may.tin()[-1]["message_id"]
    kho.them(may.bo, "tg_di", chat="501", loai="tra", khoa=ma, phan=len(phan) - 1)
    may.tra("Đoạn 3")
    may.yen()
    assert len(may.moi()) == 1


# ---------- bí mật, sổ cũ ----------
def test_token_khong_lo_ra_dau_ca(may, tam, tg, caplog):
    caplog.set_level(logging.DEBUG)
    tg.dut = True
    time.sleep(0.2)
    tg.dut = False
    may.hoi("loi dan", co="Zero")
    for noi in (str(tam.goi("GET", "/api/telegram")), str(kho.doc(may.bo, "SELECT * FROM nhat_ky")), caplog.text, "".join(t["chu"] for t in may.tin())):
        assert DAI not in noi
    with pytest.raises(telegram.MatMang) as e:
        asyncio.run(_goi_khi_mat_mang())
    assert DAI not in repr(e.value) and e.value.__suppress_context__
    for tep in kho.goc.rglob("*"):
        if tep.is_file() and "startup" not in str(tep):
            assert DAI.encode() not in tep.read_bytes(), tep


async def _goi_khi_mat_mang():
    def hong(yc):
        raise httpx.ConnectError(f"không nối được {yc.url}")
    async with httpx.AsyncClient(transport=httpx.MockTransport(hong)) as may:
        await telegram.goi(may, TOKEN, "getMe")


def test_so_cua_dot_3a_mo_ra_con_nguyen(tmp_path, monkeypatch):
    monkeypatch.setattr(kho, "goc", tmp_path)
    monkeypatch.setattr(kho, "_da_nang", {})
    duong = tmp_path / "bo_nao" / "cu" / "so.db"
    duong.parent.mkdir(parents=True)
    con = sqlite3.connect(tmp_path / "dang-dung.db")  # dựng xong mới đưa vào chỗ, kẻo Zero của bài khác thấy sổ dở là mở
    con.executescript("".join(kho.NANG_SO[:3]) + """PRAGMA user_version=3;
        INSERT INTO hoi_thoai(ma, nguoi, luc) VALUES('h', 'n', '2026-12-22');
        INSERT INTO viec(ma, nguoi, ten, loi_giao, kieu, lich, hoi_thoai, lan_toi, luc) VALUES('v', 'n', 'Báo sáng', 'Báo', 'lam', '{}', 'h', NULL, '2026-12-22');""")
    con.close()
    (tmp_path / "dang-dung.db").rename(duong)
    assert kho.mot("cu", "SELECT ten, qua_telegram FROM viec") == {"ten": "Báo sáng", "qua_telegram": 0}
    assert telegram.ra("cu") == {"bot": None, "nguoi": []}
    kho.dong()


# ---------- chữ ----------
@pytest.mark.parametrize("vao, ra", [
    ("| Ngày | Tiền |\n|---|---|\n| T2 | 5 |", "<i>Ngày: Tiền</i>\n• T2: <b>5</b>"),
    ("| Tên | Bán | Tồn |\n|---|---|---|\n| Áo | 3 | 9 |", "<b>Áo</b>\nBán: 3\nTồn: 9"),
    ("## Tổng **kết**\n- a\n- b", "<b>Tổng kết</b>\n\n• a\n• b"),
    ("```py\nif a < b: *x*\n```", "<pre>if a &lt; b: *x*</pre>"),
    ("snake_case_name và 2*3*4", "snake_case_name và 2*3*4"),
    ("[Bảng](out/x.xlsx)", "<b>Bảng</b>"),
])
def test_markdown_thanh_html_telegram(vao, ra):
    assert chu_tg.html(vao) == ra


def test_cat_tin_dai_khong_vo_the_va_khong_mat_chu():
    khoi = "\n".join(f"dong {i} < & 😀" for i in range(900))
    html = chu_tg.html(f"**{'đậm ' * 1500}hết**\n\n```\n{khoi}\n```\n\nCuối.")
    phan = chu_tg.cat(html)
    chu = [doc_html(p) for p in phan]  # sai một thẻ là ném lỗi
    assert all(chu_tg.do_dai(c) <= 4096 for c in chu)
    assert "\n".join(chu).split() == (("đậm " * 1500) + "hết\n" + khoi + "\nCuối.").split()
