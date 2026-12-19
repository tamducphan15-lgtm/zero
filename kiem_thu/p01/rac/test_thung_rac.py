"""T1.23: xoá hội thoại, tệp, ghi chú thì vào thùng rác; người xoá lấy lại được trong 30 ngày; Quản lý thấy cả thùng
rác của bộ não; hết hạn thì máy xoá. Kèm: chuyển tệp có kiểm dung lượng và số tệp, thử lại có giới hạn khi bị khoá,
không xoá ra ngoài thùng rác, gọi hai lần không gấp đôi, chạy thử và giới hạn khối lượng của `don_rac`."""

import errno
import os
import shutil
import sys
from types import SimpleNamespace

import pytest

from dung.phu import bai
from loi.hop_dong.chung import NGAY, TuChoi

NHAN = dict(lat="1.7", ma=[], cau=[72], nguyen_ly=["P8"])
NHAN_85 = dict(lat="1.7", ma=[], cau=[72, 85], nguyen_ly=["P8"])
NHAN_234 = dict(lat="1.7", ma=[], cau=[72, 85, 234], nguyen_ly=["P8"])  # câu 234: ai lấy lại được một món
NHAN_AN_TOAN = dict(lat="1.7", ma=[], cau=[72], nguyen_ly=["P8", "C5.8"])
T0 = 1_800_000_000_000
HAN = 30 * NGAY


def _rac():
    from loi.kho import rac
    return rac


def _bo(noi, nguoi, so, cho_cu, *, loai="tep", luc=T0, nguoi_tao=None, **k):
    from kiem_thu.p01.rac.conftest import ma
    return _rac().bo_vao_rac(noi, nguoi, ma=ma("rac", so), loai=loai, cho_cu=cho_cu,
                             nguoi_tao=nguoi.nguoi if nguoi_tao is None else nguoi_tao, luc=luc, **k)


def _cay(goc):
    """Mọi tệp dưới một thư mục, kèm nội dung: để so trước và sau."""
    return {p.relative_to(goc).as_posix(): p.read_bytes() for p in sorted(goc.rglob("*")) if p.is_file()}


# ---------- vào thùng rác ----------


@bai("T1.23", **NHAN_85)
def test_xoa_tep_thi_tep_vao_thung_rac_va_mon_giu_du_sau_thu(noi, bn, tep, nhi, cuong, tao_ma, dong_rac):
    mon = _bo(noi, nhi, 1, "ghi_chu/a.md", loai="ghi_chu", nguoi_tao=cuong.nguoi)
    assert not (tep / "ghi_chu" / "a.md").exists()
    assert (tep / "ghi_chu" / "b.md").exists(), "chỉ món được gọi mới đi"
    trong_rac = noi.goc / "thung_rac" / bn / tao_ma("rac", 1)
    assert _cay(trong_rac) == {"a.md": "ghi chú a".encode()}
    assert (mon.ma, mon.loai, mon.bo_nao, mon.cho_cu) == (tao_ma("rac", 1), "ghi_chu", bn, "ghi_chu/a.md")
    assert (mon.nguoi_tao, mon.nguoi_xoa, mon.luc_xoa, mon.han) == (cuong.nguoi, nhi.nguoi, T0, T0 + HAN)
    assert (mon.trang_thai, mon.so_tep, mon.dung_luong) == ("trong_rac", 1, len("ghi chú a".encode()))
    assert dong_rac(bn) == [(tao_ma("rac", 1), "trong_rac")]


@bai("T1.23", **NHAN)
def test_xoa_ca_thu_muc_thi_du_so_tep_va_dung_luong(noi, bn, tep, nhi, tao_ma):
    truoc = _cay(tep / "tai_lieu")
    mon = _bo(noi, nhi, 1, "tai_lieu")
    assert not (tep / "tai_lieu").exists()
    assert _cay(noi.goc / "thung_rac" / bn / tao_ma("rac", 1) / "tai_lieu") == truoc
    assert (mon.so_tep, mon.dung_luong) == (2, sum(len(v) for v in truoc.values()))


@bai("T1.23", **NHAN)
def test_xoa_hoi_thoai_thi_ban_ghi_chi_bi_danh_dau_khong_bi_xoa(noi, bn, anh, nhi, tao_ma, dong_rac):
    from loi.kho import mo
    ht = tao_ma("hoi_thoai", 2)
    mon = _bo(noi, nhi, 1, ht, loai="hoi_thoai")
    k = mo.mo_so_bo_nao(noi, anh, bn)
    assert k.nd.execute("SELECT ten FROM hoi_thoai WHERE ma=?", (ht,)).fetchall() == [("chat 2",)]
    k.dong()
    assert (mon.loai, mon.cho_cu, mon.trang_thai, mon.so_tep) == ("hoi_thoai", ht, "trong_rac", 0)
    assert dong_rac(bn, "loai, cho_cu, trang_thai") == [("hoi_thoai", ht, "trong_rac")]
    assert not (noi.goc / "thung_rac").exists(), "bản ghi trong sổ không sinh tệp nào"
    with pytest.raises(TuChoi):  # đã ở trong thùng rác thì không bỏ lần nữa bằng mã món khác
        _bo(noi, nhi, 2, ht, loai="hoi_thoai")
    with pytest.raises(_rac().KhongCoMon):  # hội thoại không có trong sổ
        _bo(noi, nhi, 3, tao_ma("hoi_thoai", 99), loai="hoi_thoai")


@pytest.mark.parametrize("cho_cu", ["", ".", "..", "../so.sqlite", "ghi_chu/../../so.sqlite", "/ghi_chu/a.md",
                                    "ghi_chu\\..\\..\\so.sqlite", "khong_co.md", "ghi_chu/a.md/", "ghi_chu//a.md",
                                    None, 7])
@bai("T1.23", **NHAN_AN_TOAN)
def test_cho_cu_ngoai_thu_muc_tep_cua_bo_nao_thi_tu_choi_khong_dung_gi(noi, bn, tep, nhi, cho_cu, dong_rac):
    truoc = _cay(noi.goc / "bo_nao" / bn / "tep")
    with pytest.raises((TuChoi, _rac().KhongCoMon)):
        _bo(noi, nhi, 1, cho_cu)
    assert _cay(tep) == truoc and (noi.goc / "bo_nao" / bn / "so.sqlite").is_file()
    assert not (noi.goc / "thung_rac").exists()
    try:
        assert dong_rac(bn) == []
    except Exception as e:  # bảng chưa được tạo cũng là không có dòng nào
        assert "no such table" in str(e)


@bai("T1.23", **NHAN_AN_TOAN)
def test_o_dia_va_duong_dan_du_bi_tu_choi(noi, bn, tep, nhi):
    for cho_cu in (str(tep / "ghi_chu" / "a.md"), (tep / "ghi_chu" / "a.md").as_posix(), "C:a.md"):
        with pytest.raises(TuChoi):
            _bo(noi, nhi, 1, cho_cu)
    assert (tep / "ghi_chu" / "a.md").is_file()


@pytest.mark.parametrize("sai", [dict(loai="thu"), dict(loai="viec"), dict(nguoi_tao=""), dict(nguoi_tao="ai do"),
                                 dict(luc=-1), dict(luc="hom nay"), dict(luc=True)])
@bai("T1.23", **NHAN)
def test_mon_thieu_hay_sai_mot_trong_sau_thu_thi_tu_choi(noi, bn, tep, nhi, sai):
    with pytest.raises(TuChoi):
        _bo(noi, nhi, 1, "ghi_chu/a.md", **sai)
    with pytest.raises(TuChoi):
        _rac().bo_vao_rac(noi, nhi, ma="rac_1", loai="tep", cho_cu="ghi_chu/a.md", nguoi_tao=nhi.nguoi, luc=T0)
    assert (tep / "ghi_chu" / "a.md").is_file()


@pytest.mark.parametrize("gia", ["trong", "chu", "vat_giong"])
@bai("T1.23", **NHAN)
def test_khong_dua_ra_nguoi_dang_dung_thi_bon_ham_deu_tu_choi(noi, bn, tep, so_vet, tao_ma, gia):
    khong_phai = {"trong": None, "chu": "chu",
                  "vat_giong": SimpleNamespace(nguoi=tao_ma("nguoi", 1), cap="chu", bo_nao=bn, cua="web",
                                               tai_may=True, phien=tao_ma("phien", 1), nhom=None)}[gia]
    r = _rac()
    for goi in (lambda: _bo(noi, khong_phai, 1, "ghi_chu/a.md", nguoi_tao=tao_ma("nguoi", 1), bo_nao=bn),
                lambda: r.lay_lai(noi, khong_phai, tao_ma("rac", 1), T0, bo_nao=bn),
                lambda: r.liet_ke_rac(noi, khong_phai, bo_nao=bn),
                lambda: r.don_rac(noi, khong_phai, so_vet, T0, bo_nao=bn)):
        with pytest.raises(TuChoi):
            goi()
    assert (tep / "ghi_chu" / "a.md").is_file() and so_vet.dong == []


# ---------- lấy lại ----------


@bai("T1.23", **NHAN_234)
def test_nguoi_xoa_lay_lai_duoc_cua_minh_trong_30_ngay(noi, bn, tep, nhi, tao_ma, dong_rac):
    truoc = _cay(tep)
    _bo(noi, nhi, 1, "tai_lieu")
    _bo(noi, nhi, 2, "ghi_chu/a.md", loai="ghi_chu")
    r = _rac()
    mon = r.lay_lai(noi, nhi, tao_ma("rac", 1), T0 + HAN - 1)
    assert (mon.trang_thai, mon.luc_xong) == ("da_lay_lai", T0 + HAN - 1)
    r.lay_lai(noi, nhi, tao_ma("rac", 2), T0 + 5)
    assert _cay(tep) == truoc, "lấy lại thì về đúng chỗ cũ, đủ nội dung"
    assert dong_rac(bn) == [(tao_ma("rac", 1), "da_lay_lai"), (tao_ma("rac", 2), "da_lay_lai")]
    assert not any((noi.goc / "thung_rac" / bn).iterdir()), "thùng rác không còn giữ bản nào của món đã lấy lại"


@bai("T1.23", **NHAN)
def test_het_30_ngay_thi_khong_lay_lai_duoc_nua(noi, bn, tep, nhi, tao_ma, dong_rac):
    _bo(noi, nhi, 1, "ghi_chu/a.md")
    with pytest.raises(_rac().HetHan):
        _rac().lay_lai(noi, nhi, tao_ma("rac", 1), T0 + HAN)
    assert not (tep / "ghi_chu" / "a.md").exists() and dong_rac(bn) == [(tao_ma("rac", 1), "trong_rac")]


@pytest.mark.parametrize("ai", ["nguoi_xoa", "nguoi_tao", "quan_ly", "chu", "chu_o_bo_nao_khac"])
@bai("T1.23", **NHAN_234)
def test_nguoi_xoa_nguoi_tao_quan_ly_cua_bo_nao_va_chu_lay_lai_duoc(noi, bn, tep, anh, nhi, cuong, quan_ly, tao_nguoi,
                                                                   tao_ma, dong_rac, ai):
    _bo(noi, nhi, 1, "ghi_chu/a.md", nguoi_tao=cuong.nguoi)
    nguoi = {"nguoi_xoa": nhi, "nguoi_tao": cuong, "quan_ly": quan_ly, "chu": anh,
             "chu_o_bo_nao_khac": tao_nguoi("chu", bo_nao=2)}[ai]
    kw = dict(bo_nao=bn) if ai == "chu_o_bo_nao_khac" else {}
    r = _rac()
    assert [m.ma for m in r.liet_ke_rac(noi, nguoi, **kw)] == [tao_ma("rac", 1)], "lấy lại được thì phải thấy được"
    mon = r.lay_lai(noi, nguoi, tao_ma("rac", 1), T0 + 1, **kw)
    assert (mon.trang_thai, mon.nguoi_xoa, mon.nguoi_tao) == ("da_lay_lai", nhi.nguoi, cuong.nguoi)
    assert (tep / "ghi_chu" / "a.md").read_text(encoding="utf-8") == "ghi chú a"
    assert dong_rac(bn) == [(tao_ma("rac", 1), "da_lay_lai")]


@bai("T1.23", **NHAN_234)
def test_thanh_vien_khac_chi_hoi_khach_va_quan_ly_bo_nao_khac_khong_lay_lai_duoc(noi, bn, tep, anh, nhi, cuong,
                                                                                tao_nguoi, tao_ma, dong_rac):
    from kiem_thu.p01.rac.conftest import dung_bo_nao
    dung_bo_nao(noi, anh, 2)
    khach = tao_nguoi("khach", nguoi=8)
    _bo(noi, nhi, 1, "ghi_chu/a.md", nguoi_tao=cuong.nguoi)
    _bo(noi, nhi, 2, tao_ma("hoi_thoai", 1), loai="hoi_thoai", nguoi_tao=khach.nguoi)
    r = _rac()
    for ai in (tao_nguoi("thanh_vien", nguoi=7), tao_nguoi("chi_hoi", nguoi=6), khach,
               tao_nguoi("thanh_vien", bo_nao=2, nguoi=7)):
        for so in (1, 2):  # khách không lấy lại được, kể cả món do chính khách đó tạo ra
            with pytest.raises(TuChoi):
                r.lay_lai(noi, ai, tao_ma("rac", so), T0 + 1, bo_nao=bn)
    with pytest.raises(TuChoi):  # Quản lý của bộ não khác không mở được sổ này
        r.lay_lai(noi, tao_nguoi("quan_ly", bo_nao=2, nguoi=5), tao_ma("rac", 1), T0 + 1, bo_nao=bn)
    with pytest.raises(r.KhongCoMon):  # không nói bộ não thì Quản lý đó chỉ tìm trong thùng rác của bộ não mình
        r.lay_lai(noi, tao_nguoi("quan_ly", bo_nao=2, nguoi=5), tao_ma("rac", 1), T0 + 1)
    with pytest.raises(r.KhongCoMon):
        r.lay_lai(noi, nhi, tao_ma("rac", 9), T0 + 1)
    assert not (tep / "ghi_chu" / "a.md").exists()
    assert dong_rac(bn) == [(tao_ma("rac", 1), "trong_rac"), (tao_ma("rac", 2), "trong_rac")]


@bai("T1.23", **NHAN)
def test_lay_lai_hoi_thoai_thi_go_dau_ban_ghi_van_nguyen(noi, bn, anh, nhi, tao_ma, dong_rac):
    from loi.kho import mo
    ht = tao_ma("hoi_thoai", 1)
    _bo(noi, nhi, 1, ht, loai="hoi_thoai")
    assert _rac().lay_lai(noi, nhi, tao_ma("rac", 1), T0 + NGAY).trang_thai == "da_lay_lai"
    assert dong_rac(bn) == [(tao_ma("rac", 1), "da_lay_lai")]
    k = mo.mo_so_bo_nao(noi, anh, bn)
    assert k.nd.execute("SELECT count(*) FROM hoi_thoai").fetchone() == (3,)
    k.dong()
    _bo(noi, nhi, 2, ht, loai="hoi_thoai", luc=T0 + 2 * NGAY)  # lấy lại rồi thì xoá lại được, là món mới


@bai("T1.23", **NHAN_AN_TOAN)
def test_cho_cu_da_co_thu_khac_thi_khong_de_len_mon_van_o_thung_rac(noi, bn, tep, nhi, tao_ma, dong_rac):
    _bo(noi, nhi, 1, "ghi_chu/a.md")
    (tep / "ghi_chu" / "a.md").write_text("bản mới viết sau", encoding="utf-8")
    with pytest.raises(_rac().ChoCuDaCo):
        _rac().lay_lai(noi, nhi, tao_ma("rac", 1), T0 + 1)
    assert (tep / "ghi_chu" / "a.md").read_text(encoding="utf-8") == "bản mới viết sau"
    assert _cay(noi.goc / "thung_rac" / bn / tao_ma("rac", 1)) == {"a.md": "ghi chú a".encode()}
    assert dong_rac(bn) == [(tao_ma("rac", 1), "trong_rac")]


@bai("T1.23", **NHAN_AN_TOAN)
def test_thu_muc_cha_da_mat_thi_lay_lai_dung_lai_dung_cho(noi, bn, tep, nhi, tao_ma):
    _bo(noi, nhi, 1, "tai_lieu/con/x.bin")
    _bo(noi, nhi, 2, "tai_lieu")
    _rac().lay_lai(noi, nhi, tao_ma("rac", 1), T0 + 1)
    assert (tep / "tai_lieu" / "con" / "x.bin").read_bytes() == b"\x00" * 1000


@bai("T1.23", **NHAN_AN_TOAN)
def test_goi_hai_lan_khong_gap_doi(noi, bn, tep, nhi, cuong, tao_ma, dong_rac):
    mot = _bo(noi, nhi, 1, "ghi_chu/a.md")
    assert _bo(noi, nhi, 1, "ghi_chu/a.md") == mot  # cùng mã, cùng món: trả lại món đã có
    with pytest.raises(TuChoi):  # cùng mã mà món khác, hay người khác
        _bo(noi, nhi, 1, "ghi_chu/b.md")
    with pytest.raises(TuChoi):
        _bo(noi, cuong, 1, "ghi_chu/a.md")
    assert (tep / "ghi_chu" / "b.md").is_file() and dong_rac(bn) == [(tao_ma("rac", 1), "trong_rac")]
    r = _rac()
    xong = r.lay_lai(noi, nhi, tao_ma("rac", 1), T0 + 1)
    assert r.lay_lai(noi, nhi, tao_ma("rac", 1), T0 + 2) == xong
    assert (tep / "ghi_chu" / "a.md").read_text(encoding="utf-8") == "ghi chú a"


# ---------- ai thấy gì ----------


@bai("T1.23", **NHAN_234)
def test_quan_ly_va_anh_thay_ca_thung_rac_nguoi_khac_chi_thay_mon_minh_xoa_hay_minh_tao(noi, bn, anh, nhi, cuong, quan_ly,
                                                                         tao_nguoi, tao_ma):
    _bo(noi, nhi, 1, "ghi_chu/a.md")
    _bo(noi, cuong, 2, "ghi_chu/b.md", luc=T0 + 1)
    _bo(noi, quan_ly, 3, tao_ma("hoi_thoai", 1), loai="hoi_thoai", nguoi_tao=nhi.nguoi, luc=T0 + 2)
    _bo(noi, nhi, 4, "tai_lieu", luc=T0 + 3)
    r = _rac()
    r.lay_lai(noi, nhi, tao_ma("rac", 4), T0 + 4)
    ds = lambda ai, **k: [m.ma for m in r.liet_ke_rac(noi, ai, **k)]  # noqa: E731
    ca = [tao_ma("rac", 1), tao_ma("rac", 2), tao_ma("rac", 3)]  # món đã lấy lại không còn trong thùng rác
    assert ds(quan_ly) == ca and ds(anh) == ca
    assert ds(nhi) == [ca[0], ca[2]], "món mình xoá và món mình tạo mà Quản lý đã xoá (câu 234)"
    assert ds(cuong) == ca[1:2]
    assert ds(tao_nguoi("chi_hoi", nguoi=6)) == []
    assert all(m.trang_thai == "trong_rac" for m in r.liet_ke_rac(noi, anh))
    with pytest.raises(TuChoi):  # Quản lý của bộ não khác không thấy thùng rác này
        ds(tao_nguoi("quan_ly", bo_nao=2, nguoi=5), bo_nao=bn)
    assert ds(tao_nguoi("chu", bo_nao=2), bo_nao=bn) == ca  # anh đang ở bộ não khác vẫn xem được


# ---------- hết hạn thì máy xoá ----------


@bai("T1.23", **NHAN)
def test_het_han_thi_may_xoa_va_moi_mon_mot_dong_vet(noi, bn, tep, anh, nhi, so_vet, tao_ma, dong_rac):
    from loi.kho import mo
    ht = tao_ma("hoi_thoai", 3)
    _bo(noi, nhi, 1, "ghi_chu/a.md")
    _bo(noi, nhi, 2, ht, loai="hoi_thoai")
    _bo(noi, nhi, 3, "tai_lieu", luc=T0 + NGAY)
    r = _rac()
    kq = r.don_rac(noi, anh, so_vet, T0 + HAN - 1)
    assert (kq.da_don, kq.hong, kq.con_lai, so_vet.dong) == ((), (), 0, []), "chưa tới hạn thì không đụng"
    kq = r.don_rac(noi, anh, so_vet, T0 + HAN)
    assert [m.ma for m in kq.da_don] == [tao_ma("rac", 1), tao_ma("rac", 2)] and kq.hong == () and kq.con_lai == 0
    assert all((m.trang_thai, m.luc_xong) == ("da_don", T0 + HAN) for m in kq.da_don)
    assert not (noi.goc / "thung_rac" / bn / tao_ma("rac", 1)).exists()
    assert (noi.goc / "thung_rac" / bn / tao_ma("rac", 3) / "tai_lieu").is_dir(), "món chưa tới hạn còn nguyên"
    k = mo.mo_so_bo_nao(noi, anh, bn)
    assert k.nd.execute("SELECT ma FROM hoi_thoai ORDER BY ma").fetchall() == [(tao_ma("hoi_thoai", 1),),
                                                                             (tao_ma("hoi_thoai", 2),)]
    k.dong()
    assert [(v.loai, v.nguoi.loai, v.cua) for v in so_vet.dong] == [("xoa", "zero", "web")] * 2
    for vet, mon in zip(so_vet.dong, kq.da_don):
        assert mon.ma in vet.noi_dung_da_che and mon.cho_cu in vet.noi_dung_da_che and mon.vet == vet.ma
        assert nhi.nguoi in vet.noi_dung_da_che
    assert so_vet.kiem_chuoi() is None
    assert dong_rac(bn) == [(tao_ma("rac", 1), "da_don"), (tao_ma("rac", 2), "da_don"), (tao_ma("rac", 3), "trong_rac")]
    assert r.don_rac(noi, anh, so_vet, T0 + HAN + 5).da_don == () and len(so_vet.dong) == 2, "gọi lại không gấp đôi"
    with pytest.raises(r.KhongCoMon):
        r.lay_lai(noi, nhi, tao_ma("rac", 1), T0 + HAN + 6)
    assert [m.ma for m in r.liet_ke_rac(noi, anh)] == [tao_ma("rac", 3)]


@bai("T1.23", **NHAN_AN_TOAN)
def test_don_rac_co_chay_thu_va_gioi_han_khoi_luong(noi, bn, tep, anh, nhi, so_vet, tao_ma, dong_rac):
    for i in (1, 2, 3):
        _bo(noi, nhi, i, tao_ma("hoi_thoai", i), loai="hoi_thoai", luc=T0 + i)
    r = _rac()
    thu = r.don_rac(noi, anh, so_vet, T0 + 2 * HAN, chay_thu=True)
    assert [m.ma for m in thu.da_don] == [tao_ma("rac", i) for i in (1, 2, 3)] and thu.chay_thu is True
    assert so_vet.dong == [] and [t for _, t in dong_rac(bn)] == ["trong_rac"] * 3, "chạy thử không xoá, không ghi"
    kq = r.don_rac(noi, anh, so_vet, T0 + 2 * HAN, toi_da=2)
    assert [m.ma for m in kq.da_don] == [tao_ma("rac", 1), tao_ma("rac", 2)] and kq.con_lai == 1
    assert len(so_vet.dong) == 2
    for sai in (0, -1, r.TRAN_MOT_LAN + 1, True, "2"):
        with pytest.raises(TuChoi):
            r.don_rac(noi, anh, so_vet, T0 + 2 * HAN, toi_da=sai)
    assert r.don_rac(noi, anh, so_vet, T0 + 2 * HAN).con_lai == 0 and len(so_vet.dong) == 3


@bai("T1.23", **NHAN_AN_TOAN)
def test_chi_viec_he_thong_mang_cap_chu_moi_don_duoc(noi, bn, tep, nhi, quan_ly, so_vet, tao_ma, dong_rac):
    _bo(noi, nhi, 1, "ghi_chu/a.md")
    for ai in (nhi, quan_ly):
        with pytest.raises(TuChoi):
            _rac().don_rac(noi, ai, so_vet, T0 + 2 * HAN)
    assert so_vet.dong == [] and dong_rac(bn) == [(tao_ma("rac", 1), "trong_rac")]


@bai("T1.23", **NHAN_AN_TOAN)
def test_khong_ghi_duoc_vet_thi_khong_xoa(noi, bn, tep, anh, nhi, so_vet, tao_ma, dong_rac):
    _bo(noi, nhi, 1, "ghi_chu/a.md")

    class SoHong:
        def ghi(self, dong, luc):
            raise RuntimeError("sổ vết đang hỏng")

    kq = _rac().don_rac(noi, anh, SoHong(), T0 + HAN)
    assert kq.da_don == () and [m for m, _ in kq.hong] == [tao_ma("rac", 1)]
    assert _cay(noi.goc / "thung_rac" / bn / tao_ma("rac", 1)) == {"a.md": "ghi chú a".encode()}
    assert dong_rac(bn) == [(tao_ma("rac", 1), "trong_rac")]
    with pytest.raises(TuChoi):  # không đưa sổ vết thì không dọn
        _rac().don_rac(noi, anh, None, T0 + HAN)


@bai("T1.23", **NHAN_AN_TOAN)
def test_xoa_hong_giua_chung_thi_lan_sau_don_tiep_van_chi_mot_dong_vet(noi, bn, tep, anh, nhi, so_vet, tao_ma,
                                                                      dong_rac, monkeypatch):
    _bo(noi, nhi, 1, "tai_lieu")
    r = _rac()
    monkeypatch.setattr(r, "_ngu", lambda giay: None)
    that = shutil.rmtree

    def khoa(*a, **k):
        raise PermissionError("tệp đang bị khoá")

    monkeypatch.setattr(r.shutil, "rmtree", khoa)
    kq = r.don_rac(noi, anh, so_vet, T0 + HAN)
    assert kq.da_don == () and [m for m, _ in kq.hong] == [tao_ma("rac", 1)]
    assert len(so_vet.dong) == 1 and dong_rac(bn) == [(tao_ma("rac", 1), "trong_rac")]
    monkeypatch.setattr(r.shutil, "rmtree", that)
    kq = r.don_rac(noi, anh, so_vet, T0 + HAN + 1)
    assert [m.ma for m in kq.da_don] == [tao_ma("rac", 1)] and len(so_vet.dong) == 1
    assert not (noi.goc / "thung_rac" / bn / tao_ma("rac", 1)).exists()


@bai("T1.23", **NHAN_AN_TOAN)
def test_don_rac_khong_bao_gio_xoa_ra_ngoai_thung_rac(noi, bn, tep, anh, nhi, so_vet, tao_ma, tmp_path):
    r = _rac()
    ngoai = tmp_path / "ngoai"
    ngoai.mkdir()
    (ngoai / "quy.txt").write_text("đồ ngoài thùng rác", encoding="utf-8")
    goc_rac = noi.goc / "thung_rac" / bn
    for dich in (ngoai, noi.goc, goc_rac, goc_rac / ".." / ".." / "bo_nao", tep, tep / "ghi_chu" / "a.md"):
        with pytest.raises(TuChoi):
            r._xoa_han(dich, goc_rac)
    assert (ngoai / "quy.txt").is_file() and (tep / "ghi_chu" / "a.md").is_file()
    # món có thư mục trong thùng rác bị đổi thành lối tắt trỏ ra ngoài: không đi theo lối tắt
    _bo(noi, nhi, 1, "ghi_chu/a.md")
    cho = goc_rac / tao_ma("rac", 1)
    shutil.rmtree(cho)
    if sys.platform == "win32":  # lối nối thư mục: tạo được mà không cần quyền riêng
        import _winapi
        _winapi.CreateJunction(str(ngoai), str(cho))
    else:
        os.symlink(ngoai, cho, target_is_directory=True)
    try:
        kq = r.don_rac(noi, anh, so_vet, T0 + HAN)
        assert (ngoai / "quy.txt").is_file() and kq.da_don == () and len(kq.hong) == 1
        with pytest.raises(TuChoi):
            r._xoa_han(cho / "quy.txt", goc_rac)
        with pytest.raises((TuChoi, r.KhongCoMon)):
            r.lay_lai(noi, nhi, tao_ma("rac", 1), T0 + 1)
        assert (ngoai / "quy.txt").is_file() and not (tep / "ghi_chu" / "a.md").exists()
    finally:
        os.rmdir(cho) if sys.platform == "win32" else os.unlink(cho)  # chỉ gỡ lối nối, không đụng đích


# ---------- chuyển tệp: kiểm rồi mới bỏ bản cũ, thử lại có giới hạn ----------


@bai("T1.23", **NHAN_AN_TOAN)
def test_bi_khoa_thoang_qua_thi_thu_lai_co_gioi_han(noi, bn, tep, nhi, tao_ma, dong_rac, monkeypatch):
    r = _rac()
    that, dem, ngu = os.rename, [], []
    monkeypatch.setattr(r, "_ngu", ngu.append)

    def khoa_hai_lan(a, b):
        dem.append(1)
        if len(dem) <= 2:
            raise PermissionError("đang bị khoá")
        return that(a, b)

    monkeypatch.setattr(r.os, "rename", khoa_hai_lan)
    assert _bo(noi, nhi, 1, "tai_lieu").trang_thai == "trong_rac"
    assert len(dem) == 3 and len(ngu) == 2 and not (tep / "tai_lieu").exists()

    dem.clear()
    truoc = _cay(tep)

    def khoa_mai(a, b):
        dem.append(1)
        raise PermissionError("đang bị khoá")

    monkeypatch.setattr(r.os, "rename", khoa_mai)
    with pytest.raises(r.ChuyenHong):
        _bo(noi, nhi, 2, "ghi_chu/a.md")
    assert len(dem) == r.SO_LAN_THU, "thử lại có giới hạn, không vòng mãi"
    assert _cay(tep) == truoc and dong_rac(bn) == [(tao_ma("rac", 1), "trong_rac")]
    assert not (noi.goc / "thung_rac" / bn / tao_ma("rac", 2)).exists()


def _khac_o(monkeypatch, r):
    def khac_o(a, b):
        raise OSError(errno.EXDEV, "khác ổ")

    monkeypatch.setattr(r.os, "rename", khac_o)
    monkeypatch.setattr(r, "_ngu", lambda giay: None)


@bai("T1.23", **NHAN_AN_TOAN)
def test_khac_o_thi_chep_kiem_du_roi_moi_bo_ban_cu(noi, bn, tep, nhi, tao_ma, monkeypatch):
    r = _rac()
    _khac_o(monkeypatch, r)
    truoc = _cay(tep / "tai_lieu")
    mon = _bo(noi, nhi, 1, "tai_lieu")
    assert not (tep / "tai_lieu").exists() and (mon.so_tep, mon.dung_luong) == (2, sum(map(len, truoc.values())))
    assert _cay(noi.goc / "thung_rac" / bn / tao_ma("rac", 1) / "tai_lieu") == truoc
    _bo(noi, nhi, 2, "ghi_chu/a.md")
    assert _cay(noi.goc / "thung_rac" / bn / tao_ma("rac", 2)) == {"a.md": "ghi chú a".encode()}
    r.lay_lai(noi, nhi, tao_ma("rac", 1), T0 + 1)
    assert _cay(tep / "tai_lieu") == truoc


@pytest.mark.parametrize("kieu", ["thieu_tep", "thieu_dung_luong"])
@bai("T1.23", **NHAN_AN_TOAN)
def test_ban_chep_thieu_thi_khong_bo_ban_cu(noi, bn, tep, nhi, tao_ma, dong_rac, monkeypatch, kieu):
    r = _rac()
    _khac_o(monkeypatch, r)
    that = shutil.copytree

    def chep_thieu(a, b, *them, **k):
        that(a, b, *them, **k)
        if os.fspath(a) != os.fspath(tep / "tai_lieu"):
            return  # lời gọi lồng của chính copytree cho thư mục con
        if kieu == "thieu_tep":
            os.remove(os.fspath(b) + "/con/x.bin")
        else:
            with open(os.fspath(b) + "/con/x.bin", "wb") as f:
                f.write(b"\x00" * 999)

    monkeypatch.setattr(r.shutil, "copytree", chep_thieu)
    truoc = _cay(tep)
    with pytest.raises(r.ChuyenHong):
        _bo(noi, nhi, 1, "tai_lieu")
    assert _cay(tep) == truoc, "bản cũ còn nguyên"
    assert not (noi.goc / "thung_rac" / bn / tao_ma("rac", 1)).exists(), "bản chép dở được dọn"
    assert dong_rac(bn) == []


# ---------- bộ não ----------


@bai("T1.23", **NHAN_234)
def test_xoa_bo_nao_thi_ca_thu_muc_vao_thung_rac_va_lay_lai_duoc(noi, bn, anh, nhi, quan_ly, tao_nguoi, so_vet,
                                                                 tao_ma, dong_rac):
    from kiem_thu.p01.rac.conftest import dung_bo_nao
    from loi.kho import mo
    from loi.kho.loi import KhongCoKho
    mo.mo_he_thong(noi, anh, tao=True).dong()
    hai = dung_bo_nao(noi, anh, 2)
    truoc = _cay(noi.goc / "bo_nao" / hai / "tep")
    r = _rac()
    mon = _bo(noi, anh, 1, hai, loai="bo_nao")
    assert (mon.loai, mon.bo_nao, mon.cho_cu, mon.han, mon.so_tep >= 5) == ("bo_nao", hai, hai, T0 + HAN, True)
    assert not (noi.goc / "bo_nao" / hai).exists() and (noi.goc / "bo_nao" / bn / "so.sqlite").is_file()
    assert _cay(noi.goc / "thung_rac" / hai / tao_ma("rac", 1) / hai / "tep") == truoc
    assert dong_rac(None) == [(tao_ma("rac", 1), "trong_rac")]
    with pytest.raises(KhongCoKho):
        mo.mo_so_bo_nao(noi, anh, hai)
    assert [m.ma for m in r.liet_ke_rac(noi, anh, so="he_thong")] == [tao_ma("rac", 1)]
    assert r.liet_ke_rac(noi, nhi, so="he_thong") == ()
    for ai in (nhi, quan_ly):  # thành viên và Quản lý của bộ não khác
        assert r.liet_ke_rac(noi, ai, so="he_thong") == ()
        with pytest.raises(TuChoi):
            r.lay_lai(noi, ai, tao_ma("rac", 1), T0 + 1, so="he_thong")
    quan_ly_hai = tao_nguoi("quan_ly", bo_nao=2, nguoi=5)  # Quản lý của chính bộ não bị xoá lấy lại được
    assert [m.ma for m in r.liet_ke_rac(noi, quan_ly_hai, so="he_thong")] == [tao_ma("rac", 1)]
    r.lay_lai(noi, quan_ly_hai, tao_ma("rac", 1), T0 + NGAY, so="he_thong")
    assert _cay(noi.goc / "bo_nao" / hai / "tep") == truoc
    mo.mo_so_bo_nao(noi, anh, hai).dong()
    # xoá lần nữa rồi để quá hạn: máy xoá hẳn, một dòng vết
    _bo(noi, anh, 2, hai, loai="bo_nao", luc=T0 + 2 * NGAY)
    kq = r.don_rac(noi, anh, so_vet, T0 + 2 * NGAY + HAN, so="he_thong")
    assert [m.ma for m in kq.da_don] == [tao_ma("rac", 2)] and len(so_vet.dong) == 1
    assert not (noi.goc / "thung_rac" / hai / tao_ma("rac", 2)).exists()
    assert not (noi.goc / "bo_nao" / hai).exists() and (noi.goc / "bo_nao" / bn / "so.sqlite").is_file()
    for sai in ("brain", "..", tao_ma("bo_nao", 9), tao_ma("nguoi", 1), ""):
        with pytest.raises((TuChoi, r.KhongCoMon)):
            _bo(noi, anh, 3, sai, loai="bo_nao")
