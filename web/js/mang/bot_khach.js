// Bot khách: lập bot, chọn chuyên gia, giờ trực, trả lời ai; chạy bộ đề và xem kết quả rồi mới bật tự trả lời; thử nhắn như khách; điều bot đã học.
import { h, bieu, nut, nutHinh, khoiLoi, bieuMau, oNhap, bao, baoLoi, hoiXoa, conTrong, congTac, NET } from "../dom.js";
import { escForm } from "../esc-form.js";
import { goi, lay } from "../goi.js";
import { khoiRieng } from "../rieng.js";
import { chonO, bam } from "./cong_su.js";
import { TEN_KENH, tien, viet, oTien, soTien, dauDs } from "./khach.js";
import { anh } from "../xung-ho.js";
import { ngayGio } from "../ngay-gio.js";

NET.bot = "M12 8V4H8M6 8h12a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2v-8a2 2 0 0 1 2-2ZM2 14h2M20 14h2M15 13v2M9 13v2";
const D = "/bot-khach", CHE = [["tat", "Tắt"], ["soan", "Soạn chờ duyệt"], ["tu", "Tự trả lời"]], THU = ["Hai", "Ba", "Tư", "Năm", "Sáu", "Bảy", "CN"];
const Y_CHE = { tat: "Bot không làm gì. Tin khách vẫn về hộp thư.", soan: "Bot soạn sẵn trong từng cuộc chat, người bấm Gửi thì khách mới nhận.", tu: "Bot trả lời ngay. Chỗ nào không khớp tài liệu thì không gửi mà gọi người." };
const di = (con) => { location.hash = "#/khach/bot" + (con ? "/" + con : ""); };

// Thẻ Bot trả lời của trang Khách
export async function veBotKhach(goc, con) {
  try {
    const r = await lay(D), lai = () => { goc.replaceChildren(); return veBotKhach(goc, con); };
    goc.classList.toggle("trang-con", con === "moi");
    if (con === "moi") return goc.append(veQuay(), h("section", { class: "the-kinh khoi" }, h("h1", {}, "Lập bot"), escForm(mau(r, null, async (t) => di((await goi("POST", D, t)).ma), () => di("")), () => di("")))), goc.querySelector("form input").focus();
    const x = r.ds.find((b) => b.ma === con);
    goc.classList.toggle("trang-con", !!x); x ? await veBot(goc, x, r, lai) : veDs(goc, r, lai);
  } catch (e) { goc.replaceChildren(khoiLoi(e, () => { goc.replaceChildren(); veBotKhach(goc, con); })); }
}
const veQuay = () => h("a", { class: "nut-chu cg-ve", href: "#/khach/bot" }, bieu("mui_ten", 14), "Mọi bot");
const huyChe = (c) => h("span", { class: "huy " + { tat: "", soan: "cho", tu: "tot" }[c] }, CHE.find(([m]) => m === c)[1]);
const veThu = (t) => (!t ? "Chưa chạy bộ đề" : t.trang_thai === "dang" ? `Đang chạy bộ đề, ${t.xong} trên ${t.tong} câu` : t.trang_thai === "hong" ? "Lần chạy bộ đề gần nhất bị dừng" : `Bộ đề đúng ${t.dat} trên ${t.tong} câu` + (t.cu ? ", nhưng tài liệu hay cách làm đã đổi từ lần đó" : ""));

function veDs(goc, r, lai) {
  const nutLap = r.quan_ly && nut("Lập bot", () => di("moi"), { bt: "them", kieu: "nut-xac-nhan" });
  if (!r.ds.length) return goc.append(conTrong("Chưa có bot nào.", nutLap));
  const ds = h("ul", { class: "ds-the kh-luoi" }, r.ds.map((x) => h("li", { class: "the-kinh ung-dung" }, h("div", { class: "ud-ten" }, h("h2", {}, h("a", { class: "bk-ten", href: "#/khach/bot/" + x.ma }, x.ten)), huyChe(x.che_do)),
    h("p", {}, `${x.dat.shop}. Theo cách làm của ${x.chuyen_gia?.ten || "một chuyên gia đã bỏ"}, đọc được ${x.mon} món có giá.`), h("p", { class: "nho" }, x.kenh.length ? "Trực ở " + x.kenh.map((k) => `${TEN_KENH[k.loai]} ${k.ten}`).join(", ") : "Chưa trực kênh nào"), h("p", { class: "nho" }, veThu(x.bai_thu)))));
  goc.append(dauDs(`${r.ds.length} bot`, ds, "Tìm bot", nutLap), ds);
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
  const g = d.gio || { thu: [0, 1, 2, 3, 4, 5, 6], tu: "08:00", den: "22:00" }, coGio = h("input", { type: "checkbox", checked: !!d.gio }), tu = h("input", { type: "time", value: g.tu }), den = h("input", { type: "time", value: g.den }), thu = THU.map((t, i) => h("label", { class: "o-thu" }, h("input", { type: "checkbox", checked: g.thu.includes(i) }), h("span", {}, t)));
  const oGio = h("div", { class: "khoi" }, h("fieldset", { class: "cac-thu" }, h("legend", {}, "Các ngày"), thu), h("div", { class: "hang bk-gio" }, oNhap("Từ", tu), oNhap("Đến", den)), h("p", { class: "nho" }, "Ngoài giờ này tin khách chờ người. Đến nhỏ hơn Từ là trực qua đêm.")); const veGio = () => { oGio.hidden = !coGio.checked; }; coGio.onchange = veGio; veGio();
  const kenh = r.kenh.map((k) => h("label", {}, h("input", { type: "checkbox", value: k.ma, checked: k.bot === x?.ma && !!x }), h("span", {}, `${TEN_KENH[k.loai]}: ${k.ten}`, k.bot && k.bot !== x?.ma && " (bot khác đang trực)")));
  return bieuMau([oNhap("Tên bot", ten, "Chỉ người trong nhà thấy."), oNhap("Tên tiệm", shop, "Tin đầu tiên bot luôn nói mình là trợ lý AI của tiệm này."), oNhap("Chuyên gia đứng sau", cg, "Bot làm theo cách của người này và đọc tài liệu riêng của người này, thêm Wiki và điều đã dặn Zero về tiệm. Giá vốn, doanh thu, chuyện nhân viên thì bot không thấy."), oNhap("Bot xưng là", xung),
    x && kenh.length > 0 && h("fieldset", { class: "tm-nhom" }, h("legend", {}, "Trực ở"), h("div", { class: "tm-chon" }, kenh)), h("label", { class: "o-chon" }, bl, "Trả lời cả bình luận dưới bài đăng, ai cũng đọc được"), oNhap("Trả lời ai", ai), oNhan, h("datalist", { id: "bk-nhan" }, r.nhan.map((t) => h("option", { value: t }))),
    oNhap("Đơn từ bao nhiêu tiền thì gọi người", muc, "0 là không giới hạn."), h("label", { class: "o-chon" }, coGio, "Chỉ trực trong một khung giờ"), oGio,
    h("details", { class: "cong-cu" }, h("summary", {}, bieu("mui_ten", 16), "Thêm lựa chọn"), h("div", { class: "khoi" }, oNhap("Người trả lời xong, sau bao nhiêu phút bot nhận lại", nhuong, "0 là chỉ khi bấm Giao lại bot."), oNhap("Đợi khách nhắn hết ý, giây", gom, "Khách nhắn liền vài tin thì trả lời một lần.")))].filter(Boolean),
  x ? "Lưu" : "Lập bot", () => {
    if (!(soTien(muc.firstChild) >= 0)) { muc.firstChild.focus(); throw { loi: "Mức tiền gọi người viết bằng số, ví dụ 5.000.000. Không giới hạn thì gõ 0." }; }
    return gui({ ten: ten.value, chuyen_gia: cg.value, dat: { shop: shop.value, xung: xung.value, ai: ai.value, nhan: nhan.value, binh_luan: bl.checked, muc_tien: soTien(muc.firstChild) ?? 0, nhuong: Number(nhuong.value), gom: Number(gom.value), gio: coGio.checked ? { thu: thu.flatMap((t, i) => (t.firstChild.checked ? [i] : [])), tu: tu.value, den: den.value } : null }, ...(x ? { kenh: kenh.map((k) => k.firstChild).filter((o) => o.checked).map((o) => o.value) } : {}) });
  }, nut("Thôi", thoi));
}

async function veBot(goc, x, r, lai) {
  const D_ = `${D}/${x.ma}`, quan = r.quan_ly, tren = h("section", { class: "the-kinh ung-dung" }), oBuoc = h("section", { class: "the-kinh khoi bk-buoc", "aria-label": "Các bước để bot tự trả lời" }), oDe = h("section", { class: "the-kinh ung-dung" }), oTl = h("section", { class: "the-kinh ung-dung" }), oHoc = h("section", { class: "the-kinh ung-dung" });
  // Bốn việc từ lúc lập bot tới lúc bot tự trả lời. Đủ cả bốn thì dải này biến mất.
  function veBuoc() {
    const t = x.bai_thu, dangChay = t?.trang_thai === "dang", con = r.kenh.filter((k) => k.bot !== x.ma);
    const ganKenh = chonO([["", "Chọn kênh"], ...con.map((k) => [k.ma, `${TEN_KENH[k.loai]}: ${k.ten}`])], "");
    ganKenh.setAttribute("aria-label", "Kênh bot sẽ trực"); ganKenh.onchange = async () => { try { x = await goi("PATCH", D_, { kenh: [...x.kenh.map((k) => k.ma), ganKenh.value] }); bao("Đã giao kênh cho bot."); veTren(); } catch (e) { baoLoi(e); } };
    const ds = [
      ["Thêm bảng giá", x.mon > 1, () => nut("Thêm tài liệu", async () => { await sanTl; oTl.querySelector(".rieng-them")?.click(); }, { bt: "them", kieu: "nut-xac-nhan" }), x.mon === 1 ? "Mới đọc được 1 món có giá, cần ít nhất 2." : ""],
      ["Chạy bộ đề, xem kết quả rồi bấm Tôi đã xem", !x.chua_tu || x.che_do === "tu", () => dangChay ? h("p", { class: "nho" }, h("span", { class: "xoay" }), `Đang chạy, ${t.xong} trên ${t.tong} câu`) : t?.trang_thai === "xong" && !t.cu ? nut("Xem kết quả", () => { const k = oDe.querySelector(".bk-ket"); if (k) k.open = true; oDe.scrollIntoView({ block: "start" }); }, { kieu: "nut-xac-nhan" }) : nut("Chạy bộ đề", bam(async () => { await goi("POST", D_ + "/bo-de"); await naplai(); await deLai(); }), { bt: "chay", kieu: "nut-xac-nhan" }), ""],
      ["Chọn kênh bot trực", x.kenh.length > 0, () => con.length ? ganKenh : h("a", { class: "nut", href: "#/khach/kenh/moi/" + x.ma }, "Nối kênh"), ""],
      ["Bật Tự trả lời", x.che_do === "tu", () => nut("Bật", bam(async () => { x = await goi("PATCH", D_, { che_do: "tu" }); bao("Bot bắt đầu tự trả lời khách."); veTren(); }), { kieu: "nut-xac-nhan" }), ""]], toi = ds.findIndex(([, da]) => !da);
    oBuoc.hidden = !quan || toi < 0;
    oBuoc.replaceChildren(h("h2", {}, `Còn ${ds.filter(([, da]) => !da).length} việc để bot tự trả lời khách`), h("ol", {}, ds.map(([ten, da, lam, them], i) => h("li", { class: da ? "da" : i === toi ? "toi" : "" }, h("span", { class: "so-buoc", "aria-hidden": "true" }, da ? bieu("xong", 15) : String(i + 1)), h("div", {}, h("p", {}, ten, da && h("span", { class: "an-mat" }, " (xong)")), them && h("p", { class: "nho" }, them), i === toi && lam())))));
  }
  const naplai = async () => { const moi = await lay(D); r.kenh = moi.kenh; x = moi.ds.find((b) => b.ma === x.ma) || x; veTren(); };
  const veTren = () => {
    veBuoc();
    const che = h("div", { class: "chon-tong bk-che", role: "radiogroup", "aria-label": "Chế độ" }, CHE.map(([m, t]) => h("label", {}, h("input", { type: "radio", name: "che", checked: x.che_do === m, disabled: !quan || m === "tu" && x.che_do !== "tu" && !!x.chua_tu, onchange: async () => { try { x = await goi("PATCH", D_, { che_do: m }); bao({ tat: "Đã tắt bot.", soan: "Bot sẽ soạn, người bấm gửi.", tu: "Bot bắt đầu tự trả lời khách." }[m]); } catch (e) { baoLoi(e); } veTren(); } }), h("span", {}, t))));
    tren.replaceChildren(...[h("h1", {}, x.ten), che, h("p", {}, Y_CHE[x.che_do]), quan && x.che_do !== "tu" && x.chua_tu && h("p", { class: "nho" }, "Chưa bật Tự trả lời được. " + x.chua_tu), h("p", { class: "nho" }, `${x.dat.shop}. ${x.kenh.length ? "Trực ở " + x.kenh.map((k) => `${TEN_KENH[k.loai]} ${k.ten}`).join(", ") + "." : "Chưa trực kênh nào, bấm Sửa để chọn."} Đơn từ ${tien(x.dat.muc_tien)} thì gọi người.` + (x.dat.gio ? ` Trực từ ${x.dat.gio.tu} đến ${x.dat.gio.den}.` : " Trực cả ngày.")),
      quan && h("div", { class: "hang" }, nut("Sửa", () => tren.replaceChildren(h("h1", {}, "Sửa " + x.ten), mau(r, x, async (t) => { await goi("PATCH", D_, t); bao("Đã lưu."); await lai(); }, veTren)), { bt: "sua" }), nut("Xoá bot", bam(async () => { await goi("DELETE", D_); di(""); bao(`Đã xoá ${x.ten}.`, { hoanTac: async () => { await goi("POST", D_ + "/lay-lai"); di(x.ma); } }); }), { kieu: "nut-chu" }))].filter(Boolean));
  };
  const oThu = h("section", { class: "the-kinh ung-dung bk-thu-khung" });
  goc.append(veQuay(), oBuoc, tren, h("div", { class: "bk-hai" }, oThu, oDe), oTl, oHoc);
  khungThu(oThu, D_, x);
  let sanTl = null; // khối tài liệu nạp xong chưa: nút Thêm tài liệu ở dải các bước hiện trước khối đó, bấm sớm thì đợi
  const deLai = () => veDe(oDe, D_, quan, naplai, () => x.kenh.length > 0);
  veTren(); deLai();
  if (x.chuyen_gia) sanTl = khoiRieng(oTl, "/chuyen-gia/" + x.chuyen_gia.ma, x.chuyen_gia.ten, quan, async (co) => {
    await naplai();
    return h("div", {}, h("p", {}, h("strong", {}, `Bot đọc được ${x.mon} món có giá.`), co && !x.mon && " Viết mỗi dòng một món kèm giá, ví dụ: Bánh sừng bò 30.000đ."), h("p", { class: "nho" }, "Sửa cách làm việc ở trang ", h("a", { href: "#/chuyen-gia/" + x.chuyen_gia.ma }, x.chuyen_gia.ten), "."));
  }).catch((e) => oTl.replaceChildren(khoiLoi(e)));
  veHoc(oHoc, x, quan);
}

// ---------- nhắn thử như khách ----------
function khungThu(o, D_, x) {
  let tin = [];
  const ds = h("ol", { class: "bk-thu", "aria-live": "polite" }), oGo = h("input", { type: "text", placeholder: "Gõ như khách nhắn", "aria-label": "Câu của khách" });
  const them = (vai, chu, phu) => { ds.append(h("li", { class: "kh-bong " + (vai === "khach" ? "vao" : "ra") }, h("div", { class: "kh-than-bong" }, h("p", { class: "kh-chu" }, chu)), phu)); ds.scrollTop = ds.scrollHeight; };
  const gui = async (e) => {
    e.preventDefault(); const chu = oGo.value.trim(), b = e.submitter || e.target.querySelector("[type=submit]"); if (!chu) return;
    oGo.value = ""; them("khach", chu); tin.push({ vai: "khach", chu }); b.disabled = true;
    try {
      const r = await goi("POST", D_ + "/thu", { tin });
      tin.push({ vai: "bot", chu: r.chu });
      them("bot", r.chu, h("div", { class: "nho" }, h("p", {}, `${viet(r.ms / 1000)} giây`), r.goi && h("p", { class: "nhac" }, bieu("canh_bao", 15), h("span", {}, `Gọi người. ${r.nhom}: ${r.goi}`)), r.nhap && h("details", {}, h("summary", {}, "Câu bot định nói mà bị chặn"), h("p", { class: "kh-chu" }, r.nhap)), r.don && h("p", {}, `Lên ${r.don.kieu === "don" ? "đơn" : "lịch"} nháp: ${r.don.mon.map((m) => `${m.sl} ${m.ten}`).join(", ")}${r.don.tong ? ", " + tien(r.don.tong) : ""} ${r.don.luc}`)));
    } catch (x_) { baoLoi(x_); tin.pop(); }
    b.disabled = false; oGo.focus();
  };
  o.append(h("div", { class: "ud-ten" }, h("h2", {}, "Thử nhắn cho bot"), nut("Làm lại từ đầu", () => { tin = []; ds.replaceChildren(); }, { kieu: "nut-chu" })), h("p", { class: "nho" }, "Không gửi gì ra ngoài, không vào hộp thư."), ds, h("form", { class: "hang bk-go", onsubmit: gui }, oGo, h("button", { type: "submit", class: "nut nut-xac-nhan" }, "Nhắn")));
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
    const xem = () => el.replaceChildren(...[h("p", { class: "kh-chu" }, h("strong", {}, "Khách: "), c.hoi), h("p", { class: "kh-chu" }, h("strong", {}, "Trả lời: "), c.dap), !c.bat && c.vi_sao && h("p", { class: "nhac" }, `Đợi ${anh()} vì: ` + c.vi_sao), h("div", { class: "hang" }, !c.bat && nut("Dùng cho mọi khách", viec(() => goi("PATCH", `${D}/hoc/${c.ma}`, { bat: true }))), nut("Sửa", sua, { kieu: "nut-chu" }), nut("Bỏ", viec(() => goi("DELETE", `${D}/hoc/${c.ma}`)), { kieu: "nut-chu" }), h("span", { class: "nho" }, ngayGio(c.luc)))].filter(Boolean));
    const sua = () => { const a = h("textarea", { rows: "2", value: c.hoi, required: true }), b = h("textarea", { rows: "3", value: c.dap, required: true }); el.replaceChildren(bieuMau([oNhap("Khách hỏi", a), oNhap("Trả lời", b)], c.bat ? "Lưu" : "Lưu và dùng cho mọi khách", async () => { await goi("PATCH", `${D}/hoc/${c.ma}`, { hoi: a.value, dap: b.value, bat: true }); await lai(); }, nut("Thôi", xem))); };
    xem(); return el;
  };
  o.replaceChildren(...[h("h2", {}, "Học từ người trả lời"), h("p", { class: "nho" }, `Người sửa câu bot soạn, hay trả lời câu bot chưa biết, thì vào đây. Câu có giá, giờ mới hay thông tin riêng thì đợi ${anh()} cho phép.`), cho.length > 0 && h("div", { class: "kh-nhom" }, h("h3", {}, `Đợi ${anh()} xem (${cho.length})`), h("ul", { class: "bk-hoc" }, cho.map(dong))), h("div", { class: "kh-nhom" }, h("h3", {}, `Đang dùng (${roi.length})`), roi.length ? h("ul", { class: "bk-hoc" }, roi.map(dong)) : h("p", { class: "nho" }, "Chưa có."))].filter(Boolean));
}

// Địa chỉ cũ, còn trong chuông và trang đã đánh dấu
export const trang = [{ ta: "Bot trả lời khách bằng bảng giá của tiệm.", ma: "bot-khach", ten: "Bot trả lời khách", bt: "bot", trong: "khach", thu: 7, ve: (_, con) => location.replace("#/khach/bot" + (con ? "/" + con : "")) }];
