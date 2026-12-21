"""T1.33: không mã nội bộ nào lọt ra chữ hiện cho người dùng (câu 160)."""

import pytest

from dung.phu import bai


@pytest.fixture(scope="module")
def ma_tinh_nang(chu_hien, kho):
    return chu_hien.doc_ma_tinh_nang(kho / "goc")


@bai("T1.33", lat="1.12", ma=[], cau=[160], nguyen_ly=[])
def test_T1_33_khong_ma_noi_bo_nao_lot_ra_chu_hien_cho_nguoi_dung(chu_hien, kho, ma_tinh_nang):
    gom = chu_hien.gom_chu(kho)
    chu = {c for _, c in gom}
    # bộ gom có thấy đủ bốn loại nguồn: trang, mảnh, câu trong code, trang dựng trong code
    assert "Anh đang vào qua cổng tại máy." in chu
    assert "Zero chưa mở cho anh chị ở cửa này." in chu
    assert "Nhập mã xác thực hai lớp để vào." in chu
    assert any(t == "web/trang/dang-nhap/index.html" for t, _ in gom)  # lát 1.13 thay trang tối thiểu của lát 1.11
    assert any(t == "may_chu/khung/duong.py" and "Zero" in c for t, c in gom)
    assert len(ma_tinh_nang) > 1000
    assert chu_hien.quet_chu(kho, ma_tinh_nang) == []


@bai("T1.33", lat="1.12", ma=[], cau=[160], nguyen_ly=[])
@pytest.mark.parametrize("chu, ma", [
    ("Bài T1.28 chưa xanh.", "T1.28"),
    ("Chưa qua bài K16.22.", "K16.22"),
    ("Việc này bị chặn theo P8.", "P8"),
    ("Xem mục C11.1 để biết thêm.", "C11.1"),
    ("Tính năng 30.14 chưa bật.", "30.14"),
    ("Tính năng 1.1 chưa bật.", "1.1"),
    ("Lỗi ở mo_phien, thử lại sau.", "mo_phien"),
    ("Không ghi được vào bảng phien_dang_nhap.", "phien_dang_nhap"),
    ("Trạng thái: can_hai_lop", "can_hai_lop"),
    ("Hàm kiem() trả lỗi.", "kiem()"),
    ("Agent Harness đã dừng lượt này.", "Harness"),
    ("Lớp harness từ chối.", "harness"),
])
def test_T1_33_bat_duoc_tung_loai_ma_noi_bo(chu_hien, ma_tinh_nang, chu, ma):
    assert ma in chu_hien.ma_noi_bo(chu, ma_tinh_nang)


@bai("T1.33", lat="1.12", ma=[], cau=[160], nguyen_ly=[])
@pytest.mark.parametrize("chu", [
    "Sai 5 lần trong 15 phút thì bị khoá 15 phút.",
    "Mở http://127.0.0.1:7801/dang-nhap rồi gõ mã 6 số.",
    "Chạy lệnh: uv run dung\\chay.py cuu-mat-khau \"Tên đăng nhập\"",
    "Doanh thu tháng này 12,5 triệu đồng, tăng 3,2% so với tháng trước.",
    "Zero bản 0.1.42 đang chạy.",
    "Mảnh cong đang lỗi, phần còn lại của trang vẫn chạy.",
    "Phiên hết sau 24 giờ; nghỉ quá 4 giờ là hết.",
])
def test_T1_33_cau_thuong_khong_bi_bat_nham(chu_hien, ma_tinh_nang, chu):
    assert chu_hien.ma_noi_bo(chu, ma_tinh_nang) == []


@bai("T1.33", lat="1.12", ma=[], cau=[160], nguyen_ly=[])
def test_T1_33_chi_trang_cho_nguoi_lam_phan_mem_duoc_mien(chu_hien, tmp_path, ma_tinh_nang):
    (tmp_path / "web" / "manh" / "viec").mkdir(parents=True)
    (tmp_path / "may_chu" / "duong" / "viec").mkdir(parents=True)
    (tmp_path / "loi").mkdir()
    (tmp_path / "web" / "trang.html").write_text(
        '<html><body><h1>Việc</h1><p title="Bài T1.9 đỏ">Xong</p>'
        "<script>const a = 'trang_thai'; o.textContent = `Lỗi ở mo_phien, mã ${ma}`;</script></body></html>",
        encoding="utf-8")
    (tmp_path / "web" / "manh" / "viec" / "the.js").write_text(
        "export default (o) => { o.textContent = 'Việc bị chặn theo P8'; };\n", encoding="utf-8")
    (tmp_path / "may_chu" / "duong" / "viec" / "duong.py").write_text(
        '"""Lời chú có ai_duoc_vao và <thẻ> thì không tính."""\n'
        'CAU_LOI = ("Không ghi được vào bảng "\n           "viec_dang_cho.")\n'
        'TRANG = "<p>Tính năng 30.14 chưa bật.</p>"\n', encoding="utf-8")
    (tmp_path / "loi" / "a.py").write_text('CAU_X: str = f"Agent Harness dừng sau {3} lần."\nKHAC = "ten_bang"\n',
                                           encoding="utf-8")
    loi = chu_hien.quet_chu(tmp_path, ma_tinh_nang)
    assert len(loi) == 6, loi
    for ten, ma in (("web/trang.html", "T1.9"), ("web/trang.html", "mo_phien"), ("web/manh/viec/the.js", "P8"),
                    ("may_chu/duong/viec/duong.py", "viec_dang_cho"), ("may_chu/duong/viec/duong.py", "30.14"),
                    ("loi/a.py", "Harness")):
        assert any(d.startswith(ten + ":") and ma in d for d in loi), (ten, ma)
    # trang chi tiết cho người làm phần mềm: khai ở năm dòng đầu thì được miễn; khai muộn hơn thì không
    trang = tmp_path / "web" / "trang.html"
    goc = trang.read_text(encoding="utf-8")
    trang.write_text("<!-- cho_ky_thuat: trang chi tiết cho người làm phần mềm -->\n" + goc, encoding="utf-8")
    assert not any(d.startswith("web/trang.html") for d in chu_hien.quet_chu(tmp_path, ma_tinh_nang))
    trang.write_text(goc + "\n" * 6 + "<!-- cho_ky_thuat -->\n", encoding="utf-8")
    assert any(d.startswith("web/trang.html") for d in chu_hien.quet_chu(tmp_path, ma_tinh_nang))
