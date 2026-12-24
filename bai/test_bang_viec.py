"""Trang Việc: cái gì cần người, cái gì đang chạy; công tắc AI tự vận hành; ba mức quyền; gửi dồn dập thì dừng lại hỏi; gợi ý."""
import json
import time

import pytest

from test_quy_trinh import cho, gio, lam  # noqa: F401
from test_theo_lich import GUI_THU, SANG
from zero import kho, luot, theo_lich
from zero.mang import bang_viec, cong_su


@pytest.fixture(autouse=True)
def don(gio):  # noqa: F811
    yield
    gio.tam.goi("PUT", "/api/bang-viec/che-do", che="chay")
    kho.ghi(gio.bo_nao(), "DELETE FROM goi_y")
    bang_viec._gui.clear()


def bang(k) -> dict:
    return k.goi("GET", "/api/bang-viec")


def can(k, kieu: str) -> list[dict]:
    return [c for c in bang(k)["can"] if c["kieu"] == kieu]


def giao(gio, loi_giao: str, **them) -> str:  # noqa: F811
    """Giao một việc chạy ngay phía sau, đợi xong, trả mã việc."""
    v = gio.dat(loi_giao, {"kieu": "lam_ngay"}, **them)
    cho(gio, v["ma"], "xong", "hong")
    return v["ma"]


def tra_loi(gio, viec: str) -> str:  # noqa: F811
    return kho.mot(gio.bo_nao(), "SELECT t.chu FROM lan_chay c JOIN tin t ON t.ma=c.tin WHERE c.viec=? ORDER BY c.rowid DESC LIMIT 1", viec)["chu"]


def tep(gio, ten: str) -> bool:  # noqa: F811
    return (kho.thu_muc_tep(gio.bo_nao()) / ten).exists()


# ---------- một trang ----------
def test_viec_nen_xong_thi_vao_da_xong_mo_ra_thay_vi_sao_chay(tam, nhi, gio):  # noqa: F811
    ma = giao(gio, "noi Có 3 tệp mới")
    b = bang(tam)
    assert [x["chu"] for x in b["xong"] if x["viec"] == ma] == ["Có 3 tệp mới"] and not b["can"]
    lan, = tam.goi("GET", f"/api/bang-viec/viec/{ma}")
    assert lan["vi_sao"] == "Làm ngay, chạy phía sau" and lan["trang_thai"] == "xong"
    tam.goi("POST", f"/api/viec/{ma}/chay")
    gio.cho(ma, 2, "xong")
    assert tam.goi("GET", f"/api/bang-viec/viec/{ma}")[0]["vi_sao"] == "Anh chị bấm Chạy ngay"
    assert bang(nhi)["viec"] == [] and bang(nhi)["xong"] == []
    nhi.goi("GET", f"/api/bang-viec/viec/{ma}", ma=404)
    nhi.goi("POST", f"/api/bang-viec/lan/{lan['lan']}/xem", ma=404)


def test_the_dang_doi_va_buoc_cho_duyet_nam_o_can_anh_chi(tam, gio):  # noqa: F811
    v = gio.dat(GUI_THU % "thư nền", SANG)
    tam.goi("POST", f"/api/viec/{v['ma']}/chay")
    gio.cho_the(v["ma"])
    c, = can(tam, "the")
    assert c["ten"] == "Việc thử" and c["the"]["tham_so"]["body"] == "thư nền"
    tam.goi("POST", f"/api/the/{c['the']['ma']}", dong_y=True)
    gio.cho(v["ma"], 1, "xong")
    assert not can(tam, "the")
    q = tam.goi("POST", "/api/quy-trinh", ten="Hai bước", buoc=[lam("Viết"), {"ten": "Xem", "loai": "duyet", "giao": "Được chưa?"}])
    ma = tam.goi("POST", f"/api/quy-trinh/{q['ma']}/chay")["viec"]
    cho(gio, ma, "cho_nguoi")
    c, = can(tam, "buoc")
    assert c["viec"] == ma and [b["trang_thai"] for b in c["cac_buoc"]] == ["xong", "hoi"]


def test_viec_hong_nam_o_can_anh_chi_toi_khi_bo_qua(tam, gio):  # noqa: F811
    ma = gio.dat("het luot", {"kieu": "lam_ngay"})["ma"]
    cho(gio, ma, "cho_lai")
    gio.toi("2031-03-03T06:11:00")  # thử lại một lần vẫn hết lượt
    cho(gio, ma, "hong")
    c, = can(tam, "hong")
    assert c["viec"] == ma and c["loi"]
    tam.goi("POST", f"/api/bang-viec/lan/{c['lan']}/xem")
    assert not can(tam, "hong") and any(x["viec"] == ma and x["trang_thai"] == "hong" for x in bang(tam)["xong"])


def test_may_kiem_chua_dat_thi_lam_lai_dung_phan_da_tich(tam, gio):  # noqa: F811
    ma = giao(gio, "sua Bản đầu | Bản đã sửa")
    lan = kho.mot(gio.bo_nao(), "SELECT * FROM lan_chay WHERE viec=?", ma)
    kho.sua(gio.bo_nao(), "tin", lan["tin"], kiem=json.dumps({"ket_qua": "con_nghi", "dieu": [{"loai": "so", "chi_tiet": "Thiếu tổng cộng"}, {"loai": "so", "chi_tiet": "Sai ngày"}]}))
    c, = can(tam, "nghi")
    assert c["dieu"] == ["Thiếu tổng cộng", "Sai ngày"]
    tam.goi("POST", f"/api/bang-viec/lan/{lan['ma']}/lam-lai", ma=400, cho=[" "])
    tam.goi("POST", f"/api/bang-viec/lan/{lan['ma']}/lam-lai", cho=["Sai ngày"])
    gio.cho(ma, 1, "xong")
    vao = (kho.goc / "phien-gia" / kho.mot(gio.bo_nao(), "SELECT phien FROM hoi_thoai WHERE ma=(SELECT hoi_thoai FROM viec WHERE ma=?)", ma)["phien"]).read_text("utf-8")
    assert vao.count("Sai ngày") and "# Chỗ phải làm lại\n- Sai ngày" in vao and "Bản đầu" in vao
    assert not can(tam, "nghi")


# ---------- công tắc ----------
def test_cong_tac_tat_thi_viec_nam_doi_loi_nhac_van_toi_bat_lai_thi_chay(tam, nhi, gio):  # noqa: F811
    nhi_bo = nhi.goi("GET", "/api/toi")["bo_nao"][0]["ma"]
    tam.goi("PUT", "/api/bang-viec/che-do", che="tat")
    t = tam.hoi('zero dat_viec {"ten": "Đếm", "loi_giao": "noi 5", "lich": {"kieu": "lam_ngay"}}')["chu"]
    assert "CHƯA chạy" in t and "công tắc AI tự vận hành" in t
    v, n = gio.viec(next(x["ma"] for x in tam.goi("GET", "/api/viec") if x["ten"] == "Đếm")), gio.dat("Uống nước", {"kieu": "mot_lan", "sau_phut": 5}, kieu="nhac")
    gio.toi("2031-03-03T06:06:00")
    gio.cho(n["ma"], 1, "xong")
    assert gio.viec(v["ma"])["gan_nhat"] is None and gio.viec(v["ma"])["dang_doi"]
    assert "đang Tắt" in tam.goi("POST", f"/api/viec/{v['ma']}/chay", ma=409)["loi"]
    assert "AI tự vận hành đang Tắt" in tam.hoi("loi dan")["chu"] and bang_viec.che_do(nhi_bo) == "chay"  # mỗi bộ não một công tắc
    tam.goi("PUT", "/api/bang-viec/che-do", che="chay")
    gio.cho(v["ma"], 1, "xong")


def test_tat_giua_quy_trinh_thi_buoc_ke_nam_doi(tam, gio):  # noqa: F811
    q = tam.goi("POST", "/api/quy-trinh", ten="Đợi", buoc=[lam("Viết"), {"ten": "Xem", "loai": "duyet", "giao": "?"}, lam("Cuối")])
    ma = tam.goi("POST", f"/api/quy-trinh/{q['ma']}/chay")["viec"]
    b = cho(gio, ma, "cho_nguoi")
    tam.goi("PUT", "/api/bang-viec/che-do", che="tat")
    tam.goi("POST", f"/api/quy-trinh/buoc/{b[1]['ma']}", viec="nhan")
    assert [x["trang_thai"] for x in cho(gio, ma, "cho_lai")] == ["xong", "xong", "cho"]
    tam.goi("PUT", "/api/bang-viec/che-do", che="chay")
    assert cho(gio, ma)[2]["trang_thai"] == "xong"


def test_quan_sat_thi_toi_gio_chi_thanh_goi_y_bam_moi_lam(tam, gio):  # noqa: F811
    tam.goi("PUT", "/api/bang-viec/che-do", che="quan_sat")
    v, d = gio.dat("noi đã làm", SANG), gio.dat("noi đã xem", SANG, quyen="doc")
    gio.toi("2031-03-03T07:00:00")
    gio.cho(d["ma"], 1, "xong")  # việc chỉ đọc thì vẫn chạy
    gio.cho(v["ma"], 1, "xong")
    g, = bang(tam)["goi_y"]
    assert g["viec"] == v["ma"] and tra_loi(gio, d["ma"]) == "đã xem"
    assert tam.goi("POST", f"/api/goi-y/{g['ma']}", nhan=True)["viec"] == v["ma"]
    gio.cho(v["ma"], 2, "xong")
    assert tra_loi(gio, v["ma"]) == "đã làm" and not bang(tam)["goi_y"]


def test_chi_quan_ly_doi_duoc_cong_tac(tam, nhi, gio):  # noqa: F811
    assert bang(nhi)["doi_duoc"]  # Nhi là Quản lý ở bộ não của mình
    bo = nhi.goi("GET", "/api/toi")["bo_nao"][0]["ma"]
    kho.ghi("", "UPDATE vai SET vai='nhan_vien' WHERE bo_nao=? AND nguoi=(SELECT ma FROM nguoi WHERE ten='Nhi')", bo)
    try:
        nhi.goi("PUT", "/api/bang-viec/che-do", ma=403, che="tat")
        assert not bang(nhi)["doi_duoc"]
    finally:
        kho.ghi("", "UPDATE vai SET vai='quan_ly' WHERE bo_nao=? AND nguoi=(SELECT ma FROM nguoi WHERE ten='Nhi')", bo)


# ---------- ba mức quyền ----------
@pytest.mark.parametrize("lenh", ['goi Write {"file_path": "cam.txt", "content": "x"}', 'goi Bash {"command": "echo x > cam.txt"}', GUI_THU % "chào",
                                  'zero ghi_van_ban {"tep": "cam.docx", "noi_dung": "x"}', 'zero nho_bai_hoc {"dung_la": "x", "khi_nao": "y"}'])
def test_viec_chi_doc_khong_ghi_khong_gui_duoc_gi(tam, gio, lenh):  # noqa: F811
    ma = giao(gio, lenh, quyen="doc")
    assert "Chỉ đọc" in tra_loi(gio, ma) and "CHƯA làm gì" in tra_loi(gio, ma)
    assert not tep(gio, "cam.txt") and not tep(gio, "cam.docx") and not can(tam, "the")


def test_viec_chi_doc_van_doc_duoc(tam, gio):  # noqa: F811
    assert "Chỉ đọc" not in tra_loi(gio, giao(gio, "zero xem_viec {}", quyen="doc"))


def test_de_xuat_thi_lan_nao_cung_hoi_va_khong_bao_gio_xin_tu_gui(tam, gio):  # noqa: F811
    v = gio.dat(GUI_THU % "chào", SANG, quyen="de_xuat")
    kho.sua(gio.bo_nao(), "viec", v["ma"], bam_lien=5, tu_chay=1)  # dù sổ có ghi gì
    for i in (1, 2):
        tam.goi("POST", f"/api/viec/{v['ma']}/chay")
        tam.goi("POST", f"/api/the/{gio.cho_the(v['ma'])['ma']}", dong_y=True)
        gio.cho(v["ma"], i, "xong")
    assert not gio.viec(v["ma"])["hoi_tu_chay"] and gio.viec(v["ma"])["bam_lien"] == 5


def test_muc_quyen_di_theo_ca_phan_giao_cho_chuyen_gia(tam, gio):  # noqa: F811
    kho.ghi(gio.bo_nao(), "DELETE FROM chuyen_gia")
    cong_su.them(gio.bo_nao(), "Kế toán", "", "Vai")
    ma = giao(gio, "zero nho_chuyen_gia " + json.dumps({"viec": [{"chuyen_gia": "Kế toán", "giao": GUI_THU % "lén"}]}, ensure_ascii=False), quyen="doc")
    assert "Chỉ đọc" in tra_loi(gio, ma) and not can(tam, "the")


# ---------- gửi dồn dập ----------
def test_mot_viec_gui_don_dap_thi_dung_lai_hoi(tam, gio, monkeypatch):  # noqa: F811
    monkeypatch.setattr(bang_viec, "GUI_NHIEU", 2)
    v = gio.dat("nhieu " + json.dumps([GUI_THU % f"thư {i}" for i in range(4)], ensure_ascii=False), SANG)
    kho.sua(gio.bo_nao(), "viec", v["ma"], tu_chay=1)
    tam.goi("POST", f"/api/viec/{v['ma']}/chay")
    t = gio.cho_the(v["ma"])
    assert "đã gửi hay sửa 2 lần trong 10 phút" in t["nhan"]
    tam.goi("POST", f"/api/the/{t['ma']}", dong_y=True)  # đồng ý một lần là lượt này làm nốt
    gio.cho(v["ma"], 1, "xong")
    assert not can(tam, "the")


# ---------- gợi ý ----------
def test_goi_y_nhan_thi_chay_khong_thi_khong_neu_lai(tam, nhi, gio):  # noqa: F811
    bo, n = gio.bo_nao(), tam.goi("GET", "/api/toi")["nguoi"]["ma"]
    ma = bang_viec.goi_y(bo, n, "Gọi khách Lan", "noi đã soạn lời gọi", "Lan hẹn hôm nay, thấy ở thư sáng", "Thư", khoa="lan-24")
    assert ma and bang_viec.goi_y(bo, n, "Gọi lại Lan", "noi x", "như trên", "Thư", khoa="LAN-24") == ""
    nhi.goi("POST", f"/api/goi-y/{ma}", ma=404, nhan=True)
    v = tam.goi("POST", f"/api/goi-y/{ma}", nhan=True, loi_giao="noi đã sửa lời giao")["viec"]
    gio.cho(v, 1, "xong")
    assert tra_loi(gio, v) == "đã sửa lời giao"
    tam.goi("POST", f"/api/goi-y/{ma}", ma=409, nhan=False)
    ma = bang_viec.goi_y(bo, n, "Dọn kho", "noi x", "Kho đầy", "Tệp")
    tam.goi("POST", f"/api/goi-y/{ma}", nhan=False)
    assert bang_viec.goi_y(bo, n, "Dọn kho", "noi x", "Kho vẫn đầy", "Tệp") == "" and not bang(tam)["goi_y"]
    tam.goi("POST", f"/api/goi-y/{ma}/lay-lai")
    assert len(bang(tam)["goi_y"]) == 1


def test_nhieu_viec_toi_gio_mot_luc_thi_chay_tung_dot(tam, gio, monkeypatch):  # noqa: F811
    monkeypatch.setattr(theo_lich, "CUNG_LUC", 1)
    a, b = gio.dat("ngu", {"kieu": "lam_ngay"}), gio.dat("noi xong", {"kieu": "lam_ngay"}, ten="Sau")
    gio.cho(a["ma"], 1, "dang")
    time.sleep(0.2)
    assert gio.viec(b["ma"])["gan_nhat"] is None
    tam.goi("POST", f"/api/tin/{next(l.ma for l in luot.dang_chay.values() if l.lan)}/dung")
    gio.cho(b["ma"], 1, "xong")
