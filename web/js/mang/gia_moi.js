// Nói giá mới một lần: thẻ dưới câu trả lời kể mọi chỗ còn ghi giá, giờ, phí cũ, bấm một lần là đổi hết, bấm lần nữa là về như cũ.
import { h, bieu, nut, baoLoi } from "../dom.js";
import { goi, lay } from "../goi.js";
import { diaTrang } from "../tep/xem.js";
import { anh } from "../xung-ho.js";

const P = "/gia-moi";
const lamNut = (viec) => async (e) => { const b = e.currentTarget; b.disabled = true; try { await viec(); } catch (x) { baoLoi(x); b.disabled = false; } };
const ngayDep = (iso) => iso.split("-").reverse().join("/");
const CU = { gia: "giá cũ", gio: "giờ cũ", phi: "phí cũ" };

// Trước và sau của một chỗ. Phần đổi có dấu gạch và chữ đậm, không chỉ dựa vào màu
const haiBan = (d) => h("div", { class: "gm-hai" },
  h("p", {}, h("span", { class: "nho" }, "Trước"), h("span", {}, d.truoc, h("del", {}, d.cu), d.sau)),
  h("p", {}, h("span", { class: "nho" }, "Sau"), h("span", {}, d.truoc, h("strong", {}, d.moi), d.sau)));

// Một chỗ: tên, nằm ở đâu, bấm vào là thấy trước và sau. `tich` trống là chỉ để xem
export function motCho(x, tich) {
  const cho = [...new Set(x.dong.map((d) => d.cho).filter(Boolean))], noi = [cho.length > 2 ? `${cho.length} chỗ trong tệp` : cho.join("; "), x.ngo, x.tay, x.bot && !x.tay && "bot đang đọc"].filter(Boolean).join(" · ");
  return h("li", { class: "gm-cho" }, tich, h("details", {}, h("summary", {}, bieu("mui_ten", 14), h("span", {}, h("strong", {}, x.ten), noi && h("span", { class: "nho" }, noi))), x.dong.map(haiBan),
    x.duong && h("a", { class: "nut-chu", href: diaTrang(x.duong) }, "Mở tệp")));
}

export async function veGiaMoi(o, tin) {
  let r = await lay(`${P}?tin=${encodeURIComponent(tin)}`);
  const bo = new Set(), them = new Set(); // chỗ đã bỏ tích, chỗ chưa chắc mà người tự tích
  const chon = () => r.cho.filter((x) => !x.tay && (x.san ? !bo.has(x.khoa) : them.has(x.khoa)));
  const ve = (moi) => {
    r = moi;
    const hoi = r.doi.find((d) => d.chon.length), doi = r.doi.filter((d) => !d.chon.length), sua = r.cho.filter((x) => !x.tay), chac = sua.filter((x) => x.san), ngo = sua.filter((x) => !x.san), tay = r.cho.filter((x) => x.tay);
    if (!r.da && !hoi && !r.cho.length) return o.replaceChildren();
    const loai = new Set(doi.map((d) => d.loai)), cu = loai.size === 1 ? CU[[...loai][0]] : "số cũ", tuTaiLieu = doi.length && doi.every((d) => d.nguon === "wiki");
    const the = h("section", { class: "the-kinh khoi gm", "aria-label": "Đổi giá mọi nơi" });
    if (r.da) the.append(daDoi(r.da));
    if (doi.length && r.cho.length) {
      const dongDoi = doi.map((d) => h("span", { class: doi.length > 1 ? "gm-mot" : "" }, d.nhan, " ", d.cu && h("span", { class: "gm-cu" }, d.cu), d.cu && " thành ", h("strong", {}, d.moi)));
      const dem = chac.length ? `${r.da ? "Vẫn còn" : "Còn"} ghi ${cu} ở ${chac.length} chỗ` : `Có ${r.cho.length} chỗ cần ${anh()} xem`;
      the.append(h("div", { class: "gm-dau" }, h("h3", {}, tuTaiLieu && (doi.length > 1 ? h("span", { class: "gm-mot" }, "Tài liệu mới ghi khác:") : "Tài liệu mới: "), dongDoi), h("p", { class: "nho" }, dem)));
      const hen = doi.find((d) => d.tu || d.ngay);
      if (hen) the.append(h("p", { class: "nhac nho" }, bieu("thong_tin", 15), h("span", {}, hen.tu ? `Tính từ ngày ${ngayDep(hen.tu)}. Bấm bây giờ là bot báo giá mới ngay từ hôm nay.` : `Nghe như tính từ ${hen.ngay}. Bấm bây giờ là bot báo giá mới ngay từ hôm nay.`)));
      const nutDoi = nut("", lamNut(async () => ve(await goi("POST", P, { tin, cho: chon().map((x) => x.khoa) }))), { kieu: hen ? "" : "nut-xac-nhan" });
      const demLai = () => { const n = chon().length; nutDoi.lastChild.data = !n ? "Chưa chọn chỗ nào" : hen ? `Đổi ngay ${n} chỗ` : n === sua.length && n > 1 ? `Đổi cả ${n} chỗ` : n === 1 ? "Đổi chỗ này" : `Đổi ${n} chỗ đã chọn`; nutDoi.disabled = !n; };
      const dong = (x) => motCho(x, h("input", { type: "checkbox", checked: x.san ? !bo.has(x.khoa) : them.has(x.khoa), "aria-label": `Đổi ở ${x.ten}`, onchange: (e) => { const [tap, co] = x.san ? [bo, !e.currentTarget.checked] : [them, e.currentTarget.checked]; tap[co ? "add" : "delete"](x.khoa); demLai(); } }));
      if (chac.length) the.append(h("ul", { class: "gm-ds" }, chac.map(dong)));
      if (ngo.length) the.append(h("p", { class: "nho" }, `Chưa chắc là cùng một thứ, ${anh()} xem rồi tích nếu đúng:`), h("ul", { class: "gm-ds" }, ngo.map(dong)));
      if (tay.length) the.append(h("p", { class: "nho" }, `Chỗ này ${anh()} phải tự sửa, Zero không đụng được:`), h("ul", { class: "gm-ds" }, tay.map((x) => motCho(x))));
      if (sua.length) the.append(h("div", { class: "hang" }, nutDoi, donGiu(r.don, cu))), demLai();
    } else if (r.da && r.don) the.append(donGiu(r.don, cu));
    if (hoi) the.append(h("div", { class: "khoi gm-co" }, h("p", {}, h("strong", {}, `${hoi.nhan} đang có ${hoi.chon.length} giá theo cỡ. ${hoi.moi} là cỡ nào?`)),
      h("div", { class: "hang" }, hoi.chon.map((c) => nut(`${c.ten.charAt(0).toUpperCase()}${c.ten.slice(1)}, đang ${c.cu}`, lamNut(async () => ve(await goi("POST", P + "/co", { tin, ten: hoi.ten, co: c.co }))))))));
    o.replaceChildren(the);
  };
  const donGiu = (n, cu) => n > 0 && h("span", { class: "nho" }, `${n} đơn đã báo ${cu}, giữ nguyên.`);
  const daDoi = (d) => h("div", { class: "khoi gm-da" }, h("div", { class: "hang" }, bieu("xong", 17), h("p", {}, h("strong", {}, `Đã đổi ${d.cho.length} chỗ. `), d.doi.map((x) => `${x.nhan} ${x.moi}`).join("; "), "."),
    nut("Lấy lại", lamNut(async () => { await goi("POST", P + "/lay-lai", { ma: d.ma }); bo.clear(); ve(await lay(`${P}?tin=${encodeURIComponent(tin)}`)); }), { kieu: "nut-chu" })),
    h("details", { class: "nho" }, h("summary", {}, "Đã đổi ở đâu"), h("ul", { class: "gm-ds" }, d.cho.map((x) => motCho(x)))));
  ve(r);
  return r;
}

export function duoiTin(tin) {
  if (!tin.mang?.gia_moi || tin.mang.wiki) return null; // câu có ghi Wiki thì phiếu chốt vẽ thẻ này, để hai thứ đứng cạnh nhau
  const o = h("div", { "aria-live": "polite", class: "khoi" });
  setTimeout(() => veGiaMoi(o, tin.ma).catch(() => {}), 20); // dòng phụ, hỏng thì câu trả lời vẫn đủ
  return o;
}
