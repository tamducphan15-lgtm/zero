-- Bước 0002 của kho bo_nao (bản sửa thiết kế số 5, phiên nối 1.6b).
-- Dòng nhận mặt thêm dấu kho thật hay kho thử (câu 237, 248). Mặc định là that: tệp kho có trước bước này là kho
-- thật, goc_luc_tao của nó để trống. Hai cột do code ghi đúng một lần, lúc tạo tệp kho. Ba trigger giữ dòng đó:
-- không sửa hai cột, không xoá dòng, không ghi dòng thứ hai (chỉ chặn sửa thì xoá rồi ghi lại là đổi được dấu).
ALTER TABLE ve_kho ADD COLUMN che_do TEXT NOT NULL DEFAULT 'that' CHECK (che_do IN ('that', 'thu'));
ALTER TABLE ve_kho ADD COLUMN goc_luc_tao TEXT;
CREATE TRIGGER ve_kho_khong_sua_dau BEFORE UPDATE OF che_do, goc_luc_tao ON ve_kho
  BEGIN SELECT RAISE(ABORT, 've_kho: che_do và goc_luc_tao ghi một lần lúc tạo, không sửa được'); END;
CREATE TRIGGER ve_kho_khong_xoa BEFORE DELETE ON ve_kho
  BEGIN SELECT RAISE(ABORT, 've_kho: dòng nhận mặt của tệp kho không xoá được'); END;
CREATE TRIGGER ve_kho_mot_dong BEFORE INSERT ON ve_kho WHEN EXISTS (SELECT 1 FROM ve_kho)
  BEGIN SELECT RAISE(ABORT, 've_kho: tệp kho chỉ có đúng một dòng nhận mặt'); END;

-- Thùng rác của bộ não. Khuôn chép đúng bảng mà code thùng rác đang tự tạo.
CREATE TABLE rac (ma TEXT PRIMARY KEY, loai TEXT NOT NULL, bo_nao TEXT NOT NULL, cho_cu TEXT NOT NULL,
  nguoi_tao TEXT NOT NULL, nguoi_xoa TEXT NOT NULL, luc_xoa INTEGER NOT NULL, han INTEGER NOT NULL,
  trang_thai TEXT NOT NULL CHECK (trang_thai IN ('trong_rac', 'da_lay_lai', 'da_don')), so_tep INTEGER NOT NULL,
  dung_luong INTEGER NOT NULL, luc_xong INTEGER, vet TEXT) STRICT;

-- Sổ vết của bộ não. Khuôn chép đúng ba bảng mà code Sổ vết đang tự tạo, thêm cột vet_moc.so_da_xoa.
-- Bước này không ghi dòng nào vào vet_moc: dòng mốc đầu là bước 0003.
CREATE TABLE vet (thu_tu INTEGER PRIMARY KEY AUTOINCREMENT, ma TEXT NOT NULL UNIQUE, luc_tao INTEGER NOT NULL,
  ban INTEGER NOT NULL, viec TEXT, buoc INTEGER, nguoi TEXT NOT NULL, cua TEXT NOT NULL, loai TEXT NOT NULL,
  ban_model TEXT, ban_hien_chuong INTEGER NOT NULL, ban_cong_cu INTEGER NOT NULL, ngu_canh TEXT,
  quyet_dinh TEXT, y_dinh TEXT, the TEXT, phieu_kiem TEXT, tien TEXT, noi_dung_da_che TEXT NOT NULL,
  da_xoa INTEGER NOT NULL, van_tay_noi_dung TEXT NOT NULL, van_tay_truoc TEXT, van_tay TEXT NOT NULL,
  luc_rut_gon INTEGER) STRICT;
CREATE INDEX vet_theo_viec ON vet (viec, thu_tu);
CREATE TABLE vet_moc (so INTEGER PRIMARY KEY CHECK (so = 1), so_dong INTEGER NOT NULL,
  thu_tu_cuoi INTEGER NOT NULL, van_tay_cuoi TEXT NOT NULL, chu_ky TEXT,
  so_da_xoa INTEGER NOT NULL DEFAULT 0) STRICT;
CREATE TABLE tin_bao (thu_tu INTEGER PRIMARY KEY AUTOINCREMENT, ma TEXT NOT NULL UNIQUE,
  luc_tao INTEGER NOT NULL, ban INTEGER NOT NULL, muc TEXT NOT NULL, nguoi TEXT NOT NULL,
  noi_dung TEXT NOT NULL, goc_loi TEXT, kenh TEXT NOT NULL, trang_thai TEXT NOT NULL, luc_doc INTEGER) STRICT;
