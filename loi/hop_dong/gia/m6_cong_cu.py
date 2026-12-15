"""Bản giả của M6 Cổng công cụ: hỏi Cửa quyền, mở thẻ, gọi ứng dụng giả, giữ mã một lần.

Khác bản thật: không kiểm lược đồ tham số, ranh giới của việc, ngưỡng đầy, ngân sách; không ghi vết; không có
`ket_qua_dai`; bằng chứng của thẻ là con trỏ tới tin gốc với vân tay tính trên mã tin.

`chay_sau_the` theo luật "Chạy sau thẻ" của hợp đồng (bản sửa 4, câu 230), ở hàm `_chay_sau_the` ngoài lớp. Cổng giả
giữ `LuotGoi` của lời gọi đang chờ thẻ để Cửa quyền xét lại đúng người, đúng dấu ý định. Ba dây nối do bên dựng đưa
vào: `doc_the(mã thẻ)` đọc thẻ qua giao diện `TheHoi.doc_the`, `viec_cua(mã việc)` đọc dòng việc, `con_bam_duoc(thẻ)`
cho biết người đã bấm lúc này còn bấm được thẻ không. Tin báo "đã duyệt nhưng chưa làm" do bên gọi viết từ lý do
trả về. Bản giả không ghi thẻ sang da_chay (giao diện chưa có hàm đó).
"""

import dataclasses
import json

from loi.hop_dong.chung import BangChung, TuChoi, kiem, loi_tham_so, van_tay_cua
from loi.hop_dong.gia.do_dung import luu
from loi.hop_dong.m3_the import YeuCauThe, van_tay_the
from loi.hop_dong.m6_cong_cu import (DONG_CUA_HANH_DONG_LA, GIU_MA_MOT_LAN, TRAN_KET_QUA, KetQuaGoi, LanGoi, LuotGoi,
                                     hanh_dong_cua, ma_mot_lan)

VIEC_DA_DUNG = ("xong", "hong", "da_dung")


def _lam_gi(cong_cu):
    return hanh_dong_cua(cong_cu) or DONG_CUA_HANH_DONG_LA  # công cụ ngoài bảng là xoa_han


def _yeu_cau_the(luot, lg, qd, nhan):
    y, khach = luot.y_dinh, luot.nguoi.cap == "khach"
    goc = None if y.tin_goc is None else BangChung(loai="tin", ma=y.tin_goc, van_tay=van_tay_cua(y.tin_goc))
    return YeuCauThe(
        loai="duyet", viec=lg.viec, lan_goi=lg.ma, lam_gi=_lam_gi(lg.cong_cu),
        voi_ai=(nhan,) if nhan else (), noi_dung=json.dumps(lg.tham_so, ensure_ascii=False, sort_keys=True),
        hau_qua=f"Chạy {lg.cong_cu} đúng một lần", rut_lai_duoc=False, bang_chung=goc, ai_khoi_y=y.loai,
        ai_bam=qd.ai_bam, phai_go_ma=qd.phai_go_ma, hoi_thoai=luot.nguoi.phien if khach else None)


def _chay_sau_the(cong, the, luc):
    t = cong.doc_the(the)  # không có thẻ này, hoặc không đọc được: TuChoi
    lg = cong.lan_goi.get(t.lan_goi) if t.lan_goi else None
    if t.trang_thai != "da_bam" or lg is None:
        raise TuChoi("chay_sau_the: thẻ chưa được bấm đồng ý, hoặc thẻ không có lời gọi nào đang chờ")
    if lg.trang_thai != "cho_the":  # đã chạy hoặc đã chặn: không gửi lại, trả kết quả cũ
        return cong._ra(lg, ly_do="da_lam_roi" if lg.trang_thai == "xong" else None)

    def chan(ly_do):  # lần bấm cũ hết dùng: lời gọi sang bi_chan, không mở thẻ thứ hai
        return cong._ra(dataclasses.replace(lg, trang_thai="bi_chan", ly_do=ly_do))

    if (lg.viec, _lam_gi(lg.cong_cu), van_tay_the(t, van_tay_cua(lg.tham_so))) != (t.viec, t.lam_gi, t.van_tay):
        return chan("cua_quyen")
    if luc >= t.han:
        return chan("the_het_han")
    if cong.viec_cua(lg.viec).trang_thai in VIEC_DA_DUNG:
        return chan("viec_da_dung")
    luot = cong.luot[lg.ma]
    qd = cong.cua_quyen.kiem_quyen(luot.nguoi, lg.cong_cu, lg.tham_so, luot.y_dinh, lg.viec,
                                   cong.tinh_trang(luot, lg.cong_cu, lg.tham_so))
    if (qd.ket_qua, qd.ly_do) == ("tu_choi", "dung_khan"):  # chờ: lời gọi ở lại cho_the, thẻ ở lại da_bam
        return cong._ra(lg, the=t.ma)
    the_con_du = (qd.ket_qua == "the" and qd.ai_bam == t.ai_bam and (t.phai_go_ma or not qd.phai_go_ma)
                  and cong.con_bam_duoc(t))
    return cong._gui(lg) if qd.ket_qua == "lam" or the_con_du else chan("cua_quyen")


class CongCongCuGia:
    def __init__(self, sinh_ma, cua_quyen, the_hoi, ung_dung, tinh_trang, ho_so: dict | None = None, doc_the=None,
                 viec_cua=None, con_bam_duoc=None):
        """`ho_so`: tên công cụ ra (kết nối, ô người nhận). `tinh_trang(luot, ten, tham_so)` dựng `TinhTrang`."""
        self.ma, self.cua_quyen, self.the_hoi, self.ung_dung = sinh_ma, cua_quyen, the_hoi, ung_dung
        self.tinh_trang, self.ho_so, self.lan_goi, self.ket_qua, self.luot = tinh_trang, dict(ho_so or {}), {}, {}, {}
        self.doc_the, self.viec_cua, self.con_bam_duoc = doc_the, viec_cua, con_bam_duoc or (lambda the: True)

    def _ra(self, lg, the=None, ly_do=None):
        luu(self.lan_goi, lg)
        return kiem(KetQuaGoi(trang_thai=lg.trang_thai, ly_do=ly_do or lg.ly_do, ket_qua=self.ket_qua.get(lg.ma, ""),
                              con_tiep=False, nguon=lg.nguon, bien_nhan=lg.bien_nhan, lan_goi=lg.ma, the=the))

    def goi(self, luot, ten, tham_so):
        if type(luot) is not LuotGoi:
            raise TuChoi("goi: cần LuotGoi do Cổng dựng, model không đưa được")
        ket_noi, o_nhan = self.ho_so.get(ten, ("zero", None))
        sai = not isinstance(tham_so, dict) or bool(loi_tham_so(tham_so))
        nhan = None if sai or o_nhan is None else str(tham_so.get(o_nhan, ""))
        ma1 = ma_mot_lan(kiem(luot).viec, luot.lan_chay, luot.buoc, nhan)
        cu = next((x for x in self.lan_goi.values() if x.ma_mot_lan == ma1 and x.trang_thai in GIU_MA_MOT_LAN), None)
        if cu is not None and not sai:  # đã làm rồi: trả kết quả cũ. Chưa rõ: không gửi lại
            return self._ra(cu, ly_do="da_lam_roi" if cu.trang_thai == "xong" else None)
        lg = LanGoi(ma=self.ma("lan_goi"), luc_tao=luot.luc, ban=LanGoi.BAN, viec=luot.viec, buoc=luot.buoc,
                    nguon=ket_noi, cong_cu=ten, tham_so={} if sai else tham_so, ma_mot_lan=ma1,
                    trang_thai="bi_chan", ly_do="tham_so_sai")
        if sai:
            return self._ra(lg)
        tinh_trang = self.tinh_trang(luot, ten, tham_so)
        qd = self.cua_quyen.kiem_quyen(luot.nguoi, ten, tham_so, luot.y_dinh, luot.viec, tinh_trang)
        if qd.ket_qua == "lam":
            return self._gui(lg)
        if qd.ket_qua == "the":
            cho = luu(self.lan_goi, dataclasses.replace(lg, trang_thai="cho_the", ly_do=None))
            self.luot[cho.ma] = luot
            try:
                return self._ra(cho, the=self.the_hoi.mo_the(_yeu_cau_the(luot, cho, qd, nhan), luot.luc).ma)
            except TuChoi:  # thẻ không đủ bằng chứng thì không mở được: chặn, không làm
                pass
        return self._ra(dataclasses.replace(lg, ly_do="cua_quyen"))

    def _gui(self, lg):
        trang_thai, ket_qua, bien_nhan = self.ung_dung.goi(lg.cong_cu, lg.tham_so)
        self.ket_qua[lg.ma] = ket_qua[:TRAN_KET_QUA - 1]
        return self._ra(dataclasses.replace(lg, trang_thai=trang_thai, ly_do=None, bien_nhan=bien_nhan))

    def chay_sau_the(self, the, luc):
        return _chay_sau_the(self, the, luc)
