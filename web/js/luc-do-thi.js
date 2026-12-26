// Xếp chỗ cho đồ thị ghi chú, chạy ở luồng riêng để trang không khựng: chấm đẩy nhau (cây bốn nhánh), sợi kéo lại, tâm hút nhẹ.
// Tính xong hẳn rồi mới gửi về, một lần: người xem không phải nhìn các chấm xô nhau.
const LAU_NHAT = 4000; // mili giây; nhiều nghìn ghi chú thì dừng ở đây, hình đã dàn đủ để đọc
let n = 0, x, y, vx, vy, bac, soi, nong = 0, ty = 1; // ty: khung rộng chia cao
let con = new Int32Array(0), tong, cx, cy, cham; // cây: 4 con mỗi ô, khối lượng, trọng tâm, chấm ở lá

function noiCho() {
  const co = Math.max(1024, con.length / 2), chep = (cu, Kieu, dai) => { const m = new Kieu(dai); if (cu) m.set(cu); return m; };
  con = chep(con, Int32Array, co * 4); cham = chep(cham, Int32Array, co);
  [tong, cx, cy] = [tong, cx, cy].map((cu) => chep(cu, Float64Array, co));
}

function dungCay() {
  let r = 1;
  for (let i = 0; i < n; i++) r = Math.max(r, Math.abs(x[i]), Math.abs(y[i]));
  let so = 1;
  const oMoi = (k) => { if (k * 4 >= con.length) noiCho(); con[k * 4] = con[k * 4 + 1] = con[k * 4 + 2] = con[k * 4 + 3] = 0; tong[k] = cx[k] = cy[k] = 0; cham[k] = -1; };
  oMoi(0);
  for (let i = 0; i < n; i++) {
    let o = 0, ox = 0, oy = 0, w = r, xuong = i;
    for (let sau = 0; ; sau++) {
      if (!tong[o] && cham[o] < 0 && !con[o * 4] && !con[o * 4 + 1] && !con[o * 4 + 2] && !con[o * 4 + 3]) { cham[o] = xuong; tong[o] = 1; cx[o] = x[xuong]; cy[o] = y[xuong]; break; }
      const cu = cham[o];
      if (cu >= 0) { // lá đang có một chấm: đẩy nó xuống một tầng
        if (sau > 24) { tong[o]++; break; } // hai chấm trùng chỗ
        cham[o] = -1;
        const q = (x[cu] > ox ? 1 : 0) + (y[cu] > oy ? 2 : 0), k = so++;
        oMoi(k); con[o * 4 + q] = k; cham[k] = cu; tong[k] = 1; cx[k] = x[cu]; cy[k] = y[cu];
      }
      cx[o] = (cx[o] * tong[o] + x[i]) / (tong[o] + 1); cy[o] = (cy[o] * tong[o] + y[i]) / (tong[o] + 1); tong[o]++;
      const q = (x[i] > ox ? 1 : 0) + (y[i] > oy ? 2 : 0);
      w /= 2; ox += q & 1 ? w : -w; oy += q & 2 ? w : -w;
      let k = con[o * 4 + q];
      if (!k) { k = so++; oMoi(k); con[o * 4 + q] = k; }
      o = k;
    }
  }
  return r * 2;
}

const xep = new Int32Array(4096), rong = new Float32Array(4096);
function day(canh, manh) {
  for (let i = 0; i < n; i++) {
    let d = 1, fx = 0, fy = 0;
    xep[0] = 0; rong[0] = canh;
    while (d) {
      const o = xep[--d], w = rong[d];
      if (!tong[o] || cham[o] === i) continue;
      const dx = x[i] - cx[o], dy = y[i] - cy[o], l = dx * dx + dy * dy + 30;
      if (cham[o] >= 0 || w * w < 0.9 * l) { const f = (manh * tong[o]) / l; fx += dx * f; fy += dy * f; }
      else for (let q = 0; q < 4; q++) { const k = con[o * 4 + q]; if (k) { xep[d] = k; rong[d++] = w / 2; } }
    }
    vx[i] += fx; vy[i] += fy;
  }
}

function buoc() {
  day(dungCay(), 34 * nong);
  for (let e = 0; e < soi.length; e += 2) {
    const a = soi[e], b = soi[e + 1], dx = x[b] - x[a], dy = y[b] - y[a], l = Math.sqrt(dx * dx + dy * dy) || 1;
    const f = ((l - 34) / l) * nong * 0.9 / Math.min(bac[a], bac[b]), t = bac[a] / (bac[a] + bac[b]);
    vx[b] -= dx * f * t; vy[b] -= dy * f * t; vx[a] += dx * f * (1 - t); vy[a] += dy * f * (1 - t);
  }
  for (let i = 0; i < n; i++) {
    const g = (bac[i] ? 0.045 : 0.032 + ((i * 0.618) % 1) * 0.016) * nong; // ghi chú đứng một mình dạt ra thành vành ngoài
    // Hút chiều ngắn mạnh hơn chiều dài: đám chấm thành bầu dục đúng tỉ lệ của khung, độ dày không đổi
    vx[i] = (vx[i] - x[i] * g * 2 / (1 + ty)) * 0.62; vy[i] = (vy[i] - y[i] * g * 2 * ty / (1 + ty)) * 0.62;
    x[i] += vx[i]; y[i] += vy[i];
  }
}

onmessage = ({ data }) => {
  n = data.cho.length / 2; soi = data.soi; nong = data.nong; ty = data.ty;
  x = new Float32Array(n); y = new Float32Array(n); vx = new Float32Array(n); vy = new Float32Array(n); bac = new Float32Array(n);
  for (let i = 0; i < n; i++) { x[i] = data.cho[i * 2]; y[i] = data.cho[i * 2 + 1]; }
  for (const i of soi) bac[i]++;
  const het = performance.now() + LAU_NHAT, nguoi = n > 800 ? 0.965 : 0.982; // đông thì nguội nhanh hơn: bớt gần nửa số bước, hình không khác mấy
  while (nong > 0.02 && performance.now() < het) { buoc(); nong *= nguoi; }
  const cho = new Float32Array(n * 2);
  for (let i = 0; i < n; i++) { cho[i * 2] = x[i]; cho[i * 2 + 1] = y[i]; }
  postMessage({ cho, lan: data.lan }, [cho.buffer]);
};
