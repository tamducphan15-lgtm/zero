// Dựng phần tử, biểu tượng, thông báo và hộp hỏi. Chữ luôn đi qua textContent, không chỗ nào ghép HTML.
import { phien } from "./goi.js";
import { lopMo, lopDong } from "./nac.js"; // đứng trước mọi tệp nghe đổi địa chỉ
import { matTrung } from "./linh-vat/mat.js"; // tệp đó cũng gọi h() ở đây, chỉ lúc vẽ nên nạp vòng không sao
import { chuaNoi, noiClaude, hopNoiClaude } from "./noi-claude.js"; // cũng vậy

export function h(the, thuoc, ...con) {
  const el = document.createElement(the);
  for (const [k, v] of Object.entries(thuoc || {})) {
    if (v == null || v === false) continue;
    if (k.startsWith("on")) el.addEventListener(k.slice(2), v);
    else if (k === "class") el.className = v;
    else if (k === "value" || (v === true && k in el)) el[k] = v;
    else el.setAttribute(k, v === true ? "" : v);
  }
  el.append(...con.flat(3).filter((c) => c != null && c !== false));
  return el;
}

// Đặt các con của một khung. Đang đúng rồi thì không đụng: gỡ ra gắn lại giữa lúc nhấn và lúc nhả chuột là trình duyệt bỏ mất cú bấm đó
export function datCon(o, con) {
  const giu = new Set(con);
  for (const x of [...o.children]) if (!giu.has(x)) x.remove();
  con.forEach((x, i) => { if (o.children[i] !== x) o.insertBefore(x, o.children[i] || null); }); // nút nào ở lại thì không bị tháo ra: tháo rồi gắn lại đúng lúc đang nhấn chuột là mất cú bấm
}

// Nét vẽ của bộ Lucide (giấy phép ISC), khung 24.
export const NET = {
  cua_hang: "M3 9l1.5-5h15L21 9M3 9v11a1 1 0 0 0 1 1h16a1 1 0 0 0 1-1V9M3 9a3 3 0 0 0 6 0 3 3 0 0 0 6 0 3 3 0 0 0 6 0M9 21v-6h6v6",
  gui: "m22 2-7 20-4-9-9-4 20-7ZM22 2 11 13",
  nha: "M3 11l9-8 9 8M5 10v10a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1V10M10 21v-6h4v6",
  ba_cham: "M11 5a1 1 0 1 0 2 0a1 1 0 1 0-2 0M11 12a1 1 0 1 0 2 0a1 1 0 1 0-2 0M11 19a1 1 0 1 0 2 0a1 1 0 1 0-2 0",
  luoi: "M4 3h5a1 1 0 0 1 1 1v5a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1ZM15 3h5a1 1 0 0 1 1 1v5a1 1 0 0 1-1 1h-5a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1ZM15 14h5a1 1 0 0 1 1 1v5a1 1 0 0 1-1 1h-5a1 1 0 0 1-1-1v-5a1 1 0 0 1 1-1ZM4 14h5a1 1 0 0 1 1 1v5a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1v-5a1 1 0 0 1 1-1Z",
  mui_len: "m18 15-6-6-6 6",
  lam_viec: "M16 20V4a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v16M4 6h16a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2Z",
  nang_luc: "M4 14a1 1 0 0 1-.78-1.63l9.9-10.2a.5.5 0 0 1 .86.46l-1.92 6.02A1 1 0 0 0 13 10h7a1 1 0 0 1 .78 1.63l-9.9 10.2a.5.5 0 0 1-.86-.46l1.92-6.02A1 1 0 0 0 11 14z",
  he_thong: "M4 2h16a2 2 0 0 1 2 2v4a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2ZM4 14h16a2 2 0 0 1 2 2v4a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2v-4a2 2 0 0 1 2-2ZM6 6h.01M6 18h.01",
  tai_khoan: "M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2M16 7a4 4 0 1 1-8 0 4 4 0 0 1 8 0Z",
  email: "M4 4h16a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2ZM22 7l-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7",
  tai_ve: "M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4M7 10l5 5 5-5M12 15V3",
  cam: "M12 17v5M9 10.76a2 2 0 0 1-1.11 1.79l-1.78.9A2 2 0 0 0 5 15.24V16a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1v-.76a2 2 0 0 0-1.11-1.79l-1.78-.9A2 2 0 0 1 15 10.76V7a1 1 0 0 1 1-1 2 2 0 0 0 0-4H8a2 2 0 0 0 0 4 1 1 0 0 1 1 1Z",
  cham: "M16 12a4 4 0 1 1-8 0 4 4 0 0 1 8 0Z",
  cat: "M4 3h16a1 1 0 0 1 1 1v3a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1ZM5 8v11a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8M10 12h4",
  trich_doan: "M17 6H3M21 12H8M21 18H8M3 12v6",
  tua: "M3 7v6h6M21 17a9 9 0 0 0-15-6.7L3 13",
  muc_luc: "M8 6h13M8 12h13M8 18h13M3 6h.01M3 12h.01M3 18h.01",
  mat_cuoi: "M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0ZM8 14s1.5 2 4 2 4-2 4-2M9 9h.01M15 9h.01",
  dich: "M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0ZM18 12a6 6 0 1 1-12 0 6 6 0 0 1 12 0ZM14 12a2 2 0 1 1-4 0 2 2 0 0 1 4 0Z",
  tim: "M19 11a8 8 0 1 1-16 0 8 8 0 0 1 16 0ZM21 21l-4.3-4.3",
  chat: "M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z",
  ung_dung: "M12 22v-5M9 8V2M15 8V2M18 8v5a4 4 0 0 1-4 4h-4a4 4 0 0 1-4-4V8Z",
  bai_hoc: "M15 14c.2-1 .7-1.7 1.5-2.5 1-.9 1.5-2.2 1.5-3.5A6 6 0 0 0 6 8c0 1 .2 2.2 1.5 3.5.7.7 1.3 1.5 1.5 2.5M9 18h6M10 22h4",
  tri_nho: "m19 21-7-4-7 4V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2Z",
  bo_nao: "M21 5c0 1.7-4 3-9 3S3 6.7 3 5s4-3 9-3 9 1.3 9 3ZM3 5v14c0 1.7 4 3 9 3s9-1.3 9-3V5M3 12c0 1.7 4 3 9 3s9-1.3 9-3",
  nhap_vao: "M12 15V3M7 10l5 5 5-5M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4",
  thu_muc: "M20 20a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2h-7.9a2 2 0 0 1-1.7-.9L9.6 3.9A2 2 0 0 0 7.9 3H4a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2Z",
  cai_dat: "M4 21v-7M4 10V3M12 21v-9M12 8V3M20 21v-5M20 12V3M2 14h4M10 8h4M18 16h4",
  chuong: "M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9M10.3 21a1.94 1.94 0 0 0 3.4 0",
  viec: "M8 2v4M16 2v4M3 10h18M5 4h14a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2ZM9 16l2 2 4-4",
  them: "M5 12h14M12 5v14",
  dong: "M18 6 6 18M6 6l12 12",
  xong: "M20 6 9 17l-5-5",
  chep: "M10 8h10a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H10a2 2 0 0 1-2-2V10a2 2 0 0 1 2-2ZM4 16a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2",
  sua: "M17 3a2.85 2.83 0 1 1 4 4L7.5 20.5 2 22l1.5-5.5ZM15 5l4 4",
  xoa: "M3 6h18M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6M8 6V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2M10 11v6M14 11v6",
  ghim: "m21.44 11.05-9.19 9.19a6 6 0 0 1-8.49-8.49l8.57-8.57A4 4 0 1 1 18 8.84l-8.59 8.57a2 2 0 0 1-2.83-2.83l8.49-8.48",
  len: "m5 12 7-7 7 7M12 19V5",
  xuong: "M12 5v14M19 12l-7 7-7-7",
  dung: "M8 6h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2Z",
  thu_lai: "M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8M3 3v5h5",
  mui_ten: "m9 18 6-6-6-6",
  thuc_don: "M4 12h16M4 6h16M4 18h16",
  thu_cot: "M5 3h14a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2ZM9 3v18",
  sang: "M16 12a4 4 0 1 1-8 0 4 4 0 0 1 8 0ZM12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M6.3 17.7l-1.4 1.4M19.1 4.9l-1.4 1.4",
  toi: "M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z",
  tep: "M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7ZM14 2v4a2 2 0 0 0 2 2h4",
  khoa: "M7 11V7a5 5 0 0 1 10 0v4M5 11h14a2 2 0 0 1 2 2v7a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-7a2 2 0 0 1 2-2Z",
  canh_bao: "m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3ZM12 9v4M12 17h.01",
  do_luong: "M3 3v16a2 2 0 0 0 2 2h16M8 17v-4M13 17V7M18 17v-7",
  ghi_chu_tep: "M12 7v14M3 18a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1h5a4 4 0 0 1 4 4 4 4 0 0 1 4-4h5a1 1 0 0 1 1 1v13a1 1 0 0 1-1 1h-6a3 3 0 0 0-3 3 3 3 0 0 0-3-3z",
  do_thi: "M15 5a3 3 0 1 1-6 0 3 3 0 0 1 6 0ZM9 19a3 3 0 1 1-6 0 3 3 0 0 1 6 0ZM21 19a3 3 0 1 1-6 0 3 3 0 0 1 6 0ZM10.6 7.7l-3.2 8.6M13.4 7.7l3.2 8.6M9 19h6",
  chay: "M6 3v18l15-9Z",
  quy_trinh: "m3 17 2 2 4-4M3 7l2 2 4-4M13 6h8M13 12h8M13 18h8",
  hoi: "M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0ZM9.1 9a3 3 0 0 1 5.8 1c0 2-3 3-3 3M12 17h.01",
  mic: "M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3ZM19 10v2a7 7 0 0 1-14 0v-2M12 19v3",
  mic_tat: "m2 2 20 20M18.89 13.23A7.12 7.12 0 0 0 19 12v-2M5 10v2a7 7 0 0 0 12 5M15 9.34V5a3 3 0 0 0-5.68-1.33M9 9v3a3 3 0 0 0 5.12 2.12M12 19v3",
  goi: "M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92Z",
  loa: "M11 5 6 9H2v6h4l5 4V5ZM15.54 8.46a5 5 0 0 1 0 7.07M19.07 4.93a10 10 0 0 1 0 14.14",
  ra: "M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4M16 17l5-5-5-5M21 12H9",
};

export function bieu(ten, co = 18) {
  const NS = "http://www.w3.org/2000/svg", s = document.createElementNS(NS, "svg"), p = document.createElementNS(NS, "path");
  for (const [k, v] of Object.entries({ viewBox: "0 0 24 24", width: co, height: co, fill: "none", stroke: "currentColor",
    "stroke-width": 2, "stroke-linecap": "round", "stroke-linejoin": "round", "aria-hidden": "true" })) s.setAttribute(k, v);
  p.setAttribute("d", NET[ten]);
  s.append(p);
  return s;
}

export const nut = (chu, viec, { bt, kieu = "", ...them } = {}) =>
  h("button", { type: "button", class: "nut " + kieu, onclick: viec, ...them }, bt && bieu(bt), chu);

export const nutHinh = (ten, nhan, viec, them = {}) =>
  h("button", { type: "button", "aria-label": nhan, title: nhan, onclick: viec, ...them, class: "nut-hinh " + (them.class || "") }, bieu(ten));

export function congTac(bat, nhan, doi) {
  const o = h("input", { type: "checkbox", role: "switch", class: "cong-tac", "aria-label": nhan, checked: bat });
  let dang = false; // không tắt ô trong lúc đợi máy chủ: ô đang được chọn bằng phím mà tắt đi là con trỏ rơi về đầu trang
  o.addEventListener("click", (e) => { if (dang) e.preventDefault(); });
  o.addEventListener("change", async () => {
    dang = true;
    try { await doi(o.checked); } catch (e) { o.checked = !o.checked; baoLoi(e); }
    dang = false;
  });
  return o;
}

export function oMatKhau(thuoc) {
  const o = h("input", { type: "password", required: true, ...thuoc });
  const mat = h("button", { type: "button", class: "nut-mat", "aria-pressed": "false", onclick: () => {
    const hien = o.type === "password";
    o.type = hien ? "text" : "password";
    mat.textContent = hien ? "Ẩn" : "Hiện";
    mat.setAttribute("aria-pressed", String(hien));
  } }, "Hiện");
  return h("div", { class: "o-mat-khau" }, o, mat);
}

let soO = 0;
// Ô tên và ô tên đăng nhập đi đôi: gõ tên thì tên đăng nhập tự điền theo, bỏ dấu viết liền, tới khi người ta tự sửa ô đó
export function haiOTen(nhan, ghi, ghiDangNhap) {
  const o = (t) => h("input", { type: "text", required: true, maxlength: "60", ...t }), ten = o({ name: "ten", autocomplete: "off" });
  const vao = o({ name: "dang_nhap", autocomplete: "username", autocapitalize: "none", spellcheck: "false", pattern: "[A-Za-z0-9._\\-]+", title: "Viết liền, không dấu" });
  let tuSua = false;
  vao.addEventListener("input", () => { tuSua = !!vao.value; });
  ten.addEventListener("input", () => { if (!tuSua) vao.value = thuong(ten.value).replace(/[^a-z0-9]+/g, ""); });
  return [oNhap(nhan, ten, ghi), oNhap("Tên đăng nhập", vao, ghiDangNhap)];
}

export function oNhap(nhan, o, ghi) {
  const that = o.matches("input,textarea,select") ? o : o.querySelector("input,textarea,select");
  that.id = "o" + ++soO;
  if (ghi) that.setAttribute("aria-describedby", that.id + "g");
  return h("div", { class: "o" }, h("label", { for: that.id }, nhan), o, ghi && h("p", { class: "nho", id: that.id + "g" }, ghi));
}

// Esc đóng một biểu mẫu mở ngay trong trang, như Esc đóng hộp thoại. Bộ gõ đang ghép chữ thì phím đó là của bộ gõ
export const escDong = (el, dong) => el.addEventListener("keydown", (e) => { if (e.key === "Escape" && !e.isComposing) { e.preventDefault(); e.stopPropagation(); dong(); } });

// Báo lỗi nào cũng hỏi Zero được. Mất nối, hay Claude chưa nối nên Zero chưa có gì để nghĩ, thì hỏi cũng không ai trả lời nên thôi mời
const nutHoiZero = (e, roi) => !e.mat && !chuaNoi(e.loi) && phien.toi?.claude?.san_sang && !phien.chung && h("button", { type: "button", class: "nut-chu nut-hoi-zero", onclick: () => { roi?.(); dispatchEvent(new CustomEvent("hoi-zero", { detail: [e.loi || String(e), e.cach_sua].filter(Boolean).join(" ") })); }, "aria-label": "Hỏi Zero cách sửa" }, bieu("hoi", 16), h("span", {}, "Hỏi Zero cách sửa"));

export function khoiLoi(e, thuLai, nhan = "Thử lại") {
  if (chuaNoi(e.loi) && phien.toi) return noiClaude({ xong: thuLai, thuLai });
  const o = h("div", { class: "bao loi", role: "alert" }, bieu("canh_bao"),
    h("div", { class: "bao-than" }, h("p", {}, e.loi || String(e)), (e.cach_sua || e.mat) && h("p", { class: "nho" }, e.cach_sua),
      h("div", { class: "hang" }, thuLai && nut(nhan, thuLai, { bt: "thu_lai" }), nutHoiZero(e))));
  if (e.mat) datMat(o, e);
  return o;
}

// Lời báo mất nối, vẽ theo chặng (`mat`, xem goi.js). Zero đang tự mở lại thì chưa ai phải làm gì: vòng xoay trên nền giấy. Quá lâu mới là lỗi: nền đỏ, tam giác, và cách tự mở
export function datMat(o, { mat, loi, cach_sua }) {
  if (o.dataset.mat === mat) return;
  const loiThat = mat === "lau", noi = o.matches(".bao-noi"), hinh = loiThat ? bieu("canh_bao", noi ? 16 : 18) : h("i", { class: "xoay", "aria-hidden": "true" });
  o.dataset.mat = mat;
  o.firstElementChild.replaceWith(hinh);
  if (noi) { o.querySelector("span").textContent = [loi, cach_sua].filter(Boolean).join(" "); return; }
  if (!loiThat) hinh.style.margin = "4px 2px 0";
  for (const [bien, yen] of [["--danger-wash", "var(--mat-re)"], ["--danger-line", "var(--ke)"]]) o.style.setProperty(bien, loiThat ? "" : yen);
  o.setAttribute("role", loiThat ? "alert" : "status");
  const [p, nho] = o.querySelectorAll("p");
  p.textContent = loi; nho.textContent = cach_sua || ""; nho.hidden = !cach_sua;
}

// ---------- ô điền sai: báo bằng tiếng Việt ngay dưới ô, thay bong bóng của trình duyệt ----------
function loiO(o) {
  const v = o.validity, so = (x) => (/^\d{4}-\d\d-\d\d/.test(x) ? x.slice(0, 10).split("-").reverse().join("/") + x.slice(10).replace("T", " ") : Number.isNaN(+x) ? x : (+x).toLocaleString("vi-VN"));
  if (o.dataset.loi) return o.dataset.loi;
  if (v.badInput) return o.type === "number" ? "Ô này cần một con số." : "Ngày giờ chưa đủ hoặc chưa đúng.";
  if (v.valueMissing) return o.type === "checkbox" ? "Cần tích ô này." : o.type === "file" ? "Chưa chọn tệp." : o.matches("select, [type=radio], [type=date], [type=time], [type=datetime-local]") ? "Chưa chọn." : "Ô này chưa điền.";
  if (v.tooShort) return `Cần ít nhất ${o.minLength} ký tự, đang có ${o.value.length}.`;
  if (v.tooLong) return `Nhiều nhất ${o.maxLength} ký tự, đang có ${o.value.length}.`;
  if (v.typeMismatch) return o.type === "email" ? "Địa chỉ email chưa đúng, ví dụ ten@gmail.com." : "Địa chỉ chưa đúng, cần đủ cả https:// ở đầu.";
  if (v.rangeUnderflow) return (o.type === "number" ? "Ít nhất là " : "Sớm nhất là ") + so(o.min) + ".";
  if (v.rangeOverflow) return (o.type === "number" ? "Nhiều nhất là " : "Muộn nhất là ") + so(o.max) + ".";
  if (v.stepMismatch) return o.type === "number" ? (+(o.step || 1) === 1 ? "Ô này cần số tròn, không lẻ." : `Các mức cách nhau ${so(o.step)}.`) : "Giờ này không chọn được.";
  return v.customError ? o.validationMessage : o.title || "Chưa đúng dạng cần điền.";
}
const boLoiO = (o) => { const p = o.loiO; if (!p) return; p.remove(); delete o.loiO; o.removeAttribute("aria-invalid"); const con = (o.getAttribute("aria-describedby") || "").replace(p.id, "").trim(); con ? o.setAttribute("aria-describedby", con) : o.removeAttribute("aria-describedby"); };
let soLoi = 0, daNham = false;
document.addEventListener("invalid", (e) => {
  const o = e.target;
  e.preventDefault(); boLoiO(o);
  const p = o.loiO = h("p", { class: "loi-o", role: "alert", id: "loi-o" + ++soLoi }, loiO(o));
  let cho = o; // ô nằm trong một hàng ngang thì lời báo xuống dưới cả hàng
  while (!cho.parentElement.matches("form, dialog, section, .o, body") && /flex|grid/.test(getComputedStyle(cho.parentElement).display) && getComputedStyle(cho.parentElement).flexDirection !== "column" || cho.parentElement.matches(".o-mat-khau, label")) cho = cho.parentElement;
  cho.after(p);
  o.setAttribute("aria-invalid", "true"); o.setAttribute("aria-describedby", [o.getAttribute("aria-describedby"), p.id].filter(Boolean).join(" "));
  if (daNham) return; // nhiều ô sai một lúc thì con trỏ về ô đầu tiên
  daNham = true; setTimeout(() => { daNham = false; });
  for (let d = o.closest("details:not([open])"); d; d = d.parentElement.closest("details:not([open])")) d.open = true;
  o.focus();
}, true);
for (const ten of ["input", "change"]) document.addEventListener(ten, (e) => boLoiO(e.target), true);
for (const ten of ["submit", "reset"]) document.addEventListener(ten, (e) => [...e.target.elements].forEach(boLoiO), true);

// Gửi một biểu mẫu: khoá nút lúc chờ, lỗi hiện ngay trong biểu mẫu.
export function bieuMau(than, nhanNut, gui, phu) {
  const nutGui = h("button", { type: "submit", class: "nut nut-xac-nhan" }, nhanNut), loi = h("div");
  return h("form", { class: "khoi", novalidate: true, onsubmit: async (e) => {
    e.preventDefault();
    if ([...e.target.elements].filter((o) => !o.checkValidity()).length) return; // ô nào sai thì tự báo ở dưới ô đó
    loi.replaceChildren(); nutGui.disabled = true;
    try { await gui(e.target); } catch (x) { if (e.target.closest("dialog:not([open])")) baoLoi(x); else loi.replaceChildren(khoiLoi(x)); } // lùi hay đóng hộp trong lúc gửi mà hỏng thì vẫn phải biết
    nutGui.disabled = false;
  } }, than, loi, h("div", { class: "hang" }, nutGui, phu));
}

// ---------- hiện ra và mất đi (đường cong, thời lượng ở mau.css, luật ở nen.css) ----------
const itDong = matchMedia("(prefers-reduced-motion: reduce)");
// Gỡ một phần tử sau khi nó mờ hết, thay cho remove(). Không có gì đang chuyển động thì gỡ ngay; tab đang ẩn thì không đợi quá nửa giây
export function boSau(el) {
  el.inert = true; el.setAttribute("aria-hidden", "true"); // với tay người và trình đọc màn hình thì nó đã đi rồi
  const dang = el.getAnimations?.({ subtree: true }).filter((a) => a instanceof CSSTransition) || [];
  return Promise.race([Promise.allSettled(dang.map((a) => a.finished)), new Promise((r) => setTimeout(r, 500))]).then(() => el.remove());
}
// Đưa con trỏ vào một bảng vừa mở. Vòng nhìn hiện khi mở bằng phím, không hiện khi mở bằng chuột hay ngón tay. Để trình duyệt tự đoán thì sai một ca: đóng bằng Esc rồi bấm chuột mở lại, vòng vẫn hiện
let bangPhim = false;
addEventListener("keydown", () => { bangPhim = true; }, true);
addEventListener("pointerdown", () => { bangPhim = false; }, true);
export const conTroVao = (o, them) => o.focus({ ...them, focusVisible: bangPhim });
// Bảng nhỏ nào (popover) cũng nở ra từ nút vừa bấm: nơi gọi đặt chỗ cho nó ngay sau showPopover(), nên đợi hết lượt đó rồi mới đo
let nutVuaBam = null;
addEventListener("click", (e) => { nutVuaBam = e.target.closest?.("button, a, [role=button]"); }, true);
document.addEventListener("beforetoggle", (e) => {
  const m = e.target, n = nutVuaBam?.isConnected ? nutVuaBam : document.activeElement;
  if (e.newState !== "open" || !m.popover) return;
  m.nutMo = n;
  queueMicrotask(() => {
    const b = n?.getBoundingClientRect(), x = b && b.left + b.width / 2 - m.offsetLeft, y = b && b.top + b.height / 2 - m.offsetTop;
    m.style.setProperty("--goc-x", b ? Math.max(0, Math.min(m.offsetWidth, x)) + "px" : "50%"); m.style.setProperty("--goc-y", b ? Math.max(0, Math.min(m.offsetHeight, y)) + "px" : "0");
  });
}, true);

// Bấm ra ngoài thì chỉ đóng bảng đang mở, cú bấm đó không tới thứ nằm dưới: đóng thực đơn mà tích nhầm một việc, hay bị đưa sang trang khác, là hỏng việc của người ta. Bấm sang nút của một thực đơn khác thì vẫn mở nó, bấm nút Hoàn tác ở lời báo thì vẫn chạy
const BANG_MO = "[popover]:not([popover=manual]):popover-open, .chuong:has(> .bang-chuong:not([hidden])), .lv:has(> .lv-menu:not([hidden]))", NUT_BANG = "[popovertarget], [aria-haspopup], .nut-chuong, .khay-bao *";
let nuot = false;
addEventListener("pointerdown", (e) => {
  const mo = [...document.querySelectorAll(BANG_MO)], b = e.target.closest(NUT_BANG);
  nuot = mo.length > 0 && !mo.some((m) => m.contains(e.target)) && (!b || !b.hasAttribute("popovertarget") && mo.some((m) => m.nutMo === b)); // bấm lại đúng nút đã mở thì cũng chỉ là đóng
}, true);
addEventListener("pointercancel", () => { nuot = false; }, true); // ngón tay cuộn trang
addEventListener("mousedown", (e) => { if (nuot) e.preventDefault(); }, true); // ô chọn mở ngay từ lúc nhấn xuống
addEventListener("click", (e) => { if (!nuot || !e.detail) return; nuot = false; e.preventDefault(); e.stopImmediatePropagation(); }, true); // detail 0 là bấm bằng phím

// Bảng chọn nào (thực đơn, thêm viên lọc, thẻ người dùng) cũng nghe Home, End và mũi tên lên xuống
document.addEventListener("keydown", (e) => {
  const m = e.target.closest?.("[role=menu], .menu-nguoi, .menu-tl, .kd-don"), di = { Home: 0, End: -1, ArrowDown: 1, ArrowUp: -1 }[e.key];
  if (!m || di === undefined || e.defaultPrevented || e.target.matches("input")) return;
  const ds = [...m.querySelectorAll("a, button")].filter((b) => !b.disabled && b.checkVisibility()), i = ds.indexOf(document.activeElement);
  e.preventDefault(); ds.at(e.key.startsWith("Arrow") ? (i + di) % ds.length : di)?.focus();
});

// ---------- thông báo nổi ----------
const manHep = matchMedia("(max-width: 860px)");
const khay = h("div", { class: "khay-bao", role: "status", "aria-live": "polite", "aria-atomic": "false", "aria-relevant": "additions" }); // chỉ đọc lời vừa thêm, không đọc lại cả chồng
document.body.append(khay);
// Máy tính: giữa đáy phần trang. Trang có ô soạn ở đáy thì đứng ngay trên ô soạn, thẳng giữa nó, trên cả bảng lệnh và nút xuống cuối đang mở phía trên.
// Điện thoại: màn chào thì ngay dưới thanh trên, trong một cuộc thì nằm trên tên cuộc, giữa hai nút của thanh trên, chừa câu hỏi và câu trả lời; trang khác thì giữa đáy, trên thanh soạn ở đáy (data-o-day) nếu có, trên hàng vừa bấm nếu hàng đó sát đáy
let bamO = 0, luiBam = 0; // chỗ vừa bấm, và chỗ vừa bấm lúc lời báo ra
addEventListener("pointerdown", (e) => { if (!khay.contains(e.target)) bamO = e.clientY; }, true);
function datKhay() {
  const s = khay.style, than = !manHep.matches && document.querySelector(".than")?.getBoundingClientRect();
  s.setProperty("--tu", "12px"); s.top = "auto";
  if (than) {
    const thay = (q) => [...document.querySelectorAll(q)].map((e) => e.getBoundingClientRect()).filter((r) => r.height && r.top < innerHeight), soan = thay("[data-o-day], .o-chat .chat:not(.man-chao) > .soan")[0];
    const cho = soan || than, tren = soan ? Math.min(soan.top, ...thay(":is(.bang-lenh, .cg-goi), .nut-xuong").map((r) => r.top)) : innerHeight - 12;
    s.left = cho.left + cho.width / 2 + "px"; s.maxWidth = Math.min(640, cho.width - 32) + "px"; s.bottom = innerHeight - tren + 12 + "px";
    return;
  }
  s.left = s.maxWidth = "";
  if (document.querySelector(".o-chat .cuon")) {
    s.bottom = "auto"; s.setProperty("--tu", "-12px"); s.top = "4px";
    if (document.querySelector(".man-chao")) s.top = "56px"; // dưới thanh trên
    else { const n = [...document.querySelectorAll(".dau > .nut-hinh")].map((e) => e.getBoundingClientRect()), trai = n[0].right + 4, phai = n.at(-1).left - 4; s.left = (trai + phai) / 2 + "px"; s.maxWidth = phai - trai + "px"; } // giữa hai nút của thanh trên: không che nút nào, không che câu hỏi
    return;
  }
  const day = [...document.querySelectorAll("[data-o-day]")].map((e) => e.getBoundingClientRect()).filter((r) => r.height && r.top < innerHeight).sort((a, b) => a.top - b.top)[0];
  const sanDay = day ? day.top : innerHeight, che = luiBam < sanDay && luiBam > sanDay - khay.offsetHeight - 36;
  s.bottom = Math.max(24, innerHeight - (che ? luiBam - 22 : sanDay) + 12) + "px";
}
// Chỉ theo dõi khi có lời báo: trang tới muộn, thanh soạn cao lên thì dời theo
let hanDat = 0;
const datSau = () => { hanDat ||= requestAnimationFrame(() => { hanDat = 0; datKhay(); }); }, theoTrang = new MutationObserver(datSau), theoCo = new ResizeObserver(datSau);
new MutationObserver(() => {
  theoTrang.disconnect(); theoCo.disconnect(); datKhay();
  if (khay.children.length) { theoTrang.observe(document.getElementById("goc"), { childList: true, subtree: true, attributes: true, attributeFilter: ["hidden", "style"] }); theoTrang.observe(document.documentElement, { attributes: true, attributeFilter: ["class"] }); theoCo.observe(document.body); for (const e of document.querySelectorAll(".than, [data-o-day], .o-chat :is(.cuon, .soan)")) theoCo.observe(e); } // lớp ở <html> đổi (linh vật chừa dải) hay thanh soạn đổi cỡ thì canh lại
}).observe(khay, { childList: true });
// Sang trang khác thì lời báo cũ đi theo trang cũ, trừ lỗi và lời có nút. Lời vừa ra cùng lúc đổi trang là nói về trang mới
addEventListener("hashchange", () => setTimeout(() => { for (const o of [...khay.children]) if (o.bo && performance.now() - o.luc > 700) o.bo(); }));

// Thêm hay bỏ một lời thì các lời còn lại lướt sang chỗ mới. Lời đang tắt đứng yên tại chỗ rồi mờ đi
function xepKhay(lam, bo) {
  const con = () => [...khay.children].filter((o) => !o.classList.contains("di")), cho = bo?.getBoundingClientRect(), cu = new Map(con().map((o) => [o, o.getBoundingClientRect().top]));
  lam();
  if (!khay.childElementCount) return;
  datKhay();
  if (bo) { const k = khay.getBoundingClientRect(); Object.assign(bo.style, { position: "absolute", left: cho.left - k.left + "px", top: cho.top - k.top + "px", width: cho.width + "px" }); }
  if (!itDong.matches) for (const o of con()) if (cu.has(o)) { const d = cu.get(o) - o.getBoundingClientRect().top; if (d) o.animate([{ transform: `translateY(${d}px)` }, { transform: "none" }], { duration: 180, easing: "cubic-bezier(0.23, 1, 0.32, 1)" }); }
}
// nutThem: [chữ, việc], cho thông báo có chỗ để mở. Lỗi ở lại tới khi đóng, thứ khác tự tắt; trang đang ẩn thì chờ người quay lại mới đếm giờ. Trả về hàm đóng.
export function bao(chu, { hoanTac, nutThem = hoanTac ? ["Hoàn tác", hoanTac] : chuaNoi(chu) && phien.toi?.nguoi.la_chu && ["Nối với Claude", hopNoiClaude], loi, mat, lau = nutThem ? 8000 : 5000 } = {}) {
  let hen;
  const bo = () => { clearTimeout(hen); if (!o.isConnected || o.classList.contains("di")) return; xepKhay(() => o.classList.add("di"), o); boSau(o); };
  const dem = () => { clearTimeout(hen); if (loi) return; if (document.hidden) document.addEventListener("visibilitychange", dem, { once: true }); else hen = setTimeout(bo, lau); };
  const o = h("div", { class: "bao-noi" + (loi ? " loi" : "") + (nutThem ? " co-nut" : ""), onmouseenter: () => clearTimeout(hen), onmouseleave: dem, onfocusin: () => clearTimeout(hen), onfocusout: dem },
    loi && bieu("canh_bao", 16), h("span", {}, chu),
    nutThem && h("button", { type: "button", class: "nut-chu", onclick: async () => { bo(); try { await nutThem[1](); } catch (e) { baoLoi(e); } } }, nutThem[0]),
    loi && nutHoiZero({ loi: chu, mat }, () => bo()),
    nutHinh("dong", "Đóng thông báo", bo));
  if (mat) datMat(o, mat);
  o.luc = performance.now(); if (!loi && !nutThem) o.bo = bo;
  luiBam = bamO;
  xepKhay(() => {
    for (const c of [...khay.children]) if (c.querySelector("span").textContent === String(chu)) c.remove(); // báo lại đúng câu đó thì thay, không chồng
    khay.append(o);
    // Nhiều quá ba lời thì gỡ lời thường trước, rồi lời có nút như Hoàn tác, cuối cùng mới tới lỗi
    while (khay.querySelectorAll(".bao-noi:not(.di)").length > 3) [":not(.loi, .co-nut)", ":not(.loi)", ""].map((k) => khay.querySelector(".bao-noi:not(.di, :last-child)" + k)).find(Boolean).remove();
  });
  dem(); bo.dang = () => o.isConnected && !o.classList.contains("di");
  return bo;
}
export const baoLoi = (e) => bao(chuaNoi(e.loi) && phien.toi?.nguoi.la_chu ? "Zero chưa nối với Claude." : [e.loi || String(e), e.cach_sua].filter(Boolean).join(" "), { loi: true, mat: e.mat && e });

// ---------- tiêu đề của thẻ trình duyệt: số chưa đọc, đang cần bấm, đang ở đâu ----------
const td = { so: 0, cho: 0, can: false, trang: "", muc: "" }; // so: chuông chưa đọc; cho: khách đang chờ người, còn nguyên khi chuông đã xem; trang: tên trang; muc: tên thứ đang mở trong trang, đổi trang thì khung tự xoá
export function datTieuDe(moi) {
  Object.assign(td, moi);
  const so = Math.max(td.so, td.cho), ten = (so ? `(${so}) ` : "") + (td.can ? "Cần bấm · " : "") + (td.muc || td.trang ? `${td.muc || td.trang} · ` : "") + (window.giaoDien?.dat.ten || "Zero");
  if (document.title !== ten) document.title = ten;
}

// Trang còn trống: một dòng nói rõ, kèm một nút hay một câu mẫu để bắt đầu. Cách làm từng bước nằm ở dấu ?, khai ở zero/trang_zero.py
export const conTrong = (chu, ...nut) => h("div", { class: "trong gon" + (nut.flat().some(Boolean) ? " moi" : "") }, nut.flat().some(Boolean) && matTrung(null, { co: 64, tam: "ranh" }), h("p", {}, chu), nut);

// Nút chính của trang đứng cùng hàng với tiêu đề. Điện thoại không có hàng đó, và trang mở riêng một mục cũng vậy: nút nằm ở `cho`, cạnh ô tìm
let slotDau, huyDau; // đầu trang đang đứng, và cách thôi nghe của nó: trang cũ còn nghe là cả trang đó ở lại trong bộ nhớ
export function datNutDau(nut, cho) {
  const slot = document.getElementById("dau-nut");
  if (slot !== slotDau) { huyDau?.abort(); huyDau = new AbortController(); slotDau = slot; }
  const dat = () => { if (slot?.isConnected && !manHep.matches) slot.replaceChildren(nut); else { cho.append(nut); if (slot && !slot.isConnected) manHep.removeEventListener("change", dat); } };
  if (slot) manHep.addEventListener("change", dat, { signal: huyDau.signal });
  dat();
}

// ---------- khung chung cho trang danh sách: ô tìm, một hàng viên lọc, rồi danh sách ----------
// nhan: tên hàng viên lọc; trang không có gì để lọc thì bỏ trống. tim: ô nhập. nut: nút chính, đứng cùng hàng với tiêu đề trang, một hay vài; nút phụ mang lớp hep-hinh thì ở điện thoại chỉ còn hình. doi(ma): đổi dòng lọc. Trả về { el, ds, chon(ma), sang(ma), datLoc([{ ma, ten, bt, so, nhom }]) }: ds là chỗ đặt danh sách, dòng có `nhom` thì tên nhóm đứng trên nó; sang(ma) chỉ làm sáng dòng đó, không gọi doi
// Viên có số 0 thì ẩn, trừ viên đầu (ma "") và viên đang chọn; không còn gì để chọn thì ẩn cả hàng. Thứ khác của phần lọc thì trang đặt vào el.querySelector(".kd-loc"). Số chưa có thì truyền CHUA_BIET: khung bày như lần trước, về dữ liệu thì không xô
// Dòng đang chọn nằm ở địa chỉ (?loc=...), khung tự ghi và tự chọn lại khi tải lại hay bấm lùi. Dòng trang tự chọn lúc mới dựng là mặc định, không ghi
export const CHUA_BIET = "\u2007";
export function khungDs({ nhan, tim, nut: cacNut, doi }) {
  const trang = location.hash.split(/[/?]/)[1], KHOA = "zero.loc_0." + trang; // KHOA: lần trước viên nào có số 0, hàng có hiện không
  let dang = "", macDinh = "", cac = [], san = false, muon = /[?&]loc=([^&]*)/.exec(location.hash)?.[1];
  try { muon &&= decodeURIComponent(muon); } catch { muon = null; }
  const loc = h("div", { class: "kd-dong", role: "group", "aria-label": nhan }), ds = h("div", { class: "kd-ds" }), NHIEU = 5; // NHIEU: số viên bày sẵn, còn nữa thì vào thực đơn "Thêm"
  const don = h("div", { class: "kd-don", popover: "auto", id: "kd-don", "aria-label": nhan }), them = h("button", { type: "button", class: "kd-them", popovertarget: "kd-don" }, "Thêm", bieu("mui_ten", 14)), nutLoc = new Map(), tenNhom = new Map(); let vien = []; // nutLoc, tenNhom: viên và tên nhóm đã dựng, số đổi thì sửa tại chỗ
  don.addEventListener("beforetoggle", (e) => { if (e.newState !== "open") return; const b = them.getBoundingClientRect(); don.style.top = b.bottom + 4 + "px"; don.style.left = Math.min(b.left, innerWidth - 348) + "px"; });
  const cot = nhan && h("div", { class: "kd-loc" }, loc), hang = h("div", { class: "kd-dau" }, tim);
  const el = h("div", { class: "kd" + (nhan ? "" : " mot") }, hang, cot, h("div", { class: "kd-chinh" }, ds));
  let daBam = false; // bấm nút ở đầu trang khi danh sách còn giấu: hiện khung ngay, không thì ô nút đó mở ra không nhận được con trỏ
  if (cacNut) { const n = h("div", { class: "kd-nut" }, cacNut); n.addEventListener("click", () => { daBam = true; el.classList.remove("cho"); }, true); datNutDau(n, hang); }
  tim?.addEventListener("input", () => { muon = null; }); // đã gõ tìm thì thôi chọn lại dòng trong địa chỉ
  const tieuDe = (ten) => tenNhom.get(ten) || tenNhom.set(ten, h("h3", {}, ten)).get(ten);
  const dungVien = ({ ma, ten, so }) => {
    let b = nutLoc.get(ma);
    if (!b) nutLoc.set(ma, (b = h("button", { type: "button", "data-ma": ma, onclick: () => { muon = null; if (don.matches(":popover-open")) don.hidePopover(); chon(ma); } }, h("span"), h("small"))));
    const [oTen, oSo] = b.children;
    if (oTen.textContent !== ten) oTen.textContent = ten;
    oSo.hidden = so == null; if (oSo.textContent !== String(so ?? "")) oSo.textContent = so ?? "";
    return b;
  };
  // Đang nhấn một viên thì hàng viên đứng yên: số đếm về làm viên khác chen vào, lúc nhả chuột rơi sang chỗ khác là mất cú bấm
  let dangNhan = false, henSang = false;
  loc.addEventListener("pointerdown", () => {
    dangNhan = true;
    const nha = () => { removeEventListener("pointerup", nha, true); removeEventListener("pointercancel", nha, true); setTimeout(() => { dangNhan = false; if (henSang) { henSang = false; sang(); } }); }; // sau sự kiện click
    addEventListener("pointerup", nha, true); addEventListener("pointercancel", nha, true);
  });
  const sang = () => {
    if (dangNhan) { henSang = true; return; }
    const cho = !cac.length || cac.some((x) => x.so === CHUA_BIET), nho = JSON.parse(localStorage.getItem(KHOA)), khong = cho ? nho?.khong || [] : cac.filter((x) => x.so === 0).map((x) => x.ma);
    const thay = (ma) => ma === "" || ma === dang || !khong.includes(ma), co = cac.length ? cac.some((x) => x.ma !== "" && thay(x.ma) && !(x.ma === macDinh && khong.includes(x.ma))) : nho?.co ?? true;
    const mot = cho && nho ? nho.mot : !co && cot.children.length === 1; // trang đặt thêm thứ khác vào phần lọc thì phần đó ở lại
    if (!cho) localStorage.setItem(KHOA, JSON.stringify({ khong, co, mot }));
    for (const b of vien) { b.hidden = !thay(b.dataset.ma); b.setAttribute("aria-pressed", String(b.dataset.ma === dang)); }
    // Hàng viên: các viên đầu, và viên đang chọn dù nó ở xa. Phần còn lại vào thực đơn, theo nhóm
    const hien = vien.filter((b) => !b.hidden), bay = hien.length > NHIEU + 1 ? hien.slice(0, NHIEU) : hien, chonO = hien.find((b) => b.dataset.ma === dang);
    if (chonO && !bay.includes(chonO)) bay[NHIEU - 1] = chonO;
    const con = hien.filter((b) => !bay.includes(b)), giu = loc.contains(document.activeElement) && document.activeElement; let nhom;
    datCon(don, con.flatMap((b) => [b.nhom && b.nhom !== nhom && tieuDe((nhom = b.nhom)), b]).filter(Boolean));
    datCon(loc, [...bay, ...vien.filter((b) => b.hidden), ...(con.length ? [don, them] : [])]);
    if (giu && loc.contains(giu) && giu !== document.activeElement) giu.focus();
    loc.hidden = !co; el.classList.toggle("mot", mot);
    el.classList.toggle("cho", cho && !nho && !daBam); // lần đầu mở trang: đợi biết có hàng viên hay không rồi mới hiện
  };
  if (nhan) sang();
  function ghi() {
    if (!san || !el.isConnected || location.hash.split(/[/?]/)[1] !== trang) return;
    const [duong, q = ""] = location.hash.split("?"), ma = encodeURIComponent(dang), kem = q.split("&").filter((x) => x && !x.startsWith("loc="));
    if (dang !== macDinh && !duong.endsWith("/" + ma)) kem.push("loc=" + ma); // trang tự có địa chỉ cho dòng này thì thôi, như /chuyen-gia/nhip
    const moi = duong + (kem.length ? "?" + kem.join("&") : "");
    if (moi !== location.hash) history.replaceState(history.state, "", moi);
  }
  const chon = (ma) => {
    if (!san) macDinh = location.hash.split("?")[0].endsWith("/" + encodeURIComponent(ma)) ? "" : ma;
    dang = ma; sang(); doi(ma); ghi();
  };
  const chonLai = () => { san = true; if (muon == null || !cac.some((x) => x.ma === muon)) return; const ma = muon; muon = null; if (ma !== dang) chon(ma); };
  return { el, ds, chon, sang: (ma) => { dang = ma; sang(); }, datLoc(moi) {
    cac = moi;
    let nhomDang;
    vien = cac.map((x) => Object.assign(dungVien(x), { nhom: (nhomDang = x.nhom || nhomDang) }));
    sang();
    queueMicrotask(chonLai); // sau khi trang dựng xong lượt này
  } };
}

// ---------- hộp hỏi ----------
// Mọi hộp thoại mở qua đây, nút lùi đóng nó
export function moHop(d) {
  document.body.append(d); d.showModal(); lopMo(d, () => d.open, () => d.close());
  return d;
}
export function hop(tieuDe, ...than) {
  const d = h("dialog", { class: "hop", "aria-label": tieuDe, onclose: () => { boSau(d); lopDong(); }, onclick: (e) => { if (e.target === d) d.close(); } },
    h("div", { class: "hop-dau" }, h("h2", {}, tieuDe), nutHinh("dong", "Đóng", () => d.close())), h("div", { class: "hop-than" }, than));
  return moHop(d);
}

export function hoiXoa(tieuDe, giai, nhanNut, lam) {
  const d = hop(tieuDe, h("p", {}, giai), h("div", { class: "hang cuoi" }, nut("Giữ lại", () => d.close()),
    nut(nhanNut, async (e) => {
      e.currentTarget.disabled = true;
      try { await lam(); } catch (x) { baoLoi(x); }
      d.close();
    }, { kieu: "nut-nguy" })));
}

export async function chepChu(chu, nutBam) {
  try { await navigator.clipboard.writeText(chu); } catch {
    const o = h("textarea", { value: chu, class: "an-mat" });
    document.body.append(o); o.select(); document.execCommand("copy"); o.remove();
  }
  if (!nutBam || nutBam.dataset.chep) return;
  const cu = [...nutBam.childNodes];
  nutBam.dataset.chep = "1";
  nutBam.replaceChildren(bieu("xong", 15), "Đã chép");
  setTimeout(() => { nutBam.replaceChildren(...cu); delete nutBam.dataset.chep; }, 1600);
}

// Cắt tên dài để đưa vào một câu: dừng ở hết một chữ, có ba chấm
export const gonTen = (ten, dai = 40) => (ten.length <= dai ? ten : ten.slice(0, dai + 1).replace(/\s+\S*$/, "").slice(0, dai) + "...");

export const thuong = (s) => s.normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/đ/gi, "d").toLowerCase();

// Ô tìm lọc một danh sách có sẵn trên trang: chữ nào có đủ các từ đang gõ là khớp, không cần đúng thứ tự, không cần dấu
export const khopTim = (chu, tim) => { const c = thuong(chu); return thuong(tim).split(/\s+/).every((t) => c.includes(t)); };
// Ẩn các dòng của ds không khớp ô tìm o. Không còn dòng nào thì nói rõ, kèm nút xoá chữ tìm: để trang trắng là người ta tưởng mất
export function locDs(o, ds, chuCua = (x) => x.textContent) {
  const tim = o.value.trim(); let so = 0;
  for (const x of ds.children) so += !(x.hidden = !khopTim(chuCua(x), tim));
  ds.khongThay?.remove();
  if (!so && tim) ds.after(ds.khongThay = conTrong(`Không thấy “${gonTen(tim)}” ở đây.`, h("button", { type: "button", class: "nut", onclick: () => { o.value = ""; o.dispatchEvent(new Event("input", { bubbles: true })); o.focus(); } }, "Xoá chữ tìm")));
}

// Mọi chỗ trong chu có một trong các cụm tu, [đầu, cuối]. Gõ không dấu vẫn khớp; gõ có dấu mà có chỗ đúng dấu thì chỉ lấy chỗ đó. Chữ đã gộp dấu thì bỏ dấu xong vẫn dài bằng nhau nên vị trí không lệch
export function choKhop(chu, tu) {
  const co = chu.toLowerCase(), khong = thuong(chu), go = tu.map((t) => t.normalize("NFC").toLowerCase()).filter(Boolean), dungDau = go.some((t) => t !== thuong(t)) && go.every((t) => co.includes(t));
  if (!go.length || khong.length !== chu.length || co.length !== chu.length) return [];
  return [...(dungDau ? co : khong).matchAll(new RegExp(go.map((t) => (dungDau ? t : thuong(t)).replace(/[.*+?^${}()|[\]\\]/g, "\\$&")).join("|"), "g"))].map((m) => [m.index, m.index + m[0].length]);
}
// Chữ người gõ để tìm cuộc: có cả cụm thì lấy cụm, không thì từng từ, tính từ đầu chữ. Cùng luật với máy chủ
export function choTim(chu, tim) {
  const cum = choKhop(chu, [tim.trim()]);
  return cum.length ? cum : choKhop(chu, tim.trim().split(/\s+/)).filter(([a]) => !/[\p{L}\p{N}]/u.test(chu[a - 1] || ""));
}
// Tô đậm các chỗ đó
export function toChu(chu, tu, cho = choKhop) {
  chu = chu.normalize("NFC");
  let cuoi = 0;
  return [...cho(chu, tu).flatMap(([a, b]) => { const ra = [chu.slice(cuoi, a), h("mark", {}, chu.slice(a, b))]; cuoi = b; return ra; }), chu.slice(cuoi)];
}

export const baoLau = (ms) => ms == null ? "" : ms < 60000 ? `${Math.max(1, Math.round(ms / 1000))} giây` : `${Math.floor(ms / 60000)} phút ${Math.round((ms % 60000) / 1000)} giây`;
