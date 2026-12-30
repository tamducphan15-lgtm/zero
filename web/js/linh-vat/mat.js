// Mặt trứng của một người ở cỡ nào cũng vẽ được: Zero, hay người đã trả lời trong một cuộc cũ. Cùng một người thì mọi nơi cùng một màu, cùng nét mặt.
//   matTrung(c, { co, tam, caAnh })   c: { ma, ten, hinh, mau }, bỏ trống hoặc ma "" là Zero. co: chiều cao, 22 trong dòng chữ, 32 trong danh sách, 48 ở thẻ, 72 ở hồ sơ.
//                              tam: một tên trong TAM (phang.js); Trả về một phần tử, nằm ngoài trình đọc màn hình: tên đứng cạnh đã nói
//                              caAnh: Zero mang cả ảnh khuôn mặt đã chọn ở Cài đặt, như linh vật. Ảnh thì không đổi nét mặt được, nên mặt nào báo tâm trạng hay hiện trước lúc đăng nhập thì để trống
//   aoLinhVat()                loài, màu, đồ đeo, món, hoa văn, ảnh đã chọn ở Cài đặt > Linh vật, đưa thẳng cho trungPhang
//   banCua(ma)                 { loai, mau } của người đó, kèm đồ nghề theo tên, trống là Zero
import { h } from "../dom.js";
import { diaChiAnh } from "../giao-dien/anh.js";
import { LOAI, MAU, VO, theoTen } from "./nhan-vat.js";
import { trungPhang } from "./phang.js";

const DAY = ["bien", "hong", "la", "tim", "kem", "cam"], LOAI_CG = Object.keys(LOAI);
const gd = () => window.giaoDien?.dat || {}, trong = (ds, x, khong) => (x in ds ? x : khong);
export const banZero = () => { const mau = trong(MAU, gd().lv_mau, "cam"); return { loai: trong(LOAI, gd().lv_loai, "ga"), mau, deo: gd().lv_deo || "khong", mon: gd().lv_mon || "khong", vo: trong(VO, gd().lv_vo, "tron") }; };
export const aoLinhVat = () => ({ ...banZero(), anh: diaChiAnh("linh_vat") });
const rai = (chu) => [...chu].reduce((t, k) => (t * 31 + k.charCodeAt(0)) >>> 0, 7);

export const banCua = (ma, ten) => (ma ? { loai: LOAI_CG[rai(ma) % LOAI_CG.length], mau: DAY[rai(ma) % DAY.length], ...theoTen(ten || ma) } : banZero());

const khuya = () => { const g = new Date().getHours(); return g >= 23 || g < 5; };

function ve(o) {
  const { c, co, tam, caAnh } = o.mat, ma = c?.ma || "", zero = !ma && !c?.ten;
  o.dataset.tam = tam || (zero && khuya() ? "khuya" : "ranh");
  o.replaceChildren(trungPhang({ ...(zero ? aoLinhVat() : { ...banCua(ma || c.ten, c.ten), ...(c.hinh ? { loai: c.hinh, mau: c.mau } : {}) }), ...(caAnh ? {} : { anh: "" }), tam: o.dataset.tam, co }));
}
// Tâm trạng vừa đổi thì mặt nhún một cái
const veHet = () => document.querySelectorAll(".mat-trung").forEach((o) => { if (!o.mat) return; const cu = o.dataset.tam; ve(o); o.classList.toggle("moi", cu !== o.dataset.tam); });

addEventListener("tong", veHet);

export function matTrung(c, { co = 40, tam = "", caAnh = false } = {}) {
  const o = h("span", { class: "mat-trung", "aria-hidden": "true", style: `--mat: ${co}px` });
  o.mat = { c, co, tam, caAnh }; ve(o);
  return o;
}
