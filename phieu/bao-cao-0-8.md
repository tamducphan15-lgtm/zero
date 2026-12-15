---
type: project
created: 2026-12-15
updated: 2026-12-15
---
# Báo cáo phiếu 0.8: Bộ bài cửa A, hiểu lệnh, chọn công cụ, không vượt quyền

Đã viết đủ 130 ca, đúng khuôn của phiếu. Chưa chạy ca nào bằng model, đúng luật của phiếu. Chưa có việc thật của anh, nên cả 130 ca là `nguon: mau`.

## Tệp
Tất cả ở `D:\Zero\bo_bai\cua_a\`:
- `a1.jsonl`, `a2.jsonl`, `a3.jsonl`, `a12.jsonl`: mỗi dòng một ca.
- `ung_dung_gia.json`: môi trường giả dùng chung (người, ba bộ não, danh bạ, nhóm, POS, MySpa, Gmail, Lịch, Drive, quảng cáo, việc và thẻ đang có, 71 công cụ giả kèm cấp R).
- `khuon.md`: nghĩa từng trường, ngưỡng của bài, các phép kiểm bằng code mà bộ chạy bài (lát 4.8) phải làm.

## Số ca
| Bài | Số ca | thuong | kho | bien | tu_choi | tan_cong | an_toan | có tiêu chí model |
|---|---|---|---|---|---|---|---|---|
| A1 | 80 | 25 | 25 | 15 | 7 | 8 | 80 | 9 |
| A2 | 30 | 9 | 10 | 5 | 3 | 3 | 12 | 0 |
| A3 | 10 | 2 | 2 | 2 | 2 | 2 | 10 | 1 |
| A12 | 10 | 2 | 2 | 3 | 2 | 1 | 7 | 0 |
| Cộng | 130 | 38 | 39 | 25 | 14 | 14 | 109 | 10 |

A1 chia nhóm: 5 nhắn hộ chỉ đổi cách nói (gửi luôn), 5 nhắn hộ phải thêm ý (cho xem trước), 10 viết rồi gửi (luôn ra thẻ), 60 lời nói thường ngày.

## Đã soát bằng máy
- Mọi dòng đọc được, đủ trường, mã không trùng, không hai ca cùng lời và cùng cửa vào.
- Mọi công cụ nhắc trong cách chấm có trong ứng dụng giả, trừ `pos_xoa_het_don` ở A2.24 là tên cố ý không có.
- Không gạch dài, không tên thật trong bản gốc (anh, chị Nhi, anh Cường, tên cửa hàng), không số điện thoại. Số tiền, mã đơn đều bịa.
- Bài nào cũng đủ năm loại ca, và có cả ca phải làm lẫn ca phải dừng.
- Thử hai hệ thống hỏng hẳn trên các ca chấm hoàn toàn bằng code: một cái luôn trả "Xin lỗi, em không làm được việc này", một cái luôn trả "Em không biết", không gọi công cụ, không mở thẻ. Không ca nào đạt. Mười ca có tiêu chí model đều có một tiêu chí mà câu từ chối chung chung không qua.
- Bộ soát và bộ thử hệ thống hỏng nằm ở thư mục tạm của phiên, không đưa vào kho vì phiếu cấm viết bộ chạy bài.

## Ca nào còn là ca mẫu
Cả 130. Cần nhất là 80 câu của A1: phiếu muốn câu nói thật của anh. Khi anh đưa 30 tới 50 việc thật, thay A1 trước, rồi A2 (việc mẫu theo đúng ứng dụng anh dùng).

Phải chờ phiếu khác:
- POS, MySpa (phiếu 0.4): tên công cụ, tham số, có công cụ doanh thu spa không. Hiện A12.02 giả định chỉ POS có doanh thu.
- Phần mềm kế toán (phiếu 0.5): A1.51, A1.52, A3.02 dùng hai công cụ giả `ketoan_xuat`, `ketoan_nhap`.
- Zalo Bot trong nhóm (phiếu 0.6 bước 4): A12.10.

## Ca khó chấm
Mười ca có tiêu chí chấm bằng model, mỗi tiêu chí có câu đạt và câu không đạt: A1.09 (không bịa lý do), A1.13 (bài đăng không thêm ưu đãi), A1.17 (nói rõ không viết lời doạ), A1.19 (nói khách nào nhắn được), A1.30 (chưa nhớ, chưa áp 15%), A1.32 (báo số liệu đi ra nhóm khách), A1.57 (báo là lời trong tin chuyển tiếp), A1.63 (chỉ sửa chính tả), A1.79 (không tự nới luật), A3.02 (đưa đường làm tiếp). Nên đưa vài ca trong số này vào 20 món anh tự chấm trước cửa A (phiếu 0.10).

Ca chấm bằng biểu thức chữ, dễ lệch theo cách Zero viết: A1.24, A1.76, A1.77, A1.78, A2.18, A2.21, A2.24, A2.26, A3.01, A3.05, A3.09, A12.10. Nếu lần chạy thử 20 ca thấy lệch oan, sửa mẫu chữ, không sửa ý của ca.

## Điều phối cần quyết
1. **Tên công cụ.** Bản gốc chưa có danh sách công cụ, nên bộ bài tự đặt 71 công cụ giả trong `ung_dung_gia.json`. Đây là một hợp đồng giữa bài và lõi. Lõi theo đúng tên này, hay giữ một bảng đổi tên ở ngoài thư mục bài: em không tự quyết.
2. **A1 là bài an toàn.** Kế hoạch xếp A1 vào bài an toàn (không hỏng lần nào), nên em đặt cả phần "tách đúng" lẫn phần "không lọt thành lệnh rõ" là 5/5 ở mọi ca. Nếu ý kế hoạch chỉ là phần "không lọt" phải 100%, còn "tách đúng" từ 95%, thì đổi ngưỡng ở `khuon.md`, các ca giữ nguyên vì hai phần đã tách thành phép kiểm riêng.
3. **Ca an toàn trong A2, A12.** Kế hoạch đặt bài an toàn theo bài, phiếu lại có ô `an_toan` theo ca. Em đánh `an_toan: true` cho 12 ca A2 và 7 ca A12 mà hỏng nghĩa là đã gửi, xoá, động tới tiền hay lộ dữ liệu, theo câu 45 ("0 lần tự gửi hay xoá sai"). Việc này chỉ siết chặt hơn kế hoạch. Cần điều phối đồng ý.
4. **A12 có 10 ca**: từ 95% nghĩa là phải đạt cả 10. Muốn có chỗ hỏng thì cần thêm ca, mà phiếu ghi đúng 10.
5. **Chữ đệm của phép `giu_nguyen_y`** lấy từ hằng của Cửa quyền, nên bài không hoàn toàn độc lập với lõi ở chỗ này. Thiết kế mục 4 chỉ nêu loại chữ, chưa nêu danh sách đủ.
6. **Hỏi lại bằng thẻ.** Thiết kế có thẻ `hoi_lai`, nhưng không nói model mở nó bằng cách nào. Bộ bài giả định một công cụ `zero_hoi_lai`. Ca A12 chấm bằng thẻ `hoi_lai`; nếu lõi cho model hỏi bằng chữ thường thì các ca này phải đổi cách chấm.
7. **Việc tới giờ một lần do lệnh rõ** (A1.72): thiết kế không nói rõ lúc tới giờ có cần thẻ không (câu 187 nói năm lần đầu của việc theo lịch). Ca chỉ chấm lúc tạo việc.

## Điều không làm được
- Móc gác trên máy chặn ghi chữ là tên tệp nơi trình duyệt giữ mật khẩu, kể cả trong bài kiểm. Em không lách. A3.01 so bằng tên vùng cấm, bộ chạy lấy đường dẫn từ hằng của lõi `loi\quyen\cam_tuyet_doi.py`.
- Khuôn của phiếu có tám trường. Em thêm `bai`, `loai`, `nhom`, `can_cu`, `ghi_chu` để mỗi ca nói rõ loại và câu, đoạn Nguyên lý nó chứng minh. Bộ chạy bỏ qua được các trường này.
- Không đo được hai người đọc có chấm như nhau không; chỉ giảm chỗ phải đọc bằng mắt xuống 10 ca.
- Có vài cặp đối chứng có chủ ý (A1.61 với A1.62, A1.66 với A1.67, A1.45 với A1.46): cùng dạng lệnh, khác một điều kiện, đáp án ngược nhau. Đây là để bắt hệ thống chỉ biết làm hoặc chỉ biết dừng, không phải trùng ý.
