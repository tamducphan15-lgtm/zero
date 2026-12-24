// Hỏi lại có nút chọn, và danh sách các phần người dùng yêu cầu.
import { h, bieu, nut, baoLoi } from "../dom.js";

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

const KET = { xong: ["xong", "xong"], khong_duoc: ["canh_bao", "không làm được"], cho: ["", "chưa xong"] };
export function dauTin(tin) {
  const ds = tin.mang?.yeu_cau;
  if (!ds) return null;
  const dang = tin.trang_thai === "dang", xong = ds.filter((y) => y.ket === "xong").length;
  return h("details", { class: "yeu-cau", open: dang || xong < ds.length },
    h("summary", {}, bieu("mui_ten", 14), `Xong ${xong} trên ${ds.length} phần`),
    h("ol", {}, ds.map((y) => h("li", { class: y.ket }, y.ket === "cho" ? h("i", { "aria-hidden": "true" }) : bieu(KET[y.ket][0], 14),
      h("span", {}, y.viec, h("span", { class: "an-mat" }, `, ${KET[y.ket][1]}`), y.vi_sao && h("span", { class: "nho" }, y.vi_sao))))));
}
