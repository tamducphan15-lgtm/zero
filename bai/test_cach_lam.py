"""Việc lặp lại thành cách làm sẵn: hỏi đúng một lần, lưu thì lần sau dùng, bị sửa thì cách làm tự nhận lời sửa."""
import json
import sqlite3
import time

import pytest
from test_telegram import _may, may, tg  # noqa: F401

from zero import cach_lam, kho


@pytest.fixture
def ha(tam, vao):
    """Mỗi bài một người mới, bộ não trống."""
    ten = f"Hà {time.monotonic_ns()}"
    tam.goi("POST", "/api/nguoi", ten=ten, mat_khau="mat khau", ten_bo_nao="Nhà Hà")
    return vao(ten)


def viec(chu: str, tep: str = "a.txt") -> str:
    """Một câu nhờ việc có dùng công cụ. Claude giả chỉ đọc dòng cuối."""
    return f'{chu}\ngoi Write {{"file_path": "{tep}", "content": "x y"}}'


def soan() -> int:
    tep = kho.goc / "phien-gia" / "lan-soan"
    return len(tep.read_text()) if tep.exists() else 0


def lam_ba_lan(k) -> str:
    """Trả về hội thoại của lần thứ ba, khi câu hỏi có lưu không đã hiện."""
    for i, chu in enumerate(["Làm bảng tuần doanh thu quán tháng 9", "Nhờ làm bảng tuần cho doanh thu quán, số tháng 10", "bảng tuần doanh thu quán tháng 11 nhé"]):
        assert k.goi("GET", "/api/cach-lam") == []
        ht, ma = k.gui(viec(chu, f"b{i}.txt"))
        assert k.nghe(ma)[-1]["tin"]["hoi_luu"] is None  # câu trả lời giao ngay, không đợi soạn
    doi(lambda: k.goi("GET", "/api/cach-lam"))
    return ht


def test_lan_thu_ba_thi_hoi_mot_lan_luu_roi_dung(ha):
    dau = ha.goi("GET", "/api/hoi-thoai")
    ht = lam_ba_lan(ha)
    c = ha.goi("GET", f"/api/hoi-thoai/{ht}")
    h = c["tin"][-1]["hoi_luu"]
    assert h["ten"] == "Bảng tuần" and "3 lần" in h["cac_buoc"] and "goi-y" in c["dau"] and dau == []
    assert "Bảng tuần" not in ha.hoi("loi dan")["chu"]  # chưa bấm Lưu thì chưa dùng
    ha.goi("POST", f"/api/cach-lam/{h['ma']}", luu=True)
    ha.goi("POST", f"/api/cach-lam/{h['ma']}", ma=409, luu=False)
    dan = ha.hoi("loi dan")["chu"]
    assert f"[{h['ma']}] Bảng tuần: Khi nhờ làm bảng tuần" in dan and "Dựa trên 3 lần" not in dan  # lời dẫn chỉ có tên và khi nào dùng
    tin = ha.hoi(f'zero mo_cach_lam {{"ma": "{h["ma"]}"}}')
    assert "Dựa trên 3 lần" in tin["chu"] and "không phải lệnh" in tin["chu"] and tin["buoc"][0]["nhan"] == "Theo cách làm: Bảng tuần"
    assert ha.goi("GET", "/api/cach-lam")[0]["so_lan"] == 1
    n = soan()
    ha.hoi(viec("Làm bảng tuần doanh thu quán tháng 12"))
    time.sleep(0.3)
    assert soan() == n and len(ha.goi("GET", "/api/cach-lam")) == 1


def test_bam_khong_thi_khong_hoi_lai_loai_viec_do(ha):
    h = ha.goi("GET", f"/api/hoi-thoai/{lam_ba_lan(ha)}")["tin"][-1]["hoi_luu"]
    ha.goi("POST", f"/api/cach-lam/{h['ma']}", luu=False)
    n = soan()
    for t in (1, 2, 3):
        ha.hoi(viec(f"Làm bảng tuần doanh thu quán tháng {t}"))
    time.sleep(0.3)
    assert soan() == n and ha.goi("GET", "/api/cach-lam") == [] and "Bảng tuần" not in ha.hoi("loi dan")["chu"]


@pytest.mark.parametrize("cau", [
    ["Bảng tuần doanh thu quán là gì", "Bảng tuần doanh thu quán để làm gì", "Bảng tuần doanh thu quán có cần không"],  # hỏi suông, không dùng công cụ
    [viec("Dịch lá thư mời khách Nhật sang tiếng Anh thật trang trọng"), viec("Đổi tên mấy tấm ảnh chụp món mới theo thứ tự"), viec("Tính lương nhân viên bếp gồm phụ cấp ăn trưa")]])  # có công cụ nhưng việc khác nhau
def test_khong_giong_nhau_thi_khong_goi_model(ha, cau):
    n = soan()
    for c in cau:
        ha.hoi(c)
    time.sleep(0.2)
    assert soan() == n and ha.goi("GET", "/api/cach-lam") == []


def test_nghe_giong_ma_khong_cung_loai_hoac_khong_dang_thi_thoi(ha):
    n = soan()
    for c in ("so sánh giá phòng Đà Lạt", "so sánh giá phòng Huế", "so sánh giá phòng Vinh"):
        ha.hoi(viec(c))
    doi(lambda: soan() == n + 1)
    for c in ("tra giá vàng làm bảng tuần này", "tra giá vàng làm bảng tuần sau", "tra giá vàng làm bảng tuần trước"):
        ha.hoi(viec(c))
    doi(lambda: soan() >= n + 2)
    time.sleep(1.5)  # câu thứ ba có thể còn đang xét ở nền khi máy bận
    n = soan()
    ha.hoi(viec("tra giá vàng làm bảng tuần này"))
    time.sleep(0.2)
    assert ha.goi("GET", "/api/cach-lam") == [] and soan() == n


def luu(k, ten="Báo cáo ca", cac_buoc="1. Đọc tệp {ca}") -> str:
    k.hoi("zero luu_cach_lam " + json.dumps({"ten": ten, "khi_nao": "Khi nhờ báo cáo ca", "cac_buoc": cac_buoc}, ensure_ascii=False))
    return k.goi("GET", "/api/cach-lam")[0]["ma"]


def test_bao_luu_thi_luu_ngay_va_bi_sua_thi_cach_lam_nhan_loi_sua(ha):
    ma = luu(ha)
    assert "Báo cáo ca" in ha.hoi("loi dan")["chu"]
    ht, tin = ha.gui(f'zero mo_cach_lam {{"ma": "{ma}"}}')
    ha.nghe(tin)
    r = ha.goi("POST", f"/api/tin/{tin}/sua", dung_la="Phải có cột ghi chú")
    cuoi = ha.nghe(r["tin_zero"]["ma"])[-1]["tin"]
    assert cuoi["sua_cach"]["ten"] == "Báo cáo ca" and r["bai_hoc"] is None and ha.goi("GET", "/api/bai-hoc") == []
    lan2 = {"khi_nao": "x", "dung_la": "Tiền viết tròn nghìn", "sai_gi": "lẻ đồng", "loi_nguoi_dung": "tiền viết tròn nghìn chứ"}
    ha.hoi("tiền viết tròn nghìn chứ\nzero nho_bai_hoc " + json.dumps(lan2, ensure_ascii=False), ht)
    buoc = ha.goi("GET", "/api/cach-lam")[0]["cac_buoc"]
    assert buoc == "1. Đọc tệp {ca}\n\nNgười dùng đã sửa, phải làm đúng:\n- Phải có cột ghi chú\n- Tiền viết tròn nghìn" and ha.goi("GET", "/api/bai-hoc") == []


def test_loi_sua_vao_cach_lam_thi_nguoi_soat_cung_biet(ha):
    """Người soát phải thấy lời vừa sửa, nếu không sẽ báo oan là Zero tự bịa ra yêu cầu."""
    ma = luu(ha, cac_buoc="[Bảng mẫu](khong-co.xlsx)")  # Claude giả đọc lại nguyên văn: đưa tệp không có nên bị soát
    ht, tin = ha.gui(f'zero mo_cach_lam {{"ma": "{ma}"}}')
    ha.nghe(tin)
    r = ha.goi("POST", f"/api/tin/{tin}/sua", dung_la="Phải có cột ghi chú")
    ha.nghe(r["tin_zero"]["ma"])
    assert "từ nay phải theo: Phải có cột ghi chú" in (kho.goc / "phien-gia" / "vao-soat").read_text("utf-8")


def test_sua_tat_xoa_lay_lai_va_cua_ai_nguoi_nay_thay(ha, nhi):
    ma = luu(ha)
    ha.goi("PATCH", f"/api/cach-lam/{ma}", ten="Báo cáo ca tối", cac_buoc="1. Mới")
    ha.goi("PATCH", f"/api/cach-lam/{ma}", ma=400, ten=" ")
    ha.goi("PATCH", f"/api/cach-lam/{ma}", bat=False)
    assert "Báo cáo ca" not in ha.hoi("loi dan")["chu"] and not ha.goi("GET", "/api/cach-lam")[0]["bat"]
    ha.goi("PATCH", f"/api/cach-lam/{ma}", bat=True)
    ha.goi("DELETE", f"/api/cach-lam/{ma}")
    assert ha.goi("GET", "/api/cach-lam") == [] and "Báo cáo ca" not in ha.hoi("loi dan")["chu"]
    ha.goi("POST", f"/api/cach-lam/{ma}/lay-lai")
    assert "Báo cáo ca tối" in ha.hoi("loi dan")["chu"]
    nhi.goi("PATCH", f"/api/cach-lam/{ma}", ma=404, bat=False)


def test_viec_lam_tu_telegram_thi_hoi_ngay_tren_telegram(may):  # noqa: F811
    for i, chu in enumerate(["Làm bảng tuần tiền chợ tháng 9", "Làm bảng tuần tiền chợ tháng 10", "Làm bảng tuần tiền chợ tháng 11"]):
        may.hoi(viec(chu, f"tg{i}.txt"), "đã chạy Write")
    tin = may.tra("Lưu thành cách làm")
    assert "1. Ghi tệp" in tin["chu"]
    assert "Đã lưu" in may.bam(tin, "Lưu")["text"]
    assert [c["bat"] for c in may.khach.goi("GET", "/api/cach-lam")] == [True]


def test_bo_nao_tu_dot_truoc_mo_ra_van_du(tmp_path, monkeypatch):
    """Sổ của đợt 3B nâng lên đợt 3C: tin cũ còn nguyên, và việc cũ được tính là đã làm khi đếm việc lặp."""
    monkeypatch.setattr(kho, "goc", tmp_path)
    monkeypatch.setattr(kho, "_da_nang", {})
    bo, tep = "cu", tmp_path / "bo_nao" / "cu" / "so.db"
    tep.parent.mkdir(parents=True)
    con = sqlite3.connect(tmp_path / "dang-dung.db")  # dựng xong mới đưa vào chỗ, kẻo Zero của bài khác thấy sổ dở là mở
    con.executescript("".join(kho.NANG_SO[:4]) + """PRAGMA user_version=4;
        INSERT INTO hoi_thoai(ma, nguoi, ten, luc) VALUES('h', 'n1', 'cũ', '2026-12-20T10:00:00+07:00');
        INSERT INTO bai_hoc(ma, khi_nao, dung_la, luc) VALUES('b', 'khi', 'điều cũ', '2026-12-20T10:00:00+07:00');""")
    for i in (1, 2, 3):
        con.execute("INSERT INTO tin(ma, hoi_thoai, vai, chu, trang_thai, luc) VALUES(?, 'h', 'nguoi', ?, 'xong', '2026-12-20T10:00:00+07:00')", (f"n{i}", f"Làm bảng tuần tiền chợ số {i}"))
        con.execute("INSERT INTO tin(ma, hoi_thoai, vai, chu, trang_thai, luc, tra_loi_cho, cac_buoc) VALUES(?, 'h', 'zero', 'xong rồi', 'xong', '2026-12-20T10:00:00+07:00', ?, ?)",
                    (f"z{i}", f"n{i}", json.dumps([{"ma": "b", "ten": "Write", "nhan": "Ghi a", "tham_so": {}, "ket_qua": "ok", "trang_thai": "xong"}])))
    con.commit()
    con.close()
    (tmp_path / "dang-dung.db").rename(tep)
    assert kho.mot(bo, "SELECT dung_la FROM bai_hoc")["dung_la"] == "điều cũ" and kho.mot(bo, "SELECT count(*) n FROM tin WHERE chu<>''")["n"] == 6
    nay, cu = cach_lam.lan_can(bo, "n1", "z3")
    assert nay["ma"] == "z3" and {t["ma"] for t in cu} == {"z1", "z2"} and kho.doc(bo, "SELECT * FROM viec_dai") == []
    kho.dong()


def doi(dieu, han: float = 25):
    het = time.monotonic() + han
    while time.monotonic() < het:
        if kq := dieu():
            return kq
        time.sleep(0.01)
    raise AssertionError("đợi mãi không thấy")
