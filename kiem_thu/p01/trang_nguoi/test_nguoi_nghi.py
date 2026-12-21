"""Lát 1.14, bài T1.34: người này nghỉ (câu 195).

- Nghỉ: khoá ngay ở mọi cửa, mọi phiên mất quyền ngay, hẹn xoá phần riêng sau 90 ngày; một dòng vết không mang tên.
- Ngày thứ 89 chưa xoá gì, mở lại là đủ. Đủ 90 ngày: hàm dọn chép câu gốc trước, rồi xoá phần riêng; tệp chung còn.
- Đồng hồ là giờ bài đưa. Hàm xoá thật thư mục riêng do bên gọi đưa vào hàm dọn (lát này chưa có trí nhớ riêng,
  việc của tôi, chat riêng): bài đưa một hàm xoá chỉ chạm `tmp_path`."""

import shutil

import pytest

from dung.phu import bai
from loi.hop_dong.chung import NGAY, TuChoi
from may_chu.duong.nguoi.don import don_nguoi_nghi_toi_han

from .conftest import MK_HAI, T0, Khach, bat_cong_tac, chu_tai_may, dau, gieo, moi, so_dong_vet, them_cua


def _hang(so, nguoi) -> tuple:
    return so._kho.nd.execute("SELECT trang_thai, luc_nghi, han_xoa_rieng FROM nguoi WHERE ma = ?", (nguoi,)).fetchone()


@pytest.mark.cham  # dựng cả máy chủ có đăng nhập: chạy ở tầng lat
@bai("T1.34", lat="1.14", ma=[], cau=[195], nguyen_ly=["C4.6", "C8.4", "P7"])
def test_nghi_khoa_ngay_o_moi_cua_va_moi_phien_roi_mo_lai_truoc_han_la_du(tk):
    nha = chu_tai_may(tk)
    so = tk.loi.so
    bat_cong_tac(nha)
    nhi, kh = moi(tk, nha, "Chị Nhi", "thanh_vien", MK_HAI)
    them_cua(type("S", (), {"so": so})(), nhi, "nhi", "telegram")
    assert so.nhan_dien("telegram", dau("nhi-telegram"), T0).nguoi == nhi
    assert kh.goi("GET", "/tai-khoan/toi").status_code == 200
    # quyền theo người: Thành viên không cho ai nghỉ được, kể cả chính mình
    chu = nha.goi("GET", "/tai-khoan/toi").json()["nguoi"]
    for ai in (chu, nhi):
        assert kh.goi("POST", "/nguoi/nghi", json={"nguoi": ai}).status_code == 403
    assert _hang(so, nhi)[0] == "dang_dung"
    vet = so_dong_vet(so, "doi_quyen")
    tl = nha.goi("POST", "/nguoi/nghi", json={"nguoi": nhi})
    assert tl.status_code == 200, tl.text
    trang_thai, luc_nghi, han = _hang(so, nhi)
    assert trang_thai == "nghi" and han == luc_nghi + 90 * NGAY and tl.json()["han_xoa_rieng"] == han
    # mất quyền ngay: yêu cầu kế tiếp của phiên đang mở, đăng nhập lại, cửa Telegram
    assert kh.goi("GET", "/tai-khoan/toi").status_code == 403
    assert Khach(tk).vao("Chị Nhi", MK_HAI).status_code == 401
    with pytest.raises(TuChoi):
        so.nhan_dien("telegram", dau("nhi-telegram"), T0)
    assert so._kho.nd.execute("SELECT COUNT(*) FROM phien WHERE nguoi = ? AND luc_thu_hoi IS NULL", (nhi,)).fetchone()[0] == 0
    # một dòng vết ghi ai, không ghi tên hay nội dung
    assert so_dong_vet(so, "doi_quyen") == vet + 1
    chu_vet = so._kho.nd.execute("SELECT noi_dung_da_che FROM vet WHERE loai = 'doi_quyen' ORDER BY thu_tu DESC").fetchone()[0]
    assert nhi in chu_vet and "Nhi" not in chu_vet
    dong = [n for n in nha.goi("GET", "/nguoi/danh-sach").json()["nguoi"] if n["ma"] == nhi][0]
    assert (dong["trang_thai"], dong["han_xoa_rieng"], dong["ten"]) == ("nghi", han, "Chị Nhi")
    # Chủ không cho chính mình nghỉ được; mã lạ thì câu rõ
    for la in (chu, "khong-co", None, nhi):  # người đã nghỉ thì không nghỉ lần hai (hạn không bị dời)
        assert nha.goi("POST", "/nguoi/nghi", json={"nguoi": la}).status_code == 400, la
    assert _hang(so, nhi) == ("nghi", luc_nghi, han)
    # mở lại trước hạn: vào lại được bằng mật khẩu cũ, hạn xoá được gỡ
    assert nha.goi("POST", "/nguoi/mo-lai", json={"nguoi": nhi}).status_code == 200
    assert _hang(so, nhi) == ("dang_dung", None, None)
    assert kh.goi("GET", "/tai-khoan/toi").status_code == 403  # phiên cũ đã thu hồi thì không sống lại
    moi_vao = Khach(tk)
    assert moi_vao.vao("Chị Nhi", MK_HAI).status_code == 200
    assert moi_vao.goi("GET", "/tai-khoan/toi").json()["cap"] == "thanh_vien"
    assert so.nhan_dien("telegram", dau("nhi-telegram"), T0).nguoi == nhi
    assert nha.goi("POST", "/nguoi/mo-lai", json={"nguoi": nhi}).status_code == 400  # không đang nghỉ


@bai("T1.34", lat="1.14", ma=[], cau=[195], nguyen_ly=["C4.6"])
def test_ngay_89_chua_xoa_gi_du_90_ngay_thi_chep_cau_goc_roi_xoa_phan_rieng_tep_chung_con_nguyen(that):
    so, goc = that.so, that.goc
    so.dat_cong_tac_moi_nguoi(that.anh, True, T0)
    nhi = gieo(that, "nhi", "thanh_vien")
    cuong = gieo(that, "cuong", "thanh_vien")
    rieng = {n: goc / "rieng" / n for n in (nhi, cuong)}
    for thu_muc in rieng.values():
        thu_muc.mkdir(parents=True)
        (thu_muc / "so.sqlite").write_bytes(b"du lieu rieng bia")
    chung = goc / "bo_nao" / that.bo_nao / "tep" / "ghi-chu-chung.md"
    chung.parent.mkdir(parents=True)
    chung.write_text("ghi chú chung của bộ não", encoding="utf-8")
    thu_tu = []

    def chep(nguoi):
        assert rieng[nguoi].is_dir(), "chép câu gốc phải chạy TRƯỚC khi xoá"
        thu_tu.append(("chep", nguoi))

    def xoa(nguoi):
        thu_tu.append(("xoa", nguoi))
        shutil.rmtree(rieng[nguoi])

    don = lambda luc, xoa_rieng=xoa: don_nguoi_nghi_toi_han(so, that.anh, luc, xoa_rieng, chep)  # noqa: E731
    luc_nghi = T0 + 5 * NGAY
    so.cho_nghi(that.anh, nhi, luc_nghi)
    with pytest.raises(TuChoi):
        so.nhan_dien("telegram", dau("nhi-telegram"), luc_nghi + 1)
    # ngày thứ 89: chưa tới hạn, không xoá gì, mở lại là đủ
    assert so.nguoi_nghi_toi_han(luc_nghi + 89 * NGAY) == () and don(luc_nghi + 89 * NGAY) == ((), ())
    assert thu_tu == [] and all(t.is_dir() for t in rieng.values())
    so.mo_lai(that.anh, nhi, luc_nghi + 89 * NGAY)
    assert so.nhan_dien("telegram", dau("nhi-telegram"), luc_nghi + 89 * NGAY).nguoi == nhi
    assert don(luc_nghi + 200 * NGAY) == ((), ()) and rieng[nhi].is_dir()  # đã mở lại thì không còn hạn nào
    # nghỉ lần hai: hạn tính lại từ lần nghỉ này
    luc_nghi = luc_nghi + 100 * NGAY
    so.cho_nghi(that.anh, nhi, luc_nghi)
    han = luc_nghi + 90 * NGAY
    assert don(han - 1) == ((), ())
    # hàm xoá hỏng: không đánh dấu, lần dọn sau làm lại
    def xoa_hong(nguoi):
        raise OSError("đĩa bận do bài gài")

    assert don(han, xoa_hong) == ((), (nhi,)) and so.nguoi_nghi_toi_han(han) == (nhi,) and rieng[nhi].is_dir()
    thu_tu.clear()
    vet = so_dong_vet(so, "xoa")
    assert don(han) == ((nhi,), ())
    assert thu_tu == [("chep", nhi), ("xoa", nhi)]
    assert not rieng[nhi].exists() and rieng[cuong].is_dir()  # chỉ phần riêng của người đã nghỉ
    assert chung.read_text(encoding="utf-8") == "ghi chú chung của bộ não"  # tệp chung còn nguyên
    assert so_dong_vet(so, "xoa") == vet + 1
    chu_vet = so._kho.nd.execute("SELECT noi_dung_da_che FROM vet WHERE loai = 'xoa' ORDER BY thu_tu DESC").fetchone()[0]
    assert nhi in chu_vet and "Người thử" not in chu_vet  # ghi ai, ngày nào; không ghi tên, không ghi nội dung
    # dọn lần nữa không làm gì; đã xoá phần riêng thì không mở lại được nữa
    assert so.nguoi_nghi_toi_han(han + NGAY) == () and don(han + NGAY) == ((), ())
    with pytest.raises(TuChoi):
        so.mo_lai(that.anh, nhi, han + NGAY)
    # không ghi được vết thì không xoá
    so.cho_nghi(that.anh, cuong, han)
    goc_ghi = so._so_vet.ghi

    def hong(*a, **kw):
        raise TuChoi("sổ vết hỏng do bài gài")

    so._so_vet.ghi = hong
    try:
        assert don(han + 91 * NGAY) == ((), (cuong,))
    finally:
        so._so_vet.ghi = goc_ghi
    assert rieng[cuong].is_dir()
    # chỉ Chủ gọi được hàm dọn và hàm ghi của sổ
    for sai in (None, "khong-phai-ngu-canh"):
        with pytest.raises(TuChoi):
            don_nguoi_nghi_toi_han(so, sai, han + 91 * NGAY, xoa, chep)
    assert rieng[cuong].is_dir()
