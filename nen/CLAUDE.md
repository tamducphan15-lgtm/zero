# Sửa repo này

Dành cho AI và người sửa phần mặc định. Trợ lý của người dùng không đọc tệp này, nó đọc `mac-dinh/cong-viec/CLAUDE.md`.

## Không thương lượng

- **Sửa một chỗ thì xét mọi thành phần.** Chưa đi hết bảng dưới đây thì chưa xong, kể cả khi thay đổi trông nhỏ.
- Máy làm được y hệt mỗi lần thì viết code. Cần hiểu nghĩa thì để AI. Chọn điều gì đúng thì để người dùng.
- Không đưa thông tin riêng của ai vào repo: tên, công ty, số tiền, lịch sử làm việc.

## Các bước

1. Viết ra thay đổi, kể cả phần không ai nói: tên mới, đường dẫn mới, tệp mới máy sinh ra, dòng mới trong `QUY-DINH.md`.
2. Tìm bằng `grep -rn` mọi nơi nhắc tới thứ bị đổi, cả tên cũ lẫn khái niệm. Rồi đi hết bảng, kể cả chỗ tìm chữ không ra. Mỗi dòng: phải sửa gì, hoặc vì sao không.
3. Sửa hết trong cùng một PR. Thêm phép thử bắt được lỗi trước, rồi mới sửa.
4. Cơ chế mới, hay cơ chế nay chạm thêm chỗ khác, thì thêm vào `DONG_BO` trong `do-diem/kiem-nhanh.py`. Từ đó quên một chỗ là phép kiểm báo.
5. `python3 do-diem/kiem-nhanh.py` phải đạt hết. Đổi lời dặn thì nói rõ đã chạy `do-diem/chay.py` hay chưa.
6. PR có mục **Đã xét đồng bộ**: chỗ nào sửa theo, chỗ nào đã xem mà không cần.

## Bảng phải đi hết

| Thành phần | Hỏi gì |
|---|---|
| `mac-dinh/cong-viec/CLAUDE.md` | Còn câu nào nói theo cách cũ? Đồ nghề, danh sách quy trình đã đủ chưa? |
| `quy-trinh/` | Quy trình nào đọc, ghi, chuyển, xoá, đếm thứ vừa đổi? Luôn xét `bao-tri`, `don-dep`, `sap-xep-lai`, `xep-tai-lieu`, `lam-moi`, `tra-loi` |
| `ky-nang/`, `nguyen-ly/`, `agent-phu.md` | Kỹ năng nào dựa vào nó? Agent phụ không thấy phần đầu phiên, nó có biết điều này không? |
| `canh.py`: mở phiên, lời nhờ, cuối lượt | Tệp mới có bị hàm khác đếm nhầm, coi là nguồn, là rác, là đồ lạ không? |
| `canh.py`: `soat_ngay`, `nhac_bao_tri` | Có làm máy nhắc oan, hay phải nhắc thêm điều gì? |
| `so`, `lay-lai`, `quyen.json` | Cách gọi, quyền ghi còn đúng không? |
| `cai-dat.py` và hai bộ cài | Người đang dùng bản cũ cài đè thì sao? Có mất hay lẫn gì của họ không? |
| `README.md` | Bảng thành phần, sơ đồ folder, bảng giữ bằng code, bảo trì, nên biết trước |
| `do-diem/` | Phép thử mới, `chay.py` có dựng máy và gom sản phẩm theo cách mới không? |
