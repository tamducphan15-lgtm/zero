"""T1.23: xoá hội thoại, tệp, ghi chú thì vào thùng rác; người xoá lấy lại được trong 30 ngày; Quản lý thấy cả thùng
rác của bộ não; hết hạn thì máy xoá. Kèm: chuyển tệp có kiểm dung lượng và số tệp, thử lại có giới hạn khi bị khoá,
không xoá ra ngoài thùng rác, gọi hai lần không gấp đôi, chạy thử và giới hạn khối lượng của `don_rac`."""

import errno
import os
import shutil
import stat
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from dung.phu import bai
from loi.hop_dong.chung import NGAY, TuChoi

NHAN = dict(lat="1.7", ma=[], cau=[72], nguyen_ly=["P8"])
NHAN_85 = dict(lat="1.7", ma=[], cau=[72, 85], nguyen_ly=["P8"])
NHAN_234 = dict(lat="1.7", ma=[], cau=[72, 85, 234], nguyen_ly=["P8"])  # câu 234: ai lấy lại được một món
NHAN_244 = dict(lat="1.7", ma=[], cau=[72, 234, 244], nguyen_ly=["P8"])  # câu 244: cả một bộ não thì chỉ Chủ lấy lại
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


def _vet(so_vet) -> list:
    from kiem_thu.p01.rac.conftest import doc_vet
    return doc_vet(so_vet)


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
    assert (tep / "ghi_chu" / "a.md").is_file() and _vet(so_vet) == []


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
    assert (kq.da_don, kq.hong, kq.con_lai, _vet(so_vet)) == ((), (), 0, []), "chưa tới hạn thì không đụng"
    kq = r.don_rac(noi, anh, so_vet, T0 + HAN)
    assert [m.ma for m in kq.da_don] == [tao_ma("rac", 1), tao_ma("rac", 2)] and kq.hong == () and kq.con_lai == 0
    assert all((m.trang_thai, m.luc_xong) == ("da_don", T0 + HAN) for m in kq.da_don)
    assert not (noi.goc / "thung_rac" / bn / tao_ma("rac", 1)).exists()
    assert (noi.goc / "thung_rac" / bn / tao_ma("rac", 3) / "tai_lieu").is_dir(), "món chưa tới hạn còn nguyên"
    k = mo.mo_so_bo_nao(noi, anh, bn)
    assert k.nd.execute("SELECT ma FROM hoi_thoai ORDER BY ma").fetchall() == [(tao_ma("hoi_thoai", 1),),
                                                                             (tao_ma("hoi_thoai", 2),)]
    k.dong()
    assert [(v.loai, v.nguoi.loai, v.cua) for v in _vet(so_vet)] == [("xoa", "zero", "web")] * 2
    for vet, mon in zip(_vet(so_vet), kq.da_don):
        assert mon.ma in vet.noi_dung_da_che and mon.cho_cu in vet.noi_dung_da_che and mon.vet == vet.ma
        assert nhi.nguoi in vet.noi_dung_da_che
    assert so_vet.kiem_chuoi() is None
    assert dong_rac(bn) == [(tao_ma("rac", 1), "da_don"), (tao_ma("rac", 2), "da_don"), (tao_ma("rac", 3), "trong_rac")]
    assert r.don_rac(noi, anh, so_vet, T0 + HAN + 5).da_don == () and len(_vet(so_vet)) == 2, "gọi lại không gấp đôi"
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
    assert _vet(so_vet) == [] and [t for _, t in dong_rac(bn)] == ["trong_rac"] * 3, "chạy thử không xoá, không ghi"
    kq = r.don_rac(noi, anh, so_vet, T0 + 2 * HAN, toi_da=2)
    assert [m.ma for m in kq.da_don] == [tao_ma("rac", 1), tao_ma("rac", 2)] and kq.con_lai == 1
    assert len(_vet(so_vet)) == 2
    for sai in (0, -1, r.TRAN_MOT_LAN + 1, True, "2"):
        with pytest.raises(TuChoi):
            r.don_rac(noi, anh, so_vet, T0 + 2 * HAN, toi_da=sai)
    assert r.don_rac(noi, anh, so_vet, T0 + 2 * HAN).con_lai == 0 and len(_vet(so_vet)) == 3


@bai("T1.23", **NHAN_AN_TOAN)
def test_chi_viec_he_thong_mang_cap_chu_moi_don_duoc(noi, bn, tep, nhi, quan_ly, so_vet, tao_ma, dong_rac):
    _bo(noi, nhi, 1, "ghi_chu/a.md")
    for ai in (nhi, quan_ly):
        with pytest.raises(TuChoi):
            _rac().don_rac(noi, ai, so_vet, T0 + 2 * HAN)
    assert _vet(so_vet) == [] and dong_rac(bn) == [(tao_ma("rac", 1), "trong_rac")]


@bai("T1.23", **NHAN_AN_TOAN)
def test_khong_ghi_duoc_vet_thi_khong_xoa(noi, bn, tep, anh, nhi, so_vet, tao_ma, dong_rac, monkeypatch):
    from loi.vet.so import SoVetThat
    _bo(noi, nhi, 1, "ghi_chu/a.md")

    def hong(self, dong, luc):  # Sổ vết thật của đúng sổ đang dọn, nhưng lần ghi hỏng
        raise RuntimeError("sổ vết đang hỏng")

    monkeypatch.setattr(SoVetThat, "ghi", hong)
    kq = _rac().don_rac(noi, anh, so_vet, T0 + HAN)
    assert kq.da_don == () and [m for m, _ in kq.hong] == [tao_ma("rac", 1)]
    assert _cay(noi.goc / "thung_rac" / bn / tao_ma("rac", 1)) == {"a.md": "ghi chú a".encode()}
    assert dong_rac(bn) == [(tao_ma("rac", 1), "trong_rac")] and _vet(so_vet) == []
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
    assert len(_vet(so_vet)) == 1 and dong_rac(bn) == [(tao_ma("rac", 1), "trong_rac")]
    monkeypatch.setattr(r.shutil, "rmtree", that)
    kq = r.don_rac(noi, anh, so_vet, T0 + HAN + 1)
    assert [m.ma for m in kq.da_don] == [tao_ma("rac", 1)] and len(_vet(so_vet)) == 1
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


@bai("T1.23", **NHAN_244)
def test_xoa_bo_nao_thi_ca_thu_muc_vao_thung_rac_va_lay_lai_duoc(noi, bn, anh, nhi, quan_ly, tao_nguoi, mo_vet,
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
    # câu 244: cả một bộ não đã bỏ thì chỉ Chủ thấy và lấy lại; Quản lý của chính bộ não đó cũng không
    quan_ly_hai = tao_nguoi("quan_ly", bo_nao=2, nguoi=5)
    for ai in (nhi, quan_ly, quan_ly_hai, tao_nguoi("thanh_vien", bo_nao=2, nguoi=7),
               tao_nguoi("chi_hoi", bo_nao=2, nguoi=6), tao_nguoi("khach", bo_nao=2, nguoi=8)):
        with pytest.raises(TuChoi):
            r.liet_ke_rac(noi, ai, so="he_thong")
        with pytest.raises(TuChoi):
            r.lay_lai(noi, ai, tao_ma("rac", 1), T0 + 1, so="he_thong")
    assert not (noi.goc / "bo_nao" / hai).exists() and dong_rac(None) == [(tao_ma("rac", 1), "trong_rac")]
    r.lay_lai(noi, tao_nguoi("chu", bo_nao=2), tao_ma("rac", 1), T0 + NGAY, so="he_thong")  # anh, ở bộ não nào cũng được
    assert _cay(noi.goc / "bo_nao" / hai / "tep") == truoc
    mo.mo_so_bo_nao(noi, anh, hai).dong()
    # nửa sau câu 244: Quản lý vẫn lấy lại được tệp, ghi chú, chat trong bộ não của mình
    _bo(noi, tao_nguoi("thanh_vien", bo_nao=2, nguoi=7), 5, "ghi_chu/a.md", loai="ghi_chu")
    _bo(noi, tao_nguoi("thanh_vien", bo_nao=2, nguoi=7), 6, tao_ma("hoi_thoai", 1), loai="hoi_thoai")
    assert [m.ma for m in r.liet_ke_rac(noi, quan_ly_hai)] == [tao_ma("rac", 5), tao_ma("rac", 6)]
    for so in (5, 6):
        assert r.lay_lai(noi, quan_ly_hai, tao_ma("rac", so), T0 + NGAY + 1).trang_thai == "da_lay_lai"
    assert _cay(noi.goc / "bo_nao" / hai / "tep") == truoc
    # xoá lần nữa rồi để quá hạn: máy xoá hẳn, một dòng vết
    _bo(noi, anh, 2, hai, loai="bo_nao", luc=T0 + 2 * NGAY)
    so_vet = mo_vet(None)  # Sổ vết thật của kho hệ thống, sổ đang dọn
    kq = r.don_rac(noi, anh, so_vet, T0 + 2 * NGAY + HAN, so="he_thong")
    assert [m.ma for m in kq.da_don] == [tao_ma("rac", 2)] and len(_vet(so_vet)) == 1
    assert not (noi.goc / "thung_rac" / hai / tao_ma("rac", 2)).exists()
    assert not (noi.goc / "bo_nao" / hai).exists() and (noi.goc / "bo_nao" / bn / "so.sqlite").is_file()
    for sai in ("brain", "..", tao_ma("bo_nao", 9), tao_ma("nguoi", 1), ""):
        with pytest.raises((TuChoi, r.KhongCoMon)):
            _bo(noi, anh, 3, sai, loai="bo_nao")


# ---------- phiên nối 1.7c (bản sửa thiết kế số 5): sàn tầng kho, dòng `rac` không được tin, lối nối ----------


def _noi_thu_muc(tu, toi):
    """Lối nối thư mục `tu` trỏ vào `toi`, chỉ trong `tmp_path`."""
    if sys.platform == "win32":
        import _winapi
        _winapi.CreateJunction(str(toi), str(tu))
    else:
        os.symlink(toi, tu, target_is_directory=True)


def _go_noi(tu):
    os.rmdir(tu) if sys.platform == "win32" else os.unlink(tu)  # chỉ gỡ lối nối, không đụng đích


def _co_bang_rac(noi, anh, bn) -> bool:
    from loi.kho import mo
    k = mo.mo_so_bo_nao(noi, anh, bn)
    try:
        return bool(k.nd.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='rac'").fetchone())
    finally:
        k.dong()


@bai("T1.23", **NHAN)
def test_rac_py_khong_tu_tao_bang_rac_bang_do_buoc_doi_khuon_tao(noi, bn, tep, anh, nhi, so_vet, tao_ma):
    import ast
    from loi.kho import mo
    r = _rac()
    assert _co_bang_rac(noi, anh, bn), "bước đổi khuôn 0002 tạo bảng lúc mở sổ, trước mọi lời gọi của thùng rác"
    k = mo.mo_so_bo_nao(noi, anh, bn)
    k.nd.execute("DROP TABLE rac")  # sổ hỏng khuôn: thùng rác không được tự vá bằng cách tạo lại bảng
    k.dong()
    for goi in (lambda: _bo(noi, nhi, 1, "ghi_chu/a.md"), lambda: r.lay_lai(noi, nhi, tao_ma("rac", 1), T0),
                lambda: r.liet_ke_rac(noi, nhi), lambda: r.don_rac(noi, anh, so_vet, T0 + HAN)):
        with pytest.raises(Exception):
            goi()
    assert not _co_bang_rac(noi, anh, bn), "không hàm nào của thùng rác tạo lại bảng"
    assert (tep / "ghi_chu" / "a.md").is_file() and not noi.thung_rac.exists() and _vet(so_vet) == []
    nguon = Path(r.__file__).read_text(encoding="utf-8")
    chay_khuon = [n for n in ast.walk(ast.parse(nguon)) if isinstance(n, ast.Call)
                  and any(isinstance(a, ast.Name) and a.id == "_KHUON" for a in n.args)]
    assert chay_khuon == [], "không lời gọi nào chạy lệnh tạo bảng"
    assert "CREATE TABLE" not in nguon.upper() and not hasattr(r, "_KHUON"), "rac.py không còn lệnh tạo bảng"
    assert '"thung_rac"' not in nguon, "đường thùng rác lấy từ NoiDuLieu.thung_rac, không tự ghép"


@pytest.mark.parametrize("cap", ["khach", "chi_hoi", "thanh_vien", "quan_ly"])
@bai("T1.23", **NHAN_244)
def test_l5_nguoi_cua_bo_nao_mot_ke_ca_khach_khong_bo_duoc_thu_cua_bo_nao_hai(noi, bn, tep, anh, tao_nguoi, tao_ma,
                                                                             dong_rac, cap):
    """Đường người kiểm đã chạy (L5, ca 1): khách của bộ não một bỏ cả bộ não hai vào thùng rác."""
    from kiem_thu.p01.rac.conftest import dung_bo_nao
    from loi.kho import mo
    mo.mo_he_thong(noi, anh, tao=True).dong()
    hai = dung_bo_nao(noi, anh, 2)
    tep_hai = noi.goc / "bo_nao" / hai / "tep"
    truoc = (_cay(tep), _cay(tep_hai))
    ke = tao_nguoi(cap, bo_nao=1, nguoi=8)
    with pytest.raises(TuChoi):  # đúng lời gọi của người kiểm
        _bo(noi, ke, 1, hai, loai="bo_nao")
    with pytest.raises(TuChoi):  # bộ não mình đang ở cũng vậy: món loại bo_nao chỉ cấp chu bỏ được
        _bo(noi, ke, 2, bn, loai="bo_nao")
    for loai, cho_cu in (("tep", "tai_lieu"), ("ghi_chu", "ghi_chu/a.md"), ("hoi_thoai", tao_ma("hoi_thoai", 1))):
        with pytest.raises(TuChoi):  # tệp, ghi chú, chat của bộ não hai
            _bo(noi, ke, 3, cho_cu, loai=loai, bo_nao=hai)
    with pytest.raises(TuChoi):  # Quản lý của chính bộ não hai cũng không bỏ được cả bộ não
        _bo(noi, tao_nguoi("quan_ly", bo_nao=2, nguoi=5), 4, hai, loai="bo_nao")
    assert (_cay(tep), _cay(tep_hai)) == truoc and not noi.thung_rac.exists()
    assert (noi.goc / "bo_nao" / hai / "so.sqlite").is_file() and (noi.goc / "bo_nao" / bn / "so.sqlite").is_file()
    assert dong_rac(None) == [] and dong_rac(hai) == [] and dong_rac(bn) == []


@bai("T1.23", **NHAN_AN_TOAN)
def test_cap_khach_khong_bo_duoc_mon_nao_con_cap_chu_bo_duoc_mon_cua_bo_nao_khac(noi, bn, tep, anh, tao_nguoi, tao_ma,
                                                                                dong_rac):
    truoc = _cay(tep)
    khach = tao_nguoi("khach", nguoi=8)
    for so, (loai, cho_cu) in enumerate((("tep", "tai_lieu"), ("ghi_chu", "ghi_chu/a.md"),
                                         ("hoi_thoai", tao_ma("hoi_thoai", 1))), 1):
        for kw in ({}, dict(bo_nao=bn)):
            with pytest.raises(TuChoi):  # kể cả món do chính khách đó tạo, trong bộ não khách đang ở
                _bo(noi, khach, so, cho_cu, loai=loai, nguoi_tao=khach.nguoi, **kw)
    assert _cay(tep) == truoc and not noi.thung_rac.exists() and dong_rac(bn) == []
    mon = _bo(noi, tao_nguoi("chu", bo_nao=2), 5, "ghi_chu/a.md", bo_nao=bn)  # anh đang ở bộ não khác
    assert (mon.bo_nao, mon.trang_thai) == (bn, "trong_rac") and not (tep / "ghi_chu" / "a.md").exists()


def _ghi_tay(kho, dong: dict):
    kho.nd.execute(f"INSERT INTO rac ({', '.join(dong)}) VALUES ({', '.join('?' * len(dong))})", tuple(dong.values()))


def _dong_mau(tao_ma, nhi, bn, **sua) -> dict:
    return dict(ma=tao_ma("rac", 7), loai="tep", bo_nao=bn, cho_cu="x.txt", nguoi_tao=nhi.nguoi, nguoi_xoa=nhi.nguoi,
                luc_xoa=T0, han=T0 + HAN, trang_thai="trong_rac", so_tep=1, dung_luong=1) | sua


def _do_ngoai_thung_rac_cua_bo_nao(noi, anh, nhi, tao_ma):
    """Ngăn riêng của một người và một món trong thùng rác của bộ não hai: hai thứ dòng `rac` sửa tay nhắm tới."""
    from kiem_thu.p01.rac.conftest import dung_bo_nao
    hai = dung_bo_nao(noi, anh, 2)
    rieng = noi.goc / "rieng" / nhi.nguoi
    rieng.mkdir(parents=True)
    (rieng / "tri_nho.md").write_text("ngăn riêng của một người", encoding="utf-8")
    cua_hai = noi.thung_rac / hai / tao_ma("rac", 7)
    cua_hai.mkdir(parents=True)
    (cua_hai / "x.txt").write_text("món của bộ não hai", encoding="utf-8")
    return hai, lambda: (_cay(noi.goc / "rieng"), _cay(noi.thung_rac / hai))


@pytest.mark.parametrize("kieu", ["hai_cham_va_rieng", "bo_nao_khac", "loai_bo_nao", "cho_cu_khong_phai_ma"])
@bai("T1.23", **NHAN_AN_TOAN)
def test_l5_dong_rac_sua_tay_thi_don_rac_tu_choi_mon_do_khong_xoa_gi_ngoai_thung_rac(noi, bn, tep, anh, nhi, so_vet,
                                                                                    tao_ma, dong_rac, kieu):
    """Đường người kiểm đã chạy (L5, ca 2): dòng `rac` ghi tay có `bo_nao='..'`, `ma='rieng'` làm `don_rac` xoá hẳn
    cả thư mục `rieng\\`. Kèm ba kiểu sửa tay khác cùng họ."""
    from loi.kho import mo
    hai, chup = _do_ngoai_thung_rac_cua_bo_nao(noi, anh, nhi, tao_ma)
    _bo(noi, nhi, 1, "ghi_chu/a.md")  # một món thật, tới hạn cùng lúc: vẫn được dọn
    sua = {"hai_cham_va_rieng": dict(ma="rieng", bo_nao=".."), "bo_nao_khac": dict(bo_nao=hai),
           "loai_bo_nao": dict(loai="bo_nao", cho_cu=hai, bo_nao=hai),
           "cho_cu_khong_phai_ma": dict(loai="hoi_thoai", cho_cu="x' OR '1'='1")}[kieu]
    dong = _dong_mau(tao_ma, nhi, bn, **sua)
    k = mo.mo_so_bo_nao(noi, anh, bn)
    _ghi_tay(k, dong)
    k.dong()
    r, truoc = _rac(), chup()
    assert [m.ma for m in r.liet_ke_rac(noi, anh)] == [tao_ma("rac", 1)], "dòng không tin được thì không hiện"
    with pytest.raises(TuChoi):
        r.lay_lai(noi, anh, dong["ma"], T0 + 1)
    thu = r.don_rac(noi, anh, so_vet, T0 + HAN, chay_thu=True)
    assert [m.ma for m in thu.da_don] == [tao_ma("rac", 1)], "chạy thử cũng không kê món không tin được"
    kq = r.don_rac(noi, anh, so_vet, T0 + HAN)
    assert chup() == truoc, "ngăn riêng và thùng rác của bộ não khác còn nguyên"
    assert [m.ma for m in kq.da_don] == [tao_ma("rac", 1)] and [m for m, _ in kq.hong] == [dong["ma"]]
    assert len(_vet(so_vet)) == 1 and tao_ma("rac", 1) in _vet(so_vet)[0].noi_dung_da_che, "món bị từ chối không có vết"
    assert dict(dong_rac(bn))[dong["ma"]] == "trong_rac"
    k = mo.mo_so_bo_nao(noi, anh, bn)
    assert k.nd.execute("SELECT count(*) FROM hoi_thoai").fetchone() == (3,)
    k.dong()


@bai("T1.23", **NHAN_AN_TOAN)
def test_l5_dong_rac_sua_tay_o_so_he_thong_cung_khong_lam_don_rac_xoa_ra_ngoai(noi, bn, tep, anh, nhi, mo_vet, tao_ma,
                                                                             dong_rac):
    from loi.kho import mo
    hai, chup = _do_ngoai_thung_rac_cua_bo_nao(noi, anh, nhi, tao_ma)
    k = mo.mo_he_thong(noi, anh, tao=True)
    _ghi_tay(k, _dong_mau(tao_ma, nhi, "..", ma="rieng", loai="bo_nao", cho_cu=bn))
    _ghi_tay(k, _dong_mau(tao_ma, nhi, hai, loai="bo_nao", cho_cu=bn))  # bo_nao của dòng khác chỗ cũ
    _ghi_tay(k, _dong_mau(tao_ma, nhi, hai, ma=tao_ma("rac", 8), cho_cu="x.txt"))  # món loại tệp ở sổ hệ thống
    k.dong()
    r, truoc = _rac(), chup()
    assert r.liet_ke_rac(noi, anh, so="he_thong") == ()
    for ma_mon in ("rieng", tao_ma("rac", 7), tao_ma("rac", 8)):
        with pytest.raises(TuChoi):
            r.lay_lai(noi, anh, ma_mon, T0 + 1, so="he_thong")
    so_vet = mo_vet(None)  # Sổ vết thật của kho hệ thống, sổ đang dọn
    kq = r.don_rac(noi, anh, so_vet, T0 + HAN, so="he_thong")
    assert chup() == truoc and (noi.goc / "bo_nao" / bn / "so.sqlite").is_file() and (tep / "ghi_chu" / "a.md").is_file()
    assert kq.da_don == () and len(kq.hong) == 3 and _vet(so_vet) == []
    assert [t for _, t in dong_rac(None)] == ["trong_rac"] * 3


@pytest.mark.parametrize("cho_noi", ["tep", "thung_rac_cua_bo_nao", "thung_rac"])
@bai("T1.23", **NHAN_AN_TOAN)
def test_tep_hay_thung_rac_cua_bo_nao_la_loi_noi_thi_moi_ham_tu_choi_khong_chuyen_tep_nao(noi, bn, tep, anh, nhi, so_vet,
                                                                                         tao_ma, tmp_path, cho_noi):
    from loi.kho.loi import LoiKho
    r = _rac()
    _bo(noi, nhi, 1, "ghi_chu/b.md")
    that = {"tep": tep, "thung_rac_cua_bo_nao": noi.thung_rac / bn, "thung_rac": noi.thung_rac}[cho_noi]
    ngoai = tmp_path / "ngoai" / that.name
    ngoai.parent.mkdir()
    os.rename(that, ngoai)
    _noi_thu_muc(that, ngoai)  # thư mục thật nay nằm ngoài gốc dữ liệu, chỗ cũ là lối nối trỏ sang
    try:
        truoc = _cay(tmp_path / "ngoai")
        for goi in (lambda: _bo(noi, nhi, 2, "ghi_chu/a.md"), lambda: _bo(noi, nhi, 3, "tai_lieu"),
                    lambda: _bo(noi, nhi, 4, tao_ma("hoi_thoai", 1), loai="hoi_thoai"),
                    lambda: r.lay_lai(noi, nhi, tao_ma("rac", 1), T0 + 1), lambda: r.liet_ke_rac(noi, nhi),
                    lambda: r.don_rac(noi, anh, so_vet, T0 + HAN, chay_thu=True),
                    lambda: r.don_rac(noi, anh, so_vet, T0 + HAN)):
            with pytest.raises((TuChoi, LoiKho)):
                goi()
        assert _cay(tmp_path / "ngoai") == truoc, "không tệp nào bị chuyển, bị xoá qua lối nối"
        assert _vet(so_vet) == [] and (that.is_junction() or that.is_symlink()), "lối nối không bị gỡ để làm tiếp"
    finally:
        _go_noi(that)


@pytest.mark.parametrize("la", ["nguoi_xoa", "nguoi_tao"])
@bai("T1.23", **NHAN_234)
def test_chi_hoi_ma_la_nguoi_xoa_hay_nguoi_tao_thi_thay_va_lay_lai_duoc_mon_do(noi, bn, tep, nhi, cuong, tao_nguoi,
                                                                             tao_ma, dong_rac, la):
    chi_hoi = tao_nguoi("chi_hoi", nguoi=6)
    if la == "nguoi_xoa":
        _bo(noi, chi_hoi, 1, "ghi_chu/a.md", loai="ghi_chu", nguoi_tao=cuong.nguoi)
    else:
        _bo(noi, nhi, 1, "ghi_chu/a.md", loai="ghi_chu", nguoi_tao=chi_hoi.nguoi)
    _bo(noi, nhi, 2, "ghi_chu/b.md", loai="ghi_chu", nguoi_tao=cuong.nguoi)  # món của người khác: không thấy
    r = _rac()
    assert [m.ma for m in r.liet_ke_rac(noi, chi_hoi)] == [tao_ma("rac", 1)]
    with pytest.raises(TuChoi):
        r.lay_lai(noi, chi_hoi, tao_ma("rac", 2), T0 + 1)
    assert r.lay_lai(noi, chi_hoi, tao_ma("rac", 1), T0 + 1).trang_thai == "da_lay_lai"
    assert (tep / "ghi_chu" / "a.md").read_text(encoding="utf-8") == "ghi chú a"
    assert dong_rac(bn) == [(tao_ma("rac", 1), "da_lay_lai"), (tao_ma("rac", 2), "trong_rac")]


@bai("T1.23", **NHAN_AN_TOAN)
def test_don_mon_co_tep_chi_doc_thi_go_co_cua_tep_trong_thung_rac_roi_xoa(noi, bn, tep, anh, nhi, so_vet, tao_ma,
                                                                         dong_rac, monkeypatch):
    r = _rac()
    monkeypatch.setattr(r, "_ngu", lambda giay: None)
    ngoai = tep / "ghi_chu" / "b.md"
    for p in (tep / "tai_lieu" / "con" / "x.bin", tep / "ghi_chu" / "a.md", ngoai):
        os.chmod(p, stat.S_IREAD)
    try:
        _bo(noi, nhi, 1, "tai_lieu")
        _bo(noi, nhi, 2, "ghi_chu/a.md", loai="ghi_chu")
        kq = r.don_rac(noi, anh, so_vet, T0 + HAN)
        assert [m.ma for m in kq.da_don] == [tao_ma("rac", 1), tao_ma("rac", 2)] and kq.hong == ()
        assert not any((noi.thung_rac / bn).iterdir()) and len(_vet(so_vet)) == 2
        assert ngoai.read_text(encoding="utf-8") == "ghi chú b dài hơn"
        assert not ngoai.stat().st_mode & stat.S_IWRITE, "tệp ngoài thư mục của món còn nguyên cờ chỉ đọc"
    finally:
        for p in [ngoai, *(q for q in noi.goc.rglob("*") if q.is_file())]:
            os.chmod(p, stat.S_IWRITE | stat.S_IREAD)
