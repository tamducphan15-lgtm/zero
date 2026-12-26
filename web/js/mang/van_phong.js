// Trang Văn phòng: Zero và các chuyên gia đang làm gì, bằng phòng 3D hoặc danh sách. Điện thoại, máy yếu và ai thích thì dùng danh sách.
import { h, NET, nut, nutHinh, khoiLoi } from "../dom.js";
import { lay, phien } from "../goi.js";
import { trungPhang } from "../linh-vat/phang.js";
import { mauTrung, nhanNguoi } from "../linh-vat/mat.js";
import { ngayGio } from "../ngay-gio.js";

NET.van_phong = "M3 21h18M5 21V8l7-5 7 5v13M9 21v-6h6v6M9 11h.01M15 11h.01";
export const PHONG = (ma) => (ma ? "#/tro-chuyen/cg." + ma : "#/tro-chuyen"); // phòng chat riêng của một chuyên gia, trống là Zero

const gd = window.giaoDien, KHOA = "zero.van_phong", nho = matchMedia("(max-width: 860px)"), itDong = matchMedia("(prefers-reduced-motion: reduce)");
const so = (ma) => [...ma].reduce((t, k) => (t * 31 + k.charCodeAt(0)) >>> 0, 7);
const sang = () => document.documentElement.dataset.theme === "light", nhanMau = () => mauTrung("");

const tam = (c, vua) => c.dang[0]?.trang_thai || (vua.has(c.ma) ? vua.get(c.ma) : new Date().getHours() >= 23 || new Date().getHours() < 5 ? "khuya" : "ranh");
const dangLam = (c) => c.dang[0] && (c.dang[0].buoc || c.dang[0].viec);
function dongPhu(c) {
  if (c.dang[0]) return dangLam(c) + (c.dang.length > 1 ? `, và ${c.dang.length - 1} việc nữa` : "");
  if (c.toi) return `Sắp tới: ${c.toi.ten}, ${ngayGio(c.toi.luc)}`;
  return c.gan ? `Vừa làm: ${c.gan.ten || "một phần việc"}, ${ngayGio(c.gan.luc)}` : c.mo_ta || "Đang rảnh";
}

async function ve(goc) {
  let ds = [], phong = null, hen = 0, kieu = nho.matches ? "phang" : localStorage.getItem(KHOA) || "3d", song = true, khong3d = false;
  const vua = new Map(), cu = new Map(), nhan = new Map(), khung = h("div", { class: "vp" }), noi = h("div", { class: "vp-dong", role: "status" });
  const canvas = () => khung.querySelector("canvas");
  const doiKieu = nut("", () => { kieu = kieu === "3d" ? "phang" : "3d"; localStorage.setItem(KHOA, kieu); dung(); }, { kieu: "vp-kieu" });
  goc.append(khung);

  const mauCua = (c) => mauTrung(c.ma);
  const anhCua = (c) => (c.anh ? `/api/chuyen-gia/${c.ma}/anh?bo_nao=${encodeURIComponent(phien.boNao)}&v=${c.anh}` : "");

  function dung() {
    phong?.huy(); phong = null; nhan.clear();
    doiKieu.textContent = kieu === "3d" ? "Xem dạng danh sách" : "Xem phòng 3D";
    khung.className = "vp " + (kieu === "3d" ? "ba-chieu" : "phang");
    kieu === "3d" ? dung3d() : dungPhang();
  }
  async function dung3d() {
    const cv = h("canvas", { "aria-hidden": "true" }), lop = h("div", { class: "vp-nhan" });
    khung.replaceChildren(cv, lop, noi, h("div", { class: "vp-goc" }, nho.matches ? null : doiKieu), oChon);
    let mo;
    try { mo = await import("../linh-vat/phong.js"); } catch { mo = null; }
    const nghi = () => new Promise((r) => requestAnimationFrame(() => setTimeout(r))), con = () => song && canvas() === cv; // tải phần 3D, lập máy vẽ, dựng đồ đạc: mỗi việc một khung hình, màn không đứng
    await nghi(); if (!con()) return;
    phong = mo?.taoPhong(khung, cv, { nhan: (ma) => nhan.get(ma)?.el, mo: chon, tinh: () => itDong.matches });
    if (!phong) { khong3d = true; kieu = "phang"; dung(); return; }
    phong.tong(sang(), nhanMau()); await nghi(); if (con()) veLai();
  }
  function dungPhang() { khung.replaceChildren(h("div", { class: "vp-dau" }, noi, khong3d ? h("p", { class: "nho" }, "Máy này không vẽ được phòng 3D.") : nho.matches ? null : doiKieu), h("ul", { class: "vp-ds" })); veLai(); }

  // Bấm một người trong phòng 3D: hiện người đó đang làm gì, như một dòng của danh sách.
  let dangChon = null;
  const oChon = h("section", { class: "vp-chon", hidden: true, "aria-live": "polite" });
  function chon(ma) { dangChon = ma; veChon(); }
  function veChon() {
    const c = ds.find((x) => x.ma === dangChon), d = c?.dang[0];
    oChon.hidden = !c;
    if (c) oChon.replaceChildren(h("div", { class: "hang" }, h("strong", {}, c.ten), nutHinh("dong", "Đóng", () => chon(null), { class: "day" })), h("p", { class: "vp-viec" }, dongPhu(c)), h("div", { class: "hang" }, d?.hoi_thoai && h("a", { class: "nut nut-xac-nhan", href: `#/tro-chuyen/${d.hoi_thoai}/${d.tin}` }, "Xem việc đang làm"), h("a", { class: "nut", href: PHONG(c.ma) }, "Trò chuyện")));
  }
  function veLai() {
    if (!ds.length) return;
    const lam = ds.filter((c) => c.dang.length).length;
    const chu = ds.length === 1 ? "Mới có Zero. Thêm người ở thẻ Mọi chuyên gia." : lam ? `${lam} người đang làm việc` : "Mọi người đang rảnh";
    if (noi.textContent !== chu) noi.textContent = chu;
    if (kieu !== "3d") {
      khung.querySelector(".vp-ds").replaceChildren(...ds.map((c, i) => h("li", { class: c.dang.length ? "dang" : "" }, h("a", { href: PHONG(c.ma) },
        trungPhang({ long: mauCua(c, i), tam: tam(c, vua), co: 58, anh: anhCua(c), dang: i ? "trung" : gd.dat.lv_dang, da: i ? "long_do" : gd.dat.lv_da }), h("span", {}, h("strong", {}, c.ten), h("span", { class: "vp-viec" }, dongPhu(c)))),
        c.dang[0]?.hoi_thoai && h("a", { class: "nut-chu", href: `#/tro-chuyen/${c.dang[0].hoi_thoai}/${c.dang[0].tin}`, "aria-label": "Xem việc " + c.ten + " đang làm" }, "Xem"))));
      return;
    }
    if (!phong) return;
    if (dangChon !== null) veChon();
    const lop = khung.querySelector(".vp-nhan"), con = new Set(ds.map((c) => c.ma));
    for (const [ma, n] of nhan) if (!con.has(ma)) { n.el.remove(); nhan.delete(ma); }
    for (const c of ds) {
      let n = nhan.get(c.ma);
      if (!n) { const ten = h("a", { class: "vp-ten", href: PHONG(c.ma) }), viec = h("a", { class: "vp-viec" }); n = { ten, viec, el: h("div", { class: "vp-the" }, ten, viec) }; nhan.set(c.ma, n); lop.append(n.el); }
      const d = c.dang[0], phu = dongPhu(c);
      n.ten.textContent = c.ten; n.el.dataset.tt = d?.trang_thai || "ranh"; n.viec.textContent = phu; n.viec.title = d?.viec || phu;
      d?.hoi_thoai ? (n.viec.href = `#/tro-chuyen/${d.hoi_thoai}/${d.tin}`) : n.viec.removeAttribute("href");
    }
    phong.dat(ds.map((c, i) => ({ ma: c.ma, long: mauCua(c, i), anh: i ? anhCua(c) : gd.dat.anh?.linh_vat ? "/api/giao-dien/anh/linh_vat?" + gd.dat.anh.linh_vat : "", phuKien: so(c.ma), dang: i ? "trung" : gd.dat.lv_dang, da: i ? "long_do" : gd.dat.lv_da, tam: tam(c, vua) })));
  }

  async function nap() {
    clearTimeout(hen);
    if (!khung.isConnected) return thoi();
    try {
      const r = await lay("/van-phong");
      if (!song) return;
      ds = r; nhanNguoi(r);
      for (const c of ds) { // vừa làm xong thì vui một lúc
        const nay = c.dang[0]?.tin || "";
        if (cu.get(c.ma) && !nay) { vua.set(c.ma, c.gan?.trang_thai === "loi" ? "loi" : "xong"); setTimeout(() => { vua.delete(c.ma); veLai(); }, 5000); }
        cu.set(c.ma, nay);
      }
      veLai();
    } catch (e) { if (e.ma === 401) return thoi(); if (!ds.length) { khung.replaceChildren(khoiLoi(e, () => { dung(); nap(); })); return; } }
    if (song && !document.hidden) hen = setTimeout(nap, ds.some((c) => c.dang.length) ? 1500 : 4000);
  }
  const huy = new AbortController();
  function thoi() { song = false; clearTimeout(hen); huy.abort(); phong?.huy(); phong = null; }
  document.addEventListener("visibilitychange", () => { if (!document.hidden) nap(); }, { signal: huy.signal });
  addEventListener("hashchange", () => { if (!khung.isConnected || !location.hash.startsWith("#/van-phong")) thoi(); }, { signal: huy.signal });
  addEventListener("tong", () => { phong?.tong(sang(), nhanMau()); veLai(); }, { signal: huy.signal });
  nho.addEventListener("change", () => { kieu = nho.matches ? "phang" : localStorage.getItem(KHOA) || "3d"; dung(); }, { signal: huy.signal });
  dung(); await nap();
}

export const trang = [{ ma: "van-phong", ten: "Văn phòng", bt: "van_phong", trong: "chuyen-gia", thu: 7, rong: true, tu: "3d ai đang làm gì", ta: "Nhìn một cái biết Zero và từng chuyên gia đang làm gì.", ve }];
