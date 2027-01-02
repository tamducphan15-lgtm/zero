// Người ở trong từng ứng dụng, mỗi người một mức. Danh sách nằm ở chính ứng dụng đó; một người thì mở được ngay từ thẻ gửi hay dưới câu trả lời.
import { h, nut, bao, baoLoi, hop, khopTim } from "./dom.js";
import { goi, lay } from "./goi.js";
import { anh, Anh } from "./xung-ho.js";

const MUC = [["doc", "Chỉ đọc", "không gửi"], ["de_xuat", "Đề xuất", "hỏi trước"], ["toan_quyen", "Toàn quyền", "gửi luôn"]];
const LAM = { doc: () => "không bao giờ gửi", de_xuat: () => `soạn sẵn, ${anh()} bấm mới gửi`, toan_quyen: () => `${anh()} nhờ là gửi luôn, không hỏi`, "": () => "chưa chọn riêng, đang theo mức của cả ứng dụng" };
const dat = (d, muc) => goi("PATCH", "/nguoi-quen", { ung: d.ung, khoa: d.khoa, muc, hien: d.hien || d.ten, ten: d.hien ? d.ten : "" });
let so = 0;

// Một dòng: tên và ba mức. Bấm lại mức đang chọn là trả về mức chung
export function dongNguoi(d, doi = () => {}) {
  const ten = "nq-" + ++so, nghia = h("span", { class: "nho nq-nghia" });
  const o = MUC.map(([ma, chu, la]) => h("label", {}, h("input", { type: "radio", name: ten, value: ma, onclick: () => d.muc === ma && chon(""), onchange: () => chon(ma) }), h("span", {}, h("span", {}, chu), h("small", {}, la))));
  const ve = () => { for (const l of o) l.firstChild.checked = l.firstChild.value === d.muc; nghia.textContent = LAM[d.muc](); };
  async function chon(ma) {
    const truoc = d.muc;
    try {
      d = { ...d, ...(await dat(d, ma)) }; ve(); doi(d);
      bao(`${d.ten} ở ${d.ten_ung}: ${LAM[ma]()}.`, { hoanTac: async () => { d = { ...d, ...(await dat(d, truoc)) }; ve(); doi(d); } });
    } catch (e) { ve(); baoLoi(e); }
  }
  ve();
  return h("li", { class: "nq-dong" }, h("div", { class: "nq-ten" }, h("strong", {}, d.ten), d.hien && h("span", { class: "nho" }, d.hien), nghia),
    h("div", { class: "chon-tong nq-muc", role: "radiogroup", "aria-label": `Zero được gửi cho ${d.ten} tới đâu` }, o));
}

// Danh sách người ở trang của một ứng dụng
export function khoiNguoi(k) {
  const goc = h("div", { class: "ud-muc nq-khoi", hidden: true }), VAI = 6;
  lay("/nguoi-quen?ung=" + encodeURIComponent(k.ma)).then((ds) => {
    if (!ds.length) return;
    const than = h("ul", { class: "nq-ds" }), oTim = h("input", { type: "search", placeholder: "Tìm tên", "aria-label": "Tìm người trong " + k.ten, oninput: () => ve() }), them = nut(`Xem cả ${ds.length} người`, () => { het = true; ve(); }, { kieu: "nut-chu" });
    let het = ds.length <= VAI;
    const ve = () => { const tu = oTim.value.trim(), co = ds.filter((d) => khopTim(d.ten + " " + d.hien, tu)); than.replaceChildren(...(het || tu ? co : co.slice(0, VAI)).map((d) => dongNguoi(d, (m) => Object.assign(d, m)))); them.hidden = het || Boolean(tu); };
    ve();
    goc.append(h("span", { class: "gd-nhan" }, `Riêng từng người ở ${k.ten}`), ...[ds.length > VAI && oTim, than, them].filter(Boolean));
    goc.hidden = false;
  }).catch(baoLoi);
  return goc;
}

export const moNguoi = (d, doi) => hop(`Zero được gửi tới đâu ở ${d.ten_ung}`, h("ul", { class: "nq-ds" }, dongNguoi(d, doi)), h("p", { class: "nho" }, `Mức nào thì Zero cũng hỏi ${anh()} khi xoá hẳn, khi chi tiền, và khi chưa rõ gửi tới ai.`));

// Dưới câu trả lời: vừa tự gửi thì nói ra và cho đổi ý; lần nào cũng bấm gửi mà không sửa thì mời cho gửi luôn
export function duoiGui(d) {
  const el = h("section", { class: "nq-moi", "aria-label": `Gửi cho ${d.ten}` });
  const xong = (r) => el.replaceChildren(h("p", { class: "nho", role: "status" }, `${r.ten} ở ${r.ten_ung}: ${LAM[r.muc]()}.`), nut("Đổi", () => moNguoi(r, xong), { kieu: "nut-chu" }));
  const bam = (muc) => async () => { try { xong(await dat(d, muc)); } catch (e) { baoLoi(e); } };
  if (d.tu_gui) el.append(h("p", { class: "nho" }, d.muc === "toan_quyen" ? `Zero tự gửi vì ${anh()} đã cho gửi luôn cho ${d.ten} ở ${d.ten_ung}.` : `Zero tự gửi vì ${d.ten_ung} đang ở Toàn quyền.`), nut(`Từ giờ hỏi lại với ${d.ten}`, bam("de_xuat"), { kieu: "nut-chu" }));
  else el.append(h("p", {}, `${Anh()} đã bấm gửi cho ${d.ten} ở ${d.ten_ung} ${d.lan} lần liền mà không sửa chữ nào. Từ nay để Zero tự gửi nhé?`), h("div", { class: "hang" }, nut("Ừ, cứ gửi luôn", bam("toan_quyen")), nut("Không, cứ hỏi tôi", bam("de_xuat"))));
  return el;
}
