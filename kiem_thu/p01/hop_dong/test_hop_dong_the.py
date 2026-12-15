"""T1.21, phần Thẻ hỏi (M3, bản sửa thiết kế số 3): `lam_gi` chỉ nhận tên trong `HANH_DONG`; thẻ có `lan_goi` bắt buộc
`viec`; bảng "Bằng chứng của thẻ" theo loại thẻ; dấu `yeu_cau` của người bấm trên màn hình và `ra_ngoai`; tệp đính
kèm; vân tay thẻ gồm cả `yeu_cau`; thẻ sửa luật in nguyên văn luật cũ và đúng hai phương án; hạn thẻ theo `hoi_thoai`."""

import inspect
from dataclasses import replace

import pytest

from dung.phu import bai
from loi.hop_dong import chung
from mau_hop_dong import (GIO, LUC, M3, NGAY, NGUOI, PA, PHUT, RA_KHOA, RA_LINK, RA_XUAT, THE, TIEN, TIN, VIEC, YC, bc,
                          ct, hai_dau, hop_le, ma, mau, thay, tu_choi, vt)

N = dict(lat="1.3", ma=[], nguyen_ly=["P5"])
PA2 = (PA, replace(PA, nhan="de_sau", noi_dung="Để sau"))
PA_LUAT = (replace(PA, nhan="doi_luat"), replace(PA, nhan="ngoai_le_lan_nay"))
LOAI_KHAC = ("hoi_lai", "bat_dau", "moi_nguoi", "nho_chung", "cai_tien", "goi_nguoi", "sua_luat", "xin_ngoai_le")
BA_VIEC_RA_NGOAI = ("tao_link_chia_se", "cap_khoa_ai", "xuat_bo_nao")


def the(loai, **doi):
    """Một thẻ hợp lệ của loại đó, không sinh từ lời gọi công cụ."""
    goc = dict(loai=loai, lam_gi=loai, lan_goi=None, ai_khoi_y="tu_nghi")
    if loai == "hoi_lai":
        goc["phuong_an"] = PA2
    if loai == "goi_nguoi":
        goc["ban_giao"] = mau("BanGiao")
    if loai in ("sua_luat", "xin_ngoai_le"):
        goc["luat_cu"] = "Không giảm quá 10%"
    if loai == "sua_luat":
        goc.update(tin_goc=TIN, bang_chung=bc("tin", TIN), phuong_an=PA_LUAT)
    if loai == "xin_ngoai_le":
        goc["phuong_an"] = PA_LUAT[1:]
    if loai in ("moi_nguoi", "cai_tien"):
        goc["viec"] = None
    return thay(THE, **{**goc, **doi})


def man_hinh(lam_gi="nang_muc", ra_ngoai=None, **doi):
    """Thẻ duyet mang dấu yeu_cau: một người đã đăng nhập bấm trên màn hình."""
    goc = dict(viec=None, lan_goi=None, lam_gi=lam_gi, bang_chung=None, ai_bam="chinh_ho",
               yeu_cau=replace(YC, ra_ngoai=ra_ngoai))
    return thay(THE, **{**goc, **doi})


def link(ra_ngoai=RA_LINK, **doi):
    return man_hinh("tao_link_chia_se", ra_ngoai, **{"bang_chung": bc("tep"), **doi})


@bai("T1.21", cau=[48, 212], **N)
def test_the_lam_gi_ngoai_HANH_DONG_va_the_co_lan_goi_thieu_viec():
    for sai in ("chuyen_tien", "nop_thue", "Gui_tin", "doc_roi_gui"):
        hai_dau(THE, sai, lam_gi=sai)
    for loai in LOAI_KHAC:  # thẻ loại khác duyet mang đúng tên loại của nó
        hop_le(the(loai))
        hai_dau(the(loai), "lam_gi", lam_gi="gui_tin")
    hop_le(thay(THE, lam_gi="sua_luat"))  # thẻ duyet của lời gọi rơi vào dòng sua_luat của bảng quyền
    hai_dau(THE, "viec", viec=None)  # có lan_goi thì bắt buộc viec
    hai_dau(the("cai_tien"), "viec", lan_goi=ma("lan_goi"))
    for loai in ("hoi_lai", "bat_dau", "nho_chung", "goi_nguoi", "sua_luat", "xin_ngoai_le"):
        hai_dau(the(loai), "viec", viec=None)  # viec trống chỉ nhận ở moi_nguoi, cai_tien, thẻ có yeu_cau
    hai_dau(thay(THE, lan_goi=None), "viec", viec=None)
    hop_le(the("moi_nguoi", viec=VIEC))
    assert chung.dau_cua(M3.The, "loai").tham == ("duyet",) + LOAI_KHAC
    assert chung.dau_cua(M3.The, "trang_thai").tham == ("cho", "da_bam", "tu_choi", "het_han", "da_chay", "chua_ro")


@bai("T1.21", cau=[48, 216, 218], **N)
def test_bang_chung_bat_buoc_hay_duoc_trong_theo_loai_the():
    for loai in ("nho_chung", "cai_tien", "goi_nguoi", "sua_luat", "xin_ngoai_le"):
        hai_dau(the(loai), "bang_chung", bang_chung=None)
    for loai in ("nho_chung", "sua_luat", "xin_ngoai_le"):  # chỉ nhận tin
        for sai in ("lan_goi", "tep", "phieu_kiem", "phieu_loi"):
            hai_dau(the(loai), "bang_chung", bang_chung=bc(sai))
    hai_dau(the("sua_luat"), "bang_chung", bang_chung=bc("tin", ma("tin", 5)))  # phải là chính tin_goc của thẻ
    for duoc in ("phieu_loi", "phieu_kiem", "tin", "tep"):
        hop_le(the("cai_tien", bang_chung=bc(duoc)))
    hai_dau(the("cai_tien"), "bang_chung", bang_chung=bc("lan_goi"))
    for duoc in ("tin", "lan_goi", "tep", "phieu_kiem"):
        hop_le(the("goi_nguoi", bang_chung=bc(duoc)))
    hai_dau(the("goi_nguoi"), "bang_chung", bang_chung=bc("phieu_loi"))
    # bat_dau: bắt buộc khi lệnh rõ, là tin lời giao việc; còn lại được trống
    hop_le(the("bat_dau", ai_khoi_y="lenh_ro"))
    hai_dau(the("bat_dau", ai_khoi_y="lenh_ro"), "bang_chung", bang_chung=None)
    hai_dau(the("bat_dau", ai_khoi_y="lenh_ro"), "bang_chung", bang_chung=bc("tep"))
    hop_le(the("bat_dau", bang_chung=None))
    hop_le(the("bat_dau", bang_chung=bc("tep")))
    hai_dau(the("bat_dau"), "bang_chung", bang_chung=bc("lan_goi"))
    # moi_nguoi, hoi_lai: tạo được mà không cần con trỏ nào
    hop_le(the("moi_nguoi", bang_chung=None))
    hop_le(the("moi_nguoi"))
    hai_dau(the("moi_nguoi"), "bang_chung", bang_chung=bc("tep"))
    hop_le(the("hoi_lai", bang_chung=None))
    for duoc in ("tin", "lan_goi", "tep"):
        hop_le(the("hoi_lai", bang_chung=bc(duoc)))
    hai_dau(the("hoi_lai"), "bang_chung", bang_chung=bc("phieu_kiem"))
    for loai in LOAI_KHAC:  # gõ mã thì luôn bắt buộc, đè lên mọi dòng
        hai_dau(the(loai), "bang_chung", bang_chung=None, phai_go_ma=True, ma_bam=vt())
    hai_dau(THE, "bang_chung", bang_chung="chữ tự do")
    assert "bang_chung" in tu_choi(chung.kiem, thay(THE, bang_chung=ct("tin")))  # ConTro không đứng thay BangChung


@bai("T1.21", cau=[48, 200], **N)
def test_the_duyet_khong_mang_yeu_cau_khong_duoc_trong_bang_chung():
    hai_dau(THE, "bang_chung", bang_chung=None)  # có lan_goi, lệnh rõ
    doc_thay = thay(THE, ai_khoi_y="doc_thay", doc_thay_o_dau=ct("tin"))
    hop_le(doc_thay)
    hai_dau(doc_thay, "bang_chung", bang_chung=None)
    hai_dau(THE, "doc_thay_o_dau", ai_khoi_y="doc_thay")  # doc_thay bắt buộc nói đọc thấy ở đâu
    for sai in ("phieu_kiem", "the", "muc_viec"):
        hai_dau(doc_thay, "doc_thay_o_dau", doc_thay_o_dau=ct(sai))
    for y_dinh in ("tu_nghi", "khuon"):
        # dòng khuôn cố định (có lan_goi, không tiền, không tệp, không gõ mã): hợp đồng cho trống, kho tra khuôn
        hop_le(thay(THE, ai_khoi_y=y_dinh, bang_chung=None))
        hai_dau(THE, "bang_chung", ai_khoi_y=y_dinh, bang_chung=None, so_tien=TIEN)
        hai_dau(THE, "bang_chung", ai_khoi_y=y_dinh, bang_chung=None, dinh_kem=(ct("tep"),))
        hai_dau(THE, "bang_chung", ai_khoi_y=y_dinh, bang_chung=None, phai_go_ma=True, ma_bam=vt())
        # không có lan_goi, không có yeu_cau: thiếu bằng chứng là từ chối
        hai_dau(THE, "bang_chung", ai_khoi_y=y_dinh, bang_chung=None, lan_goi=None)
    for duoc in ("tin", "lan_goi", "tep", "phieu_kiem"):
        hop_le(thay(THE, bang_chung=bc(duoc)))
    hai_dau(THE, "bang_chung", bang_chung=bc("phieu_loi"))
    hop_le(thay(THE, so_tien=TIEN, dinh_kem=(ct("tep"),)))
    # việc của màn hình nói ra trong chat không mang yeu_cau: bằng chứng là tin của chính lời nói đó
    hop_le(thay(THE, lan_goi=None, lam_gi="nang_tran"))
    hai_dau(THE, "bang_chung", lan_goi=None, lam_gi="nang_tran", bang_chung=None)


@bai("T1.21", cau=[48, 200], **N)
def test_the_mang_yeu_cau_cua_nguoi_bam_tren_man_hinh():
    hop_le(man_hinh())  # được trống bằng chứng: thẻ cho xem chính yêu cầu
    for lam_gi in chung.HANH_DONG_MAN_HINH:
        if lam_gi not in BA_VIEC_RA_NGOAI:
            hop_le(man_hinh(lam_gi))
    hai_dau(man_hinh(), "lan_goi", lan_goi=ma("lan_goi"))
    hai_dau(man_hinh(), "viec", viec=VIEC)
    for y_dinh in ("tu_nghi", "khuon", "doc_thay"):
        hai_dau(man_hinh(), "ai_khoi_y", ai_khoi_y=y_dinh)
    for sai in ("gui_tin", "xoa_han", "bo_thung_rac", "hoan_tien", "sua_luat"):
        hai_dau(man_hinh(), "lam_gi", lam_gi=sai)
    hai_dau(man_hinh(), "nguoi", yeu_cau=replace(YC, nguoi=None))  # thiếu người bấm
    hai_dau(man_hinh(), "nguoi", yeu_cau=replace(YC, nguoi=ma("khach")))
    hai_dau(man_hinh(), "phien", yeu_cau=replace(YC, phien=None))
    hai_dau(man_hinh(), "man_hinh", yeu_cau=replace(YC, man_hinh="Trang Ứng dụng"))
    hai_dau(man_hinh(), "tham_so", yeu_cau=replace(YC, tham_so=None))
    hai_dau(the("hoi_lai"), "yeu_cau", yeu_cau=YC, viec=None, ai_khoi_y="lenh_ro", bang_chung=None)  # chỉ loại duyet
    hai_dau(man_hinh(), "bang_chung", phai_go_ma=True, ma_bam=vt())  # gõ mã thì vẫn bắt buộc
    hop_le(man_hinh(bang_chung=bc("tin"), phai_go_ma=True, ma_bam=vt()))
    hai_dau(man_hinh(), "bang_chung", bang_chung=bc("phieu_loi"))


@bai("T1.21", cau=[48, 200], **N)
def test_ba_viec_ra_ngoai_bat_buoc_ra_ngoai_du_o():
    hop_le(link())
    hop_le(link(replace(RA_LINK, cai_gi="thu_muc")))
    hop_le(man_hinh("cap_khoa_ai", RA_KHOA))
    hop_le(man_hinh("cap_khoa_ai", replace(RA_KHOA, thoi_han="toi_han", het_han=LUC + NGAY)))
    hop_le(man_hinh("xuat_bo_nao", RA_XUAT))
    for lam_gi in BA_VIEC_RA_NGOAI:
        hai_dau(man_hinh(lam_gi, None, bang_chung=bc("tep")), "ra_ngoai")
    hai_dau(man_hinh("nang_muc", RA_XUAT), "ra_ngoai")  # tên khác thì ra_ngoai phải trống
    for o in ("cai_gi", "bo_nao", "cho_ai", "thoi_han"):  # thiếu một ô
        hai_dau(man_hinh("xuat_bo_nao", replace(RA_XUAT, **{o: None})), o)
    hai_dau(link(replace(RA_LINK, het_han=None)), "het_han")
    hai_dau(link(replace(RA_LINK, tep=None)), "tep")
    hai_dau(man_hinh("cap_khoa_ai", replace(RA_KHOA, ten_ben_nhan=None)), "ten_ben_nhan")
    hai_dau(man_hinh("cap_khoa_ai", replace(RA_KHOA, thoi_han="toi_han")), "het_han")
    # cặp cai_gi, cho_ai, thoi_han theo từng việc
    hai_dau(link(replace(RA_LINK, cho_ai="nguoi_yeu_cau")), "cho_ai")
    hai_dau(link(replace(RA_LINK, thoi_han="toi_khi_thu_hoi", het_han=None)), "thoi_han")
    hai_dau(link(RA_XUAT), "cai_gi")
    hai_dau(man_hinh("cap_khoa_ai", RA_LINK, bang_chung=bc("tep")), "cai_gi")
    hai_dau(man_hinh("cap_khoa_ai", replace(RA_KHOA, thoi_han="mot_lan")), "thoi_han")
    hai_dau(man_hinh("cap_khoa_ai", replace(RA_KHOA, cho_ai="ai_co_link", ten_ben_nhan=None)), "cho_ai")
    hai_dau(man_hinh("xuat_bo_nao", replace(RA_XUAT, thoi_han="toi_khi_thu_hoi")), "thoi_han")
    hai_dau(man_hinh("xuat_bo_nao", RA_KHOA), "cho_ai")
    hai_dau(link(replace(RA_LINK, het_han=LUC)), "het_han")  # hạn phải sau luc_tao của thẻ
    # link chia sẻ: bằng chứng bắt buộc, loại tep, đúng con trỏ tới thứ được chia sẻ
    hai_dau(link(), "bang_chung", bang_chung=None)
    hai_dau(link(), "bang_chung", bang_chung=bc("tin"))
    hai_dau(link(), "bang_chung", bang_chung=bc("tep", "tep/khac.xlsx"))
    hai_dau(link(), "bang_chung", bang_chung=replace(bc("tep"), van_tay=vt("9")))
    hai_dau(link(replace(RA_LINK, tep=ct("tep", "C:\\x"))), "tep", bang_chung=bc("tep", "C:\\x"))
    hai_dau(link(replace(RA_LINK, tep=ct("tin"))), "tep")
    assert "tep" in tu_choi(chung.kiem, link(replace(RA_LINK, tep=ct("tep", "dr_02", ung_dung="drive"))))


@bai("T1.21", cau=[48, 200], **N)
def test_doi_mot_gia_tri_cua_yeu_cau_thi_van_tay_the_doi():
    assert M3.TRUONG_VAN_TAY_THE == ("loai", "viec", "lam_gi", "voi_ai", "noi_dung", "hau_qua", "rut_lai_duoc",
                                     "so_tien", "dinh_kem", "phuong_an", "phai_go_ma", "luat_cu", "tin_goc", "yeu_cau")
    t = man_hinh()
    assert t.van_tay == M3.van_tay_the(t) == chung.van_tay_cua({k: getattr(t, k) for k in M3.TRUONG_VAN_TAY_THE})
    doi_tham_so = replace(t, yeu_cau=replace(YC, tham_so={"ket_noi": "pos", "muc": "de_xuat"}))
    assert M3.van_tay_the(doi_tham_so) != t.van_tay
    assert "van_tay" in tu_choi(chung.kiem, doi_tham_so)  # vân tay cũ không còn khớp: thành thẻ khác
    for doi in (dict(nguoi=ma("nguoi", 3)), dict(phien=ma("phien", 3)), dict(man_hinh="cai_dat")):
        assert M3.van_tay_the(replace(t, yeu_cau=replace(YC, **doi))) != t.van_tay
    lk = link()
    for doi in (dict(het_han=LUC + 2 * NGAY), dict(cai_gi="thu_muc"), dict(tep=ct("tep", "tep/khac.xlsx"))):
        assert M3.van_tay_the(replace(lk, yeu_cau=replace(lk.yeu_cau, ra_ngoai=replace(RA_LINK, **doi)))) != lk.van_tay
    for doi in (dict(so_tien=TIEN), dict(noi_dung="Khác"), dict(voi_ai=("lh_khac",)), dict(dinh_kem=(ct("tep"),)),
                dict(phai_go_ma=True), dict(hau_qua="Khác"), dict(rut_lai_duoc=True)):
        assert M3.van_tay_the(replace(t, **doi)) != t.van_tay
    for doi in (dict(han=LUC + 1), dict(trang_thai="het_han"), dict(da_nhac=True), dict(bang_chung=bc("tin"))):
        assert M3.van_tay_the(replace(t, **doi)) == t.van_tay
    # thẻ có lan_goi: vân tay gồm vân tay tham số của lời gọi đang chờ
    tu_choi(M3.van_tay_the, THE)
    a, b = M3.van_tay_the(THE, vt("1")), M3.van_tay_the(THE, vt("2"))
    assert a != b and len(a) == 64 and a == M3.van_tay_the(replace(THE, han=LUC + 1), vt("1"))
    tu_choi(M3.van_tay_the, t, vt("1"))
    tu_choi(M3.van_tay_the, THE, "không phải vân tay")


@bai("T1.21", cau=[208, 212, 216, 218], **N)
def test_the_sua_luat_thieu_nguyen_van_luat_cu_va_xin_ngoai_le():
    sl = hop_le(the("sua_luat"))
    hai_dau(sl, "luat_cu", luat_cu=None)
    hai_dau(sl, "luat_cu", luat_cu="  ")
    hai_dau(sl, "tin_goc", tin_goc=None)
    for sai in (None, PA_LUAT[:1], PA_LUAT[::-1], PA_LUAT + (PA,), PA2):  # đúng hai: doi_luat, ngoai_le_lan_nay
        hai_dau(sl, "phuong_an", phuong_an=sai)
    xn = hop_le(the("xin_ngoai_le"))
    hai_dau(xn, "luat_cu", luat_cu=None)
    for sai in (None, PA_LUAT, PA_LUAT[:1], PA2):  # đúng một: ngoai_le_lan_nay, không bao giờ đổi luật
        hai_dau(xn, "phuong_an", phuong_an=sai)


@bai("T1.21", cau=[203, 212], **N)
def test_phuong_an_ba_o_bam_ma_bam_va_han_the():
    hl = the("hoi_lai")
    hai_dau(hl, "phuong_an", phuong_an=None)  # hoi_lai bắt buộc phương án
    hai_dau(hl, "phuong_an", phuong_an=(PA, PA))  # nhãn không trùng nhau
    hop_le(thay(hl, nen_chon="gui_ngay", vi_sao_nen="Khách đang chờ"))
    hai_dau(hl, "nen_chon", nen_chon="nhan_khong_co", vi_sao_nen="Vì thế")
    hai_dau(hl, "vi_sao_nen", nen_chon="gui_ngay")
    hai_dau(hl, "nen_chon", vi_sao_nen="Vì thế")
    hai_dau(THE, "nen_chon", nen_chon="gui_ngay", vi_sao_nen="Vì thế")
    hop_le(thay(hl, phuong_an=(replace(PA, so_lieu=(mau("SoLieu"),)), PA2[1])))
    bam = dict(nguoi_bam=NGUOI, cua_bam="web", luc_bam=LUC + 1)
    da_bam = hop_le(thay(THE, trang_thai="da_bam", **bam))
    for o in bam:  # ba ô bấm đi cùng nhau
        hai_dau(da_bam, o, **{o: None})
        hai_dau(THE, o, **{k: v for k, v in bam.items() if k != o})
    for tt in ("da_bam", "da_chay"):
        hai_dau(THE, "nguoi_bam", trang_thai=tt)
    hai_dau(da_bam, "nguoi_bam", nguoi_bam=ma("khach"))
    hop_le(thay(da_bam, ai_bam="chinh_khach", nguoi_bam=ma("khach")))
    hai_dau(da_bam, "nguoi_bam", ai_bam="chinh_khach")
    hai_dau(hl, "da_chon", trang_thai="da_bam", **bam)  # đã bấm thẻ có phương án thì phải ghi nhãn đã chọn
    hai_dau(hl, "da_chon", trang_thai="da_bam", da_chon="nhan_la", **bam)
    hop_le(thay(hl, trang_thai="da_chay", da_chon="de_sau", **bam))
    hai_dau(THE, "da_chon", da_chon="gui_ngay")
    hai_dau(THE, "ma_bam", phai_go_ma=True)
    hop_le(thay(THE, phai_go_ma=True, ma_bam=vt("c")))
    # hạn: gắn cuộc chat khách thì nhắc 15 phút, hết 2 giờ; còn lại 4 giờ, 24 giờ
    assert M3.han_the(None) == (4 * GIO, 24 * GIO) and M3.han_the(ma("hoi_thoai")) == (15 * PHUT, 2 * GIO)
    assert list(inspect.signature(M3.han_the).parameters) == ["hoi_thoai"]
    hai_dau(THE, "han", han=LUC + 2 * GIO)
    hop_le(thay(THE, hoi_thoai=ma("hoi_thoai"), han=LUC + 2 * GIO))
    hai_dau(THE, "han", hoi_thoai=ma("hoi_thoai"))
    hai_dau(THE, "hoi_thoai", hoi_thoai="chat_1", han=LUC + 2 * GIO)
    hai_dau(THE, "lo", lo="lo_1")
    hop_le(thay(THE, lo=ma("lo"), khac_thuong=mau("KhacThuong")))
    hai_dau(the("goi_nguoi"), "ban_giao", ban_giao=None)
    hai_dau("BanGiao", "ly_do_la", vi_sao_chuyen="ly_do_la")
    hop_le(thay(THE, loi_kem=(mau("LoiKem"),)))
    hai_dau("LoiKem", "cua_ai", cua_ai="model")


@bai("T1.21", cau=[48, 212], **N)
def test_yeu_cau_the_ket_qua_bam_va_giao_dien_the_hoi():
    yc = hop_le(mau("YeuCauThe"))
    hai_dau(yc, "bang_chung", bang_chung=None)  # luật nội dung áp cả cho đầu vào của mo_the
    hai_dau(yc, "viec", viec=None)
    hai_dau(yc, "chuyen_tien", lam_gi="chuyen_tien")
    with pytest.raises(TypeError):  # không có trường nào code tự đặt
        replace(yc, van_tay=vt())
    assert M3.YeuCauThe.TEN == "YeuCauThe" and not hasattr(M3.YeuCauThe, "BAN")
    assert [p for p in inspect.signature(M3.TheHoi.mo_the).parameters][1:] == ["yeu_cau", "luc"]
    assert [p for p in inspect.signature(M3.TheHoi.bam).parameters][1:] == ["the", "nguoi", "van_tay", "dong_y", "luc",
                                                                           "ma_go", "phuong_an"]
    assert chung.dau_cua(M3.KetQuaBam, "ket_qua").tham == ("da_bam", "tu_choi_bam", "sai_van_tay", "sai_ma", "het_han",
                                                          "da_huy", "khong_du_quyen", "da_bam_roi")
    hai_dau("KetQuaBam", "the", the=None)
    assert "the" in tu_choi(chung.kiem, mau("KetQuaBam", the=replace(THE, viec=None)))
