"""Bản giả của M3 Thẻ hỏi. Mã gõ là một chuỗi cố định của bản giả; số lần gõ sai đếm trong bộ nhớ (bản thật đếm
dòng vết). Kho thẻ của bản giả thuộc đúng một bộ não (`bo_nao`).

Ai bấm được, ai đọc được một thẻ: theo luật `ai_bam` và luật "Ai đọc được một thẻ" của hợp đồng (bản sửa 4, câu 229,
231), ở hai hàm `bam_duoc`, `doc_duoc` ngoài lớp. Ba thứ phải tra do bên dựng đưa vào: `giao(việc)` là mã người
giao việc, `kenh(hội thoại)` là (nick, khách) của hội thoại, `truc(người)` là các kênh người đó được giao trực.
Không đưa thì không ai là người giao, người trực hay khách của thẻ. Bản giả chưa có: nhắc thẻ, thẻ sang da_chay.
"""

import hashlib

from loi.hop_dong.chung import TuChoi, kiem, van_tay_cua
from loi.hop_dong.gia.do_dung import doi, lay, luu, truong_cua
from loi.hop_dong.m1_nguoi import NguCanhNguoi
from loi.hop_dong.m3_the import KetQuaBam, The, YeuCauThe, han_the, van_tay_the

SAI_MA_TOI_DA = 5


def _bam_ma(ma_go, van_tay):
    return hashlib.sha256(f"{ma_go}\n{van_tay}".encode("utf-8")).hexdigest()


def _chinh_ho(so, the):
    """Thẻ chinh_ho là của ai: `yeu_cau.nguoi` khi thẻ mang yêu cầu màn hình, còn lại là người giao việc của thẻ."""
    if the.yeu_cau is not None:
        return the.yeu_cau.nguoi
    return so.giao(the.viec) if the.viec else None


def bam_duoc(so, the, nguoi) -> bool:
    """Luật `ai_bam`. Chủ bấm được mọi thẻ trừ thẻ chinh_khach; Quản lý không bấm thay thẻ chinh_ho (câu 231)."""
    nick, khach = so.kenh(the.hoi_thoai) if the.hoi_thoai else (None, None)
    if nguoi.cap == "khach" or the.ai_bam == "chinh_khach":
        return (nguoi.cap, the.ai_bam) == ("khach", "chinh_khach") and khach is not None and nguoi.nguoi == khach
    if the.ai_bam == "chinh_ho":
        return nguoi.cap == "chu" or nguoi.nguoi == _chinh_ho(so, the)
    if nguoi.cap == "chu":
        return True
    if the.ai_bam == "anh" or nguoi.bo_nao != so.bo_nao:
        return False
    truc = the.ai_bam == "nhan_vien_truc" and nguoi.cap == "thanh_vien" and nick is not None
    return nguoi.cap == "quan_ly" or (truc and nick in so.truc(nguoi.nguoi))


def doc_duoc(so, the, nguoi) -> bool:
    """Luật "Ai đọc được một thẻ": người bấm được; người giao việc của thẻ; Chủ; Quản lý của bộ não giữ thẻ, trừ
    thẻ chinh_ho của người khác. Khách chỉ đọc thẻ chinh_khach của chính mình."""
    if nguoi.cap == "khach" or bam_duoc(so, the, nguoi):
        return bam_duoc(so, the, nguoi)
    if nguoi.cap == "chu" or (the.viec is not None and so.giao(the.viec) == nguoi.nguoi):
        return True
    return nguoi.cap == "quan_ly" and nguoi.bo_nao == so.bo_nao and the.ai_bam != "chinh_ho"


class TheHoiGia:
    def __init__(self, sinh_ma, ma_go: str = "246813", tham_so_cua=None, bo_nao=None, giao=None, kenh=None, truc=None):
        """`tham_so_cua(mã lời gọi)`: tham số của lời gọi đang chờ, để tính vân tay thẻ sinh từ lời gọi."""
        self.ma, self.ma_go, self.tham_so_cua, self.bo_nao = sinh_ma, ma_go, tham_so_cua, bo_nao
        self.giao, self.kenh = giao or (lambda viec: None), kenh or (lambda hoi_thoai: (None, None))
        self.truc, self.the, self.sai = truc or (lambda nguoi: ()), {}, {}

    def mo_the(self, yeu_cau, luc):
        if type(yeu_cau) is not YeuCauThe:
            raise TuChoi("mo_the: cần YeuCauThe")
        co_goi = kiem(yeu_cau).lan_goi is not None
        vt = van_tay_the(yeu_cau, van_tay_cua(self.tham_so_cua(yeu_cau.lan_goi)) if co_goi else None)
        return luu(self.the, The(
            **truong_cua(yeu_cau), ma=self.ma("the"), luc_tao=luc, ban=The.BAN, da_nhac=False, van_tay=vt,
            han=luc + han_the(yeu_cau.hoi_thoai)[1], trang_thai="cho",
            ma_bam=_bam_ma(self.ma_go, vt) if yeu_cau.phai_go_ma else None))

    def doc_the(self, nguoi, the):
        if type(nguoi) is not NguCanhNguoi:
            raise TuChoi("doc_the: cần NguCanhNguoi của người đọc")
        t = lay(self.the, the, "the")
        if not doc_duoc(self, t, kiem(nguoi)):
            raise TuChoi("doc_the: người này không đọc được thẻ đó")
        return t

    def quet_han(self, luc):
        het = sorted((t for t in self.the.values() if t.trang_thai == "cho" and luc >= t.han),
                     key=lambda t: (t.han, t.luc_tao, t.ma))
        return tuple(doi(self.the, t, trang_thai="het_han") for t in het)

    def bam(self, the, nguoi, van_tay, dong_y, luc, ma_go=None, phuong_an=None):
        t = lay(self.the, the, "the")
        if type(nguoi) is not NguCanhNguoi:
            raise TuChoi("bam: cần NguCanhNguoi của người bấm")
        ai = dict(nguoi_bam=kiem(nguoi).nguoi, cua_bam=nguoi.cua, luc_bam=luc)

        def ra(ket_qua, **thay):
            return kiem(KetQuaBam(ket_qua=ket_qua, the=doi(self.the, t, **thay) if thay else t))

        if t.trang_thai in ("da_bam", "da_chay"):
            return ra("da_bam_roi")
        if t.trang_thai == "tu_choi":
            return ra("da_huy")
        if t.trang_thai == "het_han" or luc >= t.han:
            return ra("het_han", trang_thai="het_han")
        if not bam_duoc(self, t, nguoi):
            return ra("khong_du_quyen")
        if van_tay != t.van_tay:
            return ra("sai_van_tay")
        if not dong_y:
            return ra("tu_choi_bam", trang_thai="tu_choi", **ai)
        if t.phai_go_ma and _bam_ma(ma_go, t.van_tay) != t.ma_bam:
            self.sai[the] = self.sai.get(the, 0) + 1
            return ra("da_huy", trang_thai="tu_choi") if self.sai[the] >= SAI_MA_TOI_DA else ra("sai_ma")
        nhan = tuple(p.nhan for p in t.phuong_an or ())
        if nhan and phuong_an not in nhan:
            raise TuChoi("bam: thẻ có phương án thì phải chọn đúng một nhãn có trên thẻ")
        return ra("da_bam", trang_thai="da_bam", da_chon=phuong_an if nhan else None, **ai)
