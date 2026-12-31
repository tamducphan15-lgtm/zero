// Bot khách: lập bot, chọn việc để đọc, giờ trực, soạn cho ai; thử nhắn như khách; điều bot đã học. Bot chỉ soạn sẵn, người bấm Gửi.
import { h, bieu, nut, nutHinh, khoiLoi, bieuMau, oNhap, bao, baoLoi, hoiXoa, conTrong, congTac, datCon, NET } from "../dom.js";
import { escForm } from "../esc-form.js";
import { goi, lay } from "../goi.js";
import { chonO, bam } from "./model_cuoc.js";
import { TEN_KENH, tien, viet, oTien, soTien, dauDs } from "./khach.js";
import { daiDo, khoiBi } from "./tao_chatbot.js";
import { veTra } from "./tra_khach.js";
import { anh, Anh } from "../xung-ho.js";
import { ngayGio } from "../ngay-gio.js";
import { diaTai } from "../tep/xem.js";
import { trungPhang } from "../linh-vat/phang.js";

NET.bot = "M12 8V4H8M6 8h12a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2v-8a2 2 0 0 1 2-2ZM2 14h2M20 14h2M15 13v2M9 13v2";
const D = "/bot-khach", THU = ["Hai", "Ba", "Tư", "Năm", "Sáu", "Bảy", "CN"];
const di = (con) => { location.hash = "#/khach/bot" + (con ? "/" + con : ""); };

// Thẻ Cách trả lời của trang Khách
export async function veBotKhach(goc, con) {
  try {
    const r = await lay(D), lai = () => { goc.replaceChildren(); return veBotKhach(goc, con); };
    goc.classList.toggle("trang-con", con === "moi");
    if (con === "moi") return goc.append(veQuay(), h("section", { class: "the-kinh khoi" }, h("h1", {}, "Lập bot"), escForm(mau(r, null, async (t) => di((await goi("POST", D, t)).ma), () => di("")), () => di("")))), goc.querySelector("form input").focus();
    const x = r.ds.find((b) => b.ma === con);
    goc.classList.toggle("trang-con", !!x); x ? await veBot(goc, x, r, lai) : veDs(goc, r, lai);
  } catch (e) { goc.replaceChildren(khoiLoi(e, () => { goc.replaceChildren(); veBotKhach(goc, con); })); }
}
const veQuay = () => h("a", { class: "nut-chu cg-ve", href: "#/khach/bot" }, bieu("mui_ten", 14), "Cách trả lời");
// Các ngày trong tuần và hai mốc giờ. lay(): {thu, tu, den} như máy chủ cất
function khungGio(g, ten, ghi) {
  g ||= { thu: [0, 1, 2, 3, 4, 5, 6], tu: "08:00", den: "22:00" };
  const tu = h("input", { type: "time", value: g.tu }), den = h("input", { type: "time", value: g.den }), thu = THU.map((t, i) => h("label", { class: "o-thu" }, h("input", { type: "checkbox", checked: g.thu.includes(i) }), h("span", {}, t)));
  return { el: h("div", { class: "khoi" }, h("fieldset", { class: "cac-thu" }, h("legend", {}, ten), thu), h("div", { class: "hang bk-gio" }, oNhap("Từ", tu), oNhap("Đến", den)), ghi && h("p", { class: "nho" }, ghi)), lay: () => ({ thu: thu.flatMap((t, i) => (t.firstChild.checked ? [i] : [])), tu: tu.value, den: den.value }) };
}
// Các việc trong thư mục trợ lý, chưa có việc Bán hàng thì tạo được ngay
export const chonViec = (ds, dang) => chonO([...ds.map((v) => [v.duong, v.ten]), ...(ds.some((v) => v.ten.toLowerCase() === "bán hàng") ? [] : [["moi", "Bán hàng, tạo mới"]])], dang || ds.find((v) => v.ten.toLowerCase() === "bán hàng")?.duong || "moi");
const huyChe = (x) => h("span", { class: "huy " + (x.che_do === "tat" ? "" : "tot") }, x.che_do === "tat" ? "Đang tắt" : "Đang bật");

function veDs(goc, r, lai) {
  const nutLap = r.quan_ly && h("a", { class: "nut nut-xac-nhan", href: "#/khach/tao" }, bieu("them"), "Nối kênh khách");
  if (!r.ds.length) { goc.append(conTrong("Chưa nối kênh nào để soạn sẵn câu trả lời.", nutLap)); return r.quan_ly && daiDo(goc); }
  const ds = h("ul", { class: "ds-the kh-luoi" }, r.ds.map((x) => h("li", { class: "the-kinh ung-dung" }, h("div", { class: "ud-ten" }, h("h2", {}, h("a", { class: "bk-ten", href: "#/khach/bot/" + x.ma }, x.ten)), huyChe(x)),
    h("p", {}, `${x.dat.shop}. ${x.viec ? `Đọc tài liệu của việc ${x.viec.ten}` : "Chưa chọn việc nào để đọc tài liệu"}, đọc được ${x.mon} món có giá.`), h("p", { class: "nho" }, x.kenh.length ? "Trực ở " + x.kenh.map((k) => `${TEN_KENH[k.loai]} ${k.ten}`).join(", ") : "Chưa trực kênh nào"))));
  const oBi = h("section", { class: "the-kinh khoi", "aria-label": "Câu bot chưa biết", hidden: true });
  goc.append(dauDs(`${r.ds.length} bot`, ds, "Tìm bot", nutLap), ds, oBi); khoiBi(oBi, r.quan_ly); if (r.quan_ly) daiDo(goc);
  const t = r.tien, o = h("input", { type: "number", min: "1", step: "1", value: String(t.tran), disabled: !r.quan_ly, onchange: async () => { try { await goi("PATCH", D + "/tien/tran", { tran: Number(o.value) }); bao("Đã lưu."); await lai(); } catch (e) { baoLoi(e); } } });
  goc.append(h("section", { class: "the-kinh khoi", "aria-label": "Soạn sẵn" }, h("div", { class: "ud-dau" }, h("h2", {}, "Soạn sẵn ngay khi khách nhắn"), r.quan_ly && congTac(t.tu_soan, "Soạn sẵn ngay khi khách nhắn", (bat) => goi("PATCH", D + "/tien/soan-san", { bat }))),
    h("p", {}, "Bật thì mở khách nào ra cũng có sẵn câu trả lời trong ô. Tắt thì chỉ soạn khi bấm Zero soạn. Không câu nào tự gửi."), t.san.lan > 0 && h("p", { class: "nho" }, `Tháng này đã soạn ${t.san.lan} câu.`)));
  goc.append(h("section", { class: "the-kinh khoi" }, h("h2", {}, "Lượng AI dùng cho khách tháng này"), h("p", {}, `Chừng ${t.thang.toLocaleString("vi-VN")} đô trên trần ${t.tran.toLocaleString("vi-VN")} đô, tính theo giá bán lẻ. Tới 80% thì báo, chạm trần thì bot thôi soạn sẵn.`), h("p", { class: "nho" }, "Dùng gói Claude hay ChatGPT tháng thì phần này đã nằm trong gói, không phải trả thêm."), h("progress", { max: String(t.tran), value: String(t.thang), "aria-label": "Đã dùng" }), h("div", { class: "kh-hen" }, oNhap("Trần mỗi tháng, đô", o))));
}

function mau(r, x, gui, thoi) {
  const d = x?.dat || { shop: "", gio: null, ai: "tat_ca", nhan: "", binh_luan: false, muc_tien: 5e6, gom: 1.5, xung: "em" }, chu = (v, t = {}) => h("input", { type: "text", value: v, ...t }), so = (v, t = {}) => h("input", { type: "number", value: String(v), min: "0", ...t });
  const ten = chu(x?.ten || "", { required: true, maxlength: "60" }), shop = chu(d.shop, { required: true, maxlength: "80" }), xung = chonO([["em", "em"], ["mình", "mình"], ["shop", "shop"]], d.xung);
  const viec = chonViec(r.viec, x?.viec?.duong);
  const muc = oTien(d.muc_tien), gom = so(d.gom, { step: "0.5", max: "30" }), bl = h("input", { type: "checkbox", checked: d.binh_luan }), nhan = chu(d.nhan, { maxlength: "30", list: "bk-nhan" }), ai = chonO([["tat_ca", "Mọi khách"], ["moi", "Chỉ khách chưa từng có người trả lời"], ["nhan", "Chỉ khách có nhãn"], ["tru_nhan", "Mọi khách trừ người có nhãn"]], d.ai);
  const oNhan = oNhap("Nhãn", nhan), veNhan = () => { oNhan.hidden = !["nhan", "tru_nhan"].includes(ai.value); }; ai.onchange = veNhan; veNhan();
  const batTat = (o, k) => { const v = () => { k.el.hidden = !o.checked; }; o.onchange = v; v(); }, coGio = h("input", { type: "checkbox", checked: !!d.gio }), gio = khungGio(d.gio, "Các ngày", "Ngoài giờ này bot không soạn trước. Đến nhỏ hơn Từ là trực qua đêm."); batTat(coGio, gio);
  const kenh = r.kenh.map((k) => h("label", {}, h("input", { type: "checkbox", value: k.ma, checked: k.bot === x?.ma && !!x }), h("span", {}, `${TEN_KENH[k.loai]}: ${k.ten}`, k.bot && k.bot !== x?.ma && " (bot khác đang trực)")));
  return bieuMau([oNhap("Tên bot", ten, "Chỉ người trong nhà thấy."), oNhap("Tên tiệm", shop, "Bot viết câu trả lời theo giọng của tiệm này."), oNhap("Việc bot đọc", viec, "Bot đọc tài liệu và theo quy định của việc này."), oNhap("Bot xưng là", xung),
    x && kenh.length > 0 && h("fieldset", { class: "tm-nhom" }, h("legend", {}, "Trực ở"), h("div", { class: "tm-chon" }, kenh)), h("label", { class: "o-chon" }, bl, "Soạn cả cho bình luận dưới bài đăng, ai cũng đọc được"), oNhap("Soạn cho ai", ai), oNhan, h("datalist", { id: "bk-nhan" }, r.nhan.map((t) => h("option", { value: t }))),
    oNhap("Đơn từ bao nhiêu tiền thì nhắc đọc kỹ", muc, "0 là không giới hạn."), h("label", { class: "o-chon" }, coGio, "Chỉ trực trong một khung giờ"), gio.el,
    h("details", { class: "cong-cu" }, h("summary", {}, bieu("mui_ten", 16), "Thêm lựa chọn"), h("div", { class: "khoi" }, oNhap("Đợi khách nhắn hết ý, giây", gom, "Khách nhắn liền vài tin thì soạn một lần.")))].filter(Boolean),
  x ? "Lưu" : "Lập bot", () => {
    if (!(soTien(muc.firstChild) >= 0)) { muc.firstChild.focus(); throw { loi: "Mức tiền nhắc đọc kỹ viết bằng số, ví dụ 5.000.000. Không giới hạn thì gõ 0." }; }
    return gui({ ten: ten.value, dat: { viec: viec.value, shop: shop.value, xung: xung.value, ai: ai.value, nhan: nhan.value, binh_luan: bl.checked, muc_tien: soTien(muc.firstChild) ?? 0, gom: Number(gom.value), gio: coGio.checked ? gio.lay() : null }, ...(x ? { kenh: kenh.map((k) => k.firstChild).filter((o) => o.checked).map((o) => o.value) } : {}) });
  }, nut("Thôi", thoi));
}

async function veBot(goc, x, r, lai) {
  const D_ = `${D}/${x.ma}`, quan = r.quan_ly, tren = h("section", { class: "the-kinh ung-dung" }), oTl = h("section", { class: "the-kinh ung-dung" }), oHoc = h("section", { class: "the-kinh ung-dung" });
  const veTren = () => {
    const bat = congTac(x.che_do !== "tat", "Bật bot " + x.ten, async (co) => { x = await goi("PATCH", D_, { che_do: co ? "soan" : "tat" }); bao(co ? "Bot sẽ soạn sẵn, người bấm Gửi." : "Đã tắt bot."); veTren(); });
    tren.replaceChildren(...[h("div", { class: "ud-dau" }, h("h1", {}, x.ten), quan ? bat : huyChe(x)), h("p", {}, x.che_do === "tat" ? "Bot đang tắt. Tin khách vẫn về hộp thư." : "Bot soạn sẵn trong từng cuộc chat, người bấm Gửi thì khách mới nhận."), h("p", { class: "nho" }, `${x.dat.shop}. ${x.kenh.length ? "Trực ở " + x.kenh.map((k) => `${TEN_KENH[k.loai]} ${k.ten}`).join(", ") + "." : "Chưa trực kênh nào, bấm Sửa để chọn."} Đơn từ ${tien(x.dat.muc_tien)} thì nhắc đọc kỹ.` + (x.dat.gio ? ` Trực từ ${x.dat.gio.tu} đến ${x.dat.gio.den}.` : " Trực cả ngày.")),
      quan && !x.viec && h("p", { class: "nhac" }, bieu("canh_bao", 15), h("span", {}, "Bot này chưa có việc nào để đọc nên chưa soạn được. Bấm Sửa để chọn.")),
      quan && h("div", { class: "hang" }, nut("Sửa", () => tren.replaceChildren(h("h1", {}, "Sửa " + x.ten), mau(r, x, async (t) => { await goi("PATCH", D_, t); bao("Đã lưu."); await lai(); }, veTren)), { bt: "sua" }), nut("Xoá bot", bam(async () => { await goi("DELETE", D_); di(""); bao(`Đã xoá ${x.ten}.`, { hoanTac: async () => { await goi("POST", D_ + "/lay-lai"); di(x.ma); } }); }), { kieu: "nut-chu" }))].filter(Boolean));
  };
  const oThu = h("section", { class: "the-kinh ung-dung bk-thu-khung" }), oBi = h("section", { class: "the-kinh ung-dung", "aria-label": "Câu bot chưa biết", hidden: true }), oTra = h("section", { class: "the-kinh ung-dung", "aria-label": "Được tra ở ứng dụng nào" });
  goc.append(...[veQuay(), tren, oThu, oBi, oTl, quan && oTra, oHoc].filter(Boolean));
  if (quan) veTra(oTra, x.ma);
  khoiBi(oBi, quan, x.ma);
  khungThu(oThu, D_, { quan });
  veTren();
  if (x.viec) veViec(oTl, x, quan); else oTl.remove();
  veHoc(oHoc, x, quan);
}

// Ngồi ở máy chạy Zero thì tệp mở bằng Excel, Word ngay trên máy, sửa rồi lưu là xong. Ở máy khác thì tải về
async function moTepBot(x, t) {
  const r = await goi("POST", `${D}/${x.ma}/mo-tep`, { duong: t.duong });
  if (r.mo) return bao(`Đang mở ${t.ten}. Sửa rồi lưu, câu kế tiếp bot dùng bản mới.`);
  h("a", { href: diaTai([t.duong]), download: "" }).click();
}

// Bot đọc gì ở thư mục trợ lý. Thêm tài liệu, sửa quy định thì làm ở trang của việc đó
function veViec(o, x, quan) {
  const v = x.viec;
  if (!quan) return o.remove();
  o.replaceChildren(...[h("h2", {}, "Bot đọc việc " + v.ten), v.con ? h("p", {}, h("strong", {}, `Bot đọc được ${x.mon} món có giá.`), !x.mon && " Thả bảng giá vào việc này, hoặc viết mỗi dòng một món kèm giá.") : h("p", { class: "nhac" }, bieu("canh_bao", 15), h("span", {}, "Không thấy việc này nữa. Bấm Sửa ở trên để chọn việc khác.")),
    v.tep?.some((t) => t.thieu) && h("p", { class: "nhac" }, bieu("canh_bao", 15), h("span", {}, "Có tệp dài quá, bot chưa đọc hết. Tách tệp đó ra thành vài tệp ngắn hơn.")),
    ...(v.tep || []).filter((t) => t.kin.length).map((t) => {
      const cot = [...new Set(t.kin.map((k) => k.cot))], nguoi = t.kin.some((k) => k.vi === "nguoi"), chon = (bo_cot, cau) => bam(async () => { veViec(o, await goi("POST", `${D}/${x.ma}/tep-kin`, { tep: t.duong, bo_cot }), quan); bao(cau); });
      return h("div", { class: "nhac khoi bk-kin", role: "group", "aria-label": `Tệp ${t.ten} chưa cho bot đọc` }, h("p", {}, h("strong", {}, `Bot chưa đọc ${t.ten}. `), `Trong đó có ${nguoi ? "thông tin giống danh sách người" : "chỗ giống giá vốn"}: ${cot.slice(0, 4).join(", ")}${cot.length > 4 ? ` và ${cot.length - 4} chỗ nữa` : ""}. Khách hỏi khéo là có thể nghe được.`),
        h("div", { class: "hang" }, t.bang && nut(cot.length > 1 ? "Bỏ các cột này" : "Bỏ cột này", chon(true, `Đã bỏ khỏi ${t.ten}. Bot đọc được tệp này rồi.`), { kieu: "nut-xac-nhan" }), nut("Mở tệp xem", bam(() => moTepBot(x, t))), nut("Vẫn cho bot đọc", chon(false, `Bot đọc được ${t.ten} rồi.`), { kieu: "nut-chu" })));
    }),
    v.tep?.length > 0 && h("ul", { class: "ds-gan" }, v.tep.filter((t) => !t.kin.length).map((t) => h("li", {}, h("button", { type: "button", class: "rieng-dong", title: "Mở " + t.ten, onclick: bam(() => moTepBot(x, t)) }, bieu(t.bang ? "bang" : "tep", 18), h("span", {}, t.ten, t.thieu && h("span", { class: "nho" }, " dài quá nên bot mới đọc phần đầu")))))),
    v.tep?.some((t) => t.bang) && h("div", {}, nut("Mở bảng giá", bam(() => moTepBot(x, v.tep.find((t) => t.bang && /giá/i.test(t.ten)) || v.tep.find((t) => t.bang))), { bt: "bang" })),
    v.con && h("p", { class: "nho" }, "Sửa bảng giá bằng Excel thì câu kế tiếp dùng giá mới. Bot chỉ mở các tệp kê ở đây, không thấy tệp nào khác của trợ lý."), v.con && h("div", {}, h("a", { class: "nut", href: "#/tep/" + v.duong.split("/").map(encodeURIComponent).join("/") }, bieu("them"), "Thêm tài liệu, quy định"))].filter(Boolean));
}

// ---------- nhắn thử như khách ----------
const maiRong = matchMedia("(min-width: 1100px)");
// Khung điện thoại: khách nhìn thấy gì ở kênh đã chọn. ten: tên trang hay tên tiệm; ten_kenh, hinh: kênh
function khungMay({ kenh, ten, ten_kenh, hinh }) {
  const than = h("div", { class: "bk-man" }), web = kenh === "web";
  const mat = web ? trungPhang({ co: 28 }) : h("span", { class: "bk-mat", "aria-hidden": "true" }, ten.trim()[0]?.toUpperCase(), h("span", { class: "bk-huy-kenh" }, hinh));
  return { than, el: h("section", { class: "bk-may", "data-kenh": kenh, "aria-label": `Khách nhìn thấy ở ${ten_kenh}` }, h("header", { class: "bk-may-dau" }, mat, h("div", {}, h("strong", {}, ten), h("span", {}, web ? "Nhắn ở đây, tiệm trả lời trong khung này" : ten_kenh))), than) };
}

// hoi: vài câu bấm là nhắn, cho người chưa biết thử gì. quan: được dạy bot ngay ở đây
// may: {o: chỗ đặt điện thoại, kenh, ten, ten_kenh, hinh}. Màn rộng thì cuộc chat nằm trong điện thoại đúng như khách thấy, nguồn và chỗ dạy sang danh sách câu thử; màn hẹp thì một cột như thường
export function khungThu(o, D_, { hoi, quan, may } = {}) {
  let tin = [], cac = []; // cac: mỗi câu đã thử hay nên thử, {chu, mau: câu Zero gợi ý, tt: "" | dang | tot | roi | chua, cho: chỗ đặt lời dưới câu trong danh sách}
  const cauMoi = (chu, mau) => ({ chu, mau, tt: "", cho: h("div", { class: "bk-ghi" }) }), datLai = () => { tin = []; cac = (hoi || []).map((c) => cauMoi(c, true)); }; datLai();
  const rong = () => !!may && maiRong.matches, laMay = may && khungMay(may);
  const ds = h("ol", { class: "bk-thu", "aria-live": "polite" }), oGo = h("input", { type: "text", placeholder: "Gõ như khách nhắn", "aria-label": "Câu của khách" });
  const them = (vai, chu, phu) => { const li = h("li", { class: "kh-bong " + (vai === "khach" ? "vao" : "ra") }, h("div", { class: "kh-than-bong" }, h("p", { class: "kh-chu" }, chu)), phu); ds.append(li); ds.scrollTop = ds.scrollHeight; return li; };
  // Dạy một câu rồi hỏi lại đúng câu đó: người thấy ngay bot đã nói khác chưa
  const oDay = (cau, san, thoi) => {
    const d = h("input", { type: "text", maxlength: "200", value: cau.replace(/[\s?!.]+$/, "") }), a = h("textarea", { rows: "2", required: true, maxlength: "400", "aria-label": "Câu trả lời đúng", placeholder: "Câu trả lời đúng" }, san);
    const f = h("form", { class: "bk-day", novalidate: true, onsubmit: async (e) => {
      e.preventDefault(); if (!a.value.trim()) return a.focus(); const b = e.submitter || e.target.querySelector("[type=submit]"); b.disabled = true;
      try {
        const r = await goi("POST", D_ + "/day", { hoi: cau, dap: a.value, day: d.value });
        e.target.replaceWith(h("p", { class: "bk-da-day " + (r.toi_bot ? "nho" : "nhac") }, r.toi_bot ? "Đã dạy. Bot trả lời lại:" : `Zero đã nhớ, nhưng bot không dùng vì câu này giống chuyện trong nhà. ${Anh()} viết lại cho khách đọc thì bot dùng được.`));
        if (r.toi_bot) { const i = tin.findLastIndex((t) => t.chu === cau && t.vai === "khach"); if (i >= 0) tin = tin.slice(0, i + 1); else tin.push({ vai: "khach", chu: cau }); await tra(cau); }
      } catch (x) { baoLoi(x); b.disabled = false; }
    } }, a, oNhap("Nhớ khi khách hỏi", d), h("div", { class: "hang" }, h("button", { type: "submit", class: "nut" }, "Dạy"), thoi && nut("Thôi", thoi, { kieu: "nut-chu" })));
    return thoi ? escForm(f, thoi) : f;
  };
  let dang = false; // một câu một lúc: bấm liền ba câu gợi ý thì câu trả lời lẫn vào nhau
  const khoaGui = (co) => { dang = co; for (const b of oHoi.querySelectorAll(".bk-cau-mau")) b.disabled = co; nutNhan.disabled = co; };
  async function tra(cau) {
    let c = cac.find((x) => x.chu === cau); if (!c) cac.push(c = cauMoi(cau));
    const cho = them("bot", h("span", { class: "bk-soan", role: "status" }, h("span", { class: "xoay" }), "Bot đang soạn")); c.tt = "dang"; veHoi(); khoaGui(true);
    let r;
    try { r = await goi("POST", D_ + "/thu", { tin }); } catch (e) { c.tt = ""; if (!c.mau && !c.cho.firstChild) cac = cac.filter((x) => x !== c); throw e; } finally { cho.remove(); khoaGui(false); if (!r) veHoi(); }
    const chua = !r.chu || r.thieu_y.length > 0, nhac = [r.nhac, r.xem].filter(Boolean).join(" ");
    if (r.chu) tin.push({ vai: "bot", chu: r.chu });
    c.tt = r.dung_vay ? "tot" : chua || nhac ? "chua" : "roi"; // máy chỉ chắc là đúng ở câu mẫu có sẵn đáp án, còn lại người đọc mới biết ổn hay chưa
    const oSua = h("div"), moDay = (san, ve) => { oSua.replaceChildren(oDay(cau, san, () => { oSua.replaceChildren(...ve); (ve[0] || nutSua).focus(); })); oSua.querySelector("textarea").focus(); };
    const nutSua = quan && !chua && nut("Sửa câu này", () => moDay(r.chu, []), { kieu: "nut-chu" });
    const nutDay = nut("Vẫn muốn dạy", () => moDay("", [nutDay]), { kieu: "nut-chu" }); // câu mẫu để xem bot có bịa không: bot hỏi người trực là đúng, đừng bày ô dạy như thể nó hỏng
    if (quan && chua) oSua.append(r.dung_vay ? nutDay : oDay(cau, ""));
    const dong = (chu) => h("p", { class: "nhac" }, bieu("canh_bao", 15), h("span", {}, chu));
    const ghi = h("div", { class: "nho bk-duoi" }, h("div", { class: "hang" }, r.lay_o.length > 0 && h("span", {}, `Lấy từ ${r.lay_o.join(" và ")}`), nutSua), r.dung_vay ? h("p", { class: "bk-dung" }, bieu("xong", 15), h("span", {}, r.nhom ? "Đúng rồi: khách đòi gặp người thì bot nhắc người trực." : "Đúng rồi: bot không biết thì hỏi người trực, không bịa.")) : [chua && dong(`Bot chưa biết: ${r.thieu_y.map((x) => x.y).join(", ") || r.goi}. Dạy luôn ở đây:`), nhac && dong(nhac)],
      r.don && h("p", {}, `Lên ${r.don.kieu === "don" ? "đơn" : "lịch"} nháp: ${r.don.mon.map((m) => `${m.sl} ${m.ten}`).join(", ")}${r.don.tong ? ", " + tien(r.don.tong) : ""} ${r.don.luc}`), oSua);
    const li = them("bot", r.chu || "(Bot để trống, đợi người trực viết)");
    ghi.li = li; (rong() ? c.cho : li).append(ghi); (c.ghi ||= []).push(ghi); veHoi();
    ds.scrollTop = ds.scrollHeight;
  }
  const gui = async (e) => {
    e.preventDefault(); const chu = oGo.value.trim(); if (!chu || dang) return;
    oGo.value = ""; const cua = them("khach", chu); tin.push({ vai: "khach", chu });
    try { await tra(chu); } catch (x_) { baoLoi(x_); tin.pop(); cua.remove(); oGo.value = chu; } // hỏng thì câu về lại ô để gửi lại
    if (matchMedia("(hover: hover)").matches && !o.querySelector(".bk-day") && (document.activeElement === document.body || oGo.form.contains(document.activeElement))) oGo.focus();
  };
  const oHoi = h("div"), oMau = h("ol", { class: "bk-mau", "aria-label": "Câu thử" }), oDu = h("p", { class: "nho", hidden: true }, bieu("xong", 14), " Đã thử đủ các câu hay hỏng.");
  const nhanMau = (c) => h("button", { type: "button", class: "bk-cau-mau " + (rong() ? "" : "nut"), disabled: dang, onclick: (e) => { oGo.value = c.chu; oGo.form.requestSubmit(); if (!e.detail || matchMedia("(hover: hover)").matches) oGo.focus(); } }, c.chu);
  const TT = { tot: ["xong", "Ổn"], roi: ["xong", "Đã thử"], chua: ["canh_bao", "Cần xem"] };
  function veHoi() {
    if (rong()) { // mỗi câu một dòng dựng một lần: đang gõ dạy ở câu này mà câu kia trả lời xong thì chữ và con trỏ còn nguyên
      for (const [i, c] of cac.entries()) {
        c.dong ||= h("li", {}, h("span", { class: "so-buoc" }), h("div", {}, nhanMau(c), c.cho)); c.dong.className = c.tt;
        c.dong.firstChild.replaceChildren(...(c.tt === "dang" ? [h("span", { class: "xoay" })] : TT[c.tt] ? [bieu(TT[c.tt][0], 14), h("span", { class: "an-mat" }, TT[c.tt][1])] : [h("span", { "aria-hidden": "true" }, String(i + 1))]));
      }
      datCon(oMau, cac.map((c) => c.dong)); datCon(oHoi, [oMau]);
    }
    else { const con = cac.filter((c) => c.mau && !c.tt); oHoi.replaceChildren(...(con.length ? [h("div", { class: "hang bk-hoi" }, con.map(nhanMau))] : [])); }
    oDu.hidden = !hoi?.length || cac.some((c) => c.mau && !TT[c.tt]);
  }
  const dauThu = h("div", { class: "ud-ten" }, h("h2", {}, "Thử nhắn cho bot"), nut("Làm lại từ đầu", () => { datLai(); ds.replaceChildren(); veHoi(); }, { kieu: "nut-chu" })), nhac = h("p", { class: "nho" }, "Đây là câu bot để sẵn cho người trực đọc rồi bấm Gửi. Thử thì không gửi gì ra ngoài.");
  const nutNhan = h("button", { type: "submit", class: "nut " + (hoi ? "" : "nut-xac-nhan") }, h("span", {}, "Nhắn"), may && bieu("mui_ten", 18)), oForm = h("form", { class: "hang bk-go", onsubmit: gui }, oGo, nutNhan);
  // Một bộ phần tử, hai cách bày; đổi bề rộng giữa chừng thì cuộc đang thử theo sang
  function xep() {
    for (const c of cac) for (const g of c.ghi || []) (rong() ? c.cho : g.li).append(g);
    o.replaceChildren(dauThu, nhac, ...(rong() ? [oHoi, oDu] : [ds, oHoi, oDu, oForm]));
    if (may) { may.o.replaceChildren(...(rong() ? [laMay.el] : [])); if (rong()) laMay.than.replaceChildren(ds, oForm); }
    veHoi(); ds.scrollTop = ds.scrollHeight;
  }
  if (may) maiRong.addEventListener("change", function doi() { o.isConnected ? xep() : maiRong.removeEventListener("change", doi); });
  xep();
}

// ---------- điều đã học ----------
function veHoc(o, x, quan) {
  const cho = x.hoc.filter((c) => !c.bat), roi = x.hoc.filter((c) => c.bat), lai = async () => { x = (await lay(D)).ds.find((b) => b.ma === x.ma); veHoc(o, x, quan); };
  const dong = (c) => {
    const el = h("li", {}), viec = (f) => bam(async () => { await f(); await lai(); });
    const xem = () => el.replaceChildren(...[h("p", { class: "kh-chu" }, h("strong", {}, "Khách: "), c.hoi), h("p", { class: "kh-chu" }, h("strong", {}, "Trả lời: "), c.dap), !c.bat && c.vi_sao && h("p", { class: "nhac" }, `Đợi ${anh()} vì: ` + c.vi_sao), h("div", { class: "hang" }, quan && !c.bat && nut("Dùng cho mọi khách", viec(() => goi("PATCH", `${D}/hoc/${c.ma}`, { bat: true }))), quan && nut("Sửa", sua, { kieu: "nut-chu" }), quan && nut("Bỏ", viec(() => goi("DELETE", `${D}/hoc/${c.ma}`)), { kieu: "nut-chu" }), h("span", { class: "nho" }, ngayGio(c.luc)))].filter(Boolean));
    const sua = () => { const a = h("textarea", { rows: "2", value: c.hoi, required: true }), b = h("textarea", { rows: "3", value: c.dap, required: true }); el.replaceChildren(bieuMau([oNhap("Khách hỏi", a), oNhap("Trả lời", b)], c.bat ? "Lưu" : "Lưu và dùng cho mọi khách", async () => { await goi("PATCH", `${D}/hoc/${c.ma}`, { hoi: a.value, dap: b.value, bat: true }); await lai(); }, nut("Thôi", xem))); };
    xem(); return el;
  };
  o.replaceChildren(...[h("h2", {}, "Học từ người trả lời"), h("p", { class: "nho" }, `Người sửa câu bot soạn rồi gửi thì câu đó vào đây. Câu có giá, giờ mới hay thông tin riêng thì đợi ${anh()} cho phép.`), cho.length > 0 && h("div", { class: "kh-nhom" }, h("h3", {}, `Đợi ${anh()} xem (${cho.length})`), h("ul", { class: "bk-hoc" }, cho.map(dong))), h("div", { class: "kh-nhom" }, h("h3", {}, `Đang dùng (${roi.length})`), roi.length ? h("ul", { class: "bk-hoc" }, roi.map(dong)) : h("p", { class: "nho" }, "Chưa có."))].filter(Boolean));
}

// Địa chỉ cũ, còn trong chuông và trang đã đánh dấu
export const trang = [{ ma: "bot-khach", nhu: "khach/bot", bt: "bot", trong: "khach", thu: 7, ve: (_, con) => location.replace("#/khach/bot" + (con ? "/" + con : "")) }];
