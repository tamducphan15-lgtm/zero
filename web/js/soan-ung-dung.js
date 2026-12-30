// Nút cộng của ô soạn, mục Ứng dụng: các ứng dụng đã nối, đang chạy hay cần đăng nhập lại. Bấm một ứng dụng là chèn tên nó vào câu, không gửi, không rời cuộc.
import { h, bieu, boSau, conTroVao } from "./dom.js";
import { lay, phien } from "./goi.js";
import { hinhUngDung } from "./hinh-ung-dung.js";

const TT = { tot: ["Đang chạy", ""], dang_nhap: ["Cần đăng nhập", "can"], can_khoa: ["Cần điền khoá", "can"], loi: ["Chưa nối được", "can"] };
const nho = new Map(); // trợ lý → danh sách đọc lần trước, để mở ra là thấy ngay
let dangDoc = null;
export const docUngDung = () => (dangDoc ??= lay("/ket-noi").then((ds) => { nho.set(phien.boNao, ds); return ds; }).finally(() => { dangDoc = null; }));

// neo: nút đứng cạnh. chen(tên): việc khi chọn một ứng dụng
export function bangUngDung(neo, chen) {
  const sang = () => { m.hidePopover(); location.hash = "#/ung-dung"; };
  const ds_ = h("div", { class: "bang-ud-ds", role: "none" }), loi = h("p", { class: "bang-ud-loi", role: "status" });
  const m = h("div", { class: "tep-don bang-ud", popover: "auto", role: "menu", "aria-label": "Ứng dụng đã nối" }, ds_, loi, h("button", { type: "button", role: "menuitem", class: "bang-ud-noi", onclick: sang }, bieu("ung_dung"), "Nối thêm ứng dụng"));
  const dong = (k) => {
    const [chu, kieu] = k.bat ? TT[k.trang_thai] || ["Đang nối", ""] : ["Đang tắt", ""];
    const lai = k.bat && k.trang_thai === "dang_nhap" && k.dang_nhap?.da_vao ? " lại" : ""; // đã từng vào, giờ hãng không nhận nữa
    return h("div", { class: "bang-ud-dong", role: "none" },
      h("button", { type: "button", role: "menuitem", title: `Chèn "${k.ten}" vào câu`, onclick: () => { m.hidePopover(); chen(k.ten); } }, hinhUngDung(k, 24), h("span", {}, h("strong", {}, k.ten), h("small", { class: kieu }, chu + lai))),
      kieu && k.bat && h("button", { type: "button", role: "menuitem", class: "bang-ud-vao", "aria-label": `Xem ${k.ten} ở trang Ứng dụng`, onclick: sang }, k.trang_thai === "dang_nhap" ? "Đăng nhập" : "Xem"));
  };
  const dat = () => { const b = neo.getBoundingClientRect(), r = m.getBoundingClientRect(); m.style.left = Math.max(8, Math.min(b.left, innerWidth - r.width - 8)) + "px"; m.style.top = (b.bottom + r.height + 8 > innerHeight ? Math.max(8, b.top - r.height - 4) : b.bottom + 4) + "px"; };
  let daVe = "";
  function ve(ds) {
    const moi = JSON.stringify(ds?.map((k) => [k.ma, k.ten, k.trang_thai, k.bat, k.hinh]));
    if (moi === daVe) return;
    const cu = [...ds_.children].findIndex((x) => x.contains(document.activeElement)), dau = daVe === "";
    daVe = moi;
    ds_.replaceChildren(...[...(ds || [])].sort((a, b) => (b.bat && b.trang_thai === "tot") - (a.bat && a.trang_thai === "tot")).map(dong));
    loi.textContent = ds ? "Chưa nối ứng dụng nào, thử một cái nhé." : "Đang xem các ứng dụng đã nối";
    loi.hidden = !!ds?.length; ds_.hidden = !ds?.length;
    if (!m.isConnected) return;
    dat(); if (dau || cu >= 0) (ds_.children[Math.max(0, cu)] || m).querySelector("button")?.focus();
  }
  m.addEventListener("toggle", (e) => { if (e.newState === "closed") boSau(m); });
  m.addEventListener("keydown", (e) => {
    const muc = [...m.querySelectorAll("button")], i = muc.indexOf(document.activeElement), toi = { ArrowDown: i + 1, ArrowUp: i - 1, Home: 0, End: -1 }[e.key];
    if (toi !== undefined) { e.preventDefault(); muc[(toi + muc.length) % muc.length].focus(); }
  });
  ve(nho.get(phien.boNao));
  document.body.append(m); m.showPopover(); dat();
  conTroVao(m.querySelector("button"));
  docUngDung().then((ds) => m.isConnected && ve(ds), (e) => { if (m.isConnected && !nho.has(phien.boNao)) { loi.textContent = e.loi || "Chưa đọc được danh sách ứng dụng."; loi.hidden = false; } });
}
