// "Đưa tôi tới đó": mở đúng trang rồi làm sáng đúng nút. Tên nút lấy ở zero/trang_zero.py, máy chủ gửi qua /api/mang.
import { bao, h, thuong } from "./dom.js";
import { gop } from "./mang.js";
import { lopYen } from "./nac.js";

export const maNut = (ten) => thuong(ten).replace(/[^a-z0-9]+/g, " ").trim().replace(/ /g, "-"); // cùng luật với ma_nut ở zero/mang/huong_dan.py
const BAM = "button, a, input, select, textarea, summary", gon = (chu) => (chu || "").replace(/\s+/g, " ").trim();
export const tenNut = (e) => gon(e.ariaLabel || e.labels?.[0]?.textContent || e.textContent || e.placeholder);
export const nutDangHien = (goc) => [...new Set([...goc.querySelectorAll(BAM)].filter((e) => e.checkVisibility() && !e.closest(".o-i")).map(tenNut).filter(Boolean))];

// Tên đúng hẳn thì lấy trước, rồi mới tới tên bắt đầu bằng chữ đó (nút kèm số đếm, thẻ kèm lời tả)
function timNut(ten, goc) {
  const cac = [...goc.querySelectorAll(BAM)].filter((e) => !e.closest(".o-i")).map((e) => [e, tenNut(e)]).filter(([, t]) => t.startsWith(ten)).sort((a, b) => a[1].length - b[1].length).map(([e]) => e);
  return cac.find((e) => {
    for (let d = e.closest("details:not([open])"); d && !(e.matches("summary") && e.parentElement === d); d = d.parentElement.closest("details:not([open])")) d.open = true;
    return e.checkVisibility() || e.matches("input") && e.closest("label")?.checkVisibility();
  });
}

function lamSang(e) {
  const o = e.matches("[type=radio], [type=checkbox]") ? e.closest("label") || e : e;
  o.scrollIntoView({ block: "center", inline: "nearest" }); o.classList.add("duoc-chi");
  if (!o.matches("input, textarea")) o.focus({ preventScroll: true }); // ô gõ thì thôi: điện thoại sẽ bật bàn phím che mất trang
  const thoi = () => { o.classList.remove("duoc-chi"); o.removeEventListener("click", thoi); };
  o.addEventListener("click", thoi); setTimeout(thoi, 9000);
}

let lan = 0;
export async function duaToi(trang, nut) {
  const nay = ++lan, t = gop.huongDan.trang[trang], ten = Object.keys(t.nut).find((n) => maNut(n) === nut), hop = [...document.querySelectorAll("dialog[open]")].at(-1);
  const trongHop = hop && ten && timNut(ten, hop);
  if (trongHop) return lamSang(trongHop);
  hop?.close(); await lopYen();
  if (location.hash.split("?")[0] !== "#/" + trang) location.hash = "#/" + trang;
  if (!ten) return;
  for (const het = performance.now() + 6000; performance.now() < het; ) {
    await new Promise((r) => setTimeout(r, 150));
    if (nay !== lan) return;
    const e = timNut(ten, document.querySelector(".than"));
    if (e) return lamSang(e);
  }
  bao(`Trang này đang không có nút ${ten}.`);
}

// Liên kết tới một trang của Zero nằm trong câu trả lời. Có `?chi=` thì thành nút, bấm vào là trang mở và nút đó sáng lên
export function lienTrang(dia, than) {
  const [, trang, nut] = /^#\/([\w/-]+)(?:\?chi=([\w-]+))?$/.exec(dia) || [];
  if (!gop.huongDan.trang[trang]) return null;
  return h("a", { href: "#/" + trang, class: nut ? "nut nut-dua" : null, onclick: nut ? (e) => { e.preventDefault(); e.currentTarget.dispatchEvent(new Event("dua-toi", { bubbles: true })); duaToi(trang, nut); } : null }, than);
}
