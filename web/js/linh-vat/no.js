// Lần đầu mở Zero: quả trứng của logo rung, nứt theo chữ Z rồi nở ra bạn của riêng người đó. Chưa ưng thì nở bạn khác, sau này đổi bằng một câu nói hay ở Cài đặt.
import { h, nut } from "../dom.js";
import { anh } from "../xung-ho.js";
import { DO, LOAI, MAU, MON, NGHE, VO, batTat, conGiap } from "./nhan-vat.js";
import { trungPhang } from "./phang.js";

const mot = (o) => { const k = Object.keys(o); return k[Math.floor(Math.random() * k.length)]; };
const itDong = () => matchMedia("(prefers-reduced-motion: reduce)").matches;
const it = (o, khong, ti) => (Math.random() < ti ? khong : mot(o));
export const banNgauNhien = (cu = {}) => { let b; do b = { lv_loai: mot(LOAI), lv_mau: mot(MAU), lv_deo: Math.random() < 0.3 ? batTat("lv_deo", mot(DO), mot(DO)) : it(DO, "khong", 0.4), lv_mon: it(MON, "khong", 0.4), lv_vo: it(VO, "tron", 0.4) }; while (b.lv_loai === cu.lv_loai); return b; };
export const banDangCo = () => Object.fromEntries(["lv_loai", "lv_mau", "lv_deo", "lv_mon", "lv_vo"].map((k) => [k, window.giaoDien.dat[k] || ""]));
export const banCua1 = (b) => ({ loai: b.lv_loai, mau: b.lv_mau, deo: b.lv_deo, mon: b.lv_mon, vo: b.lv_vo });
const hinh = (b, tam, co) => trungPhang({ ...banCua1(b), tam, co });
// Hai ô để bạn nở ra giống chủ: tuổi cho con giáp, nghề cho đồ đeo và món. doi(mục, câu nói)
export function giongToi(doi) {
  const nam = h("input", { type: "number", inputmode: "numeric", min: "1920", max: String(new Date().getFullYear()), placeholder: "Ví dụ 1988", "aria-label": "Năm sinh", value: localStorage.getItem("zero.nam_sinh") || "", oninput() { const n = +this.value; if (n >= 1920 && n <= new Date().getFullYear()) { const [loai, ten] = conGiap(n); localStorage.setItem("zero.nam_sinh", n); doi({ lv_loai: loai }, `Tuổi ${ten}, là ${LOAI[loai].toLowerCase()}. Sinh trước Tết thì gõ năm liền trước.`); } } });
  const nghe = h("select", { "aria-label": "Công việc", onchange() { const n = NGHE[this.value]; if (n) doi({ lv_deo: n[1], lv_mon: n[2], nghe: this.value }, "Đã mang đồ nghề. Câu mẫu và cách giúp cũng theo nghề này."); else doi({ nghe: "" }, ""); } }, h("option", { value: "" }, "Chọn công việc"), Object.entries(NGHE).map(([k, n]) => h("option", { value: k, selected: window.giaoDien?.dat.nghe === k }, n[0])));
  return h("div", { class: "giong-toi" }, h("label", {}, h("span", { class: "nho" }, "Năm sinh"), nam), h("label", {}, h("span", { class: "nho" }, "Công việc"), nghe));
}

export function no(o, b, co = 150) {
  const ban = h("div", { class: "no-ban" }, hinh(b, "xong", co)), nua = ["tren", "duoi"].map((n) => h("img", { class: "no-vo no-" + n, src: "/web/bieu-tuong.svg", alt: "" }));
  o.replaceChildren(ban, ...(itDong() ? [] : nua));
  setTimeout(() => ban.isConnected && ban.replaceChildren(hinh(b, "ranh", co)), itDong() ? 0 : 3200);
}

// Khối mời ở màn chào của người mới. Trống là người này đã có bạn rồi
export function theNo(ten) {
  const gd = window.giaoDien;
  if (gd.dat.lv_loai) return null;
  let b = banNgauNhien();
  const o = h("div", { class: "no-o", "aria-hidden": "true" }), cau = h("p", { class: "no-ten", role: "status" });
  const cac = [], ke = h("p", { class: "nho" }), veKe = () => { ke.textContent = `Muốn giống ${anh()} hơn thì cho biết tuổi và nghề. Đổi lúc nào cũng được, chỉ cần nói: “cho Zero thành mèo đội nón lá”.`; }; // cac: các bạn đã nở, để lùi từng bước
  const lam = (chu) => { gd.doi(b); no(o, b); cau.textContent = chu || `${ten} vừa nở ra ${LOAI[b.lv_loai].toLowerCase()}. Đây là Zero của riêng ${anh()}.`; };
  const nutLui = h("button", { type: "button", class: "nut nut-chu", hidden: true, onclick: () => { b = cac.pop(); lam("Đã lấy lại bạn cũ."); nutLui.hidden = !cac.length; } }, "Lấy lại bạn cũ");
  lam(); veKe(); addEventListener("doi-goi", () => { if (o.isConnected) { veKe(); lam(); } });
  return h("section", { class: "the-no", "aria-label": "Zero vừa nở" }, o, h("div", { class: "khoi" }, cau, ke,
    giongToi((moi, chu) => { b = { ...b, ...moi }; lam(chu); }), h("div", { class: "hang" }, nut("Nở bạn khác", () => { cac.push(b); b = banNgauNhien(b); lam(); nutLui.hidden = false; }, { bt: "thu_lai" }), nutLui)));
}
