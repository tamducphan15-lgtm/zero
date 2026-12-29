// Mặt trứng của một người ở cỡ nào cũng vẽ được: một chuyên gia, hay Zero. Cùng một người thì mọi nơi cùng một màu, cùng nét mặt.
//   matTrung(c, { co, tam, caAnh })   c: { ma, ten, anh }, bỏ trống hoặc ma "" là Zero. co: chiều cao, 22 trong dòng chữ, 32 trong danh sách, 48 ở thẻ, 72 ở hồ sơ.
//                              tam: một tên trong TAM (phang.js); bỏ trống thì theo việc người đó đang làm. Trả về một phần tử, nằm ngoài trình đọc màn hình: tên đứng cạnh đã nói
//                              caAnh: Zero mang cả ảnh khuôn mặt đã chọn ở Cài đặt, như linh vật. Ảnh thì không đổi nét mặt được, nên mặt nào báo tâm trạng hay hiện trước lúc đăng nhập thì để trống
//   aoLinhVat()                loài, màu, đồ đeo, món, hoa văn, ảnh đã chọn ở Cài đặt > Linh vật, đưa thẳng cho trungPhang
//   banCua(ma)                 { loai, mau } của người đó, chuyên gia thì kèm đồ nghề theo tên, trống là Zero
//   mauTrung(ma)               mã màu của người đó, cho thứ vẽ bằng canvas hay 3D
//   doiNguoi()                 vừa thêm, xoá hay lấy lại một chuyên gia: đọc lại danh sách rồi tô lại mọi mặt đang hiện
import { h } from "../dom.js";
import { lay, phien } from "../goi.js";
import { diaChiAnh } from "../giao-dien/anh.js";
import { LOAI, MAU, TAM, VO, theoTen } from "./nhan-vat.js";
import { trungPhang } from "./phang.js";

const DAY = ["bien", "hong", "la", "tim", "kem", "cam"], LOAI_CG = Object.keys(LOAI);
const gd = () => window.giaoDien?.dat || {}, trong = (ds, x, khong) => (x in ds ? x : khong);
export const banZero = () => { const mau = trong(MAU, gd().lv_mau, "cam"); return { loai: trong(LOAI, gd().lv_loai, "ga"), mau, deo: gd().lv_deo || "khong", mon: gd().lv_mon || "khong", vo: trong(VO, gd().lv_vo, "tron") }; };
export const aoLinhVat = () => ({ ...banZero(), anh: diaChiAnh("linh_vat") });
const rai = (chu) => [...chu].reduce((t, k) => (t * 31 + k.charCodeAt(0)) >>> 0, 7);

let nao = null, luc = -1e9, dang = null, ds = []; // ds: mọi người theo thứ tự lập, Zero đứng đầu
let ban = new Map();
const banRieng = (ma, loaiCo = new Set(), mauCo = new Set(), daCo = new Set()) => {
  const i = rai(ma), xoay = (ds, co) => { const con = ds.filter((x) => !co.has(x)); return (con.length ? con : ds).toSorted((a, b) => (ds.indexOf(a) + i) % ds.length - (ds.indexOf(b) + i) % ds.length); };
  for (const loai of xoay(LOAI_CG, loaiCo)) for (const mau of xoay(DAY, mauCo)) if (!daCo.has(loai + mau)) return { loai, mau };
  return { loai: LOAI_CG[i % LOAI_CG.length], mau: DAY[i % DAY.length] };
};
// Ai lập trước giữ hình trước. Loài và màu chưa ai có thì lấy trước, hết một vòng mới lặp; không ai trùng cả loài lẫn màu với người khác hay với Zero
function xepBan() {
  const zero = banZero(), daCo = new Set([zero.loai + zero.mau]); let loai = new Set([zero.loai]), mau = new Set([zero.mau]);
  ban = new Map();
  for (const { ma, ten } of ds) if (ma) {
    if (loai.size === LOAI_CG.length) loai = new Set();
    if (mau.size === DAY.length) mau = new Set();
    const x = { ...banRieng(ma, loai, mau, daCo), ...theoTen(ten) }; ban.set(ma, x); loai.add(x.loai); mau.add(x.mau); daCo.add(x.loai + x.mau);
  }
}
export const banCua = (ma, ten) => (ma ? ban.get(ma) || { ...banRieng(ma), ...theoTen(ten || ma) } : banZero());
export const mauTrung = (ma) => MAU[banCua(ma).mau];

const khuya = () => { const g = new Date().getHours(); return g >= 23 || g < 5; };
const tamCua = (ma) => { const t = ds.find((x) => x.ma === ma)?.dang?.[0]?.trang_thai; return TAM.includes(t) ? t : khuya() ? "khuya" : "ranh"; };

function ve(o) {
  const { c, co, tam, caAnh } = o.mat, ma = c?.ma || "", zero = !ma && !c?.ten;
  o.dataset.tam = tam || (zero || ma ? tamCua(ma) : "ranh");
  if (c?.anh && ma) return o.replaceChildren(h("img", { src: `/api/chuyen-gia/${ma}/anh?v=${c.anh}&bo_nao=${encodeURIComponent(phien.boNao)}`, alt: "", width: co, height: co }));
  o.replaceChildren(trungPhang({ ...(zero ? aoLinhVat() : banCua(ma || c.ten, c.ten)), ...(caAnh ? {} : { anh: "" }), tam: o.dataset.tam, co }));
}
// Tâm trạng vừa đổi thì mặt nhún một cái
const veHet = () => document.querySelectorAll(".mat-trung").forEach((o) => { if (!o.mat) return; const cu = o.dataset.tam; ve(o); o.classList.toggle("moi", cu !== o.dataset.tam); });

// r: thứ GET /van-phong trả về
export function nhanNguoi(r) { ds = r; luc = performance.now(); nao = phien.boNao; xepBan(); veHet(); }
export function doiNguoi() {
  luc = performance.now(); nao = phien.boNao;
  return dang ??= lay("/van-phong").then(nhanNguoi, () => {}).finally(() => { dang = null; });
}
addEventListener("tong", () => { xepBan(); veHet(); });

export function matTrung(c, { co = 40, tam = "", caAnh = false } = {}) {
  if (phien.boNao !== nao) { ds = []; ban = new Map(); }
  if (phien.toi && !dang && (phien.boNao !== nao || performance.now() - luc > 15000)) queueMicrotask(doiNguoi); // nghỉ một nhịp cho cả danh sách vẽ xong rồi mới hỏi một lần
  const o = h("span", { class: "mat-trung", "aria-hidden": "true", style: `--mat: ${co}px` });
  o.mat = { c, co, tam, caAnh }; ve(o);
  return o;
}
