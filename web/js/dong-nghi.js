// Lúc chờ: ý Zero đang nghĩ, mỗi lúc một dòng, ý mới thay ý cũ tại chỗ. Các ý đã qua nằm trong dòng gập của câu trả lời (tin.js).
import { h } from "./dom.js";

export const itDong = matchMedia("(prefers-reduced-motion: reduce)");
export const RA = "cubic-bezier(0.23, 1, 0.32, 1)", DOI = "cubic-bezier(0.77, 0, 0.175, 1)", TRUOT = "cubic-bezier(0.32, 0.72, 0, 1)"; // cùng số với --ease-out, --ease-in-out, --ease-drawer
const GON = 90; // một ý dài nhất chừng này chữ, cắt ở dấu câu; bản xem lại giữ đủ

// Thay thứ gì trong `o`, mọi thứ nằm dưới nó trượt tới chỗ mới thay vì nhảy. Chỉ đổi transform
export function doiCho(o, lam) {
  if (itDong.matches || !o.isConnected) return lam();
  const sau = [];
  for (let x = o; x && !x.matches(".cuon"); x = x.parentElement) for (let k = x.nextElementSibling; k; k = k.nextElementSibling) sau.push(k);
  const cu = sau.map((k) => k.getBoundingClientRect().top);
  lam();
  sau.forEach((k, i) => { const d = cu[i] - k.getBoundingClientRect().top; if (Math.abs(d) > 1) k.animate([{ transform: `translateY(${d}px)` }, { transform: "none" }], { duration: 240, easing: DOI }); });
}

const gonY = (y) => { if (y.length <= GON) return y; const k = y.slice(0, GON), i = Math.max(k.lastIndexOf(","), k.lastIndexOf("."), k.lastIndexOf(";"), k.lastIndexOf(":")); return i > GON / 3 ? k.slice(0, i) : k.replace(/\s+\S*$/, "") + "..."; };

// Mỗi lúc một ý, đứng đủ lâu để đọc hết. Ý tới trong lúc đó thì đợi, ý mới hơn đè lên. noi(chu): đọc cho người dùng trình đọc màn hình
export function taoDongNghi(noi = () => {}) {
  const el = h("div", { class: "dong-nghi", "aria-hidden": "true", hidden: true });
  let hen = 0, sau = "";
  const mo = (e, k, ms) => itDong.matches ? null : e.animate(k, { duration: ms, easing: RA, fill: "forwards" });
  function dua() {
    hen = 0;
    if (!sau) return;
    const y = gonY(sau), cu = el.lastChild, p = h("p", { class: "y-nghi" }, y);
    sau = "";
    const vao = () => { el.replaceChildren(p); mo(p, [{ opacity: 0, transform: "translateY(2px)" }, { opacity: 1, transform: "none" }], 200); };
    const di = cu && mo(cu, [{ opacity: 1 }, { opacity: 0 }], 120);
    di ? di.finished.then(() => { if (el.contains(cu)) vao(); }, () => {}) : vao();
    el.hidden = false; noi(y);
    hen = setTimeout(dua, Math.max(2800, y.length * 45));
  }
  return { el,
    them(y) { sau = y; if (!hen) dua(); },
    boCho() { sau = ""; }, // vừa sang việc khác: ý đang đợi là chuyện đã qua
    het() { clearTimeout(hen); hen = 0; sau = ""; el.replaceChildren(); el.hidden = true; } };
}
