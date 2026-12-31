// Lớp canh của một trợ lý: máy chạy thử ngay lúc mở trang rồi mới nói đang chạy hay đang hỏng
import { h, khoiLoi } from "./dom.js";
import { lay } from "./goi.js";
import { ngayGio } from "./ngay-gio.js";

export function dongCanh(ma) {
  const o = h("div", { role: "status" }, h("p", { class: "nho" }, "Đang kiểm"));
  lay(`/tro-ly/${ma}/canh`).then((c) => o.replaceChildren(h("p", {}, c.hong ? `Đang hỏng từ ${ngayGio(c.tu * 1000)}: ${c.ly_do}.` : "Đang chạy."),
    h("p", { class: "nho" }, c.hong ? "Trong lúc này không gì được gửi ra ngoài. Zero đang tự sửa, xong thì báo ở chuông." : "Nó hỏi trước khi gửi ra ngoài, giữ bản cũ của tài liệu và ghi sổ đã gửi.")), (e) => o.replaceChildren(khoiLoi(e)));
  return o;
}
