"""Bốn chỗ sót của lát 1.14, sửa ở lát 1.15 (phiếu 1.15, khối đổi ngày 21/12). Bài mang mã T1.29 và T1.34 nên nhãn lát
vẫn là 1.14: bảng phủ gắn hai mã bài đó vào lát 1.14.

(a) Người được mời mở đường dẫn thì thấy đúng là lời mời vào Zero, không phải câu của mã cấp lại mật khẩu.
(b) Mọi trang đọc tên cấp từ MỘT bảng, bảng đó có đủ cấp của hợp đồng; không còn chữ `chi_hoi` trần trên trang.
(c) Trang Người và cấp nói rõ: quyền bật tắt thêm hôm nay mới được ghi vào sổ, có hiệu lực khi phần quyền hạn làm xong.
(d) Người nghỉ tới hạn: thư mục `rieng\\<người>\\` bị xoá THẬT bằng hàm xoá của tầng kho, không phải hàm của bài."""

import re
from pathlib import Path

import pytest

from dung.phu import bai
from loi.hop_dong.chung import CAP, NGAY, TuChoi
from loi.kho import rieng as kho_rieng
from may_chu.duong.nguoi.don import don_nguoi_nghi_toi_han

from kiem_thu.p01.nguoi.conftest import noi_thu_muc

from .conftest import MK_HAI, T0, Khach, bat_cong_tac, chu_tai_may, dau, gieo, so_dong_vet

KHO = Path(__file__).resolve().parents[3]
WEB = KHO / "web" / "trang"


def _doc(ten: str) -> str:
    return (WEB / ten).read_text(encoding="utf-8")


@pytest.mark.cham  # dựng cả máy chủ có đăng nhập: chạy ở tầng lat
@bai("T1.29", lat="1.14", ma=[], cau=[5, 50], nguyen_ly=["C6.7"])
def test_loi_moi_co_duong_dan_rieng_va_nguoi_duoc_moi_thay_dung_la_loi_moi(tk):
    nha = chu_tai_may(tk)
    bat_cong_tac(nha)
    bo_nao = nha.goi("GET", "/tai-khoan/toi").json()["bo_nao"]
    tl = nha.goi("POST", "/nguoi/moi", json={"ten": "Chị Nhi", "bo_nao": bo_nao, "cap": "thanh_vien"})
    assert tl.status_code == 200, tl.text
    duong_dan = tl.json()["duong_dan"]
    assert re.fullmatch(r"/dang-nhap#loi-moi=[A-Za-z0-9_-]{20,}", duong_dan), "lời mời có dấu riêng, mã nằm sau dấu thăng"
    # mã cấp lại mật khẩu ở trang tài khoản vẫn mang dấu cũ: hai việc, hai lời
    chu = nha.goi("GET", "/tai-khoan/toi").json()["nguoi"]
    cap_lai = nha.goi("POST", "/tai-khoan/cap-lai", json={"nguoi": tl.json()["nguoi"]})
    assert chu and cap_lai.status_code == 200 and cap_lai.json()["duong_dan"].startswith("/dang-nhap#cap-lai=")
    # lời mời vẫn là mã dùng một lần: đặt được mật khẩu đúng một lần rồi vào được
    kh, ma_moi = Khach(tk), duong_dan.split("#loi-moi=")[1]
    lan = [kh.goi("POST", "/tai-khoan/dat-lai", json={"ma": m, "mat_khau_moi": MK_HAI}).status_code
           for m in (cap_lai.json()["ma"], ma_moi, ma_moi)]
    assert lan.count(200) >= 1 and lan[2] != 200, lan
    assert kh.vao("Chị Nhi", MK_HAI).status_code == 200
    # trang đăng nhập (tệp tĩnh ở cả hai cổng) có lời riêng cho người được mời
    for cong in ("ngoai", "tai_may"):
        trang = Khach(tk, cong).goi("GET", "/dang-nhap").text
        assert 'id="dl-loi-moi"' in trang and "mời anh chị dùng Zero" in trang
        ma = Khach(tk, cong).goi("GET", "/trang/dang-nhap/dang-nhap.js")
        assert ma.status_code == 200 and "loi-moi" in ma.text


@bai("T1.29", lat="1.14", ma=[], cau=[5, 13], nguyen_ly=[])
def test_trang_dang_nhap_tach_loi_cho_nguoi_duoc_moi_va_loi_cho_ma_cap_lai():
    trang, ma = _doc("dang-nhap/index.html"), _doc("dang-nhap/dang-nhap.js")
    khoi = trang.split('id="khung-dat-lai"')[1].split("</form>")[0]
    moi = re.search(r'<p[^>]*id="dl-loi-moi"[^>]*>(.*?)</p>', khoi, re.S)
    cap_lai = re.search(r'<p[^>]*id="dl-cap-lai"[^>]*>(.*?)</p>', khoi, re.S)
    assert moi and cap_lai, "hai đoạn lời riêng trong khung đặt mật khẩu"
    assert "mời" in moi.group(1) and "cấp lại" not in moi.group(1) and "24 giờ" in moi.group(1)
    assert "cấp lại mật khẩu" in cap_lai.group(1) and "mời" not in cap_lai.group(1)
    assert "hidden" in moi.group(0).split(">")[0], "lời mời ẩn sẵn, chỉ hiện khi đường dẫn mang dấu lời mời"
    # mã của trang đọc cả hai dấu sau dấu thăng, chọn lời theo dấu, và xoá dấu khỏi thanh địa chỉ
    assert "get('loi-moi')" in ma and "get('cap-lai')" in ma and "history.replaceState" in ma
    assert "Anh chị được mời dùng Zero" in ma and "Đặt mật khẩu mới" in ma
    assert "innerHTML" not in ma


@bai("T1.29", lat="1.14", ma=[], cau=[5, 6], nguyen_ly=[])
def test_moi_trang_doc_ten_cap_tu_mot_bang_du_cap_cua_hop_dong():
    goi = _doc("dang-nhap/goi.js")
    bang = re.search(r"export const CAP = \{([^}]*)\};", goi)
    assert bang, "bảng tên cấp nằm ở goi.js, mọi trang nạp tệp này"
    ten = dict(re.findall(r"(\w+): '([^']+)'", bang.group(1)))
    assert set(ten) == {"chu", *CAP}, "đủ Chủ và mọi cấp của hợp đồng, không có cấp nào không tồn tại"
    assert ten["chi_hoi"] == "Chỉ hỏi" and all(re.search(r"[A-ZĐ]", t[0]) and "_" not in t for t in ten.values())
    # không trang nào giữ bảng tên cấp riêng; trang nào hiện cấp thì nạp bảng chung
    for tep in sorted(WEB.rglob("*.js")):
        chu = tep.read_text(encoding="utf-8")
        if tep.name != "goi.js":
            assert not re.search(r"\bconst CAP\s*=", chu), f"{tep.name} có bảng tên cấp riêng"
        if re.search(r"\bCAP\[", chu) and tep.name != "goi.js":
            dong_nap = re.search(r"import \{([^}]*)\} from '/trang/dang-nhap/goi.js'", chu)
            assert dong_nap and "CAP" in [x.strip() for x in dong_nap.group(1).split(",")], tep.name


@bai("T1.29", lat="1.14", ma=[], cau=[6], nguyen_ly=["C7.6"])
def test_trang_nguoi_noi_ro_quyen_bat_tat_them_chua_co_hieu_luc():
    ma = _doc("nguoi/nguoi.js")
    cau = re.search(r"const CAU_QUYEN_CHUA_HIEU_LUC = '([^']+)'", ma)
    assert cau, "một câu riêng, có tên, để mọi chỗ hiện quyền bật tắt thêm dùng chung"
    assert "có hiệu lực khi phần quyền hạn làm xong" in cau.group(1) and "ghi vào sổ" in cau.group(1)
    # câu hiện ở cả hai chỗ: khối sửa quyền của Chủ, và dòng đếm quyền khác cấp trong danh sách
    assert len(re.findall(r"\bCAU_QUYEN_CHUA_HIEU_LUC\b", ma)) >= 3
    # lời báo sau khi lưu không còn nói quyền có hiệu lực ngay
    assert "Đã lưu cấp và quyền" in ma and "Cấp có hiệu lực từ việc kế tiếp của người đó" in ma


@bai("T1.34", lat="1.14", ma=[], cau=[195], nguyen_ly=["C4.6", "P7"])
def test_du_90_ngay_thi_thu_muc_rieng_bi_xoa_that_bang_ham_xoa_cua_tang_kho(that):
    so, goc, noi = that.so, that.goc, that.noi
    so.dat_cong_tac_moi_nguoi(that.anh, True, T0)
    nhi, cuong = gieo(that, "nhi", "thanh_vien"), gieo(that, "cuong", "thanh_vien")
    rieng = {n: goc / "rieng" / n for n in (nhi, cuong)}
    for thu_muc in rieng.values():
        (thu_muc / "tri_nho").mkdir(parents=True)
        (thu_muc / "so.sqlite").write_bytes(b"du lieu rieng bia")
        (thu_muc / "tri_nho" / "ghi-chu.md").write_text("ghi chú riêng bịa", encoding="utf-8")
    chi_doc = rieng[nhi] / "tri_nho" / "chi-doc.md"
    chi_doc.write_text("tệp mang cờ chỉ đọc", encoding="utf-8")
    chi_doc.chmod(0o444)
    chung = goc / "bo_nao" / that.bo_nao / "tep" / "ghi-chu-chung.md"
    chung.parent.mkdir(parents=True)
    chung.write_text("ghi chú chung của bộ não", encoding="utf-8")
    xoa = kho_rieng.ham_xoa_rieng(noi, that.anh)  # hàm của SẢN PHẨM, không phải hàm xoá của bài
    luc_nghi = T0 + 5 * NGAY
    so.cho_nghi(that.anh, nhi, luc_nghi)
    han = luc_nghi + 90 * NGAY
    # trước hạn: không xoá gì
    assert don_nguoi_nghi_toi_han(so, that.anh, han - 1, xoa) == ((), ())
    assert chi_doc.is_file() and rieng[nhi].is_dir()
    vet = so_dong_vet(so, "xoa")
    assert don_nguoi_nghi_toi_han(so, that.anh, han, xoa) == ((nhi,), ())
    # xoá thật trên đĩa: cả cây thư mục của người nghỉ, kể cả tệp chỉ đọc; không còn bản nào ở thùng rác
    assert not rieng[nhi].exists() and (goc / "rieng").is_dir()
    assert not any(p.name == "so.sqlite" and nhi in p.parts for p in goc.rglob("*"))
    assert so_dong_vet(so, "xoa") == vet + 1, "một dòng vết trước khi xoá"
    # chỉ phần riêng của đúng người đó: người khác và tệp chung còn nguyên
    assert (rieng[cuong] / "so.sqlite").read_bytes() == b"du lieu rieng bia"
    assert chung.read_text(encoding="utf-8") == "ghi chú chung của bộ não"
    # dọn lần nữa không làm gì; người chưa có thư mục riêng nào thì hàm xoá trả không, không hỏng
    assert don_nguoi_nghi_toi_han(so, that.anh, han + NGAY, xoa) == ((), ())
    assert kho_rieng.xoa_rieng_nguoi_nghi(noi, that.anh, nhi) == (0, 0)


@bai("T1.34", lat="1.14", ma=[], cau=[195], nguyen_ly=["C8.4", "P7"])
def test_ham_xoa_rieng_chi_chu_goi_duoc_chi_xoa_trong_thu_muc_rieng_va_khong_di_theo_loi_noi(that, tao_so, tmp_path):
    goc, noi = that.goc, that.noi
    that.so.dat_cong_tac_moi_nguoi(that.anh, True, T0)
    nhi = gieo(that, "nhi", "thanh_vien")
    thanh_vien = that.so.nhan_dien("telegram", dau("nhi-telegram"), T0)
    assert thanh_vien.cap == "thanh_vien"
    rieng = goc / "rieng" / nhi
    rieng.mkdir(parents=True)
    (rieng / "so.sqlite").write_bytes(b"du lieu rieng bia")
    # không phải Chủ, ngữ cảnh không có dấu niêm, ngữ cảnh của gốc khác: từ chối, không xoá
    for sai in (thanh_vien, None, "khong-phai-ngu-canh", tao_so().anh):
        with pytest.raises(TuChoi):
            kho_rieng.xoa_rieng_nguoi_nghi(noi, sai, nhi)
    # mã người sai khuôn (leo thư mục, mã bộ não, chuỗi trống): từ chối
    for sai in ("..", "../bo_nao", that.bo_nao, "", None, nhi + "/..", "rieng"):
        with pytest.raises(TuChoi):
            kho_rieng.xoa_rieng_nguoi_nghi(noi, that.anh, sai)
    assert (rieng / "so.sqlite").is_file() and (goc / "rieng").is_dir()
    # thư mục riêng của người đó là lối nối trỏ ra ngoài: từ chối, đích của lối nối còn nguyên
    ngoai = tmp_path / "ngoai-goc"
    ngoai.mkdir()
    (ngoai / "khong-duoc-xoa.txt").write_text("của người khác", encoding="utf-8")
    cuong = gieo(that, "cuong", "thanh_vien")
    noi_thu_muc(goc / "rieng" / cuong, ngoai)
    with pytest.raises(TuChoi):
        kho_rieng.xoa_rieng_nguoi_nghi(noi, that.anh, cuong)
    assert (ngoai / "khong-duoc-xoa.txt").read_text(encoding="utf-8") == "của người khác"
    # đường đúng: xoá được, trả số tệp và dung lượng đã xoá
    assert kho_rieng.xoa_rieng_nguoi_nghi(noi, that.anh, nhi) == (1, len(b"du lieu rieng bia"))
    assert not rieng.exists()
