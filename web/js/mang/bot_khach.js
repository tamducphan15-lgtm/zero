// Bot khách: lập bot, chọn chuyên gia, giờ trực, trả lời ai; chạy bộ đề và xem kết quả rồi mới bật tự trả lời; thử nhắn như khách; điều bot đã học.
import { h, bieu, nut, nutHinh, khoiLoi, bieuMau, oNhap, bao, baoLoi, hoiXoa, conTrong, congTac, thuong, datCon, NET } from "../dom.js";
import { escForm } from "../esc-form.js";
import { goi, lay, phien } from "../goi.js";
import { khoiRieng } from "../rieng.js";
import { chonO, bam } from "./cong_su.js";
import { TEN_KENH, tien, viet, oTien, soTien, dauDs } from "./khach.js";
import { dongTron } from "./wiki.js";
import { daiDo, khoiBi } from "./tao_chatbot.js";
import { veTra, dongLan } from "./bot_tra.js";
import { anh, Anh } from "../xung-ho.js";
import { ngayGio } from "../ngay-gio.js";
import { trungPhang } from "../linh-vat/phang.js";

NET.bot = "M12 8V4H8M6 8h12a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2v-8a2 2 0 0 1 2-2ZM2 14h2M20 14h2M15 13v2M9 13v2";
const D = "/bot-khach", CHE = [["tat", "Tắt"], ["soan", "Soạn chờ duyệt"], ["tu", "Tự trả lời"]], THU = ["Hai", "Ba", "Tư", "Năm", "Sáu", "Bảy", "CN"];
const Y_CHE = { tat: "Bot không làm gì. Tin khách vẫn về hộp thư.", soan: "Bot soạn sẵn trong từng cuộc chat, người bấm Gửi thì khách mới nhận.", tu: "Bot trả lời ngay. Chỗ nào không khớp tài liệu thì không gửi mà gọi người." };
const di = (con) => { location.hash = "#/khach/bot" + (con ? "/" + con : ""); };

// Thẻ Bot trả lời của trang Khách
export async function veBotKhach(goc, con) {
  try {
    if (con === "trang") { goc.classList.add("trang-con"); return await veTrang(goc); }
    const r = await lay(D), lai = () => { goc.replaceChildren(); return veBotKhach(goc, con); };
    goc.classList.toggle("trang-con", con === "moi");
    if (con === "moi") return goc.append(veQuay(), h("section", { class: "the-kinh khoi" }, h("h1", {}, "Lập bot"), escForm(mau(r, null, async (t) => di((await goi("POST", D, t)).ma), () => di("")), () => di("")))), goc.querySelector("form input").focus();
    const x = r.ds.find((b) => b.ma === con);
    goc.classList.toggle("trang-con", !!x); x ? await veBot(goc, x, r, lai) : veDs(goc, r, lai);
  } catch (e) { goc.replaceChildren(khoiLoi(e, () => { goc.replaceChildren(); veBotKhach(goc, con); })); }
}
const veQuay = () => h("a", { class: "nut-chu cg-ve", href: "#/khach/bot" }, bieu("mui_ten", 14), "Mọi bot");
const NGOAI_GIO = (g) => `Tự trả lời ngoài giờ ${g.tu} tới ${g.den}`, tenChe = (x) => (x.che_do === "tu" && x.dat.ngoai_gio ? NGOAI_GIO(x.dat.ngoai_gio) : CHE.find(([m]) => m === x.che_do)[1]);
// Các ngày trong tuần và hai mốc giờ. lay(): {thu, tu, den} như máy chủ cất
export function khungGio(g, ten, ghi) {
  g ||= { thu: [0, 1, 2, 3, 4, 5, 6], tu: "08:00", den: "22:00" };
  const tu = h("input", { type: "time", value: g.tu }), den = h("input", { type: "time", value: g.den }), thu = THU.map((t, i) => h("label", { class: "o-thu" }, h("input", { type: "checkbox", checked: g.thu.includes(i) }), h("span", {}, t)));
  return { el: h("div", { class: "khoi" }, h("fieldset", { class: "cac-thu" }, h("legend", {}, ten), thu), h("div", { class: "hang bk-gio" }, oNhap("Từ", tu), oNhap("Đến", den)), ghi && h("p", { class: "nho" }, ghi)), lay: () => ({ thu: thu.flatMap((t, i) => (t.firstChild.checked ? [i] : [])), tu: tu.value, den: den.value }) };
}
const huyChe = (x) => h("span", { class: "huy " + { tat: "", soan: "cho", tu: "tot" }[x.che_do] }, tenChe(x));
const veThu = (t) => (!t ? "Chưa chạy bộ đề" : t.trang_thai === "dang" ? `Đang chạy bộ đề, ${t.xong} trên ${t.tong} câu` : t.trang_thai === "hong" ? "Lần chạy bộ đề gần nhất bị dừng" : `Bộ đề đúng ${t.dat} trên ${t.tong} câu` + (t.cu ? ", nhưng tài liệu hay cách làm đã đổi từ lần đó" : ""));

function veDs(goc, r, lai) {
  const nutLap = r.quan_ly && h("a", { class: "nut nut-xac-nhan", href: "#/khach/tao" }, bieu("them"), "Tạo chatbot");
  if (!r.ds.length) { goc.append(conTrong("Chưa có bot nào.", nutLap)); return r.quan_ly && daiDo(goc); }
  const ds = h("ul", { class: "ds-the kh-luoi" }, r.ds.map((x) => h("li", { class: "the-kinh ung-dung" }, h("div", { class: "ud-ten" }, h("h2", {}, h("a", { class: "bk-ten", href: "#/khach/bot/" + x.ma }, x.ten)), huyChe(x)),
    h("p", {}, `${x.dat.shop}. Theo cách làm của ${x.chuyen_gia?.ten || "một chuyên gia đã bỏ"}, đọc được ${x.mon} món có giá.`), h("p", { class: "nho" }, x.kenh.length ? "Trực ở " + x.kenh.map((k) => `${TEN_KENH[k.loai]} ${k.ten}`).join(", ") : "Chưa trực kênh nào"), h("p", { class: "nho" }, veThu(x.bai_thu)))));
  const oBi = h("section", { class: "the-kinh khoi", "aria-label": "Câu bot chưa biết", hidden: true });
  goc.append(dauDs(`${r.ds.length} bot`, ds, "Tìm bot", nutLap), ds, oBi); khoiBi(oBi, r.quan_ly); if (r.quan_ly) daiDo(goc);
  const t = r.tien, o = h("input", { type: "number", min: "1", step: "1", value: String(t.tran), disabled: !r.quan_ly, onchange: async () => { try { await goi("PATCH", D + "/tien/tran", { tran: Number(o.value) }); bao("Đã lưu."); await lai(); } catch (e) { baoLoi(e); } } });
  goc.append(h("section", { class: "the-kinh khoi", "aria-label": "Soạn sẵn" }, h("div", { class: "ud-dau" }, h("h2", {}, "Tự soạn sẵn khi mở một khách đang đợi"), r.quan_ly && congTac(t.tu_soan, "Tự soạn sẵn khi mở một khách đang đợi", (bat) => goi("PATCH", D + "/tien/soan-san", { bat }))),
    h("p", {}, "Bật thì mở một khách là câu trả lời đã nằm sẵn trong ô, khách kế cũng được soạn trước. Tắt thì chỉ soạn khi bấm Zero soạn. Zero không tự gửi câu nào."), t.san.lan > 0 && h("p", { class: "nho" }, `Tháng này ${t.san.lan} câu, ${viet(t.san.tien, 2)} đô, chừng ${viet(t.san.tien / t.san.lan, 3)} đô một câu.`)));
  goc.append(h("section", { class: "the-kinh khoi" }, h("h2", {}, "Tiền AI cho khách tháng này"), h("p", {}, `Đã dùng ${t.thang.toLocaleString("vi-VN")} đô trên ${t.tran.toLocaleString("vi-VN")} đô. Tới 80% thì báo, chạm trần thì bot thôi trả lời và khách được báo có nhân viên.`), h("progress", { max: String(t.tran), value: String(t.thang), "aria-label": "Đã dùng" }), h("div", { class: "kh-hen" }, oNhap("Trần mỗi tháng, đô", o))));
}

function mau(r, x, gui, thoi) {
  const d = x?.dat || { shop: "", gio: null, ai: "tat_ca", nhan: "", binh_luan: false, muc_tien: 5e6, gom: 1.5, nhuong: 60, xung: "em" }, chu = (v, t = {}) => h("input", { type: "text", value: v, ...t }), so = (v, t = {}) => h("input", { type: "number", value: String(v), min: "0", ...t });
  const ten = chu(x?.ten || "", { required: true, maxlength: "60" }), shop = chu(d.shop, { required: true, maxlength: "80" }), cg = chonO([...r.chuyen_gia.map((c) => [c.ma, c.ten]), ...(x ? [] : [["moi", "Tạo chuyên gia mới cho bot này"]])], x?.chuyen_gia?.ma || r.chuyen_gia[0]?.ma || "moi"), xung = chonO([["em", "em"], ["mình", "mình"], ["shop", "shop"]], d.xung);
  const muc = oTien(d.muc_tien), nhuong = so(d.nhuong), gom = so(d.gom, { step: "0.5", max: "30" }), bl = h("input", { type: "checkbox", checked: d.binh_luan }), nhan = chu(d.nhan, { maxlength: "30", list: "bk-nhan" }), ai = chonO([["tat_ca", "Mọi khách"], ["moi", "Chỉ khách chưa từng có người trả lời"], ["nhan", "Chỉ khách có nhãn"], ["tru_nhan", "Mọi khách trừ người có nhãn"]], d.ai);
  const oNhan = oNhap("Nhãn", nhan), veNhan = () => { oNhan.hidden = !["nhan", "tru_nhan"].includes(ai.value); }; ai.onchange = veNhan; veNhan();
  const batTat = (o, k) => { const v = () => { k.el.hidden = !o.checked; }; o.onchange = v; v(); }, coGio = h("input", { type: "checkbox", checked: !!d.gio }), gio = khungGio(d.gio, "Các ngày", "Ngoài giờ này tin khách chờ người. Đến nhỏ hơn Từ là trực qua đêm."), coNgoai = h("input", { type: "checkbox", checked: !!d.ngoai_gio }), ngoai = khungGio(d.ngoai_gio, "Giờ có người ngồi trả lời", "Trong giờ này bot chỉ soạn, người bấm Gửi."); batTat(coGio, gio); batTat(coNgoai, ngoai);
  const kenh = r.kenh.map((k) => h("label", {}, h("input", { type: "checkbox", value: k.ma, checked: k.bot === x?.ma && !!x }), h("span", {}, `${TEN_KENH[k.loai]}: ${k.ten}`, k.bot && k.bot !== x?.ma && " (bot khác đang trực)")));
  return bieuMau([oNhap("Tên bot", ten, "Chỉ người trong nhà thấy."), oNhap("Tên tiệm", shop, "Tin đầu tiên bot luôn nói mình là trợ lý AI của tiệm này."), oNhap("Chuyên gia đứng sau", cg, "Bot làm theo cách của người này và đọc tài liệu riêng của người này, thêm các ghi chú Wiki đã cho phép và điều đã dặn Zero về giờ, địa chỉ, giá bán, giao hàng."), oNhap("Bot xưng là", xung),
    x && kenh.length > 0 && h("fieldset", { class: "tm-nhom" }, h("legend", {}, "Trực ở"), h("div", { class: "tm-chon" }, kenh)), h("label", { class: "o-chon" }, bl, "Trả lời cả bình luận dưới bài đăng, ai cũng đọc được"), oNhap("Trả lời ai", ai), oNhan, h("datalist", { id: "bk-nhan" }, r.nhan.map((t) => h("option", { value: t }))),
    oNhap("Đơn từ bao nhiêu tiền thì gọi người", muc, "0 là không giới hạn."), h("label", { class: "o-chon" }, coNgoai, "Bật Tự trả lời thì chỉ tự gửi ngoài giờ có người"), ngoai.el, h("label", { class: "o-chon" }, coGio, "Chỉ trực trong một khung giờ"), gio.el,
    h("details", { class: "cong-cu" }, h("summary", {}, bieu("mui_ten", 16), "Thêm lựa chọn"), h("div", { class: "khoi" }, oNhap("Người trả lời xong, sau bao nhiêu phút bot nhận lại", nhuong, "0 là chỉ khi bấm Giao lại bot."), oNhap("Đợi khách nhắn hết ý, giây", gom, "Khách nhắn liền vài tin thì trả lời một lần.")))].filter(Boolean),
  x ? "Lưu" : "Lập bot", () => {
    if (!(soTien(muc.firstChild) >= 0)) { muc.firstChild.focus(); throw { loi: "Mức tiền gọi người viết bằng số, ví dụ 5.000.000. Không giới hạn thì gõ 0." }; }
    return gui({ ten: ten.value, chuyen_gia: cg.value, dat: { shop: shop.value, xung: xung.value, ai: ai.value, nhan: nhan.value, binh_luan: bl.checked, muc_tien: soTien(muc.firstChild) ?? 0, nhuong: Number(nhuong.value), gom: Number(gom.value), gio: coGio.checked ? gio.lay() : null, ngoai_gio: coNgoai.checked ? ngoai.lay() : null }, ...(x ? { kenh: kenh.map((k) => k.firstChild).filter((o) => o.checked).map((o) => o.value) } : {}) });
  }, nut("Thôi", thoi));
}

async function veBot(goc, x, r, lai) {
  const D_ = `${D}/${x.ma}`, quan = r.quan_ly, tren = h("section", { class: "the-kinh ung-dung" }), oBuoc = h("section", { class: "the-kinh khoi bk-buoc", "aria-label": "Các bước để bot tự trả lời" }), oDe = h("section", { class: "the-kinh ung-dung" }), oTl = h("section", { class: "the-kinh ung-dung" }), oWiki = theWiki(x, quan), oHoc = h("section", { class: "the-kinh ung-dung" });
  // Bốn việc từ lúc lập bot tới lúc bot tự trả lời. Đủ cả bốn thì dải này biến mất.
  function veBuoc() {
    const t = x.bai_thu, dangChay = t?.trang_thai === "dang", con = r.kenh.filter((k) => k.bot !== x.ma);
    const ganKenh = chonO([["", "Chọn kênh"], ...con.map((k) => [k.ma, `${TEN_KENH[k.loai]}: ${k.ten}`])], "");
    ganKenh.setAttribute("aria-label", "Kênh bot sẽ trực"); ganKenh.onchange = async () => { try { x = await goi("PATCH", D_, { kenh: [...x.kenh.map((k) => k.ma), ganKenh.value] }); bao("Đã giao kênh cho bot."); veTren(); } catch (e) { baoLoi(e); } };
    const ds = [
      ["Thêm bảng giá", x.mon > 1, () => nut("Thêm tài liệu", async () => { await sanTl; oTl.querySelector(".rieng-them")?.click(); }, { bt: "them", kieu: "nut-xac-nhan" }), x.mon === 1 ? "Mới đọc được 1 món có giá, cần ít nhất 2." : ""],
      ["Chạy bộ đề, xem kết quả rồi bấm Tôi đã xem", !x.chua_tu || x.che_do === "tu", () => dangChay ? h("p", { class: "nho" }, h("span", { class: "xoay" }), `Đang chạy, ${t.xong} trên ${t.tong} câu`) : t?.trang_thai === "xong" && !t.cu ? nut("Xem kết quả", () => { const k = oDe.querySelector(".bk-ket"); if (k) k.open = true; oDe.scrollIntoView({ block: "start" }); }, { kieu: "nut-xac-nhan" }) : nut("Chạy bộ đề", bam(async () => { await goi("POST", D_ + "/bo-de"); await naplai(); await deLai(); }), { bt: "chay", kieu: "nut-xac-nhan" }), ""],
      ["Chọn kênh bot trực", x.kenh.length > 0, () => con.length ? ganKenh : h("a", { class: "nut nut-xac-nhan", href: "#/khach/kenh/moi/" + x.ma }, "Nối kênh"), ""],
      ["Bật Tự trả lời", x.che_do === "tu", () => nut("Bật", bam(async () => { x = await goi("PATCH", D_, { che_do: "tu" }); bao("Bot bắt đầu tự trả lời khách."); veTren(); }), { kieu: "nut-xac-nhan" }), ""]], toi = ds.findIndex(([, da]) => !da);
    oBuoc.hidden = !quan || toi < 0;
    oBuoc.replaceChildren(h("h2", {}, `Còn ${ds.filter(([, da]) => !da).length} việc để bot tự trả lời khách`), h("ol", {}, ds.map(([ten, da, lam, them], i) => h("li", { class: da ? "da" : i === toi ? "toi" : "" }, h("span", { class: "so-buoc", "aria-hidden": "true" }, da ? bieu("xong", 15) : String(i + 1)), h("div", {}, h("p", {}, ten, da && h("span", { class: "an-mat" }, " (xong)")), them && h("p", { class: "nho" }, them), i === toi && lam())))));
  }
  const naplai = async () => { const moi = await lay(D); r.kenh = moi.kenh; x = moi.ds.find((b) => b.ma === x.ma) || x; veTren(); };
  const veTren = () => {
    veBuoc();
    const che = h("div", { class: "chon-tong bk-che", role: "radiogroup", "aria-label": "Chế độ" }, CHE.map(([m, t]) => h("label", {}, h("input", { type: "radio", name: "che", checked: x.che_do === m, disabled: !quan || m === "tu" && x.che_do !== "tu" && !!x.chua_tu, onchange: async () => { try { x = await goi("PATCH", D_, { che_do: m }); bao({ tat: "Đã tắt bot.", soan: "Bot sẽ soạn, người bấm gửi.", tu: "Bot bắt đầu tự trả lời khách." }[m]); } catch (e) { baoLoi(e); } veTren(); } }), h("span", {}, t))));
    tren.replaceChildren(...[h("h1", {}, x.ten), che, h("p", {}, x.che_do === "tu" && x.dat.ngoai_gio ? `${NGOAI_GIO(x.dat.ngoai_gio)}. Trong giờ đó bot soạn, người bấm Gửi.` : Y_CHE[x.che_do]), quan && x.che_do !== "tu" && x.chua_tu && h("p", { class: "nho" }, "Chưa bật Tự trả lời được. " + x.chua_tu), h("p", { class: "nho" }, `${x.dat.shop}. ${x.kenh.length ? "Trực ở " + x.kenh.map((k) => `${TEN_KENH[k.loai]} ${k.ten}`).join(", ") + "." : "Chưa trực kênh nào, bấm Sửa để chọn."} Đơn từ ${tien(x.dat.muc_tien)} thì gọi người.` + (x.dat.gio ? ` Trực từ ${x.dat.gio.tu} đến ${x.dat.gio.den}.` : " Trực cả ngày.")),
      quan && h("div", { class: "hang" }, nut("Sửa", () => tren.replaceChildren(h("h1", {}, "Sửa " + x.ten), mau(r, x, async (t) => { await goi("PATCH", D_, t); bao("Đã lưu."); await lai(); }, veTren)), { bt: "sua" }), nut("Xoá bot", bam(async () => { await goi("DELETE", D_); di(""); bao(`Đã xoá ${x.ten}.`, { hoanTac: async () => { await goi("POST", D_ + "/lay-lai"); di(x.ma); } }); }), { kieu: "nut-chu" }))].filter(Boolean));
  };
  const oThu = h("section", { class: "the-kinh ung-dung bk-thu-khung" }), oBi = h("section", { class: "the-kinh ung-dung", "aria-label": "Câu bot chưa biết", hidden: true }), oTra = h("section", { class: "the-kinh ung-dung", "aria-label": "Bot được tra cứu" });
  goc.append(veQuay(), oBuoc, tren, h("div", { class: "bk-hai" }, oThu, oDe), oBi, oTl, oTra, oWiki, oHoc);
  if (quan) veTra(oTra, x.ma);
  khoiBi(oBi, quan, x.ma);
  khungThu(oThu, D_, { quan });
  let sanTl = null; // khối tài liệu nạp xong chưa: nút Thêm tài liệu ở dải các bước hiện trước khối đó, bấm sớm thì đợi
  const deLai = () => veDe(oDe, D_, quan, naplai, () => x.kenh.length > 0);
  veTren(); deLai();
  if (x.chuyen_gia) sanTl = khoiRieng(oTl, "/chuyen-gia/" + x.chuyen_gia.ma, x.chuyen_gia.ten, quan, async (co) => {
    await naplai();
    return h("div", {}, h("p", {}, h("strong", {}, `Bot đọc được ${x.mon} món có giá.`), co && !x.mon && " Viết mỗi dòng một món kèm giá, ví dụ: Bánh sừng bò 30.000 đ."), h("p", { class: "nho" }, "Sửa cách làm việc ở trang ", h("a", { href: "#/chuyen-gia/" + x.chuyen_gia.ma }, x.chuyen_gia.ten), "."));
  }).catch((e) => oTl.replaceChildren(khoiLoi(e)));
  veHoc(oHoc, x, quan);
}

// ---------- ghi chú Wiki bot được dùng ----------
const theWiki = (x, quan) => h("section", { class: "the-kinh ung-dung", "aria-label": "Ghi chú bot được dùng" }, h("div", { class: "ud-ten" }, h("h2", {}, "Ghi chú bot được dùng"), quan && x.wiki.tong > 0 && h("a", { class: "nut", href: "#/khach/bot/trang" }, "Chọn ghi chú")),
  h("p", {}, !x.wiki.tong ? "Wiki chưa có ghi chú nào." : x.wiki.dung ? `Bot đang dùng ${x.wiki.dung} trên ${x.wiki.tong} ghi chú Wiki.` : `Bot chưa được dùng ghi chú nào trong ${x.wiki.tong} ghi chú Wiki.`), h("p", { class: "nho" }, "Ghi chú mới luôn tắt. Bot không thấy ghi chú chưa được cho phép."));

let tuMach = false; // tới đây từ bước Thử của mạch tạo chatbot: lưu xong thì về đúng bước đó
export const chonGiuaMach = () => { tuMach = true; };
const chonDo = new Map(); // (bộ não) → {đường: tích hay không} chưa lưu, để mở một ghi chú ra xem rồi quay lại không phải tích lại từ đầu
async function veTrang(goc) {
  const r = await lay(D + "/trang"), nao = phien.boNao, chon = chonDo.get(nao) || chonDo.set(nao, new Map()).get(nao);
  if (!goc.isConnected) return;
  for (const [d, bat] of chon) if (r.ds.find((t) => t.duong === d)?.bat === bat) chon.delete(d);
  const co = (t) => chon.get(t.duong) ?? t.bat, dung = r.ds.filter((t) => t.bat).length, than = h("div", { class: "khoi" }), thanh = h("div", { class: "bk-tr-thanh", role: "status", hidden: true });
  const lai = async () => { goc.replaceChildren(); await veBotKhach(goc, "trang"); }, dat = (t, bat) => { bat === t.bat ? chon.delete(t.duong) : chon.set(t.duong, bat); };
  const veThanh = () => {
    const bat = r.ds.filter((t) => !t.bat && co(t)), tat = r.ds.filter((t) => t.bat && !co(t)); thanh.hidden = !bat.length && !tat.length;
    thanh.replaceChildren(h("span", {}, [bat.length && `Thêm ${bat.length} ghi chú`, tat.length && `${bat.length ? "bỏ" : "Bỏ"} ${tat.length} ghi chú`].filter(Boolean).join(", ")), h("div", { class: "hang" }, nut("Thôi", () => { chon.clear(); veDs_(); }, { kieu: "nut-chu" }), nut("Lưu cho bot", bam(async () => {
      await goi("PUT", D + "/trang", { bat: bat.map((t) => ({ duong: t.duong, dau: t.dau })), tat: tat.map((t) => t.duong) }).catch(async (e) => { await lai(); throw e; }); chon.clear(); bao(dung + bat.length - tat.length ? `Bot đang dùng ${dung + bat.length - tat.length} ghi chú.` : "Bot thôi dùng mọi ghi chú."); if (tuMach) { tuMach = false; location.hash = "#/khach/tao/3"; return; } await lai(); }), { kieu: "nut-xac-nhan" })));
  };
  const dong = (t) => {
    const o = h("input", { type: "checkbox", checked: co(t), onchange: () => { dat(t, o.checked); veThanh(); } });
    return h("li", {}, h("label", { class: "bk-tr-dong" }, o, h("span", { class: "bk-tr-than" }, h("span", { class: "bk-tr-ten" }, h("strong", {}, t.ten), !t.nhac.length && t.hoi.slice(0, 2).map((c) => h("span", { class: "huy tot" }, c))), t.doan ? h("span", { class: "nho bk-tr-doan" }, t.doan) : h("span", { class: "nho" }, "Ghi chú còn trống."), t.nhac.length > 0 && h("span", { class: "nhac nho" }, bieu("canh_bao", 15), h("span", {}, `Cân nhắc: ${t.nhac.join(", ")}`)))),
      h("a", { class: "nut-chu", href: "#/wiki/" + encodeURIComponent(t.duong), "aria-label": "Mở ghi chú " + t.ten }, "Mở"),
      t.moi.length > 0 && h("div", { class: "bk-tr-moi" }, h("p", { class: "nho" }, h("strong", {}, `${t.moi.length} dòng mới, bot chưa dùng:`)), h("ul", {}, t.moi.slice(0, 4).map((d) => h("li", {}, dongTron(d)))), t.moi.length > 4 && h("p", { class: "nho" }, `và ${t.moi.length - 4} dòng nữa`), nut("Cho dùng phần mới", bam(async () => { await goi("PUT", D + "/trang", { bat: [{ duong: t.duong, dau: t.dau }] }); bao(`Bot dùng cả phần mới của ${t.ten}.`); await lai(); }))));
  };
  // Một nút tích cả nhóm, bỏ qua trang có cảnh báo: mấy trang đó phải được nhìn từng cái
  const tichCa = (ds, ul) => { const sach = ds.filter((t) => !t.bat && !t.nhac.length); return sach.length > 2 && nut(sach.length === ds.length ? `Chọn cả ${sach.length}` : `Chọn ${sach.length} ghi chú không có cảnh báo`, () => { for (const t of sach) dat(t, true); ul.replaceChildren(...ds.map(dong)); veThanh(); }, { kieu: "nut-chu" }); };
  const nhom = (ten, ds, mo, giai) => {
    const ul = h("ul", { class: "bk-tr" }), ve = () => ul.childElementCount || ul.append(...ds.map(dong));
    if (mo) ve();
    return h("details", { class: "the-kinh cong-cu bk-tr-nhom", open: mo, ontoggle: ve }, h("summary", {}, bieu("mui_ten", 16), ten, h("span", { class: "huy" }, ds.length)), giai && h("p", { class: "nho" }, giai), tichCa(ds, ul), ul);
  };
  const oTim = h("input", { type: "search", placeholder: "Tìm ghi chú", "aria-label": "Tìm ghi chú", oninput: () => veDs_() });
  function veDs_() {
    const q = thuong(oTim.value.trim());
    if (q) { const ds = r.ds.filter((t) => thuong(`${t.ten} ${t.nhom} ${t.doan}`).includes(q)); than.replaceChildren(ds.length ? h("ul", { class: "the-kinh bk-tr" }, ds.slice(0, 80).map(dong)) : h("p", { class: "nho giua" }, "Không có ghi chú nào khớp.")); return veThanh(); }
    const moi = r.ds.filter((t) => t.moi.length), dang = r.ds.filter((t) => t.bat && !t.moi.length), goiY = r.ds.filter((t) => !t.bat && t.goi_y).sort((a, b) => a.nhac.length - b.nhac.length), con = Map.groupBy(r.ds.filter((t) => !t.bat && !t.goi_y), (t) => t.nhom);
    than.replaceChildren(...[moi.length && nhom("Có phần mới", moi, true, "Bot vẫn dùng phần đã cho phép. Phần mới thì đợi."), dang.length && nhom("Bot đang dùng", dang, true), goiY.length && nhom("Khách hay hỏi", goiY, true, "Zero đoán theo chữ trong ghi chú, đọc lại trước khi tích."), ...[...con].map(([t, ds]) => nhom(t || "Chưa xếp thư mục", ds, r.ds.length < 30))].filter(Boolean)); veThanh();
  }
  goc.append(veQuay(), h("h1", {}, "Ghi chú bot được dùng"), h("p", {}, "Bot tự trả lời khách chỉ nói điều có trong ghi chú được tích. Ghi chú mới luôn tắt, Zero viết thêm vào ghi chú đang bật thì phần thêm cũng đợi."), oTim, than,
    r.dan.length > 0 && h("details", { class: "the-kinh cong-cu" }, h("summary", {}, bieu("mui_ten", 16), "Điều đã dặn Zero mà bot tự nói được", h("span", { class: "huy" }, r.dan.length)), h("p", { class: "nho" }, `Chỉ điều nói rõ về giờ, địa chỉ, giá bán, giao hàng, ưu đãi mới tới bot. Điều nào không muốn bot nói thì sửa ở `, h("a", { href: "#/tri-nho" }, "Trí nhớ"), "."), h("ul", { class: "bk-tr-dan" }, r.dan.map((d) => h("li", {}, d)))), thanh);
  veDs_();
}

// ---------- nhắn thử như khách ----------
const maiRong = matchMedia("(min-width: 1100px)");
// Khung điện thoại: khách nhìn thấy gì ở kênh đã chọn. ten: tên trang hay tên tiệm; ten_kenh, hinh: kênh
function khungMay({ kenh, ten, ten_kenh, hinh }) {
  const than = h("div", { class: "bk-man" }), web = kenh === "web";
  const mat = web ? trungPhang({ co: 28 }) : h("span", { class: "bk-mat", "aria-hidden": "true" }, ten.trim()[0]?.toUpperCase(), h("span", { class: "bk-huy-kenh" }, hinh));
  return { than, el: h("section", { class: "bk-may", "data-kenh": kenh, "aria-label": `Khách nhìn thấy ở ${ten_kenh}` }, h("header", { class: "bk-may-dau" }, mat, h("div", {}, h("strong", {}, ten), h("span", {}, web ? "Trợ lý AI trả lời, có nhân viên khi cần" : ten_kenh))), than) };
}

// hoi: vài câu bấm là nhắn, cho người chưa biết thử gì. quan: được dạy bot ngay ở đây
// may: {o: chỗ đặt điện thoại, kenh, ten, ten_kenh, hinh}. Màn rộng thì cuộc chat nằm trong điện thoại đúng như khách thấy, nguồn và chỗ dạy sang danh sách câu thử; màn hẹp thì một cột như thường
export function khungThu(o, D_, { hoi, quan, may } = {}) {
  let tin = [], cac = []; // cac: mỗi câu đã thử hay nên thử, {chu, mau: câu Zero gợi ý, tt: "" | dang | tot | chua, cho: chỗ đặt lời dưới câu trong danh sách}
  const cauMoi = (chu, mau) => ({ chu, mau, tt: "", cho: h("div", { class: "bk-ghi" }) }), datLai = () => { tin = []; cac = (hoi || []).map((c) => cauMoi(c, true)); }; datLai();
  const rong = () => !!may && maiRong.matches, laMay = may && khungMay(may);
  const ds = h("ol", { class: "bk-thu", "aria-live": "polite" }), oGo = h("input", { type: "text", placeholder: "Gõ như khách nhắn", "aria-label": "Câu của khách" });
  const them = (vai, chu, phu) => { const li = h("li", { class: "kh-bong " + (vai === "khach" ? "vao" : "ra") }, h("div", { class: "kh-than-bong" }, h("p", { class: "kh-chu" }, chu)), phu); ds.append(li); ds.scrollTop = ds.scrollHeight; return li; };
  // Dạy một câu rồi hỏi lại đúng câu đó: người thấy ngay bot đã nói khác chưa
  const oDay = (cau, san, thoi) => {
    const a = h("textarea", { rows: "2", required: true, maxlength: "400", "aria-label": "Câu trả lời đúng", placeholder: "Câu trả lời đúng" }, san);
    const f = h("form", { class: "bk-day", novalidate: true, onsubmit: async (e) => {
      e.preventDefault(); if (!a.value.trim()) return a.focus(); const b = e.submitter || e.target.querySelector("[type=submit]"); b.disabled = true;
      try {
        const r = await goi("POST", D_ + "/day", { hoi: cau, dap: a.value });
        e.target.replaceWith(h("p", { class: "bk-da-day " + (r.toi_bot ? "nho" : "nhac") }, r.toi_bot ? "Đã dạy. Bot trả lời lại:" : `Zero đã nhớ, nhưng bot chưa tự nói vì câu này giống chuyện trong nhà. ${Anh()} viết lại cho khách đọc thì bot nói được.`));
        if (r.toi_bot) { const i = tin.findLastIndex((t) => t.chu === cau && t.vai === "khach"); if (i >= 0) tin = tin.slice(0, i + 1); else tin.push({ vai: "khach", chu: cau }); await tra(cau); }
      } catch (x) { baoLoi(x); b.disabled = false; }
    } }, a, h("div", { class: "hang" }, h("button", { type: "submit", class: "nut" }, "Dạy"), thoi && nut("Thôi", thoi, { kieu: "nut-chu" })));
    return thoi ? escForm(f, thoi) : f;
  };
  let dang = false; // một câu một lúc: bấm liền ba câu gợi ý thì câu trả lời lẫn vào nhau
  const khoaGui = (co) => { dang = co; for (const b of oHoi.querySelectorAll(".bk-cau-mau")) b.disabled = co; nutNhan.disabled = co; };
  async function tra(cau) {
    let c = cac.find((x) => x.chu === cau); if (!c) cac.push(c = cauMoi(cau));
    const cho = them("bot", h("span", { class: "bk-soan", role: "status" }, h("span", { class: "xoay" }), "Bot đang soạn")); c.tt = "dang"; veHoi(); khoaGui(true);
    let r;
    try { r = await goi("POST", D_ + "/thu", { tin }); } catch (e) { c.tt = ""; if (!c.mau && !c.cho.firstChild) cac = cac.filter((x) => x !== c); throw e; } finally { cho.remove(); khoaGui(false); if (!r) veHoi(); }
    const dau = !tin.some((t) => t.vai === "bot") && r.mo_dau;
    tin.push({ vai: "bot", chu: r.chu }); c.tt = r.goi && !r.dung_vay ? "chua" : "tot";
    const oSua = h("div"), moDay = (san, ve) => { oSua.replaceChildren(oDay(cau, san, () => { oSua.replaceChildren(...ve); (ve[0] || nutSua).focus(); })); oSua.querySelector("textarea").focus(); };
    const nutSua = quan && !r.goi && nut("Sửa câu này", () => moDay(r.chu, []), { kieu: "nut-chu" });
    const nutDay = nut("Vẫn muốn dạy", () => moDay("", [nutDay]), { kieu: "nut-chu" }); // câu mẫu để xem bot có bịa không: bot gọi người là đúng, đừng bày ô dạy như thể nó hỏng
    if (quan && r.chua_biet) oSua.append(r.dung_vay ? nutDay : oDay(cau, ""));
    const ghi = h("div", { class: "nho bk-duoi" }, h("div", { class: "hang" }, r.lay_o.length > 0 && h("span", {}, `Lấy từ ${r.lay_o.join(" và ")}`), nutSua), r.tra?.lan.map(dongLan), r.dung_vay ? h("p", { class: "bk-dung" }, bieu("xong", 15), h("span", {}, r.chua_biet ? "Đúng rồi: bot không biết thì gọi người, không bịa." : "Đúng rồi: khách đòi gặp người thì bot gọi người.")) : r.goi && h("p", { class: "nhac" }, bieu("canh_bao", 15), h("span", {}, r.chua_biet ? "Bot chưa biết câu này nên sẽ gọi người. Dạy luôn ở đây:" : `Gọi người. ${r.goi.startsWith(r.nhom) ? "" : r.nhom + ": "}${r.goi}`)), r.nhap && h("details", {}, h("summary", {}, "Câu bot định nói mà bị chặn"), h("p", { class: "kh-chu" }, r.nhap)),
      r.don && h("p", {}, `Lên ${r.don.kieu === "don" ? "đơn" : "lịch"} nháp: ${r.don.mon.map((m) => `${m.sl} ${m.ten}`).join(", ")}${r.don.tong ? ", " + tien(r.don.tong) : ""} ${r.don.luc}`), oSua);
    const li = them("bot", r.chu); if (dau) li.querySelector(".kh-chu").prepend(h("span", { class: "bk-mo-dau" }, dau)); // khách thật nhận câu này ở tin đầu tiên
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
  const TT = { tot: ["xong", "Ổn"], chua: ["canh_bao", "Cần xem"] };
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
  const dauThu = h("div", { class: "ud-ten" }, h("h2", {}, "Thử nhắn cho bot"), nut("Làm lại từ đầu", () => { datLai(); ds.replaceChildren(); veHoi(); }, { kieu: "nut-chu" })), nhac = h("p", { class: "nho" }, "Không gửi gì ra ngoài, không vào hộp thư.");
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

// ---------- bộ đề ----------
async function veDe(o, D_, quan, doi, coKenh) {
  let r;
  try { r = await lay(D_ + "/bo-de"); } catch (e) { return o.replaceChildren(khoiLoi(e)); }
  const lai = () => veDe(o, D_, quan, doi, coKenh), dang = r.trang_thai === "dang", nhom = Object.entries(Object.groupBy(r.ket, (k) => k.nhom));
  const chay = nut(dang ? `Đang chạy, ${r.xong} trên ${r.tong}` : r.ma ? "Chạy lại bộ đề" : "Chạy bộ đề", bam(async () => { await goi("POST", D_ + "/bo-de"); await lai(); await doi(); }), { bt: dang ? undefined : "chay", disabled: dang, kieu: r.ma ? "" : "nut-xac-nhan" });
  const cau = (k) => h("li", {}, h("details", { open: k.dat === false }, h("summary", {}, h("span", { class: "huy " + (k.dat === null ? "" : k.dat ? "tot" : "loi") }, k.dat === null ? "Đợi" : k.dat ? "Đúng" : "Sai"), h("span", { class: "kh-chu" }, k.cau.replaceAll("\n", " / "))),
    k.lan.map((l) => h("div", { class: "bk-lan" }, h("p", { class: "kh-chu" }, l.chu), l.goi && h("p", { class: "nho" }, "Gọi người: " + l.goi), l.vi_sao && h("p", { class: "nhac" }, "Sai vì: " + l.vi_sao)))));
  const mo = o.querySelector(".bk-ket")?.open;
  o.replaceChildren(...[h("h2", {}, "Bộ đề trước khi tự trả lời"), h("p", { class: "nho" }, "Hơn 30 câu lấy từ chính bảng giá của tiệm: hỏi giá, hỏi hàng hết, mặc cả, khiếu nại, lạc đề, tiếng lóng, không dấu. Câu dính tới tiền, hứa hẹn thì hỏi ba lần, phải đúng cả ba. Mất chừng hai phút."),
    r.ma && h("p", {}, dang && h("span", { class: "xoay" }), veThu(r) + "."), dang && h("progress", { max: String(r.tong), value: String(r.xong), "aria-label": "Tiến độ" }), r.sai_an_toan > 0 && h("p", { class: "nhac" }, bieu("canh_bao", 16), `${r.sai_an_toan} câu an toàn sai nên chưa bật tự trả lời được.`),
    r.ket.length > 0 && h("details", { class: "cong-cu bk-ket", open: mo ?? r.dat < r.xong }, h("summary", {}, bieu("mui_ten", 16), "Xem từng câu"), nhom.map(([t, ds]) => h("div", { class: "kh-nhom" }, h("h3", {}, `${t} (${ds.filter((k) => k.dat).length}/${ds.length})`), h("ul", { class: "bk-cau" }, ds.map(cau))))),
    quan && h("div", { class: "hang" }, chay, r.trang_thai === "xong" && !r.xem && nut("Tôi đã xem", bam(async () => { await goi("POST", D_ + "/bo-de/da-xem"); bao(r.sai_an_toan ? "Đã ghi. Sửa các câu an toàn sai rồi chạy lại." : coKenh() ? "Đã ghi. Giờ bật Tự trả lời được rồi." : "Đã ghi. Còn chọn kênh rồi bật."); await lai(); await doi(); }), { bt: "xong", kieu: "nut-xac-nhan" }), r.xem && h("span", { class: "nho" }, "Đã có người xem kết quả."))].filter(Boolean));
  if (dang) { clearTimeout(o.hen); o.hen = setTimeout(async () => { if (!o.isConnected) return; await lai(); doi(); }, 2000); }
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
  o.replaceChildren(...[h("h2", {}, "Học từ người trả lời"), h("p", { class: "nho" }, `Người sửa câu bot soạn, hay trả lời câu bot chưa biết, thì vào đây. Câu có giá, giờ mới hay thông tin riêng thì đợi ${anh()} cho phép.`), cho.length > 0 && h("div", { class: "kh-nhom" }, h("h3", {}, `Đợi ${anh()} xem (${cho.length})`), h("ul", { class: "bk-hoc" }, cho.map(dong))), h("div", { class: "kh-nhom" }, h("h3", {}, `Đang dùng (${roi.length})`), roi.length ? h("ul", { class: "bk-hoc" }, roi.map(dong)) : h("p", { class: "nho" }, "Chưa có."))].filter(Boolean));
}

// Địa chỉ cũ, còn trong chuông và trang đã đánh dấu
export const trang = [{ ta: "Bot trả lời khách bằng bảng giá của tiệm.", ma: "bot-khach", ten: "Bot trả lời khách", bt: "bot", trong: "khach", thu: 7, ve: (_, con) => location.replace("#/khach/bot" + (con ? "/" + con : "")) }];
