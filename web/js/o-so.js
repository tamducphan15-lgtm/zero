// Ô số dùng chung của các trang có số: Số liệu khách, Chi phí, Chất lượng, Máy này. Con số to dẫn đầu, tên ở trên, một ý ở dưới.
import { h, bieu } from "./dom.js";

// ten: đo gì. so: con số đã viết thành chữ. dv: đơn vị, viết nhỏ cạnh số. giai: một ý. voi: { chu, len, tot } so với kỳ trước: len là tăng, tot là đổi theo hướng tốt, trống là chưa biết tốt xấu. them: phần tử nằm dưới số
export const oSo = ({ ten, so, dv, giai, voi, them, canh }) => h("div", { class: "o-so" + (canh ? " canh" : "") }, h("dt", {}, ten), h("dd", { class: "o-gia" }, so, dv && [" ", h("span", {}, dv)]), them && h("dd", {}, them),
  voi && h("dd", { class: "o-voi" + (voi.tot == null ? "" : voi.tot ? " tot" : " xau") }, voi.len != null && bieu(voi.len ? "len" : "xuong", 14), voi.chu), giai && h("dd", { class: "nho" }, giai));
export const cacSo = (ds) => { const o = ds.filter(Boolean).map(oSo); return h("dl", { class: "cac-so" + (o.length === 5 ? " nam" : "") }, o); }; // năm ô thì một hàng, không để ô thứ năm rơi xuống một mình

// So hai kỳ bằng lời: "Thêm 3 so với kỳ trước". cao: tăng là tốt (true), là xấu (false), hay không nói tốt xấu (null)
export function voiTruoc(nay, truoc, { viet = String, cao = null, ky = "kỳ trước" } = {}) {
  if (nay == null || truoc == null) return null;
  const d = nay - truoc;
  return d === 0 ? { chu: `Bằng ${ky}` } : { chu: `${d > 0 ? "Thêm" : "Bớt"} ${viet(Math.abs(d))} so với ${ky}`, len: d > 0, tot: cao == null ? null : (d > 0) === cao };
}
