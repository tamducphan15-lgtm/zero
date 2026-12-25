// Kéo đổi bề rộng hai cột: thanh bên, ngăn xem tệp. Bấm đúp hay phím Home là về như cũ. Mỗi máy nhớ riêng.
import { h } from "../dom.js";

const g = window.giaoDien;
// chieu: kéo sang phải thì cột rộng ra (1) hay hẹp lại (-1)
const COT = { ben: { cot: ".ben", ten: "Bề rộng thanh bên", it: 240, nhieu: () => 360, chieu: 1 },
  xem: { cot: ".ngan-xem", ten: "Bề rộng ngăn xem tệp", it: 300, nhieu: () => innerWidth * 0.6, chieu: -1 } };

function thanh(ma) {
  const c = COT[ma], cot = () => document.querySelector(c.cot);
  const dat = (rong) => {
    rong ? (g.cot[ma] = Math.round(Math.min(c.nhieu(), Math.max(c.it, rong)))) : delete g.cot[ma];
    g.veCot(); el.setAttribute("aria-valuenow", g.cot[ma] || Math.round(cot().offsetWidth));
  };
  const luu = () => { localStorage.setItem("zero.cot", JSON.stringify(g.cot)); dispatchEvent(new Event("resize")); };
  const el = h("div", { class: "keo-cot k-" + ma, role: "separator", tabindex: "0", "aria-orientation": "vertical", "aria-label": c.ten, "aria-valuemin": c.it, "aria-valuemax": Math.round(c.nhieu()), "aria-valuenow": Math.round(cot()?.offsetWidth || c.it), title: "Kéo để đổi bề rộng, bấm đúp để về như cũ" });
  let dau = null;
  el.addEventListener("pointerdown", (e) => { if (e.button) return; e.preventDefault(); el.setPointerCapture(e.pointerId); dau = { x: e.clientX, rong: cot().offsetWidth }; document.documentElement.classList.add("dang-keo-cot"); });
  el.addEventListener("pointermove", (e) => { if (dau) dat(dau.rong + (e.clientX - dau.x) * c.chieu); });
  const thoi = () => { if (!dau) return; dau = null; document.documentElement.classList.remove("dang-keo-cot"); luu(); };
  el.addEventListener("pointerup", thoi); el.addEventListener("pointercancel", thoi);
  el.addEventListener("dblclick", () => { dat(0); luu(); });
  el.addEventListener("keydown", (e) => {
    const di = { ArrowLeft: -16, ArrowRight: 16 }[e.key];
    if (di) { e.preventDefault(); dat(cot().offsetWidth + di * c.chieu); luu(); } else if (e.key === "Home") { e.preventDefault(); dat(0); luu(); }
  });
  return el;
}

// Gắn vào khung vừa dựng. Ngăn xem tệp nằm trong trang Trò chuyện nên gắn khi thấy nó
export function ganCot() {
  if (!document.querySelector(".k-ben")) document.querySelector(COT.ben.cot)?.after(thanh("ben"));
  const xem = document.querySelector(".ngan-xem");
  if (xem && !xem.previousElementSibling?.classList.contains("keo-cot")) xem.before(thanh("xem"));
}
export const doiCot = () => Object.keys(g.cot).length > 0;
export const boCot = () => { g.cot = {}; g.veCot(); localStorage.removeItem("zero.cot"); dispatchEvent(new Event("resize")); };
