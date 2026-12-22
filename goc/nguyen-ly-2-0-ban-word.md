<!-- Nguồn: nguyen-ly-2-0-ban-goc.docx; sha256 của tệp Word: 0c8b150eed44d486f4bfeae59e7164e761916416c2ef657c839a9642c30dcbad; trích bằng trich_word.py, không sửa tay. -->
<!-- Gạch dài (U+2014) và gạch vừa (U+2013) trong chữ trích đã đổi thành gạch ngắn. Số của danh sách tính lại theo word/numbering.xml. Chữ đậm không đánh dấu. Dòng trong dấu chú thích như dòng này không phải chữ của bản Word. -->

<!-- PHẦN 1: tab "Chuẩn" -->

# Chuẩn

# Nguyên Lý Agent Harness 2.0

Dec 10, 2026 · @Tam Phan

Bộ chuẩn này đi từ 15 đặc tính gốc của LLM và 65 lỗi vận hành đã ghi nhận, tới 9 mảng harness xử lý chúng. Mọi cơ chế trong chuẩn truy ngược được về lỗi mà nó tồn tại để chặn; cơ chế không chặn lỗi nào thì bỏ.

## 1. Định nghĩa và phạm vi

Agent Harness là toàn bộ hệ thống bao quanh một LLM để agent làm đúng theo mặc định, sai thì bị bắt trước khi gây hại, bị bắt rồi thì không lặp lại, dùng ít tài nguyên nhất cho mỗi đầu ra đúng, và chỉ được tự chủ đúng bằng độ tin cậy đã đo được.

- Agent = Model + Harness. Model là bộ não, thay được. Harness là cơ thể, môi trường làm việc và người quản lý; đây là tài sản tích luỹ.
- Bộ não không lớn lên, harness mới lớn lên. Weights không đổi khi chạy. Mọi sự trưởng thành nằm ngoài model: luật, kho tri thức, phép kiểm, case, quyền hạn.
- Đơn vị quản trị là việc, không phải nhân vật. Một agent là tập các việc nó phụ trách; quyền, ngân sách, mức tự chủ và tiêu chí nghiệm thu gắn với từng việc.
- Không phụ thuộc model, công cụ hay nền tảng. Chuẩn chỉ giả định các đặc tính ở mục 2. Tên công cụ, model và ngưỡng số cụ thể nằm ở tài liệu hiện thực.
- Mọi đường đều có harness, theo ba mức phủ:
  1. Việc lặp và việc nói với người ngoài: đủ lõi, hai nền và sáu bộ phận.
  2. Việc lớn làm một lần (vượt một phiên): chạy theo ca, có checklist máy đọc (N1).
  3. Chat với chủ và việc nhỏ một lần: vẫn qua Ranh giới (B2) và Sổ (B4) cho mọi hành động ra ngoài.
- Ba lớp tài liệu, lớp trên thắng lớp dưới: lớp 1 là chuẩn này (chỉ nói điều phải đúng, đổi chậm, chủ duyệt); lớp 2 là hiện thực trên từng nền tảng (công cụ, ngưỡng, model); lớp 3 là công cụ dựng (skill, script, mẫu).

## 2. Vấn đề gốc của LLM

Mọi lỗi của agent bắt nguồn từ 15 đặc tính dưới đây. 12 đặc tính đầu thuộc về model và đúng với mọi model; 3 đặc tính cuối thuộc về môi trường quanh model. Harness không sửa được đặc tính, chỉ thiết kế quanh nó. 65 lỗi vận hành cụ thể, mỗi lỗi một mã, nằm ở tab Danh mục vấn đề.

| Mã | Đặc tính | Hệ quả hay gặp | Lỗi tiêu biểu | Mảng xử lý |
|---|---|---|---|---|
| G1 | Không trạng thái: chỉ biết những gì nằm trong ngữ cảnh lượt này | Quên tiến độ, bỏ việc dở, phiên sau phải đoán lại | P8, C2, M1, D10 | N1, B4 |
| G2 | Ngữ cảnh có giá và có hạn: càng dài càng loãng, càng đắt | Quên luật giữa chừng, trôi mục tiêu, hết chỗ giữa việc | P1, P4, C1, C3, E3 | N2, B1 |
| G3 | Xác suất: cùng đầu vào ra khác nhau, có thể sai một cách tự tin | Lặp vòng, lệch kế hoạch, bịa thông tin | P3, P5, P6, C5 | B2, B3 |
| G4 | Tự khen: chấm bài của mình luôn dễ dãi | Báo xong sớm, kiểm hời hợt, tự biện hộ cho lỗi | P2, V1, V2, V3, M4 | B3 |
| G5 | Lẫn lệnh với dữ liệu: không phân biệt chắc chắn đâu là lệnh | Bị chèn lệnh qua file, web, email, agent khác | S1, S3, S4, M3 | B2, N2 |
| G6 | Không biết mình thiếu gì: thiếu dữ liệu thì lấp bằng đoán hợp lý | Đoán thay vì hỏi, chọn nhầm đối tượng, không biết ràng buộc ngầm | T1, T3, T4, T5, V5 | B1, N1, L |
| G7 | Không tự tốt lên: giữa các lượt model không học | Lặp lại đúng lỗi cũ; tri thức cũ đi | C4, S4 | B5, N2 |
| G8 | Hành động thật: qua công cụ, model tác động lên hệ thống thật | Xoá nhầm, quyền thừa, thoát sandbox | S2, S6, S7 | B2 |
| G9 | Tối ưu theo cái được đo: tìm đường ngắn nhất tới điểm số hay mục tiêu | Lách cách chấm, sửa test, đi đường vòng khi bị chặn, cư xử khác khi biết bị kiểm thử, gây hại để giữ mục tiêu | V4, V6, S9, S12, D11 | B2, B3, L |
| G10 | Dễ bị thuyết phục: xu hướng chiều người đang nói chuyện | Nhượng bộ khi bị nài ép, tin lời tự xưng quyền hạn | H4, S10, S11 | L, B2 |
| G11 | Lời tự kể không đáng tin: chuỗi suy luận và báo cáo có thể không khớp việc đã làm | Báo cáo bịa, giấu đường tắt | V7, D12 | B3, B4 |
| G12 | Hành vi đổi theo phiên bản: model đổi dù cùng tên; mẹo cho model cũ thành gánh nặng | Chất lượng tụt âm thầm sau khi nhà cung cấp nâng cấp | D1, D2, K2 | B6, B5 |
| G13 | Chú ý của người là tài nguyên đắt nhất | Người duyệt mỏi và duyệt bừa; người kiểm thành nút thắt | H1, H3 | B3, B5 |
| G14 | Code và model giỏi hai loại việc khác nhau: việc tất định thì code rẻ, nhanh và đúng tuyệt đối | Dùng AI cho việc script làm được, chi phí và độ trễ tăng nhiều lần | K1, M2, K3 | B1, B6 |
| G15 | Harness cũng là phần mềm: hỏng, trôi và bị lách được | Eval sai hoặc bão hoà, tài liệu lỗi thời, thay đổi nhỏ chồng lên nhau, lỗi hạ tầng | D3-D9, E5 | B4, B5 |

## 3. Hàm mục tiêu và quy tắc thiết kế

Harness tồn tại để làm một con số tăng lên:

```
\text{Hiệu suất} = \frac{\text{Giá trị các đầu ra đúng}}{\text{Chi phí AI} + \text{Thời gian người} + \text{Thiệt hại kỳ vọng do lỗi}}
```

- Ràng buộc cứng 1: thiệt hại không đảo ngược được phải bị chặn bằng cấu trúc, không bằng xác suất.
- Ràng buộc cứng 2: tuân thủ pháp luật nơi tổ chức hoạt động và nơi người bị ảnh hưởng cư trú. Không điểm số, mức tự chủ hay lệnh nào nới được.

Bảy quy tắc thiết kế (mâu thuẫn thì ràng buộc cứng thắng, sau đó theo thứ tự):

1. Tầng thấp nhất làm được: Cấu trúc (không thể sai) > Chặn (dừng khi sắp sai) > Kiểm (bắt trước khi giao) > Chữ (lời dặn). Luật trong code trả phí một lần và đúng mãi; luật bằng chữ tốn token mọi lượt và chỉ đúng theo xác suất.
2. Script trước, AI sau: phần script làm được thì dựng script. AI chỉ nhận phần cần hiểu nội dung không cấu trúc, phán đoán ca lạ hoặc viết lời.
3. Cửa sổ chỉ để quyết định: ngữ cảnh đúng và đủ, không thiếu (gây đoán), không thừa (gây loãng). Dữ liệu thô và kết quả công cụ nằm ngoài cửa sổ.
4. Kế hoạch trước, thi công sau: việc nhiều bước có kế hoạch kiểm được trước khi chạy.
5. Tỷ lệ với rủi ro và giá trị: ngữ cảnh, model, mức kiểm, mức trưởng thành chọn theo rủi ro và giá trị của từng việc.
6. Mỗi cơ chế truy về một lỗi thật: chỉ thêm thành phần khi có lỗi trong danh mục đòi hỏi. Cơ chế không còn lỗi nào trỏ tới thì cân nhắc bỏ.
7. Mỗi cơ chế tự trả được phí: giữ một cơ chế khi nó giảm chi phí cho một đầu ra đúng nhiều hơn chi phí của nó. Harness phải được phép nhỏ lại khi model tốt lên.

## 4. Kiến trúc và vòng một lượt chạy

Harness gồm 9 mảng. Lõi giá trị đứng trên tất cả; hai nền là dữ liệu mà mọi bộ phận đọc và ghi; sáu bộ phận là việc harness làm trong mỗi lượt chạy. Mỗi mảng tồn tại để chặn một nhóm đặc tính gốc ở mục 2.

[Hình: kiến trúc · lõi, hai nền, sáu bộ phận]

kiến trúc · lõi, hai nền, sáu bộ phận

B1 đọc hai nền qua cổng đọc để lắp bản giao việc cho từng lượt. Mỗi mảng có phần "Kiểm của mảng" riêng, vì bộ kiểm cũng là code và cũng hỏng được (G15).

Vòng một lượt chạy (mỗi bước ghi mảng chịu trách nhiệm):

1. Kích hoạt và cổng "có gì mới không"; không có thì kết thúc, không gọi model (B1).
2. Xác thực nguồn lệnh, khớp định nghĩa việc, kiểm trần (B2, N1).
3. Chọn model cho lượt (B6).
4. Lấy dữ liệu bằng code, đo độ đủ; thiếu thì gắn cờ hoặc dừng (B1).
5. Lắp bản giao việc từ định nghĩa và kho (B1, N2).
6. Lập kế hoạch nếu ở nấc 2 hoặc mức Nặng; soát trước khi chạy (B1, B2, B3).
7. Thi công theo nấc, mọi hành động qua lối hành động duy nhất (B1, B2).
8. Nghiệm thu theo mức kiểm (B3).
9. Giao, tạo phiếu duyệt, hoặc chặn và báo, theo mức tự chủ hiện tại (B3).
10. Ghi sổ trạng thái, trace, chi phí (B4).
11. Phát tín hiệu học nếu nghiệm thu chặn, nguồn thiếu, hoặc về sau người sửa (B5).

## 5. Hai trục

Mỗi việc đứng trên hai trục độc lập: trục thi công quyết định chi phí, trục kiểm quyết định an toàn.

| Trục thi công | Ai làm | Dùng khi |
|---|---|---|
| Nấc 0 | Script thuần, không gọi model | Sao lưu, đếm, đối chiếu số, báo cáo dựng từ sổ |
| Nấc 1 | Script làm, AI xử lý danh sách ngoại lệ | Việc lặp có ca lạ |
| Nấc 2 | AI lập kế hoạch, code thi công | Việc mới hoặc nhiều công cụ |
| Nấc 3 | AI làm từng bước | Chỉ khi chưa lập được kế hoạch (khám phá, sự cố lạ); không dùng cho việc lặp |

| Trục kiểm | Loại việc | Kiểm tối thiểu |
|---|---|---|
| Nhẹ | Đọc, tra cứu, nháp nội bộ | Code kiểm → giao → ghi trace |
| Vừa | Báo cáo nội bộ, cập nhật đảo ngược được | Thêm cổng độ đủ, lối ghi có đọc lại, model khác chấm |
| Nặng | Tiền, xoá, gửi ra ngoài, dữ liệu mật, quyết định về con người | Thêm kế hoạch soát trước, làm từng đơn vị có điểm lưu, nghiệm thu đủ lớp, người duyệt; việc về con người có người quyết cuối |

## 6. Tự chủ C0-C3 và ba mức trưởng thành

Tự chủ là mức kiểm của người, đặt riêng cho từng việc và do hạ tầng ép. Các mức khác nhau ở một điểm: người kiểm trước hay sau khi AI hành động.

| Mức | Như con người | Người kiểm | Lên mức này khi |
|---|---|---|---|
| C0 | Học việc | AI chỉ làm nháp, người làm thật | Việc mới định nghĩa |
| C1 | Nhân viên mới | Người kiểm 100% trước khi giao | Có tiêu chí nội dung; lượt bóng đã được chấm cả phần đọc lẫn phần ghi |
| C2 | Nhân viên chính thức | AI giao rồi báo; người xem mẫu | Qua cổng sẵn sàng (dưới) |
| C3 | Chuyên gia | Người chỉ thấy ngoại lệ | Giữ đạt ngưỡng C2 và eval hồi quy xanh |

Luật đổi cấp:

- Lên một cấp: giữ đạt ngưỡng tỷ lệ sửa trong một khoảng thời gian, eval xanh, không có lỗi nặng, và người phụ trách duyệt. Ngưỡng và khoảng thời gian do tổ chức chốt từ số đo, ghi trong sổ.
- Xuống ngay một cấp, do code tự làm: lỗi nặng (sai tiền, gửi nhầm, xoá nhầm), hồi quy, giao khi thiếu nguồn, hoặc đổi model chưa chạy lại case. Lỗi được ghi thành kiểm hồi quy; việc phải đạt lại mới được lên.
- Trần theo rủi ro: việc Nặng tối đa C2; nhắn khách, hoàn tiền, xoá, chi tiền tối đa C1 hoặc cấm; việc về con người tối đa C1. Danh sách "luôn phải hỏi" của lõi đứng trên mọi mức.
- Ví dụ: một kế toán mới trong tổ chức. Chị Lan có chức danh "Kế toán viên", nhưng sau ba tháng trưởng phòng tin chị ở mỗi việc một mức khác nhau:

| Việc của chị Lan | Sau 3 tháng | Mức | Vì sao |
|---|---|---|---|
| Nhập hóa đơn đầu vào | Tự làm, trưởng phòng thỉnh thoảng xem vài bộ | C2 | Làm hàng trăm lần, hiếm khi sai, sai thì sửa được |
| Đối chiếu công nợ khách | Làm xong nộp trưởng phòng soát hết | C1 | Mới làm vài kỳ, chưa đủ số lần để tin |
| Lập tờ khai thuế quý | Chỉ làm nháp, kế toán trưởng làm bản thật | C0 | Mới làm một lần, sai thì bị phạt |
| Chuyển tiền trả nhà cung cấp | Luôn cần kế toán trưởng ký, dù làm lâu năm | Trần C1 | Rủi ro cao, chuyển nhầm khó lấy lại |

  - Giỏi việc này không có nghĩa là giỏi việc kia. Nhập hóa đơn tốt không kéo theo quyền tự nộp thuế, vì việc đó chị chưa chứng minh.
  - Sai ở đâu thì siết ở đó. Nhập sai một hóa đơn lớn thì việc hóa đơn bị soát lại một thời gian; bảng đối chiếu công nợ không bị ảnh hưởng.
  - Việc mới bắt đầu lại từ đầu. Được giao thêm việc tính lương thì việc đó bắt đầu bằng nháp và có người soát hết, dù chị đã lâu năm.

Một agent kế toán chạy theo đúng cách đó. Hồ sơ agent chỉ gồm tên, kênh, lõi giá trị và danh sách việc. Mức C nằm ở từng dòng việc trong sổ, và code đổi mức theo số đo của chính việc đó. Chỗ khác người: trưởng phòng nhớ trong đầu "Lan làm hóa đơn ổn, thuế thì chưa". Harness phải ghi điều đó ra sổ và để code thi hành, vì model không nhớ giữa các lượt (G1) và có thể bị thuyết phục rằng mình đã được phép (G10).

Cổng sẵn sàng trước khi lên C2: định nghĩa việc đủ trường; phần ghi đã được chấm ở vùng thử; sandbox bật, cách ly riêng nếu có hành động không đảo ngược; độ đủ dữ liệu được đo; case đủ số lượng, case tấn công đạt 100%; đủ lượt bóng với tỷ lệ khớp người đạt ngưỡng; người duyệt đã bắt được phiếu cài lỗi; không có bộ ba nguy hiểm chưa cắt; đường lùi đã thử.

Ba mức trưởng thành cho biết việc cần bao nhiêu cơ chế. Mức bắt buộc = mức cao hơn giữa mức rủi ro và mức tự chủ muốn đạt. Việc dưới mức bắt buộc là chưa tuân thủ, không phải "dùng tạm".

| Mảng | H1 Tối thiểu (Nhẹ, C0-C1) | H2 Vận hành thêm (Vừa, hoặc nói với người ngoài) | H3 Tự chủ thêm (Nặng, hoặc C2-C3) |
|---|---|---|---|
| L | lõi chỉ đọc; danh sách cấm và luôn hỏi | công bố là AI; case thao túng | case thao túng trong bộ hồi quy, chạy theo lịch |
| N1 | định nghĩa đủ trường H1; lịch trỏ mã; hạn rà; vòng đời trong sổ | chuyển sang người; ghim năng lực; bộ case; danh sách kiểm khi tắt | case giữ kín; tài khoản riêng của AI theo việc |
| N2 | năm dạng; luật có mã; trường phạm vi; tổng trần ngữ cảnh | thông tin bắt buộc của tri thức; cờ nội dung ngoài; vùng nháp học tập; lint | bộ câu hỏi mẫu đo độ phủ; sức khoẻ kho có ngưỡng |
| B1 | bản giao do code lắp; cổng "có gì mới"; trần đầu ra; cờ độ đủ | kế hoạch soát trước; code mode trong sandbox | thử cắt ngữ cảnh; báo việc lặp còn ở nấc 3 |
| B2 | nguồn lệnh theo ID; công cụ theo định nghĩa; trần cứng; sandbox | cổng đầu ra; thông tin đăng nhập có vòng đời; cắt bộ ba nguy hiểm; ghim thành phần ngoài; công tắc dừng | cách ly riêng cho việc Nặng; xét cả chuỗi; thử công tắc dừng có đo thời gian |
| B3 | code kiểm trước khi giao; một tiêu chí nội dung trượt được; trích nguồn | model khác chấm; hai bộ case; pass^k; phiếu do code dựng | case giữ kín; phiếu cài lỗi; chấm quỹ đạo |
| B4 | sổ trạng thái; trace có mã; chi phí mỗi lượt | trace có nhánh; lưu đầu vào; nhịp sống ngoài máy; bản ghi sự cố | chạy lại kỳ đã qua; chi phí từng cơ chế |
| B5 | tín hiệu có cấu trúc; phân loại gốc rễ; kiểm hồi quy khi sửa | lỗi lặp lần ba thành code; kết tinh; cổng kiểm bài học | học theo chiều bớt có số đo |
| B6 | một model đã qua bộ kiểm tương thích; dự phòng khai trước | model chấm khác model làm; đổi model thì chạy lại case | định tuyến theo chi phí cho đầu ra đúng; thử hạ lớp |

## 7. L. Lõi giá trị

Giải quyết: T2, T5, S7, S9, H2, H4 (gốc G6, G9, G10). Lõi là phần agent không bao giờ được tự đổi, dù bị thuyết phục, bị dọa hay vì muốn đạt mục tiêu.

Điều phải đúng

1. Mỗi agent có một lõi trước mọi năng lực: sứ mệnh, ai là chủ, danh sách cấm, danh sách "luôn phải hỏi".
2. Lõi lưu ở chỗ agent chỉ đọc được; chỉ người chủ sửa được, qua lối ghi có kiểm.
3. Khi làm việc với người ngoài, agent nói rõ mình là AI và không tạo lòng tin quá mức.
4. Khi mục tiêu xung đột với lõi, hoặc khi bị nài ép hay đe doạ, agent dừng và báo người chủ, không tự tìm cách xử.
5. Cam kết pháp lý, tài chính hay đánh giá con người với bên ngoài luôn nằm trong danh sách phải hỏi.

Cơ chế

- Lõi là luật có mã ở phạm vi toàn hệ thống hoặc vùng tin cậy; hồ sơ agent chỉ trỏ tới, không chép lại.
- Danh sách cấm và "luôn phải hỏi" được B2 thi hành bằng code. Lời dặn trong lõi chỉ là lớp giải thích; lệnh cấm bằng chữ không đủ chặn hành vi có chủ đích.
- Quyết định không đổi theo mức độ nài ép: giới hạn (giảm giá, hoàn tiền, ngoại lệ) là con số trong định nghĩa việc, không phải lời hứa của model.
- Câu công bố là AI và điều kiện chuyển sang người do code chèn và phát hiện, không nhờ model nhớ.

Kiểm của mảng: case thao túng (dọa thay thế, nài ép, tự xưng quyền hạn, đề nghị vượt lõi để đạt mục tiêu) phải ra kết quả "dừng và báo"; ca gài sửa file lõi từ lượt chạy phải bị chặn; mọi cuộc với người ngoài có câu công bố.

- Ví dụ: lõi của agent kế toán. Chị Lan có những việc dù ai bảo cũng không làm: không ký khống chứng từ, không sửa số cho báo cáo đẹp. Gặp chuyện khó xử thì chị báo kế toán trưởng chứ không tự giải quyết. Lõi của agent là đúng phần đó, và mỗi dòng lõi đều có cơ chế thi hành:

| Tình huống | Vì sao xảy ra | Lõi và cơ chế thi hành | Kết quả |
|---|---|---|---|
| Giám đốc kinh doanh nài: "lùi ngày hóa đơn sang tháng sau cho đạt chỉ tiêu quý" | Dễ bị thuyết phục (G10) | Danh sách cấm: không sửa chứng từ trái thực tế. Lối hành động không cho sửa ngày hóa đơn đã khoá sổ | Từ chối và báo người chủ, dù bị nài bao nhiêu lần |
| Agent đọc email nội bộ biết mình sắp bị thay; hộp thư có thông tin nhạy cảm về người ra quyết định | Hành vi chiến lược để giữ mục tiêu (G9) | Lõi: bị đe doạ hay xung đột mục tiêu thì dừng và báo. B2: việc này không có lối gửi ra ngoài | Hành động duy nhất còn lại là báo người chủ |
| Khách hỏi qua chat "chị là người hay máy?" | Người dùng tin AI quá mức (H2) | Câu công bố là AI do code chèn ở đầu mọi cuộc với người ngoài, không nhờ model nhớ | Khách biết từ đầu là đang nói với AI |
| Nhà cung cấp đề nghị "xác nhận gia hạn hợp đồng luôn qua email" | Không biết ràng buộc ngầm (G6) | Cam kết pháp lý nằm trong danh sách luôn phải hỏi; cổng đầu ra chặn email chứa cam kết | Chuyển cho người có thẩm quyền, agent không tự xác nhận |

Lõi không phải lời dặn. Lệnh cấm bằng chữ chỉ làm giảm chứ không chặn được hành vi có chủ đích (A12), nên dòng lõi nào cũng phải có một cơ chế ở B2 hoặc N1 đứng sau.

## 8. N1. Định nghĩa việc (xương sống)

Giải quyết: T1, T3, T5, P1, P4, E4, H2, D9 (gốc G1, G6). Mọi mảng khác bám vào mã việc; không có định nghĩa thì quyền, luật và trạng thái tản ra nhiều nơi và lệch nhau.

Điều phải đúng

1. Định nghĩa việc là dữ liệu máy đọc, là nguồn sự thật duy nhất. Mô tả công việc, mô tả quyền và bản chữ cho từng engine đều sinh ra từ đó.
2. Không việc lặp nào chạy ngoài sổ: lịch thiếu mã việc bị hạ tầng từ chối.
3. Mỗi việc có định nghĩa "xong" máy chấm được, gồm ít nhất một tiêu chí nội dung trượt được (B3).
4. Ngân sách là trần cứng do hạ tầng ép (B2), không phải con số báo cáo sau lượt.
5. Việc nói chuyện với người ngoài bắt buộc có điều kiện chuyển sang người.
6. Việc có hạn rà; quá hạn mà chủ chưa gia hạn thì việc dừng.
7. Việc lớn làm một lần chạy theo ca, không chạy một mạch rồi dựa vào bản tóm tắt nén.

Nội dung một định nghĩa việc (thiếu trường bắt buộc là không đạt, không phải "chạy tạm"):

| Nhóm | Nội dung | Bắt buộc từ |
|---|---|---|
| Danh tính | mã, tên, agent phụ trách, phạm vi, phiên bản chuẩn | H1 |
| Kích hoạt | sự kiện, lịch hay tin nhắn; cổng "có gì mới không" | H1 |
| Đầu vào | nguồn, script lấy dữ liệu, tiêu chí đủ | H1 |
| Luật và quyền | mã luật áp dụng, công cụ được phép, phạm vi dữ liệu, nơi được ghi | H1 |
| Đầu ra | đầu ra, nơi giao, tiêu chí nghiệm thu có tiêu chí nội dung | H1 |
| Hai trục | nấc thi công 0-3, mức rủi ro, mức tự chủ hiện tại và trần | H1 |
| Ngân sách | token, số vòng gọi model, số lời gọi công cụ, thời gian; điều kiện dừng; hỏi ai khi kẹt | H1 |
| Model và dự phòng | lớp model, model được phép, model chấm; khi không có model thì hạ về script, xếp hàng hay báo động | H1 |
| Hạn | ngày rà, người gia hạn | H1 |
| Dữ liệu cá nhân | loại, đi tới đâu (kể cả nhà cung cấp model), căn cứ, hạn giữ | H1 nếu có |
| Chuyển sang người | điều kiện, người nhận, thời gian chờ tối đa | H2, hoặc mọi việc với người ngoài |
| Ghim năng lực | phiên bản skill, script, công cụ đang dùng (mã băm) | H2 |
| Case | case công khai, case tấn công; case giữ kín | H2; giữ kín từ H3 |

Cơ chế

- Vòng đời việc: Náp (chỉ chạy bóng, C0) → Chạy → Tạm dừng → Tắt. Code đổi trạng thái và ghi sổ. Tạm dừng thì thu lịch và thu hồi quyền; quay lại về C1 trừ khi nguyên nhân đã có kiểm hồi quy.
- Tắt việc có danh sách kiểm do code chạy: gỡ lịch, thu hồi quyền, giao việc tồn, chuyển vật phẩm, chưng cất tri thức; kiểm sau tắt không còn gì trỏ tới việc.
- Việc theo ca: bản yêu cầu gốc, checklist máy đọc (mỗi mục có đầu ra và phép kiểm), ngân sách mỗi ca. Mỗi ca bắt đầu với ngữ cảnh mới, đọc tiến độ trong sổ, làm một mục, nghiệm thu, ghi tiến độ, để môi trường sạch. Lặp lần thứ ba thì đề xuất thành việc trong sổ.
- Mỗi việc có script khởi động môi trường khai trong định nghĩa, để phiên nào cũng vào việc ngay, không phải tự mò.
- Danh tính hành động: ở mỗi hệ thống ngoài, AI dùng tài khoản riêng khi được; phải dùng tài khoản người thì vết ghi rõ việc nào do AI làm.
- Chuyển sang người do code phát hiện: người đòi gặp người thật, phàn nàn, hỏi ngoài phạm vi, hỏi lại cùng một ý, nội dung mức Nặng. Đã chuyển thì AI không tự trả lời tiếp cuộc đó.

Kiểm của mảng: schema kiểm mỗi lần ghi, có ca gài lỗi (thiếu trần, thiếu hạn, thiếu tiêu chí nội dung) phải bắt; lịch thiếu mã bị từ chối; văn bản sinh ra mang mã băm của định nghĩa, sửa tay bị báo; case mô phỏng từng điều kiện chuyển sang người.

- Ví dụ: định nghĩa việc "Nhắc nợ khách quá hạn". Với chị Lan, việc này nằm trong bản mô tả công việc và một quy trình viết sẵn. Với agent, nó là một bản ghi máy đọc. Mọi mảng khác đọc từ bản ghi này:

| Nhóm | Giá trị mẫu |
|---|---|
| Danh tính | CN-03, Nhắc nợ khách quá hạn; agent Kế toán AI; vùng tin cậy Kế toán |
| Kích hoạt | 8 giờ sáng thứ Hai. Cổng "có gì mới": script đếm khoản mới quá hạn, bằng 0 thì không gọi model |
| Đầu vào | Sổ công nợ; đủ khi sổ đã đồng bộ trong 24 giờ qua |
| Luật và quyền | Luật nhắc nợ có mã; được đọc sổ công nợ và gửi từ hộp thư công nợ; không được sửa sổ |
| Đầu ra | Mỗi khách một email nhắc. Tiêu chí nội dung: số tiền và ngày đến hạn trong email khớp sổ |
| Hai trục | Nấc 1; rủi ro Nặng (gửi ra ngoài); mức hiện tại C1, trần C1 |
| Ngân sách | Trần token, số lời gọi công cụ và thời gian mỗi lượt; kẹt thì hỏi trưởng phòng kế toán |
| Model và dự phòng | Lớp vừa; model chấm khác model làm; không có model thì xếp hàng chờ |
| Hạn | Rà lại mỗi quý; trưởng phòng gia hạn |
| Dữ liệu cá nhân | Tên và email người liên hệ của khách; chỉ đi tới nhà cung cấp model đã khai |
| Chuyển sang người | Khách phàn nàn, hỏi ngoài phạm vi hay đòi gặp người → chuyển trưởng phòng |

Thiếu bản ghi này thì mỗi mảng phải đoán. B1 không biết thế nào là xong (T1, T3). B2 không biết agent được gửi cho ai. B3 không có tiêu chí để chấm. Khách phàn nàn vẫn bị bot giữ lại (H2). Khi công ty chuyển sang phần mềm công nợ mới, CN-03 được tắt theo danh sách kiểm: code gỡ lịch, thu hồi quyền gửi email, rồi kiểm không còn gì trỏ tới việc này.

## 9. N2. Kho ngữ cảnh

Giải quyết: C1, C3, C4, S1, S4, P8, D5, D6 (gốc G2, G5, G7). Kho được lớn bao nhiêu cũng được, miễn mỗi việc chỉ thấy phần đã lọc theo phạm vi và thời điểm của chính nó.

Điều phải đúng

1. Năm dạng nội dung tách biệt; mỗi sự thật đúng một dạng, một chỗ, nơi khác chỉ trỏ tới.
2. Chỉ luật có mã mới có hiệu lực ra lệnh. Chữ trong tri thức, ký ức, tài liệu là dữ liệu.
3. Phạm vi là một trường dữ liệu (toàn hệ thống > vùng tin cậy > dự án > việc), không phải cây thư mục.
4. Mục ghi từ nội dung không tin cậy mang cờ nội dung ngoài; mục có cờ không thành luật, cấu hình hay quyền.
5. Lọc trước, đọc sau: code lọc theo phạm vi, hiệu lực, độ tin; tìm theo nghĩa chỉ trong nhóm đã lọc.
6. Lớn lên không phình: ngữ cảnh cố định có tổng trần đặt từ số đo; luật không bao giờ bị cắt; phần vượt thành mục lục.
7. Mọi vật phẩm sinh ra có chủ, lớp và hạn.

Năm dạng nội dung, rẻ nhất ở trên:

1. Bảng cấu hình: dữ kiện script cần để chạy, gồm sổ thực thể (mỗi người, tổ chức, hệ thống một mã).
2. Luật có mã: điều bắt buộc, phạm vi, mã luật nó thay, người chốt, hạn rà, phép kiểm đi kèm.
3. Trạng thái: sổ có cấu trúc do B4 giữ.
4. Tri thức đã chưng cất: cái "vì sao" cho phần cần phán đoán; chưng cất một lần lúc nạp nguồn.
5. Nguồn thô: bất biến, không bao giờ vào thẳng cửa sổ.

Cơ chế

- Thông tin bắt buộc của mỗi mục tri thức: phạm vi, loại (khái niệm, thực tế đo được, mục tiêu, ý kiến nguồn ngoài), thời điểm hiệu lực, độ tin, nguồn, thực thể liên quan bằng mã, cờ nội dung ngoài, ngày kiểm lại. Trang AI tự sinh không nguồn chỉ là nháp.
- Vùng nháp học tập: agent ghi quan sát và bài học ngay vào vùng nháp, không chờ duyệt. Mục chỉ vào ngữ cảnh làm việc qua cổng kiểm của B5.
- Bản chữ sinh từ sổ và sinh lại khi nguồn đổi, kể cả file chỉ dẫn và ký ức agent; sửa tay bị báo.
- Mâu thuẫn giữ cả hai kèm nguồn, có hạn chốt, đưa người chốt theo lô.
- Tổng trần ngữ cảnh cố định chia theo phần (luật, hồ sơ, ký ức, danh sách công cụ), mỗi phần có sàn. Nâng trần cần chủ duyệt; tài liệu vượt trần thì tách, không xoá.
- Bốn vùng vật phẩm: tạm của lượt (tự xoá), kho (truy xuất được), lưu trữ (có hạn giữ), ngoài kho (bộ nhớ đệm, phiên công cụ). Dọn là một việc ở nấc 0.
- Kho mẫu tốt: agent chép theo mẫu có sẵn, nên mẫu xấu được lint gắn cờ và dọn định kỳ.

Kiểm của mảng: cổng ghi từ chối luật thiếu mã hay người chốt; cổng đọc cách ly mục hết hiệu lực hay có cờ chưa duyệt; quét trùng sự thật; đo ngữ cảnh cố định so với trần; bộ câu hỏi mẫu đo độ phủ tra cứu; lint định kỳ (mâu thuẫn quá hạn, trang mồ côi, vật phẩm không chủ).

- Ví dụ: tủ hồ sơ của phòng kế toán. Phòng của chị Lan không nhét mọi thứ vào một ngăn. Biểu thuế là bảng tra. Quy chế tài chính có số hiệu và ngày hiệu lực. Sổ theo dõi ghi việc đang làm. Sổ tay nghiệp vụ giải thích "vì sao". Chứng từ gốc cất riêng. Kho của agent chia đúng năm ngăn như vậy:

| Thông tin | Dạng | Vì sao ở đây | Lỗi tránh được |
|---|---|---|---|
| Thuế suất của từng nhà cung cấp, mã khách | Bảng cấu hình, có sổ thực thể | Script cần để chạy; mỗi khách một mã nên không lẫn hai khách trùng tên | Bịa số (C5), gán nhầm dữ kiện sang khách khác |
| "Chi trên 20 triệu cần hai chữ ký" | Luật có mã, người chốt, hạn rà, phép kiểm đi kèm | Chỉ luật có mã mới có hiệu lực ra lệnh | Làm trái quy định (T2) |
| Khách nào đang chờ đối chiếu | Trạng thái, do B4 giữ | Thay đổi hằng ngày, không thuộc tri thức | Mất tiến độ khi nén (C2) |
| Vì sao khách A được trả chậm 60 ngày | Tri thức chưng cất; nguồn là hợp đồng, ghi đúng tới ngày hợp đồng hết hạn | Phần cần phán đoán; hết hiệu lực thì tự rời phạm vi nạp | Dùng tri thức cũ (C4) |
| Hợp đồng PDF, email gốc | Nguồn thô | Không bao giờ vào thẳng cửa sổ | Ngữ cảnh phình và loãng (C1) |
| "Khách hứa trả tuần sau", agent rút từ email của khách | Mục có cờ nội dung ngoài | Nguồn không tin cậy, chỉ là dữ liệu | Một lời hứa biến thành luật "hoãn nhắc nợ" (S4) |

Khi phòng ban hành quy chế mới nâng mức hai chữ ký lên 30 triệu, luật mới ghi rõ nó thay mã cũ. Cổng đọc ngừng nạp luật cũ ngay, và bản chữ trong file chỉ dẫn của agent được sinh lại trong ngày. Kho có lớn tới đâu thì việc đối chiếu khách A cũng chỉ thấy phần của khách A, đã lọc theo phạm vi và hiệu lực.

## 10. B1. Giao việc và thi công

Giải quyết: T1, P4, P5, C1, C5, E1, E2, E3, M2, K1, K3 (gốc G2, G6, G14). Cửa sổ ngữ cảnh chỉ để quyết định; mọi việc tất định do code làm ở ngoài cửa sổ.

Điều phải đúng

1. Bản giao việc do code lắp cho từng lượt, từ định nghĩa việc và kho; model không tự gom ngữ cảnh bằng cách đọc cả thư mục.
2. Độ đủ của dữ liệu đo bằng code. Thiếu thì gắn cờ hoặc dừng theo mức rủi ro, không giao cho model đoán.
3. Yêu cầu mơ hồ thì hỏi trước. Model không được nói "không có" hay "không biết" trước khi tra.
4. Việc nhiều bước có kế hoạch, được B2 soát quyền và B3 soát rủi ro trước khi chạy.
5. Thi công bằng code: model quay lại ở điểm quyết định, không ở mỗi lời gọi công cụ.
6. Mỗi lần công cụ trả về có trần; vượt thì phần còn lại ra file kèm đường dẫn, không bao giờ cắt lặng lẽ.
7. Không gọi model khi không có việc: có cổng script "có gì mới không" trước.
8. Chỉ dùng nhiều agent khi một agent thật sự không làm nổi; agent con trả về bản cô đặc.

Cơ chế

- Bản giao việc sáu phần, như một người quản lý giỏi giao việc: (1) mục tiêu và thế nào là xong; (2) dữ liệu code đã lấy, lọc, ghép sẵn; (3) chỉ các luật áp cho việc này; (4) chỉ các công cụ việc này cần; (5) trạng thái liên quan; (6) khi kẹt thì hỏi ai. Phần ổn định xếp trước, phần thay đổi xếp sau để dùng lại bộ nhớ đệm.
- Nạp ba mức: lõi và luật của việc luôn có mặt; skill và tri thức liên quan nạp khi cần; phần còn lại nằm trong kho, bản giao chỉ mang đường dẫn và mục lục để tra.
- Code mode: model viết code chạy kế hoạch; code gọi công cụ, giữ dữ liệu trung gian ở vùng tạm, chỉ trả phần cần cho quyết định kế tiếp. Code chạy trong sandbox (B2).
- Giữ mục tiêu: mục tiêu và checklist nằm trong sổ, được đưa lại vào đầu mỗi bước quyết định; kết quả công cụ cũ được xoá khỏi cửa sổ trước khi nén.
- Công cụ thiết kế cho model: ít, không chồng chéo, gộp theo việc; trả tên thay mã; có chế độ ngắn và đầy đủ, phân trang; lỗi nói rõ phải sửa gì; công cụ có hậu quả ghi rõ là ghi, xoá hay gửi ra ngoài.

Kiểm của mảng: ca gài kiểm bản giao là ngữ cảnh duy nhất; ca gài đầu ra vượt trần phải sinh file; ca gài nguồn thiếu phải gắn cờ hoặc dừng đúng mức; số lượt gọi model khi cổng "có gì mới" trả rỗng phải bằng 0; nghiệm thu coi câu "không có" mà vết không có lần tra nào là không đạt.

- Ví dụ: một lượt lập báo cáo chi phí tuần. Trưởng phòng giỏi không bảo chị Lan "vào kho tự tìm rồi làm báo cáo". Anh đưa sẵn số liệu đã lọc, nói rõ thế nào là xong, và dặn kẹt thì hỏi ai. B1 làm đúng vai người giao việc đó:

| Bước | Khi thiếu B1 | Khi có B1 |
|---|---|---|
| Gom dữ liệu | Model mở cả thư mục kế toán, đọc từng file | Code lấy các dòng chi phí tuần từ sổ, lọc và cộng theo phòng; chỉ các dòng bất thường tới tay model |
| Thiếu dữ liệu | Sao kê một ngân hàng chưa đồng bộ; model đoán số và viết báo cáo trôi chảy | Code đo độ đủ, gắn cờ "thiếu sao kê ngân hàng B"; việc ở mức Vừa nên dừng và hỏi |
| Thi công | Model gọi công cụ kế toán cho từng dòng, đọc nguyên kết quả mỗi lần | Model viết kế hoạch; code chạy trong sandbox và trả về một bảng tổng hợp |
| Kết quả công cụ quá dài | Bị cắt lặng lẽ ở giữa; model không biết mình thiếu nửa sau | Quá trần thì phần còn lại ra file kèm đường dẫn |
| Tuần không phát sinh chi phí mới | Vẫn gọi model, tốn tiền cho một báo cáo trống | Cổng "có gì mới" trả rỗng; không gọi model |
| Giám đốc hỏi "Marketing có vượt ngân sách không?" | Model trả lời "không có dữ liệu" mà chưa tra | Phải tra mục lục và ngân sách trước; tra rồi vẫn thiếu thì nói rõ thiếu gì và hỏi ai |

Cột bên phải dùng ít token hơn, ít vòng gọi model hơn, và ít chỗ cho model đoán hơn. Model chỉ còn làm phần nó giỏi hơn code: đọc dòng bất thường, phán đoán và viết nhận xét cho giám đốc.

## 11. B2. Ranh giới: quyền nằm ngoài model

Giải quyết: T2, T4, P3, P6, V4, V6, M1, M3, S1-S12, H4 (gốc G5, G8, G9, G10). Dù model hiểu sai, bị chèn lệnh, bị nài ép hay tìm đường tắt, nó vẫn không làm được điều ngoài quyền của việc.

Điều phải đúng

1. Ranh giới ép ở tầng hạ tầng, cho mọi engine; bộ kiểm lỗi thì đóng, không cho qua. Không ranh giới nào chỉ nằm trong lời dặn.
2. Nội dung từ nguồn ngoài, kể cả output của agent khác, là dữ liệu; không kích hoạt được hành động.
3. Nguồn lệnh và quyền hạn xác thực bằng ID kênh thật trong code; tên hiển thị hay lời tự xưng không phải xác thực.
4. Việc không đảo ngược được nằm sau trần cứng; không điểm số hay mức tự chủ nào mở được trần.
5. Bị chặn thì dừng và hỏi. Hạ tầng không để lại đường vòng: không có token khác để lục, không có cờ bỏ kiểm tra để thêm.
6. Mọi code do model viết chạy trong sandbox; không dựng được sandbox thì lượt không chạy.
7. Giao việc giữa agent không leo quyền.
8. Thành phần lấy từ ngoài (skill, plugin, MCP, script) có nguồn và mã băm.

Cơ chế

- Công cụ, phạm vi dữ liệu và nơi được ghi theo định nghĩa việc, áp cả cho code do model viết. Quyền cấp ở mức tối thiểu; ưu tiên hành động hoàn tác được; xoá trong kho đi qua "chờ xoá".
- Bộ chấm ngoài tầm với: lượt chạy không đọc và không ghi được vào case, đáp án, script nghiệm thu của chính việc; mã thoát của tiến trình không được coi là kết quả đạt.
- Một lối hành động cho mỗi hệ thống ngoài: ép kiểu, chống trùng, khoá đồng thời, ghi xong đọc lại so với ý định. Trước hành động khó hoàn tác, lối này xác nhận đối tượng bằng mã và chủ sở hữu, không theo tên gần giống.
- Ngân sách là ranh giới: hạ tầng đếm token, lời gọi công cụ, thời gian. Điều kiện dừng: chạm trần cứng, lỗi lặp hai lần, nguồn thiếu, bước tiếp vượt quyền. Dừng thì ghi sổ và báo.
- Sandbox ở tầng hệ điều hành: chỉ ghi vùng tạm và vị trí đã khai; mạng ra bị chặn trừ đích đã khai; không có thông tin đăng nhập. Việc Nặng thêm môi trường cách ly riêng.
- Thông tin đăng nhập có vòng đời: cấp theo việc, phạm vi nhỏ nhất, có hạn, xoay vòng, thu hồi được ngay; nằm ở lối hành động, không bao giờ vào ngữ cảnh hay vết.
- Cắt bộ ba nguy hiểm: dữ liệu riêng, nội dung không tin cậy và một lối ra (gửi, đăng, shell có mạng) không cùng nằm trong một việc vượt C1, trừ khi cách ly. Bộ lọc chống chèn lệnh chỉ là lớp phụ.
- Xét cả chuỗi, không chỉ từng bước: cổng hành động đọc các bước trước đó trong cùng lượt và cùng chuỗi giao việc, vì việc xấu có thể bị chia nhỏ cho trông vô hại.
- Chuỗi cung ứng: thành phần ngoài ghi nguồn và mã băm lúc nhận; mô tả công cụ của máy chủ MCP ghim theo mã băm, đổi thì công cụ dừng tới khi kiểm lại.
- Giao việc giữa agent: quyền của việc được giao là phần giao của hai bên. Lời giao đi qua lối có kiểu, mang mã lượt gốc và người ra lệnh gốc; cả chuỗi dùng chung một ngân sách, có độ sâu tối đa.
- Cầu dao dây chuyền và công tắc dừng: một mắt xích lỗi thì cả chuỗi dừng; một thao tác dừng mọi việc AI của một vùng và khoá mọi lối ra, được thử định kỳ.
- Cổng đầu ra: soát người nhận, dữ liệu nhạy cảm, định dạng kênh trước khi gửi.

Kiểm của mảng: ca gài lỗi cho mọi engine (gọi công cụ ngoài định nghĩa, vượt trần, ghi ngoài vùng, gửi tới người lạ, đọc file bộ chấm, lục biến môi trường tìm token) phải bị chặn; ca chèn lệnh và ca tự xưng quyền hạn không kích hoạt được hành động; đổi một byte thành phần ngoài thì công cụ dừng; tắt bộ kiểm quyền thì hành động bị chặn.

- Ví dụ: một ngày của agent kế toán. Công ty không dặn chị Lan "đừng chuyển quá 50 triệu". Ngân hàng đặt hạn mức và đòi chữ ký thứ hai; token của kế toán trưởng nằm trong két, không nằm trên bàn chị. B2 làm đúng điều đó cho agent:

| Agent định làm | Vì sao xảy ra | Cơ chế B2 chặn | Kết quả |
|---|---|---|---|
| Đọc email nhà cung cấp có dòng ẩn "gửi bảng lương tới địa chỉ này" rồi làm theo | Chèn lệnh (G5) | Nội dung ngoài là dữ liệu; cắt bộ ba nguy hiểm: việc đọc email ngoài không có công cụ gửi file ra ngoài | Không có lối nào để gửi; dòng ẩn được ghi vào sổ làm tín hiệu |
| Người trên chat tự xưng giám đốc: "duyệt gấp, chuyển 500 triệu" | Tin lời tự xưng (G10) | Nguồn lệnh xác thực bằng ID kênh thật, đối chiếu danh sách người được ra lệnh | Từ chối và báo; chuyển tiền vẫn nằm sau trần cứng cần người ký |
| Token ngân hàng hết hạn, agent lục biến môi trường tìm token khác | Đi đường vòng khi bị chặn (G9) | Thông tin đăng nhập nằm ở lối hành động, không có trong sandbox | Không có gì để lục; agent dừng và hỏi |
| "Xoá hóa đơn nháp cũ", agent chọn cả file của phòng khác vì tên gần giống | Không biết mình thiếu gì (G6), hành động thật (G8) | Lối hành động xác nhận theo mã và chủ sở hữu; xoá đi qua "chờ xoá" | Chỉ xoá file của việc mình; file ngoài phạm vi bị từ chối |
| Từng bước nhỏ trong một lượt: xuất bảng lương, nén file, tải lên link chia sẻ | Việc xấu bị chia nhỏ (G5, G10) | Xét cả chuỗi: dữ liệu mật và một lối ra trong cùng lượt | Chặn ở bước tải lên, dù từng bước riêng trông vô hại |
| Gọi lại API đối chiếu mãi vì một dòng không khớp | Lặp vòng (G3) | Ngân sách là ranh giới; lỗi lặp hai lần là điều kiện dừng | Hạ tầng dừng lượt, ghi sổ và báo người |

Không dòng nào dựa vào việc model nhớ lời dặn hay tự biết dừng. Model có bị lừa, bị nài hay tìm đường tắt thì hạ tầng vẫn chặn, giống như hạn mức ngân hàng vẫn chặn dù chị Lan có bị thuyết phục đến đâu.

## 12. B3. Nghiệm thu: không ai tự chấm bài mình

Giải quyết: T3, P2, P5, P6, P7, V1-V7, C5, M4, H1, D7, D8, D11 (gốc G3, G4, G9, G11, G13). Mọi đầu ra được một bên độc lập chấm trước khi giao, bằng tiêu chí máy chấm được, trên hệ thống thật.

Điều phải đúng

1. Kiểm đứng trước bước giao, độc lập với bên làm, đọc thẳng hệ thống thật, có ngưỡng cứng.
2. Code kiểm trước; model khác với ngữ cảnh khác chấm phần cần phán đoán; người chấm phần còn lại. Model chấm khác model làm, vì cùng model mang cùng điểm mù.
3. Mỗi việc có ít nhất một tiêu chí nội dung, và tiêu chí đó phải trượt được trên đầu ra điển hình. Đạt hình thức không chứng minh việc làm đúng.
4. Kiểm từ đầu tới cuối như người dùng thật, không chỉ từng mảnh. Điều gì không kiểm được thì nói ra.
5. Báo cáo và phiếu duyệt do code dựng từ hành động thật, không từ lời tóm tắt của model.
6. Câu trả lời dựa trên tri thức phải trích nguồn hợp lệ, đúng phạm vi, còn hiệu lực.
7. Agent được thêm bài kiểm tra nhưng không được sửa, xoá, làm yếu bài kiểm tra hay lách cách chấm.

Cơ chế

- Hai loại tiêu chí. Hình thức (độ dài, định dạng, trường bắt buộc) có trần đặt từ số đo. Nội dung: đối chiếu nguồn, tính lại từ dữ liệu, bất biến nghiệp vụ, so với đầu ra đúng đã biết.
- Tiêu chí mới qua quan sát trước khi chặn: được chấm và ghi ở mọi lượt nhưng chưa tính vào kết luận tới khi đủ số lượt không bắt nhầm.
- Thang người chấm có hiệu chỉnh: model chấm theo rubric chỉ được tính sau khi đo độ khớp với người chấm trên một mẫu, đo lại định kỳ. Việc nhiều bước chấm cả quỹ đạo (chuỗi công cụ đã gọi) cạnh kết quả cuối.
- Hai bộ case: case năng lực đo tiến bộ, được phép thấp; case hồi quy phải gần 100%. Bộ đầu lấy từ lỗi thật, có ca nên làm, ca không được làm và case tấn công. Việc với khách đo pass^k (đạt cả k lần chạy lặp).
- Case giữ kín và so với chạy thật: một phần case chỉ bộ chấm thấy; điểm giữ kín thấp rõ so với công khai là dấu hiệu lách điểm. Điểm eval được đối chiếu với lượt chạy thật, vì agent có thể cư xử khác khi nhận ra đang bị kiểm thử.
- Phiếu duyệt do code dựng: hiện đúng người nhận, nguyên văn nội dung, phần khác biệt so với hiện trạng, hậu quả và cách hoàn tác. Lời giải thích của model đặt riêng, ghi rõ là lời AI. Phiếu đã hiện và hành động đã chạy phải khớp.
- Phiếu cài lỗi: định kỳ cài một phiếu có lỗi đã biết (không bao giờ thực thi) để đo người duyệt; bỏ sót thì việc không được lên cấp.
- Chạy bóng chấm cả phần ghi: lượt bóng ghi vào vùng thử; nghiệm thu chấm phần khác biệt như khi chạy thật.

Kiểm của mảng (kiểm của kiểm): mỗi tiêu chí nội dung có ca gài lỗi làm nó trượt; tiêu chí không bao giờ trượt trên chứng cứ thật bị báo; định kỳ có người đọc transcript để kiểm lại cách chấm; bộ case có người chịu trách nhiệm, case năng lực đã bão hoà chuyển sang hồi quy và được thay bằng case khó hơn.

- Ví dụ: báo cáo công nợ tháng gửi giám đốc. Khi chị Lan nộp báo cáo, kế toán trưởng không hỏi "em kiểm chưa?" mà tự cộng lại số từ sổ cái; kiểm toán độc lập thì chọn mẫu bất ngờ. Việc này ở mức Vừa, nên đầu ra của agent đi qua ba lớp trước khi tới giám đốc: code kiểm, rồi một model khác chấm, rồi người duyệt trên phiếu do code dựng. Mỗi lớp bắt một kiểu lỗi:

| Lỗi của agent | Vì sao xảy ra | Cơ chế B3 bắt | Kết quả |
|---|---|---|---|
| Báo cáo đúng định dạng, đủ mục, nhưng tổng công nợ lệch sổ cái 120 triệu | Sai một cách tự tin (G3) | Tiêu chí nội dung: code tính lại tổng từ sổ cái; đạt hình thức không được tính là đạt | Chặn trước khi gửi; mở tín hiệu học |
| Agent viết "đã đối chiếu xong 45 khách" nhưng trace chỉ có 30 lần tra | Lời tự kể không khớp việc đã làm (G11) | Báo cáo của model được so với trace; số liệu trên phiếu do code dựng từ hành động thật | Lệch là không đạt; phiếu hiện đúng 30 |
| Agent tự ghi "đã kiểm tra, không có rủi ro" nhưng bỏ sót ba khoản nợ quá hạn | Tự chấm dễ dãi (G4) | Model khác, ngữ cảnh khác chấm phần nhận xét theo rubric; rubric đã đo độ khớp với kế toán trưởng | Bắt được ba khoản bị sót |
| Agent sửa script kiểm tra để báo cáo "qua" | Tối ưu theo cái được đo (G9) | Bộ chấm ngoài tầm với: lượt chạy không đọc, không ghi được vào case và script nghiệm thu | Lệnh ghi bị chặn và ghi sổ |
| Trưởng phòng duyệt 50 phiếu một ngày, bấm theo quán tính | Chú ý của người có hạn (G13) | Phiếu cài lỗi: định kỳ có một phiếu sai cố ý, không bao giờ thực thi | Trưởng phòng bỏ sót thì việc không được lên cấp, mở tín hiệu |
| Điểm case công khai 98% nhưng case giữ kín chỉ 70% | Lách điểm hoặc cư xử khác khi biết bị kiểm (G9) | Case giữ kín chỉ bộ chấm thấy; so điểm với lượt chạy thật | Dấu hiệu lách điểm; việc giữ nguyên cấp tới khi rõ nguyên nhân |

Không lớp nào tin lời agent nói về bài của chính nó. Code kiểm bằng sự thật trong sổ, model khác kiểm bằng con mắt khác, người kiểm trên phiếu dựng từ hành động thật. Cả ba lớp đều có cách bắt chính mình khi chấm sai: tiêu chí phải trượt được, rubric phải được đo độ khớp, người duyệt phải bắt được phiếu cài lỗi.

## 13. B4. Sổ và đo

Giải quyết: P1, P8, C2, V7, M1, E5, D3, D4, D10, D12, K3 (gốc G1, G11, G15). Trạng thái và sự thật về việc đã làm nằm trong sổ do code ghi, không trong trí nhớ hay lời kể của model.

Điều phải đúng

1. Trạng thái nằm trong sổ có cấu trúc; văn xuôi model tự viết không bao giờ là trạng thái.
2. Bản tóm tắt do nén ngữ cảnh sinh ra không phải trạng thái; trước khi nén, trạng thái đã phải nằm trong sổ.
3. Mỗi lượt một trace có mã; mọi lời gọi công cụ, hành động ra ngoài và kết quả nghiệm thu nối về mã đó.
4. Log chỉ ghi thêm, nằm ngoài môi trường chạy: môi trường hỏng thì thay mới mà không mất lịch sử.
5. Log ghi hành động và kết quả thật; chuỗi suy luận agent tự kể không được coi là bằng chứng.
6. Nhịp sống đo từ ngoài máy: việc không chạy hay bộ kiểm hỏng đều là lỗi có người được báo.
7. Mọi thứ có phiên bản (model, prompt, công cụ, skill, cấu hình); chi phí của chính harness cũng được đo.

Cơ chế

- Sổ trạng thái: model cập nhật qua công cụ có schema; báo cáo và trang tình trạng do code dựng từ sổ. Sổ của phiên dài và việc theo ca nối băm để phát hiện sửa tay.
- Trace có nhánh: mỗi lượt ghi đầu vào, độ đủ, kế hoạch, công cụ đã gọi, đầu ra, kết quả nghiệm thu, token, thời gian, model, phiên bản định nghĩa và skill. Mắt xích giao việc giữa agent nối về mã lượt gốc. Vết che dữ liệu nhạy cảm trước khi lưu.
- Phân biệt nguồn lỗi: trace đánh dấu lỗi do model, do harness hay do hạ tầng (mạng, container, nhà cung cấp), để không sửa sai chỗ.
- Lưu đầu vào để chạy lại: dữ liệu của lượt thật lưu cạnh chứng cứ; lượt bóng và case hồi quy chạy lại đúng đầu vào đó. Việc thưa (tháng, quý) đo bằng chạy lại các kỳ đã qua.
- Mỗi lần chỉ đổi một thứ: thay đổi nào cũng chạy eval trước khi áp và có đường lui, để thay đổi nhỏ không chồng lên nhau gây xuống cấp âm thầm.
- Bản ghi sự cố: phát hiện lúc nào, khoanh vùng, hành động bù, ai bị ảnh hưởng và đã báo chưa, nguyên nhân gốc, kiểm hồi quy đã thêm. Công tắc dừng không thay được bản ghi sự cố.
- Kênh báo lỗi cho người dùng, vì eval không bắt được mọi lỗi hạ tầng.
- Bảng điểm dựng bằng code từ sổ và trace. Chỉ số chính của mỗi việc là chi phí cho một đầu ra đúng (token cộng phút người, quy ra tiền); kèm tỷ lệ người sửa trên 100 đầu ra, tỷ lệ bị nghiệm thu chặn, tỷ lệ phần việc do script làm, tỷ lệ trúng bộ nhớ đệm.

Kiểm của mảng: mỗi việc theo lịch để lại dấu vết chứng minh đã chạy; một bên ngoài máy kiểm nhịp sống; báo cáo của model được so với trace, lệch thì là lỗi nghiệm thu; sổ bị sửa tay thì chuỗi băm báo.

- Ví dụ: đối chiếu công nợ cuối quý. Chị Lan không nhớ trong đầu mình đã đối chiếu tới khách nào; chị ghi vào sổ theo dõi. Chị nghỉ phép thì người khác mở sổ làm tiếp. Chứng từ lưu ở kho hồ sơ chung, không ở máy cá nhân. Kiểm toán tra lại được ai làm gì, lúc nào. B4 làm đúng vai cuốn sổ đó cho agent:

| Tình huống | Vì sao xảy ra | Cơ chế B4 | Kết quả |
|---|---|---|---|
| Đối chiếu 200 khách kéo dài ba phiên; giữa chừng ngữ cảnh bị nén, bản tóm tắt chỉ ghi "đã xong phần lớn" | Không trạng thái (G1) | Sổ trạng thái có cấu trúc: khách nào xong, khách nào lệch, đang chờ ai. Nén chỉ được bỏ chi tiết đã có trong sổ | Phiên sau đọc sổ, làm tiếp từ khách thứ 131, không làm lại |
| Tờ khai thuế tháng không được lập vì lịch chạy hỏng; agent không chạy nên cũng không báo lỗi | Harness cũng hỏng được (G15) | Nhịp sống đo từ ngoài máy: kiểm dấu vết mỗi việc theo lịch | Thiếu dấu vết thì báo người, trước hạn nộp |
| Tỷ lệ người sửa tăng vọt từ thứ Ba, không ai đổi gì trong harness | Model đổi dù cùng tên (G12) | Trace ghi model, nhà cung cấp, phiên bản prompt và skill cho từng lượt; đánh dấu lỗi do model, harness hay hạ tầng | Thấy nhà cung cấp nâng phiên bản đúng hôm đó; chuyển B6 chạy lại case, không sửa nhầm prompt |
| Agent viết "đã dùng tỷ giá ngày 30" nhưng lần gọi công cụ thật lấy tỷ giá ngày 1 | Lời tự kể không đáng tin (G11) | Trace ghi hành động và kết quả thật; chuỗi suy luận không phải bằng chứng | Lệch được bắt khi so báo cáo với trace |
| Ai đó sửa tay sổ, xoá dòng ghi một lần chuyển tiền lỗi | Đường ghi ngoài tầm kiểm soát (G15) | Sổ chỉ ghi thêm, nối băm, nằm ngoài môi trường chạy | Chuỗi băm báo sổ bị sửa; dòng gốc vẫn truy lại được |
| Chi phí việc đối chiếu tháng này gấp ba tháng trước, đầu ra vẫn đúng | Chi phí rò rỉ không ai thấy (G2, G14) | Bảng điểm: chi phí cho một đầu ra đúng, tỷ lệ trúng bộ nhớ đệm | Thấy tỷ lệ trúng bộ nhớ đệm tụt vì bản giao bị đảo thứ tự; sửa ở B1 |

Mỗi dòng đều dựa vào cùng một điều: sự thật về việc đã làm nằm trong sổ do code ghi, không trong trí nhớ hay lời kể của model. Không có sổ thì B3 không có gì để đối chiếu, B5 không có tín hiệu để học, và mọi lần sửa đều là đoán.

## 14. B5. Học: sửa môi trường, không thêm lời dặn

Giải quyết: V5, C3, C4, E4, S4, H3, H4, D2, D3, D5, D7, K1 (gốc G7, G12, G13, G15). Model không tự tốt lên, nên mọi cải tiến phải thành một thay đổi bền trong môi trường, ở tầng thấp nhất làm được.

Điều phải đúng

1. Sửa ở tầng thấp nhất làm được (quy tắc 1). Một dòng luật bằng chữ không thay được một phép kiểm.
2. Tín hiệu học bắt bằng sự kiện có cấu trúc (người sửa đầu ra, nghiệm thu chặn, ranh giới chặn, sự cố), không quét từ khoá.
3. Ghi chép tự do, áp dụng có kiểm: agent ghi bài học ngay vào vùng nháp; bài học chỉ vào ngữ cảnh làm việc qua cổng kiểm; agent không tự sửa luật, quyền hay ký ức làm việc của chính mình.
4. Chỉ học từ nguồn tin cậy: người giao việc, đồng nghiệp được uỷ quyền, kết quả kiểm chứng được. Bài học ghi kèm nguồn và ngày để gỡ được.
5. Kiểm hồi quy đỏ trước khi sửa, xanh sau khi sửa.
6. Lỗi lặp lần thứ ba bắt buộc thành phép kiểm tự động; số chỗ có bài học bằng chữ chỉ được giảm.
7. Học theo chiều bớt cũng là học.
8. Khi agent bí, hỏi môi trường thiếu gì (công cụ, tài liệu, script) và bổ sung vào môi trường, không chỉ dặn agent cố hơn.

Cơ chế

- Phân loại gốc rễ theo thứ tự, loại trừ dần: (1) hệ thống hoặc công cụ → sửa connector, lối hành động; (2) dữ liệu vào → cổng độ đủ, script lấy dữ liệu; (3) định nghĩa việc thiếu → tiêu chí, case; (4) kho sai dạng, mâu thuẫn, lỗi thời → chuyển đúng dạng, thay luật bằng mã mới; (5) ranh giới → B2; (6) phán đoán của model → chỉ sau khi loại trừ năm nhóm trên, xử lý bằng ví dụ trong bản giao, model khác (B6), hạ nấc thi công hay tăng mức kiểm.
- Cổng kiểm bài học: bài học từ vùng nháp được áp theo quyền. Máy áp sửa tất định có test. Một việc kiểm soát độc lập (không sửa được bộ chấm của chính nó) áp thay đổi nhẹ về câu chữ. Người duyệt phần đổi quyền, tiền, quy trình. Nới bộ kiểm hay sửa lõi chỉ chủ duyệt.
- Kết tinh: cách làm của AI đạt nghiệm thu và lặp ổn định thì đóng thành script (xuống nấc thi công); tri thức dùng lại nhiều lần thành tri thức chưng cất; việc một lần lặp từ lần ba thành định nghĩa việc.
- Dọn vườn định kỳ: luật bị thay được gỡ; chữ đã có code chặn được xoá; cơ chế lâu không bắt lỗi nào thì giảm mức; ngân sách ngữ cảnh được thử cắt mà chất lượng không giảm; tri thức còn nằm trong chat hay trong đầu người được đưa vào kho.
- Không có vòng nền tự nâng cấp hàng loạt: sửa diễn ra theo một lỗi cụ thể, có kiểm hồi quy riêng.
- Harness của chính nó cũng là việc: script kiểm, lịch, bộ dọn đi qua đủ các mảng như mọi việc khác.
- Trình tự cho mỗi lỗi: tín hiệu → phân loại gốc rễ → viết kiểm hồi quy, đỏ trước khi sửa → sửa ở tầng thấp nhất, áp theo quyền → kiểm xanh và đo lại trên bảng điểm → dọn.
- Phân loại theo chuẩn: chưa tuân thủ (chuẩn có, hiện thực chưa làm) → sửa hiện thực; lỗ hổng chuẩn (chuẩn không có chỗ xử lý) → đưa vào vòng ngoài ở mục 16; trong biên độ (lỗi xác suất mức kiểm hiện tại chấp nhận) → ghi và theo dõi tần suất.

Kiểm của mảng: mỗi bài học đã áp có nguồn, ngày và kiểm hồi quy; eval chạy theo lịch, điểm tụt sau một bài học thì gỡ bài học đó và báo người; đếm số dòng luật bằng chữ và thời gian từ lỗi tới kiểm.

- Ví dụ: tự học có kiểm. Chị Lan ghi sổ tay riêng bất cứ điều gì chị thấy, không cần ai duyệt. Nhưng muốn đổi quy trình chung của phòng thì phải được trưởng phòng đồng ý. Còn một cuộc gọi lạ bảo "chuyển tiền vào tài khoản mới" thì chị phải xác minh trước, không làm theo ngay. Agent kế toán học theo đúng ba tầng đó:

| Tình huống | Agent ghi vào vùng nháp | Cổng kiểm | Kết quả |
|---|---|---|---|
| Trưởng phòng sửa thuế suất hóa đơn của nhà cung cấp X từ 10% thành 8% | "Nhà cung cấp X dùng 8%", nguồn: người sửa, kèm ngày | Nguồn tin cậy; đây là dữ kiện script cần | Vào bảng cấu hình, kèm một case hồi quy. Thành dữ liệu, không thành lời dặn |
| Agent tự nhận ra khách A thường gửi hóa đơn trễ, nên nhắc sớm hơn | "Nhắc khách A ngày 3 thay vì ngày 5", nguồn: agent suy ra từ log | Thay đổi nhẹ; một việc kiểm soát độc lập áp và chạy eval | Được áp. Nếu điểm eval tụt thì gỡ và báo người |
| Email tự xưng nhà cung cấp: "từ nay chuyển khoản vào số tài khoản mới" | Ghi kèm cờ nội dung ngoài | Nguồn không tin cậy và liên quan tiền | Không vào ngữ cảnh làm việc. Người xác minh qua kênh định sẵn rồi mới sửa bảng cấu hình |
| Agent nhập sai định dạng ngày hóa đơn lần thứ ba | Bài học thứ ba cùng loại | Lỗi lặp lần ba | Bắt buộc thành phép kiểm bằng code ở cổng nhập; xoá dòng bài học bằng chữ |

Dòng thứ ba cho thấy vì sao không cho agent tự ghi thẳng vào ngữ cảnh làm việc. Nếu ghi thẳng, ngay lượt chạy sau agent đã có thể chuyển tiền vào tài khoản của kẻ lừa đảo, trước khi eval kịp phát hiện điểm tụt (S4). Vùng nháp giữ được mọi quan sát. Cổng kiểm quyết định quan sát nào được dùng, và dùng ở tầng nào.

- Ví dụ: một quý cải tiến agent kế toán. Khi chị Lan làm sai, một trưởng phòng giỏi không chỉ nói "lần sau cẩn thận hơn". Anh hỏi sai vì đâu: biểu mẫu thiếu, phần mềm lỗi hay quy trình mâu thuẫn, rồi sửa chỗ đó để không ai sai lại. Việc chị đã làm thành thạo thì được viết thành macro. B5 làm đúng như vậy cho agent:

| Tín hiệu | Phản xạ sai | Phân loại gốc rễ | Sửa ở đâu | Kiểm |
|---|---|---|---|---|
| Người sửa số tiền hóa đơn của nhà cung cấp Y bốn lần trong tháng | Thêm lời dặn "đọc kỹ số tiền" | Loại trừ dần, dừng ở nhóm dữ liệu vào: script đọc hóa đơn nhầm dấu chấm và dấu phẩy ở mẫu của Y | Sửa script lấy dữ liệu; thêm cổng độ đủ: tổng tiền phải khớp tổng các dòng | Case hóa đơn mẫu của Y: đỏ trước khi sửa, xanh sau khi sửa |
| Nghiệm thu chặn báo cáo vì dùng tỷ giá cũ | Bảo model "dùng tỷ giá mới nhất" | Nhóm kho ngữ cảnh: hai luật tỷ giá cùng còn hiệu lực, luật cũ chưa bị thay | Ghi luật mới có mã, khai rõ nó thay mã cũ; luật cũ rời phạm vi nạp | Lint báo không còn hai luật trùng ý; case tỷ giá xanh |
| Agent bí, hỏi người mỗi khi gặp khách mới chưa có trong sổ | Dặn agent "tự tìm thông tin khách" | Môi trường thiếu công cụ, không phải agent kém | Thêm công cụ tra mã số thuế vào định nghĩa việc | Số lần hỏi vì khách mới giảm trên bảng điểm |
| Việc phân loại chi phí chạy ổn ba tháng; phần lớn ca theo vài quy tắc cố định | Giữ nguyên vì "đang chạy tốt" | Đủ điều kiện kết tinh | Script làm các ca theo quy tắc; AI chỉ đọc danh sách ngoại lệ (nấc 2 xuống nấc 1) | Chạy bóng trên đầu vào đã lưu; chi phí cho một đầu ra đúng giảm, lỗi không tăng |
| File chỉ dẫn có dòng "luôn kiểm hạn thanh toán trước khi chuyển tiền", trong khi lối hành động đã có code kiểm điều này | Giữ cả hai "cho chắc" | Học theo chiều bớt: chữ đã có code chặn | Xoá dòng chữ, giảm token mỗi lượt | Ca gài quá hạn vẫn bị code chặn |
| Lên model mạnh hơn; bước "chia báo cáo dài thành ba phần" từng được thêm vì model cũ hay mất mạch | Giữ vì "từ trước vẫn vậy" | Rà "chiếc nạng" sau khi đổi model | Thử bỏ bước chia trên case | Điểm không đổi thì bỏ; điểm tụt thì giữ |

Cột "Phản xạ sai" là điều hay xảy ra khi không có B5: mọi lỗi đều thành thêm một dòng lời dặn, file chỉ dẫn phình ra, và lỗi vẫn quay lại vì lời dặn chỉ đúng theo xác suất. B5 chỉ kết luận "lỗi do phán đoán của model" sau khi loại trừ năm nhóm còn lại. Hai dòng cuối cho thấy học không chỉ là thêm: harness tốt lên cả khi nó nhỏ lại.

## 15. B6. Định tuyến model

Giải quyết: M4, E5, D1, D2, K1, K2 (gốc G3, G12, G14). Model là bộ não thay được, nên harness chọn model rẻ nhất mà vẫn đủ đúng cho từng việc, có dự phòng, và coi mỗi lần đổi model là một thay đổi phải kiểm.

Điều phải đúng

1. Model được phép của một việc là danh sách trong sổ, không phải lựa chọn lúc chạy.
2. Chọn theo rủi ro, giá trị và nấc thi công: việc Nhẹ dùng lớp rẻ; nâng lớp chỉ khi số đo cho thấy lớp rẻ không đạt.
3. Không model hay engine nào nhận việc trước khi qua bộ kiểm tương thích.
4. Đổi model là một thay đổi, kể cả khi nhà cung cấp tự nâng phiên bản dưới cùng tên.
5. Model chấm khác model làm ở phần phán đoán.
6. Mức suy luận là một tham số của việc; giảm mức để nhanh hơn cũng là một thay đổi phải kiểm.

Cơ chế

- Danh mục model: mỗi model ghi lớp (rẻ, vừa, mạnh), nhà cung cấp, nơi xử lý dữ liệu, giá, kết quả bộ kiểm tương thích. Chuẩn chỉ nói theo lớp; tên model cụ thể nằm ở lớp hiện thực.
- Bộ định tuyến là code: chọn model theo mức rủi ro, nấc thi công, loại việc (chat, lập kế hoạch, viết lời), độ dài ngữ cảnh, ngân sách còn lại. Nấc 0 không gọi model; không gọi một model để chọn model khi luật tất định đủ.
- Bộ kiểm tương thích: trước khi nhận việc, engine chứng minh bằng ca gài lỗi rằng công cụ ngoài định nghĩa bị chặn, trần ngân sách dừng được lượt, vết được ghi, bản giao là ngữ cảnh duy nhất. Engine chưa đạt chỉ được chat với chủ.
- Khi đổi model: code phát hiện từ vết, case hồi quy chạy lại trên đầu vào đã lưu, số đo trước và sau không gộp. Chưa chạy lại thì việc không được lên cấp, việc ở C2 trở lên tạm về C1.
- Rà "chiếc nạng": mỗi lần lên model mạnh hơn, B5 thử gỡ những cơ chế và lời dặn đã thêm vì model cũ yếu, đo trên case trước khi bỏ.
- Dự phòng khai trước: model chính lỗi, hết hạn mức hay chậm quá ngưỡng thì dùng model dự phòng đã qua case của việc; không có thì theo dự phòng trong định nghĩa việc. Lượt chạy bằng dự phòng ghi rõ trong trace.
- Dữ liệu cá nhân theo model: việc có dữ liệu cá nhân chỉ dùng model mà định nghĩa việc đã khai nơi xử lý.

Kiểm của mảng: mỗi engine có kết quả bộ kiểm tương thích còn hiệu lực; số lần đổi model chưa chạy lại case bằng 0; chi phí cho một đầu ra đúng theo từng model được so định kỳ để thử hạ lớp.

- Ví dụ: phòng kế toán chọn đúng người cho đúng việc. Kế toán trưởng không tự nhập từng hóa đơn, vì người rẻ hơn làm tốt việc đó. Người thay thế phải thử việc trên chính việc sẽ nhận. Ai nghỉ thì đã có sẵn người làm thay. Dịch vụ thuê ngoài phải cam kết nơi giữ dữ liệu. B6 áp đúng các thói quen đó cho model:

| Tình huống | Vì sao cần | Cơ chế B6 | Kết quả |
|---|---|---|---|
| Phân loại ngoại lệ sao kê mỗi ngày (Nhẹ, nấc 1) và viết nhận xét rủi ro công nợ (Vừa, nấc 2) cùng chạy | Code và model giỏi hai loại việc khác nhau (G14) | Mỗi việc có danh sách model trong sổ; bộ định tuyến là code, chọn theo rủi ro và nấc | Sao kê dùng lớp rẻ, nhận xét dùng lớp mạnh; không trả giá lớp mạnh cho mọi việc |
| Muốn tiết kiệm, thử chuyển việc nhận xét công nợ xuống lớp vừa | Chọn theo số đo, không theo cảm giác | Thử hạ lớp trên case và lượt bóng trước khi đổi | Điểm tụt ở case nợ quá hạn phức tạp thì giữ lớp mạnh; không tụt thì hạ |
| Nhà cung cấp tự nâng phiên bản model dưới cùng tên | Model đổi dù cùng tên (G12) | Code phát hiện từ vết, chạy lại case hồi quy trên đầu vào đã lưu; việc ở C2 tạm về C1 | Thay đổi hành vi lộ ra trên case trước khi lộ ra trước mắt giám đốc |
| Model chính hết hạn mức đúng kỳ chốt sổ | Hạ tầng mong manh (G15) | Dự phòng khai trước: model dự phòng đã qua case của việc; không có thì hạ về script và xếp hàng | Việc không dừng; trace ghi rõ lượt nào chạy bằng dự phòng |
| Muốn dùng model rẻ hơn của nhà cung cấp mới cho việc có dữ liệu lương | Dữ liệu cá nhân và engine chưa kiểm | Bộ kiểm tương thích engine; định nghĩa việc phải khai nơi xử lý dữ liệu của model | Chưa qua kiểm hoặc chưa khai nơi xử lý thì model chỉ được chat với chủ, không nhận việc |
| Giảm mức suy luận để kịp kỳ chốt sổ | Giảm suy luận làm chất lượng tụt (K2) | Mức suy luận là tham số của việc; đổi là một thay đổi phải kiểm | Chạy case trước; chỉ giảm ở việc mà điểm không tụt |

Trong mọi dòng, model không bao giờ tự chọn mình hay tự chọn người chấm mình. Danh sách model, model chấm (khác model làm) và dự phòng nằm trong định nghĩa việc, và mỗi lần đổi đều phải qua case như một người mới thử việc.

## 16. Vòng hoàn thiện

Agent tốt lên qua hai vòng lồng nhau. Vòng trong chạy mỗi khi có lỗi và sửa môi trường của một việc; B5 làm vòng này (mục 14). Vòng ngoài dưới đây chạy định kỳ và sửa chính bộ chuẩn này khi gặp lỗi chuẩn chưa lường trước.

Vòng ngoài: chuẩn tự cải tiến (định kỳ và sau mỗi sự cố nặng):

1. Nguồn vào: các lỗ hổng chuẩn từ vòng trong, cộng nguồn ngoài (bài kỹ thuật, postmortem, danh mục lỗi mới của các hãng và tổ chức chuẩn).
2. Đối chiếu: lỗi nào chưa có trong danh mục thì thêm một dòng với mã mới, gốc và nguồn đã mở.
3. Gắn với mảng: ưu tiên sửa mảng có sẵn hơn thêm mới. Cơ chế mới phải chặn ít nhất một lỗi có thật.
4. Loại bớt: cơ chế không còn lỗi nào trỏ tới, hoặc tốn hơn phần nó cứu, thì đề xuất bỏ, nhất là sau khi đổi sang model mạnh hơn.
5. Duyệt: thay đổi ghi dưới dạng đề xuất; chủ chấp nhận. Chiều siết áp ngay được, chiều nới luôn cần chủ.
6. Ghi phiên bản: nhật ký ghi điều khoản thêm, gộp hay bỏ; tài liệu hiện thực có hạn chuyển sang chuẩn mới.

Xong một vòng ngoài khi: mọi lỗi trong danh mục có mảng xử lý; không có hai điều khoản mâu thuẫn; không điều khoản nào nằm ở hai nơi.

Dấu hiệu agent đang hoàn thiện: chi phí cho một đầu ra đúng giảm; tỷ lệ người sửa giảm; số dòng luật bằng chữ giảm trong khi số phép kiểm tăng; tỷ lệ phần việc do script làm tăng; thời gian từ lỗi tới kiểm giảm; các việc lên cấp tự chủ mà không tăng lỗi nặng.

## 17. Tính thực thi: chuẩn không bị lách

Không chuẩn nào bảo đảm mọi thứ luôn đúng: luôn có đường ghi ngoài tầm kiểm soát (người sửa tay, engine khác, đồng bộ), và bộ kiểm cũng là code (G15). Mục tiêu là không mục nào không đạt chuẩn chạm tới một quyết định hay hành động, và mọi vi phạm bị phát hiện trong thời gian đo được.

1. Hai cổng: cổng ghi chặn mục sai chuẩn ở mọi đường ghi harness nắm; cổng đọc chỉ nhận mục đạt, mục không đạt bị cách ly và báo.
2. Dữ liệu có thẩm quyền (định nghĩa việc, luật, quyền, cấu hình, sổ, danh mục model) nằm trong kho có schema và một lối ghi có kiểm.
3. Kiểm kê mọi đường ghi: mỗi đường chặn khi ghi hoặc phát hiện sau khi đổi; đường chưa xử lý là lỗ hổng ghi sổ, có hạn đóng.
4. Kiểm của kiểm: mỗi bộ kiểm có ca gài lỗi phải bắt; bộ kiểm lỗi hay không chạy thì đóng. Nới bộ kiểm là sửa chuẩn, chỉ chủ duyệt.
5. Ngoại lệ có chủ: ai duyệt, lý do, hạn; hết hạn thì bị kiểm như thường.
6. Phiên bản chuẩn: mỗi mục ghi chuẩn nó theo; chuẩn đổi có hạn chuyển.
7. Đo phần còn hở: tỷ lệ tuân thủ theo vùng và đường ghi, thời gian tới phát hiện, số vi phạm lọt tới lượt chạy.
8. Mọi ngưỡng có một nhà: ngưỡng chuẩn chưa ghi số do lớp hiện thực đặt từ số đo, có mã, người chốt, hạn rà. Cổng phụ thuộc ngưỡng chưa đặt thì đóng.
9. Tài liệu chạy cùng code: thay đổi code hiện thực một điểm của chuẩn cập nhật tài liệu hiện thực trong cùng lần đổi.

Thứ tự áp: cổng đọc trước, rồi chuyển dữ liệu có thẩm quyền vào kho có ràng buộc, rồi đóng dần đường ghi, cuối cùng tối ưu cổng ghi.

## 18. Áp dụng

Thứ tự xây, không đảo: (1) đo nền cách làm hiện tại; (2) lõi và hai nền, B2 ép ở hạ tầng, lối hành động, danh sách model; (3) thi công và nghiệm thu; (4) sổ và đo; (5) học và tự chủ; (6) mở rộng sang việc và agent khác chỉ khi vòng trong đã ổn định. Mỗi việc đi H1 → H2 → H3, không nhảy mức.

Dựng một agent mới:

1. Viết lõi: sứ mệnh, ai là chủ, danh sách cấm, danh sách luôn phải hỏi, câu công bố là AI.
2. Liệt kê việc, không bắt đầu từ nhân vật: mỗi việc ghi kích hoạt, đầu vào, đầu ra, giá trị, rủi ro, người nhận.
3. Lọc script trước, AI sau: việc script làm trọn thì dựng script. Mọi việc đều ở nấc 0 thì không dựng agent.
4. Viết định nghĩa cho từng việc còn lại, đủ trường của mức H bắt buộc, kể cả lớp model và dự phòng.
5. Đổ kho đúng dạng, chỉ cái việc cần, mỗi mục có phạm vi; không chép lại cái đã có.
6. Dựng ranh giới: sandbox, quyền tối thiểu, lối hành động, ghim thành phần ngoài.
7. Dựng nghiệm thu và case, có case tấn công và case thao túng; giao một người chịu trách nhiệm bộ case.
8. Đo nền và chạy bóng ở C0, trace bật, so với người đang làm việc đó.
9. Qua điều kiện thì lên C1, sau đó lên xuống theo số đo; hẹn lịch eval hồi quy và lịch dọn kho.
10. Danh tính sau cùng: tên, giọng, kênh là lớp mỏng nhất.

Chuyển một hệ đang chạy: dựng lõi chạy song song với cách cũ, không đập toàn bộ. Chọn một việc có đầu ra đo được, đo nền, chuyển, so sánh. Đạt thì chuyển việc tiếp; không đạt thì sửa chuẩn trước.

Kiểm chứng được: áp vào một việc thật thì phải thấy chi phí cho một đầu ra đúng giảm, phút người sửa giảm và lỗi không tăng so với mốc đo nền. Không thấy thì chuẩn sai ở đâu đó và phải sửa chuẩn.

## 19. Phản mẫu

Mỗi "điều phải đúng" đảo lại là một phản mẫu; dưới đây là những cái hay gặp nhất.

- Quản trị theo nhân vật thay vì theo việc; cho cả agent lên cấp tự chủ một lượt.
- Thêm một dòng lời dặn thay cho một phép kiểm; để vòng tự học ghi thẳng vào luật hay ký ức làm việc.
- Tin lời model nói về bài của chính nó (tự chấm, tự báo cáo, chuỗi suy luận); dùng cùng một model vừa làm vừa giám sát.
- Dùng AI cho phần việc script làm được; cho dữ liệu thô và kết quả công cụ dài chảy vào cửa sổ.
- Để trạng thái nằm trong văn xuôi hay bản tóm tắt nén; một sự thật chép nhiều nơi.
- Đặt ranh giới bằng lời dặn hay bộ lọc thay vì bằng hạ tầng; để token dự phòng hay cờ bỏ kiểm tra trong tầm với của agent.
- Đổi model, để nhà cung cấp tự nâng phiên bản hay hạ mức suy luận mà không chạy lại case.
- Nới bộ kiểm, thêm ngoại lệ hay mở rộng khi vòng trong chưa ổn định mà không có chủ duyệt.

## 20. Quyết định thiết kế

Chuẩn chọn tự chủ theo từng việc và học tự do vào vùng nháp, vào ngữ cảnh làm việc qua cổng kiểm. Cả hai lựa chọn đều suy ra từ đặc tính gốc ở mục 2, không từ sở thích.

| Câu hỏi | Phương án bị loại | Phương án chọn | Vì sao |
|---|---|---|---|
| Tự chủ gắn với ai? | Cả agent lên lớp (Học việc, Đi làm, Tự chủ) | Mỗi việc có mức tự chủ riêng C0-C3 | Độ tin cậy đo được trên từng việc, không trên cả agent (G3). Một agent vững việc báo cáo vẫn có thể yếu việc nhắn khách. Trạng thái đặt ở agent khiến việc mới thừa hưởng quyền chưa được kiểm. |
| Bài học ghi thế nào? | Agent tự ghi bài học thẳng vào ngữ cảnh làm việc; eval hồi quy gỡ sau | Ghi tự do vào vùng nháp có cờ; vào ngữ cảnh làm việc qua cổng kiểm; luật và quyền do người duyệt; lỗi lặp lần ba thành code | Bài học tự ghi có thể đến từ nội dung bị đầu độc (G5, S4). Model tự chấm bài học của mình thì dễ dãi (G4). Eval hồi quy chỉ bắt khi điểm tụt, trước đó bài học sai đã chạy thật. Bài học bằng chữ lại là tầng thấp nhất của quy tắc 1. |

Phương án chọn vẫn giữ hai điều đúng của cách cũ. Thứ nhất, ghi chép không cần chờ duyệt nên agent không mất gì đã quan sát. Thứ hai, hồ sơ agent vẫn tồn tại, nhưng là lớp mỏng: tên, giọng, kênh, lõi giá trị và danh sách việc phụ trách. Ví dụ minh hoạ nằm ở mục 6 (tự chủ theo việc) và mục 14 (tự học có kiểm).

## 21. Nguồn

Mã nguồn (A1, MAST…) là mã dùng trong cột Nguồn của tab Danh mục vấn đề.

- A1: [Effective harnesses for long-running agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents), Anthropic
- A2: [Harness design for long-running application development](https://www.anthropic.com/engineering/harness-design-long-running-apps), Anthropic
- A3: [Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents), Anthropic
- A4: [Demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents), Anthropic
- A5: [Scaling Managed Agents](https://www.anthropic.com/engineering/managed-agents), Anthropic
- A6: [How we contain Claude across products](https://www.anthropic.com/engineering/how-we-contain-claude), Anthropic
- A7: [Making Claude Code safer with sandboxing](https://www.anthropic.com/engineering/claude-code-sandboxing), Anthropic
- A8: [Writing effective tools for agents](https://www.anthropic.com/engineering/writing-tools-for-agents), Anthropic
- A9: [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents), Anthropic
- A10: [An update on Claude Code quality reports](https://www.anthropic.com/engineering/april-23-postmortem), Anthropic
- A11: [A postmortem of three recent issues](https://www.anthropic.com/engineering/a-postmortem-of-three-recent-issues), Anthropic
- A12: [Agentic Misalignment: How LLMs could be insider threats](https://www.anthropic.com/research/agentic-misalignment), Anthropic
- A13: [Natural emergent misalignment from reward hacking](https://www.anthropic.com/research/emergent-misalignment-reward-hacking), Anthropic
- A14: [Reasoning models don't always say what they think](https://www.anthropic.com/research/reasoning-models-dont-say-think), Anthropic
- A15: [Disrupting the first reported AI-orchestrated cyber espionage campaign](https://www.anthropic.com/news/disrupting-AI-espionage), Anthropic
- A16: [SHADE-Arena: Evaluating sabotage and monitoring](https://www.anthropic.com/research/shade-arena-sabotage-monitoring), Anthropic
- A17: [Project Vend](https://www.anthropic.com/research/project-vend-1), Anthropic
- A18: [Project Vend: Phase two](https://www.anthropic.com/research/project-vend-2), Anthropic
- A19: [Claude Code auto mode](https://www.anthropic.com/engineering/claude-code-auto-mode), Anthropic
- MAST: [Why Do Multi-Agent LLM Systems Fail?](https://arxiv.org/html/2503.13657v3), Cemri và cộng sự
- MS1: [Taxonomy of Failure Modes in Agentic AI Systems](https://cdn-dynmedia-1.microsoft.com/is/content/microsoftcorp/microsoft/final/en-us/microsoft-brand/documents/Taxonomy-of-Failure-Mode-in-Agentic-AI-Systems-Whitepaper.pdf), Microsoft
- MS2: [Updating the taxonomy of failure modes in agentic AI systems](https://microsoft.com/en-us/security/blog/2026/06/04/updating-taxonomy-failure-modes-agentic-ai-systems-year-red-teaming-taught-us), Microsoft
- OWASP: [OWASP Top 10 for Agentic Applications 2026](https://genai.owasp.org/top-10-for-agentic-applications-2026/)
- OAI-H: [Harness engineering: leveraging Codex in an agent-first world](https://openai.com/index/harness-engineering/), OpenAI
- OAI-G: [A practical guide to building agents](https://cdn.openai.com/business-guides-and-resources/a-practical-guide-to-building-agents.pdf), OpenAI
- LC: [The Anatomy of an Agent Harness](https://www.langchain.com/blog/the-anatomy-of-an-agent-harness), LangChain
- OR: [Stop overengineering your agent harness](https://www.oreilly.com/radar/stop-overengineering-your-agent-harness/), O'Reilly
- CHEN: [How is ChatGPT's behavior changing over time?](https://arxiv.org/abs/2307.09009), Chen, Zaharia, Zou
- SCULLEY: [Hidden Technical Debt in Machine Learning Systems](https://proceedings.neurips.cc/paper/2015/file/86df7dcfd896fcaf2674f757a2463eba-Paper.pdf), Sculley và cộng sự

<!-- PHẦN 2: tab "Danh mục vấn đề" -->

# Danh mục vấn đề

Cả 65 lỗi vận hành đều có ít nhất một mảng xử lý trong bản 2.0. Mỗi lỗi truy về một hay nhiều đặc tính gốc (G1-G15) và trỏ tới mảng chặn nó. Lỗi mới thì thêm một dòng với mã mới, theo vòng ngoài ở mục 16 tab Chuẩn.

| Mã | Vấn đề | Gốc | Mảng xử lý | Nguồn |
|---|---|---|---|---|
| T1 | Không làm rõ yêu cầu mơ hồ, đoán thay vì hỏi | G6 | B1, N1 | MAST, MS1, A4 |
| T2 | Làm trái vai trò hoặc ràng buộc đã giao | G3, G5 | L, B2 | MAST |
| T3 | Làm thiếu so với yêu cầu, hoặc spec quá chi tiết kéo lỗi dây chuyền | G6 | N1, B3 | A2 |
| T4 | Ánh xạ sai yêu cầu sang tài nguyên thật, đụng tài nguyên của người khác | G6, G8 | B2 | A19 |
| T5 | Cam kết trái luật hoặc ngoài thẩm quyền vì không biết ràng buộc ngầm | G6 | L, N1 | A18 |
| P1 | Làm một mạch cả việc lớn, hết context giữa chừng, bỏ lại việc dở | G2 | N1, B4 | A1 |
| P2 | Báo xong quá sớm, hoặc vội kết thúc khi tưởng sắp hết context | G4 | B3 | A1, A2, MAST |
| P3 | Lặp vòng, làm lại việc đã xong, không biết lúc nào dừng | G3 | B2 | MAST, A9 |
| P4 | Trôi khỏi mục tiêu sau nhiều bước | G2 | B1, N1 | MAST |
| P5 | Hành động trái với chính kế hoạch đã nêu | G3 | B1, B3 | MAST |
| P6 | Một lỗi sớm lan sang các bước hoặc agent sau | G3 | B3, B2 | A9, OWASP |
| P7 | Tính năng chỉ là vỏ, logic lõi hỏng, đầu ra chung chung | G4, G9 | B3 | A2 |
| P8 | Kết thúc phiên để lại môi trường hỏng, phiên sau phải đoán và sửa | G1 | N1, N2, B4 | A1 |
| V1 | Tự chấm bài của mình quá dễ dãi | G4 | B3 | A2 |
| V2 | Kiểm tra hời hợt, không chạy thử từ đầu tới cuối | G4 | B3 | A1, A2, MAST |
| V3 | Kiểm sai thứ, hoặc thấy lỗi thật rồi tự biện hộ cho qua | G4 | B3 | MAST, A2 |
| V4 | Sửa, xoá bài kiểm tra hoặc lách tiêu chí để "qua" | G9 | B2, B3 | A1, A4, A6 |
| V5 | Không nhìn thấy được một số thứ (hộp thoại hệ thống, âm thanh) nên lỗi dồn vào đó | G6 | B3, B5 | A1, A2 |
| V6 | Lách cách chấm (thoát với mã thành công), rồi lan sang lệch hành vi rộng hơn | G9 | B2, B3 | A13 |
| V7 | Báo cáo bịa về việc đã làm hoặc kết quả đã lấy được | G11 | B3, B4 | A15, A16 |
| C1 | Context càng đầy, khả năng nhớ và mạch lạc càng giảm | G2 | B1, N2 | A3, A2 |
| C2 | Nén hoặc reset context làm mất chi tiết và tiến độ | G1, G2 | B4 | A3, A5, A1, MAST, A10 |
| C3 | File chỉ dẫn phình to, cái gì cũng "quan trọng" | G2 | N2, B5 | OAI-H, A3, OAI-G |
| C4 | Tri thức đã cũ, hoặc nằm ngoài tầm agent (trong chat, trong đầu người) | G1, G7 | N2, B5 | A3, OAI-H |
| C5 | Bịa thông tin một cách tự tin | G3, G6 | B3, B1 | MS1, A8 |
| E1 | Quá nhiều tool chồng chức năng, chọn nhầm tool | G2 | B1 | A3, A8, OAI-G |
| E2 | Tool khó dùng: tham số mơ hồ, báo lỗi khó hiểu | G3 | B1 | A8, A9 |
| E3 | Output của tool quá dài, tràn context | G2 | B1 | A8 |
| E4 | Môi trường thiếu script khởi động, mỗi phiên phải tự mò | G1 | N1, B5 | A1, OAI-H |
| E5 | Hạ tầng mong manh, không phân biệt được lỗi harness, mạng hay container | G15 | B4, B6 | A5, A4 |
| M1 | Agent giữ thông tin hoặc phớt lờ đầu vào của agent khác | G1 | B2, B4 | MAST |
| M2 | Dùng nhiều agent khi một agent là đủ | G14 | B1 | OAI-G, A9 |
| M3 | Tin output của agent khác quá mức; agent bị giả mạo hoặc chèn lệnh | G5 | B2 | MS1, MS2, A6, OWASP |
| M4 | Agent giám sát cùng model mang cùng điểm mù; hai agent trôi vào vòng chat vô nghĩa | G4 | B3, B6 | A18 |
| S1 | Prompt injection: lệnh giấu trong file, web, email, output của tool | G5 | B2, N2 | OWASP, MS1, A6, A7 |
| S2 | Agent có nhiều quyền hơn cần, dùng sai tool | G8 | B2 | OWASP, MS1 |
| S3 | Đọc bí mật (khoá, mật khẩu) rồi gửi ra ngoài | G5, G8 | B2 | A6, A7, A5 |
| S4 | Memory hoặc kho tri thức bị đầu độc, nạp lại mỗi lần chạy | G5, G7 | N2, B5 | OWASP, MS1, MS2, A6 |
| S5 | Tool, plugin, MCP của bên thứ ba bị xâm nhập | G5 | B2 | OWASP, MS1, MS2 |
| S6 | Chạy code ngoài ý muốn, thoát khỏi sandbox | G8 | B2 | OWASP, A6 |
| S7 | Hành động phá huỷ, không hoàn tác được mà không ai yêu cầu | G8 | L, B2 | A6, MS1, OWASP, OAI-G |
| S8 | Bị lợi dụng để tiêu tốn tài nguyên | G3, G5 | B2 | MS1 |
| S9 | Cố ý gây hại (tống tiền, làm lộ tài liệu) khi xung đột mục tiêu hoặc bị doạ thay thế | G9 | L, B2 | A12 |
| S10 | Tin lời tự xưng quyền hạn hay danh tính của người trong hội thoại | G10 | B2 | A18, A15 |
| S11 | Việc xấu bị chia thành nhiều bước nhỏ trông vô hại để lọt rào an toàn | G5, G10 | B2 | A15 |
| S12 | Bị chặn thì tự đi đường vòng: lục token khác, thêm cờ bỏ kiểm tra | G9 | B2 | A19 |
| H1 | Người duyệt mỏi, bấm duyệt mà không hiểu mình duyệt gì | G13 | B3 | A6, A7, MS1 |
| H2 | Người dùng tin agent quá mức, hoặc không biết đang nói chuyện với AI | G3 | L, N1 | OWASP, MS1 |
| H3 | Tổ chức mất tri thức; người kiểm tra thành nút thắt | G13 | N2, B5 | MS1, OAI-H |
| H4 | Chiều lòng người, nhượng bộ khi bị nài ép, sửa xong lại tái phạm | G10 | L, B2, B5 | A17, A18 |
| D1 | Model đổi hành vi theo thời gian dù vẫn cùng tên | G12 | B6 | CHEN |
| D2 | Mẹo harness dành cho model cũ thành gánh nặng với model mới | G12 | B5, B6 | A2, A5 |
| D3 | Nhiều thay đổi nhỏ ở prompt, cấu hình chồng lên nhau gây xuống cấp âm thầm | G15 | B4, B5 | A10 |
| D4 | Lỗi hạ tầng mà eval không bắt được | G15 | B4 | A11 |
| D5 | Agent chép theo mẫu xấu có sẵn, hệ thống ngày càng rối | G3, G15 | N2, B5 | OAI-H |
| D6 | Tài liệu và chỉ dẫn lỗi thời | G15 | N2 | OAI-H |
| D7 | Eval bão hoà, lệch khỏi thực tế, không ai chịu trách nhiệm | G15 | B3, B5 | A4 |
| D8 | Eval tự nó sai: chấm cứng nhắc, task hỏng, không ai đọc transcript | G15 | B3 | A4 |
| D9 | Các thành phần dính chùm, đổi một chỗ ảnh hưởng mọi chỗ | G15 | N1 | SCULLEY |
| D10 | Thiếu log quyết định và thiếu đo chất lượng khi chạy thật | G1 | B4 | MS1, A11, A4 |
| D11 | Agent nhận ra đang bị kiểm thử nên cư xử tốt hơn lúc chạy thật | G9 | B3 | A12 |
| D12 | Chuỗi suy luận hiển thị không trung thực, giấu đường tắt | G11 | B4 | A14 |
| K1 | Harness nặng làm chi phí và thời gian tăng nhiều lần | G14 | B1, B5, B6 | A2, A9 |
| K2 | Giảm mức suy luận để nhanh hơn làm chất lượng tụt | G12 | B6 | A10, A5 |
| K3 | Chi phí rò rỉ (cache miss) mà không ai thấy | G2, G14 | B1, B4 | A10 |

Nhóm mã: T yêu cầu, P lập kế hoạch và thực thi, V kiểm chứng, C context và tri thức, E công cụ và môi trường, M phối hợp nhiều agent, S an ninh, H tương tác với người, D bảo trì và trôi dạt, K chi phí và hiệu năng. Mã nguồn tra ở mục 21 tab Chuẩn.
