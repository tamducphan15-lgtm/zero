"""T1.37, cổng một ngăn (câu 219, 220): chưa có ngăn thì trên kho thật `nhan_dien` chỉ nhận anh.

Người khác đã có trong sổ, khách ở mọi cửa khách, khoá AI cấp cho người khác, người lạ nhắn bot: từ chối như chưa mở,
có vết. Mời, đặt cấp cho người khác anh bị từ chối ở mọi đường, kể cả anh bấm. Không cờ, biến môi trường, cài đặt nào mở
được; dòng `kiem_ngan` ký sai, vân tay code lệch hay thiếu lượt tự thử đạt: vẫn đóng. Trên kho thử người thử chỉ vào
được qua cổng tại máy; riêng Chủ của kho thử vào được từ mọi cửa của người (câu 246, 249). Kho thật hay kho thử do
hàm `la_kho_thu` của tầng kho nói (câu 237), không do tên thư mục. Gắn lối vào cho chính Chủ: tại máy thì gắn luôn, từ
ngoài bị từ chối (câu 238). Dòng `kiem_ngan` và khoá trong bài đều bịa, nằm trong kho của `tmp_path`.

Bài tái hiện đường vượt rào của báo cáo kiểm an toàn: L1 (ngữ cảnh cấp chu để mở sổ lọt ra ngoài) và L3 ở tầng Sổ
người (lối nối hay thư mục tên kho thử trỏ vào dữ liệu thật; kho thử mở bằng tên viết hoa khác)."""

import dataclasses
import inspect
from pathlib import Path
from types import SimpleNamespace

import pytest

from dung.phu import bai
from kiem_thu.p01.nguoi.conftest import (KHOA_BAM, T0, SinhMa, dau, doc_vet, gieo, ma, noi_thu_muc, quan_ly_du_cua,
                                         so_dong_vet, tai_may, them_cua)
from loi.hop_dong.chung import TuChoi, xuat
from loi.hop_dong.cua import CUA, CUA_KHACH, CUA_NGUOI
from loi.hop_dong.m1_nguoi import ChuaMo, NguCanhNguoi
from loi.hop_dong.ngan import KetQuaBai, KiemNgan

NHAN_37 = dict(lat="1.9", ma=[], cau=[3, 4, 219, 220], nguyen_ly=["P6"])
NHAN_THU = dict(lat="1.9", ma=[], cau=[219, 220, 237, 246, 249], nguyen_ly=["P6"])  # kho thử, bản sửa 5
NHAN_238 = dict(lat="1.9", ma=[], cau=[220, 238], nguyen_ly=["P6"])
NHAN_L1 = dict(lat="1.9", ma=[], cau=[3, 4, 11], nguyen_ly=["P6"])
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
        vet = [v for v in doc_vet(so.so_vet) if v.loai == "tu_choi_vao"]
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
    assert [v.nguoi.ma for v in doc_vet(so.so_vet) if v.loai == "tu_choi_vao"][-1] == nguoi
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
    assert set(DUONG.values()) <= {"cua_vao", "doi_nguoi_khac", "siet", "cua_minh", "doc"}
    ql = _quan_ly_du_cua(that)
    moi = gieo(that, "moi", "thanh_vien", da_thay=False)
    for cua in CUA_NGUOI:
        if cua != "telegram":
            them_cua(that, moi, "moi", cua)
    chup = lambda: [so.kho.nd.execute(f"SELECT * FROM {b} ORDER BY rowid").fetchall()  # noqa: E731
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
                   "cho_nhom_zalo": lambda nb: (nb, "nhom-moi", that.bo_nao, T0)}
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
    gia = NguCanhNguoi(nguoi=ql, cap="quan_ly", bo_nao=that.bo_nao, cua="telegram", tai_may=True,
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
    assert mo.la_kho_thu(that.so.kho) is False and mo.la_kho_thu(thu.so.kho) is True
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

    so, nd = that.so, that.so.kho.nd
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
        if (cong, chia) == ("tai_may", True):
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
            assert nc.tai_may is ((cong, chia) == ("tai_may", True))  # vào từ ngoài không thành "tại máy"
            truoc = so_dong_vet(so, "tu_choi_vao")
            kq = so.nhan_dien(cua, dau(f"ql-{cua}", cong, chia), T0)  # Quản lý ở cùng cửa đó
            if (cong, chia) == ("tai_may", True):
                assert type(kq) is NguCanhNguoi and (kq.nguoi, kq.cap) == (ql, "quan_ly")
            else:
                assert type(kq) is ChuaMo and so_dong_vet(so, "tu_choi_vao") == truoc + 1, (cua, cong, chia)
    for cua in CUA_KHACH:  # khách chưa vào được kho thử từ ngoài, kể cả khách kênh đã biết
        for dinh_danh in ("khach-quen", "khach-la"):
            for cong, chia in (("cong_khai", False), ("ngoai", False), ("ngoai", True), ("tai_may", False)):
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
    so.kho.nd.execute("UPDATE nguoi SET luc_thay_bao_xem = NULL WHERE ma = ?", (thu.chu,))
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


# ---------- câu 238: gắn lối vào cho chính Chủ (NÊN SỬA 2 của báo cáo kiểm an toàn) ----------


@pytest.mark.parametrize("kho", ["that", "thu"])
@bai("T1.37", **NHAN_238)
def test_gan_loi_vao_cho_chinh_chu_tai_may_gan_luon_tu_ngoai_bi_tu_choi(kho, tao_so):
    from loi.nguoi.so import ChuaMoNgan

    s = tao_so(thu=kho == "thu")
    so = s.so
    ql = gieo(s, "ql", "quan_ly")
    dem_cua = lambda: so.kho.nd.execute("SELECT COUNT(*) FROM cua_vao").fetchone()[0]  # noqa: E731
    # đường người kiểm đã nêu: một phiên web của Chủ từ cổng ngoài tự cấp cho mình cửa lâu dài
    for anh_ngoai in (so.nhan_dien("web", dau("chu-web"), T0), dataclasses.replace(s.anh, tai_may=False)):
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
    """Đường người kiểm đã chạy trên kho thật, cổng một ngăn đang đóng: `lot = so.kho.nguoi` (hoặc nhập hằng ngữ cảnh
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
    assert so.kho.nguoi is None and so.kho.so_nguoi_mo is True
    assert _ngu_canh_trong(so) == [] and _ngu_canh_trong(vars(mo_dun), sau=1) == []
    for tep in sorted((GOC_CODE / "loi" / "nguoi").rglob("*.py")):
        chu = tep.read_text(encoding="utf-8")
        assert "NGU_CANH_MO" not in chu and '"nguoi_" + "0"' not in chu, tep.name  # không dựng sẵn người rỗng nào
        assert "cap=\"chu\"" not in chu.replace("cap=\"chu\", bo_nao=ma_bo_nao", ""), tep.name
    # chính đường vượt rào: thứ lấy ra từ đối tượng Sổ người không mở được gì
    lot = so.kho.nguoi
    truoc_xem, la = so_dong_vet(so, "xem"), ma("bo_nao", 55)
    for viec in (lambda: mo.mo_so_bo_nao(noi, lot, hai),
                 lambda: mo.mo_so_bo_nao(noi, lot, la, tao=True),
                 lambda: mo.mo_he_thong(noi, lot),
                 lambda: QuyenXem(so, lambda bo_nao: so.so_vet).mo_xem(
                     lot, ThuXem(loai="chat", bo_nao=hai, cua_ai=ql), T0),
                 lambda: rac.don_rac(noi, lot, so.so_vet, T0),
                 lambda: rac.don_rac(noi, lot, so.so_vet, T0, so="he_thong")):
        with pytest.raises(TuChoi):
            viec()
    assert so_dong_vet(so, "xem") == truoc_xem and not noi.so_bo_nao(la).exists()
    # Sổ người chỉ dựng trên kho do lối riêng mở: kho mở bằng ngữ cảnh của ai đó thì từ chối, để `so.kho.nguoi`
    # không bao giờ là một ngữ cảnh
    kho_chu = mo.mo_he_thong(noi, that.anh)
    try:
        with pytest.raises(TuChoi):
            mo_dun.SoNguoiThat(kho_chu, that.sinh, so.so_vet, KHOA_BAM)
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

    so = mo_so_nguoi(NoiDuLieu(goc), SinhMa(500_000), KHOA_BAM)
    try:
        return so.kho.nd.execute("SELECT COUNT(*) FROM nguoi").fetchone()[0]
    finally:
        so.kho.dong()


@bai("T1.37", **NHAN_THU)
def test_L3_loi_noi_hay_doi_ten_thanh_kho_thu_khong_mo_duoc_so_nguoi_tren_du_lieu_that(tao_so, tmp_path):
    """Đường người kiểm đã chạy: lối nối tên `ZeroDuLieu-thu` trỏ vào dữ liệu thật, mở Sổ người qua lối nối, người
    khác chủ vào được qua cổng tại máy và `moi` ghi thêm một Quản lý vào sổ thật. Rồi: đổi tên thư mục dữ liệu thật."""
    from loi.kho.loi import LoiKho
    from loi.kho.noi import NoiDuLieu
    from loi.nguoi.so import ChuaMoNgan, mo_so_nguoi

    that = tao_so()
    gieo(that, "ql", "quan_ly")
    assert _dem_nguoi(that.goc) == 2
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
    assert _dem_nguoi(that.goc) == 2
    # đổi tên (hay chép) thư mục dữ liệu thật thành tên kho thử: tệp mang dấu that, không mở
    that.so.kho.dong()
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
    thu.so.kho.dong()
    vong = thu.goc.parent / "x" / ".." / thu.goc.name
    (thu.goc.parent / "x").mkdir()
    for goc in (thu.goc.with_name(thu.goc.name.upper()), thu.goc.with_name(thu.goc.name.lower()), vong):
        try:
            so = mo_so_nguoi(NoiDuLieu(goc), SinhMa(600_000), KHOA_BAM)
        except (TuChoi, LoiKho):
            continue
        try:  # hệ tệp phân biệt hoa thường thì đường đó là thư mục khác, không có sổ: không tới được đây
            assert so.kho_thu is True, f"kho thử mở qua {goc.name} mà bị coi là kho thật"
        finally:
            so.kho.dong()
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
    co = {h[0] for h in that.so.kho.nd.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}
    assert co >= {k.TEN for k in bang.KIEU_BANG} | {"bo_nao_mac_dinh", "cho_chu_xem"}  # bước 0002 đã tạo đủ


@bai("T1.37", **NHAN_37)
def test_mo_so_nguoi_va_dung_chu_dau_tien_dua_ky_cho_so_vet_cua_kho_he_thong(tao_so):
    from loi.kho.loi import LoiKho
    from loi.nguoi.so import dung_chu_dau_tien, mo_so_nguoi

    for ham in (mo_so_nguoi, dung_chu_dau_tien):
        ts = inspect.signature(ham).parameters
        assert list(ts)[-1] == "ky" and ts["ky"].default is None, ham.__name__
    da_ky = []

    def ky(chu: str) -> str:
        da_ky.append(chu)
        return "chu-ky-bia:" + chu

    s = tao_so(ky=ky)
    moc = lambda: s.so.kho.nd.execute("SELECT so_dong, chu_ky FROM vet_moc WHERE so = 1").fetchone()  # noqa: E731
    assert da_ky and moc()[1].startswith("chu-ky-bia:")  # dòng vết dựng Chủ đầu tiên đã ký mốc
    truoc = moc()[0]
    gieo(s, "ql", "quan_ly")
    assert type(s.so.nhan_dien("telegram", tai_may("ql-telegram"), T0)) is ChuaMo  # một lần từ chối, có vết
    assert moc()[0] == truoc + 1 and moc()[1] == "chu-ky-bia:" + da_ky[-1]
    with pytest.raises((TuChoi, LoiKho)):  # sổ đã ký thì Sổ người không mở lại được mà thiếu ky
        mo_so_nguoi(s.noi, SinhMa(500_000), KHOA_BAM)
    khong_ky = tao_so()  # ky trống thì mốc không ký, như trước
    assert khong_ky.so.kho.nd.execute("SELECT chu_ky FROM vet_moc WHERE so = 1").fetchone() == (None,)


@bai("T1.37", **NHAN_37)
def test_code_cua_so_nguoi_khong_co_cho_nao_doc_bien_moi_truong_hay_cai_dat():
    thu_muc = Path(__file__).resolve().parents[3] / "loi" / "nguoi"
    cac_tep = sorted(thu_muc.rglob("*.py"))
    assert {t.name for t in cac_tep} >= {"so.py", "cong_ngan.py", "bang.py", "xem.py"}
    for tep in cac_tep:
        chu = tep.read_text(encoding="utf-8")
        for cam in ("environ", "getenv", "cau_hinh", "sys.argv", "kho_that"):
            assert cam not in chu, (tep.name, cam)
    assert not (thu_muc / "dang_nhap").exists()  # thư mục của lát 1.11, lát này không đụng
