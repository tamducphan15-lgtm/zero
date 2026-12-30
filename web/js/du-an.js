// Dự án trên thanh bên: một dòng gập, mở ra là danh sách dự án; và hộp đưa một cuộc vào dự án. Trang của dự án ở mang/du_an.js.
import { h, bieu, NET, nut, nutHinh, hop, bao, baoLoi } from "./dom.js";
import { goi, lay } from "./goi.js";
import { laMoi } from "./mang-viec.js";

export const hinhDuAn = (d, co = 17) => bieu(NET[d.hinh] ? d.hinh : "thu_muc", co);

const KHOA_MO = "zero.du_an_mo"; // mặc định gập, người ta mở thì nhớ
export function oDuAn() {
  const so = h("small"), khung = h("div", { class: "nhom-ds", id: "nhom-du-an" });
  const ten = h("button", { type: "button", class: "nhom-ten", title: "Dự án", "aria-controls": "nhom-du-an", onclick: () => mo(!el.classList.contains("mo"), true) }, bieu("thu_muc", 18), h("span", {}, "Dự án"), so, bieu("mui_ten", 14));
  const el = h("div", { class: "nhom-muc ht-du-an" }, ten, nutHinh("them", "Dự án mới", () => { location.hash = "#/du-an/moi"; }), khung);
  const mo = (co, bam) => { if (bam) localStorage.setItem(KHOA_MO, co ? "1" : ""); el.classList.toggle("mo", co); el.classList.toggle("vua-mo", !!bam && co); ten.setAttribute("aria-expanded", String(co)); };
  mo(!!localStorage.getItem(KHOA_MO));
  let luc = 0, dang = null; // dang: dự án của cuộc đang mở
  const to = () => { for (const a of khung.querySelectorAll("a[data-ma]")) a.dataset.ma === dang ? a.setAttribute("aria-current", "page") : a.removeAttribute("aria-current"); ten.classList.toggle("co-trang", !!dang); };
  const nap = async () => {
    if (Date.now() - luc < 3000) return; luc = Date.now();
    try {
      const { ds } = await lay("/du-an");
      el.hidden = laMoi() && !ds.length; // việc chia theo mảng ở trang Tài liệu, ai còn dự án cũ thì vẫn thấy
      so.textContent = ds.length || "";
      khung.replaceChildren(...(ds.length ? ds.map((d) => h("a", { class: "muc", href: "#/tro-chuyen/da." + d.ma, title: d.ten, "data-ma": String(d.ma) }, hinhDuAn(d, 18), h("span", {}, d.ten), h("small", {}, d.so_cuoc || ""))) : [h("a", { class: "muc", href: "#/du-an/moi" }, bieu("them", 18), h("span", {}, "Dự án mới"))]));
      to();
    } catch { /* danh sách cuộc đã báo lỗi mạng */ }
  };
  return { el, nap, chon(ma) { dang = ma ? String(ma) : null; to(); } };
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
