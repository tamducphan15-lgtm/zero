// Chọn một thư mục trên máy chạy Zero.
import { h, bieu, nut, hop, khoiLoi } from "./dom.js";
import { lay } from "./goi.js";

// Đi từng thư mục bằng cách bấm, hoặc dán đường dẫn. xong(đường dẫn) ném lỗi thì hộp còn mở để chọn lại.
export function chonThuMuc(tieuDe, nhan, xong) {
  const o = h("input", { type: "text", "aria-label": "Đường dẫn", placeholder: "Dán đường dẫn, hoặc bấm chọn ở dưới", spellcheck: "false", onkeydown: (e) => { if (e.key === "Enter") { e.preventDefault(); xem(o.value); } } });
  const ds = h("div", { class: "tm-ds" }), loi = h("div");
  const chon = nut(nhan, async () => {
    chon.disabled = true; loi.replaceChildren();
    try { await xong(o.value.trim()); d.close(); } catch (e) { loi.replaceChildren(khoiLoi(e)); }
    chon.disabled = false;
  }, { kieu: "nut-xac-nhan" });
  async function xem(duong) {
    loi.replaceChildren();
    try {
      const r = await lay("/thu-muc?duong=" + encodeURIComponent(duong));
      o.value = r.duong; chon.disabled = !r.duong;
      ds.replaceChildren(...[r.cha !== null && h("button", { type: "button", class: "tm-dong", onclick: () => xem(r.cha) }, bieu("len", 16), "Lên một cấp"),
        ...r.con.map((c) => h("button", { type: "button", class: "tm-dong", onclick: () => xem(c.duong) }, bieu("thu_muc", 16), h("span", {}, c.ten)))].filter(Boolean));
      if (!r.con.length) ds.append(h("p", { class: "nho" }, "Trong này không có thư mục con nào."));
      ds.scrollTop = 0;
    } catch (e) { loi.replaceChildren(khoiLoi(e)); }
  }
  const d = hop(tieuDe, h("div", { class: "khoi" }, h("div", { class: "hang-lien" }, o, nut("Mở", () => xem(o.value))), ds, loi, h("div", { class: "hang cuoi" }, nut("Thôi", () => d.close()), chon)));
  xem("");
}
