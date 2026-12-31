// Dấu ? ở mỗi trang và mỗi hộp khó: chỗ này để làm gì, làm thế nào, một ví dụ, và ô "Hỏi Zero về chỗ này".
// Chữ lấy ở zero/trang_zero.py. Hỏi là một cuộc trò chuyện thường, câu trả lời hiện ngay trong tấm để người ta vừa đọc vừa làm.
import { h, bieu, nutHinh, conTroVao } from "./dom.js";
import { goi, phien } from "./goi.js";
import { theoLuong } from "./luong.js";
import { veVao } from "./markdown.js";
import { gop } from "./mang.js";
import { nutDangHien } from "./dua-toi.js";
import { goiDung } from "./xung-ho.js";
import { moLaiBatDau } from "./bat-dau.js";
import { chuaNoi, noiClaude } from "./noi-claude.js";

const manHep = matchMedia("(max-width: 860px)");
const dam = (chu) => goiDung(chu).split("**").map((x, i) => (i % 2 ? h("strong", {}, x) : x)); // tên nút viết giữa hai dấu sao
const trangDang = () => { const [, a, b] = location.hash.split("?")[0].split("/"); return gop.huongDan.trang[`${a}/${b}`] ? `${a}/${b}` : gop.huongDan.trang[a] ? a : "tro-chuyen"; };
let tam = null; // tấm đang mở. Mỗi lúc một tấm

export function dongTam(veNut) {
  if (!tam) return;
  const { el, nut, dung, nghe } = tam; tam = null;
  dung.abort(); nghe.abort(); el.remove(); nut?.setAttribute("aria-expanded", "false");
  if (veNut && nut?.isConnected) conTroVao(nut);
}

// Có nút thì tấm nở ngay dưới nút. Không có (báo lỗi, Trợ giúp ở thẻ người dùng), hay trang của nút đã đổi, thì nép ở góc dưới
function datCho() {
  const { el, nut } = tam, r = nut?.isConnected && nut.getBoundingClientRect();
  el.classList.toggle("nep", !r);
  const day = !r && el.classList.contains("thu") && [...document.querySelectorAll("[data-o-day], .o-chat .soan")].map((o) => o.getBoundingClientRect()).find((o) => o.height && o.bottom > innerHeight - 60); // thu lại thì đứng ngay trên ô soạn, không che nút Gửi
  el.style.bottom = day ? innerHeight - day.top + 8 + "px" : "";
  el.style.top = r ? r.bottom + 6 + "px" : ""; el.style.left = r ? Math.max(8, Math.min(r.left, innerWidth - el.offsetWidth - 8)) + "px" : ""; el.style.maxHeight = r ? `${Math.max(240, innerHeight - r.bottom - 18)}px` : "";
}

export function moTam({ nut = null, trang = trangDang(), hop = "", loi = "" } = {}) {
  dongTam();
  const t = hop ? gop.huongDan.hop[hop] : gop.huongDan.trang[trang], cha = nut?.closest("dialog") || [...document.querySelectorAll("dialog[open]")].at(-1) || document.body;
  const moLai = !nut && !loi && h("button", { type: "button", class: "nut-chu oi-mo", onclick: () => { dongTam(); moLaiBatDau(); } }, bieu("quy_trinh", 14), "Mở lại danh sách Bắt đầu"); // chỉ ở Trợ giúp của thẻ người dùng
  const than = h("div", { class: "oi-than" }, !loi && [h("p", {}, dam(t.ta)), h("ol", {}, t.cach.map((c) => h("li", {}, dam(c)))), h("p", { class: "nho" }, "Ví dụ: ", goiDung(t.vi_du)), moLai]);
  const o = h("input", { type: "text", maxlength: "500", autocomplete: "off", enterkeyhint: "send", placeholder: "Hỏi Zero về chỗ này", "aria-label": "Hỏi Zero về chỗ này" }), nutGui = nutHinh("len", "Gửi câu hỏi", null, { type: "submit" });
  const mau = h("form", { class: "oi-hoi", onsubmit: (e) => { e.preventDefault(); const chu = o.value.trim(); if (!chu) return o.focus(); o.value = ""; hoi(chu); } }, o, nutGui);
  const thu = h("button", { type: "button", class: "oi-ten", "aria-expanded": "true", onclick: () => datThu(!el.classList.contains("thu")) }, h("h3", {}, loi ? "Zero chỉ cách sửa" : t.ten), bieu("mui_ten", 16));
  const el = h("section", { class: "o-i", popover: "manual", role: "dialog", "aria-label": loi ? "Zero chỉ cách sửa" : "Hướng dẫn: " + t.ten, tabindex: "-1" }, h("div", { class: "oi-dau" }, thu, nutHinh("dong", "Đóng hướng dẫn", () => dongTam(true))), than, phien.toi?.claude?.san_sang && mau);
  const nay = tam = { el, nut, dung: new AbortController(), nghe: new AbortController(), cuoc: null };
  const datThu = (co) => { el.classList.toggle("thu", co); thu.setAttribute("aria-expanded", String(!co)); datCho(); };

  async function hoi(chu) {
    const dap = h("div", { class: "van-ban" }), pha = h("p", { class: "nho", role: "status" }, h("span", { class: "xoay" }), "Zero đang xem"), khoi = h("div", { class: "oi-dap" }, h("p", { class: "oi-cau" }, chu), dap, pha);
    if (!nay.cuoc) { than.replaceChildren(); if (!loi) thu.firstChild.textContent = "Zero chỉ cách làm"; }
    than.append(khoi); khoi.scrollIntoView({ block: "nearest" }); nutGui.disabled = true;
    const hong = (loi_, cach) => chuaNoi(loi_) ? pha.replaceWith(noiClaude({ xong: () => { khoi.remove(); hoi(chu); } })) : pha.replaceChildren(bieu("canh_bao", 16), [loi_, cach].filter(Boolean).join(" ")); // không mời hỏi Zero nữa: chính Zero vừa không trả lời được
    let ra = "";
    const ve = () => { pha.hidden = !!ra.trim(); veVao(dap, ra); };
    try {
      const cho_hoi = { trang, hop, loi, tiep: !!nay.cuoc, thay: nutDangHien(el.closest("dialog") || document.querySelector(".trang")).filter((x) => x.length <= 60).slice(0, 40) };
      nay.cuoc ??= String((await goi("POST", "/hoi-thoai")).ma);
      const r = await goi("POST", `/hoi-thoai/${encodeURIComponent(nay.cuoc)}/tin`, { chu, tep: [], trang: { cho_hoi, muc: "nhanh" } }), im = () => {};
      const t_ = await theoLuong(nay.cuoc, { tin: r.tin_zero, nghi: im, ghi: im, mang: im, buoc: im, the: im, mat: im, chu: (x) => { ra += x; ve(); }, chuMoi: () => { ra = ""; ve(); }, chuSua: (x) => { ra = x; ve(); }, nap: (x) => { ra = x.chu; ve(); }, xong: (x) => { ra = x.chu; ve(); } }, nay.dung.signal);
      if (t_ && t_.trang_thai !== "xong") { pha.hidden = false; hong(t_.loi || "Câu này chưa trả lời xong.", t_.cach_sua); }
      if (t_) goi("PATCH", "/cuoc/" + encodeURIComponent(nay.cuoc), { da_doc: true }).catch(() => {}); // vừa đọc ngay ở đây rồi
      than.querySelector(".oi-mo")?.remove();
      than.append(h("a", { class: "nut-chu oi-mo", href: "#/tro-chuyen/" + encodeURIComponent(nay.cuoc), onclick: () => dongTam() }, bieu("chat", 14), "Mở thành cuộc trò chuyện"));
    } catch (e) { hong(e.loi || String(e), e.cach_sua); }
    nutGui.disabled = false;
  }

  cha.append(el); el.showPopover(); datCho(); nut?.setAttribute("aria-expanded", "true"); conTroVao(el);
  const nghe = { signal: nay.nghe.signal };
  document.addEventListener("pointerdown", (e) => { if (!nay.cuoc && !el.contains(e.target) && !nut?.contains(e.target)) dongTam(); }, { ...nghe, capture: true }); // đã hỏi rồi thì tấm ở lại, để vừa đọc vừa làm theo
  document.addEventListener("keydown", (e) => { if (e.key === "Escape" && !e.isComposing && !e.defaultPrevented) { e.preventDefault(); dongTam(true); } }, { ...nghe, capture: true });
  let duaDi = false; // chính Zero vừa đưa người ta sang trang này để làm theo thì tấm ở nguyên. Tự sang trang khác làm việc khác thì tấm thu còn một dòng
  addEventListener("hashchange", () => { if (!nay.cuoc) return dongTam(); const dua = duaDi; duaDi = false; setTimeout(() => { if (tam !== nay) return; if (dua) datCho(); else datThu(true); }, 50); }, nghe);
  addEventListener("resize", datCho, nghe);
  cha.addEventListener("close", () => dongTam(), nghe);
  el.addEventListener("dua-toi", () => { duaDi = true; if (manHep.matches) datThu(true); if (cha !== document.body) { document.body.append(el); el.showPopover(); } nay.nut = null; datCho(); }); // hộp sắp đóng thì tấm ra ngoài đứng; điện thoại thì thu lại còn một dòng, chừa chỗ cho nút vừa sáng
  if (loi) hoi(`Trang báo: "${loi}" Sửa thế nào?`);
}

export const nutHoi = (trang, hop) => {
  const nut = nutHinh("hoi", hop ? "Chỗ này để làm gì" : "Trang này để làm gì", () => (tam?.nut === nut ? dongTam(true) : moTam({ nut, trang, hop })), { class: "nut-i", "aria-expanded": "false", "aria-haspopup": "dialog" });
  return nut;
};
// Dấu ? của một hộp, đứng cạnh tên hộp
export const hoiHop = (d, ma) => { d.querySelector(".hop-dau h2").after(nutHoi(undefined, ma)); return d; };

addEventListener("hoi-zero", (e) => moTam({ loi: e.detail }));
