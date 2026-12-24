// Linh vật ở mép màn: vẽ, nép vào mép, kéo thả, nhìn theo con trỏ, bấm ra menu nhanh.
// Đứng yên thì mỗi giây vẽ vài khung cho nhịp thở; có gì động mới vẽ theo màn hình. Tab ẩn thì ngừng hẳn, máy yếu hay giảm chuyển động thì chỉ vẽ khi đổi nét mặt.
import { h, bieu } from "../dom.js";
import { LoXo, da, day } from "./lo-xo.js";
import { TAM, trungPhang } from "./phang.js";

const itDong = matchMedia("(prefers-reduced-motion: reduce)"), nho = matchMedia("(max-width: 860px)");
const KHOA = "zero.linh_vat", THO = 220, VUA = 32, NHANH = 11; // số mili giây ít nhất giữa hai khung lúc chỉ thở, lúc mắt với đầu khẽ động, lúc đang động (màn 144 Hz cũng chỉ vẽ 72)
const kep = (x, a, b) => Math.min(b, Math.max(a, x)), ngau = (a, b) => a + Math.random() * (b - a);

// menu(): các mục của menu nhanh, [biểu tượng, chữ, việc]. loi(): câu nói tâm trạng hiện giờ
export async function taoThan({ menu, loi }) {
  const canvas = h("canvas", { class: "lv-hinh", "aria-hidden": "true" }), so = h("span", { class: "lv-so", hidden: true, "aria-hidden": "true" }), noi = h("span", { class: "lv-noi", "aria-hidden": "true" });
  const nutLv = h("button", { type: "button", class: "lv-nut", "aria-haspopup": "menu", "aria-expanded": "false" }), bang = h("div", { class: "lv-menu", role: "menu", "aria-label": "Menu nhanh", hidden: true });
  const el = h("div", { class: "lv", "data-ben": "phai" }, canvas, nutLv, so, noi);

  // ---------- 3D ----------
  let ba = null, yeu = false, mac = {};
  const nguon = canvas.getContext("webgl2", { alpha: true, antialias: true, powerPreference: "low-power", failIfMajorPerformanceCaveat: true }); // không có thì khỏi tải phần 3D, dùng bản vẽ phẳng
  if (nguon) {
    const [{ WebGLRenderer, Scene, PerspectiveCamera }, { taoTrung }] = await Promise.all([import("../../3d/three.js"), import("./trung.js")]);
    const ve = new WebGLRenderer({ canvas, context: nguon, alpha: true });
    const canh = new Scene(), may = new PerspectiveCamera(20, 1, 1, 30), trung = taoTrung();
    may.position.z = 8.6; canh.add(trung.than);
    ba = { ve: () => ve.render(canh, may), trung, co: (c) => { ve.setPixelRatio(Math.min(2, devicePixelRatio)); ve.setSize(c, c, false); } };
    canvas.addEventListener("webglcontextlost", (e) => { e.preventDefault(); ba = null; vePhang(); });
  }
  function vePhang() { el.querySelector(".lv-phang")?.remove(); canvas.hidden = !ba; if (!ba) el.prepend(h("div", { class: "lv-phang" }, trungPhang({ ...mac, tam, co: caoTrung() }))); }

  // ---------- chỗ đứng ----------
  const cho = JSON.parse(localStorage.getItem(KHOA) || "{}"); // {ben, cao: tỉ lệ từ trên xuống}
  let ben = cho.ben || "phai", cao = cho.cao ?? 1, ra = false, giuRa = 0, moMenu = false;
  const caoTrung = () => (nho.matches ? 66 : 78), nua = () => caoTrung() * 0.4;
  const mepTrai = () => (nho.matches ? 0 : document.querySelector(".than")?.getBoundingClientRect().left ?? 0);
  const tran = () => [caoTrung() * 0.5 + 64, innerHeight - (nho.matches ? 148 : 166)];
  const lo = { x: new LoXo(0, 1, 0.38), y: new LoXo(0, 1, 0.38), nghieng: new LoXo(0, 0.8, 0.4), quay: new LoXo(0, 1, 0.45), cui: new LoXo(0, 1, 0.45), bep: new LoXo(0, 0.38, 0.32), nhay: new LoXo(0, 0.5, 0.42), nx: new LoXo(0, 1, 0.22), ny: new LoXo(0, 1, 0.22) };
  const LO_MAT = Object.fromEntries(["mo", "cuoi", "ma", "sang", "m0", "m1", "m2", "y0", "y1", "y2"].map((k) => [k, new LoXo(0, 1, 0.24)]));
  const chiHe = () => (nho.matches ? 24 : 34); // phần lộ ra khi nép: đúng bằng lề trang nên không che chữ
  // để trang lùi các nút nằm sát mép đó vào
  const danhDau = () => { for (const b of ["phai", "trai"]) document.documentElement.classList.toggle("lv-" + b, ben === b && !el.hidden); };
  function datDich(ngay) {
    const [t, d] = tran(), trongMep = ra || moMenu ? -(nua() + 8) : nua() - chiHe();
    lo.x.dich = ben === "phai" ? innerWidth + trongMep : mepTrai() - trongMep; lo.y.dich = kep(t + cao * (d - t), t, d);
    if (ngay) { lo.x.ve(lo.x.dich); lo.y.ve(lo.y.dich); }
    el.dataset.ben = ben; el.classList.toggle("nep", !(ra || moMenu)); danhDau();
  }

  // ---------- tâm trạng ----------
  let tam = "ranh", thoang = "", henThoang, tu = performance.now();
  function datTam(moi) {
    if (moi === tam) return;
    tam = moi; tu = performance.now(); datMat(); if (!ba) vePhang(); thuc();
  }
  function datMat(ngay) {
    const t = TAM[thoang || tam], v = { mo: t.mo, cuoi: t.cuoi, ma: t.ma, sang: t.sang, m0: t.mieng[0], m1: t.mieng[1], m2: t.mieng[2], y0: t.may[0], y1: t.may[1], y2: t.may[2] };
    for (const k in v) ngay ? LO_MAT[k].ve(v[k]) : (LO_MAT[k].dich = v[k]);
  }
  // Nét mặt thoáng qua rồi về lại tâm trạng đang có
  function thoangQua(t, lau) {
    clearTimeout(henThoang); thoang = t; datMat(); thuc();
    if (!ba) { const g = tam; tam = t; vePhang(); tam = g; }
    henThoang = setTimeout(() => { thoang = ""; datMat(); if (!ba) vePhang(); thuc(); }, lau);
  }
  const nay = (luc) => { if (!itDong.matches) { lo.nhay.toc += luc; lo.bep.toc -= luc * 0.9; thuc(); } };
  function thoRa(lau) { ra = true; datDich(); clearTimeout(giuRa); giuRa = setTimeout(() => { if (!el.matches(":hover") && !nutLv.matches(":focus-visible")) { ra = false; datDich(); thuc(); } }, lau); thuc(); }

  // ---------- vòng vẽ ----------
  let truoc = 0, hen = 0, khung = 0, chuot = { x: 0, y: 0, luc: -1e9 }, chopLuc = performance.now() + 2500, liec = { x: 0, y: 0, luc: 0 }, dem = [], lien = false, keo = null, chay = true;
  function thuc() { if (chay && !document.hidden && !khung) { clearTimeout(hen); hen = 0; khung = requestAnimationFrame(buoc); } }
  function buoc(bay) {
    khung = 0;
    if (bay - truoc < NHANH) { khung = requestAnimationFrame(buoc); return; }
    const dt = kep((bay - truoc) / 1000, 0.001, 0.05), tinh = itDong.matches || yeu, cach = bay - truoc;
    truoc = bay;
    const t = bay / 1000, tt = thoang || tam, nhin = bay - chuot.luc < 2600 && !tinh;
    // nhìn: theo con trỏ, không thì theo việc đang làm, rảnh thì liếc quanh
    const huong = ben === "phai" ? -1 : 1;
    if (bay > liec.luc) liec = { x: ngau(-0.5, 0.5), y: ngau(-0.35, 0.35), luc: bay + ngau(3500, 10000) };
    let qx, cy, nx, ny;
    if (nhin) { const dx = (chuot.x - lo.x.gia) / 420, dy = (chuot.y - lo.y.gia) / 420, xa = Math.hypot(dx, dy) || 1, k = Math.tanh(xa) / xa; qx = dx * k * 0.62; cy = dy * k * 0.42; nx = dx * k; ny = -dy * k; }
    else if (tt === "nghi") { qx = huong * 0.3 + Math.sin(t * 0.9) * 0.16; cy = -0.16; nx = Math.sin(t * 0.9) * 0.5; ny = 0.75; }
    else if (tt === "lam") { qx = huong * 0.42; cy = 0.2; nx = Math.sin(t * 2.6) * 0.55; ny = -0.5; }
    else { qx = huong * 0.36 + (tinh ? 0 : liec.x * 0.25); cy = 0.02; nx = huong * 0.3 + (tinh ? 0 : liec.x); ny = tinh ? 0 : liec.y; }
    if (!(ra || moMenu || keo)) qx += huong * 0.42; // đang nép thì quay mặt vào trang
    lo.quay.dich = kep(qx, -0.95, 0.95); lo.cui.dich = cy; lo.nx.dich = kep(nx, -1, 1); lo.ny.dich = ny;
    lo.nghieng.dich = keo ? kep(-lo.x.toc / 2600, -0.5, 0.5) : (ra || moMenu ? 0.05 : 0.24) * -huong + (tt === "nghi" && !tinh ? Math.sin(t * 1.3) * 0.05 : 0) + (tt === "loi" ? 0.12 : 0);
    if (tt === "can" && !tinh && bay - tu < 9000 && Math.abs(lo.nhay.gia) < 0.01 && Math.abs(lo.nhay.toc) < 0.05 && bay - (buoc.nhay || 0) > 1900) { buoc.nhay = bay; nay(3.2); }
    const moi = [...Object.values(lo), ...Object.values(LO_MAT)];
    for (const l of moi) if (tinh) l.ve(l.dich); else if (!keo || (l !== lo.x && l !== lo.y)) l.buoc(dt);
    let chop = 0;
    if (!tinh && bay > chopLuc) { const c = (bay - chopLuc) / 150; chop = c < 1 ? Math.sin(Math.PI * c) : 0; if (c >= 1) chopLuc = bay + (Math.random() < 0.18 ? 180 : ngau(2200, 6200)); }
    // thở
    const ky = tam === "khuya" ? 5.2 : tt === "lam" ? 2.6 : 3.8, tho = tinh ? 0 : Math.sin(t * 2 * Math.PI / ky) * (tam === "khuya" ? 0.022 : 0.015);
    const dai = keo ? kep(Math.hypot(lo.x.toc, lo.y.toc) / 14000, 0, 0.1) : 0, s = lo.bep.gia * 0.12 + tho + dai;
    if (ba) {
      const { than, u, mat } = ba.trung, g = (k) => LO_MAT[k].gia;
      than.rotation.set(lo.cui.gia, lo.quay.gia, lo.nghieng.gia, "ZXY"); than.scale.set(1 - s * 0.62, 1 + s, 1 - s * 0.62); than.position.y = Math.max(0, lo.nhay.gia) * 0.34 + s;
      u.uNhin.value.set(lo.nx.gia, lo.ny.gia); u.uLuot.value = t * 2.2 % (2 * Math.PI);
      mat({ mo: g("mo"), cuoi: g("cuoi"), mieng: [g("m0"), g("m1"), g("m2")], may: [g("y0"), g("y1"), g("y2")], ma: g("ma"), sang: g("sang") * (tinh ? 0.6 : 1) }, chop);
      ba.ve();
    }
    datCho();
    if (tinh || !chay) return;
    // Đang nhảy, đang bị kéo hay con trỏ ở gần thì vẽ theo màn hình; mắt nhìn theo từ xa thì nửa nhịp; còn lại chỉ thở
    const gan = nhin && (ra || Math.hypot(chuot.x - lo.x.gia, chuot.y - lo.y.gia) < 340);
    const dong = keo || gan || bay - tu < 700 || !lo.x.yen(0.3) || !lo.y.yen(0.3) || !lo.nhay.yen(0.01) || !lo.bep.yen(0.01), khe = nhin || chop || TAM[tt].sang || !moi.every((l) => l.yen(0.03));
    if (lien && dong) { dem.push(cach); if (dem.length > 90) { dem.sort((a, b) => a - b); yeu = dem[45] > 48; dem = []; } } // máy vẽ không kịp thì thôi cử động
    lien = dong; // khung kế nối ngay sau khung này thì khoảng cách giữa hai khung mới nói lên máy nhanh hay chậm
    if (dong) khung = requestAnimationFrame(buoc);
    else hen = setTimeout(() => { hen = 0; if (!document.hidden && !khung) khung = requestAnimationFrame(buoc); }, Math.min(khe ? VUA : THO, Math.max(0, chopLuc - bay)));
  }
  let choCu = "";
  function datCho() {
    const c = caoTrung() * 1.5, x = lo.x.gia - c / 2, y = lo.y.gia - c / 2, trai = mepLeft;
    const cat = ben === "trai" && !keo ? Math.max(0, trai - x) : 0; // nép sau thanh bên: phần khuất bị mép che
    const moi = `translate3d(${x.toFixed(2)}px, ${y.toFixed(2)}px, 0)`;
    if (moi + cat === choCu) return;
    choCu = moi + cat; el.style.transform = moi;
    el.style.clipPath = cat ? `inset(-200px -400px -200px ${cat.toFixed(1)}px)` : "";
  }
  let mepLeft = 0;
  function xepLai(ngay = true) { mepLeft = mepTrai(); const c = caoTrung() * 1.5; el.style.setProperty("--lv", caoTrung() + "px"); ba?.co(c); datDich(ngay); if (!ba) vePhang(); datCho(); thuc(); }

  // ---------- kéo ----------
  nutLv.addEventListener("pointerdown", (e) => {
    if (e.button) return;
    nutLv.setPointerCapture(e.pointerId);
    lo.bep.dich = -0.9; thuc();
    keo = { x: e.clientX, y: e.clientY, lx: lo.x.gia - e.clientX, ly: lo.y.gia - e.clientY, vet: [[performance.now(), e.clientX, e.clientY]], roi: false };
  });
  nutLv.addEventListener("pointermove", (e) => {
    if (!keo) return;
    if (!keo.roi && Math.hypot(e.clientX - keo.x, e.clientY - keo.y) < 7) return;
    if (!keo.roi) { keo.roi = true; dongMenu(); lo.bep.dich = 0; el.classList.add("keo"); }
    const [t, d] = tran(), y = keo.ly + e.clientY, luc = performance.now();
    keo.vet = [...keo.vet.filter(([l]) => luc - l < 90), [luc, e.clientX, e.clientY]];
    const [l0, x0, y0] = keo.vet[0], giay = Math.max(8, luc - l0) / 1000;
    lo.x.ve(keo.lx + e.clientX); lo.y.ve(y < t ? t + day(y - t, 300) : y > d ? d + day(y - d, 300) : y);
    lo.x.toc = (e.clientX - x0) / giay; lo.y.toc = (e.clientY - y0) / giay;
    thuc();
  });
  const buong = () => {
    if (!keo) return;
    const { roi } = keo, luc = performance.now(), dung = luc - keo.vet.at(-1)[0] > 80;
    keo = null; lo.bep.dich = 0; el.classList.remove("keo");
    if (roi) {
      if (dung) lo.x.toc = lo.y.toc = 0;
      const [t, d] = tran();
      ben = lo.x.gia + da(lo.x.toc) < (mepTrai() + innerWidth) / 2 ? "trai" : "phai"; cao = kep((lo.y.gia + da(lo.y.toc) - t) / (d - t), 0, 1);
      localStorage.setItem(KHOA, JSON.stringify({ ben, cao })); mepLeft = mepTrai();
      for (const l of [lo.x, lo.y]) l.dap = 0.8;
      setTimeout(() => { lo.x.dap = lo.y.dap = 1; }, 900);
      thoRa(1100); nutLv.dataset.vuaKeo = "1"; setTimeout(() => delete nutLv.dataset.vuaKeo, 60);
    }
    thuc();
  };
  nutLv.addEventListener("pointerup", buong); nutLv.addEventListener("pointercancel", buong);
  nutLv.addEventListener("keydown", (e) => {
    const di = { ArrowUp: -0.12, ArrowDown: 0.12 }[e.key], sang = { ArrowLeft: "trai", ArrowRight: "phai" }[e.key];
    if ((!di && !sang) || moMenu) return;
    e.preventDefault(); if (di) cao = kep(cao + di, 0, 1); else ben = sang;
    localStorage.setItem(KHOA, JSON.stringify({ ben, cao })); datDich(); thuc();
  });

  // ---------- menu ----------
  function mo() {
    if (moMenu) return;
    moMenu = true; ra = true; datDich(); thuc(); nay(2.2);
    bang.replaceChildren(h("p", { class: "lv-loi" }, loi()), ...menu().map(([bt, chu, viec]) => h("button", { type: "button", role: "menuitem", tabindex: "-1", onclick: () => { dongMenu(); viec(); } }, bieu(bt, 17), chu)));
    bang.hidden = false; bang.dataset.ben = ben;
    const cao_ = bang.offsetHeight, x = lo.x.dich, y = kep(lo.y.dich - cao_ / 2, 60, innerHeight - cao_ - 12);
    bang.style.top = y + "px"; bang.style.setProperty("--goc", lo.y.dich - y + "px");
    bang.style.left = (ben === "phai" ? x - nua() - 12 - bang.offsetWidth : x + nua() + 12) + "px";
    requestAnimationFrame(() => bang.classList.add("mo"));
    nutLv.setAttribute("aria-expanded", "true"); bang.querySelector("button")?.focus({ preventScroll: true });
  }
  function dongMenu(veNut) {
    if (!moMenu) return;
    moMenu = false; bang.classList.remove("mo"); nutLv.setAttribute("aria-expanded", "false");
    setTimeout(() => { if (!moMenu) bang.hidden = true; }, 160);
    if (veNut) nutLv.focus({ preventScroll: true });
    thoRa(700);
  }
  nutLv.addEventListener("click", () => { if (!nutLv.dataset.vuaKeo) moMenu ? dongMenu() : mo(); });
  bang.addEventListener("keydown", (e) => {
    const ds = [...bang.querySelectorAll("button")], i = ds.indexOf(document.activeElement), di = { ArrowDown: i + 1, ArrowUp: i - 1, Home: 0, End: -1 }[e.key];
    if (di !== undefined) { e.preventDefault(); ds.at(di % ds.length).focus(); }
    else if (e.key === "Escape" || e.key === "Tab") { e.preventDefault(); e.stopPropagation(); dongMenu(true); }
  });

  // ---------- nghe trang ----------
  const huy = new AbortController(), khi = (o, ten, f, them) => o.addEventListener(ten, f, { signal: huy.signal, ...them });
  khi(document, "pointermove", (e) => { if (e.pointerType === "touch") return; chuot = { x: e.clientX, y: e.clientY, luc: performance.now() }; if (!itDong.matches && !yeu) thuc(); }, { passive: true });
  khi(document, "pointerdown", (e) => { if (moMenu && !bang.contains(e.target) && !el.contains(e.target)) dongMenu(); });
  khi(document, "visibilitychange", () => { if (document.hidden) { cancelAnimationFrame(khung); clearTimeout(hen); khung = hen = 0; } else { truoc = performance.now(); lien = false; chopLuc = truoc + 800; thuc(); } });
  khi(window, "resize", () => { dongMenu(); xepLai(); });
  khi(window, "hashchange", () => dongMenu());
  khi(itDong, "change", () => thuc());
  el.addEventListener("pointerenter", (e) => { if (e.pointerType !== "touch" && !keo) { ra = true; datDich(); thuc(); } });
  el.addEventListener("pointerleave", () => { if (!keo) thoRa(500); });
  nutLv.addEventListener("focus", () => { if (nutLv.matches(":focus-visible")) { ra = true; datDich(); thuc(); } });
  nutLv.addEventListener("blur", () => { if (!moMenu) thoRa(300); });
  // Thanh bên thu mở thì chỗ nép bên trái đi theo
  const doi = new ResizeObserver(() => { if (Math.abs(mepTrai() - mepLeft) > 1) { mepLeft = mepTrai(); datDich(); thuc(); } });

  document.body.append(el, bang);
  doi.observe(document.querySelector(".than") || document.body);
  datMat(true); xepLai();
  { const ngoai = ben === "phai" ? 60 : -60; if (!itDong.matches) lo.x.gia += ngoai; }

  return {
    el, datTam, thoangQua, nay, thoRa,
    macAo(m) { mac = m; ba?.trung.mac({ ...m, ve: thuc }); if (!ba) vePhang(); thuc(); },
    datSo(n) { so.hidden = !n; so.textContent = n > 9 ? "9+" : n; },
    datLoi(ten, chu) { noi.textContent = chu; nutLv.setAttribute("aria-label", `${ten}: ${chu}. Mở menu nhanh`); },
    theoThan: () => { doi.disconnect(); doi.observe(document.querySelector(".than") || document.body); xepLai(false); },
    // Nghỉ: cất khỏi màn và ngừng vẽ, còn nguyên để hiện lại ngay
    nghi(co) { chay = !co; el.hidden = co; danhDau(); if (co) { dongMenu(); cancelAnimationFrame(khung); clearTimeout(hen); khung = hen = 0; } else { truoc = performance.now(); lien = false; xepLai(); } },
    get do() { return { yeu, ba: !!ba, khung: !!khung }; },
  };
}
