// Trang Sự kiện: nơi chuyện bên ngoài đi vào Zero. Người chỉ bấm chọn ô của sự kiện mẫu, không phải viết đường dẫn.
import { laMoi } from "../mang-viec.js";
import { h, bieu, nut, nutHinh, congTac, khoiLoi, bieuMau, oNhap, bao, baoLoi, hoiXoa, chepChu, gonTen, thuong, escDong, khungDs, conTrong } from "../dom.js";
import { goi, lay } from "../goi.js";
import { thucDon } from "../tep/xem.js";
import { chuGon } from "./cong_su.js";
import { anh } from "../xung-ho.js";
import { ngayGio } from "../ngay-gio.js";

const LOAI = { trang: ["hoi", "Canh một trang web"], ung_dung: ["ung_dung", "Canh thư, dòng mới trong ứng dụng"], webhook: ["nhap_vao", "Dịch vụ khác gọi vào"] };
const XEM = [["doi", "Có gì đổi"], ["chu", "Có chữ này"], ["gia", "Giá"]];
// 45 là "45 phút", 720 là "12 giờ", 2880 là "2 ngày"
const phutChu = (p) => (p % 1440 === 0 ? `${p / 1440} ngày` : p % 60 === 0 ? `${p / 60} giờ` : p > 60 ? `${Math.floor(p / 60)} giờ ${p % 60} phút` : `${p} phút`);
const PHUT = [[5, "5 phút"], [15, "15 phút"], [30, "30 phút"], [60, "1 giờ"], [180, "3 giờ"], [1440, "1 ngày"]];
const LAM = [["viec", "Giao cho Zero làm"], ["cong_cu", "Gọi thẳng một việc của ứng dụng"], ["bao", "Chỉ báo cho tôi"]];
const PHEP = [["bang", "bằng"], ["chua", "có chữ"], ["lon_hon", "lớn hơn"], ["nho_hon", "nhỏ hơn"]];
const RA_SAO = { cho: ["Đang đợi", "cho"], dang: ["Đang làm", ""], xong: ["Xong", "tot"], hong: ["Hỏng", "loi"], bo_qua: ["Bỏ qua", ""], chua_lam: ["Chưa làm", "cho"] };
const duong = (n) => "/su-kien/" + n.ma;
const GAN = { cho: "đang đợi tới lượt", dang: "Zero đang làm", xong: "đã xong", hong: "chưa làm được", bo_qua: "đã bỏ qua" };
const NOI_TG = () => ["Chưa nối Telegram nên chỉ báo ở chuông. ", h("a", { href: "#/ung-dung" }, "Nối ở trang Ứng dụng"), "."];

const chonMot = (ten, cap, co, doi) => h("div", { class: "chon-tong sk-chon", role: "radiogroup", "aria-label": ten }, cap.map(([ma, chu]) =>
  h("label", {}, h("input", { type: "radio", name: ten, value: ma, checked: ma === co, onchange: () => doi(ma) }), h("span", {}, chu))));
const danhDau = (co, chu, doi) => h("label", { class: "o-chon" }, h("input", { type: "checkbox", checked: co, onchange: (e) => doi?.(e.target.checked) }), chu);

// ---------- chọn một việc của ứng dụng, điền các ô của nó ----------
let khoUngDung;
function chonViec(duoc, co, ghi) {
  let oVao = null;
  const app = h("select", { required: true, onchange: () => veViec() }), viec = h("select", { required: true, onchange: () => veTham() }), oTham = h("div", { class: "khoi" }), el = h("div", { class: "khoi" });
  const cacViec = () => khoUngDung.find((u) => u.ma === app.value)?.cong_cu.filter(duoc) || [];
  const thuCua = () => (duoc.canh && khoUngDung.find((u) => u.ma === app.value)?.thu) || null; // hộp thư: Zero biết sẵn phải xem bằng việc nào, điền gì
  function veViec() {
    viec.replaceChildren(...cacViec().map((c) => h("option", { value: c.ten, selected: c.ten === (co?.cong_cu || thuCua()?.cong_cu) }, thuCua()?.cong_cu === c.ten ? "Có thư mới" : c.mo_ta ? c.mo_ta.slice(0, 70) : c.ten)));
    veTham();
  }
  function veTham() {
    const k = cacViec().find((c) => c.ten === viec.value)?.khuon || {}, cu = co?.ung_dung === app.value && co.cong_cu === viec.value ? co.tham_so : thuCua()?.cong_cu === viec.value ? thuCua().tham_so : {}, can = k.required || [];
    const ds = Object.entries(k.properties || {}).sort(([a], [b]) => can.includes(b) - can.includes(a));
    oTham.replaceChildren(...(ds.length ? ds.map(([ten, p]) => oNhap(ten + (can.includes(ten) ? "" : " (không bắt buộc)"), h("input", { type: "text", name: ten, value: cu[ten] || "", required: can.includes(ten), onfocus: (e) => { oVao = e.target; } }), p.description?.slice(0, 160)))
      : [h("p", { class: "nho" }, "Việc này không cần điền gì thêm.")]));
    oVao = oTham.querySelector("input");
  }
  async function ve() {
    el.replaceChildren(h("p", { class: "nho" }, "Đang xem các ứng dụng đã nối"));
    khoUngDung = await lay("/su-kien/ung-dung");
    const ds = khoUngDung.filter((u) => u.cong_cu.some(duoc));
    if (!ds.length) return el.replaceChildren(h("p", {}, "Chưa có ứng dụng nào dùng được ở đây. ", h("a", { href: "#/ung-dung" }, "Nối ứng dụng")));
    app.replaceChildren(...ds.map((u) => h("option", { value: u.ma, selected: u.ma === co?.ung_dung }, u.ten)));
    el.replaceChildren(oNhap("Ứng dụng", app), oNhap("Việc cần gọi", viec, ghi), oTham);
    veViec();
  }
  return {
    el, ve, doc: () => ({ ung_dung: app.value, cong_cu: viec.value, tham_so: Object.fromEntries([...oTham.querySelectorAll("input")].map((o) => [o.name, o.value])) }),
    dien: (ten) => { if (!oVao?.isConnected) return false; oVao.setRangeText(`{${ten}}`, oVao.selectionStart ?? oVao.value.length, oVao.selectionEnd ?? oVao.value.length, "end"); oVao.focus(); return true; },
  };
}

// ---------- canh gì ----------
function phanCanh(loai, c) {
  const phut = h("select", {}, (PHUT.some(([p]) => p === c?.phut) || !c ? PHUT : [[c.phut, phutChu(c.phut)], ...PHUT]).filter(([p]) => p >= (loai === "trang" ? 15 : 5)).map(([p, t]) => h("option", { value: String(p), selected: p === (c?.phut || 60) }, t))), oPhut = oNhap("Bao lâu xem một lần", phut);
  if (loai === "ung_dung") {
    const v = chonViec(Object.assign((x) => x.chi_doc, { canh: true }), c, "Chỉ những việc xem, không làm đổi gì.");
    v.ve().catch(baoLoi);
    return { el: h("div", { class: "khoi" }, v.el, h("p", { class: "nho" }, "Lần đầu Zero chỉ ghi nhớ các dòng đang có, sau đó có dòng mới mới báo. Ô ngày thì gõ {hôm nay}."), oPhut), doc: () => ({ ...v.doc(), phut: Number(phut.value) }) };
  }
  let xem = c?.xem || "doi";
  const url = h("input", { type: "text", inputmode: "url", required: true, value: c?.url || "", placeholder: "https://vidu.vn/ao-khoac" }), chu = h("input", { type: "text", required: true, value: c?.chu || "", placeholder: "Còn hàng" });
  const mon = h("input", { type: "text", value: c?.mon || "" }), muc = h("input", { type: "text", value: c?.muc ? c.muc.toLocaleString("vi-VN") + " đ" : "", placeholder: "900.000 đ" }), them = h("div", { class: "khoi" });
  const oChu = oNhap("Chữ cần đợi", chu), oMuc = oNhap("Báo khi giá bằng hoặc dưới", muc, "Để trống thì giá đổi là báo."), oMon = oNhap("Tên món", mon, "Chỉ cần khi trang có nhiều giá. Ghi đúng như trên trang.");
  const ve = () => them.replaceChildren(...{ doi: [], chu: [oChu], gia: [oMuc, oMon] }[xem]);
  ve();
  return {
    el: h("div", { class: "khoi" }, oNhap("Địa chỉ trang", url), h("p", { class: "sk-nhan" }, "Báo khi"), chonMot("xem" + Math.random(), XEM, xem, (m) => { xem = m; ve(); }), them, oPhut),
    doc: () => ({ url: url.value.trim(), xem, chu: xem === "chu" ? chu.value : "", mon: xem === "gia" ? mon.value : "", muc: xem === "gia" ? muc.value : "", phut: Number(phut.value) }),
  };
}

// ---------- khi có sự kiện thì làm gì ----------
function phanLam(n, coTelegram, san = "viec") {
  let lam = (laMoi() && n?.lam === "cong_cu" ? "" : n?.lam) || san;
  const giao = h("textarea", { rows: "3", required: true, maxlength: "4000", value: n?.dich.giao || "", placeholder: "Ví dụ: Xem đơn này còn đủ hàng không, thiếu thì nói rõ mã nào." });
  const gom = danhDau(n?.gom, "Nhiều tin tới gần nhau thì gom làm một lần"), telegram = danhDau(coTelegram && (n ? n.telegram : true), "Nhắn cả qua Telegram");
  telegram.firstChild.disabled = !coTelegram; telegram.classList.toggle("sk-mo", !coTelegram);
  const than = h("div", { class: "khoi" }), v = chonViec((c) => !c.hoi_truoc, n?.lam === "cong_cu" ? n.dich : null, "Chạy ngay, không qua AI. Việc tiêu tiền hoặc xoá hẳn thì không có ở đây.");
  async function ve() {
    if (lam === "viec") than.replaceChildren(oNhap("Zero làm gì với sự kiện đó?", giao, "Kết quả hiện ở chuông. Việc này cũng nằm ở trang Việc."), gom);
    else if (lam === "bao") than.replaceChildren(telegram, coTelegram ? "" : h("p", { class: "nho" }, NOI_TG()), gom);
    else { than.replaceChildren(v.el); await v.ve(); }
  }
  ve().catch(baoLoi);
  return {
    el: h("div", { class: "khoi" }, h("p", { class: "sk-nhan" }, "Khi có tin mới thì"), chonMot("lam" + (n?.ma || ""), laMoi() ? LAM.filter(([m]) => m !== "cong_cu") : LAM, lam, (m) => { lam = m; ve().catch(baoLoi); }), than),
    doc: () => ({ lam, gom: gom.firstChild.checked, ...(coTelegram ? { telegram: telegram.firstChild.checked } : {}), dich: lam === "viec" ? { giao: giao.value } : lam === "cong_cu" ? v.doc() : {} }),
    dien: (ten) => lam === "cong_cu" && v.dien(ten),
    dangGoi: () => lam === "cong_cu",
  };
}

// ---------- chọn ô của sự kiện mẫu ----------
function phanO(n, mau, lam) {
  const loc = n.loc.map((d) => ({ ...d })), chon = new Map(n.chon.map((c) => [c.ten, c.o])), dsLoc = h("div", { class: "khoi" });
  const veLoc = () => dsLoc.replaceChildren(...loc.map((d, i) => h("div", { class: "sk-loc" }, h("span", {}, d.ten), h("select", { "aria-label": "Cách so", onchange: (e) => { d.phep = e.target.value; } }, PHEP.map(([m, c]) => h("option", { value: m, selected: m === d.phep }, c))),
    h("input", { type: "text", required: true, "aria-label": "Giá trị của " + d.ten, value: d.gia, oninput: (e) => { d.gia = e.target.value; } }), nutHinh("dong", "Bỏ điều kiện này", () => { loc.splice(i, 1); veLoc(); }))));
  veLoc();
  const dong = (t) => h("li", {}, h("button", { type: "button", class: "sk-o", title: "Điền vào ô đang chọn", onclick: () => { if (!lam.dien(t.ten)) bao("Bấm vào một ô của việc cần gọi trước, rồi bấm tên này để điền."); }, disabled: !lam.dangGoi() }, t.ten),
    h("span", { class: "nho" }, t.gia.slice(0, 80)), h("span", { class: "sk-o-nut" }, danhDau(chon.has(t.ten), "Lấy", (c) => (c ? chon.set(t.ten, t.o) : chon.delete(t.ten))),
      nut("Đặt điều kiện", () => { loc.push({ o: t.o, ten: t.ten, phep: "bang", gia: t.gia }); veLoc(); dsLoc.lastChild.querySelector("input").focus(); }, { kieu: "nut-chu" })));
  return {
    el: h("div", { class: "khoi" }, h("p", { class: "sk-nhan" }, "Tin gần nhất có những ô này"), mau ? [h("p", { class: "nho" }, "Không chọn Lấy ô nào thì Zero nhận hết. Đặt điều kiện thì tin không khớp được bỏ qua."), h("ul", { class: "sk-cac-o" }, mau.o.map(dong))]
      : h("p", { class: "nho" }, "Chưa có tin nào tới. Khi có tin đầu tiên thì bấm Sửa để chọn ô và đặt điều kiện."), dsLoc),
    doc: () => ({ loc, chon: [...chon.values()] }),
  };
}

// ---------- một nguồn ----------
function hienDiaChi(dc) {
  const chep = nut("Chép", () => chepChu(dc, chep), { bt: "chep", kieu: "nut-xac-nhan" });
  return h("div", { class: "con-nghi sk-dia-chi" }, bieu("canh_bao", 18), h("div", { class: "khoi" }, h("p", {}, h("strong", {}, "Chép địa chỉ này ngay. "), "Đây là lần duy nhất Zero cho xem, mất thì bấm Đổi mã."), h("p", { class: "dia-chi" }, dc), h("div", { class: "hang" }, chep),
    h("p", { class: "nho" }, "Dán địa chỉ này vào chỗ dịch vụ kia hỏi nơi nhận tin, thường gọi là webhook. ", dc.includes("//127.0.0.1") ? ["Zero đang chỉ mở trong máy này nên lúc này chỉ chương trình trên máy này gọi được. Muốn dịch vụ trên mạng gọi được thì bật tên miền ở trang ", h("a", { href: "#/tu-xa" }, "Dùng từ xa"), ", rồi bấm Đổi mã để lấy địa chỉ mới."] : "Địa chỉ này đi theo cách Dùng từ xa đang bật, đổi cách thì bấm Đổi mã để lấy địa chỉ mới.")));
}

function tomTat(n) {
  if (n.lam === "viec") return ["Giao Zero: ", n.dich.giao];
  if (n.lam === "cong_cu") return ["Gọi thẳng: ", n.dich.cong_cu];
  return [n.telegram && n.co_telegram ? "Báo ở chuông và Telegram" : "Báo ở chuông"];
}
// Tin vừa tới thì Zero đang làm gì với nó, bấm là tới đúng việc đó.
function tinGan(n, moTin) {
  const c = n.cuoi;
  if (!c) return null;
  const chu = c.cho_bam ? `đang chờ ${anh()} duyệt` : n.lam !== "viec" && c.trang_thai === "xong" ? (n.lam === "bao" ? "đã báo ở chuông" : "đã gọi ứng dụng") : c.trang_thai === "chua_lam" ? "chưa làm, " + c.loi[0].toLowerCase() + c.loi.slice(1).replace(/\.$/, "") : GAN[c.trang_thai];
  return h("p", { class: "sk-gan" }, h("span", {}, `Tin gần nhất ${ngayGio(c.luc)}: `, h("strong", { class: c.cho_bam ? "sk-cho" : "" }, chu), "."),
    c.viec ? h("a", { class: "nut-chu", href: "#/viec/" + c.viec }, c.cho_bam ? "Mở để duyệt" : c.trang_thai === "xong" ? "Xem kết quả" : "Xem việc", bieu("mui_ten", 14)) : nut("Xem tin", moTin, { kieu: "nut-chu" }));
}

function veTin(s, nap) {
  const [ten, mau] = RA_SAO[s.trang_thai];
  const lai = nut("Chạy lại", async (e) => { e.currentTarget.disabled = true; try { await goi("POST", `/su-kien/tin/${s.ma}/chay-lai`); await nap(); } catch (x) { baoLoi(x); } }, { bt: "thu_lai", kieu: "nut-chu" });
  return h("li", {}, h("details", { "data-ma": s.ma }, h("summary", {}, bieu("mui_ten", 14), h("span", { class: "huy " + mau }, ten), h("span", { class: "nho" }, ngayGio(s.luc)), h("span", { class: "sk-gon" }, s.gon.replaceAll("\n", " · "))),
    h("div", { class: "khoi sk-chi-tiet" }, s.loi && h("p", {}, s.loi, s.lai_luc ? ` Thử lại lúc ${ngayGio(s.lai_luc, { gon: true })}.` : ""), s.ra && h("p", { class: "nho" }, "Ứng dụng trả lời: ", s.ra),
      h("dl", { class: "sk-du" }, s.o.slice(0, 40).map((t) => [h("dt", {}, t.ten), h("dd", {}, t.gia)])),
      h("div", { class: "hang" }, s.hoi_thoai && h("a", { class: "nut-chu", href: `#/tro-chuyen/${s.hoi_thoai}/${s.tin}` }, "Mở câu trả lời", bieu("mui_ten", 14)), s.trang_thai !== "dang" && s.trang_thai !== "cho" && lai))));
}

function the(n, napHet) {
  const el = h("article", { class: "the-kinh viec", "data-ma": n.ma }), oDiaChi = h("div"), dsTin = h("ul", { class: "sk-tin" }), oThu = h("div");
  let dangSua = false, moTin = false;
  const lam = (viec) => async (e) => { const b = e.currentTarget; b.disabled = true; try { await viec(); } catch (x) { baoLoi(x); } b.disabled = false; };
  async function napTin() {
    const ds = await lay(duong(n) + "/tin"), mo = new Set([...dsTin.querySelectorAll("[open]")].map((x) => x.dataset.ma));
    dsTin.replaceChildren(...(ds.length ? ds.map((s) => veTin(s, napTin)) : [h("li", { class: "nho" }, "Chưa có tin nào.")]));
    dsTin.querySelectorAll("details").forEach((x) => { x.open = mo.has(x.dataset.ma); });
  }
  const oTin = h("details", { class: "cong-cu", ontoggle: () => { moTin = oTin.open; if (moTin) napTin().catch(baoLoi); } }, h("summary", {}, bieu("mui_ten", 16), h("span")), dsTin);

  function ve() {
    dangSua = false;
    const tong = Object.values(n.dem).reduce((a, b) => a + b, 0), cho = n.dem.cho || 0;
    oTin.querySelector("summary span").textContent = `${tong} tin trong 30 ngày` + (cho ? `, ${cho} đang đợi` : "");
    el.classList.toggle("tat", !n.bat && !n.dung_vi);
    el.replaceChildren(...[
      h("div", { class: "ud-dau" }, h("div", {}, h("h2", {}, n.ten), h("p", { class: "viec-lich" }, bieu(LOAI[n.loai][0], 15), LOAI[n.loai][1] + (tong ? "" : ", chưa có tin"))), h("div", { class: "sk-phai" }, nut("Sửa", lam(sua), { bt: "sua", title: "Sửa" }),
        thucDon("Tuỳ chọn cho " + n.ten, "ba_cham", () => [n.loai === "webhook" ? ["chay", "Gửi thử", thu] : ["chay", "Xem ngay", () => xemNgay().catch(baoLoi)], n.loai === "webhook" && ["thu_lai", "Đổi mã", doiMa], ["xoa", "Xoá", () => xoa().catch(baoLoi)]]), congTac(n.bat, "Bật: " + n.ten, async (bat) => { n = await goi("PATCH", duong(n), { bat }); ve(); }))),
      n.dung_vi && h("div", { class: "con-nghi" }, bieu("canh_bao", 18), h("p", {}, h("strong", {}, "Đã tạm dừng. "), n.dung_vi)),
      n.tu_choi && h("p", { class: "nho" }, `Có lời gọi sai chữ ký lúc ${ngayGio(n.tu_choi)}, Zero không nhận.`),
      n.loai === "trang" && h("p", { class: "nho" }, h("a", { href: n.canh.url, target: "_blank", rel: "noopener noreferrer" }, n.canh.url)),
      n.thay && h("p", {}, n.thay), n.loai !== "webhook" && n.bat && h("p", { class: "nho" }, `Cứ ${phutChu(n.canh.phut)} xem một lần, gần nhất ${ngayGio(n.xem_luc)}.`, n.loi && ` Chưa xem được: ${n.loi}`),
      h("p", { class: "ba-dong" }, tomTat(n)), n.loc.length > 0 && h("p", { class: "nho" }, "Chỉ khi: ", n.loc.map((d) => `${d.ten} ${Object.fromEntries(PHEP)[d.phep]} ${d.gia}`).join(", ")),
      tinGan(n, () => { oTin.open = true; }), oDiaChi, (tong > 0 || oTin.open) && oTin, oThu,
    ].filter(Boolean));
  }
  const xemNgay = async () => { n = await goi("POST", duong(n) + "/xem"); ve(); if (!n.loi) bao(n.thay); };
  function thu() {
    if (oThu.firstChild) return oThu.replaceChildren();
    const mau = h("textarea", { rows: "4", spellcheck: "false", placeholder: '{"khach": "Lan", "tong": 1250000}' });
    oThu.replaceChildren(bieuMau([oNhap("Mẫu dữ liệu", mau, "Để trống thì dùng lại tin gần nhất. Gửi thử chạy thật, đúng như khi có tin.")], "Gửi thử", async () => {
      await goi("POST", duong(n) + "/thu", { mau: mau.value });
      oThu.replaceChildren(); oTin.open = true; bao("Đã gửi thử.");
      setTimeout(() => napTin().then(napHet).catch(baoLoi), 1500);
    }, nut("Thôi", () => oThu.replaceChildren())));
    mau.focus();
  }
  function doiMa() {
    hoiXoa("Đổi mã của " + n.ten, "Địa chỉ cũ hết dùng ngay. Phải dán địa chỉ mới vào dịch vụ kia.", "Đổi mã", async () => { api.diaChi((await goi("POST", duong(n) + "/doi-ma")).dia_chi); });
  }
  async function xoa() {
    await goi("DELETE", duong(n));
    bao(`Đã xoá "${gonTen(n.ten)}".`, { hoanTac: async () => { await goi("POST", duong(n) + "/lay-lai"); await napHet(); } });
    await napHet();
  }
  async function sua() {
    const [mau] = await lay(duong(n) + "/tin");
    dangSua = true;
    const ten = h("input", { type: "text", required: true, maxlength: "80", value: n.ten }), lamGi = phanLam(n, n.co_telegram), o = n.loai === "trang" ? null : phanO(n, mau, lamGi), canh = n.loai === "webhook" ? null : phanCanh(n.loai, n.canh);
    const ky = h("input", { type: "password", autocomplete: "off", placeholder: n.co_ky ? "Đang kiểm chữ ký. Gõ khoá mới để thay" : "" }), boKy = danhDau(false, "Thôi kiểm chữ ký");
    el.replaceChildren(bieuMau([oNhap("Tên", ten), canh?.el, lamGi.el, o?.el, n.loai === "webhook" && h("details", { class: "cong-cu" }, h("summary", {}, bieu("mui_ten", 16), "Kiểm chữ ký (không bắt buộc)"),
      oNhap("Khoá ký của dịch vụ kia", ky, "Dịch vụ có cho khoá ký (secret) thì dán vào đây, Zero chỉ nhận tin ký đúng."), n.co_ky && boKy)], "Lưu", async () => {
      n = await goi("PATCH", duong(n), { ten: ten.value, ...lamGi.doc(), ...o?.doc(), ...(canh ? { canh: canh.doc() } : {}), ...(ky.value ? { ky: ky.value } : boKy.firstChild.checked ? { ky: "" } : {}) });
      ve(); bao("Đã lưu.");
    }, nut("Thôi", ve)));
    ten.focus();
  }
  ve();
  const api = {
    el, diaChi: (dc) => { oDiaChi.replaceChildren(hienDiaChi(dc)); }, moTin: () => { oTin.open = true; },
    moi(m) { if (dangSua || JSON.stringify(m) === JSON.stringify(n)) return; n = m; if (oThu.firstChild) return; ve(); if (moTin) napTin().catch(() => {}); },
  };
  return api;
}

// ---------- trang ----------
async function ve(goc, maTim) {
  const cac = new Map(), ds = h("div", { class: "ds-the" }), oThem = h("div", { hidden: true });
  let co = null, loc = "";
  const tim = h("input", { type: "search", placeholder: "Tìm nơi báo tin", "aria-label": "Tìm nơi báo tin", oninput: () => khung.chon("") });
  const nutThem = nut(chuGon("Thêm", "nơi báo tin"), () => (oThem.hidden ? moThem() : dong()), { bt: "them", kieu: "nut-xac-nhan", "aria-expanded": "false" });
  const khung = khungDs({ nhan: "Lọc nơi báo tin", tim, nut: nutThem, doi: (ma) => { loc = ma; if (ma) tim.value = ""; if (co) bay(); } });
  const HOP = { "": () => true, bat: (n) => n.bat, tat: (n) => !n.bat, ...Object.fromEntries(Object.keys(LOAI).map((l) => [l, (n) => n.loai === l])) };
  const dem = () => khung.datLoc([["", "Tất cả", "luoi"], ["bat", "Đang bật", "xong"], ["tat", "Đang tắt", "dung"], ...Object.entries(LOAI).map(([l, [bt, ten]], i) => [l, ten, bt, !i && "Tin tới từ đâu"])].map(([ma, ten, bt, nhom]) => ({ ma, ten, bt, nhom, so: co ? co.filter(HOP[ma]).length : "\u2007" })));
  khung.el.classList.add("kd-gon"); khung.ds.append(oThem, ds); dem(); goc.append(khung.el);
  escDong(oThem, () => dong());
  function dong() { const trongO = oThem.contains(document.activeElement); oThem.hidden = true; oThem.replaceChildren(); nutThem.setAttribute("aria-expanded", "false"); if (trongO) nutThem.focus({ preventScroll: true }); }

  async function moThem(loai = "trang") {
    let coTelegram;
    let ngoai;
    try { ({ co: coTelegram, ngoai } = await lay("/su-kien/telegram")); } catch (e) { return baoLoi(e); }
    const khungO = h("div");
    function ve() {
      const web = loai === "webhook", ten = h("input", { type: "text", required: web, maxlength: "80", placeholder: web ? "Ví dụ: Đơn mới từ trang bán hàng" : "Để trống thì Zero tự đặt" }), lam = phanLam(null, coTelegram, web ? "viec" : "bao"), canh = web ? null : phanCanh(loai);
      khungO.replaceChildren(bieuMau([web && h("p", { class: "nho" }, `Dành cho lúc có người dựng trang bán hàng hay phần mềm cho ${anh()}: Zero tạo một địa chỉ, họ dán vào bên đó. `, !ngoai && ["Zero đang chỉ mở trên máy này nên dịch vụ trên mạng chưa gọi vào được. ", h("a", { href: "#/tu-xa" }, "Mở ra ngoài")]), canh?.el, oNhap("Tên", ten), lam.el], web ? "Tạo địa chỉ" : "Bắt đầu canh", async () => {
        const n = await goi("POST", "/su-kien", { loai, ten: ten.value, ...lam.doc(), ...(canh ? { canh: canh.doc() } : {}) });
        dong(); khung.chon(""); tim.value = ""; await nap();
        if (web) cac.get(n.ma).diaChi(n.dia_chi); else bao(n.thay);
        cac.get(n.ma).el.scrollIntoView({ block: "center" });
      }, nut("Thôi", dong)));
    }
    oThem.replaceChildren(h("div", { class: "the-kinh khoi" }, h("p", { class: "sk-nhan" }, "Tin tới từ đâu?"), chonMot("loai", Object.entries(LOAI).map(([m, [, t]]) => [m, t]), loai, (m) => { loai = m; ve(); }), khungO));
    oThem.hidden = false; nutThem.setAttribute("aria-expanded", "true");
    ve(); khungO.querySelector("input")?.focus({ preventScroll: true });
  }

  const trong = conTrong("Chưa có nơi báo tin nào. Bấm thử:", nut("Báo khi một trang web đổi giá", () => moThem("trang"))), khongCo = conTrong("");
  function bay() {
    const t = thuong(tim.value.trim()), els = co.filter((n) => HOP[loc](n) && thuong([n.ten, n.dich.giao, n.canh?.url].filter(Boolean).join(" ")).includes(t)).map((n) => cac.get(n.ma).el);
    khongCo.firstChild.textContent = t ? "Không có nơi báo tin nào khớp." : "Mục này chưa có gì.";
    if (!els.length) els.push(co.length ? khongCo : trong);
    if (els.length !== ds.children.length || els.some((e, i) => ds.children[i] !== e)) ds.replaceChildren(...els);
  }
  let hen;
  async function nap() {
    clearTimeout(hen);
    if (!goc.isConnected) return;
    if (!document.hidden) try {
      co = await lay("/su-kien");
      for (const n of co) cac.has(n.ma) ? cac.get(n.ma).moi(n) : cac.set(n.ma, the(n, nap));
      for (const ma of cac.keys()) if (!co.some((n) => n.ma === ma)) cac.delete(ma);
      dem(); bay();
      if (maTim && cac.has(maTim)) { const t = cac.get(maTim); maTim = null; t.moTin(); t.el.scrollIntoView({ block: "start" }); t.el.classList.add("chi-vao"); }
    } catch (e) { if (!cac.size) ds.replaceChildren(khoiLoi(e, nap)); }
    clearTimeout(hen);
    hen = setTimeout(nap, 3000);
  }
  await nap();
}

// ---------- dưới câu trả lời ----------
export function duoiTin(tin) {
  const cac = tin.trang_thai !== "dang" && tin.mang?.su_kien;
  return cac?.length ? h("div", {}, cac.map((c) => {
    const o = h("div", { class: "da-nho vt-bn" });
    const doi = (bo) => async (e) => { const b = e.currentTarget; b.disabled = true; try { await (bo ? goi("DELETE", duong(c)) : goi("POST", duong(c) + "/lay-lai")); c.bo = bo; ve(); } catch (x) { b.disabled = false; baoLoi(x); } };
    const ve = () => o.replaceChildren(bieu(c.bo ? "dong" : "xong", 16), h("span", {}, c.bo ? "Đã thôi canh." : [h("strong", {}, "Đang canh: "), c.ten, ". ", c.thay]), nut(c.bo ? "Canh lại" : "Hoàn tác", doi(!c.bo), { kieu: "nut-chu" }), h("a", { class: "nut-chu", href: "#/su-kien/" + c.ma }, "Xem"));
    ve();
    return o;
  })) : null;
}

export const trang = [{ ma: "su-kien", ten: "Sự kiện", bt: "nhap_vao", trong: "viec", thu: 20, tu: "webhook canh trang web đơn mới báo giá đổi", ta: "Khi nơi khác có tin mới, như có đơn mới hay một trang web đổi nội dung, Zero tự làm việc anh chị dặn sẵn.", cach: ["Bấm Thêm nơi báo tin, chọn tin tới từ đâu.", "Dặn Zero làm gì khi có tin, ví dụ: có đơn mới thì xem kho rồi báo mã nào thiếu.", "Dịch vụ khác gọi vào thì chép địa chỉ Zero đưa, dán vào chỗ họ hỏi webhook."], ve }];
