// Mặt trứng của một người ở cỡ nào cũng vẽ được: một chuyên gia, hay Zero. Cùng một người thì mọi nơi cùng một màu, cùng nét mặt.
//   matTrung(c, { co, tam, caAnh })   c: { ma, ten, anh }, bỏ trống hoặc ma "" là Zero. co: chiều cao, 22 trong dòng chữ, 32 trong danh sách, 48 ở thẻ, 72 ở hồ sơ.
//                              tam: một tên trong TAM (phang.js); bỏ trống thì theo việc người đó đang làm. Trả về một phần tử, nằm ngoài trình đọc màn hình: tên đứng cạnh đã nói
//                              caAnh: Zero mang cả ảnh khuôn mặt đã chọn ở Cài đặt, như linh vật. Ảnh thì không đổi nét mặt được, nên mặt nào báo tâm trạng hay hiện trước lúc đăng nhập thì để trống
//   aoLinhVat()                dáng, kiểu, màu, ảnh đã chọn ở Cài đặt > Linh vật, đưa thẳng cho trungPhang
//   mauTrung(ma)               mã màu lòng đỏ của người đó, cho thứ vẽ bằng canvas hay 3D
//   doiNguoi()                 vừa thêm, xoá hay lấy lại một chuyên gia: đọc lại danh sách rồi tô lại mọi mặt đang hiện
import { h } from "../dom.js";
import { lay, phien } from "../goi.js";
import { diaChiAnh } from "../giao-dien/anh.js";
import { MAU_LONG, TAM, trungPhang } from "./phang.js";

const DAY = ["bien", "hong", "la", "nang", "muc", "cam"].map((m) => MAU_LONG[m]).concat("#A48BC4", "#5FB0A5", "#A9B85C"), XAM = MAU_LONG.muc; // xám trông như đang tắt nên chỉ tới lượt khi các màu kia đã hết. Nó giữ chỗ cũ trong dãy để không ai đang có màu bị đổi màu
const gd = () => window.giaoDien?.dat || {};
const mauZero = () => MAU_LONG[gd().lv_mau && gd().lv_mau !== "theo" ? gd().lv_mau : gd().mau || "cam"];
export const aoLinhVat = () => ({ dang: gd().lv_dang || "trung", da: gd().lv_da || "long_do", long: mauZero(), anh: diaChiAnh("linh_vat") });
const rai = (chu) => [...chu].reduce((t, k) => (t * 31 + k.charCodeAt(0)) >>> 0, 7);

let nao = null, luc = -1e9, dang = null, ds = []; // ds: mọi người theo thứ tự lập, Zero đứng đầu
let mau = new Map();
// Ai lập trước giữ màu trước; màu đã có người thì lấy màu còn trống kế tiếp, hết màu mới lặp
function xepMau() {
  const co = DAY.filter((m) => m !== mauZero()), daCo = new Set();
  mau = new Map();
  for (const { ma } of ds) {
    if (!ma) continue;
    if (daCo.size === co.length) daCo.clear();
    let i = rai(ma) % co.length;
    while (daCo.has(co[i]) || co[i] === XAM && daCo.size < co.length - 1) i = (i + 1) % co.length;
    daCo.add(co[i]); mau.set(ma, co[i]);
  }
}
export function mauTrung(ma) {
  if (!ma) return mauZero();
  const co = DAY.filter((m) => m !== mauZero());
  const i = rai(ma) % co.length;
  return mau.get(ma) || co[co[i] === XAM ? (i + 1) % co.length : i];
}

const khuya = () => { const g = new Date().getHours(); return g >= 23 || g < 5; };
const tamCua = (ma) => { const t = ds.find((x) => x.ma === ma)?.dang?.[0]?.trang_thai; return TAM[t] ? t : khuya() ? "khuya" : "ranh"; };

function ve(o) {
  const { c, co, tam, caAnh } = o.mat, ma = c?.ma || "", zero = !ma && !c?.ten;
  o.dataset.tam = tam || (zero || ma ? tamCua(ma) : "ranh");
  if (c?.anh && ma) return o.replaceChildren(h("img", { src: `/api/chuyen-gia/${ma}/anh?v=${c.anh}&bo_nao=${encodeURIComponent(phien.boNao)}`, alt: "", width: co, height: co }));
  o.replaceChildren(trungPhang({ ...(zero ? aoLinhVat() : { long: mauTrung(ma || c.ten) }), ...(caAnh ? {} : { anh: "" }), tam: o.dataset.tam, co }));
}
// Tâm trạng vừa đổi thì mặt nhún một cái
const veHet = () => document.querySelectorAll(".mat-trung").forEach((o) => { if (!o.mat) return; const cu = o.dataset.tam; ve(o); o.classList.toggle("moi", cu !== o.dataset.tam); });

// r: thứ GET /van-phong trả về
export function nhanNguoi(r) { ds = r; luc = performance.now(); nao = phien.boNao; xepMau(); veHet(); }
export function doiNguoi() {
  luc = performance.now(); nao = phien.boNao;
  return dang ??= lay("/van-phong").then(nhanNguoi, () => {}).finally(() => { dang = null; });
}
addEventListener("tong", () => { xepMau(); veHet(); });

export function matTrung(c, { co = 40, tam = "", caAnh = false } = {}) {
  if (phien.boNao !== nao) { ds = []; mau = new Map(); }
  if (phien.toi && !dang && (phien.boNao !== nao || performance.now() - luc > 15000)) queueMicrotask(doiNguoi); // nghỉ một nhịp cho cả danh sách vẽ xong rồi mới hỏi một lần
  const o = h("span", { class: "mat-trung", "aria-hidden": "true", style: `--mat: ${co}px` });
  o.mat = { c, co, tam, caAnh }; ve(o);
  return o;
}
