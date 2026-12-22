"""Thẻ không ai bấm trong mười phút: còn bấm được trong 24 giờ, bấm là làm đúng việc đó, đúng một lần."""
import json
import time

import pytest

from zero import dong_co, kho, luot

XOA = 'goi Bash {"command": "rm -rf D:/Khac/anh", "description": "xoá thư mục ảnh"}'


def da_lam() -> list[str]:
    tep = kho.goc / "phien-gia" / "da-lam"
    return tep.read_text("utf-8").splitlines() if tep.exists() else []


def bo_nao(k) -> str:
    return k.goi("GET", "/api/toi")["bo_nao"][0]["ma"]


@pytest.fixture
def the_muon(tam, monkeypatch):
    """Hỏi một câu cần thẻ, không bấm, trả về (hội thoại, tin, thẻ) khi lượt đã hết."""
    monkeypatch.setattr(dong_co, "DOI_NGUOI_BAM", 0.05)

    def hoi(cau: str = XOA):
        ht, tin = tam.gui(cau)
        cuoi = tam.nghe(tin)[-1]["tin"]
        return ht, cuoi, tam.goi("GET", f"/api/hoi-thoai/{ht}")["the"][-1]
    return hoi


def test_khong_ai_bam_thi_noi_dang_cho_va_chuong_bao(tam, the_muon):
    ht, tin, the = the_muon()
    assert "CHƯA làm" in tin["chu"] and the["trang_thai"] == "cho_muon"
    b = tam.goi("GET", "/api/bao")
    assert (b["ds"][0]["loai"], b["ds"][0]["hoi_thoai"], b["ds"][0]["tin"], b["ds"][0]["the"], b["ds"][0]["da_doc"]) == ("can_quyet", ht, tin["ma"], the["ma"], False)


def test_bam_muon_thi_chay_dung_mot_lan_ke_ca_khi_hai_noi_cung_bam(tam, the_muon):
    ht, tin, the = the_muon()
    truoc = len(da_lam())
    moi = tam.goi("POST", f"/api/the/{the['ma']}", dong_y=True)["tin_zero"]
    assert "đã bấm rồi" in tam.goi("POST", f"/api/the/{the['ma']}", ma=409, dong_y=True)["loi"]
    sk = tam.nghe(moi["ma"])
    assert "rm -rf D:/Khac/anh" in sk[-1]["tin"]["chu"] and not [s for s in sk if s["kieu"] == "the"]
    assert da_lam()[truoc:] == ["Bash"]
    c = tam.goi("GET", f"/api/hoi-thoai/{ht}")
    assert [t["ma"] for t in c["tin"]][1:] == [tin["ma"], moi["ma"]] and c["the"][0]["trang_thai"] == "dong_y"
    assert next(b for b in tam.goi("GET", "/api/bao")["ds"] if b["the"] == the["ma"])["da_doc"]
    assert tam.nghe(tam.gui(XOA, ht)[1], bam=False)[-1]["tin"]["buoc"][0]["trang_thai"] == "tu_choi"  # lần sau vẫn phải hỏi


def test_bam_muon_o_cong_cu_ung_dung_thi_dung_tham_so_da_duyet(tam, the_muon):
    dai = "x" * 7000  # thẻ chỉ hiện 6000 chữ đầu, lúc chạy phải đủ
    _, _, the = the_muon('goi mcp__pos__xoa_don ' + json.dumps({"don": "D05", "ghi": dai}))
    assert "còn 1000 chữ" in the["tham_so"]["ghi"]
    tin = tam.nghe(tam.goi("POST", f"/api/the/{the['ma']}", dong_y=True)["tin_zero"]["ma"])[-1]["tin"]
    assert json.dumps({"don": "D05", "ghi": dai}) in tin["chu"] and "lệch" not in tin["chu"]


def test_bam_khong_muon_thi_khong_lam_va_cau_sau_zero_biet(tam, the_muon):
    ht, _, the = the_muon()
    truoc = len(da_lam())
    assert tam.goi("POST", f"/api/the/{the['ma']}", dong_y=False) == {}
    c = tam.goi("GET", f"/api/hoi-thoai/{ht}")
    assert c["the"][0]["trang_thai"] == "khong" and len(c["tin"]) == 2 and da_lam()[truoc:] == []
    tam.hoi("thôi vậy", ht)
    assert "đã bấm Không cho thẻ" in tam.hoi("nhac lai", ht)["chu"]


def test_mo_lai_zero_roi_moi_bam_van_chay(tam):
    ht, tin = tam.gui(XOA)
    while not luot._the_cho:
        time.sleep(0.01)
    the, bo, truoc = next(iter(luot._the_cho)), bo_nao(tam), len(da_lam())
    luot.dang_chay[tin].ly_do_dung = ("loi", "Zero bị tắt.")  # như lúc tắt Zero
    tam.goi("POST", f"/api/tin/{tin}/dung")
    luot.don_sau_khi_tat()
    assert tam.goi("GET", f"/api/hoi-thoai/{ht}")["the"][0]["trang_thai"] == "cho_muon"
    assert kho.mot(bo, "SELECT loai FROM bao WHERE the=?", the)["loai"] == "can_quyet"
    tam.nghe(tam.goi("POST", f"/api/the/{the}", dong_y=True)["tin_zero"]["ma"])
    assert da_lam()[truoc:] == ["Bash"]


def test_luot_noi_tiep_hong_thi_thu_lai_khong_phai_bam_lan_nua_va_khong_chay_hai_lan(tam, the_muon):
    truoc = len(da_lam())
    _, _, the = the_muon('goi mcp__pos__xoa_don {"don": "hỏng lúc nối tiếp"}')
    tin = tam.nghe(tam.goi("POST", f"/api/the/{the['ma']}", dong_y=True)["tin_zero"]["ma"])[-1]["tin"]
    assert tin["trang_thai"] == "loi" and da_lam()[truoc:] == []
    tin = tam.nghe(tam.goi("POST", f"/api/tin/{tin['ma']}/thu-lai")["tin_zero"]["ma"])[-1]["tin"]
    assert tin["trang_thai"] == "xong" and da_lam()[truoc:] == ["mcp__pos__xoa_don"]


def test_qua_24_gio_thi_het_han(tam, the_muon):
    ht, _, the = the_muon()
    kho.sua(bo_nao(tam), "the", the["ma"], luc="2020-01-01T00:00:00+07:00")
    assert tam.goi("GET", f"/api/hoi-thoai/{ht}")["the"][0]["trang_thai"] == "het_han"
    assert "hết hạn" in tam.goi("POST", f"/api/the/{the['ma']}", ma=409, dong_y=True)["loi"]


def test_xin_phep_bam_muon_thi_zero_lam_dung_noi_dung_da_duyet(tam, the_muon):
    _, _, the = the_muon('zero xin_phep {"viec": "Gửi email cho Lan", "noi_dung": "Chào Lan"}')
    tin = tam.nghe(tam.goi("POST", f"/api/the/{the['ma']}", dong_y=True)["tin_zero"]["ma"])[-1]["tin"]
    assert tin["trang_thai"] == "xong" and "Chào Lan" in tin["chu"]


def test_nguoi_khac_khong_bam_duoc(tam, nhi, the_muon):
    nhi.goi("POST", f"/api/the/{the_muon()[2]['ma']}", ma=404, dong_y=True)
