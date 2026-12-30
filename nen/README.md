# Agent Harness

Bộ trợ lý giúp một người không biết gì về AI và code nhận được kết quả như người thạo AI. Bạn nói việc cần làm bằng lời thường. Phần mà người thạo vẫn làm bằng tay, như nêu rõ thế nào là xong, đòi nguồn, bắt kiểm lại, không gửi trùng, thì bộ này làm thay.

Chạy trên Claude Code. Repo chỉ chứa phần mặc định. Tài liệu của bạn nằm trong folder `tro-ly-ai` trên máy bạn, không bao giờ lên đây.

## Cài

1. Bấm nút xanh **Code**, chọn **Download ZIP**, giải nén.
2. Làm theo máy của bạn:

| Máy | Cách làm |
|---|---|
| Windows 10, 11 | Nháy đúp `CAI-DAT-WINDOWS.bat`. Hiện "Windows protected your PC" thì bấm **More info**, rồi **Run anyway**. Bấm **Yes** khi hỏi quyền. Được nhắc khởi động lại thì khởi động lại rồi nháy đúp lần nữa. |
| Mac | Mở **Terminal**, gõ `bash` và một dấu cách, kéo tệp `CAI-DAT-MAC-LINUX.command` thả vào, nhấn Enter. |
| Linux | Chạy `bash CAI-DAT-MAC-LINUX.command`. |

Thấy chữ **XONG** là dùng được. Cần tài khoản Claude trả phí hoặc API. Đang dùng bản cũ thì cài đè lên: tài liệu, quy định và sổ đã gửi được giữ lại.

## Dùng

Mở biểu tượng **Tro ly** ngoài màn hình rồi nói bình thường. Không có lệnh phải nhớ, không có chế độ phải bật.

**Lần đầu mở**, máy hỏi vài câu tiếng Anh, có bản chỉ dẫn tiếng Việt hiện ra trước. Chỗ dễ vấp nhất là **Trust this folder?**: máy chọn sẵn "No, exit". Đồng ý thì nhấn mũi tên xuống để chọn "Yes, I trust this folder", rồi mới nhấn Enter.

**Khung hỏi khi gửi thư** cũng bằng tiếng Anh: `1. Yes` là đồng ý lần này, `3. No` hoặc phím Esc là không. Đừng chọn `2`, vì đó là từ nay không hỏi nữa.

1. **Thả tài liệu** vào **Tha tai lieu vao day** ngoài màn hình: bảng giá, danh sách khách, vài báo giá cũ. Nói "xếp giúp". Nó xếp rồi báo đã để gì ở đâu.
2. **Nhờ việc.** "Chị Hạnh An Phát hỏi giá 5 ghế xoay, trả lời giúp." Thư gửi ra ngoài thì khung hỏi hiện lên, bạn đọc rồi bấm.
3. **Sửa lưng một lần.** "Từ nay báo giá nào cũng ghi hiệu lực 15 ngày."

Vài câu hay dùng:

- "Hôm qua gửi báo giá cho anh Khoa chưa?"
- "Lỡ xoá bảng giá rồi, lấy lại giúp"
- "Soi lại giúp hợp đồng này"
- "Kế hoạch này có ổn không, nói thẳng"
- "Tình hình sao rồi", "Rút kinh nghiệm đi", "Dùng bạn thế nào?"

Muốn thư cho ai đó khỏi phải bấm thì nói: "anh Tuấn kế toán là người trong nhà". Bạn bấm đồng ý một lần.

## Hiểu nó trong ba phút

Hãy hình dung bạn vừa nhận một nhân viên rất giỏi, nhưng chưa biết gì về tiệm của bạn.

- **Phần mặc định** là nghề người đó mang theo khi vào làm: biết kiểm lại trước khi gửi, biết hỏi đúng lúc, biết làm từng bước. Ai thuê cũng nhận được như nhau.
- **Phần riêng** là những gì người đó học được ở tiệm bạn: giá cả, khách quen, nếp làm việc. Càng làm lâu càng rành.

Bộ trợ lý này cho bạn phần nghề ngay từ ngày đầu. Phần riêng lớn dần khi bạn dùng.

### Từng thành phần là gì

| Thành phần | Nói cho dễ hiểu | Để làm gì | Nó hoạt động thế nào | Của ai |
|---|---|---|---|---|
| **Cửa vào** `CLAUDE.md` | Người tiếp nhận | Hiểu bạn muốn gì và chọn đúng cách làm | Được đọc trọn mỗi khi bạn mở trợ lý. Bạn không phải bật | Mặc định |
| **Quy trình** (20) | Bảng các bước cho một loại việc | Làm đủ bước, không sót | Gặp loại việc nào thì mở bảng đó ra làm theo. Ví dụ `gui-di`: chọn đúng người, xem đã gửi chưa, soi, gửi, đọc lại | Mặc định |
| **Kỹ năng** (26) | Một tài lẻ | Một việc nhỏ mà nhiều quy trình cùng cần | Quy trình gọi tên thì mới dùng. Ví dụ `soi-lai`: nhờ một AI khác tìm lỗi | Mặc định |
| **Nguyên lý** (23) | Thói quen của người làm việc giỏi | Làm cho đúng, dù là việc gì | Bước nào cần thì đọc lại. Ví dụ: mở tệp ra xem rồi mới nói là xong | Mặc định |
| **Phần canh** `canh-giu/` | Két sắt, bảo vệ và camera | Giữ những điều không được sai | Là chương trình máy, không phải lời dặn. AI không cãi và không sửa được | Mặc định |
| **Quy định** `QUY-DINH.md` | Nội quy của tiệm bạn | Cho biết ở đây phải thế nào | Được đọc cùng cửa vào. Bạn nói "từ nay..." thì nó ghi thêm | **Riêng** |
| **Nguồn** `_du-lieu/` | Tủ hồ sơ | Nơi tra giá, khách, chính sách | Phải mở ra đọc trước khi nói con số nào | **Riêng** |
| **Cách làm riêng** `_skill/rieng/` | Bí quyết của tiệm | Cách làm chỉ tiệm bạn mới có | Có bản riêng thì dùng thay bản mặc định | **Riêng** |
| **Thứ đã làm ra** `_du-an/` | Kệ thành phẩm | Báo giá, hợp đồng đã làm | Mỗi việc một folder con. Lưu vào đây. Không lấy số từ đây để làm cái mới | **Riêng** |
| **Sổ** `so.jsonl` | Nhật ký | Nhớ đã làm gì, gửi gì cho ai | Máy tự ghi sau mỗi việc | **Riêng** |

### Dễ nhầm nhất: quy định, quy trình, kỹ năng, nguyên lý

Cùng một việc gửi báo giá cho chị Hạnh:

- **Quy định** nói: báo giá phải có hiệu lực 15 ngày. *Ở đây phải thế nào.*
- **Quy trình** nói: chọn đúng người, xem đã gửi chưa, soi, gửi, đọc lại. *Làm theo thứ tự nào.*
- **Kỹ năng** nói: cách nhờ một AI khác tìm lỗi trong thư. *Làm một việc nhỏ cho khéo.*
- **Nguyên lý** nói: thấy lá thư trong hộp Đã gửi rồi hãy nói là đã gửi. *Làm việc gì cũng nên vậy.*

Mẹo phân biệt: **đem câu đó sang một tiệm khác, bỏ hết tên và con số đi, nó còn đúng không?** Còn đúng thì là mặc định. Không thì là riêng.

Khi trái nhau thì theo điều cụ thể hơn: quy định của bạn, rồi cách làm riêng, rồi quy trình, rồi nguyên lý, sau cùng là kỹ năng có sẵn của Claude.

### Mặc định đứng yên, phần riêng khôn lên

| | Phần mặc định | Phần riêng |
|---|---|---|
| **Đổi khi nào** | Gần như không, chỉ khi bạn cài bản mới | Mỗi khi bạn dặn, sửa lưng, hay đưa tài liệu |
| **Ai được sửa** | Người giữ repo này | Trợ lý, theo lời bạn |
| **Có trên GitHub không** | Có, ai tải cũng giống nhau | **Không**. Chỉ nằm trên máy bạn |
| **Cài bản mới thì sao** | Thay bằng bản mới | Giữ nguyên |

**Làm sao chắc là hai phần không lẫn vào nhau?** Không trông vào lời dặn, mà có ba lớp máy giữ:

1. **Để riêng folder.** `_skill/mac-dinh/` và `_skill/rieng/`. Nhìn là biết của ai.
2. **Khoá.** Trợ lý không ghi được vào phần mặc định. Bạn bảo nó sửa phần mặc định thì nó làm một bản riêng để dùng thay.
3. **Kiểm mỗi lần mở.** Máy so phần mặc định với bản gốc. Tệp nào bị sửa hay bị xoá thì được trả lại, phần đã sửa cất sang `_skill/rieng/`. Đồ riêng để nhầm vào phần mặc định thì được chuyển ra. Không mất gì, và trợ lý báo bạn một câu.

### Bảo trì

Phần riêng lớn lên thì cũng phải dọn. Có hai nhịp:

| Nhịp | Xem gì | Bạn phải làm gì |
|---|---|---|
| **Mỗi ngày, máy tự soát** khi bạn mở hoặc nhờ việc đầu tiên trong ngày | Quy định hoặc nguồn qua ngày ghi trong đó, bảng giá đổi mà cách kiểm chưa đổi theo | Không có gì thì máy im. Có thì trợ lý báo một câu, mỗi chuyện một lần |
| **Bảo trì đầy đủ**, nhắc nhiều nhất mỗi tuần một lần | Quy định trùng hay trái nhau, việc chưa ghi nguồn, nguồn đang dùng mà lâu không sửa, cách làm chưa ghi khi nào dùng, việc và lỗi lặp lại | Đọc bảng rồi chọn |

Quy định có thời hạn thì nói đủ ngày, tháng, năm: "tặng thảm đến hết 31/12/2026". Máy chỉ nhận ra khi có đủ ba số.

Bạn nói **"bảo trì đi"**. Nó rà rồi đưa một danh sách nên giữ, sửa, bỏ gì, kèm việc bạn hay nhờ lặp lại nên thành cách làm sẵn. Bạn chọn thì nó mới làm.

## Bên trong

```
tro-ly-ai/
├─ cong-viec/                 folder của bạn
│  ├─ CLAUDE.md               MẶC ĐỊNH cửa vào
│  ├─ QUY-DINH.md             riêng   quy định cho mọi việc, người trong nhà
│  ├─ _tha-vao-day/           riêng   tài liệu mới, xếp xong thì trống
│  ├─ _skill/                 có mục lục mọi cách làm
│  │  ├─ mac-dinh/            MẶC ĐỊNH 20 quy trình, 26 kỹ năng, 23 nguyên lý
│  │  └─ rieng/               riêng   cách làm của bạn, nhật ký bảo trì
│  ├─ _du-lieu/               riêng   tài liệu bạn đưa, nhiều việc cùng dùng
│  │  └─ _MUC-LUC.md          máy tự viết, luôn khớp với folder
│  └─ _du-an/                 riêng   mỗi việc một folder con, có mục lục các việc
│     └─ ban-hang/            một việc, tên đổi được
│        ├─ QUY-DINH.md       khi nào dùng, lấy số ở tệp nào, quy định của việc này
│        ├─ bao-gia-....docx  thứ đã làm ra, kê trong _MUC-LUC.md cạnh đó
│        ├─ _du-lieu/         nguồn chỉ việc này dùng, nếu có
│        └─ _skill/           cách làm và cách kiểm của riêng việc này, nếu có
└─ canh-giu/                  MẶC ĐỊNH phần canh, trợ lý không sửa được
   ├─ canh.py                 cổng gửi, sổ, khoá, bản chụp, giữ phần mặc định
   ├─ ban-goc/                bản gốc để đối chiếu
   ├─ so, so.jsonl            tra sổ, và sổ của bạn (riêng)
   └─ lay-lai, kho.git        lấy bản cũ, và kho bản cũ của bạn (riêng)
```

Bản trước để folder việc ngay trong `cong-viec/`. Folder đó vẫn dùng được, cài bản mới không chuyển đi đâu cả.

Việc xếp thành cây, cách làm xếp phẳng. Thứ đặt ở việc cha thì việc con dùng được. Quy định của việc con thay được quy định ở trên khi ghi rõ thay dòng nào, trừ dòng ghi "tuyệt đối".

Vì sao thiết kế như vậy thì đọc tài liệu Agent Harness.

## Điều gì giữ bằng code, điều gì giữ bằng lời dặn

Lời dặn thì AI có thể quên. Code thì không, nhưng code không hiểu nghĩa. Nên chỉ những thứ dưới đây dùng code:

| Điều phải giữ | Giữ bằng |
|---|---|
| Không gửi, tạo, xoá gì ở ứng dụng ngoài khi bạn chưa bấm | Khung hỏi từng lần, ghi địa chỉ lấy từ đâu, hai ngày qua đã gửi gì cho người đó, và quy định tuyệt đối của bạn. Người trong nhà thì gửi luôn |
| Không gửi trùng, không nói "đã gửi" khi chưa rõ | Sổ ghi nguyên văn máy chủ trả lời. Lệnh y hệt trong hai ngày bị chặn |
| Quy định có khoá không bị phạm trong thư gửi đi | So chữ. Phạm thì trả về kèm quy định bị phạm |
| Không tự nới cổng | Gỡ khoá, sửa quy định tuyệt đối, thêm người trong nhà thì bạn phải bấm |
| Lỡ xoá, lỡ sửa vẫn lấy lại được | Chụp folder trước mỗi lượt |
| Phần mặc định không bị sửa, không lẫn đồ riêng | Khoá quyền ghi, và so với bản gốc mỗi lần mở |
| Không kết thúc bằng lời hứa "để mình báo lại" | Câu trả lời chỉ có lời hứa thì bắt viết kết quả ngay. Người soi và agent phụ luôn chạy trong cùng lượt, không chạy nền |
| Mục lục của `_du-lieu/`, `_du-an/`, từng việc và `_skill/` khớp với folder thật | Máy viết lại khi mở, mỗi lần bạn nhờ, và cuối mỗi lượt. AI không phải đếm |
| Nguồn ghi cho từng việc còn đúng chỗ | Mỗi lần bạn nhờ, máy thử từng đường dẫn trong mục Nguồn. Tệp chỉ đổi tên, đổi chỗ, giống hệt từng byte, thì máy tự sửa đường dẫn và báo bạn. Bị xoá, bị sửa, hoặc có hai tệp giống nhau thì chỉ báo, không tự chọn. Tệp có đúng nội dung không thì vẫn do AI và bạn |
| Ứng dụng lỗi thì không nói nhầm là "không có" | Ứng dụng báo lỗi là máy nhắc trợ lý ngay. Ứng dụng chưa nối thì chỉ có lời dặn |
| Kỹ năng có sẵn của Claude không lấn quy trình của bộ này | Mở kỹ năng nào là máy nhắc trợ lý vẫn phải theo quy trình, quy định và chỗ lưu. Nhắc chứ không chặn |
| Không để lại tệp lệnh tạm, không để tệp nằm rải trong `_du-an/` | Cuối lượt máy tìm tệp mới sinh ra sai chỗ, có thì bắt dọn. Tệp phải giữ lại thì lượt sau nhắc thêm một lần |
| Code AI viết không làm hại máy | Vùng cách ly của Claude Code: không mạng, không thấy tệp riêng. Vì vậy lệnh máy chạy luôn, không hỏi bạn |

Khoá một quy định thì ghi ngay cuối dòng quy định đó. Bạn cứ nói, trợ lý tự ghi:

```
- Không hứa hoàn tiền toàn bộ. [khoá: cấm "hoàn tiền 100%", "bao đậu"]
- Báo giá phải ghi thời hạn. [khoá: có "báo giá" thì phải có "hiệu lực 15 ngày"]
```

## Nên biết trước

- **Khoá không hiểu nghĩa.** Cấm "hoàn tiền 100%" thì "trả lại toàn bộ" vẫn lọt. Giới hạn bằng số như giảm tối đa 8% không khoá được, một AI khác soi trước khi gửi sẽ giữ.
- **Lỡ chọn "don't ask again"** ở khung gửi thì mỗi lần mở, máy nhắc trợ lý báo bạn, kèm cách bỏ.
- **Vẫn nên đọc thư trước khi bấm.** Người soi cũng là AI.
- **Trợ lý sửa thẳng** tài liệu khi bạn nhờ, và xếp tài liệu mới luôn không hỏi. Muốn quay lại thì nói.
- **Tệp vừa tạo rồi xoá trong cùng một lượt** thì không lấy lại được.
- **Nó không biết điều bạn chưa từng viết ra.** Càng nhiều tài liệu trong `_du-lieu/` thì càng đúng.
- **Trợ lý không tự tải được từ GitHub**, vì lệnh máy bị chặn mạng để giữ an toàn. Cần tải thì nó đưa bạn một dòng lệnh để dán.
- **Không kèm LibreOffice.** Công thức Excel có kết quả khi bạn mở tệp bằng Excel.
- Nên dùng Sonnet trở lên. Chưa thử trên máy Windows, Mac thật và app Claude desktop.

## Sao lưu, nối ứng dụng, cập nhật

- **Sao lưu.** Bộ cài hỏi muốn lưu ra đâu, chọn một folder trên ổ ngoài hoặc OneDrive. Mỗi ngày một tệp zip, giữ 14 bản, bốn ngày không có bản mới thì trợ lý báo. Đổi chỗ thì xoá `canh-giu/noi-sao-luu` rồi chạy lại bộ cài. Lấy lại thì mở tệp zip, chép thứ cần vào `cong-viec`.
- **Nối ứng dụng.** Gmail, Drive, Lịch: vào claude.ai, **Settings > Connectors**, bấm Connect, mở lại trợ lý. Đọc thì trợ lý làm luôn, gửi hay sửa thì hỏi bạn. Số nào lấy từ ứng dụng thì bảo nó ghi vào mục Nguồn của việc, ví dụ ứng dụng `Google Drive`, bảng Kho 2026.
- **Kỹ năng có sẵn của Claude.** Kỹ năng và plugin trong tài khoản Claude của bạn vẫn dùng được, như đồ nghề cho từng bước. Chúng không nằm trong `_skill/` nên không có trong mục lục. Muốn biết đang có gì thì hỏi: "Bạn đang có kỹ năng và ứng dụng nào?"
- **Cập nhật.** Tải ZIP mới rồi cài lại. Quy định, tài liệu và cách làm bạn tự thêm không bị đụng. Phần mặc định được thay mới. Lỡ sửa gì trong phần mặc định thì phần sửa được cất sang `_skill/rieng/`.

## Giấy phép

MIT.
