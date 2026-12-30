// Markdown thành phần tử trang. Chỉ tạo nút chữ và các thẻ ghi ở đây, nên HTML trong câu trả lời luôn hiện ra thành chữ.
import { h, bieu, nut, chepChu, hop, baoLoi } from "./dom.js";
import { diaChiTep, moTep, tenTep, laAnh, lay, phien } from "./goi.js";
import { gop } from "./mang.js";
import { xepDuoc, veKhoiRieng, nutXemHtml } from "./the-hien.js";

// `thay`: chỗ thử tiếp khi `duong` không có, vì liên kết trong ghi chú có khi tính từ gốc trợ lý
const mo = (duong, thay) => (gop.moTep[0] || moTep)(duong, thay).catch(baoLoi);
let nguon_ = false; // đang vẽ câu trả lời trong chat: tên ghi chú là nguồn, vẽ thành viên nhỏ có hình quyển sách, không lẫn vào lời
let nen = ""; // thư mục của ghi chú đang vẽ; trống là chữ trong chat, đường dẫn tính từ gốc trợ lý
const tuNen = (dia) => dia.split(/[\\/]/).reduce((ra, p) => (p === ".." ? ra.slice(0, -1) : p && p !== "." ? [...ra, p] : ra), nen.split("/").filter(Boolean)).join("/");

// ---------- trong một dòng ----------
const DUONG = String.raw`\(\s*(?:<([^<>\n]+)>|((?:[^()\n]|\([^()\n]*\))+?))(?:\s+"[^"\n]*")?\s*\)`;
const MAU = new RegExp([
  String.raw`\\([\\\x60*_{}[\]()#+\-.!|~>])`,                          // 1 thoát
  String.raw`(\x60+)([\s\S]*?[^\x60])\2(?!\x60)`,                        // 2 3 mã
  String.raw`(!?)\[((?:[^[\]]|\[[^\]]*\])*)\]` + DUONG,                  // 4 5 6 7 liên kết, ảnh
  String.raw`(\*\*|(?<![\p{L}\p{N}_])__)(?=\S)([\s\S]*?\S)\8(?!\8|\*|(?<=_)[\p{L}\p{N}])`, // 8 9 đậm
  String.raw`~~(?=\S)([\s\S]*?\S)~~`,                                    // 10 gạch
  String.raw`\*(?=[^\s*])((?:[^*]|\*\*[^*]+\*\*)*?[^\s*])\*(?!\*)`,      // 11 nghiêng
  String.raw`(?<![\p{L}\p{N}_])_(?=\S)([^_]*?\S)_(?![\p{L}\p{N}_])`,     // 12 nghiêng
  String.raw`<?(https?:\/\/[^\s<>"'\x60]+)>?`,                           // 13 địa chỉ trần
  String.raw`(!?)\[\[([^[\]\n|]+)(?:\|([^[\]\n]*))?\]\]`,                 // 14 15 16 [[ghi chú|chữ hiện]], ![[ảnh]]
  String.raw`<br\s*\/?>|\n`,
].join("|"), "gu");

const lienTien = (c) => c.replace(/(\d) (?=đ(?![\p{L}]))/gu, "$1\u00a0"); // số tiền không bị ngắt khỏi chữ đ
function trongDong(chu) {
  const ra = [];
  let cuoi = 0;
  for (const m of chu.matchAll(MAU)) {
    if (m.index > cuoi) ra.push(lienTien(chu.slice(cuoi, m.index)));
    cuoi = m.index + m[0].length;
    if (m[1]) ra.push(m[1]);
    else if (m[2]) ra.push(h("code", {}, m[3].replace(/^ (.*) $/s, "$1")));
    else if (m[6] || m[7]) ra.push(lienKet((m[6] || m[7]).trim(), m[5], m[4]));
    else if (m[9]) ra.push(h("strong", {}, trongDong(m[9])));
    else if (m[10]) ra.push(h("del", {}, trongDong(m[10])));
    else if (m[11] || m[12]) ra.push(h("em", {}, trongDong(m[11] || m[12])));
    else if (m[13]) {
      const dia = m[13].replace(/[.,;:!?)\]]+$/, (d) => (d.includes(")") && m[13].includes("(") ? d.replace(/[.,;:!?]+$/, "") : ""));
      ra.push(ngoai(dia, dia));
      cuoi -= m[0].length - m[0].indexOf(dia) - dia.length;
      if (m[0].startsWith("<") && chu[cuoi] === ">") cuoi++;
    } else if (m[15]) ra.push(m[14] && laAnh(m[15].trim()) ? anhTheoTen(m[15].trim()) : noiTen(m[15].trim(), m[16]?.trim()));
    else ra.push(h("br"));
  }
  if (cuoi < chu.length) ra.push(lienTien(chu.slice(cuoi)));
  return ra;
}

// [[tên]] trong ghi chú cũ: mở trang Tài liệu, tìm sẵn tên đó
export const noiTen = (ten, nhan) => phien.chung ? h("span", {}, nhan || ten) : h("a", { class: "noi-ten", href: "#/tep?tim=" + encodeURIComponent(ten.replace(/#.*/, "") || ten), "data-ten": ten }, nguon_ && bieu("ghi_chu_tep", 12), nhan || ten.replace(/#\^?/, ", "));

function anhTheoTen(ten) { // chỉ ghi tên ảnh, không ghi nó nằm ở đâu
  const o = h("span", {});
  const tim = phien.chung ? lay("/theo-ten?ten=" + encodeURIComponent(ten)) : lay("/tep/tim?q=" + encodeURIComponent(tenTep(ten))).then((r) => r.thay.find((t) => tenTep(t.duong).toLowerCase() === tenTep(ten).toLowerCase()));
  tim.then(({ duong }) => o.replaceWith(anhTep(duong))).catch(() => { o.className = "nho"; o.textContent = `Không mở được ảnh ${tenTep(ten)}`; });
  return o;
}

const ngoai = (dia, than) => h("a", { href: dia, target: "_blank", rel: "noopener noreferrer" }, than);

function lienKet(dia, nhan, anh) {
  const than = anh ? nhan || tenTep(dia) : trongDong(nhan);
  if (dia === "#/bai-hoc" && !phien.chung) return h("a", { href: dia }, than); // trang Quy định, Zero dẫn tới sau khi ghi một điều vừa dặn
  if (/^(https?:|mailto:|tel:)/i.test(dia)) return ngoai(dia, than); // ảnh ở trang ngoài chỉ hiện thành liên kết
  if (/^#|^[a-z][a-z0-9+.-]+:/i.test(dia) && !/^file:/i.test(dia)) return h("span", {}, than);
  let duong = dia.replace(/^file:\/+/i, "");
  try { duong = decodeURIComponent(duong); } catch { /* tên tệp có dấu % thật */ }
  const thay = nen && !/^([a-z]:)?[\\/]/i.test(duong) ? duong : "";
  if (thay) duong = tuNen(duong);
  return anh && laAnh(duong) ? anhTep(duong, nhan, thay) : nutTep(duong, than.length ? than : undefined, thay);
}

export const nutTep = (duong, ten = tenTep(duong), thay = "") => !phien.coTep(duong) && !phien.coTep(thay) ? h("span", {}, ten) : h("button", { type: "button", class: "nut-tep", title: "Mở " + tenTep(duong), onclick: () => mo(duong, thay) }, bieu("tep", 15), h("span", {}, ten));

export function anhTep(duong, nhan = "", thay = "") {
  const ten = nhan || tenTep(duong), anh = () => h("img", { src: diaChiTep(duong), alt: ten }), nho = anh();
  const o = h("button", { type: "button", class: "anh-tep", "aria-label": "Xem ảnh " + ten, onclick: () => {
    const lon = anh();
    lon.className = "anh-lon";
    hop(tenTep(duong), lon, h("div", { class: "hang cuoi" }, nut("Mở tệp", () => { lon.closest("dialog").close(); mo(duong); })));
  } }, nho);
  nho.onerror = () => o.replaceWith(thay && thay !== duong ? anhTep(thay, nhan) : h("span", { class: "nho" }, `Không mở được ảnh ${tenTep(duong)}`));
  return o;
}

// ---------- khối ----------
const RAO = /^ {0,3}(`{3,}|~{3,})\s*([^\s`]*)/, DE = /^ {0,3}(#{1,6})\s+(.*?)\s*#*\s*$/, KE = /^ {0,3}([-*_])(\s*\1){2,}\s*$/,
  MUC = /^(\s*)([-*+•]|\d{1,9}[.)])(\s+|$)/, NGAN = /^\s*\|?\s*:?-+:?\s*(\|\s*:?-+:?\s*)*\|?\s*$/;
// Danh sách tiếp số từ nhóm trước ("6. ...", "7. ...") nằm ngay dưới một dòng chữ: có dòng số kế tiếp, hay dòng trên là một cái tên nhóm in đậm. Một dòng "2005. ..." lẻ loi thì vẫn là chữ
const SO_DONG = /^ {0,3}(\d{1,3})[.)]\s+\S/;
function moSo(d, i) {
  const so = +SO_DONG.exec(d[i])?.[1], ke = d.slice(i + 1).find((x) => SO_DONG.test(x) || !x.trim());
  return so > 0 && (/^\s*(\*\*|__).+\1:?\s*$|:\s*$/.test(d[i - 1]) || +SO_DONG.exec(ke || "")?.[1] === so + 1);
}
const moBang = (d, i) => d[i].includes("|") && i + 1 < d.length && d[i + 1].includes("-") && d[i + 1].includes("|") && NGAN.test(d[i + 1]);

function tachKhoi(chu) {
  const d = chu.replace(/\r\n?/g, "\n").split("\n"), ra = [];
  let i = 0;
  const day = (loai, tu, den, them) => ra.push({ loai, nguon: d.slice(tu, den).join("\n"), ...them });
  while (i < d.length) {
    const tu = i;
    let m;
    if (!d[i].trim()) i++;
    else if ((m = RAO.exec(d[i]))) {
      const dong = new RegExp(`^ {0,3}${m[1][0]}{${m[1].length},}\\s*$`);
      for (i++; i < d.length && !dong.test(d[i]); i++);
      const xong = i < d.length;
      day("ma", tu, ++i, { ngon: m[2], ma: d.slice(tu + 1, i - 1).join("\n"), xong });
    } else if ((m = DE.exec(d[i]))) { i++; day("de", tu, i, { bac: m[1].length, chu: m[2] }); }
    else if (KE.test(d[i])) { i++; day("ke", tu, i); }
    else if (/^ {0,3}>/.test(d[i])) { while (i < d.length && /^ {0,3}>/.test(d[i])) i++; day("trich", tu, i, { chu: d.slice(tu, i).map((x) => x.replace(/^ {0,3}> ?/, "")).join("\n") }); }
    else if (moBang(d, i)) { for (i += 2; i < d.length && d[i].includes("|") && d[i].trim(); i++); day("bang", tu, i, { dong: d.slice(tu, i) }); }
    else if ((m = MUC.exec(d[i]))) {
      const lui = m[1].length;
      for (i++; i < d.length; i++) {
        const k = MUC.exec(d[i]);
        if (!d[i].trim()) { const sau = d.slice(i).find((x) => x.trim()); if (!sau || !(/^\s/.test(sau) && sau.search(/\S/) > lui || MUC.test(sau))) break; }
        else if (!k && d[i].search(/\S/) <= lui && (!d[i - 1].trim() || RAO.test(d[i]) || DE.test(d[i]))) break;
        else if (k && k[1].length <= lui && /\d/.test(k[2]) !== /\d/.test(m[2])) break;
      }
      day("ds", tu, i, { dong: d.slice(tu, i), so: /\d/.test(m[2]) ? parseInt(m[2], 10) : null, lui });
    } else {
      for (i++; i < d.length && d[i].trim() && !moSo(d, i) && !RAO.test(d[i]) && !DE.test(d[i]) && !/^ {0,3}>/.test(d[i]) && !(MUC.test(d[i]) && !/^\s*\d+[.)]/.test(d[i]) || /^\s*1[.)]\s/.test(d[i])) && !KE.test(d[i]) && !moBang(d, i); i++);
      day("doan", tu, i, { chu: d.slice(tu, i).map((x) => x.trim()).join("\n") });
    }
  }
  return ra;
}

// Phần sau dòng "## Xem thêm" của một câu trả lời thì gập, bấm là mở. Sao chép, đọc to và Telegram lấy chữ gốc nên vẫn đủ
const XEM_THEM = "xem thêm";
function gapThem(khoi) {
  const cuoi = khoi.at(-1), i = khoi.findIndex((k) => k.loai === "de" && k.chu.trim().toLowerCase() === XEM_THEM);
  if (i > 0) { const chu = khoi.slice(i + 1).map((k) => k.nguon).join("\n\n"); return [...khoi.slice(0, i), ...(chu ? [{ loai: "gap", nguon: "## Xem thêm\n" + chu, chu }] : [])]; }
  return khoi.length > 1 && cuoi.loai === "de" && XEM_THEM.startsWith(cuoi.chu.trim().toLowerCase()) ? khoi.slice(0, -1) : khoi; // dòng đó còn đang chảy ra: đợi, kẻo tiêu đề nháy lên rồi mất
}

// Cột toàn số (đ, %, ly, kg) mà model quên canh thì canh phải để so được bằng mắt. Ngày tháng, số điện thoại thì không phải số để so
const LA_SO = /^[+\-\u2212~]?\s*(\d{1,3}([.,]\d{3})+|\d+)([.,]\d+)?\s*(%|\p{L}{1,5})?$/u;
const cotSo = (o) => { const co = o.map((x) => x.replace(/[*_`]/g, "").trim()).filter((x) => x && x !== "-"); return co.length > 0 && !co.some((x) => /^0\d{6,}$/.test(x)) && co.filter((x) => LA_SO.test(x)).length >= co.length * 0.7; };
// Số tiền, ngày, khoảng ngày ngắn thì không gãy dòng: khung hẹp lại thì bảng cuộn ngang, chứ "07/12 đến 13/12" không xếp thành ba dòng
const NGAN_CO_SO = (o) => o.length <= 20 && /\d/.test(o);
// Bảng rộng hơn khung thì cuộn ngang, mép còn khuất mờ dần cho biết là còn nữa
const theoMep = new ResizeObserver((ds) => { for (const { target } of ds) mepBang(target.closest(".khung-bang")); });
const mepBang = (k) => { k?.classList.toggle("con", k.scrollLeft + k.clientWidth < k.scrollWidth - 4); k?.classList.toggle("cuon-ngang", k.scrollWidth > k.clientWidth + 4); };

const VAN_THUONG = /^(text|txt|plain|plaintext|md|markdown)$/i; // khối để chép, không phải mã: đầu khối chỉ có nút Sao chép

const laVan = (ngon, ma) => (!ngon || VAN_THUONG.test(ngon)) && !/[\u2500-\u257f]|\S {3,}\S|\t|[{};]$/m.test(ma); // bài viết để chép thì xuống dòng như văn; hình vẽ bằng chữ, cột canh bằng dấu cách, mã quên ghi tên thì giữ nguyên khuôn

const oBang = (dong) => dong.trim().replace(/^\|/, "").replace(/(?<!\\)\|$/, "").split(/(?<!\\)\|(?![^[\]]*\]\])/).map((o) => o.trim().replace(/\\\|/g, "|"));

function veKhoi(k) {
  switch (k.loai) {
    case "doan": return h("p", {}, trongDong(k.chu));
    case "de": return h("h" + Math.min(6, k.bac + 2), { class: "de" + k.bac }, trongDong(k.chu));
    case "ke": return h("hr");
    case "gap": return h("details", { class: "gap-them" }, h("summary", { class: "nut-chu" }, bieu("mui_ten", 14), "Xem thêm"), h("div", {}, tachKhoi(k.chu).map(veKhoi)));
    case "trich": return h("blockquote", {}, tachKhoi(k.chu).map(veKhoi));
    case "ma": {
      const rieng = veKhoiRieng(k.ngon, k.ma, k.xong);
      if (rieng) return rieng;
      const chep = h("button", { type: "button", class: "nut-chu", onclick: () => chepChu(k.ma, chep) }, bieu("chep", 15), "Sao chép");
      return h("div", { class: "khoi-ma" + (laVan(k.ngon, k.ma) ? " van" : "") }, h("div", { class: "khoi-ma-dau" }, h("span", {}, VAN_THUONG.test(k.ngon) ? "" : k.ngon), h("span", { class: "hang" }, k.ngon === "html" && k.xong && nutXemHtml(k.ma), chep)), h("pre", { tabindex: "0" }, h("code", {}, k.ma)));
    }
    case "bang": {
      const dau = oBang(k.dong[0]), than = k.dong.slice(2).map(oBang), canh = oBang(k.dong[1]).map((o, i) => (/^:-+:$/.test(o) ? "giua" : /-:$/.test(o) || !o.startsWith(":") && cotSo(than.map((d) => d[i] || "")) ? "phai" : ""));
      const hang = (d, the) => h("tr", {}, dau.map((_, i) => h(the, { class: [canh[i], the === "td" && NGAN_CO_SO(d[i] || "") && "lien"].filter(Boolean).join(" ") }, trongDong(d[i] || ""))));
      const bang = h("table", {}, h("thead", {}, hang(dau, "th")), h("tbody", {}, than.map((d) => hang(d, "td"))));
      xepDuoc(bang);
      const khung = h("div", { class: "khung-bang", tabindex: "0", role: "region", "aria-label": "Bảng, cuộn ngang được", onscroll: () => mepBang(khung) }, bang);
      theoMep.observe(khung); theoMep.observe(bang);
      return khung;
    }
    case "ds": {
      const muc = [];
      for (const d of k.dong) {
        const m = MUC.exec(d);
        if (m && m[1].length <= k.lui + 1) muc.push({ rong: m[0].length, dong: [d.slice(m[0].length)] });
        else { const c = muc.at(-1); c.dong.push(d.slice(Math.min(c.rong, Math.max(0, d.search(/\S|$/))))); }
      }
      return h(k.so == null ? "ul" : "ol", { start: k.so > 1 ? k.so : null }, muc.map(({ dong }) => {
        const tick = /^\[([ xX])\]\s+/.exec(dong[0]);
        if (tick) dong[0] = dong[0].slice(tick[0].length);
        const con = tachKhoi(dong.join("\n")).map((c, i) => (c.loai === "doan" && i === 0 ? h("span", {}, trongDong(c.chu)) : veKhoi(c)));
        return h("li", { class: tick && "tick" }, tick && h("input", { type: "checkbox", disabled: true, checked: tick[1] !== " ", "aria-label": tick[1] !== " " ? "Đã xong" : "Chưa xong" }), con);
      }));
    }
  }
}

// Vẽ vào `el`, giữ nguyên các khối đã vẽ mà nguồn không đổi: chữ chạy dần không vẽ lại cả câu, chữ đang bôi không mất.
// `thuMuc`: thư mục của ghi chú, để liên kết và ảnh trong đó tính từ chỗ nó nằm.
// Trả về các khối vừa vẽ mới.
export function veVao(el, chu, thuMuc = "") {
  nen = thuMuc; nguon_ = !!el.closest(".tin.zero");
  const cu = el._khoi || [], moi = nguon_ ? gapThem(tachKhoi(chu)) : tachKhoi(chu), o = [...el.childNodes], ra = [];
  let i = 0; // khối cũ đang xét: khối nào nguồn không đổi thì đứng yên, kể cả khi khối phía trên nó vừa sửa
  for (const k of moi) {
    const j = cu.indexOf(k.nguon, i);
    if (j >= 0) { while (i < j) o[i++].remove(); i++; continue; }
    const e = veKhoi(k);
    if (k.loai === "gap" && o[i]?.open) e.open = true; // đang đọc phần này mà chữ còn chảy
    el.insertBefore(e, o[i] || null); ra.push(e);
  }
  while (i < o.length) o[i++].remove();
  el._khoi = moi.map((k) => k.nguon);
  nen = "";
  return ra;
}
