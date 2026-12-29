// Dưới câu trả lời vừa đặt việc: thẻ nhỏ của đúng việc đó, xem, sửa giờ, tắt ngay tại chỗ.
import { h, bieu, nut, bieuMau, bao, baoLoi } from "../dom.js";
import { goi, lay } from "../goi.js";
import { boQua, oLich } from "../viec.js";

export function duoiTin(tin) {
  const cac = tin.trang_thai !== "dang" && tin.mang?.viec;
  if (!cac?.length) return null;
  const el = h("div");
  lay("/viec").then((ds) => el.append(...cac.map((ma) => ds.find((v) => v.ma === ma)).filter(Boolean).map(theNho))).catch(() => {}); // việc đã xoá thì không còn thẻ
  return el;
}

function theNho(v) {
  const o = h("div", { class: "da-nho bv-the" }), lap = !["mot_lan", "lam_ngay"].includes(v.lich.kieu);
  const lam = (viec, giu) => async (e) => { const b = e.currentTarget; b.disabled = true; try { await viec(b); if (!giu) b.disabled = false; } catch (x) { b.disabled = false; baoLoi(x); } };
  const doi = async (t) => { v = await goi("PATCH", "/viec/" + v.ma, t); ve(); };
  function ve() {
    const gio = v.lich.kieu === "lam_ngay" ? "Zero đang làm nền, xong báo ở chuông" : [v.lich_chu, v.lan_toi_chu && lap && `lần tới ${v.lan_toi_chu}${v.le ? `, đúng ${v.le}` : ""}`].filter(Boolean).join(", ");
    o.replaceChildren(h("div", { class: "hang" }, bieu("viec", 16), h("span", {}, h("strong", {}, v.ten), ": ", v.bat || v.lich.kieu === "lam_ngay" ? gio : lap ? "đang tắt" : "đã chạy xong", "."),
      h("a", { class: "nut-chu", href: "#/viec/" + v.ma }, "Xem"), v.lich.kieu !== "lam_ngay" && nut("Sửa giờ", sua, { kieu: "nut-chu" }),
      lap && v.bat && v.lan_toi && nut("Bỏ qua lần tới", lam(async () => { v = await boQua(v, (x) => { v = x; ve(); }); ve(); }), { kieu: "nut-chu" }),
      lap && v.kieu === "lam" && nut("Làm thử ngay", lam(async (b) => { await goi("POST", `/viec/${v.ma}/chay`); b.replaceChildren("Đang làm thử, xong báo ở chuông"); }, true), { kieu: "nut-chu" }),
      lap && nut(v.bat ? "Tắt" : "Bật lại", async (e) => { const b = e.currentTarget; b.disabled = true; try { await doi({ bat: !v.bat }); } catch (x) { b.disabled = false; baoLoi(x); } }, { kieu: "nut-chu" })));
  }
  function sua() {
    const l = oLich(v.lich);
    o.replaceChildren(bieuMau([h("strong", {}, v.ten), l.oKhi, l.than, l.ghi], "Lưu", async () => { await doi({ lich: l.doc() }); bao(`Đã lưu. Lần tới: ${v.lan_toi_chu || "khi có tin"}.`); }, nut("Thôi", ve)));
  }
  ve();
  return o;
}
