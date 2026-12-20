"""T1.3 và T1.31: ai mở xem được gì của ai, và lần mở nào cũng để lại một dòng vết.

Thành viên không xem được chat người khác; Quản lý của bộ não và anh xem được. Anh mở mọi nội dung công việc ở mọi bộ
não, không ai nhận tin báo từng lần. Email, lịch cá nhân: anh chỉ xem được khi chính người đó bật, tắt là mất ngay.
Việc của tôi, trí nhớ riêng: không ai khác mở được, kể cả anh.

Phiên nối 1.9c (điểm L2 của báo cáo kiểm an toàn): `mo_xem` tra lại sổ chứ không tin ô `cap` của ngữ cảnh, đi qua
cổng một ngăn, và ghi dòng xem vào Sổ vết của bộ não chứa thứ được mở. Các bài cũ dùng chung một kho thử dựng một lần
cho cả tệp (`canh`), nên đếm vết theo số tăng thêm; bài nào đổi sổ (hạ cấp, khoá) lấy kho riêng. `canh_that` là cùng
những người đó trên KHO THẬT, nơi cổng một ngăn đang đóng."""

import inspect
from types import SimpleNamespace

import pytest

from dung.phu import bai
from kiem_thu.conftest import doi_o, ngu_canh
from kiem_thu.p01.nguoi.conftest import (T0, doc_tin_bao, doc_vet, dung_so, gieo, ma, so_dong_vet, tai_may,
                                         vet_theo_bo_nao)
from loi.hop_dong.chung import TuChoi
from loi.hop_dong.m1_nguoi import NguCanhNguoi

NHAN_3 = dict(lat="1.9", ma=[], cau=[2, 3, 11, 38], nguyen_ly=["C10.4", "C8.4"])
NHAN_3_247 = dict(lat="1.9", ma=[], cau=[2, 3, 11, 38, 247], nguyen_ly=["C10.4", "C8.4"])  # câu 247 làm rõ câu 38
NHAN_31 = dict(lat="1.9", ma=[], cau=[144, 52, 66, 70, 94], nguyen_ly=["C4.6", "P6"])
NHAN_37 = dict(lat="1.9", ma=[], cau=[3, 4, 219, 220], nguyen_ly=["P6"])  # cổng một ngăn, như ở test_cong_mot_ngan
NGUOI_THU = (("ql", "quan_ly", False), ("tv", "thanh_vien", False), ("tv2", "thanh_vien", False),
             ("ch", "chi_hoi", False), ("ql_hai", "quan_ly", True))  # tên, cấp, có ở bộ não hai không
MA_KHONG_CO_TRONG_SO = ma("nguoi", 987_654)


def _nc_tay(s, ten, cap, bo_nao=None, nguoi=None):
    """Một ngữ cảnh DỰNG TAY, không do `nhan_dien` trả: bài tự điền mã người, cấp, bộ não."""
    return ngu_canh(nguoi=nguoi or s.nguoi[ten], cap=cap, bo_nao=bo_nao or s.bo_nao, cua="telegram",
                        tai_may=True, phien=ma("cua_vao", 77))


def _dung_canh(s):
    """Một bộ não có Quản lý, hai Thành viên, một Chỉ hỏi; bộ não hai có Quản lý riêng. `nc[ten]` là ngữ cảnh.
    Kho thử: ngữ cảnh do `nhan_dien` trả. Kho thật: cổng một ngăn đóng, `nhan_dien` không trả ngữ cảnh cho ai ngoài
    Chủ, nên bài dựng tay ngữ cảnh ĐÚNG như sổ ghi (đúng mã, đúng cấp, đúng bộ não) để thử riêng cái cổng."""
    from loi.nguoi.xem import QuyenXem

    so = s.so
    s.hai = so.tao_bo_nao(s.anh, "Bộ não hai", T0)
    s.nguoi, s.nc = {"anh": s.chu}, {"anh": s.anh}
    for ten, cap, o_hai in NGUOI_THU:
        bo_nao = s.hai if o_hai else s.bo_nao
        s.nguoi[ten] = gieo(s, ten, cap, cua="web", bo_nao=bo_nao)
        if so.kho_thu:
            s.nc[ten] = so.nhan_dien("web", tai_may(f"{ten}-web"), T0)  # 1.9d: tại máy chỉ có ở cửa web
        else:
            s.nc[ten] = _nc_tay(s, ten, cap, bo_nao)
    s.nc["khach"] = ngu_canh(nguoi=ma("khach", 5), cap="khach", bo_nao=s.bo_nao, cua="zalo_oa", tai_may=False,
                                 phien=ma("hoi_thoai", 5))
    s.vet_cua = vet_theo_bo_nao(s)
    s.xem = QuyenXem(so, s.vet_cua)
    return s


@pytest.fixture(scope="module")
def hai_canh(tmp_path_factory):
    """Dựng MỘT lần cho cả tệp: cùng những người đó trên một kho thử và trên một kho thật."""
    cha, da_mo = tmp_path_factory.mktemp("xem"), []
    hai = SimpleNamespace(thu=_dung_canh(dung_so(cha / "may_thu", True, da_mo)),
                          that=_dung_canh(dung_so(cha / "may_that", False, da_mo)))
    yield hai
    for kho in da_mo:
        kho.dong()


@pytest.fixture
def canh(hai_canh):
    return hai_canh.thu


@pytest.fixture
def canh_that(hai_canh):
    return hai_canh.that


def _thu(canh, loai, cua_ai, bo_nao=None, **kw):
    from loi.nguoi.xem import ThuXem

    return ThuXem(loai=loai, bo_nao=bo_nao or canh.bo_nao, cua_ai=canh.nguoi[cua_ai], **kw)


def _vet_xem(canh, bo_nao=None):
    """Dòng vết loại xem trong Sổ vết của một bộ não; không nêu bộ não thì của bộ não một rồi bộ não hai."""
    cac = (bo_nao,) if bo_nao else (canh.bo_nao, canh.hai)
    return [v for b in cac for v in doc_vet(canh.vet_cua(b)) if v.loai == "xem"]


def _mo(canh, ai, thu_xem, luc=T0):
    """Đúng khi mở được; lần mở được phải thêm đúng một dòng vết loại xem mang tên người mở, ở Sổ vết của bộ não
    chứa thứ được mở. Kho hệ thống không bao giờ có dòng xem. `ai` là tên trong `canh.nc`, hoặc một ngữ cảnh."""
    nc = canh.nc[ai] if type(ai) is str else ai
    truoc, truoc_het = len(_vet_xem(canh, thu_xem.bo_nao)), len(_vet_xem(canh))
    try:
        canh.xem.mo_xem(nc, thu_xem, luc)
    except TuChoi:
        assert len(_vet_xem(canh)) == truoc_het  # không mở thì không có dòng "đã xem"
        assert so_dong_vet(canh.so, "xem") == 0
        return False
    sau = _vet_xem(canh, thu_xem.bo_nao)
    assert len(sau) == truoc + 1 and sau[-1].nguoi.ma == nc.nguoi and sau[-1].cua == nc.cua
    assert thu_xem.cua_ai in sau[-1].noi_dung_da_che and thu_xem.loai in sau[-1].noi_dung_da_che
    assert len(_vet_xem(canh)) == truoc_het + 1 and so_dong_vet(canh.so, "xem") == 0
    return True


# ---------- T1.3 ----------


@bai("T1.3", **NHAN_3)
def test_thanh_vien_khong_xem_duoc_chat_nguoi_khac(canh):
    chat_tv = _thu(canh, "chat", "tv")
    assert _mo(canh, "tv", chat_tv)  # chat của ai người đó thấy
    for ai in ("tv2", "ch", "khach"):
        assert not _mo(canh, ai, chat_tv), ai
    assert not _mo(canh, "tv", _thu(canh, "chat", "ql"))  # cấp dưới không xem chat của Quản lý
    assert not _mo(canh, "tv", _thu(canh, "chat", "anh"))
    assert not _mo(canh, "khach", _thu(canh, "tep", "tv"))


@bai("T1.3", **NHAN_3_247)
def test_quan_ly_va_anh_xem_duoc_va_co_ghi_vet(canh):
    chat_tv = _thu(canh, "chat", "tv")
    mot, hai = len(_vet_xem(canh, canh.bo_nao)), len(_vet_xem(canh, canh.hai))  # kho chung của tệp: đếm số thêm
    assert _mo(canh, "ql", chat_tv) and _mo(canh, "anh", chat_tv)
    assert not _mo(canh, "ql_hai", chat_tv)  # Quản lý của bộ não khác: bộ não kín
    chat_hai = _thu(canh, "chat", "ql_hai", bo_nao=canh.hai)
    assert not _mo(canh, "ql", chat_hai) and _mo(canh, "anh", chat_hai)  # chỉ anh hỏi chéo được
    assert not _mo(canh, "ql", _thu(canh, "chat", "anh"))  # Quản lý không xem chat của anh
    nguoi_xem = [v.nguoi.ma for v in _vet_xem(canh, canh.bo_nao)[mot:] + _vet_xem(canh, canh.hai)[hai:]]
    assert nguoi_xem == [canh.nguoi["ql"], canh.nguoi["anh"], canh.nguoi["anh"]]
    for bo_nao in (canh.bo_nao, canh.hai):
        assert canh.vet_cua(bo_nao).kiem_chuoi() is None  # các dòng xem nằm trong chuỗi vết lành của bộ não đó
    assert canh.so._so_vet.kiem_chuoi() is None


@bai("T1.3", **NHAN_3)
def test_khong_co_duong_xem_nao_nam_ngoai_vet(canh, monkeypatch):
    from loi.nguoi.xem import QuyenXem

    def ghi_hong(dong, luc):
        raise RuntimeError("sổ vết không ghi được")

    class VetHong:
        ghi = staticmethod(ghi_hong)

    # Sổ vết thật của đúng bộ não đó mà không ghi được: không mở, kể cả anh
    monkeypatch.setattr(canh.vet_cua(canh.bo_nao), "ghi", ghi_hong, raising=False)
    with pytest.raises(RuntimeError):
        canh.xem.mo_xem(canh.nc["anh"], _thu(canh, "chat", "tv"), T0)
    monkeypatch.undo()
    with pytest.raises(TuChoi):  # thứ không phải Sổ vết thật của bộ não đó thì không được coi là vết
        QuyenXem(canh.so, lambda bo_nao: VetHong()).mo_xem(canh.nc["anh"], _thu(canh, "chat", "tv"), T0)
    for sai in (None, object()):
        with pytest.raises(TuChoi):
            QuyenXem(canh.so, sai)
    for sai in (None, canh.so._kho, object()):  # phải là Sổ người thật: quyền xem tra sổ và qua cổng ở đó
        with pytest.raises(TuChoi):
            QuyenXem(sai, canh.vet_cua)
    for khong_phai_nguoi in (None, "anh", canh.nguoi["anh"], {"cap": "chu"}):
        with pytest.raises(TuChoi):
            canh.xem.mo_xem(khong_phai_nguoi, _thu(canh, "chat", "tv"), T0)
    with pytest.raises(TuChoi):  # loại thứ không biết thì không mở
        canh.xem.mo_xem(canh.nc["anh"], _thu(canh, "thu_la", "tv"), T0)
    cong_khai = [t for t in dir(QuyenXem) if not t.startswith("_")]
    assert sorted(cong_khai) == ["cho_chu_xem", "dat_cho_chu_xem", "mo_xem"]  # đúng một đường mở xem


# ---------- T1.31 ----------


@bai("T1.31", **NHAN_31)
def test_anh_mo_duoc_noi_dung_cong_viec_o_moi_bo_nao_khong_ai_nhan_tin_bao(canh):
    truoc = len(_vet_xem(canh))  # kho chung của tệp: đếm số thêm
    for loai in ("chat", "viec", "tep", "email", "lich", "du_an", "team"):
        assert _mo(canh, "anh", _thu(canh, loai, "tv")), loai
        assert _mo(canh, "anh", _thu(canh, loai, "ql_hai", bo_nao=canh.hai)), loai
    assert len(_vet_xem(canh)) == truoc + 14  # mỗi lần mở một dòng vết
    for so_vet in (canh.so._so_vet, canh.vet_cua(canh.bo_nao), canh.vet_cua(canh.hai)):
        assert not doc_tin_bao(so_vet)  # không ai nhận tin báo từng lần
    # email, lịch công ty: Quản lý của bộ não xem được, Thành viên khác thì không
    assert _mo(canh, "ql", _thu(canh, "email", "tv")) and not _mo(canh, "tv2", _thu(canh, "lich", "tv"))


@pytest.mark.parametrize("loai", ["email", "lich"])
@bai("T1.31", **NHAN_31)
def test_email_lich_ca_nhan_anh_chi_xem_duoc_khi_chinh_nguoi_do_bat(loai, canh):
    hop_thu = f"hop_thu_tv_{loai}"  # kho chung của tệp: mỗi ca một tên kết nối, đếm vết theo số thêm
    truoc = [v.loai for v in doc_vet(canh.so._so_vet)].count("doi_cai_dat")
    rieng = _thu(canh, loai, "tv", ca_nhan=True, ket_noi=hop_thu)
    assert _mo(canh, "tv", rieng)  # chủ tài khoản
    assert not _mo(canh, "anh", rieng) and not _mo(canh, "ql", rieng)
    # người khác bật hộ không có nghĩa gì: mỗi người chỉ bật được cho kết nối của chính mình
    canh.xem.dat_cho_chu_xem(canh.nc["anh"], hop_thu, True, T0)
    canh.xem.dat_cho_chu_xem(canh.nc["ql"], hop_thu, True, T0)
    assert not _mo(canh, "anh", rieng)
    canh.xem.dat_cho_chu_xem(canh.nc["tv"], hop_thu, True, T0 + 1)
    assert canh.xem.cho_chu_xem(canh.nguoi["tv"], hop_thu) is True
    assert _mo(canh, "anh", rieng)  # bật là có hiệu lực ngay
    assert not _mo(canh, "ql", rieng) and not _mo(canh, "tv2", rieng)  # chỉ mở cho anh, không mở cho Quản lý
    assert not _mo(canh, "anh", _thu(canh, loai, "tv", ca_nhan=True, ket_noi="hop_thu_khac"))  # bật từng kết nối
    canh.xem.dat_cho_chu_xem(canh.nc["tv"], hop_thu, False, T0 + 2)
    assert not _mo(canh, "anh", rieng)  # tắt là mất ngay
    with pytest.raises(TuChoi):
        canh.xem.dat_cho_chu_xem(canh.nc["khach"], hop_thu, True, T0)
    loai_vet = [v.loai for v in doc_vet(canh.so._so_vet)]
    assert loai_vet.count("doi_cai_dat") - truoc >= 4  # lần bật, tắt nào cũng có vết


@pytest.mark.parametrize("loai", ["viec_cua_toi", "tri_nho_rieng"])
@bai("T1.31", **NHAN_31)
def test_viec_cua_toi_va_tri_nho_rieng_khong_ai_khac_mo_duoc(loai, canh):
    rieng = _thu(canh, loai, "tv")
    assert _mo(canh, "tv", rieng)
    canh.xem.dat_cho_chu_xem(canh.nc["tv"], f"hop_thu_tv_{loai}", True, T0)  # bật cho xem email không mở được phần riêng
    for ai in ("anh", "ql", "tv2", "ch", "ql_hai", "khach"):
        assert not _mo(canh, ai, rieng), ai
        assert not _mo(canh, ai, _thu(canh, loai, "tv", ca_nhan=True, ket_noi=f"hop_thu_tv_{loai}")), ai
    assert _mo(canh, "anh", _thu(canh, loai, "anh")) and not _mo(canh, "ql", _thu(canh, loai, "anh"))


@pytest.mark.parametrize("loai", ["du_an", "team"])
@bai("T1.31", **NHAN_31)
def test_du_an_va_phong_team_mac_dinh_rieng_nguoi_tao_moi_ai_thi_nguoi_do_thay(loai, canh):
    rieng = _thu(canh, loai, "tv")
    assert _mo(canh, "tv", rieng) and _mo(canh, "anh", rieng)
    for ai in ("tv2", "ch", "ql", "ql_hai", "khach"):
        assert not _mo(canh, ai, rieng), ai
    da_moi = _thu(canh, loai, "tv", duoc_moi=(canh.nguoi["tv2"], canh.nguoi["ql_hai"]))
    assert _mo(canh, "tv2", da_moi) and not _mo(canh, "ch", da_moi)
    assert not _mo(canh, "ql_hai", da_moi)  # được mời nhưng đang ở bộ não khác: bộ não vẫn kín


# ---------- phiên nối 1.9c: điểm L2 của báo cáo kiểm an toàn ----------


@bai("T1.37", **NHAN_37)
def test_L2_kho_that_ngu_canh_dung_tay_tu_khai_cap_khong_mo_duoc_chat_nguoi_khac(canh_that):
    """Hai ca người kiểm đã chạy trên KHO THẬT: dựng tay `NguCanhNguoi(nguoi=<mã một Thành viên>, cap="quan_ly")`
    rồi `mo_xem` chat người khác thì được mở, trong khi cùng ngữ cảnh đó qua `theo_bo_nao` bị `ChuaMoNgan`; và người
    Y tự khai `cap="chu"` mở được chat người X. Thêm ca mã người không có trong sổ."""
    from loi.nguoi.so import ChuaMoNgan

    c = canh_that
    assert c.so.kho_thu is False and c.so.ngan_da_xong() is False
    chat_tv2 = _thu(c, "chat", "tv2")
    tu_khai = _nc_tay(c, "tv", "quan_ly")  # mã thật của một Thành viên, tự khai là Quản lý
    truoc = so_dong_vet(c.so, "tu_choi_vao")
    with pytest.raises(ChuaMoNgan):  # cùng một cổng với `theo_bo_nao`, có vết từ chối
        c.xem.mo_xem(tu_khai, chat_tv2, T0)
    assert so_dong_vet(c.so, "tu_choi_vao") == truoc + 1
    with pytest.raises(ChuaMoNgan):
        c.so.theo_bo_nao(tu_khai, c.bo_nao, T0)
    cac_thu = (chat_tv2, _thu(c, "chat", "tv"), _thu(c, "chat", "ql"), _thu(c, "chat", "anh"), _thu(c, "tep", "tv2"),
               _thu(c, "viec", "ch"), _thu(c, "chat", "ql_hai", bo_nao=c.hai))
    for nc in (tu_khai, _nc_tay(c, "tv", "chu"), _nc_tay(c, "ch", "quan_ly"), _nc_tay(c, "ql_hai", "chu"),
               _nc_tay(c, None, "quan_ly", nguoi=MA_KHONG_CO_TRONG_SO),
               _nc_tay(c, None, "chu", nguoi=MA_KHONG_CO_TRONG_SO),
               _nc_tay(c, None, "chu", bo_nao=c.hai, nguoi=MA_KHONG_CO_TRONG_SO)):
        for thu_xem in cac_thu:
            assert not _mo(c, nc, thu_xem), (nc.nguoi, nc.cap, thu_xem.loai)
        with pytest.raises(TuChoi):
            c.xem.dat_cho_chu_xem(nc, "hop_thu_tu_khai", True, T0)
    assert c.so._kho.nd.execute("SELECT COUNT(*) FROM cho_chu_xem WHERE ket_noi = 'hop_thu_tu_khai'").fetchone() == (0,)
    assert _mo(c, "anh", chat_tv2)  # Chủ thật thì vẫn mở được, có vết ở sổ của bộ não


@bai("T1.37", **NHAN_37)
def test_kho_that_cong_dong_quet_quyen_xem_nguoi_khong_phai_chu_khong_mo_xem_duoc_gi(canh_that):
    """Bài T1.37 quét cả `QuyenXem`: trên kho thật, cổng một ngăn đóng, người không phải Chủ đưa ngữ cảnh ĐÚNG như
    sổ ghi (kể cả Quản lý, kể cả mở thứ của chính mình) cũng không qua được hàm công khai nào của `QuyenXem` có nhận
    ngữ cảnh. Hàm công khai mới của `QuyenXem` mà chưa có trong bảng dưới là bài đỏ."""
    from loi.nguoi import xem as mo_dun
    from loi.nguoi.so import ChuaMoNgan
    from loi.nguoi.xem import LOAI_THU, QuyenXem, ThuXem

    c = canh_that
    assert c.so.kho_thu is False and c.so.ngan_da_xong() is False
    duong = {"mo_xem": lambda nc, thu_xem: (nc, thu_xem, T0),
             "dat_cho_chu_xem": lambda nc, thu_xem: (nc, "hop_thu_quet", True, T0)}
    chi_doc = {"cho_chu_xem"}  # hỏi một cờ bằng mã người, không nhận ngữ cảnh, không mở thứ gì
    cong_khai = {t for t, h in vars(QuyenXem).items() if inspect.isfunction(h) and not t.startswith("_")}
    assert cong_khai == set(duong) | chi_doc
    for ten in cong_khai:  # hàm nào nhận giờ là hàm làm việc thay một người: phải nằm trong bảng bị thử
        assert ("luc" in inspect.signature(getattr(QuyenXem, ten)).parameters) == (ten in duong), ten
    assert not [t for t, h in vars(mo_dun).items()  # tệp quyền xem không có hàm cấp module nào để đi vòng
                if inspect.isfunction(h) and h.__module__ == mo_dun.__name__]
    dem_co = lambda: c.so._kho.nd.execute("SELECT COUNT(*) FROM cho_chu_xem").fetchone()[0]  # noqa: E731
    truoc_co = dem_co()
    for ten, cap, _ in NGUOI_THU:
        nc = c.nc[ten]
        assert nc.cap == cap == c.so.vai_cua(c.nguoi[ten])[nc.bo_nao].cap  # ngữ cảnh đúng như sổ đang ghi
        cac_thu = [ThuXem(loai=loai, bo_nao=nc.bo_nao, cua_ai=c.nguoi[cua]) for loai in LOAI_THU
                   for cua in (ten, "tv", "anh")]
        cac_thu += [ThuXem(loai="email", bo_nao=nc.bo_nao, cua_ai=c.nguoi[ten], ca_nhan=True, ket_noi="hop_thu_quet"),
                    ThuXem(loai="du_an", bo_nao=nc.bo_nao, cua_ai=c.nguoi["tv"], duoc_moi=(c.nguoi[ten],))]
        for thu_xem in cac_thu:
            for ham, tham_so in duong.items():
                truoc, truoc_xem = so_dong_vet(c.so, "tu_choi_vao"), len(_vet_xem(c))
                with pytest.raises(ChuaMoNgan):
                    getattr(c.xem, ham)(*tham_so(nc, thu_xem))
                assert so_dong_vet(c.so, "tu_choi_vao") == truoc + 1, (ten, ham, thu_xem.loai)  # từ chối có vết
                assert len(_vet_xem(c)) == truoc_xem and so_dong_vet(c.so, "xem") == 0
    assert dem_co() == truoc_co  # không cờ cho chủ xem nào được đặt
    assert not _mo(c, "khach", _thu(c, "chat", "tv"))
    with pytest.raises(TuChoi):
        c.xem.dat_cho_chu_xem(c.nc["khach"], "hop_thu_quet", True, T0)
    for loai in ("chat", "viec", "tep", "email", "lich"):  # trên kho thật chỉ Chủ mở xem được, ở mọi bộ não
        assert _mo(c, "anh", _thu(c, loai, "tv")) and _mo(c, "anh", _thu(c, loai, "ql_hai", bo_nao=c.hai)), loai
    assert not _mo(c, "anh", _thu(c, "viec_cua_toi", "tv"))  # luật ai mở được gì không đổi trên kho thật
    c.xem.dat_cho_chu_xem(c.nc["anh"], "hop_thu_cua_anh", True, T0)  # việc của chính Chủ không bị cổng chặn
    assert c.xem.cho_chu_xem(c.nguoi["anh"], "hop_thu_cua_anh") is True


@bai("T1.3", **NHAN_3_247)
def test_L2_quan_ly_bi_ha_cap_roi_bi_khoa_khong_mo_duoc_bang_ngu_canh_cu(thu):
    """Ca người kiểm đã chạy trên kho thử: Quản lý bị hạ xuống Chỉ hỏi, rồi bị KHOÁ; ngữ cảnh lấy trước đó vẫn
    `mo_xem` được chat Thành viên. Kho riêng của bài vì bài đổi sổ."""
    c = _dung_canh(thu)
    so, chat_tv, chat_ql = c.so, _thu(c, "chat", "tv"), _thu(c, "chat", "ql")
    cu = c.nc["ql"]
    assert cu.cap == "quan_ly" and _mo(c, cu, chat_tv)  # lúc còn là Quản lý thì mở được
    so.dat_cap(c.anh, c.nguoi["ql"], c.bo_nao, "chi_hoi", T0 + 1)
    for thu_xem in (chat_tv, _thu(c, "tep", "tv"), _thu(c, "email", "tv"), chat_ql):
        assert not _mo(c, cu, thu_xem, T0 + 2), thu_xem.loai  # ngữ cảnh cũ: sổ nói khác, phải nhận diện lại
    moi = so.nhan_dien("web", tai_may("ql-web"), T0 + 2)
    assert moi.cap == "chi_hoi"
    assert not _mo(c, moi, chat_tv, T0 + 2) and _mo(c, moi, chat_ql, T0 + 2)  # cấp mới: chỉ còn thứ của mình
    so.khoa_nguoi(c.anh, c.nguoi["ql"], T0 + 3)
    for nc in (cu, moi):
        for thu_xem in (chat_tv, chat_ql, _thu(c, "viec_cua_toi", "ql"),
                        _thu(c, "email", "ql", ca_nhan=True, ket_noi="hop_thu_ql")):
            assert not _mo(c, nc, thu_xem, T0 + 4), (nc.cap, thu_xem.loai)  # bị khoá: không mở được gì nữa
        with pytest.raises(TuChoi):
            c.xem.dat_cho_chu_xem(nc, "hop_thu_ql", True, T0 + 4)
    # kho thử không có cổng chặn ngữ cảnh có sẵn, nên chính việc tra lại sổ phải chặn ngữ cảnh tự khai
    for nc in (_nc_tay(c, "tv2", "quan_ly"), _nc_tay(c, "tv2", "chu"), _nc_tay(c, "ch", "thanh_vien"),
               _nc_tay(c, None, "chu", nguoi=MA_KHONG_CO_TRONG_SO),
               _nc_tay(c, None, "quan_ly", nguoi=MA_KHONG_CO_TRONG_SO),
               _nc_tay(c, "ql_hai", "quan_ly", bo_nao=c.bo_nao)):  # Quản lý bộ não hai khai mình ở bộ não một
        assert not _mo(c, nc, chat_tv, T0 + 5), (nc.nguoi, nc.cap)
    assert not _mo(c, "ql_hai", chat_tv, T0 + 5) and _mo(c, "anh", chat_tv, T0 + 5)  # luật cũ giữ nguyên
    # Quản lý còn đúng cấp vẫn không mở thứ của người có la_chu (câu 247); cấp tra từ sổ, không từ ngữ cảnh
    ql2 = gieo(c, "ql2", "quan_ly", cua="web")
    nc_ql2 = so.nhan_dien("web", tai_may("ql2-web"), T0 + 5)
    assert nc_ql2.nguoi == ql2 and _mo(c, nc_ql2, chat_tv, T0 + 5)
    for loai in ("chat", "viec", "tep"):
        assert not _mo(c, nc_ql2, _thu(c, loai, "anh"), T0 + 5), loai


@bai("T1.3", **NHAN_3)
def test_dong_xem_nam_o_so_vet_cua_bo_nao_chua_thu_duoc_mo_khong_o_kho_he_thong(canh):
    from loi.nguoi.xem import QuyenXem, ThuXem

    c = canh
    dem = lambda: (len(_vet_xem(c, c.bo_nao)), len(_vet_xem(c, c.hai)), so_dong_vet(c.so))  # noqa: E731
    mot, hai, he_thong = dem()
    assert _mo(c, "anh", _thu(c, "chat", "tv")) and dem() == (mot + 1, hai, he_thong)
    assert _mo(c, "anh", _thu(c, "chat", "ql_hai", bo_nao=c.hai)) and dem() == (mot + 1, hai + 1, he_thong)
    assert so_dong_vet(c.so, "xem") == 0  # kho hệ thống không có dòng xem nào

    da_goi = []

    class VetGia:
        def ghi(self, dong, luc):
            da_goi.append("ghi")

    def dem_goi(bo_nao):
        da_goi.append(bo_nao)
        return c.vet_cua(bo_nao)

    def nem(bo_nao):
        raise RuntimeError("không mở được sổ của bộ não")

    # hàm trả về không phải Sổ vết thật của ĐÚNG bộ não đó: không mở, không dòng nào được ghi ở đâu
    truoc = dem()
    for sai in (lambda b: None, lambda b: c.so._so_vet, lambda b: c.vet_cua(c.hai), lambda b: VetGia()):
        with pytest.raises(TuChoi):
            QuyenXem(c.so, sai).mo_xem(c.nc["anh"], _thu(c, "chat", "tv"), T0)
    with pytest.raises(RuntimeError):
        QuyenXem(c.so, nem).mo_xem(c.nc["anh"], _thu(c, "chat", "tv"), T0)
    assert dem() == truoc and da_goi == []
    # bộ não không có trong sổ, hay người không được mở: chưa hỏi tới Sổ vết, không sổ nào bị tạo
    la = ma("bo_nao", 4242)
    xem = QuyenXem(c.so, dem_goi)
    with pytest.raises(TuChoi):
        xem.mo_xem(c.nc["anh"], ThuXem(loai="chat", bo_nao=la, cua_ai=c.nguoi["tv"]), T0)
    with pytest.raises(TuChoi):
        xem.mo_xem(c.nc["tv2"], _thu(c, "chat", "tv"), T0)
    assert da_goi == [] and dem() == truoc and not c.noi.so_bo_nao(la).exists()
    xem.mo_xem(c.nc["anh"], _thu(c, "chat", "tv"), T0)
    assert da_goi == [c.bo_nao]
