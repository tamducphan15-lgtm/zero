"""Lát 1.11, phiên 1.11c: đường tài khoản ở `may_chu\\duong\\tai_khoan\\`, đi qua khung và cửa vào của lát 1.10.

- Tạo Chủ lần đầu chỉ ở cổng tại máy có dấu tại máy; đăng nhập đặt bánh `zero_phien`; tôi là ai; đổi mật khẩu; đăng
  xuất, đăng xuất các nơi khác; hai lớp tuỳ chọn (câu 272); cấp lại mật khẩu; hai lệnh cứu tại máy của `dung\\chay.py`.
- Một bài chạy máy chủ thật trên cổng trống ngẫu nhiên: tạo Chủ, đăng nhập thật, nhận bánh, hỏi "tôi là ai", đăng xuất.
Mọi dữ liệu ở `tmp_path`; tên người, mật khẩu, chìa đều bịa. Thân trả lời có bí mật phải cấm lưu đệm."""

import getpass
import logging
import sys
import threading
import time
from types import SimpleNamespace

import httpx
import pytest

from dung.phu import bai
from kiem_thu.p01.khung.conftest import nhu_tien_trinh_moi
from kiem_thu.p01.nguoi.conftest import gan_de_ngan_da_xong, gieo
from loi.hop_dong.chung import TuChoi
from loi.nguoi.dang_nhap import CAU_CAN_HAI_LOP, CAU_DA_BAT_HAI_LOP, CAU_HONG, CAU_MAT_KHAU_NGAN, KHUON_MA_PHIEN
from loi.nguoi.dang_nhap import hai_lop as hl

from .conftest import MK, MK_BA, MK_HAI, NHE, TEN_WEB, Khach, co_chu, trong_tep, vao

KIN = "no-store"
HONG = {"trang_thai": "hong", "detail": CAU_HONG}


def _vao_da_thay(k, ten=TEN_WEB, mk=MK, **them) -> Khach:
    """Một trình duyệt mới ở cổng ngoài, đã đăng nhập và đã bấm qua dòng báo quyền xem."""
    kh = Khach(k)
    tl = kh.vao(ten, mk, **them)
    assert tl.status_code == 200, tl.text
    kh.da_thay()
    return kh


def _toi(kh) -> dict:
    tl = kh.goi("GET", "/tai-khoan/toi")
    assert tl.status_code == 200, tl.text
    return tl.json()


def _them_nguoi(k, bo_nao: str, ten: str, cap: str) -> str:
    """Một người khác Chủ đặt thẳng vào sổ. Cổng một ngăn do BÀI GÁN ĐÈ là đã xong, để người đó đăng nhập được."""
    gan_de_ngan_da_xong(k.loi.so)
    return gieo(SimpleNamespace(so=k.loi.so, bo_nao=bo_nao), ten, cap)


@bai("T1.5", lat="1.11", ma=["30.1"], cau=[39, 61], nguyen_ly=["P6"])
def test_tao_chu_lan_dau_qua_web_chi_o_cong_tai_may_co_dau_tai_may_va_chi_mot_lan(tk):
    ngoai, may_nha, khong_dau = Khach(tk), Khach(tk, "tai_may"), Khach(tk, "tai_may")
    than = {"ten": TEN_WEB, "mat_khau": MK, "ten_bo_nao": "Bộ não nhà"}
    assert ngoai.goi("GET", "/tai-khoan/lan-dau").json() == {"co_chu": False, "tai_may": False, "tao_duoc": False}
    assert ngoai.vao(TEN_WEB, MK).json() == HONG, "chưa có Chủ: đăng nhập trả cùng một câu"
    # cổng ngoài không có đường tạo Chủ; cổng tại máy mà không có dấu tại máy thì bị từ chối
    assert ngoai.goi("POST", "/tai-khoan/tao-chu", json=than).status_code in (404, 405)
    assert khong_dau.goi("POST", "/tai-khoan/tao-chu", json=than).status_code == 403
    assert tk.loi.so is None
    may_nha.lay_dau_tai_may()
    assert may_nha.goi("GET", "/tai-khoan/lan-dau").json() == {"co_chu": False, "tai_may": True, "tao_duoc": True}
    # mật khẩu yếu, tên trống: nói rõ, chưa dựng gì
    tl = may_nha.goi("POST", "/tai-khoan/tao-chu", json={**than, "mat_khau": "ngan"})
    assert tl.status_code == 400 and tl.json() == {"detail": CAU_MAT_KHAU_NGAN}
    assert may_nha.goi("POST", "/tai-khoan/tao-chu", json={**than, "ten": "   "}).status_code == 400
    assert may_nha.goi("POST", "/tai-khoan/tao-chu", json={"ten": TEN_WEB}).status_code == 400
    assert tk.loi.so is None
    tl = may_nha.goi("POST", "/tai-khoan/tao-chu", json=than)
    assert tl.status_code == 200 and tl.json() == {"tao": True} and tl.headers["cache-control"] == KIN
    assert tk.loi.so is not None and tk.tang.da_co_loi()
    # chỉ một lần: đã có Chủ thì đường này đóng, kể cả ở cổng tại máy có dấu
    tl = may_nha.goi("POST", "/tai-khoan/tao-chu", json={**than, "ten": "Kẻ đến sau"})
    assert tl.status_code == 409 and tk.loi.so._kho.nd.execute("SELECT COUNT(*) FROM nguoi").fetchone() == (1,)
    assert ngoai.goi("GET", "/tai-khoan/lan-dau").json() == {"co_chu": True, "tai_may": False, "tao_duoc": False}
    # Chủ đăng nhập được bằng đúng tên và mật khẩu vừa đặt, từ cổng ngoài; mật khẩu không nằm trong tệp nào của gốc
    kh = _vao_da_thay(tk)
    assert (_toi(kh)["cap"], _toi(kh)["tai_may"]) == ("chu", False)
    tk.loi.so._kho.nd.execute("PRAGMA wal_checkpoint(FULL)")
    assert trong_tep(tk.may.goc, tim=MK.encode()) == []
    assert trong_tep(tk.may.goc, tim=kh.banh["zero_phien"].encode()) == []


@bai("T1.5", lat="1.11", ma=["30.4", "30.5"], cau=[39, 61], nguyen_ly=["P6"])
def test_dang_nhap_qua_web_dat_banh_phien_toi_la_ai_doi_mat_khau_dang_xuat_va_sai_5_lan_thi_khoa(tk, caplog):
    caplog.set_level(logging.DEBUG)
    co_chu(tk)
    a, b = Khach(tk), Khach(tk)
    # sai mật khẩu và người không có: cùng mã trả lời, cùng thân, không bánh
    sai, la = a.vao(TEN_WEB, "sai-mat-khau-1"), a.vao("Không có ai", MK)
    assert sai.status_code == la.status_code == 401 and sai.json() == la.json() == HONG
    assert not a.banh and a.goi("GET", "/tai-khoan/toi").status_code == 403
    assert a.vao(None, ["x"], ma=5, giu="co").json() == HONG, "thân sai kiểu: cùng một câu, không sập"
    # đúng (tên không phân hoa thường, bỏ khoảng trắng): bánh phiên HttpOnly, SameSite; không tick thì bánh không có tuổi
    tl = a.vao("  " + TEN_WEB.upper() + " ", MK)
    assert tl.status_code == 200 and tl.json() == {"trang_thai": "duoc", "giu": False}
    assert tl.headers["cache-control"] == KIN
    banh = tl.headers["set-cookie"].lower()
    assert banh.startswith("zero_phien=") and "httponly" in banh and "samesite=strict" in banh and "path=/" in banh
    assert "max-age" not in banh and "expires" not in banh
    ma_phien = a.banh["zero_phien"]
    assert KHUON_MA_PHIEN.fullmatch(ma_phien) and ma_phien not in tl.text
    tl = b.vao(TEN_WEB, MK, giu=True)  # có tick: bánh sống 30 ngày
    assert tl.json() == {"trang_thai": "duoc", "giu": True} and "max-age=2592000" in tl.headers["set-cookie"].lower()
    # lần đầu: cửa vào đòi hiện dòng báo quyền xem trước; bấm đã thấy rồi mới hỏi được "tôi là ai"
    tl = a.goi("GET", "/tai-khoan/toi")
    assert tl.status_code == 403 and tl.headers["x-zero-can"] == "bao_xem"
    a.da_thay()
    toi = _toi(a)
    assert set(toi) == {"nguoi", "ten", "cap", "bo_nao", "tai_may", "hai_lop"}  # ô `ten` thêm ở lát 1.13
    assert (toi["cap"], toi["tai_may"], toi["hai_lop"]) == ("chu", False, False) and _toi(b) == toi
    assert a.goi("GET", "/tai-khoan/toi").headers["cache-control"] == KIN
    # đổi mật khẩu: sai mật khẩu cũ, mật khẩu mới yếu thì không đổi; đổi được thì phiên đang dùng ở lại, nơi khác bị
    # đăng xuất, mật khẩu cũ hết dùng
    doi = lambda cu, moi: a.goi("POST", "/tai-khoan/mat-khau", json={"mat_khau_cu": cu, "mat_khau_moi": moi})  # noqa: E731
    assert doi("sai-mat-khau-2", MK_HAI).status_code == 400
    assert doi(MK, "ngan").json() == {"detail": CAU_MAT_KHAU_NGAN}
    assert doi(MK, MK_HAI).json() == {"doi": True}
    assert _toi(a) == toi and b.goi("GET", "/tai-khoan/toi").status_code == 403
    assert b.vao(TEN_WEB, MK).json() == HONG and b.vao(TEN_WEB, MK_HAI).status_code == 200
    # đăng xuất các nơi khác: phiên đang dùng ở lại
    assert _toi(b) == toi
    tl = a.goi("POST", "/tai-khoan/dang-xuat-noi-khac")
    assert tl.json() == {"thu_hoi": 1} and b.goi("GET", "/tai-khoan/toi").status_code == 403 and _toi(a) == toi
    # đăng xuất: bánh bị xoá, mã phiên cũ không còn vào được dù trình duyệt còn giữ
    tl = a.goi("POST", "/tai-khoan/dang-xuat")
    assert tl.json() == {"dang_xuat": 1} and "zero_phien" not in a.banh
    cu = Khach(tk)
    cu.banh["zero_phien"] = ma_phien
    assert cu.goi("GET", "/tai-khoan/toi").status_code == 403
    assert cu.goi("POST", "/tai-khoan/dang-xuat").status_code == 403
    # sai nhiều lần thì khoá tạm: mật khẩu đúng cũng nhận đúng câu đó
    c = Khach(tk)
    for _ in range(5):
        assert c.vao(TEN_WEB, "sai-mat-khau-3").json() == HONG
    tl = c.vao(TEN_WEB, MK_HAI)
    assert tl.status_code == 401 and tl.json() == HONG and not c.banh
    # mật khẩu, mã phiên không vào nhật ký
    for bi_mat in (MK, MK_HAI, "sai-mat-khau-1", "sai-mat-khau-2", "sai-mat-khau-3", ma_phien):
        assert bi_mat not in caplog.text


@pytest.mark.cham  # phiên 1.11c: bài chậm, chỉ chạy ở tầng cuối lát để tầng ghi còn chỗ
@bai("T1.4", lat="1.11", ma=["30.8", "30.9", "30.10"], cau=[39, 61, 272], nguyen_ly=["P6", "C8.2"])
def test_hai_lop_tuy_chon_qua_web_ai_bat_thi_bi_hoi_ma_ai_chua_bat_thi_vao_thang_tat_can_mat_khau_va_ma(tk, monkeypatch):
    co_chu(tk)
    a = _vao_da_thay(tk)  # câu 272: Chủ chưa bật hai lớp thì vào thẳng, không có trang ép bật
    toi = _toi(a)
    assert toi["hai_lop"] is False and a.goi("GET", "/tai-khoan/hai-lop").json() == {"bat": False, "ma_du_phong_con": 0}
    hl_goi = lambda duoi, **than: a.goi("POST", "/tai-khoan/hai-lop/" + duoi, json=than)  # noqa: E731
    # bật: bước một trả bí mật và chuỗi otpauth, chưa bật gì; phải gõ một mã đúng mới bật, lúc đó nhận 10 mã dự phòng
    tl = hl_goi("bat-dau", ten=TEN_WEB)
    d = tl.json()
    assert tl.status_code == 200 and tl.headers["cache-control"] == KIN and set(d) == {"bi_mat", "duong_otpauth", "het_luc"}
    assert d["duong_otpauth"].startswith("otpauth://totp/") and hl.la_bi_mat(d["bi_mat"]) and d["bi_mat"] in d["duong_otpauth"]
    dung = hl.ma_cua_buoc(d["bi_mat"], tk.gio() // hl.CHU_KY)
    sai = str((int(dung) + 500_000) % 1_000_000).zfill(6)
    assert hl_goi("xac-nhan", ma=sai).status_code == 400 and hl_goi("xac-nhan").status_code == 400
    assert a.goi("GET", "/tai-khoan/hai-lop").json()["bat"] is False
    tl = hl_goi("xac-nhan", ma=dung)
    du_phong = tl.json()["ma_du_phong"]
    assert tl.status_code == 200 and tl.headers["cache-control"] == KIN and len(set(du_phong)) == 10
    assert a.goi("GET", "/tai-khoan/hai-lop").json() == {"bat": True, "ma_du_phong_con": 10} and _toi(a)["hai_lop"] is True
    tl = hl_goi("bat-dau")
    assert tl.status_code == 409 and tl.json() == {"detail": CAU_DA_BAT_HAI_LOP}
    # đăng nhập: ai bật thì bị hỏi mã; thiếu mã, sai mã thì không có bánh; mã dự phòng vào được, dùng một lần
    b = Khach(tk)
    tl = b.vao(TEN_WEB, MK)
    assert tl.status_code == 401 and tl.json() == {"trang_thai": "can_hai_lop", "detail": CAU_CAN_HAI_LOP} and not b.banh
    assert b.vao(TEN_WEB, MK, ma=sai).json() == HONG and not b.banh
    assert b.vao(TEN_WEB, MK, ma=du_phong[0].lower()).status_code == 200 and "zero_phien" in b.banh
    assert Khach(tk).vao(TEN_WEB, MK, ma=du_phong[0]).json() == HONG
    # câu 39: mỗi người một đăng nhập. Chủ cấp mã cho Quản lý đặt mật khẩu; Quản lý chưa bật hai lớp thì vào thẳng,
    # thấy hai lớp của CHÍNH MÌNH, không cấp lại được mật khẩu cho ai
    ql = _them_nguoi(tk, toi["bo_nao"], "ql", "quan_ly")
    ma = a.goi("POST", "/tai-khoan/cap-lai", json={"nguoi": ql}).json()["ma"]
    assert Khach(tk).goi("POST", "/tai-khoan/dat-lai", json={"ma": ma, "mat_khau_moi": MK_BA}).json() == {"dat": True}
    q = Khach(tk)
    assert q.vao("người thử QL", MK_BA).status_code == 200
    toi_q = _toi(q)
    assert (toi_q["nguoi"], toi_q["cap"], toi_q["hai_lop"]) == (ql, "quan_ly", False) and _toi(a)["hai_lop"] is True
    assert q.goi("GET", "/tai-khoan/hai-lop").json() == {"bat": False, "ma_du_phong_con": 0}
    assert q.goi("POST", "/tai-khoan/cap-lai", json={"nguoi": toi["nguoi"]}).status_code == 403
    assert q.goi("POST", "/tai-khoan/hai-lop/tat", json={"mat_khau": MK_BA}).json() == {"tat": True}, "chưa bật: không có gì"
    assert _toi(a)["hai_lop"] is True, "tắt của người này không đụng hai lớp của người khác"
    # sinh lại mã dự phòng: cần mật khẩu; bộ cũ hết hiệu lực ngay
    assert hl_goi("ma-du-phong", mat_khau="sai-mat-khau").status_code == 400
    tl = hl_goi("ma-du-phong", mat_khau=MK)
    moi = tl.json()["ma_du_phong"]
    assert tl.headers["cache-control"] == KIN and len(set(moi)) == 10 and not set(moi) & set(du_phong)
    assert Khach(tk).vao(TEN_WEB, MK, ma=du_phong[1]).json() == HONG
    # tắt (mã 30.10): cần mật khẩu VÀ một mã hai lớp hay mã dự phòng
    assert hl_goi("tat", mat_khau=MK).status_code == 400 and hl_goi("tat", ma=moi[0]).status_code == 400
    assert hl_goi("tat", mat_khau="sai-mat-khau", ma=moi[0]).status_code == 400
    assert a.goi("GET", "/tai-khoan/hai-lop").json() == {"bat": True, "ma_du_phong_con": 10}
    assert hl_goi("tat", mat_khau=MK, ma=moi[0]).json() == {"tat": True}
    assert a.goi("GET", "/tai-khoan/hai-lop").json() == {"bat": False, "ma_du_phong_con": 0}
    assert Khach(tk).vao(TEN_WEB, MK).status_code == 200, "đã tắt: vào thẳng"
    # bí mật hai lớp không giải được (tầng ném TuChoi): đường trả câu rõ, không sập, không lộ lời của lỗi
    duong = sys.modules["zero_duong_tai_khoan"]

    def hong(*_, **__):
        raise TuChoi("LOI-RIENG-CUA-TANG-DUOI")

    monkeypatch.setattr(type(tk.tang), "tinh_trang_hai_lop", hong)
    monkeypatch.setattr(type(tk.tang), "dang_nhap", hong)
    tl = a.goi("GET", "/tai-khoan/hai-lop")
    assert tl.status_code == 409 and tl.json() == {"detail": duong.CAU_KHONG_DOC_DUOC} and "cuu-hai-lop" in tl.text
    tl = Khach(tk).vao(TEN_WEB, MK)
    assert tl.status_code == 401 and tl.json() == {"trang_thai": "hong", "detail": duong.CAU_KHONG_DOC_DUOC}
    assert "LOI-RIENG" not in tl.text


@pytest.mark.cham  # chạy lệnh cứu nhiều lần với băm thật: chỉ ở tầng cuối lát
@bai("T1.5", lat="1.11", ma=["30.7", "30.3"], cau=[39, 61], nguyen_ly=["P6"])
def test_quen_mat_khau_chu_cap_ma_mot_lan_cho_nguoi_khac_con_chu_thi_chay_lenh_cuu_tai_may(tk, monkeypatch, capsys):
    from dung import chay
    from loi.may_chu import khoi_dong

    co_chu(tk)
    a = _vao_da_thay(tk)
    toi = _toi(a)
    ql = _them_nguoi(tk, toi["bo_nao"], "ql", "quan_ly")
    cap = lambda nguoi: a.goi("POST", "/tai-khoan/cap-lai", json={"nguoi": nguoi})  # noqa: E731
    dat = lambda ma, mk: Khach(tk).goi("POST", "/tai-khoan/dat-lai", json={"ma": ma, "mat_khau_moi": mk})  # noqa: E731
    # Chủ cấp lại cho người khác: mã thô hiện đúng lần này, cấm lưu đệm; cho chính mình hay người không có thì không
    tl = cap(ql)
    ma = tl.json()["ma"]
    assert tl.status_code == 200 and tl.headers["cache-control"] == KIN and KHUON_MA_PHIEN.fullmatch(ma)
    assert tl.json()["duong_dan"] == "/dang-nhap#cap-lai=" + ma, "mã nằm sau dấu thăng: không lên máy chủ, không vào nhật ký"
    assert cap(toi["nguoi"]).status_code == 400 and cap(None).status_code == 400
    # mã chỉ đặt mật khẩu, dùng một lần; mã sai, mật khẩu yếu thì không đổi gì và mã chưa bị dùng; không mở phiên
    assert dat("x" * 43, MK_BA).status_code == 400 and dat(None, MK_BA).status_code == 400
    assert dat(ma, "ngan").json() == {"detail": CAU_MAT_KHAU_NGAN}
    tl = dat(ma, MK_BA)
    assert tl.json() == {"dat": True} and "set-cookie" not in tl.headers and tl.headers["cache-control"] == KIN
    assert dat(ma, MK_HAI).status_code == 400, "mã đã dùng"
    assert Khach(tk).vao("Người thử ql", MK_BA).status_code == 200
    tk.loi.so._kho.nd.execute("PRAGMA wal_checkpoint(FULL)")
    assert trong_tep(tk.may.goc, tim=ma.encode()) == []
    # ---- Chủ quên mật khẩu: lệnh cứu tại máy của dung\chay.py. Mật khẩu hỏi bằng getpass, không nhận qua tham số ----
    may = tk.may
    may.tat()
    co = ["--goc", str(may.goc), "--chia", str(may.chia)]
    da_hoi, tra = [], [MK_HAI, MK_HAI]
    monkeypatch.setattr(getpass, "getpass", lambda cau="": (da_hoi.append(cau), tra[(len(da_hoi) - 1) % len(tra)])[1])
    goc_cuu = khoi_dong.cuu

    def dong(loi):  # coi như tiến trình của lệnh cứu đã thoát
        if loi.so is not None:
            loi.so._kho.dong()
        nhu_tien_trinh_moi(loi.noi)

    monkeypatch.setattr(khoi_dong, "cuu", lambda *a_, **kw: goc_cuu(*a_, **kw, da_xong=dong))
    with pytest.raises(SystemExit):
        chay.main(["cuu-mat-khau", TEN_WEB, MK_HAI, *co])  # mật khẩu trên dòng lệnh: bộ đọc cờ từ chối
    capsys.readouterr()  # bộ đọc cờ nhắc lại đúng chữ người gõ thừa trên dòng lệnh; bỏ phần đó khỏi phép soi dưới
    assert chay.main(["cuu-mat-khau", *co]) == 2 and not da_hoi, "thiếu tên đăng nhập"
    assert chay.main(["cuu-mat-khau", " anh CHỦ ", *co]) == 0 and len(da_hoi) == 2
    tra[:] = [MK_BA, MK_BA + "x"] * 2
    da_hoi.clear()
    assert chay.main(["cuu-mat-khau", TEN_WEB, *co]) == 2, "hai lần gõ khác nhau: chưa đổi gì"
    tra[:] = ["ngan", "ngan"]
    da_hoi.clear()
    assert chay.main(["cuu-mat-khau", TEN_WEB, *co]) == 2
    tra[:] = [MK_BA, MK_BA]
    assert chay.main(["cuu-mat-khau", "Không có ai", *co]) == 2
    assert chay.main(["cuu-hai-lop", "Không có ai", *co]) == 2 and chay.main(["cuu-hai-lop", TEN_WEB, *co]) == 0
    ra = capsys.readouterr()
    for bi_mat in (MK, MK_HAI, MK_BA):
        assert bi_mat not in ra.out + ra.err
    # mở lại máy: mật khẩu mới vào được, mật khẩu cũ thì không
    may.loi = loi = khoi_dong.khoi_dong_co_dang_nhap(may.goc, may.chia, bao=may.bao.append, tham_so_bam=NHE)
    assert vao(loi.dang_nhap, TEN_WEB, MK, luc=khoi_dong.gio_may()).trang_thai == "hong"
    assert vao(loi.dang_nhap, TEN_WEB, MK_HAI, luc=khoi_dong.gio_may(), dia_chi="198.51.100.7").trang_thai == "duoc"


@pytest.mark.cham  # chạy máy chủ thật: chỉ ở tầng cuối lát, để tầng ghi còn chỗ
@bai("T1.5", lat="1.11", ma=["30.4"], cau=[39, 61], nguyen_ly=["P6"])
def test_may_chu_that_o_cong_trong_ngau_nhien_tao_chu_dang_nhap_that_nhan_banh_toi_la_ai_dang_xuat(may, caplog):
    from loi.may_chu import khoi_dong
    from loi.may_chu.mo_tai_may import chung

    caplog.set_level(logging.DEBUG)
    may.cai()
    loi_in, giu, ket, san = [], [], [], threading.Event()

    def da_mo(m):  # chạy trong luồng của máy chủ, nơi kho được mở
        giu.append((m, m.ung_dung["tai_may"].state.khung.loi))
        san.set()

    def chay():
        try:
            ket.append(khoi_dong.chay(may.goc, may.chia, in_ra=loi_in.append, cong=(0, 0), da_mo=da_mo))
        finally:
            for _, loi in giu:  # kho đóng ở đúng luồng đã mở nó
                if loi.so is not None:
                    loi.so._kho.dong()

    luong = threading.Thread(daemon=True, target=chay)
    luong.start()
    try:
        assert san.wait(30), loi_in
        m, loi = giu[0]
        han = time.monotonic() + 20
        while not m.san_sang() and time.monotonic() < han:
            time.sleep(0.02)
        assert m.san_sang()
        tm, ng = m.cong["tai_may"], m.cong["ngoai"]
        assert tm != ng and 7777 not in (tm, ng)
        goc_tm, goc_ng = f"http://127.0.0.1:{tm}", f"http://127.0.0.1:{ng}"
        than = {"ten": TEN_WEB, "mat_khau": MK, "ten_bo_nao": "Bộ não nhà"}
        with httpx.Client(trust_env=False, timeout=20, base_url=goc_tm, headers={"Origin": goc_tm}) as nha, \
                httpx.Client(trust_env=False, timeout=20, base_url=goc_ng, headers={"Origin": goc_ng}) as kh:
            for khach in (nha, kh):  # trang đăng nhập tối thiểu có ở cả hai cổng
                tl = khach.get("/dang-nhap")
                assert tl.status_code == 200 and "Giữ tôi đăng nhập" in tl.text and "\u2014" not in tl.text
            assert kh.get("/tai-khoan/lan-dau").json() == {"co_chu": False, "tai_may": False, "tao_duoc": False}
            assert nha.post("/tai-khoan/tao-chu", json=than).status_code == 403, "chưa có dấu tại máy"
            luc = khoi_dong.gio_may()
            ma = nha.post("/tai-may/xin-ma", json={"luc": luc, "chung": chung(loi.noi.khoa_tai_may.read_bytes(), luc)})
            assert nha.post("/tai-may/doi-ma", json={"ma": ma.json()["ma"]}).status_code == 200
            assert nha.post("/tai-khoan/tao-chu", json=than).json() == {"tao": True}
            # đăng nhập thật ở cổng ngoài: nhận bánh, hỏi "tôi là ai", đăng xuất
            assert kh.post("/tai-khoan/dang-nhap", json={"ten": TEN_WEB, "mat_khau": "sai-mat-khau-1"}).status_code == 401
            tl = kh.post("/tai-khoan/dang-nhap", json={"ten": TEN_WEB, "mat_khau": MK}, headers={"Origin": "http://trang-la.example"})
            assert tl.status_code == 403 and "zero_phien" not in kh.cookies, "trang lạ mượn tay thì bị chặn"
            tl = kh.post("/tai-khoan/dang-nhap", json={"ten": TEN_WEB, "mat_khau": MK, "giu": True})
            assert tl.status_code == 200 and "httponly" in tl.headers["set-cookie"].lower()
            ma_phien = kh.cookies["zero_phien"]
            tl = kh.get("/tai-khoan/toi")
            assert tl.status_code == 403 and tl.headers["x-zero-can"] == "bao_xem"
            assert kh.post("/vao/da-thay-bao-xem").status_code == 200
            toi = kh.get("/tai-khoan/toi").json()
            assert (toi["cap"], toi["tai_may"], toi["hai_lop"]) == ("chu", False, False)
            assert kh.get("/vao/toi").json()["nguoi"] == toi["nguoi"]
            assert kh.post("/tai-khoan/dang-xuat").json() == {"dang_xuat": 1}
            assert kh.get("/tai-khoan/toi", headers={"Cookie": f"zero_phien={ma_phien}"}).status_code == 403
        # nhật ký truy cập có chạy, và không mang mật khẩu hay mã phiên
        nhat_ky = "\n".join([r.getMessage() for r in caplog.records if not r.name.startswith(("httpx", "httpcore"))]
                            + [str(d) for d in loi_in])  # bỏ nhật ký của chính khách thử trong bài
        assert "/tai-khoan/dang-nhap" in nhat_ky
        for bi_mat in (MK, "sai-mat-khau-1", ma_phien):
            assert bi_mat not in nhat_ky
    finally:
        for m, _ in giu:
            m.dung()
        luong.join(20)
    assert not luong.is_alive() and ket == [0]
