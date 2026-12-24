// Trang Sự kiện: nơi chuyện bên ngoài đi vào Zero. Người chỉ bấm chọn ô của sự kiện mẫu, không phải viết đường dẫn.
import { h, bieu, nut, nutHinh, congTac, khoiLoi, bieuMau, oNhap, bao, baoLoi, hoiXoa, chepChu, lucNao } from "../dom.js";
import { goi, lay } from "../goi.js";

const LOAI = { webhook: ["nhap_vao", "Dịch vụ khác gọi vào"] };
const LAM = [["viec", "Giao cho Zero làm"], ["cong_cu", "Gọi thẳng một việc của ứng dụng"], ["bao", "Chỉ báo cho tôi"]];
const PHEP = [["bang", "bằng"], ["chua", "có chữ"], ["lon_hon", "lớn hơn"], ["nho_hon", "nhỏ hơn"]];
const RA_SAO = { cho: ["Đang đợi", "cho"], dang: ["Đang làm", ""], xong: ["Xong", "tot"], hong: ["Hỏng", "loi"], bo_qua: ["Bỏ qua", ""] };
const duong = (n) => "/su-kien/" + n.ma;

// Chuông mở `#/viec/su-kien/<mã>`: đưa về đúng trang này trước khi khung đổi trang.
addEventListener("hashchange", () => { const m = /^#\/viec\/(su-kien\/.*)$/.exec(location.hash); if (m) history.replaceState(null, "", "#/" + m[1]); });

const chonMot = (ten, cap, co, doi) => h("div", { class: "chon-tong sk-chon", role: "radiogroup", "aria-label": ten }, cap.map(([ma, chu]) =>
  h("label", {}, h("input", { type: "radio", name: ten, value: ma, checked: ma === co, onchange: () => doi(ma) }), h("span", {}, chu))));
const danhDau = (co, chu, doi) => h("label", { class: "o-chon" }, h("input", { type: "checkbox", checked: co, onchange: (e) => doi?.(e.target.checked) }), chu);

// ---------- khi có sự kiện thì làm gì ----------
let khoUngDung;
function phanLam(n) {
  let lam = n?.lam || "viec", oVao = null;
  const giao = h("textarea", { rows: "3", required: true, maxlength: "4000", value: n?.dich.giao || "", placeholder: "Ví dụ: Xem đơn này còn đủ hàng không, thiếu thì nói rõ mã nào." });
  const gom = danhDau(n?.gom, "Nhiều tin tới gần nhau thì gom làm một lần"), telegram = danhDau(n ? n.telegram : true, "Nhắn cả qua Telegram");
  const app = h("select", { required: true, onchange: () => veViec() }), viec = h("select", { required: true, onchange: () => veTham() }), oTham = h("div", { class: "khoi" }), than = h("div", { class: "khoi" });
  const cc = () => khoUngDung.find((u) => u.ma === app.value)?.cong_cu.find((c) => c.ten === viec.value);
  const dangCo = () => n?.lam === "cong_cu" && n.dich.ung_dung === app.value && n.dich.cong_cu === viec.value ? n.dich.tham_so : {};
  function veViec() {
    const ds = khoUngDung.find((u) => u.ma === app.value)?.cong_cu.filter((c) => !c.hoi_truoc) || [];
    viec.replaceChildren(...ds.map((c) => h("option", { value: c.ten, selected: c.ten === n?.dich.cong_cu }, c.mo_ta ? `${c.ten}: ${c.mo_ta.slice(0, 60)}` : c.ten)));
    veTham();
  }
  function veTham() {
    const k = cc()?.khuon || {}, co = dangCo(), can = k.required || [];
    const ds = Object.entries(k.properties || {}).sort(([a], [b]) => can.includes(b) - can.includes(a));
    oTham.replaceChildren(...(ds.length ? ds.map(([ten, p]) => oNhap(ten + (can.includes(ten) ? "" : " (không bắt buộc)"), h("input", { type: "text", name: ten, value: co[ten] || "", required: can.includes(ten), onfocus: (e) => { oVao = e.target; } }), p.description?.slice(0, 160)))
      : [h("p", { class: "nho" }, "Việc này không cần điền gì thêm.")]));
    oVao = oTham.querySelector("input");
  }
  async function ve() {
    if (lam === "viec") than.replaceChildren(oNhap("Zero làm gì với sự kiện đó?", giao, "Kết quả hiện ở chuông. Việc này cũng nằm ở trang Việc."), gom);
    else if (lam === "bao") than.replaceChildren(telegram, gom);
    else {
      than.replaceChildren(h("p", { class: "nho" }, "Đang xem các ứng dụng đã nối"));
      khoUngDung = await lay("/su-kien/ung-dung");
      if (lam !== "cong_cu") return;
      const co = khoUngDung.filter((u) => u.cong_cu.some((c) => !c.hoi_truoc));
      if (!co.length) return than.replaceChildren(h("p", {}, "Chưa nối ứng dụng nào. ", h("a", { href: "#/ung-dung" }, "Nối ứng dụng")));
      app.replaceChildren(...co.map((u) => h("option", { value: u.ma, selected: u.ma === n?.dich.ung_dung }, u.ten)));
      than.replaceChildren(oNhap("Ứng dụng", app), oNhap("Việc cần gọi", viec, "Chạy ngay, không qua AI. Việc tiêu tiền hoặc xoá hẳn thì không có ở đây."), oTham);
      veViec();
    }
  }
  ve().catch(baoLoi);
  return {
    el: h("div", { class: "khoi" }, h("p", { class: "sk-nhan" }, "Khi có tin mới thì"), chonMot("lam" + (n?.ma || ""), LAM, lam, (m) => { lam = m; ve().catch(baoLoi); }), than),
    doc: () => ({ lam, gom: gom.firstChild.checked, telegram: telegram.firstChild.checked, dich: lam === "viec" ? { giao: giao.value } : lam === "cong_cu" ? { ung_dung: app.value, cong_cu: viec.value,
      tham_so: Object.fromEntries([...oTham.querySelectorAll("input")].map((o) => [o.name, o.value])) } : {} }),
    dien: (ten) => { if (lam !== "cong_cu" || !oVao?.isConnected) return false; oVao.setRangeText(`{${ten}}`, oVao.selectionStart ?? oVao.value.length, oVao.selectionEnd ?? oVao.value.length, "end"); oVao.focus(); return true; },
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
    h("p", { class: "nho" }, "Dán vào ô webhook của dịch vụ kia, kiểu POST. Zero đang chỉ mở trong máy này nên lúc này chỉ chương trình trên máy này gọi được, dịch vụ trên mạng thì chưa.")));
}

function tomTat(n) {
  if (n.lam === "viec") return ["Giao Zero: ", n.dich.giao];
  if (n.lam === "cong_cu") return ["Gọi thẳng: ", n.dich.cong_cu];
  return [n.telegram ? "Báo ở chuông và Telegram" : "Báo ở chuông"];
}

function veTin(s, nap) {
  const [ten, mau] = RA_SAO[s.trang_thai];
  const lai = nut("Chạy lại", async (e) => { e.currentTarget.disabled = true; try { await goi("POST", `/su-kien/tin/${s.ma}/chay-lai`); await nap(); } catch (x) { baoLoi(x); } }, { bt: "thu_lai", kieu: "nut-chu" });
  return h("li", {}, h("details", { "data-ma": s.ma }, h("summary", {}, bieu("mui_ten", 14), h("span", { class: "huy " + mau }, ten), h("span", { class: "nho" }, lucNao(s.luc, true)), h("span", { class: "sk-gon" }, s.gon.replaceAll("\n", ", "))),
    h("div", { class: "khoi sk-chi-tiet" }, s.loi && h("p", {}, s.loi, s.lai_luc ? ` Thử lại lúc ${lucNao(s.lai_luc)}.` : ""), s.ra && h("p", { class: "nho" }, "Ứng dụng trả lời: ", s.ra),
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
      h("div", { class: "ud-dau" }, h("div", {}, h("h2", {}, n.ten), h("p", { class: "viec-lich" }, bieu(LOAI[n.loai][0], 15), LOAI[n.loai][1])), congTac(n.bat, "Bật: " + n.ten, async (bat) => { n = await goi("PATCH", duong(n), { bat }); ve(); })),
      n.dung_vi && h("div", { class: "con-nghi" }, bieu("canh_bao", 18), h("p", {}, h("strong", {}, "Đã tạm dừng. "), n.dung_vi)),
      n.tu_choi && h("p", { class: "nho" }, `Có lời gọi sai chữ ký lúc ${lucNao(n.tu_choi, true)}, Zero không nhận.`),
      h("p", { class: "ba-dong" }, tomTat(n)), n.loc.length > 0 && h("p", { class: "nho" }, "Chỉ khi: ", n.loc.map((d) => `${d.ten} ${Object.fromEntries(PHEP)[d.phep]} ${d.gia}`).join(", ")),
      oDiaChi, oTin, oThu,
      h("div", { class: "hang" }, nut("Gửi thử", thu, { bt: "chay" }), nut("Sửa", lam(sua), { bt: "sua" }), nut("Đổi mã", doiMa, { bt: "thu_lai" }), nut("Xoá", lam(xoa), { bt: "xoa", kieu: "nut-nguy" })),
    ].filter(Boolean));
  }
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
    bao(`Đã xoá "${n.ten.slice(0, 40)}".`, { hoanTac: async () => { await goi("POST", duong(n) + "/lay-lai"); await napHet(); } });
    await napHet();
  }
  async function sua() {
    const [mau] = await lay(duong(n) + "/tin");
    dangSua = true;
    const ten = h("input", { type: "text", required: true, maxlength: "80", value: n.ten }), lamGi = phanLam(n), o = phanO(n, mau, lamGi);
    const ky = h("input", { type: "password", autocomplete: "off", placeholder: n.co_ky ? "Đang kiểm chữ ký. Gõ khoá mới để thay" : "" }), boKy = danhDau(false, "Thôi kiểm chữ ký");
    el.replaceChildren(bieuMau([oNhap("Tên", ten), lamGi.el, o.el, h("details", { class: "cong-cu" }, h("summary", {}, bieu("mui_ten", 16), "Kiểm chữ ký (không bắt buộc)"),
      oNhap("Khoá ký của dịch vụ kia", ky, "Dịch vụ có cho khoá ký (secret) thì dán vào đây, Zero chỉ nhận tin ký đúng."), n.co_ky && boKy)], "Lưu", async () => {
      n = await goi("PATCH", duong(n), { ten: ten.value, ...lamGi.doc(), ...o.doc(), ...(ky.value ? { ky: ky.value } : boKy.firstChild.checked ? { ky: "" } : {}) });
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
  const cac = new Map(), ds = h("div", { class: "ds-the" }), oThem = h("div");
  goc.append(h("p", { class: "dan" }, "Chuyện vừa xảy ra ở nơi khác thì Zero biết ngay và làm việc anh chị giao, không phải đợi tới giờ."), oThem, ds);
  const nutThem = nut("Thêm nguồn", moThem, { bt: "them", kieu: "nut-xac-nhan nut-them" });
  oThem.append(nutThem);

  function moThem() {
    const ten = h("input", { type: "text", required: true, maxlength: "80", placeholder: "Ví dụ: Đơn mới từ trang bán hàng" }), lam = phanLam(null), dong = () => oThem.replaceChildren(nutThem);
    oThem.replaceChildren(h("div", { class: "the-kinh" }, bieuMau([oNhap("Tên", ten), lam.el], "Tạo địa chỉ", async () => {
      const n = await goi("POST", "/su-kien", { loai: "webhook", ten: ten.value, ...lam.doc() });
      dong(); await nap(); cac.get(n.ma).diaChi(n.dia_chi); cac.get(n.ma).el.scrollIntoView({ block: "center" });
    }, nut("Thôi", dong))));
    ten.focus();
  }

  let hen;
  async function nap() {
    clearTimeout(hen);
    if (!goc.isConnected) return;
    if (!document.hidden) try {
      const co = await lay("/su-kien");
      for (const n of co) cac.has(n.ma) ? cac.get(n.ma).moi(n) : cac.set(n.ma, the(n, nap));
      for (const ma of cac.keys()) if (!co.some((n) => n.ma === ma)) cac.delete(ma);
      const els = co.map((n) => cac.get(n.ma).el);
      if (!els.length) ds.replaceChildren(h("div", { class: "trong" }, bieu("nhap_vao", 28), h("h2", {}, "Chưa có nguồn nào"), h("p", {}, "Ví dụ: trang bán hàng có đơn mới thì gọi vào đây, Zero xem kho rồi báo mã nào thiếu.")));
      else if (els.length !== ds.children.length || els.some((e, i) => ds.children[i] !== e)) ds.replaceChildren(...els);
      if (maTim && cac.has(maTim)) { const t = cac.get(maTim); maTim = null; t.moTin(); t.el.scrollIntoView({ block: "start" }); t.el.classList.add("chi-vao"); }
    } catch (e) { if (!cac.size) ds.replaceChildren(khoiLoi(e, nap)); }
    clearTimeout(hen);
    hen = setTimeout(nap, 3000);
  }
  await nap();
}

export const trang = [{ ma: "su-kien", ten: "Sự kiện", bt: "nhap_vao", nhom: "noi", thu: 20, ve }];
