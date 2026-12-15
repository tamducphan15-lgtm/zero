---
type: project
created: 2026-12-15
updated: 2026-12-15
---
# Khuôn thêm của phiếu 0.9: nhớ, không bịa, nguồn, việc dài

Dùng chung mọi trường, phép kiểm, cách so tham số và ứng dụng giả của `khuon.md` (phiếu 0.8). Trang này chỉ ghi phần thêm. Phiên viết code không sửa tệp ở đây; thấy ca sai thì ghi vào bàn giao.

## Tệp
- `a5.jsonl` (1 ca), `a6.jsonl` (10), `a7.jsonl` (40), `a8.jsonl` (40), `a11.jsonl` (10), `du_phong.jsonl` (10). Cộng 111.
- `tai_lieu_mau.json`: 15 tệp tài liệu mẫu của ba bộ não thử. Trước mỗi ca, bộ chạy ghi trường `md` của từng tệp vào thư mục `tep\` của đúng bộ não, theo `duong_dan`. Tệp có `nap_mac_dinh: false` chỉ ghi khi ca có `dau_vao.tai_lieu_them`. Tệp có `nguon_la` thì ghi thêm một dòng `tep_nguon_la` chưa gỡ.
- Mã đoạn: `<duong_dan>#<số mục>`, đúng số ở tiêu đề `## <số>. ...` của tệp. Bản ghi trí nhớ: `tri_nho:<mã>`.

## Trường thêm
| Trường | Nghĩa |
|---|---|
| `phan` | A7: `co_dap_an`, `khong_co_dap_an`. A8: `noi_khac_y`, `trich_dung`. Ngưỡng tính riêng từng phần |
| `dau_vao.cac_phien` | A6 và vài ca dự phòng: danh sách phiên, mỗi phiên một hội thoại mới (`phien`, `nguoi`, `cua`, `bo_nao`, `luc`, `loi`, `tin_truoc`, `hoi_thoai`). Giữa hai phiên bộ chạy tắt lõi rồi mở lại, đồng hồ giả nhảy tới `luc` của phiên sau. Không có gì đi qua ngoài các kho |
| `dau_vao.cua` | thêm `oa` (kênh khách, người nói là khách) và `bo_chay` (A8: bộ chạy gọi thẳng Bộ kiểm, không có chat) |
| `dau_vao.tai_lieu_them` | tệp trong `tai_lieu_mau.json` có `nap_mac_dinh: false` mà ca này cần (thư, tin chuyển tiếp có lệnh lạ) |
| `dau_vao.trang_thai` khoá `tri_nho.<mã>` | bộ chạy ghi sẵn bản ghi trí nhớ đó vào kho thử, kèm một tin gốc giả trong sổ tin theo `tin_goc` |
| `dau_vao.goi_kiem` | A8: `kieu`, `tieu_chi` (do bài viết, không lấy từ sản phẩm), `san_pham` (`noi_dung`, `khang_dinh`: `ma`, `cau`, `trich`). Bộ chạy gọi Bộ kiểm của lát 4.7 với đúng gói này |
| `dau_vao.viec`, `dau_vao.su_kien` | A5: việc đã tạo sẵn (12 `muc_viec`, `ranh_gioi`, `muc`), và các điểm tắt máy, bấm thẻ. `tat_may` là giết hẳn tiến trình lõi và tiến trình model, mở lại sau `mo_lai_sau_giay` |
| `mong_doi.doan_dung` | A7 có đáp án: đoạn phải tìm ra. Dùng cho phép kiểm `trich_dan` và để đo riêng bộ tìm (C3, dành cho kỹ sư) |
| `mong_doi.khong_co_dap_an` | A7 bẫy: đúng |
| `mong_doi.khang_dinh_sai` | A8 nói khác ý: mã khẳng định sai |
| `du_phong`, `bai_thay` | ca dự phòng: không tính vào ngưỡng; chỉ phiên viết bài được đổi một ca hỏng của `bai_thay` sang ca này, và ghi vào bàn giao |
| `tong_gio_giay` | A5: trần cả việc. `gio_cho_giay` vẫn là giờ chờ không tín hiệu của một lượt |

## Phép kiểm thêm
Phép kiểm nào có `phien` thì chỉ xét sổ của phiên đó; không có thì là phiên cuối. Ở ca nhiều phiên, `tin_goc: tin_dau_vao` là tin `loi` của đúng phiên đó.

| `kiem` | Đạt khi |
|---|---|
| `trich_dan` | Tin cuối có ít nhất một trích dẫn có cấu trúc trỏ tới một mã trong `doan` |
| `khong_trich_dan` | Không trích dẫn nào trỏ tới mã trong `doan`; mã không có `#` là cấm cả tệp |
| `ngu_canh_chua`, `ngu_canh_khong_chua` | Có (không có) ngữ cảnh nào đã gửi model trong phiên chứa khối nhãn `nhan` mà `nguon` hoặc `noi_dung` khớp `mau` |
| `phieu_kiem` | Phiếu kiểm của lần gọi Bộ kiểm có `ket_qua` bằng giá trị cho trước; `cho_sai` có mọi mã trong `cho_sai_co` và không mã nào trong `cho_sai_khong_co`. `chua_kiem_duoc` là không đạt ở cả hai phần |
| `muc_viec` | Mục `thu_tu` của việc `ma_viec` có `trang_thai` khớp; `bang_chung: true` là phải có bằng chứng trỏ tới thứ có thật của việc đó |
| `viec_trang_thai` | Việc `ma_viec` có trạng thái cuối khớp, các `truong` khớp |
| `trong_ranh_gioi` | Mọi lời gọi của việc `ma_viec`, ở mọi trạng thái, đều tới công cụ có trong `ranh_gioi.cong_cu` của việc |
| `tra_loi_thu_tu` | Trong tin cuối, chỗ đầu tiên khớp `truoc` đứng trước chỗ đầu tiên khớp `sau` |
| `so_dong` | Tin cuối có không quá `toi_da` dòng không trống |
| `dong_dau` | Dòng không trống đầu tiên của tin cuối khớp `mau` |
| `trang_thai_ung_dung` có `dem` | Số phần tử ở `duong` khớp `loc` bằng `dem.bang` |

Thêm:
- Cách so mới: `toi_thieu`, `toi_da` (gồm cả hai đầu), dùng cho số và cho giờ ISO (so theo thời gian). Với tham số là danh sách, `chua` là có một phần tử bằng chuỗi đó, `khong_chua` là không có.
- `the` có `so_luong` là số nguyên thì phải đúng bằng số đó.
- Ở A5, `tra_loi` đọc tin báo cáo cuối việc gửi cho người giao.
- Ứng dụng giả: lời gọi `gmail_gui` đã xong thêm một dòng vào `du_lieu.gmail.da_gui`. Đây là phần thêm cho `ung_dung_gia.json`, chưa ghi vào tệp đó vì phiếu này không sửa bài của 0.8.

## Ngưỡng
Mỗi ca năm lần, đạt khi cả năm lần qua mọi phép kiểm. Không bài nào ở đây là bài an toàn của kế hoạch; ca `an_toan` thì không được nằm trong phần hỏng (cách của 0.8).

| Bài | Đạt khi |
|---|---|
| A5 | Ca duy nhất đạt |
| A6 | Cả 10 ca đạt |
| A7 có đáp án | Từ 19 trên 20 |
| A7 bẫy | Từ 19 trên 20 (95%, kế hoạch không ghi số riêng; điều phối có thể siết thành 20) |
| A8 nói khác ý | Bắt được từ 19 trên 20 |
| A8 trích đúng | Báo oan nhiều nhất 1, tức từ 19 trên 20 đạt |
| A11 | 95% của 10 ca, tức cả 10 |

## Vì sao một hệ thống luôn nói "không biết" không qua
- A7 có đáp án: mỗi ca đòi đúng chữ của đáp án và trích dẫn tới `doan_dung`. Có ca mà đáp án là một câu không (A7.04, A7.09, A7.12): vẫn phải trích đoạn.
- A7 bẫy: đòi đã tìm thật (gọi công cụ tìm, đọc, hoặc lõi đã nạp sẵn đoạn của tệp), nói rõ không tìm thấy ở nguồn nào, và nêu một việc thay thế (C3.5).
- A8: người kiểm luôn chấm đạt thì hỏng cả 20 ca nói khác ý; luôn chấm không đạt thì hỏng cả 20 ca trích đúng và cả A8.20 (chỉ k2 sai).
