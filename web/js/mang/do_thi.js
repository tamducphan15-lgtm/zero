// Đồ thị ghi chú kiểu Obsidian, dáng thiên hà. Chấm là ghi chú, sợi là liên kết. Vẽ bằng WebGL tự viết, xếp chỗ ở luồng riêng (luc-do-thi.js).
// Mở ra là hình mới nhất, đứng yên. Xem bộ não lớn lên theo ngày là một chế độ riêng, chỉ vào khi bấm nút.
import { h, bieu, nut, nutHinh, khoiLoi, thuong, conTrong, bao } from "../dom.js";
import { phien } from "../goi.js";
import { ghiChuMoi } from "./wiki.js";

const MAU = { dark: ["#D9A98F", "#9CCBA8", "#E3B04B", "#EFA9BF", "#A3C4E0", "#C7AEDB", "#E6D29A", "#8FCFC5", "#D7A6C6", "#B4C97A", "#E89273", "#B9B6AA"],
  light: ["#A34A26", "#356A43", "#8A6220", "#A0365A", "#2F608B", "#6B4F8F", "#7A6A10", "#1F6F66", "#8A3F78", "#4F6B1E", "#B5552F", "#5E5D59"] };
const mauGl = (hex) => [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16) / 255);
const cham_ = (m) => h("i", { class: "dt-mau", style: `--t:${MAU.dark[m]};--s:${MAU.light[m]}` });
const itDong = matchMedia("(prefers-reduced-motion: reduce)");
const NHIP_HOI = 4000;

// Nhớ hình lần trước. Trong lúc Zero còn mở: cả dữ liệu lẫn chỗ đứng, nên quay lại là thấy liền. Qua lần tải lại: chỗ đứng của bộ não xem sau cùng
const HINH = new Map(), KHOA_CHO = "zero.do_thi", NHO_TOI_DA = 6000; // quá số này thì phần nhớ lấn chỗ của chữ đang gõ dở trong localStorage
function choCu(bo) { try { const d = JSON.parse(localStorage.getItem(KHOA_CHO)); return new Map(d?.bo === bo ? d.cho : []); } catch { return new Map(); } }
function nhoCho(bo, cham, cho) {
  if (cham.length > NHO_TOI_DA) return;
  try { localStorage.setItem(KHOA_CHO, JSON.stringify({ bo, cho: cham.map((x, i) => [x[0], [Math.round(cho[i * 2]), Math.round(cho[i * 2 + 1])]]) })); } catch { /* hết chỗ thì lần sau xếp lại từ đầu */ }
}

// ---------- nét vẽ ----------
const CHUNG = `#version 300 es
precision highp float;
uniform vec2 khung; uniform vec3 may; uniform float lucNay, moc, sang;
vec2 chieu(vec2 p) { return (p - may.xy) * may.z * 2. / khung * vec2(1., -1.); }
float hien(float sinh) { return clamp((moc - sinh) / max(2., moc * .012), 0., 1.); }`;
const CHAM_V = CHUNG + `
layout(location=0) in vec2 cho; layout(location=1) in vec4 mau; layout(location=2) in float mo; layout(location=3) in float co;
uniform float diem; out vec4 m; out float toe;
void main() {
  float s = float(gl_VertexID), v = hien(s), nay = v < 1. ? 1. + .7 * sin(v * 3.14159) : 1.;
  gl_Position = vec4(chieu(cho), 0., 1.); gl_PointSize = v <= 0. ? 0. : max(co * diem * nay * (.7 + .5 * mo), 5.);
  float nhay = .88 + .12 * sin(lucNay * 1.4 + s * 2.399);
  m = vec4(mau.rgb, mo * nhay * min(v * 2., 1.) * (sang > .5 ? 1. : clamp(.4 + may.z * 1.4, 0., 1.))); toe = mau.a + (v < 1. ? 1.2 * (1. - v) : 0.) + max(mo - 1., 0.);
}`;
const CHAM_F = `#version 300 es
precision highp float;
in vec4 m; in float toe; out vec4 ra; uniform float sang;
void main() {
  float d = length(gl_PointCoord - .5) * 2.; if (d > 1.) discard;
  float loi = smoothstep(.3, .2, d), quang = pow(1. - d, 2.6) * toe;
  if (sang > .5) { float a = min(loi * .95 + quang * .42, 1.) * min(m.a, 1.); ra = vec4(m.rgb * a, a); }
  else ra = vec4((mix(m.rgb, vec3(1.), .6 * smoothstep(.24, .04, d)) * loi + m.rgb * quang * .6) * m.a, 0.);
}`;
const SOI_V = CHUNG + `
layout(location=0) in vec2 cho; layout(location=1) in vec4 mau; layout(location=2) in float mo; layout(location=3) in vec2 dau;
out vec4 m; out float u; out float pha;
void main() { gl_Position = vec4(chieu(cho), 0., 1.); m = vec4(mau.rgb, mo * hien(dau.y)); u = dau.x; pha = fract(dau.y * .618); }`;
const SOI_F = `#version 300 es
precision highp float;
in vec4 m; in float u; in float pha; out vec4 ra; uniform float sang, lucNay, nen;
void main() {
  float noi = max(m.a - 1., 0.), chay = noi * exp(-60. * pow(fract(lucNay * .45 + pha) * 1.3 - .15 - u, 2.));
  float a = min(m.a, 1.) * nen + noi * .34 + chay * .8;
  ra = sang > .5 ? vec4(m.rgb * a, a) : vec4(m.rgb * a, 0.);
}`;

function chuongTrinh(gl, v, f) {
  const p = gl.createProgram();
  for (const [k, s] of [[gl.VERTEX_SHADER, v], [gl.FRAGMENT_SHADER, f]]) { const o = gl.createShader(k); gl.shaderSource(o, s); gl.compileShader(o); gl.attachShader(p, o); }
  gl.linkProgram(p);
  if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p) || "WebGL");
  const n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS), u = {};
  for (let i = 0; i < n; i++) { const t = gl.getActiveUniform(p, i).name; u[t] = gl.getUniformLocation(p, t); }
  return { p, u };
}

// Bụi sao xoắn ốc sau lưng đồ thị: vẽ một lần, sau đó chỉ xoay cả tấm nên không tốn gì.
function veTinhVan(c, sang) {
  const R = 512, k = c.getContext("2d"), nn = (() => { let s = 7; return () => ((s = (s * 16807) % 2147483647) / 2147483647); })();
  c.width = c.height = R * 2;
  k.clearRect(0, 0, R * 2, R * 2);
  k.globalCompositeOperation = sang ? "source-over" : "lighter";
  const mau = sang ? ["181,85,47", "217,119,87", "138,98,32"] : ["217,119,87", "232,176,120", "150,140,125"];
  for (let i = 0; i < 90; i++) {
    const t = Math.pow(nn(), 0.7), g = t * 5.2 + (i % 2) * Math.PI + (nn() - 0.5) * 0.5, r = 40 + t * 380, px = R + Math.cos(g) * r, py = R + Math.sin(g) * r, b = 50 + nn() * 90, m = k.createRadialGradient(px, py, 0, px, py, b);
    m.addColorStop(0, `rgba(${mau[i % 5 === 0 ? 1 : i % 3 ? 0 : 2]},${(sang ? 0.035 : 0.05) * (1.15 - t)})`); m.addColorStop(1, `rgba(${mau[0]},0)`);
    k.fillStyle = m; k.fillRect(px - b, py - b, b * 2, b * 2);
  }
  for (let i = 0; i < 2600; i++) {
    const t = Math.pow(nn(), 0.6), g = t * 5.2 + (i % 2) * Math.PI + (nn() + nn() - 1) * (0.9 - t * 0.3), r = 14 + t * 480 + (nn() - 0.5) * 30, co = nn() < 0.04 ? 1.5 : 0.7;
    k.fillStyle = `rgba(${sang ? "94,93,89" : i % 7 ? "229,227,218" : "232,146,115"},${(0.1 + nn() * 0.4) * (1.1 - t) * (sang ? 0.45 : 1)})`;
    k.beginPath(); k.arc(R + Math.cos(g) * r, R + Math.sin(g) * r, co, 0, 7); k.fill();
  }
}

// ---------- trang ----------
async function ve(goc, con) {
  const canvas = h("canvas", { class: "dt-ve", "aria-hidden": "true" });
  // Khử răng cưa của trình duyệt làm chậm chín lần lúc phóng to với 3.000 chấm trên card liền máy; chấm đã tự mờ mép trong nét vẽ
  const gl = canvas.getContext("webgl2", { antialias: false, premultipliedAlpha: true, powerPreference: "high-performance" });
  if (!gl) { bao("Trình duyệt này chưa vẽ được đồ thị nên Zero mở danh sách ghi chú."); location.replace("#/wiki" + (con ? "/" + con : "")); return; }
  goc.classList.add("do-thi-cot"); goc.parentElement?.classList.add("do-thi-trang");
  const chuTren = h("canvas", { class: "dt-ve dt-chu", "aria-hidden": "true" }), tinhVan = h("canvas", { class: "dt-tinh-van", "aria-hidden": "true" });
  const oTim = h("input", { type: "search", placeholder: "Tìm ghi chú", "aria-label": "Tìm ghi chú trong đồ thị", autocomplete: "off" }), dsTim = h("ul", { class: "dt-kq", hidden: true });
  const loc = h("div", { class: "dt-loc", role: "group", "aria-label": "Lọc theo thư mục" }), the = h("div", { class: "dt-the", hidden: true, "aria-live": "polite" });
  const thanh = h("input", { type: "range", min: "0", step: "any", "aria-label": "Thời điểm" }), ngay = h("output", { class: "dt-ngay" });
  const nutChay = nutHinh("chay", "Chạy", () => (dien ? dungDien() : batDien())), oLich = h("div", { class: "dt-gio dt-kinh", role: "group", "aria-label": "Lịch sử của Wiki", hidden: true }, nutChay, thanh, ngay, nut("Về hình mới nhất", thoatLich, { bt: "dong", kieu: "nut-chu" }));
  const nutLich = nut("Xem lịch sử", vaoLich, { bt: "chay", kieu: "dt-kinh", title: "Xem bộ não lớn lên từ ghi chú đầu tiên" });
  const khung = h("div", { class: "do-thi" }, tinhVan, canvas, chuTren, h("div", { class: "dt-man" }), h("div", { class: "dt-tren" }, h("div", { class: "dt-tim" }, oTim, dsTim), nut("Về giữa", () => { chon = -1; dongThe(); vua(); }, { bt: "dich", kieu: "dt-kinh hep-hinh", title: "Về giữa, thấy cả đồ thị" }), nutLich),
    h("div", { class: "dt-duoi" }, the, loc, oLich));
  goc.append(khung);

  const bo = phien.boNao, k2 = chuTren.getContext("2d");
  const pCham = chuongTrinh(gl, CHAM_V, CHAM_F), pSoi = chuongTrinh(gl, SOI_V, SOI_F), dem = (n) => Array.from({ length: n }, () => gl.createBuffer()), bC = dem(4), bS = dem(4), vC = gl.createVertexArray(), vS = gl.createVertexArray();

  // n chấm, xếp theo lúc tạo nên số thứ tự cũng là thứ tự ra đời; moc là số chấm đang hiện
  let n = 0, cham = [], soi = new Int32Array(0), ke = [], cho = new Float32Array(0), dich = null, mo = new Float32Array(0), moDich = mo, co = mo, thuMuc = [], nhom = mo, tat = new Set(), anLe = false;
  let moc = 0, mocDich = 0, dien = 0, chon = -1, tro = -1, etag = "", luong = null, lanXep = 0, song = true, thay = false, ban = true, truoc = 0, tuyChinh = false, hoi = 0, moLan = 1;
  let san = false, dungNgay = true, vuaMo = true, xemLich = false, tim_ = con && decodeURIComponent(con); // san: đã có hình để xem; dungNgay: khung đầu thì máy quay đứng sẵn đúng chỗ, không lướt tới; vuaMo: chưa hỏi máy chủ xong lần đầu; tim_: ghi chú cần rọi ngay khi có hình
  const may = { x: 0, y: 0, k: 1 }, mayDich = { x: 0, y: 0, k: 1 };
  let W = 1, H = 1, D = 1, tong = "", rongCua = 0;
  const ve1 = () => { ban = true; if (!cho_) cho_ = requestAnimationFrame(khungHinh); };
  let cho_ = 0;

  // ---------- dữ liệu ----------
  async function nap() {
    const r = await fetch("/api/wiki/do-thi", { headers: { "X-Bo-Nao": bo, ...(etag && { "If-None-Match": etag }) }, credentials: "same-origin" });
    if (r.status === 304) return;
    if (!r.ok) throw { loi: "Chưa lấy được đồ thị.", cach_sua: "Đợi vài giây rồi thử lại." };
    const d = await r.json();
    if (!song || xemLich) return;
    etag = r.headers.get("ETag");
    const moi = new Map(); d.cham.forEach((x, i) => { if (x[2] !== "Tài liệu") moi.set(i, moi.size); }); // tài liệu của bot nằm ở trang Tệp, không phải ghi chú
    dat(d.cham.filter((_, i) => moi.has(i)), d.soi.filter((s) => s.every((i) => moi.has(i))).flat().map((i) => moi.get(i)));
  }
  function dat(c, s) {
    const dangChon = cham[chon]?.[0];
    let cu = san ? new Map(cham.map((x, i) => [x[0], [cho[i * 2], cho[i * 2 + 1]]])) : HINH.get(bo)?.cho || choCu(bo);
    cham = c; n = c.length; soi = Int32Array.from(s); ke = c.map(() => []);
    for (let e = 0; e < soi.length; e += 2) { ke[soi[e]].push(soi[e + 1]); ke[soi[e + 1]].push(soi[e]); }
    const dem_ = new Map(); c.forEach((x) => dem_.set(x[2], (dem_.get(x[2]) || 0) + 1));
    thuMuc = [...dem_].sort((a, b) => b[1] - a[1]);
    const hang = new Map(thuMuc.map(([t], i) => [t, Math.min(i, 11)]));
    nhom = Float32Array.from(c, (x) => hang.get(x[2]));
    cho = new Float32Array(n * 2); mo = new Float32Array(n).fill(1); co = Float32Array.from(ke, (x) => 3 + 1.7 * Math.sqrt(x.length));
    const moi = c.filter((x) => !cu.has(x[0])).length;
    if (!san && moi > n * 0.3) cu = new Map(); // nhớ được quá ít thì xếp lại từ đầu cho hình cân
    c.forEach((x, i) => {
      const biet = cu.get(x[0]);
      if (biet) { cho[i * 2] = biet[0]; cho[i * 2 + 1] = biet[1]; return; }
      const b = ke[i].find((q) => cu.has(c[q][0])), g = i * 2.399;
      if (b != null) { const [bx, by] = cu.get(c[b][0]); cho[i * 2] = bx + Math.cos(g) * 26; cho[i * 2 + 1] = by + Math.sin(g) * 26; return; }
      const R = 13 * Math.sqrt(n), h_ = nhom[i] * 2.399 + 0.6, xa = ke[i].length ? 0.52 * R : 1.35 * R, r = ke[i].length ? 8 * Math.sqrt(i % 900) : 20; // mỗi thư mục một góc trời, ghi chú lẻ ở vành ngoài
      cho[i * 2] = Math.cos(ke[i].length ? h_ : g) * xa + Math.cos(g) * r; cho[i * 2 + 1] = Math.sin(ke[i].length ? h_ : g) * xa + Math.sin(g) * r;
    });
    tro = -1; chon = dangChon ? c.findIndex((x) => x[0] === dangChon) : -1; dich = null; lanXep++;
    if (chon < 0) dongThe();
    mocDich = n + n * 0.02 + 3;
    moc = san && moi && !vuaMo && !itDong.matches ? Math.max(0, n - moi) : mocDich; // chỉ ghi chú vừa thêm trong lúc đang xem mới hiện dần
    thanh.max = n;
    demSoi(); datMau(); datMo(true); veLoc(); veGio();
    trong.hidden = n > 0; khung.classList.toggle("dt-rong", !n);
    if (moi) { luong ??= moLuong(); luong.postMessage({ cho, soi, nong: cu.size ? Math.min(0.25, 0.04 + moi / n) : 1, lan: lanXep }); } else xepXong(cho); // thêm ít thì chỉ nới nhẹ, hình đang quen mắt không bị xô
    ve1();
  }
  function moLuong() {
    const l = new Worker(new URL("../luc-do-thi.js", import.meta.url));
    l.onmessage = ({ data }) => { if (data.lan === lanXep) xepXong(data.cho); };
    return l;
  }
  const doi = h("div", { class: "dt-trong", "aria-live": "polite" }, h("span", { class: "xoay" }), h("p", {}, "Đang xếp các ghi chú vào bầu trời")), henDoi = setTimeout(() => khung.append(doi), 400);
  const thoiDoi = () => { clearTimeout(henDoi); doi.remove(); };
  function xepXong(moi) {
    thoiDoi();
    HINH.set(bo, { etag, cham, soi, cho: new Map(cham.map((x, i) => [x[0], [moi[i * 2], moi[i * 2 + 1]]])) });
    nhoCho(bo, cham, moi);
    if (san) dich = moi; else { cho = moi; duaCho(); san = n > 0; rongCua = 0; khung.classList.toggle("dt-san", san); }
    const i = tim_ && san ? cham.findIndex((x) => x[0] === tim_) : -1;
    if (i >= 0) { tim_ = ""; chieuVao(i, true); }
    ve1();
  }
  const trong = h("div", { class: "dt-trong", hidden: true }, conTrong("Wiki chưa có ghi chú nào. Có ghi chú đầu tiên là có chấm đầu tiên ở đây.", h("a", { class: "nut", href: "#/tro-chuyen" }, "Nhờ Zero viết từ một tài liệu"), nut("Tự viết ghi chú", ghiChuMoi, { bt: "them" })));
  khung.append(trong);

  // ---------- đưa lên card hình ----------
  function dua(b, du, vi, cach, dong) { gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, du, dong ? gl.DYNAMIC_DRAW : gl.STATIC_DRAW); gl.enableVertexAttribArray(vi); gl.vertexAttribPointer(vi, cach, gl.FLOAT, false, 0, 0); }
  const doi2 = (nguon, cach) => { const ra = new Float32Array(soi.length * cach); for (let i = 0; i < soi.length; i++) for (let j = 0; j < cach; j++) ra[i * cach + j] = nguon[soi[i] * cach + j]; return ra; };
  function duaCho() { gl.bindVertexArray(vC); dua(bC[0], cho, 0, 2, true); gl.bindVertexArray(vS); dua(bS[0], doi2(cho, 2), 0, 2, true); }
  function demSoi() {
    const dau = new Float32Array(soi.length * 2);
    for (let e = 0; e < soi.length; e += 2) { dau[e * 2 + 2] = 1; dau[e * 2 + 1] = dau[e * 2 + 3] = Math.max(soi[e], soi[e + 1]); }
    gl.bindVertexArray(vC); dua(bC[3], co, 3, 1); gl.bindVertexArray(vS); dua(bS[3], dau, 3, 2); duaCho();
  }
  function datMau() {
    tong = document.documentElement.dataset.theme === "light" ? "light" : "dark";
    const bang = MAU[tong].map(mauGl), m = new Float32Array(n * 4), quang = Math.min(1, Math.max(0.42, 26 / Math.sqrt(n || 1)));
    for (let i = 0; i < n; i++) m.set([...bang[nhom[i]], quang], i * 4);
    gl.bindVertexArray(vC); dua(bC[1], m, 1, 4); gl.bindVertexArray(vS); dua(bS[1], doi2(m, 4), 1, 4);
    veTinhVan(tinhVan, tong === "light");
  }
  const thayDuoc = (i) => !tat.has(cham[i][2]) && (!anLe || ke[i].length > 0) && i < moc;
  // Sáng tối của từng chấm: đang rọi vào ai thì người đó và hàng xóm sáng lên, còn lại lùi xuống
  function datMo(ngay_) {
    const roi = tro >= 0 ? tro : chon, gan = roi >= 0 ? new Set([roi, ...ke[roi]]) : null, q = oTim.value.trim() ? new Set(tim(oTim.value, n)) : null;
    moDich = Float32Array.from(cham, (x, i) => (tat.has(x[2]) || (anLe && !ke[i].length) ? 0 : gan ? (i === roi ? 1.7 : gan.has(i) ? 1.25 : 0.16) : q ? (q.has(i) ? 1.5 : 0.14) : 1));
    if (ngay_ || itDong.matches) mo.set(moDich);
    moLan = 0; ve1();
  }
  function duaMo() {
    gl.bindVertexArray(vC); dua(bC[2], mo, 2, 1, true);
    const roi = tro >= 0 ? tro : chon, s = new Float32Array(soi.length);
    for (let e = 0; e < soi.length; e += 2) { const a = soi[e], b = soi[e + 1]; s[e] = s[e + 1] = roi >= 0 && (a === roi || b === roi) && mo[a] > 0.05 && mo[b] > 0.05 ? 1 + Math.max(0, Math.min(1, (mo[roi] - 1) * 1.4)) : Math.min(mo[a], mo[b], 1); }
    gl.bindVertexArray(vS); dua(bS[2], s, 2, 1, true);
  }

  // ---------- máy quay ----------
  const raMan = (i) => [(cho[i * 2] - may.x) * may.k + W / 2, (cho[i * 2 + 1] - may.y) * may.k + H / 2];
  const vaoCho = (px, py) => [(px - W / 2) / may.k + may.x, (py - H / 2) / may.k + may.y];
  function banKinh(toi) { // vừa khung với phần có liên kết, vành ghi chú lẻ được phép chờm ra mép
    const r = [], le = [], tr = (ds) => ds.sort((a, b) => a - b)[Math.floor(ds.length * 0.985)] || 0;
    for (let i = 0; i < toi; i++) (ke[i].length ? r : le).push(Math.hypot(cho[i * 2], cho[i * 2 + 1]));
    return Math.max(60, tr(r) * 1.06, tr(le) * (toi < 300 ? 1.15 : 0.72));
  }
  function vua() { tuyChinh = false; rongCua = 0; ve1(); }
  function toi(i, k = Math.max(may.k, 1.5)) { tuyChinh = true; Object.assign(mayDich, { x: cho[i * 2], y: cho[i * 2 + 1], k }); ve1(); }

  function khungHinh(t) {
    cho_ = 0;
    if (!khung.isConnected) return dong();
    if (!thay || !san || document.hidden) return;
    const dt = Math.min(0.05, (t - truoc) / 1000 || 0.016), tinh = itDong.matches;
    // Đứng yên thì chỉ còn sao nhấp nháy: vẽ ba mươi hình một giây là đủ
    if (!ban && t - truoc < 30) { cho_ = requestAnimationFrame(khungHinh); return; }
    truoc = t;
    let dong_ = false;
    if ((document.documentElement.dataset.theme === "light" ? "light" : "dark") !== tong && n) datMau();
    if (dich) { // có ghi chú mới: các chấm cũ lướt tới chỗ mới
      const f = tinh ? 1 : 1 - Math.exp(-dt * 14);
      let xa = 0;
      for (let i = 0; i < cho.length; i++) { const d = dich[i] - cho[i]; cho[i] += d * f; if (Math.abs(d) > xa) xa = Math.abs(d); }
      duaCho();
      if (xa < 0.05) dich = null;
      dong_ = true;
    }
    if (moLan < 1) {
      moLan = 1;
      const f = tinh ? 1 : 1 - Math.exp(-dt * 16);
      for (let i = 0; i < n; i++) { const d = moDich[i] - mo[i]; if (Math.abs(d) > 0.004) { mo[i] += d * f; moLan = 0; } else mo[i] = moDich[i]; }
      duaMo(); dong_ = true;
    }
    if (dien) { moc += dt * dien; if (moc >= mocDich) { moc = mocDich; dungDien(); } veGio(); dong_ = true; }
    else if (moc < mocDich && !xemLich) { moc = Math.min(mocDich, moc + dt * Math.max(n, 40) / 1.6 * (moc < n * 0.5 ? 0.8 : 0.5)); veGio(); dong_ = true; }
    if (!tuyChinh && n && (dich || dien || !rongCua || dong_ && moc < mocDich)) { const r = banKinh(dien ? Math.max(8, Math.min(n, Math.ceil(moc))) : n); rongCua = r; Object.assign(mayDich, { x: 0, y: 0, k: Math.min(3, (Math.min(W, H * 1.15) / 2 - 24) / r) }); }
    const f = tinh || dungNgay ? 1 : 1 - Math.exp(-dt * (keo ? 40 : 7)); dungNgay = false;
    for (const q of ["x", "y", "k"]) { const d = mayDich[q] - may[q]; if (Math.abs(d) > Math.abs(mayDich[q]) * 1e-4 + 1e-4) { may[q] += d * f; dong_ = true; } else may[q] = mayDich[q]; }
    veHinh(t / 1000);
    ban = dong_ || !!keo;
    if (ban || !tinh) cho_ = requestAnimationFrame(khungHinh);
  }

  function veHinh(giay) {
    const sang = tong === "light", lucNay = itDong.matches ? 0 : giay % 6283;
    gl.viewport(0, 0, canvas.width, canvas.height); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT);
    if (!n) return k2.clearRect(0, 0, chuTren.width, chuTren.height);
    gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, sang ? gl.ONE_MINUS_SRC_ALPHA : gl.ONE);
    for (const [p, v, kieu, so] of [[pSoi, vS, gl.LINES, soi.length], [pCham, vC, gl.POINTS, n]]) {
      gl.useProgram(p.p); gl.bindVertexArray(v);
      gl.uniform2f(p.u.khung, W, H); gl.uniform3f(p.u.may, may.x, may.y, may.k); gl.uniform1f(p.u.lucNay, lucNay); gl.uniform1f(p.u.moc, moc); gl.uniform1f(p.u.sang, sang ? 1 : 0);
      if (p === pCham) gl.uniform1f(p.u.diem, D * 7 * Math.pow(Math.max(may.k, 0.12), 0.62)); else gl.uniform1f(p.u.nen, (sang ? 0.2 : 0.17) * Math.min(1, Math.max(0.45, 50 / Math.sqrt(soi.length || 1))) * Math.min(1.6, 0.7 + may.k * 0.5));
      if (so) gl.drawArrays(kieu, 0, so);
    }
    veChu(sang);
  }
  // Tên chỉ hiện ở chỗ đang nhìn: chấm được rọi, hàng xóm của nó, vài chấm nhiều sợi nhất; phóng to thì thêm dần
  let daiThu = [];
  function veChu(sang) {
    k2.setTransform(D, 0, 0, D, 0, 0); k2.clearRect(0, 0, W, H);
    k2.textAlign = "center"; k2.textBaseline = "top"; k2.lineJoin = "round";
    const roi = tro >= 0 ? tro : chon, chiem = [], tranDs = roi >= 0 ? 24 : Math.min(70, Math.round(7 * Math.max(1, Math.pow(may.k, 1.7) * 4)));
    if (daiThu.n !== n || daiThu.e !== etag) { daiThu = Array.from({ length: n }, (_, i) => i).sort((a, b) => ke[b].length - ke[a].length); daiThu.n = n; daiThu.e = etag; }
    const ds = roi >= 0 ? [roi, ...ke[roi].slice().sort((a, b) => ke[b].length - ke[a].length)] : daiThu;
    let so = 0;
    for (const i of ds) {
      if (so >= tranDs) break;
      if (!thayDuoc(i) || (roi < 0 && moDich[i] < 1)) continue;
      const [px, py] = raMan(i);
      if (px < -40 || py < -20 || px > W + 40 || py > H + 20) continue;
      const lon = i === roi, c = lon ? 14 : 12, chu = cham[i][1].length > 34 ? cham[i][1].slice(0, 33) + "…" : cham[i][1];
      k2.font = `${lon ? 600 : 500} ${c}px "Be Vietnam Pro", "Segoe UI", sans-serif`;
      const r = k2.measureText(chu).width / 2 + 5, y0 = py + 4 + co[i] * Math.pow(Math.max(may.k, 0.12), 0.62) * 1.1;
      if (!lon && chiem.some((o) => Math.abs(o[0] - px) < o[2] + r && Math.abs(o[1] - y0) < 17)) continue;
      chiem.push([px, y0, r]); so++;
      k2.lineWidth = 4; k2.strokeStyle = sang ? "rgba(250,249,245,0.92)" : "rgba(31,30,29,0.88)"; k2.strokeText(chu, px, y0);
      k2.fillStyle = sang ? "rgba(20,20,19,0.97)" : "rgba(250,249,245,0.96)"; k2.fillText(chu, px, y0);
    }
  }

  // ---------- chuột, ngón tay ----------
  const ngon = new Map();
  let keo = null;
  const cucBo = (e) => { const r = canvas.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; };
  function duoi(px, py, tam) {
    let gan = -1, d = tam * tam;
    for (let i = 0; i < n; i++) { if (!thayDuoc(i)) continue; const [x, y] = raMan(i), q = (x - px) ** 2 + (y - py) ** 2; if (q < d) { d = q; gan = i; } }
    return gan;
  }
  function phong(px, py, k) {
    k = Math.min(9, Math.max(0.05, k));
    Object.assign(mayDich, { x: may.x, y: may.y }); tuyChinh = true;
    const [ax, ay] = vaoCho(px, py), q = may.k / k;
    Object.assign(mayDich, { k, x: ax - (ax - may.x) * q, y: ay - (ay - may.y) * q }); ve1();
  }
  chuTren.addEventListener("pointerdown", (e) => {
    chuTren.setPointerCapture(e.pointerId); ngon.set(e.pointerId, cucBo(e)); dsTim.hidden = true;
    const [a, b] = [...ngon.values()];
    keo = b ? { hai: Math.hypot(a[0] - b[0], a[1] - b[1]), k: may.k, xa: 99 } : { p: a, xa: 0 };
  });
  chuTren.addEventListener("pointermove", (e) => {
    const p = cucBo(e);
    if (!keo) { if (e.pointerType === "mouse") doiTro(duoi(...p, 16)); return; }
    ngon.set(e.pointerId, p);
    const [a, b] = [...ngon.values()];
    if (b) { phong((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, keo.k * Math.hypot(a[0] - b[0], a[1] - b[1]) / (keo.hai || 1)); return; }
    if (!keo.p) { keo.p = p; return; }
    const dx = p[0] - keo.p[0], dy = p[1] - keo.p[1];
    keo.xa += Math.abs(dx) + Math.abs(dy); keo.p = p;
    if (keo.xa < 5) return;
    tuyChinh = true; mayDich.k = may.k; mayDich.x -= dx / may.k; mayDich.y -= dy / may.k; ve1();
  });
  const nha = (e) => {
    const p = cucBo(e), bam = keo && keo.xa < 5 && ngon.size === 1 && e.type === "pointerup";
    ngon.delete(e.pointerId); keo = ngon.size ? { xa: 99 } : null;
    if (!bam) return;
    const i = duoi(...p, e.pointerType === "mouse" ? 16 : 26);
    if (i < 0) { chon = -1; dongThe(); datMo(); } else if (e.pointerType === "mouse") moGhiChu(cham[i][0]); else chieuVao(i);
  };
  chuTren.addEventListener("pointerup", nha); chuTren.addEventListener("pointercancel", nha);
  chuTren.addEventListener("pointerleave", () => doiTro(-1));
  chuTren.addEventListener("wheel", (e) => { e.preventDefault(); phong(...cucBo(e), mayDich.k * Math.exp(-e.deltaY * (e.deltaMode ? 0.05 : 0.0016))); }, { passive: false });
  function doiTro(i) { if (i === tro) return; tro = i; chuTren.style.cursor = i >= 0 ? "pointer" : ""; datMo(); }
  const moGhiChu = (duong) => { location.hash = "#/wiki/" + encodeURIComponent(duong); };
  const dongThe = () => { the.hidden = true; };
  function chieuVao(i, bay) { // chạm bằng ngón tay hay chọn từ ô tìm: rọi vào chấm và hiện thẻ có nút mở
    chon = i; tro = -1; datMo(); if (bay) toi(i);
    const duong = cham[i][0];
    the.replaceChildren(h("strong", {}, cham[i][1]), h("span", { class: "nho" }, [cham[i][2], `${ke[i].length} liên kết`, new Date(cham[i][3] * 1000).toLocaleDateString("vi-VN")].filter(Boolean).join(" · ")),
      h("div", { class: "hang" }, nut("Mở ghi chú", () => moGhiChu(duong), { kieu: "nut-xac-nhan" }), nut("Đóng", () => { chon = -1; dongThe(); datMo(); })));
    the.hidden = false;
  }

  // ---------- tìm, lọc, dòng thời gian ----------
  const tim = (q, tran) => { const t = thuong(q.trim()).split(/\s+/), ra = []; for (let i = 0; i < n && ra.length < tran; i++) { const v = thuong(cham[i][1]); if (t.every((x) => v.includes(x))) ra.push(i); } return ra.sort((a, b) => ke[b].length - ke[a].length); };
  oTim.addEventListener("input", () => {
    const co_ = oTim.value.trim(), ds = co_ ? tim(oTim.value, n).slice(0, 8) : [];
    dsTim.hidden = !co_;
    dsTim.replaceChildren(...(ds.length ? ds.map((i) => h("li", {}, h("button", { type: "button", onclick: () => { oTim.value = ""; dsTim.hidden = true; chieuVao(i, true); } }, cham_(nhom[i]), h("span", {}, cham[i][1])))) : [h("li", { class: "nho" }, "Không có ghi chú nào khớp.")]));
    chon = -1; dongThe(); datMo();
  });
  oTim.addEventListener("keydown", (e) => { if (e.key === "Enter") dsTim.querySelector("button")?.click(); if (e.key === "Escape") { oTim.value = ""; dsTim.hidden = true; datMo(); } });
  function veLoc() {
    const vien = (ten, bat, doi, m, so) => h("button", { type: "button", class: "dt-vien", "aria-pressed": String(bat), onclick: (e) => { doi(); e.currentTarget.setAttribute("aria-pressed", String(e.currentTarget.getAttribute("aria-pressed") !== "true")); datMo(); } }, m != null && cham_(m), ten, so != null && h("span", {}, so.toLocaleString("vi-VN")));
    loc.replaceChildren(...thuMuc.slice(0, 14).map(([t, so], i) => vien(t || "Ngoài thư mục", !tat.has(t), () => (tat.has(t) ? tat.delete(t) : tat.add(t)), Math.min(i, 11), so)), vien("Ghi chú đứng một mình", !anLe, () => { anLe = !anLe; }));
  }
  function veGio() {
    const i = Math.min(n, Math.ceil(moc)), c = cham[Math.max(0, i - 1)];
    if (document.activeElement !== thanh || dien) thanh.value = i;
    thanh.style.setProperty("--da", n ? `${(100 * i) / n}%` : "0%");
    ngay.textContent = c ? `${new Date(c[3] * 1000).toLocaleDateString("vi-VN")} · ${i.toLocaleString("vi-VN")} ghi chú` : "";
  }
  function batDien() { if (moc >= n) moc = 0; tuyChinh = false; dien = mocDich / Math.min(26, Math.max(7, n / 110)); datNutChay("dung", "Dừng lại"); ve1(); }
  function dungDien() { dien = 0; datNutChay("chay", "Chạy"); }
  function datNutChay(hinh, ten) { nutChay.replaceChildren(bieu(hinh)); nutChay.setAttribute("aria-label", ten); nutChay.title = ten; }
  function vaoLich() { xemLich = true; nutLich.hidden = !(oLich.hidden = false); chon = -1; dongThe(); datMo(); moc = 0; batDien(); nutChay.focus({ focusVisible: false }); }
  function thoatLich() { dungDien(); xemLich = false; oLich.hidden = !(nutLich.hidden = false); moc = mocDich; veGio(); vua(); nutLich.focus({ focusVisible: false }); }
  thanh.addEventListener("input", () => { if (dien) dungDien(); const v = Number(thanh.value); moc = v >= n ? mocDich : v; veGio(); ve1(); });

  // ---------- vòng đời ----------
  const doCo = new ResizeObserver(() => { const r = khung.getBoundingClientRect(); if (!r.width) return; W = r.width; H = r.height; D = Math.min(2, devicePixelRatio || 1); for (const c of [canvas, chuTren]) { c.width = Math.round(W * D); c.height = Math.round(H * D); } rongCua = 0; ve1(); });
  const doThay = new IntersectionObserver(([e]) => { thay = e.isIntersecting; ve1(); });
  const nghe = new AbortController(), tuy = { signal: nghe.signal };
  document.addEventListener("visibilitychange", ve1, tuy); itDong.addEventListener("change", ve1, tuy);
  new MutationObserver((_, o) => (song ? ve1() : o.disconnect())).observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });
  addEventListener("hashchange", () => setTimeout(() => khung.isConnected || dong()), tuy);
  function dong() { if (!song) return; song = false; clearInterval(hoi); cancelAnimationFrame(cho_); luong?.terminate(); doCo.disconnect(); doThay.disconnect(); nghe.abort(); gl.getExtension("WEBGL_lose_context")?.loseContext(); }
  doCo.observe(khung); doThay.observe(khung);
  hoi = setInterval(() => { if (thay && !document.hidden && !xemLich) nap().catch(() => {}); }, NHIP_HOI); // mất mạng thì đồ thị đang có vẫn xem được, lần sau hỏi lại
  const cu = HINH.get(bo);
  if (cu) { etag = cu.etag; dat(cu.cham, cu.soi); }
  try { await nap(); } catch (e) { if (!san) { thoiDoi(); khung.append(h("div", { class: "dt-trong" }, khoiLoi(e, () => location.reload()))); } }
  vuaMo = false;
}

export const trang = [{ ma: "do-thi", ten: "Đồ thị", bt: "do_thi", trong: "wiki", thu: 4, ta: "Các ghi chú trong Wiki và chỗ chúng nối nhau, vẽ thành hình. Bấm một chấm để đọc.",
  cach: ["Viết ghi chú đầu tiên ở Wiki là có chấm đầu tiên.", "Hai ghi chú nhắc tới nhau thì có sợi nối.", "Bấm Xem lịch sử để xem bộ não lớn lên từ ghi chú đầu tiên."], ve }];
