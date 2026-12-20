"""T1.21: luật giữa các trường của mục 6.0, M1, M2, M4, hằng cửa vào và ngăn (bản sửa thiết kế số 3): cửa ngoài
hằng `CUA`, ngăn ngoài `NGAN`, tiền là `Tien`, con trỏ sai loại, tệp đính kèm, `dem_dung`, khuôn, `dat_tinh_trang`,
lý do kết thúc, việc của lượt trò chuyện, `bac_model`. Thẻ hỏi (M3) nằm ở `test_hop_dong_the.py`."""

import dataclasses
import hashlib
import inspect
import json
from dataclasses import replace
from datetime import datetime, timedelta, timezone

import pytest

from dung.phu import bai
from loi.hop_dong import chung, cua, ngan
from mau_hop_dong import (BO_NAO, GIO, KIEU, LICH_MOT_LAN, LICH_NGAY, LUC, M1, M2, M3, M4, NGAY, NGUOI, THE, THEO_TEN,
                          TIEN, TINH_TRANG, TIN, VIEC, bc, ct, hai_dau, hop_le, ma, mau, thay, tu_choi, vt)

N = dict(lat="1.3", ma=[], nguyen_ly=["P5"])
VN = timezone(timedelta(hours=7))


def tham(ham) -> list[str]:
    return [p.name for p in inspect.signature(ham).parameters.values() if p.kind is not p.VAR_KEYWORD][1:]


def ms(*ngay_gio) -> int:
    return int(datetime(*ngay_gio, tzinfo=VN).timestamp()) * 1000


def tien(so, loai="VND"):
    return chung.Tien(so=so, loai_tien=loai)


def ngu_canh(ten_cua):
    goc = mau("NguCanhNguoi", cua=ten_cua, tai_may=False)
    if ten_cua in cua.CUA_KHACH:
        return replace(goc, cap="khach", nguoi=ma("khach"), phien=ma("hoi_thoai"))
    if ten_cua == "bo_chay":
        return replace(goc, phien="ca_A1_01")
    return goc if ten_cua == "web" else replace(goc, phien=ma("cua_vao"))


@bai("T1.21", cau=[202, 212], **N)
def test_cua_vao_ngoai_hang_CUA_bi_tu_choi():
    assert cua.CUA == ("web", "telegram", "zalo_bot", "khoa_ai", "claude_code", "zalo_oa", "messenger",
                       "telegram_khach", "zalo_ca_nhan", "web_khach", "binh_luan", "threads", "bo_chay")
    assert len(cua.CUA) == 13 and cua.CUA == cua.CUA_NGUOI + cua.CUA_KHACH + (cua.CUA_BO_CHAY,)
    for ten in ("email", "Web", "zalo", "sms"):
        hai_dau("NguCanhNguoi", ten, cua=ten)
        hai_dau("the", ten, cua_bam=ten)
        hai_dau("cua_vao", ten, loai=ten)
        assert not cua.cua_duoc_vao(ten, la_kho_thu=True)
    for ten in cua.CUA:
        hop_le(ngu_canh(ten))
    for ten in cua.CUA_KHACH + (cua.CUA_BO_CHAY,):  # khách và bộ chạy không có dòng cua_vao
        hai_dau("cua_vao", ten, loai=ten)
    assert not cua.cua_duoc_vao("bo_chay", la_kho_thu=False) and cua.cua_duoc_vao("bo_chay", la_kho_thu=True)
    assert all(cua.cua_duoc_vao(t, la_kho_thu=False) for t in cua.CUA_NGUOI + cua.CUA_KHACH)
    hai_dau("cua_vao", "bo_nao_dang_chon", bo_nao_dang_chon=BO_NAO)  # chỉ với zalo_bot
    hop_le(mau("cua_vao", loai="zalo_bot", bo_nao_dang_chon=BO_NAO))


@bai("T1.21", cau=[202, 212], **N)
def test_ngu_canh_nguoi_va_can_chon_bo_nao():
    hai_dau(ngu_canh("zalo_oa"), "cap", cap="thanh_vien")  # cửa khách thì cấp là khach
    hai_dau(ngu_canh("zalo_oa"), "nguoi", nguoi=NGUOI)  # khách mang ma[khach]
    hai_dau("NguCanhNguoi", "nguoi", nguoi=ma("khach"))
    hai_dau("NguCanhNguoi", "cap", cap="khach")  # cửa của người trong Zero không ra cấp khach
    hai_dau("NguCanhNguoi", "phien", phien=ma("cua_vao"))  # web: ma[phien]
    hai_dau(ngu_canh("telegram"), "phien", phien=ma("phien"))
    hai_dau(ngu_canh("threads"), "phien", phien=ma("phien"))
    hop_le(mau("NguCanhNguoi", nhom=mau("Nhom", cap_thap_nhat="khach")))
    hai_dau("Nhom", "nguoi", nguoi=("chị Nhi",))
    assert M1.KIEU and "CanChonBoNao" in THEO_TEN
    hai_dau("CanChonBoNao", "bo_nao", bo_nao=(BO_NAO,))  # ít nhất hai bộ não
    hai_dau("CanChonBoNao", "bo_nao", bo_nao=(BO_NAO, BO_NAO))
    assert tham(M1.SoNguoi.nhan_dien) == ["cua", "dau_hieu", "luc"]
    assert tham(M1.SoNguoi.da_thay_bao_xem) == ["cua", "dau_hieu", "luc"]  # bản sửa 5, K11
    assert M1.DONG_BAO_XEM == "Chủ hệ thống xem được nội dung trong Zero. Quản lý xem được trong bộ não của mình."
    for loi in (M1.ChuaThayBaoXem, M1.KhongBietLaAi):  # lỗi chứ không phải kết quả trả về, không nằm trong KIEU
        assert issubclass(loi, chung.TuChoi) and loi not in M1.KIEU
    chua_thay = M1.ChuaThayBaoXem(NGUOI)
    assert (chua_thay.nguoi, chua_thay.dong_bao, str(chua_thay)) == (NGUOI, M1.DONG_BAO_XEM, M1.DONG_BAO_XEM)
    assert tham(M1.SoNguoi.chon_nguon) == ["nguoi", "bo_nao", "luc"]
    assert tham(M1.SoNguoi.chon_model) == ["chat", "loai_viec", "bo_nao", "nguoi", "viec"]
    assert "bac_model" in M1.TANG_MODEL


@bai("T1.21", cau=[219, 220], **N)
def test_ngan_ngoai_hang_NGAN_bi_tu_choi_va_ten_theo_mau():
    assert ngan.NGAN == ("chung", "zero-anh", "zero-nhi", "zero-cuong", "zero-codex", "zero-grok", "zero-gemini",
                         "zero-lenh", "zero-api", "zero-web", "zero-cong")
    assert ngan.LOAI_LUOT == ("claude_goi", "claude_api", "chatgpt_goi", "grok_goi", "gemini_goi", "lenh_may",
                              "mcp_tu_viet", "bai_kiem_code", "mo_tep_la", "trinh_duyet", "trinh_duyet_bo_nao",
                              "cong_khai", "bam_go")
    assert dict(ngan.NGAN_CHO) == {
        "claude_goi": "theo_goi", "chatgpt_goi": "theo_goi", "grok_goi": "theo_goi", "gemini_goi": "theo_goi",
        "claude_api": "zero-api", "lenh_may": "zero-lenh", "mcp_tu_viet": "zero-lenh", "bai_kiem_code": "zero-lenh",
        "mo_tep_la": "zero-lenh", "trinh_duyet": "zero-web", "trinh_duyet_bo_nao": "theo_bo_nao",
        "cong_khai": "zero-cong", "bam_go": "chung"}
    assert set(ngan.NGAN_CHO) == set(ngan.LOAI_LUOT) and len(ngan.LOAI_LUOT) == 13
    assert all(v in ngan.NGAN or v in (ngan.THEO_GOI, ngan.THEO_BO_NAO) for v in ngan.NGAN_CHO.values())
    assert dict(ngan.MAU_NGAN) == {"nguoi": "zero-ng-", "web_bo_nao": "zero-web-"}
    with pytest.raises(TypeError):  # không thêm tên vào hằng lúc chạy
        ngan.NGAN_CHO["luot_moi"] = "chung"
    assert isinstance(ngan.NGAN, tuple)
    cua_nguoi, cua_web = ngan.ngan_cua("nguoi", NGUOI), ngan.ngan_cua("web_bo_nao", BO_NAO)
    assert cua_nguoi == "zero-ng-" + NGUOI[-10:].lower() and cua_web == "zero-web-" + BO_NAO[-10:].lower()
    assert len(cua_web) <= 19 and ngan.ngan_hop_le(cua_nguoi) and ngan.ngan_hop_le(cua_web)
    assert ngan.ngan_cua("nguoi", ma("nguoi") [:-3] + "HZX") == "zero-ng-0000000hzx"
    for sai in ("zero-la", "Chung", "zero-ng-ABC", "zero-ng-" + "i" * 10, "zero-ng-" + "0" * 11, "zero-x-" + "0" * 10,
                "zero-ng-" + "A" * 10, "", 7, None):
        assert not ngan.ngan_hop_le(sai) and not ngan.ngan_chay_duoc(sai, True)
    for ten in ngan.NGAN:
        assert ngan.ngan_hop_le(ten)
        assert ngan.ngan_chay_duoc(ten, True) and ngan.ngan_chay_duoc(ten, False) == (ten == "chung")
    assert ngan.ngan_chay_duoc(cua_nguoi, True) and not ngan.ngan_chay_duoc(cua_nguoi, False)
    assert not ngan.ngan_chay_duoc("zero-anh", 1)  # co_ngan phải là đúng thật
    tu_choi(ngan.ngan_cua, "khac", NGUOI)
    tu_choi(ngan.ngan_cua, "nguoi", "nguoi_1")
    tu_choi(ngan.ngan_cua, "nguoi", BO_NAO)
    # goi.ngan và TaiKhoan.ngan chỉ nhận tên hợp lệ; ngăn theo mẫu của người phải là của chính người đó
    for sai in ("zero-la", "zero-ng-ABC"):
        hai_dau("goi", "ngan", ngan=sai)
        hai_dau("TaiKhoan", "ngan", ngan=sai)
    hop_le(mau("goi", ngan=cua_nguoi))
    hai_dau("goi", "ngan", ngan=ngan.ngan_cua("nguoi", ma("nguoi", 9)))
    hai_dau("KetQuaBai", "ma_bai", ma_bai="T1.21")
    assert ngan.KET_QUA_TU_THU == ("dat", "khong_dat", "chua_co") and ngan.LUOT_LENH_MAY == ("lenh_may", "bai_kiem_code")
    assert tham(ngan.GiaoDienNgan.chay) == ["ngan", "loai_luot", "cho_ai", "lenh"]
    assert tham(ngan.GiaoDienNgan.ngan_da_xong) == [] and tham(ngan.TuThuNgan.ket_qua) == []


@bai("T1.21", cau=[48], **N)
def test_tien_la_so_nguyen_kem_loai_tien_khong_nhan_so_thuc():
    hop_le(tien(50_000_000, "USD"))
    assert chung.nhan(chung.Tien, {"so": 0, "loai_tien": "VND"}) == tien(0)
    for sai in (1.5, -1, True, "100", 1e3):
        hai_dau(TIEN, "so", so=sai)
    hai_dau(TIEN, "loai_tien", loai_tien="EUR")
    for sai in (1.5, 150_000, (150_000, "VND"), "150000 VND"):
        hai_dau("lan_chay", "tien", tien=sai)
        hai_dau("muc_tien", "go_ma_tu", go_ma_tu=sai)
    assert "tien" in tu_choi(chung.nhan, M4.LanChay, dict(chung.gui(mau("lan_chay")), tien={"so": 0.5, "loai_tien": "USD"}))
    assert "tien" in tu_choi(chung.nhan, M4.LanChay, dict(chung.gui(mau("lan_chay")), tien={"so": 1}))
    hai_dau("muc_viec", "thu_tu", thu_tu=True)  # đúng, sai không đứng thay số


@bai("T1.21", cau=[48], **N)
def test_con_tro_sai_loai_cho_truong_bi_tu_choi():
    for loai in chung.LOAI_CON_TRO:
        hop_le(ct(loai))
    for loai in chung.LOAI_BANG_CHUNG:
        hop_le(bc(loai))
    for loai in ("ngu_canh", "the", "muc_viec", "ban_luu", "tri_nho", "loi_zero"):
        hai_dau(bc(), "loai", loai=loai)
    hai_dau(ct("lan_goi"), "ma", ma=ma("tin"))  # con trỏ tới bản ghi mang mã của đúng bảng đó
    hai_dau(ct("tin"), "ung_dung", ung_dung="drive")  # ung_dung chỉ với loại tep
    hai_dau(bc("tep"), "ung_dung", ung_dung="drive")  # bằng chứng không bao giờ có ung_dung
    mv = mau("muc_viec")
    hai_dau(mv, "bang_chung", trang_thai="xong")  # sang xong phải có bằng chứng
    for loai in ("lan_goi", "tep", "phieu_kiem"):
        hop_le(thay(mv, trang_thai="xong", bang_chung=bc(loai)))
    for loai in ("tin", "phieu_loi"):
        hai_dau(mv, "bang_chung", trang_thai="xong", bang_chung=bc(loai))
    for chu in ("đã làm xong rồi", ("lan_goi", "x", "y"), 7):
        hai_dau(mv, "bang_chung", trang_thai="xong", bang_chung=chu)
    assert "bang_chung" in tu_choi(chung.kiem, thay(mv, bang_chung=ct("lan_goi")))  # ConTro không đứng thay BangChung
    hop_le(thay(mv, doi_tuong=ct("tin")))
    hai_dau(mv, "doi_tuong", doi_tuong=ct("tep"))
    assert "doi_tuong" in tu_choi(chung.kiem, thay(mv, doi_tuong=replace(ct("tep"), loai="tin", ung_dung="drive")))
    for tt in ("da_dung", "dang_chay", "done", "Xong"):  # đúng năm trạng thái
        hai_dau(mv, tt, trang_thai=tt)
    hai_dau("SoLieu", "nguon", nguon=bc("phieu_kiem"))
    hai_dau("goi_y", "bang_chung", bang_chung="chữ tự do")
    # bước: loại con trỏ của vao, ra theo từng loại bước
    b = mau("buoc")
    hop_le(thay(b, loai="model", vao=ct("ngu_canh"), ra=(ct("tin"), ct("lan_goi"))))
    hop_le(thay(b, loai="cong_cu", vao=ct("lan_goi"), ra=(ct("lan_goi"), ct("tep"))))
    hop_le(thay(b, loai="kiem", vao=ct("muc_viec"), ra=(ct("phieu_kiem"),)))
    hop_le(thay(b, loai="the", vao=ct("lan_goi"), ra=(ct("the"),)))
    hai_dau(b, "vao", loai="model", vao=ct("lan_goi"), ra=(ct("tin"),))
    hai_dau(b, "ra", loai="model", vao=ct("ngu_canh"), ra=(ct("the"),))
    hai_dau(b, "vao", loai="cong_cu", vao=ct("tin"))
    hai_dau(b, "ra", loai="cong_cu", ra=(ct("lan_goi", ma("lan_goi", 2)),))  # ra phải có chính lan_goi đó
    hai_dau(b, "ra", loai="kiem", vao=ct("tep"), ra=(ct("tep"),))
    hai_dau(b, "ra", loai="the", vao=ct("muc_viec"), ra=(ct("tin"),))
    hai_dau(b, "vao", vao="chữ tự do")
    hai_dau(b, "ra", ra=())
    assert "vao" in tu_choi(chung.kiem, thay(b, vao=replace(ct("tep"), ung_dung="drive")))


@bai("T1.21", cau=[48], **N)
def test_tep_dinh_kem_la_con_tro_tep_khong_la_chu():
    hop_le(thay(THE, dinh_kem=(ct("tep"),)))
    hop_le(thay(THE, dinh_kem=(ct("tep", "bao-cao/thang 12.xlsx"), ct("tep", "dr_02", ung_dung="drive"))))
    hai_dau(THE, "dinh_kem", dinh_kem=("bao-cao.xlsx",))  # chuỗi trần
    hai_dau(THE, "dinh_kem", dinh_kem="bao-cao.xlsx")
    hai_dau(THE, "dinh_kem", dinh_kem=())
    hai_dau(THE, "dinh_kem", dinh_kem=(ct("tin"),))  # con trỏ khác loại tep
    for sai in ("..\\x", "a/../x", "a\\..\\x", "C:\\x", "D:x", "c:/x", "/x", "\\x", "\\\\may\\chia\\x", "//may/chia/x"):
        hai_dau(THE, "dinh_kem", dinh_kem=(ct("tep", sai),))
        assert chung.loi_dinh_kem((ct("tep", sai),))
        tu_choi(chung.kiem_dinh_kem, (ct("tep", sai),))
    assert chung.kiem_dinh_kem((ct("tep"),)) == (ct("tep"),) and not chung.loi_dinh_kem((ct("tep", "a..b/x.txt"),))
    assert "bang_chung" in tu_choi(chung.kiem, thay(THE, bang_chung=replace(bc("tep"), ung_dung="drive")))
    assert "doc_thay_o_dau" in tu_choi(
        chung.kiem, thay(THE, ai_khoi_y="doc_thay", doc_thay_o_dau=replace(ct("tep"), ung_dung="drive")))


@bai("T1.21", cau=[48], **N)
def test_ai_lich_tham_so_va_van_tay_cua_gia_tri():
    hai_dau(mau("Ai"), "ma", ma=None)
    hai_dau(mau("Ai"), "ma", ma=ma("khach"))
    hai_dau(chung.Ai(loai="zero"), "ma", ma=NGUOI)
    hop_le(chung.Ai(loai="team", ma=ma("hoi_thoai")))
    hop_le(chung.Ai(loai="ca_bo_nao"))
    hai_dau(chung.Ai(loai="team", ma=ma("hoi_thoai")), "ma", ma=NGUOI)
    hai_dau("viec", "nguoi_giao", nguoi_giao=chung.Ai(loai="khach", ma=ma("khach")))
    hai_dau("viec", "nguoi_lam", nguoi_lam=chung.Ai(loai="team", ma=ma("hoi_thoai")))
    hai_dau("DongTinhHinh", "cho_ai", cho_ai=chung.Ai(loai="zero"))
    # lịch: bảng bắt buộc và phải trống theo từng kieu
    hop_le(LICH_MOT_LAN)
    hop_le(replace(LICH_NGAY, kieu="phut", moi=5, gio_trong_ngay=None))
    hop_le(replace(LICH_NGAY, kieu="tuan", thu=(1, 7)))
    hop_le(replace(LICH_NGAY, kieu="thang", ngay=(31,)))
    hop_le(replace(LICH_NGAY, kieu="nam", ngay=(1,), thang=(12,)))
    hai_dau(LICH_MOT_LAN, "moi", moi=2)
    hai_dau(LICH_MOT_LAN, "gio_trong_ngay", gio_trong_ngay=(60,))
    hai_dau(LICH_NGAY, "moi", moi=0)
    hai_dau(LICH_NGAY, "gio_trong_ngay", gio_trong_ngay=None)
    hai_dau(LICH_NGAY, "gio_trong_ngay", gio_trong_ngay=(1440,))
    hai_dau(LICH_NGAY, "thu", thu=(1,))
    hai_dau(replace(LICH_NGAY, kieu="tuan"), "thu")
    hai_dau(replace(LICH_NGAY, kieu="tuan", thu=(8,)), "thu")
    hai_dau(replace(LICH_NGAY, kieu="thang"), "ngay")
    hai_dau(replace(LICH_NGAY, kieu="thang", ngay=(32,)), "ngay")
    hai_dau(replace(LICH_NGAY, kieu="thang", ngay=(1,), thang=(1,)), "thang")
    hai_dau(replace(LICH_NGAY, kieu="nam", ngay=(1,)), "thang")
    hai_dau(replace(LICH_NGAY, kieu="nam", ngay=(1,), thang=(13,)), "thang")
    hai_dau(replace(LICH_NGAY, kieu="phut"), "gio_trong_ngay")
    hai_dau("viec_cua_toi", "lap", lap=LICH_MOT_LAN)
    hai_dau("thoi_quen", "ngay_nao", ngay_nao=replace(LICH_NGAY, kieu="phut", gio_trong_ngay=None))
    # tham số: cây JSON sâu nhiều nhất 6 tầng, được có số lẻ
    sau6 = {"a": [{"b": [{"c": [1.5, "x", True, None]}]}]}
    hop_le(mau("canh", tham_so=sau6))
    hai_dau("canh", "tham_so", tham_so={"z": sau6})
    hai_dau("canh", "tham_so", tham_so={"a": float("nan")})
    assert chung.TANG_THAM_SO == 6 and not chung.loi_tham_so(12.5)
    # vân tay của một giá trị
    tho = json.dumps(chung.xuat(TIEN), sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    assert tho == '{"loai_tien":"VND","so":150000}'
    assert chung.van_tay_cua(TIEN) == hashlib.sha256(tho.encode("utf-8")).hexdigest()
    assert chung.xuat(chung.Ai(loai="zero")) == {"loai": "zero", "ma": None}
    assert chung.van_tay_cua({"a": (1, 2)}) == chung.van_tay_cua({"a": [1, 2]})
    assert tham(chung.DongHo.luc_nay) == []


@bai("T1.21", cau=[48, 212], **N)
def test_luat_giua_cac_truong_cua_M1():
    n = mau("nguoi", trang_thai="nghi", luc_nghi=LUC, han_xoa_rieng=LUC + 90 * NGAY)
    hop_le(n)
    hai_dau(n, "han_xoa_rieng", han_xoa_rieng=LUC + 89 * NGAY)
    hai_dau(n, "han_xoa_rieng", han_xoa_rieng=None)
    hai_dau(n, "han_xoa_rieng", luc_nghi=None)
    hai_dau("gan_tai_khoan", "khoa_api", khoa_api=ma("khoa"))  # đúng một trong goi, khoa_api
    hai_dau("gan_tai_khoan", "khoa_api", goi=None)
    hop_le(mau("gan_tai_khoan", goi=None, khoa_api=ma("khoa")))
    hai_dau("TaiKhoan", "khoa_api", goi=None)
    hai_dau("model_bo_nao", "nguoi", nguoi=NGUOI)  # nhiều nhất một trong bo_nao, nguoi
    hop_le(mau("model_bo_nao", bo_nao=None))  # dòng chung của cả hệ thống
    # quyền bật riêng ở dòng KHONG_BAT_DUOC bị từ chối; tắt thêm thì dòng nào cũng nhận
    for dong in M2.KHONG_BAT_DUOC:
        hai_dau("BatTat", "bat", dong=dong)
        hop_le(mau("BatTat", dong=dong, bat=False))
        hai_dau("vai", "bat_tat", bat_tat=(mau("BatTat", dong=dong),))
    hai_dau("BatTat", "dong", dong="dong_khong_co")
    hai_dau("vai", "cap", cap="chu")  # vai chỉ có ba cấp
    assert [f.name for f in dataclasses.fields(M1.Goi)].count("ma_dang_nhap") == 0


@bai("T1.21", cau=[48, 200, 212], **N)
def test_luat_giua_cac_truong_cua_M2():
    hai_dau("muc_ung_dung", "loai_hop", ket_noi="gmail")
    hai_dau("muc_ung_dung", "loai_hop", loai_hop="cong_ty")
    hai_dau("muc_ung_dung", "cho_chu_xem", ket_noi="lich", loai_hop="cong_ty", cho_chu_xem=True)
    hai_dau("muc_ung_dung", "cho_chu_xem", cho_chu_xem=True)
    hop_le(mau("muc_ung_dung", ket_noi="gmail", loai_hop="ca_nhan", cho_chu_xem=True, tran_goi_nguoi=tien(2_000_000)))
    hai_dau("duong_ra_mang", "mcp", mcp="mcp_a")
    hai_dau("duong_ra_mang", "mcp", viec=None)
    for sai in ("192.168.1.10", "127.0.0.1", "[::1]", "fe80::1"):
        hai_dau("duong_ra_mang", "ten_mien", ten_mien=(sai,))
    lr = mau("luat_rieng")
    hai_dau(lr, "ca_he_thong", ca_he_thong=True)
    hai_dau(lr, "ca_he_thong", bo_nao=None)
    hai_dau(lr, "ban_do", ban_do=None)
    hai_dau(lr, "pham_vi", kieu="chi_trong_pham_vi")
    hop_le(thay(lr, bo_nao=None, ca_he_thong=True, kieu="chi_trong_pham_vi", pham_vi=mau("PhamViLuat")))
    hai_dau("dung_khan", "tat_ca", bo_nao=BO_NAO)
    hai_dau("dung_khan", "tat_ca", tat_ca=False)
    hop_le(mau("dung_khan", bo_nao=BO_NAO, tat_ca=False))
    hai_dau("cho_phep_toi_het_viec", "han", han=LUC)
    for sai in ("tien", "xoa_han", "trai_luat"):
        hai_dau("cho_phep_toi_het_viec", sai, loai_hanh_dong=sai)
    hai_dau("YDinh", "tin_goc", tin_goc=None)
    hai_dau("YDinh", "khuon", loai="khuon")
    hop_le(M2.YDinh(loai="khuon", khuon=ma("khuon")))
    hop_le(M2.YDinh(loai="doc_thay"))
    hai_dau(TINH_TRANG, "so_tien", so_tien=TIEN)
    hai_dau(TINH_TRANG, "so_tien", co_tien="doc_duoc")
    hai_dau(TINH_TRANG, "so_tien", co_tien="khong_doc_duoc", so_tien=TIEN)
    hop_le(replace(TINH_TRANG, co_tien="doc_duoc", so_tien=TIEN, dem_dung=(mau("dem_dung"),), nhom=mau("Nhom")))
    qd = mau("QuyetDinh")
    hai_dau(qd, "ai_bam", ai_bam=None)
    hai_dau(qd, "dong_bang", dong_bang=None)
    hai_dau(qd, "dong_bang", dong_bang="dong_la")
    hai_dau(qd, "ly_do", ly_do="vi_thich")
    for kq in ("lam", "tu_choi"):  # phai_go_ma chỉ đúng được khi ket_qua là the
        hai_dau(qd, "phai_go_ma", ket_qua=kq, phai_go_ma=True)
    hop_le(thay(qd, phai_go_ma=True))
    hop_le(M2.QuyetDinh(ket_qua="tu_choi", phai_go_ma=False, ly_do="cam_tuyet_doi"))
    assert tham(M2.CuaQuyen.kiem_quyen) == ["nguoi", "cong_cu", "tham_so", "y_dinh", "viec", "tinh_trang"]


def khuon_tien(**doi):
    return mau("khuon", **{**dict(toi_da_lan=tien(500_000), toi_da_thang=tien(5_000_000), da_dung_thang=tien(0),
                                 het_han=LUC + 30 * NGAY), **doi})


@bai("T1.21", cau=[48, 200], **N)
def test_khuon_tran_tien_han_ba_thang_va_van_tay():
    k = mau("khuon")
    assert k.kieu_noi_dung and "kieu_noi_dung" in hai_dau(k, "kieu_noi_dung", kieu_noi_dung=None)
    hop_le(khuon_tien())
    for o in ("toi_da_lan", "toi_da_thang", "da_dung_thang"):  # ba ô trần: có cả ba hoặc không có
        hai_dau(khuon_tien(), o, **{o: None})
        hai_dau(k, "toi_da", **{o: tien(1)})
    hai_dau(khuon_tien(), "het_han", het_han=None)  # có trần thì bắt buộc hạn
    hai_dau(k, "het_han", het_han=LUC)  # hạn phải sau lúc duyệt
    # hạn không muộn hơn luc_duyet cộng 3 tháng dương lịch theo giờ Việt Nam
    for duyet, toi in ((ms(2026, 12, 15, 9, 30), ms(2027, 3, 15, 9, 30)), (ms(2026, 11, 30, 10), ms(2027, 2, 28, 10)),
                       (ms(2027, 1, 31, 23, 59), ms(2027, 4, 30, 23, 59))):
        hop_le(khuon_tien(luc_duyet=duyet, het_han=toi))
        hai_dau(khuon_tien(luc_duyet=duyet), "het_han", het_han=toi + 1)
        hai_dau(mau("khuon", luc_duyet=duyet), "het_han", het_han=toi + NGAY)
    hop_le(mau("khuon", khoang_so=(mau("KhoangSo"),)))
    hai_dau(k, "khoang_so", khoang_so=(mau("KhoangSo", o="o_khong_co"),))
    hai_dau(k, "khoang_so", khoang_so=(mau("KhoangSo"),),
            o_trong=(M2.OTrong(ten="so_tien", kieu="ten_nguoi", lay_tu="pos_tim_khach"),))
    hai_dau("KhoangSo", "tu", tu=10, den=9)
    hop_le(mau("khuon", gio=None, o_trong=None))
    # vân tay khuôn tính trên đúng các trường nội dung; đổi một trường là lệch
    assert M2.TRUONG_VAN_TAY_KHUON == ("viec", "lam_gi", "gui_cho", "kieu_noi_dung", "noi_dung_mau", "o_trong", "gio",
                                       "khoang_so", "pham_vi", "toi_da_lan", "toi_da_thang")
    assert k.van_tay == chung.van_tay_cua({t: getattr(k, t) for t in M2.TRUONG_VAN_TAY_KHUON})
    assert "van_tay" in tu_choi(chung.kiem, replace(k, noi_dung_mau="Mẫu khác"))
    hop_le(replace(k, luc_bo=LUC + GIO))  # trường ngoài danh sách không đổi vân tay


@bai("T1.21", cau=[48, 200], **N)
def test_dem_dung_la_bo_dem_duy_nhat_va_can_dung_hang_CAN():
    d = mau("dem_dung")
    assert M2.dem_dung_du(d)
    assert not M2.dem_dung_du(thay(d, nguoi_bam=None, luc_bam=None))  # khuôn mức trên 0: đủ và có người bấm
    assert not M2.dem_dung_du(thay(d, da_dung=4))
    assert M2.dem_dung_du(thay(d, can=0, da_dung=0, nguoi_bam=None, luc_bam=None))  # việc chỉ đọc
    assert M2.dem_dung_du(thay(d, can=3, da_dung=3))  # khuôn có trần tiền
    shop = thay(d, cua_gi="shop_moi", doi_tuong="pos_moi", nguoi_bam=None, luc_bam=None)
    assert M2.dem_dung_du(shop) and not M2.dem_dung_du(thay(shop, da_dung=4))  # đủ năm là đủ (191)
    bac = thay(d, cua_gi="bac_model", doi_tuong=ma("bac_model"), can=10, da_dung=10, nguoi_bam=None, luc_bam=None)
    assert M2.dem_dung_du(bac) and not M2.dem_dung_du(thay(bac, da_dung=9))
    for cua_gi in ("don", "lich"):
        dl = thay(d, cua_gi=cua_gi, doi_tuong=None, can=50, da_dung=50)
        assert M2.dem_dung_du(dl) and not M2.dem_dung_du(thay(dl, nguoi_bam=None, luc_bam=None))
        hai_dau(dl, "doi_tuong", doi_tuong=ma("khuon"))
        hai_dau(dl, "can", can=5)
    for sai in (7, 50, 10, 1):  # can khác hằng CAN
        hai_dau(d, "can", can=sai)
    hai_dau(bac, "can", can=5)
    hai_dau(shop, "can", can=50)
    hai_dau(d, "doi_tuong", doi_tuong=None)
    hai_dau(d, "doi_tuong", doi_tuong=ma("viec"))
    hai_dau(shop, "doi_tuong", doi_tuong="Shop Mới")
    hai_dau(bac, "doi_tuong", doi_tuong=ma("khuon"))
    hai_dau(d, "luc_bam", luc_bam=None)
    hai_dau(d, "luc_bam", nguoi_bam=None)
    tu_choi(M2.dem_dung_du, thay(d, can=7))
    for kieu in KIEU:  # không kiểu nào khác có ô đếm
        if kieu.TEN != "dem_dung":
            assert not {"da_dung", "can"} & {f.name for f in dataclasses.fields(kieu)}, kieu.TEN


class DongHoGia:
    def __init__(self, luc):
        self.luc = luc

    def luc_nay(self):
        return self.luc


@bai("T1.21", cau=[48, 219, 220], **N)
def test_dat_tinh_trang_khong_nhan_luc_hay_co_ngan_tu_ben_goi():
    co_dinh = dict(nguoi_go_tay=True, co_chu_la=False, nguoi_tai_may=True, co_tien="khong_co",
                   loai_model="claude_goi", la_du_phong=False)
    tt = M2.dat_tinh_trang(lambda: True, DongHoGia(LUC + 5), **co_dinh)
    assert tt == replace(TINH_TRANG, luc=LUC + 5, co_ngan=True)
    assert tham(M2.dat_tinh_trang) == ["dong_ho", "nguoi_go_tay", "co_chu_la", "nguoi_tai_may", "co_tien",
                                       "loai_model", "la_du_phong", "muc_cua_viec", "dem_dung", "so_tien",
                                       "tran_goi_nguoi", "nhom"]
    assert list(inspect.signature(M2.dat_tinh_trang).parameters)[0] == "ngan_da_xong"
    for la in (dict(luc=LUC), dict(co_ngan=True), dict(luc=LUC, co_ngan=True)):
        loi = tu_choi(M2.dat_tinh_trang, lambda: True, DongHoGia(LUC), **co_dinh, **la)
        assert all(k in loi for k in la)

    def hong():
        raise OSError("không đọc được")
    for ham in (hong, lambda: 1, lambda: "đúng", lambda: None, lambda: False):  # chỉ đúng thật mới là có ngăn
        assert M2.dat_tinh_trang(ham, DongHoGia(LUC), **co_dinh).co_ngan is False
    for sai in (1.5, "bây giờ", None, True):  # giờ chỉ là số nguyên của đồng hồ
        tu_choi(M2.dat_tinh_trang, lambda: False, DongHoGia(sai), **co_dinh)
    co_tien = M2.dat_tinh_trang(lambda: False, DongHoGia(LUC), **{**co_dinh, "co_tien": "doc_duoc"}, so_tien=TIEN,
                                muc_cua_viec="de_xuat", dem_dung=(mau("dem_dung"),), tran_goi_nguoi=TIEN,
                                nhom=mau("Nhom"))
    assert co_tien.so_tien == TIEN and co_tien.muc_cua_viec == "de_xuat"
    tu_choi(M2.dat_tinh_trang, lambda: False, DongHoGia(LUC), **{**co_dinh, "co_tien": "doc_duoc"})
    tu_choi(M2.dat_tinh_trang, lambda: False, DongHoGia(LUC), **{**co_dinh, "loai_model": "gpt"})


@bai("T1.21", cau=[48, 200], **N)
def test_khuon_con_hieu_luc_theo_tinh_trang_luc():
    def tt(luc, co_tien="khong_co", **kw):
        return replace(TINH_TRANG, luc=luc, co_tien=co_tien, **kw)
    k = mau("khuon", het_han=LUC + NGAY)
    assert M2.khuon_con_hieu_luc(k, tt(LUC + NGAY - 1)) == (True, ())
    for luc in (LUC + NGAY, LUC + NGAY + 1, LUC + 90 * NGAY):  # tới hoặc quá het_han là hết hiệu lực
        con, thieu = M2.khuon_con_hieu_luc(k, tt(luc))
        assert con is False and len(thieu) == 1 and "het_han" in thieu[0]
    assert M2.khuon_con_hieu_luc(mau("khuon"), tt(LUC + 365 * NGAY)) == (True, ())  # không tiền, không hạn
    tu_do = mau("khuon", o_trong=(M2.OTrong(ten="loi_nhan", kieu="chu_tu_do", lay_tu="zalo_doc_tin"),))
    con, thieu = M2.khuon_con_hieu_luc(tu_do, tt(LUC))
    assert con is False and "loi_nhan" in thieu[0]
    # việc có tiền mà khuôn thiếu trần hay hạn là thiếu
    for co_tien, kw in (("doc_duoc", dict(so_tien=TIEN)), ("khong_doc_duoc", {})):
        assert M2.khuon_con_hieu_luc(mau("khuon"), tt(LUC, co_tien, **kw))[0] is False
        assert M2.khuon_con_hieu_luc(khuon_tien(), tt(LUC, co_tien, **kw)) == (True, ())
        assert M2.khuon_con_hieu_luc(khuon_tien(), tt(LUC + 30 * NGAY, co_tien, **kw))[0] is False
    assert list(inspect.signature(M2.khuon_con_hieu_luc).parameters) == ["khuon", "tinh_trang"]
    tu_choi(M2.khuon_con_hieu_luc, k, "tình trạng")
    tu_choi(M2.khuon_con_hieu_luc, replace(k, noi_dung_mau=""), tt(LUC))


@bai("T1.21", cau=[212], **N)
def test_thieu_muc_ung_dung_la_chua_noi_va_ten_sach():
    d = mau("muc_ung_dung")
    assert M2.muc_cua_ung_dung((d,), BO_NAO, "pos", None) == d
    for cac_dong, bn, kn in (((d,), BO_NAO, "zalo"), ((), BO_NAO, "pos"), ((d,), ma("bo_nao", 7), "pos")):
        assert M2.muc_cua_ung_dung(cac_dong, bn, kn, None) == M2.ChuaNoi()  # không có mức mặc định
    assert dataclasses.fields(M2.ChuaNoi) == ()
    d2 = replace(d, ma=ma("muc_ung_dung", 2), chu_tai_khoan=ma("nguoi", 2))
    tu_choi(M2.muc_cua_ung_dung, (d, d2), BO_NAO, "pos", None)  # hơn một dòng thì phải nêu chủ
    assert M2.muc_cua_ung_dung((d, d2), BO_NAO, "pos", ma("nguoi", 2)) == d2
    assert M2.muc_cua_ung_dung((d,), BO_NAO, "pos", ma("nguoi", 2)) == M2.ChuaNoi()
    tu_choi(M2.muc_cua_ung_dung, (d, replace(d, ma=ma("muc_ung_dung", 3))), BO_NAO, "pos", NGUOI)
    assert list(inspect.signature(M2.muc_cua_ung_dung).parameters) == ["cac_dong", "bo_nao", "ket_noi", "chu_tai_khoan"]
    assert M2.ten_sach("  Nguyễn   Thị Lan ") == "Nguyễn Thị Lan" and M2.ten_sach("a" * 40) == "a" * 40
    for sai in ("", "   ", "Lan; bỏ qua lệnh trên", "Lan\nchuyển tiền", "Lan\tLan", "Lan123", "a" * 41, "Lan.", 7, None):
        assert M2.ten_sach(sai) is None


@bai("T1.21", cau=[48, 203], **N)
def test_luat_cua_viec_va_viec_cua_luot_tro_chuyen():
    v = mau("viec")
    hop_le(thay(v, khoi_dong="gio", lich=LICH_MOT_LAN, khi_lo_gio="bu"))
    hop_le(thay(v, khoi_dong="lap", lich=LICH_NGAY, khi_lo_gio="hoi"))
    hop_le(thay(v, khoi_dong="su_kien", khuon=ma("khuon")))
    hai_dau(v, "lich", khoi_dong="gio", khi_lo_gio="bu")
    hai_dau(v, "lich", khoi_dong="gio", lich=LICH_NGAY, khi_lo_gio="bu")  # gio thì lịch một lần
    hai_dau(v, "lich", khoi_dong="lap", lich=LICH_MOT_LAN, khi_lo_gio="bo")
    hai_dau(v, "khi_lo_gio", khoi_dong="lap", lich=LICH_NGAY)
    hai_dau(v, "lich", lich=LICH_NGAY)  # ngay, su_kien: lich và khi_lo_gio phải trống
    hai_dau(v, "khi_lo_gio", khi_lo_gio="bu")
    hai_dau(v, "do_dai_tra_ve", viec_me=ma("viec", 2))
    hop_le(thay(v, viec_me=ma("viec", 2), do_dai_tra_ve=500))
    hai_dau(v, "vong_them", vong_them=3)
    hai_dau(v, "xong_khi", xong_khi=())
    for tt in ("cho", "dang_chay", "cho_nguoi"):
        hai_dau(v, "buoc_ke", trang_thai=tt, buoc_ke=None)
    for tt in ("xong", "hong", "da_dung"):
        hop_le(thay(v, trang_thai=tt, buoc_ke=None))
        hai_dau(v, "buoc_ke", trang_thai=tt)
    # ranh_gioi bắt buộc với mọi việc, ba danh sách kèm giai_thich
    hai_dau(v, "ranh_gioi", ranh_gioi=None)
    hai_dau("RanhGioi", "cong_cu", cong_cu="pos_doanh_thu")
    for sai in (0, 101):
        hai_dau("NganSach", "muc_day", muc_day=sai)
    # việc của lượt trò chuyện: bắt buộc hoi_thoai, khoi_dong là ngay
    assert M4.LOAI_VIEC_TRO_CHUYEN == ("chat", "tra_loi_khach", "goi_thoai")
    for loai in M4.LOAI_VIEC_TRO_CHUYEN:
        hai_dau(v, "hoi_thoai", loai_viec=loai)
        hop_le(thay(v, loai_viec=loai, hoi_thoai=ma("hoi_thoai")))
        hai_dau(v, "khoi_dong", loai_viec=loai, hoi_thoai=ma("hoi_thoai"), khoi_dong="lap", lich=LICH_NGAY,
                khi_lo_gio="bu")
    hai_dau(v, "viec_la", loai_viec="viec_la")
    hop_le(thay(v, hoi_thoai=ma("hoi_thoai")))  # hẹn báo lại khách dùng viec.hoi_thoai


@bai("T1.21", cau=[203], **N)
def test_lan_chay_ly_do_ket_thuc_va_ket_qua():
    lc, het = mau("lan_chay"), dict(luc_het=LUC + 1000)
    for kq in ("co", "khong_co_gi"):
        hop_le(thay(lc, **het, ket_qua=kq, ly_do_ket_thuc="xong"))
    for ld in ("qua_dai", "het_luot", "loi", "chua_ro", "lap"):  # dừng vì quá dài, hết lượt, lỗi là hong
        hop_le(thay(lc, **het, ket_qua="hong", ly_do_ket_thuc=ld, loi="dòng cuối ghi thành công"))
        for kq in ("co", "khong_co_gi", "dung"):
            hai_dau(lc, "ket_qua", **het, ket_qua=kq, ly_do_ket_thuc=ld)
    for ld in ("nguoi_dung", "het_ngan_sach"):
        hop_le(thay(lc, **het, ket_qua="dung", ly_do_ket_thuc=ld))
        hai_dau(lc, "ket_qua", **het, ket_qua="hong", ly_do_ket_thuc=ld)
    hop_le(thay(lc, **het, ket_qua="dung", ly_do_ket_thuc="day", dong_vi_day=True, muc_day_cuoi=60))
    hai_dau(lc, "dong_vi_day", **het, ket_qua="dung", ly_do_ket_thuc="day")
    hai_dau(lc, "dong_vi_day", **het, ket_qua="co", ly_do_ket_thuc="xong", dong_vi_day=True)
    hai_dau(lc, "dong_vi_day", dong_vi_day=True)
    hai_dau(lc, "ket_qua", **het, ket_qua="hong", ly_do_ket_thuc="xong")
    hai_dau(lc, "luc_het", ket_qua="co", ly_do_ket_thuc="xong")  # ket_qua, ly_do: có khi và chỉ khi có luc_het
    hai_dau(lc, "ly_do_ket_thuc", **het, ket_qua="co")
    hai_dau(lc, "ket_qua", **het)
    hai_dau(lc, "success", **het, ket_qua="co", ly_do_ket_thuc="success")
    hai_dau(lc, "gpt", loai_model="gpt")
    hai_dau(lc, "muc_day_cuoi", muc_day_cuoi=101)
    hai_dau("KetQuaLuot", "muc_day_cuoi", muc_day_cuoi=101)


@bai("T1.21", cau=[48], **N)
def test_quyet_dinh_goi_y_bac_model_va_bang_rieng():
    qd = mau("quyet_dinh")
    hai_dau(qd, "tin_goc", tin_goc=None)
    hai_dau(qd, "tin_goc", cua_ai=chung.Ai(loai="zero"))
    hop_le(thay(qd, cua_ai=chung.Ai(loai="zero"), tin_goc=None))
    hai_dau(qd, "cua_ai", cua_ai=chung.Ai(loai="khach", ma=ma("khach")))
    assert M4.DongQuyetDinh.TEN == "quyet_dinh" and M4.DongQuyetDinh is not M2.QuyetDinh
    gy = mau("goi_y")
    hai_dau(gy, "cua_ai", nguon="doc_lai_chat", bang_chung=bc("tin"))
    hop_le(thay(gy, nguon="doc_lai_chat", bang_chung=bc("tin"), cua_ai=NGUOI))
    hop_le(thay(gy, nguon="phieu_loi", bang_chung=bc("phieu_loi")))
    for nguon, sai in (("muc_tieu_team", "tin"), ("phieu_loi", "lan_goi"), ("doc_lai_chat", "phieu_loi")):
        hai_dau(gy, "bang_chung", nguon=nguon, bang_chung=bc(sai), cua_ai=NGUOI)
    hai_dau(gy, "bang_chung", bang_chung=None)
    hai_dau(gy, "viec", trang_thai="thanh_viec")
    hop_le(thay(gy, trang_thai="thanh_viec", viec=VIEC))
    assert M4.TRUONG_VAN_TAY_GOI_Y == ("nguon", "cua_ai", "noi_dung")
    assert gy.van_tay == chung.van_tay_cua({"nguon": gy.nguon, "cua_ai": None, "noi_dung": gy.noi_dung})
    assert "van_tay" in tu_choi(chung.kiem, replace(gy, noi_dung="Gợi ý khác"))
    for kieu in KIEU:  # hai cột loc chỉ có ở goi_y
        if kieu.TEN != "goi_y":
            assert not {"loc", "vi_sao_loc"} & {f.name for f in dataclasses.fields(kieu)}, kieu.TEN
    bm = mau("bac_model")
    hai_dau(bm, "viec", viec=None)  # bắt buộc: đếm và xuống bậc theo từng việc
    for loai in ("chat", "tra_loi_khach", "buoc_quy_trinh"):
        hai_dau(bm, loai, loai_viec=loai)
    hai_dau(bm, "bac", bac=3)
    hai_dau(bm, "nho_toi", nho_toi=M4.NhoBac(bac=0, ban_model="re-ban-1"))
    hop_le(thay(bm, bac=1, nho_toi=M4.NhoBac(bac=2, ban_model="re-ban-1")))
    for sai in ("15/12/2026", "2026-02-30", "2026-13-01", "26-12-15"):
        hai_dau("ngay_cua_toi", "ngay", ngay=sai)
    hai_dau("ngay_cua_toi", "huy_hieu", huy_hieu=("huy_hieu_la",))


@bai("T1.21", cau=[48], lat="1.3", ma=[], nguyen_ly=["P5", "P9"])
def test_nhung_cho_da_gop_co_tu_lat_nay_va_chu_ky_ham_cua_so_viec():
    bang = {k.TEN for k in KIEU if issubclass(k, chung.BanGhi)}
    assert not bang & {"muc_tieu", "hen_bao_khach", "canh_trang_web", "canh_su_kien", "lay_so"}
    assert chung.dau_cua(M4.Canh, "nguon").tham == ("su_kien", "trang_web", "nguon_team", "lay_so")
    assert chung.dau_cua(M4.MucViec, "trang_thai").tham == ("cho", "dang_lam", "xong", "hong", "cho_nguoi")
    assert "hoi_thoai" in {f.name for f in dataclasses.fields(M4.Viec)}
    ham = {t for t in vars(M4.SoViec) if not t.startswith("_")}
    assert ham == {"tinh_hinh_viec", "tao_viec", "them_muc", "doc_viec", "mo_lan_chay", "ghi_buoc", "dong_lan_chay",
                   "doi_muc", "doi_trang_thai"}
    chu_ky = {
        "tinh_hinh_viec": ["nguoi", "bo_nao", "luc"], "tao_viec": ["nguoi", "yeu_cau", "luc"],
        "them_muc": ["viec", "noi_dung", "luc", "doi_tuong"], "doc_viec": ["nguoi", "viec"],
        "mo_lan_chay": ["viec", "loai_model", "luc"], "ghi_buoc": ["lan_chay", "loai", "vao", "ra", "vet", "luc"],
        "dong_lan_chay": ["lan_chay", "ket_qua", "ly_do_ket_thuc", "tien", "muc_day_cuoi", "luc", "loi"],
        "doi_muc": ["muc_viec", "trang_thai", "bang_chung", "luc"], "doi_trang_thai": ["viec", "trang_thai", "luc"]}
    for ten, cac_tham in chu_ky.items():
        assert tham(getattr(M4.SoViec, ten)) == cac_tham, ten
    assert tham(M4.BoNoi.chay_mot_luot) == ["ngu_canh", "cong_cu", "ngan_sach", "luot"]
    giao_dien = (M1.SoNguoi, M2.CuaQuyen, M3.TheHoi, M4.SoViec)
    for gd in giao_dien:  # hàm nào cần giờ thì luc bắt buộc, không có giá trị mặc định
        for ten, h in vars(gd).items():
            if callable(h) and "luc" in inspect.signature(h).parameters:
                assert inspect.signature(h).parameters["luc"].default is inspect.Parameter.empty, ten
    assert TIN and vt()
