-- Bước 0005 của kho he_thong (lát 1.14, câu 266 và câu 195): hai bảng nhỏ của Sổ người, đứng ngoài hợp đồng M1.
-- cong_tac_tai_may: công tắc Chủ bật, tắt ở cổng tại máy; dòng moi_nguoi mở Zero cho người khác Chủ lúc chưa có ngăn.
-- nghi_da_don: người đã nghỉ mà phần riêng đã được dọn khi tới hạn 90 ngày. Không dòng nào ở hai bảng bị xoá.
CREATE TABLE cong_tac_tai_may (ten TEXT PRIMARY KEY, bat INTEGER NOT NULL CHECK (bat IN (0, 1)),
  luc INTEGER NOT NULL) STRICT;
CREATE TABLE nghi_da_don (nguoi TEXT PRIMARY KEY, luc INTEGER NOT NULL) STRICT;
