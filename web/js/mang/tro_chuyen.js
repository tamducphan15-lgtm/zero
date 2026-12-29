// Cài đặt của khung trò chuyện.
import { h, congTac, khoiLoi } from "../dom.js";
import { goi, lay } from "../goi.js";
import { anh } from "../xung-ho.js";

export const caiDat = [{ ten: "Trò chuyện", thu: 15, ve() {
  const o = h("div", {});
  const nap = () => lay("/tro-chuyen/dat").then((r) => o.replaceChildren(congTac(r.goi_y, "Gợi ý câu tiếp theo", (goi_y) => goi("PATCH", "/tro-chuyen/dat", { goi_y }))), (e) => o.replaceChildren(khoiLoi(e, nap)));
  nap();
  return h("div", { class: "ud-dau" }, h("div", {}, h("strong", {}, "Gợi ý câu tiếp theo"), h("p", { class: "nho" }, `Trả lời xong, một model nhỏ đoán câu ${anh()} có thể nhắn tiếp và hiện chữ mờ trong ô soạn. ${matchMedia("(pointer: coarse)").matches ? "Chạm vào chữ mờ là dùng." : "Bấm Tab là dùng."}`)), o);
} }];
