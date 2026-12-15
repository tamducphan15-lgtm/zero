"""Bản giả của M6 Cổng công cụ: hỏi Cửa quyền, mở thẻ, gọi ứng dụng giả, giữ mã một lần.

Khác bản thật: không kiểm lược đồ tham số, ranh giới của việc, ngưỡng đầy, ngân sách; không ghi vết; không có
`ket_qua_dai`; bằng chứng của thẻ là con trỏ tới tin gốc với vân tay tính trên mã tin. Ngoài giao diện:
`chay_sau_the(the, luc)` theo chữ ký của hợp đồng (bản sửa 4): chạy lời gọi đang chờ của một thẻ đã bấm đồng ý. Luật của
câu 230 (thẻ còn hạn, việc chưa dừng, Cửa quyền xét lại) bản giả chưa làm: việc của phiên 1.5b.
"""

import dataclasses
import json

from loi.hop_dong.chung import BangChung, TuChoi, kiem, loi_tham_so, van_tay_cua
from loi.hop_dong.gia.do_dung import lay, luu
from loi.hop_dong.m3_the import YeuCauThe
from loi.hop_dong.m6_cong_cu import GIU_MA_MOT_LAN, TRAN_KET_QUA, KetQuaGoi, LanGoi, LuotGoi, hanh_dong_cua, ma_mot_lan


class CongCongCuGia:
    def __init__(self, sinh_ma, cua_quyen, the_hoi, ung_dung, tinh_trang, ho_so: dict | None = None):
        """`ho_so`: tên công cụ ra (kết nối, ô người nhận). `tinh_trang(luot, ten, tham_so)` dựng `TinhTrang`."""
        self.ma, self.cua_quyen, self.the_hoi, self.ung_dung = sinh_ma, cua_quyen, the_hoi, ung_dung
        self.tinh_trang, self.ho_so, self.lan_goi, self.ket_qua = tinh_trang, dict(ho_so or {}), {}, {}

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
            try:
                return self._ra(cho, the=self.the_hoi.mo_the(self._yeu_cau_the(luot, cho, qd, nhan), luot.luc).ma)
            except TuChoi:  # thẻ không đủ bằng chứng thì không mở được: chặn, không làm
                pass
        return self._ra(dataclasses.replace(lg, ly_do="cua_quyen"))

    def _gui(self, lg):
        trang_thai, ket_qua, bien_nhan = self.ung_dung.goi(lg.cong_cu, lg.tham_so)
        self.ket_qua[lg.ma] = ket_qua[:TRAN_KET_QUA - 1]
        return self._ra(dataclasses.replace(lg, trang_thai=trang_thai, ly_do=None, bien_nhan=bien_nhan))

    def _yeu_cau_the(self, luot, lg, qd, nhan):
        y, khach = luot.y_dinh, luot.nguoi.cap == "khach"
        goc = None if y.tin_goc is None else BangChung(loai="tin", ma=y.tin_goc, van_tay=van_tay_cua(y.tin_goc))
        return YeuCauThe(
            loai="duyet", viec=lg.viec, lan_goi=lg.ma, lam_gi=hanh_dong_cua(lg.cong_cu) or "xoa_han",
            voi_ai=(nhan,) if nhan else (), noi_dung=json.dumps(lg.tham_so, ensure_ascii=False, sort_keys=True),
            hau_qua=f"Chạy {lg.cong_cu} đúng một lần", rut_lai_duoc=False, bang_chung=goc, ai_khoi_y=y.loai,
            ai_bam=qd.ai_bam, phai_go_ma=qd.phai_go_ma, hoi_thoai=luot.nguoi.phien if khach else None)

    def chay_sau_the(self, the, luc):
        t = self.the_hoi.the.get(the) if type(the) is str else None
        lg = None if t is None or t.lan_goi is None else self.lan_goi.get(t.lan_goi)
        if lg is None or lg.trang_thai != "cho_the" or t.trang_thai != "da_bam":
            raise TuChoi("chay_sau_the: lời gọi không chờ thẻ này, hoặc thẻ chưa được bấm đồng ý")
        return self._gui(lg)
