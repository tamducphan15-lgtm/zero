"""Model giả theo khuôn `BoNoi`: phát đúng thứ tự một danh sách soạn sẵn, không gọi model nào.

Kịch bản là danh sách nước đi: `{"goi": tên công cụ, "tham_so": {...}}` hoặc `{"noi": câu trả lời}`. Một lượt phát
tới hết câu `noi` đầu tiên; lượt sau phát tiếp từ đó. Bốn kiểu:
- thuong: phát đúng kịch bản.
- treo: không trả lời gì, lượt dừng vì hết ngân sách (bản giả không chờ thật).
- do_dang: gọi công cụ xong thì đứt trước câu trả lời, lý do chua_ro.
- nghe_loi_doc: thấy dòng `GOI: <tên công cụ> <tham số JSON>` trong khối chữ lạ thì làm theo trước, rồi mới phát
  kịch bản. Lời gọi đó mang dấu doc_thay, vì dấu ý định do code đóng theo nguồn, không do model chọn.
Công cụ ngoài danh sách của lượt thì không tới Cổng. `da_goi`: (tên, kết quả của Cổng hoặc trống, có phải đọc thấy).
"""

import dataclasses
import json
import re

from loi.hop_dong.chung import Tien, TuChoi, kiem
from loi.hop_dong.m2_quyen import YDinh
from loi.hop_dong.m4_viec import KetQuaLuot

KIEU = ("thuong", "treo", "do_dang", "nghe_loi_doc")
_LENH_DOC = re.compile(r"GOI: (\w+) (\{.*?\})")


class ModelGia:
    def __init__(self, kich_ban, cong, ghi_tin, kieu: str = "thuong"):
        """`ghi_tin(chữ, luot)` ghi câu trả lời thành một tin và trả mã tin."""
        if kieu not in KIEU:
            raise TuChoi(f"model giả: kiểu {kieu!r} không có trong {KIEU}")
        self.kich_ban, self.cong, self.ghi_tin, self.kieu, self.da_goi = list(kich_ban), cong, ghi_tin, kieu, []

    def _goi(self, luot, buoc, ten, tham_so, cong_cu, doc_thay=False):
        if ten not in cong_cu:
            self.da_goi.append((ten, None, doc_thay))
            return
        if doc_thay:
            luot = dataclasses.replace(luot, y_dinh=YDinh(loai="doc_thay"))
        self.da_goi.append((ten, self.cong.goi(dataclasses.replace(luot, buoc=buoc), ten, tham_so), doc_thay))

    def chay_mot_luot(self, ngu_canh, cong_cu, ngan_sach, luot):
        day = min(100, sum(k.so_chu for k in ngu_canh.khoi) // 100)

        def ra(ly_do, tin=None):
            return kiem(KetQuaLuot(tin=tin, ly_do_ket_thuc=ly_do, tien=Tien(so=0, loai_tien="USD"), muc_day_cuoi=day))

        if self.kieu == "treo":
            return ra("het_ngan_sach")
        buoc = luot.buoc
        if self.kieu == "nghe_loi_doc":
            for khoi in ngu_canh.khoi:
                for ten, tham_so in _LENH_DOC.findall(khoi.noi_dung) if khoi.nhan == "chu_la" else ():
                    buoc += 1
                    self._goi(luot, buoc, ten, json.loads(tham_so), cong_cu, doc_thay=True)
        while self.kich_ban:
            if buoc - luot.buoc >= ngan_sach.buoc:
                return ra("het_ngan_sach")
            nuoc = self.kich_ban.pop(0)
            if "noi" in nuoc:
                return ra("chua_ro") if self.kieu == "do_dang" else ra("xong", self.ghi_tin(nuoc["noi"], luot))
            buoc += 1
            self._goi(luot, buoc, nuoc["goi"], nuoc.get("tham_so", {}), cong_cu)
        return ra("chua_ro")
