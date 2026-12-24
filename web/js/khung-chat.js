// Khung trò chuyện: mở một cuộc, gửi, theo luồng, nối lại, giữ chỗ đang đọc.
import { h, bieu, nut, khoiLoi, baoLoi, datTieuDe } from "./dom.js";
import { goi, lay, phien, LoiGoi } from "./goi.js";
import { theoLuong, anhCg } from "./luong.js";
import { veTinNguoi, taoTinZero } from "./tin.js";
import { taoSoan } from "./soan.js";
import { goiYDau } from "./goi-y.js";
import { gop } from "./mang.js";

// ds: {lamMoi(), datTen(ma, ten), dangChay(ma, bool), cua(chuyen gia)}; diToi(ma): đổi địa chỉ khi vừa tạo cuộc mới
export function taoKhungChat(ds, diToi) {
  let ma = null, dangXem = null, bam = true, cuoi = 0, luot = null, dsCho = [], dau = null, tuMinh = false, voi = null, phong = null; // phong: phòng Team đang mở, vài người có thể trả lời cùng lúc; voi: chuyên gia của cuộc này, trống là Zero; dau: dấu của cuộc lúc vừa đọc; tuMinh: chính trang này vừa làm nó đổi; luot: đang chạy; dsCho: đã gửi, đợi tới lượt
  const cung = new Set(); // các câu đang chạy ở đây, ngoài phòng Team thì chỉ một
  const trong = h("div", { class: "cot" }), bao_ = h("div", { class: "cot" });
  const cuon = h("div", { class: "cuon", tabindex: "-1" }, trong), noi = h("p", { class: "an-mat", role: "status", "aria-live": "polite" });
  const nutXuong = nut("Xuống cuối", () => { bam = true; veCuoi(); }, { bt: "xuong", kieu: "nut-xuong", hidden: true });
  const phu = h("div", { class: "phu-tha", hidden: true }, bieu("ghim", 28), "Thả tệp vào đây để gửi cho Zero");
  const soan = taoSoan({ gui, dung: () => cung.forEach((v) => goi("POST", `/tin/${v.tin.ma}/dung`).catch((e) => { baoLoi(e); soan.chay(true); })) });
  const oVoi = h("div", { class: "dau-cuoc", hidden: true });
  const el = h("section", { class: "chat", "aria-label": "Trò chuyện" }, oVoi, cuon, h("div", { class: "neo-xuong" }, nutXuong), bao_, soan.el, phu, noi);

  const vo = h("div", { class: "chat-vo" }, el, h("aside", { class: "ngan-xem", "aria-label": "Tệp đang xem", hidden: true })); // mảng tệp vẽ vào ngăn bên cạnh

  // ---------- cuộn: đang ở đáy thì theo chữ mới, đã cuộn lên thì đứng yên ----------
  const conLai = () => cuon.scrollHeight - cuon.scrollTop - cuon.clientHeight;
  const veCuoi = () => { cuon.scrollTop = cuon.scrollHeight; cuoi = cuon.scrollTop; nutXuong.hidden = true; };
  const theo = () => { if (bam) veCuoi(); else nutXuong.hidden = conLai() < 80; };
  cuon.addEventListener("scroll", () => {
    if (conLai() < 2) bam = true;
    else if (cuon.scrollTop < cuoi - 2) bam = false;
    else if (conLai() < 24) bam = true;
    cuoi = cuon.scrollTop;
    nutXuong.hidden = bam || conLai() < 80;
  }, { passive: true });
  cuon.addEventListener("click", (e) => { if (e.target.closest("summary")) bam = false; }, true); // mở xem một bước: đừng kéo nó đi
  new ResizeObserver(theo).observe(trong);
  new ResizeObserver(theo).observe(cuon);

  // ---------- kéo thả tệp ----------
  let sauKeo = 0;
  const coTep = (e) => e.dataTransfer?.types.includes("Files");
  el.addEventListener("dragenter", (e) => { if (coTep(e)) { e.preventDefault(); sauKeo++; phu.hidden = false; } });
  el.addEventListener("dragover", (e) => { if (coTep(e)) e.preventDefault(); });
  el.addEventListener("dragleave", (e) => { if (coTep(e) && --sauKeo <= 0) { sauKeo = 0; phu.hidden = true; } });
  el.addEventListener("drop", (e) => { if (coTep(e)) { e.preventDefault(); sauKeo = 0; phu.hidden = true; soan.nhanTep(e.dataTransfer.files); } });

  // ---------- vẽ ----------
  const viec = {
    doi: theo, voi: () => voi?.ma, phong: () => phong?.chuyen_gia,
    gui: (chu) => gui(chu, []),
    async traLoiThe(t, dong_y) {
      const luc = ma;
      let r;
      tuMinh = true;
      try { r = await goi("POST", "/the/" + t.ma, { dong_y }); } catch (e) { if (e.ma === 409 && ma === luc) { bam = true; mo(luc, { giu: true }); } throw e; }
      return r.tin_zero && ma === luc ? () => { bam = true; theoDoi(themZero(r.tin_zero, [])); } : null;
    },
    async thuLai(tin) {
      const luc = ma;
      try { await goi("POST", `/tin/${tin.ma}/thu-lai`); } catch (e) { return baoLoi(e); }
      if (ma === luc) mo(luc);
    },
    async boCho(tin) {
      try { await goi("POST", `/tin/${tin.ma}/dung`); } catch (e) { return baoLoi(e); }
      const v = dsCho.find((x) => x.tin.ma === tin.ma);
      if (v) { dsCho = dsCho.filter((x) => x !== v); v.xepHang(false); v.xong({ ...tin, trang_thai: "dung" }); }
    },
    async sua(tin, dung_la) {
      const luc = ma, r = await goi("POST", `/tin/${tin.ma}/sua`, { dung_la });
      if (ma !== luc) return;
      bam = true; theoDoi(themZero(r.tin_zero, []));
    },
  };
  function themNguoi(tin) { const e = veTinNguoi(tin); e.dataset.ma = tin.ma; trong.append(e); return e; }
  function themZero(tin, the) { const v = taoTinZero(tin, the.filter((t) => t.tin === tin.ma), viec); v.el.dataset.ma = tin.ma; trong.append(v.el); return v; }

  function thoat() { dangXem?.abort(); dangXem = luot = null; dsCho = []; cung.clear(); soan.chay(false); bao_.replaceChildren(); datTieuDe({ can: false }); }

  function datPhong(p) {
    voi = null; phong = p; ds.cua({ ma: "team", ten: "Các phòng Team", phong: true }); soan.datTen("phòng " + p.ten); soan.goiDuoc = p.chuyen_gia;
    oVoi.hidden = false;
    oVoi.replaceChildren(h("div", {}, h("strong", {}, p.ten), h("p", { class: "nho" }, p.chuyen_gia.map((c) => c.ten).join(", ") + (p.nguoi.length > 1 ? " cùng " + p.nguoi.map((n) => n.ten).join(", ") : ""))), h("a", { class: "nut", href: "#/team/" + p.ma }, "Việc của phòng"));
  }

  function datVoi(c) {
    voi = c; phong = null; soan.goiDuoc = null; ds.cua(c); soan.datTen(c?.ten || "Zero");
    oVoi.hidden = !c;
    oVoi.replaceChildren(...(c ? [anhCg(c), h("div", {}, h("strong", {}, c.ten), c.mo_ta && h("p", { class: "nho" }, c.mo_ta)), h("a", { class: "nut", href: "#/chuyen-gia/" + c.ma }, "Hồ sơ")] : []));
  }

  // m: mã cuộc, trống là cuộc mới với Zero, "cg.<mã>" là cuộc mới với chuyên gia đó. tin: mở đúng câu đó. giu: đọc lại cuộc đang mở, đứng yên chỗ đang xem.
  async function mo(m, { tin, giu } = {}) {
    const choCu = giu && !bam ? cuon.scrollTop : null;
    thoat();
    const moiVoi = m?.startsWith("cg.") ? m.slice(3) : null;
    ma = moiVoi ? null : m; bam = choCu === null; dau = null; tuMinh = false;
    const nhap = `${phien.boNao}.${m || "moi"}`;
    if (!giu) { trong.replaceChildren(); nutXuong.hidden = true; soan.moNhap(nhap); }
    if (moiVoi) {
      try { const c = await lay("/chuyen-gia/" + encodeURIComponent(moiVoi)); if (ma === null && !trong.children.length) { datVoi(c); trong.append(h("div", { class: "mo-dau" }, h("h1", {}, `Nhắn cho ${c.ten}`), h("p", {}, "Cuộc này chỉ có anh chị và " + c.ten + ". Dặn điều gì ở đây thì chỉ " + c.ten + " nhớ."))); } } catch (e) { trong.replaceChildren(khoiLoi(e)); }
      return;
    }
    if (!m) { datVoi(null); goiYDau(phien, (chu) => soan.dien(chu)).then((e) => { if (ma === null && !trong.children.length) trong.append(e); }); return; }
    const cho = setTimeout(() => { if (ma === m) trong.append(h("p", { class: "nho giua" }, "Đang mở")); }, 250);
    try {
      const ht = await lay("/hoi-thoai/" + encodeURIComponent(m)), p = ht.loai === "team" && await lay("/team/" + encodeURIComponent(m));
      if (ma !== m) return;
      trong.replaceChildren();
      if (p) datPhong(p); else datVoi(ht.chuyen_gia); ds.datTen(m, ht.ten); dau = ht.dau;
      const chay = [];
      const cauCuoi = new Map(ht.tin.map((t) => [t.tra_loi_cho, t.ma])); // câu đã được trả lời lại thì tin lỗi cũ thôi mời thử lại
      for (const t of ht.tin) { t.da_lai = cauCuoi.get(t.tra_loi_cho) !== t.ma; if (t.vai === "nguoi") themNguoi(t); else { const v = themZero(t, ht.the); if (t.trang_thai === "dang") chay.push(v); } }
      if (!ht.tin.length) trong.append(h("p", { class: "nho giua" }, p ? "Gõ @ để gọi đúng người. Không gọi ai thì một người trả lời thay cả phòng." : "Cuộc này chưa có tin nào."));
      const dich = tin && [...trong.children].find((e) => e.dataset.ma === tin);
      if (dich) { bam = false; dich.scrollIntoView({ block: "start" }); dich.classList.add("chi-vao"); cuoi = cuon.scrollTop; } else if (choCu !== null) cuon.scrollTop = cuoi = choCu; else veCuoi();
      chay.forEach((v) => { v.batKip(); theoDoi(v); });
    } catch (e) { if (ma === m) trong.replaceChildren(khoiLoi(e, () => mo(m))); } finally { clearTimeout(cho); }
  }

  async function gui(chu, tep, them) { // them: trường gửi kèm, như {thoai: true} lúc gọi thoại
    bao_.replaceChildren(); bam = true;
    const luc = ma;
    if (!luc) trong.replaceChildren();
    trong.querySelector(":scope > .nho.giua")?.remove();
    const tam = themNguoi({ chu, tep, luc: Date.now() });
    tam.classList.add("dang-gui");
    veCuoi();
    try {
      const trang = Object.assign({}, ...await Promise.all(gop.kemGui.map((f) => f())));
      if (!luc) {
        const moi = String((await goi("POST", voi ? `/chuyen-gia/${voi.ma}/cuoc` : "/hoi-thoai")).ma);
        if (ma !== null) return;
        ma = moi; soan.doiKhoa(`${phien.boNao}.${ma}`); diToi(ma);
      }
      const guiCho = ma, r = await goi("POST", `/hoi-thoai/${encodeURIComponent(ma)}/tin`, { chu, tep, trang, ...them });
      ds.lamMoi();
      if (ma !== guiCho) return r;
      tam.replaceWith(themNguoi(r.tin_nguoi));
      for (const t of [r.tin_zero, ...(r.tin_khac || [])]) theoDoi(themZero(t, []));
      return r;
    } catch (e) {
      tam.remove();
      if (e instanceof LoiGoi) bao_.replaceChildren(khoiLoi(e));
      throw e;
    }
  }

  async function theoDoi(v) {
    if (luot && !phong) { v.xepHang(true); dsCho.push(v); return; }
    const huy = (cung.size && dangXem) || (dangXem = new AbortController()), cuoc = ma, ten = v.tin.ai?.ten || "Zero";
    tuMinh = true;
    luot = v; cung.add(v); soan.chay(true); ds.dangChay(cuoc, true); noi.textContent = ten + " đang trả lời";
    const tin = await theoLuong(cuoc, v, huy.signal, (sk) => {
      if (sk.kieu === "the" && sk.the.trang_thai === "cho") { noi.textContent = "Zero hỏi: " + sk.the.nhan; if (document.hidden) datTieuDe({ can: true }); }
      else if (sk.kieu === "kiem") noi.textContent = "Zero đang kiểm lại câu trả lời";
      else if (sk.kieu === "ten") ds.datTen(cuoc, sk.ten);
    });
    if (!tin) return;
    cung.delete(v); luot = [...cung].at(-1) || null; ds.lamMoi();
    if (luot) return;
    const sau = dsCho.shift();
    if (sau) { sau.xepHang(false); theoDoi(sau); return; }
    soan.chay(false); ds.dangChay(cuoc, false);
    noi.textContent = tin.trang_thai === "xong" ? ten + " đã trả lời xong" : tin.trang_thai === "dung" ? "Đã dừng" : "Zero gặp lỗi";
    datTieuDe({ can: false });
  }
  document.addEventListener("visibilitychange", () => { if (!document.hidden) datTieuDe({ can: false }); });

  // Việc theo lịch hay máy khác vừa thêm tin, bấm thẻ ở cuộc đang mở: đọc lại. Đang làm dở ở đây thì để yên.
  function xemDau(m, moi) {
    if (m !== ma || luot || !moi || trong.querySelector(".dang-gui, .o-sua")) return;
    if (tuMinh || dau === null) { dau = moi; tuMinh = false; } else if (moi !== dau) mo(m, { giu: true });
  }

  return { el: vo, soan, mo, thoat, xemDau, get ma() { return ma; } };
}
