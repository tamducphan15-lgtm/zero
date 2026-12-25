"""Chuyên gia: ai được tạo, sửa; phòng riêng; gọi bằng @tên; Zero đề xuất, người bấm; bảng Nhịp; và mỗi bộ não một nhóm người riêng."""
import json

import pytest

from test_giao import nho
from zero import hoc, kho
from zero.mang import cong_su, tri_nho

D = "/api/chuyen-gia"
KE_TOAN = {"ten": "Kế toán", "mo_ta": "Xem sổ.", "vai": "Luôn ghi rõ kỳ tính.", "nhan": ["tiền"]}


@pytest.fixture(scope="module")
def nao(tam) -> str:
    return tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]


@pytest.fixture(autouse=True)
def sach(nao):
    kho.ghi(nao, "DELETE FROM chuyen_gia")


@pytest.fixture(scope="module")
def lan(tam, vao, nao):
    """Thành viên của bộ não Nhà: dùng được, không quản lý."""
    ma = tam.goi("POST", "/api/nguoi", ten="Lan", mat_khau="mat khau", ten_bo_nao="Của Lan")["ma"]
    tam.goi("POST", f"/api/bo-nao/{nao}/nguoi", nguoi=ma, vao=True)
    k = vao("Lan")
    k.http.headers["x-bo-nao"] = nao
    return k


def cuoc(k, ma: str) -> str:
    return k.goi("POST", f"{D}/{ma}/cuoc")["ma"]


def test_tao_sua_quay_lai_ban_truoc_va_thung_rac(tam):
    c = tam.goi("POST", D, **KE_TOAN)
    assert c["nhan"] == ["tiền"] and "Đã có chuyên gia Kế toán" in tam.goi("POST", D, 409, **KE_TOAN | {"ten": "ke TOAN"})["loi"]
    assert "Chưa viết cách làm việc" in tam.goi("POST", D, 400, ten="Trống")["loi"]
    moi = tam.goi("PATCH", f"{D}/{c['ma']}", vai="Bản hai.", muc="low")
    assert moi["vai"] == "Bản hai." and [b["ban"]["vai"] for b in moi["ban"]] == [KE_TOAN["vai"]]
    assert tam.goi("POST", f"{D}/{c['ma']}/ban/{moi['ban'][0]['ma']}", dung=True)["vai"] == KE_TOAN["vai"]
    tam.goi("DELETE", f"{D}/{c['ma']}")
    kq = tam.goi("GET", D)
    assert not kq["ds"] and [x["ma"] for x in kq["rac"]] == [c["ma"]]
    tam.goi("POST", f"{D}/{c['ma']}/lay-lai")
    assert [x["ten"] for x in tam.goi("GET", D)["ds"]] == ["Kế toán"]


def test_qua_30_ngay_thi_mat_han_nhung_cuoc_tro_chuyen_con(tam, nao):
    c = tam.goi("POST", D, **KE_TOAN)
    ht = cuoc(tam, c["ma"])
    tam.hoi("noi Chào", ht)
    assert ht not in {h["ma"] for h in tam.goi("GET", "/api/hoi-thoai")}
    tam.goi("DELETE", f"{D}/{c['ma']}")
    kho.sua(nao, "chuyen_gia", c["ma"], bo_luc="2026-01-01T00:00:00+07:00")
    assert not tam.goi("GET", D)["rac"] and ht in {h["ma"] for h in tam.goi("GET", "/api/hoi-thoai")}


def test_thanh_vien_dung_va_de_xuat_quan_ly_duyet(tam, lan):
    c = tam.goi("POST", D, **KE_TOAN)
    assert "Trong lượt này bạn là Kế toán, chuyên gia của Lan" in lan.hoi("loi dan", cuoc(lan, c["ma"]))["chu"]
    lan.goi("DELETE", f"{D}/{c['ma']}", 403)
    assert lan.goi("PATCH", f"{D}/{c['ma']}", vai="Ghi tắt thôi.")["vai"] == KE_TOAN["vai"]  # bản đang dùng giữ nguyên
    b = next(b for b in tam.goi("GET", f"{D}/{c['ma']}")["ban"] if b["kieu"] == "de_nghi")
    assert b["ai"] == "Lan" and tam.goi("POST", f"{D}/{c['ma']}/ban/{b['ma']}", dung=True)["vai"] == "Ghi tắt thôi."
    x = lan.goi("POST", D, ten="Chăm khách", vai="Trả lời lịch sự.")
    assert x["cho"] and lan.goi("POST", f"{D}/{x['ma']}/cuoc", 409)
    lan.goi("POST", f"{D}/{x['ma']}/duyet", 403, dong_y=True)
    assert "Lan đề xuất chuyên gia Chăm khách" in [b["tieu_de"] for b in tam.goi("GET", "/api/bao")["ds"]]
    tam.goi("POST", f"{D}/{x['ma']}/duyet", dong_y=True)
    assert "Chăm khách" in [c["ten"] for c in lan.goi("GET", D)["ds"]]


def test_goi_ten_o_dau_cau_thi_nguoi_do_tra_loi(tam):
    a, b = tam.goi("POST", D, **KE_TOAN), tam.goi("POST", D, ten="Kế toán trưởng", vai="Duyệt sổ.")
    t = tam.hoi("@ke toan truong\nloi dan")
    assert "bạn là Kế toán trưởng" in t["chu"] and t["ai"]["ma"] == b["ma"]
    ht, ma = tam.gui("@KẾ TOÁN\nloi dan")
    assert "bạn là Kế toán, " in tam.nghe(ma)[-1]["tin"]["chu"]
    assert tam.hoi("noi Zero đây", ht)["ai"] is None  # câu sau không gọi ai thì lại là Zero
    assert tam.hoi("noi hỏi @Kế toán")["ai"] is None and tam.hoi("@Kế toánh noi x")["ai"] is None
    lai = tam.goi("POST", f"/api/tin/{ma}/sua", dung_la="Phải ghi quý")["tin_zero"]
    assert tam.nghe(lai["ma"])[-1]["tin"]["ai"]["ma"] == a["ma"]  # sửa thì vẫn người đó trả lời lại


def test_tim_thay_ca_cuoc_voi_chuyen_gia(tam):
    c = tam.goi("POST", D, **KE_TOAN)
    ht = cuoc(tam, c["ma"])
    tam.hoi("noi thuế khoán quý bốn", ht)
    assert [(h["ma"], h["chuyen_gia"]) for h in tam.goi("GET", "/api/hoi-thoai?tim=thue khoan quy bon")] == [(ht, "Kế toán")]
    assert [h["ma"] for h in tam.goi("GET", f"{D}/{c['ma']}/cuoc")] == [ht] and tam.goi("GET", f"/api/hoi-thoai/{ht}")["chuyen_gia"]["ten"] == "Kế toán"


def test_zero_de_xuat_nguoi_bam_moi_co(tam):
    t = tam.hoi("zero de_xuat_chuyen_gia " + json.dumps({"ten": "Báo giá", "mo_ta": "Soạn báo giá.", "vai": "Ghi đủ thuế."}, ensure_ascii=False))
    assert t["mang"]["de_xuat_cg"]["ten"] == "Báo giá" and not tam.goi("GET", D)["ds"]
    c = tam.goi("POST", D + "/de-xuat", tin=t["ma"])
    assert c["vai"] == "Ghi đủ thuế." and [x["ten"] for x in tam.goi("GET", D)["ds"]] == ["Báo giá"]
    tam.goi("POST", D + "/de-xuat", 409, tin=t["ma"])


def test_bao_lap_chuyen_gia_thi_co_mat_luon_va_hoan_tac_duoc(tam):
    du = {"mo_ta": "Trả lời khách khó tính.", "vai": "Xin lỗi trước, rồi mới giải thích."}
    lap = lambda ten, loi, dau="": tam.hoi(f"zero de_xuat_chuyen_gia {json.dumps({'ten': ten, **du, 'loi_nguoi_dung': loi}, ensure_ascii=False)}{dau}")["mang"]["de_xuat_cg"]  # noqa: E731
    d = lap("Cô Thương", "Cô Thương")  # có trong tin nhưng không phải lời bảo lập
    assert not d["chuyen_gia"] and not tam.goi("GET", D)["ds"]
    d = lap("Cô Thương", "lập cho tôi một chuyên gia tên cô Thương")  # tin giả chứa luôn cả câu này
    assert d["chuyen_gia"] and d["vua_lap"] and [x["ten"] for x in tam.goi("GET", D)["ds"]] == ["Cô Thương"]
    tam.goi("DELETE", f"{D}/{d['chuyen_gia']}")
    assert not tam.goi("GET", D)["ds"]


def test_hen_ngay_xem_lai_bam_moi_dat_va_nguoi_do_lam(tam, nao):
    c = tam.goi("POST", D, **KE_TOAN)
    t = tam.hoi("zero hen_kiem_lai " + json.dumps({"ten": "Giá mới", "loi_giao": "Xem đơn sau khi tăng giá", "luc": "2099-01-05T09:00"}), cuoc(tam, c["ma"]))
    assert "05/01/2099" in t["mang"]["hen"]["luc"] and not tam.goi("GET", "/api/viec")
    v = tam.goi("POST", D + "/hen", tin=t["ma"])["viec"]
    assert kho.mot(nao, "SELECT chuyen_gia, lan_toi FROM viec WHERE ma=?", v) == {"chuyen_gia": c["ma"], "lan_toi": "2099-01-05T09:00:00"}
    nhip = tam.goi("GET", D + "/nhip")[0]
    assert nhip["toi"]["ten"] == "Giá mới" and nhip["luot"] == 1 and nhip["gan"]["vi"] == "Tâm hỏi"
    tam.goi("DELETE", f"/api/viec/{v}")


def test_nhip_khong_lo_noi_dung_viec_cua_nguoi_khac(tam, lan):
    c = tam.goi("POST", D, **KE_TOAN)
    lan.hoi("noi chuyện lương của Lan", cuoc(lan, c["ma"]))
    assert "lương" not in json.dumps(tam.goi("GET", D + "/nhip"), ensure_ascii=False) and tam.goi("GET", D + "/nhip")[0]["gan"]["ten"] == "Việc của Lan"
    assert "lương" in lan.goi("GET", D + "/nhip")[0]["gan"]["ten"]


def test_xuat_nhap_khong_kem_chuyen_da_noi(tam):
    c = tam.goi("POST", D, **KE_TOAN)
    tam.hoi("noi bí mật chuyện nhà", cuoc(tam, c["ma"]))
    tep = tam.goi("GET", f"{D}/{c['ma']}/xuat")
    assert "bí mật" not in json.dumps(tep, ensure_ascii=False)
    assert tam.goi("POST", D + "/nhap", tep=tep)["ten"] == "Kế toán 2"
    tam.goi("POST", D + "/nhap", 400, tep={"loai": "khac"})


def test_model_rieng_chi_doi_cuoc_nay(tam):
    ht = tam.goi("POST", "/api/hoi-thoai")["ma"]
    assert {"may": "claude", "ten": "Claude"}.items() <= tam.goi("GET", "/api/model/cuoc")[0].items()
    hoi = lambda **chon: tam.nghe(tam.goi("POST", f"/api/hoi-thoai/{ht}/tin", chu="model nao", trang={"cong_su": chon} if chon else {})["tin_zero"]["ma"])[-1]["tin"]["chu"]
    assert "model claude-haiku-5-5" in hoi(may="claude", model="claude-haiku-5-5")
    assert "claude-haiku" not in hoi() and "model khong-co" not in hoi(may="claude", model="khong-co") and "claude-opus" not in hoi(may="claude_api", model="claude-opus-5-6")


def test_moi_bo_nao_mot_nhom_nguoi_rieng(tam, nhi):
    c = tam.goi("POST", D, **KE_TOAN)
    assert not nhi.goi("GET", D)["ds"] and nhi.goi("GET", D + "/nhip") == []
    for cach, duong in (("GET", ""), ("GET", "/xuat"), ("GET", "/anh"), ("GET", "/cuoc"), ("POST", "/cuoc"), ("PATCH", ""), ("DELETE", "")):
        nhi.goi(cach, f"{D}/{c['ma']}{duong}", 404)
    assert "Không có chuyên gia Kế toán" in nhi.hoi(nho(("Kế toán", "x")))["chu"] and nhi.hoi("@Kế toán noi x")["ai"] is None


def test_giong_rieng_cua_chuyen_gia_khi_doc_to(tam, monkeypatch):
    c, nghe = tam.goi("POST", D, **KE_TOAN), []

    async def doc(cau, giong, toc):
        nghe.append(giong)
        return b"tieng"
    monkeypatch.setattr("zero.may_tieng.doc", doc)
    tam.goi("PATCH", "/api/giong", moi={"rieng": {c["ma"]: "nam_minh"}})
    for t in (tam.hoi("noi Xong rồi.", cuoc(tam, c["ma"])), tam.hoi("noi Xong rồi.")):
        assert tam.http.get(f"/api/giong/doc/{t['ma']}").status_code == 200
    assert nghe == ["nam_minh", "hoai_my"]


def test_anh_dai_dien_phai_la_anh(tam):
    c = tam.goi("POST", D, **KE_TOAN, anh="data:image/png;base64,iVBORw0KGgo=")
    assert tam.http.get(f"{D}/{c['ma']}/anh").headers["content-type"] == "image/png"
    tam.goi("PATCH", f"{D}/{c['ma']}", 400, anh="data:text/html;base64,PHNjcmlwdD4=")


def test_lam_theo_cach_cua_chuyen_gia_khong_can_mo_phien_rieng(tam, nao):
    ma = tam.goi("POST", "/api/chuyen-gia", ten="Kế toán", mo_ta="Xem sổ.", vai="Luôn ghi rõ kỳ tính.")["ma"]
    hoc.them(nao, "Khi nói tiền", "Làm tròn nghìn", chu=ma)
    (kho.thu_muc_tep(nao) / "bieu-phi.md").write_text("# Biểu phí\nPhí giữ kho là 45.000đ mỗi kiện.\n", "utf-8")
    tam.http.post(f"/api/chuyen-gia/{ma}/tai-lieu", json={"duong": "bieu-phi.md"}).raise_for_status()
    t = tam.hoi('Phí giữ kho mỗi kiện bao nhiêu\nzero theo_chuyen_gia {"chuyen_gia": "ke toan"}')
    assert "Luôn ghi rõ kỳ tính." in t["chu"] and "Làm tròn nghìn" in t["chu"] and "45.000đ mỗi kiện" in t["chu"]
    assert [(c["ten"], c["trang_thai"]) for c in t["mang"]["cong_su"]] == [("Kế toán", "theo")]
    assert "Không có chuyên gia Luật sư" in tam.hoi('zero theo_chuyen_gia {"chuyen_gia": "Luật sư"}')["chu"]


def test_nhap_bo_nao_thi_dieu_da_dan_van_la_cua_chuyen_gia(tam, nao):
    ma = tam.goi("POST", "/api/chuyen-gia", ten="Kế toán", mo_ta="Xem sổ.", vai="Ghi kỳ.")["ma"]
    hoc.them(nao, "Khi nói tiền", "Làm tròn nghìn", chu=ma)
    tri_nho.them(nao, tri_nho.so_rieng(ma, "nguoi-may-khac"), loai="kinh_doanh", chu="Kỳ tính là quý")
    goi = tam.http.get(f"/api/bo-nao/{nao}/xuat").content
    moi = tam.http.post("/api/bo-nao/nhap", files={"tep": ("b.zip", goi)}).json()["ma"]
    toi = tam.goi("GET", "/api/toi")["nguoi"]["ma"]
    assert [b["dung_la"] for b in hoc.cua(moi, ma)] == ["Làm tròn nghìn"] and kho.mot(moi, "SELECT nguoi FROM dieu WHERE chu='Kỳ tính là quý'")["nguoi"] == f"{ma}:{toi}"
    tam.goi("DELETE", f"/api/bo-nao/{moi}")
