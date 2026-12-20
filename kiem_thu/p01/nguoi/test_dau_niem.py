"""Dấu niêm trên ngữ cảnh người (bản sửa thiết kế số 5, K24; phiên nối 1.9e), nhịp một: ô `dau`, hai hàm của hợp
đồng M1, Sổ người đóng dấu ở đúng các chỗ dựng ngữ cảnh từ sổ, bản giả nhận hàm đóng dấu do bài đưa, và dấu không đi
vào vân tay sổ của băng một ngày mẫu. Bài của nhịp hai (từng tầng từ chối ngữ cảnh không dấu) ở
`test_dau_niem_tung_tang.py`."""

import dataclasses
import importlib.util
import inspect
from pathlib import Path

import pytest

from dung.phu import bai
from kiem_thu.conftest import doi_o, ngu_canh, niem
from kiem_thu.p01.nguoi.conftest import T0, gan_de_ngan_da_xong, gieo, ma, tai_may, dau as dau_hieu
from loi.hop_dong import m1_nguoi as M1
from loi.hop_dong.chung import TuChoi, kiem
from loi.hop_dong.m1_nguoi import NguCanhNguoi, Nhom

NHAN = dict(lat="1.9", ma=[], cau=[3, 4, 11], nguyen_ly=["P6"])
GOC = Path(__file__).resolve().parents[3]


def _tay(**o) -> NguCanhNguoi:
    """Ngữ cảnh DỰNG TAY, không dấu: thứ code cùng tiến trình tự viết ra được."""
    mac_dinh = dict(nguoi=ma("nguoi", 1), cap="chu", bo_nao=ma("bo_nao", 1), cua="web", tai_may=True,
                    phien=ma("phien", 1))
    return NguCanhNguoi(**{**mac_dinh, **o})


@bai("T1.1", **NHAN)
def test_dau_la_hmac_tren_moi_o_con_lai_va_sua_mot_o_la_hong():
    tay = _tay()
    assert tay.dau is None
    co_dau = M1.dong_dau(tay)
    assert type(co_dau.dau) is str and len(co_dau.dau) == 64 and int(co_dau.dau, 16) >= 0
    assert M1.kiem_dau(co_dau) is co_dau and kiem(co_dau) is co_dau
    assert M1.dong_dau(tay) == co_dau  # cùng tiến trình, cùng các ô thì cùng dấu
    # không dấu, dấu rỗng, dấu sai, dấu chép từ ngữ cảnh khác, thứ không phải ngữ cảnh: đều từ chối
    khac = M1.dong_dau(_tay(nguoi=ma("nguoi", 2), cap="quan_ly"))
    for hong in (tay, dataclasses.replace(co_dau, dau=""), dataclasses.replace(co_dau, dau="0" * 64),
                 dataclasses.replace(co_dau, dau=khac.dau), dataclasses.replace(khac, dau=co_dau.dau),
                 dataclasses.replace(co_dau, dau=7), None, "anh", {"cap": "chu"}):
        with pytest.raises(TuChoi, match="dấu niêm"):
            M1.kiem_dau(hong)
    # sửa MỘT ô bất kỳ sau khi đóng dấu thì dấu không còn khớp; mọi ô ngoài `dau` đều nằm trong dấu
    doi = {"nguoi": ma("nguoi", 2), "cap": "quan_ly", "bo_nao": ma("bo_nao", 2), "cua": "khoa_ai", "tai_may": False,
           "phien": ma("phien", 2), "nhom": Nhom(nguoi=(ma("nguoi", 1),), cap_thap_nhat="quan_ly")}
    assert set(doi) == {f.name for f in dataclasses.fields(NguCanhNguoi)} - {"dau"}
    for o, gia_tri in doi.items():
        with pytest.raises(TuChoi, match="dấu niêm"):
            M1.kiem_dau(dataclasses.replace(co_dau, **{o: gia_tri}))
    with pytest.raises(TuChoi, match="dấu niêm"):  # đúng sai và số 1 không lẫn nhau
        M1.kiem_dau(dataclasses.replace(co_dau, tai_may=1))
    with pytest.raises(TuChoi, match="dấu niêm"):
        M1.dong_dau("không phải ngữ cảnh")
    # lớp con của NguCanhNguoi không được coi là ngữ cảnh
    con = type("NguCanhCon", (NguCanhNguoi,), {})
    with pytest.raises(TuChoi, match="dấu niêm"):
        M1.kiem_dau(con(**{f.name: getattr(co_dau, f.name) for f in dataclasses.fields(co_dau)}))


@bai("T1.1", **NHAN)
def test_hop_dong_khong_co_ham_dat_khoa_khong_co_ham_doc_khoa():
    ham = {t: h for t, h in vars(M1).items() if inspect.isfunction(h) and h.__module__ == M1.__name__}
    assert {t for t in ham if not t.startswith("_")} == {"dong_dau", "kiem_dau"}
    assert set(ham) == {"dong_dau", "kiem_dau", "_may_dau", "_dong_dau", "_khop_dau"}
    # hai hàm công khai chỉ nhận ngữ cảnh và gốc dữ liệu (phiên nối 1.9f, điểm M2). Không tham số nào để đưa khoá vào
    assert all(list(inspect.signature(ham[t]).parameters) == ["ngu_canh", "goc"] for t in ("dong_dau", "kiem_dau"))
    # khoá không nằm ở biến nào của module, không đọc biến môi trường, không ghi ra tệp
    assert not [t for t, v in vars(M1).items() if isinstance(v, (bytes, bytearray, memoryview))]
    nguon = inspect.getsource(M1)
    for cam in ("environ", "getenv", "open(", ".write", "Path(", "sqlite3"):
        assert cam not in nguon, cam
    assert "token_bytes(32)" in nguon and "sha256" in nguon and "compare_digest" in nguon


@bai("T1.1", **NHAN)
def test_so_nguoi_dong_dau_o_moi_cho_dung_ngu_canh_tu_so(xong, thu):
    s, so = xong, xong.so
    assert M1.kiem_dau(s.anh).cap == "chu"  # nhan_dien, người có la_chu
    gieo(s, "tv", "thanh_vien")
    tv = so.nhan_dien("telegram", dau_hieu("tv-telegram"), T0)  # nhan_dien, người thường
    assert M1.kiem_dau(tv).cap == "thanh_vien"
    so._tra_khach = lambda cua, dinh_danh: (ma("khach", 9), s.bo_nao, ma("hoi_thoai", 9))
    khach = so.nhan_dien("zalo_oa", dau_hieu("khach-9", "cong_khai"), T0)  # nhan_dien, cửa khách
    assert M1.kiem_dau(khach).cap == "khach"
    hai = so.tao_bo_nao(s.anh, "Bộ não hai", T0)
    sang = so.theo_bo_nao(s.anh, hai, T0)  # theo_bo_nao đóng dấu ngữ cảnh trả ra, ô đã đổi nằm trong dấu mới
    assert M1.kiem_dau(sang).bo_nao == hai and sang.dau != s.anh.dau
    dd = gieo(s, "hai", "thanh_vien", cua="zalo_bot")
    so._dat_vai(dd, hai, "chi_hoi", T0)
    chon = so.chon_bo_nao("zalo_bot", dau_hieu("hai-zalo_bot"), hai, T0)  # chon_bo_nao gọi lại nhan_dien
    assert M1.kiem_dau(chon).bo_nao == hai and chon.cap == "chi_hoi"
    assert M1.kiem_dau(thu.anh).tai_may is True  # đường dựng Chủ đầu tiên rồi nhận diện, trên kho thử


@bai("T1.1", **NHAN)
def test_ban_gia_khong_cam_ham_dong_dau_chi_nhan_ham_do_bai_dua():
    from loi.hop_dong.gia.m1_nguoi import SoNguoiGia
    from loi.hop_dong.gia.the_gioi import tao_the_gioi

    khong, co = tao_the_gioi(), tao_the_gioi(niem=niem)
    for ten in ("anh", "anh_nen", "quan_ly", "nhan_vien", "khach", "nhan_vien_khac"):
        tran, dau = getattr(khong, ten), getattr(co, ten)
        assert tran.dau is None  # không đưa hàm: ngữ cảnh của bản giả không có dấu, chỉ dùng được với bản giả
        with pytest.raises(TuChoi, match="dấu niêm"):
            M1.kiem_dau(tran)
        assert M1.kiem_dau(dau) == dataclasses.replace(tran, dau=dau.dau)  # có hàm: cùng các ô, thêm dấu thật
    assert co.anh_nen.tai_may is False and co.anh.tai_may is True and co.anh_nen.dau != co.anh.dau
    so = SoNguoiGia(niem=niem)
    so.khai("web", "a", ma("nguoi", 1), {ma("bo_nao", 1): "quan_ly"}, ma("phien", 1), la_chu=True)
    assert M1.kiem_dau(so.nhan_dien("web", tai_may("a"), T0)).cap == "chu"
    # cây bản giả không nhắc tới hàm đóng dấu của hợp đồng dưới bất kỳ dạng nào
    for tep in sorted((GOC / "loi" / "hop_dong" / "gia").glob("*.py")):
        assert "dong_dau" not in tep.read_text(encoding="utf-8"), tep.name


@bai("T1.1", **NHAN)
def test_the_gioi_gia_co_so_nguoi_that_dong_dau_lai_ngu_canh_nen(tao_the_gioi_that):
    tg = tao_the_gioi_that()
    for ten in ("anh", "anh_nen", "quan_ly", "nhan_vien", "khach", "nhan_vien_khac"):
        M1.kiem_dau(getattr(tg, ten))
    assert tg.anh_nen == doi_o(tg.anh, tai_may=False)


@bai("T1.1", **NHAN)
def test_dau_khong_di_vao_van_tay_so_cua_bang_mot_ngay_mau():
    from loi.hop_dong.gia.the_gioi import tao_the_gioi

    spec = importlib.util.spec_from_file_location("phat_lai_dau", GOC / "kiem_thu" / "bang" / "phat_lai.py")
    pl = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(pl)
    tran, co = pl.phat_lai(pl.BANG), pl.phat_lai(pl.BANG, lambda: tao_the_gioi(niem=niem))
    assert len(tran["ket_qua"]) == 40 and tran == co  # cùng kết quả, cùng vân tay sổ, có dấu hay không
    assert pl.so_sanh(pl.BANG, lambda: tao_the_gioi(niem=niem)) == []
    # dấu khác hẳn (hàm đóng dấu khác) cũng không đổi vân tay: không ô nào của sổ giữ ngữ cảnh người
    la = pl.phat_lai(pl.BANG, lambda: tao_the_gioi(niem=lambda nc: dataclasses.replace(nc, dau="f" * 64)))
    assert la["van_tay_so"] == tran["van_tay_so"]


@bai("T1.1", **NHAN)
def test_ham_giup_cua_bai_goi_ham_dong_dau_khong_cam_khoa():
    nc = ngu_canh(nguoi=ma("nguoi", 1), cap="chu", bo_nao=ma("bo_nao", 1), cua="web", tai_may=True,
                  phien=ma("phien", 1))
    assert M1.kiem_dau(nc) is nc and M1.kiem_dau(doi_o(nc, tai_may=False)).tai_may is False
    assert niem(_tay()) == M1.dong_dau(_tay())
    nguon = (GOC / "kiem_thu" / "conftest.py").read_text(encoding="utf-8")
    assert "dong_dau" in nguon
    for cam in ("hmac", "sha256", "token_bytes", "_tinh_dau", "_may_dau", "__closure__", "secrets"):
        assert cam not in nguon, cam
