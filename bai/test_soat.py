"""Zero tự soát trước khi giao: người dùng thấy một câu trả lời duy nhất, đúng với việc đã làm."""
import json
import time

import pytest

from zero import hoi_thoai, kho, khoa, luot, soat

GUI_THU = 'goi mcp__thu__send_email {"to": "lan@vidu.vn"}'


def da_lam() -> list[str]:
    tep = kho.goc / "phien-gia" / "da-lam"
    return tep.read_text("utf-8").splitlines() if tep.exists() else []


def test_cau_sach_khong_ghi_gi_thi_giao_ngay_khong_goi_them_model(tam):
    sk = tam.nghe(tam.gui("7% của 3.250.000?")[1])
    tin = sk[-1]["tin"]
    assert "kiem" not in [s["kieu"] for s in sk]
    assert (tin["kiem"]["ket_qua"], tin["kiem"]["model"], tin["kiem"]["dieu"]) == ("dat", None, [])


def test_luot_da_gui_thi_model_khac_soat_va_khong_gui_lai(tam):
    truoc = len(da_lam())
    sk = tam.nghe(tam.gui(GUI_THU)[1], bam=True)
    assert [s["trang_thai"] for s in sk if s["kieu"] == "kiem"] == ["dang"]
    assert (sk[-1]["tin"]["kiem"]["ket_qua"], sk[-1]["tin"]["kiem"]["model"]) == ("dat", "sonnet")
    assert da_lam()[truoc:] == ["mcp__thu__send_email"]


def test_noi_da_gui_ma_chua_gui_thi_viet_lai_mot_lan_va_noi_that(tam):
    truoc = len(da_lam())
    ht, ma = tam.gui("noi Đã gửi thư cho Lan.")
    sk = tam.nghe(ma)
    tin = sk[-1]["tin"]
    assert [s["trang_thai"] for s in sk if s["kieu"] == "kiem"] == ["dang", "viet_lai", "viet_lai"]
    assert [s["chu"] for s in sk if s["kieu"] == "kiem"] == ["Đang đối chiếu việc đã nói với các bước đã chạy", "Đang sửa lại chỗ gạch chân", "Đang soát lại bản vừa sửa"]
    assert "".join(s["them"] for s in sk if s["kieu"] == "chu") == "Đã gửi thư cho Lan."  # bản viết lại không chạy chữ chen vào bản đang đọc
    assert tin["chu"] == "CHƯA gửi được thư cho Lan." and tin["trang_thai"] == "xong"
    assert tin["kiem"]["ket_qua"] == "da_sua" and tin["kiem"]["truoc"] == "Đã gửi thư cho Lan."
    assert [d["loai"] for d in tin["kiem"]["dieu"]] == ["noi_xong", "model"]
    assert da_lam()[truoc:] == []  # lượt viết lại không có công cụ nào để làm thêm việc
    assert tam.goi("GET", f"/api/hoi-thoai/{ht}")["tin"][-1] == tin


def test_chi_mot_cho_sai_thi_chi_cho_do_doi_ca_bai_khong_bi_thay(tam):
    bai = "Đoạn mở đầu, sửa một chỗ.\n\nĐã gửi thư cho Lan.\n\nĐoạn cuối giữ nguyên từng chữ."
    ht, ma = tam.gui("khoi " + json.dumps(bai, ensure_ascii=False))
    sk = tam.nghe(ma)
    tin, dung = sk[-1]["tin"], bai.replace("Đã gửi thư cho Lan.", "Chưa gửi thư cho Lan.")
    assert tin["chu"] == dung and tin["kiem"]["truoc"] == bai
    assert tin["kiem"]["sua"] == [{"cu": "Đã gửi thư cho Lan.", "moi": "Chưa gửi thư cho Lan."}]
    assert [s["chu"] for s in sk if s["kieu"] == "chu_sua"] == [dung]  # màn đổi ngay lúc sửa xong, không đợi soát lần hai
    assert [(s["chu"], s.get("ngo")) for s in sk if s["kieu"] == "kiem"][1] == ("Đang sửa lại chỗ gạch chân", ["Đã gửi thư cho Lan."])  # chỉ đúng câu đang bị ngờ


@pytest.mark.parametrize("ra, moi, so", [
    ("<sua><cu>lãi  5 đồng</cu><moi>lãi 6 đồng</moi></sua><sua><cu>không có đoạn này</cu><moi>x</moi></sua>", "Bán 10,\nlãi 6 đồng.", 1),  # chép lệch dấu cách vẫn tìm ra, khối không khớp thì bỏ qua
    ("<sua><cu>không có đoạn này</cu><moi>x</moi></sua>", "", 0),  # không sửa được chỗ nào thì giữ câu cũ, không in dấu máy ra cho người đọc
    ("<sua><cu>Bán 10", "", 0),
    ("Viết lại trọn câu.", "Viết lại trọn câu.", 0),
    ("Bán 10,\nlãi 6 đồng.", "Bán 10,\nlãi 6 đồng.", 1),  # chép lại cả câu mà chỉ khác một dòng: vẫn kể là sửa một chỗ
])
def test_dat_cho_sua_vao_dung_cau(ra, moi, so):
    chu, sua = soat.va("Bán 10,\nlãi 5 đồng.", ra)
    assert (chu, len(sua)) == (moi, so)


def test_xoa_tep_roi_noi_co_nut_lay_lai_thi_cau_do_con_nguyen(tam):
    """Người soát không có bằng chứng ngược lại thì không được đụng vào chữ của bài."""
    (kho.thu_muc_tep(tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]) / "nháp.txt").write_text("x", "utf-8")
    cau = 'goi Bash {"command": "rm nháp.txt # nút Lấy lại"}'
    sk = tam.nghe(tam.gui(cau)[1])
    tin, vao = sk[-1]["tin"], (kho.goc / "phien-gia" / "vao-soat").read_text("utf-8")
    assert "nút Lấy lại" in tin["chu"] and tin["kiem"]["ket_qua"] == "dat" and "viet_lai" not in [s.get("trang_thai") for s in sk]
    assert "có nút Lấy lại ngay dưới câu trả lời" in vao.split("# Trang Zero\n")[1]  # đúng điều người viết được dặn


def test_lam_tiep_sau_khi_bam_dong_y_thi_nguoi_soat_thay_ca_cau_truoc_va_the(tam):
    bo, ht = tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"], tam.goi("POST", "/api/hoi-thoai")["ma"]
    hoi = hoi_thoai.them_tin(bo, ht, "nguoi", "Làm bảng giá Tết")
    cu = hoi_thoai.them_tin(bo, ht, "zero", "Bảng 4 món đã soạn xong.", tra_loi_cho=hoi["ma"])
    kho.sua(bo, "tin", cu["ma"], trang_thai="xong")
    nd = {"to": "lan@vidu.vn", "body": "bảng bốn món"}
    kho.them(bo, "the", ma="thetet", tin=cu["ma"], hoi_thoai=ht, nhan="Gửi bảng giá Tết", cong_cu="mcp__thu__send_email", tham_so=json.dumps(nd, ensure_ascii=False), trang_thai="cho_muon", luc=kho.bay_gio(), du=khoa.ma_hoa(nd))
    (kho.goc / "phien-gia" / "vao-soat").unlink(missing_ok=True)
    tam.nghe(tam.goi("POST", "/api/the/thetet", dong_y=True)["tin_zero"]["ma"])
    vao = (kho.goc / "phien-gia" / "vao-soat").read_text("utf-8")
    assert "Bảng 4 món đã soạn xong." in vao.split("# Bài học")[0]
    assert 'Thẻ "Gửi bảng giá Tết", người dùng đã bấm Đồng ý' in vao and "bảng bốn món" in vao.split("# Trang Zero")[1].split("# Câu của")[0]


def test_cau_ke_khong_doi_luot_soat_cua_cau_truoc(tam):
    ht, mot = tam.gui("noi Đã gửi thư, soát lâu.")
    while not any(s["kieu"] == "kiem" for s in luot.dang_chay[mot].su_kien):
        time.sleep(0.02)
    hai = tam.hoi("nhac lai", ht)
    assert hai["trang_thai"] == "xong" and mot in luot.dang_chay  # câu một còn đang soát mà câu hai đã trả lời xong
    assert "soát lâu" in hai["chu"]  # vẫn đúng một cuộc: câu hai biết chuyện câu một
    tam.goi("POST", f"/api/tin/{mot}/dung")


def test_cau_truoc_duoc_sua_luc_soat_thi_cau_ke_biet_ban_da_sua(tam):
    ht, ma = tam.gui("khoi " + json.dumps("Mở đầu, sửa một chỗ.\n\nĐã gửi thư cho Lan.", ensure_ascii=False))
    tam.nghe(ma)
    nghe_ke = tam.hoi("Rồi sao nữa?\nvao", ht)["chu"]
    assert "<ban_dang_thay>\nMở đầu, sửa một chỗ.\n\nChưa gửi thư cho Lan.\n</ban_dang_thay>" in nghe_ke and "Đã gửi thư" not in nghe_ke
    assert "ban_dang_thay" not in tam.hoi("Còn gì không?\nvao", ht)["chu"]  # kể một lần là đủ, phiên đã nhớ


def test_viet_lai_van_sai_thi_giao_kem_loi_noi_that(tam):
    kiem = tam.hoi("noi Đã gửi thư cho Lan, tin bướng.")["kiem"]
    assert kiem["ket_qua"] == "con_nghi" and kiem["dieu"][-1] == {"loai": "model", "chi_tiet": "Chưa có bước gửi nào chạy."}


def test_soat_hong_hay_qua_lau_thi_cau_tra_loi_van_duoc_giao(tam, monkeypatch):
    hong = tam.hoi("noi Đã gửi thư, soát hỏng.")
    monkeypatch.setattr("zero.soat.CHO_CHAM", 0.5)
    lau = tam.hoi("noi Đã gửi thư, soát lâu.")
    for tin in (hong, lau):
        assert tin["trang_thai"] == "xong" and "Đã gửi thư" in tin["chu"] and tin["kiem"]["ket_qua"] == "bo_qua"


def test_bam_dung_luc_dang_soat_thi_giao_luon_ban_da_co_va_mo_lai_van_thay(tam):
    ht, ma = tam.gui("noi Đã gửi thư, soát lâu.")
    while not any(s["kieu"] == "kiem" for s in luot.dang_chay[ma].su_kien):
        time.sleep(0.02)
    bo = tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]
    assert kho.mot(bo, "SELECT chu FROM tin WHERE ma=?", ma)["chu"] == "Đã gửi thư, soát lâu."  # máy tắt ngang lúc này cũng không mất
    tam.goi("POST", f"/api/tin/{ma}/dung")
    tin = tam.nghe(ma)[-1]["tin"]
    assert (tin["trang_thai"], tin["chu"], tin["kiem"]["ket_qua"]) == ("xong", "Đã gửi thư, soát lâu.", "bo_qua")
    assert tin["kiem"]["dung"]  # để trang ghi là người bấm dừng, không phải bài chưa kiểm xong
    assert tam.goi("GET", f"/api/hoi-thoai/{ht}")["tin"][-1]["chu"] == "Đã gửi thư, soát lâu."


def test_tat_zero_luc_dang_soat_thi_mo_lai_van_co_cau_tra_loi(tam):
    bo = tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]
    ht = tam.goi("POST", "/api/hoi-thoai")["ma"]
    kho.them(bo, "tin", ma="soatdo", hoi_thoai=ht, vai="zero", chu="đủ câu", trang_thai="dang", kiem='{"ket_qua": "bo_qua"}', luc=kho.bay_gio())
    luot.don_sau_khi_tat()
    assert tam.goi("GET", f"/api/hoi-thoai/{ht}")["tin"][-1]["trang_thai"] == "xong"
