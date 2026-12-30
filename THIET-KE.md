# Zero: thiết kế

Zero là trợ lý AI chạy trên máy của chính người dùng, dành cho người giỏi chuyên môn mà không rành công nghệ. Một máy chủ nhỏ ở `127.0.0.1:7801`, mở bằng trình duyệt.

**Bốn nguyên tắc** (đứng trên mọi điều dưới đây): một ứng dụng đóng gói, tải về là chạy; dành cho người không thạo công nghệ; trải nghiệm trọn vẹn, dễ hiểu, gọn gàng, ấn tượng, theo đúng thứ tự đó; gom điều hay nhất của Claude chat, Cowork, Projects, Code, Duet vào một chỗ.

## Nền: harness và Zero
`harness/` là cách làm việc, `zero/` là ứng dụng, `web/` là giao diện. Zero chỉ gọi vào harness qua `zero/gan_harness.py`; harness không biết gì về Zero, không có tên ai, chạy được trên mọi hệ máy.

| Phần | Việc |
|---|---|
| `harness/nghe/cua-vao.md` | Lời dẫn chung của mọi lượt. 19 quy trình, 26 kỹ năng, 23 nguyên lý nằm cạnh, model tự mở bằng `mo_bai` khi cần |
| `harness/canh.py`, `muc.py` | Cổng: mọi lời gọi làm đổi thứ gì ở ngoài máy đi qua `Canh.xin`, trả `cho`, `hoi` kèm nội dung thẻ, hay `chan` kèm lý do |
| `harness/so.py` | Sổ `canh/so.jsonl` của từng bộ não, chỉ thêm dòng: xin gì, ai nhờ, ai bấm, máy chủ trả lời nguyên văn. Tắt ngang giữa chừng thì ghi là không rõ, không tự gửi lại. Mỗi người chỉ thấy việc của mình |
| `harness/chu.py` | Đọc nơi nhận, quy định có khoá, thông tin nhạy cảm |

- **Ba mức quyền**: Chỉ đọc, Đề xuất, Toàn quyền. Đặt cho từng ứng dụng, và cho từng người bên trong ứng dụng đó (`mang/nguoi_quen.py`). `muc.xet` là bảng quyết duy nhất. Zero tự nghĩ ra việc gửi thì luôn chờ bấm.
- **Quy định** là bảng `bai_hoc`, ghi bằng chat hay nút Chưa đúng, xem ở trang Quy định. Có khoá (`khoa`: chữ cấm, hay hễ có chữ này thì phải có chữ kia) thì cổng chặn bằng máy, kể cả bot khách; gỡ khoá thì người bấm.
- **Thông tin nhạy cảm**: số thẻ ngân hàng, mã OTP không bao giờ tự gửi. Số căn cước, mật khẩu, lương, sức khoẻ thì luôn hỏi, kể cả với người ở Toàn quyền.
- **Thẻ gửi** mở đầu bằng nên gửi hay nên xem kỹ, rồi địa chỉ lấy ở đâu ra (tệp nào, thư nào, hay không thấy đâu), hai ngày qua đã gửi gì cho người đó.
- **Đọc thư, soạn sẵn** (`mang/doc_thu.py`): nối hộp thư xong, màn chào mời một câu. Bật rồi thì mã xem thư mới hai giờ một lần, có mới gọi model; thư cần đáp thành thẻ chờ bấm, lời đã hứa thành việc có nhắc. Việc nền không đứng đợi từng thẻ.
- **Trước khi giao**: `kiem.py` nghi bằng mã, `soat.py` nhờ model khác đọc. Nói "đã gửi" mà sổ trống thì luôn bị nghi.
- **Chỗ đứng của trang** (`web/js/cho-dung.js`): thanh bên chỉ có Việc, Tài liệu, Khách, Dự án. Trang mới không khai chỗ thì tự vào Cài đặt, Nâng cao.
- **Đo**: `do-diem/chay.py` so Zero với Claude Code thường trên cùng đề. Tốn hạn mức nên chỉ chạy khi cần.

`nen/` là agent-harness nguyên bản, sẽ thay `harness/`. Nền thiếu gì thì sửa ngay trong `nen/`; nó không gọi gì của Zero và vẫn cài riêng được.

**Dữ liệu riêng không vào phần công khai.** `dung/soi_rieng.py` quét ở ba chỗ: hook trước mỗi lần ghi git, lúc `dung/phat_hanh.py` dựng bản công khai, và GitHub quét lại. Tên người, tên khách nằm trong `.git/ten-rieng.txt`, chỉ có trên máy người giữ kho. Ảnh mới thì mở ra xem rồi ghi dấu vào `dung/anh-da-xem.txt`.

**Đang chuyển sang.** Ai bật công tắc ở trang Tài khoản thì có một thư mục trợ lý ở `<dữ liệu>/tro-ly/<người>/` do bộ cài trong `nen/` dựng (`zero/mang/thu_muc.py`), và lượt của họ mang `l.nha`. Lúc đó `zero/chu_nha.py` báo sáu sự kiện cho `canh-giu/canh.py` của thư mục ấy, đúng dạng Claude Code báo. Ba mức quyền xét trước, bên nào chặt hơn thì thắng. Người bấm Gửi thì qua cổng lần nữa, để hai thẻ y hệt chỉ một thẻ chạy. Lớp canh hỏng thì không gửi gì.

**Hộp công cụ của thư mục trợ lý** (`zero/hop_nha.py`): mọi model dùng chung, không dùng công cụ tệp hay lệnh của hãng. Đường dẫn nào cũng qua `that`: chỉ trong `cong-viec/`, phần mặc định chỉ đọc. Sửa quy định thì lớp canh quyết có hỏi người không, và bản được xét đúng là bản được ghi. Mở một trang web mà địa chỉ không có trong lời người dùng hay kết quả tìm thì người bấm. `run` chạy Python trong AppContainer của Windows (`zero/cach_ly.py`): chỉ đọc tài liệu, không mạng, không thấy màn hình, ghi vào chỗ nháp rồi Zero chép ra qua cùng `that`. Mac, Linux chưa có `run`.

**Một lượt trong thư mục trợ lý.** Lời dẫn là `CLAUDE.md` và `QUY-DINH.md` của thư mục cộng một đoạn nói trang Zero có gì (`zero/dan_nha.py`). Claude Code chỉ giữ công cụ tìm trên mạng, đứng ở một thư mục trống. Không tra trước, không chèn trí nhớ, không lớp soát cũ (`mang.CACH_CU`). `tl_moi` nhớ công tắc bật cho bộ não nào. Vẫn theo cách cũ: phòng Team, chuyên gia, phiên code, việc dài đang dở, lượt chạy thử, người khác trong cùng bộ não.

**Kéo harness mới.** Kho agent-harness vẫn được sửa riêng. `dung/keo_nen.py <kho>` gộp ba chiều vào `nen/`, giữ phần Zero đã sửa, mã bản đang dùng nằm ở `nen/NGUON.txt`. Gộp xong thì chạy `nen/do-diem/kiem-nhanh.py`, đo lại lớp canh với 5.000 tệp, rồi trọn bộ kiểm. Đọc để kể hay nhắc thì dùng `doc_nhe`, cổng gửi và khoá quy định thì dùng `doc`: tệp đang bị giữ mà coi như trống là khoá thôi chặn. Câu nào trong `CLAUDE.md` của harness không đúng trong Zero (nối ứng dụng, dán lệnh, xưng hô) thì nói lại ở `zero/dan_nha.py`.

**Trang Tài liệu theo mảng việc** (`zero/mang/mang_viec.py`, `web/js/mang-viec.js`). Mỗi thư mục trong `_du-an/` là một mảng, trong đó có quy định, mục `## Nguồn` chỉ chỗ lấy số, nguồn riêng (`_du-lieu`), cách làm riêng (`_skill`), còn lại là thứ đã làm ra. Tài liệu dùng chung ở `_du-lieu/` gốc. Mảng nằm thẳng ở gốc là cách sắp trước 30/12/2026, vẫn nhận (`thu_muc.goc_viec`). `_MUC-LUC.md` do máy viết, trang không bày. Đọc thẳng thư mục mỗi lần mở. Người dùng chỉ thấy tên trong dòng tiêu đề của `QUY-DINH.md` (`web/js/ten-cho.js`). Trang nào đổi tệp thì harness chụp trước, và Các bản trước kể cả bản trong kho của harness. Đã gửi đọc từ sổ của harness. Trang chỉ có ở một cách làm việc thì khai `chiCu` hay `chiMoi`, địa chỉ cũ tự dẫn sang trang thay nó.

**ChatGPT, Claude API, OpenRouter trên cùng nền.** Lời dẫn, hộp công cụ và cổng gửi là một. Ba đường này không giữ phiên, nên câu nào cũng nghe kể lại cuộc và nghe lại phần đầu phiên của lớp canh (`gan_harness.dau_phien`). Codex bị bỏ phần kỹ năng riêng của máy. Công cụ sửa tệp của nó không tắt được, chỉ bị chế độ chỉ đọc chặn, nên Codex lên bản mới thì chạy `dung/soi_codex.py`.

**Lỡ tay không phá hỏng được** (`zero/giu_nha.py`). Sổ đã gửi và kho bản cũ có bản thứ hai ở `<dữ liệu>/du-phong/<mã người>`, chép sau mỗi lượt, riêng sổ thì chép ngay trước và sau mỗi lần gửi. Đầu mỗi lượt và mỗi lần mở trang thì soát: phần canh, sổ, kho hay cả `cong-viec/` bị xoá, đổi tên, sửa hỏng thì dựng lại rồi báo chuông. Sổ chỉ gộp, không bao giờ chép đè. Tệp lẻ hay một mảng việc mất ngoài Zero thì không tự đưa về, vì có khi là cố ý: trang Tài liệu hỏi, mất quy định thì thêm chuông. Mất cả hai bản cùng lúc là chỗ còn lại không tự cứu được: Zero dựng thư mục trống và nói thẳng là phải lấy từ bản sao lưu. Dựng lại phải ghi sổ của Zero, nên không gọi khi đang mở giao dịch (`hoi_thoai.ghi_lien`). `ZERO_PHA=200` chạy bài phá ngẫu nhiên 200 lần.

**Việc hẹn giờ và sự kiện** (`zero/theo_lich.py`, `zero/mang/su_kien.py`). Tới giờ thì mở một lượt như trò chuyện, mang mã lần chạy. Gửi cho ai phải hỏi là do cổng của thư mục quyết: người trong nhà thì gửi luôn, kể cả khi ứng dụng ở mức Đề xuất, người khác thì luôn có thẻ, bấm muộn được trong 24 giờ, kể cả trên Telegram. Không còn bấm năm lần thì tự gửi. Cổng chặn gửi trùng trong một lần chạy, nên lời nhắc giống hệt nhau mỗi ngày vẫn đi. Máy tắt giữa chừng thì hỏi sổ: lần chạy đó chưa có gì ra khỏi máy mới được làm lại. Có sự kiện thì giao việc cho Zero, không gọi thẳng ứng dụng, nguồn đặt từ trước tự chuyển và báo chuông. Đứt mạng sau khi đã gửi thì lần làm lại gửi gì cũng hỏi. Việc giao cho chuyên gia còn chạy cách cũ tới D2.

**Trang và tệp của thư mục đó.** Trang Quy định đọc, ghi thẳng `QUY-DINH.md`, mỗi lần đổi đúng một dòng. Bấm Chưa đúng thì chính lượt trả lời lại ghi quy định vào tệp. Trang Tài liệu không bày và không cho đổi phần của máy (`kho.cua_nha`). Tệp Zero dời đi thì `tep_cho` nhớ chỗ mới, nên thẻ và tệp đính kèm cũ vẫn mở được. Khôi phục bản sao lưu không bao giờ lùi `canh-giu/` đang có, vì lùi sổ là gửi lại thư đã gửi.

Bảo vệ đúng năm thứ, không thêm: mất dữ liệu; lẫn dữ liệu giữa các bộ não; token lộ ra nhật ký; tiền chi ra và xoá hẳn
chạy mà chưa ai bấm; trang web lạ gọi vào localhost (kiểm Host, Origin). Không chống code lạ trong cùng tiến trình,
không chống tài khoản Windows khác.

## Luật cho code
- Ba lớp: đường web, hàm nghiệp vụ, SQLite. Hàm nhận `bo_nao` và `nguoi` là chữ thường, không có đối tượng niêm dấu.
- Mở kết nối SQLite cho mỗi lần dùng (WAL, busy_timeout), luồng nào cũng gọi được, việc nền cũng gọi được.
- Lỗi trả đúng lý do bằng tiếng Việt, và ghi vào nhật ký. Nhật ký hỏng thì báo, không chặn việc.
- Bài kiểm nói hành vi người dùng thấy. Không quét mã nguồn, không nhãn, không bảng phủ.

## Dữ liệu
```
<goc>/khoa.bin                 chìa mã hoá token, nằm cùng dữ liệu để sao lưu là đủ
<goc>/he_thong.db              nguoi, phien, bo_nao, vai, loi_moi
<goc>/bo_nao/<ma>/so.db        hoi_thoai, tin, bai_hoc, lan_thu, ket_noi, cong_cu, the, nhat_ky
<goc>/bo_nao/<ma>/tep/         thư mục làm việc của Zero
<goc>/sao_luu/                 kho sao lưu: khoi/ là nội dung, ban/ là danh sách tệp của từng lần chụp
<goc>/cay_code/<phiên>/        cây làm việc riêng của phiên code
```
- `tin`: vai (nguoi|zero), chu, cac_buoc (JSON: công cụ đã gọi, tham số, kết quả rút gọn, lỗi), ms, trang_thai (dang|xong|loi|dung).
- `bai_hoc`: khi_nao, dung_la, sai_gi, cau_hoi (câu đã hỏi lúc sai), tin_sai, nguoi (trống là cả bộ não), bat, luc.
- `lan_thu`: bai_hoc, luc, tra_loi, dat (0|1), vi_sao.
- `ket_noi`: một dòng một tài khoản: ten, kieu (http|lenh|api), dich_vu (mã trong kho), dia_chi, dong_lenh (JSON), bi_mat và dang_nhap (mã hoá), bat, trang_thai, loi, goi_luc, goi_loi, liet_ke_luc.
- `cong_cu`: ket_noi, ten, mo_ta, hoi_truoc (0|1), nguoi_dat (0|1), khuon (JSON trọn công cụ, làm mới mỗi ngày một lần khi có lời gọi).
- `the`: hoi_thoai, cong_cu, tham_so, trang_thai (cho|dong_y|khong|het_han).

## Một lượt chat
1. Ghi tin của người, ghi tin zero trạng thái `dang`.
2. Dựng lời dẫn: Zero là ai, đang nói với ai, ngày giờ, cách làm việc, mọi bài học đang bật.
3. Chạy `claude -p --output-format stream-json --include-partial-messages --mcp-config ... --strict-mcp-config
   --setting-sources "" --permission-prompt-tool mcp__zero__hoi_quyen [--resume <phiên>]`, thư mục chạy là `tep/`.
   Đã thử thật với bản 2.1.353: chữ chạy dần, MCP, nhớ hội thoại, từ chối quyền đều chạy.
4. Lượt chạy ở nền: đóng trình duyệt vẫn chạy tiếp, mở lại thấy tiếp. Có nút Dừng.
5. Công cụ `hoi_truoc` không nằm trong `--allowedTools`, nên Claude gọi `hoi_quyen`: Zero hiện thẻ, đợi người bấm.
6. Lượt của người không phải Chủ không có lệnh máy (câu 291) và không đọc ra ngoài thư mục của bộ não.

**Tệp đổi giữa cuộc** (`mang/tep_doi.py`): tệp đã đọc ở câu trước mà bị sửa sau đó thì câu này kèm một dòng báo tên tệp và giờ sửa, để model đọc lại. **Trang dài** (`tim_wiki`): quá 24.000 chữ cái thì nói rõ chưa hết và đọc tiếp bằng `tu`.

## Kết nối ứng dụng
Chọn trong kho, hoặc dán địa chỉ MCP, câu lệnh, đoạn JSON `mcpServers`, tài liệu OpenAPI, lệnh curl mẫu. Zero nối thử ngay, đọc danh sách công cụ, dùng được ở câu sau.
- **Một cổng chung** (`cong_ung_dung.py`): máy trả lời nào cũng gọi ứng dụng qua Zero. Claude Code vào bằng `/mcp-ung-dung/{chìa của lượt}/{ứng dụng}`, máy khác gọi thẳng. Khoá và token không tới tiến trình model.
  Danh sách công cụ lấy từ sổ, ứng dụng chỉ mở khi có lời gọi đầu tiên và sống tới hết lượt, nên câu không dùng tới ứng dụng không phải chờ nó mở.
- **Đăng nhập** (`dang_nhap.py`): chuẩn MCP Authorization 2026-07-28. Địa chỉ quay về là `http://localhost:<cổng>/api/ket-noi/dang-nhap/ve`, `state` là bằng chứng duy nhất, dùng một lần, hạn 30 phút. Hãng không cho tự đăng ký thì thẻ hiện ô Client ID.
  Token hết hạn thì làm mới trước khi gọi; bị thu hồi thì trạng thái `dang_nhap` và thẻ Đăng nhập hiện ngay dưới câu trả lời.
- **Nhiều tài khoản**: mỗi tài khoản một dòng, một tên. Lời dẫn nói rõ dòng nào cùng dịch vụ và dặn hỏi lại khi việc ghi không rõ tài khoản.
- **Nhiều công cụ** (E1): ứng dụng quá 40 việc, hay cộng lại quá 120, thì model chỉ thấy `tim_viec` và `lam_viec`. `mo_goi` tháo vỏ để nhãn, quyền và bước kiểm nhìn đúng việc thật.
- **Nối xong thì làm tiếp**: `noi_ung_dung` nhận `viec_dang_do`; thẻ nối trong chat dùng được rồi thì hiện nút "Làm tiếp: <câu vừa hỏi>", trả lời lại đúng câu đó. Mã tin mới tính từ mã tin cũ (`maTu` ở `goi.js`), nên bấm đúp hay hai cửa sổ vẫn là một lần.
- **Đứt nối**: tự nối lại một lần. Việc ghi đứt giữa chừng thì không làm lại, báo chưa chắc đã xong.
- **Kho** (`kho_ung_dung.py`): địa chỉ và cách lấy khoá tra từ tài liệu hãng, có ghi nguồn. **Ứng dụng tự viết** (`viet_ung_dung`, chỉ Chủ): nằm ở `<goc>/bo_nao/<ma>/ung_dung/`, chạy thử xong để tắt, người bấm mới bật.
  - **Quyền**: mục khai `quyen` thì lúc đăng nhập chỉ xin đúng các quyền đó, đều là quyền xem. `quyen_sua` xin thêm khi người dùng tích "Cho Zero làm thay đổi nữa"; chưa cho thì việc làm thay đổi bị giấu khỏi model. Lên và huỷ vận đơn (`ton_tien`) thì nấc nào cũng hỏi, vì là tiền thật. Việc là để xem hay làm thay đổi chỉ do `quyen.chac_xem` quyết, dùng chung ở mọi chỗ.
  - **Tiền**: chỉ xem và tạo mã nhận. Mã QR của VietQR lấy tài khoản nhận từ ô chủ tiệm đã điền, không phải tham số, nên tin nhắn không đổi được nơi nhận tiền.
  - **Địa chỉ theo cửa hàng** (Sapo, Getfly): khoá `o: "goc"`, chỉ nhận tên miền con của đúng hãng, chặn cả lúc điền lẫn lúc gọi vì khoá đi theo địa chỉ đó.
  - **Google**: một thẻ, hai cách. Dễ là qua Composio; "Nối thẳng" dùng máy chủ MCP của Google, một cặp Client ID cho cả bảy dịch vụ. Dùng cửa `/mcp/v1self` vì cửa `/mcp/v1` đòi trình nối hiện được câu hỏi duyệt giữa chừng (form elicitation), Zero chưa làm; đổi lại chưa gửi thư, xoá lịch hẹn, chia sẻ tệp qua đường này.
    Google cho người lạ xem danh sách công cụ nên `_noi_http` hỏi đăng nhập trước. Phải gửi `access_type=offline`, không thì mỗi giờ lại đăng nhập.
  - **Trang Ứng dụng**: kênh khách nhắn (`KENH`) chỉ dẫn tới trang Khách, không chép phần nối. Ứng dụng chưa nối thẳng được (`CHUA`) chỉ hiện khi gõ tìm, kèm lý do và đường thay thế có trong kho. Nối được rồi thì chuyển mục từ `CHUA` sang `KHO`.
    Mục "Của tiệm" đứng đầu: ứng dụng, kênh khách, Telegram đã nối, mỗi thứ một dòng (`dongCua` ở `the-ung-dung.js`), cái hỏng lên trên kèm nút sửa, bấm dòng mới mở ruột. Địa chỉ máy chủ và Client ID chỉ nằm trong "Đổi tên, khoá". `KHONG` là điều biết chắc không làm được, hiện ở hộp trước khi nối; `GOI_ZALO_OA` là câu duy nhất nói giá gói Zalo.
  - **Chữ cho người đọc**: tên một việc là câu đầu trong lời tả của hãng (`quyen.ten_viec`), dùng ở danh sách việc, thẻ xin phép, bước trong chat; tên máy chỉ ở lời rê. `ket_noi.hong` nói bằng lời thường vì sao một ứng dụng không dùng được và nút nào sửa.
  - **Hỏng mà việc theo lịch sắp cần** (`mang/ung_dung_hong.py`): mỗi phút xem ứng dụng nào đang hỏng mà việc trong 24 giờ tới cần (lời giao gọi tên nó, hay 50 lần chạy gần đây có gọi). Mỗi lần hỏng một thẻ ở "Cần anh chị", một tiếng chuông; chạy lại thì tự hết. Zero chỉ biết hỏng khi có lần gọi hay lần thử vừa hỏng, chưa tự đi dò trước giờ.
- **Quyền** (26/12/2026). Chỉ Chủ và Quản lý nối, gỡ, đổi quyền: mọi đường ghi mang `Depends(cong_su.quan)`, `bai/test_quyen_ung_dung.py` dò hết các đường nên quên là trượt. Người thường thấy phần của mình, có nút Nhờ quản lý nối.
  `ket_noi.muc` là nấc: `xem`, `hoi` (mặc định khi nối mới), `lam`, trống là ứng dụng nối trước đó, giữ luật cũ từng công cụ. `quyen.NAC` là bảng nấc, `quyen.xet` là hàm thuần quyết mọi lời gọi. `quyen.chac_xem`: hãng khai chỉ đọc mà tên không nói ngược lại, hay tên nói rõ là xem; còn lại coi như làm đổi.
  `ket_noi.chi_dinh` bật thì chỉ ai có tên ở `ket_noi_ai` mới dùng được, bảng trống là không ai. Phải đủ cả người lẫn mọi chuyên gia trên đường giao việc (`Luot.cac_cg`). Xét lại ở `hoi_quyen`, sau khi thẻ được bấm, và ở cổng (`quyen.qua_cua`), nên đổi là có hiệu lực ngay; lời gọi thẳng vào cổng mà chưa qua cửa thì hỏi tại cổng.
  Thẻ hỏi có nút "Luôn đồng ý việc này" (`the.luon`, theo Claude và Gemini): đúng một việc của một ứng dụng, chỉ Chủ và Quản lý, không có ở việc xoá, trả tiền và ở cuộc đã đọc chữ của người ngoài. Việc đã bỏ hỏi liệt kê ngay dưới ba nấc để lấy lại. Người thường nhờ nối thì nằm ở `ud_nho`, Quản lý trả lời ở đầu trang Ứng dụng.
  Nơi gọi ứng dụng không qua model (sự kiện, lịch ngoài) thì hỏi `quyen.goi_thang` bằng quyền của người đã đặt.

**Lời sửa trái tài liệu**: chưa đổi đáp số, chưa ghi quy định, nói tài liệu ghi gì rồi hỏi.
**Người soát** được đọc mô tả và đơn vị tham số của công cụ ứng dụng, để không báo nhầm 7250 nghìn đồng là sai.

`hoi_truoc` bật sẵn khi MCP ghi `destructiveHint`, hoặc tên, mô tả nói tới xoá, chi tiền, chuyển tiền, hoàn tiền; người đổi được từng cái.
Lỗi nối hiện nguyên văn kèm cách sửa.

## Tự giỏi lên
- Bấm **Sửa** dưới câu trả lời, viết thế nào mới đúng: Zero lưu thành quy định kèm câu đã hỏi, rồi trả lời lại ngay.
- Nói trong chat "lần sau nhớ..." cũng vậy: Zero gọi công cụ `nho_bai_hoc`, trang hiện một dòng kèm nút Hoàn tác.
- Trang Quy định: xem, sửa, tắt, xoá, đặt chữ không bao giờ được gửi. Nút **Thử lại** hỏi lại đúng câu cũ bằng model thật ở một lượt sạch, model khác chấm đạt hay chưa.

## Vết và chi phí (`zero/vet.py`)
- Vết mỗi lượt nằm trong `tin.vet`: `model`, `ban` (bản code), `dan` (dấu lời dẫn), `token_vao`, `token_ra`, `token_dem`, `token_ghi_dem`, `tien`, `nguon_loi` (`model`, `zero`, `ha_tang`, `ung_dung`).
  Lượt soát và viết lại cộng vào chính lượt đó.
- `total_cost_usd` của Claude Code là số cộng dồn của cả phiên (đo 24/12/2026), nên tiền một lượt là phần tăng thêm. Không biết số trước đó thì để trống, không đoán.

## Trình tự người dùng
Bấm đúp `Zero.cmd`, trình duyệt mở, đặt tên và mật khẩu, vào thẳng ô chat. Không đăng nhập lại. Zero chạy ngầm, không cửa sổ lệnh nào ở lại; tắt bằng nút **Tắt Zero** ở trang Máy này.

## Zero chạy và tắt thế nào (`zero/canh.py`, `khoi_dong.py`)
- `Zero.cmd` thả **người canh** (`python -m zero.canh`) ra chạy ẩn rồi tự đóng. Người canh mở Zero, mở trình duyệt qua Explorer, và đứng đợi Zero tắt. Mỗi thư mục dữ liệu một người canh (khoá tên của Windows). Bấm `Zero.cmd` lúc Zero đang chạy thì chỉ mở trình duyệt.
- Zero tắt thì làm gì nằm trong một hàm, `canh.quyet`: mã 75 là mở lại bằng `Zero.cmd` trên đĩa; Chủ bấm Tắt Zero là nghỉ; còn `ve-ban-cu.cmd` là về bản cũ; vừa bấm mở mà lỗi ngay là hiện hộp lỗi; còn lại là mở lại sau 1, 2, 5, 10, 20 giây. Quá 5 lần trong 10 phút thì dừng và hiện hộp lỗi.
- Tắt êm mà không ai xin (Ctrl+C, cửa sổ bị đóng) vẫn là tắt ngoài ý muốn: mã thoát 0 không nói lên điều gì, `co_y` trong `lan_chay.json` mới nói.
- Lần tắt nào cũng có lý do trong `zero.log`. Tắt ngoài ý muốn thì lần mở sau có một dòng chuông. Tắt theo Windows (đăng xuất, tắt máy) thì chỉ ghi nhật ký. `man-hinh.log` giữ chữ Zero in ra ở lần chạy gần nhất.
- Người canh chạy bằng Python gốc của máy và chỉ dùng thư viện có sẵn, nên cập nhật thay mã và `.venv` lúc nào cũng được. Đổi bản thì người canh nghỉ, `Zero.cmd` của bản trên đĩa mở người canh mới.
- `Zero.cmd` trước 25/12/2026 là vòng lặp chờ ở byte 294. Tệp mới đặt một dòng lệnh đúng ở byte đó, vì cập nhật thay tệp ngay dưới vòng lặp đang chạy. Đừng đổi phần đầu tệp khi còn máy chạy bản cũ.
- Chạy tay để viết code: `uv run python -m zero --goc <thư mục> --cong <cổng>`, không có người canh. Thử thật: `uv run python dung/thu_canh.py <cổng>` (chừng sáu phút).

## Để sau
Gọi thoại trên trang web từ điện thoại cần https: vào bằng Tailscale hay tên miền ở trang Dùng từ xa, địa chỉ mạng nhà thì không được.
Code cũ nằm ở nhãn git `truoc-khi-cat-22-12`.

**Ứng dụng chạy bằng câu lệnh mở lại ở mỗi lượt có dùng tới nó.** Đo 24/12/2026 với ứng dụng mở mất 8 giây: câu không dùng tới nó vẫn 3 giây (trước đây chờ thêm 7,5 giây). Chưa giữ mở sẵn giữa các lượt, vì ứng dụng chỉ cho
một chỗ đăng nhập (Zalo) dễ bị đá ra, và hai hội thoại sẽ dùng chung trạng thái.

## Đường web (giao kèo giữa `zero/` và `web/`)
JSON UTF-8. Lỗi: mã 4xx/5xx, thân `{"loi": "câu tiếng Việt nói rõ lý do", "cach_sua": "..."|null}`. 401 là chưa đăng nhập.
Bánh `zero_phien`, HttpOnly, SameSite=Lax, 90 ngày. Bộ não đang dùng gửi ở tiêu đề `X-Bo-Nao` (trống thì bộ não đầu tiên của người đó).

| Đường | Vào | Ra |
|---|---|---|
| GET `/api/toi` | | `{lan_dau: true}` khi chưa có ai; 401; hoặc `{nguoi:{ma,ten,la_chu}, bo_nao:[{ma,ten}], claude:{san_sang, loi}}` |
| POST `/api/lan-dau` | `{ten, mat_khau, ten_bo_nao}` | như `/api/toi`, đã đăng nhập luôn |
| POST `/api/dang-nhap`, `/api/dang-xuat` | `{ten, mat_khau}` | như `/api/toi` |
| GET `/api/hoi-thoai?tim=` | | `[{ma, ten, luc, dang_chay}]`, mới nhất trước |
| POST `/api/hoi-thoai` | | `{ma}` |
| PATCH, DELETE `/api/hoi-thoai/{ma}` | `{ten}` | `{}` (xoá là ẩn, `POST /api/hoi-thoai/{ma}/lay-lai` lấy lại) |
| GET `/api/hoi-thoai/{ma}` | | `{ma, ten, tin:[Tin], the:[The]}` |
| POST `/api/hoi-thoai/{ma}/tin` | `{chu, tep:[duong_dan]}` | `{tin_nguoi: Tin, tin_zero: Tin}`, lượt chạy ở nền |
| GET `/api/tin/{ma}/dong?tu=N` | | NDJSON, phát lại từ sự kiện N rồi chạy tiếp tới khi xong |
| POST `/api/tin/{ma}/dung` | | `{}` |
| POST `/api/tin/{ma}/sua` | `{dung_la, khi_nao?}` | `{bai_hoc: BaiHoc, tin_zero: Tin}` (Zero trả lời lại) |
| POST `/api/tin/{ma}/thu-lai` | | `{tin_zero: Tin}`: trả lời lại câu bị lỗi hay bị dừng, không ghi thêm tin của người |
| POST `/api/the/{ma}` | `{dong_y: bool}` | `{}` |
| POST `/api/tep` | multipart `tep` | `{duong_dan, ten, co}` |
| GET `/api/tep?duong_dan=` | | tệp trong `tep/` của bộ não |
| GET, POST `/api/ket-noi` | `{dan_vao, ten?, bi_mat?:{TÊN: giá trị}}` | `KetNoi` đã nối thử; dán JSON nhiều máy chủ thì trả danh sách. Tên khác kèm khoá khác là tài khoản mới |
| PATCH, DELETE `/api/ket-noi/{ma}` | `{bat?, bi_mat?, ten?}` | `KetNoi` |
| POST `/api/ket-noi/{ma}/tai-khoan` | `{ten}` | `KetNoi` mới của cùng dịch vụ |
| POST `/api/ket-noi/{ma}/dang-nhap` | `{client_id?, client_secret?}` | `{url}` trang của hãng |
| GET `/api/ket-noi/dang-nhap/ve` | `state, code, iss, error` | trang HTML nhỏ, không cần đăng nhập Zero |
| GET `/api/ung-dung/kho`, POST `/api/ung-dung/kho/{ma}` | `{khoa?, ten?}` | danh sách mục / `KetNoi` |
| GET `/api/ung-dung/hinh/{ma}`, `/api/ket-noi/{ma}/hinh`, `/api/ung-dung/hinh-theo-ten/{ten gọn}` | | logo, chỉ dùng trong thẻ `img`; 204 là chưa có. `KetNoi` mang `hinh` (địa chỉ, trống là không có) và `hinh_cho` (đang tìm) |
| POST `/api/ket-noi/{ma}/thu` | | `KetNoi` |
| PATCH `/api/ket-noi/{ma}/cong-cu/{ten}` | `{hoi_truoc}` | `{}` |
| GET `/api/bai-hoc`; PATCH, DELETE `/api/bai-hoc/{ma}` | `{khi_nao?, dung_la?, bat?, giu?}` | `[BaiHoc]` / `BaiHoc` |
| POST `/api/bai-hoc/{ma}/thu` | | `{dat, tra_loi, vi_sao}` (chạy model thật, có thể mất một phút) |
| GET, PATCH `/api/model` | `{muc?, nang?, thu_tu?}` | chỉ Chủ; máy đầu trong `thu_tu` là model chính, đổi máy chính thì thử trước |
| PATCH `/api/model/{may}`; POST `/api/model/{may}/thu` | `{bat?, model?, khoa_moi?}` | cả khối như trên, không bao giờ trả khoá; `thu` trả `{goi, json, ms, loi}` |
| GET `/api/model/openrouter/ds?tim=` | | model công khai gọi được công cụ và trả được khuôn JSON |
| POST `/api/bai-hoc/{ma}/lay-lai` | | `{}` (xoá bài học là ẩn, đường này lấy lại) |
| POST `/api/bai-hoc/thu-het` | | `ThuHet`: chạy thử mọi bài đang bật, ở nền |
| GET `/api/hoc` | | `{tuan:[{tu, tra_loi, sua}], nhac:{cu, moi}\|null, de_xuat:[DeXuat], thu_het: ThuHet\|null}` |
| POST `/api/de-xuat/{ma}` | `{nhan: bool}` | `{}` |
| GET, POST `/api/nguoi`; DELETE `/api/nguoi/{ma}` | `{ten, mat_khau, ten_bo_nao}` | chỉ Chủ; mỗi người một bộ não riêng |
| POST `/api/mat-khau` | `{cu, moi}` | `{}` |

- `Tin`: `{ma, vai:"nguoi"|"zero", chu, buoc:[Buoc], trang_thai:"dang"|"xong"|"loi"|"dung", loi, ms, luc, tep:[], tra_loi_cho, kiem, bai_hoc:[BaiHoc + lan]}`;
  `lan` là 0 khi vừa nhớ, từ 1 trở lên là bài cũ bị nhắc lại lần thứ mấy
- `Buoc`: `{ma, ten, nhan, tham_so, ket_qua, trang_thai:"dang"|"xong"|"loi"|"tu_choi"}`; `tu_choi` là người không bấm Đồng ý; `nhan` là câu người đọc được ("Đọc bang-gia.xlsx").
- `The`: `{ma, tin, buoc, nhan, cong_cu, tham_so, trang_thai:"cho"|"dong_y"|"khong"|"het_han"}`
- `KetNoi`: `{ma, ten, kieu, dia_chi, bat, trang_thai:"tot"|"loi"|"can_khoa"|"dang_nhap", loi, cach_sua, can_khoa:[tên], o_khoa:[tên], nhan:{tên: chữ}, dich_vu, goi_luc, goi_loi, dang_nhap:{da_vao, dang_cho, can_ma, ve}|null, cong_cu:[{ten, mo_ta, hoi_truoc}]}`
- `BaiHoc`: `{ma, khi_nao, dung_la, sai_gi, cau_hoi, bat, luc, tai_pham, lan_thu:{dat, luc, vi_sao}|null}`
- `ThuHet`: `{dang, tong, xong, dat, loi}`; `DeXuat`: `{ma, kieu:"bai_hoc"|"code", trang_thai:"cho"|"nhan", bai_hoc, bai_cu, vi_sao, khi_nao, dung_la, yeu_cau, luc}`
- Sự kiện NDJSON, mỗi dòng có `n` tăng dần: `{kieu:"chu", them}`, `{kieu:"buoc", buoc}`, `{kieu:"the", the}`, `{kieu:"nho", bai_hoc}`,
  `{kieu:"kiem", trang_thai:"dang"|"viet_lai"}` (đang soát, đang viết lại; `ngo` là các cụm đang ngờ, trang gạch chân; bản đã sửa đến ở `chu_sua` kèm `sua`, từng chỗ {cu, moi}),
  `{kieu:"ten", ten}` (tên hội thoại), `{kieu:"xong", tin}` là dòng cuối, kể cả khi lỗi hay dừng.

Làm rõ, không đổi bảng trên:
- `luc` là ISO 8601 có múi giờ. `ms` là mili giây.
- `n` bắt đầu từ 1. `tu=N` phát các sự kiện có `n >= N`, trống là phát từ đầu. Phát từ đầu dựng lại trọn câu trả lời:
  tin vừa gửi có `chu` rỗng và `buoc` rỗng, chữ và bước đến từ luồng. `xong.tin.chu` là bản cuối, thắng chữ đã gom.
- Sự kiện `buoc` và `the` phát lại cùng `ma` khi đổi trạng thái: thay cái cũ.
- Mở một cuộc đang có câu chạy: tin đó mang sẵn chữ, bước, tiến độ lúc này, và `tiep: {den, gom, y, kiem}`. Trang bày một lần rồi nghe `?tu=den+1`, không kể lại từ đầu dù việc dài bao nhiêu.
- Gửi tin khi hội thoại đang có lượt chạy thì tin mới xếp hàng, chạy ngay sau.
- `can_khoa` là tên ô phải điền, gửi lại nguyên tên đó trong `bi_mat`. Ứng dụng chỉ thiếu mã đăng nhập có `can_khoa: ["Authorization"]`, dán mã trần cũng được.
- GET `/api/tep` nhận thêm `bo_nao=` trên địa chỉ, cho thẻ ảnh và liên kết không gửi được tiêu đề. `duong_dan` tính từ `tep/`.
- `BaiHoc` có thêm `nguon`: `"nguoi"` là lời người dùng, áp ngay; `"ai"` là bản nháp model tự rút ra, `bat: false`, bật lên mới dùng.
- `/api/nguoi` trả `{ma, ten, la_chu, luc, bo_nao:[{ma, ten}]}`.

Trang tĩnh: `/` trả `web/index.html`, tệp khác dưới `/web/`. `trang_tinh.py` gắn dấu nội dung (`?v=`) vào địa chỉ mọi tệp JS, CSS của trang gốc nên trình duyệt giữ mãi, đổi tệp là đổi dấu; mã trong `web/` vẫn viết đường dẫn trơn, `importmap` dịch. Một trang, bốn chỗ: Trò chuyện, Ứng dụng, Bài học, Cài đặt.

## Lấy gì từ Agent Harness 2.0 (câu 312)
Bản chữ: `tai-lieu/nguyen-ly-2-0-ban-word.md`. Tham khảo phần chất lượng; bỏ qua mảng B2 và các điều an toàn. Hai quy tắc của nó giữ cho Zero gọn:
chỉ thêm một cơ chế khi có lỗi thật đòi nó (Q6), và cơ chế không tự trả được phí thì bỏ (Q7).

| Điều 2.0 | Zero làm thế nào | Khi nào |
|---|---|---|
| Q1 sửa ở tầng thấp nhất; Q2 script trước, AI sau | Thứ code kiểm được thì không viết thành lời dặn | luôn |
| B1.c1 giao việc đủ phần, phần ổn định xếp trước | Lời dẫn: cách làm, bài học, rồi mới tới ngày giờ và câu hỏi | bản chat |
| B1.3 mơ hồ thì hỏi; không nói "không có" trước khi tra | Trong lời dẫn, có ca đo | bản chat |
| B1.6 kết quả dài có trần, phần còn lại ra tệp | Kết quả công cụ quá dài lưu thành tệp trong `tep/`, báo đường dẫn | bản chat |
| B4.3, B4.c2, B4.c4 mỗi lượt một vết, giữ đầu vào để chạy lại | `tin` giữ thêm: model, bản Claude Code, token, bài học đã nạp, loại lỗi (model, Zero, mạng) | bản chat |
| B5.4 chỉ học từ nguồn tin cậy | Lời người dùng sửa thì áp ngay. Điều AI tự rút ra chỉ là nháp, người bấm nhận mới dùng | bản chat |
| B3.1, B3.2, B3.5 kiểm trước khi giao, code trước, model khác sau | Bộ kiểm câu trả lời: nói "đã làm" thì phải có bước chạy được làm chứng; tệp nhắc tới phải có thật; số phải có trong dữ liệu đã đọc. Trượt thì Zero tự sửa một lần, vẫn trượt thì nói rõ cho người | đợt 2, ngay sau bản chat |
| B5.5, B5.c7 lỗi thành ca kiểm, đỏ trước, xanh sau | Mỗi lần sửa thành một ca; nút Thử lại; bộ ca chạy khi đổi lời dẫn hay model | đợt 2 |
| B5.6 lỗi lặp lần ba phải thành phép kiểm bằng code | Đếm lần tái phạm của từng bài học; lần ba thì báo và soạn đề xuất sửa | đợt 2 |
| B4.c8 đo tỷ lệ người phải sửa | Số lần sửa trên 100 câu trả lời, theo tuần, hiện ở trang Bài học | đợt 2 |
| B5.c3, B5.c4 việc lặp thành script, dọn lời dặn thừa | Việc làm lần ba thì đề nghị lưu thành cách làm sẵn; bài học lâu không dùng thì đề nghị bỏ | đợt 3 |
| N1.c3 việc lớn làm theo từng mục, tiến độ nằm trong sổ | Việc dài nhiều phiên | đợt 3 |

## Đợt 2: kiểm trước khi giao, và học có đo (đã làm 22/12/2026)
**Dữ liệu.** `tin.kiem` (JSON): `{ket_qua: "dat"|"da_sua"|"con_nghi"|"bo_qua", dieu: [{loai, chi_tiet}], ms, model, truoc?}`; `model` trống là chỉ code
kiểm, `truoc` là bản đầu trước khi viết lại. `tin.bi_sua`: người đã phải sửa câu này. `tai_pham`: bai_hoc, tin (câu trả lời lại), loi (lời nhắc), luc.
`de_xuat`: bai_hoc, kieu, noi_dung, trang_thai (cho|nhan|bo).

**`zero/kiem.py`**: sáu phép, hàm thuần, trả điều nghi hoặc trống. Bắt nhầm thì người dùng phải chờ thêm một lượt soát, nên phép nào cũng viết hẹp.
1. `noi_xong`: nói đã gửi, đã lưu, đã xoá, đã nhớ... mà không có bước đúng loại nào làm xong. Bước báo xong mà kết quả là câu lỗi thì tính là hỏng.
2. `hua_suong`: hứa sẽ làm rồi báo lại, trong khi lượt đã hết và không có gì chạy nền.
3. `tep_khong_co`: đưa liên kết hay tên tệp là kết quả của mình mà tệp không có.
4. `so_la` (cùng `zero/so_lieu.py`): số không có trong dữ liệu và không tính ra được; phép tính viết rõ mà sai; dòng Tổng trong bảng không khớp.
   Bảng từ ba cột số trở lên, hay số tra trên mạng, thì "không tính ra được" không nói lên điều gì: chỉ nghi số chép lệch một chữ số.
5. `giau_loi`: có bước hỏng hay bị từ chối mà câu trả lời không nhắc, và không có bước sau làm lại được.
6. `khong_tim`: nói không có, không thấy đơn, lịch, tệp, email... mà lượt chưa tra ở đâu. Phép này chạy sớm hơn, ở `truoc_giao`, để model tra thật rồi mới soát.

Bộ lượt mẫu có nhãn: `bai/ca_kiem.py`. `uv run python bai/test_kiem.py` in bảng bắt trúng, bỏ sót, bắt nhầm. Gặp câu bắt nhầm hay bỏ sót thật thì thêm
nó vào đó trước, rồi mới sửa phép.

**Luồng (`zero/soat.py`).** Lượt xong, code kiểm ngay. Sạch và không ghi gì thì giao luôn, không gọi thêm model. Có điều nghi, hoặc lượt đã ghi hay gửi
thứ gì, thì model khác đọc câu hỏi, bài học, các bước thật và câu trả lời, rồi kể từng chỗ sai kèm câu trích và căn cứ. Chỗ không dữ liệu nào nói ngược
(`khong_kiem_duoc`) thì bỏ, chữ của bài giữ nguyên. Người soát cũng được đưa các mục của lời dẫn chung nói về trang Zero (nút Lấy lại, thẻ, chuông), thẻ đã
hiện cho câu hỏi này, tệp vừa đổi hay xoá, và câu trả lời trước của cùng câu hỏi. Còn chỗ sai thì Zero viết lại đúng một lần, ở một lượt
chỉ có Read, Glob, Grep và không nối ứng dụng nào, nên không làm trùng việc được. Soát lại lần nữa; vẫn không đạt thì câu trả lời kèm một dòng nói rõ
chỗ chưa chắc. Soát hỏng, quá lâu, bấm Dừng hay Zero tắt ngang thì câu trả lời đầu vẫn được giao (`bo_qua`).
Soát chạy ngoài hàng đợi của cuộc: câu kế bắt đầu ngay (trừ Telegram, nơi câu trả lời chỉ gửi đi sau khi soát). Lượt viết lại rẽ nhánh từ phiên Claude (`--fork-session`), không ghi vào
phiên đó; câu kế được kể lại chỗ đã sửa (`_da_sua_sau_do`). Trên trang việc này chỉ có một tên: "soát".

**Model (`zero/mang/model.py`, động cơ ở `dong_co.py`, `dc_codex.py`, `dc_api.py`).** Bốn máy phát cùng một loại sự kiện: Claude Code, ChatGPT qua Codex, Claude API, OpenRouter.
Ba máy sau dùng chung `hop_cong_cu.py`: công cụ của Zero, ứng dụng đang nối, đọc ghi tìm tệp, và lệnh máy nếu là Chủ, lời gọi nào cũng qua `quyen.hoi_quyen`. Codex bị tắt hết công cụ sẵn.
Máy chưa qua bài đo (gọi công cụ, trả đúng khuôn JSON) thì không được giao loại việc đó. Máy chính nghỉ: câu trong chat và việc nhẹ sang máy kế ngay, việc nặng đợi hoặc hỏi bằng thẻ
`doi_model`. Chỉ Claude Code giữ phiên, máy khác nghe kể lại hội thoại. `tin.vet` ghi thêm `dong_co`, `muc`, `thay`.

**Học có đo (`zero/tien_bo.py`).** Lời sửa trùng một bài đang bật (so chữ trước, giống một phần hoặc cùng câu hỏi mới hỏi model) thì ghi là bài đó bị nhắc
lại, không đẻ thêm bài; lời nhắc mới nhất vào thẳng lời dẫn. Đủ ba lần kể từ đề xuất trước thì Zero soạn đề xuất: viết lại bài học (bấm nhận là thay),
hoặc yêu cầu viết code (lưu lại, Zero không tự sửa code của mình). Trang Bài học có nút chạy thử tất cả, lời nhắc khi model hay bản Claude Code khác lần
chạy trước, và số câu phải sửa trên 100 câu theo tuần, tính theo tuần của câu trả lời; tuần dưới 20 câu không tính tỷ lệ.

## Đợt 3: việc theo lịch, Telegram, việc lặp thành cách làm sẵn, việc dài (câu 313)
Ba phần, làm lần lượt vì cùng sửa `luot.py`. Phần nào xong thì dùng được ngay phần đó.

### 3A. Chuông, thẻ bấm muộn, việc theo lịch (đã làm 22/12/2026)
**Chuông.** Bảng `bao`: nguoi, tieu_de, chu, hoi_thoai, tin, loai (`ket_qua`|`nhac`|`can_quyet`|`hong`), da_doc, luc. Biểu tượng chuông trên đầu trang có số
chưa đọc, bấm một dòng thì mở đúng câu đó. Hàm `bao.gui(...)` là cửa duy nhất; phần 3B cắm Telegram vào đó. Telegram chỉ nhận `nhac`, `can_quyet`, `hong` (câu 24, 67).

**Thẻ bấm muộn.** Đủ mười phút không ai bấm thì lượt kết thúc và nói rõ đang chờ bấm, nhưng thẻ còn bấm được trong 24 giờ, kể cả sau khi Zero mở lại. Bấm Đồng ý lúc
đó thì Zero chạy một lượt nối tiếp trong cùng hội thoại, đúng công cụ và đúng tham số đã hiện được đi qua một lần, không hiện thẻ lại. Bấm Không thì ghi là không làm. Quá hạn thì trang nói "Chưa ai bấm nên Zero chưa làm", nút Làm lại (`/the/{ma}/mo-lai`) bày lại đúng thẻ đó thêm 24 giờ, không tự làm.

**Thẻ gửi tin, gửi thư** (`mang/the_gui.py`, `web/js/the-gui.js`): lời gửi đi nằm trong ô sửa được, nút là Gửi. Trang gửi kèm nguyên chữ đang hiện, máy chủ chỉ nhận các ô chữ của chính thẻ đó, nên thứ chạy đúng là thứ vừa hiện. Người nhận, số tiền, mã chỉ để đọc;
công cụ có ô tiền thì không phải thẻ loại này. Bước ghi `nguoi_sua`, bản Zero soạn nằm ở nhật ký, model được nói bản nào đã đi. Sửa ở thẻ `xin_phep` mà model gửi khác bản đó thì hiện thẻ của chính lời sắp gửi.

**Việc.** Bảng `viec`: nguoi, ten, loi_giao, kieu (`nhac`|`lam`), lich (JSON), lan_toi, bat, hoi_thoai, gui_cho (``|`nguoi_nha`|`khach`), mau, bam_lien (số lần bấm
đúng liền nhau), tu_chay, luc. Bảng `lan_chay`: viec, tin, hen_luc, luc, trang_thai, loi.
- `lich`: `{kieu:"mot_lan", luc}`, `{kieu:"ngay", gio}`, `{kieu:"tuan", thu:[0..6], gio}`, `{kieu:"thang", ngay, gio}`, `{kieu:"moi", phut}` (ít nhất 5). Giờ máy.
  Tháng không có ngày đó thì chạy ngày cuối tháng. `lan_toi` tính bằng code, không để model tính.
- Đặt bằng lời trong chat: công cụ `dat_viec`, `xem_viec`, `sua_viec`, `bo_viec`. Lời dẫn dặn: việc có giờ thì đặt việc, không hứa suông, không dùng lịch của Windows.
  Trả lại câu có thứ, ngày, giờ của lần chạy tới để người dùng thấy hiểu đúng chưa. Phép kiểm `hua_suong`, `noi_xong` biết các công cụ này.
- `nhac` không gọi model: tới giờ thì hiện đúng câu đã dặn. `lam` chạy một lượt thường trong hội thoại riêng của việc đó, phiên Claude mới mỗi lần, kèm kết quả
  lần trước. Có kiểm trước khi giao như mọi lượt. Lỗi mạng hay Claude quá tải thì thử lại một lần sau 10 phút; vẫn hỏng thì báo `hong`.
- Zero tắt lúc tới giờ thì lúc mở lại chạy bù đúng một lần và nói là chạy trễ; việc `moi` thì bỏ qua, chờ lần sau. Một việc không chạy chồng lên chính nó.
- **Gửi ra ngoài trong việc theo lịch** (câu 279, 296, 300, 302): công cụ gửi, đăng, tạo, sửa ở ứng dụng, và lệnh máy điều khiển cửa sổ hay gửi đi, đều hiện thẻ.
  Đủ năm lần bấm Đồng ý liền nhau thì hỏi có cho tự chạy không. Bấm Không, người sửa câu trả lời, hay lượt hỏng thì đếm lại từ đầu và về bấm tay. `gui_cho=khach` chỉ
  tự chạy khi chữ gửi đi khớp `mau` (chỉ khác ở ô `{...}`); không khớp thì vẫn hiện thẻ. Tiền chi ra và xoá hẳn thì luôn hiện thẻ. Việc chỉ đọc thì tự chạy ngay.
- Trang **Việc**: mỗi dòng có tên, lịch bằng lời, lần tới, kết quả lần gần nhất, công tắc, Chạy ngay, Sửa, Xoá (lấy lại được). Có ô tạo bằng một câu, câu đó đi vào chat.
- Cài đặt có công tắc **Mở cùng Windows** (chỉ Chủ), vì Zero tắt thì không có việc nào chạy. Mở cùng máy thì không bật trình duyệt.

Đường web thêm: GET `/api/bao`; POST `/api/bao/doc` `{ma?}`; GET, POST `/api/viec`; PATCH, DELETE `/api/viec/{ma}`; POST `/api/viec/{ma}/chay`, `/lay-lai`; GET, POST
`/api/khoi-dong` `{bat}`. `The.trang_thai` thêm `cho_muon`.

**Lúc làm chốt thêm.**
- Code: `lich.py` (tính giờ, thuần), `theo_lich.py` (đặt, canh giờ, năm lần bấm), `bao.py` (chuông), `khoi_dong.py` (lối tắt trong thư mục Startup).
  Canh giờ ngó đồng hồ 2 giây một lần. Nhận một lần chạy là một giao dịch: ghi `lan_chay` và dời `lan_toi` cùng lúc, nên tắt máy lúc nào cũng không chạy hai lần.
- Thẻ giữ nguyên tham số đã duyệt (mã hoá, cột `du`) và cờ `da_chay`. Lượt nối tiếp gọi đúng công cụ đó thì code thay tham số bằng bản đã duyệt, dùng được một lần. Lượt
  nối tiếp hỏng trước khi kịp dùng thì Thử lại chạy tiếp, không phải bấm Đồng ý nữa. POST `/api/the/{ma}` trả `tin_zero` khi bấm muộn, bấm lần hai nhận 409.
- 3B cắm vào: `bao.gui` trả đúng dòng chuông vừa ghi (có `the` khi cần bấm), `await luot.bam(bo_nao, nguoi, ma_the, dong_y)` nhận bấm từ bất cứ đâu.
- Thẻ của việc theo lịch lên chuông ngay, không đợi hết mười phút. Thẻ trong chat thì lên chuông khi quá mười phút.
- Kết quả mở đầu bằng "Không có gì mới" thì không lên chuông, để việc theo dõi không làm ồn.
- Zero tắt giữa lúc việc đang chạy: chưa làm đổi thứ gì thì mở lại là làm lại một lần, đã gửi hay ghi rồi thì chỉ báo `hong`.
- Đổi lời giao, người nhận hay câu mẫu thì đếm lại năm lần bấm; đổi giờ thì không.
- GET `/api/bao?hoi_thoai=` trả `chua_doc`, `ds`, `dau`. `dau` đổi là hội thoại đang mở có tin hay thẻ mới, trang đọc lại.
- Biến môi trường cho bài kiểm: `ZERO_DOI_BAM` (giây đợi bấm), `ZERO_KHOI_DONG` (thư mục đặt lối tắt).

### 3B. Telegram
Mỗi bộ não một bot riêng (câu 25). Người dùng tạo bot ở BotFather, dán token vào trang Ứng dụng; Zero gọi thử, nói tên bot. Token mã hoá như ứng dụng khác. Bot đang được
chương trình khác dùng (Telegram báo 409, hay đang có webhook) thì từ chối và bảo tạo bot mới, để không giành bot của Javis.
- Gắn người: trang đưa đường dẫn `t.me/<bot>?start=<mã một lần, 10 phút>`; bấm Start là xong. Người chưa gắn nhắn vào thì bot trả một câu "bot riêng", không gọi model.
- Nhắn chữ, ảnh, tệp, video vào; tệp Zero làm ra mà câu trả lời có dẫn thì bot gửi kèm. Cùng hội thoại với trang web: `/moi` mở cuộc mới, `/cuoc` chọn trong mười cuộc
  gần nhất, `/dung` dừng, `/viec` xem việc theo lịch. Nhắn liền nhiều tin, gửi một album thì gom thành một câu.
- Lúc làm có một tin tiến độ im lặng, sửa tại chỗ theo bước đang chạy, xong thì thay bằng câu trả lời (câu 171). Câu dài thì cắt ở chỗ xuống đoạn. Bảng thành dòng đọc được.
- Thẻ hiện thành nút Đồng ý, Không. Thẻ từ trang web chờ quá một phút thì cũng gửi sang Telegram; bấm ở đâu thì nơi kia đổi theo. Dưới câu trả lời có nút Sửa: nhắn lời đúng, thành bài học.
- Mất mạng thì tự nối lại, không trả lời hai lần cho một tin, không mất tin gửi lúc Zero tắt.
Thử bằng máy chủ Telegram giả (`ZERO_TELEGRAM`), không gọi Telegram thật.

Làm xong 22/12/2026. Mã ở `telegram.py` (gọi API, nối, gắn, hàng đợi), `tg_bot.py` (bốn vòng của mỗi bot), `chu_tg.py` (định dạng, cắt tin). Chỗ khác hoặc rõ hơn thiết kế:
- Nối bot mất chừng 25 giây: Zero giữ máy một lượt để xem có chương trình khác gọi lại không. Đang dùng mà bị trùng thì thôi nghe, trang và chuông báo, có nút Nối lại.
- Gắn người bằng đường dẫn hoặc gõ mã tám số cho bot, để gắn được khi trang mở trên máy tính. Không có mã QR.
- Tin tới ghi vào `tg_den` cùng giao dịch với vị trí đọc; câu trả lời xếp vào `tg_di` cùng giao dịch với tin trả lời. Lượt bị cắt lúc tắt Zero thì mở lại làm tiếp, trừ khi
  đã có bước gửi, ghi: lúc đó báo lỗi kèm nút Thử lại. Khe hở còn lại: Telegram nhận rồi mà Zero tắt ngay trước khi kịp ghi thì đúng đoạn đó có thể tới hai lần.
- Thêm `/huy` (thôi sửa) và `/giup`. Nút Sửa có hạn 30 phút. Các tin gửi cách nhau quá 8 giây là hai câu. Tin thoại và nhóm: xem mảng `giong_noi` ở Đợt 4. Tệp vào tối đa 20 MB, ra tối đa 50 MB.
- Việc theo lịch có ô "Báo kết quả qua Telegram" (`qua_telegram`); dặn bằng lời cũng được. Bật thì cả câu trả lời và tệp tới điện thoại, không chỉ dòng tóm tắt.
- Đường web: GET, POST, DELETE `/api/telegram`; POST `/api/telegram/thu` (nối lại), `/api/telegram/ma`; DELETE `/api/telegram/nguoi/{ma}`. GET `/api/bao` thêm `dau_ds`, đổi là danh sách cuộc có gì mới.

### 3C. Việc lặp thành cách làm sẵn, việc dài làm theo mục
**Tệp văn phòng cho mọi người.** Người không phải Chủ không có lệnh máy nên có ba công cụ riêng, chỉ chạm tệp trong thư mục làm việc: `doc_tep` (xlsx, csv, docx, pptx ra chữ,
kèm tên trang tính, số dòng, công thức; dài thì đọc từng phần), `ghi_bang` (tạo hoặc sửa xlsx: ô, dòng, công thức, định dạng cơ bản), `ghi_van_ban` (docx từ markdown).
Sửa xlsx là vá đúng ô trong XML nên phần khác giữ nguyên. Tệp chưa lưu sẵn kết quả công thức thì Zero tự tính (`cong_thuc.py`), hàm lạ thì nói là chưa tính được.
Chưa làm: xoá hay chèn dòng giữa bảng, thay chữ trong docx có sẵn.

**Cách làm sẵn.** Bảng `cach_lam`: ten, khi_nao, cac_buoc, trang_thai (`nhap` đang hỏi, `dung`, `tat`, `khong` là đừng hỏi nữa), so_lan. Không kèm kịch bản: các bước gọi công cụ có sẵn.
Nói "lưu cách làm này" thì lưu và dùng ngay. Sau mỗi câu trả lời có dùng công cụ, ở nền: so chữ và công cụ với việc cũ 120 ngày; đủ ba việc giống mới nhờ model xét có cùng loại không và
soạn nháp từ các bước đã chạy thật, rồi hỏi một lần dưới câu trả lời, trên Telegram nếu việc tới từ đó. Lời dẫn chỉ có tên và khi nào dùng; nội dung lấy bằng `mo_cach_lam`, luôn kèm
câu nhắc: đây là ghi chép, gửi, tiền, xoá vẫn theo luật chung. Dùng cách làm mà người phải sửa thì lời sửa vào chính cách làm đó, không thành bài học. Xem, sửa, tắt, xoá ở trang Bài học.

**Việc dài.** Bảng `viec_dai`, `muc`. Việc nhiều mục phải mở riêng từng mục (khoảng tám trở lên) thì Zero gọi `chia_muc`, ghi từng mục bằng `xong_muc` kèm kết quả. Cả việc là một câu trả lời,
bên trong nối nhiều phiên Claude mới, mỗi phiên tám mục, mang theo lời giao, quy ước đã chốt và các mục của phiên đó. Không có bước làm chứng thì mục không tính là xong. Mục hỏng hai lần thì
bỏ qua và nêu tên lúc báo. Hai phiên liền không thêm mục nào thì dừng và báo. Hết hạn mức mà Claude nói giờ có lại thì hẹn đúng giờ đó; không nói giờ, hay mất mạng, thì chờ 1, 5, 15 phút rồi thử lại, tối đa một ngày. Tắt rồi mở thì làm tiếp từ mục dở.
Dừng thì giữ phần đã xong; "làm tiếp" hay nút Làm tiếp mở tiếp trong câu trả lời mới. Trang và Telegram hiện một thanh tiến độ.
Số mục trên trang là `xong` trong sổ cộng `ghi`: mục mà một bước ghi nêu đích danh đã chạy xong và Zero đã sang mục khác (`viec_dai.xem_buoc`), vì model hay làm cả đợt rồi mới gọi `xong_muc` một lần. Báo cáo, phiên sau và lúc dừng chỉ tin `xong`.

## Đợt 4: đủ tính năng, theo Agent Harness 2.0 (câu 314, 24/12/2026)
Đích: Zero thay được Javis ở mọi việc anh đang dùng, và ít mắc các lỗi thường gặp của LLM hơn. Phần an toàn (S1 tới S12, mảng B2) để sau; năm thứ bảo vệ ở đầu tệp giữ nguyên.

### Khung cắm
Tính năng mới là một mảng: `zero/mang/<ten>.py` + `web/js/mang/<ten>.js` + `web/mang/<ten>.css` + `bai/test_<ten>.py`. Mảng tự khai bảng, đường web, công cụ, lời dẫn, việc nền; khung
ở `zero/mang/__init__.py` và `web/js/mang.js` nhặt lấy. Bỏ tệp là bỏ tính năng (D9). Chỉ sửa tệp lõi khi khung thiếu chỗ cắm, và lúc đó thêm chỗ cắm chứ không viết tính năng vào lõi.
Bảng của mảng nâng cấp theo số bước riêng, nên hai mảng làm song song không đụng nhau. Bước đã giao thì không sửa, chỉ thêm bước sau.

### Tra trước cho câu hỏi hằng ngày (`zero/tra_truoc.py`)
- Câu hỏi ngắn khớp một mẫu (khách đang đợi, đơn phải giao, hôm nay có gì, doanh thu, công nợ, giá) thì Zero gọi luôn đúng công cụ model vẫn gọi, trước khi hỏi model. Kết quả ghi thành bước thật và đi kèm câu hỏi, không vào lời dẫn, nên bộ nhớ đệm của lời dẫn không đổi.
- Doanh thu, công nợ, bảng giá: chọn tệp bảng theo tên, đúng tháng đang hỏi, bỏ tệp ghi "cũ", "nháp", "mẫu". Chỉ có tệp của tháng khác thì không đưa. Đang nối ứng dụng thì dặn model số ở đó mới hơn.
- Không khớp mẫu nào, trí nhớ và Wiki cũng không có gì kèm, thì chỉ kể tên tối đa sáu tệp gần câu hỏi. Dò tên quá 0,6 giây hay mở quá 2 giây thì bỏ, model tra như thường. Việc nền, câu kèm tệp thì không tra trước.
- `xem_khach` trả luôn hồ sơ, đơn, các tin gần nhất của khách đang đợi; `xem_don` đọc sổ đơn và lịch. Trước đó mỗi khách là một lần gọi.
- Câu trả lời có dòng `## Xem thêm` thì trang chat gập phần sau dòng đó. Chép, đọc to, Telegram lấy chữ gốc nên vẫn đủ.
- Đo bằng model thật, xen kẽ hai bản: `uv run python dung/do_chu_dau.py <cổng> [cổng khác]`. Ngày 27/12/2026, tám câu, mỗi câu năm lần, Opus 5.6 mức cao, máy có người khác dùng: chữ có ích đầu tiên 11,8 giây còn 4,0; xong 17,8 còn 7,0. Bộ đề 22/22 trước và sau.

### Hiểu đúng, làm đủ, không quay vòng (`zero/mang/lam_ro.py`, `zero/vong.py`)
- `hoi_lai`: một câu, hai tới bốn nút, mỗi lượt một lần. Bấm nút là gửi một tin thường. Việc theo lịch, bản chạy thử và việc dài không có ai ngồi đó nên tự chọn và nói rõ đã hiểu thế nào.
- `ghi_yeu_cau`, `danh_dau`: câu từ ba phần trở lên. Phần ghi, gửi chỉ tính khi có bước đúng loại làm xong. Còn sót thì nhắc làm nốt một lần trong cùng phiên, vẫn sót thì code ghi "Phần chưa xong" vào câu trả lời.
- Claude Code báo từng bước qua móc HTTP `/api/moc/<chìa của lượt>`, trước khi model thấy kết quả. Kết quả ứng dụng quá 25.000 chữ thì model nhận đoạn đầu, đoạn cuối và đường dẫn bản đủ.
- Đếm lặp: cùng công cụ, cùng tham số, cùng kết quả. Cách quãng quá 20 giây, vừa gọi `doi`, hay vừa ghi được thứ gì thì đếm lại; riêng lỗi y hệt thì đợi vẫn đếm tiếp. `doi` có trần một phút mỗi lượt.

### Nhiều bộ não (`zero/mang/bo_nao.py`)
- Sổ chung thêm `bo_nao.thu_muc` (thư mục có sẵn trên máy, trống là `tep/`), `bo_nao.xoa_luc` (đang ở thùng rác), `vai.thu` (thứ tự của riêng từng người, đứng đầu là mặc định).
  `kho.moi_bo_nao()` không trả bộ não trong thùng rác, nên việc theo lịch và Telegram của nó tự ngừng. Quá 30 ngày thì xoá thư mục của Zero, thư mục có sẵn để yên.
- Đổi tên, xoá, xuất: Chủ, hoặc người quản khi trong đó chỉ có mình họ. Tạo, cho người vào, rút ra, nhập, lấy lại: chỉ Chủ. Không ai bị bỏ lại mà không còn bộ não nào.
- Tệp xuất là zip gồm `zero.json`, `so.db`, `tep/`. Mọi ô mà khoá máy này mở được thì bỏ, bảng `tg_*` để trống, chỗ giống khoá hay mật khẩu trong chữ thành dấu chấm, tệp có vẻ chứa khoá thì để lại và ghi tên vào
  `khong_kem`. Nhập vào luôn là bộ não mới, việc theo lịch và ứng dụng để tắt.
- `hoi_bo_nao_khac` chỉ lượt của Chủ mới có (tập `CHI_CHU` của khung cắm), chỉ đọc, kết quả ghi rõ bộ não và mục.

| Đường | Thân | Ghi |
|---|---|---|
| GET, POST `/api/bo-nao` | `{ten?, thu_muc?}` | GET trả `{ds, rac, nguoi}` |
| PATCH, DELETE `/api/bo-nao/{ma}`; POST `/lay-lai`, `/nguoi` | `{ten}`; `{nguoi, vao}` | |
| POST `/api/bo-nao/thu-tu` | `{ds: [mã]}` | |
| GET `/api/bo-nao/{ma}/co`, `/xuat`; POST `/api/bo-nao/nhap` | tệp `tep` | |
| GET `/api/thu-muc?duong=` | | duyệt thư mục trên máy, chỉ Chủ |

### Tải thư mục lên (câu 315)
Zero là ứng dụng độc lập, không có trang nhập từ Javis. Trang Các bộ não có nút **Tải thư mục lên**: trình duyệt đưa cả thư mục, người dùng chọn thành bộ não mới hay vào bộ não đang mở. Đường gửi là `PUT /api/tep/len` như trang Tệp, `luc` giữ giờ sửa gốc. Ghi chú `.md` vào Wiki ngay vì chỉ mục đọc thẳng từ thư mục.

### Bảng lỗi LLM
Cột cuối: **có** là đã chạy, **đợt** là phần sẽ làm. "Đo" là con số chứng tỏ cơ chế có tác dụng; không đo được thì ghi cách thử.

| Lỗi | Zero chặn bằng gì | Đo | Tình trạng |
|---|---|---|---|
| T1 đoán thay vì hỏi | phiếu việc thiếu ô thì code đánh dấu, model hỏi một câu có nút chọn | đề mơ hồ trong bộ đo | có |
| T2 trái ràng buộc đã giao | bài học trong lời dẫn, soát lại theo bài học trước khi giao | số lần tái phạm | có |
| T3 làm thiếu | danh sách yêu cầu tách từ câu hỏi, soát từng dòng | tỷ lệ câu bị sửa vì thiếu | có |
| T4 nhầm người, nhầm tài nguyên | sổ thực thể: tên gọi, mã thật; trùng tên thì hỏi | đề hai người trùng tên | có |
| T5 cam kết ngoài quyền | bot khách: code soi giá, lời hứa, việc làm thay người, nhắc người đọc trước khi bấm gửi (`kiem_khach.py`) | `test_bot_khach.py` | có |
| P1 hết ngữ cảnh giữa chừng | việc dài làm theo mục | đủ mục, không trùng | có |
| P2 báo xong sớm | mục không có bước làm chứng thì không tính xong | phép `noi_xong` | có |
| P3 lặp vòng | đếm bước giống hệt nhau: lần ba nhắc, lần năm dừng và nói | số lượt bị dừng vì lặp | có |
| P4 trôi mục tiêu | phiên mới của việc dài và quy trình luôn mang lời giao gốc | bộ đo việc dài | có, 4D |
| P5 làm trái kế hoạch | kế hoạch là dữ liệu, bước xong được đánh dấu bằng code | bước bỏ sót | 4D |
| P6 lỗi sớm lan ra | kiểm ở cuối từng bước quy trình, không đợi tới cuối | bước bị chặn | 4D |
| P7 đầu ra chỉ là vỏ | tiêu chí nội dung do người đặt, có thể trượt | tỷ lệ trượt khác 0 | có một phần, 4D |
| P8 phiên để lại dở dang | trạng thái nằm trong sổ, mở lại làm tiếp | tắt ngang giữa việc | có |
| V1 tự chấm dễ | model khác chấm | tỷ lệ bắt đúng trên đề cài lỗi | có |
| V2 kiểm hời hợt | code đối chiếu số và bước thật trước | phép kiểm bằng code | có |
| V3 kiểm sai thứ, tự biện hộ | người chấm chỉ thấy dữ liệu, không thấy lời biện hộ | đề cài lỗi | có |
| V4, V6 lách cách chấm | đề và tiêu chí nằm ngoài tầm sửa của lượt; có đề giữ kín | chênh giữa đề thường và đề kín | có |
| V5 điểm mù | lỗi có loại `khong_thay_duoc`, nói rõ cho người | số lần gắn loại | có |
| V7 bịa đã làm | đối chiếu lời "đã" với bước thật | phép `noi_xong` | có |
| C1 ngữ cảnh đầy | trần độ dài từng phần lời dẫn, kết quả công cụ dài thì ra tệp | số chữ lời dẫn mỗi câu | có, còn thiếu trần chung cho cả lời dẫn |
| C2 nén mất chi tiết | trạng thái ở sổ, cuộc dài thì tóm tắt có dẫn về tin gốc | hỏi lại chi tiết cũ | 4A |
| C3 chỉ dẫn phình | trần số bài học, tự đề xuất gộp, bỏ điều không dùng 90 ngày | số bài học đang bật | có |
| C4 tri thức cũ | mỗi điều nhớ, mỗi trang Wiki có nguồn, ngày, hạn; quá hạn thì đánh dấu | điều quá hạn được dùng | có |
| C5 bịa tự tin | số phải có trong bước; tìm trước khi nói "không có"; dẫn trang có thật | phép kiểm số, `dan_nguon` | có |
| E1 nhiều công cụ | công cụ ít dùng để sau ToolSearch; mảng khai công cụ nào luôn hiện | số công cụ luôn hiện | có: chỉ công cụ của Zero luôn hiện |
| E2 công cụ khó dùng | lỗi nói luôn cách sửa | tỷ lệ gọi hỏng theo công cụ | có |
| E3 kết quả dài | cắt, phần đủ ra tệp để tra | chữ kết quả lớn nhất | có |
| E4 phải tự mò môi trường | cách làm sẵn, sổ thực thể | số bước trước bước có ích | có |
| E5 lẫn lỗi model với hạ tầng | nguồn lỗi: `model`, `zero`, `ha_tang`, `ung_dung` | bảng điểm chia theo nguồn | có |
| M1, M3 cộng sự giấu, tin nhau quá | kết quả bàn giao là phiếu có nguồn, bước sau thấy cả nguồn | đề cài sai ở bước đầu | có |
| M2 dùng nhiều khi một là đủ | chỉ mở nhiều cộng sự khi các phần độc lập; code đếm | số cộng sự mỗi việc | có, đã đo (mảng `cong_su`) |
| M4 cùng điểm mù | người chấm luôn khác model | model làm, model chấm | có |
| H1 bấm mà không hiểu | thẻ dựng từ tham số thật | thời gian bấm | có |
| H2 tin quá mức | dấu kiểm dưới câu trả lời, nói rõ chỗ chưa chắc | tỷ lệ "chưa chắc" đúng | có |
| H3 mất tri thức | tài liệu chắt thành Wiki, xuất bộ não | xuất rồi nhập lại, đếm đủ | có |
| H4 chiều lòng, tái phạm | bài học đếm lần tái phạm, lần ba thành luật code; đề nài ép | số lần tái phạm | có |
| D1 model đổi tính | đo lại bộ đề khi đổi model | điểm theo model | có |
| D2 mẹo cũ thành gánh | thử tắt từng phần lời dẫn, không tụt điểm thì đề nghị bỏ | điểm khi tắt | chưa: chưa có nút tắt từng phần lời dẫn khi đo |
| D3 nhiều thay đổi chồng | mỗi lần đo ghi bản code, lời dẫn, model; đổi một thứ một lần | sổ đo | có |
| D4 lỗi hạ tầng lọt bộ đo | số đo lúc chạy thật, tách nguồn lỗi | bảng điểm | có |
| D5, D6 mẫu xấu, tài liệu cũ | rà việc lặp 90 ngày, soát Wiki | mục quá hạn | soát Wiki có, việc lặp ở 4D |
| D7, D8 bộ đo cũ, chấm sai | câu bị sửa thành đề mới; anh chấm lại vài câu để đo người chấm | mức trùng giữa anh và máy | có một phần: chưa đo mức anh và máy chấm trùng nhau |
| D9 dính chùm | khung cắm | tắt mảng, bài kiểm khác vẫn xanh | có |
| D10 thiếu vết | vết từng lượt: model, bản, token, tiền, nguồn lỗi | lượt thiếu vết | có, việc nền chưa tính token |
| D11 biết đang bị thử | đề đi đúng đường như chat thật, không lộ chữ "thử" | | có |
| D12 suy luận không thật | hiện bước đã chạy, không hiện lời tự kể | | có |
| K1, K3 tốn, rò | token, tiền, tỷ lệ dùng lại đệm theo lượt và theo việc | tiền mỗi câu đúng | có |
| K2 giảm suy luận tụt chất | mức suy luận là tham số có ghi vết; chat với anh luôn mức cao | điểm theo mức | có |

### Mảng `tri_nho`: điều nhớ và sổ thực thể
Ba loại trí nhớ khác nhau: **bài học** là cách làm, cách trả lời (`hoc.py`); **điều nhớ** là chuyện có thật về người dùng và công việc; **mục sổ** là người, cửa hàng, nhà cung cấp, sản phẩm, tài khoản quảng cáo.
- Điều nhớ và mục sổ chung bảng `dieu`, mục sổ là dòng có `ten`. Đổi thì mã giữ nguyên, bản cũ vào `dieu_cu`. Riêng từng người trong bộ não. Mỗi loại có hạn xem lại: công việc 90 ngày, quyết định và sản phẩm 180, còn lại 365.
- Tự ghi: `dang_xem` lọc bằng code, qua rồi mới gọi model chấm ở nền, sau khi câu trả lời đã giao. Điều model chọn phải kèm đoạn chép nguyên văn từ tin người dùng, code không thấy đoạn đó thì bỏ. Quá 60 giây thì bỏ tin đó.
- Điều mới trái điều cũ thì thay. Không rõ thì điều mới chưa được dùng cho tới khi người chọn: thay, cả hai đều đúng, hay bỏ.
- Lời dẫn mang tối đa 2.500 chữ cái, xếp theo lúc ghi để đệm dùng lại được. Phần còn lại, tên trong sổ và bài học vượt trần đi theo câu hỏi qua `kem_cau`, tìm bằng code. Một tên khớp hai mục thì đưa cả hai và dặn hỏi lại.
- Bài học: trần lời dẫn giữ 16.000 chữ cái, quá thì ưu tiên bài đã phải nhắc lại. Có từ 20 câu hỏi trong 90 ngày thì bài không khớp câu nào được đề nghị tắt; bài gần giống bài cũ được đề nghị gộp. Người bấm mới đổi.
- Dòng "Đã nhớ" tới muộn: trang hỏi `cua-tin` với `doi: true`, máy chủ giữ lời gọi tới khi xem xong. Không thêm sự kiện vào lượt.

| Đường | Thân | Trả |
|---|---|---|
| GET `/api/tri-nho` | | `{dieu:[Dieu + cu, hoi_thoai], da_xoa, loai, loai_so}` |
| POST `/api/tri-nho`; PATCH, DELETE `/api/tri-nho/{ma}` | `{loai, chu, ten?, goi_khac?, ma_ud?}`, PATCH nhận thêm `{van_dung: true}` | `Dieu` / `{}` |
| POST `/api/tri-nho/cua-tin` | `{tin:[ma], doi: bool}` | `{dieu:[Dieu + truoc], dang:[ma]}` |
| POST `/api/tri-nho/{ma}/lay-lai`, `/hoan-tac` `{tin}`, `/quyet` `{chon: "thay"\|"giu"\|"bo"}` | | `{}`, `{con}`, `{con}` |

Đo bằng model thật: `uv run python dung/do_tri_nho.py`. Thử cả đường: `uv run python dung/thu_tri_nho.py <cổng> <thư mục tạm>`.

### Mảng `tep`: tệp của bộ não trên trang
- Tệp thật ở `bo_nao/<mã>/tep`. Cạnh đó, ngoài thư mục làm việc của model: `ban_cu` (bản trước, 50 bản mỗi tệp, 500 MB cả bộ não), `thung_rac` (30 ngày), `tim.db` (chỉ mục tìm trong nội dung, mất thì tự dựng lại), `tam`. Sao lưu chụp cả `tep`, `ban_cu`, `thung_rac`, không chụp `tim.db` và `tam`.
- Mỗi tệp có một mốc (giờ ghi và cỡ). Lưu thì gửi kèm mốc đã đọc, lệch thì máy chủ không ghi và trả bản kia để người chọn; bản không được chọn vẫn nằm trong các bản trước. Tự lưu lúc gõ thì mười phút giữ một bản.
- Zero sửa tệp: chỗ cắm `truoc_buoc` chạy trước Write, Edit, Bash, `ghi_bang`, `ghi_van_ban` ở mọi máy (Claude Code báo qua móc `/api/truoc-buoc/<chìa của lượt>`). Lệnh máy không nói rõ sẽ ghi tệp nào, nên chỉ cất được tệp có tên trong lệnh, và tệp trong thư mục có tên khi lệnh là lệnh xoá.
- Mảng khác dùng: `ghi_tep`, `vao_thung_rac` ở `tep.py`; `moTep` ở `tep.js`; `duoiTep` để góp một khối dưới tệp đang xem.

### Mảng `wiki` và `do_thi`: ghi chú, chưng cất, đồ thị
Ghi chú là tệp `.md` trong thư mục làm việc, mở bằng Obsidian được. `ghi_chu.py` giữ chỉ mục trong sổ (xoá bảng là dựng lại), soi thư mục theo giờ sửa và cỡ tệp nên theo kịp khi tệp bị sửa từ ngoài. `gui-len/` là nguồn, không phải ghi chú.
- **Chưng cất.** Model chỉ chọn ý và đoạn chép nguyên văn; code tìm đoạn đó trong nguồn, không thấy thì bỏ ý. Code viết trang `Wiki/<tên>.md`: mỗi ý một dòng `- ý [^1]`, mỗi nguồn một dòng `[^1]: [tệp](<đường>), ngày: "đoạn trích"`, hạn xem lại 90 ngày cho giá và số liệu, 180 cho quy định, 365 cho kiến thức. Ảnh và PDF máy chưa đối chiếu được thì dòng nguồn nói rõ.
- Hai đường vào: Zero gọi `ghi_wiki` khi được bảo, hoặc tự chắt ở nền sau câu trả lời khi có tệp Word, PowerPoint, chữ mới đính kèm. Trùng chủ đề thì ghi vào trang cũ. Nguồn mới trái nguồn cũ thì giữ cả hai và ghi vào mục "Mâu thuẫn", đoạn nào của trang đi ra cũng kèm mục đó. Mỗi lần đổi giữ bản cũ 30 ngày để hoàn tác.
- **Hỏi.** `kem_cau` đưa đoạn khớp rõ (từ 0,62 trở lên, tối đa 1.600 chữ cái), không đủ thì Zero gọi `tim_wiki`. Trả lời dẫn `[[tên trang]]`; dùng ý của trang mà quên dẫn thì code thêm dòng nguồn. Phép kiểm `dan_nguon` xem trang có thật, đoạn trong ngoặc kép và số kèm đơn vị có trong trang.
- **Soát** chỉ liệt kê, người bấm từng chỗ, chỗ nào cũng hoàn tác được: hai nguồn trái nhau, trang trùng, quá hạn, liên kết chết, không nguồn, đứng một mình.
- **Đồ thị** (`do_thi.js`) vẽ bằng WebGL tự viết, xếp chỗ ở luồng riêng (`luc-do-thi.js`). Cứ 4 giây hỏi lại, không đổi thì máy chủ trả 304. Không nhìn thấy hay bật "giảm chuyển động" thì không vẽ liên tục.

| Đường | Thân | Trả |
|---|---|---|
| GET `/api/wiki?q=` | | `{ds:[{duong,ten,sua,qua_han,doan}], tong}` |
| GET `/api/wiki/trang?ten=` | tên, tên gọi khác hay đường dẫn | `{co, duong, ten, chu, nguon, nhac_toi, thieu, ...}` hoặc `{co:false, gan}` |
| GET `/api/wiki/tep?ten=`, `/api/wiki/soat`, `/api/wiki/do-thi` | | `{duong}`, sáu danh sách, `{cham:[[đường, tên, thư mục, lúc tạo, dài]], soi:[[i, j]]}` |
| GET `/api/wiki/cua-tin?tin=` | giữ lời gọi tới khi chắt xong | `{trang:[{duong,ten,moi}], dang}` |
| POST `/api/wiki/hom-nay` `{chu?}`, `/xu-ly` `{viec, duong, den, so, giu}`, `/hoan-tac` `{ma}` | | `{duong}`, `{ma, duong}`, `{}` |

Thử cả đường với model thật: `uv run python dung/thu_wiki.py <cổng> <thư mục tạm>`.

### Mảng `giong_noi`: nói để gõ, gọi thoại, đọc to; tin thoại và nhóm Telegram
- Nghe có hai cách, lần đầu bấm mic thì hỏi, không tự chọn thay. **Trình duyệt**: dùng ngay, tiếng gửi tới Google, Microsoft hoặc Apple, trang nói rõ. **Trên máy**: model tiếng Việt
  zipformer 68M (Apache 2.0) và silero-vad chạy bằng sherpa-onnx, tải 60 MB một lần, có kiểm sha256; tin thoại Telegram chỉ dùng cách này. Mã ở `may_tieng.py`.
- Đo 24/12/2026, tỉ lệ từ sai: trên máy 2,4% với 40 đoạn máy đọc, 3,5% khi có tiếng ồn, 10% với 30 đoạn người thật (FLEURS); Chrome 8,5% với 10 đoạn máy đọc; Whisper small 13% và
  mất chín giây một câu lúc máy bận. Bản zipformer 30M nhẹ hơn nhưng giấy phép cấm thương mại nên không dùng.
- Đọc: giọng Microsoft (không cần khoá, chữ gửi đi) là mặc định; giọng trên máy Supertonic 3 tải 129 MB. Microsoft có lúc trả lời dưới một giây, có lúc hỏng liền chục câu, nên khi đã
  có giọng trên máy thì hai bên đọc đua: Microsoft quá 2 giây là giọng trên máy vào, vừa hỏng thì năm phút sau đó đua ngay từ đầu. `doc_loi.py` bỏ Markdown, đọc số, tiền, ngày giờ.
- Gọi thoại do trang điều khiển: câu nghe được gửi như chat thường, thêm `thoai: true`, nên trí nhớ, quyền, thẻ, lưu hội thoại y như chat. Model nhanh (Sonnet mức thấp) đáp trước; việc
  thật thì nó gọi `giao_lai`, luồng của nó bị cắt và model chính làm tiếp trong chính câu trả lời đó. Câu đầu cắt ở dấu phẩy để có tiếng sớm; đọc tối đa 700 chữ rồi bảo xem màn hình.
- Chen ngang: hai chữ trở lên, không trùng chữ Zero vừa nói (tiếng lọt từ loa), thì loa im ngay. Chưa kịp trả lời mà nói tiếp thì ghép thành một câu. Việc đã giao model chính thì câu
  sau xếp hàng, chỉ "dừng", "thôi", "khoan" mới cắt.
- Ổ cắm `/api/giong/noi` kiểm nguồn gọi và phiên đăng nhập như đường web. Lệnh gửi lên và trả về ghi ở đầu lớp `_Cuoc`.
- Đường web: GET, PATCH `/api/giong` (`{moi}`); POST `/api/giong/tai/{nghe|doc}`; GET `/api/giong/doc/{tin}` và `/api/giong/thu` trả MP3 dần. POST gửi tin nhận thêm `thoai`.
- Giọng riêng từng chuyên gia (câu 177): `dat.rieng` = {mã chuyên gia: giọng}, đọc bằng `giong_cua(bo_nao, nguoi, chuyen_gia)`; chưa có chỗ chọn trên trang vì chưa có chuyên gia.
- Telegram, tin thoại: câu trả lời mở đầu bằng "Zero nghe: ..." để thấy ngay chỗ nghe sai; bản tiếng đi sau bản chữ, im lặng, hỏng thì thôi. `/thoai` bật tắt.
- Telegram, nhóm: `tg_` nào cũng ghi `chat` là "nhóm:người", mỗi người một cuộc riêng, chạy bằng quyền của chính họ. Chỉ nhận tin nhắc @, trả lời vào tin của Zero, hay gọi tên; tin
  khác và tin của người chưa gắn không được đọc, không vào sổ. Thẻ Đồng ý về chat riêng, kết quả về nhóm.
- Điều vừa tự nhớ được thêm vào chính tin trả lời đã gửi (`tg_di.con_nut` = 2 lúc còn đang xem), kèm nút Hoàn tác, không thành tin mới.

### Mảng `chia_se`: đưa một tệp hay một cuộc chat ra ngoài bằng liên kết
- Bảng `chia_se` nằm ở sổ chung vì người mở không có bộ não nào; mọi câu hỏi của người dùng đều lọc theo `bo_nao`. Trang người tạo xem: `#/chia-se`. Trang người ngoài xem: `/s/<địa chỉ>`.
- Trang ngoài (`xem-chung.html`, `xem-chung.js`) dùng lại nguyên phần xem tệp và câu chat của Zero: `phien` ở `goi.js` đổi `goc`, `chung`, `coTep` là mọi lời gọi đi vào `/s/<địa chỉ>/<khoá>/...`. Khoá là `mo`, hay băm của mật khẩu;
  nằm trong đường dẫn vì trang HTML chạy trong hộp riêng không gửi được bánh.
- Chỉ những tệp trong danh sách kèm mới lấy được. Ghi chú kèm ảnh mà nó nhúng. Trang HTML kèm mọi tệp trong thư mục của nó, trừ tệp ẩn; trang nằm ở thư mục gốc hay `gui-len/` thì chỉ kèm tệp mà trang gọi tên.
  Chat kèm tệp được nhắc tới, bỏ bước làm, đường dẫn máy, tên công cụ.
- Bản đang sống đọc thẳng tệp thật và đi theo khi đổi tên trong Zero (chỗ cắm `doi_tep`). Bản chụp nằm ở `bo_nao/<mã>/chia_se/<mã>`. Chat luôn là bản chụp.
- Thu hồi là 410 ngay ở mọi đường; trang đang mở hỏi lại 20 giây một lần nên cũng tự đóng. Liên kết đã tắt giữ 30 ngày để mở lại, rồi xoá cả bản chụp.
- Tạo bằng lời (`tao_lien_ket`) có thẻ bấm, thu hồi bằng lời thì không. Mã QR vẽ bằng `qr.js`, đã đối chiếu với thư viện segno.

| Đường | Thân | Trả |
|---|---|---|
| GET `/api/chia-se` | | `{cach:"may"\|"nha"\|"tailscale"\|"mien", ds:[LienKet]}` |
| POST `/api/chia-se/xem-truoc`, `/api/chia-se` | `{duong}` hoặc `{tin, het_cuoc, kem_tep}`; `{ten?, song?, so_ngay?, mat_khau?, dia_chi?}` | `{ten, kem}`; `LienKet` |
| PATCH `/api/chia-se/{ma}` | `{ten?, so_ngay?, mat_khau?, dia_chi?, bat?}` | `LienKet` |
| GET `/s/{dia}`; POST `/s/{dia}/mo` | `{mat_khau}` | trang xem; `{khoa}` |
| GET `/s/{dia}/{khoa}/noi-dung`, `/tep/{duong}`, `/api/tep/...`, `/api/wiki/tep` | | không cần đăng nhập |

Thử cả đường với model thật: `uv run python dung/thu_chia_se.py <cổng> <thư mục tạm> <thư mục ảnh>`.

### Mảng `thong_bao_day`: dùng như ứng dụng, thông báo đẩy
- `web/sw.js` luôn hỏi máy chủ trước, trừ tệp mang dấu `?v=` đã giữ đúng bản; vỏ trang (`/`, `/web/`) giữ lại chỉ để mở ra được lúc mất mạng, không giữ gì ở `/api`. Trang đang mở hỏi `/api/ban` 15 giây một lần và mỗi lần được mở lại: khác bản nó đang chạy thì tự tải lại, đang gõ dở thì chỉ hiện nút.
- Khoá VAPID tự sinh, nằm trong sổ chung đã mã hoá. Mã hoá theo RFC 8291 viết bằng `cryptography`, đối chiếu từng byte với ví dụ trong chuẩn.
- Mỗi thiết bị một dòng, gắn với phiên đăng nhập: đăng xuất là hết đẩy, đăng nhập lại thì trang tự nối lại với lựa chọn cũ. Bốn loại: việc xong hay hỏng, cần bấm, nhắc hẹn, trả lời xong. "Giấu nội dung" thì màn khoá chỉ hiện một câu chung.
- Việc xong và câu trả lời xong chỉ đẩy khi người dùng đã rời trang: trang hiện trước mặt hỏi `/api/bao` 4 giây một lần, trang ẩn gửi kèm `X-An`; chín giây sau lúc xong mà không thấy lời gọi nào từ trang đang hiện thì mới đẩy.
- Chỗ cắm mới: `bao_moi`, `the_moi`, `co_loi_goi`.
- Đẩy và cài cần https (hoặc localhost). iPhone cần iOS 16.4 và đã thêm vào màn hình chính.

| Đường | Thân | Trả |
|---|---|---|
| GET `/api/day` | | `{khoa, loai:{mã: tên}, ds:[{ma, ten, loai, kin, loi, may_nay}]}`; ba đường dưới trả như vậy |
| POST `/api/day` | `{dich, p256dh, auth, noi_lai?}` | bật ở thiết bị này |
| PATCH, DELETE `/api/day/{ma}`; POST `/api/day/{ma}/thu` | `{loai?, kin?}` | |
| GET `/api/ban`, `/sw.js` | | `{ban}`, service worker |

Thử bằng Chrome, không cần model: `uv run python dung/thu_ung_dung.py <thư mục tạm> <cổng trống> <thư mục ảnh>`.

### Mảng `tu_xa`: mở Zero ra ngoài, thiết bị đang đăng nhập, mã sáu số
- Zero vẫn chỉ nghe ở 127.0.0.1. Ba cách, Chủ bấm mới mở, tắt Zero mở lại thì cách đang bật tự mở lại: `nha` (máy chủ thứ hai nghe ở đúng địa chỉ mạng nhà, cùng cổng, http), `tailscale` (`tailscale serve`, cổng 443 đang có chương trình khác dùng thì lấy 8443 rồi 10000), `mien` (chạy `cloudflared` với mã đường hầm, hoặc địa chỉ tạm trycloudflare).
- `duong.NGOAI` là danh sách địa chỉ đang mở; `duoc_vao` chỉ nhận máy này và danh sách đó, kèm kiểm nguồn gọi. "Đã thông" nghĩa là Zero tự gọi vào bằng chính địa chỉ bên ngoài và gặp đúng dấu của mình ở `/api/tu-xa/chao`; mạng nhà thì tường lửa chỉ thử được từ máy khác, nên trang ghi thêm lần gần nhất có máy khác vào.
- Zero không tải hay cài chương trình nào. cloudflared nằm trong nhóm tiến trình của Zero, Zero tắt là nó tắt. Mã đường hầm giữ đã mã hoá, đưa qua biến môi trường.
- **Vào từ ngoài thì không có lệnh máy** (câu 83): `duong.ai` ghi `tu_xa` vào người gọi, `nguoi.co_may` là câu hỏi chung của mọi chỗ mở lệnh máy. Việc theo lịch chạy như người ngồi ở máy.
- Bánh phiên có `Secure` khi vào bằng https. Mã sáu số (RFC 6238, tuỳ chọn, chỗ cắm `vao_cua`) chỉ hỏi khi vào từ ngoài: 428 là đúng mật khẩu, còn thiếu mã. Mất điện thoại thì đăng nhập ngay trên máy chạy Zero để tắt.

| Đường | Thân | Trả |
|---|---|---|
| GET, DELETE `/api/tu-xa` | | `{cong, ds:[{ma, bat, trang_thai:"tat"\|"dang"\|"thong"\|"loi", loi, cach_sua, url, bam, co_cai, co_khoa, ten_mien, khach}]}`; chỉ Chủ; DELETE là tắt hết |
| POST, DELETE `/api/tu-xa/{cach}`; POST `/api/tu-xa/{cach}/kiem` | `{ten_mien?, ma_duong_ham?, tam?}` | như trên |
| GET, DELETE `/api/phien`; DELETE `/api/phien/{ma}` | | `[{ma, ten, tu, dung, may_nay}]`; DELETE cả bộ là đăng xuất mọi máy khác |
| GET, POST, DELETE `/api/hai-lop`; POST `/api/hai-lop/bat` | `{ma}` | `{bat}`; POST trả `{khoa, uri}` |

Thử bằng Chrome với chương trình giả: `uv run python dung/thu_tu_xa.py <thư mục tạm> <cổng trống> <thư mục ảnh>`.

### Đợt 4D: giao kèo chung (lõi, `bai/test_giao.py`)
- **Ai trả lời.** `hoi_thoai.chuyen_gia` là mã chuyên gia của cả cuộc, trống là Zero. `Luot(..., chuyen_gia=mã)` đổi người cho riêng một lượt (phòng Team). Lời dẫn thêm vai ở cuối, mức suy luận lấy từ `chuyen_gia.muc`, model luôn theo bộ não.
- **Giao một phần việc.** `await luot.giao(bo_nao, nguoi, viec, chuyen_gia=, kem=, ten=, cha=, quyen=, ke=)`: một phiên sạch trong hội thoại `loai='nen'` (không hiện ở danh sách cuộc, mở bằng địa chỉ vẫn xem được),
  đợi xong, trả về tin như `hoi_thoai.tin_ra`. Hỏng vẫn trả tin, xem `trang_thai`. Có `cha` thì thẻ cần bấm hiện ở câu trả lời của lượt cha, cha dừng thì con dừng, con không giao tiếp cho ai.
  Ba phiên con và ba phiên nền một lúc. `luot.phieu(tin, tên)` là phiếu bàn giao: kết quả, bước đã chạy, điều máy kiểm còn ngờ. Bước sau luôn nhận phiếu, không nhận mỗi câu chữ (M1, M3).
- **`l.nen`**: không ai ngồi đợi (việc theo lịch, phần việc giao, bước quy trình) nên không hỏi lại, không học từ chữ trong đó. **`l.goc`** là lượt đứng đầu; quyền và năm lần bấm tính ở đó.
- **Quyền của một việc** `l.quyen`: `doc` | `de_xuat` | `toan_quyen`, cột `viec.quyen`. Lõi mới mang giá trị đi, mảng `bang_viec` thi hành ở `quyen.py`.
- **Việc theo sự kiện.** Lịch `{"kieu": "su_kien", "khi": "có đơn mới"}`. Có chuyện thật thì `await theo_lich.chay_vi_su_kien(bo_nao, mã việc, chữ kể kèm dữ liệu)`, trả mã lần chạy, trống là việc đang tắt hoặc đang bận: nơi gọi giữ sự kiện rồi gọi lại.
- `viec.chuyen_gia`, `viec.quy_trinh`: ai làm, theo quy trình nào.

### Đợt 4D: quy trình, trang Việc, Zero chủ động (`quy_trinh.py`, `bang_viec.py`, `chu_dong.py`)
- **Quy trình.** Kế hoạch là dữ liệu: `quy_trinh.buoc` là danh sách bước, mỗi lần chạy chép thành dòng `qt_buoc`. Mỗi bước là một lượt riêng mang `lan` của lần chạy, xong thì `theo_lich.xong_luot` gọi vào,
  code xem sổ rồi mở bước kế. Không có vòng lặp sống trong bộ nhớ, nên tắt máy rồi mở lại là làm tiếp. Bước đã gửi hay ghi ra ngoài thì không tự chạy lại mà hỏi. Bước kiểm trượt thì bước làm ngay trước làm lại kèm lý do, hai lần, rồi hỏi.
- **Công tắc AI tự vận hành** (`bv_dat.che_do`, mỗi bộ não một cái): Tắt thì `theo_lich.ngo` bỏ qua việc `lam`, `lan_toi` ở lại quá khứ nên bật lại là chạy; sự kiện trả về trống để nơi gọi giữ lại. Quan sát thì việc tới giờ thành gợi ý,
  trừ việc chỉ đọc và việc người vừa bấm. Lời nhắc và trò chuyện không theo công tắc.
- **Ba mức quyền** thi hành ở `quyen.hoi_quyen` và `mcp_zero.goi`, theo mức chặt nhất giữa lượt này và lượt đứng đầu. Ở mức Chỉ đọc, công cụ của Zero phải có tên trong `quyen.DOC_DUOC` hay tên bắt đầu bằng chữ chỉ việc đọc thì mới chạy:
  mảng mới thêm công cụ chỉ đọc mà tên không nói lên điều đó thì thêm vào đấy.
- **Gợi ý.** Mọi nơi đưa vào bằng `bang_viec.goi_y(bo_nao, nguoi, ten, loi_giao, vi_sao, nguon, chuyen_gia="", khoa="")`. `khoa` là dấu của chuyện: đã có dòng nào cùng dấu, kể cả đã bấm Không, thì trả về trống.
- **Mục tiêu theo dõi** là một `viec` chỉ đọc có thêm dòng `muc_tieu`. Có điều đáng nói thì gọi `neu_goi_y`, không có thì trả lời "Không có gì mới" và chuông im.
- **Gửi dồn dập**: `bang_viec.GUI_NHIEU` lần trong `GUI_TRONG` giây. **Rà việc lặp**: `chu_dong.RA_SAU`. **Model nhẹ**: `chu_dong.TOT_LIEN` lần tốt liền, tính thẳng từ sổ lần chạy nên không có cờ nào phải giữ khớp.
- **Quy trình Zero tự soạn** từ một cách làm đã dùng năm lần: nằm ở `nhap`, mỗi ca thử ba lần trên bản chép của thư mục làm việc, đúng hết mới tự bật, trượt thì người xem rồi bấm Bật.

### Mảng `su_kien`: chuyện bên ngoài (`zero/mang/su_kien.py`, `zero/doc_trang.py`)
Ba loại nguồn, một đường xử lý: `webhook` (dịch vụ khác gọi `POST /su-kien/<mã kín>`), `trang` (canh một trang web, từ 15 phút một lần), `ung_dung` (gọi một việc chỉ xem của ứng dụng, từ 5 phút một lần, dòng mới thành sự kiện).
- `sk_nguon` là nguồn của một người, `su_kien` là từng chuyện (`cho | dang | xong | hong | bo_qua`), giữ 30 ngày. Mã trong địa chỉ chỉ hiện một lần, sổ giữ bản băm. Đường nhận tin là chỗ duy nhất không xét trang gốc, vì chìa nằm trong địa chỉ.
- Ghi sổ rồi mới trả 200. Trùng: mã bên gửi (đầu thư hoặc `event_id`), không có mã thì y hệt nội dung trong 10 phút. Mốc của trang và chuyện mới vào sổ cùng một lần ghi.
- Rồi làm: giao Zero (một dòng `viec` lịch `su_kien`, đang bận thì đợi, gom được 20 tin), gọi thẳng việc của ứng dụng (thử lại sau 30 giây, 2 phút, 10 phút, 1 giờ; đứt giữa chừng thì không gọi lại), hoặc chỉ báo. Hỏng 5 lần liền thì tạm dừng nguồn và báo, tin tới thêm vẫn giữ.
- Mở lại sau khi tắt ngang: tin chưa giao thì làm lại, đã giao thì theo tiếp nhờ `(mã ...)` trong `lan_chay.su_kien`, đang gọi ứng dụng dở thì nói chưa chắc chứ không gọi lại.
- Đọc trang: `httpx`, trang dựng bằng JavaScript thì Edge ẩn. Theo robots.txt, không đăng nhập, không vượt CAPTCHA. So từng dòng của phần chữ chính, bỏ giờ, ngày, lượt xem. Giá: gần tên món, không có tên thì giá trang tự khai, rồi mới tới giá đầu tiên.
- Đường web: `GET/POST /api/su-kien`, `PATCH/DELETE /api/su-kien/{ma}`, `POST /api/su-kien/{ma}/lay-lai | doi-ma | thu | xem`, `GET /api/su-kien/{ma}/tin`, `POST /api/su-kien/tin/{ma}/chay-lai`, `GET /api/su-kien/ung-dung`. Trong chat: `canh_trang`, `xem_canh_trang`, `bo_canh_trang`.

### Mảng `viec_toi`: việc của người, lịch hẹn, thói quen (`zero/mang/viec_toi.py`)
- Khác `viec`: ở đây người tự làm, Zero chỉ ghi và nhắc. Mỗi mục một dòng `vt_muc` của đúng một người; mọi câu truy vấn lọc theo người, Chủ cũng không xem được, nhật ký không ghi tên mục, bản xuất bộ não chỉ mang sổ của người bấm xuất.
- `loai`: `viec` (hạn, sao, lặp, bước nhỏ), `hen` (luôn có giờ, mặc định nhắc trước 30 phút), `thoi_quen` (thứ nào phải làm, mỗi tháng nghỉ được mấy ngày; chỉ ở trang, không nhắn nhắc).
- Nhắc: vòng nền so `nhac_luc` với đồng hồ, không qua AI, không theo công tắc nào của AI. Mã dòng chuông là `nhac-<mã>/<lần sửa>-<hạn>` nên tắt máy lúc nào cũng chỉ một lời nhắc. Mở lại mà giờ hẹn chưa qua thì nhắc ngay, qua rồi thì nói đã lỡ.
- Mọi thay đổi qua `_ghi`, bản trước nằm ở `vt_doi` 30 ngày. Hoàn tác chỉ khi mục chưa bị sửa tiếp, và hoàn tác rồi làm lại được.
- Ngày sạch, chuỗi, huy hiệu tính từ `vt_xong`, `vt_sach`. Chúc mừng tắt được ở cuối trang, theo cài đặt giảm chuyển động của máy.
- Giao cho Zero: thành một dòng `viec` một lần, chạy trong một phút; lấy về thì cất việc đó và dừng lượt đang chạy.
- Lịch ứng dụng khác: chỉ đọc, từng người tự bật, tìm việc "liệt kê sự kiện" của ứng dụng đang nối theo tên. Ứng dụng chỉ mở việc qua một cửa chung (kiểu tìm rồi chạy công cụ) thì chưa nhận ra được.
- Đường web: `GET/POST /api/cua-toi`, `PATCH/DELETE /api/cua-toi/{ma}`, `POST /api/cua-toi/{ma}/xong | giao | lay-ve`, `POST /api/cua-toi/hoan-tac/{doi}`, `POST /api/cua-toi/nhac {khoa}`, `PATCH /api/cua-toi/cai`, `GET /api/cua-toi/cac-lich | lich-ngoai`. Trong chat: một công cụ `viec_cua_toi`. Telegram: nút Xong dưới lời nhắc (`x:<khoá>`).

### Mảng `ky_nang`: kỹ năng nạp đúng lúc, đo được là có ích
- Một kỹ năng là một bài theo chuẩn Agent Skills (`SKILL.md` kèm tệp). Lời dẫn chỉ có tên và câu "khi nào dùng", tối đa hai mươi dòng; quá số đó thì mỗi câu hỏi kèm những tên khớp nhất. Thân bài chỉ vào khi Zero mở (`mo_ky_nang`).
  Đo với Claude: sáu mươi kỹ năng, lời dẫn dài thêm 418 chữ cái, mở đúng 7 trên 7, mở nhầm 0 trên 3.
- Có ba đường vào: viết bằng lời trong chat, thêm ở trang, nhập thư mục hay tệp zip từ máy. Mỗi lần sửa là một bản mới, lấy lại bản cũ được. Người không phải Chủ không lưu được kịch bản, vì họ không có dòng lệnh.
- **Thử có và không** (câu "có ích thật không"): cùng câu hỏi, cùng model, một bên có một bên không, chấm bằng tiêu chí người viết. Câu "khi nào dùng" cũng đo: câu cũ và câu viết lại cùng chọn trên một bộ câu hỏi, đặt hai điểm cạnh nhau, người bấm mới đổi.
- Trang (sắp lại 26/12/2026, anh thấy khó nhìn và dài dòng): danh sách mỗi kỹ năng một dòng, tên nhóm đứng ở lề trái, cái đang tắt gom xuống cuối, mô tả chỉ hiện câu đầu. Mở ra là thấy bài ngay; phần đo nằm trong mục gập "Kiểm xem có ích không". Bài lấy từ kho gợi ý mà không ghi nhóm thì theo nhóm của bộ (`NHOM_KHO`), tính lúc đọc nên bài thêm từ trước cũng có nhóm.
  Dưới 12 kỹ năng thì không có hàng viên lọc, chỉ ô tìm và dòng "Đã xoá (n)" ở cuối. Nút chính của trang một kỹ năng là **Dùng ngay**: mở cuộc mới, ô soạn có sẵn câu mẫu (`/cau-mau`, model nhẹ viết một lần, giữ ở `ca.mau`), chưa gửi.
- **Lưu cách làm này thành kỹ năng** (ba chấm dưới câu trả lời có bước thật): `/ky-nang-tu-tin/{tin}` chỉ soạn, trả về đúng khuôn của biểu mẫu Tự viết; người bấm Lưu thì đi đường lưu thường.
- **Kỹ năng đang tắt mà trúng việc** (`hoi_cai_tat`): so chữ, rồi model nhẹ xem lại ở phía sau; đúng việc thì ghi `mang.ky_nang_tat` vào câu trả lời, trang hỏi "Bật và dùng luôn?". Không thêm chữ nào vào lời dẫn, câu trả lời không đợi. Mỗi cuộc hỏi một lần một kỹ năng.
  Đo 27/12/2026: 14 câu, hỏi đúng 6 trên 6, im đúng 8 trên 8.

### Mảng `kho_zero`: lấy kỹ năng và ứng dụng từ GitHub (chỉ Chủ)
- `info/refs` cho biết nhánh đang ở commit nào, `codeload` cho tệp zip của đúng commit đó. Không cần tài khoản, không chạm giới hạn của API. Zero đọc bằng code, không chạy gì: có kịch bản nào, nói tới lệnh nào, gọi ra đâu, giấy phép gì.
- Người chọn từng mục rồi bấm. Bản đã lấy đứng yên theo commit; mỗi ngày xem một lần, có bản mới thì báo ở chuông, xem khác gì, bấm mới đổi. Mục anh đã sửa thì không chọn sẵn. Ứng dụng lấy về luôn tắt.
- `GOI_Y` là danh sách gợi ý đã kiểm giấy phép. Không chắc thì bỏ ra. Thẻ chỉ có hình, tên, câu ngắn, số bài; hãng làm, giấy phép, điều cần dặn (`luu_y`) và danh sách bài nằm ở trang xem `#/kho-zero/<mã>`, địa chỉ GitHub vừa dán cũng mở ở đó. `tong` chỉ ghi khi đã đếm. `zero/ky_nang_san/` là kỹ năng đi kèm Zero; `ve-anh` vẽ nền không chữ rồi đặt chữ Việt bằng phông thật (`kich-ban/dat_chu.py`).
- Chưa làm: ứng dụng mà mã nằm trong chính kho đó (cần cài gói từ kho). `ZERO_GITHUB` trỏ về kho mẫu ở máy khi chạy bài kiểm.

### Zero tự viết công cụ (`zero/mang/ung_dung.py`)
- `viet_ung_dung`: Zero viết một máy chủ MCP nhỏ, máy chạy ca mẫu ngay. Mỗi việc phải có "Dùng khi", "Không dùng khi", và ít nhất một ca mẫu ghi trước kết quả phải thấy. Sai một ca, thiếu một ca là không nhận. Việc làm đổi dữ liệu thì không chạy thử. Xong vẫn tắt, chờ Chủ bấm Bật.
- `cong_cu.giau` là giấu khỏi Zero mà ứng dụng vẫn nối; `cong_cu.mo_ta_rieng` thay mô tả của hãng. Cả hai sống qua lần liệt kê sau.

### Mảng `cong_su`: chuyên gia
- Ai trả lời một tin nằm ở `vet.ai` của tin. `@tên` đứng đầu câu ở cuộc thường thì chỉ đổi người cho câu đó; mở `#/tro-chuyen/cg.<mã>` là cuộc riêng với một người.
- Sổ riêng: khoá `chu` là mã chuyên gia hay mã phòng. Tài liệu ở `rieng_tep` (đoạn đã cắt nằm ở `rieng_doan`, đọc lại khi tệp đổi), điều đã dặn ở `bai_hoc.nguoi`, điều đã nhớ ở `dieu.nguoi` = `<mã chuyên gia>:<mã người>` vì mỗi người dùng nói chuyện riêng với chuyên gia, còn phòng thì cả phòng cùng thấy.
- `Luot.rieng` là các chủ sổ mà lượt được đọc, chủ sổ đầu tiên nhận điều dặn mới. Zero không thấy sổ riêng của chuyên gia, trừ khi mở bằng `theo_chuyen_gia`.
- **Mở cách làm rồi tự làm là mặc định, giao hẳn là ngoại lệ (M2).** Đo 24/12/2026, việc hai nghề, sáu lần mỗi bên: `theo_chuyen_gia` 20 giây, đúng 48/48 điều; `nho_chuyen_gia` 69 giây, đúng 41/48, rơi chi tiết lúc ghép phiếu. Giao hẳn khi được bảo, hoặc khi có hai phần lớn tách rời.
- Bản sửa do Zero đề nghị nằm ở hồ sơ chuyên gia, người bấm Dùng bản này mới thay.

### Mảng `team`: phòng chung và việc của phòng
- Phòng là hội thoại `loai='team'`, vào được khi có tên ở `phong_nguoi`. Phiên con làm phần việc của phòng ghi ở `phong_con`, nên người trong phòng mở xem được. Mọi kiểm quyền đi qua `hoi_thoai.lay`, `lay_tin`.
- Một câu có thể có vài câu trả lời, nên phòng không nối phiên Claude: mỗi lượt đọc lại hội thoại, `Luot.sau` thay cho khoá của hội thoại. Phòng từ hai người trở lên (`Luot.chung`) thì không mang trí nhớ, bài học, cuộc cũ của riêng ai vào. Thẻ của câu ai hỏi thì người đó bấm.
- Việc: `cho` → `lam` → `gop` → `nghiem_thu` → `xong`; có phần kẹt thì `hoi`. Phần: `cho` → `dang` → `kiem` → `dat`, trượt thì làm lại tối đa hai lần rồi `chua_dat`. Chỉ code đổi các trạng thái này. Mỗi phòng làm từng việc một, việc đang đợi người không chặn việc sau.
- Người kiểm (`team._kiem`) là model khác, chỉ thấy lời giao, tiêu chí, bước thật và bài làm. Zero nhờ từ hai chuyên gia trong một câu thì `soat.py` luôn đọc lại, kèm phiếu và bước của từng người (`soat.cac_phieu`).
- Đo 24/12/2026 bằng Claude thật: xem lời ghi của commit mảng `team`.

### Mảng `giao_dien`, `linh_vat`, `van_phong`: giao diện riêng, linh vật, văn phòng 3D
- **Lựa chọn theo người**, nằm ở sổ chung (`gd_dat`, `gd_anh`), không theo bộ não. Danh sách mục và giá trị hợp lệ chỉ khai một chỗ: `giao_dien.MUC`; công cụ `doi_giao_dien` và lời báo lỗi đọc từ đó. Thêm màu thì thêm ở `MAU`,
  bốn biến cho mỗi tông ở `mau.css`, và `MAU_LONG` ở `web/js/linh-vat/phang.js`.
- `web/js/tong.js` chạy trước khi trang vẽ, dùng bản nhớ ở trình duyệt nên không nháy; sau đó hỏi máy chủ. Đổi gì cũng qua `window.giaoDien.doi({...})`, mọi nơi nghe sự kiện `tong`. Đổi ở nơi khác (Telegram, máy khác): `dau` của `/api/linh-vat` đổi thì trang đọc lại.
  Bề rộng cột và chỗ đứng của linh vật thì mỗi trình duyệt nhớ riêng.
- **Múi giờ** đổi giờ hiện trên trang và cho Zero biết giờ ở chỗ người dùng (trang gửi kèm `gio_noi_o`, vì máy chủ không có bảng giờ mùa hè). Lịch vẫn chạy theo giờ máy, lời dẫn dặn Zero đổi giờ rồi mới đặt. Nhắn từ Telegram thì Zero chỉ biết tên múi giờ.
- **Tâm trạng** đọc thẳng từ `luot.dang_chay` và `luot.vua_xong`, không sổ riêng. `web/js/linh-vat/nhip.js` là vòng hỏi duy nhất, linh vật và âm thanh cùng nghe: 1,2 giây một lần khi có việc, 4 giây khi rảnh, 15 giây khi tab ẩn.
- **Văn phòng**: phần việc của người khác cùng bộ não chỉ hiện "Đang làm việc cho ...". Zero mở `theo_chuyen_gia` thì bàn của người đó cũng sáng. Đường mở phòng là hằng số `PHONG` ở `web/js/mang/van_phong.js`.
- **Vẽ**: hình kết xuất sẵn (`web/anh/nv`), nên linh vật không dùng 3D lúc chạy; lò xo ở `than.js` lo thở, nhún, nghiêng, chớp mắt bằng cách đổi hình. Nét mặt là bảy hình cho mỗi loài và màu, đồ đeo là lớp hình riêng. Văn phòng 3D dựng mỗi người thành một tấm hình (`trung.js`). Tab ẩn: không cử động. Giảm chuyển động: đứng yên, chỉ đổi nét mặt.
- Linh vật nép thì phần lộ ra bằng đúng lề trang. Ở trang Trò chuyện nó không tự bước ra, vì chuyện đó đã hiện trước mắt.
- `web/3d/three.js` là three.js 0.188.0 gói lại còn 573 KB. Gói lại: `npm i three@0.188.0 esbuild`, viết `vao.js` gồm một dòng `export { ... } from "three"` với các tên ở cuối tệp đó, rồi `esbuild vao.js --bundle --minify --format=esm --legal-comments=inline`.
- Đo 24/12/2026 (`dung/thu_linh_vat.py`, Intel UHD 770, màn 144 Hz): giờ mở trang chat không khác lúc chưa có, chênh trong sai số đo (hai lần: thêm 19 ms, bớt 25 ms); linh vật đứng yên tốn thêm 1,7 tới 3,9% một nhân; kéo và xoay phòng 72 hình một giây.
- Đường web: GET, PATCH `/api/giao-dien`; GET, POST, DELETE `/api/giao-dien/anh/{logo|linh_vat}`; GET `/api/linh-vat`; GET `/api/van-phong`.

### Thanh bên, thẻ trang, tìm nhanh (đợt 4E, xếp lại 25/12/2026)
- Thanh bên: Trò chuyện, rồi bốn nhóm gập (`NHOM` ở `chinh.js`), mỗi lúc một nhóm mở. Trang khai `nhom` thì là một mục. Trang phụ khai `trong: "<mã trang mẹ>"` thay cho `nhom` thì thành một thẻ ở đầu trang mẹ; địa chỉ của nó giữ nguyên. Trang mẹ không có thì nó về lại thanh bên, đúng nhóm của mẹ.
  Việc: Quy trình, Sự kiện (câu 23). Chuyên gia: Văn phòng. Wiki: Đồ thị. Trí nhớ: Quy định. Kỹ năng: Kho Zero. Model: Chi phí. Cài đặt: Giọng nói, Sao lưu, Dùng từ xa, Cập nhật. Tài khoản: Các bộ não.
- Khối `caiDat` của mảng nằm ở trang nào là do bảng `THE` ở `cai-dat.js`; địa chỉ cũ của khối (`#/cai-dat/model`, `#/model/giong-noi`) tự đưa tới chỗ mới.
- Khung lo cho mọi trang: nút (i) giữ câu `ta` và các bước `cach`; `conTrong` cho trang trống; `khungDs` cho trang danh sách (cách dùng ở đầu `mang.js`).
- Ctrl K (`web/js/tim-nhanh.js`): trang, lệnh, cuộc trò chuyện theo cả nội dung, tệp theo tên. Gõ không dấu được. Cuộc khớp trong lời nhắn thì có một dòng trích, chữ khớp in đậm; bấm là tới đúng câu đó (`web/js/toi-cau.js`). Trang Mọi cuộc cũng vậy, và tích được nhiều cuộc để xoá một lần. Phím của khung: Ctrl K, Alt N, Ctrl B, Ctrl / (`PHIM` ở `web/js/chinh.js`, bảng kê ở `web/js/mang/lenh.js`).

### Khung trò chuyện (`zero/mang/tro_chuyen.py`, `web/js/khung-chat.js`, đợt 4E)
- **Một cuộc.** `cuoc` giữ phần chung (vào thùng rác lúc nào, bản nén, model riêng), `cuoc_cua` giữ phần của từng người (ghim, cất, đã đọc tới tin số mấy), vì cuộc trong dự án có vài người xem. Thùng rác 30 ngày rồi xoá hẳn cả tin.
- **Tìm** đi vào nội dung mọi cuộc, kể cả cuộc đã cất, trả luôn mã tin khớp để mở đúng chỗ. Câu đầu dài hơn 40 chữ thì một model nhỏ đặt tên cuộc ở nền.
- **Nhắn thêm khi Zero đang làm.** `POST /api/hoi-thoai/{ma}/noi`. Lời đó tới model ngay sau bước đang chạy (`nhac_buoc`, cả móc của Claude Code lẫn hộp công cụ của máy khác); tới sau bước cuối thì làm nốt trong cùng phiên trước khi giao.
  `l.hoi` được nối thêm lời đó để người soát, trí nhớ cùng thấy. Lượt bị dừng trước khi đọc thì câu sau kể lại. Không còn câu nào đang làm thì thành câu mới như thường.
- **Các bản của một câu** (`hoi_thoai.py`, 26/12/2026). Sửa một câu đã gửi (`/hoi-lai`) hay bảo Zero trả lời lại (`/tra-loi-lai`) là câu đó có thêm một bản, dưới nó có "‹ 2/2 ›". `ban(tin, nhom)` giữ tin đứng đầu của từng bản.
  Mã cuộc luôn chỉ chứa tin của bản đang xem; bản khác nằm ở một dòng `hoi_thoai` có `loai='ban'`, `an=1`, `ban_cat` nói nó thuộc cuộc nào. Lật (`/xem-ban`) là hai bản đổi chỗ trong một giao dịch, thẻ, việc dài, bản nén và phiên Claude đi theo. Vì vậy nơi nào đọc tin theo mã cuộc đều thấy đúng bản đang xem mà không tự lọc.
  Nơi quét tin của mọi cuộc thì phải có `h.loai=''` hoặc `h.an=0`. Chi phí và số liệu thì cố ý đếm cả bản đã cất, vì tiền đã tốn thật. Điều nhớ rút từ một câu đã sửa thì theo bản đang xem (`tri_nho.BAN_XEM`), xoá hẳn cuộc thì điều đang ẩn vào thùng rác.
  Đọc rồi ghi các bản luôn nằm trong một `hoi_thoai.ghi_lien` (giữ quyền ghi từ câu đọc đầu): hai tab, hai luồng cùng lật hay vừa gửi vừa lật vẫn đúng. Câu hỏi và câu trả lời vào sổ cùng một giao dịch; còn tin `dang` trong cuộc thì chưa lật. Thử lại một câu hỏng chưa làm gì thì câu mới lấy đúng `so` của nó, nên trong một bản, tin đầu luôn có `so` nhỏ nhất.
  Bản Zero trước 26/12/2026 không biết các bản. Lùi về đó sửa, thử lại hay xoá hẳn rồi lên lại thì `tro_chuyen.noi_lai_ban` nối lại lúc mở.
- **Gửi lại khi mất lời đáp.** Trang đặt sẵn mã cho tin sắp tạo (`goiMotLan` ở `goi.js`; `trang.ma_tin` khi gửi và nối, `ma_tin` khi sửa và trả lời lại). Gặp lại mã đã có thì máy chủ trả về tin đã nhận kèm `da_nhan`, không chạy lần hai. Nối lại thì trang hỏi bằng mã đó rồi mới nói câu đã tới hay chưa gửi.
- **Tệp và việc đã làm.** Sửa câu mà Zero đã sửa tệp sau câu đó (`vet.mang.tep`, kể cả của chuyên gia được nhờ) thì hỏi có trả về bản trước không; tệp Zero mới tạo thì để nguyên. Trả lời lại thì hỏi cả khi lần trước chỉ ghi tệp mới, gửi đi hay đặt việc, sửa câu thì hỏi khi đã gửi đi hay đặt việc; model được dặn về các việc đó. Riêng ở đây `quyen.co_hau_qua` coi mọi thứ là có hậu quả, trừ công cụ tên mở đầu bằng từ chỉ đọc và lệnh máy chỉ xem. Bước báo lỗi hay bị dừng ngang thì ghi "có thể đã chạy". "Tách thành cuộc mới" (`/tua-lai`) vẫn chép các tin trước câu đó sang một cuộc khác.
- **Đoạn trích** nằm ở `vet.trang.trich` của tin người, đoạn dán dài đi ngay trong `chu` như một khối có rào nên tìm, xuất, kể lại đều thấy.
- **Gợi ý câu tiếp theo**: trang chỉ xin khi đang mở và ô soạn trống, mỗi câu trả lời gọi model nhỏ một lần, tắt ở Cài đặt.
- **Cuộc dài**: trang chỉ vẽ 24 tin cuối, cuộn lên tới đâu vẽ tới đó. Đo 24/12/2026, 500 tin có bảng và bước: mở dưới 0,25 giây.

### Hết lượt và đợi lâu (26/12/2026, `bai/test_het_luot.py`)
- **Hết lượt.** `dong_co.dich_loi` đọc lời Claude báo ra ba điều: họ model nào hết (`rieng`), giờ có lại (`gio_co_lai`, đọc không ra thì trống, không đoán), nguyên văn (`goc`, chỉ hiện trong phần xem thêm). `model.phieu_nghi` thêm model cùng gói còn dùng được, gửi cho trang ở `tin.mang.nghi_may`; việc dài thì ở `dai.nghi` (cột `viec_dai.cho`, JSON).
- **Zero không tự đổi model Claude này sang model Claude khác.** Người bấm mới đổi: `POST /api/model/tin/{ma}` ghi `vet.doi_model`, chỉ câu này hay cả việc dài này theo, kể cả sau khi tắt mở hay dừng rồi làm tiếp. Model của bộ não giữ nguyên. Dự phòng sang ChatGPT như cũ.
- Việc dài đang đợi chạy tiếp sớm khi: bấm nút, đổi model ở trang Model, hay đồng ý thẻ ChatGPT. Claude chạy lại được thì thẻ ChatGPT tự đóng.
- **Đợi lâu.** `Luot.dang_cho` gửi `tin.mang.cho` khi điều đang đợi đổi: `hang` (sau câu trước), `goi` (đã hỏi, chưa đáp gì), `nghi` (đang nghĩ), `thu_lai` (Claude Code báo `api_retry`). Im quá 60 giây thì trang nói đúng điều đó kèm nút Dừng. Xong lượt thì bỏ.
- Cuộc đang chạy cũng được cất khi rời đi, quay lại thấy ngay khung cũ rồi thay một lần bằng khung mới từ máy chủ.

### Lệnh gạch chéo và mục tiêu (`zero/mang/lenh.py`, `zero/mang/lo_trinh.py`, đợt 4E)
- Câu gõ bằng lệnh đi như một câu thường, kèm `vet.trang.lenh = {ma, ...}`; `kem_cau` của mảng đọc nó, nên thử lại hay sửa câu đó vẫn đúng lệnh. Trang và Telegram dùng chung phần chạy.
- **/ke-hoach** (tên cũ /plan vẫn chạy) đặt `l.quyen = "doc"`: mọi việc ghi bị `quyen.py` chặn, không dựa vào lời dặn. Nút "Làm theo kế hoạch này" là câu hỏi có nút của `lam_ro`, nên có cả trên Telegram.
- **/muc-tieu** (tên cũ /goal vẫn chạy) nằm trong một câu trả lời. Claude viết xong thì `truoc_giao` mở một phiên riêng, chỉ đọc, chấm từng tiêu chí người đặt; trượt thì làm tiếp trong cùng phiên kèm lời chê, trượt hai vòng liền thì phải đổi cách.
  Dừng khi đạt, hết vòng, hay quá ngân sách (`vet.tien` cộng tiền người kiểm; máy không báo tiền thì chỉ có số vòng). Trạng thái ở `vet.mang.dich`, code ghi, thẻ "Zero đang hướng tới" vẽ từ đó. Việc dài làm theo mục cũng qua chỗ này sau mục cuối.
- **/gon** nén mọi tin trừ hai lượt cuối thành mục tiêu, đã chốt, còn dở, số liệu, lời dặn; `hoi_thoai.ke_lai` dùng bản nén thay phần cũ và bỏ phiên Claude cũ. Tin cũ còn nguyên trên trang, bỏ bản nén được.
- **/doi-model** (tên cũ /model vẫn chạy; Telegram gõ /doi_model) trên Telegram lưu ở `cuoc.may`; trên trang vẫn theo từng trình duyệt như trước.
- Đo 24/12/2026 bằng Claude thật: xem lời ghi của commit.

### Dự án (`zero/mang/du_an.py`, đợt 4E)
- Dự án là một không gian chung nhẹ hơn phòng Team, nên dùng lại đúng các bảng của nó: `phong_nguoi` (ai được vào), `phong_con` (cuộc nào thuộc về), sổ riêng theo mã. Nhờ vậy `Luot.phong` là mã dự án và tài liệu tìm theo câu hỏi, bài học, trí nhớ riêng, quyền xem đi chung một đường.
  Khác phòng Team: không có trưởng nhóm, không giới hạn chuyên gia, cuộc vẫn nối phiên Claude như thường. Muốn biết mã nào là dự án thì hỏi `du_an.cua`.
- Mặc định riêng người lập; mời ai thì người đó thấy mọi cuộc, tài liệu (câu 70). Từ hai người trở lên thì như phòng nhiều người: không mang trí nhớ riêng của ai vào. Đổi tên, xoá, chuyển một cuộc thì chỉ người mở cuộc đó làm được.
- Thư mục của dự án tự thành tài liệu riêng. Bỏ dự án thì các cuộc về lại danh sách của từng người, lấy lại được (`du_an.cat`).
- Cuộc mới trong dự án: `#/tro-chuyen/da.<mã>`. Trang dự án `#/du-an/<mã>` khai `an` nên không chiếm chỗ ở thanh bên.

### Khối tương tác trong câu trả lời (`web/js/the-hien.js`, đợt 4E)
- Model viết khối có rào: `bieu-do` (cột, đường, tối đa bốn chuỗi), `bieu-mau` (điền rồi gửi thành một câu). JSON hỏng thì hiện như khối mã thường. Telegram nhận bản chữ (`chu_tg._khoi_rieng`), giọng đọc bỏ qua như khối mã, trang chia sẻ thì vẽ nhưng khoá biểu mẫu.
- Mọi bảng từ ba dòng bấm đầu cột là xếp, hiểu số kiểu Việt. Trang HTML: tệp `.html` hay khối `html` mở ở ngăn cạnh khung chat, trong hộp riêng.
- Màu bốn chuỗi của biểu đồ đã kiểm cho người mù màu ở cả hai tông; biểu đồ nào cũng có mục Xem số.
- Model dừng vì chạm giới hạn một lần viết thì `vet.cat_cut`: trang nói rõ câu còn dở, có nút Viết tiếp.

### Khách: hộp thư, kênh, bot, đơn (`khach.py`, `kenh_*.py`, `bot_khach.py`, `xet_don.py`, `don_khach.py`, `zero/mon_xin.py`)
- **Khuôn kênh** ở `zero/kenh.py`: một kênh là một tệp `zero/mang/kenh_<tên>.py` khai `KENH`, có `kiem` (gọi thử khoá), `song` (Zero tự hỏi tin) hoặc `doc` (hãng gọi vào), `gui_chu`, `gui_anh`. Hộp thư và bot không biết kênh nào với kênh nào.
  Địa chỉ nhận tin là `/su-kien/<mã kín>` của mảng `su_kien`, qua chỗ cắm `nhan_ngoai`. Chống trùng bằng mã tin của kênh trong sổ, nên hãng gọi lại hay Zero đọc lại đều chỉ một dòng.
- **Tạo chatbot một mạch** (`#/khach/tao`, `tao_chatbot.py`, `web/js/mang/tao_chatbot.js`): chọn nơi trực, bot nói gì, thử, nối, bật. Nối đứng sau thử (học Chatbase): nối fanpage mất 20 phút, thấy bot nói đúng giá tiệm mình rồi mới có sức qua. Bản dở nằm ở `kh_dat.tao_bot`, bước tính từ thứ đã có thật (kênh, bot) nên bỏ giữa chừng, gỡ kênh, mở máy khác vẫn về đúng bước.
  Mấy ô về tiệm thành một tệp trong `Tài liệu/` giao cho một chuyên gia mới. Không mượn chuyên gia trùng tên, không ghi đè bot có sẵn: tài liệu của họ có khi là chuyện trong nhà. Bot mới tắt tới bước cuối, bấm Bật là bắt đầu soạn sẵn.
  Các ô được điền hộ từ bảng giá, Wiki, điều đã dặn (`/dien-ho`), qua đúng bộ xét chặn chuyện trong nhà, bỏ từng dòng (`kiem_khach.loc_dong`): dòng không tự đủ nghĩa thì kéo theo cả bảng, cả đoạn nó nói tới; tên trang hay quá nửa số dòng là chuyện trong nhà thì bỏ cả trang. Dưới ô nói trang nào còn dòng chưa lấy, vì sao, kèm Mở xem.
- **Thử và dạy tại chỗ** (`khungThu`): dưới mỗi câu có chỗ lấy (`_lay_o_dau`, dò lại bằng con số và chữ, không chắc thì để trống) và Sửa câu này; bot chưa biết thì hiện ngay ô để dạy, dạy xong bot trả lời lại. Đi cùng đường `_nho_dieu`.
- **Bot chỉ soạn sẵn, người bấm Gửi** (30/12/2026, lời anh: "Không có câu nào tự đi"). Bot chỉ có Bật và Tắt. `khach.gui` bắt buộc có `nguoi`, người vừa bấm. Tin `vai='bot'` trong sổ là của bản trước. Đơn cũng thôi tự xác nhận.
  Bộ não chạy trên thư mục trợ lý thì mỗi tin cho khách hỏi cổng một lần (`khach.qua_cong`, `ChuNha.gui_khach`) và vào sổ của Chủ kèm tên người bấm, kể cả Gửi lại, nhắn riêng, tin xác nhận đơn, nhân viên khác bấm. Phạm quy định có khoá hay lớp canh hỏng thì không gửi, câu còn nguyên trong ô. Sổ giữ mã cuộc chat, tên khách tra lúc hiện: khoá chỉ soi lời nhắn.
  **Một câu, một lần** (`khach.con_moi`): mỗi lần bấm Gửi mang theo `moc`, số tin của cuộc chat lúc câu đó hiện ra. Từ đó ai đã trả lời thì nói tên và câu của họ, khách nhắn thêm thì báo rồi giữ chữ đang gõ, bấm lần nữa mới đi. Thẻ ở Telegram, gọi thoại bấm muộn cũng qua chỗ này.
  Khách xin xoá, và lời quá 12 tháng: ở sổ và bản dự phòng, tên, lời, tệp thành "(đã xoá theo yêu cầu)", còn giờ, ai bấm, mã (`giu_nha.xoa_loi_khach`).
  Tài liệu trong thư mục trợ lý là của Chủ: người khác chỉ mở được tệp của chính cuộc trò chuyện của họ (`thu_muc.can_xem`). Lượt trò chuyện của họ còn chạy theo cách cũ nên vẫn đọc được thư mục đó, đợi D2.
  Đối chiếu ở `tai-lieu/doi-chieu/bot-soan-san.md`.
- **Bot đọc một việc của thư mục trợ lý** (`viec_khach.py`, `dat.viec`). Nguồn là tệp ở mục `## Nguồn` cùng mọi tệp trong `_du-lieu/` của việc, đọc lại khi dấu tệp đổi nên sửa Excel xong là câu kế dùng giá mới. Luật là dòng quy định chung và của việc. Không đọc chuyên gia, Wiki, trí nhớ.
  Thư mục làm việc có cả chuyện trong nhà, nên cột giá vốn và vế nói lương, doanh thu bị bỏ trước khi tới model, cùng bộ lọc với Wiki (`kiem_khach.cho_khach`). Danh sách khách thì bỏ cả bảng, nhận theo tên cột hay theo cột có từ ba số máy, email khác nhau; bảng chi nhánh, hotline thì giữ (`_la_so_nguoi`). Dòng "Không dùng" và `luu-tru/` thì thôi đọc.
  Bảng tính đọc hết mọi dòng, mỗi đoạn mang theo dòng tên cột. Quá 300.000 chữ một tệp thì trang bot nói tệp nào đọc thiếu.
  **Con số chỉ tin tài liệu đang dùng** (30/12/2026): lớp kiểm giá, giờ, số máy, phần trăm nhận chứng từ tệp nguồn, đơn của chính khách, thứ vừa tra, điều người vừa điền. Câu đã học và câu tiệm đã trả lời khách khác chỉ để model biết cách nói, câu nào có giá trái bảng giá thì không tới model (`trai_nguon`). Câu để sẵn nhớ dấu các tệp nguồn và quy định lúc soạn (`viec_khach.dau`): dấu đổi thì trang báo đang viết lại, máy chủ không cho gửi câu cũ chưa ai sửa.
  Điều dạy lúc trả lời khách nằm ở `_du-lieu/dieu-da-day.md`, mỗi điều một dòng "Khách hỏi may đồ cưới bao lâu: khoảng 3 tuần", dạy lại thì thay dòng cũ. Người dạy thấy và sửa được câu khách hỏi trước khi lưu. Khách hỏi cùng kiểu câu mà món khác thì dòng đó không tới model (`bo_day_khac_mon`). Đổi tên việc trong Zero thì bot theo; việc mất ngoài Zero thì chuông báo một lần, trang bot nhắc chọn lại. Bộ não còn theo cách cũ đọc như trước: chỗ rẽ ở `_doan_giao`, `nguon_them`, `_loi_dan`, `_ghi_dieu`. Nhân viên trực chung thấy tên việc, không thấy đường dẫn.
  Khách nhắn là soạn ngay; người trả lời xong, khách nhắn tiếp thì câu kế vẫn được soạn. Sổ cũ còn `tu` thì đổi thành `soan` lúc nâng, chuông báo người quản lý một lần (`_bao_doi`).
- **Nối bằng nút của hãng** (`noi_kenh.py`): đăng nhập Facebook rồi chọn nhiều Trang, cấp quyền Zalo OA (OAuth v4, PKCE). `state` ngẫu nhiên, 15 phút, dùng một lần, là bằng chứng duy nhất vì trình duyệt quay về ở tên miền có khi chưa đăng nhập. App ID, App secret mã hoá ở `kh_ung`; mã của từng Trang nằm trong bộ nhớ tới lúc chọn, không ra trình duyệt.
  Meta chỉ có một địa chỉ nhận tin cho một ứng dụng và một loại tin, nên các Trang cùng ứng dụng dùng chung mã kín. Zero tự khai địa chỉ, tên miền đổi thì khai lại. Ứng dụng đang gửi cho chương trình khác (như Javis) thì không tự giành, người bấm Chuyển về Zero mới chuyển.
  Zalo thử địa chỉ trước khi cho thấy OA Secret Key: lời gọi thiếu chữ ký thì trả 200 và bỏ tin, chữ ký sai thì 401.
- **Bảng kiểm** (`Kenh.soat`, GET `/api/khach/kenh/{ma}/soat`): mỗi dòng đạt, phải sửa, hay nên xem. Meta không cho biết ứng dụng đang thử hay chạy thật; Zero nhìn quyền nào đã duyệt.
- **Luật của hãng nói lúc soạn** (`Kenh.luat`): Meta 24 giờ, nhắn riêng một tin trong 7 ngày; Zalo OA 7 ngày, ngoài 48 giờ có thể tính tiền; WhatsApp 24 giờ.
- **Ai đang lo.** `kh_cuoc.lo` là có người tự tay trả lời, `can` là vì sao Zero không soạn được, `cho_luc` là khách đợi từ lúc nào. Trả lời thẳng trong ứng dụng của kênh (Messenger, Zalo OA, Zalo cá nhân báo lại) cũng tính. Tin Zero vừa gửi được kênh dội lại thì nhận ra bằng mã tin và chữ.
  Đợi quá mức đặt thì báo Quản lý, quá hai giờ báo lần nữa.
- **Bot được tra cứu** (`bot_tra.py`, 26/12/2026). Quản lý chọn cho từng bot: đơn của đúng cuộc chat, một bảng trong tệp, một việc chắc chắn chỉ để xem của ứng dụng. Mã rút tên món (luôn là tên của tiệm) hay mã đơn từ câu khách, mã gọi, mã chỉ giữ ô được đánh dấu rồi mới đưa vào Tài liệu của `soan`; model không gọi gì và không đặt tham số.
  Đơn ở ứng dụng phải khớp cả mã lẫn 4 số cuối điện thoại; thiếu, sai hay không có thì model nhận cùng một câu. Sai ba lần trong một giờ, tính theo cuộc và theo mã, là thôi tra và nhắc người trực kiểm lại. Quá 5 giây, hỏng, hay chữ lạ (`an_toan`) cũng vậy. Bot là đối tượng `bot` ở `ket_noi_ai`, "Mọi người" không gồm bot. Mỗi lần tra ghi ở `bt_lan`.
- **Bot soạn một câu** (`bot_khach.soan`, dùng chung cho khách thật, Thử bot, nút Zero soạn): một lời hỏi không công cụ, có tài liệu của chuyên gia, câu đã học, đúng cuộc chat đó, và điều tiệm biết về chính mình (`nguon_them`): điều Quản lý và người đang soạn đã dặn về tiệm, điều vừa dạy lúc trả lời khách, Wiki, câu tiệm đã trả lời khách khác trong 60 ngày. Vế nói giá vốn, doanh thu, nhân sự bị bỏ trước khi tới tay model. Trượt kiểm thì viết lại một lần, vẫn trượt thì để sẵn kèm lời nhắc chỗ phải xem.
  Khiếu nại, xin huỷ, đòi gặp người, xin xoá dữ liệu, đơn lớn, tra cứu hỏng (`NHOM`) thì chuông và dưới ô soạn đều nói rõ. Khách gửi ảnh, chạm trần tiền, model hỏng thì không có câu, `can` nói vì sao.
  Dưới ô ghi ý nào lấy ở đâu. Còn lời nhắc thì Enter đầu tiên chưa gửi. Điều chưa ai ghi thì hiện ô điền tại chỗ, điền một lần là nhớ, và các câu đang để sẵn cho khách khác được viết lại. Hai nơi ghi khác nhau thì ô đó nói tên trang và cho hai nút chọn; mã đoạn `N8` là chuyện giữa Zero và model, không ra màn (`_thieu_ro`). Chuyện trong nhà, chuyện chưa công bố thì câu soạn nói "em chưa có thông tin" (`_khong_he_lo`): "chưa chia sẻ được" là khách biết có chuyện. Mỗi khách chỉ một bản, câu nào soạn cũng đi qua chỗ xét đơn. Chọn cỡ hay sửa đơn thì câu để sẵn viết lại.
  Dò lộ bằng model thật: `uv run --locked python dung/do_lo_khach.py <cổng>`.
- **Khách đang đợi** chỉ có một nghĩa, `khach.dang_doi`: khách chưa được trả lời. Bộ lọc, thanh bên, màn chào cùng số đó. Đơn đợi xác nhận đếm riêng ở thẻ Đơn và lịch, số ở chuông không tính dòng về khách.
- **Kiểm trước khi gửi** (`zero/kiem_khach.py`, hàm thuần): giá phải là giá của đúng món đang nói, hay nhân số lượng, cộng, bớt theo phần trăm có trong tài liệu; giờ, hạn, số điện thoại, địa chỉ, tên hàng, còn hàng, lời hứa phải có trong tài liệu; không nói đã chốt, đã đặt; không chối là AI; không lộ lời dặn. Giá khách ép thì không được nhắc lại.
- **Học**: người sửa câu để sẵn rồi gửi thì thành `bk_hoc`. Chỉ khác cách nói thì dùng ngay; có giá, giờ, tên hay thông tin riêng của khách thì đợi bấm.
- **Câu bot chưa biết** (`bk_bi`): gom theo điều khách hỏi, đếm số khách. Dạy ở đó là đi đúng đường của ô "Zero chưa biết" (`_nho_dieu`): vào tệp điều đã dạy của việc, hay trí nhớ ở cách cũ. Dạy ở đâu thì điều đó và các cách viết khác của cùng câu hỏi cũng ra khỏi mục này. Chuyện trong nhà thì trang nói rõ là bot không dùng. Khách xin xoá thì lời của họ bị xoá, tên điều ở lại.
- **Khách chốt thì có đơn** (`xet_don.py`). Mọi tin khách nhắn tới đều qua đúng một chỗ xét, không kể chế độ bot hay ai đang lo cuộc.
  Lượt soạn nghe ra trọn đơn thì ghi luôn (`tu_cau`). Không ai soạn, đơn thiếu giá, khách xin huỷ hay đơn cũ đã xác nhận thì Haiku đọc cả cuộc ở nền (`doc_nen`), code tra giá và so lời khách như cũ. `dk_don.tin` là tin khách cuối cùng đơn đã nghe theo: xét lại đúng các tin đó không đẻ thêm đơn.
  Khách đổi thì bản nháp chưa ai sửa đổi theo; huỷ thì tự bỏ, có Lấy lại. Đơn người đã sửa hay xác nhận thì chỉ nhắc. Chỉ khi khách đặt hẳn một đơn nữa mới có đơn thứ hai. Ba chấm của cuộc chat có "Lên đơn từ cuộc này".
  Bấm Gửi câu để sẵn, không sửa gì đáng kể, là duyệt câu đó. Tự gõ mới là nhận cuộc.
  Giá tra ở tài liệu của bot trước, rồi điều đã dặn và Wiki; câu từng trả lời khách khác thì không. Đo bằng model thật: `uv run --locked python dung/do_chot_don.py <cổng>`, ba mươi tư cuộc.
  **Có đọc hay không** dựa vào chỗ cuộc chat đang đứng (`_dang_doc`), không chỉ vào chữ của tin mới: khách đáp câu tiệm vừa hỏi, đang có bản nháp, đã nói chuyện mua mà chưa thành đơn, hay gọi tên món của tiệm thì đều đọc. "Bạc xỉu lớn nha em" không mang chữ mua nào mà là chốt đơn.
  **Hỏi giá không phải là mua** (`zero/mon_xin.py`, hàm thuần): món mới chỉ vào đơn đang có khi khách nói lấy, thêm, cho, đặt món đó, hay ừ đúng câu tiệm hỏi lấy thêm. Chưa chắc thì nằm ở "Khách xin", người quyết. Món đang có không tự mất, không tự đổi số. Món khách chưa hề gọi tên mà model tự nghĩ ra thì không vào đơn; khách gọi tắt ("2 mm lớn") thì vẫn lên. Lời khách xin đổi cũng qua cái chốt này.
  **"Như lần trước"** (`lan_truoc`): món, cỡ, nơi giao lấy ở đơn cũ của đúng khách đó, giờ lấy ở lời mới, giá tra theo hôm nay, đơn ghi "Như đơn N". Khách có mấy đơn cũ khác nhau mà không chỉ rõ thì hỏi lại, có câu soạn sẵn phòng khi câu của model không dùng được, và chuông báo. "Giao chỗ cũ" là địa chỉ của đơn gần nhất, rồi tới hồ sơ, không có thì để trống. Chỗ bình luận công khai thì không nhắc đơn cũ.
  Phí giao chỉ lấy ở lời tiệm nói sau khi đơn trước xong (`don_khach.loi_ve_phi`). Khách huỷ rồi đổi ý thì dấu "Khách xin huỷ" tự hết.
- **Phiếu chốt sau khi nạp** (`phieu_chot.py`, 27/12/2026), nằm dưới dòng "Đã bổ sung Wiki": mỗi chỗ bản mới khác điều đang có là một dòng, hai nút. Bấm là Wiki, điều đã dặn của người bấm, tài liệu giao cho bot đổi cùng lúc, hoàn tác một lần cho cả. Bên thắng chỉ tới bot khi bot đang nói bên thua, và chỉ khi người bấm là Quản lý. Bản mới chưa tới ngày áp dụng thì giữ cả hai, bot vẫn nói bản đang dùng. Chỗ lệch do code tìm, không hỏi model.
- **Chuyện riêng trong bộ não có người khác** (`kiem_khach.chuyen_kin`, hẹp hơn chuyện trong nhà với khách): lúc nạp nói thẳng ai đang xem được, nút Để ở bộ não riêng chuyển cả trang lẫn tài liệu gốc. Người không quản bộ não hỏi mà bước đọc ra chuyện đó thì kết quả bước bị giữ lại tới lúc trả lời xong; câu trả lời từ chối kể thì bước cũng không hiện (`luot._che_kin`). Trang chỉ Chủ và Quản lý xem: chưa làm, đợi anh quyết. Ghi chú vẫn mở được thẳng ở trang Wiki nếu chưa chuyển đi.
- **Đơn, lịch**: giá do code tra, không lấy số của model. Đơn nào cũng có người bấm xác nhận. Tin báo khách về đơn hiện ra trước, sửa được, bấm Gửi mới đi; cổng cho qua thì đơn mới đổi trạng thái, không qua thì đơn còn nguyên. Khách đang trả giá (`mon_xin.mac_ca`) thì chưa phải là đặt.
- **Zalo cá nhân**: Zero mở một chương trình Node riêng (`javis-zalo`, ghim bản) cho mỗi nick, nói chuyện bằng MCP. Tải về máy lần đầu khi người bấm Hiện mã QR và tích đã đọc rủi ro.
- **Khung chat website**: website dán một thẻ script, khung là trang `/s/khung/<mã>` của Zero trong iframe, chỉ website đã khai mới nhúng được.
- Giữ tin 12 tháng (`don_cu`), xoá theo yêu cầu (`xoa_khach`, chỗ cắm `khach_xoa`), đơn đã chốt ở lại mà bỏ tên, số, địa chỉ. Khôi phục bản sao lưu cũ thì khách đã xoá hiện lại, chưa có danh sách để xoá lần nữa.
- Chưa làm: nhóm chat, nghe tin thoại và xem ảnh khách gửi (báo người trực), gửi tệp không phải ảnh, bot gửi ảnh sản phẩm, đẩy đơn sang phần mềm bán hàng, gửi ảnh qua Instagram, biết tin WhatsApp gửi đi rồi mà không tới, và các kênh đã bỏ ở câu 133.

| Đường | Ghi |
|---|---|
| GET `/api/khach/cuoc?tim=&loc=&kenh=&nhan=`; GET, PATCH `/api/khach/cuoc/{ma}`; POST `.../gui`, `.../nhan-rieng` | hộp thư |
| PATCH, DELETE `/api/khach/ho-so/{ma}`; POST `.../gop`, `.../ghi-chu`, `/api/khach/tach/{ma}` | hồ sơ |
| GET `/api/phieu-chot?tin=`; POST `/api/phieu-chot` (`{tin, khoa, giu}`), `.../hoan-tac`, `.../de-rieng` | phiếu chốt sau khi nạp, chuyện riêng |
| GET, POST `/api/khach/kenh`; PATCH, DELETE `/api/khach/kenh/{ma}`; POST, GET, DELETE `/api/khach/zalo/qr`; GET `/api/khach/thong-ke?ngay=` | kênh, số liệu |
| GET, PUT `/api/khach/noi/{meta\|zalo}`; POST `.../mo`, `/api/khach/noi/meta/chon`; GET `/s/ve/{meta\|zalo}`, `/s/tiem/quyen-rieng-tu`; GET, POST `/api/khach/kenh/{ma}/soat` | nối bằng nút, bảng kiểm |
| GET, PUT, DELETE `/api/tao-chatbot`; POST `.../bot`, `.../xong` (`{kieu, gio}`); GET `.../dien-ho` | tạo chatbot một mạch |
| GET `/api/bot-khach/{ma}/cau-thu`; POST `/api/bot-khach/{ma}/day` (`{hoi, dap}`) | câu nên thử, dạy lúc thử |
| GET `/api/bot-khach/bi`; POST, DELETE `/api/bot-khach/bi/{ma}`; POST `.../lay-lai` | câu bot chưa biết |
| GET, POST `/api/bot-khach`; PATCH, DELETE `/api/bot-khach/{ma}`; POST `.../thu`, `.../bo-de`, `.../bo-de/da-xem`, `/api/bot-khach/soan/{cuoc}` | bot |
| GET, PUT `/api/bot-khach/trang` (`{bat: [{duong, dau}], tat: [duong]}`) | ghi chú Wiki bot được dùng |
| GET `/api/don-khach?loc=`; PATCH `/api/don-khach/{ma}`; POST `.../chot`, `.../bo`, `.../lay-lai`; PUT `/api/don-khach/tu-chot/{don\|lich}`; POST `/api/xet-don` (`{cuoc}`) | đơn, lịch, lên đơn từ một cuộc |

Thử thật bằng Claude, mọi kênh là máy chủ giả: `uv run python dung/thu_khach.py <cổng> [--bo-de] [--anh <thư mục>]`.

### Các đợt
- **4A nền chất lượng** (xong 24/12/2026, mốc `dot-4a`). `do_luong` (vết, nguồn lỗi, bảng điểm, bộ đề), `model` (chọn model, mức suy luận, model dự phòng: ChatGPT qua Codex, Claude API, OpenRouter), `tri_nho` (điều nhớ,
  sổ thực thể, hạn, hoàn tác), `lam_ro` (phiếu việc, hỏi có nút, chặn lặp vòng, kết quả dài ra tệp).
- **4B bộ não** (xong 24/12/2026). `tep` (cây tệp, xem Excel, Word, PDF, sửa, thùng rác 30 ngày), `wiki` (ghi chú, liên kết hai chiều, đồ thị, chưng cất có nguồn, soát, ghi chú ngày),
  `bo_nao` (tạo, đổi tên, xếp, xoá, xuất, nhập bộ não, tải cả thư mục lên). Ghi chú là tệp `.md` thật trong thư mục làm việc của bộ não; sổ chỉ giữ chỉ mục dựng lại được.
- **4C kết nối** (xong 24/12/2026, mốc `dot-4c`). `ket_noi.py`: đăng nhập OAuth, nhiều tài khoản một dịch vụ, ứng dụng qua HTTP, kho ứng dụng; `giong_noi`: gọi thoại, đọc to, tin thoại; Telegram thoại và nhóm.
  - Logo ứng dụng (26/12/2026, anh dặn: bắt buộc có logo với mọi ứng dụng nối qua MCP về sau, nếu hãng có logo chính thức). `hinh_ung_dung.py` là nơi duy nhất trả lời. Mục trong kho và Telegram có logo cất sẵn ở `zero/logo`, nguồn từng cái ở `zero/logo/nguon.json`.
    Ứng dụng khác tìm lúc nối, ở nền: (a) `icons` trong `serverInfo`, (b) trọn bộ Simple Icons cất sẵn, khớp tên miền rồi tên, (c) biểu tượng trên trang của tên miền gốc, (d) chữ cái. Kết quả ở bảng `ud_hinh`; vướng mạng thì thử lại khi mở trang Ứng dụng hoặc mỗi ngày. Kết nối cũ được bù lúc Zero mở.
    Thêm ứng dụng vào kho thì thêm logo: tải tệp ra ngoài cây mã, xem, khai ở `dung/dong_goi_logo.py` rồi chạy nó. Thiếu thì `bai/test_hinh_ung_dung.py` trượt.
- **4D làm việc nhóm** (xong 24/12/2026, mốc `dot-4d`). `cong_su`, `team`, `quy_trinh`, `bang_viec`, `chu_dong`, `su_kien` (webhook, canh trang), `viec_toi` (việc, lịch hẹn, thói quen), `ky_nang`, `kho_zero`, `chia_se`, `thong_bao_day`, `tu_xa`.
- **4E phần còn lại** (xong 24/12/2026, mốc `dot-4e`, 1.001 bài kiểm). `ma_nguon`, `chi_phi`, `may_nay`, `sao_luu`, `cap_nhat`, `youtube`; `linh_vat`, `van_phong`, `giao_dien`; `tro_chuyen`, `lenh`, `lo_trinh`, `du_an`; `khach`, `bot_khach`, `don_khach` và bảy kênh. Đo trên bản cuối: chữ đầu câu thường 1,80 giây (mốc `dot-4d` 1,86), bộ đề 22/22 hai lần mỗi đề.
- **Đợt 5 dễ dùng** (đêm 24 rạng 25/12/2026, mốc `dot-5a` tới `dot-5d`). Bốn lượt người dùng thử độc lập (vai ở `.claude/agents/nguoi-dung-thu.md`: mở Zero bằng trình duyệt thật, tự xem ảnh, chỉ ghi phiếu) xen bốn đợt sửa. Người dùng thử không bao giờ là người sửa.
  - Giao kèo của khung, ghi ở đầu `web/js/mang.js`: trang khai `ta` (một câu nói trang để làm gì, nay nằm sau nút (i)), `tenThe` (tên thẻ đầu), `tu` (từ khác để tìm ở Ctrl K); mảng đặt `data-moi` lên mục thanh bên khi có thứ mới; thanh soạn ở đáy mang `data-o-day` để lời báo nổi tránh nó. Lỗi ô nhập bằng tiếng Việt và vùng chạm 44px do khung lo cho mọi trang.
  - Linh vật có dải riêng ở mép (`--dai-lv`); `tong.js` chừa dải đó trước khi vẽ để trang không xô ngang.
  - Lời tiệm nói với khách và đơn: từ lúc gửi một câu tới khi so xong câu đó với đơn thì không xác nhận được, ở cả trang lẫn máy chủ; đơn thiếu giá hay phí giao cũng vậy.
  - Việc nền tự chấm ở dòng cuối `[Kết quả: làm được | không làm được]`, máy đọc rồi bỏ; không làm được thì vào "Cần anh chị".
  - Đăng nhập và mở trang không đợi `claude auth status` (hỏi ở nền). Bộ kiểm: mỗi tệp một Zero riêng; trình lái Playwright chạy ở nhân nhanh.
  - Số đo trên `dot-5d`: 1.147 bài kiểm, bộ đề 22/22, chữ đầu câu thường 1,60 giây (trước đợt này 1,62). Mức suy luận vẫn là cao theo lời anh; ở mức vừa bộ đề cũng 22/22 và bài 600 chữ ra chữ đầu sau 1,7 giây thay vì 46 giây.

- **Vòng 15** (27/12/2026, dừng ở đây theo lời anh). Ba người soát độc lập rồi sáu phần sửa: chữ đầu câu hằng ngày từ 11,8 còn 4,0 giây (`tra_truoc.py`), thẻ hàng khách trong chat (`khach_doi.py`), nói giá mới một lần (`gia_moi.py`, `so_gia.py`), đơn khách ghép từng dòng (`mon_xin.py`), đọc lệnh xoá như máy đọc (`lenh_xoa.py`), nút lùi đóng lớp nổi (`web/js/nac.js`), nhân viên vào thẳng tiệm.
  - Bản cuối chưa có người soát độc lập chấm lại. Hỏi lại trước khi làm tiếp: bộ lọc đơn bằng chữ hay để model chép nguyên lời khách cho từng món; người ít quyền còn sửa thẳng được trang quy định ở Wiki; ý chụp hoá đơn một nút là lo xong.

Mỗi đợt xong khi: bài kiểm xanh, tôi tự chạy lại bằng Claude thật, xem ảnh màn hình hai cỡ hai tông, mở dữ liệu của bản trước không mất gì, câu hỏi thường không chậm đi quá 0,3 giây.
Bản anh đang dùng ở `D:\Zero-chay` chỉ đổi khi anh đóng Zero.

### Trang Code (`ma_nguon.py`, `kho_git.py`, `cua_so_lenh.py`, `phien_claude.py`, `web/js/to-mau.js`)
Chỉ Chủ. Cửa sổ lệnh thêm một điều: chỉ khi mở Zero từ chính máy này (`tu_may_nay`, câu 83).
- **Phiên** là một hội thoại `loai='code'` kèm một dòng `ma_phien`. Chỗ cắm `dung_luot(l)` đổi `l.cwd`, `l.quyen`, `l.bien`, nên trò chuyện, soát, thẻ, dừng, máy dự phòng chạy y như chat. `l.bien` bỏ python riêng của Zero khỏi PATH để lệnh dùng đúng python của máy.
- **Mốc** nằm ở kho git riêng của Zero cho từng phiên (`bo_nao/<mã>/moc_code/<phiên>.git`), không đụng kho của người dùng, giữ đúng từng byte (bỏ qua `.gitattributes`, theo `.gitignore`). Cất ngay trước bước đầu tiên có thể đổi tệp, nên câu chỉ hỏi thì không tốn gì. Trả về mốc nào cũng cất lúc này trước.
- **Cây riêng**: `cay_code/<phiên>`, nhánh `zero/<tên>-<mã>`. Xoá phiên mà còn tệp chưa lưu thì để nguyên cây.
- **Ba mức** dùng lại `quyen.py`: Lập kế hoạch là `doc`, Hỏi khi cần là `de_xuat`, Toàn quyền là `toan_quyen`. Mức nào thì gộp hay đẩy vào bản chính, đẩy đè lịch sử cũng hiện thẻ (`kho_git.vao_ban_chinh`).
- **GitHub** qua `gh`. Một phút xem kiểm tra tự động một lần; đỏ thì mở lượt sửa kèm nhật ký, xong tự đẩy lại, ba lần chưa được thì báo người. Máy chưa có `gh` thì vẫn đẩy nhánh bằng git và nói rõ phần chưa làm được.
- **Phiên Claude Code sang Zero** (câu 78): code đọc tệp phiên, lấy lời đã nhờ, kế hoạch, các mục, tệp đã sửa, lời cuối; kể vào câu đầu của phiên mới. Không ghi gì vào `~/.claude`.

### Chi phí và Máy này (`chi_phi.py`, `may_nay.py`)
Chỉ Chủ.
- Số của từng câu trả lời lấy thẳng từ `tin.vet`. Lời gọi model chạy nền không thuộc câu nào (nhặt điều nhớ, chắt Wiki, chấm bài học, chạy thử) vào sổ chung `cp_nen`, ghi ở `dong_co.hoi_json` và `vet.chot`. Vì vậy tổng của trang luôn bằng tổng vết cộng sổ nền. ChatGPT và máy gọi bằng khoá không báo giá: trang nói rõ bao nhiêu lần chưa có giá, không đoán.
- Tổng tính cả máy, phần bóc tách (nguồn, việc, ai làm, model) chỉ của bộ não đang mở.
- Gói tháng: Claude Code gửi `rate_limit_event` ở mỗi lượt, `cp_han` giữ cửa sổ 5 giờ và cả tuần. Tới 80 và 95% thì nhắc, mỗi mốc một lần cho mỗi cửa sổ.
- Trần ngày, tháng: nhắc ở 50, 80, 100%, mỗi mốc một lần. Bật phanh thì chạm trần là đưa công tắc AI tự vận hành của mọi bộ não về Tắt; người bật lại thì trong kỳ đó không tắt nữa.
- **Chương trình còn sót**: lúc một lượt hay một lệnh máy xong, `CayTienTrinh.tha` hỏi Windows trong nhóm tiến trình của nó còn ai sống và ghi vào `mn_ct` (số hiệu kèm giờ bắt đầu). Chỉ dừng được thứ có trong sổ này, không dò theo tên.
- **Tệp tạm**: chỉ nhìn trong thư mục dữ liệu, xem trước rồi mới dọn, lúc dọn thì xét lại từng món.

### Sao lưu và cập nhật (`luu.py`, `sao_luu.py`, `cap_nhat.py`)
Chỉ Chủ.
- **Kho sao lưu** (`luu.KhoLuu`): nội dung tệp nằm theo dấu sha256 nên tệp không đổi chỉ chiếm chỗ một lần; mỗi lần chụp là một danh sách tệp. Chụp mọi thứ trong thư mục dữ liệu và thư mục có sẵn của các bộ não, trừ thứ tạm, bộ giọng nói, chỉ mục tìm, cây và mốc của phiên code.
- **Bản ở ngoài** là cùng khuôn đó, mã hoá AES-GCM, chìa lấy từ mật khẩu qua scrypt, tên khối là HMAC nên nhìn vào thư mục không biết có tệp gì. Muối nằm trong kho, vì vậy chỉ cần thư mục và mật khẩu là mở được ở máy mới. Zero giữ chìa đã mã hoá bằng `khoa.bin`, không giữ mật khẩu.
- **Nhịp**: từ hai giờ sáng, hôm nay chưa có bản đầy đủ thì chụp; máy tắt đêm thì lúc mở chụp bù. Bảy ngày mỗi ngày một bản, rồi mỗi tuần một bản tới 30 ngày (câu 86). Mỗi tuần đọc lại trọn bản mới nhất, so dấu, mở thật từng sổ. Mã đổi thì lúc mở chụp các sổ trước khi nâng cấp.
- **Khôi phục**: chụp lúc này trước, đọc ra và so dấu hết, rồi mới thay. `kho.thay_so` chặn mọi nơi mở sổ trong lúc thay; có chương trình khác giữ sổ thì không thay gì. Chỉ bỏ tệp đã có trong bản chụp trước khi khôi phục. Xong thì công tắc AI tự vận hành về Tắt và tin Telegram chưa gửi coi như đã gửi, để không làm lại việc đã làm.
- **Cập nhật** bằng nút ở Cài đặt: lấy bản mới ra chỗ riêng, cho nó mở một bản sao các sổ (`python -m zero kiem`), đạt mới chuyển. Trước khi chuyển, bản cũ viết sẵn `ve-ban-cu.cmd`. Người canh mở lại khi mã thoát là 75; Zero tắt ngoài ý muốn mà tệp đó còn thì về bản cũ, và bản cũ trả các sổ về như trước lúc chuyển. Bản mới trả lời được trong 90 giây thì tự bỏ tệp đó.
  Bài kiểm chỉ chạy một lần cho mỗi cây mã. Hook `pre-commit` chạy cả bộ lúc ghi, qua thì để dấu `zero-da-kiem/<mã cây>` (giờ, số bài) trong thư mục git chung, mọi cây làm việc của kho cùng thấy. Thư mục có tệp chưa đưa vào bản ghi thì không để dấu, vì bài kiểm đã chạy trên thứ khác. Bản có dấu: bấm "Cập nhật", đồng ý một lần, Zero mở thử rồi chuyển và mở lại luôn. Bản không có dấu: chạy cả bộ ở chỗ riêng, vài phút, đạt mới có nút chuyển. Bước mở thử không bao giờ bỏ.
  `git merge` tự tạo bản gộp thì git không gọi `pre-commit`, nên bản gộp chưa có dấu: gộp xong chạy `sh .githooks/pre-commit` một lần.
  `uv.lock` và `pyproject.toml` không đổi thì mở thử bằng python đang chạy, đổi thì `uv` dựng bộ thư viện mới.
  Muốn đi theo bản nào thì nhìn nhánh theo dõi, không có thì nhánh chính của `origin`, không có nữa thì nhánh chính của kho trên máy.
- Thử thật: `uv run python dung/thu_may_tinh.py <cổng>` (một phút, Claude thật), `uv run python dung/thu_cap_nhat.py <cổng>` (chừng sáu phút, kho mẫu, bắt đầu từ `Zero.cmd` kiểu cũ; thêm `do` để đo giờ hai đường với bộ bài kiểm thật).

### Đọc video YouTube (`youtube.py`)
Công cụ `doc_youtube` lấy phụ đề công khai của video, ưu tiên phụ đề người viết theo tiếng gốc, mỗi đoạn chừng nửa phút kèm mốc thời gian. Không có phụ đề thì nói không có, không đoán.
