"""Phiên ngắn so gốc của lát 1.7 (lượt kiểm an toàn thứ hai): điểm M2 phần thùng rác, và điểm NÊN SỬA 4.

M2: dấu niêm của ngữ cảnh người gắn với GỐC dữ liệu của Sổ người đã đóng nó. Người kiểm đã chạy được: Chủ của một kho
thử bỏ rồi xoá hẳn một bộ não của gốc thật. Từ phiên 1.9f việc đó bị chặn ở lần mở sổ qua `mo`; bài này đòi bốn hàm của
thùng rác từ chối NGAY ở hàm của mình, trước khi mở sổ nào.

NÊN SỬA 4: `don_rac` từng nhận bất kỳ vật gì có hàm `ghi` làm Sổ vết, nên một vật giả làm món bị xoá hẳn mà không có
dòng vết thật nào.

Ngữ cảnh của bài M2 do Sổ người THẬT của từng gốc dựng (hàm giúp `dung_so` của lát 1.9). Mọi gốc nằm trong `tmp_path`."""

import dataclasses
from types import SimpleNamespace

import pytest

from dung.phu import bai
from kiem_thu.p01.rac.conftest import doc_vet, ma
from loi.hop_dong.chung import NGAY, TuChoi

NHAN_AN_TOAN = dict(lat="1.7", ma=[], cau=[72], nguyen_ly=["P8", "C5.8"])
NHAN_M2 = dict(lat="1.7", ma=[], cau=[11, 72], nguyen_ly=["P8", "C5.8"])
T0 = 1_800_000_000_000
HAN = 30 * NGAY
XA = T0 + 10 * 366 * NGAY  # giờ tương lai xa, như người kiểm đã đưa: mọi món đều quá hạn
LOI_GOC_KHAC = "gốc dữ liệu khác"


def _chup(goc):
    return {p.relative_to(goc).as_posix(): p.read_bytes() if p.is_file() else None
            for p in sorted(goc.rglob("*")) if not p.name.endswith(("-wal", "-shm"))}


@pytest.fixture
def ba_goc(tmp_path):
    """Gốc thật `day` có một tệp, một món đang ở thùng rác, và ba ngữ cảnh lạ có dấu thật: Chủ kho thử vào từ
    Telegram, Chủ kho thử tại máy, Chủ của một gốc thật khác. Chủ và bộ não của ba gốc mang CÙNG mã (bộ sinh mã của
    bài đếm lại từ đầu), là ca nặng hơn ca người kiểm chạy."""
    from kiem_thu.p01.nguoi.conftest import dau, dung_so
    from loi.hop_dong.m1_nguoi import kiem_dau
    from loi.kho import mo, rac
    from loi.vet.so import SoVetThat

    da_mo = []
    day, thu, khac = (dung_so(tmp_path / ten, la_thu, da_mo)
                      for ten, la_thu in (("may_day", False), ("may_thu", True), ("may_khac", False)))
    thu.so.them_cua_vao(thu.anh, thu.chu, "telegram", "chu-tele", T0)
    day.la = {"Chủ kho thử, vào từ Telegram": thu.so.nhan_dien("telegram", dau("chu-tele"), T0),
              "Chủ kho thử, ngồi tại máy": thu.anh, "Chủ của một gốc thật khác": khac.anh}
    for nc in day.la.values():
        assert (nc.cap, nc.nguoi, nc.bo_nao) == ("chu", day.chu, day.bo_nao) and kiem_dau(nc) is nc
    kho = mo.mo_so_bo_nao(day.noi, day.anh, day.bo_nao, tao=not day.noi.so_bo_nao(day.bo_nao).exists())
    da_mo.append(kho)
    kho.nd.execute("PRAGMA synchronous=OFF")
    day.kho_bn, day.vet_bn = kho, SoVetThat(kho, day.sinh)
    day.tep = day.goc / "bo_nao" / day.bo_nao / "tep"
    day.tep.mkdir(parents=True)
    for ten in ("a.md", "b.md"):
        (day.tep / ten).write_text(f"ghi chú {ten}", encoding="utf-8")
    rac.bo_vao_rac(day.noi, day.anh, ma=ma("rac", 1), loai="tep", cho_cu="a.md", nguoi_tao=day.chu, luc=T0)
    yield day
    for k in da_mo:
        k.dong()


def _dong_rac(day) -> tuple:
    cau = "SELECT ma, trang_thai, vet FROM rac ORDER BY ma"
    return (day.kho_bn.nd.execute(cau).fetchall(), day.so._kho.nd.execute(cau).fetchall(),
            len(doc_vet(day.vet_bn)), day.so._kho.nd.execute("SELECT COUNT(*) FROM vet").fetchone()[0])


@bai("T1.23", **NHAN_M2)
def test_M2_ngu_canh_dong_dau_o_goc_khac_bi_tu_choi_ngay_o_bon_ham_thung_rac_khong_mo_so_nao(ba_goc, monkeypatch):
    """Đường người kiểm đã chạy: Chủ kho thử bỏ một tệp thật, bỏ CẢ một bộ não thật, rồi `don_rac` với giờ tương lai
    xoá hẳn. Ở đây bốn hàm phải từ chối trước khi mở sổ nào: không tệp nào đổi, không dòng `rac` nào thêm."""
    from loi.kho import rac

    day, noi, bn = ba_goc, ba_goc.noi, ba_goc.bo_nao
    da_mo_so = []
    that_mo_so = rac._mo_so

    def ghi_lai(*a, **k):
        da_mo_so.append(a[2:])
        return that_mo_so(*a, **k)

    monkeypatch.setattr(rac, "_mo_so", ghi_lai)
    goi = {
        "bo_vao_rac, một tệp": lambda nc: rac.bo_vao_rac(noi, nc, ma=ma("rac", 2), loai="tep", cho_cu="b.md",
                                                         nguoi_tao=nc.nguoi, luc=T0),
        "bo_vao_rac, cả bộ não": lambda nc: rac.bo_vao_rac(noi, nc, ma=ma("rac", 3), loai="bo_nao", cho_cu=bn,
                                                            nguoi_tao=nc.nguoi, luc=T0),
        "lay_lai": lambda nc: rac.lay_lai(noi, nc, ma("rac", 1), T0 + 1),
        "lay_lai, sổ hệ thống": lambda nc: rac.lay_lai(noi, nc, ma("rac", 1), T0 + 1, so="he_thong"),
        "liet_ke_rac": lambda nc: rac.liet_ke_rac(noi, nc),
        "liet_ke_rac, sổ hệ thống": lambda nc: rac.liet_ke_rac(noi, nc, so="he_thong"),
        "don_rac, chạy thử": lambda nc: rac.don_rac(noi, nc, day.vet_bn, XA, chay_thu=True),
        "don_rac": lambda nc: rac.don_rac(noi, nc, day.vet_bn, XA),
        "don_rac, sổ hệ thống": lambda nc: rac.don_rac(noi, nc, day.so._so_vet, XA, so="he_thong"),
    }
    truoc, truoc_rac = _chup(day.goc), _dong_rac(day)
    assert truoc_rac[0] == [(ma("rac", 1), "trong_rac", None)] and truoc_rac[1] == []
    for ten, ham in goi.items():
        for cach, nc in day.la.items():
            with pytest.raises(TuChoi, match=LOI_GOC_KHAC):
                ham(nc)
            assert da_mo_so == [], (ten, cach, "bị từ chối ở hàm của thùng rác, trước khi mở sổ")
            assert _chup(day.goc) == truoc and _dong_rac(day) == truoc_rac, (ten, cach)
    # đối chứng: Chủ của đúng gốc này thì thấy món, và dọn được với Sổ vết thật của sổ đó
    assert [m.ma for m in rac.liet_ke_rac(noi, day.anh)] == [ma("rac", 1)]
    kq = rac.don_rac(noi, day.anh, day.vet_bn, XA)
    assert [m.ma for m in kq.da_don] == [ma("rac", 1)] and kq.hong == () and len(doc_vet(day.vet_bn)) == 1
    assert (day.tep / "b.md").is_file() and len(da_mo_so) == 2


@bai("T1.23", **NHAN_AN_TOAN)
def test_don_rac_chi_nhan_so_vet_that_tren_dung_so_dang_don_vat_gia_thi_tu_choi_khong_xoa(noi, bn, tep, anh, nhi,
                                                                                         mo_vet, tao_ma, dong_rac,
                                                                                         tmp_path):
    """Điểm NÊN SỬA 4, người kiểm đã chạy: ngữ cảnh cấp chu đưa một vật giả chỉ có hàm `ghi`, món bị xoá hẳn mà
    không dòng vết thật nào. Kèm mọi thứ gần giống Sổ vết thật mà không phải Sổ vết của đúng sổ đang dọn."""
    from kiem_thu.p01.rac.conftest import dung_bo_nao
    from loi.hop_dong.gia.m8_vet import SoVetGia
    from loi.kho import mo, rac
    from loi.kho.noi import NoiDuLieu
    from loi.vet.so import SoVetThat

    rac.bo_vao_rac(noi, nhi, ma=tao_ma("rac", 1), loai="tep", cho_cu="ghi_chu/a.md", nguoi_tao=nhi.nguoi, luc=T0)
    mo.mo_he_thong(noi, anh, tao=True).dong()
    hai = dung_bo_nao(noi, anh, 2)
    goc_khac = tmp_path / "du_lieu_khac"
    goc_khac.mkdir(mode=0o700)
    noi_khac = NoiDuLieu(goc_khac)
    assert dung_bo_nao(noi_khac, anh, 1) == bn  # gốc khác, bộ não CÙNG mã
    that = mo_vet(bn)
    da_goi = []

    def ghi_gia(dong, luc):
        da_goi.append(dong)
        return SimpleNamespace(ma=tao_ma("vet", 999))

    class LopCon(SoVetThat):
        def ghi(self, dong, luc):
            return ghi_gia(dong, luc)

    kho_con = mo.mo_so_bo_nao(noi, anh, bn)
    try:
        con = LopCon(kho_con, lambda bang: tao_ma(bang, 1))
        rong = object.__new__(SoVetThat)  # đúng kiểu nhưng không qua hàm dựng: không có kho nào
        kho_chep = object.__new__(SoVetThat)
        kho_chep.__dict__.update(vars(that), _kho=dataclasses.replace(that._kho))  # kho là bản chép, không do `mo` trả
        gia = {
            "vật giả chỉ có hàm ghi": SimpleNamespace(ghi=ghi_gia),
            "vật giả có cả ô kho thật": SimpleNamespace(ghi=ghi_gia, _kho=that._kho),
            "bản giả của hợp đồng": SoVetGia(lambda bang: tao_ma(bang, 1)),
            "lớp con của Sổ vết thật": con,
            "đúng kiểu, không có kho": rong,
            "đúng kiểu, kho là bản chép": kho_chep,
            "Sổ vết thật của kho hệ thống": mo_vet(None),
            "Sổ vết thật của bộ não khác": mo_vet(hai),
            "Sổ vết thật của bộ não cùng mã ở gốc khác": mo_vet(bn, noi=noi_khac),
        }
        truoc = _chup(noi.thung_rac)
        for ten, vat in gia.items():
            for them in ({}, {"chay_thu": True}):  # chạy thử cũng không nhận: lời "sẽ xoá" cũng cần sổ thật
                with pytest.raises(TuChoi, match="Sổ vết thật"):
                    rac.don_rac(noi, anh, vat, T0 + HAN, **them)
            assert _chup(noi.thung_rac) == truoc and dong_rac(bn) == [(tao_ma("rac", 1), "trong_rac")], ten
            assert dong_rac(bn, "vet") == [(None,)] and doc_vet(that) == [] and da_goi == [], ten
        with pytest.raises(TuChoi, match="Sổ vết thật"):  # dọn sổ hệ thống thì Sổ vết của một bộ não cũng không
            rac.don_rac(noi, anh, that, T0 + HAN, so="he_thong")
        # Sổ vết thật bị gắn đè hàm `ghi` trên đối tượng: dòng vết vẫn đi vào sổ thật, hàm gắn đè không được gọi
        that.ghi = ghi_gia
        kq = rac.don_rac(noi, anh, that, T0 + HAN)
        assert [m.ma for m in kq.da_don] == [tao_ma("rac", 1)] and kq.hong == () and da_goi == []
        (vet,) = doc_vet(that)
        assert tao_ma("rac", 1) in vet.noi_dung_da_che and kq.da_don[0].vet == vet.ma and that.kiem_chuoi() is None
    finally:
        kho_con.dong()
