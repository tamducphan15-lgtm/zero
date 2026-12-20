-- Bước 0003 của kho he_thong (bản sửa thiết kế số 5, phiên nối 1.8d): dòng mốc đầu của Sổ vết.
-- Ghi sẵn dòng mốc của sổ chưa có dòng vết nào (mốc số 0: số dòng 0, thứ tự cuối 0, vân tay cuối rỗng, không ký,
-- chưa dòng nào bị bỏ chữ). Từ đây mất dòng mốc là sổ hỏng (M8). Chỉ ghi khi bảng vet đang trống và chưa có dòng
-- mốc: sổ đã có dòng thì đã có mốc của nó, bước này không đụng.
INSERT INTO vet_moc (so, so_dong, thu_tu_cuoi, van_tay_cuoi, chu_ky, so_da_xoa)
  SELECT 1, 0, 0, '', NULL, 0 WHERE NOT EXISTS (SELECT 1 FROM vet) AND NOT EXISTS (SELECT 1 FROM vet_moc);
