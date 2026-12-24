// Dự án ở cột các cuộc: danh sách dự án, và hộp đưa một cuộc vào dự án. Trang của dự án ở mang/du_an.js.
import { h, bieu, NET, nut, nutHinh, hop, bao, baoLoi } from "./dom.js";
import { goi, lay } from "./goi.js";

export const hinhDuAn = (d, co = 17) => bieu(NET[d.hinh] ? d.hinh : "thu_muc", co);

export function oDuAn() {
  const ul = h("ul", {}), el = h("section", { class: "ht-du-an", "aria-label": "Dự án" }, h("h3", {}, "Dự án", nutHinh("them", "Dự án mới", () => { location.hash = "#/du-an/moi"; })), ul);
  let luc = 0;
  const nap = async () => {
    luc = Date.now();
    try { const { ds } = await lay("/du-an"); ul.replaceChildren(...ds.map((d) => h("li", {}, h("a", { href: "#/tro-chuyen/da." + d.ma, title: d.ten }, hinhDuAn(d), h("span", {}, d.ten), h("small", {}, d.so_cuoc || ""))))); } catch { /* cột cuộc đã báo lỗi mạng */ }
  };
  return { el, hien(co) { el.hidden = !co; if (co && Date.now() - luc > 3000) nap(); } };
}

export async function chuyenDuAn(c, xong) {
  let ds;
  try { ({ ds } = await lay("/du-an")); } catch (e) { return baoLoi(e); }
  const chon = (d) => async () => {
    try { await goi("POST", "/du-an/chuyen", { cuoc: c.ma, du_an: d?.ma || "" }); } catch (e) { return baoLoi(e); }
    x.close(); xong(); bao(d ? `Đã đưa vào dự án ${d.ten}.` : "Đã đưa ra khỏi dự án.");
  };
  const x = hop("Đưa vào dự án", ds.length ? h("div", { class: "ds-gan" }, ds.map((d) => h("button", { type: "button", class: "cg-mo cg-chon", disabled: d.ma === c.du_an, onclick: chon(d) }, hinhDuAn(d, 20), h("span", {}, h("strong", {}, d.ten), d.nguoi.length > 1 && h("span", { class: "nho" }, " " + d.nguoi.map((n) => n.ten).join(", ") + " sẽ đọc được cuộc này"))))) : h("p", {}, "Chưa có dự án nào."),
    h("div", { class: "hang cuoi" }, c.du_an && nut("Đưa ra khỏi dự án", chon(null)), h("a", { class: "nut", href: "#/du-an/moi", onclick: () => x.close() }, "Dự án mới")));
}
