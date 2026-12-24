// Khung trò chuyện: mở một cuộc, gửi, theo luồng, nối lại, giữ chỗ đang đọc.
import { h, bieu, nut, khoiLoi, baoLoi, datTieuDe } from "./dom.js";
import { goi, lay, dongSuKien, phien, LoiGoi } from "./goi.js";
import { veTinNguoi, taoTinZero } from "./tin.js";
import { taoSoan } from "./soan.js";
import { goiYDau } from "./goi-y.js";
import { gop } from "./mang.js";

const ngu = (ms) => new Promise((r) => setTimeout(r, ms));

// ds: {lamMoi(), datTen(ma, ten), dangChay(ma, bool)}; diToi(ma): đổi địa chỉ khi vừa tạo cuộc mới
export function taoKhungChat(ds, diToi) {
  let ma = null, dangXem = null, bam = true, cuoi = 0, luot = null, dsCho = [], dau = null, tuMinh = false; // dau: dấu của cuộc lúc vừa đọc; tuMinh: chính trang này vừa làm nó đổi; luot: đang chạy; dsCho: đã gửi, đợi tới lượt
  const trong = h("div", { class: "cot" }), bao_ = h("div", { class: "cot" });
  const cuon = h("div", { class: "cuon", tabindex: "-1" }, trong), noi = h("p", { class: "an-mat", role: "status", "aria-live": "polite" });
  const nutXuong = nut("Xuống cuối", () => { bam = true; veCuoi(); }, { bt: "xuong", kieu: "nut-xuong", hidden: true });
  const phu = h("div", { class: "phu-tha", hidden: true }, bieu("ghim", 28), "Thả tệp vào đây để gửi cho Zero");
  const soan = taoSoan({ gui, dung: () => luot && goi("POST", `/tin/${luot.tin.ma}/dung`).catch((e) => { baoLoi(e); soan.chay(true); }) });
  const el = h("section", { class: "chat", "aria-label": "Trò chuyện" }, cuon, h("div", { class: "neo-xuong" }, nutXuong), bao_, soan.el, phu, noi);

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
    doi: theo,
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

  function thoat() { dangXem?.abort(); dangXem = luot = null; dsCho = []; soan.chay(false); bao_.replaceChildren(); datTieuDe({ can: false }); }

  // tin: mở đúng câu đó. giu: đọc lại cuộc đang mở, đứng yên chỗ đang xem.
  async function mo(m, { tin, giu } = {}) {
    const choCu = giu && !bam ? cuon.scrollTop : null;
    thoat();
    ma = m; bam = choCu === null; dau = null; tuMinh = false;
    const nhap = `${phien.boNao}.${m || "moi"}`;
    if (!giu) { trong.replaceChildren(); nutXuong.hidden = true; soan.moNhap(nhap); }
    if (!m) { goiYDau(phien, (chu) => soan.dien(chu)).then((e) => { if (ma === null && !trong.children.length) trong.append(e); }); return; }
    const cho = setTimeout(() => { if (ma === m) trong.append(h("p", { class: "nho giua" }, "Đang mở")); }, 250);
    try {
      const ht = await lay("/hoi-thoai/" + encodeURIComponent(m));
      if (ma !== m) return;
      trong.replaceChildren();
      ds.datTen(m, ht.ten); dau = ht.dau;
      const chay = [];
      const cauCuoi = new Map(ht.tin.map((t) => [t.tra_loi_cho, t.ma])); // câu đã được trả lời lại thì tin lỗi cũ thôi mời thử lại
      for (const t of ht.tin) { t.da_lai = cauCuoi.get(t.tra_loi_cho) !== t.ma; if (t.vai === "nguoi") themNguoi(t); else { const v = themZero(t, ht.the); if (t.trang_thai === "dang") chay.push(v); } }
      if (!ht.tin.length) trong.append(h("p", { class: "nho giua" }, "Cuộc này chưa có tin nào."));
      const dich = tin && [...trong.children].find((e) => e.dataset.ma === tin);
      if (dich) { bam = false; dich.scrollIntoView({ block: "start" }); dich.classList.add("chi-vao"); cuoi = cuon.scrollTop; } else if (choCu !== null) cuon.scrollTop = cuoi = choCu; else veCuoi();
      chay.forEach((v) => { v.batKip(); theoDoi(v); });
    } catch (e) { if (ma === m) trong.replaceChildren(khoiLoi(e, () => mo(m))); } finally { clearTimeout(cho); }
  }

  async function gui(chu, tep, them) { // them: trường gửi kèm, như {thoai: true} lúc gọi thoại
    bao_.replaceChildren(); bam = true;
    const luc = ma;
    if (!luc) trong.replaceChildren();
    const tam = themNguoi({ chu, tep, luc: Date.now() });
    tam.classList.add("dang-gui");
    veCuoi();
    try {
      const trang = Object.assign({}, ...await Promise.all(gop.kemGui.map((f) => f())));
      if (!luc) {
        const moi = String((await goi("POST", "/hoi-thoai")).ma);
        if (ma !== null) return;
        ma = moi; soan.doiKhoa(`${phien.boNao}.${ma}`); diToi(ma);
      }
      const guiCho = ma, r = await goi("POST", `/hoi-thoai/${encodeURIComponent(ma)}/tin`, { chu, tep, trang, ...them });
      ds.lamMoi();
      if (ma !== guiCho) return r;
      tam.replaceWith(themNguoi(r.tin_nguoi));
      theoDoi(themZero(r.tin_zero, []));
      return r;
    } catch (e) {
      tam.remove();
      if (e instanceof LoiGoi) bao_.replaceChildren(khoiLoi(e));
      throw e;
    }
  }

  // Theo luồng của một lượt. Đứt mạng thì nối lại từ sự kiện cuối; máy chủ mất luồng thì đọc lại tin đã lưu.
  async function theoDoi(v) {
    if (luot) { v.xepHang(true); dsCho.push(v); return; }
    const huy = dangXem = new AbortController(), cuoc = ma;
    tuMinh = true;
    luot = v; soan.chay(true); ds.dangChay(cuoc, true); noi.textContent = "Zero đang trả lời";
    let n = -1;
    const het = (tin) => {
      v.xong(tin); luot = null; ds.lamMoi();
      const sau = dsCho.shift();
      if (sau) { sau.xepHang(false); theoDoi(sau); return; }
      soan.chay(false); ds.dangChay(cuoc, false);
      noi.textContent = tin.trang_thai === "xong" ? "Zero đã trả lời xong" : tin.trang_thai === "dung" ? "Đã dừng" : "Zero gặp lỗi";
      datTieuDe({ can: false });
    };
    for (let lan = 0; !huy.signal.aborted; lan++) {
      try {
        if (lan) {
          await ngu(Math.min(6000, 400 * 2 ** Math.min(lan, 4)));
          const t = (await lay("/hoi-thoai/" + encodeURIComponent(cuoc))).tin.find((x) => x.ma === v.tin.ma);
          if (huy.signal.aborted) return;
          if (t && t.trang_thai !== "dang") return het(t);
        }
        for await (const sk of dongSuKien(`/tin/${v.tin.ma}/dong?tu=${Math.max(0, n)}`, huy.signal)) {
          if (huy.signal.aborted) return;
          if (sk.n <= n) continue;
          n = sk.n; lan = 0; v.mat(false);
          if (sk.kieu === "chu") v.chu(sk.them);
          else if (sk.kieu === "chu_moi") v.chuMoi();
          else if (sk.kieu === "dai") v.dai(sk.dai);
          else if (sk.kieu === "mang") v.mang(sk.ten, sk.du);
          else if (sk.kieu === "buoc") v.buoc(sk.buoc);
          else if (sk.kieu === "the") { v.the(sk.the); if (sk.the.trang_thai === "cho") { noi.textContent = "Zero hỏi: " + sk.the.nhan; if (document.hidden) datTieuDe({ can: true }); } }
          else if (sk.kieu === "nho") v.nho(sk.bai_hoc);
          else if (sk.kieu === "kiem") { v.kiem(sk.trang_thai); noi.textContent = "Zero đang kiểm lại câu trả lời"; }
          else if (sk.kieu === "ten") ds.datTen(cuoc, sk.ten);
          else if (sk.kieu === "xong") return het(sk.tin);
        }
      } catch (e) {
        if (huy.signal.aborted) return;
        if (e.ma === 401) return;
      }
      v.mat(true);
    }
  }
  document.addEventListener("visibilitychange", () => { if (!document.hidden) datTieuDe({ can: false }); });

  // Việc theo lịch hay máy khác vừa thêm tin, bấm thẻ ở cuộc đang mở: đọc lại. Đang làm dở ở đây thì để yên.
  function xemDau(m, moi) {
    if (m !== ma || luot || !moi || trong.querySelector(".dang-gui, .o-sua")) return;
    if (tuMinh || dau === null) { dau = moi; tuMinh = false; } else if (moi !== dau) mo(m, { giu: true });
  }

  return { el: vo, mo, thoat, xemDau, get ma() { return ma; } };
}
