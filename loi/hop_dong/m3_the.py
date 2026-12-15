"""Hợp đồng M3 Thẻ hỏi (`so.sqlite` của bộ não): khối Kiểu của M3 ở mục 6 trang Nền kỹ thuật, bản sửa thiết kế số 3 và số 4.

`lam_gi`, `voi_ai`, `so_tien`, `hau_qua`, `dinh_kem` do code điền từ tham số thật, không lấy chữ của model.
Một thẻ chạy nhiều nhất một lần; sửa nội dung là thành thẻ mới. Sai mã: mỗi lần gõ sai là một dòng `vet` loại the,
`bam` đếm các dòng đó; tới lần thứ 5 thẻ sang tu_choi và `bam` trả da_huy. Thẻ không có ô đếm riêng.

Hợp đồng kiểm những điều thấy ngay trên thẻ. Kho kiểm lúc ghi (lát 2.6) những điều phải tra dòng khác:
- `hoi_thoai` chỉ được có khi hội thoại của việc là loại khach;
- thẻ hoi_lai của một lượt trò chuyện bắt buộc bằng chứng là tin loi_nguoi của người hỏi;
- thẻ duyet có `lan_goi`, dấu tu_nghi hay khuon, không tiền, không tệp, chỉ được trống bằng chứng khi nội dung là
  chính khuôn của việc (mẫu cố định, không ô trống, `noi_dung` bằng `noi_dung_mau`, `voi_ai` bằng `gui_cho`);
- thẻ có `lan_goi`: `viec` bằng `viec` của lời gọi đó, lời gọi ở cho_the, và `van_tay` gồm vân tay tham số của nó;
- ba luật của bằng chứng ở mục 6.0 (không trỏ tới lời của Zero, tin là loi_nguoi, lời gọi đã xong);
- hai luật về người của bản sửa 4 (câu 229, 231): "`ai_bam` nghĩa là ai" chép ở lời chú của `TheHoi.bam`, "Ai đọc
  được một thẻ" chép ở lời chú của `TheHoi.doc_the`. Cả hai phải tra `vai`, `viec`, `hoi_thoai`: hợp đồng chỉ khai.

Còn mở, lát 2.6 đề nghị tên và chữ ký, điều phối duyệt, không lát nào tự thêm: hàm ghi thẻ sang da_chay, chua_ro sau
khi lời gọi của nó chạy, hay sang het_han khi `chay_sau_the` của M6 trả the_het_han; hàm tìm các thẻ đã bấm mà lời gọi
còn ở cho_the (câu 230); hàm nhắc thẻ (`da_nhac`).
"""

import dataclasses
import re
from dataclasses import dataclass
from typing import Protocol

from loi.hop_dong.chung import (AI_BAM, GIO, HANH_DONG, HANH_DONG_MAN_HINH, PHUT, Y_DINH, BanGhi, BangChung, Chu,
                                DinhKem, DungSai, GiaTri, Gio, Ten, ThamSo, Tien, TuChoi, VanTay, chon, ds, ds1,
                                kieu_bang_chung, kieu_con_tro, loi_duong_dan_trong, ma, ma_dung, van_tay_cua)
from loi.hop_dong.cua import CUA
from loi.hop_dong.m1_nguoi import NguCanhNguoi

BAN = 1

LOAI_THE = ("duyet", "hoi_lai", "bat_dau", "moi_nguoi", "nho_chung", "cai_tien", "goi_nguoi", "sua_luat",
            "xin_ngoai_le")
TRANG_THAI_THE = ("cho", "da_bam", "tu_choi", "het_han", "da_chay", "chua_ro")
KET_QUA_BAM = ("da_bam", "tu_choi_bam", "sai_van_tay", "sai_ma", "het_han", "da_huy", "khong_du_quyen", "da_bam_roi")
# Vì sao bot chuyển cho người (thiết kế mục 4.2 "Phải gọi người", câu 60). suc_khoe gồm sức khoẻ, tâm lý, an toàn.
LY_DO_GOI_NGUOI = ("don_lon", "giam_gia", "hoan_huy_doi_tra", "khieu_nai", "doi_gap_nguoi", "doa_phap_ly", "suc_khoe",
                   "khong_tien_trien", "cham_tran_api", "khong_co_nguon", "khong_doc_duoc", "ngoai_pham_vi")
# Vân tay của thẻ tính trên đúng các trường này; thẻ có lan_goi thì thêm vân tay tham số của lời gọi đang chờ.
TRUONG_VAN_TAY_THE = ("loai", "viec", "lam_gi", "voi_ai", "noi_dung", "hau_qua", "rut_lai_duoc", "so_tien", "dinh_kem",
                      "phuong_an", "phai_go_ma", "luat_cu", "tin_goc", "yeu_cau")
# Ba việc đưa thứ gì đó rời Zero: lam_gi ra (cai_gi được nhận, cho_ai, thoi_han được nhận).
VIEC_RA_NGOAI = {
    "tao_link_chia_se": (("tep", "thu_muc"), "ai_co_link", ("toi_han",)),
    "cap_khoa_ai": (("bo_nao",), "ai_ngoai", ("toi_han", "toi_khi_thu_hoi")),
    "xuat_bo_nao": (("bo_nao",), "nguoi_yeu_cau", ("mot_lan",))}
# Bảng "Bằng chứng của thẻ": loại thẻ ra loại con trỏ được nhận.
LOAI_BANG_CHUNG_CUA_THE = {
    "duyet": ("tin", "lan_goi", "tep", "phieu_kiem"), "hoi_lai": ("tin", "lan_goi", "tep"), "bat_dau": ("tin", "tep"),
    "moi_nguoi": ("tin",), "nho_chung": ("tin",), "cai_tien": ("phieu_loi", "phieu_kiem", "tin", "tep"),
    "goi_nguoi": ("tin", "lan_goi", "tep", "phieu_kiem"), "sua_luat": ("tin",), "xin_ngoai_le": ("tin",)}
_LUON_BAT_BUOC = ("nho_chung", "cai_tien", "goi_nguoi", "sua_luat", "xin_ngoai_le")
_CODE_TU_DAT = ("ma", "luc_tao", "ban", "han", "da_nhac", "van_tay", "ma_bam", "trang_thai", "nguoi_bam", "cua_bam",
                "luc_bam", "da_chon")
_VAN_TAY = re.compile(r"[0-9a-f]{64}")


def han_the(hoi_thoai: str | None) -> tuple[int, int]:
    """Nhắc sau, hết hạn sau. Gắn cuộc chat của khách: 15 phút, 2 giờ (câu 203); còn lại 4 giờ, 24 giờ (câu 51)."""
    return (15 * PHUT, 2 * GIO) if hoi_thoai is not None else (4 * GIO, 24 * GIO)


@dataclass(frozen=True, kw_only=True)
class SoLieu(GiaTri):
    """Mỗi số trên thẻ có nguồn mở được."""

    TEN = "SoLieu"

    nhan: Chu
    gia_tri: Chu
    nguon: kieu_bang_chung("lan_goi", "tep", "tin")


@dataclass(frozen=True, kw_only=True)
class PhuongAn(GiaTri):
    TEN = "PhuongAn"

    nhan: Chu
    noi_dung: Chu
    hau_qua: Chu
    so_lieu: ds1(SoLieu) | None = None


@dataclass(frozen=True, kw_only=True)
class KhacThuong(GiaTri):
    TEN = "KhacThuong"

    loai: chon("khac_nguoi_nhan", "khac_so")
    o_dau: Chu


@dataclass(frozen=True, kw_only=True)
class BanGiao(GiaTri):
    TEN = "BanGiao"

    tom_tat: Chu
    khach_can: Chu
    da_noi: Chu
    con_hua: ds(Chu)
    vi_sao_chuyen: chon(LY_DO_GOI_NGUOI)


@dataclass(frozen=True, kw_only=True)
class LoiKem(GiaTri):
    TEN = "LoiKem"

    noi_dung: Chu
    cua_ai: chon("zero", "nguoi", "lan")  # luôn in kèm chữ của ai


@dataclass(frozen=True, kw_only=True)
class RaNgoai(GiaTri):
    """Cái gì rời Zero, cho ai, bao lâu. Code điền, không lấy chữ của ai."""

    TEN = "RaNgoai"

    cai_gi: chon("tep", "thu_muc", "bo_nao")  # tao_link_chia_se: tep hoặc thu_muc; cap_khoa_ai, xuat_bo_nao: bo_nao
    bo_nao: ma("bo_nao")  # bộ não chứa thứ đó; với cai_gi là bo_nao thì là chính nó
    # gốc bộ não, ung_dung trống; bắt buộc khi cai_gi là tep, thu_muc, phải trống khi cai_gi là bo_nao (bản sửa 4);
    # ma là đường dẫn tương đối, cùng phép kiểm với tệp đính kèm dạng một
    tep: kieu_con_tro("tep") | None = None
    cho_ai: chon("ai_co_link", "ai_ngoai", "nguoi_yeu_cau")
    ten_ben_nhan: Chu | None = None  # bắt buộc khi cho_ai là ai_ngoai
    thoi_han: chon("toi_han", "toi_khi_thu_hoi", "mot_lan")
    het_han: Gio | None = None  # bắt buộc khi thoi_han là toi_han, và sau luc_tao của thẻ

    def luat(self):
        loi = []
        if self.cai_gi in ("tep", "thu_muc") and self.tep is None:
            loi.append("tep: bắt buộc khi cai_gi là tep, thu_muc")
        if self.cai_gi == "bo_nao" and self.tep is not None:
            loi.append("tep: phải trống khi cai_gi là bo_nao")
        if self.tep is not None and loi_duong_dan_trong(self.tep.ma):
            loi.append(f"tep: {loi_duong_dan_trong(self.tep.ma)}")
        if self.cho_ai == "ai_ngoai" and self.ten_ben_nhan is None:
            loi.append("ten_ben_nhan: bắt buộc khi cho_ai là ai_ngoai")
        if self.thoi_han == "toi_han" and self.het_han is None:
            loi.append("het_han: bắt buộc khi thoi_han là toi_han")
        return loi


@dataclass(frozen=True, kw_only=True)
class YeuCauManHinh(GiaTri):
    """Ai bấm, ở màn hình nào, đòi đúng điều gì. Code của đường máy chủ trang web điền từ phiên bấm, sau khi
    `nhan_dien` trả một người đã đăng nhập ở cửa web; model và công cụ không tạo được."""

    TEN = "YeuCauManHinh"

    nguoi: ma("nguoi")  # người đã đăng nhập đã bấm; không bao giờ là zero, khách hay AI bên ngoài
    phien: ma("phien")  # phiên web của lần bấm, chưa bị thu hồi
    man_hinh: Ten  # tên thư mục ở web\trang\ đổi gạch ngang thành gạch dưới
    tham_so: ThamSo  # giá trị có kiểu của yêu cầu; bấm thẻ xong code chạy đúng giá trị này
    ra_ngoai: RaNgoai | None = None  # bắt buộc khi lam_gi là tao_link_chia_se, cap_khoa_ai, xuat_bo_nao


def _luat_yeu_cau(t) -> list[str]:
    loi, ra = [], t.yeu_cau.ra_ngoai
    if t.loai != "duyet":
        loi.append("yeu_cau: chỉ có ở thẻ loại duyet")
    if t.lan_goi is not None:
        loi.append("lan_goi: phải trống ở thẻ mang yeu_cau")
    if t.viec is not None:
        loi.append("viec: phải trống ở thẻ mang yeu_cau")
    if t.ai_khoi_y != "lenh_ro":
        loi.append("ai_khoi_y: thẻ mang yeu_cau phải là lenh_ro")
    if t.lam_gi not in HANH_DONG_MAN_HINH:
        loi.append("lam_gi: thẻ mang yeu_cau chỉ nhận tên trong HANH_DONG_MAN_HINH")
    if t.lam_gi not in VIEC_RA_NGOAI:
        if ra is not None:
            loi.append("yeu_cau.ra_ngoai: phải trống khi lam_gi khác tao_link_chia_se, cap_khoa_ai, xuat_bo_nao")
    elif ra is None:
        loi.append(f"yeu_cau.ra_ngoai: bắt buộc khi lam_gi là {t.lam_gi}")
    else:
        cai_gi, cho_ai, thoi_han = VIEC_RA_NGOAI[t.lam_gi]
        if ra.cai_gi not in cai_gi:
            loi.append(f"yeu_cau.ra_ngoai.cai_gi: với {t.lam_gi} chỉ nhận {cai_gi}")
        if ra.cho_ai != cho_ai:
            loi.append(f"yeu_cau.ra_ngoai.cho_ai: với {t.lam_gi} phải là {cho_ai}")
        if ra.thoi_han not in thoi_han:
            loi.append(f"yeu_cau.ra_ngoai.thoi_han: với {t.lam_gi} chỉ nhận {thoi_han}")
    return loi


def _vi_sao_bat_buoc(t) -> str | None:
    """Vì sao thẻ này bắt buộc bằng chứng, theo bảng "Bằng chứng của thẻ"; trống là được trống ở hợp đồng."""
    if t.phai_go_ma:
        return "thẻ phải gõ mã"
    if t.loai in _LUON_BAT_BUOC:
        return f"thẻ {t.loai}"
    if t.loai == "bat_dau" and t.ai_khoi_y == "lenh_ro":
        return "thẻ bat_dau theo lệnh rõ"
    if t.loai != "duyet":
        return None
    if t.yeu_cau is not None:
        return "thẻ tao_link_chia_se" if t.lam_gi == "tao_link_chia_se" else None
    if t.lan_goi is None:
        return "thẻ duyet không có lan_goi và không mang yeu_cau"
    if t.ai_khoi_y in ("lenh_ro", "doc_thay"):
        return f"thẻ duyet có ai_khoi_y là {t.ai_khoi_y}"
    if t.so_tien is not None:
        return "thẻ duyet có so_tien"
    if t.dinh_kem is not None:
        return "thẻ duyet có dinh_kem"
    return None  # dòng khuôn cố định: kho tra khuôn của việc


def _luat_bang_chung(t) -> list[str]:
    bc = t.bang_chung
    if bc is None:
        ly_do = _vi_sao_bat_buoc(t)
        return [f"bang_chung: bắt buộc với {ly_do}"] if ly_do else []
    loi = []
    la_link = t.loai == "duyet" and t.yeu_cau is not None and t.lam_gi == "tao_link_chia_se"
    duoc = LOAI_BANG_CHUNG_CUA_THE[t.loai]
    if t.loai == "bat_dau" and t.ai_khoi_y == "lenh_ro":
        duoc = ("tin",)
    if la_link:
        duoc = ("tep",)
    if bc.loai not in duoc:
        loi.append(f"bang_chung: thẻ này chỉ nhận con trỏ loại {duoc}, không nhận {bc.loai}")
    if t.loai == "sua_luat" and bc.ma != t.tin_goc:
        loi.append("bang_chung: thẻ sua_luat trỏ tới chính tin_goc của thẻ")
    if la_link:
        tep = t.yeu_cau.ra_ngoai.tep if t.yeu_cau.ra_ngoai is not None else None
        if tep is None or (bc.loai, bc.ma, bc.van_tay) != (tep.loai, tep.ma, tep.van_tay):
            loi.append("bang_chung: thẻ tao_link_chia_se trỏ tới đúng con trỏ ở yeu_cau.ra_ngoai.tep")
    return loi


def _luat_noi_dung(t) -> list[str]:
    """Luật của phần nội dung thẻ, chung cho `the` và `YeuCauThe` (đầu vào của `mo_the`)."""
    loi = []
    nhan = tuple(p.nhan for p in t.phuong_an or ())
    if len(set(nhan)) != len(nhan):
        loi.append("phuong_an: nhãn không được trùng nhau")
    if t.loai == "hoi_lai" and not nhan:
        loi.append("phuong_an: bắt buộc với thẻ hoi_lai")
    if t.loai == "sua_luat" and nhan != ("doi_luat", "ngoai_le_lan_nay"):
        loi.append("phuong_an: thẻ sua_luat có đúng hai phương án, theo thứ tự doi_luat, ngoai_le_lan_nay")
    if t.loai == "xin_ngoai_le" and nhan != ("ngoai_le_lan_nay",):
        loi.append("phuong_an: thẻ xin_ngoai_le có đúng một phương án ngoai_le_lan_nay, không bao giờ đổi luật")
    if (t.nen_chon is None) != (t.vi_sao_nen is None):
        loi.append("nen_chon, vi_sao_nen: đi cùng nhau")
    elif t.nen_chon is not None and t.nen_chon not in nhan:
        loi.append("nen_chon: phải là nhãn của một phương án trên thẻ")
    if t.lo is not None and not ma_dung(t.lo, "lo"):
        loi.append("lo: mã lô là lo_ và 26 chữ ULID")
    if t.loai != "duyet" and t.lam_gi != t.loai:
        loi.append("lam_gi: thẻ loại khác duyet mang đúng tên loại của nó")
    if t.loai == "goi_nguoi" and t.ban_giao is None:
        loi.append("ban_giao: bắt buộc với thẻ goi_nguoi")
    if t.loai in ("sua_luat", "xin_ngoai_le") and t.luat_cu is None:
        loi.append("luat_cu: thẻ sua_luat, xin_ngoai_le bắt buộc nguyên văn luật đang dùng")
    if t.loai == "sua_luat" and t.tin_goc is None:
        loi.append("tin_goc: bắt buộc với thẻ sua_luat")
    if t.ai_khoi_y == "doc_thay" and t.doc_thay_o_dau is None:
        loi.append("doc_thay_o_dau: bắt buộc khi ai_khoi_y là doc_thay")
    if t.yeu_cau is not None:
        loi.extend(_luat_yeu_cau(t))
    elif t.viec is None:
        if t.lan_goi is not None:
            loi.append("viec: thẻ có lan_goi thì bắt buộc viec")
        elif t.loai not in ("moi_nguoi", "cai_tien"):
            loi.append("viec: chỉ được trống ở thẻ moi_nguoi, cai_tien và thẻ duyet mang yeu_cau")
    return loi + _luat_bang_chung(t)


def van_tay_the(the, van_tay_tham_so: str | None = None) -> str:
    """Vân tay của thẻ trên các trường nội dung. Thẻ có `lan_goi` thì phải kèm `van_tay_cua(tham_so)` của lời gọi
    đang chờ; thẻ không có `lan_goi` thì không nhận."""
    noi_dung = {t: getattr(the, t) for t in TRUONG_VAN_TAY_THE}
    if the.lan_goi is None:
        if van_tay_tham_so is not None:
            raise TuChoi("van_tay_the: thẻ không có lan_goi thì không có vân tay tham số")
        return van_tay_cua(noi_dung)
    if type(van_tay_tham_so) is not str or not _VAN_TAY.fullmatch(van_tay_tham_so):
        raise TuChoi("van_tay_the: thẻ có lan_goi phải kèm vân tay tham số của lời gọi đang chờ")
    return van_tay_cua({**noi_dung, "van_tay_tham_so": van_tay_tham_so})


@dataclass(frozen=True, kw_only=True)
class The(BanGhi):
    TEN = "the"
    CO_CHE = "M3"
    BAN = BAN
    KHO = "bo_nao"

    loai: chon(LOAI_THE)
    lo: Chu | None = None  # mã lô: lo, gạch dưới, ULID; các thẻ giống nhau chung một lô
    khac_thuong: KhacThuong | None = None
    ban_giao: BanGiao | None = None  # bắt buộc khi goi_nguoi
    viec: ma("viec") | None = None  # trống chỉ ở thẻ moi_nguoi, cai_tien và thẻ duyet mang yeu_cau
    lan_goi: ma("lan_goi") | None = None  # lời gọi đang chờ ở cho_the; bắt buộc khi thẻ sinh từ một lời gọi công cụ
    lam_gi: chon(HANH_DONG)  # hanh_dong của công cụ, tên loại thẻ, hoặc hành động người bấm
    voi_ai: ds(Chu)  # mã liên hệ, nhóm, đơn, chiến dịch
    noi_dung: Chu
    hau_qua: Chu
    rut_lai_duoc: DungSai
    so_tien: Tien | None = None
    dinh_kem: DinhKem | None = None  # chỉ con trỏ tep: tệp trong bộ não, hoặc đối tượng của ứng dụng đã nối
    bang_chung: BangChung | None = None  # bắt buộc hay được trống, nhận loại nào: bảng "Bằng chứng của thẻ"
    doc_thay_o_dau: kieu_con_tro("tin", "tep", "lan_goi") | None = None  # bắt buộc khi ai_khoi_y là doc_thay
    ai_khoi_y: chon(Y_DINH)
    ai_bam: chon(AI_BAM)
    han: Gio  # luc_tao cộng hạn của han_the
    da_nhac: DungSai
    van_tay: VanTay
    phuong_an: ds1(PhuongAn) | None = None
    nen_chon: Chu | None = None  # nhãn của một phương án; đi cùng vi_sao_nen
    vi_sao_nen: Chu | None = None
    phai_go_ma: DungSai
    ma_bam: VanTay | None = None  # băm với khoá của mã nối với vân tay thẻ, không lưu mã; bắt buộc khi phai_go_ma
    loi_kem: ds1(LoiKem) | None = None
    hoi_thoai: ma("hoi_thoai") | None = None  # chỉ khi hội thoại của việc là loại khach
    trang_thai: chon(TRANG_THAI_THE)
    nguoi_bam: Chu | None = None  # ma[nguoi], hoặc ma[khach] khi ai_bam là chinh_khach
    cua_bam: chon(CUA) | None = None  # nguoi_bam, cua_bam, luc_bam: có đủ cả ba hoặc không có
    luc_bam: Gio | None = None
    da_chon: Chu | None = None  # nhãn phương án đã bấm
    luat_cu: Chu | None = None  # bắt buộc với sua_luat, xin_ngoai_le
    tin_goc: ma("tin") | None = None  # bắt buộc với sua_luat
    yeu_cau: YeuCauManHinh | None = None  # dấu dương duy nhất của thẻ do người bấm trên màn hình; chỉ loại duyet

    def luat(self):
        loi = _luat_noi_dung(self)
        if self.han != self.luc_tao + han_the(self.hoi_thoai)[1]:
            loi.append("han: bằng luc_tao cộng hạn của han_the(hoi_thoai)")
        if self.phai_go_ma and self.ma_bam is None:
            loi.append("ma_bam: bắt buộc khi phai_go_ma")
        co = [x is not None for x in (self.nguoi_bam, self.cua_bam, self.luc_bam)]
        if any(co) != all(co):
            loi.append("nguoi_bam, cua_bam, luc_bam: có đủ cả ba hoặc không có")
        elif not any(co) and self.trang_thai in ("da_bam", "da_chay"):
            loi.append("nguoi_bam, cua_bam, luc_bam: thẻ ở da_bam, da_chay phải có đủ ba")
        bang = "khach" if self.ai_bam == "chinh_khach" else "nguoi"
        if self.nguoi_bam is not None and not ma_dung(self.nguoi_bam, bang):
            loi.append(f"nguoi_bam: với ai_bam là {self.ai_bam} phải là mã {bang}_ và 26 chữ ULID")
        nhan = tuple(p.nhan for p in self.phuong_an or ())
        if self.da_chon is not None and self.da_chon not in nhan:
            loi.append("da_chon: phải là một nhãn có trên thẻ")
        elif self.da_chon is None and nhan and self.trang_thai in ("da_bam", "da_chay"):
            loi.append("da_chon: bắt buộc khi đã bấm một thẻ có phuong_an")
        ra = self.yeu_cau.ra_ngoai if self.yeu_cau is not None else None
        if ra is not None and ra.het_han is not None and ra.het_han <= self.luc_tao:
            loi.append("yeu_cau.ra_ngoai.het_han: phải sau luc_tao của thẻ")
        if self.lan_goi is None and self.van_tay != van_tay_the(self):
            loi.append("van_tay: không khớp vân tay tính trên các trường nội dung của thẻ")
        return loi


# Đầu vào của `mo_the`: mọi trường của `the` trừ những trường code tự đặt.
YeuCauThe = dataclasses.make_dataclass(
    "YeuCauThe",
    [(f.name, The.__annotations__[f.name]) if f.default is dataclasses.MISSING
     else (f.name, The.__annotations__[f.name], dataclasses.field(default=f.default))
     for f in dataclasses.fields(The) if f.name not in _CODE_TU_DAT],
    bases=(GiaTri,), frozen=True, kw_only=True, module=__name__,
    namespace={"TEN": "YeuCauThe", "luat": lambda self: _luat_noi_dung(self),
               "__doc__": "Đầu vào của `mo_the`: mọi trường của `the` trừ ma, luc_tao, ban, han, da_nhac, van_tay, "
                          "ma_bam, trang_thai, nguoi_bam, cua_bam, luc_bam, da_chon; code tự đặt các trường đó."})


@dataclass(frozen=True, kw_only=True)
class KetQuaBam(GiaTri):
    TEN = "KetQuaBam"

    ket_qua: chon(KET_QUA_BAM)
    the: The


class TheHoi(Protocol):
    """Giao diện của M3. Bản giả (lát 1.5) và bản thật cùng theo."""

    def mo_the(self, yeu_cau: YeuCauThe, luc: int) -> The:
        """Thẻ hoi_lai chỉ mở bằng công cụ `hoi_lai` của Cổng công cụ. Thẻ mang `yeu_cau` chỉ do đường máy chủ
        của trang web mở; không công cụ, không lượt model nào mở được."""
        ...

    def bam(self, the: str, nguoi: NguCanhNguoi, van_tay: str, dong_y: bool, luc: int, ma_go: str | None = None,
            phuong_an: str | None = None) -> KetQuaBam:
        """Sai vân tay, hoặc thẻ cần mã mà mã sai, là từ chối. Sai mã 5 lần thì thẻ huỷ.

        `ai_bam` nghĩa là ai (bản sửa 4; câu 9, 101, 229, 231). anh: người có `la_chu`, chỉ người đó. quan_ly: Quản lý
        của bộ não giữ thẻ, và người có `la_chu` cũng bấm được. nhan_vien_truc: Thành viên có `vai.truc_kenh` chứa
        `nick` của hội thoại của thẻ, hoặc Quản lý của bộ não đó, hoặc người có `la_chu` (câu 229). chinh_ho: đúng một
        người, là `yeu_cau.nguoi` khi thẻ có `yeu_cau`, còn lại là `nguoi_giao` của `viec` của thẻ; chỉ người có
        `la_chu` bấm thay được, Quản lý không bấm thay (câu 231). chinh_khach: đúng `khach` của hội thoại của thẻ.
        Người khác bấm thì trả khong_du_quyen và thẻ không đổi. Việc loại tra_loi_khach có `nguoi_giao` là zero nên
        không bao giờ mở thẻ chinh_ho. Phần phải tra `vai`, `viec`, `hoi_thoai` do bản thật của lát 2.6 kiểm."""
        ...

    def doc_the(self, nguoi: NguCanhNguoi, the: str) -> The:
        """Đọc đúng một thẻ theo mã, không đổi gì; cho lõi, cho băng phát lại và cho màn hiện một thẻ (bản sửa 4).

        Ai đọc được một thẻ: người bấm được thẻ đó theo `ai_bam`; `nguoi_giao` của `viec` của thẻ; Quản lý của bộ não
        giữ thẻ, trừ thẻ chinh_ho của người khác (câu 231: không bấm thay nên cũng không đọc); người có `la_chu`, kể
        cả thẻ chinh_ho của người khác vì bấm thay được. Khách chỉ đọc được thẻ chinh_khach của chính mình (thẻ xác
        nhận xoá dữ liệu, câu 138), không đọc thẻ nào khác. Người khác là TuChoi. Chưa có nguồn, không đặt luật: thẻ
        mang nội dung riêng của một người (`lam_gi` là nho_rieng, viec_cua_toi, lich_hen_rieng) thì Quản lý có đọc
        được không; lát 2.6 soát bảng quyền rồi đề nghị, điều phối duyệt."""
        ...

    def quet_han(self, luc: int) -> tuple[The, ...]:
        """Mọi thẻ đang ở cho mà `luc` không nhỏ hơn `han` thì sang het_han; trả đúng các thẻ vừa đổi, xếp theo
        `han`. Gọi lúc máy bật lại và theo nhịp của đồng hồ Sổ việc; gọi lại ngay thì trả rỗng (bản sửa 4).

        Hàm chỉ đổi trạng thái: việc trên thẻ không bao giờ tự làm (câu 51); báo Quản lý, câu xin lỗi khách và việc
        cho nhân viên trực (câu 203) là việc của lát 2.6, làm từ danh sách trả về."""
        ...


KIEU = (PhuongAn, SoLieu, KhacThuong, BanGiao, LoiKem, RaNgoai, YeuCauManHinh, The, YeuCauThe, KetQuaBam)
