// Ô soạn tin: tự cao theo chữ, giữ bản nháp, đính tệp bằng nút, kéo thả, dán ảnh; đoạn dán dài thành thẻ; đoạn đang trích; câu gợi ý chữ mờ.
import { h, bieu, nut, nutHinh, hop, baoLoi, thuong } from "./dom.js";
import { dayTep, tenTep } from "./goi.js";
import { gop } from "./mang.js";
import { thucDon } from "./tep/xem.js";
import { bangUngDung, docUngDung } from "./soan-ung-dung.js";
import { cacLenh, daNap, lenhTrong, napCachLam } from "./lenh-cach-lam.js";

const chamTay = matchMedia("(hover: none) and (pointer: coarse)"), hep = matchMedia("(max-width: 860px)");
const DAN_DAI = 1500, DAN_DONG = 25; // dán quá chừng này chữ, chừng này dòng thì thành thẻ
let soAnhDan = 0;

// Đoạn dán đi trong câu như một khối chữ, rào dài hơn mọi rào có sẵn trong đoạn để không vỡ
const kemDan = (chu, dan) => [chu, ...dan.map((d) => { const rao = "`".repeat(Math.max(3, ...[...d.matchAll(/`{3,}/g)].map((m) => m[0].length + 1))); return `${rao}\n${d}\n${rao}`; })].filter(Boolean).join("\n\n");

// viec: {gui(chu, tep, {trich, noi}) -> hứa, dung(), noiDuoc() -> có nhắn thêm vào câu đang làm được không, loiMoi() -> chữ mờ riêng ở màn chào, trống là "Nhắn cho ..."}
export function taoSoan(viec) {
  let khoa = "", tep = [], dan = [], trich = "", goiYCau = "", ten = "Zero", dangChay = false, dangGui = false, choGhep = false;
  const o = h("textarea", { rows: "1", placeholder: "Nhắn cho Zero", "aria-label": "Nhắn cho Zero", enterkeyhint: chamTay.matches ? "enter" : "send" });
  const chon = h("input", { type: "file", multiple: true, class: "an-mat", tabindex: "-1", "aria-hidden": "true", onchange: () => { nhanTep(chon.files); chon.value = ""; if (cauKem) ra.dien([o.value.trim(), cauKem].filter(Boolean).join("\n")); cauKem = ""; } });
  let cauKem = ""; // câu đợi điền sau khi chọn xong tệp. Bấm huỷ thì ô soạn như cũ
  const oTep = h("div", { class: "tep-cho" }), ghi = h("p", { class: "soan-ghi", role: "status" }), oTrich = h("div", { class: "soan-trich", hidden: true });
  const cach = h("div", { class: "soan-cach", role: "radiogroup", "aria-label": "Zero đang làm, câu này thì", hidden: true }, [["noi", "Nối vào câu đang làm"], ["sau", "Làm sau"]].map(([m, chu]) =>
    h("label", {}, h("input", { type: "radio", name: "soan-cach", value: m, checked: (localStorage.getItem("zero.nhan_them") || "noi") === m, onchange: () => localStorage.setItem("zero.nhan_them", m) }), h("span", {}, chu))));
  const nutGui = nutHinh("len", "Gửi", () => gui(), { class: "nut-gui" }), nutDung = nutHinh("dung", "Dừng", () => { nutDung.disabled = true; ghi.textContent = "Đang dừng"; if (!chamTay.matches) o.focus(); viec.dung(); }, { class: "nut-gui nut-dung" });
  const phim = (chu) => h("span", { class: "soan-phim" }, chu); // lời nhắc phím: khung soạn hẹp quá thì ẩn, không cắt giữa chữ
  const oThem = h("div", { class: "soan-them" }), oPhai = h("div", { class: "soan-them" }), mucThem = []; // mucThem: dòng các mảng góp vào thực đơn dấu cộng, [hình, tên, việc, hàm nói lúc này có hiện không]
  const go = (chu) => { ra.dien(chu); o.dispatchEvent(new Event("input")); }; // như người vừa gõ: bảng gợi ý của dấu đó mở ra
  // Chèn một cái tên vào chỗ con trỏ, cách chữ hai bên đúng một dấu cách
  const chen = (ten_) => { const a = o.selectionStart, dau = o.value.slice(0, a), sau = o.value.slice(o.selectionEnd), moi = (dau && !/\s$/.test(dau) ? " " : "") + ten_ + (/^\s/.test(sau) ? "" : " "); o.value = dau + moi + sau; o.focus(); o.setSelectionRange(a + moi.length, a + moi.length); o.dispatchEvent(new Event("input")); };
  const nutCong = thucDon("Thêm tệp, ứng dụng, gọi thoại, lệnh", "them", () => (docUngDung().catch(() => {}), [["ghim", "Đính tệp hoặc ảnh", () => { cauKem = ""; chon.click(); }], ...mucThem.filter((m) => !m[3] || m[3]()).map((m) => m.slice(0, 3)), !o.value && ["ky_nang", "Kỹ năng và lệnh", () => go("/")], ["ung_dung", "Ứng dụng", () => bangUngDung(nutCong, chen)]]));
  nutCong.classList.add("tron");
  const the = h("div", { class: "soan-the" }, oTrich, cach, oTep, o, h("div", { class: "soan-nut" }, nutCong, oThem, ghi, oPhai, nutDung, nutGui), chon);

  const datCho = () => { o.placeholder = goiYCau || viec.loiMoi?.() || `Nhắn cho ${ten}`; o.classList.toggle("co-goi-y", !!goiYCau); };
  const boGoiY = () => { if (goiYCau) { goiYCau = ""; datCho(); } };
  const nhanGoiY = () => { const c = goiYCau; boGoiY(); ra.dien(c); };
  const caoLen = () => { o.style.height = "auto"; o.style.height = o.scrollHeight + "px"; };
  function ve() {
    caoLen();
    const tai = tep.some((t) => t.dangTai);
    const co = o.value.trim() || dan.length || tep.some((t) => t.duong_dan);
    cach.hidden = !(dangChay && co && viec.noiDuoc?.());
    oTrich.hidden = !trich;
    if (trich) oTrich.replaceChildren(bieu("trich_doan", 15), h("span", {}, trich.replace(/\s+/g, " ")), nutHinh("dong", "Thôi trích đoạn này", () => { trich = ""; luu(); ve(); o.focus(); }));
    nutDung.hidden = !dangChay; nutGui.hidden = !nutDung.hidden && !co && !tai;
    nutGui.disabled = dangGui || tai || !co;
    const mo = goiYCau && !co && !dangChay;
    ghi.replaceChildren(...(mo ? (hep.matches || chamTay.matches ? [nut("Dùng câu gợi ý", nhanGoiY, { kieu: "nut-chu" })] : [phim("Tab để dùng câu gợi ý")]) : [tai ? "Đang tải tệp lên" : dangChay && !chamTay.matches && !hep.matches ? phim("Esc để dừng") : ""]));
    oTep.replaceChildren(...dan.map((d) => h("div", { class: "tep-the dan-the" }, h("button", { type: "button", class: "dan-xem", title: "Xem và sửa đoạn dán", onclick: () => xemDan(d) }, bieu("chep", 16), h("span", { class: "tep-ten" }, d.trim().split("\n")[0], h("small", {}, `Đoạn dán, ${d.length.toLocaleString("vi-VN")} chữ`))), nutHinh("dong", "Bỏ đoạn dán", () => { dan = dan.filter((x) => x !== d); luu(); ve(); o.focus(); }))),
      ...tep.map((t) => h("div", { class: "tep-the" + (t.loi ? " loi" : "") }, t.dangTai ? h("span", { class: "xoay" }) : t.anh ? h("img", { src: t.anh, alt: "" }) : bieu(t.loi ? "canh_bao" : "tep", 16),
      h("span", { class: "tep-ten" }, t.ten, t.loi && h("small", {}, t.loi)), nutHinh("dong", "Bỏ " + t.ten, () => { tep = tep.filter((x) => x !== t); luu(); ve(); o.focus(); }))));
  }
  const luu = () => {
    const co = tep.filter((t) => t.duong_dan).map((t) => t.duong_dan);
    if (o.value || co.length || dan.length || trich) localStorage.setItem(khoa, JSON.stringify({ chu: o.value, tep: co, dan, trich }));
    else localStorage.removeItem(khoa);
  };

  function xemDan(d) {
    const chu = h("textarea", { rows: "14", value: d, "aria-label": "Đoạn dán" }), thay = (moi) => { dan = dan.flatMap((x) => (x === d ? moi : [x])); x.close(); luu(); ve(); };
    const x = hop(`Đoạn dán, ${d.length.toLocaleString("vi-VN")} chữ`, chu, h("div", { class: "hang cuoi" }, nut("Đưa vào ô soạn", () => { o.value = [o.value, chu.value].filter(Boolean).join("\n"); thay([]); }), nut("Xong", () => thay(chu.value.trim() ? [chu.value] : []), { kieu: "nut-xac-nhan" })));
  }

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
    if (o.value[0] === "/" && !daNap()) { dangGui = true; ve(); await napCachLam(); dangGui = false; ve(); } // dán cả câu rồi gửi ngay, danh sách chưa kịp về
    const chu = o.value.trim(), gom = tep, khoaCu = khoa, danCu = dan, trichCu = trich, noi = !cach.hidden && cach.querySelector(":checked").value === "noi";
    const goi = lenhTrong(chu), co = goi?.lenh;
    if (co) {
      o.value = ""; if (co.nhanTep) { tep = []; dan = []; } dong(); luu(); ve();
      try { await co.chay(ra, co.nhanTep ? kemDan(goi.chu, danCu) : goi.chu, co.nhanTep ? gom.filter((t) => t.duong_dan).map((t) => t.duong_dan) : []); } catch (e) { if (!o.value) { ra.dien(chu); tep = gom; dan = danCu; luu(); ve(); } baoLoi(e); }
      return;
    }
    dangGui = true; o.value = ""; tep = []; dan = []; trich = ""; boGoiY(); ve();
    try {
      await viec.gui(kemDan(chu, danCu), gom.filter((t) => t.duong_dan).map((t) => t.duong_dan), { trich: trichCu, noi });
    } catch {
      o.value = o.value ? chu + "\n" + o.value : chu; tep = [...gom, ...tep]; dan = [...danCu, ...dan]; trich ||= trichCu; // khung chat đã hiện lý do, ở đây chỉ trả lại chữ
    }
    localStorage.removeItem(khoaCu);
    dangGui = false; luu(); ve();
  }

  // ---------- bảng lệnh khi gõ / ----------
  const bang = h("ul", { class: "cg-goi bang-lenh", role: "listbox", "aria-label": "Kỹ năng và lệnh", hidden: true });
  let khop = [], viTri = 0;
  const dong = () => { bang.hidden = true; khop = []; };
  const lay_ = (l) => { dong(); if (l.goi) ra.dien(`/${l.ma} `); else { o.value = "/" + l.ma; gui(); } };
  const muc = (l, i) => h("li", { role: "option", "aria-selected": String(i === viTri), onpointerdown: (e) => { e.preventDefault(); lay_(l); } },
    l.cachLam ? [h("strong", { class: "bl-cach" }, l.ten), h("span", { class: "nho" }, l.khi)] : [h("strong", {}, "/" + l.ma), h("span", {}, l.ten, l.goi && h("span", { class: "nho" }, " " + l.goi))]);
  const veBang = () => {
    const nhom = (l) => l?.nhom || "Lệnh", dau = (chu) => khop.some((l) => l.nhom) && h("li", { role: "presentation", class: "bl-nhom" }, chu);
    bang.hidden = !khop.length;
    bang.replaceChildren(...khop.flatMap((l, i) => [(!i || nhom(khop[i - 1]) !== nhom(l)) && dau(nhom(l)), muc(l, i)]).filter(Boolean));
    const r = the.getBoundingClientRect(), xuong = innerHeight - r.bottom > r.top; // màn chào: ô soạn đứng giữa màn, phía nào rộng hơn thì mở về phía đó
    bang.classList.toggle("xuong", xuong); bang.style.maxHeight = Math.min(300, (xuong ? innerHeight - r.bottom : r.top) - 24) + "px";
    bang.querySelector("[aria-selected=true]")?.scrollIntoView({ block: "nearest" });
  };
  const timLenh = () => {
    const m = /^\/((?:[^\s/]| (?! )){0,40})$/.exec(o.value), q = m && thuong(m[1]), da = m && lenhTrong(o.value), xong = da && (da.chu || o.value.endsWith(" ")); // có dấu cách để gõ được tên nhiều chữ. xong: đã đủ tên, đang viết thêm
    viTri = 0; khop = m && !xong ? cacLenh().filter((l) => l.ma.startsWith(q) || l.cu?.startsWith(q) || q.length > 1 && thuong(l.ten).includes(q)) : [];
    veBang();
  };
  o.addEventListener("input", () => { timLenh(); if (o.value === "/" || o.value[0] === "/" && !daNap()) napCachLam().then((moi) => { if (moi && document.activeElement === o) timLenh(); }); });
  o.addEventListener("keydown", (e) => {
    if (bang.hidden || e.isComposing) return;
    if (e.key === "ArrowDown" || e.key === "ArrowUp") { viTri = (viTri + (e.key === "ArrowDown" ? 1 : khop.length - 1)) % khop.length; veBang(); } else if (e.key === "Enter" || e.key === "Tab") lay_(khop[viTri]); else if (e.key === "Escape") dong(); else return;
    e.preventDefault(); e.stopImmediatePropagation();
  }, true);
  o.addEventListener("blur", dong);

  o.addEventListener("input", () => { ve(); luu(); });
  o.addEventListener("keydown", (e) => { if (e.key === "Tab" && !e.shiftKey && goiYCau && !o.value) { e.preventDefault(); nhanGoiY(); } });
  // Bộ gõ đang ghép chữ thì chưa gửi: đợi ghép xong từ cuối rồi mới gửi, không mất dấu, không sót chữ.
  o.addEventListener("keydown", (e) => {
    const enter = e.key === "Enter" || e.code === "Enter";
    choGhep = enter && !e.shiftKey && !chamTay.matches && (e.isComposing || e.keyCode === 229);
    if (!enter || e.shiftKey || chamTay.matches || choGhep) return;
    e.preventDefault(); gui();
  });
  o.addEventListener("compositionend", () => { if (choGhep) { choGhep = false; setTimeout(gui); } });
  o.addEventListener("paste", (e) => { // chép từ Excel, Word có cả chữ lẫn ảnh: lấy chữ
    if (e.clipboardData.files.length && !e.clipboardData.getData("text/plain")) { e.preventDefault(); nhanTep(e.clipboardData.files); return; }
    const chu = e.clipboardData.getData("text/plain");
    if (chu.length > DAN_DAI || chu.split("\n").length > DAN_DONG) { e.preventDefault(); dan.push(chu.replace(/\r\n/g, "\n")); luu(); ve(); }
  });
  the.addEventListener("click", (e) => { if (e.target === the) o.focus(); });

  const ra = {
    el: h("div", { class: "soan" }, bang, the), nhanTep, viec, o, go, mucThem, veLoiMoi: datCho,
    chay(c) { dangChay = c; if (c) boGoiY(); nutDung.disabled = false; ve(); },
    doiKhoa(k, mo = false) { const cu = khoa; khoa = "zero.nhap." + k; o.dispatchEvent(new CustomEvent("doi-cuoc", { detail: { cu, moi: khoa, mo } })); }, // mo: mở cuộc khác; không thì là cuộc mới vừa có mã
    moNhap(k) {
      this.doiKhoa(k, true);
      let n = {};
      try { n = JSON.parse(localStorage.getItem(khoa)) || {}; } catch { /* nháp hỏng thì bỏ */ }
      o.value = n.chu || ""; if (o.value[0] === "/") napCachLam(); tep = (n.tep || []).map((d) => ({ ten: tenTep(d), duong_dan: d })); dan = n.dan || []; trich = n.trich || ""; boGoiY(); dong();
      ve();
      if (!chamTay.matches) o.focus();
    },
    kemTep(cau) { cauKem = cau; chon.click(); },
    dien(chu) { o.value = chu; luu(); ve(); o.focus(); o.setSelectionRange(chu.length, chu.length); },
  };
  ra.datTen = (t) => { ten = t; o.setAttribute("aria-label", `Nhắn cho ${ten}`); datCho(); };
  ra.trich = (chu) => { trich = chu; luu(); ve(); o.focus(); };
  ra.dung = () => { if (!dangChay || nutDung.disabled) return false; nutDung.click(); return true; };
  ra.trong = () => !o.value && !tep.length && !dan.length;
  ra.goiY = (cau) => { if (ra.trong() && !dangChay) { goiYCau = cau; datCho(); ve(); } };
  hep.addEventListener("change", ve);
  for (const e of gop.oSoan.map((f) => f(ra)).filter(Boolean)) (e.matches(".tep-dang-mo") ? oThem : oPhai).append(e); // tệp đang mở đứng cạnh dấu cộng vì nó là thứ đi kèm câu; model và mic đứng cạnh nút gửi
  return ra;
}
