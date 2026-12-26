// Lúc chờ: ý Zero đang nghĩ, mỗi lúc một dòng, ý mới thay ý cũ tại chỗ. Máy chủ giữ nhịp cho đọc kịp (dich_nghi.py), ở đây cứ tới là thay. Các ý đã qua nằm trong dòng gập của câu trả lời (tin.js).
import { h } from "./dom.js";

export const itDong = matchMedia("(prefers-reduced-motion: reduce)");
export const RA = "cubic-bezier(0.23, 1, 0.32, 1)", DOI = "cubic-bezier(0.77, 0, 0.175, 1)", TRUOT = "cubic-bezier(0.32, 0.72, 0, 1)"; // cùng số với --ease-out, --ease-in-out, --ease-drawer

// Thay thứ gì trong `o`, mọi thứ nằm dưới nó trượt tới chỗ mới thay vì nhảy. Chỉ đổi transform
export function doiCho(o, lam) {
  if (itDong.matches || !o.isConnected) return lam();
  const sau = [];
  for (let x = o; x && !x.matches(".cuon"); x = x.parentElement) for (let k = x.nextElementSibling; k; k = k.nextElementSibling) sau.push(k);
  const cu = sau.map((k) => k.getBoundingClientRect().top);
  lam();
  sau.forEach((k, i) => { const d = cu[i] - k.getBoundingClientRect().top; if (Math.abs(d) > 1) k.animate([{ transform: `translateY(${d}px)` }, { transform: "none" }], { duration: 240, easing: DOI }); });
}

const LAU = 6; // giây: một ý đứng yên quá chừng này thì cuối dòng đếm giây, để biết Zero vẫn đang nghĩ chỗ đó chứ không treo

// noi(chu): đọc cho người dùng trình đọc màn hình
export function taoDongNghi(noi = () => {}) {
  const el = h("div", { class: "dong-nghi", "aria-hidden": "true", hidden: true });
  let dem = 0, y = "", dangDi = false; // y: ý mới nhất; dangDi: dòng cũ đang mờ đi
  const mo = (e, k, ms) => itDong.matches ? null : e.animate(k, { duration: ms, easing: RA, fill: "forwards" });
  function vao() { dangDi = false; if (!y) return; const p = h("p", { class: "y-nghi" }, y), tu = performance.now(), giay = document.createTextNode(""); el.replaceChildren(p); p.append(giay);
    clearInterval(dem); dem = setInterval(() => { const s = Math.round((performance.now() - tu) / 1000); if (!p.isConnected) return clearInterval(dem); if (s >= LAU) giay.data = ` · ${s}\u00a0giây`; }, 1000); mo(p, [{ opacity: 0, transform: "translateY(2px)" }, { opacity: 1, transform: "none" }], 200); }
  return { el,
    them(moi, tinh = false) { // tinh: dòng đang có sẵn lúc mở lại cuộc, bày ra chứ không diễn
      y = moi; el.hidden = false;
      if (tinh) { vao(); el.firstChild.getAnimations().forEach((a) => a.finish()); return; }
      noi(y);
      if (dangDi) return;
      const di = el.lastChild && mo(el.lastChild, [{ opacity: 1 }, { opacity: 0 }], 120);
      if (di) { dangDi = true; di.finished.then(vao, vao); } else vao();
    },
    het() { y = ""; clearInterval(dem); el.replaceChildren(); el.hidden = true; } };
}
