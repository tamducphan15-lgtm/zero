// Chỗ đổi trợ lý ở đầu thanh bên: hình, tên, ai dùng, và số việc đang chờ mình ở từng trợ lý.
import { h, bieu, conTroVao } from "./dom.js";
import { phien } from "./goi.js";
import { anh } from "./xung-ho.js";
import { matTrung } from "./linh-vat/mat.js";
import { taoTroLy } from "./tao-tro-ly.js";

export const troLyDang = () => phien.toi?.bo_nao.find((b) => b.ma === phien.boNao);
export const matTroLy = (b, co) => matTrung(b.hinh ? b : null, { co, tam: "ranh", caAnh: !b.hinh });
const nhanKhach = (b) => b.loai === "khach" && h("span", { class: "huy" }, "Trả lời khách");

// "Chỉ mình anh", "Cùng Lan", "Cùng Lan và 3 người"
export function aiDung(b) {
  const khac = b.ai.filter((t) => t !== phien.toi.nguoi.ten);
  return !khac.length ? `Chỉ mình ${anh()}` : `Cùng ${khac[0]}${khac.length === 2 ? ` và ${khac[1]}` : khac.length > 2 ? ` và ${khac.length - 1} người` : ""}`;
}

// Ai cũng có một trợ lý tên "Của tôi": chỗ nào bày trợ lý của nhiều người thì tên kèm người dùng
export const tenKem = (ten, ai = []) => (ai.length ? `${ten} (${ai.length > 2 ? `${ai[0]} và ${ai.length - 1} người` : ai.join(", ")})` : ten);

// ve(): các trợ lý vừa đổi. datSo({mã: số}): số việc đang chờ người này ở từng trợ lý. khac(): tổng ở các trợ lý không mở
export function taoChoDoi() {
  let so = {};
  const tongKhac = () => phien.toi.bo_nao.reduce((t, b) => t + (b.ma === phien.boNao ? 0 : so[b.ma] || 0), 0);
  const menu = h("div", { class: "menu-tl", id: "menu-tl", popover: "auto", role: "dialog", "aria-label": "Các trợ lý", onclick: (e) => { if (e.target.closest("a, button")) menu.hidePopover(); } });
  const nut = h("button", { type: "button", class: "nut-tl", popovertarget: "menu-tl", "aria-haspopup": "dialog", "aria-expanded": "false" });
  menu.addEventListener("beforetoggle", (e) => { if (e.newState !== "open") return; const b = nut.getBoundingClientRect(); menu.style.left = Math.max(8, b.left) + "px"; menu.style.top = b.bottom + 4 + "px"; });
  menu.addEventListener("toggle", (e) => { const mo = e.newState === "open", dau = mo && menu.querySelector("[aria-pressed=true], button"); nut.setAttribute("aria-expanded", String(mo)); if (dau) conTroVao(dau); });

  const dong = (b) => {
    const dang = b.ma === phien.boNao, cho = so[b.ma];
    return h("button", { type: "button", class: "tl-dong", "aria-pressed": String(dang), onclick: () => { if (!dang) phien.doiNao(b.ma); } }, matTroLy(b, 32),
      h("span", { class: "tl-chu" }, h("strong", {}, b.ten), h("small", {}, nhanKhach(b), h("span", {}, aiDung(b)))),
      cho > 0 && h("span", { class: "tl-so", title: `${cho} việc đang chờ ${anh()}` }, String(cho), h("span", { class: "an-mat" }, ` việc đang chờ ${anh()}`)), dang && bieu("xong", 16));
  };
  function ve() {
    const ds = phien.toi.bo_nao, b = troLyDang(), khac = tongKhac();
    nut.title = khac ? `${b.ten}. ${khac} việc đang chờ ${anh()} ở trợ lý khác` : b.ten;
    nut.setAttribute("aria-label", `Trợ lý ${nut.title}`);
    nut.replaceChildren(...[matTroLy(b, 28), h("span", { class: "tl-chu" }, h("strong", {}, b.ten), (ds.length > 1 || b.ai.length > 1 || b.loai === "khach") && h("small", {}, nhanKhach(b) || aiDung(b))),
      khac > 0 && h("span", { class: "tl-so" }, String(khac)), bieu("mui_xuong", 16)].filter(Boolean));
    menu.replaceChildren(...(ds.length > 1 ? [h("div", { class: "tl-ds", role: "group", "aria-label": "Đổi trợ lý" }, ds.map(dong))] : []),
      h("nav", { class: ds.length > 1 ? "tl-them" : null, "aria-label": "Thêm và sửa" }, h("button", { type: "button", class: "muc", onclick: () => taoTroLy() }, bieu("them", 18), h("span", {}, "Tạo trợ lý")), h("a", { class: "muc", href: "#/tro-ly" }, bieu("tai_khoan", 18), h("span", {}, "Sửa, cất, xoá trợ lý này"))));
  }
  ve();
  return { el: h("div", { class: "cho-tl" }, nut, menu), ve, khac: tongKhac, datSo(moi) { if (JSON.stringify(moi) === JSON.stringify(so)) return; so = moi; ve(); } };
}
