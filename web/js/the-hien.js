// Khối tương tác trong câu trả lời: biểu đồ, biểu mẫu điền rồi gửi lại, bảng xếp được, trang HTML mở cạnh khung chat. Dữ liệu là chữ của model nên mọi thứ đi qua textContent.
import { h, nut, bieu, chepChu, baoLoi } from "./dom.js";
import { phien } from "./goi.js";

const TRAN_DIEM = 40, TRAN_CHUOI = 4;
const chu = (v, dai = 80) => String(v ?? "").slice(0, dai), so = (v) => (typeof v === "number" ? v : typeof v === "string" ? docSo(v) : null);
const viet = (n) => (n == null ? "" : n.toLocaleString("vi-VN", { maximumFractionDigits: 2 }));
const gon = (n) => (Math.abs(n) >= 1e9 ? viet(+(n / 1e9).toFixed(1)) + " tỷ" : Math.abs(n) >= 1e6 ? viet(+(n / 1e6).toFixed(1)) + " tr" : Math.abs(n) >= 1e4 ? viet(+(n / 1e3).toFixed(1)) + "k" : viet(n));

// "1.250.000đ", "12,5%", "-3.2" thành số; không phải số thì null
export function docSo(s) {
  const m = /^[^\d-]*(-?[\d.,\s]*\d)\s*(tỷ|tỉ|triệu|tr|nghìn|ngàn|k)?[^\d]*$/i.exec(s.trim());
  if (!m) return null;
  let c = m[1].replace(/\s/g, "");
  if (/^-?\d{1,3}([.,]\d{3})+$/.test(c)) c = c.replace(/[.,]/g, ""); // dấu phân nghìn
  else if (c.includes(",") && c.includes(".")) c = c.lastIndexOf(",") > c.lastIndexOf(".") ? c.replaceAll(".", "").replace(",", ".") : c.replaceAll(",", "");
  else c = c.replace(",", ".");
  const n = Number(c), nhan = { "tỷ": 1e9, "tỉ": 1e9, "triệu": 1e6, tr: 1e6, "nghìn": 1e3, "ngàn": 1e3, k: 1e3 }[m[2]?.toLowerCase()] || 1;
  return Number.isFinite(n) ? n * nhan : null;
}

// ---------- bảng: bấm đầu cột để xếp ----------
export function xepDuoc(bang) {
  const than = bang.tBodies[0], goc = [...than.rows];
  if (goc.length < 3) return;
  [...bang.tHead.rows[0].cells].forEach((o, i) => {
    let chieu = 0;
    const b = h("button", { type: "button", class: "xep-cot", title: "Bấm để xếp theo cột này", onclick: () => {
      chieu = chieu === 1 ? -1 : chieu === -1 ? 0 : 1;
      const gia = goc.map((r) => r.cells[i].textContent.trim()), laSo = gia.filter(Boolean).length > 0 && gia.every((g) => !g || docSo(g) != null);
      const thu = goc.map((r, j) => [r, gia[j]]).sort(([, x], [, y]) => (!x || !y ? (x ? -1 : y ? 1 : 0) : (laSo ? docSo(x) - docSo(y) : x.localeCompare(y, "vi", { numeric: true })) * chieu));
      than.append(...(chieu ? thu.map(([r]) => r) : goc));
      for (const x of bang.tHead.rows[0].cells) x.removeAttribute("aria-sort");
      if (chieu) o.setAttribute("aria-sort", chieu > 0 ? "ascending" : "descending");
    } });
    b.append(...o.childNodes, bieu("xuong", 12)); o.replaceChildren(b);
  });
}

// ---------- biểu đồ ----------
const NS = "http://www.w3.org/2000/svg";
const v = (the, thuoc, ...con) => { const e = document.createElementNS(NS, the); for (const [k, x] of Object.entries(thuoc)) e.setAttribute(k, x); e.append(...con); return e; };
function moc(cao, thap) { // các vạch tròn số
  const khoang = (cao - thap || 1) / 4, bac = 10 ** Math.floor(Math.log10(khoang)), b = [1, 2, 2.5, 5, 10].map((x) => x * bac).find((x) => x >= khoang), ra = [];
  for (let x = Math.floor(thap / b) * b; x < cao + b * 0.999; x += b) ra.push(+x.toFixed(10));
  return ra;
}

export function bieuDo(d) {
  const nhan = (d.nhan || []).slice(0, TRAN_DIEM).map((x) => chu(x, 40)), chuoi = (d.chuoi || []).slice(0, TRAN_CHUOI).map((c) => ({ ten: chu(c.ten, 40), so: nhan.map((_, i) => so(c.so?.[i])) }));
  if (nhan.length < 2 || !chuoi.length || !chuoi.some((c) => c.so.some((x) => x != null))) return null;
  const duong = d.loai === "duong", dv = chu(d.don_vi, 12), day = (n) => (n == null ? "chưa có số" : viet(n) + (dv && !/^[%đ]/.test(dv) ? " " : "") + dv);
  const o = h("figure", { class: "bieu-do-the" + (chuoi.length === 1 ? " mot-day" : "") }), khung = h("div", { class: "bd-khung" }), ghi = h("div", { class: "bd-ghi", role: "status", hidden: true });
  const tieu = chu(d.tieu_de, 120) || "Biểu đồ", chuGiai = chuoi.length > 1 && h("ul", { class: "bd-giai" }, chuoi.map((c, i) => h("li", {}, h("i", { class: "bd-m" + (i + 1) }), c.ten)));
  const bang = h("details", {}, h("summary", { class: "nut-chu" }, bieu("mui_ten", 14), "Xem số"), h("div", { class: "khung-bang", tabindex: "0" }, h("table", {}, h("thead", {}, h("tr", {}, h("th", {}, ""), chuoi.map((c) => h("th", { class: "phai" }, c.ten || "Số")))),
    h("tbody", {}, nhan.map((n, i) => h("tr", {}, h("td", {}, n), chuoi.map((c) => h("td", { class: "phai" }, day(c.so[i])))))))));
  xepDuoc(bang.querySelector("table"));
  o.append(h("figcaption", {}, tieu, dv && h("span", { class: "nho" }, " (" + dv + ")")), ...(chuGiai ? [chuGiai] : []), khung, ghi, bang);
  const tat = chuoi.flatMap((c) => c.so).filter((x) => x != null), vach = moc(Math.max(0, ...tat), duong && Math.min(...tat) > 0 && Math.min(...tat) > Math.max(...tat) * 0.6 ? Math.min(...tat) : Math.min(0, ...tat));
  function ve(rong) {
    const cao = 230, trai = Math.max(...vach.map((x) => gon(x).length)) * 7 + 10, duoi = 26, tren = 10, W = rong - trai - 8, H = cao - tren - duoi, min = vach[0], max = vach.at(-1);
    const y = (x) => tren + H - ((x - min) / (max - min || 1)) * H, bac = W / nhan.length, giua = (i) => trai + bac * (i + 0.5);
    const s = v("svg", { width: rong, height: cao, role: "img", "aria-label": `${tieu}. Bấm Xem số để đọc từng số.` });
    for (const x of vach) s.append(v("line", { x1: trai, x2: rong - 8, y1: y(x), y2: y(x), class: x === 0 ? "bd-goc" : "bd-luoi" }), v("text", { x: trai - 6, y: y(x) + 4, class: "bd-chu", "text-anchor": "end" }, gon(x)));
    const dai = Math.max(...nhan.map((n) => n.length)) * 6.6 + 10, buoc = Math.max(1, Math.ceil(dai / bac));
    const trongKhung = (x, dai_) => Math.max(dai_ / 2, Math.min(rong - dai_ / 2, x)); // chữ đứng giữa x, sát mép thì dịch vào cho khỏi cụt
    let ben = null; // nhãn bên trái: nhãn sau dịch vào mà đè lên thì bỏ nó
    nhan.forEach((n, i) => {
      if (i % buoc) return;
      const dai_ = n.length * 6.6, x = trongKhung(giua(i), dai_), e = v("text", { x, y: cao - 8, class: "bd-chu", "text-anchor": "middle" }, n);
      if (ben && x - dai_ / 2 < ben.het + 4) ben.e.remove();
      s.append(e); ben = { e, het: x + dai_ / 2 };
    });
    if (duong) chuoi.forEach((c, k) => {
      let dg = "", ngat = true;
      c.so.forEach((x, i) => { if (x == null) { ngat = true; return; } dg += `${ngat ? "M" : "L"}${giua(i)} ${y(x)}`; ngat = false; });
      s.append(v("path", { d: dg, class: `bd-duong bd-n${k + 1}` }));
      const cuoi = c.so.findLastIndex((x) => x != null);
      s.append(v("circle", { cx: giua(cuoi), cy: y(c.so[cuoi]), r: 4, class: `bd-cham bd-t${k + 1}` }));
    });
    else {
      const w = Math.min(24, Math.max(2, (bac * 0.72) / chuoi.length - 2));
      chuoi.forEach((c, k) => c.so.forEach((x, i) => {
        if (x == null) return;
        const x0 = giua(i) - ((w + 2) * chuoi.length - 2) / 2 + k * (w + 2), y0 = y(Math.max(0, min)), y1 = y(x), r = Math.min(4, w / 2, Math.abs(y0 - y1)), dau = y1 < y0 ? 1 : -1;
        s.append(v("path", { d: `M${x0} ${y0}V${y1 + r * dau}q0 ${-r * dau} ${r} ${-r * dau}h${w - 2 * r}q${r} 0 ${r} ${r * dau}V${y0}Z`, class: "bd-t" + (k + 1) }));
      }));
      // Đủ chỗ thì cột nào cũng ghi số, chật thì cột cao nhất và thấp nhất
      const cac = chuoi.flatMap((c, k) => c.so.map((x, i) => ({ x, i, k }))).filter((o_) => o_.x != null).sort((a, b) => a.x - b.x || a.i - b.i), du = chuoi.length === 1 && bac > 46;
      for (const { x, i, k } of du ? cac : new Set([cac[0], cac.at(-1)])) s.append(v("text", { x: trongKhung(giua(i) + (k - (chuoi.length - 1) / 2) * (w + 2), gon(x).length * 7), y: Math.max(11, y(x) + (x < 0 ? 14 : -5)), class: "bd-chu bd-so", "text-anchor": "middle" }, gon(x)));
    }
    const kim = v("line", { y1: tren, y2: tren + H, class: "bd-kim", visibility: "hidden" }); s.append(kim);
    const chi = (e) => {
      const i = Math.max(0, Math.min(nhan.length - 1, Math.floor((e.clientX - s.getBoundingClientRect().left - trai) / bac)));
      kim.setAttribute("x1", giua(i)); kim.setAttribute("x2", giua(i)); kim.setAttribute("visibility", "visible");
      ghi.hidden = false; ghi.replaceChildren(h("strong", {}, nhan[i]), ...chuoi.map((c, k) => h("span", {}, chuoi.length > 1 && h("i", { class: "bd-m" + (k + 1) }), chuoi.length > 1 && c.ten + ": ", day(c.so[i]))));
    };
    s.addEventListener("pointermove", chi); s.addEventListener("pointerdown", chi);
    s.addEventListener("pointerleave", () => { kim.setAttribute("visibility", "hidden"); });
    khung.replaceChildren(s);
  }
  let rongCu = 0;
  new ResizeObserver(([e]) => { const r = Math.floor(e.contentRect.width); if (r > 80 && r !== rongCu) { rongCu = r; ve(r); } }).observe(khung);
  return o;
}

// ---------- biểu mẫu: điền rồi gửi thành một câu ----------
export function bieuMauChat(d) {
  const cac = (d.o || []).slice(0, 30).filter((x) => x?.ten);
  if (!cac.length) return null;
  const o = cac.map((x) => {
    const ten = chu(x.ten, 80), can = !!x.can, goi = chu(x.goi_y, 120), chon = (x.chon || []).slice(0, 20).map((c) => chu(c, 80));
    const e = x.kieu === "chon" && chon.length ? h("select", { required: can }, h("option", { value: "" }, "Chọn"), chon.map((c) => h("option", {}, c))) : x.kieu === "dai" ? h("textarea", { rows: "3", required: can, placeholder: goi })
      : x.kieu === "tick" ? h("input", { type: "checkbox" }) : h("input", { type: { so: "number", ngay: "date" }[x.kieu] || "text", step: x.kieu === "so" ? "any" : null, required: can, placeholder: goi });
    return { ten, e, doc: () => (e.type === "checkbox" ? (e.checked ? "có" : "không") : e.type === "date" && e.value ? e.value.split("-").reverse().join("/") : e.value.trim()) };
  });
  const gui = h("button", { type: "submit", class: "nut nut-xac-nhan" }, chu(d.nut, 30) || "Gửi");
  const f = h("form", { class: "mau-chat", onsubmit: (e) => {
    e.preventDefault();
    const cau = [chu(d.tieu_de, 120) || "Điền biểu mẫu", ...o.filter((x) => x.doc()).map((x) => `- ${x.ten}: ${x.doc()}`)].join("\n");
    f.querySelectorAll("input,textarea,select,button").forEach((x) => { x.disabled = true; });
    f.dispatchEvent(new CustomEvent("gui-cau", { bubbles: true, detail: { cau, hong: (l) => { f.querySelectorAll("input,textarea,select,button").forEach((x) => { x.disabled = false; }); baoLoi(l); } } }));
    gui.replaceChildren(bieu("xong", 15), "Đã gửi");
  } }, d.tieu_de && h("strong", {}, chu(d.tieu_de, 120)), o.map((x) => h("label", { class: x.e.type === "checkbox" ? "o-chon" : "o" }, x.e.type === "checkbox" ? [x.e, x.ten] : [h("span", { class: "mau-ten" }, x.ten), x.e])), h("div", { class: "hang" }, gui));
  if (phien.chung) f.querySelectorAll("input,textarea,select,button").forEach((x) => { x.disabled = true; });
  return f;
}

// ---------- khối có rào: thuộc loại nào thì vẽ loại đó, trống là khối mã thường ----------
// ---------- bước tiếp theo: bấm là gửi câu đó. Việc gửi ra ngoài thì vẫn qua thẻ như thường ----------
export function viecTiep(d) {
  const ds = (Array.isArray(d) ? d : []).filter((x) => x?.nhan && x?.cau).slice(0, 3);
  if (!ds.length) return null;
  const o = h("div", { class: "viec-tiep", role: "group", "aria-label": "Làm tiếp" }, ds.map((x) => h("button", { type: "button", class: "nut", title: chu(x.cau, 300), disabled: Boolean(phien.chung), onclick: () => {
    const cac = o.querySelectorAll("button"); cac.forEach((b) => { b.disabled = true; });
    o.dispatchEvent(new CustomEvent("gui-cau", { bubbles: true, detail: { cau: chu(x.cau, 1000), hong: (l) => { cac.forEach((b) => { b.disabled = false; }); baoLoi(l); } } }));
  } }, chu(x.nhan, 40))));
  return o;
}

const VE = { "viec-tiep": [viecTiep, "Đang nghĩ bước tiếp theo"], "bieu-do": [bieuDo, "Đang vẽ biểu đồ"], "bieu-mau": [bieuMauChat, "Đang soạn biểu mẫu"] };
export function veKhoiRieng(ngon, ma, xong) {
  const co = VE[ngon];
  if (!co) return null;
  if (!xong) return h("p", { class: "nho" }, h("span", { class: "xoay" }), co[1]);
  try { return co[0](JSON.parse(ma)); } catch { return null; }
}

export const nutXemHtml = (ma) => phien.chung ? null : h("button", { type: "button", class: "nut-chu", onclick: async () => {
  const { moCanh } = await import("./mang/tep.js");
  const chep = nut("Sao chép mã", () => chepChu(ma, chep), { bt: "chep", kieu: "nut-chu" });
  moCanh("Trang xem thử", h("iframe", { sandbox: "allow-scripts", srcdoc: ma, title: "Trang xem thử" }), chep);
} }, bieu("chay", 14), "Mở xem");
