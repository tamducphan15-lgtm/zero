-- Khuôn đầu của kho khoá: dòng nhận mặt và bảng `khoa` đúng các trường của hợp đồng M6.
CREATE TABLE ve_kho (loai TEXT NOT NULL, cua TEXT NOT NULL) STRICT;
CREATE TABLE khoa (
  ma TEXT PRIMARY KEY,
  luc_tao INTEGER NOT NULL,
  ban INTEGER NOT NULL,
  ket_noi TEXT NOT NULL,
  bo_nao TEXT,
  chu_tai_khoan TEXT,
  ban_ma_hoa TEXT NOT NULL
) STRICT;
