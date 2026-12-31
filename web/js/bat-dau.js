// Danh sách "Bắt đầu" ở màn chào: tối đa bốn việc thật, mỗi việc dưới một phút, tự tích khi làm xong (zero/mang/bat_dau.py). Tắt được, mở lại ở Trợ giúp.
import { h, bieu, nut } from "./dom.js";
import { lay, phien } from "./goi.js";
import { duaToi } from "./dua-toi.js";
import { taoTroLy } from "./tao-tro-ly.js";

const khoa = () => "zero.bat_dau." + phien.toi.nguoi.ma, NGUOI_MOI = 6; // có chừng này cuộc rồi thì không còn là người mới, chỉ hiện khi tự mở lại
export const tatBatDau = () => localStorage.setItem(khoa(), "tat");
export function moLaiBatDau() {
  localStorage.setItem(khoa(), "mo");
  if (location.hash === "#/tro-chuyen") dispatchEvent(new HashChangeEvent("hashchange", { oldURL: location.href, newURL: location.href })); else location.hash = "#/tro-chuyen";
}

// viecTep(): [lời mách, chữ trên nút, câu vào ô soạn] theo nghề, hỏi lúc vẽ vì nghề có thể vừa đổi. dien(câu, kèm tệp): đặt câu vào ô soạn
export async function dsBatDau(soCuoc, viecTep, dien) {
  const dat = localStorage.getItem(khoa());
  if (dat === "tat" || dat !== "mo" && soCuoc >= NGUOI_MOI) return null;
  const xong = await lay("/bat-dau").catch(() => null);
  if (!xong || dat !== "mo" && Object.values(xong).every(Boolean)) return null;
  const tep = viecTep(), VIEC = {
    tep: [tep[0], tep[1], () => dien(tep[2], true)],
    dan: ["Dặn một điều, Zero nhớ mãi.", "Dặn Zero", () => dien("Từ nay viết giá tiền thì ghi đủ số, ví dụ 1.250.000 đ.")],
    ung_dung: ["Nối email hay lịch, Zero đọc giúp.", "Chọn ứng dụng", () => duaToi("ung-dung", "tim-ung-dung")],
    tro_ly: ["Tạo trợ lý thứ hai, tách riêng một mảng như kế toán.", "Tạo một trợ lý", taoTroLy],
  };
  const ds = Object.keys(VIEC).filter((k) => k in xong), so = ds.filter((k) => xong[k]).length;
  return h("div", { class: "bat-dau" }, h("p", { class: "bd-dau" }, h("strong", {}, "Bắt đầu"), h("span", { class: "nho" }, so === ds.length ? "Xong cả rồi. Cứ dùng thôi." : `${so} trên ${ds.length} việc, mỗi việc dưới một phút`)),
    h("ul", {}, ds.map((k) => { const [cau, chu, lam] = VIEC[k]; return h("li", { class: xong[k] ? "xong" : null }, h("span", { class: "bd-o", role: "img", "aria-label": xong[k] ? "Đã xong" : "Chưa làm" }, xong[k] && bieu("xong", 12)), h("span", {}, cau), !xong[k] && nut(chu, lam)); })));
}
