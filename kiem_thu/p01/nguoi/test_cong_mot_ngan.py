"""T1.37, cổng một ngăn (câu 219, 220): chưa có ngăn thì trên kho thật `nhan_dien` chỉ nhận anh.

Người khác đã có trong sổ, khách ở mọi cửa khách, khoá AI cấp cho người khác, người lạ nhắn bot: từ chối như chưa mở,
có vết. Mời, đặt cấp cho người khác anh bị từ chối ở mọi đường, kể cả anh bấm. Không cờ, biến môi trường, cài đặt nào mở
được; dòng `kiem_ngan` ký sai, vân tay code lệch hay thiếu lượt tự thử đạt: vẫn đóng. Trên kho thử người thử chỉ vào
được qua cổng tại máy. Dòng `kiem_ngan` và khoá trong bài đều bịa, nằm trong kho của `tmp_path`."""

import dataclasses
import inspect
from pathlib import Path
from types import SimpleNamespace

import pytest

from dung.phu import bai
from kiem_thu.p01.nguoi.conftest import T0, dau, doc_vet, gieo, ma, so_dong_vet, tai_may, them_cua
from loi.hop_dong.chung import TuChoi, xuat
from loi.hop_dong.cua import CUA, CUA_KHACH, CUA_NGUOI
from loi.hop_dong.m1_nguoi import ChuaMo, NguCanhNguoi
from loi.hop_dong.ngan import KetQuaBai, KiemNgan

NHAN_37 = dict(lat="1.9", ma=[], cau=[3, 4, 219, 220], nguyen_ly=["P6"])
KHOA_GIA = b"khoa-cua-loi-bia-chi-dung-trong-bai-kiem"
VAN_TAY_CODE = "c" * 64
CAC_DAU = (("ngoai", False), ("ngoai", True), ("tai_may", False), ("tai_may", True), ("cong_khai", False))


def _quan_ly_du_cua(s, ten="ql"):
    """Một Quản lý đã có trong sổ, có dòng ở cả năm cửa của người."""
    nguoi = gieo(s, ten, "quan_ly")
    for cua in CUA_NGUOI:
        if cua != "telegram":
            them_cua(s, nguoi, ten, cua)
    return nguoi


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
def test_kho_that_nguoi_da_co_trong_so_ke_ca_quan_ly_bi_tu_choi_nhu_chua_mo(cua, that):
    so = that.so
    nguoi = _quan_ly_du_cua(that)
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


@bai("T1.37", **NHAN_37)
def test_kho_thu_chi_la_thu_muc_mang_dung_ten(tmp_path):
    from loi.nguoi.bang import la_kho_thu

    for ten, mong in (("ZeroDuLieu-thu", True), ("ZeroDuLieu", False), ("ZeroDuLieu-thu-2", False),
                      ("zerodulieu-thu", False), ("thu", False), ("ZeroDuLieu-thu ", False)):
        assert la_kho_thu(SimpleNamespace(duong=tmp_path / ten / "he_thong.sqlite")) is mong, ten
    assert la_kho_thu(SimpleNamespace(duong=tmp_path / "ZeroDuLieu-thu" / "con" / "he_thong.sqlite")) is False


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
def test_kho_thu_nguoi_thu_chi_vao_duoc_qua_cong_tai_may(cua, thu):
    from loi.nguoi.so import ChuaMoNgan

    so = thu.so
    assert so.kho_thu is True and so.ngan_da_xong() is False
    nguoi = _quan_ly_du_cua(thu)
    for cong, chia in CAC_DAU:
        truoc = so_dong_vet(so, "tu_choi_vao")
        kq = so.nhan_dien(cua, dau(f"ql-{cua}", cong, chia), T0)
        if (cong, chia) == ("tai_may", True):
            assert type(kq) is NguCanhNguoi and (kq.nguoi, kq.cap, kq.tai_may) == (nguoi, "quan_ly", True)
        else:
            assert type(kq) is ChuaMo and so_dong_vet(so, "tu_choi_vao") == truoc + 1, (cong, chia)
    # chủ của kho thử cũng là người thử: từ ngoài thì không vào, không mời được ai
    assert type(so.nhan_dien("web", dau("chu-web"), T0)) is ChuaMo
    with pytest.raises(ChuaMoNgan):
        so.moi(dataclasses.replace(thu.anh, tai_may=False), "Người thử", thu.bo_nao, "thanh_vien", T0)
    assert so.moi(thu.anh, "Người thử", thu.bo_nao, "thanh_vien", T0)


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
