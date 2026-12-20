-- Bước 0002 của kho rieng (bản sửa thiết kế số 5, phiên nối 1.6b).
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
