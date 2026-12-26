// Trang Dọn bớt công cụ: mỗi câu tốn bao nhiêu chữ, cái nào trùng, mơ hồ, lâu không dùng, bấm là gọn. Và kết quả ca mẫu dưới câu trả lời khi Zero vừa viết một công cụ.
import { h, bieu, NET, nut, khoiLoi, bao, hop } from "../dom.js";
import { goi, lay } from "../goi.js";
import { bam, mo } from "./ky_nang.js";
import { anh } from "../xung-ho.js";

NET.ra_soat = "M3 6h11M3 12h7M3 18h7M14 15a3 3 0 1 0 6 0 3 3 0 0 0-6 0ZM19.2 17.2 22 20";
const so = (n) => n.toLocaleString("vi-VN"), LOAI = { lau: "Lâu không dùng", trung: "Trùng nhau", mo_ho: "Mô tả mơ hồ" };

async function ve(goc) {
  const than = h("div", { class: "ds-the" });
  goc.append(h("a", { class: "nut-chu cg-ve", href: "#/ung-dung" }, bieu("mui_ten", 14), "Về Ứng dụng"), than);
  const giau = async (d, v) => { await goi("POST", "/bo-cong-cu/giau", { ung_dung: d.ung_dung, ten: d.ten, giau: v }); await nap(); };
  const xongGiau = (d) => bao(d.ten.length > 1 ? `Đã giấu ${d.ten.length} công cụ.` : "Đã giấu.", { hoanTac: () => giau(d, false) });
  async function moTa(d) {
    const r = await goi("POST", "/bo-cong-cu/mo-ta", { ung_dung: d.ung_dung, ten: d.ten[0] }), o = h("textarea", { rows: "5", value: r.mo_ta, "aria-label": "Mô tả mới" });
    const x = hop("Mô tả mới cho " + d.ten[0], h("p", { class: "nho" }, "Chỉ Zero đọc câu này để quyết định lúc nào gọi. Sửa lại nếu chưa đúng."), o, h("div", { class: "hang cuoi" }, nut("Dùng mô tả này", bam(async () => { await goi("PATCH", "/bo-cong-cu/mo-ta", { ung_dung: d.ung_dung, ten: d.ten[0], mo_ta: o.value }); x.close(); await nap(); bao("Đã đổi mô tả."); }), { kieu: "nut-xac-nhan" })));
  }
  function nutCho(d) {
    if (d.nut === "sua") return h("a", { class: "nut", href: "#/ky-nang/" + encodeURIComponent(d.ky_nang) }, "Sửa");
    if (d.nut === "giau") return nut(d.ten.length > 1 ? `Giấu ${d.ten.length} cái chưa dùng` : `Giấu ở ${d.ten_nut}`, bam(async () => { await giau(d, true); xongGiau(d); }));
    if (d.nut === "mo_ta") return [nut("Zero viết lại", bam(() => moTa(d))), nut("Giấu", bam(async () => { await giau(d, true); xongGiau(d); }), { kieu: "nut-chu" })];
    const duong = d.ky_nang ? "/ky-nang/" + d.ky_nang : "/ket-noi/" + d.ung_dung, dat = async (bat) => { await goi("PATCH", duong, { bat }); await nap(); };
    return nut(d.ten_nut ? `Tắt ${d.ten_nut}` : "Tắt", bam(async () => { await dat(false); bao("Đã tắt.", { hoanTac: () => dat(true) }); }));
  }
  async function nap() {
    let r;
    try { r = await lay("/bo-cong-cu"); } catch (e) { than.replaceChildren(khoiLoi(e, nap)); return; }
    than.replaceChildren(h("section", { class: "the-kinh khoi" }, h("h2", {}, r.dong.length ? `${r.dong.length + r.con} chỗ nên xem` : "Đang gọn, chưa có gì phải làm"), !r.dong.length && h("p", {}, `Khi có ứng dụng hay kỹ năng lâu không dùng, trùng nhau, hoặc dễ bị chọn nhầm, Zero kê ở đây để ${anh()} tắt bớt.`), r.dong.length > 0 && h("ul", { class: "bc-ds" }, r.dong.map((d) => h("li", {}, h("div", {}, h("span", { class: "huy" }, LOAI[d.loai]), h("p", {}, d.chu)), h("div", { class: "hang" }, nutCho(d))))),
      r.con > 0 && h("p", { class: "nho" }, `Còn ${r.con} chỗ nữa, xử lý xong mấy cái trên thì hiện tiếp.`)),
    h("section", { class: "the-kinh" }, mo("Số liệu cho người rành kỹ thuật", h("p", { class: "nho" }, `Trước mỗi câu, model đọc nhiều nhất ${so(r.tong)} chữ cái lời dẫn và mô tả công cụ. Claude chỉ đọc kỹ công cụ của ứng dụng khi cần tới, các model khác thì đọc hết.`),
      h("ul", { class: "bc-chu" }, r.chu.map((c) => h("li", {}, h("span", {}, c.ten), h("span", { class: "nho" }, so(c.chu)), h("i", { style: `width:${Math.max(1, c.chu / r.tong * 100)}%` })))))),
    ...(r.giau.length ? [h("section", { class: "the-kinh" }, mo(`Đang giấu (${r.giau.reduce((t, g) => t + g.ten.length, 0)})`, h("ul", { class: "kn-rac" }, r.giau.map((g) => h("li", {}, h("span", {}, h("strong", {}, g.ten_ung_dung), ": ", g.ten.join(", ")), nut("Hiện lại", bam(() => giau(g, false)), { kieu: "nut-chu" }))))))] : []));
  }
  await nap();
}
export const trang = [{ ma: "ra-cong-cu", ten: "Dọn bớt công cụ", bt: "ra_soat", trong: "ung-dung", an: true, timRa: true, thu: 98, chiChu: true, tu: "rà công cụ tắt ứng dụng kỹ năng ít dùng", ta: "Ứng dụng, kỹ năng ít dùng hay trùng nhau: tắt bớt thì Zero chọn đúng hơn. Lúc nào cũng bật lại được.", ve }];

// ---------- ca mẫu của công cụ Zero vừa viết ----------
export function duoiTin(tin) {
  const cac = tin.trang_thai !== "dang" && tin.mang?.ca_thu;
  if (!cac?.length) return null;
  return h("div", {}, cac.map((c) => { const chay = c.ca.filter((x) => x.dat != null), dung = chay.filter((x) => x.dat).length;
    return h("div", { class: "bc-ca" }, mo(`${c.ten}: câu thử đúng ${dung} trên ${chay.length}`, h("ul", { class: "kn-tep-ds" }, c.ca.map((x) => h("li", {}, h("span", { class: "huy " + (x.dat ? "tot" : x.dat == null ? "" : "loi") }, x.dat ? "Đúng" : x.dat == null ? "Không chạy" : "Sai"), " ", Object.entries(x.vao).map(([a, b]) => `${a.replaceAll("_", " ")}: ${b === true ? "có" : b === false ? "không" : b}`).join(", ") || x.viec, h("div", { class: "nho nhieu-dong" }, x.ra))))));
  }));
}
