// Khung cắm phía trang. Mỗi mảng là một tệp web/js/mang/<ten>.js, xuất những thứ nó góp, đều không bắt buộc:
//   trang   = [{ ma, ten, bt, nhom, thu, ve(goc, con) }]  trang mới trên thanh bên; nhom: "lam" | "nao" | "may"; thu: số nhỏ đứng trước.
//             `trong`: mã trang khác thay cho nhom, khi đó trang này là một thẻ ở đầu trang kia, thanh bên không dài thêm. `an`: chỉ mở bằng địa chỉ, không hiện ở đâu. `tuThe`: trang mẹ tự vẽ hàng thẻ của mình, kể cả cho các trang con
//             `ta`: một câu, tối đa khoảng 90 chữ cái, nói trang để làm gì và khác trang hàng xóm ở đâu. Khung vẽ nó ngay dưới hàng thẻ, chỉ ở đầu trang (không có `con`). Trang mẹ khai `tuThe` thì tự hiện câu này. `taCaCon`: `con` chỉ là chỗ cần xem ngay trong đúng trang đó nên câu này vẫn hiện
//             `tenThe`: tên ngắn trên hàng thẻ. Trang mẹ dùng nó để không lặp lại tên đã có ở thanh trên. `tu`: những từ khác người ta hay gõ để tìm trang này ở Ctrl K
//   caiDat  = [{ ten, thu, chiChu, ve() }]                 một khối ở trang Cài đặt, ve() trả về phần tử; `tu`: từ khác hay gõ để tìm nó ở Ctrl K. `o`: [[tên, từ khác]] từng ô trong khối cũng tìm được, phần tử của ô mang data-muc="<tên không dấu, nối gạch>"
//   nutTin  = (tin, khung) => phần tử hoặc null            nút thêm dưới một câu trả lời
//   dauTin  = (tin, khung) => phần tử hoặc null            khối hiện trên các bước, cả lúc đang làm; thứ `l.ke` gửi ra nằm ở tin.mang
//   duoiTin = (tin, khung) => phần tử hoặc null            khối hiện dưới chữ của câu trả lời
//   oSoan   = (soan) => phần tử hoặc null                  nút thêm ở ô soạn
//   lenh    = [{ ma, ten, goi, chay(soan, chu, tep) }]     lệnh gõ bằng dấu / ở ô soạn; `goi` là lời gợi phần gõ sau, không có thì chọn là chạy luôn. tep: tệp đang đính, chỉ khi có nhanTep
//   moTep   = (duong) => hứa                             mở một tệp của bộ não ngay trên trang; không mảng nào khai thì tệp mở ở thẻ mới
//   kemGui  = () => ({ ten: du }) hoặc hứa của nó         gửi kèm mỗi câu hỏi; phía máy chủ nằm ở json.loads(l.hoi["vet"])["trang"]
//   viecTep = (tep) => [hình, tên, việc] hoặc null       dòng thêm trong bảng "Việc với tệp này" của tệp đang xem
//   duoiTep = (tep) => phần tử hoặc null                  khối hiện dưới một tệp đang xem, tep là thứ GET /api/tep/mo trả về
//   nutChuong = (b) => phần tử hoặc null                 nút làm ngay tại chỗ ở một dòng của chuông và ở thông báo nổi của nó
//   roiNao  = () => hứa                                   chạy xong mới đổi sang bộ não khác: lưu nốt phần đang gõ, buông thứ của bộ não cũ
// Bốn điều khung lo sẵn cho mọi mảng:
//   ô điền sai  báo bằng tiếng Việt ngay dưới ô, kể cả biểu mẫu tự gọi reportValidity(). Muốn lời riêng thì đặt data-loi="..." trên ô
//   data-moi    đặt data-moi="<số>" lên liên kết thanh bên của trang (.muc[href="#/<ma>"]) khi có thứ mới chưa xem, bỏ thuộc tính khi hết: khung vẽ số đó cạnh tên trang
//   bao()       nằm trên câu đầu trang (`ta`), ở Trò chuyện thì trên cùng khung chat, trang không có câu đó thì giữa đáy màn (nên trang mà `con` chỉ là chỗ cần xem thì khai `taCaCon`); tự tắt, riêng lỗi ở lại tới khi đóng
//   data-o-day  trang nào có thanh soạn ở đáy thì đặt thuộc tính này lên chính thanh đó: lời báo nổi đứng ngay trên nó, không che ô gõ và nút gửi
import { lay } from "./goi.js";

export const gop = { trang: [], caiDat: [], nutTin: [], dauTin: [], duoiTin: [], oSoan: [], lenh: [], moTep: [], kemGui: [], viecTep: [], duoiTep: [], nutChuong: [], roiNao: [] };
let dang;
export const napMang = () => (dang ??= (async () => {
  const { js, css } = await lay("/mang");
  for (const d of css) document.head.append(Object.assign(document.createElement("link"), { rel: "stylesheet", href: d }));
  const ds = await Promise.allSettled(js.map((d) => import(d)));
  ds.forEach((r, i) => {
    if (r.status === "rejected") return console.error("Không nạp được " + js[i], r.reason); // một mảng hỏng thì các mảng khác vẫn chạy
    for (const k in gop) if (r.value[k]) gop[k].push(...[].concat(r.value[k]));
  });
  gop.trang.sort((a, b) => (a.thu ?? 50) - (b.thu ?? 50));
  for (const k of ["caiDat", "lenh"]) gop[k].sort((a, b) => (a.thu ?? 50) - (b.thu ?? 50));
})());
