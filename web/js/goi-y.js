// Màn chào của một cuộc mới, "Bàn sáng nay". Trên ô soạn là lời chào theo buổi và một dòng kể Zero đã làm gì lúc người ta vắng.
// Dưới ô soạn là hàng viên bấm là có sẵn chữ, rồi ba thẻ sống: cần bấm, khách đang đợi, hôm nay của mình. Số lấy ở /api/ban-sang (zero/mang/ban_sang.py).
import { h, bieu, nut, nutHinh, thuong, bieuMau, oNhap, oMatKhau, hop, bao, baoLoi, gonTen } from "./dom.js";
import { goi, lay, phien } from "./goi.js";
import { veThe } from "./tin.js";
import { matTrung } from "./linh-vat/mat.js";
import { theNo } from "./linh-vat/no.js";
import { anh, doiToi, xungTen } from "./xung-ho.js";
import { ngayGio } from "./ngay-gio.js";
import { dsBatDau, tatBatDau } from "./bat-dau.js";
import { moiDoi } from "./cho-tai-lieu.js";

// [chữ trên viên, câu vào ô soạn, hình]
const THEO_UNG_DUNG = [
  [/\b(lich|calendar|event)/, () => ["Lịch tuần này", "Tuần này tôi có lịch gì? Chỉ ra chỗ trùng giờ.", "viec"]],
  [/\b(g?mail|outlook|email)/, () => ["Email cần trả lời", "Hôm nay có email nào cần trả lời? Soạn sẵn câu trả lời cho tôi xem.", "email"]],
  [/\b(pos|ban hang|don hang|orders?|shop|sale|kiot|sapo|haravan)/, (t) => ["Doanh thu tuần này", `Doanh thu tuần này trong ${t} so với tuần trước thế nào, vì sao?`, "do_luong"]],
  [/\b(ads?|quang cao)\b/, () => ["Quảng cáo tuần này", "Quảng cáo tuần này tốn bao nhiêu, mẫu nào nên tắt?", "do_luong"]],
  [/\b(sheets?|excel|bang tinh)/, (t) => ["Bảng tính mới nhất", `Đọc bảng mới nhất trong ${t} rồi tóm tắt số đáng chú ý.`, "do_luong"]],
  [/\b(zalo|telegram|slack|chat|messages?)/, (t) => ["Tin nhắn hôm nay", `Tóm tắt tin nhắn hôm nay trong ${t}, việc nào cần trả lời trước?`, "chat"]],
  [/\b(drive|notion|docs?|tai lieu)/, (t) => ["Tài liệu vừa sửa", `Tìm trong ${t} tài liệu sửa gần đây nhất và tóm tắt.`, "tep"]],
  [/\b(tasks?|todo|viec|jira|trello|asana|linear)/, (t) => ["Việc sắp tới hạn", `Việc nào trong ${t} sắp tới hạn? Xếp theo thứ tự nên làm.`, "viec"]],
];
const GUI_GIA = ["Gửi menu, bảng giá", "Đây là menu, bảng giá của tiệm. Xếp vào đúng mảng việc và ghi làm nguồn giá, để lần sau trả lời đúng.", "tep", true]; // true: bấm là mở chỗ chọn tệp, chọn xong mới điền câu
const TIEM = [GUI_GIA,
  ["Kéo khách buổi chiều", "Buổi chiều tiệm vắng khách. Gợi ý ba cách kéo khách, dễ làm và ít tốn tiền.", "bai_hoc"],
  ["Trả lời khách chê", "Có khách chê món nguội và phải đợi lâu. Soạn câu trả lời ngắn, lịch sự.", "chat"],
  ["Lập bảng chi tiêu", "Lập bảng Excel theo dõi chi tiêu tháng này, có sẵn công thức cộng.", "do_luong"]];
const CHUNG = [
  ["Tóm tắt một tệp", "Đọc tệp tôi gửi, tóm tắt và chỉ ra chỗ cần chú ý.", "tep", true],
  ["Lập bảng chi tiêu", "Lập bảng Excel theo dõi chi tiêu tháng này, có sẵn công thức cộng.", "do_luong"],
  ["Soạn tin dời hẹn", "Soạn tin nhắn ngắn, lịch sự để dời lịch hẹn sang ngày khác.", "sua"],
  ["Xếp việc ngày mai", "Xếp giúp tôi việc ngày mai từ những điều tôi kể.", "viec"],
];

const TOM_TAT = CHUNG[0], CHI_TIEU = CHUNG[1], DOI_HEN = CHUNG[2], NGAY_MAI = CHUNG[3];
// Theo công việc đã chọn (linh-vat/nhan-vat.js, NGHE). Câu đầu luôn là việc làm được ngay với một tệp đang có; `moi` là lời mách ở thẻ chào của người mới
const THEO_NGHE = {
  so_sach: { moi: ["Gửi bảng công nợ hay sổ thu chi, Zero cộng lại và chỉ ra dòng lệch.", "Gửi một bảng"], vien: [["Soát bảng công nợ", "Đọc bảng tôi gửi, cộng lại từng khách, chỉ ra ai quá hạn và dòng nào lệch.", "tep", true], ["Đối chiếu hai bảng", "So hai bảng tôi gửi, chỉ ra dòng lệch và lệch bao nhiêu.", "tep", true], ["Soạn thư nhắc nợ", "Soạn thư nhắc công nợ lịch sự, chừa chỗ điền số tiền và hạn trả.", "email"], CHI_TIEU] },
  van_phong: { vien: [TOM_TAT, ["Soạn công văn", "Soạn một công văn, hỏi tôi gửi cho ai và về việc gì.", "sua"], ["Viết biên bản họp", "Từ ghi chép tôi gửi, viết biên bản họp: đã chốt gì, ai làm, hạn nào.", "tep", true], NGAY_MAI] },
  ban_hang: { tiem: true, vien: [GUI_GIA, ["Soạn báo giá", "Soạn một báo giá ngắn, hỏi tôi khách cần gì và số lượng.", "email"], TIEM[2], ["Kéo khách cũ", "Gợi ý ba cách mời khách cũ quay lại, dễ làm và ít tốn tiền.", "bai_hoc"]] },
  y_te: { vien: [TOM_TAT, ["Viết lời dặn dễ hiểu", "Viết lại lời dặn tôi gửi cho người bệnh dễ hiểu, giữ nguyên thuốc, liều và số.", "sua"], ["Nhắc tái khám", "Soạn tin nhắc tái khám ngắn, ấm áp, chừa chỗ điền ngày giờ.", "chat"], ["Lập lịch trực", "Lập bảng Excel lịch trực tuần, hỏi tôi có mấy người và mấy ca.", "viec"]] },
  day_hoc: { vien: [TOM_TAT, ["Soạn giáo án", "Soạn giáo án một tiết, hỏi tôi lớp nào và bài gì.", "sua"], ["Ra đề kiểm tra", "Từ bài tôi gửi, ra 10 câu hỏi có đáp án, từ dễ tới khó.", "tep", true], ["Thư gửi phụ huynh", "Soạn thư ngắn gửi phụ huynh, hỏi tôi về việc gì.", "email"]] },
  bep: { tiem: true, vien: TIEM },
  ky_thuat: { vien: [TOM_TAT, ["Bảng vật tư", "Lập bảng Excel vật tư có tính thành tiền, hỏi tôi hạng mục nào.", "do_luong"], ["Báo cáo tiến độ", "Từ ghi chép tôi gửi, viết báo cáo tiến độ một trang.", "tep", true], NGAY_MAI] },
  sang_tao: { vien: [["Ý tưởng bài đăng", "Cho năm ý tưởng bài đăng, hỏi tôi về sản phẩm nào và cho ai.", "bai_hoc"], ["Lịch đăng tháng", "Lập bảng Excel lịch đăng bài một tháng.", "viec"], TOM_TAT, DOI_HEN] },
};
const theoNghe = () => THEO_NGHE[window.giaoDien?.dat.nghe] || {};

// Thẻ chào của lần đầu: Zero dùng được chưa, rồi danh sách Bắt đầu. Lời chào thôi hiện khi đóng lại hay đã có cuộc nào, danh sách thì ở lại tới khi làm xong hay tắt.
// chao: còn là lần đầu. chung: trợ lý của tiệm mà người này cũng ở trong
async function theChao(nguoi, nao, dong, { chao, soCuoc, chung, dien }) {
  const viecTep = () => { const { moi, tiem, vien } = theoNghe(); return tiem ? ["Chụp menu hay gửi bảng giá, từ đó Zero trả lời đúng giá của tiệm.", "Gửi bảng giá", GUI_GIA[1]] : moi ? [...moi, vien[0][1]] : ["Gửi một tệp đang làm dở, Zero đọc rồi chỉ ra chỗ cần chú ý.", "Gửi một tệp", TOM_TAT[1]]; };
  const viec = await dsBatDau(soCuoc, viecTep, dien);
  if (!chao && !viec) return null;
  const batDau = "Gõ việc cần nhờ, hoặc thử một việc dưới đây.", dau = h("p", {}, "Zero đã sẵn sàng. " + batDau);
  const loi = !chao ? [] : nguoi.la_chu ? [dau]
    : [dau, chung && h("div", { class: "hang" }, h("p", {}, `${nguoi.ten} cũng dùng chung `, h("strong", {}, chung.ten), ". Khách, đơn và tài liệu của tiệm ở đó."), nut("Mở " + chung.ten, () => phien.doiNao(chung.ma), { kieu: "nut-xac-nhan" })), h("p", {}, nao?.rieng ? `Đây là Zero của riêng ${nguoi.ten}. Người khác không thấy trò chuyện và tài liệu ở đây.` : `Đây là trợ lý dùng chung ${nao?.ten || ""}. Trò chuyện của ${nguoi.ten} vẫn riêng; tài liệu, quy định và khách thì mọi người trong đó cùng thấy.`), h("div", { class: "hang" }, h("p", {}, "Mật khẩu đang dùng do Chủ đặt."), nut("Đổi mật khẩu", hopMatKhau))];
  if (chao && nguoi.la_chu) lay("/model").then(({ may: [m] }) => { dau.textContent = `Zero đã sẵn sàng, đang dùng ${m.chon.find((x) => x.ma && x.ma === m.model)?.ten || m.model || m.ten}. ${batDau}`; }, () => {});
  const o = h("section", { class: "chao-dau", "aria-label": "Bắt đầu" }, loi, viec, nutHinh("dong", "Đóng lời chào", () => { dong(); if (viec) tatBatDau(); o.remove(); }));
  return o;
}

function hopMatKhau() {
  const cu = oMatKhau({ autocomplete: "current-password" }), moi = oMatKhau({ autocomplete: "new-password", minlength: "4" }), gt = (o) => o.querySelector("input").value;
  const d = hop("Đổi mật khẩu", bieuMau([oNhap("Mật khẩu hiện tại", cu), oNhap("Mật khẩu mới", moi, "Ít nhất 4 ký tự.")], "Đổi mật khẩu", async () => { await goi("POST", "/mat-khau", { cu: gt(cu), moi: gt(moi) }); d.close(); bao("Đã đổi mật khẩu."); }));
  cu.querySelector("input").focus();
}

// ---------- xưng hô ----------

// ---------- lời chào ----------
const BUOI = [[5, "khuya"], [11, "sang", "Chào buổi sáng"], [13, "trua", "Chào buổi trưa"], [18, "chieu", "Chào buổi chiều"], [22, "toi", "Chào buổi tối"], [24, "khuya"]];
const buoiNay = () => { const gio = +new Date().toLocaleString("en-US", { hour: "2-digit", hourCycle: "h23", timeZone: window.giaoDien?.dat.mui_gio || undefined }); return BUOI.find(([den]) => gio < den); };
const matZero = (tam, co) => matTrung(null, { co, tam });
const KHOA_HOI = "zero.hoi_goi.";
let dau; // lời chào đang hiện: { nguoi, mat(tam): đổi nét mặt, phu: chỗ của dòng kể, chao(): viết lại theo giờ và cách gọi, doi: gọi khi vừa đổi cách gọi }

export function loiChao(nguoi, doiGoi = () => {}) { // doiGoi: vừa đổi cách gọi thì chữ mờ trong ô soạn cũng đổi
  const ten = h("h1", {}), phu = h("div", { class: "ban-phu" });
  let mat = matZero(buoiNay()[1] === "khuya" ? "khuya" : "ranh", 52);
  const el = h("div", { class: "mo-dau chao-ban" }, h("div", { class: "chao-hang" }, mat, ten), phu);
  const chao = () => { const [, buoi, cau = "Khuya rồi"] = buoiNay(); el.dataset.buoi = buoi; ten.textContent = `${cau}, ${xungTen(nguoi)}`; doiGoi(); };
  dau = { nguoi, phu, chao, doi: () => {}, mat: (tam) => { if (mat.dataset.tam !== tam) mat.replaceWith((mat = matZero(tam, 52))); } };
  chao();
  if (nguoi.hoi_ten) phu.append(hoiTen(dau));
  else if (!nguoi.goi && !localStorage.getItem(KHOA_HOI + nguoi.ma)) phu.append(hoiGoi(dau));
  return el;
}

// Tài khoản lập hồi tên đăng nhập cũng là tên gọi: hỏi tên thật đúng một lần, rồi mới tới cách xưng hô
function hoiTen(d) {
  const o = h("input", { type: "text", required: true, maxlength: "60", autocomplete: "name", "aria-label": "Tên của " + anh(), value: d.nguoi.ten });
  const luu = async (ten) => {
    try { doiToi(await goi("PUT", "/toi", { ten })); } catch (e) { return baoLoi(e); }
    d.chao();
    if (d.nguoi.goi || localStorage.getItem(KHOA_HOI + d.nguoi.ma)) { form.remove(); d.doi(); } else form.replaceWith(hoiGoi(d));
  };
  const form = h("form", { class: "hoi-goi", "aria-label": `Zero nên gọi tên ${anh()} thế nào?`, onsubmit: (e) => { e.preventDefault(); luu(o.value); } },
    h("span", {}, `Zero nên gọi tên ${anh()} thế nào? Viết có dấu, ví dụ Hùng.`), h("div", {}, o, h("button", { type: "submit" }, "Lưu"), nutHinh("dong", "Giữ tên này", () => luu(d.nguoi.ten))));
  return form;
}

// Hỏi đúng một lần. Bỏ qua thì đổi được ở trang Tài khoản
function hoiGoi(d) {
  const { nguoi } = d, thoi = () => { localStorage.setItem(KHOA_HOI + nguoi.ma, "1"); o.remove(); d.doi(); };
  const chon = (goi_) => async () => {
    for (const b of o.querySelectorAll("button")) b.disabled = true;
    try { nguoi.goi = (await goi("PUT", "/toi", { goi: goi_ })).goi; d.chao(); dispatchEvent(new Event("doi-goi")); thoi(); document.querySelector(".soan textarea")?.focus({ preventScroll: true }); } catch (e) { for (const b of o.querySelectorAll("button")) b.disabled = false; baoLoi(e); }
  };
  const o = h("div", { class: "hoi-goi", role: "group", "aria-label": "Zero gọi anh chị là gì?" }, h("span", {}, "Zero gọi anh chị là gì?"), h("div", {}, ["anh", "chị", "bạn", nguoi.ten].map((x) => h("button", { type: "button", onclick: chon(x) }, x)), nutHinh("dong", "Để sau", thoi)));
  return o;
}

// ---------- bàn sáng nay ----------
let nho = null, daVao = false; // nho: { khoa, r }, số lần trước để quay lại là thấy ngay. daVao: thẻ chỉ hiện dần ở lần mở đầu tiên
const cho = (tu) => { const p = Math.max(1, Math.round((Date.now() - new Date(tu)) / 6e4)); return p < 60 ? `${p} phút` : p < 1440 ? `${Math.floor(p / 60)} giờ` : `${Math.floor(p / 1440)} ngày`; };
const coGi = { can: (r) => r.can.so, khach: (r) => r.khach.so, hom: (r) => r.hom.so || r.hom.ke || r.hom.xong };
const chuDong = (ten, phu, them) => [h("strong", {}, ten), phu && h("span", { class: "ban-nho " + (them || "") }, phu)];

function dongCan(d, i, lam) {
  if (!d.the) return h("li", { "data-ma": d.ma }, h("a", { class: "ban-chu", href: "#/" + d.den }, chuDong(d.ten, d.phu)), h("span", { class: "ban-luc", "aria-hidden": "true" }, "Xem"));
  const bam = (dongY, sua) => lam(() => goi("POST", "/the/" + d.the.ma, { dong_y: dongY, sua }), dongY ? ["Đã đồng ý, Zero đang làm.", { nutThem: ["Xem", () => { location.hash = "#/" + d.den.split("/", 2).join("/"); }] }] : ["Đã bỏ. Zero không làm việc này."]);
  const xem = () => { const o = hop("Zero hỏi trước khi làm", veThe(d.the, async (t, dongY) => { o.close(); await bam(dongY, t.sua)(); }), h("p", {}, h("a", { href: "#/" + d.den, onclick: () => o.close() }, "Mở cuộc trò chuyện"))); };
  return h("li", { "data-ma": d.ma, class: "ban-hoi" }, h("button", { type: "button", class: "ban-chu", title: "Xem đủ rồi mới bấm", onclick: xem }, chuDong(d.ten, d.phu)), d.the.gui ? nut("Xem", xem, { kieu: i ? "" : "nut-xac-nhan", "aria-label": "Xem lời sẽ gửi: " + d.ten }) : nut("Đồng ý", bam(true), { kieu: i ? "" : "nut-xac-nhan", "aria-label": "Đồng ý: " + d.ten }));
}
const dongKhach = (d) => h("li", { "data-ma": d.ma }, h("a", { class: "ban-chu", href: "#/khach/" + d.ma }, chuDong(d.ten, d.phu)), h("span", { class: "ban-luc" + (d.lau ? " lau" : "") }, d.tu ? cho(d.tu) : d.don > 1 ? `${d.don} đơn` : "Có đơn"));
function dongHom(d, i, lam) {
  const tre = d.qua ? (d.tre ? `Trễ ${d.tre} ngày` : `Quá giờ ${d.gio}`) : "";
  return h("li", { "data-ma": d.ma }, h("button", { type: "button", class: "ban-tich", role: "checkbox", "aria-checked": "false", "aria-label": "Xong: " + d.ten, onclick: lam(async () => { const r = await goi("POST", `/cua-toi/${d.ma}/xong`, { co: true }); return r; }, (r) => [[`Xong: ${gonTen(d.ten)}.`, ...r.mung.map((m) => m + "!")].join(" "), r.doi && { hoanTac: () => goi("POST", "/cua-toi/hoan-tac/" + r.doi) }]) }, bieu("xong", 13)),
    h("a", { class: "ban-chu", href: "#/cua-toi/" + d.ma }, chuDong(d.ten, tre || (d.gio && d.gio + (d.co_ghi ? ", đã chuẩn bị sẵn" : "")) || (d.loai === "thoi_quen" ? (d.chuoi > 1 ? `Thói quen, ${d.chuoi} ngày liền` : "Thói quen") : "Trong hôm nay"), tre && "tre")));
}
const dongKe = (k) => h("li", { "data-ma": "ke", class: "ban-ke" }, h("span", { class: "ban-mat" }, matZero("ranh", 22)), h("a", { class: "ban-chu", href: "#/viec/" + k.ma }, chuDong(k.ten, k.tat ? `Hẹn ${k.gio}${k.mai ? " mai" : ""}, việc nền đang tắt` : `Zero ${k.kieu === "nhac" ? "nhắc" : "tự làm"} lúc ${k.gio}${k.mai ? " mai" : ""}`)));

const THE = {
  can: { ten: (x) => `Cần ${x} bấm`, den: "#/viec", dong: dongCan },
  khach: { ten: () => "Khách đang đợi", den: "#/khach", dong: dongKhach },
  hom: { ten: (x) => (x === "anh chị" ? "Hôm nay" : `Hôm nay của ${x}`), den: "#/cua-toi", dong: dongHom },
};

function taoBan(d, nguoi, boNao) {
  const khoa = `zero.ban.${nguoi.ma}.${boNao}`, el = h("div", { class: "ban" }), keo = h("div", { class: "ban-vua-cho" }), sau = h("p", { class: "nho ban-sau", hidden: true }), cac = {}, dang = {};
  let r = nho?.khoa === khoa ? nho.r : null, hen, coCuoc = null, moVua = false, demCu = "";
  if (!daVao) el.classList.add("vao");
  daVao = true;

  for (const k in THE) {
    const so = h("span", { class: "ban-so" }), ten = h("span", {}), ds = h("ul", {}), dau_ = h("a", { class: "ban-dau", href: THE[k].den }, so, ten, bieu("mui_ten", 16));
    cac[k] = { so, ten, ds, el: h("section", { class: "ban-the t-" + k, hidden: true }, h("h2", {}, dau_), ds) };
    el.append(cac[k].el);
  }
  // Chưa có số: bày khung đúng dáng lần trước, số về chỉ điền vào
  function khung() {
    let dang_; try { dang_ = JSON.parse(localStorage.getItem(khoa)); } catch { /* bản cũ hỏng thì coi như chưa có */ }
    for (const k in dang_ || {}) if (cac[k]) { cac[k].el.hidden = false; cac[k].el.classList.add("cho"); cac[k].ten.textContent = THE[k].ten(anh()); cac[k].so.textContent = "\u2007"; cac[k].ds.replaceChildren(...Array.from({ length: dang_[k] }, () => h("li", { "aria-hidden": "true" })), ...(dang_[k] % 1 ? [h("li", { class: "ban-con", "aria-hidden": "true" })] : [])); }
  }
  const dongCua = (k) => { const v = r[k]; return v.ds.length + (k === "hom" && v.ke ? 1 : 0) + (v.so > v.ds.length ? 0.5 : 0); }; // nửa dòng là dòng "và 5 việc nữa"

  function ve(coTro) { // coTro: [thẻ, dòng thứ mấy] vừa bấm bằng phím ở đó
    d.chao(); d.mat(buoiNay()[1] === "khuya" ? "khuya" : "ranh"); // chào thì mặt hiền, dù có việc đợi bấm: số việc đã nằm trên bàn
    const x = anh();
    for (const k in THE) {
      const c = cac[k], v = r[k], dau_ = JSON.stringify([v, x, k === "khach" && v.ds.map((m) => m.tu && cho(m.tu))]);
      const giu = c.ds.contains(document.activeElement);
      c.el.hidden = !coGi[k](r); c.el.classList.remove("cho");
      if (c.el.hidden) { c.ds.replaceChildren(); delete dang[k]; if (giu) el.querySelector(".ban-the:not([hidden]) a")?.focus({ preventScroll: true }); continue; }
      if (dang[k] === dau_) continue;
      dang[k] = dau_;
      const cu = new Map([...c.ds.children].filter((e) => e.dataset.ma).map((e) => [e.dataset.ma, e.getBoundingClientRect().top]));
      c.so.textContent = v.so || ""; c.ten.textContent = k === "hom" && !v.so ? (v.xong ? "Hôm nay xong hết rồi" : "Hôm nay trống lịch") : THE[k].ten(x);
      c.ds.replaceChildren(...v.ds.map((m, i) => THE[k].dong(m, i, lam(k, m.ma))), ...(v.so > v.ds.length ? [h("li", { "data-ma": "con", class: "ban-con" }, h("a", { href: THE[k].den }, `và ${v.so - v.ds.length} ${k === "khach" ? "khách" : "việc"} nữa`))] : []), ...(k === "hom" && v.ke ? [dongKe(v.ke)] : []));
      if (giu) (c.ds.querySelector("button, a") || c.el.querySelector("a")).focus({ preventScroll: true });
      if (cu.size && !matchMedia("(prefers-reduced-motion: reduce)").matches) for (const e of c.ds.children) { // dòng vừa xong đi rồi thì dòng dưới trôi lên, dòng mới hiện dần
        const y = cu.has(e.dataset.ma) ? cu.get(e.dataset.ma) - e.getBoundingClientRect().top : null;
        if (y) e.animate({ transform: [`translateY(${y}px)`, "none"] }, { duration: 220, easing: "cubic-bezier(0.77, 0, 0.175, 1)" }); else if (y === null) e.animate({ opacity: [0, 1] }, { duration: 200, easing: "ease-out" });
      }
    }
    localStorage.setItem(khoa, JSON.stringify(Object.fromEntries(Object.keys(THE).filter((k) => coGi[k](r)).map((k) => [k, dongCua(k)]))));
    vePhu(); veVua(); veSau();
    if (coTro && [document.body, null].includes(document.activeElement)) { const [k, i] = coTro, ds = cac[k].ds.children; (ds[Math.min(i, ds.length - 1)]?.querySelector("button, a") || el.querySelector(".ban-the:not([hidden]) a") || document.querySelector(".soan textarea"))?.focus({ preventScroll: true }); }
  }

  // Bấm một nút trên bàn: làm xong thì dòng đó lùi đi, số giảm, dòng kế tới. noi: [câu, tuỳ chọn] của lời báo, hay hàm trả về nó
  const lam = (k, ma) => (viec, noi) => async () => {
    const dong = cac[k].ds.querySelector(`[data-ma="${CSS.escape(ma)}"]`), nutBam = dong ? [...dong.querySelectorAll("button")] : [], coTro = dong?.contains(document.activeElement) ? [k, [...cac[k].ds.children].indexOf(dong)] : null; // khoá nút là trình duyệt bỏ con trỏ, nên nhớ trước
   
    nutBam.forEach((b) => { b.disabled = true; });
    try {
      const kq = await viec(), [cau, them] = typeof noi === "function" ? noi(kq) : noi, lui = them?.hoanTac;
      bao(cau, { ...them, ...(lui && { hoanTac: async () => { await lui(); await nap(); } }) });
      if (dong) { dong.classList.add("di"); dong.querySelector("[role=checkbox]")?.setAttribute("aria-checked", "true"); await new Promise((s) => setTimeout(s, dong.querySelector(".ban-tich") ? 320 : 160)); }
      daBam.add(ma); delete dang[k];
    } catch (e) { nutBam.forEach((b) => { b.disabled = false; }); baoLoi(e); }
    await nap(0, coTro); dispatchEvent(new Event("viec-doi"));
  };

  // ---------- dòng kể dưới lời chào ----------
  function dauVang() { // họ rời đi lúc nào thì nói theo lúc đó
    const tu = new Date(r.vua.tu), nay = new Date(), cach = Math.round((new Date(nay).setHours(0, 0, 0, 0) - new Date(tu).setHours(0, 0, 0, 0)) / 864e5);
    return cach > 1 ? `${cach} ngày qua` : nay.getHours() < 12 && (cach === 1 ? tu.getHours() >= 17 : tu.getHours() < 5) ? "Đêm qua" : cach === 1 ? "Từ hôm qua" : `Lúc ${anh()} vắng`;
  }
  function vePhu() {
    if (d.phu.querySelector(".hoi-goi")) return;
    const { so, ds } = r.vua, trong = !Object.values(coGi).some((f) => f(r)), xong = !r.can.so && !r.khach.so && !r.hom.so;
    if (trong && coCuoc === null) return; // người mới hay người vừa sạch việc: đợi biết đã
    let o;
    if (so) {
      o = h("button", { type: "button", class: "ban-ke-lai", "aria-expanded": String(moVua), "aria-controls": "ban-vua", onclick: () => { moVua = !moVua; vePhu(); veVua(); d.phu.querySelector("button")?.focus({ preventScroll: true }); } }, h("span", {}, dauVang(), " Zero đã xong ", h("strong", {}, so + " việc"), h("span", { class: "ban-ten-viec" }, ": " + ds.slice(0, 2).map((v) => gonTen(v.ten, 34)).join(", ") + (so > 2 ? "..." : ""))), bieu("mui_ten", 16));
    } else o = h("p", {}, h("span", {}, trong && !coCuoc ? "Kể việc đang bận nhất, Zero làm cùng." : xong ? `Chưa có việc nào đợi ${anh()} bấm.` : buoiNay()[1] === "khuya" ? "Việc nào để được tới sáng thì giao Zero làm đêm nay." : "Zero đang rảnh tay, giao việc lúc nào cũng được."));
    const dem = o.textContent + moVua;
    if (demCu !== dem || !d.phu.children.length) { demCu = dem; d.phu.replaceChildren(o); }
  }
  const veSau = () => { sau.hidden = !r.sau; if (r.sau) sau.replaceChildren(h("strong", {}, "Để sau được: "), h("a", { href: "#/" + r.sau.den }, r.sau.chu)); };
  function veVua() {
    const { ds, so } = r.vua;
    if (!moVua || !so) { moVua = false; keo.replaceChildren(); return; }
    if (keo.children.length) return;
    keo.append(h("section", { class: "ban-vua", id: "ban-vua", "aria-label": "Zero đã làm" }, h("ul", {}, ds.map((v) => h("li", {}, h("a", { class: "ban-chu", href: "#/" + v.den }, chuDong(v.ten, v.chu)), h("span", { class: "ban-luc" }, ngayGio(v.luc, { gon: true }))))),
      so > ds.length && h("a", { class: "nut-chu", href: "#/viec" }, `Xem cả ${so} việc`, bieu("mui_ten", 14))));
  }

  let lanNap = 0;
  const daBam = new Set();
  async function nap(thu = 0, coTro) { // thu: thẻ vừa bấm mà sổ chưa kịp ghi thì hỏi lại ngay, khỏi thấy nó quay về
    const lan = ++lanNap;
    clearTimeout(hen);
    try { const moi = await lay("/ban-sang"); if (lan !== lanNap) return; if (thu < 3 && moi.can.ds.some((m) => daBam.has(m.ma))) { hen = setTimeout(() => nap(thu + 1, coTro), 300); return; } r = moi; nho = { khoa, r }; ve(coTro); }
    catch { if (lan === lanNap && !r) for (const k in cac) cac[k].el.hidden = true; } // bàn không đọc được thì màn chào vẫn dùng như thường, vài giây sau hỏi lại
    if (lan === lanNap) hen = setTimeout(function doi() { if (!el.isConnected) return document.removeEventListener("visibilitychange", hien); if (document.hidden) hen = setTimeout(doi, 15000); else nap(); }, 15000);
  }
  const hien = () => { if (!document.hidden && el.isConnected) nap(); };
  document.addEventListener("visibilitychange", hien);
  d.doi = () => { if (r) { demCu = ""; ve(); } };
  if (!r) khung();
  requestAnimationFrame(() => { if (r && el.isConnected) ve(); nap(); }); // lời chào và ô soạn hiện trước một khung hình, đổi trang không phải đợi bàn
  return { el, keo, sau, cuoc: (co) => { coCuoc = co; if (r) vePhu(); } };
}

// Những thứ nằm dưới ô soạn, theo thứ tự hiện. Chỗ của từng thứ có ngay, chữ và số tới sau thì điền vào nên không xô nhau
export async function goiYDau(phien_, dien) {
  const { nguoi, claude, bo_nao } = phien_.toi, nao = bo_nao.find((b) => b.ma === phien.boNao), chung = !nguoi.la_chu && nao?.rieng && bo_nao.find((b) => !b.rieng); // lấy trước khi đợi: phiên hết giữa chừng thì phien.toi trống, đổi trợ lý thì phien.boNao đã khác
  const vien = h("ul", { class: "goi-y cho" }), choThu = h("div", { class: "ban-cho-chao" }), choDoi = h("div", { class: "ban-cho-chao" }), choChao = h("div", { class: "ban-cho-chao" }), ban = taoBan(dau, nguoi, phien.boNao);
  const khoaCao = `zero.cao_chao.${nguoi.ma}.${phien.boNao}`, cao = +localStorage.getItem(khoaCao); // thẻ chào về sau bàn: giữ sẵn chỗ cao bằng lần trước, không thì nó đẩy bàn xuống đúng lúc sắp bấm
  if (cao) choChao.append(h("div", {})), choChao.firstChild.style.height = cao + "px";
  Promise.all([lay("/ket-noi").catch(() => null), lay("/hoi-thoai").catch(() => null)]).then(async ([coNoi, cuoc]) => {
    const khoaChao = "zero.da_chao." + nguoi.ma, dong = () => localStorage.setItem(khoaChao, "1");
    if (cuoc?.length) dong();
    ban.cuoc(cuoc?.length !== 0);
    const chao = !localStorage.getItem(khoaChao), the = () => theChao(nguoi, nao, () => { dong(); localStorage.removeItem(khoaCao); }, { chao, soCuoc: cuoc.length, chung, dien });
    let nghe = window.giaoDien?.dat.nghe;
    const veMau = () => veVien(vien, coNoi, cuoc, dien, theoNghe().vien || CHUNG);
    veMau();
    addEventListener("tong", function doi() { // vừa chọn công việc ở thẻ nở hay ở Cài đặt: câu mẫu và lời mách đổi theo ngay
      if (!vien.isConnected) return removeEventListener("tong", doi);
      if (nghe === (nghe = window.giaoDien?.dat.nghe)) return;
      veMau(); if (choChao.querySelector(".chao-dau")) the().then((e) => e && choChao.querySelector(".chao-dau")?.replaceWith(e));
    });
    if (coNoi?.length) moiDocThu(choThu);
    moiDoi().then((e) => e && choDoi.append(e));
    choChao.replaceChildren(...(cuoc && claude?.san_sang ? [await the(), chao && theNo(window.giaoDien?.dat.ten || "Zero")].filter(Boolean) : [])); // sau câu mẫu: câu mẫu không phải đợi danh sách Bắt đầu
    if (cuoc && choChao.isConnected) localStorage.setItem(khoaCao, choChao.offsetHeight);
  });
  return [vien, claude && !claude.san_sang && (nguoi.la_chu ? noiClaude() : h("div", { class: "bao loi", role: "alert" }, bieu("canh_bao"), h("div", { class: "bao-than" }, h("p", {}, "Zero chưa trả lời được. Nhờ người quản lý máy mở Zero và nối lại Claude.")))), choChao, choDoi, choThu, ban.keo, ban.el, ban.sau].filter(Boolean);
}

// Chưa có Claude thì Zero chưa nghĩ được gì: nối ngay ở đây, bấm một nút. Cài và đăng nhập do máy chủ lo (mang/claude_vao.py)
function noiClaude() {
  const cau = h("p", { class: "nho", role: "status" }), nutNoi = nut("Nối với Claude", bat, { kieu: "nut-xac-nhan" }), o = h("section", { class: "chao-dau noi-claude", "aria-label": "Nối với Claude" }, h("div", { class: "khoi" }, h("h2", {}, "Còn một bước: nối Zero với Claude"),
    h("p", {}, `Zero nghĩ bằng Claude của Anthropic. Bấm nút dưới, trang đăng nhập Claude mở ra, ${anh()} đăng nhập là xong. Cần có gói Claude Pro trở lên.`), cau), h("div", { class: "hang" }, nutNoi));
  async function theo() {
    if (!o.isConnected) return;
    const r = await lay("/claude/dang-nhap").catch(() => null);
    if (r?.san_sang) return location.reload();
    if (r && !r.buoc) { nutNoi.disabled = false; nutNoi.textContent = "Thử lại"; cau.textContent = r.loi; return; }
    if (r) cau.replaceChildren(r.buoc === "cai" ? "Đang cài Claude vào máy, chừng một phút." : "Đang đợi đăng nhập ở trang vừa mở. ", ...(r.url ? [h("a", { href: r.url, target: "_blank", rel: "noopener" }, "Trang không tự mở thì bấm đây")] : []));
    setTimeout(theo, 1500);
  }
  async function bat() { nutNoi.disabled = true; try { await goi("POST", "/claude/dang-nhap"); theo(); } catch (e) { nutNoi.disabled = false; baoLoi(e); } }
  return o;
}

// Hộp thư vừa nối: mời một câu, bấm một nút. Bật rồi thì thư soạn sẵn tự hiện ở "Cần bấm" ngay dưới
async function moiDocThu(cho) {
  const m = (await lay("/doc-thu").catch(() => [])).find((x) => x.moi);
  if (!m) return;
  const o = h("section", { class: "chao-dau moi-thu", "aria-label": m.loai === "hen" ? "Chuẩn bị cuộc hẹn" : "Đọc thư, soạn sẵn" });
  const dat = (bat) => async (e) => {
    const b = e.currentTarget; b.disabled = true;
    try { await goi("POST", "/doc-thu/" + m.ma, { bat }); } catch (x) { b.disabled = false; return baoLoi(x); }
    bat ? o.replaceChildren(h("p", { role: "status" }, h("span", { class: "xoay" }), m.loai === "hen" ? "Zero đang xem lịch hôm nay. Vài phút nữa phần chuẩn bị nằm trong từng cuộc hẹn." : `Zero đang đọc thư. Vài phút nữa thư soạn sẵn hiện ở phần Cần ${anh()} bấm.`)) : o.remove();
  };
  const [hoi, giai] = m.loai === "hen" ? [`Để Zero chuẩn bị trước các cuộc hẹn trong ${m.ten}?`, `Mỗi sáng Zero xem lịch, tra lại lần trước đã chốt gì, họ đang đợi gì ở ${anh()}, rồi ghi sẵn vào từng cuộc hẹn. Không nhắn cho ai.`]
    : [`Để Zero đọc ${m.ten} và soạn sẵn thư trả lời?`, `Vài giờ Zero xem thư mới một lần, và nhắc những gì ${anh()} đã hứa trong thư. Không thư nào tự đi: ${anh()} đọc, sửa, rồi bấm Gửi.`];
  o.append(h("div", { class: "khoi" }, h("h2", {}, hoi), h("p", { class: "nho" }, giai)),
    h("div", { class: "hang" }, nut("Bật", dat(true), { kieu: "nut-xac-nhan" }), nut("Để sau", dat(false))));
  cho.append(o);
}

function veVien(vien, coNoi, cuoc, dien, mau) {
  const cua = cuoc?.filter((c) => !c.viec) || [], gan = cua.reduce((a, c) => (!a || c.luc > a.luc ? c : a), null), tiep = cua.find((c) => c.dang_chay) || gan; // cuộc ghim đứng đầu danh sách chưa chắc là cuộc mới nhất
  const rieng = (coNoi || []).filter((k) => k.bat && k.trang_thai === "tot").map((k) => {
    const chu = thuong(k.ten + " " + k.cong_cu.map((c) => c.ten.replaceAll("_", " ")).join(" "));
    return (THEO_UNG_DUNG.find(([mau]) => mau.test(chu))?.[1] || ((t) => [`Có gì mới ở ${t}`, `Trong ${t} hôm nay có gì cần chú ý?`, "ung_dung"]))(k.ten);
  });
  const cau = [...new Map([...rieng, ...mau].map((c) => [c[0], c])).values()].slice(0, tiep ? 3 : 4);
  const [ngan, du] = tiep ? (tiep.dang_chay ? ["Đang dở: ", "Tiếp cuộc đang dở: "] : tiep.chua_doc ? ["Chưa đọc: ", "Có câu trả lời chưa đọc: "] : ["Tiếp: ", "Tiếp cuộc gần nhất: "]) : [];
  vien.classList.remove("cho");
  vien.replaceChildren(...[tiep && h("li", {}, h("a", { class: "tiep-cuoc", href: "#/tro-chuyen/" + tiep.ma, title: du + tiep.ten, "aria-label": du + tiep.ten }, bieu("chat", 16), h("span", {}, ngan, h("strong", {}, tiep.ten)))), ...cau.map(([ten, c, bt, tep]) => h("li", {}, h("button", { type: "button", title: c, onclick: () => dien(c, tep) }, bieu(bt, 16), ten)))].filter(Boolean));
  while (vien.children.length > 2 && !matchMedia("(max-width: 860px)").matches && vien.scrollWidth > vien.clientWidth) vien.lastChild.remove(); // chữ lớn hay cửa sổ hẹp: thà bớt một viên còn hơn cắt ngang nó. Điện thoại thì vuốt ngang được
}
