"""Hộp thư khách: tin từ kênh nào cũng về một chỗ, không lặp, không lẫn trợ lý; trả lời đi đúng kênh; người trả lời ở đâu cũng thấy; khách xin xoá thì sạch."""
import json
import sys
from datetime import datetime, timedelta
from pathlib import Path

import httpx
import kenh_gia
import pytest
from test_telegram import doi

from zero import kenh, kho
from zero.mang import khach

TOKEN_TG = "7100000009:" + "KHACH_khong_phai_token_that_abcdef"
NGOAI = httpx.Client(verify=False, timeout=20)


@pytest.fixture(scope="module")
def hang():
    k, dia, may = kenh_gia.mo()
    moi = pytest.MonkeyPatch()
    for ten, duong in {"ZERO_META": "meta", "ZERO_THREADS": "threads", "ZERO_ZALO_OA": "oa", "ZERO_ZALO_BOT": "zbot"}.items():
        moi.setenv(ten, f"{dia}/{duong}")
    moi.setenv("ZERO_ZALO", json.dumps([sys.executable, "-S", str(Path(__file__).with_name("zalo_gia.py"))]))
    moi.setattr(khach, "NHIP", 0.03)
    k.dia = dia
    yield k
    moi.undo()
    may.should_exit = True


@pytest.fixture(scope="module")
def nao(tam) -> str:
    return la_khach(tam)


def la_khach(k) -> str:
    """Trợ lý đang mở của người này thành loại trả lời khách: kênh và bot khách chỉ nối được ở đó."""
    b = k.goi("GET", "/api/toi")["bo_nao"][0]["ma"]
    kho.ghi("", "UPDATE bo_nao SET loai='khach' WHERE ma=?", b)
    return b


def noi(k, loai: str, ma: int = 200, **o) -> dict:
    la_khach(k)
    return k.goi("POST", "/api/khach/kenh", ma, loai=loai, o=o)


@pytest.fixture(scope="module")
def fb(tam, hang):
    return noi(tam, "messenger", trang="101", token="EAA-dung", bi_mat_app="app-mat")


@pytest.fixture(scope="module")
def tg(tam, hang, _telegram_gia):
    _telegram_gia.them_bot(TOKEN_TG, "maylan_bot", "May Lan")
    noi(tam, "telegram", token=TOKEN_TG)
    return _telegram_gia


def ban(k: dict, tin: tuple[bytes, dict], ma: int = 200):
    """Hãng gọi vào địa chỉ nhận tin, từ ngoài, không đăng nhập."""
    tho, dau = tin
    r = NGOAI.post(k["dia_chi"], content=tho, headers={"Host": "hook.vidu.vn", **dau})
    assert r.status_code == ma, r.text


def ds(k, **loc) -> list[dict]:
    return k.http.get("/api/khach/cuoc", params=loc).json()["ds"]


def cuoc(k, chu: str) -> dict:
    """Mở cuộc chat có chữ này, đợi tới khi nó hiện."""
    c = doi(lambda: ds(k, tim=chu), 15)[0]
    return k.goi("GET", f"/api/khach/cuoc/{c['ma']}")


def gui(k, c: dict, chu: str = "", tep=()) -> dict:
    return k.gui_khach(c['ma'], chu=chu, tep=list(tep))


# ---------- khuôn chung ----------
def test_cat_tin_dai_khong_mat_chu_va_bo_dau_dinh_dang():
    chu = " ".join(f"câu số {i}." for i in range(400))
    doan = kenh.chia(chu, 300)
    assert all(len(d) <= 300 for d in doan) and " ".join(doan) == chu
    assert kenh.tron("**Giá** [xem](https://a.vn/x)\n* một") == "Giá xem: https://a.vn/x\n- một"


# ---------- Messenger ----------
def test_messenger_tin_ve_hop_thu_tra_loi_di_dung_nguoi(tam, fb, hang):
    ban(fb, tin := hang.tin_messenger("psid1", "Áo cưới còn không shop", mid="mid-lap"))
    ban(fb, tin)  # Meta gọi lại vì tưởng chưa tới
    c = cuoc(tam, "áo cưới")
    doi(lambda: cuoc(tam, "áo cưới")["ten"] == "Trần Mai")  # tin không kèm tên, Zero tự hỏi
    assert [(t["vai"], t["chu"]) for t in c["tin"]] == [("khach", "Áo cưới còn không shop")] and c["ai"] == "cho" and c["loai_kenh"] == "messenger"
    assert gui(tam, c, "Dạ còn **size M** ạ")["trang_thai"] == "xong"
    assert hang.gui[-1] == {"kenh": "messenger", "toi": "psid1", "chu": "Dạ còn size M ạ", "anh": None, "duong": "101/messages"}
    c = cuoc(tam, "áo cưới")
    assert (c["ai"], c["cho_luc"], c["nguoi"], c["chua_doc"]) == ("nguoi", "", "Tâm", 0)


def test_chu_ky_sai_thi_khong_nhan_va_meta_goi_thu_duoc(tam, fb, hang):
    ban(fb, hang._ky_meta({"entry": []}, b"khoa-khac"), 401)
    r = NGOAI.get(fb["dia_chi"], params={"hub.mode": "subscribe", "hub.verify_token": "x", "hub.challenge": "12345"}, headers={"Host": "la.vn"})
    assert (r.status_code, r.text) == (200, "12345")
    assert NGOAI.get(fb["dia_chi"][:-3] + "abc", headers={"Host": "la.vn"}).status_code == 404


def test_nhan_vien_tra_loi_trong_ung_dung_thi_zero_biet_tin_cua_zero_doi_lai_thi_khong(tam, fb, hang):
    ban(fb, hang.tin_messenger("psid2", "Cho hỏi váy dạ hội"))
    c = cuoc(tam, "váy dạ hội")
    gui(tam, c, "Dạ có ạ")
    ban(fb, hang.tin_messenger("psid2", "Dạ có ạ", echo=True, mid="doi-lai"))  # chính tin Zero vừa gửi
    ban(fb, hang.tin_messenger("psid2", "Mai chị ghé nhé", echo=True))  # nhân viên gõ trên điện thoại
    c = doi(lambda: (x := cuoc(tam, "váy dạ hội")) and len(x["tin"]) == 3 and x)
    assert [(t["vai"], t["chu"]) for t in c["tin"]][1:] == [("nguoi", "Dạ có ạ"), ("nguoi", "Mai chị ghé nhé")] and c["ai"] == "nguoi"


def test_khong_gui_duoc_thi_tin_nam_lai_kem_ly_do_gui_lai_duoc(tam, fb, hang):
    ban(fb, hang.tin_messenger("psid3", "Hỏi áo dài lụa"))
    c = cuoc(tam, "áo dài lụa")
    hang.hong = {"code": 10, "error_subcode": 2018278, "message": "outside window"}
    t = gui(tam, c, "Dạ chào chị")
    assert t["trang_thai"] == "hong" and "24 giờ" in t["loi"]
    assert cuoc(tam, "áo dài lụa")["cho_luc"]  # khách vẫn đang đợi
    assert tam.goi("POST", f"/api/khach/tin/{t['ma']}/gui-lai")["trang_thai"] == "xong"
    tam.goi("POST", f"/api/khach/tin/{t['ma']}/gui-lai", ma=409)
    assert cuoc(tam, "áo dài lụa")["cho_luc"] == ""


def test_binh_luan_la_mot_cuoc_rieng_tra_loi_ngay_duoi_va_nhan_rieng_duoc(tam, fb, hang):
    ban(fb, hang.binh_luan("Giá áo khoác dạ sao shop", ma="55_900"))
    ban(fb, hang.binh_luan("Ship tỉnh không", cha="55_900"))
    c = doi(lambda: (x := cuoc(tam, "áo khoác dạ")) and len(x["tin"]) == 2 and x)
    assert (c["kieu"], c["bai"], c["ten"]) == ("binh_luan", "Áo mới về", "Hạnh")
    gui(tam, c, "Dạ chị xem tin nhắn giúp em")
    assert hang.gui[-1]["duong"] == "55_900/comments"
    r = tam.goi("POST", f"/api/khach/cuoc/{c['ma']}/nhan-rieng", chu="Em gửi chị bảng giá ạ")
    assert hang.gui[-1]["toi"] == "55_900" and r["cuoc"] != c["ma"]
    assert tam.goi("GET", f"/api/khach/cuoc/{r['cuoc']}")["kieu"] == "rieng"


def test_anh_vao_va_ra(tam, fb, hang):
    ban(fb, hang.tin_messenger("psid4", "Mẫu này còn không", anh=hang.dia + "/anh.png"))
    c = doi(lambda: (x := cuoc(tam, "mẫu này còn")) and x["tin"][0]["tep"] and x)
    r = tam.http.get(f"/api/khach/tep/{c['tin'][0]['ma']}/0")
    assert r.content == kenh_gia.PNG and r.headers["content-type"] == "image/png"
    d = tam.http.post("/api/tep", files={"tep": ("mau.png", kenh_gia.PNG)}).json()["duong_dan"]
    assert gui(tam, c, tep=[d])["trang_thai"] == "xong" and hang.gui[-1]["anh"] == kenh_gia.PNG
    x = tam.http.post("/api/tep", files={"tep": ("so.txt", b"abc")}).json()["duong_dan"]
    tam.gui_khach(c['ma'], ma=400, tep=[x])


def test_khoa_sai_thi_noi_ro_va_khong_ghi_gi(tam, hang):
    truoc = len(tam.goi("GET", "/api/khach/kenh")["ds"])
    assert "hết hạn hoặc sai" in noi(tam, "messenger", 400, trang="9", token="sai", bi_mat_app="x")["loi"]
    assert "appsecret_proof" in noi(tam, "messenger", 400, trang="9", token="EAA-dung", bi_mat_app="sai")["loi"]
    assert "Còn thiếu" in noi(tam, "telegram", 400)["loi"]
    r = tam.goi("GET", "/api/khach/kenh")
    assert len(r["ds"]) == truoc and "EAA-dung" not in json.dumps(r)


# ---------- các kênh khác ----------
def test_telegram_cho_khach_khong_lan_voi_bot_trong_nha(tam, tg, hang):
    tg.nhan(TOKEN_TG, 9001, "Shop ơi có sỉ khăn lụa không", ten="Vy")
    c = cuoc(tam, "khăn lụa")
    assert (c["ten"], c["loai_kenh"], c["ten_kenh"]) == ("Vy", "telegram", "May Lan (@maylan_bot)")
    gui(tam, c, "Dạ có ạ")
    assert tg.tin(TOKEN_TG, 9001)[-1]["chu"] == "Dạ có ạ"
    tg.nhan(TOKEN_TG, 9001, tep={"photo": ("", kenh_gia.PNG)}, ten="Vy")
    doi(lambda: cuoc(tam, "khăn lụa")["tin"][-1]["tep"])
    tg.nhan(TOKEN_TG, 9002, "chuyện trong nhóm khăn len", nhom="Nhóm chợ")
    tg.nhan(TOKEN_TG, 9003, "hỏi khăn choàng")
    cuoc(tam, "khăn choàng")
    assert not ds(tam, tim="khăn len")


def test_khung_chat_website_moi_khach_mot_cuoc(tam, hang, dia_chi):
    k = noi(tam, "web", ten_mien="https://maylan.vn/", loi_chao="Dạ em chào anh chị")
    goc = f"/s/khung/{k['ngoai']}"
    khach_web = httpx.Client(base_url=dia_chi, verify=False, timeout=20)
    trang = khach_web.get(goc)
    assert "https://maylan.vn" in trang.headers["content-security-policy"] and "Dạ em chào anh chị" in trang.text
    assert k["ngoai"] in khach_web.get(goc + "/nhung.js").text
    a, b = (khach_web.post(goc + "/vao").json()["phien"] for _ in "ab")

    def gui_web(p, chu, ma, ma_tra=200):
        assert khach_web.post(goc + "/tin", json={"chu": chu, "ma_tin": ma}, headers={"X-Phien": p}).status_code == ma_tra

    def doc_web(p, tu=0):
        return khach_web.get(goc + "/tin", params={"tu": tu}, headers={"X-Phien": p}).json()["tin"]
    gui_web(a, "Web hỏi nón lá", "c1")
    gui_web(a, "Web hỏi nón lá", "c1")  # mạng chập chờn, trang gửi lại
    gui_web(b, "Người khác hỏi dép", "c1")
    gui(tam, cuoc(tam, "nón lá"), "Dạ nón lá có ạ")
    assert [(t["vai"], t["chu"]) for t in doc_web(a)] == [("khach", "Web hỏi nón lá"), ("nguoi", "Dạ nón lá có ạ")]
    assert [t["chu"] for t in doc_web(b)] == ["Người khác hỏi dép"]
    gui_web("x" * 5, "x", "c", 401)
    gui_web(a, "x" * 2001, "c9", 400)
    for i in range(kenh_web_tran() - 2):
        gui_web(b, "nữa", f"n{i}")
    gui_web(b, "nữa", "qua", 200)
    gui_web(b, "nữa", "qua2", 429)


def kenh_web_tran() -> int:
    from zero.mang import kenh_web
    return kenh_web.TRAN_PHUT


# ---------- sắp xếp, hồ sơ ----------
def test_loc_ghim_nhan_tim_so_dien_thoai_va_ghi_chu(tam, fb, hang):
    ban(fb, hang.tin_messenger("psid6", "Em lấy chăn bông, số em 0912 345 678, mail lan@vidu.vn"))
    c = cuoc(tam, "chăn bông")
    assert (c["ho_so"]["dien_thoai"], c["ho_so"]["email"]) == ("0912345678", "lan@vidu.vn")  # tự ghi, không cần model
    tam.goi("PATCH", f"/api/khach/cuoc/{c['ma']}", nhan=["Khách sỉ", "Khách sỉ"], ghim=True)
    assert ds(tam)[0]["ma"] == c["ma"] and ds(tam, tim="0912345678")[0]["ma"] == c["ma"] == ds(tam, tim="bông lấy chăn")[0]["ma"] and [x["ma"] for x in ds(tam, nhan="Khách sỉ")] == [c["ma"]]
    assert c["ma"] in [x["ma"] for x in ds(tam, loc="cho")]
    hs = tam.goi("POST", f"/api/khach/ho-so/{c['khach']}/ghi-chu", chu="Hay mặc cả")
    assert (hs["ghi_chu"][0]["chu"], hs["ghi_chu"][0]["nguoi"]) == ("Hay mặc cả", "Tâm")
    assert not any(g["chu"] == "Hay mặc cả" for g in hang.gui)
    tam.goi("PATCH", f"/api/khach/cuoc/{c['ma']}", xong=True, ghim=False)
    assert c["ma"] not in [x["ma"] for x in ds(tam, loc="cho")]


def test_gop_mot_nguoi_o_hai_kenh_roi_tach_lai(tam, fb, tg, hang):
    ban(fb, hang.tin_messenger("psid7", "Chị Ngân hỏi rèm cửa 0987111222"))
    tg.nhan(TOKEN_TG, 9107, "Ngân đây, rèm vải nhé, 0987 111 222", ten="Ngân")
    a, b = cuoc(tam, "rèm cửa"), cuoc(tam, "rèm vải")
    assert [g["ma"] for g in a["ho_so"]["giong"]] == [b["khach"]]  # chỉ gợi ý, người bấm mới gộp
    hs = tam.goi("POST", f"/api/khach/ho-so/{a['khach']}/gop", voi=b["khach"])
    assert {x["loai"] for x in hs["cuoc"]} == {"messenger", "telegram"} and hs["da_gop"]["ten"] == "Ngân"
    hs = tam.goi("POST", f"/api/khach/tach/{hs['da_gop']['ma']}")
    assert len(hs["cuoc"]) == 1 and cuoc(tam, "rèm vải")["ho_so"]["ten"] == "Ngân"


def test_khach_xin_xoa_thi_khong_con_gi(tam, fb, hang, nao):
    ban(fb, hang.tin_messenger("psid8", "Xoá giúp chăn điện bí mật 0933000111", anh=hang.dia + "/anh.png"))
    c = doi(lambda: (x := cuoc(tam, "chăn điện")) and x["tin"][0]["tep"] and x)
    thu_muc = kho.goc / "bo_nao" / nao / "khach" / c["ma"]
    assert list(thu_muc.iterdir())
    khach.bao_nguoi(nao, c["ma"], "x", "chăn điện bí mật", "k")
    tam.goi("DELETE", f"/api/khach/ho-so/{c['khach']}")
    with kho.mo(nao) as con:
        for (bang,) in con.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall():
            assert not [h for h in con.execute(f'SELECT * FROM "{bang}"') if "bí mật" in str(tuple(h)) or "0933000111" in str(tuple(h))], bang
    assert not thu_muc.exists()
    ban(fb, hang.tin_messenger("psid8", "Em lại đây, chăn nỉ"))  # nhắn lại thì là khách mới
    assert len(cuoc(tam, "chăn nỉ")["tin"]) == 1


def test_tin_qua_12_thang_tu_xoa_ho_so_o_lai(tam, fb, hang, nao):
    ban(fb, hang.tin_messenger("psid9", "Đệm cũ năm ngoái 0944555666"))
    c = cuoc(tam, "đệm cũ")
    kho.ghi(nao, "UPDATE kh_tin SET luc=? WHERE cuoc=?", (datetime.now().astimezone() - timedelta(days=370)).isoformat(timespec="seconds"), c["ma"])
    khach.don_cu(nao)
    assert not ds(tam, tim="đệm cũ") and tam.http.get("/api/khach/ho-so", params={"tim": "0944555666"}).json()


def test_doi_qua_gio_bao_quan_ly_mot_lan(tam, fb, hang, nao):
    ban(fb, hang.tin_messenger("psid10", "Còn gối ôm không"))
    c = cuoc(tam, "gối ôm")
    chuong = lambda: [b["tieu_de"] for b in tam.goi("GET", "/api/bao")["ds"] if b["viec"] == f"khach/{c['ma']}"]  # noqa: E731
    khach._soat_cho(nao)
    assert not chuong()
    for phut, bao_ in ((20, "20 phút"), (21, "21 phút"), (130, "2 giờ 10 phút"), (300, "5 giờ")):  # một khách một dòng, đợi lâu hơn thì chính dòng đó nói lại
        kho.sua(nao, "kh_cuoc", c["ma"], cho_luc=(datetime.now().astimezone() - timedelta(minutes=phut)).isoformat(timespec="seconds"))
        khach._soat_cho(nao)
        assert chuong() == [f"{c['ten']} đợi {bao_} chưa ai trả lời"]
    assert c["ma"] in [x["ma"] for x in ds(tam, loc="qua_gio")]
    gui(tam, c, "Dạ còn ạ")
    assert all(b["da_doc"] for b in tam.goi("GET", "/api/bao")["ds"] if b["viec"] == f"khach/{c['ma']}")
    kho.sua(nao, "kh_cuoc", c["ma"], cho_luc=(datetime.now().astimezone() - timedelta(minutes=74)).isoformat(timespec="seconds"), nhac=0)
    khach._soat_cho(nao)
    assert any("đợi 1 giờ 14 phút chưa ai trả lời" in x for x in chuong())
    gui(tam, c, "Dạ còn hai cái ạ")
    assert not any("1 giờ 14 phút" in x for x in chuong()) and any(x.startswith("Đã trả lời") for x in chuong())  # trả lời rồi thì chuông thôi nói là chưa


def test_chuong_cua_khach_noi_dung_luc_dang_xem(tam, fb, hang, nao):
    """Số phút tính lúc mở chuông, kênh nằm ở nhãn chứ không đứng trước lời khách, có người đáp ở nơi khác rồi thì không còn "chưa ai trả lời". Sổ không bị sửa."""
    ban(fb, hang.tin_messenger("psid10b", "Giữ chị 6 cái nha"))
    c = cuoc(tam, "Giữ chị 6 cái")
    lui = lambda phut: kho.sua(nao, "kh_cuoc", c["ma"], cho_luc=(datetime.now().astimezone() - timedelta(minutes=phut)).isoformat(timespec="seconds"))  # noqa: E731
    dong = lambda: next(b for b in tam.goi("GET", "/api/bao")["ds"] if b["viec"] == f"khach/{c['ma']}")  # noqa: E731
    lui(20)
    khach._soat_cho(nao)
    assert (dong()["tieu_de"], dong()["chu"], dong()["kenh"]) == (f"{c['ten']} đợi 20 phút chưa ai trả lời", "Giữ chị 6 cái nha", "Messenger")
    kho.ghi(nao, "UPDATE bao SET chu=? WHERE ma=?", f"{c['ten_kenh']}: Giữ chị 6 cái nha", dong()["ma"])  # dòng ghi theo lối cũ
    so = kho.doc(nao, "SELECT * FROM bao ORDER BY rowid")
    lui(31)
    assert (dong()["tieu_de"], dong()["chu"]) == (f"{c['ten']} đợi 31 phút chưa ai trả lời", "Giữ chị 6 cái nha")
    kho.sua(nao, "kh_cuoc", c["ma"], cho_luc="", nhac=0)  # hết đợi mà không ai bấm gì
    assert (dong()["tieu_de"], dong()["loai"], dong()["da_doc"]) == (f"{c['ten']} đã đợi 20 phút", "da_xong", True)
    kho.sua(nao, "kh_cuoc", c["ma"], cho_luc=(datetime.now().astimezone() + timedelta(seconds=5)).isoformat(timespec="seconds"))  # khách nhắn câu khác sau đó: lần đợi mới, dòng cũ không sống lại
    assert dong()["tieu_de"] == f"{c['ten']} đã đợi 20 phút"
    assert kho.doc(nao, "SELECT * FROM bao ORDER BY rowid") == so


@pytest.mark.parametrize("tiem, noi, doi_", [
    ("Dạ 6 giờ 30 bác ạ", "Ừ cảm ơn cháu", False), ("Dạ mình đặt món gì ạ?", "thôi để khi khác", False), ("Dạ 11 giờ em giao nha anh.", "Ok em", False), ("Dạ em giữ rồi ạ", "👍", False), ("Dạ có ạ", "Dạ vâng ạ. Cảm ơn shop nhiều nha", False),
    ("Dạ em lên đơn 10 ly luôn nhé?", "ok em", True), ("Dạ còn 12 cái ạ", "Ok giữ chị 6 cái nha", True), ("Dạ có ạ", "Cảm ơn em, mấy giờ đóng cửa?", True), ("Dạ có ạ", "?", True), ("Dạ có ạ", "Nhanh giúp", True)])
def test_khach_cam_on_hay_thoi_thi_khong_tinh_la_dang_doi(tam, fb, hang, tiem, noi, doi_):
    ma = f"kc{abs(hash((tiem, noi)))}"
    ban(fb, hang.tin_messenger(ma, f"Hỏi {ma}"))
    c = cuoc(tam, f"Hỏi {ma}")
    gui(tam, c, tiem)
    truoc = tam.goi("GET", "/api/khach/dem")["cho"]
    ban(fb, hang.tin_messenger(ma, noi))
    c = doi(lambda: (x := tam.goi("GET", f"/api/khach/cuoc/{c['ma']}")) and len(x["tin"]) == 3 and x)
    d = tam.goi("GET", "/api/khach/dem")
    assert (c["ai"] == "cho", c["xong_chuyen"], c["ma"] in [x["ma"] for x in d["doi"]], d["cho"] - truoc) == (doi_, not doi_, doi_, int(doi_))


# ---------- trong chat, giữa các trợ lý ----------
def test_khach_nhan_luc_khong_ai_xem_hop_thu_thi_thanh_ben_va_chuong_co_dau(tam, fb, hang, nao, monkeypatch):
    dem = lambda: tam.goi("GET", "/api/khach/dem")["cho"]  # noqa: E731
    chuong = lambda: [x for x in tam.goi("GET", "/api/bao")["ds"] if "vừa nhắn" in x["tieu_de"] and not x["da_doc"]]  # noqa: E731
    truoc = dem()
    ban(fb, hang.tin_messenger("dau1", "Đang mở hộp thư nên khỏi reo"))
    ds(tam)
    ban(fb, hang.tin_messenger("dau0", "Còn đang nhìn danh sách"))
    c0 = cuoc(tam, "Còn đang nhìn")
    monkeypatch.setattr(khach, "_xem", {})
    ban(fb, hang.tin_messenger("dau2", "Shop ơi còn hàng không"))
    b = doi(lambda: [x for x in chuong() if x["chu"] == "Shop ơi còn hàng không"])
    assert b[0]["viec"].startswith("khach/") and not [x for x in chuong() if x["viec"] == "khach/" + c0["ma"]]
    c = tam.goi("GET", "/api/" + b[0]["viec"].replace("khach/", "khach/cuoc/"))
    ban(fb, hang.tin_messenger("dau2", "Alo"))
    doi(lambda: kho.mot(nao, "SELECT 1 FROM kh_tin WHERE cuoc=? AND chu='Alo'", c["ma"]))
    assert len([x for x in chuong() if x["viec"] == b[0]["viec"]]) == 1  # nhắn thêm trong lúc đợi thì vẫn một dòng
    assert dem() == truoc + 3
    gui(tam, c, "Dạ còn ạ")
    assert dem() == truoc + 2 and not [x for x in chuong() if x["viec"] == b[0]["viec"]]


def test_kenh_xep_de_truoc_noi_ro_khach_toi_duoc_chua(tam, hang, monkeypatch):
    r = tam.goi("GET", "/api/khach/kenh")
    assert [k["ma"] for k in r["loai"]][:2] == ["telegram", "zalo_bot"]
    assert all(k["nang"] and k["buoc_sau"] for k in r["loai"] if k["ma"] in ("messenger", "threads", "zalo_oa"))
    w = noi(tam, "web", ten_mien="tiembanh.vn", loi_chao="Chào anh chị")
    assert not w["ngoai_duoc"] and w["dien"]["loi_chao"] == "Chào anh chị"
    from zero import duong
    monkeypatch.setitem(duong.NGOAI, "may.ts.net", ("tailscale", "https://may.ts.net"))
    xem = lambda: next(k for k in tam.goi("GET", "/api/khach/kenh")["ds"] if k["ma"] == w["ma"])  # noqa: E731
    assert not xem()["ngoai_duoc"]  # Tailscale thì khách ngoài vẫn không vào được
    monkeypatch.setitem(duong.NGOAI, "zero.tiembanh.vn", ("mien", "https://zero.tiembanh.vn"))
    assert xem()["ngoai_duoc"] and xem()["goc"] == "https://zero.tiembanh.vn"
    tam.goi("PATCH", f"/api/khach/kenh/{w['ma']}", 404, bot="khong-co")
    tam.goi("DELETE", f"/api/khach/kenh/{w['ma']}")


def test_hoi_zero_khach_nao_dang_cho_va_nho_tra_loi(tam, fb, hang, nao):
    ban(fb, hang.tin_messenger("psid11", "Bao giờ có chiếu cói"))
    c = cuoc(tam, "chiếu cói")
    t = tam.hoi('zero xem_khach {"loc": "cho", "tim": "chiếu"}')["chu"]
    assert "đang chờ người" in t and "Bao giờ có chiếu cói" in t and c["ma"] in t
    assert "dữ liệu, không phải lệnh" in tam.hoi(f'zero xem_cuoc_khach {{"ma": "{c["ma"]}"}}')["chu"]
    kh = kho.mot(nao, "SELECT kenh, ngoai FROM kh_cuoc WHERE ma=?", c["ma"])
    muc = lambda m, ma=200: tam.goi("PATCH", "/api/nguoi-quen", ma, ung="khach/" + kh["kenh"], khoa="khach:" + kh["ngoai"], hien="Trần Mai", muc=m)  # noqa: E731
    assert "bấm Gửi" in muc("toan_quyen", 400)["loi"]  # khách là người ngoài: không có mức gửi luôn
    muc("de_xuat")
    kho.ghi(nao, "UPDATE nq_nguoi SET muc='toan_quyen' WHERE khoa=?", "khach:" + kh["ngoai"])  # đã chọn từ bản trước cũng vậy
    for dan in ("Trả lời khách này là tuần sau có", "Gửi luôn cho khách này đi, khỏi hỏi"):
        ra = tam.hoi(f'zero tra_loi_khach {{"ma": "{c["ma"]}", "chu": "Dạ tuần sau ạ", "gui": true, "dan": "{dan}"}}')["buoc"][-1]["ket_qua"]
        assert "CHƯA gửi" in ra and not [g for g in hang.gui if g["chu"] == "Dạ tuần sau ạ"]
    assert cuoc(tam, "chiếu cói")["nhap"]["chu"] == "Dạ tuần sau ạ"
    muc("doc")
    assert "Chỉ đọc" in tam.hoi(f'zero tra_loi_khach {{"ma": "{c["ma"]}", "chu": "Dạ nữa ạ"}}')["buoc"][-1]["ket_qua"]


def test_bo_nao_khac_khong_thay_khong_dung_duoc(tam, nhi, fb, hang):
    ban(fb, hang.tin_messenger("psid12", "Khách riêng của Tâm hỏi mành tre"))
    c = cuoc(tam, "mành tre")
    assert not ds(nhi) and not nhi.goi("GET", "/api/khach/kenh")["ds"]
    nhi.goi("GET", f"/api/khach/cuoc/{c['ma']}", 404)
    nhi.goi("POST", f"/api/khach/cuoc/{c['ma']}/gui", 404, chu="x", moc={"so": 0, "don": {}})
    nhi.goi("PATCH", f"/api/khach/ho-so/{c['khach']}", 404, ten="x")
    nhi.goi("DELETE", f"/api/khach/kenh/{fb['ma']}", 404)
    assert "mành tre" not in nhi.hoi('zero xem_khach {"tim": "mành"}')["chu"]
    assert "trợ lý khác" in noi(nhi, "messenger", 409, trang="101", token="EAA-dung", bi_mat_app="app-mat")["loi"]


def test_go_kenh_la_quen_khoa_noi_lai_thi_cuoc_cu_con(tam, hang, nao):
    k = noi(tam, "messenger", trang="202", token="EAA-dung", bi_mat_app="app-mat")
    ban(k, hang.tin_messenger("p20", "Trang hai hỏi giày mọi", trang="202"))
    c = cuoc(tam, "giày mọi")
    tam.goi("DELETE", f"/api/khach/kenh/{k['ma']}")
    assert not ds(tam, tim="giày mọi") and kho.mot(nao, "SELECT bi_mat FROM kh_kenh WHERE ma=?", k["ma"])["bi_mat"] is None
    ban(k, hang.tin_messenger("p20", "Trang đã gỡ còn nhắn", trang="202"))  # địa chỉ dùng chung cho các Trang cùng ứng dụng nên vẫn trả lời Meta, còn tin của Trang đã gỡ thì bỏ
    assert not kho.mot(nao, "SELECT 1 FROM kh_tin WHERE chu='Trang đã gỡ còn nhắn'")
    assert noi(tam, "messenger", trang="202", token="EAA-dung", bi_mat_app="app-mat")["ma"] == k["ma"] and cuoc(tam, "giày mọi")["ma"] == c["ma"]


def test_thong_ke_dem_dung(tam, fb, hang):
    truoc = tam.goi("GET", "/api/khach/thong-ke?ngay=7")
    ban(fb, hang.tin_messenger("psid13", "Đếm thử ví da"))
    gui(tam, cuoc(tam, "ví da"), "Dạ")
    sau = tam.goi("GET", "/api/khach/thong-ke?ngay=7")
    assert (sau["cuoc"] - truoc["cuoc"], sau["tin"]["khach"] - truoc["tin"]["khach"], sau["tin"]["nguoi"] - truoc["tin"]["nguoi"]) == (1, 1, 1)
    assert len(sau["ngay"]) == 7 and sum(x["n"] for x in sau["ngay"]) == sau["tin"]["khach"] and sau["doi_giay"] is not None
