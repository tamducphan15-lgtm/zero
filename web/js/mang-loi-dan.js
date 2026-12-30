// Mang lời dặn từ ChatGPT, Claude sang trang Quy định: chép câu hỏi sang bên kia, dán kết quả về, tích dòng nào giữ. Phần tách và ghi ở zero/mang/mang_loi_dan.py.
import { h, bao, baoLoi, bieuMau, chepChu, hop, nut, oNhap } from "./dom.js";
import { goi } from "./goi.js";

const CAU_HOI = "Kể lại mọi điều tôi đã dặn bạn và mọi điều bạn đang nhớ về tôi: cách xưng hô, cách trình bày, công việc của tôi, điều phải làm, điều phải tránh. Viết tiếng Việt, mỗi điều một dòng, đầu dòng là dấu gạch. Không gộp, không thêm điều tôi chưa nói.";

// xong(): vẽ lại trang Quy định sau khi ghi
export function mangSang(xong) {
  const o = h("textarea", { rows: "8", required: true, maxlength: "60000", placeholder: "- Xưng em, gọi tôi là chị\n- Giá luôn viết đủ số, ví dụ 1.250.000 đ", "data-loi": "Dán phần chép từ bên kia vào đây." });
  const chep = nut("Chép câu hỏi", () => chepChu(CAU_HOI, chep), { bt: "chep" });
  const d = hop("Mang lời dặn sang Zero", bieuMau([
    h("div", { class: "mld-buoc" }, h("p", {}, "1. Chép câu này, gửi cho ChatGPT hay Claude."), h("blockquote", {}, CAU_HOI), h("div", { class: "hang" }, chep)),
    oNhap("2. Dán câu trả lời của bên đó vào đây", o, "Có sẵn lời dặn chép từ phần cài đặt bên đó thì dán thẳng cũng được."),
  ], "Tách thành từng dòng", async () => {
    const ds = await goi("POST", "/quy-dinh/tach", { chu: o.value });
    if (!ds.length) throw { loi: "Zero không thấy lời dặn nào trong đoạn này.", cach_sua: "Dán lại, mỗi điều một dòng." };
    d.close(); chonDong(ds, xong);
  }, nut("Thôi", () => d.close())));
  d.classList.add("mld");
}

function chonDong(ds, xong) {
  const moi = ds.filter((x) => !x.da_co), o = moi.map(() => h("input", { type: "checkbox", onchange: () => dem() }));
  const het = nut("Chọn hết", () => { const bat = o.some((x) => !x.checked); o.forEach((x) => { x.checked = bat; }); dem(); }, { kieu: "nut-chu" });
  if (!moi.length) return void hop("Trợ lý đã có đủ", h("p", {}, "Mọi dòng vừa dán đều đã nằm trong quy định."));
  const d = hop("Giữ dòng nào?", bieuMau([
    h("p", { class: "nho" }, "Dòng được tích thành quy định, Zero theo trong mọi việc. Dòng nào không còn đúng thì để trống."),
    h("div", { class: "hang" }, het),
    h("div", { class: "mld-ds", role: "group", "aria-label": "Lời dặn vừa tách" }, moi.map((x, i) => h("label", { class: "o-chon" }, o[i], h("span", {}, x.chu)))),
    moi.length < ds.length && h("p", { class: "nho" }, `${ds.length - moi.length} dòng đã có sẵn trong quy định nên không kể ở đây.`),
  ], "Ghi", async () => {
    const cac = moi.filter((_, i) => o[i].checked).map((x) => x.chu);
    await goi("POST", "/quy-dinh/nhieu", { cac });
    d.close(); bao(`Đã ghi ${cac.length} quy định. Zero theo từ câu kế tiếp.`);
    await xong().catch(baoLoi);
  }, nut("Thôi", () => d.close())));
  const ghi = d.querySelector(".nut-xac-nhan");
  function dem() { const n = o.filter((x) => x.checked).length; ghi.textContent = n ? `Ghi ${n} dòng` : "Ghi"; ghi.disabled = !n; het.textContent = n === o.length ? "Bỏ chọn hết" : "Chọn hết"; }
  d.classList.add("mld"); dem();
}
