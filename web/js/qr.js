// Vẽ mã QR ngay trong trang, không gọi dịch vụ nào. Chữ thường tới 213 byte, mức sửa lỗi M, theo ISO 18004.
const SUA = [10, 16, 26, 18, 24, 16, 18, 22, 22, 26], KHOI = [1, 1, 1, 2, 2, 4, 4, 4, 5, 5]; // phiên bản 1 tới 10: số byte sửa lỗi mỗi khối, số khối

const tongByte = (v) => { // số byte chứa được sau khi trừ các hoa văn cố định
  let n = (16 * v + 128) * v + 64;
  if (v >= 2) { const c = Math.floor(v / 7) + 2; n -= (25 * c - 10) * c - 55; if (v >= 7) n -= 36; }
  return n >> 3;
};
const nhan = (a, b) => { let z = 0; for (let i = 7; i >= 0; i--) { z = (z << 1) ^ ((z >>> 7) * 0x11d); z ^= ((b >>> i) & 1) * a; } return z; };

function suaLoi(du, so) { // phần dư Reed-Solomon
  const chia = Array(so - 1).fill(0).concat(1);
  let goc = 1;
  for (let i = 0; i < so; i++) { for (let j = 0; j < so; j++) { chia[j] = nhan(chia[j], goc); if (j + 1 < so) chia[j] ^= chia[j + 1]; } goc = nhan(goc, 2); }
  const ra = Array(so).fill(0);
  for (const b of du) { const k = b ^ ra.shift(); ra.push(0); chia.forEach((c, i) => { ra[i] ^= nhan(c, k); }); }
  return ra;
}

const MAT_NA = [(x, y) => (x + y) % 2, (x, y) => y % 2, (x) => x % 3, (x, y) => (x + y) % 3, (x, y) => (Math.floor(x / 3) + Math.floor(y / 2)) % 2,
  (x, y) => ((x * y) % 2) + ((x * y) % 3), (x, y) => (((x * y) % 2) + ((x * y) % 3)) % 2, (x, y) => (((x + y) % 2) + ((x * y) % 3)) % 2];

function phat(o) { // điểm phạt: mặt nạ nào ít điểm nhất thì máy ảnh dễ đọc nhất
  const n = o.length, cot = o.map((_, x) => o.map((d) => d[x]));
  let p = 0, den = 0;
  for (const d of [...o, ...cot]) {
    const chu = d.map(Number).join("");
    for (const m of chu.matchAll(/0{5,}|1{5,}/g)) p += m[0].length - 2;
    for (const mau of ["10111010000", "00001011101"]) for (let i = chu.indexOf(mau); i >= 0; i = chu.indexOf(mau, i + 1)) p += 40;
  }
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { den += o[y][x]; if (x + 1 < n && y + 1 < n && o[y][x] === o[y][x + 1] && o[y][x] === o[y + 1][x] && o[y][x] === o[y + 1][x + 1]) p += 3; }
  return p + Math.floor(Math.abs(den * 20 - n * n * 10) / (n * n)) * 10;
}

// Trả về các hàng ô, true là ô đen.
export function maQr(chu) {
  const byte = [...new TextEncoder().encode(chu)];
  const v = SUA.findIndex((s, i) => byte.length <= tongByte(i + 1) - s * KHOI[i] - (i < 9 ? 2 : 3)) + 1;
  if (!v) throw new Error("Chữ quá dài cho mã QR.");
  const tong = tongByte(v), so = SUA[v - 1], khoi = KHOI[v - 1], chua = tong - so * khoi, bit = [];
  const day = (gt, dai) => { for (let i = dai - 1; i >= 0; i--) bit.push((gt >>> i) & 1); };
  day(4, 4); day(byte.length, v < 10 ? 8 : 16); byte.forEach((b) => day(b, 8));
  day(0, Math.min(4, chua * 8 - bit.length)); day(0, (8 - (bit.length % 8)) % 8);
  for (let d = 0xec; bit.length < chua * 8; d ^= 0xec ^ 0x11) day(d, 8);
  const du = Array.from({ length: chua }, (_, i) => parseInt(bit.slice(i * 8, i * 8 + 8).join(""), 2));
  // chia khối, xen kẽ
  const ngan = khoi - (tong % khoi), dai = Math.floor(tong / khoi) - so, phan = [];
  for (let i = 0, k = 0; i < khoi; i++) { const d = du.slice(k, k += dai + (i < ngan ? 0 : 1)); phan.push([d, suaLoi(d, so)]); }
  const het = [];
  for (let i = 0; i <= dai; i++) phan.forEach(([d]) => { if (i < d.length) het.push(d[i]); });
  for (let i = 0; i < so; i++) phan.forEach(([, s]) => het.push(s[i]));

  const n = v * 4 + 17, o = Array.from({ length: n }, () => Array(n).fill(false)), giu = o.map((d) => d.slice());
  const dat = (x, y, den) => { if (x >= 0 && y >= 0 && x < n && y < n) { o[y][x] = !!den; giu[y][x] = true; } };
  for (let i = 0; i < n; i++) { dat(6, i, i % 2 === 0); dat(i, 6, i % 2 === 0); }
  for (const [a, b] of [[3, 3], [n - 4, 3], [3, n - 4]]) for (let i = -4; i <= 4; i++) for (let j = -4; j <= 4; j++) { const k = Math.max(Math.abs(i), Math.abs(j)); dat(a + i, b + j, k !== 2 && k !== 4); }
  const c = Math.floor(v / 7) + 2, buoc = Math.ceil((v * 4 + 4) / (c * 2 - 2)) * 2, tam = v < 2 ? [] : [6, ...Array.from({ length: c - 1 }, (_, i) => n - 7 - (c - 2 - i) * buoc)];
  for (const a of tam) for (const b of tam) if (!((a === 6 && (b === 6 || b === n - 7)) || (a === n - 7 && b === 6))) for (let i = -2; i <= 2; i++) for (let j = -2; j <= 2; j++) dat(a + i, b + j, Math.max(Math.abs(i), Math.abs(j)) !== 1);
  if (v >= 7) { let r = v; for (let i = 0; i < 12; i++) r = (r << 1) ^ ((r >>> 11) * 0x1f25); const b = (v << 12) | r; for (let i = 0; i < 18; i++) { const x = n - 11 + (i % 3), y = Math.floor(i / 3); dat(x, y, (b >>> i) & 1); dat(y, x, (b >>> i) & 1); } }
  const dangThuc = (m) => {
    let r = m; for (let i = 0; i < 10; i++) r = (r << 1) ^ ((r >>> 9) * 0x537);
    const b = ((m << 10) | r) ^ 0x5412, t = (i) => (b >>> i) & 1;
    for (let i = 0; i <= 5; i++) dat(8, i, t(i));
    dat(8, 7, t(6)); dat(8, 8, t(7)); dat(7, 8, t(8));
    for (let i = 9; i < 15; i++) dat(14 - i, 8, t(i));
    for (let i = 0; i < 8; i++) dat(n - 1 - i, 8, t(i));
    for (let i = 8; i < 15; i++) dat(8, n - 15 + i, t(i));
    dat(8, n - 8, 1);
  };
  dangThuc(0);
  let k = 0;
  for (let p = n - 1; p >= 1; p -= 2) {
    if (p === 6) p = 5;
    for (let d = 0; d < n; d++) for (let j = 0; j < 2; j++) {
      const x = p - j, y = ((p + 1) & 2) === 0 ? n - 1 - d : d;
      if (!giu[y][x] && k < het.length * 8) { o[y][x] = !!((het[k >>> 3] >>> (7 - (k & 7))) & 1); k++; }
    }
  }
  const lat = (m) => { for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) if (!giu[y][x] && MAT_NA[m](x, y) === 0) o[y][x] = !o[y][x]; };
  let nhat = 0, it = Infinity;
  for (let m = 0; m < 8; m++) { lat(m); dangThuc(m); const p = phat(o); if (p < it) { it = p; nhat = m; } lat(m); }
  lat(nhat); dangThuc(nhat);
  return o;
}

export function veQr(chu, nhan_ = "Mã QR") {
  const o = maQr(chu), n = o.length + 8, NS = "http://www.w3.org/2000/svg", s = document.createElementNS(NS, "svg"), nen = document.createElementNS(NS, "path"), p = document.createElementNS(NS, "path");
  for (const [k, v] of Object.entries({ viewBox: `0 0 ${n} ${n}`, role: "img", "aria-label": nhan_, class: "ma-qr", "shape-rendering": "crispEdges" })) s.setAttribute(k, v);
  nen.setAttribute("d", `M0 0h${n}v${n}H0z`); nen.setAttribute("fill", "#fff"); // luôn đen trên trắng, máy ảnh mới đọc chắc
  p.setAttribute("d", o.flatMap((d, y) => d.map((den, x) => den && `M${x + 4} ${y + 4}h1v1h-1z`).filter(Boolean)).join("")); p.setAttribute("fill", "#000");
  s.append(nen, p);
  return s;
}
