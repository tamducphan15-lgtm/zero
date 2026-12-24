// Ô soạn tin: tự cao theo chữ, giữ bản nháp, đính tệp bằng nút, kéo thả, dán ảnh.
import { h, bieu, nutHinh } from "./dom.js";
import { dayTep, tenTep } from "./goi.js";
import { gop } from "./mang.js";

const chamTay = matchMedia("(hover: none) and (pointer: coarse)");
let soAnhDan = 0;

// viec: {gui(chu, tep) -> hứa, dung()}
export function taoSoan(viec) {
  let khoa = "", tep = [], dangChay = false, dangGui = false, choGhep = false;
  const o = h("textarea", { rows: "1", placeholder: "Nhắn cho Zero", "aria-label": "Nhắn cho Zero", enterkeyhint: chamTay.matches ? "enter" : "send" });
  const chon = h("input", { type: "file", multiple: true, class: "an-mat", tabindex: "-1", "aria-hidden": "true", onchange: () => { nhanTep(chon.files); chon.value = ""; } });
  const oTep = h("div", { class: "tep-cho" }), ghi = h("p", { class: "soan-ghi", role: "status" });
  const nutGui = nutHinh("len", "Gửi", () => gui(), { class: "nut-gui" }), nutDung = nutHinh("dung", "Dừng", () => { nutDung.disabled = true; ghi.textContent = "Đang dừng"; viec.dung(); }, { class: "nut-gui nut-dung" });
  const oThem = h("div", { class: "soan-them" });
  const the = h("div", { class: "soan-the" }, oTep, o, h("div", { class: "soan-nut" }, nutHinh("ghim", "Đính tệp", () => chon.click(), { class: "tron" }), oThem, ghi, nutDung, nutGui), chon);

  const goiY = () => (chamTay.matches ? "" : "Enter để gửi, Shift + Enter để xuống dòng");
  const caoLen = () => { o.style.height = "auto"; o.style.height = o.scrollHeight + "px"; };
  function ve() {
    caoLen();
    const tai = tep.some((t) => t.dangTai);
    const co = o.value.trim() || tep.some((t) => t.duong_dan);
    nutDung.hidden = !dangChay; nutGui.hidden = dangChay && !co && !tai;
    nutGui.disabled = dangGui || tai || !co;
    ghi.textContent = tai ? "Đang tải tệp lên" : dangChay ? (co ? "Gửi thì Zero làm ngay sau câu này" : "") : goiY();
    oTep.replaceChildren(...tep.map((t) => h("div", { class: "tep-the" + (t.loi ? " loi" : "") }, t.dangTai ? h("span", { class: "xoay" }) : t.anh ? h("img", { src: t.anh, alt: "" }) : bieu(t.loi ? "canh_bao" : "tep", 16),
      h("span", { class: "tep-ten" }, t.ten, t.loi && h("small", {}, t.loi)), nutHinh("dong", "Bỏ " + t.ten, () => { tep = tep.filter((x) => x !== t); luu(); ve(); o.focus(); }))));
  }
  const luu = () => {
    const co = tep.filter((t) => t.duong_dan).map((t) => t.duong_dan);
    if (o.value || co.length) localStorage.setItem(khoa, JSON.stringify({ chu: o.value, tep: co }));
    else localStorage.removeItem(khoa);
  };

  async function nhanTep(ds) {
    await Promise.all([...ds].map(async (f) => {
      const ten = f.name && f.name !== "image.png" ? f.name : `anh-dan-${++soAnhDan}-${Date.now() % 1e6}.png`;
      const t = { ten, dangTai: true, anh: f.type.startsWith("image/") ? URL.createObjectURL(f) : null };
      tep.push(t); ve();
      try { const r = await dayTep(f, ten); Object.assign(t, { duong_dan: r.duong_dan, ten: r.ten || ten }); } catch (e) { t.loi = [e.loi, e.cach_sua].filter(Boolean).join(" "); }
      t.dangTai = false; luu(); ve();
    }));
    o.focus();
  }

  async function gui() {
    if (nutGui.disabled) return;
    const chu = o.value.trim(), gom = tep, khoaCu = khoa;
    const lenh = /^\/([a-z-]+)(?:\s+([\s\S]*))?$/.exec(chu), co = lenh && gop.lenh.find((l) => l.ma === lenh[1]);
    if (co) { o.value = ""; luu(); ve(); return co.chay(ra, lenh[2] || ""); }
    dangGui = true; o.value = ""; tep = []; ve();
    try {
      await viec.gui(chu, gom.filter((t) => t.duong_dan).map((t) => t.duong_dan));
    } catch {
      o.value = o.value ? chu + "\n" + o.value : chu; tep = [...gom, ...tep]; // khung chat đã hiện lý do, ở đây chỉ trả lại chữ
    }
    localStorage.removeItem(khoaCu);
    dangGui = false; luu(); ve();
  }

  o.addEventListener("input", () => { ve(); luu(); });
  // Bộ gõ đang ghép chữ thì chưa gửi: đợi ghép xong từ cuối rồi mới gửi, không mất dấu, không sót chữ.
  o.addEventListener("keydown", (e) => {
    const enter = e.key === "Enter" || e.code === "Enter";
    choGhep = enter && !e.shiftKey && !chamTay.matches && (e.isComposing || e.keyCode === 229);
    if (!enter || e.shiftKey || chamTay.matches || choGhep) return;
    e.preventDefault(); gui();
  });
  o.addEventListener("compositionend", () => { if (choGhep) { choGhep = false; setTimeout(gui); } });
  o.addEventListener("paste", (e) => { // chép từ Excel, Word có cả chữ lẫn ảnh: lấy chữ
    if (e.clipboardData.files.length && !e.clipboardData.getData("text/plain")) { e.preventDefault(); nhanTep(e.clipboardData.files); }
  });
  the.addEventListener("click", (e) => { if (e.target === the) o.focus(); });

  const ra = {
    el: h("div", { class: "soan" }, the), nhanTep, viec, o,
    chay(c) { dangChay = c; nutDung.disabled = false; ve(); },
    doiKhoa(k, mo = false) { const cu = khoa; khoa = "zero.nhap." + k; o.dispatchEvent(new CustomEvent("doi-cuoc", { detail: { cu, moi: khoa, mo } })); }, // mo: mở cuộc khác; không thì là cuộc mới vừa có mã
    moNhap(k) {
      this.doiKhoa(k, true);
      let n = {};
      try { n = JSON.parse(localStorage.getItem(khoa)) || {}; } catch { /* nháp hỏng thì bỏ */ }
      o.value = n.chu || ""; tep = (n.tep || []).map((d) => ({ ten: tenTep(d), duong_dan: d }));
      ve();
      if (!chamTay.matches) o.focus();
    },
    dien(chu) { o.value = chu; luu(); ve(); o.focus(); o.setSelectionRange(chu.length, chu.length); },
  };
  ra.datTen = (ten) => { o.placeholder = `Nhắn cho ${ten}`; o.setAttribute("aria-label", o.placeholder); };
  oThem.append(...gop.oSoan.map((f) => f(ra)).filter(Boolean));
  return ra;
}
