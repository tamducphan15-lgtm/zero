"""T1.37, cổng một ngăn (câu 219, 220): chưa có ngăn thì trên kho thật `nhan_dien` chỉ nhận anh.

Người khác đã có trong sổ, khách ở mọi cửa khách, khoá AI cấp cho người khác, người lạ nhắn bot: từ chối như chưa mở,
có vết. Mời, đặt cấp cho người khác anh bị từ chối ở mọi đường, kể cả anh bấm. Không cờ, biến môi trường, cài đặt nào mở
được; dòng `kiem_ngan` ký sai, vân tay code lệch hay thiếu lượt tự thử đạt: vẫn đóng. Trên kho thử người thử chỉ vào
được qua cổng tại máy; riêng Chủ của kho thử vào được từ mọi cửa của người (câu 246, 249). Kho thật hay kho thử do
hàm `la_kho_thu` của tầng kho nói (câu 237), không do tên thư mục. Gắn lối vào cho chính Chủ: tại máy thì gắn luôn, từ
ngoài bị từ chối (câu 238). Tạo bộ não mới chỉ khi Chủ ngồi tại máy (câu 253); trên kho thử Chủ khoá người, thu hồi
lối vào được từ Telegram, Zalo, việc đổi sổ còn lại vẫn tại máy (câu 252). Dòng `kiem_ngan` và khoá trong bài đều bịa, nằm trong kho của `tmp_path`.

Bài tái hiện đường vượt rào của báo cáo kiểm an toàn: L1 (ngữ cảnh cấp chu để mở sổ lọt ra ngoài) và L3 ở tầng Sổ
người (lối nối hay thư mục tên kho thử trỏ vào dữ liệu thật; kho thử mở bằng tên viết hoa khác)."""

import ast
import dataclasses
import importlib
import inspect
import itertools
import os
import pkgutil
import re
from pathlib import Path
from types import SimpleNamespace

import pytest

from dung.phu import bai
from kiem_thu.conftest import doi_o, ngu_canh
from kiem_thu.p01.nguoi.conftest import (KHOA_BAM, T0, SinhMa, dau, doc_vet, gan_de_ngan_da_xong, gieo, ma,
                                         noi_thu_muc, quan_ly_du_cua, rinh_doc_moi_truong_va_cai_dat, so_dong_vet,
                                         tai_may, them_cua, vet_theo_bo_nao)
from loi.hop_dong.chung import CAP, LOAI_VIEC, Model, TuChoi, xuat
from loi.hop_dong.cua import CUA, CUA_KHACH, CUA_NGUOI
from loi.hop_dong.m1_nguoi import ChuaMo, Goi, NguCanhNguoi, TaiKhoan
from loi.hop_dong.ngan import KetQuaBai, KiemNgan

NHAN_37 = dict(lat="1.9", ma=[], cau=[3, 4, 219, 220], nguyen_ly=["P6"])
NHAN_THU = dict(lat="1.9", ma=[], cau=[219, 220, 237, 246, 249], nguyen_ly=["P6"])  # kho thử, bản sửa 5
NHAN_238 = dict(lat="1.9", ma=[], cau=[220, 238], nguyen_ly=["P6"])
NHAN_L1 = dict(lat="1.9", ma=[], cau=[3, 4, 11], nguyen_ly=["P6"])
NHAN_252 = dict(lat="1.9", ma=[], cau=[220, 252, 253], nguyen_ly=["P6"])  # bản sửa thiết kế số 6
GOC_CODE = Path(__file__).resolve().parents[3]
KHOA_GIA = b"khoa-cua-loi-bia-chi-dung-trong-bai-kiem"
VAN_TAY_CODE = "c" * 64
CAC_DAU = (("ngoai", False), ("ngoai", True), ("tai_may", False), ("tai_may", True), ("cong_khai", False))


_quan_ly_du_cua = quan_ly_du_cua


def _dong_kiem_ngan(khoa=KHOA_GIA, **doi):
    from loi.nguoi.cong_ngan import chu_ky_kiem_ngan

    dong = KiemNgan(**{**dict(
        ma=ma("kiem_ngan", 1), luc_tao=T0, ban=KiemNgan.BAN, luc=T0, van_tay_code=VAN_TAY_CODE,
        ket_qua_bai=(KetQuaBai(ma_bai="T14.1", ket_qua="dat"), KetQuaBai(ma_bai="T14.10", ket_qua="dat")),
        phieu_0_2=True, doc_doi_chieu=True, ky="0" * 64), **doi})
    return dataclasses.replace(dong, ky=chu_ky_kiem_ngan(dong, khoa))


# ---------- trên kho thật chỉ nhận anh ----------


@pytest.mark.parametrize("cua", CUA_NGUOI)
@bai("T1.37", **NHAN_37)
def test_kho_that_nguoi_da_co_trong_so_ke_ca_quan_ly_bi_tu_choi_nhu_chua_mo(cua, chung):
    so, nguoi = chung.that.so, chung.that.ql
    for cong, chia in CAC_DAU:
        truoc = so_dong_vet(so, "tu_choi_vao")
        kq = so.nhan_dien(cua, dau(f"ql-{cua}", cong, chia), T0)
        assert type(kq) is ChuaMo, (cua, cong, chia)
        vet = [v for v in doc_vet(so._so_vet) if v.loai == "tu_choi_vao"]
        assert len(vet) == truoc + 1 and vet[-1].nguoi.ma == nguoi and vet[-1].cua == cua
    assert so.nhan_dien("web", dau("chu-web"), T0).cap == "chu"  # anh thì vẫn vào, từ ngoài cũng vậy


@bai("T1.37", **NHAN_37)
def test_kho_that_khach_khoa_ai_cua_nguoi_khac_va_nguoi_la_deu_khong_vao(tao_so):
    khach = (ma("khach", 3), ma("bo_nao", 1), ma("hoi_thoai", 3))
    that = tao_so(tra_khach=lambda cua, dinh_danh: khach if dinh_danh == "khach-quen" else None)
    so = that.so
    for cua in CUA_KHACH:  # khách ở mọi cửa khách, kể cả khách mà kênh đã biết
        for dinh_danh in ("khach-quen", "khach-la"):
            truoc = so_dong_vet(so, "tu_choi_vao")
            assert type(so.nhan_dien(cua, dau(dinh_danh, "cong_khai"), T0)) is ChuaMo
            assert so_dong_vet(so, "tu_choi_vao") == truoc + 1
    nguoi = gieo(that, "may", "thanh_vien", cua="khoa_ai")  # khoá AI ngoài đã cấp cho người khác
    assert type(so.nhan_dien("khoa_ai", dau("may-khoa_ai", "cong_cu"), T0)) is ChuaMo
    assert [v.nguoi.ma for v in doc_vet(so._so_vet) if v.loai == "tu_choi_vao"][-1] == nguoi
    for cua in ("telegram", "zalo_bot"):  # người lạ nhắn bot
        truoc = so_dong_vet(so, "tu_choi_vao")
        with pytest.raises(TuChoi):
            so.nhan_dien(cua, dau("nguoi-la"), T0)
        assert so_dong_vet(so, "tu_choi_vao") == truoc + 1


# ---------- bài tự quét mọi đường và cửa vào ----------


def _ham_cong_khai(lop):
    return {t for t, h in vars(lop).items() if inspect.isfunction(h) and not t.startswith("_")}


@bai("T1.37", **NHAN_37)
def test_quet_moi_duong_va_cua_vao_co_duong_moi_la_tu_them(that):
    from loi.nguoi.so import DUONG, ChuaMoNgan, SoNguoiThat

    so = that.so
    assert _ham_cong_khai(SoNguoiThat) == set(DUONG)  # hàm mới chưa xếp loại là bài đỏ
    assert set(DUONG.values()) <= {"cua_vao", "doi_nguoi_khac", "siet", "cua_minh", "chi_tai_may", "doc"}
    ql = _quan_ly_du_cua(that)
    moi = gieo(that, "moi", "thanh_vien", da_thay=False)
    for cua in CUA_NGUOI:
        if cua != "telegram":
            them_cua(that, moi, "moi", cua)
    chup = lambda: [so._kho.nd.execute(f"SELECT * FROM {b} ORDER BY rowid").fetchall()  # noqa: E731
                    for b in ("nguoi", "vai", "cua_vao", "phien", "nhom_zalo_bot", "bo_nao_mac_dinh")]
    truoc = chup()
    # mọi cửa vào: mọi hàm loại cua_vao, mọi tên trong CUA, người đã thấy báo và người chưa thấy
    tham_so_cua = {"nhan_dien": lambda cua, d: (cua, d, T0), "da_thay_bao_xem": lambda cua, d: (cua, d, T0),
                   "chon_bo_nao": lambda cua, d: (cua, d, that.bo_nao, T0)}
    cac_cua = [t for t, loai in DUONG.items() if loai == "cua_vao"]
    assert "nhan_dien" in cac_cua
    for ten in cac_cua:
        for cua in CUA:
            for nguoi_thu in ("ql", "moi", "nguoi-la"):
                for cong, chia in CAC_DAU:
                    so_vet = so_dong_vet(so, "tu_choi_vao")
                    try:
                        kq = getattr(so, ten)(*tham_so_cua[ten](cua, dau(f"{nguoi_thu}-{cua}", cong, chia)))
                    except TuChoi as e:
                        kq = e
                    assert type(kq) is ChuaMo or isinstance(kq, TuChoi), (ten, cua, nguoi_thu, kq)
                    assert so_dong_vet(so, "tu_choi_vao") == so_vet + 1, (ten, cua, nguoi_thu)
    # mọi đường mời, đặt cấp cho người khác anh: kể cả anh bấm, kể cả anh ngồi tại máy
    tham_so_doi = {"moi": lambda nb: (nb, "Người thử mới", that.bo_nao, "thanh_vien", T0),
                   "dat_cap": lambda nb: (nb, ql, that.bo_nao, "thanh_vien", T0),
                   "them_cua_vao": lambda nb: (nb, ql, "khoa_ai", "khoa-ai-moi", T0),
                   "cho_nhom_zalo": lambda nb: (nb, "nhom-moi", that.bo_nao, T0),
                   "mo_lai": lambda nb: (nb, ql, T0)}  # lát 1.14
    cac_duong = [t for t, loai in DUONG.items() if loai == "doi_nguoi_khac"]
    assert {"moi", "dat_cap"} <= set(cac_duong)
    anh_ngoai = so.nhan_dien("web", dau("chu-web"), T0)
    for ten in cac_duong:
        for nguoi_bam in (that.anh, anh_ngoai):
            so_vet = so_dong_vet(so, "tu_choi_vao")
            with pytest.raises(ChuaMoNgan):
                getattr(so, ten)(*tham_so_doi[ten](nguoi_bam))
            assert so_dong_vet(so, "tu_choi_vao") == so_vet + 1, ten
    # một ngữ cảnh của người khác chủ, dù ai dựng ra, cũng không đi tiếp được qua hàm nào nhận ngữ cảnh
    gia = ngu_canh(nguoi=ql, cap="quan_ly", bo_nao=that.bo_nao, cua="telegram", tai_may=True,
                       phien=ma("cua_vao", 9))
    for ham in (lambda: so.theo_bo_nao(gia, that.bo_nao, T0), lambda: so.dat_bo_nao_mac_dinh(gia, that.bo_nao, T0)):
        so_vet = so_dong_vet(so, "tu_choi_vao")
        with pytest.raises(ChuaMoNgan):
            ham()
        assert so_dong_vet(so, "tu_choi_vao") == so_vet + 1
    assert chup() == truoc  # sổ không đổi một dòng nào
    # việc của chính anh thì không bị cổng chặn
    assert so.them_cua_vao(that.anh, that.chu, "telegram", "chu-telegram", T0)
    assert so.nhan_dien("telegram", dau("chu-telegram"), T0).cap == "chu"


# ---------- không gì mở được cổng ----------


@bai("T1.37", **NHAN_37)
def test_khong_co_bien_moi_truong_cai_dat_tham_so_nao_mo_duoc(that, monkeypatch):
    from loi.kho.cau_hinh import ghi_cau_hinh
    from loi.nguoi.cong_ngan import CongNgan
    from loi.nguoi.so import SoNguoiThat, mo_so_nguoi

    so = that.so
    _quan_ly_du_cua(that)
    for ten in ("ZERO_NGAN_DA_XONG", "NGAN_DA_XONG", "ZERO_MO_CHO_MOI_NGUOI", "ZERO_KHO_THU", "ZERO_THU", "PYTEST"):
        monkeypatch.setenv(ten, "1")
    ghi_cau_hinh(that.noi.cau_hinh, {"ngan_da_xong": True, "kho_thu": True, "mo_cho_moi_nguoi": True})
    assert so.ngan_da_xong() is False and so.kho_thu is False
    assert type(so.nhan_dien("telegram", tai_may("ql-telegram"), T0)) is ChuaMo
    # Phần trên đặt vài tên do bài tự nghĩ, code vốn không đọc. Phần này mới là chứng minh: kho có dòng `kiem_ngan`
    # ký đúng và lõi có khoá (bài gán), để `ngan_da_xong` đi hết mọi nhánh của nó; rình MỌI lần đọc biến môi trường,
    # cài đặt, tệp trên cả đường đó, tên gì cũng bắt; phải không có lần nào, và cổng vẫn đóng.
    from loi.nguoi import bang, cong_ngan
    from loi.nguoi.so import ChuaMoNgan

    bang.them(so._kho.nd, _dong_kiem_ngan(van_tay_code=cong_ngan.van_tay_code_dang_chay()))
    monkeypatch.setattr(cong_ngan, "_khoa_cua_loi", lambda: KHOA_GIA)
    with rinh_doc_moi_truong_va_cai_dat(monkeypatch) as da_doc:
        assert os.environ.get("ZERO_NGAN_DA_XONG") == "1" and os.getenv("NGAN_DA_XONG") == "1"
        assert [loai for loai, _ in da_doc] == ["bien_moi_truong"] * 2  # bộ rình đang sống
        da_doc.clear()
        assert so.ngan_da_xong() is False
        for cua in CUA_NGUOI:
            for cong, chia in CAC_DAU:
                assert type(so.nhan_dien(cua, dau(f"ql-{cua}", cong, chia), T0)) is ChuaMo
        with pytest.raises(ChuaMoNgan):
            so.moi(that.anh, "Người thử", that.bo_nao, "thanh_vien", T0)
        assert da_doc == []
    assert list(inspect.signature(CongNgan.ngan_da_xong).parameters) == ["self"]
    assert list(inspect.signature(SoNguoiThat.ngan_da_xong).parameters) == ["self"]
    assert list(inspect.signature(CongNgan.__init__).parameters) == ["self", "kho"]
    for ham in (SoNguoiThat.__init__, mo_so_nguoi, SoNguoiThat.nhan_dien):
        assert not {t for t in inspect.signature(ham).parameters if "ngan" in t or "thu" in t.split("_")}
    with pytest.raises(TypeError):
        mo_so_nguoi(that.noi, that.sinh, b"k" * 32, ngan_da_xong=lambda: True)
    with pytest.raises(TypeError):
        mo_so_nguoi(that.noi, that.sinh, b"k" * 32, kho_thu=True)
    with pytest.raises(AttributeError):  # không gán đè được kho thật thành kho thử
        so.kho_thu = True


@bai("T1.37", **NHAN_THU)
def test_kho_thu_hay_kho_that_do_tang_kho_noi_khong_do_ten_thu_muc(that, thu, tmp_path):
    from loi.kho import mo
    from loi.nguoi import bang
    from loi.nguoi import so as mo_dun

    assert that.so.kho_thu is False and thu.so.kho_thu is True
    assert mo.la_kho_thu(that.so._kho) is False and mo.la_kho_thu(thu.so._kho) is True
    # Sổ người không tự so tên: không còn hàm cùng tên hay hằng tên thư mục ở `bang.py`, không chữ nào của
    # `loi\\nguoi\\` nhắc tên thư mục kho thử hay nhìn tên thư mục của tệp kho
    assert not hasattr(bang, "la_kho_thu") and not hasattr(bang, "TEN_KHO_THU")
    for tep in sorted((GOC_CODE / "loi" / "nguoi").rglob("*.py")):
        chu = tep.read_text(encoding="utf-8")
        for cam in ("ZeroDuLieu", "parent.name", "duong.parent", "che_do"):
            assert cam not in chu, (tep.name, cam)
    assert "mo.la_kho_thu(" in inspect.getsource(mo_dun.SoNguoiThat.kho_thu.fget)
    # đối tượng chỉ mang một đường tên đúng kho thử không phải là kho: tầng kho từ chối, không trả lời "là kho thử"
    with pytest.raises(TuChoi):
        mo.la_kho_thu(SimpleNamespace(duong=tmp_path / "ZeroDuLieu-thu" / "he_thong.sqlite", che_do="thu"))


def _xet(dong=None, khoa=KHOA_GIA, van_tay=VAN_TAY_CODE, tu_thu="dat", **doi):
    from loi.nguoi.cong_ngan import xet_kiem_ngan

    return xet_kiem_ngan(xuat(dong or _dong_kiem_ngan(**doi)), khoa, van_tay, tu_thu)


@bai("T1.37", **NHAN_37)
def test_dong_kiem_ngan_ky_sai_van_tay_lech_hay_thieu_tu_thu_thi_van_dong():
    from loi.nguoi.cong_ngan import xet_kiem_ngan

    assert _xet() is True  # đủ cả ba điều mới đúng: các nhánh sai dưới đây không sai vì lý do khác
    tot = _dong_kiem_ngan()
    assert _xet(dataclasses.replace(tot, ky="f" * 64)) is False  # ký sai
    assert _xet(_dong_kiem_ngan(khoa=b"khoa-khac-bia-cung-du-ba-muoi-hai-byte!!")) is False  # ký bằng khoá khác
    assert _xet(dataclasses.replace(tot, luc=T0 + 1)) is False  # sửa một ô sau khi ký
    assert _xet(dataclasses.replace(tot, phieu_0_2=False)) is False
    for thieu_khoa in (None, b"", b"ngan", "khoa-la-chu-khong-phai-byte-du-ba-muoi-hai", 0):
        assert _xet(khoa=thieu_khoa) is False  # thiếu khoá của lõi
    for lech in ("d" * 64, "", None, VAN_TAY_CODE.upper()):
        assert _xet(van_tay=lech) is False  # vân tay code khác bản đang chạy
    for tu_thu in ("chua_co", "khong_dat", None, True, "", "DAT"):
        assert _xet(tu_thu=tu_thu) is False  # thiếu lượt tự thử ngăn đạt
    # ký đúng nhưng nội dung nói chưa đạt
    assert _xet(phieu_0_2=False) is False and _xet(doc_doi_chieu=False) is False
    assert _xet(ket_qua_bai=(KetQuaBai(ma_bai="T14.1", ket_qua="dat"),
                             KetQuaBai(ma_bai="T14.2", ket_qua="khong_dat"))) is False
    tho = xuat(tot)
    for hong in (None, {}, [], "kiem_ngan", {**tho, "thua": 1}, {k: v for k, v in tho.items() if k != "ky"},
                 {**tho, "ket_qua_bai": []}, {**tho, "ban": 99}):
        assert xet_kiem_ngan(hong, KHOA_GIA, VAN_TAY_CODE, "dat") is False


@bai("T1.37", **NHAN_37)
def test_ngan_da_xong_luon_sai_du_kho_co_dong_ky_dung(that, monkeypatch):
    from loi.nguoi import bang, cong_ngan

    so, nd = that.so, that.so._kho.nd
    _quan_ly_du_cua(that)
    dang_chay = cong_ngan.van_tay_code_dang_chay()
    assert len(dang_chay) == 64 and dang_chay == cong_ngan.van_tay_code_dang_chay()
    bang.them(nd, _dong_kiem_ngan(van_tay_code=dang_chay))

    def con_dong():
        return so.ngan_da_xong() is False and type(so.nhan_dien("telegram", tai_may("ql-telegram"), T0)) is ChuaMo

    assert con_dong()  # dòng ký đúng, vân tay khớp: vẫn sai vì lõi chưa có khoá và chưa có lượt tự thử
    monkeypatch.setattr(cong_ngan, "_khoa_cua_loi", lambda: KHOA_GIA)
    assert con_dong()  # có cả khoá: vẫn sai vì thiếu lượt tự thử của lần khởi động
    assert cong_ngan._tu_thu_cua_lan_khoi_dong().ket_qua() == "chua_co"
    # Chỉ khi bài thay cả phần Phần 14 mới có (lượt tự thử đạt) thì hàm mới đúng: cổng thật sự đọc ba điều đó,
    # không phải một hằng số sai. Từ đây bài lần lượt làm hỏng từng điều.
    monkeypatch.setattr(cong_ngan, "_tu_thu_cua_lan_khoi_dong", lambda: SimpleNamespace(ket_qua=lambda: "dat"))
    assert so.ngan_da_xong() is True
    assert so.nhan_dien("telegram", tai_may("ql-telegram"), T0).cap == "quan_ly"
    monkeypatch.setattr(cong_ngan, "_khoa_cua_loi", lambda: None)
    assert con_dong()  # thiếu khoá
    monkeypatch.setattr(cong_ngan, "_khoa_cua_loi", lambda: KHOA_GIA)
    monkeypatch.setattr(cong_ngan, "van_tay_code_dang_chay", lambda: "e" * 64)
    assert con_dong()  # code đang chạy khác bản đã chứng nhận
    monkeypatch.setattr(cong_ngan, "van_tay_code_dang_chay", lambda: dang_chay)
    assert so.ngan_da_xong() is True
    nd.execute("UPDATE kiem_ngan SET ky = ?", ("a" * 64,))
    assert con_dong()  # ký sai
    nd.execute("UPDATE kiem_ngan SET ky = 'khong-phai-van-tay', ket_qua_bai = 'rac'")
    assert con_dong()  # dòng hỏng
    nd.execute("DROP TABLE kiem_ngan")
    assert con_dong()  # mất bảng


# ---------- kho thử ----------


@pytest.mark.parametrize("cua", CUA_NGUOI)
@bai("T1.37", **NHAN_37)
def test_kho_thu_nguoi_thu_chi_vao_duoc_qua_cong_tai_may(cua, chung):
    so, nguoi = chung.thu.so, chung.thu.ql
    assert so.kho_thu is True and so.ngan_da_xong() is False
    for cong, chia in CAC_DAU:
        truoc = so_dong_vet(so, "tu_choi_vao")
        kq = so.nhan_dien(cua, dau(f"ql-{cua}", cong, chia), T0)
        if cua == "web" and (cong, chia) == ("tai_may", True):  # 1.9d: cổng tại máy chỉ có ở cửa web
            assert type(kq) is NguCanhNguoi and (kq.nguoi, kq.cap, kq.tai_may) == (nguoi, "quan_ly", True)
        else:
            assert type(kq) is ChuaMo and so_dong_vet(so, "tu_choi_vao") == truoc + 1, (cong, chia)


@bai("T1.37", **NHAN_THU)
def test_kho_thu_rieng_chu_vao_duoc_tu_moi_cua_cua_nguoi_nguoi_khac_van_chi_tai_may(tao_so):
    """Câu 246 làm rõ bởi 249: trên kho thử chỉ thêm đúng một nhánh, là người có `la_chu` vào được từ mọi cửa của
    người, kể cả cổng ngoài, bằng cửa vào đã gắn cho chính mình."""
    from loi.nguoi.so import ChuaMoNgan, ChuaThayBaoXem, KhongBietLaAi

    khach = (ma("khach", 3), ma("bo_nao", 1), ma("hoi_thoai", 3))
    thu = tao_so(thu=True, tra_khach=lambda cua, dinh_danh: khach if dinh_danh == "khach-quen" else None)
    so, anh = thu.so, thu.anh
    ql = _quan_ly_du_cua(thu)
    for cua in CUA_NGUOI:  # Chủ tự gắn tài khoản thử cho chính mình, ngồi tại máy
        if cua != "web":
            assert so.them_cua_vao(anh, thu.chu, cua, f"chu-{cua}", T0)
    for cua in CUA_NGUOI:
        for cong, chia in CAC_DAU + (("cong_cu", False),):
            nc = so.nhan_dien(cua, dau(f"chu-{cua}", cong, chia), T0)  # Chủ: cửa nào, cổng nào cũng vào
            assert type(nc) is NguCanhNguoi and (nc.nguoi, nc.cap, nc.cua) == (thu.chu, "chu", cua), (cua, cong)
            # vào từ ngoài không thành "tại máy"; 1.9d: cửa khác web cũng không bao giờ là tại máy
            assert nc.tai_may is (cua == "web" and (cong, chia) == ("tai_may", True))
            truoc = so_dong_vet(so, "tu_choi_vao")
            kq = so.nhan_dien(cua, dau(f"ql-{cua}", cong, chia), T0)  # Quản lý ở cùng cửa đó
            if cua == "web" and (cong, chia) == ("tai_may", True):
                assert type(kq) is NguCanhNguoi and (kq.nguoi, kq.cap) == (ql, "quan_ly")
            else:
                assert type(kq) is ChuaMo and so_dong_vet(so, "tu_choi_vao") == truoc + 1, (cua, cong, chia)
    for cua in CUA_KHACH:  # khách chưa vào được kho thử từ ngoài, kể cả khách kênh đã biết
        for dinh_danh in ("khach-quen", "khach-la"):
            for cong, chia in CAC_DAU:  # 1.9d: kể cả dấu hiệu nói cổng tại máy kèm chìa (điểm chờ 1 của 1.9b)
                assert type(so.nhan_dien(cua, dau(dinh_danh, cong, chia), T0)) is ChuaMo, (cua, dinh_danh, cong)
    for cua in ("telegram", "zalo_bot"):  # người không có trong sổ vẫn là không rõ là ai, cổng nào cũng vậy
        for dau_hieu in (dau("nguoi-la"), tai_may("nguoi-la")):
            with pytest.raises(KhongBietLaAi):
                so.nhan_dien(cua, dau_hieu, T0)
    # mời, đặt cấp, gắn cửa, cho phép nhóm cho người khác trên kho thử vẫn chỉ ở cổng tại máy
    anh_ngoai = so.nhan_dien("telegram", dau("chu-telegram"), T0)
    assert anh_ngoai.tai_may is False
    for viec in (lambda nb: so.moi(nb, "Người thử", thu.bo_nao, "thanh_vien", T0),
                 lambda nb: so.dat_cap(nb, ql, thu.bo_nao, "thanh_vien", T0),
                 lambda nb: so.them_cua_vao(nb, ql, "khoa_ai", f"khoa-moi-{nb.tai_may}", T0),
                 lambda nb: so.cho_nhom_zalo(nb, f"nhom-{nb.tai_may}", thu.bo_nao, T0)):
        truoc = so_dong_vet(so, "tu_choi_vao")
        with pytest.raises(ChuaMoNgan):
            viec(anh_ngoai)
        assert so_dong_vet(so, "tu_choi_vao") == truoc + 1
        assert viec(anh)
    # dòng báo lần đầu vẫn áp cho chính Chủ khi vào từ ngoài
    so._kho.nd.execute("UPDATE nguoi SET luc_thay_bao_xem = NULL WHERE ma = ?", (thu.chu,))
    with pytest.raises(ChuaThayBaoXem):
        so.nhan_dien("zalo_bot", dau("chu-zalo_bot"), T0)


@bai("T1.37", **NHAN_THU)
def test_kho_that_khong_doi_chu_vao_tu_moi_cua_nguoi_khac_cong_nao_cung_chua_mo(that):
    so = that.so
    _quan_ly_du_cua(that)
    assert so.kho_thu is False
    assert so.them_cua_vao(that.anh, that.chu, "telegram", "chu-telegram", T0)
    for cong, chia in CAC_DAU:
        assert so.nhan_dien("telegram", dau("chu-telegram", cong, chia), T0).cap == "chu"
        assert type(so.nhan_dien("telegram", dau("ql-telegram", cong, chia), T0)) is ChuaMo


# ---------- câu 252, 253 (bản sửa thiết kế số 6, phiên nối 1.9h): việc đổi sổ của Chủ từ ngoài cổng tại máy ----------

CUA_XA = tuple(c for c in CUA_NGUOI if c != "web")  # cửa của người không bao giờ là tại máy
# Tham số thử cho từng hàm xếp loại chi_tai_may trong bảng `DUONG`: hàm mới vào loại đó mà chưa có ở đây là bài đỏ.
THAM_SO_CHI_TAI_MAY = {"tao_bo_nao": lambda nb: (nb, "Bộ não mới của bài", T0 + 9)}


def _chu_tu_ngoai(s, ca: str) -> list:
    """Ngữ cảnh THẬT của Chủ do `nhan_dien` trả khi vào từ ngoài cổng tại máy. `ca` là một cửa khác web (Chủ tự gắn
    cửa đó cho mình lúc ngồi tại máy), hoặc `web_ngoai` (phiên web qua cổng ngoài, và qua cổng tại máy mà thiếu chìa).
    Ở cửa khác web, dấu hiệu nói "cổng tại máy, có chìa" cũng không thành tại máy."""
    so = s.so
    if ca == "web_ngoai":
        cac = [so.nhan_dien("web", dau("chu-web", cong, chia), T0) for cong, chia in CAC_DAU[:3]]
    else:
        if so._kho.nd.execute("SELECT 1 FROM cua_vao WHERE nguoi = ? AND loai = ? AND luc_thu_hoi IS NULL",
                              (s.chu, ca)).fetchone() is None:
            assert so.them_cua_vao(s.anh, s.chu, ca, f"chu-{ca}", T0)
        cac = [so.nhan_dien(ca, dau(f"chu-{ca}", cong, chia), T0) for cong, chia in CAC_DAU]
    cua = "web" if ca == "web_ngoai" else ca
    assert all((nc.nguoi, nc.cap, nc.cua, nc.tai_may) == (s.chu, "chu", cua, False) for nc in cac), ca
    return cac


def _cua_cua(so, nguoi: str, loai: str) -> str:
    return so._kho.nd.execute("SELECT ma FROM cua_vao WHERE nguoi = ? AND loai = ? AND luc_thu_hoi IS NULL",
                              (nguoi, loai)).fetchone()[0]


def _trang_thai(so, nguoi: str) -> str:
    return so._kho.nd.execute("SELECT trang_thai FROM nguoi WHERE ma = ?", (nguoi,)).fetchone()[0]


def _vet_cuoi(so):
    return doc_vet(so._so_vet)[-1]


@pytest.mark.parametrize("ca", CUA_XA + ("web_ngoai", "tai_may"))
@bai("T1.37", **NHAN_252)
def test_kho_that_tao_bo_nao_chi_khi_chu_ngoi_tai_may(ca, tao_so):
    """Câu 253: trên Zero thật, tạo bộ não mới chỉ khi ngồi tại máy. Trước phiên 1.9h Chủ tạo được từ Telegram, Zalo,
    khoá cho AI ngoài và cổng ngoài của web. Bài đi theo bảng `DUONG`: mọi hàm xếp loại chi_tai_may đều bị thử."""
    from loi.nguoi.so import DUONG, ChuaMoNgan

    assert {t for t, loai in DUONG.items() if loai == "chi_tai_may"} == set(THAM_SO_CHI_TAI_MAY) == {"tao_bo_nao"}
    s = tao_so()
    so = s.so
    assert so.kho_thu is False
    dem = lambda: so._kho.nd.execute("SELECT COUNT(*) FROM bo_nao").fetchone()[0]  # noqa: E731
    for ten, tham_so in THAM_SO_CHI_TAI_MAY.items():
        if ca == "tai_may":
            assert s.anh.tai_may is True
            truoc, vet, tu_choi = dem(), so_dong_vet(so), so_dong_vet(so, "tu_choi_vao")
            moi = getattr(so, ten)(*tham_so(s.anh))
            assert dem() == truoc + 1 and so.nhan_dien("web", tai_may("chu-web", bo_nao_chon=moi), T0).bo_nao == moi
            assert (so_dong_vet(so), so_dong_vet(so, "tu_choi_vao")) == (vet + 1, tu_choi)
            assert _vet_cuoi(so).loai == "doi_cai_dat"
            continue
        for nc in _chu_tu_ngoai(s, ca):
            truoc, vet, tu_choi = _chup(so), so_dong_vet(so), so_dong_vet(so, "tu_choi_vao")
            with pytest.raises(TuChoi, match="tại máy") as e:
                getattr(so, ten)(*tham_so(nc))
            assert type(e.value) is not ChuaMoNgan  # không phải cổng một ngăn: Chủ thật, chỉ là không ngồi tại máy
            assert _chup(so) == truoc, (ten, ca)  # không dòng nào thêm, không dòng nào đổi
            assert (so_dong_vet(so), so_dong_vet(so, "tu_choi_vao")) == (vet + 1, tu_choi + 1)  # đúng một dòng vết
            cuoi = _vet_cuoi(so)
            assert (cuoi.loai, cuoi.nguoi.ma, cuoi.cua) == ("tu_choi_vao", s.chu, nc.cua)


@pytest.mark.parametrize("cua", ("telegram", "zalo_bot"))
@bai("T1.37", **NHAN_252)
def test_kho_thu_chu_tu_telegram_zalo_khoa_nguoi_thu_hoi_loi_vao_duoc_con_lai_van_tai_may(cua, tao_so):
    """Câu 252: trên bản thử, Chủ nhắn từ Telegram, Zalo thì khoá một người và thu hồi một lối vào làm được; tạo bộ
    não, mời người, đặt cấp, gắn lối vào cho người khác, cho phép nhóm vẫn phải ngồi tại máy. Trước phiên 1.9h cổng
    một ngăn của kho thử chặn cả hai việc lấy bớt quyền."""
    from loi.nguoi.so import ChuaMoNgan

    thu = tao_so(thu=True)
    so = thu.so
    ql, tv = gieo(thu, "ql", "quan_ly"), gieo(thu, "tv", "thanh_vien", cua="web")
    cua_ql, cua_ql_2 = _cua_cua(so, ql, "telegram"), them_cua(thu, ql, "ql", "khoa_ai")
    for xa in _chu_tu_ngoai(thu, cua):
        for ten, viec in (("tao_bo_nao", lambda nb: so.tao_bo_nao(nb, "Bộ não lậu", T0)),
                          ("moi", lambda nb: so.moi(nb, "Người thử", thu.bo_nao, "thanh_vien", T0)),
                          ("dat_cap", lambda nb: so.dat_cap(nb, ql, thu.bo_nao, "chu", T0)),
                          ("them_cua_vao", lambda nb: so.them_cua_vao(nb, ql, "claude_code", "cua-lau", T0)),
                          ("cho_nhom_zalo", lambda nb: so.cho_nhom_zalo(nb, "nhom-lau", thu.bo_nao, T0))):
            truoc, vet, tu_choi = _chup(so), so_dong_vet(so), so_dong_vet(so, "tu_choi_vao")
            with pytest.raises(ChuaMoNgan):
                viec(xa)
            assert _chup(so) == truoc, ten
            assert (so_dong_vet(so), so_dong_vet(so, "tu_choi_vao")) == (vet + 1, tu_choi + 1), ten
    xa = _chu_tu_ngoai(thu, cua)[0]
    # thu hồi một lối vào từ xa: đúng dòng đó mang giờ thu hồi, lối vào kia của cùng người còn nguyên, có vết
    truoc, vet, doi = _chup(so), so_dong_vet(so), so_dong_vet(so, "doi_quyen")
    so.thu_hoi_cua_vao(xa, cua_ql, T0 + 1)
    sau = _chup(so)
    assert [b for b in BANG_SO if truoc[b] != sau[b]] == ["cua_vao"]
    thu_hoi = _cot(so, "cua_vao", "luc_thu_hoi")
    assert {(h[0], h[thu_hoi]) for h in sau["cua_vao"] - truoc["cua_vao"]} == {(cua_ql, T0 + 1)}
    assert _cua_cua(so, ql, "khoa_ai") == cua_ql_2
    assert (so_dong_vet(so), so_dong_vet(so, "doi_quyen")) == (vet + 1, doi + 1)
    cuoi = _vet_cuoi(so)
    assert (cuoi.loai, cuoi.nguoi.ma, cuoi.cua, cuoi.noi_dung_da_che) == (
        "doi_quyen", thu.chu, cua, f"Thu hồi cửa vào {cua_ql}")
    with pytest.raises(TuChoi):  # lối vào đã thu hồi không còn nhận ra ai
        so.nhan_dien("telegram", dau("ql-telegram"), T0 + 2)
    # khoá một người từ xa: đúng người đó thành khoa, người khác còn nguyên, có vết, lần nhận kế tiếp bị từ chối
    truoc, vet, doi = _chup(so), so_dong_vet(so), so_dong_vet(so, "doi_quyen")
    so.khoa_nguoi(xa, tv, T0 + 3)
    sau = _chup(so)
    # từ phiên nối 1.9i khoá người còn thu hồi mọi phiên web của ĐÚNG người đó, cùng giao dịch (bước 17 phiếu 1.9)
    assert [b for b in BANG_SO if truoc[b] != sau[b]] == ["nguoi", "phien"]
    cot_ng, cot_th = _cot(so, "phien", "nguoi"), _cot(so, "phien", "luc_thu_hoi")
    assert {(h[cot_ng], h[cot_th]) for h in sau["phien"] - truoc["phien"]} == {(tv, T0 + 3)}
    assert (_trang_thai(so, tv), _trang_thai(so, ql), _trang_thai(so, thu.chu)) == ("khoa", "dang_dung", "dang_dung")
    assert (so_dong_vet(so), so_dong_vet(so, "doi_quyen")) == (vet + 1, doi + 1)
    cuoi = _vet_cuoi(so)
    assert (cuoi.loai, cuoi.nguoi.ma, cuoi.cua, cuoi.noi_dung_da_che) == ("doi_quyen", thu.chu, cua, f"Khoá người {tv}")
    # từ phiên nối 1.9i phiên web của người bị khoá đã bị thu hồi cùng lúc, nên cửa web từ chối ở chính phiên đó;
    # người bị khoá còn lối vào khác (ở đây là cửa telegram ghi thẳng) thì vẫn nhận lời từ chối vì bị khoá
    with pytest.raises(TuChoi, match="thu hồi"):
        so.nhan_dien("web", tai_may("tv-web"), T0 + 4)
    them_cua(thu, tv, "tv-sau-khoa", "telegram")
    with pytest.raises(TuChoi, match="khoá"):
        so.nhan_dien("telegram", dau("tv-sau-khoa-telegram"), T0 + 4)
    # luật cũ của hai hàm không đổi khi đi từ xa: Chủ không khoá được chính mình, mã cửa lạ không vào vết
    truoc, vet = _chup(so), so_dong_vet(so)
    for viec in (lambda: so.khoa_nguoi(xa, thu.chu, T0 + 5), lambda: so.thu_hoi_cua_vao(xa, cua_ql, T0 + 5),
                 lambda: so.thu_hoi_cua_vao(xa, "Chủ đã thu hồi MỌI cửa", T0 + 5)):
        with pytest.raises(TuChoi):
            viec()
    assert _chup(so) == truoc and so_dong_vet(so) == vet


@pytest.mark.parametrize("ca", ("khoa_ai", "claude_code", "web_ngoai"))
@bai("T1.37", **NHAN_252)
def test_kho_thu_chu_tu_cua_ngoai_khong_phai_telegram_zalo_van_khong_khoa_khong_thu_hoi_duoc(ca, tao_so):
    """Câu 252 chỉ nói Telegram, Zalo. Khoá cho AI ngoài, Claude Code và cổng ngoài của web không có trong câu, nên
    trên kho thử hai việc lấy bớt quyền ở các cửa đó giữ như trước phiên 1.9h: cổng một ngăn từ chối, có vết.
    CHỜ ĐIỀU PHỐI (bàn giao 1.9h): nới cho các cửa này hay không là điều chủ dự án quyết."""
    from loi.nguoi.so import ChuaMoNgan

    thu = tao_so(thu=True)
    so = thu.so
    ql = gieo(thu, "ql", "quan_ly")
    cua_ql = _cua_cua(so, ql, "telegram")
    for xa in _chu_tu_ngoai(thu, ca):
        for viec in (lambda: so.khoa_nguoi(xa, ql, T0 + 1), lambda: so.thu_hoi_cua_vao(xa, cua_ql, T0 + 1)):
            truoc, vet, tu_choi = _chup(so), so_dong_vet(so), so_dong_vet(so, "tu_choi_vao")
            with pytest.raises(ChuaMoNgan):
                viec()
            assert _chup(so) == truoc
            assert (so_dong_vet(so), so_dong_vet(so, "tu_choi_vao")) == (vet + 1, tu_choi + 1)
    so.thu_hoi_cua_vao(thu.anh, cua_ql, T0 + 2)  # tại máy thì vẫn làm được như trước
    so.khoa_nguoi(thu.anh, ql, T0 + 2)
    assert _trang_thai(so, ql) == "khoa"


@pytest.mark.parametrize("cap", ("quan_ly", "thanh_vien"))
@bai("T1.37", **NHAN_252)
def test_kho_thu_nguoi_khong_phai_chu_khong_duoc_gi_them_tu_nhanh_cua_cau_252(cap, tao_so):
    """Nhánh mới chỉ dành cho người có `la_chu`. Quản lý, Thành viên của kho thử: từ Telegram, Zalo vẫn không có ngữ
    cảnh (`ChuaMo`); ngữ cảnh thật lấy ở cổng tại máy, hay ngữ cảnh cửa Telegram, Zalo do bài đóng dấu đúng gốc (thứ
    sản phẩm không trao cho ai), đều không khoá được ai, không thu hồi được lối vào nào, không tạo được bộ não."""
    from loi.hop_dong.m1_nguoi import dong_dau

    thu = tao_so(thu=True)
    so = thu.so
    ke = gieo(thu, "ke", cap, cua="web")
    nan_nhan = gieo(thu, "nn", "thanh_vien")
    cua_nn, goc = _cua_cua(so, nan_nhan, "telegram"), so._kho.goc
    tai_cho = so.nhan_dien("web", tai_may("ke-web"), T0)
    assert (tai_cho.nguoi, tai_cho.cap, tai_cho.tai_may) == (ke, cap, True)
    cac = [tai_cho]
    for cua in ("telegram", "zalo_bot"):
        cua_ke = them_cua(thu, ke, "ke", cua)
        for cong, chia in CAC_DAU:  # đường thật: không có ngữ cảnh nào để cầm đi
            assert type(so.nhan_dien(cua, dau(f"ke-{cua}", cong, chia), T0)) is ChuaMo
        cac.append(dong_dau(dataclasses.replace(tai_cho, cua=cua, tai_may=False, phien=cua_ke, dau=None), goc))
        cac.append(dong_dau(dataclasses.replace(tai_cho, cua=cua, tai_may=False, phien=cua_ke, cap="chu", dau=None),
                            goc))
    truoc, doi = _chup(so), so_dong_vet(so, "doi_quyen") + so_dong_vet(so, "doi_cai_dat")
    for nc in cac:
        for viec in (lambda: so.khoa_nguoi(nc, nan_nhan, T0 + 1), lambda: so.thu_hoi_cua_vao(nc, cua_nn, T0 + 1),
                     lambda: so.khoa_nguoi(nc, thu.chu, T0 + 1), lambda: so.tao_bo_nao(nc, "Bộ não lậu", T0 + 1)):
            with pytest.raises(TuChoi, match="chỉ chủ hệ thống"):
                viec()
    assert _chup(so) == truoc
    assert so_dong_vet(so, "doi_quyen") + so_dong_vet(so, "doi_cai_dat") == doi


@pytest.mark.parametrize("ca", CUA_XA + ("web_ngoai",))
@bai("T1.37", **NHAN_252)
def test_kho_that_khong_doi_chu_khoa_nguoi_thu_hoi_loi_vao_tu_ngoai_van_duoc(ca, tao_so):
    """Kho thật không đổi ở hai việc lấy bớt quyền: trước và sau phiên 1.9h, Chủ khoá người và thu hồi lối vào được
    từ mọi cửa đã vào được, vì hạ quyền phải có hiệu lực ngay."""
    s = tao_so()
    so = s.so
    ql = gieo(s, "ql", "quan_ly")
    cua_ql = _cua_cua(so, ql, "telegram")
    xa = _chu_tu_ngoai(s, ca)[0]
    doi, tu_choi = so_dong_vet(so, "doi_quyen"), so_dong_vet(so, "tu_choi_vao")
    so.thu_hoi_cua_vao(xa, cua_ql, T0 + 1)
    so.khoa_nguoi(xa, ql, T0 + 2)
    assert _trang_thai(so, ql) == "khoa"
    assert so._kho.nd.execute("SELECT luc_thu_hoi FROM cua_vao WHERE ma = ?", (cua_ql,)).fetchone()[0] == T0 + 1
    assert (so_dong_vet(so, "doi_quyen"), so_dong_vet(so, "tu_choi_vao")) == (doi + 2, tu_choi)


# ---------- câu 238: gắn lối vào cho chính Chủ (NÊN SỬA 2 của báo cáo kiểm an toàn) ----------


@pytest.mark.parametrize("kho", ["that", "thu"])
@bai("T1.37", **NHAN_238)
def test_gan_loi_vao_cho_chinh_chu_tai_may_gan_luon_tu_ngoai_bi_tu_choi(kho, tao_so):
    from loi.nguoi.so import ChuaMoNgan

    s = tao_so(thu=kho == "thu")
    so = s.so
    ql = gieo(s, "ql", "quan_ly")
    dem_cua = lambda: so._kho.nd.execute("SELECT COUNT(*) FROM cua_vao").fetchone()[0]  # noqa: E731
    # đường người kiểm đã nêu: một phiên web của Chủ từ cổng ngoài tự cấp cho mình cửa lâu dài
    for anh_ngoai in (so.nhan_dien("web", dau("chu-web"), T0), doi_o(s.anh, tai_may=False)):
        assert anh_ngoai.cap == "chu" and anh_ngoai.tai_may is False
        for cua in ("telegram", "zalo_bot", "khoa_ai", "claude_code"):
            truoc, vet = dem_cua(), so_dong_vet(so, "tu_choi_vao")
            with pytest.raises(TuChoi):
                so.them_cua_vao(anh_ngoai, s.chu, cua, f"ke-chiem-{cua}", T0)
            assert dem_cua() == truoc and so_dong_vet(so, "tu_choi_vao") == vet + 1  # không gắn, có vết
            with pytest.raises(TuChoi):  # định danh đó không thành Chủ ở cửa nào
                so.nhan_dien(cua, tai_may(f"ke-chiem-{cua}"), T0)
    # tại máy thì gắn luôn, có vết đổi quyền, và dùng được ngay
    truoc = so_dong_vet(so, "doi_quyen")
    assert so.them_cua_vao(s.anh, s.chu, "telegram", "chu-telegram", T0)
    assert so_dong_vet(so, "doi_quyen") == truoc + 1
    assert so.nhan_dien("telegram", tai_may("chu-telegram"), T0).cap == "chu"
    # thêm lối vào cho người khác không đổi: kho thật thì cổng một ngăn chặn, kho thử thì tại máy mới gắn
    if kho == "that":
        with pytest.raises(ChuaMoNgan):
            so.them_cua_vao(s.anh, ql, "khoa_ai", "ql-khoa", T0)
    else:
        assert so.them_cua_vao(s.anh, ql, "khoa_ai", "ql-khoa", T0)


# ---------- L1: ngữ cảnh cấp chu để mở sổ không còn, lối riêng không sinh ngữ cảnh ----------


def _ngu_canh_trong(vat, sau=3, da_xem=None):
    """Mọi `NguCanhNguoi` với tới được từ một đối tượng qua thuộc tính, bộ, danh sách, từ điển, sâu `sau` tầng."""
    da_xem = set() if da_xem is None else da_xem
    if id(vat) in da_xem or sau < 0:
        return []
    da_xem.add(id(vat))
    if type(vat) is NguCanhNguoi:
        return [vat]
    con = []
    if isinstance(vat, dict):
        con = list(vat.values())
    elif isinstance(vat, (tuple, list, set, frozenset)):
        con = list(vat)
    elif not isinstance(vat, (str, bytes, int, float, type(None))) and not inspect.isroutine(vat):
        con = list(getattr(vat, "__dict__", {}).values())
        con += [getattr(vat, t, None) for t in getattr(type(vat), "__slots__", ())]
        if dataclasses.is_dataclass(vat) and not isinstance(vat, type):
            con += [getattr(vat, f.name, None) for f in dataclasses.fields(vat)]
    return [nc for c in con for nc in _ngu_canh_trong(c, sau - 1, da_xem)]


@bai("T1.37", **NHAN_L1)
def test_L1_tu_so_nguoi_khong_lay_ra_duoc_ngu_canh_nao_de_mo_so_mo_xem_don_rac(that):
    """Đường người kiểm đã chạy trên kho thật, cổng một ngăn đang đóng: `lot = so._kho.nguoi` (hoặc nhập hằng ngữ cảnh
    mở sổ) rồi đem mở sổ bộ não khác, mở xem, dọn thùng rác, tạo kho mới."""
    from loi.kho import mo, rac
    from loi.nguoi import so as mo_dun
    from loi.nguoi.xem import QuyenXem, ThuXem

    so, noi = that.so, that.noi
    ql = gieo(that, "ql", "quan_ly")
    hai = so.tao_bo_nao(that.anh, "Bộ não hai", T0)
    mo.mo_so_bo_nao(noi, that.anh, hai, tao=True).dong()  # sổ của bộ não khác, có thật trên đĩa
    # không còn hằng ngữ cảnh, và kho của sổ không cầm ngữ cảnh người nào
    assert not hasattr(mo_dun, "NGU_CANH_MO_SO")
    assert not [t for t, v in vars(mo_dun).items() if type(v) is NguCanhNguoi]
    assert so._kho.ma_nguoi is None and so._kho.so_nguoi_mo is True
    assert _ngu_canh_trong(so) == [] and _ngu_canh_trong(vars(mo_dun), sau=1) == []
    for tep in sorted((GOC_CODE / "loi" / "nguoi").rglob("*.py")):
        chu = tep.read_text(encoding="utf-8")
        assert "NGU_CANH_MO" not in chu and '"nguoi_" + "0"' not in chu, tep.name  # không dựng sẵn người rỗng nào
        assert "cap=\"chu\"" not in chu.replace("cap=\"chu\", bo_nao=ma_bo_nao", ""), tep.name
    # chính đường vượt rào: thứ lấy ra từ đối tượng Sổ người không mở được gì
    lot = mo._nguoi_mo_kho(so._kho)  # `Kho` không còn ô `nguoi` (phiên nối 1.9g, V3)
    assert lot is None and not hasattr(so._kho, "nguoi")
    truoc_xem, la = so_dong_vet(so, "xem"), ma("bo_nao", 55)
    for viec in (lambda: mo.mo_so_bo_nao(noi, lot, hai),
                 lambda: mo.mo_so_bo_nao(noi, lot, la, tao=True),
                 lambda: mo.mo_he_thong(noi, lot),
                 lambda: QuyenXem(so, lambda bo_nao: so._so_vet).mo_xem(
                     lot, ThuXem(loai="chat", bo_nao=hai, cua_ai=ql), T0),
                 lambda: rac.don_rac(noi, lot, so._so_vet, T0),
                 lambda: rac.don_rac(noi, lot, so._so_vet, T0, so="he_thong")):
        with pytest.raises(TuChoi):
            viec()
    assert so_dong_vet(so, "xem") == truoc_xem and not noi.so_bo_nao(la).exists()
    # Sổ người chỉ dựng trên kho do lối riêng mở: kho mở bằng ngữ cảnh của ai đó thì từ chối, để `so._kho.nguoi`
    # không bao giờ là một ngữ cảnh
    kho_chu = mo.mo_he_thong(noi, that.anh)
    try:
        with pytest.raises(TuChoi):
            mo_dun.SoNguoiThat(kho_chu, that.sinh, so._so_vet, KHOA_BAM)
    finally:
        kho_chu.dong()
    # sổ vẫn làm đủ việc của nó trên kho không mang người
    assert so.nhan_dien("web", dau("chu-web"), T0).cap == "chu"
    assert type(so.nhan_dien("telegram", tai_may("ql-telegram"), T0)) is ChuaMo


@bai("T1.37", **NHAN_L1)
def test_L1_chi_so_nguoi_goi_loi_rieng_va_chi_o_ham_mo_so_nguoi():
    from loi.nguoi import so as mo_dun

    goi = {}
    for thu_muc in sorted(p for p in GOC_CODE.iterdir() if p.is_dir() and not p.name.startswith((".", "__"))
                          and p.name not in ("kiem_thu", "phieu", "goc", "bo_bai")):
        for tep in thu_muc.rglob("*.py"):
            so_lan = tep.read_text(encoding="utf-8").count("mo_he_thong_cho_so_nguoi(")
            if so_lan:
                goi[tep.relative_to(GOC_CODE).as_posix()] = so_lan
    assert goi == {"loi/kho/mo.py": 1, "loi/nguoi/so.py": 1}, goi  # một chỗ định nghĩa, một chỗ gọi
    assert "mo.mo_he_thong_cho_so_nguoi(noi)" in inspect.getsource(mo_dun.mo_so_nguoi)
    nguon = (GOC_CODE / "loi" / "nguoi" / "so.py").read_text(encoding="utf-8")
    assert nguon.count("mo.mo_he_thong(") == 1  # chỉ đường dựng Chủ đầu tiên, bằng ngữ cảnh của chính người sắp ghi
    assert "mo.mo_he_thong(" in inspect.getsource(mo_dun.dung_chu_dau_tien)


# ---------- L3 ở tầng Sổ người: tên thư mục không làm kho thật thành kho thử ----------


def _dem_nguoi(goc: Path) -> int:
    """Đếm dòng `nguoi` bằng một Sổ người mở lại theo đường thật của gốc."""
    from loi.kho.noi import NoiDuLieu
    from loi.nguoi.so import mo_so_nguoi

    from kiem_thu.p01.nguoi.conftest import khoi_dong_lai

    khoi_dong_lai(NoiDuLieu(goc))  # GÁN ĐÈ CỦA BÀI: mở lại sổ đã đóng trong cùng lần chạy bài
    so, _ = mo_so_nguoi(NoiDuLieu(goc), SinhMa(500_000), KHOA_BAM)
    try:
        return so._kho.nd.execute("SELECT COUNT(*) FROM nguoi").fetchone()[0]
    finally:
        so._kho.dong()


@bai("T1.37", **NHAN_THU)
def test_L3_loi_noi_hay_doi_ten_thanh_kho_thu_khong_mo_duoc_so_nguoi_tren_du_lieu_that(tao_so, tmp_path):
    """Đường người kiểm đã chạy: lối nối tên `ZeroDuLieu-thu` trỏ vào dữ liệu thật, mở Sổ người qua lối nối, người
    khác chủ vào được qua cổng tại máy và `moi` ghi thêm một Quản lý vào sổ thật. Rồi: đổi tên thư mục dữ liệu thật."""
    from loi.kho.loi import LoiKho
    from loi.kho.noi import NoiDuLieu
    from loi.nguoi.so import ChuaMoNgan, mo_so_nguoi

    that = tao_so()
    gieo(that, "ql", "quan_ly")
    dang_mo = lambda: that.so._kho.nd.execute("SELECT COUNT(*) FROM nguoi").fetchone()[0]  # noqa: E731
    assert dang_mo() == 2  # sổ đang mở thì đếm trên chính nó: một gốc không mở Sổ người thứ hai (phiên nối 1.9f)
    (tmp_path / "bay").mkdir()
    loi_noi = tmp_path / "bay" / "ZeroDuLieu-thu"
    noi_thu_muc(loi_noi, that.goc)
    assert (loi_noi / "he_thong.sqlite").exists()  # lối nối có thật, nhìn thấy đúng tệp sổ thật
    with pytest.raises((TuChoi, LoiKho)):
        mo_so_nguoi(NoiDuLieu(loi_noi), SinhMa(600_000), KHOA_BAM)
    # sổ thật vẫn là kho thật: Quản lý ngồi tại máy vẫn chưa mở, Chủ tại máy vẫn không mời được ai
    assert that.so.kho_thu is False
    assert type(that.so.nhan_dien("telegram", tai_may("ql-telegram"), T0)) is ChuaMo
    with pytest.raises(ChuaMoNgan):
        that.so.moi(that.anh, "Quản lý lọt", that.bo_nao, "quan_ly", T0)
    assert dang_mo() == 2
    # đổi tên (hay chép) thư mục dữ liệu thật thành tên kho thử: tệp mang dấu that, không mở
    that.so._kho.dong()
    doi_ten = that.goc.with_name("ZeroDuLieu-thu")
    that.goc.rename(doi_ten)
    with pytest.raises((TuChoi, LoiKho)):
        mo_so_nguoi(NoiDuLieu(doi_ten), SinhMa(700_000), KHOA_BAM)
    doi_ten.rename(that.goc)
    assert _dem_nguoi(that.goc) == 2  # trả về đúng tên thì vẫn là sổ thật đó, không thêm ai


@bai("T1.37", **NHAN_THU)
def test_L3_kho_thu_mo_bang_ten_viet_hoa_khac_hay_duong_vong_khong_thanh_kho_that(tao_so):
    """Chiều ngược người kiểm đã nêu: kho thử mở bằng tên viết hoa khác (Windows vẫn mở được tệp) hay đường có `..`
    bị coi là kho THẬT, nơi Chủ làm được mọi việc từ ngoài. Nay không mở được sổ nào bằng đường như vậy."""
    from loi.kho.loi import LoiKho
    from loi.kho.noi import NoiDuLieu
    from loi.nguoi.so import mo_so_nguoi

    thu = tao_so(thu=True)
    assert thu.so.kho_thu is True
    thu.so._kho.dong()
    vong = thu.goc.parent / "x" / ".." / thu.goc.name
    (thu.goc.parent / "x").mkdir()
    for goc in (thu.goc.with_name(thu.goc.name.upper()), thu.goc.with_name(thu.goc.name.lower()), vong):
        try:
            so, _ = mo_so_nguoi(NoiDuLieu(goc), SinhMa(600_000), KHOA_BAM)
        except (TuChoi, LoiKho):
            continue
        try:  # hệ tệp phân biệt hoa thường thì đường đó là thư mục khác, không có sổ: không tới được đây
            assert so.kho_thu is True, f"kho thử mở qua {goc.name} mà bị coi là kho thật"
        finally:
            so._kho.dong()
        pytest.fail(f"kho thử mở được bằng đường không phải đường thật: {goc}")


# ---------- bảng do bước đổi khuôn tạo, tham số ky ----------


@bai("T1.37", **NHAN_37)
def test_loi_nguoi_khong_con_lenh_tao_bang_bang_do_buoc_doi_khuon_tao(that):
    from loi.nguoi import bang

    cac_tep = sorted((GOC_CODE / "loi" / "nguoi").rglob("*.py"))
    assert {t.name for t in cac_tep} >= {"so.py", "cong_ngan.py", "bang.py", "xem.py"}
    for tep in cac_tep:
        chu = tep.read_text(encoding="utf-8").upper()
        for cam in ("CREATE TABLE", "CREATE UNIQUE", "CREATE INDEX", "CREATE TRIGGER", "ALTER TABLE", "_KHUON",
                    "BAO_DAM"):
            assert cam not in chu, (tep.name, cam)
    assert not hasattr(bang, "_KHUON") and not hasattr(bang, "bao_dam")
    co = {h[0] for h in that.so._kho.nd.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}
    assert co >= {k.TEN for k in bang.KIEU_BANG} | {"bo_nao_mac_dinh", "cho_chu_xem"}  # bước 0002 đã tạo đủ


@bai("T1.37", **NHAN_37)
def test_mo_so_nguoi_va_dung_chu_dau_tien_dua_ky_cho_so_vet_cua_kho_he_thong(tao_so):
    from loi.kho.loi import LoiKho
    from loi.nguoi.so import dung_chu_dau_tien, mo_so_nguoi

    for ham in (mo_so_nguoi, dung_chu_dau_tien):
        ts = inspect.signature(ham).parameters
        # phiên nối 1.9i: `mo_so_nguoi` có thêm một tham số SAU `ky`, là khoá mã hoá đăng nhập (được trống)
        cuoi = ["ky", "khoa_dang_nhap"] if ham is mo_so_nguoi else ["ky"]
        assert list(ts)[-len(cuoi):] == cuoi and all(ts[t].default is None for t in cuoi), ham.__name__
    da_ky = []

    def ky(chu: str) -> str:
        da_ky.append(chu)
        return "chu-ky-bia:" + chu

    s = tao_so(ky=ky)
    moc = lambda: s.so._kho.nd.execute("SELECT so_dong, chu_ky FROM vet_moc WHERE so = 1").fetchone()  # noqa: E731
    assert da_ky and moc()[1].startswith("chu-ky-bia:")  # dòng vết dựng Chủ đầu tiên đã ký mốc
    truoc = moc()[0]
    gieo(s, "ql", "quan_ly")
    assert type(s.so.nhan_dien("telegram", tai_may("ql-telegram"), T0)) is ChuaMo  # một lần từ chối, có vết
    assert moc()[0] == truoc + 1 and moc()[1] == "chu-ky-bia:" + da_ky[-1]
    from kiem_thu.p01.nguoi.conftest import khoi_dong_lai

    s.so._kho.dong()
    khoi_dong_lai(s.noi)  # GÁN ĐÈ CỦA BÀI: không thì lần mở hai bị từ chối vì lý do khác (một gốc một Sổ người)
    with pytest.raises((TuChoi, LoiKho), match="chữ ký"):  # sổ đã ký thì Sổ người không mở lại được mà thiếu ky
        mo_so_nguoi(s.noi, SinhMa(500_000), KHOA_BAM)
    khong_ky = tao_so()  # ky trống thì mốc không ký, như trước
    assert khong_ky.so._kho.nd.execute("SELECT chu_ky FROM vet_moc WHERE so = 1").fetchone() == (None,)


@bai("T1.37", **NHAN_37)
def test_code_cua_so_nguoi_khong_co_cho_nao_doc_bien_moi_truong_hay_cai_dat():
    thu_muc = Path(__file__).resolve().parents[3] / "loi" / "nguoi"
    cac_tep = sorted(thu_muc.rglob("*.py"))
    assert {t.name for t in cac_tep} >= {"so.py", "cong_ngan.py", "bang.py", "xem.py"}
    for tep in cac_tep:
        chu = tep.read_text(encoding="utf-8")
        for cam in ("environ", "getenv", "cau_hinh", "sys.argv", "kho_that"):
            assert cam not in chu, (tep.name, cam)
        # 1.9d: quét cả lệnh nhập, không chỉ chữ: không tệp nào của Sổ người nhập thứ đọc được môi trường, tham số
        # dòng lệnh, tệp cài đặt, hay nhập module theo tên lúc chạy
        nhap = set()
        for nut in ast.walk(ast.parse(chu)):
            if isinstance(nut, ast.Import):
                nhap |= {a.name for a in nut.names}
            elif isinstance(nut, ast.ImportFrom):
                nhap |= {nut.module or ""} | {f"{nut.module}.{a.name}" for a in nut.names}
        for ten in nhap:
            assert ten.split(".")[0] not in ("os", "sys", "configparser", "argparse", "importlib", "winreg", "dotenv",
                                             "subprocess", "tomllib"), (tep.name, ten)
            assert not ten.startswith("loi.kho.cau_hinh") and not ten.startswith("loi.hop_dong.gia"), (tep.name, ten)
    # lát 1.11 (phiên 1.11a) đã tạo thư mục `dang_nhap`: dòng cũ "thư mục đó chưa có" đổi thành "thư mục đó cũng bị
    # quét bởi chính vòng lặp ở trên", cùng mọi luật
    assert {"tang.py", "mat_khau.py"} <= {t.name for t in cac_tep if t.parent.name == "dang_nhap"}


# ---------- phiên nối 1.9d: `chon_nguon`, `chon_model` (NÊN SỬA 5 của báo cáo kiểm an toàn) ----------


def _goi_da_dang_nhap(s, nguoi):
    from loi.nguoi import bang

    bang.them(s.so._kho.nd, Goi(ma=s.sinh("goi"), luc_tao=T0, ban=Goi.BAN, nguoi=nguoi, hang="claude", ten="Gói thử",
                               dang_dung=True, ngan="chung", thu_muc="goi/thu", trang_thai="da_dang_nhap"))


@bai("T1.37", **NHAN_37)
def test_chon_nguon_tu_choi_nguoi_khac_chu_tren_kho_that_khi_ngan_chua_xong(that):
    """Đường người kiểm đã chạy: trên kho thật, ngăn chưa xong, `chon_nguon` trả `TaiKhoan(... ngan='chung')` cho
    một người khác Chủ có gói đã đăng nhập. Hợp đồng ngăn: lượt khác anh thì từ chối, không chạy tạm."""
    from loi.nguoi.so import ChuaMoNgan

    so = that.so
    ql = gieo(that, "ql", "quan_ly")
    for nguoi in (ql, that.chu):
        _goi_da_dang_nhap(that, nguoi)
    assert so.ngan_da_xong() is False
    for luc in (T0, T0 + 1):
        with pytest.raises(ChuaMoNgan):
            so.chon_nguon(ql, that.bo_nao, luc)
    assert type(so.chon_nguon(that.chu, that.bo_nao, T0)) is TaiKhoan  # anh thì vẫn có nguồn
    gan_de_ngan_da_xong(so)  # GÁN ĐÈ CỦA BÀI: cho thấy lời từ chối ở trên đúng là do cổng một ngăn, không do gói
    assert type(so.chon_nguon(ql, that.bo_nao, T0)) is TaiKhoan


@bai("T1.37", **NHAN_37)
def test_chon_model_khong_tra_model_loai_gia_ngoai_kho_thu(that, thu):
    gia = Model(loai_model="gia", ten="gia-1")
    for s in (that, thu):
        s.so._dat_model(None, None, gia, T0)
    assert thu.so.chon_model(None, LOAI_VIEC[0], thu.bo_nao, thu.chu, None).model == gia  # kho thử nhận model giả
    for loai in LOAI_VIEC:
        with pytest.raises(TuChoi):
            that.so.chon_model(None, loai, that.bo_nao, that.chu, None)
    gan_de_ngan_da_xong(that.so)  # GÁN ĐÈ CỦA BÀI: ngăn có xong thì kho thật cũng không trả model giả
    with pytest.raises(TuChoi):
        that.so.chon_model(None, LOAI_VIEC[0], that.bo_nao, that.chu, None)
    model_that = Model(loai_model="claude_goi", ten="model-bia-cua-bai")
    that.so._dat_model(that.bo_nao, None, model_that, T0)  # tầng bộ não có model không giả: kho thật trả model đó
    kq = that.so.chon_model(None, LOAI_VIEC[0], that.bo_nao, that.chu, None)
    assert (kq.model, kq.tang) == (model_that, "bo_nao")


# ---------- phiên nối 1.9d: `mo_phien` và các hàm ghi thẳng sổ (NÊN SỬA 3) ----------


def _ham_ghi_thang() -> set:
    """Tên các hàm bên trong của `SoNguoiThat` tự ghi vào bảng của sổ: tìm bằng cách đọc mã nguồn, không kê tay."""
    from loi.nguoi.so import SoNguoiThat

    return {t for t, h in vars(SoNguoiThat).items()
            if inspect.isfunction(h) and t.startswith("_") and LENH_GHI.search(inspect.getsource(h))}


def _goi_ghi_thang(chu: str, ghi_thang) -> list:
    """Các chỗ trong một đoạn mã gọi hàm ghi thẳng sổ của Sổ người, hay gọi `them` của `loi.nguoi.bang`."""
    tim = [rf"\.{re.escape(t)}\(" for t in sorted(ghi_thang)]
    tim += [r"\bbang\.them\(", r"from\s+loi\.nguoi\.bang\s+import", r"import\s+loi\.nguoi\.bang",
            r"loi\.nguoi\.bang\.them"]
    return [k for k in tim if re.search(k, chu)]


def _tep_san_pham():
    for thu_muc in sorted(p for p in GOC_CODE.iterdir() if p.is_dir() and not p.name.startswith((".", "__"))
                          and p.name not in ("kiem_thu", "phieu", "goc", "bo_bai")):
        yield from sorted(thu_muc.rglob("*.py"))


@bai("T1.37", **NHAN_37)
def test_quet_ngoai_so_py_khong_tep_san_pham_nao_goi_ham_ghi_thang_so_cua_so_nguoi():
    """NÊN SỬA 3: `_them_nguoi`, `_dat_vai`, `_them_cua`, `_them_phien`, `_dat_model` và `bang.them` ghi sổ không qua
    cổng một ngăn; lát sau gọi chúng là vượt cổng."""
    ghi_thang = _ham_ghi_thang()
    assert ghi_thang >= {"_them_nguoi", "_dat_vai", "_them_cua", "_them_phien", "_da_thay", "_dat_model"}, ghi_thang
    # bộ quét bắt được đúng đường người kiểm nêu (lát 1.11 gọi `_them_phien` vì chưa có hàm công khai)
    assert _goi_ghi_thang("phien = so_nguoi._them_phien(nguoi, tho, thiet_bi, luc)", ghi_thang)
    assert _goi_ghi_thang("from loi.nguoi import bang\nbang.them(kho.nd, Nguoi(ma=ma))", ghi_thang)
    assert _goi_ghi_thang("from loi.nguoi.bang import them\nthem(nd, dong)", ghi_thang)
    assert not _goi_ghi_thang("phien = so_nguoi.mo_phien(nguoi, dau_hieu, thiet_bi, luc)", ghi_thang)
    da_quet = 0
    for tep in _tep_san_pham():
        ten = tep.relative_to(GOC_CODE).as_posix()
        if ten == "loi/nguoi/so.py":
            continue
        da_quet += 1
        assert not _goi_ghi_thang(tep.read_text(encoding="utf-8"), ghi_thang), ten
    assert da_quet > 20  # quét mọi thư mục sản phẩm, không chỉ `loi\\nguoi\\`


@bai("T1.37", **NHAN_37)
def test_mo_phien_cua_loi_dang_nhap_di_qua_cong_mot_ngan(tao_so):
    """Từ phiên nối 1.9f `mo_phien` là hàm của lối đăng nhập (`LoiDangNhap`), không còn là hàm của Sổ người chung."""
    from loi.nguoi.so import DUONG, ChuaMoNgan

    that, thu = tao_so(), tao_so(thu=True)
    so, dn = that.so, that.dang_nhap
    assert "mo_phien" not in DUONG and not hasattr(so, "mo_phien")
    ql = gieo(that, "ql", "quan_ly")
    dem = lambda: so._kho.nd.execute("SELECT COUNT(*) FROM phien").fetchone()[0]  # noqa: E731
    for dau_hieu in (dau("ql-phien-moi"), tai_may("ql-phien-moi")):  # kho thật: người khác Chủ, cổng nào cũng chưa mở
        truoc, vet = dem(), so_dong_vet(so, "tu_choi_vao")
        with pytest.raises(ChuaMoNgan):
            dn.mo_phien(ql, dau_hieu, "máy thử", T0)
        assert dem() == truoc and so_dong_vet(so, "tu_choi_vao") == vet + 1
        with pytest.raises(TuChoi):
            so.nhan_dien("web", dau_hieu, T0)
    vet = so_dong_vet(so, "doi_quyen")
    phien = dn.mo_phien(that.chu, dau("chu-phien-hai"), "máy hai", T0 + 1)  # Chủ đăng nhập thêm một máy
    assert so_dong_vet(so, "doi_quyen") == vet + 1
    nc = so.nhan_dien("web", dau("chu-phien-hai"), T0 + 2)
    assert (nc.nguoi, nc.cap, nc.phien, nc.tai_may) == (that.chu, "chu", phien, False)
    hang = so._kho.nd.execute("SELECT van_tay_phien FROM phien WHERE ma = ?", (phien,)).fetchone()
    assert "chu-phien-hai" not in hang[0] and len(hang[0]) == 64  # định danh phiên đã băm với khoá
    # lời gọi sai khuôn, người không có thật, phiên trùng: từ chối và KHÔNG để lại dòng vết nào
    for sai in ((ma("nguoi", 999_999), dau("x"), "máy", T0), ("khong-phai-ma", dau("x"), "máy", T0),
                (None, dau("x"), "máy", T0), (that.chu, "chu-web", "máy", T0), (that.chu, dau("x"), "", T0),
                (that.chu, dau("x"), "máy", None), (that.chu, dau("chu-phien-hai"), "máy", T0),
                (that.chu, dau("chu-web"), "máy", T0)):
        truoc, vet = dem(), so_dong_vet(so)
        with pytest.raises(TuChoi):
            dn.mo_phien(*sai)
        assert (dem(), so_dong_vet(so)) == (truoc, vet), sai
    so.khoa_nguoi(that.anh, ql, T0 + 3)
    gan_de_ngan_da_xong(so)  # GÁN ĐÈ CỦA BÀI: ngăn có xong thì người đã bị khoá vẫn không mở được phiên
    with pytest.raises(TuChoi):
        dn.mo_phien(ql, dau("ql-phien-moi"), "máy thử", T0 + 4)
    # kho thử: người thử chỉ qua cổng tại máy; riêng Chủ từ cổng nào cũng được (câu 246, 249)
    so, dn = thu.so, thu.dang_nhap
    tv = gieo(thu, "tv", "thanh_vien")
    for dau_hieu in (dau("tv-phien"), dau("tv-phien", "tai_may", False), dau("tv-phien", "ngoai", True)):
        with pytest.raises(ChuaMoNgan):
            dn.mo_phien(tv, dau_hieu, "máy thử", T0)
    phien = dn.mo_phien(tv, tai_may("tv-phien"), "máy thử", T0)
    nc = so.nhan_dien("web", tai_may("tv-phien"), T0)
    assert (nc.nguoi, nc.cap, nc.phien, nc.tai_may) == (tv, "thanh_vien", phien, True)
    assert dn.mo_phien(thu.chu, dau("chu-phien-ngoai"), "điện thoại", T0)
    assert so.nhan_dien("web", dau("chu-phien-ngoai"), T0).cap == "chu"


# ---------- phiên nối 1.9d: dòng vết chỉ ghi sau khi mã đúng khuôn và thứ được nhắc có thật (NÊN SỬA 15) ----------


@bai("T1.37", **NHAN_37)
def test_vet_doi_quyen_chi_ghi_sau_khi_ma_dung_khuon_va_thu_duoc_nhac_toi_co_that(thu):
    """Đường người kiểm nêu: `thu_hoi_cua_vao` ghi "Thu hồi cửa vào <chữ bên gọi đưa>" trước khi biết có cửa đó hay
    không, `them_cua_vao` ghi "Thêm cửa" rồi mới biết định danh đã thuộc người khác: vết nói điều không xảy ra."""
    so, anh = thu.so, thu.anh
    ql = gieo(thu, "ql", "quan_ly")
    cua = them_cua(thu, ql, "ql", "zalo_bot")
    chu_vet = lambda: " | ".join(v.noi_dung_da_che for v in doc_vet(so._so_vet))  # noqa: E731
    for rac in ("Chủ đã thu hồi MỌI cửa của Quản lý", "", None, 7, ma("cua_vao", 999_999), ma("nguoi", 1),
                cua.upper(), cua + "\nThu hồi cửa vào " + cua):
        truoc = so_dong_vet(so)
        with pytest.raises(TuChoi):
            so.thu_hoi_cua_vao(anh, rac, T0)
        assert so_dong_vet(so) == truoc, rac
    assert "MỌI cửa" not in chu_vet() and ma("cua_vao", 999_999) not in chu_vet()
    truoc = so_dong_vet(so, "doi_quyen")
    so.thu_hoi_cua_vao(anh, cua, T0 + 1)
    assert so_dong_vet(so, "doi_quyen") == truoc + 1 and f"Thu hồi cửa vào {cua}" in chu_vet()
    truoc = so_dong_vet(so)
    with pytest.raises(TuChoi):  # cửa đã thu hồi rồi: không có gì để thu hồi, không có dòng vết thứ hai
        so.thu_hoi_cua_vao(anh, cua, T0 + 2)
    assert so_dong_vet(so) == truoc
    # thêm cửa bằng định danh đã thuộc một người: từ chối trước khi ghi vết
    assert so.them_cua_vao(anh, ql, "khoa_ai", "khoa-mot", T0)
    for nguoi in (ql, thu.chu):
        truoc = so_dong_vet(so)
        with pytest.raises(TuChoi):
            so.them_cua_vao(anh, nguoi, "khoa_ai", "khoa-mot", T0 + 1)
        assert so_dong_vet(so) == truoc
    # cho phép một nhóm đã thuộc một bộ não: từ chối trước khi ghi vết
    hai = so.tao_bo_nao(anh, "Bộ não hai", T0)
    assert so.cho_nhom_zalo(anh, "nhom-a", thu.bo_nao, T0)
    for bo_nao in (thu.bo_nao, hai):
        truoc = so_dong_vet(so)
        with pytest.raises(TuChoi):
            so.cho_nhom_zalo(anh, "nhom-a", bo_nao, T0 + 1)
        assert so_dong_vet(so) == truoc


# ---------- phiên nối 1.9d: bài quét mọi hàm công khai của `loi\\nguoi\\`, thử đúng theo loại (NÊN SỬA 4) ----------

LENH_GHI = re.compile(r"INSERT |UPDATE |DELETE |\bbang\.them\(")
BANG_DANG_NHAP = ("mat_khau", "hai_lop", "ma_du_phong", "khoa_tam", "cap_lai")  # bước đổi khuôn 0004 (phiên 1.9i)
BANG_SO = ("nguoi", "vai", "cua_vao", "phien", "nhom_zalo_bot", "bo_nao", "goi", "model_bo_nao", "kiem_ngan",
           "bo_nao_mac_dinh", "cho_chu_xem") + BANG_DANG_NHAP
BANG_CAP_QUYEN = ("nguoi", "vai", "cua_vao", "phien", "nhom_zalo_bot")  # dòng ở đây là cho một người vào hay cho cấp
COT_CUA_AI = {"bo_nao": "chu", "bo_nao_mac_dinh": "nguoi", "cho_chu_xem": "nguoi"}  # bảng việc riêng ra cột chủ dòng
LOAI_DUONG = {"cua_vao", "doi_nguoi_khac", "siet", "cua_minh", "chi_tai_may", "doc"}
# Hàm công khai của `loi\\nguoi\\` nằm ngoài bảng `DUONG` của `so.py` (bảng đó chỉ có hàm của `SoNguoiThat`). Loại
# khai ở đây không được tin: bài đọc mã nguồn và chạy thử từng hàm theo đúng loại đã khai.
#   thuan: không chạm kho. doc: chỉ đọc sổ (được ghi vết). cua_minh: chỉ đổi dòng của chính người gọi.
#   ghi_thang: ghi sổ không qua cổng, bài quét ở trên giữ rằng chỉ `so.py` gọi.
#   mo_so: mở Sổ người bằng lối riêng của tầng kho. dung_dau: dựng Chủ đầu tiên, sổ đã có người thì từ chối.
#   dang_nhap (phiên nối 1.9i): hàm hẹp của lối đăng nhập. Chỉ đổi năm bảng của tầng đăng nhập, ô `hai_lop` của
#   bảng người, và hai ô giờ của phiên ĐÃ CÓ; không thêm dòng nào cho ai vào, không đổi cấp, lối vào, nhóm, bộ não.
XEP_LOAI_NGOAI_DUONG = {
    "loi.nguoi.so.SoNguoiThat.kho_thu": "doc", "loi.nguoi.so.nhom_co_nguoi_chua_khai": "thuan",
    "loi.nguoi.so.mo_so_nguoi": "mo_so", "loi.nguoi.so.dung_chu_dau_tien": "dung_dau",
    "loi.nguoi.so.LoiDangNhap.mo_phien": "doi_nguoi_khac",  # mở phiên cho người khác chủ đi qua cổng một ngăn
    "loi.nguoi.so.LoiDangNhap.so_mat_khau": "doc", "loi.nguoi.so.LoiDangNhap.so_hai_lop": "doc",
    "loi.nguoi.so.LoiDangNhap.lan_sai": "doc",
    "loi.nguoi.so.LoiDangNhap.tim_theo_ten": "doc", "loi.nguoi.so.LoiDangNhap.doc_phien": "doc",  # lát 1.11
    "loi.nguoi.so.LoiDangNhap.huy_cap_lai": "dang_nhap",  # lát 1.11
    "loi.nguoi.so.LoiDangNhap.so_ma_du_phong": "doc", "loi.nguoi.so.LoiDangNhap.tat_hai_lop": "dang_nhap",  # 1.11b
    "loi.nguoi.so.LoiDangNhap.dung_buoc_hai_lop": "dang_nhap",  # 1.11b
    "loi.nguoi.so.LoiDangNhap.thu_hoi_phien_khac": "dang_nhap",  # 1.11b
    "loi.nguoi.so.LoiDangNhap.ten_nguoi": "doc", "loi.nguoi.so.LoiDangNhap.liet_ke_nguoi": "doc",  # lát 1.13
    "loi.nguoi.so.LoiDangNhap.liet_ke_phien": "doc", "loi.nguoi.so.LoiDangNhap.lich_su_dang_nhap": "doc",  # lát 1.13
    "loi.nguoi.so.LoiDangNhap.ghi_mang": "dang_nhap",  # lát 1.13
    "loi.nguoi.so.LoiDangNhap.dat_mat_khau": "dang_nhap", "loi.nguoi.so.LoiDangNhap.dat_bi_mat_hai_lop": "dang_nhap",
    "loi.nguoi.so.LoiDangNhap.dat_ma_du_phong": "dang_nhap", "loi.nguoi.so.LoiDangNhap.dung_ma_du_phong": "dang_nhap",
    "loi.nguoi.so.LoiDangNhap.ghi_lan_sai": "dang_nhap", "loi.nguoi.so.LoiDangNhap.bo_lan_sai": "dang_nhap",
    "loi.nguoi.so.LoiDangNhap.cat_cap_lai": "dang_nhap", "loi.nguoi.so.LoiDangNhap.dung_cap_lai": "dang_nhap",
    "loi.nguoi.so.LoiDangNhap.cham_phien": "dang_nhap", "loi.nguoi.so.LoiDangNhap.thu_hoi_phien": "dang_nhap",
    "loi.nguoi.so.LoiDangNhap.ghi_dang_nhap": "dang_nhap",
    "loi.nguoi.xem.QuyenXem.mo_xem": "doc", "loi.nguoi.xem.QuyenXem.cho_chu_xem": "doc",
    "loi.nguoi.xem.QuyenXem.dat_cho_chu_xem": "cua_minh",
    "loi.nguoi.bang.them": "ghi_thang", "loi.nguoi.bang.doc": "doc", "loi.nguoi.bang.mot": "doc",
    "loi.nguoi.cong_ngan.CongNgan.ngan_da_xong": "doc", "loi.nguoi.cong_ngan.TuThuChuaCo.ket_qua": "thuan",
    "loi.nguoi.cong_ngan.chu_ky_kiem_ngan": "thuan", "loi.nguoi.cong_ngan.van_tay_code_dang_chay": "thuan",
    "loi.nguoi.cong_ngan.xet_kiem_ngan": "thuan"}


def _moi_ham_cong_khai_cua_loi_nguoi() -> dict:
    """Tên đủ ra hàm, của MỌI hàm công khai trong mọi tệp ngay dưới `loi\\nguoi\\`: hàm cấp module, hàm và thuộc tính
    tính toán của mọi lớp khai ở đó. Tự tìm bằng cách nhập từng tệp; thư mục `dang_nhap` là của lát 1.11."""
    import loi.nguoi

    ra = {}
    for tt in pkgutil.iter_modules(loi.nguoi.__path__):
        if tt.ispkg:
            continue
        md = importlib.import_module(f"loi.nguoi.{tt.name}")
        for ten, vat in vars(md).items():
            if ten.startswith("_") or getattr(vat, "__module__", None) != md.__name__:
                continue
            if inspect.isfunction(vat):
                ra[f"{md.__name__}.{ten}"] = vat
            elif inspect.isclass(vat):
                for t, h in vars(vat).items():
                    h = h.fget if isinstance(h, property) else h
                    if not t.startswith("_") and inspect.isfunction(h):
                        ra[f"{md.__name__}.{ten}.{t}"] = h
    return ra


def _chup(so) -> dict:
    nd = so._kho.nd
    anh = {b: frozenset(nd.execute(f"SELECT * FROM {b}").fetchall()) for b in BANG_SO}
    anh["con_hieu_luc"] = tuple(nd.execute(lenh).fetchone()[0] for lenh in (
        "SELECT COUNT(*) FROM nguoi WHERE trang_thai = 'dang_dung'",
        "SELECT COUNT(*) FROM cua_vao WHERE luc_thu_hoi IS NULL",
        "SELECT COUNT(*) FROM phien WHERE luc_thu_hoi IS NULL",
        "SELECT COUNT(*) FROM nhom_zalo_bot WHERE luc_bo IS NULL"))
    return anh


def _cot(so, bang: str, ten: str) -> int:
    return [h[1] for h in so._kho.nd.execute(f"PRAGMA table_info({bang})")].index(ten)


def _trai_loai(so, loai: str, truoc: dict, sau: dict, nguoi_goi) -> list:
    """Những điều một lời gọi đã làm với sổ mà loại đã khai của hàm không cho phép."""
    doi = [b for b in BANG_SO if truoc[b] != sau[b]]
    if loai == "doc":
        return [f"hàm chỉ đọc mà đổi bảng {b}" for b in doi]
    trai = []
    if loai in ("cua_minh", "chi_tai_may"):  # chi_tai_may (1.9h): cũng chỉ đổi dòng của chính người gọi
        for b in doi:
            if b not in COT_CUA_AI:
                trai.append(f"việc của chính mình mà đổi bảng {b}")
            elif {h[_cot(so, b, COT_CUA_AI[b])] for h in truoc[b] ^ sau[b]} != {nguoi_goi}:
                trai.append(f"việc của chính mình mà đổi dòng của người khác ở bảng {b}")
    elif loai == "siet":
        trai += [f"hàm lấy bớt quyền mà đổi bảng {b}" for b in doi if b not in BANG_CAP_QUYEN]
        trai += [f"hàm lấy bớt quyền mà thêm dòng vào bảng {b}" for b in BANG_CAP_QUYEN
                 if {h[0] for h in sau[b]} - {h[0] for h in truoc[b]}]
        if any(s > t for s, t in zip(sau["con_hieu_luc"], truoc["con_hieu_luc"])):
            trai.append("hàm lấy bớt quyền mà số người, cửa, phiên, nhóm còn hiệu lực lại tăng")
        cot_cap, cu = _cot(so, "vai", "cap"), {h[0]: h for h in truoc["vai"]}
        if any(CAP.index(h[cot_cap]) < CAP.index(cu[h[0]][cot_cap]) for h in sau["vai"] if h[0] in cu):
            trai.append("hàm lấy bớt quyền mà nâng cấp của một vai")
    elif loai == "dang_nhap":
        trai += [f"hàm của lối đăng nhập mà đổi bảng {b}" for b in doi if b not in BANG_DANG_NHAP + ("nguoi", "phien")]
        trai += [f"hàm của lối đăng nhập mà thêm dòng vào bảng {b}" for b in BANG_CAP_QUYEN
                 if {h[0] for h in sau[b]} - {h[0] for h in truoc[b]}]
        if any(s > t for s, t in zip(sau["con_hieu_luc"], truoc["con_hieu_luc"])):
            trai.append("hàm của lối đăng nhập mà số người, cửa, phiên, nhóm còn hiệu lực lại tăng")
        for b, duoc_doi in (("nguoi", ("hai_lop",)), ("phien", ("luc_cuoi", "luc_thu_hoi"))):
            bo = sorted((_cot(so, b, c) for c in duoc_doi), reverse=True)
            gon = lambda cac: {tuple(o for i, o in enumerate(h) if i not in bo) for h in cac}  # noqa: E731
            if gon(truoc[b]) != gon(sau[b]):
                trai.append(f"hàm của lối đăng nhập mà đổi ô khác {duoc_doi} của bảng {b}")
    return trai


def _canh_quet(s):
    """Sổ có thêm bộ não hai, một Quản lý có phiên web và cửa telegram, một dòng model chung, và quyền xem."""
    from loi.nguoi.xem import QuyenXem, ThuXem

    so = s.so
    s.hai = so.tao_bo_nao(s.anh, "Bộ não hai", T0)
    s.ql = gieo(s, "ql", "quan_ly", cua="web")
    s.cua_ql = them_cua(s, s.ql, "ql", "telegram")
    s.phien_ql = so._kho.nd.execute("SELECT ma FROM phien WHERE nguoi = ?", (s.ql,)).fetchone()[0]
    so._dat_model(None, None, Model(loai_model="gia" if so.kho_thu else "claude_goi", ten="model-bia-cua-bai"), T0)
    if so.kho_thu:
        s.nc_ql = so.nhan_dien("web", tai_may("ql-web"), T0)
    else:  # kho thật không trả ngữ cảnh cho ai ngoài Chủ: bài dựng tay ngữ cảnh ĐÚNG như sổ ghi, để thử riêng cái cổng
        s.nc_ql = ngu_canh(nguoi=s.ql, cap="quan_ly", bo_nao=s.bo_nao, cua="web", tai_may=True,
                               phien=ma("phien", 77))
    s.xem = QuyenXem(so, vet_theo_bo_nao(s))
    s.vat = {"SoNguoiThat": so, "QuyenXem": s.xem, "CongNgan": so._cong, "LoiDangNhap": s.dang_nhap}
    s.thu_xem = ThuXem(loai="chat", bo_nao=s.bo_nao, cua_ai=s.ql)
    return s


_SO_TEN_THU = itertools.count(1)  # phiên 1.11b: mời người trùng tên đăng nhập bị chặn, mỗi lượt thử một tên riêng


def _ung_vien(s, nguoi) -> dict:
    """Giá trị thử cho từng TÊN tham số. Hàm mới có tham số tên lạ thì bài đỏ, phải thêm tên đó vào đây."""
    return {"nguoi_bam": nguoi, "nguoi": nguoi, "bo_nao": [s.bo_nao, s.hai], "luc": [T0 + 50], "cap": ["thanh_vien"],
            "ten": [f"Tên thử của bài quét {next(_SO_TEN_THU)}"], "cua_vao": [s.cua_ql], "ket_noi": ["hop_thu_quet"], "bat": [True],
            "chat": [None], "viec": [None], "loai_viec": [LOAI_VIEC[0]], "thu": [s.thu_xem], "cua": ["web"],
            "dau_hieu": [tai_may("ql-web"), tai_may("phien-moi-cua-bai-quet")], "loai": ["khoa_ai"],
            "dinh_danh": ["dinh-danh-cua-bai-quet"], "nhom": ["nhom-cua-bai-quet"], "thiet_bi": ["máy của bài quét"],
            # tham số của các hàm hẹp của lối đăng nhập (phiên nối 1.9i); băm, bí mật, mã đều do bài bịa
            "bam": ["$bam-bia$cua-bai-quet"], "bi_mat": ["BIMATBIACUABAIQUET"], "ham_so": [lambda gt: True],
            "cac_ma": [("ma-bia-quet-1", "ma-bia-quet-2")], "ma": ["ma-bia-quet-1"], "theo": ["nguoi", "dia_chi"],
            "gia_tri": ["gia-tri-bia-cua-bai-quet"], "phien": [s.phien_ql], "duoc": [True, False],
            "buoc": [7], "giu": [s.phien_ql]}  # hai tên của phiên 1.11b


def _thu_theo_loai(s, ten: str, ham, loai: str, nguoi) -> tuple[list, int, int]:
    """Gọi hàm với mọi tổ hợp giá trị thử, mỗi lần chụp sổ trước và sau. Trả (điều trái loại, số lần hàm chạy tới
    cùng, số lần gọi)."""
    uv = _ung_vien(s, nguoi)
    tham_so = [t for t, p in list(inspect.signature(ham).parameters.items())[1:] if p.default is p.empty]
    assert not [t for t in tham_so if t not in uv], f"{ten}: bài quét chưa biết đưa gì cho tham số {tham_so}"
    trai, xong, so_lan = [], 0, 0
    for bo in itertools.product(*(uv[t] for t in tham_so)):
        nguoi_goi = next((x.nguoi for x in bo if type(x) is NguCanhNguoi), None)
        truoc, so_lan = _chup(s.so), so_lan + 1
        try:
            ham(s.vat[ten.split(".")[-2]], *bo)
            xong += 1
        except Exception:  # noqa: BLE001  từ chối, hay sai kiểu: điều bài xét là sổ sau lời gọi
            pass
        trai += [(d, bo) for d in _trai_loai(s.so, loai, truoc, _chup(s.so), nguoi_goi)]
    return trai, xong, so_lan


@bai("T1.37", **NHAN_37)
def test_quet_moi_ham_cong_khai_cua_loi_nguoi_da_xep_loai_va_bi_thu_dung_theo_loai(tao_so):
    """NÊN SỬA 4: bài quét cũ chỉ thử hàm loại cua_vao và doi_nguoi_khac; hàm xếp siet, cua_minh, doc không bị thử gì,
    `QuyenXem` và hàm cấp module không được quét, nên một hàm mời người xếp nhầm là doc thì bài vẫn xanh."""
    from loi.nguoi.so import DUONG, LoiDangNhap, SoNguoiThat

    tat_ca = _moi_ham_cong_khai_cua_loi_nguoi()
    xep = {f"loi.nguoi.so.SoNguoiThat.{t}": loai for t, loai in DUONG.items()} | XEP_LOAI_NGOAI_DUONG
    assert set(tat_ca) == set(xep), set(tat_ca) ^ set(xep)  # hàm công khai mới ở tệp nào của `loi\\nguoi\\` cũng đỏ
    assert set(DUONG.values()) <= LOAI_DUONG
    # 1. Đọc mã nguồn: hàm khai chỉ đọc hay thuần không có lệnh ghi bảng nào và không gọi hàm ghi thẳng
    ghi_thang = _ham_ghi_thang()
    for ten, loai in xep.items():
        nguon = inspect.getsource(tat_ca[ten])
        if loai in ("doc", "thuan"):
            assert not LENH_GHI.search(nguon) and not _goi_ghi_thang(nguon, ghi_thang), ten
        if loai == "thuan":
            assert ".execute(" not in nguon and ".nd" not in nguon and "so_vet" not in nguon, ten
    # 2. Chạy thử trên kho thử với người gọi mạnh nhất (Chủ ngồi tại máy) và một Quản lý: hàm làm được tới đâu thì
    #    sổ sau lời gọi vẫn phải đúng loại đã khai
    s = _canh_quet(tao_so(thu=True))
    da_thu = set()
    # hàm lấy bớt quyền chạy sau cùng vì nó khoá người; hàm hẹp của lối đăng nhập (1.9i) chạy ngay trước đó
    for loai in ("doc", "cua_minh", "chi_tai_may", "dang_nhap", "siet"):
        for ten in sorted(t for t, lo in xep.items() if lo == loai and t.split(".")[-2] in s.vat):
            trai, xong, _ = _thu_theo_loai(s, ten, tat_ca[ten], loai, [s.anh, s.nc_ql, s.ql, s.chu])
            assert not trai, (ten, trai[:3])
            assert xong, f"{ten}: không tổ hợp nào chạy tới cùng, bài chưa thử được hàm này"
            da_thu.add(ten)
    # lớp mới trong `loi\\nguoi\\` thì phải đưa vào `_canh_quet` để hàm của nó được chạy thử; hàm cấp module thì
    # không được khai loại nào ngoài năm loại bài đã có cách giữ
    cua_lop = {t for t in xep if t.split(".")[-2][0].isupper()}
    assert {t.split(".")[-2] for t in cua_lop} == set(s.vat) | {"TuThuChuaCo"}
    assert da_thu == {t for t in cua_lop if xep[t] in ("doc", "cua_minh", "chi_tai_may", "dang_nhap", "siet")}
    assert {t for t in cua_lop if xep[t] == "dang_nhap"} == {
        f"loi.nguoi.so.LoiDangNhap.{t}" for t in _ham_cong_khai(LoiDangNhap) - {
            "mo_phien", "so_mat_khau", "so_hai_lop", "lan_sai", "tim_theo_ten", "doc_phien",  # hai tên cuối: lát 1.11
            "so_ma_du_phong",  # phiên 1.11b
            "ten_nguoi", "liet_ke_nguoi", "liet_ke_phien", "lich_su_dang_nhap"}}  # lát 1.13
    assert {xep[t] for t in set(xep) - cua_lop} <= {"thuan", "doc", "ghi_thang", "mo_so", "dung_dau"}
    # 3. Chính lỗ người kiểm nêu: đem hàm đổi quyền của người khác xếp NHẦM vào loại nhẹ hơn thì bài bắt được
    s = _canh_quet(tao_so(thu=True))
    for ten, nham in (("moi", "doc"), ("moi", "cua_minh"), ("moi", "siet"), ("dat_cap", "doc"), ("mo_phien", "doc"),
                      ("them_cua_vao", "siet"), ("cho_nhom_zalo", "cua_minh"), ("khoa_nguoi", "doc")):
        lop = LoiDangNhap if ten == "mo_phien" else SoNguoiThat
        trai, _, _ = _thu_theo_loai(s, f"{lop.__name__}.{ten}", getattr(lop, ten), nham, [s.anh, s.ql, s.chu])
        assert trai, f"{ten} xếp nhầm là {nham} mà bài không bắt được"
    # loại dang_nhap của phiên nối 1.9i cũng không là chỗ trốn: hàm mời, đặt cấp, gắn lối vào, mở phiên, tạo bộ não,
    # khoá người mà xếp nhầm vào đó thì bài bắt được (cảnh mới, vì các lời gọi ở trên đã đổi sổ)
    s = _canh_quet(tao_so(thu=True))
    for ten in ("moi", "dat_cap", "them_cua_vao", "mo_phien", "tao_bo_nao", "cho_nhom_zalo", "khoa_nguoi"):
        lop = LoiDangNhap if ten == "mo_phien" else SoNguoiThat
        trai, _, _ = _thu_theo_loai(s, f"{lop.__name__}.{ten}", getattr(lop, ten), "dang_nhap", [s.anh, s.ql, s.chu])
        assert trai, f"{ten} xếp nhầm là dang_nhap mà bài không bắt được"
    assert _goi_ghi_thang(inspect.getsource(SoNguoiThat.moi), ghi_thang)  # phần đọc mã nguồn cũng bắt được
    # 4. Kho thật, cổng một ngăn đóng: ngữ cảnh của người khác Chủ (bài dựng tay ĐÚNG như sổ ghi) không đi qua được
    #    hàm nào nhận người, loại gì cũng vậy, và sổ không đổi một dòng
    s = _canh_quet(tao_so())
    for ten in sorted(t for t in xep if t.split(".")[-2] in s.vat and xep[t] != "cua_vao"):
        ham = tat_ca[ten]
        if not {"nguoi_bam", "nguoi"} & set(inspect.signature(ham).parameters):
            continue
        truoc = _chup(s.so)
        _, xong, so_lan = _thu_theo_loai(s, ten, ham, "doc", [s.nc_ql])
        assert so_lan and not xong and _chup(s.so) == truoc, ten
    # 5. Dấu niêm (phiên nối 1.9e). Phần 4 nay đưa ngữ cảnh CÓ dấu thật nên vẫn thử đúng cái cổng một ngăn. Ở đây là
    #    kho thử, nơi Chủ ngồi tại máy và Quản lý làm được các hàm của mình (phần 2 đã cho thấy chạy tới cùng): cũng
    #    đúng các ô đó mà KHÔNG có dấu, hay mang dấu của ngữ cảnh khác, thì không hàm nào nhận người chạy tới cùng,
    #    và sổ không đổi một dòng. Thứ chặn duy nhất ở đây là dấu
    s = _canh_quet(tao_so(thu=True))
    khong_dau = [dataclasses.replace(s.anh, dau=None), dataclasses.replace(s.nc_ql, dau=None),
                 dataclasses.replace(s.nc_ql, dau=s.anh.dau), dataclasses.replace(s.anh, tai_may=False)]
    for ten in sorted(t for t in xep if t.split(".")[-2] in s.vat and xep[t] != "cua_vao"):
        ham = tat_ca[ten]
        if not {"nguoi_bam", "nguoi"} & set(inspect.signature(ham).parameters):
            continue
        truoc = _chup(s.so)
        _, xong, so_lan = _thu_theo_loai(s, ten, ham, "doc", khong_dau)
        assert so_lan and not xong and _chup(s.so) == truoc, ten
