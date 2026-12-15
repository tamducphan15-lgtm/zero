"""Ứng dụng giả dùng chung: trả lời theo bảng soạn sẵn, đếm từng lần gọi thật sự tới nơi. Không ra mạng."""

import json


class UngDungGia:
    def __init__(self, tra_loi: dict | None = None):
        self.tra_loi = dict(tra_loi or {})  # tên công cụ ra chữ trả về
        self.da_goi, self.mat_mang, self.treo = [], False, False

    def goi(self, ten: str, tham_so) -> tuple[str, str, str | None]:
        """(trạng thái, kết quả, biên nhận). Mất mạng: chưa gửi gì đi, là hong. Đứt sau khi đã gửi: chua_ro."""
        if self.mat_mang:
            return "hong", "Không nối được tới ứng dụng, chưa gửi gì đi", None
        self.da_goi.append((ten, json.dumps(tham_so, ensure_ascii=False, sort_keys=True)))
        if self.treo:
            return "chua_ro", "", None
        return "xong", self.tra_loi.get(ten, "ok"), f"bn-{len(self.da_goi):04d}"
