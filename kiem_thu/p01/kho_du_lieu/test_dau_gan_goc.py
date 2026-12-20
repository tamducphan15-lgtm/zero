"""Điểm M2 của lượt kiểm an toàn thứ hai, phần còn sót ở lát 1.6: dấu niêm của ngữ cảnh người gắn với GỐC dữ liệu của
Sổ người đã đóng nó. `tao_chia` và công cụ khôi phục `khoi_phuc_truoc_doi` từng gọi `can_nguoi` không đưa gốc rồi làm
thẳng trên tệp, nên Chủ của một gốc khác (ví dụ Chủ kho thử, vào từ Telegram) làm được hai việc đó trên gốc này.

Ngữ cảnh ở đây do Sổ người THẬT của từng gốc dựng (hàm giúp `dung_so` của lát 1.9), nên dấu là dấu thật, gắn gốc thật.
Mọi gốc nằm trong `tmp_path`."""

import dataclasses
import sqlite3

import pytest

from dung.phu import bai
from kiem_thu.p01.kho_du_lieu.test_kho_khoa import giu_chia_gia  # noqa: F401  chìa giả của bài, như tệp bài kho khoá
from kiem_thu.p01.nguoi.conftest import T0, dau, dung_so
from loi.hop_dong.chung import TuChoi
from loi.hop_dong.m1_nguoi import kiem_dau

NHAN = dict(lat="1.6", ma=["35.69"], cau=[11], nguyen_ly=["P6"])
LOI_GOC_KHAC = "gốc dữ liệu khác"


@pytest.fixture
def ba_goc(tmp_path):
    """Gốc thật `day` (có thư mục chìa ngoài gốc), và ba ngữ cảnh lạ có dấu thật: Chủ kho thử vào từ Telegram, Chủ
    kho thử tại máy, Chủ của một gốc thật khác. Chủ của ba gốc mang CÙNG mã (bộ sinh mã của bài đếm lại từ đầu)."""
    from loi.kho.noi import NoiDuLieu

    da_mo = []
    day, thu, khac = (dung_so(tmp_path / ten, la_thu, da_mo)
                      for ten, la_thu in (("may_day", False), ("may_thu", True), ("may_khac", False)))
    chia = tmp_path / "may_day" / "chia"
    chia.mkdir(mode=0o700)
    day.noi = NoiDuLieu(day.goc, chia)
    thu.so.them_cua_vao(thu.anh, thu.chu, "telegram", "chu-tele", T0)
    tu_tele = thu.so.nhan_dien("telegram", dau("chu-tele"), T0)
    day.la = {"Chủ kho thử, vào từ Telegram": tu_tele, "Chủ kho thử, ngồi tại máy": thu.anh,
              "Chủ của một gốc thật khác": khac.anh}
    day.goc_la = {"Chủ kho thử, vào từ Telegram": thu.noi.goc_that(), "Chủ kho thử, ngồi tại máy": thu.noi.goc_that(),
                  "Chủ của một gốc thật khác": khac.noi.goc_that()}
    for nc in day.la.values():
        assert (nc.cap, nc.nguoi) == ("chu", day.chu) and kiem_dau(nc) is nc
    yield day
    for kho in da_mo:
        kho.dong()


def _chup(*thu_muc):
    return {p.as_posix(): p.read_bytes() if p.is_file() else None
            for t in thu_muc for p in sorted(t.rglob("*")) if not p.name.endswith(("-wal", "-shm"))}


@bai("T1.16", **NHAN)
def test_M2_tao_chia_voi_ngu_canh_dong_dau_o_goc_khac_thi_tu_choi_khong_tep_nao_doi(ba_goc):
    from loi.kho import kho_khoa

    day, noi = ba_goc, ba_goc.noi
    truoc = _chup(day.goc, noi.thu_muc_chia)
    for cach, nc in day.la.items():  # chưa có kho khoá: người gốc khác không được biết cả điều đó, từ chối vì gốc
        with pytest.raises(TuChoi, match=LOI_GOC_KHAC):
            kho_khoa.tao_chia(noi, nc)
        assert _chup(day.goc, noi.thu_muc_chia) == truoc, cach
    kho_khoa.mo_kho_khoa(noi, day.anh, tao=True).dong()
    truoc = _chup(day.goc, noi.thu_muc_chia)
    for cach, nc in day.la.items():
        with pytest.raises(TuChoi, match=LOI_GOC_KHAC):
            kho_khoa.tao_chia(noi, nc)
        with pytest.raises(TuChoi, match=LOI_GOC_KHAC):
            kho_khoa.mo_kho_khoa(noi, nc)
        assert not noi.chia.exists() and _chup(day.goc, noi.thu_muc_chia) == truoc, cach
    kho_khoa.tao_chia(noi, day.anh)  # đối chứng: Chủ của đúng gốc này thì tạo được chìa
    assert noi.chia.is_file()


@bai("T1.16", **NHAN)
def test_M2_kho_khoa_dang_mo_bi_thay_o_nguoi_bang_ngu_canh_goc_khac_thi_khong_cat_khong_mo(ba_goc, tao_ma):
    """`KhoKhoa` xét lại người ở mỗi lần gọi; phép xét đó cũng phải so gốc của chính kho đang mở."""
    from loi.kho import kho_khoa

    day, noi = ba_goc, ba_goc.noi
    kho_khoa.mo_kho_khoa(noi, day.anh, tao=True).dong()
    kho_khoa.tao_chia(noi, day.anh)
    kk = kho_khoa.mo_kho_khoa(noi, day.anh)
    try:
        kk.cat(ma=tao_ma("khoa", 1), luc=T0, ket_noi="zalo_oa", gia_tri="sk-bi-mat-bia-cua-bai")
        that_kho, truoc = kk._kho, kk._nd.execute("SELECT * FROM khoa").fetchall()
        for cach, nc in day.la.items():
            gia = dataclasses.replace(that_kho, ma_nguoi=nc.nguoi, cap=nc.cap)  # `Kho` không còn ô ngữ cảnh (V3)
            with pytest.raises(TuChoi, match="do `mo.py` mở"):
                kho_khoa.KhoKhoa(gia, noi)
            kk._kho = gia  # gán đè ô kho của kho khoá đang mở
            try:
                for goi in (lambda: kk.mo(tao_ma("khoa", 1)), lambda: kk.soat(),
                            lambda: kk.cat(ma=tao_ma("khoa", 2), luc=T0, ket_noi="zalo_oa", gia_tri="sk-lot")):
                    with pytest.raises(TuChoi, match="do `mo.py` mở"):
                        goi()
            finally:
                kk._kho = that_kho
            # thay cả ô ma_nguoi LẪN ô goc sang gốc của ngữ cảnh lạ: phép so gốc tự nó qua, nên kho khoá chỉ nhận đúng
            # đối tượng `Kho` mà `mo.py` đã trả; bản chép nguyên ô cũng không
            for gia in (dataclasses.replace(that_kho, ma_nguoi=nc.nguoi, goc=day.goc_la[cach]), dataclasses.replace(that_kho)):
                with pytest.raises(TuChoi, match="do `mo.py` mở"):
                    kho_khoa.KhoKhoa(gia, noi)
                kk._kho = gia
                try:
                    for goi in (lambda: kk.mo(tao_ma("khoa", 1)), lambda: kk.soat(),
                                lambda: kk.cat(ma=tao_ma("khoa", 3), luc=T0, ket_noi="zalo_oa", gia_tri="sk-lot")):
                        with pytest.raises(TuChoi, match="do `mo.py` mở"):
                            goi()
                finally:
                    kk._kho = that_kho
            assert kk._nd.execute("SELECT * FROM khoa").fetchall() == truoc, cach
        assert kk.mo(tao_ma("khoa", 1)) == "sk-bi-mat-bia-cua-bai"
    finally:
        kk.dong()


@bai("T1.16", **NHAN)
def test_M2_khoi_phuc_truoc_doi_voi_ngu_canh_dong_dau_o_goc_khac_thi_tu_choi_khong_tep_nao_doi(ba_goc):
    from loi.kho import doi_khuon

    day, noi = ba_goc, ba_goc.noi
    tep = day.goc / "phu.sqlite"  # một tệp kho không ai đang mở, có sẵn bản trước bước 2
    for duong, chu in ((tep, "dang dung"), (tep.with_name("phu.sqlite.truoc-0002"), "truoc khi doi")):
        nd = sqlite3.connect(duong)
        nd.execute("CREATE TABLE a (x TEXT)")
        nd.execute("INSERT INTO a VALUES (?)", (chu,))
        nd.commit()
        nd.close()
    truoc = _chup(day.goc)
    for cach, nc in day.la.items():
        with pytest.raises(TuChoi, match=LOI_GOC_KHAC):
            doi_khuon.khoi_phuc_truoc_doi(noi, nc, tep, 2)
        assert _chup(day.goc) == truoc, cach
    giu = doi_khuon.khoi_phuc_truoc_doi(noi, day.anh, tep, 2)  # đối chứng: Chủ của đúng gốc này thì khôi phục được
    nd = sqlite3.connect(tep)
    assert nd.execute("SELECT x FROM a").fetchall() == [("truoc khi doi",)] and giu.is_file()
    nd.close()
