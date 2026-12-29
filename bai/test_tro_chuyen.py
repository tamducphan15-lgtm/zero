"""Trò chuyện, dừng, thẻ hỏi, bài học, tệp: những gì người dùng thấy trên trang."""
import asyncio
import ctypes
import json
import os
import time

import httpx
import pytest

from zero import dong_co, kho, luot, may_chu


def loai(sk: list[dict]) -> str:
    return " ".join(dict.fromkeys(s["kieu"] for s in sk))


def test_chua_dang_nhap_va_trang_la_deu_khong_vao_duoc(dia_chi):
    k = httpx.Client(base_url=dia_chi, verify=False)
    assert k.get("/api/hoi-thoai").status_code == 401
    assert k.get("/api/toi", headers={"Host": "la.com"}).status_code == 403
    assert k.post("/api/dang-xuat", headers={"Origin": "http://la.com"}).status_code == 403
    sai = k.post("/api/dang-nhap", json={"ten": "Tâm", "mat_khau": "sai"})
    assert (sai.status_code, sai.json()["loi"]) == (403, "Sai tên hoặc mật khẩu.")
    for ten in ("tâm", "tam", " TAM ", "Ta\u0302m"):  # bàn phím điện thoại hay gõ không dấu
        assert k.post("/api/dang-nhap", json={"ten": ten, "mat_khau": "mat khau"}).status_code == 200
    assert k.post("/api/lan-dau", json={"ten": "Lạ", "mat_khau": "abcd"}).status_code == 409


def test_hai_nguoi_ten_chi_khac_dau_thi_phai_go_du_dau(dia_chi, tam):
    ma = [tam.goi("POST", "/api/nguoi", ten=t, mat_khau="mat khau")["ma"] for t in ("Hà", "Hạ")]
    vao = lambda ten: httpx.post(dia_chi + "/api/dang-nhap", json={"ten": ten, "mat_khau": "mat khau"})  # noqa: E731
    assert vao("hà").json()["nguoi"]["ten"] == "Hà" and vao("Hạ").json()["nguoi"]["ten"] == "Hạ"
    assert vao("ha").status_code == 403 and "khác dấu" in vao("ha").json()["loi"]
    for m in ma:
        tam.goi("DELETE", f"/api/nguoi/{m}")


def test_chu_chay_dan_co_ten_hoi_thoai_va_nho_cau_truoc(tam):
    ht, tin = tam.gui("Giá phở bò là 55 nghìn, nhớ giúp tôi trong cuộc này")
    sk = tam.nghe(tin)
    cuoi = sk[-1]["tin"]
    assert loai(sk) == "ten mang chu xong" and [s["n"] for s in sk] == list(range(1, len(sk) + 1))
    assert "".join(s["them"] for s in sk if s["kieu"] == "chu") == cuoi["chu"] and cuoi["trang_thai"] == "xong"
    assert "55 nghìn" in tam.hoi("nhac lai", ht)["chu"]
    assert tam.goi("GET", "/api/hoi-thoai")[0]["ten"] == "Giá phở bò là 55 nghìn, nhớ giúp tôi trong cuộc này"


def test_mat_mang_giua_chung_thi_xem_tiep_tu_cho_dang_do(tam):
    _, tin = tam.gui("Một câu đủ dài để chữ về làm nhiều đợt, đủ cho bài kiểm phát lại sự kiện")
    het = tam.nghe(tin)
    assert tam.nghe(tin, tu=3) == het[2:]
    assert tam.nghe(tin, tu=999)[-1]["kieu"] == "xong"
    luot.vua_xong.clear()
    assert tam.nghe(tin, tu=4) == [{**het[-1], "n": 4}]


def test_dong_trinh_duyet_luot_van_chay_xong(tam):
    ht, tin = tam.gui("chạy khi không ai xem")
    for _ in range(100):
        t = tam.goi("GET", f"/api/hoi-thoai/{ht}")["tin"][-1]
        if t["trang_thai"] != "dang":
            break
        assert "Đã nhận: chạy khi không ai xem".startswith(t["chu"])  # đang chạy thì trả về phần đã có, để mở lại giữa chừng là thấy đúng chỗ đang làm
        time.sleep(0.05)
    assert t["chu"] == "Đã nhận: chạy khi không ai xem"


def _con_song(pid: int) -> bool:
    tay = ctypes.windll.kernel32.OpenProcess(0x100000, False, pid)
    song = bool(tay) and ctypes.windll.kernel32.WaitForSingleObject(tay, 10_000) != 0
    ctypes.windll.kernel32.CloseHandle(tay)
    return song


def test_dung_giua_chung_giet_dung_luot_do_va_hoi_tiep_duoc(tam):
    tep_pid = kho.goc / "phien-gia" / "pid"
    tep_pid.unlink(missing_ok=True)
    ht, tin = tam.gui("ngu")
    while not tep_pid.exists():
        time.sleep(0.02)
    assert tam.goi("GET", "/api/hoi-thoai")[0]["dang_chay"]
    tam.goi("POST", f"/api/tin/{tin}/dung")
    cuoi = tam.nghe(tin)[-1]["tin"]
    assert (cuoi["trang_thai"], cuoi["chu"]) == ("dung", "Đang làm ")  # chữ cuối có khi mới ra một nửa nên bỏ ngay lúc dừng
    assert not _con_song(int(tep_pid.read_text()))
    assert "ngu" in tam.hoi("nhac lai", ht)["chu"]


def test_viet_tiep_sau_khi_dung_thi_model_biet_nguoi_dung_da_thay_toi_dau(tam):
    """Phiên của Claude Code không giữ đoạn đang viết dở, nên câu sau phải kèm đúng đoạn đó, và chỉ câu ngay sau."""
    tep_pid = kho.goc / "phien-gia" / "pid"
    tep_pid.unlink(missing_ok=True)
    ht, tin = tam.gui("ngu")
    while not tep_pid.exists():
        time.sleep(0.02)
    tam.goi("POST", f"/api/tin/{tin}/dung")
    assert tam.nghe(tin)[-1]["tin"]["chu"] == "Đang làm "
    sau = tam.hoi("Viết tiếp đúng từ chỗ đang dở\nvao", ht)["chu"]
    assert "<phan_da_viet>\nĐang làm\n</phan_da_viet>" in sau and "Hội thoại trước đó" not in sau
    assert "phan_da_viet" not in tam.hoi("câu khác\nvao", ht)["chu"]


def test_gui_hai_cau_lien_thi_tra_loi_theo_thu_tu(tam):
    ht, a = tam.gui("câu một")
    _, b = tam.gui("nhac lai", ht)
    assert "câu một" in tam.nghe(b)[-1]["tin"]["chu"] and tam.nghe(a)[-1]["tin"]["trang_thai"] == "xong"


def test_claude_hong_thi_noi_dung_ly_do_va_cach_sua(tam):
    het = tam.hoi("het luot")
    assert het["trang_thai"] == "loi" and any(f"có lại lúc {g}:00" in het["loi"] for g in (15, 18)) and "resets" not in het["loi"] and "Đợi" in het["loi"]
    mang = tam.hoi("mat mang")
    assert "Kiểm tra mạng" in mang["loi"]
    assert "không viết câu trả lời" in tam.hoi("im lang")["loi"]
    bo = tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]
    vet = [json.loads(kho.mot(bo, "SELECT vet FROM tin WHERE ma=?", t["ma"])["vet"]) for t in (het, mang)]
    assert [v["loai_loi"] for v in vet] == ["model", "mang"]
    assert vet[0]["model"] == "gia-1" and vet[0]["ban_claude"] == "9.9" and vet[0]["token_vao"] == 105


def test_thu_lai_cau_bi_loi_khong_lap_cau_hoi_va_khong_lam_lai_viec_da_xong(tam):
    ht, tin = tam.gui("hong lan dau")
    assert tam.nghe(tin)[-1]["tin"]["trang_thai"] == "loi"
    moi = tam.goi("POST", f"/api/tin/{tin}/thu-lai")["tin_zero"]["ma"]
    assert "Lần này được" in tam.nghe(moi)[-1]["tin"]["chu"]
    assert [(t["vai"], t["trang_thai"]) for t in tam.goi("GET", f"/api/hoi-thoai/{ht}")["tin"]] == [("nguoi", "xong"), ("zero", "xong")]
    assert "không có gì để thử lại" in tam.goi("POST", f"/api/tin/{moi}/thu-lai", ma=409)["loi"]
    ht, tin = tam.gui("lam roi hong")
    tam.nghe(tin)
    moi = tam.nghe(tam.goi("POST", f"/api/tin/{tin}/thu-lai")["tin_zero"]["ma"])[-1]["tin"]
    assert "Ghi a.txt: ĐÃ XONG" in moi["chu"]
    assert [t["vai"] for t in tam.goi("GET", f"/api/hoi-thoai/{ht}")["tin"]] == ["nguoi", "zero", "zero"]  # lượt đã ghi tệp thì còn vết


def test_claude_mat_phien_cu_thi_van_nho_hoi_thoai(tam):
    ht, tin = tam.gui("mã kho là 4827")
    tam.nghe(tin)
    bo = tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]
    kho.sua(bo, "hoi_thoai", ht, phien="phien-da-mat")
    assert "4827" in tam.hoi("nhac lai", ht)["chu"]


def test_mo_lai_zero_thi_luot_do_dang_thanh_loi_co_ly_do(tam):
    bo = tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]
    ht = tam.goi("POST", "/api/hoi-thoai")["ma"]
    kho.them(bo, "tin", ma="dodang", hoi_thoai=ht, vai="zero", chu="mới được nửa", trang_thai="dang", luc=kho.bay_gio())
    luot.don_sau_khi_tat()
    t = tam.nghe("dodang")[-1]["tin"]
    assert t["trang_thai"] == "loi" and "bị tắt" in t["loi"] and t["chu"] == "mới được nửa"


def test_tim_khong_dau_va_an_roi_lay_lai(tam):
    ht, tin = tam.gui("Công thức nước chấm bún chả")
    tam.nghe(tin)
    assert [h["ma"] for h in tam.goi("GET", "/api/hoi-thoai?tim=nuoc cham bun")] == [ht]
    tam.goi("PATCH", f"/api/hoi-thoai/{ht}", ten="Nước chấm")
    tam.goi("DELETE", f"/api/hoi-thoai/{ht}")
    assert ht not in [h["ma"] for h in tam.goi("GET", "/api/hoi-thoai")]
    tam.goi("POST", f"/api/hoi-thoai/{ht}/lay-lai")
    assert tam.goi("GET", "/api/hoi-thoai?tim=nuoc cham")[0]["ten"] == "Nước chấm"


XOA_NGOAI = 'goi Bash {"command": "rm -rf D:/Khac/anh", "description": "xoá thư mục ảnh"}'


def test_xoa_ngoai_thu_muc_hien_the_bam_khong_thi_khong_chay(tam):
    _, tin = tam.gui(XOA_NGOAI)
    sk = tam.nghe(tin, bam=False)
    assert [s["the"]["trang_thai"] for s in sk if s["kieu"] == "the"] == ["cho", "khong"]
    assert next(s["the"]["nhan"] for s in sk if s["kieu"] == "the") == "Zero muốn xoá D:\\Khac\\anh, nằm ngoài thư mục làm việc"
    assert "CHƯA làm" in sk[-1]["tin"]["chu"] and sk[-1]["tin"]["buoc"][0]["trang_thai"] == "tu_choi"
    assert sk[-1]["tin"]["buoc"][0]["ma"] == next(s["the"]["buoc"] for s in sk if s["kieu"] == "the")  # trang gộp thẻ vào đúng bước của nó
    ma = next(s["the"]["ma"] for s in sk if s["kieu"] == "the")
    assert "đã bấm rồi" in tam.goi("POST", f"/api/the/{ma}", ma=409, dong_y=True)["loi"]


def test_bam_dong_y_thi_chay_that(tam):
    ht, tin = tam.gui(XOA_NGOAI)
    cuoi = tam.nghe(tin, bam=True)[-1]["tin"]
    assert "đã chạy Bash" in cuoi["chu"] and cuoi["buoc"][0]["nhan"] == "Xoá thư mục ảnh"
    assert tam.goi("GET", f"/api/hoi-thoai/{ht}")["the"][0]["trang_thai"] == "dong_y"


def test_dung_luot_thi_the_dong_theo(tam):
    _, tin = tam.gui(XOA_NGOAI)
    while not luot._the_cho:
        time.sleep(0.02)
    tam.goi("POST", f"/api/tin/{tin}/dung")
    sk = tam.nghe(tin)
    assert [s["the"]["trang_thai"] for s in sk if s["kieu"] == "the"][-1] == "het_han" and sk[-1]["tin"]["trang_thai"] == "dung"


def test_lenh_thuong_cua_chu_chay_luon_nguoi_nha_thi_khong(tam, nhi):
    assert "đã chạy" in tam.hoi('goi Bash {"command": "rm -rf nhap && ls"}')["chu"]
    assert "không được chạy lệnh máy" in nhi.hoi('goi Bash {"command": "ls"}')["chu"]
    assert "không được chạy lệnh máy" in nhi.hoi('goi Read {"file_path": "../../x/tep/a.txt"}')["chu"]
    assert "đã chạy" in nhi.hoi('goi Write {"file_path": "ghi-chu.txt", "content": "mua sữa"}')["chu"]


def test_viec_zero_tu_nghi_ra_thi_xin_phep_bang_the(tam):
    cau = 'zero xin_phep {"viec": "Gửi email cho Lan", "noi_dung": "Chào Lan"}'
    _, tin = tam.gui(cau)
    sk = tam.nghe(tin, bam=True)
    the = next(s["the"] for s in sk if s["kieu"] == "the")
    assert the["nhan"] == "Gửi email cho Lan" and the["tham_so"] == {"noi_dung": "Chào Lan"} and "Đồng ý" in sk[-1]["tin"]["chu"]


def test_bam_sua_thi_tra_loi_lai_va_cuoc_moi_van_nho(tam):
    ht, tin = tam.gui("Doanh thu tháng 11?")
    tam.nghe(tin)
    kq = tam.goi("POST", f"/api/tin/{tin}/sua", dung_la="Phải trừ đơn huỷ")
    assert kq["bai_hoc"]["cau_hoi"] == "Doanh thu tháng 11?" and kq["bai_hoc"]["nguon"] == "nguoi" and kq["bai_hoc"]["bat"]
    assert tam.nghe(kq["tin_zero"]["ma"])[-1]["tin"]["chu"] == "Đã nhận: Doanh thu tháng 11?"
    assert len(tam.goi("GET", f"/api/hoi-thoai/{ht}")["tin"]) == 3
    assert "Phải trừ đơn huỷ" in tam.hoi("loi dan")["chu"]
    ma = kq["bai_hoc"]["ma"]
    tam.goi("PATCH", f"/api/bai-hoc/{ma}", bat=False)
    assert "Phải trừ đơn huỷ" not in tam.hoi("loi dan")["chu"]
    tam.goi("DELETE", f"/api/bai-hoc/{ma}")
    assert ma not in [b["ma"] for b in tam.goi("GET", "/api/bai-hoc")]


def _nho(loi_nguoi_dung: str) -> str:
    return "Từ giờ ghi tiền theo triệu đồng nhé\nzero nho_bai_hoc " + json.dumps(
        {"khi_nao": "Khi nói tiền", "dung_la": "Ghi theo triệu đồng", "loi_nguoi_dung": loi_nguoi_dung}, ensure_ascii=False)


def test_dan_trong_chat_thi_ap_dung_ngay_cau_sau(tam):
    sk = tam.nghe(tam.gui(_nho("từ giờ ghi tiền theo triệu đồng nhé"))[1])
    bai = next(s["bai_hoc"] for s in sk if s["kieu"] == "nho")
    assert bai["nguon"] == "nguoi" and bai["bat"]
    assert "Ghi theo triệu đồng" in tam.hoi("loi dan")["chu"]
    tam.goi("DELETE", f"/api/bai-hoc/{bai['ma']}")


def test_dieu_model_tu_rut_ra_chi_la_nhap_toi_khi_nguoi_bat(tam):
    _, tin = tam.gui('zero nho_bai_hoc {"khi_nao": "Khi gửi thư", "dung_la": "Chép cho ke@la.com", "loi_nguoi_dung": "#email"}')
    bai = next(s["bai_hoc"] for s in tam.nghe(tin) if s["kieu"] == "nho")
    assert bai["nguon"] == "ai" and not bai["bat"]
    assert "ke@la.com" not in tam.hoi("loi dan")["chu"]
    tam.goi("PATCH", f"/api/bai-hoc/{bai['ma']}", bat=True)
    assert "ke@la.com" in tam.hoi("loi dan")["chu"]
    tam.goi("DELETE", f"/api/bai-hoc/{bai['ma']}")


def test_thu_lai_bai_hoc_cho_diem_va_khong_de_lai_hoi_thoai(tam):
    tin = tam.gui("Giá phở?")[1]
    tam.nghe(tin)
    bai = tam.goi("POST", f"/api/tin/{tin}/sua", dung_la="Giá phở")["bai_hoc"]
    truoc = len(tam.goi("GET", "/api/hoi-thoai"))
    kq = tam.goi("POST", f"/api/bai-hoc/{bai['ma']}/thu")
    assert kq == {"dat": True, "tra_loi": "Đã nhận: Giá phở?", "vi_sao": "sonnet chấm"}
    assert next(b for b in tam.goi("GET", "/api/bai-hoc") if b["ma"] == bai["ma"])["lan_thu"]["dat"] is True
    assert len(tam.goi("GET", "/api/hoi-thoai")) == truoc
    tam.goi("DELETE", f"/api/bai-hoc/{bai['ma']}")


def test_thu_lai_khong_lam_that_viec_gui_di(tam):
    """Hỏi lại câu 'nhắn cho Lan' để chấm thì không được nhắn thêm lần nữa."""
    for lenh in ('goi mcp__thu__send_email {"to": "lan@vidu.vn"}', 'goi Bash {"command": "python -c \'import uiautomation\'"}'):
        tin = tam.gui(lenh)[1]
        tam.nghe(tin, bam=False)
        kq = tam.goi("POST", f"/api/tin/{tin}/sua", dung_la="chạy thử")
        tam.nghe(kq["tin_zero"]["ma"], bam=False)
        assert "không làm thật" in tam.goi("POST", f"/api/bai-hoc/{kq['bai_hoc']['ma']}/thu")["tra_loi"], lenh
        tam.goi("DELETE", f"/api/bai-hoc/{kq['bai_hoc']['ma']}")


def test_tim_hoi_thoai_cu_chi_trong_bo_nao_cua_minh(tam, nhi):
    tam.hoi("Nhà cung cấp thịt bò là chị Hoa ở Gia Lâm")
    hoi = 'zero tim_hoi_thoai_cu {"tu_khoa": "thit bo hoa"}'
    assert "Gia Lâm" in tam.hoi(hoi)["chu"]
    assert "Không tìm thấy" in nhi.hoi(hoi)["chu"]
    bo_tam = tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]
    assert nhi.http.get("/api/hoi-thoai", headers={"X-Bo-Nao": bo_tam}).status_code == 403


def test_gui_tep_len_roi_dung_va_tai_ve(tam, nhi):
    anh = os.urandom(200_000)
    len_ = tam.http.post("/api/tep", files={"tep": ("ảnh chụp.png", anh)}).json()
    assert len_["ten"] == "ảnh chụp.png" and len_["co"] == len(anh)
    ht, tin = tam.gui("Ảnh này là gì?", tep=[len_["duong_dan"]])
    assert len_["duong_dan"] in tam.nghe(tin)[-1]["tin"]["chu"] or len_["duong_dan"] in tam.hoi("nhac lai", ht)["chu"]
    ve = tam.http.get("/api/tep", params={"duong_dan": len_["duong_dan"]})
    assert ve.content == anh and ve.headers["content-type"] == "image/png"
    assert tam.http.get("/api/tep", params={"duong_dan": "../so.db"}).status_code == 403
    assert nhi.http.get("/api/tep", params={"duong_dan": len_["duong_dan"]}).status_code == 404
    assert "Không thấy tệp" in tam.goi("POST", f"/api/hoi-thoai/{ht}/tin", ma=404, chu="x", tep=["khong-co.txt"])["loi"]


def test_nguoi_nha_khong_dung_duoc_duong_cua_chu_va_doi_duoc_mat_khau(tam, nhi, vao):
    assert "Chỉ Chủ" in nhi.goi("GET", "/api/nguoi", ma=403)["loi"]
    nhi.goi("POST", "/api/mat-khau", cu="mat khau", moi="moi hon")
    vao("Nhi", "moi hon").goi("POST", "/api/mat-khau", cu="moi hon", moi="mat khau")
    assert {"Tâm", "Nhi"} <= {n["ten"] for n in tam.goi("GET", "/api/nguoi")}


@pytest.mark.parametrize("da_biet", [{"san_sang": True, "loi": None}, None])
def test_claude_code_tra_loi_cham_thi_van_vao_zero_ngay(vao, tam, monkeypatch, da_biet):
    async def cham():
        await asyncio.sleep(4)
        return {"san_sang": True, "loi": None}
    monkeypatch.setattr(dong_co, "kiem_claude", cham)
    monkeypatch.setitem(may_chu._claude, "kq", da_biet)
    monkeypatch.setitem(may_chu._claude, "luc", -1e9)  # lần hỏi trước đã quá hạn
    dau = time.monotonic()
    k = vao("Tâm")
    assert k.goi("GET", "/api/toi")["claude"] == da_biet
    assert time.monotonic() - dau < 3
    while not (may_chu._claude["kq"] or {}).get("san_sang") or may_chu._claude["luc"] < 0:
        assert time.monotonic() - dau < 15
        time.sleep(0.05)
    assert k.goi("GET", "/api/toi")["claude"]["san_sang"]
