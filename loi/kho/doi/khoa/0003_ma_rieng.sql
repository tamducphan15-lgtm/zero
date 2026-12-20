-- Bước 0003 của kho khoá (phiên nối 1.6g, điểm L2 của lượt kiểm an toàn thứ năm).
-- Mỗi tệp kho khoá mang một mã riêng: 32 chữ số mười sáu ngẫu nhiên, sinh đúng một lần ở bước này (kho mới thì lúc
-- tạo tệp, kho khuôn cũ thì lúc lên khuôn). Tệp chìa ghi mã này trong khối được gói, và chìa chỉ bóc ra cho kho khoá
-- mang đúng mã đó: một gốc khác, dù cùng thư mục chìa, cùng mã Chủ, cùng mã bộ não, không bóc được chìa. Mã đi theo
-- tệp kho khi dời thư mục (câu 248). Mã không phải bí mật, chỉ là thứ nhận ra tệp kho. Ba trigger giữ dòng đó:
-- không sửa, không xoá, không ghi dòng thứ hai.
CREATE TABLE ma_rieng (
  ma TEXT NOT NULL CHECK (length(ma) = 32 AND ma NOT GLOB '*[^0-9a-f]*')
) STRICT;
INSERT INTO ma_rieng (ma) VALUES (lower(hex(randomblob(16))));
CREATE TRIGGER ma_rieng_khong_sua BEFORE UPDATE ON ma_rieng
  BEGIN SELECT RAISE(ABORT, 'ma_rieng: mã riêng của tệp kho khoá ghi một lần, không sửa được'); END;
CREATE TRIGGER ma_rieng_khong_xoa BEFORE DELETE ON ma_rieng
  BEGIN SELECT RAISE(ABORT, 'ma_rieng: mã riêng của tệp kho khoá không xoá được'); END;
CREATE TRIGGER ma_rieng_mot_dong BEFORE INSERT ON ma_rieng WHEN EXISTS (SELECT 1 FROM ma_rieng)
  BEGIN SELECT RAISE(ABORT, 'ma_rieng: tệp kho khoá chỉ có đúng một mã riêng'); END;
