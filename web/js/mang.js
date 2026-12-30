// Khung cắm phía trang. Mỗi mảng là một tệp web/js/mang/<ten>.js, xuất những thứ nó góp, đều không bắt buộc:
//   trang   = [{ ma, ten, bt, nhom, thu, ve(goc, con) }]  trang mới trên thanh bên; nhom: "lam" (bày thẳng) | "nao" | "nang" (hai nhóm gập Trợ lý, Năng lực) | "may" (thực đơn của thẻ người dùng); thu: số nhỏ đứng trước.
//             `trong`: mã trang khác thay cho nhom, khi đó trang này là một thẻ ở đầu trang kia, thanh bên không dài thêm. `an`: chỉ mở bằng địa chỉ, không hiện ở đâu; kèm `timRa` thì Ctrl K vẫn tìm ra. `tuThe`: trang mẹ tự vẽ hàng thẻ của mình, kể cả cho các trang con
//             `ta`: một câu, tối đa khoảng 90 chữ cái, nói trang để làm gì và khác trang hàng xóm ở đâu. Khung để nó sau nút (i) cạnh tên trang. Trang mẹ khai `tuThe` thì tự lo. Có `con` là đang mở riêng một mục: đầu trang chỉ còn đường về danh sách. `taCaCon`: `con` chỉ là chỗ cần xem ngay trong đúng trang đó nên đầu trang giữ nguyên; `dsCon`: [mã] những `con` như vậy khi các `con` khác vẫn là một mục
//             `cach`: ["bước 1", "bước 2"], cách bắt đầu, nằm cùng chỗ sau nút (i). Trang còn trống thì chỉ một dòng kèm một nút: conTrong(chu, nut) ở dom.js
//             `tenThe`: tên ngắn trên hàng thẻ. Trang mẹ dùng nó để không lặp lại tên đã có ở đầu trang. `tu`: những từ khác người ta hay gõ để tìm trang này ở Ctrl K
//   caiDat  = [{ ten, thu, chiChu, ve() }]                 một khối ở trang Cài đặt, ve() trả về phần tử; `tu`: từ khác hay gõ để tìm nó ở Ctrl K. `o`: [[tên, từ khác]] từng ô trong khối cũng tìm được, phần tử của ô mang data-muc="<tên không dấu, nối gạch>"
//   nutTin  = (tin, khung) => phần tử hoặc null            nút thêm dưới một câu trả lời
//   dauTin  = (tin, khung) => phần tử hoặc null            khối hiện trên các bước, cả lúc đang làm; thứ `l.ke` gửi ra nằm ở tin.mang
//   duoiTin = (tin, khung) => phần tử hoặc null            khối hiện dưới chữ của câu trả lời
//   khoiTin = (tin, khung) => phần tử hoặc null            khối có việc phải làm, đứng cuối câu trả lời ngay từ lúc `l.ke` gửi tới, không đợi viết xong. Trả về đúng phần tử cũ ở lần gọi sau thì chữ đang gõ trong đó còn nguyên
//   oSoan   = (soan) => phần tử hoặc null                  nút thêm ở ô soạn, đứng cạnh nút gửi; việc ít dùng thì soan.mucThem.push([hình, tên, việc]) để nằm trong thực đơn dấu cộng
//   lenh    = [{ ma, ten, goi, chay(soan, chu, tep) }]     lệnh gõ bằng dấu / ở ô soạn; `goi` là lời gợi phần gõ sau, không có thì chọn là chạy luôn. tep: tệp đang đính, chỉ khi có nhanTep
//   moTep   = (duong) => hứa                             mở một tệp của trợ lý ngay trên trang; không mảng nào khai thì tệp mở ở thẻ mới
//   kemGui  = () => ({ ten: du }) hoặc hứa của nó         gửi kèm mỗi câu hỏi; phía máy chủ nằm ở json.loads(l.hoi["vet"])["trang"]
//   viecTep = (tep) => [hình, tên, việc] hoặc null       dòng thêm trong bảng "Tuỳ chọn cho tệp này" của tệp đang xem
//   viecCuoc = (cuoc) => [hình, tên, việc] hoặc null     dòng thêm trong thực đơn của một cuộc, ở thanh bên và ở tên cuộc; cũng là nút ở góc phải đầu cuộc
//   dauTep  = (tep, napLai) => phần tử hoặc null          khối hiện trên một tệp đang xem, và trên trang Tài liệu (tep.kieu là "thu_muc")
//   duoiTep = (tep) => phần tử hoặc null                  khối hiện dưới một tệp đang xem, tep là thứ GET /api/tep/mo trả về
//   nutChuong = (b) => phần tử hoặc null                 nút làm ngay tại chỗ ở một dòng của chuông và ở thông báo nổi của nó
//   roiNao  = () => hứa                                   chạy xong mới đổi sang trợ lý khác: lưu nốt phần đang gõ, buông thứ của trợ lý cũ
// Bốn điều khung lo sẵn cho mọi mảng:
//   ô điền sai  báo bằng tiếng Việt ngay dưới ô, kể cả biểu mẫu tự gọi reportValidity(). Muốn lời riêng thì đặt data-loi="..." trên ô
//   data-moi    đặt data-moi="<số>" lên liên kết thanh bên của trang (.muc[href="#/<ma>"]) khi có thứ mới chưa xem, bỏ thuộc tính khi hết: khung vẽ số đó cạnh tên trang, nhóm đang gập thì tên nhóm mang tổng
//   bao()       giữa đáy phần trang, trang có ô soạn ở đáy thì ngay trên ô soạn; điện thoại trong một cuộc thì phủ thanh trên; tự tắt, riêng lỗi ở lại tới khi đóng
//   data-o-day  trang nào có thanh soạn ở đáy thì đặt thuộc tính này lên chính thanh đó: lời báo nổi đứng ngay trên nó, không che ô gõ và nút gửi
// Trang danh sách thì dùng khung chung khungDs ở dom.js, đừng tự vẽ hàng lọc và ô tìm (mẫu: ung-dung.js; không có gì để lọc thì bỏ `nhan`, mẫu: mang/ma_nguon.js). Viên số 0 tự ẩn, hàng không còn gì để chọn tự ẩn, quá năm viên thì phần sau vào viên Thêm, viên đang chọn tự ghi vào địa chỉ:
//   const khung = khungDs({ nhan: "Lọc ứng dụng", tim, nut: nut("Thêm", ...), doi: (ma) => bay(ma) });   tim: ô nhập của trang, trang tự nghe `input`; nut: một nút hay một mảng, đứng cùng hàng với tên trang; doi: người ta vừa chọn viên nào
//   goc.append(khung.el); khung.ds.append(danhSach);                                                       ds: chỗ đặt danh sách
//   khung.datLoc([{ ma: "", ten: "Tất cả", so: 12 }, { ma: "a", ten: "Loại A", so: 3, nhom: "Loại" }]);   gọi lại mỗi khi số đổi; `nhom` là tên nhóm trong thực đơn Thêm
//   khung.chon("");                                                                                        chọn một viên, có gọi doi(). Lúc chưa có số thì để so: CHUA_BIET
import { lay } from "./goi.js";

export const gop = { trang: [], caiDat: [], nutTin: [], dauTin: [], duoiTin: [], khoiTin: [], oSoan: [], lenh: [], moTep: [], kemGui: [], viecTep: [], viecCuoc: [], dauTep: [], duoiTep: [], nutChuong: [], roiNao: [] };
let dang;
export const napMang = () => (dang ??= (async () => {
  const { js, css } = await lay("/mang");
  for (const d of css) if (!document.querySelector(`link[href^="${d}"]`)) document.head.append(Object.assign(document.createElement("link"), { rel: "stylesheet", href: d }));
  const ds = await Promise.allSettled(js.map((d) => import(d)));
  ds.forEach((r, i) => {
    if (r.status === "rejected") return console.error("Không nạp được " + js[i], r.reason); // một mảng hỏng thì các mảng khác vẫn chạy
    for (const k in gop) if (r.value[k]) gop[k].push(...[].concat(r.value[k]));
  });
  gop.trang.sort((a, b) => (a.thu ?? 50) - (b.thu ?? 50));
  for (const k of ["caiDat", "lenh"]) gop[k].sort((a, b) => (a.thu ?? 50) - (b.thu ?? 50));
})().catch((e) => { dang = null; throw e; })); // Zero đang tắt lúc mở trang: lần thử sau hỏi lại
