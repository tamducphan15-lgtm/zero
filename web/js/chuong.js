// Chuông: việc theo lịch xong, lời nhắc tới giờ, thẻ cần bấm. Hỏi máy chủ vài giây một lần, trang ẩn thì thưa hơn.
import { h, conTroVao, bieu, nutHinh, nut, bao, baoLoi, datTieuDe } from "./dom.js";
import { goi, lay } from "./goi.js";
import { gop } from "./mang.js";
import { bangMo, lopDong } from "./nac.js";
import { anh } from "./xung-ho.js";
import { ngayGio } from "./ngay-gio.js";

const HINH = { ket_qua: "xong", moi: "them", chua_lam: "dong", nhac: "chuong", can_quyet: "hoi", hong: "canh_bao", da_xong: "xong" };
const RA_SAO = { ket_qua: "Xong", moi: "Lời mời", chua_lam: "Chưa làm", nhac: "Lời nhắc", can_quyet: "Cần bấm", hong: "Cần xem", da_xong: "Đã xong" }; // da_xong: từng cần bấm, nay có người bấm rồi
const diaChi = (b) => (b.hoi_thoai && (b.tin || !b.viec || b.loai === "nhac") ? `#/tro-chuyen/${b.hoi_thoai}${b.tin ? "/" + b.tin : ""}` : b.viec.includes("/") ? "#/" + b.viec.split("/", 2).join("/") : `#/viec/${b.viec}`);
const GOP = "khach-gop", laKhach = (b) => /^khach\/(?!kenh)/.test(b.viec || "");
const dangThay = (b) => !document.hidden && (location.hash.startsWith("#/viec") && b.viec && !b.viec.includes("/") || location.hash.startsWith("#/khach") && laKhach(b)); // đang đứng ở trang Việc hay trang Khách thì thứ đó đã hiện ngay trước mắt // "quy-trinh/<mã>", "cua-toi/<mã>/<lần nhắc>" là mở trang khác trang Việc

// chat: khung trò chuyện, để cuộc đang mở tự có tin mới; lamMoiDs: danh sách cuộc có gì đổi ở nơi khác, như Telegram; demViec(can, noi, noiKhac): mấy việc cần bấm, câu kể việc phía sau, số việc chờ ở từng trợ lý khác; tinHieu: tắt khi dựng lại khung
export function taoChuong(chat, dangOChat, lamMoiDs, demViec, tinHieu) {
  let ds = [], daVe = [], daThay = null, hen, lanHoi = 0, dauDs, henDem;
  const noi = new Map(); // thông báo nổi đang hiện, theo mã
  const so = h("span", { class: "chuong-so", hidden: true, "aria-hidden": "true" });
  const nutChuong = nutHinh("chuong", "Thông báo", () => mo(bang.hidden), { class: "nut-chuong", "aria-expanded": "false", "aria-controls": "bang-chuong" });
  nutChuong.append(so);
  const nutHet = nut("Đã đọc hết", () => doc(null), { kieu: "nut-chu" }), khung = h("ul", { class: "chuong-ds" });
  const bang = h("section", { class: "bang-chuong", id: "bang-chuong", hidden: true, "aria-label": "Thông báo" }, h("div", { class: "chuong-dau" }, h("h2", {}, "Thông báo"), nutHet), khung);
  const el = h("div", { class: "chuong" }, nutChuong, bang);

  // Mục Việc trên thanh bên: mấy việc cần bấm. Đang chạy ngầm mấy việc và lịch kế nằm trong lời rê.
  const bao_lau = (s) => (s < 90 ? "1 phút" : s < 5400 ? `${Math.round(s / 60)} phút` : `${Math.round(s / 3600)} giờ`);
  async function dem() {
    clearTimeout(henDem);
    if (!document.hidden) {
      try {
        const r = await lay("/bang-viec/dem");
        demViec(r.can, [r.can && `${r.can} việc cần ${anh()}`, r.chay && `${r.chay} đang chạy`, r.toi && `việc kế ${bao_lau(r.toi.con)} nữa, ${r.toi.ten}`].filter(Boolean).join(", "), r.noi_khac);
      } catch (e) { if (e.ma === 401) return; }
    }
    if (!tinHieu.aborted) henDem = setTimeout(dem, 8000);
  }

  function mo(co) {
    bang.hidden = !co; if (co) bangMo(bang, () => bang.isConnected && !bang.hidden, () => mo(false)); else lopDong();
    nutChuong.setAttribute("aria-expanded", String(co));
    if (co) { noi.forEach((dong) => dong()); noi.clear(); ve(); conTroVao(khung.querySelector("a") || nutChuong, { preventScroll: true }); hoi(); } // vừa bấm xong một đơn rồi mở chuông liền: hỏi lại ngay, khỏi thấy nhãn cũ
  }
  async function doc(ma) {
    try { await goi("POST", "/bao/doc", { ma }); } catch (e) { return baoLoi(e); }
    hoi();
  }
  const daXem = (b) => { if (!b.da_doc && !b.the) doc(b.ma); }; // thẻ còn chờ thì mở xem chưa phải là xong, bấm rồi mới tắt số
  const veDong = (b) => h("li", {}, h("a", { href: diaChi(b), class: b.da_doc ? "" : "chua-doc", onclick: () => { mo(false); daXem(b); } },
    h("span", { class: "chuong-hinh l-" + b.loai }, bieu(HINH[b.loai], 16)),
    h("span", { class: "chuong-than" }, h("strong", {}, b.tieu_de), b.chu && h("span", { class: "chuong-chu" }, b.chu),
      h("span", { class: "chuong-luc" }, [b.gop && { ket_qua: "Khách nhắn", can_quyet: "Khách đợi" }[b.loai] || RA_SAO[b.loai], b.kenh, ngayGio(b.luc)].filter(Boolean).join(" · "))), !b.da_doc && h("span", { class: "an-mat" }, "Chưa đọc")), gop.nutChuong.map((f) => f(b)));
  function ve() {
    nutHet.hidden = !ds.some((b) => !b.da_doc);
    daVe = ds;
    khung.replaceChildren(...(ds.length ? ds.map(veDong) : [h("li", { class: "nho giua" }, !daThay ? "Đang xem có gì mới." : "Chưa có gì. Lời nhắc, kết quả việc theo lịch và thẻ cần bấm sẽ hiện ở đây.")]));
  }
  // Bảng đang mở mà vẫn các dòng đó, chỉ đổi chữ như khách đợi thêm một phút: chỉ thay dòng đổi, dòng khác giữ con trỏ và cú bấm dở
  function veLai() {
    if (!ds.length || ds.length !== daVe.length || ds.some((b, i) => b.ma !== daVe[i].ma)) return ve();
    const cu = daVe; daVe = ds; nutHet.hidden = !ds.some((b) => !b.da_doc);
    ds.forEach((b, i) => { if (JSON.stringify(b) !== JSON.stringify(cu[i])) khung.children[i].replaceWith(veDong(b)); });
  }

  async function hoi() {
    clearTimeout(hen);
    const lan = ++lanHoi, cuoc = dangOChat() ? chat.ma : null;
    try {
      const r = await lay("/bao" + (cuoc ? "?hoi_thoai=" + encodeURIComponent(cuoc) : ""));
      if (lan !== lanHoi || tinHieu.aborted) return;
      nhan(r);
      if (dauDs !== undefined && dauDs !== r.dau_ds) lamMoiDs();
      dauDs = r.dau_ds;
      if (cuoc) chat.xemDau(cuoc, r.dau);
    } catch (e) { if (e.ma === 401) return; }
    if (lan === lanHoi && !tinHieu.aborted) hen = setTimeout(hoi, document.hidden ? 20000 : 4000);
  }
  function nhan(r) {
    const doi = JSON.stringify(ds) !== JSON.stringify(r.ds), daThay_ = daThay; let moi = daThay ? r.ds.filter((b) => !daThay.has(b.ma) && !b.da_doc) : [];
    ds = r.ds; daThay = new Set(ds.map((b) => b.ma));
    so.hidden = !r.chua_doc; // chỉ một chấm, con số nằm ở lời rê và tên cho trình đọc
    const nhanNut = r.chua_doc ? `Thông báo, ${r.chua_doc} chưa đọc` : "Thông báo";
    nutChuong.setAttribute("aria-label", nhanNut); nutChuong.title = nhanNut; dispatchEvent(new CustomEvent("chuong-so", { detail: r.chua_doc }));
    datTieuDe({ so: r.chua_doc });
    if (doi && !bang.hidden) { const o = [...khung.querySelectorAll("a")].indexOf(document.activeElement); veLai(); if (o >= 0) khung.querySelectorAll("a")[o]?.focus(); else if (document.activeElement === nutChuong && khung.querySelector("a")) conTroVao(khung.querySelector("a"), { preventScroll: true }); } // mở chuông trước khi danh sách về: về tới đâu con trỏ vào đó
    else if (!daThay_ && !bang.hidden) veLai();
    for (const b of ds) if (b.da_doc && noi.has(b.ma)) { noi.get(b.ma)(); noi.delete(b.ma); }
    if (!bang.hidden) return;
    // Nhiều khách cùng đợi thì chỉ một lời báo, bấm là mở hộp thư
    const khach = moi.filter((b) => laKhach(b) && !dangThay(b) && !gop.nutChuong.some((f) => f(b))), cu = ds.filter((b) => laKhach(b) && noi.has(b.ma) && !b.da_doc);
    if (khach.length && (khach.length + cu.length > 1 || noi.get(GOP)?.dang())) {
      moi = moi.filter((b) => !khach.includes(b));
      for (const k of [GOP, ...cu.map((b) => b.ma)]) { noi.get(k)?.(); noi.delete(k); }
      const ca = ds.filter((b) => laKhach(b) && !b.da_doc), so = new Set(ca.map((b) => b.viec)).size;
      noi.set(GOP, bao([h("strong", {}, `${so} khách ${ca.every((b) => /đợi/.test(b.tieu_de)) ? "đợi quá lâu" : "cần xem"}`)], { lau: 30000, nutThem: ["Mở hộp thư", () => { location.hash = "#/khach"; }] }));
    }
    for (const b of moi.reverse()) {
      // Kết quả vừa hiện ngay trong cuộc đang mở thì coi như đã đọc
      if (!document.hidden && dangOChat() && chat.ma === b.hoi_thoai && ["ket_qua", "chua_lam", "hong"].includes(b.loai)) doc(b.ma);
      else if (!dangThay(b)) noi.set(b.ma, bao([h("strong", {}, b.tieu_de), b.chu && h("span", { class: "chuong-chu" }, b.chu), gop.nutChuong.map((f) => f(b))],
        { lau: ["nhac", "can_quyet"].includes(b.loai) ? 30000 : 9000, nutThem: ["Xem", () => { location.hash = diaChi(b); daXem(b); }] }));
    }
  }

  document.addEventListener("pointerdown", (e) => { if (!bang.hidden && !el.contains(e.target)) mo(false); }, { capture: true, signal: tinHieu }); // từ lúc nhấn xuống: cú bấm ra ngoài thì dom.js nuốt
  document.addEventListener("keydown", (e) => { if (e.key === "Escape" && !bang.hidden) { mo(false); nutChuong.focus(); } }, { signal: tinHieu });
  document.addEventListener("visibilitychange", () => { if (!document.hidden) { hoi(); dem(); } }, { signal: tinHieu });
  addEventListener("viec-doi", dem, { signal: tinHieu });
  addEventListener("hashchange", () => { for (const b of ds) if (noi.has(b.ma) && dangThay(b)) { noi.get(b.ma)(); noi.delete(b.ma); } }, { signal: tinHieu });
  tinHieu.addEventListener("abort", () => { clearTimeout(hen); clearTimeout(henDem); });
  hoi(); dem();
  return el;
}
