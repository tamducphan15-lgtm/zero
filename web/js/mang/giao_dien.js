// Giao diện riêng: khối Giao diện ở Cài đặt, tên và logo ở thanh bên, âm thanh, kéo đổi cột, và phần đổi bằng lời trong chat.
import { h, bieu, nut, congTac, oNhap, bao, baoLoi, datTieuDe } from "../dom.js";
import { goi, lay, phien } from "../goi.js";
import { MAU_LONG } from "../linh-vat/phang.js";
import { nghe, vuaGui } from "../linh-vat/nhip.js";
import { keu, keuDuoc, chuanBi } from "../giao-dien/tieng.js";
import { ganCot, doiCot, boCot } from "../giao-dien/cot.js";
import { chonAnh, diaChiAnh } from "../giao-dien/anh.js";
import { anh } from "../xung-ho.js";

const gd = window.giaoDien;
gd.luu = (moi) => (phien.toi ? goi("PATCH", "/giao-dien", moi) : Promise.resolve(gd.dat));
gd.hong = baoLoi;

// ---------- tên, logo, biểu tượng của thẻ ----------
const icon = document.querySelector("link[rel=icon]"), iconCu = icon?.getAttribute("href");
function veHieu() {
  const { ten } = gd.dat, logo = phien.toi ? diaChiAnh("logo") : "";
  document.querySelectorAll(".hieu").forEach((e) => {
    e.classList.toggle("rieng", !!ten); e.classList.toggle("co-logo", !!logo);
    e.replaceChildren(...[logo && h("img", { src: logo, alt: "" }), h("span", {}, ten || "Zero")].filter(Boolean));
  });
  if (icon && icon.getAttribute("href") !== (logo || iconCu)) icon.href = logo || iconCu;
  datTieuDe({});
}

// ---------- âm thanh ----------
let thoiNghe = null;
const coTieng = () => gd.dat.tieng !== "tat";
function xetTieng() {
  if (coTieng() && phien.toi && !thoiNghe) thoiNghe = nghe((n, { xong, canMoi }) => { if (keuDuoc()) { if (canMoi) keu("can"); else if (xong === "xong" || xong === "loi") keu(xong); } });
  else if (!(coTieng() && phien.toi) && thoiNghe) { thoiNghe(); thoiNghe = null; }
}

const ranh = window.requestIdleCallback || setTimeout, bamDau = () => { for (const k of ["pointerdown", "keydown"]) removeEventListener(k, bamDau, true); ranh(() => coTieng() && phien.toi && chuanBi()); };
for (const k of ["pointerdown", "keydown"]) addEventListener(k, bamDau, true);

let nguoiCu = null;
const docLai = () => { const lan = gd.lan; lay("/giao-dien").then((d) => { if (lan === gd.lan) gd.nhan(d); }, () => {}); }; // người vừa đổi trong lúc đang hỏi thì câu trả lời này đã cũ, đừng lật ngược lại
const capNhat = () => { veHieu(); xetTieng(); };
new MutationObserver(() => {
  if (document.querySelector(".than")) ganCot();
  capNhat();
  if (phien.toi?.nguoi.ma !== nguoiCu) { nguoiCu = phien.toi?.nguoi.ma; if (nguoiCu) docLai(); }
}).observe(document.getElementById("goc"), { childList: true });
addEventListener("tong", capNhat);
addEventListener("hashchange", () => setTimeout(ganCot));
// Đổi ở máy khác hay qua Telegram: dấu của máy chủ đổi thì đọc lại
let dau, dauCua;
nghe((n) => { if (n.dau && dau && n.dau !== dau && dauCua === phien.toi?.nguoi.ma) docLai(); if (n.dau) { dau = n.dau; dauCua = phien.toi?.nguoi.ma; } });

export function kemGui() {
  if (coTieng()) keu("gui");
  vuaGui();
  const mui = gd.dat.mui_gio;
  return mui ? { gio_noi_o: new Date().toLocaleString("vi-VN", { timeZone: mui, weekday: "long", day: "2-digit", month: "2-digit", year: "numeric", hour: "2-digit", minute: "2-digit" }) } : {};
}

// ---------- đổi bằng lời trong chat ----------
let daNhan = "";
export function dauTin(tin) {
  const d = tin.mang?.giao_dien;
  if (d && tin.trang_thai === "dang" && daNhan !== JSON.stringify(d.moi)) { daNhan = JSON.stringify(d.moi); queueMicrotask(() => gd.nhan(d.moi)); }
  return null;
}
export function duoiTin(tin) {
  const d = tin.mang?.giao_dien, con = d && tin.trang_thai !== "dang" && Object.keys(d.cu).every((k) => (d.moi[k] || "") === (gd.dat[k] || ""));
  if (!con) return null;
  const o = h("div", { class: "hang" }, nut("Trả lại giao diện cũ", async () => { await gd.doi(d.cu); if (d.cu.tong === "") window.datTong("may"); o.remove(); bao("Đã trả lại như trước."); }, { bt: "thu_lai", kieu: "nut-chu" }));
  return o;
}

// ---------- Cài đặt ----------
const MAU = { cam: "Cam", hong: "Hồng", la: "Xanh lá", bien: "Xanh biển", nang: "Vàng nắng", muc: "Mực" };
const MUI = { "": "Theo máy này", "Asia/Ho_Chi_Minh": "Việt Nam", "Asia/Bangkok": "Thái Lan", "Asia/Singapore": "Singapore", "Asia/Shanghai": "Trung Quốc", "Asia/Taipei": "Đài Loan", "Asia/Seoul": "Hàn Quốc", "Asia/Tokyo": "Nhật Bản", "Asia/Dubai": "Dubai",
  "Australia/Sydney": "Sydney", "Europe/London": "London", "Europe/Paris": "Paris, Berlin", "America/New_York": "New York", "America/Chicago": "Chicago", "America/Los_Angeles": "Los Angeles" };
const TIEN = { "": "Không đặt", VND: "Đồng Việt Nam", USD: "Đô la Mỹ", EUR: "Euro", GBP: "Bảng Anh", JPY: "Yên Nhật", KRW: "Won Hàn Quốc", CNY: "Nhân dân tệ", TWD: "Đô la Đài Loan", THB: "Baht Thái", SGD: "Đô la Singapore", AUD: "Đô la Úc" };

const hang = (muc, ten, ds, chon) => h("div", { class: "o", "data-muc": { tong: "tong-mau", co: "co-chu" }[muc] }, h("span", { class: "gd-nhan", id: "gd-" + muc }, ten), h("div", { class: "chon-tong", role: "radiogroup", "aria-labelledby": "gd-" + muc }, ds.map(([m, chu]) =>
  h("label", {}, h("input", { type: "radio", name: muc, value: m, checked: chon === m, onchange: () => gd.doi({ [muc]: m }) }), h("span", {}, chu)))));
const oChon = (muc, ds) => h("select", { onchange: (e) => gd.doi({ [muc]: e.target.value }) }, Object.entries(ds).map(([m, chu]) => h("option", { value: m, selected: (gd.dat[muc] || "") === m }, chu)));

const muc = (ma, e) => { e.dataset.muc = ma; return e; };

export const caiDat = [{ ten: "Giao diện", thu: 0, o: [["Tông màu", "sáng tối nền"], ["Màu nhấn", "đổi màu"], ["Cỡ chữ", "chữ to chữ nhỏ phóng to"], ["Tên trợ lý", "đổi tên"], ["Logo", "ảnh"], ["Múi giờ", "giờ"], ["Tiền tệ", "tiền"], ["Âm thanh", "tiếng chuông"]], ve() {
  const goc = h("div", { class: "khoi giao-dien", id: "giao-dien" });
  const ve = () => {
    const nay = goc.contains(document.activeElement) && document.activeElement;
    const ten = h("input", { type: "text", maxlength: "24", value: gd.dat.ten || "", placeholder: "Zero", autocomplete: "off", onchange: () => gd.doi({ ten: ten.value.trim() }) });
    goc.replaceChildren(
      hang("tong", "Tông màu", [["toi", "Tối"], ["sang", "Sáng"], ["may", "Tự động"]], localStorage.getItem("zero.tong") || "may"),
      h("div", { class: "o", "data-muc": "mau-nhan" }, h("span", { class: "gd-nhan", id: "gd-mau" }, "Màu nhấn"), h("div", { class: "gd-mau", role: "radiogroup", "aria-labelledby": "gd-mau" }, Object.entries(MAU).map(([m, chu]) => h("label", { title: chu },
        h("input", { type: "radio", name: "mau", value: m, "aria-label": chu, checked: (gd.dat.mau || "cam") === m, onchange: () => gd.doi({ mau: m }) }), h("span", { style: "--m:" + MAU_LONG[m] }, bieu("xong", 16)))))),
      hang("co", "Cỡ chữ", [["nho", "Nhỏ"], ["vua", "Vừa"], ["lon", "Lớn"], ["rat_lon", "Rất lớn"]], gd.dat.co || "vua"),
      h("div", { class: "gd-hai" }, muc("ten-tro-ly", oNhap("Tên trợ lý", ten, `Hiện ở góc trái, và là tên ${anh()} gọi khi trò chuyện.`)), h("div", { class: "o", "data-muc": "logo" }, h("span", { class: "gd-nhan" }, "Logo"), h("div", { class: "hang" }, diaChiAnh("logo") && h("img", { class: "gd-logo", src: diaChiAnh("logo"), alt: "Logo đang dùng" }), chonAnh("logo", "Chọn logo", false)))),
      h("div", { class: "gd-hai" }, muc("mui-gio", oNhap("Múi giờ", oChon("mui_gio", MUI), "Đổi giờ hiện trên trang. Việc theo lịch vẫn chạy theo giờ máy.")), muc("tien-te", oNhap("Tiền tệ", oChon("tien", TIEN), `Zero hiểu theo loại tiền này khi ${anh()} không nói rõ.`))),
      h("div", { class: "ud-dau", "data-muc": "am-thanh" }, h("div", {}, h("p", {}, "Âm thanh"), h("p", { class: "nho" }, "Tiếng nhẹ khi gửi, khi xong, khi cần bấm và khi bị lỗi.")), h("div", { class: "hang" }, coTieng() && nut("Nghe thử", () => keu("xong"), { bt: "loa", kieu: "nut-chu" }), congTac(coTieng(), "Âm thanh", (co) => gd.doi({ tieng: co ? "bat" : "tat" })))),
      ...(doiCot() ? [h("div", {}, nut("Đặt lại bề rộng các cột", () => { boCot(); ve(); }))] : []));
    if (nay?.name && nay.value) goc.querySelector(`[name=${nay.name}][value="${nay.value}"]`)?.focus();
  };
  ve();
  const doi = () => (goc.isConnected ? ve() : removeEventListener("tong", doi));
  setTimeout(() => addEventListener("tong", doi));
  return goc;
} }];
