// Hai khối ở Cài đặt: hỏi trước khi đổi tài liệu gốc, và những trang web đã cho Zero đọc trong từng cuộc.
import { h, nut, congTac, khoiLoi, bao, baoLoi } from "../dom.js";
import { goi, lay, phien, laQuanLy } from "../goi.js";
import { ngayGio } from "../ngay-gio.js";

const khoi = (duong, ve) => {
  const o = h("div", { class: "khoi" });
  const nap = () => lay(duong).then((r) => o.replaceChildren(...[].concat(ve(r, nap)).filter(Boolean)), (e) => o.replaceChildren(khoiLoi(e, nap)));
  nap();
  return o;
};

const veGoc = () => khoi("/an-toan", (r) => {
  const o = congTac(r.hoi_goc, "Hỏi trước khi đổi tài liệu gốc", (bat) => goi("PUT", "/an-toan", { hoi_goc: bat }));
  o.disabled = !laQuanLy();
  return [h("div", { class: "ud-dau" }, h("p", {}, "Hỏi trước khi đổi tài liệu gốc"), o),
    h("p", { class: "nho" }, `Tài liệu gốc là tệp nằm trong thư mục _du-lieu của ${phien.toi.bo_nao.find((b) => b.ma === phien.boNao)?.ten || "trợ lý này"}. Zero đọc và chép ra thì không hỏi. Sửa, đổi tên, dời hay xoá thì hiện thẻ kể rõ đổi gì, bấm rồi mới làm.`),
    o.disabled && h("p", { class: "nho" }, "Chỉ Chủ và Quản lý đổi được mục này.")];
});

const veTrang = () => khoi("/an-toan/trang", (ds, nap) => [h("p", { class: "nho" }, "Zero đọc các trang này mà không hỏi lại, chỉ trong đúng cuộc đã cho. Địa chỉ có kèm dữ liệu riêng thì vẫn hỏi."),
  ds.length ? h("ul", { class: "ds-nguoi" }, ds.map((x) => h("li", {}, h("div", {}, h("strong", {}, x.noi), h("p", { class: "nho" }, `Cuộc ${x.ten || "chưa đặt tên"}, ${ngayGio(x.luc)}`)),
    nut("Thu lại", async (e) => { const b = e.currentTarget; b.disabled = true; try { await goi("DELETE", "/an-toan/trang/" + x.ma); bao(`Đã thu lại ${x.noi}.`); await nap(); } catch (loi) { b.disabled = false; baoLoi(loi); } }, { "aria-label": "Thu lại " + x.noi, style: "flex: none" })))) : h("p", {}, "Chưa cho trang nào.")]);

export const caiDat = [{ ten: "Tài liệu gốc", thu: 6, tu: "hỏi trước khi sửa xoá đổi tên bản gốc đồng ý an toàn", ve: veGoc }, { ten: "Trang web đã cho đọc", thu: 7, tu: "quyền mở trang cho phép thu lại địa chỉ web", ve: veTrang }];
