// Lúc chờ: các ý Zero đang nghĩ trôi lên từng dòng; có chữ trả lời thì gập lại thành một dòng, bấm xem lại được.
import { h, bieu, baoLau } from "./dom.js";

export const itDong = matchMedia("(prefers-reduced-motion: reduce)");
export const RA = "cubic-bezier(0.23, 1, 0.32, 1)", DOI = "cubic-bezier(0.77, 0, 0.175, 1)", TRUOT = "cubic-bezier(0.32, 0.72, 0, 1)"; // cùng số với --ease-out, --ease-in-out, --ease-drawer
const GIU = 3, NHIP = [2600, 1900, 1300, 900]; // số dòng còn thấy; mili giây một dòng ở lại, theo số dòng đang xếp hàng sau nó

// Lòng đỏ thở: Zero đang sống. `chay`: có vòng quay quanh, đang làm một bước thật.
export const longDo = (lop = "") => h("span", { class: "long-do " + lop, "aria-hidden": "true" });

// Thay thứ gì trong `o`, mọi thứ nằm dưới nó trượt tới chỗ mới thay vì nhảy. Chỉ đổi transform
export function doiCho(o, lam) {
  if (itDong.matches || !o.isConnected) return lam();
  const sau = [];
  for (let x = o; x && !x.matches(".cuon"); x = x.parentElement) for (let k = x.nextElementSibling; k; k = k.nextElementSibling) sau.push(k);
  const cu = sau.map((k) => k.getBoundingClientRect().top);
  lam();
  sau.forEach((k, i) => { const d = cu[i] - k.getBoundingClientRect().top; if (Math.abs(d) > 1) k.animate([{ transform: `translateY(${d}px)` }, { transform: "none" }], { duration: 240, easing: DOI }); });
}

export function taoDongNghi() {
  const el = h("div", { class: "dong-nghi", "aria-hidden": "true", hidden: true }), hang = [];
  let hen = 0;
  function dua() {
    const y = hang.shift();
    if (!y) { hen = 0; return; }
    const cu = [...el.children], cho = cu.map((k) => k.getBoundingClientRect().top), p = h("p", { class: "y-nghi" }, y);
    cu.forEach((k) => { k.className = "y-cu"; });
    el.hidden = false; el.append(p);
    if (el.children.length > GIU) el.firstChild.remove();
    if (!itDong.matches) {
      cu.forEach((k, i) => { if (k.isConnected) k.animate([{ transform: `translateY(${cho[i] - k.getBoundingClientRect().top}px)` }, { transform: "none" }], { duration: 360, easing: RA }); });
      p.animate([{ opacity: 0, transform: "translateY(8px)" }, { opacity: 1, transform: "none" }], { duration: 320, delay: cu.length ? 160 : 0, easing: RA, fill: "backwards" });
    }
    hen = setTimeout(dua, NHIP[Math.min(hang.length, NHIP.length - 1)]);
  }
  return { el,
    them(y) { hang.push(y); if (hang.length > 6) hang.shift(); if (!hen) dua(); },
    het() { clearTimeout(hen); hen = 0; hang.length = 0; el.replaceChildren(); el.hidden = true; } };
}

// Dòng gập: "Zero nghĩ 25 giây, 9 ý". Vẽ lại thì giữ nguyên chỗ đang mở
export function taoNghiLai(ten) {
  const chu = h("span"), ds = h("ol"), el = h("details", { class: "nghi-lai", hidden: true }, h("summary", {}, h("span", { class: "long-do nghi-xong", "aria-hidden": "true" }), chu, bieu("mui_ten", 14)), ds);
  return { el, ve(y, ms) {
    el.hidden = !y.length;
    if (!y.length) return;
    chu.textContent = `${ten} nghĩ ${baoLau(ms)}, ${y.length} ý`;
    for (const c of y.slice(ds.children.length)) ds.append(h("li", {}, c));
  } };
}
