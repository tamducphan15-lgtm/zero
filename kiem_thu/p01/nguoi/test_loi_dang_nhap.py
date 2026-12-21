"""Hàm hẹp của lối đăng nhập (phiên nối 1.9i, bước 17 của phiếu 1.9; bản sửa thiết kế số 6, điểm S1 của báo cáo kiểm
bản sửa 6). Tầng đăng nhập của lát 1.11 chỉ cầm đúng một thứ là lối đăng nhập và không có đường nào tới kho hệ thống;
mọi thứ nó cất hay đọc đi qua các hàm ở đây.

Mỗi luật an toàn một bài: hàm nào cũng chỉ chạy trên đúng đối tượng `mo_so_nguoi` đã phát; băm mật khẩu và bí mật hai
lớp không ra khỏi Sổ người ở dạng đọc được (tệp kho chỉ có dạng đã mã hoá); không hàm nào trả ngữ cảnh có dấu, `Kho`,
Sổ người hay khoá; không hàm nào thành lối đặt cấp hay gắn lối vào; thu hồi và hạn của phiên có hiệu lực ngay; trên
kho thật, ngăn chưa xong thì người khác Chủ không được gì. Mật khẩu, băm, bí mật, mã trong bài đều do bài bịa."""

import copy
import inspect
import types

import pytest

from dung.phu import bai
from loi.hop_dong.chung import TuChoi
from loi.hop_dong.m1_nguoi import KhongBietLaAi, NguCanhNguoi
from loi.kho import mo
from loi.nguoi import so as so_nguoi

from .conftest import KHOA_BAM, KHOA_DANG_NHAP, T0, dau, doc_vet, gan_de_ngan_da_xong, gieo, ma, so_dong_vet, tai_may

NHAN = dict(lat="1.9", ma=[], cau=[3, 4, 242], nguyen_ly=["P6"])
NHAN_37 = dict(lat="1.9", ma=[], cau=[3, 4, 219, 220], nguyen_ly=["P6"])
BAM = "$bam-bia-cua-bai$v=1$muoi-bia$" + "b" * 43  # chuỗi băm bịa, không phải băm của mật khẩu nào
BAM_HAI = "$bam-bia-cua-bai$v=1$muoi-khac$" + "c" * 43
BI_MAT = "BIMATHAILOPBIACUABAI234567ABCDEF"  # bí mật hai lớp bịa
MA_DP = ("ma-du-phong-bia-0001", "ma-du-phong-bia-0002")
MA_CL = "ma-cap-lai-bia-cua-bai-kiem-0001"
DIA_CHI = "dia-chi-bia-cua-bai-203.0.113.77"
BANG_MOI = ("mat_khau", "hai_lop", "ma_du_phong", "khoa_tam", "cap_lai")
BANG_QUYEN = ("vai", "cua_vao", "nhom_zalo_bot", "bo_nao", "bo_nao_mac_dinh", "goi", "model_bo_nao")
NGUOI_LA = ma("nguoi", 999_999)  # đúng khuôn mã, không có trong sổ nào


def _ham_cong_khai() -> set:
    return {t for t, h in vars(so_nguoi.LoiDangNhap).items() if inspect.isfunction(h) and not t.startswith("_")}


def _tham_so(ng: str, phien: str = ma("phien", 999_998), hau: str = "") -> dict:
    """Tham số thật cho TỪNG hàm công khai của lối đăng nhập. Hàm mới chưa có ở đây là bài đỏ."""
    return {"mo_phien": (ng, tai_may("phien-cua-bai" + hau), "máy của bài", T0),
            "dat_mat_khau": (ng, BAM, T0), "so_mat_khau": (ng, lambda b: True),
            "dat_bi_mat_hai_lop": (ng, BI_MAT, T0), "so_hai_lop": (ng, lambda b: True),
            "dat_ma_du_phong": (ng, tuple(m + hau for m in MA_DP), T0), "dung_ma_du_phong": (ng, MA_DP[0] + hau, T0),
            "ghi_lan_sai": ("nguoi", ng, T0), "lan_sai": ("nguoi", ng), "bo_lan_sai": ("nguoi", ng),
            "cat_cap_lai": (ng, MA_CL + hau, T0), "dung_cap_lai": (MA_CL + hau, T0),
            "cham_phien": (phien, T0), "thu_hoi_phien": (ng, T0), "ghi_dang_nhap": (ng, True, T0),
            # ba hàm thêm ở lát 1.11 (phiên 1.11a)
            "tim_theo_ten": ("Chủ thử",), "doc_phien": (phien,), "huy_cap_lai": (ng, T0),
            # bốn hàm thêm ở lát 1.11 (phiên 1.11b)
            "tat_hai_lop": (ng, T0), "dung_buoc_hai_lop": (ng, 7, T0), "so_ma_du_phong": (ng,),
            "thu_hoi_phien_khac": (ng, T0, phien),
            # năm hàm thêm ở lát 1.13 (tên người, danh sách người, phiên, lịch sử đăng nhập, dải mạng)
            "ten_nguoi": (ng,), "liet_ke_nguoi": (), "liet_ke_phien": (ng,), "lich_su_dang_nhap": (ng,),
            "ghi_mang": (ng, "203.0.113.0/24" + hau, T0)}


def _chup(so, cac=BANG_MOI + BANG_QUYEN + ("nguoi", "phien")) -> dict:
    return {b: so._kho.nd.execute(f"SELECT * FROM {b} ORDER BY rowid").fetchall() for b in cac}


def _trong_tep(goc, *tim: bytes) -> dict:
    """Chuỗi byte nào trong `tim` nằm ở tệp nào dưới gốc dữ liệu (dò từng byte mọi tệp, kể cả tệp WAL)."""
    ra = {}
    for tep in sorted(p for p in goc.rglob("*") if p.is_file()):
        nd = tep.read_bytes()
        for t in tim:
            if t in nd:
                ra.setdefault(t, []).append(tep.name)
    return ra


def _chua(gt, *chu: str) -> bool:
    """Giá trị trả về có chứa một trong các chuỗi cấm không (dò cả bên trong bộ, danh sách, từ điển)."""
    if isinstance(gt, (bytes, bytearray)):
        return True  # không hàm nào của lối đăng nhập có lý do trả byte: khoá và gói mã hoá đều là byte
    if isinstance(gt, str):
        return any(c in gt for c in chu)
    if isinstance(gt, dict):
        return any(_chua(k, *chu) or _chua(v, *chu) for k, v in gt.items())
    if isinstance(gt, (tuple, list, set, frozenset)):
        return any(_chua(x, *chu) for x in gt)
    return False


# ---------- chỉ chạy trên đúng đối tượng đã phát ----------


@bai("T1.1", **NHAN)
def test_ham_nao_cua_loi_dang_nhap_cung_chi_chay_tren_dung_doi_tuong_mo_so_nguoi_da_phat(that, tao_so):
    """Như `mo_phien` sau phiên 1.9g (điểm V1): code cầm Sổ người chung mà không cầm lối đăng nhập thì gọi hàm của
    LỚP với một vật giả, một đối tượng dựng không qua hàm dựng, một bản chép, đều bị từ chối và sổ không đổi."""
    lop, so = so_nguoi.LoiDangNhap, that.so
    assert _ham_cong_khai() == set(_tham_so(that.chu)), _ham_cong_khai() ^ set(_tham_so(that.chu))
    assert len(_ham_cong_khai()) >= 15
    khong_qua_ham_dung = object.__new__(lop)
    khong_qua_ham_dung._so = so
    gia = {"vật giả mang ô _so": types.SimpleNamespace(_so=so), "dựng không qua hàm dựng": khong_qua_ham_dung,
           "bản chép": copy.copy(that.dang_nhap), "bản chép sâu của vỏ": copy.copy(copy.copy(that.dang_nhap)),
           "chính Sổ người": so}
    rieng = gieo(that, "rieng", "thanh_vien", cua="web")  # người chỉ có trong sổ của gốc này
    truoc, vet_truoc = _chup(so), so_dong_vet(so)
    for ten, tham_so in _tham_so(that.chu).items():
        for kieu, vat in gia.items():
            with pytest.raises(TuChoi):
                getattr(lop, ten)(vat, *tham_so)
            assert _chup(so) == truoc and so_dong_vet(so) == vet_truoc, (ten, kieu)
    # lối của gốc khác chỉ làm việc trên sổ của chính nó: đưa mã một người của gốc này thì như không có ai
    khac = tao_so()
    khac.dang_nhap._so = so  # ô gạch dưới bị gán đè cũng không đổi được sổ của lối
    khac_truoc = _chup(khac.so)
    assert khac.so._nguoi(rieng) is None and so._nguoi(rieng) is not None
    for ten, tham_so in _tham_so(rieng, hau="-khac").items():
        if ten in ("mo_phien", "ghi_dang_nhap"):  # hai hàm này từ chối người không có trong sổ
            with pytest.raises(TuChoi):
                getattr(khac.dang_nhap, ten)(*tham_so)
        else:
            getattr(khac.dang_nhap, ten)(*tham_so)
        assert _chup(so) == truoc, ten
    assert {b for b in khac_truoc if _chup(khac.so)[b] != khac_truoc[b]} <= {"khoa_tam"}  # chỉ sổ đếm lần sai của nó
    # đối tượng thật thì chạy được
    assert that.dang_nhap.dat_mat_khau(that.chu, BAM, T0) is None
    assert that.dang_nhap.so_mat_khau(that.chu, lambda b: b == BAM) is True


@bai("T1.1", **NHAN)
def test_khoa_ma_hoa_dang_nhap_di_vao_bang_tham_so_trong_thi_cac_ham_cat_doc_tu_choi(tao_so, that):
    """Khoá con thứ tư của khoá của lõi đi vào `mo_so_nguoi` như khoá băm: một tham số 32 byte do lối khởi động đưa.
    Sổ người không gọi `khoa_loi` (bài quét của lát 1.6 giữ). Trống thì các hàm cất, đọc băm và bí mật từ chối."""
    khong = tao_so(khoa_dang_nhap=None)
    dn = khong.dang_nhap
    for goi in (lambda: dn.dat_mat_khau(khong.chu, BAM, T0), lambda: dn.so_mat_khau(khong.chu, lambda b: True),
                lambda: dn.dat_bi_mat_hai_lop(khong.chu, BI_MAT, T0), lambda: dn.so_hai_lop(khong.chu, lambda b: True),
                lambda: dn.so_mat_khau(NGUOI_LA, lambda b: True)):  # người lạ cũng từ chối y như vậy
        with pytest.raises(TuChoi, match="khoá mã hoá đăng nhập"):
            goi()
    assert _chup(khong.so, BANG_MOI) == {b: [] for b in BANG_MOI}
    assert dn.mo_phien(khong.chu, dau("phien-khong-khoa"), "máy", T0)  # mở phiên không cần khoá này
    # khoá sai cỡ, sai kiểu, hay trùng khoá băm: từ chối trước khi mở kho (lần mở duy nhất của gốc chưa bị dùng)
    for sai in (b"ngan", b"x" * 31, b"x" * 33, "x" * 32, bytearray(32), 7, KHOA_BAM[:32]):
        with pytest.raises(TuChoi, match="khoá mã hoá đăng nhập"):
            so_nguoi.mo_so_nguoi(that.noi, that.sinh, KHOA_BAM[:32], khoa_dang_nhap=sai)
    assert "khoa_dang_nhap" in inspect.signature(so_nguoi.mo_so_nguoi).parameters
    assert inspect.signature(so_nguoi.mo_so_nguoi).parameters["khoa_dang_nhap"].default is None
    nguon = inspect.getsource(so_nguoi)
    assert "khoa_loi" not in nguon, "Sổ người không nhập, không gọi tệp khoá của lõi"


# ---------- băm mật khẩu, bí mật hai lớp không ra khỏi Sổ người ----------


@bai("T1.1", **NHAN)
def test_bam_mat_khau_va_bi_mat_hai_lop_khong_ra_khoi_so_nguoi_tep_kho_chi_co_dang_da_ma_hoa(thu):
    so, dn, chu = thu.so, thu.dang_nhap, thu.chu
    tv = gieo(thu, "tv", "thanh_vien", cua="web")
    da_thay = []

    def so_sanh(dung):
        def ham(gt):
            da_thay.append(gt)
            return gt == dung
        return ham

    # chưa đặt gì: sai, không gọi hàm so
    assert dn.so_mat_khau(chu, so_sanh(BAM)) is False and dn.so_hai_lop(chu, so_sanh(BI_MAT)) is None
    assert da_thay == []
    ra = [dn.dat_mat_khau(chu, BAM, T0), dn.dat_bi_mat_hai_lop(chu, BI_MAT, T0), dn.dat_mat_khau(tv, BAM_HAI, T0)]
    assert ra == [None, None, None]
    assert dn.so_mat_khau(chu, so_sanh(BAM)) is True and dn.so_mat_khau(chu, so_sanh("khác")) is False
    assert dn.so_hai_lop(chu, so_sanh(BI_MAT)) is True and dn.so_hai_lop(chu, so_sanh("khác")) is False
    assert da_thay == [BAM, BAM, BI_MAT, BI_MAT], "hàm so nhận đúng chuỗi tầng đăng nhập đã đưa"
    assert dn.so_mat_khau(tv, so_sanh(BAM)) is False and dn.so_mat_khau(tv, so_sanh(BAM_HAI)) is True
    assert dn.so_hai_lop(tv, so_sanh(BI_MAT)) is None, "người chưa bật hai lớp: trống, không gọi hàm so"
    # chỉ đúng hay sai: hàm so trả thứ khác True thì là sai
    for la in ("đúng", 1, BAM, [True], object()):
        assert dn.so_mat_khau(chu, lambda b: la) is False and dn.so_hai_lop(chu, lambda b: la) is False
    # ô hai_lop của người do chính hàm đặt bí mật bật, trong sổ
    assert so._kho.nd.execute("SELECT ma FROM nguoi WHERE hai_lop = 1").fetchall() == [(chu,)]
    # đặt lại thì chuỗi cũ không còn đúng
    dn.dat_mat_khau(chu, BAM_HAI, T0 + 1)
    assert dn.so_mat_khau(chu, so_sanh(BAM)) is False and dn.so_mat_khau(chu, so_sanh(BAM_HAI)) is True
    dn.dat_mat_khau(chu, BAM, T0 + 2)
    # trong kho: cột là byte đã mã hoá, không chứa chuỗi gốc; hai lần cất cùng một chuỗi ra hai gói khác nhau
    goi = [h[0] for h in so._kho.nd.execute("SELECT bam_ma_hoa FROM mat_khau UNION ALL SELECT bi_mat_ma_hoa FROM hai_lop")]
    assert len(goi) == 3 and all(type(g) is bytes and len(g) > 28 for g in goi)
    assert not any(c.encode() in g for g in goi for c in (BAM, BAM_HAI, BI_MAT))
    truoc = so._kho.nd.execute("SELECT bam_ma_hoa FROM mat_khau WHERE nguoi = ?", (chu,)).fetchone()[0]
    dn.dat_mat_khau(chu, BAM, T0 + 3)
    assert so._kho.nd.execute("SELECT bam_ma_hoa FROM mat_khau WHERE nguoi = ?", (chu,)).fetchone()[0] != truoc
    # dò từng byte mọi tệp dưới gốc dữ liệu: không băm, không bí mật, không khoá; tên Chủ thì thấy (phép dò có nhìn)
    so._kho.nd.execute("PRAGMA wal_checkpoint(FULL)")
    thay = _trong_tep(thu.goc, BAM.encode(), BAM_HAI.encode(), BI_MAT.encode(), KHOA_DANG_NHAP, "Chủ thử".encode())
    assert set(thay) == {"Chủ thử".encode()}, {k: v for k, v in thay.items() if k != "Chủ thử".encode()}
    # không ở repr, ô của đối tượng, vết
    kin = (BAM, BAM_HAI, BI_MAT, KHOA_DANG_NHAP.hex(), repr(KHOA_DANG_NHAP))
    for vat in (dn, so):
        chu_cua_vat = repr(vat) + repr(getattr(vat, "__dict__", {})) + repr([getattr(vat, t, None) for t in dir(vat)
                                                                              if not t.startswith("__")])
        assert not any(k in chu_cua_vat for k in kin) and repr(KHOA_DANG_NHAP) not in chu_cua_vat
    assert not vars(dn), "lối đăng nhập không giữ gì ở ô của nó: không Sổ người, không khoá"
    assert not any(k in repr(d) for d in doc_vet(so._so_vet) for k in kin)
    # gói của người này chép sang dòng người khác thì không giải được: lời lỗi không mang gì của gói
    so._kho.nd.execute("UPDATE mat_khau SET bam_ma_hoa = (SELECT bam_ma_hoa FROM mat_khau WHERE nguoi = ?) "
                       "WHERE nguoi = ?", (chu, tv))
    so_lan = len(da_thay)
    with pytest.raises(TuChoi) as loi:
        dn.so_mat_khau(tv, so_sanh(BAM))
    assert not any(k in str(loi.value) + repr(loi.value) for k in kin) and len(da_thay) == so_lan
    # chuỗi cất sai kiểu, trống, quá dài: từ chối, lời lỗi không chép lại chuỗi
    for sai in ("", "   ", None, 7, b"byte", "x" * 5000):
        for ham in (dn.dat_mat_khau, dn.dat_bi_mat_hai_lop):
            with pytest.raises(TuChoi) as loi:
                ham(chu, sai, T0 + 4)
            assert "xxxxx" not in str(loi.value)


@bai("T1.1", **NHAN)
def test_nguoi_khong_co_trong_so_hay_da_bi_khoa_thi_tra_nhu_khong_co_gi(thu):
    """Không lộ ai có trong sổ: mã lạ, mã sai khuôn và người đã bị khoá nhận đúng một câu trả lời, không lỗi, không
    dòng nào được cất, không dòng vết nào ngoài dòng đăng nhập hỏng."""
    so, dn = thu.so, thu.dang_nhap
    bi_khoa = gieo(thu, "bk", "thanh_vien", cua="web")
    dn.dat_mat_khau(bi_khoa, BAM, T0)
    dn.dat_bi_mat_hai_lop(bi_khoa, BI_MAT, T0)
    dn.dat_ma_du_phong(bi_khoa, MA_DP, T0)
    dn.cat_cap_lai(bi_khoa, MA_CL, T0)
    assert dn.so_mat_khau(bi_khoa, lambda b: b == BAM) is True
    so.khoa_nguoi(thu.anh, bi_khoa, T0 + 1)
    da_goi = []
    ham_so = lambda b: da_goi.append(b) or True  # noqa: E731
    for i, ng in enumerate((bi_khoa, NGUOI_LA, "không phải mã", "")):
        truoc, vet_truoc = _chup(so), so_dong_vet(so)
        ra = (dn.dat_mat_khau(ng, BAM_HAI, T0 + 2), dn.so_mat_khau(ng, ham_so),
              dn.dat_bi_mat_hai_lop(ng, BI_MAT, T0 + 2), dn.so_hai_lop(ng, ham_so),
              dn.dat_ma_du_phong(ng, ("ma-moi-%d-a" % i, "ma-moi-%d-b" % i), T0 + 2),
              dn.dung_ma_du_phong(ng, MA_DP[0], T0 + 2), dn.cat_cap_lai(ng, "ma-cap-lai-khac-%d" % i, T0 + 2),
              dn.thu_hoi_phien(ng, T0 + 2))
        assert ra == (None, False, None, None, None, False, None, 0), (ng, ra)
        assert _chup(so) == truoc and so_dong_vet(so) == vet_truoc and da_goi == [], ng
    assert dn.dung_cap_lai(MA_CL, T0 + 2) is None, "đường dẫn cấp lại của người đã bị khoá không dùng được"
    # sai KIỂU là lỗi của bên gọi, không phải câu hỏi về ai: từ chối rõ, kể cả khi đưa nguyên một ngữ cảnh
    for sai in (None, 7, thu.anh, b"ma"):
        for ten in ("dat_mat_khau", "so_mat_khau", "dat_bi_mat_hai_lop", "so_hai_lop", "dat_ma_du_phong",
                    "dung_ma_du_phong", "cat_cap_lai", "thu_hoi_phien"):
            with pytest.raises(TuChoi):
                getattr(dn, ten)(sai, *_tham_so(thu.chu)[ten][1:])


# ---------- phiên: hạn, chạm, thu hồi ----------


@bai("T1.1", **NHAN)
def test_phien_qua_han_hay_da_thu_hoi_thi_nhan_dien_tu_choi_ngay(that):
    """Hạn tính từ ô `luc_cuoi` đã có và một hằng, không thêm ô vào hợp đồng. Thu hồi có hiệu lực ngay."""
    from loi.hop_dong.m1_nguoi import Phien

    so, dn, chu, han = that.so, that.dang_nhap, that.chu, so_nguoi.HAN_PHIEN
    assert type(han) is int and han > 0
    assert [f.name for f in __import__("dataclasses").fields(Phien)][-5:] == [
        "nguoi", "van_tay_phien", "thiet_bi", "luc_cuoi", "luc_thu_hoi"], "hợp đồng không thêm ô"
    dh = tai_may("phien-co-han")
    phien = dn.mo_phien(chu, dh, "máy nhà", T0)
    assert so.nhan_dien("web", dh, T0 + han).phien == phien, "đúng hạn thì còn vào được"
    tu_choi = so_dong_vet(so, "tu_choi_vao")
    with pytest.raises(KhongBietLaAi):
        so.nhan_dien("web", dh, T0 + han + 1)
    assert so_dong_vet(so, "tu_choi_vao") == tu_choi + 1, "lần từ chối có vết"
    for ham, tham_so in (("da_thay_bao_xem", ("web", dh, T0 + han + 1)),):
        with pytest.raises(TuChoi):
            getattr(so, ham)(*tham_so)
    assert dn.cham_phien(phien, T0 + han + 1) is False, "phiên đã quá hạn không chạm lại cho sống được"
    with pytest.raises(KhongBietLaAi):
        so.nhan_dien("web", dh, T0 + han + 1)
    # chạm khi còn hạn: hạn tính lại từ lần chạm; giờ không lùi
    assert dn.cham_phien(phien, T0 + han) is True
    assert so.nhan_dien("web", dh, T0 + han + 1).nguoi == chu and so.nhan_dien("web", dh, T0 + 2 * han).nguoi == chu
    assert dn.cham_phien(phien, T0 + 5) is True
    assert so._kho.nd.execute("SELECT luc_cuoi FROM phien WHERE ma = ?", (phien,)).fetchone() == (T0 + han,)
    with pytest.raises(KhongBietLaAi):
        so.nhan_dien("web", dh, T0 + 2 * han + 1)
    assert dn.cham_phien(ma("phien", 424_242), T0) is False and dn.cham_phien("không phải mã", T0) is False
    # thu hồi một phiên: lần nhận diện kế tiếp bị từ chối, phiên khác của cùng người không sao
    vet_quyen = so_dong_vet(so, "doi_quyen")
    assert dn.thu_hoi_phien(chu, T0 + han + 2, phien) == 1
    assert so_dong_vet(so, "doi_quyen") == vet_quyen + 1
    with pytest.raises(KhongBietLaAi):
        so.nhan_dien("web", dh, T0 + han + 2)
    assert dn.cham_phien(phien, T0 + han + 2) is False and dn.thu_hoi_phien(chu, T0 + han + 3, phien) == 0
    assert so_dong_vet(so, "doi_quyen") == vet_quyen + 1, "thu hồi thứ không còn thì không ghi vết"
    assert so.nhan_dien("web", tai_may("chu-web"), T0 + 3).nguoi == chu
    # phiên của người khác không thu hồi được bằng mã người này
    khac = gieo(that, "khac", "thanh_vien", cua="web")
    assert dn.thu_hoi_phien(khac, T0 + 4, so.nhan_dien("web", tai_may("chu-web"), T0 + 3).phien) == 0
    # thu hồi mọi phiên của một người
    dn.mo_phien(chu, dau("phien-ba"), "điện thoại", T0 + 4)
    assert dn.thu_hoi_phien(chu, T0 + 5) == 2
    for d in (tai_may("chu-web"), dau("phien-ba")):
        with pytest.raises(KhongBietLaAi):
            so.nhan_dien("web", d, T0 + 5)
    assert so._kho.nd.execute("SELECT COUNT(*) FROM phien WHERE nguoi = ? AND luc_thu_hoi IS NULL", (chu,)).fetchone()[0] == 0
    assert so._kho.nd.execute("SELECT COUNT(*) FROM phien WHERE nguoi = ? AND luc_thu_hoi IS NULL", (khac,)).fetchone()[0] == 1


@bai("T1.1", **NHAN)
def test_khoa_nguoi_thu_hoi_moi_phien_cua_nguoi_do_trong_cung_giao_dich(thu):
    so, dn = thu.so, thu.dang_nhap
    tv = gieo(thu, "tv", "thanh_vien", cua="web")
    dn.mo_phien(tv, tai_may("tv-phien-hai"), "máy hai", T0)
    con = lambda ng: so._kho.nd.execute(  # noqa: E731
        "SELECT COUNT(*) FROM phien WHERE nguoi = ? AND luc_thu_hoi IS NULL", (ng,)).fetchone()[0]
    assert con(tv) == 2 and so.nhan_dien("web", tai_may("tv-web"), T0).nguoi == tv
    # cùng giao dịch: bước thu hồi phiên hỏng thì người cũng chưa bị khoá (bài chặn bằng một trigger của bài)
    so._kho.nd.execute("CREATE TRIGGER bai_chan_thu_hoi BEFORE UPDATE OF luc_thu_hoi ON phien BEGIN "
                       "SELECT RAISE(ABORT, 'bai chan'); END")
    with pytest.raises(Exception, match="bai chan"):
        so.khoa_nguoi(thu.anh, tv, T0 + 1)
    assert so._kho.nd.execute("SELECT trang_thai FROM nguoi WHERE ma = ?", (tv,)).fetchone() == ("dang_dung",)
    assert con(tv) == 2 and not so._kho.nd.in_transaction
    so._kho.nd.execute("DROP TRIGGER bai_chan_thu_hoi")
    so.khoa_nguoi(thu.anh, tv, T0 + 2)
    assert con(tv) == 0 and con(thu.chu) == 1, "chỉ phiên của người bị khoá"
    assert so._kho.nd.execute("SELECT DISTINCT luc_thu_hoi FROM phien WHERE nguoi = ?", (tv,)).fetchall() == [(T0 + 2,)]
    for d in (tai_may("tv-web"), tai_may("tv-phien-hai")):
        with pytest.raises(TuChoi):
            so.nhan_dien("web", d, T0 + 3)


# ---------- dòng vết loại dang_nhap (câu 242) ----------


@bai("T1.1", **NHAN)
def test_moi_lan_dang_nhap_dat_hay_khong_dat_co_mot_dong_vet_khong_chua_mat_khau_ma_hay_dinh_danh_tho(that):
    so, dn, chu = that.so, that.dang_nhap, that.chu
    truoc = len(doc_vet(so._so_vet))
    assert dn.ghi_dang_nhap(chu, True, T0) is None
    for ly_do in so_nguoi.LY_DO_HONG:
        assert dn.ghi_dang_nhap(chu, False, T0 + 1, ly_do) is None
    dn.ghi_dang_nhap(None, False, T0 + 2, "khong_ro_ai")
    dn.ghi_dang_nhap(NGUOI_LA, False, T0 + 2, "khong_ro_ai")
    dn.ghi_dang_nhap("ten-dang-nhap-tho-nguoi-go", False, T0 + 2, "khong_ro_ai")
    moi = doc_vet(so._so_vet)[truoc:]
    assert len(moi) == 4 + len(so_nguoi.LY_DO_HONG) and {d.loai for d in moi} == {"dang_nhap"}
    assert {d.cua for d in moi} == {"web"} and len(so_nguoi.LY_DO_HONG) >= 3
    assert [(d.nguoi.loai, d.nguoi.ma) for d in moi[:1 + len(so_nguoi.LY_DO_HONG)]] == [("nguoi", chu)] * (
        1 + len(so_nguoi.LY_DO_HONG))
    assert [d.nguoi.loai for d in moi[-3:]] == ["zero"] * 3, "người không có trong sổ: dòng không mang mã bên gọi đưa"
    chu_vet = " ".join(d.noi_dung_da_che for d in moi)
    assert NGUOI_LA not in chu_vet and "ten-dang-nhap-tho" not in chu_vet
    assert "không đạt" in moi[1].noi_dung_da_che and "không đạt" not in moi[0].noi_dung_da_che
    # lý do là danh sách đóng: chữ tự do (mật khẩu, mã, định danh thô) không có đường vào vết
    n = len(doc_vet(so._so_vet))
    for sai in ((chu, False, T0, "mat-khau-nguoi-go-Abc123"), (chu, False, T0, None), (chu, True, T0, "sai_mat_khau"),
                (chu, "đạt", T0), (chu, 1, T0), (chu, True, "giờ"), (7, True, T0), (that.anh, True, T0),
                (NGUOI_LA, True, T0), (None, True, T0)):
        with pytest.raises(TuChoi) as loi:
            dn.ghi_dang_nhap(*sai)
        assert "Abc123" not in str(loi.value)
    assert len(doc_vet(so._so_vet)) == n
    assert "dang_nhap" in __import__("loi.vet.so", fromlist=["x"]).LOAI_GIU_LAU, "câu 242: dòng đăng nhập giữ 5 năm"


# ---------- mã dự phòng, sổ khoá tạm, đường dẫn cấp lại ----------


@bai("T1.1", **NHAN)
def test_ma_du_phong_dung_mot_lan_so_khoa_tam_dem_theo_nguoi_va_dia_chi_duong_dan_cap_lai_24_gio_mot_lan(thu):
    so, dn, chu = thu.so, thu.dang_nhap, thu.chu
    tv = gieo(thu, "tv", "thanh_vien", cua="web")
    # mã dự phòng
    assert dn.dat_ma_du_phong(chu, MA_DP, T0) is None
    assert dn.dung_ma_du_phong(tv, MA_DP[0], T0) is False, "mã của người này không dùng được cho người khác"
    assert dn.dung_ma_du_phong(chu, "ma-khong-co", T0) is False
    assert dn.dung_ma_du_phong(chu, MA_DP[0], T0 + 1) is True and dn.dung_ma_du_phong(chu, MA_DP[0], T0 + 2) is False
    dn.dat_ma_du_phong(chu, ("ma-du-phong-bia-0003",), T0 + 3)  # đặt bộ mới: mã cũ chưa dùng cũng hết
    assert dn.dung_ma_du_phong(chu, MA_DP[1], T0 + 4) is False
    assert dn.dung_ma_du_phong(chu, "ma-du-phong-bia-0003", T0 + 4) is True
    for sai in ((), ("",), ("a", "a"), "mot-chuoi", ("x",) * 3, (7,), tuple(f"ma-{i}" for i in range(40))):
        with pytest.raises(TuChoi):
            dn.dat_ma_du_phong(chu, sai, T0 + 5)
    # sổ khoá tạm: đếm theo người và theo địa chỉ, hai bộ đếm riêng; không tra sổ nên người lạ cũng đếm như nhau
    assert dn.lan_sai("nguoi", chu) == (0, None) and dn.lan_sai("dia_chi", DIA_CHI) == (0, None)
    assert [dn.ghi_lan_sai("nguoi", chu, T0 + i) for i in range(3)] == [1, 2, 3]
    assert dn.ghi_lan_sai("dia_chi", DIA_CHI, T0 + 9) == 1 and dn.ghi_lan_sai("nguoi", NGUOI_LA, T0) == 1
    assert dn.ghi_lan_sai("dia_chi", chu, T0) == 1, "cùng một chuỗi ở hai loại là hai bộ đếm"
    assert dn.lan_sai("nguoi", chu) == (3, T0 + 2) and dn.lan_sai("dia_chi", DIA_CHI) == (1, T0 + 9)
    assert dn.bo_lan_sai("nguoi", chu) is None and dn.lan_sai("nguoi", chu) == (0, None)
    assert dn.ghi_lan_sai("nguoi", chu, T0 + 20) == 1 and dn.lan_sai("dia_chi", DIA_CHI) == (1, T0 + 9)
    assert dn.bo_lan_sai("nguoi", "chưa từng đếm") is None
    for sai in (("ten", chu, T0), ("nguoi", "", T0), ("nguoi", 7, T0), ("dia_chi", DIA_CHI, "giờ"), (None, chu, T0)):
        with pytest.raises(TuChoi):
            dn.ghi_lan_sai(*sai)
    # đường dẫn cấp lại: chỉ cất bản băm, hạn 24 giờ, dùng một lần
    han = so_nguoi.HAN_CAP_LAI
    assert han == 24 * 3600 * 1000
    assert dn.cat_cap_lai(chu, MA_CL, T0) is None
    assert dn.dung_cap_lai("ma-cap-lai-sai", T0 + 1) is None
    assert dn.dung_cap_lai(MA_CL, T0 + han) == chu and dn.dung_cap_lai(MA_CL, T0 + han) is None, "dùng một lần"
    dn.cat_cap_lai(tv, MA_CL + "-hai", T0)
    assert dn.dung_cap_lai(MA_CL + "-hai", T0 + han + 1) is None, "quá 24 giờ"
    assert dn.dung_cap_lai(MA_CL + "-hai", T0 + 1) is None, "đã thử lúc quá hạn thì hết hẳn"
    dn.cat_cap_lai(tv, MA_CL + "-ba", T0)
    dn.cat_cap_lai(tv, MA_CL + "-bon", T0 + 1)  # đường dẫn mới làm đường dẫn cũ chưa dùng hết hiệu lực
    assert dn.dung_cap_lai(MA_CL + "-ba", T0 + 2) is None and dn.dung_cap_lai(MA_CL + "-bon", T0 - 1) is None
    dn.cat_cap_lai(tv, MA_CL + "-nam", T0 + 3)
    assert dn.dung_cap_lai(MA_CL + "-nam", T0 + 4) == tv
    for sai in ("", "  ", None, 7, "x" * 5000):
        with pytest.raises(TuChoi):
            dn.cat_cap_lai(chu, sai, T0)
    # tệp kho không có mã dự phòng, mã cấp lại, địa chỉ ở dạng đọc được
    so._kho.nd.execute("PRAGMA wal_checkpoint(FULL)")
    tho = [m.encode() for m in MA_DP + ("ma-du-phong-bia-0003", MA_CL, MA_CL + "-nam", DIA_CHI)]
    assert set(_trong_tep(thu.goc, *tho, "Chủ thử".encode())) == {"Chủ thử".encode()}
    kin = MA_DP + (MA_CL, DIA_CHI)
    assert not any(k in repr(d) for d in doc_vet(so._so_vet) for k in kin)


# ---------- không thành lối mở phiên thứ hai, lối đặt cấp, lối gắn lối vào; không trả thứ cấm ----------


@bai("T1.37", **NHAN_37)
def test_quet_chay_that_ham_moi_khong_tra_ngu_canh_co_dau_kho_so_nguoi_khoa_va_khong_dat_cap_khong_gan_loi_vao(thu):
    """Bài chạy thật của phiên 1.9g duyệt ô công khai và hàm cấp module; bài này gọi THẬT từng hàm công khai của lối
    đăng nhập, với Chủ và với một Quản lý, rồi xét thứ trả về và sổ sau lời gọi."""
    so, dn = thu.so, thu.dang_nhap
    ql = gieo(thu, "ql", "quan_ly", cua="web")
    phien_ql = so._kho.nd.execute("SELECT ma FROM phien WHERE nguoi = ?", (ql,)).fetchone()[0]

    def cam(gt) -> bool:
        la = lambda x: ((type(x) is NguCanhNguoi) or isinstance(  # noqa: E731
            x, (so_nguoi.LoiDangNhap, so_nguoi.SoNguoiThat, mo.Kho, __import__("sqlite3").Connection, bytes)))
        con = gt.values() if isinstance(gt, dict) else gt if isinstance(gt, (tuple, list, set)) else ()
        return la(gt) or any(la(c) for c in con) or _chua(gt, BAM, BI_MAT, KHOA_DANG_NHAP.hex())

    assert cam(thu.anh) and cam((dn,)) and cam({"k": so._kho}) and cam(KHOA_DANG_NHAP) and cam(("x", BAM))
    assert _ham_cong_khai() == set(_tham_so(ql))
    for i, ng in enumerate((thu.chu, ql)):
        for ten, tham_so in sorted(_tham_so(ng, phien_ql, hau=f"-{i}").items()):
            truoc = _chup(so)
            ra = getattr(dn, ten)(*tham_so)
            sau = _chup(so)
            assert not cam(ra), (ten, type(ra))
            assert ra is None or type(ra) in (bool, int, str, tuple), (ten, type(ra))
            # không hàm nào đổi cấp, lối vào, nhóm, bộ não, gói, model
            assert {b for b in BANG_QUYEN if truoc[b] != sau[b]} == set(), ten
            # bảng người: chỉ ô hai_lop, và chỉ ở hàm đặt bí mật hai lớp
            cot = [h[1] for h in so._kho.nd.execute("PRAGMA table_info(nguoi)")].index("hai_lop")
            bo = lambda cac: [h[:cot] + h[cot + 1:] for h in cac]  # noqa: E731
            assert bo(truoc["nguoi"]) == bo(sau["nguoi"]), ten
            assert truoc["nguoi"] == sau["nguoi"] or ten in ("dat_bi_mat_hai_lop", "tat_hai_lop"), ten
            # phiên mới chỉ ra từ `mo_phien`: các hàm khác không thành lối mở phiên thứ hai
            them = {h[0] for h in sau["phien"]} - {h[0] for h in truoc["phien"]}
            assert (len(them) == 1 and ra in them) if ten == "mo_phien" else not them, ten
            con = lambda cac: sum(1 for h in cac if h[-1] is None)  # noqa: E731
            assert ten == "mo_phien" or con(sau["phien"]) <= con(truoc["phien"]), ten
    # phần nhận người của Sổ người không đổi: cấp vẫn lấy từ `vai`
    dn.mo_phien(thu.chu, tai_may("chu-sau-bai-quet"), "máy nhà", T0)
    assert so.nhan_dien("web", tai_may("chu-sau-bai-quet"), T0).cap == "chu"
    assert {v.cap for v in so.vai_cua(ql).values()} == {"quan_ly"}


@bai("T1.37", **NHAN_37)
def test_kho_that_ngan_chua_xong_ham_moi_khong_cho_nguoi_khac_chu_lam_duoc_gi(that):
    """Cổng một ngăn (câu 219, 220): trên kho thật, trước khi ngăn xong, một Quản lý đã có trong sổ không đặt được
    mật khẩu, không qua được phép so (kể cả khi dòng băm đã nằm sẵn trong kho), không có đường dẫn cấp lại, không
    chạm được phiên, không mở được phiên. Gán đè nguồn `ngan_da_xong` (GÁN ĐÈ CỦA BÀI) thì cũng các lời gọi đó chạy
    được: thứ chặn đúng là cái cổng."""
    so, dn = that.so, that.dang_nhap
    ql = gieo(that, "ql", "quan_ly", cua="web")
    phien_ql = so._kho.nd.execute("SELECT ma FROM phien WHERE nguoi = ?", (ql,)).fetchone()[0]
    da_goi = []
    ham_so = lambda b: da_goi.append(b) or True  # noqa: E731

    def thu_het():
        return (dn.dat_mat_khau(ql, BAM, T0), dn.so_mat_khau(ql, ham_so), dn.dat_bi_mat_hai_lop(ql, BI_MAT, T0),
                dn.so_hai_lop(ql, ham_so), dn.dat_ma_du_phong(ql, MA_DP, T0), dn.dung_ma_du_phong(ql, MA_DP[0], T0),
                dn.cat_cap_lai(ql, MA_CL, T0), dn.dung_cap_lai(MA_CL, T0 + 1), dn.cham_phien(phien_ql, T0 + 1))

    truoc = _chup(so)
    assert thu_het() == (None, False, None, None, None, False, None, None, False) and da_goi == []
    with pytest.raises(so_nguoi.ChuaMoNgan):
        dn.mo_phien(ql, tai_may("ql-phien-moi"), "máy", T0)
    assert _chup(so) == truoc
    # dòng đã nằm sẵn trong kho (đặt lúc ngăn còn mở, hay do ai ghi thẳng): vẫn không qua
    nd = so._kho.nd
    nd.execute("INSERT INTO mat_khau (nguoi, bam_ma_hoa, luc) VALUES (?, ?, ?)",
               (ql, so_nguoi._ma_hoa_dang_nhap(dn, "mat_khau", ql, BAM), T0))
    nd.execute("INSERT INTO cap_lai (ma_bam, nguoi, luc_tao) VALUES (?, ?, ?)", (so._bam("cap_lai", MA_CL), ql, T0))
    assert dn.so_mat_khau(ql, ham_so) is False and da_goi == [] and dn.dung_cap_lai(MA_CL, T0 + 1) is None
    # Chủ thì làm được, ngay trên kho thật
    dn.dat_mat_khau(that.chu, BAM_HAI, T0)
    assert dn.so_mat_khau(that.chu, lambda b: b == BAM_HAI) is True
    # GÁN ĐÈ CỦA BÀI: ngăn đã xong thì cũng lời gọi đó chạy được
    gan_de_ngan_da_xong(so)
    assert dn.so_mat_khau(ql, ham_so) is True and da_goi == [BAM]
    assert dn.cham_phien(phien_ql, T0 + 1) is True
