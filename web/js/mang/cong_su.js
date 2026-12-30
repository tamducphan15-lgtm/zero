// Đồ dùng chung của vài trang, và nút chọn model cho một cuộc ở ô soạn.
import { boSau, conTroVao, datNutDau, h, bieu, baoLoi, NET } from "../dom.js";
import { lay, phien } from "../goi.js";

NET.chuyen_gia = "M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2M13 7a4 4 0 1 1-8 0 4 4 0 0 1 8 0ZM22 21v-2a4 4 0 0 0-3-3.87M16 3.13a4 4 0 0 1 0 7.75";
NET.lien_ket = "M10 13a5 5 0 0 0 7.5.5l3-3a5 5 0 0 0-7-7l-1.7 1.7M14 11a5 5 0 0 0-7.5-.5l-3 3a5 5 0 0 0 7 7l1.7-1.7";
NET.model = "M7 5h10a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2ZM10 10h4v4h-4zM9 2v3M15 2v3M9 19v3M15 19v3M2 9h3M2 15h3M19 9h3M19 15h3";
NET.cham = "M12 8.500a3.500 3.500 0 1 0 0 7 3.500 3.500 0 0 0 0-7Z";
NET.sao = "m12 2 3.1 6.3 6.9 1-5 4.9 1.2 6.8-6.2-3.2L5.8 21 7 14.2 2 9.3l6.9-1Z";

export const chonO = (cap, chon) => h("select", {}, cap.map(([v, t]) => h("option", { value: v, selected: v === chon }, t)));
export const bam = (viec) => async (e) => { const b = e.currentTarget; b.disabled = true; try { await viec(); } catch (x) { baoLoi(x); } b.disabled = false; };

// Hàng đầu của trang chỉ có một danh sách ngắn: ô tìm bên trái, nút chính bên phải, như hàng đầu của khungDs
export function hangDau(dau, ...nut) { const o = h("div", { class: "kd-dau kd-gon" }, dau); datNutDau(h("div", { class: "kd-nut" }, nut), o); return o; }

// Chữ của nút chính: điện thoại chỉ hiện phần đầu để nhường chỗ cho ô tìm
export const chuGon = (dau, con) => h("span", {}, dau, h("span", { class: "chi-rong" }, " " + con));

// Một dòng ghi chú để đọc lướt, bỏ dấu định dạng
export const dongTron = (d) => d.replace(/^([-*]|\d+\.) /, "").replace(/\*\*|__|`/g, "");

// ---------- ô soạn: chọn model cho cuộc này ----------
let khoaModel = ""; // chỗ nhớ lựa chọn của cuộc đang mở
const docModel = () => { try { return JSON.parse(localStorage.getItem(khoaModel)); } catch { return null; } };
export const kemGui = () => { const m = docModel(); return m ? { cong_su: { may: m.may, model: m.model } } : {}; };

let model = { nao: "", luc: 0, ds: [] }; // các máy của bộ não đang mở, lần đọc gần nhất
const layModel = async () => { const nao = phien.boNao; model = { nao, ds: await lay("/model/cuoc"), luc: Date.now() }; localStorage.setItem("zero.model_dang." + nao, tenDang()); return model.ds; };
const tenDang = () => (model.nao === phien.boNao && model.ds[0]?.dang) || localStorage.getItem("zero.model_dang." + phien.boNao) || "Model";

// Tên model đang trả lời, đứng cạnh nút gửi; bấm là đổi cho riêng cuộc này
function nutModel(soan) {
  const ten = h("span"), b = h("button", { type: "button", class: "soan-model", "aria-haspopup": "menu", onclick: bam(mo) }, ten, bieu("mui_xuong", 14));
  async function mo() {
    const ds = await layModel(), nay = docModel();
    const chon = (moi) => () => { if (moi) localStorage.setItem(khoaModel, JSON.stringify(moi)); else localStorage.removeItem(khoaModel); m.hidePopover(); veLai(); if (!matchMedia("(pointer: coarse)").matches) soan.o.focus(); };
    const dong = (ten_, nghia, moi, co) => h("button", { type: "button", role: "menuitemradio", "aria-checked": String(co), onclick: chon(moi) }, h("span", {}, ten_, nghia && h("small", {}, nghia)), co && bieu("xong", 16));
    const m = h("div", { class: "tep-don don-model", popover: "auto", role: "menu", "aria-label": "Model cho cuộc này" }, dong("Theo bộ não", ds[0]?.dang && "Đang là " + ds[0].dang, null, !nay),
      ds.filter((x) => x.model.length).map((x) => [h("p", {}, x.ten), x.model.map((c) => dong(c.ten, c.nghia, { may: x.may, model: c.ma, ten: c.ten }, nay?.may === x.may && nay.model === c.ma))]),
      phien.toi.nguoi.la_chu && h("a", { role: "menuitem", href: "#/model", onclick: () => m.hidePopover() }, "Mức suy luận, model của bộ não", bieu("mui_ten", 14)));
    m.addEventListener("beforetoggle", (e) => { if (e.newState === "closed" && m.contains(document.activeElement)) b.focus({ preventScroll: true }); }); // đóng bằng Esc thì con trỏ về nút đã mở
    m.addEventListener("toggle", (e) => { if (e.newState === "closed") boSau(m); });
    m.addEventListener("keydown", (e) => { const cac = [...m.querySelectorAll("button, a")], d = { ArrowDown: 1, ArrowUp: -1 }[e.key]; if (d) { e.preventDefault(); cac[(cac.indexOf(document.activeElement) + d + cac.length) % cac.length].focus(); } });
    document.body.append(m); m.showPopover();
    const r = b.getBoundingClientRect(), len = r.top > innerHeight - r.bottom; // phía nào rộng hơn thì mở về phía đó
    m.style.maxHeight = (len ? r.top : innerHeight - r.bottom) - 16 + "px";
    m.style.left = Math.max(8, Math.min(r.right, innerWidth - 8) - m.offsetWidth) + "px"; m.style.top = (len ? r.top - m.offsetHeight - 6 : r.bottom + 6) + "px";
    conTroVao(m.querySelector("[aria-checked=true]") || m.querySelector("button"));
    veLai();
  }
  const veLai = () => { const m = docModel(); ten.textContent = m ? m.ten : tenDang(); b.classList.toggle("co-model", !!m); b.title = m ? `Cuộc này dùng ${m.ten}, bấm để đổi` : "Đổi model cho cuộc này"; b.setAttribute("aria-label", `Model: ${ten.textContent}. Đổi model cho cuộc này`); };
  soan.chonModel = () => b.click();
  soan.o.addEventListener("doi-cuoc", ({ detail: { moi, mo: moCuoc } }) => {
    const cu = docModel(), khoaCu = khoaModel;
    khoaModel = moi.replace("zero.nhap.", "zero.model.");
    if (!moCuoc && cu) { localStorage.removeItem(khoaCu); localStorage.setItem(khoaModel, JSON.stringify(cu)); } // cuộc mới vừa có mã: mang lựa chọn theo
    veLai();
    if (model.nao !== phien.boNao || Date.now() - model.luc > 60_000) layModel().then(veLai, () => {}); // mạng lỗi thì giữ tên lần trước
  });
  return b;
}
export const oSoan = nutModel;
