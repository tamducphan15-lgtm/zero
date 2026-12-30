// Hỏi lại có nút chọn.
import { h, nut, baoLoi } from "../dom.js";

export function duoiTin(tin, khung) {
  const hoi = tin.trang_thai === "xong" && tin.mang?.hoi;
  if (!hoi) return null;
  const o = h("div", { class: "hoi-chon", role: "group", "aria-label": hoi.cau }, hoi.chon.map((c) => nut(c, async () => {
    const khoa = (k) => o.querySelectorAll("button").forEach((b) => { b.disabled = k; });
    khoa(true);
    try { await khung.gui(c); } catch (e) { baoLoi(e); }
    khoa(false); // gửi được thì câu mới nằm dưới, cả khối này tự ẩn
  })), h("p", { class: "nho" }, "Bấm một nút, hoặc gõ câu trả lời khác."));
  return o;
}
