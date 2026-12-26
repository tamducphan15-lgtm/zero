// Văn phòng 3D: một căn phòng, mỗi người một bàn. Đồ đạc dựng bằng hình khối, bóng đổ tính một lần; chỉ người và màn hình là động.
import { WebGLRenderer, Scene, PerspectiveCamera, Group, Mesh, Vector2, Vector3, Color, Raycaster, Shape, ExtrudeGeometry, CylinderGeometry, SphereGeometry, CircleGeometry, PlaneGeometry, TorusGeometry, ConeGeometry,
  MeshStandardMaterial, MeshBasicMaterial, DirectionalLight, HemisphereLight, CanvasTexture, AdditiveBlending, PCFShadowMap, SRGBColorSpace } from "../../3d/three.js";
import { taoTrung } from "./trung.js";
import { TAM } from "./phang.js";
import { LoXo } from "./lo-xo.js";

const TONG = {
  dark: { nen: "#4d3f33", tuong: "#5f5044", go: "#a8754c", ghe: "#6e6156", kim: "#94897c", tham: 0.45, troi: "#27324a", dat: "#a08a70", tren: 1.35, nang: "#ffc88f", manh: 2.1 },
  light: { nen: "#efe0cb", tuong: "#fbf1e3", go: "#d9a878", ghe: "#b9c3d6", kim: "#a9aebd", tham: 0.42, troi: "#a8dcff", dat: "#f3d9bd", tren: 2.1, nang: "#fff0d6", manh: 2.3 },
};
const NGHE = 3.0, HANG = 3.1; // khoảng cách giữa hai bàn, giữa hai hàng

function hopBo(w, h, d, r = 0.08) { // hộp bo góc, đáy ở y = 0
  const s = new Shape(), a = w / 2 - r, b = d / 2 - r, v = Math.min(0.035, h / 3);
  s.moveTo(-a, -b - r); s.lineTo(a, -b - r); s.absarc(a, -b, r, -Math.PI / 2, 0); s.lineTo(a + r, b); s.absarc(a, b, r, 0, Math.PI / 2); s.lineTo(-a, b + r); s.absarc(-a, b, r, Math.PI / 2, Math.PI); s.lineTo(-a - r, -b); s.absarc(-a, -b, r, Math.PI, Math.PI * 1.5);
  const g = new ExtrudeGeometry(s, { depth: h - 2 * v, bevelEnabled: true, bevelThickness: v, bevelSize: v, bevelOffset: -v, bevelSegments: 2, curveSegments: 6 });
  return g.rotateX(-Math.PI / 2).translate(0, v, 0);
}
function quang() { // đốm sáng tròn mờ dần, để hắt sáng màn hình lên bàn
  const c = Object.assign(document.createElement("canvas"), { width: 64, height: 64 }), x = c.getContext("2d"), g = x.createRadialGradient(32, 32, 0, 32, 32, 32);
  g.addColorStop(0, "rgba(255,255,255,1)"); g.addColorStop(1, "rgba(255,255,255,0)"); x.fillStyle = g; x.fillRect(0, 0, 64, 64);
  return Object.assign(new CanvasTexture(c), { colorSpace: SRGBColorSpace });
}

// khung: phần tử chứa; nhanNguoi(ma): phần tử nhãn đặt trên đầu người đó; mo(ma): bấm vào một người
export function taoPhong(khung, canvas, { nhan, mo, tinh }) {
  const nguon = canvas.getContext("webgl2", { alpha: true, antialias: true, failIfMajorPerformanceCaveat: true });
  if (!nguon) return null;
  const ve = new WebGLRenderer({ canvas, context: nguon, alpha: true });
  ve.shadowMap.enabled = true; ve.shadowMap.type = PCFShadowMap; ve.shadowMap.autoUpdate = false;
  const canh = new Scene(), may = new PerspectiveCamera(26, 1, 1, 120), phong = new Group(), nangLen = new HemisphereLight(), nang = new DirectionalLight();
  canh.add(phong, nangLen, nang, nang.target);
  nang.castShadow = true; nang.shadow.mapSize.set(2048, 2048); nang.shadow.radius = 4; nang.shadow.bias = -0.0006; nang.shadow.normalBias = 0.03;
  const vat = Object.fromEntries(["nen", "tuong", "go", "ghe", "kim", "la", "chau", "tham", "sach1", "sach2", "sach3", "trang"].map((k) => [k, new MeshStandardMaterial({ roughness: 0.85 })]));
  const troi = new MeshBasicMaterial(), dom = quang(), nho = {}, HINH = (ten, tao) => (nho[ten] ??= tao());
  vat.la.color.set("#5fa777"); vat.chau.color.set("#e9dccb"); vat.trang.color.set("#f6efe6"); vat.sach1.color.set("#e2795a"); vat.sach2.color.set("#6f9bd1"); vat.sach3.color.set("#e6b44c");
  const khoi = (hinh, da, x, y, z, vao = phong, bong = true) => { const m = new Mesh(hinh, da); m.position.set(x, y, z); m.castShadow = bong; m.receiveShadow = true; vao.add(m); return m; };

  let nguoi = new Map(), kichThuoc = { w: 9, d: 8 }, nhanCam = new Color("#D97757"), toi = true, dau = "";

  function cay(x, z, to) {
    khoi(HINH("chau", () => new CylinderGeometry(0.27, 0.2, 0.42, 20)), vat.chau, x, 0.21, z).scale.setScalar(to);
    for (const [dx, y, dz, r] of [[0, 1.05, 0, 0.42], [-0.24, 0.78, 0.12, 0.3], [0.26, 0.8, -0.05, 0.32], [0.04, 1.42, 0.02, 0.27]]) khoi(HINH("la" + r, () => new SphereGeometry(r, 18, 14)), vat.la, x + dx * to, y * to, z + dz * to).scale.set(to, to * 1.12, to);
  }
  function dungPhong(w, d) {
    phong.clear();
    const lui = -d / 2;
    khoi(hopBo(w + 0.5, 0.3, d + 0.5, 0.5), vat.nen, 0, -0.3, 0, phong, false);
    khoi(hopBo(w + 0.5, 3.3, 0.22, 0.09), vat.tuong, 0, 0, lui - 0.12);
    // cửa sổ nhìn ra trời, kệ sách, cây
    const cs = -w * 0.27;
    khoi(hopBo(2.5, 1.62, 0.1, 0.04), vat.trang, cs, 1.12, lui + 0.03);
    khoi(HINH("kinh", () => new PlaneGeometry(2.26, 1.38)), troi, cs, 1.93, lui + 0.1, phong, false).receiveShadow = false;
    khoi(hopBo(0.07, 1.4, 0.07, 0.02), vat.trang, cs, 1.23, lui + 0.1); khoi(hopBo(2.3, 0.06, 0.07, 0.02), vat.trang, cs, 1.9, lui + 0.1);
    const mat = khoi(HINH("trang", () => new CircleGeometry(0.17, 32)), new MeshBasicMaterial({ color: toi ? "#fff3cf" : "#ffe08a", transparent: true, opacity: toi ? 1 : 0.9 }), cs + 0.62, 2.28, lui + 0.105, phong, false); mat.receiveShadow = false;
    const ks = w * 0.29;
    for (const y of [1.25, 2.0]) {
      khoi(hopBo(2.1, 0.07, 0.34, 0.03), vat.go, ks, y, lui + 0.17);
      let x = ks - 0.9;
      for (let i = 0; i < 9; i++) { const cao = 0.32 + ((i * 7 + y * 4) % 5) * 0.045, day_ = 0.09 + ((i * 3) % 3) * 0.02; if ((i + Math.round(y)) % 6 !== 5) khoi(hopBo(day_, cao, 0.22, 0.015), vat["sach" + (1 + ((i + Math.round(y * 2)) % 3))], x, y + 0.07, lui + 0.17); x += day_ + 0.035; }
    }
    khoi(HINH("chauNho", () => new CylinderGeometry(0.1, 0.075, 0.15, 16)), vat.chau, ks + 0.78, 1.4, lui + 0.17); khoi(HINH("laNho", () => new SphereGeometry(0.16, 16, 12)), vat.la, ks + 0.78, 1.58, lui + 0.17);
    cay(-w / 2 + 0.55, lui + 0.6, 1.15); cay(w / 2 - 0.55, lui + 0.6, 1); cay(w / 2 - 0.5, d / 2 - 0.55, 0.8);
    const tham = khoi(HINH("tham", () => new CylinderGeometry(1.75, 1.75, 0.035, 64)), vat.tham, 0, 0.012, lui + 1.95, phong, false); tham.castShadow = false;
    // đèn cây: ban đêm hắt một vùng sáng ấm lên tường và sàn
    const dx = Math.min(ks + 1.75, w / 2 - 1.3), bong = new MeshBasicMaterial({ color: toi ? "#ffd9a0" : "#fff6e6" });
    khoi(HINH("deDen", () => new CylinderGeometry(0.2, 0.22, 0.05, 24)), vat.kim, dx, 0.025, lui + 0.62); khoi(HINH("canDen", () => new CylinderGeometry(0.022, 0.022, 1.75, 10)), vat.kim, dx, 0.9, lui + 0.62);
    khoi(HINH("chao", () => new CylinderGeometry(0.17, 0.27, 0.34, 28)), bong, dx, 1.85, lui + 0.62, phong, false);
    if (toi) for (const [x, y, z, r, ngua] of [[dx, 1.75, lui + 0.02, 3.6, 0], [dx, 0.035, lui + 0.9, 4.2, 1], [cs, 0.034, lui + 1.5, 3.4, 1]]) {
      const v = khoi(new PlaneGeometry(r, r), new MeshBasicMaterial({ map: dom, color: x === cs ? "#8fa6d6" : "#ffb066", transparent: true, blending: AdditiveBlending, depthWrite: false, opacity: x === cs ? 0.16 : 0.42 }), x, y, z, phong, false); v.receiveShadow = false; if (ngua) v.rotation.x = -Math.PI / 2;
    }
    nang.position.set(-w * 0.55, 9, d * 0.65); nang.target.position.set(0, 0, 0);
    Object.assign(nang.shadow.camera, { left: -w * 0.8, right: w * 0.8, top: d * 0.85, bottom: -d * 0.85, near: 1, far: 34 }); nang.shadow.camera.updateProjectionMatrix();
  }

  const PHU_KIEN = [null, (g) => { // tai nghe
    const v = khoi(HINH("vong", () => new TorusGeometry(0.72, 0.045, 10, 40, Math.PI)), vat.ghe, 0, 0.12, 0, g); v.scale.y = 1.24;
    for (const b of [-1, 1]) khoi(HINH("cup", () => new CylinderGeometry(0.17, 0.17, 0.12, 20).rotateZ(Math.PI / 2)), vat.ghe, b * 0.78, 0.08, 0, g);
  }, (g, da) => { // nơ
    for (const b of [-1, 1]) khoi(HINH("no", () => new ConeGeometry(0.13, 0.24, 20).rotateZ(Math.PI / 2)), da, b * 0.13, -0.78, 0.6, g).rotation.set(0.25, b > 0 ? Math.PI : 0, 0);
    khoi(HINH("nut", () => new SphereGeometry(0.065, 14, 10)), da, 0, -0.78, 0.64, g);
  }, (g, da) => { // mũ
    const m = khoi(HINH("mu", () => new SphereGeometry(0.47, 32, 16, 0, Math.PI * 2, 0, Math.PI / 2)), da, 0, 0.62, -0.02, g); m.scale.set(1, 0.9, 1);
    const v = khoi(HINH("vanh", () => new CylinderGeometry(0.4, 0.4, 0.04, 32)), da, 0, 0.64, 0.34, g); v.scale.set(1, 1, 0.8);
  }, null];

  function dungBan(c, i, tong, zero) {
    const g = new Group(), to = zero ? 0.7 : 0.6, da = new MeshStandardMaterial({ color: c.long, roughness: 0.6 });
    khoi(hopBo(1.7, 0.08, 0.86, 0.14), vat.go, 0, 0.7, 0.82, g);
    for (const [x, z] of [[-0.7, 0.54], [0.7, 0.54], [-0.7, 1.1], [0.7, 1.1]]) khoi(HINH("chan", () => new CylinderGeometry(0.035, 0.028, 0.7, 10)), vat.kim, x, 0.35, z, g);
    khoi(hopBo(0.92, 0.12, 0.8, 0.2), vat.ghe, 0, 0.26, -0.02, g); khoi(HINH("tru", () => new CylinderGeometry(0.05, 0.05, 0.24, 10)), vat.kim, 0, 0.13, 0, g); khoi(HINH("de", () => new CylinderGeometry(0.34, 0.38, 0.05, 24)), vat.kim, 0, 0.025, 0, g);
    // máy tính gập: màn quay về phía người ngồi, lưng máy có vòng tròn của Zero
    const lap = new Group(); lap.position.set(0, 0.78, 0.86); g.add(lap);
    khoi(hopBo(0.62, 0.03, 0.4, 0.04), vat.kim, 0, 0, -0.08, lap);
    const nap = new Group(); nap.position.set(0, 0.02, 0.12); nap.rotation.x = 0.28; lap.add(nap);
    khoi(hopBo(0.62, 0.4, 0.025, 0.012), vat.kim, 0, 0, 0, nap);
    const vong = khoi(HINH("zero", () => new TorusGeometry(0.052, 0.014, 10, 32)), new MeshBasicMaterial({ color: c.long }), 0, 0.21, 0.018, nap, false);
    const sang = khoi(HINH("sang", () => new PlaneGeometry(1.5, 1.1)), new MeshBasicMaterial({ map: dom, color: c.long, transparent: true, blending: AdditiveBlending, depthWrite: false, opacity: 0 }), 0, 0.785, 0.62, g, false); sang.rotation.x = -Math.PI / 2; sang.receiveShadow = false;
    khoi(HINH("coc", () => new CylinderGeometry(0.065, 0.055, 0.14, 18)), da, 0.6, 0.85, 0.95, g);
    if (i % 2) khoi(hopBo(0.26, 0.05, 0.34, 0.02), vat["sach" + (1 + (i % 3))], -0.6, 0.78, 0.88, g); else { khoi(HINH("chauBe", () => new CylinderGeometry(0.075, 0.055, 0.11, 16)), vat.chau, -0.62, 0.835, 0.92, g); khoi(HINH("laBe", () => new SphereGeometry(0.11, 14, 10)), vat.la, -0.62, 0.97, 0.92, g); }

    const trung = taoTrung(), ngoi = new Group(); ngoi.position.set(0, 0.36 + to, 0); ngoi.scale.setScalar(to); ngoi.add(trung.than); g.add(ngoi);
    trung.than.castShadow = true; trung.than.userData.ma = c.ma;
    if (!zero) PHU_KIEN[c.phuKien % PHU_KIEN.length]?.(trung.than, da);
    const tay = [-1, 1].map((b) => khoi(HINH("tay", () => new SphereGeometry(0.085, 18, 14)), vat.trang, b * 0.2, 0.86, 0.66, g));
    const cham = [0, 1, 2].map((k) => { const m = khoi(HINH("cham", () => new SphereGeometry(0.055, 14, 10)), new MeshBasicMaterial({ color: c.long, transparent: true, opacity: 0 }), (k - 1) * 0.19, 0.36 + to * 2 + 0.2, 0, g, false); m.receiveShadow = false; return m; });
    const mat = Object.fromEntries(["mo", "cuoi", "ma", "sang", "m0", "m1", "m2", "y0", "y1", "y2"].map((k) => [k, new LoXo(0, 1, 0.3)]));
    phong.add(g);
    return { ma: c.ma, g, ngoi, trung, tay, cham, sang, vong, da, mat, tam: "ranh", to, lo: { quay: new LoXo(0, 1, 0.6), cui: new LoXo(0, 1, 0.6), nhay: new LoXo(0, 0.5, 0.42), nx: new LoXo(0, 1, 0.25), ny: new LoXo(0, 1, 0.25), sang: new LoXo(0, 1, 0.5) }, lech: i * 1.7, chop: 1 + i * 0.7, liec: { x: 0, y: 0, luc: 0 }, dinh: new Vector3() };
  }

  // ds: [{ma, long, anh, phuKien, tam}], người đầu là Zero
  function dat(ds) {
    const moi = JSON.stringify(ds.map(({ tam: _, ...c }) => c)) + toi;
    if (moi !== dau) {
      dau = moi; nguoi.clear();
      const n = ds.length - 1, cot = Math.min(Math.max(2, Math.ceil(Math.sqrt(n * 1.4))), 5), hang = Math.ceil(n / cot), w = Math.max(8.6, (cot + (hang > 1 ? 0.5 : 0)) * NGHE + 1), d = 3.4 + Math.max(1, hang) * HANG;
      kichThuoc = { w, d, hang }; dungPhong(w, d);
      ds.forEach((c, i) => {
        const b = dungBan(c, i, ds.length, !i), k = i - 1, r = Math.floor(k / cot), trongHang = r === hang - 1 ? n - r * cot : cot;
        i ? b.g.position.set((k % cot - (hang > 1 && trongHang === cot ? cot - 1 : trongHang - 1) / 2 + (hang > 1 && trongHang === cot ? (r % 2 ? 0.25 : -0.25) : 0)) * NGHE, 0, -d / 2 + 4.4 + r * HANG) : b.g.position.set(0, 0, -d / 2 + 1.55);
        b.trung.mac({ dang: c.dang, da: c.da, long: c.long, sang: !toi, anh: c.anh, ve: thuc }); nguoi.set(c.ma, b); datMat(b, c.tam, true);
      });
      ve.shadowMap.needsUpdate = true;
      // Card hình soạn phần tô màu ở luồng riêng, xong mới vẽ khung đầu: vẽ ngay thì cả trang đứng gần nửa giây
      const lan = ++soan; doiCo(); datMay(); Promise.race([ve.compileAsync(canh, may), new Promise((r) => setTimeout(r, 3000))]).catch(() => {}).then(() => { if (lan === soan) { soan = 0; thuc(); } });
    }
    for (const c of ds) { const b = nguoi.get(c.ma); if (b.tam !== c.tam) { if (c.tam === "xong" || c.tam === "can") b.lo.nhay.toc = 4; datMat(b, c.tam); } }
    thuc();
  }
  function datMat(b, tam, ngay) {
    b.tam = tam; const t = TAM[tam], v = { mo: t.mo, cuoi: t.cuoi, ma: t.ma, sang: t.sang, m0: t.mieng[0], m1: t.mieng[1], m2: t.mieng[2], y0: t.may[0], y1: t.may[1], y2: t.may[2] };
    for (const k in v) ngay ? b.mat[k].ve(v[k]) : (b.mat[k].dich = v[k]);
  }
  function tong(sang, mauNhan) {
    toi = !sang; const t = TONG[sang ? "light" : "dark"]; nhanCam.set(mauNhan);
    for (const k of ["nen", "tuong", "go", "ghe", "kim"]) vat[k].color.set(t[k]);
    vat.tham.color.set(t.nen).lerp(nhanCam, t.tham); troi.color.set(t.troi);
    nangLen.color.set(sang ? "#ffffff" : "#ffe6cc"); nangLen.groundColor.set(t.dat); nangLen.intensity = t.tren; nang.color.set(t.nang); nang.intensity = t.manh;
  }

  // ---------- máy quay: đi theo tay kéo ----------
  const goc = new LoXo(-0.2, 1, 0.5), cao = new LoXo(0.58, 1, 0.5), chuot = new Vector2(); let keo = null, tren = null;
  function doiCo() {
    const w = khung.clientWidth, h = khung.clientHeight;
    if (!w || !h) return;
    ve.setPixelRatio(Math.min(1.5, devicePixelRatio)); ve.setSize(w, h, false); may.aspect = w / h; may.updateProjectionMatrix(); thuc();
  }
  function datMay() {
    // lùi vừa đủ để cả phòng nằm trong khung, và ngắm vào giữa phần nhìn thấy
    const { w, d } = kichThuoc, tan = Math.tan(may.fov * Math.PI / 360), a = goc.gia + chuot.x * 0.05, c = cao.gia - chuot.y * 0.03, sa = Math.sin(a), ca = Math.cos(a), sc = Math.sin(c), cc = Math.cos(c);
    const goc8 = [-1, 1].flatMap((x) => [[x, -1, 0], [x, 1, 0], [x, -1, 3.2]]).map(([x, z, y]) => { const X = x * (w / 2 + 0.3), Z = z * (d / 2 + 0.3); return [X * ca - Z * sa, y * cc - (X * sa + Z * ca) * sc, y * sc + (X * sa + Z * ca) * cc]; }); // phải, lên, về phía máy
    let xa = 20, ox = 0, oy = 0;
    for (let i = 0; i < 7; i++) {
      const px = goc8.map(([x, , z]) => (x - ox) / (xa - z)), py = goc8.map(([, y, z]) => (y - oy) / (xa - z)), [x0, x1, y0, y1] = [Math.min(...px), Math.max(...px), Math.min(...py), Math.max(...py)];
      ox += (x0 + x1) / 2 * xa; oy += (y0 + y1) / 2 * xa; xa *= Math.max((x1 - x0) / 2 / (tan * may.aspect * 0.95), (y1 - y0) / 2 / (tan * 0.9));
    }
    may.position.set(sa * cc * xa + ca * ox - sa * sc * oy, sc * xa + cc * oy, ca * cc * xa - sa * ox - ca * sc * oy); may.rotation.set(-c, a, 0, "YXZ");
  }

  let soan = 0, khungVe = 0, hen = 0, // soan: khác 0 là đang đợi card hình
    truoc = 0, song = true, dem = [], lien = false, yeu = false;
  const diem = new Vector3();
  function thuc() { if (song && !soan && !khungVe && !document.hidden) { clearTimeout(hen); khungVe = requestAnimationFrame(buoc); } }
  function buoc(bay) {
    khungVe = 0;
    if (!song || soan) return;
    if (bay - truoc < 11) { khungVe = requestAnimationFrame(buoc); return; }
    const dt = Math.min(0.05, (bay - truoc) / 1000), cach = bay - truoc, dung = tinh() || yeu, t = bay / 1000; truoc = bay;
    let dong = !!keo, lamViec = false;
    for (const l of [goc, cao]) { dung ? l.ve(l.dich) : l.buoc(dt); dong ||= !l.yen(0.0008); }
    datMay();
    for (const b of nguoi.values()) {
      const { lo, tam } = b, lam = tam === "lam", nghi = tam === "nghi"; lamViec ||= lam || nghi; dong ||= !lo.nhay.yen(0.01);
      if (t > b.liec.luc) b.liec = { x: Math.random() - 0.5, y: Math.random() * 0.6 - 0.3, luc: t + 2.5 + Math.random() * 6 };
      lo.quay.dich = goc.gia * 0.55 + (dung ? 0 : tren === b.ma ? 0 : lam ? Math.sin(t * 1.1 + b.lech) * 0.08 : nghi ? Math.sin(t * 0.8 + b.lech) * 0.25 : b.liec.x * 0.6); lo.cui.dich = lam ? 0 : nghi ? -0.32 : -0.2;
      lo.nx.dich = lam && !dung ? Math.sin(t * 2.6 + b.lech) * 0.5 : nghi ? 0.3 : b.liec.x; lo.ny.dich = lam ? -0.45 : nghi ? 0.7 : b.liec.y; lo.sang.dich = lam ? 1 : nghi ? 0.55 : 0;
      if (tam === "can" && !dung && Math.abs(lo.nhay.toc) < 0.05 && t > (b.nhayLuc || 0)) { b.nhayLuc = t + 2.4; lo.nhay.toc = 3.4; }
      for (const l of [...Object.values(lo), ...Object.values(b.mat)]) dung ? l.ve(l.dich) : l.buoc(dt);
      let chop = 0; if (!dung && t > b.chop) { const c = (t - b.chop) / 0.15; chop = c < 1 ? Math.sin(Math.PI * c) : 0; if (c >= 1) b.chop = t + 2 + Math.random() * 4; }
      const s = dung ? 0 : Math.sin(t * 1.7 + b.lech) * 0.016, g = (k) => b.mat[k].gia, { than, u, mat } = b.trung;
      than.rotation.set(lo.cui.gia, lo.quay.gia, (tam === "loi" ? 0.14 : 0) + (nghi && !dung ? Math.sin(t * 1.3 + b.lech) * 0.06 : 0)); than.scale.set(1 - s * 0.6, 1 + s, 1 - s * 0.6); than.position.y = Math.max(0, lo.nhay.gia) * 0.5 + s;
      u.uNhin.value.set(lo.nx.gia, lo.ny.gia); u.uLuot.value = (t * 2.2 + b.lech) % 6.2832;
      mat({ mo: g("mo"), cuoi: g("cuoi"), mieng: [g("m0"), g("m1"), g("m2")], may: [g("y0"), g("y1"), g("y2")], ma: g("ma"), sang: g("sang") }, chop);
      b.tay.forEach((m, i) => m.position.set((i ? 1 : -1) * (lam ? 0.15 : 0.26), 0.86 + (lam && !dung ? Math.max(0, Math.sin(t * 11 + i * 2.4 + b.lech)) * 0.05 : 0), lam ? 0.72 : 0.6));
      b.cham.forEach((m, i) => { m.material.opacity = nghi ? 0.9 : 0; m.visible = nghi; m.position.y = 0.36 + b.to * 2 + 0.2 + (dung ? 0 : Math.max(0, Math.sin(t * 4 - i * 0.7)) * 0.1); });
      b.sang.material.opacity = lo.sang.gia * (toi ? 0.5 : 0.28); b.vong.material.color.copy(b.da.color).multiplyScalar(0.45 + lo.sang.gia * 0.75);
      const o = nhan(b.ma); // nhãn chữ là HTML, đặt trước mặt bàn như bảng tên để không che ai; Zero ngồi sát tường nên nhãn ở trên đầu
      if (o) { b.g.localToWorld(b.ma ? diem.set(0, 0.58, 1.3) : diem.set(0, 0.36 + b.to * 2 + 0.36, 0)).project(may); const x = (diem.x * 0.5 + 0.5) * khung.clientWidth, y = (-diem.y * 0.5 + 0.5) * khung.clientHeight; o.style.transform = `translate(-50%, ${b.ma ? 0 : -100}%) translate(${x.toFixed(1)}px, ${y.toFixed(1)}px)`; o.style.zIndex = Math.round(1000 - diem.z * 900); }
    }
    ve.render(canh, may); canvas.classList.add("hien");
    if (dung) return;
    if (lien && dong) { dem.push(cach); if (dem.length > 90) { dem.sort((a, b) => a - b); yeu = dem[45] > 48; dem = []; } }
    lien = dong;
    if (dong) khungVe = requestAnimationFrame(buoc); else hen = setTimeout(thuc, lamViec ? 22 : 90); // có người làm việc thì khoảng 36 hình một giây, cả phòng rảnh thì 10
  }

  // ---------- tay ----------
  const huy = new AbortController(), khi = (o, ten, f) => o.addEventListener(ten, f, { signal: huy.signal }), tia = new Raycaster();
  const trung = (e) => { const r = canvas.getBoundingClientRect(); tia.setFromCamera(new Vector2((e.clientX - r.left) / r.width * 2 - 1, -(e.clientY - r.top) / r.height * 2 + 1), may); return tia.intersectObjects([...nguoi.values()].map((b) => b.trung.than), false)[0]?.object.userData.ma ?? null; };
  khi(canvas, "pointerdown", (e) => { if (e.button) return; canvas.setPointerCapture(e.pointerId); keo = { x: e.clientX, y: e.clientY, g: goc.dich, c: cao.dich, roi: false }; });
  khi(canvas, "pointermove", (e) => {
    const r = canvas.getBoundingClientRect(); if (!tinh()) chuot.set((e.clientX - r.left) / r.width - 0.5, (e.clientY - r.top) / r.height - 0.5);
    if (keo) { const dx = e.clientX - keo.x, dy = e.clientY - keo.y; keo.roi ||= Math.hypot(dx, dy) > 6; if (keo.roi) { goc.dich = Math.max(-0.75, Math.min(0.75, keo.g - dx / 420)); cao.dich = Math.max(0.24, Math.min(0.95, keo.c + dy / 520)); } }
    else { tren = trung(e); canvas.style.cursor = tren === null ? "grab" : "pointer"; }
    thuc();
  });
  khi(canvas, "pointerup", (e) => { const bam = keo && !keo.roi; keo = null; const ma = bam ? trung(e) : null; if (ma !== null) mo(ma); thuc(); });
  khi(canvas, "pointercancel", () => { keo = null; });
  khi(document, "visibilitychange", () => { if (!document.hidden) { truoc = performance.now(); lien = false; thuc(); } });
  const co = new ResizeObserver(doiCo); co.observe(khung);

  return { dat, tong(sang, mau) { tong(sang, mau); dau = ""; }, thuc,
    huy() { song = false; cancelAnimationFrame(khungVe); clearTimeout(hen); huy.abort(); co.disconnect(); canh.traverse((o) => { o.geometry?.dispose(); o.material?.dispose?.(); }); ve.dispose(); ve.forceContextLoss(); } };
}
