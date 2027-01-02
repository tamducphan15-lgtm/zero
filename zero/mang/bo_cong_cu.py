"""Hai cột của sổ công cụ: giấu một việc của ứng dụng, và mô tả viết lại cho nó. `ket_noi.py` đọc hai cột này.

Trang Dọn bớt công cụ đã bỏ. Tệp còn lại vì mỗi trợ lý đếm bước nâng cấp theo tên mảng: đổi tên thì máy đang dùng thêm cột lần nữa và hỏng."""

BANG = [
    "ALTER TABLE cong_cu ADD COLUMN giau INTEGER NOT NULL DEFAULT 0; ALTER TABLE cong_cu ADD COLUMN mo_ta_rieng TEXT NOT NULL DEFAULT ''"
]
