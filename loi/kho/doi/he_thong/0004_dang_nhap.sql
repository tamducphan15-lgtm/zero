-- Bước 0004 của kho he_thong (bản sửa thiết kế số 6, phiên nối 1.9i): năm bảng của tầng đăng nhập.
-- Đứng ngoài hợp đồng M1 như bo_nao_mac_dinh; chỉ các hàm hẹp của lối đăng nhập (loi\nguoi\so.py) đọc và ghi.
-- Không cột nào chứa mật khẩu, băm mật khẩu, bí mật hai lớp, mã dự phòng, mã cấp lại hay địa chỉ ở dạng đọc được:
-- hai cột BLOB là gói đã mã hoá bằng khoá con riêng của khoá của lõi; các cột ma_bam, khoa là bản băm có khoá.
-- Không dòng nào bị xoá: hết hiệu lực thì ghi giờ vào luc_het, bộ đếm thì đưa về 0.
CREATE TABLE mat_khau (nguoi TEXT PRIMARY KEY, bam_ma_hoa BLOB NOT NULL, luc INTEGER NOT NULL) STRICT;
CREATE TABLE hai_lop (nguoi TEXT PRIMARY KEY, bi_mat_ma_hoa BLOB NOT NULL, luc INTEGER NOT NULL) STRICT;
CREATE TABLE ma_du_phong (nguoi TEXT NOT NULL, ma_bam TEXT NOT NULL, luc_tao INTEGER NOT NULL, luc_het INTEGER,
  PRIMARY KEY (nguoi, ma_bam)) STRICT;
CREATE TABLE khoa_tam (khoa TEXT PRIMARY KEY, so_lan_sai INTEGER NOT NULL, luc_dau INTEGER NOT NULL,
  luc_cuoi INTEGER NOT NULL) STRICT;
CREATE TABLE cap_lai (ma_bam TEXT PRIMARY KEY, nguoi TEXT NOT NULL, luc_tao INTEGER NOT NULL, luc_het INTEGER) STRICT;
CREATE INDEX cap_lai_theo_nguoi ON cap_lai (nguoi) WHERE luc_het IS NULL;
