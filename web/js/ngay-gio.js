// Ngày giờ nói theo hôm nay: "21:30 tối nay", "5:51 sáng mai", vừa qua thì "17:49", "11:51 hôm qua", "9:00 thứ Hai 28/12", "8/12". Năm chỉ hiện khi khác năm nay. Đặt được giữa câu nên không viết hoa. gon: cho cột hẹp của danh sách, hôm nay thì chỉ giờ "17:49", ngày khác thì chỉ ngày "Hôm qua".
const THU = ["Chủ nhật", "thứ Hai", "thứ Ba", "thứ Tư", "thứ Năm", "thứ Sáu", "thứ Bảy"];
const tuong = (d) => (window.giaoDien?.dat.mui_gio ? new Date(d.toLocaleString("en-US", { timeZone: window.giaoDien.dat.mui_gio })) : d); // múi giờ người dùng chọn trong Cài đặt
export const buoi = (gio) => (gio < 5 ? "khuya" : gio < 11 ? "sáng" : gio < 13 ? "trưa" : gio < 18 ? "chiều" : "tối");

// luc: chữ ISO, mili giây hay giây. "2026-12-28" là một ngày, không kèm giờ
export function ngayGio(luc, { gio = true, gon = false, nay: bayGio = new Date() } = {}) {
  const chiNgay = /^\d{4}-\d\d-\d\d$/.test(luc), goc = new Date(chiNgay ? luc + "T00:00" : typeof luc === "number" && luc < 1e12 ? luc * 1000 : luc);
  if (isNaN(goc)) return "";
  const d = chiNgay ? goc : tuong(goc), nay = tuong(bayGio), cach = Math.round((new Date(d).setHours(0, 0, 0, 0) - new Date(nay).setHours(0, 0, 0, 0)) / 864e5);
  const so = `${d.getDate()}/${d.getMonth() + 1}${d.getFullYear() === nay.getFullYear() ? "" : "/" + d.getFullYear()}`, coGio = gio && !chiNgay;
  const gioChu = `${d.getHours()}:${String(d.getMinutes()).padStart(2, "0")}`;
  if (coGio && !cach && (gon || d <= nay)) return gioChu; // đã qua trong hôm nay thì chỉ giờ là đủ
  if (coGio && !gon && (cach === 0 || cach === 1)) return `${gioChu} ${cach && d.getHours() < 5 ? "sáng" : buoi(d.getHours())} ${cach ? "mai" : "nay"}`;
  const ngay = { 0: "hôm nay", 1: "ngày mai", "-1": "hôm qua" }[cach] || (cach > 1 && cach < 7 ? `${THU[d.getDay()]} ${so}` : so);
  return gon ? hoaDau(ngay) : coGio ? `${gioChu} ${ngay}` : ngay;
}
// Ghi chú ngày mang tên tệp "2026-12-27", với người thì đọc là "Ghi chú ngày 27/12". Tên khác thì giữ nguyên
export function tenGhiChu(ten) {
  const m = /^(\d{4})-(\d\d)-(\d\d)$/.exec(ten);
  return m ? `Ghi chú ngày ${+m[3]}/${+m[2]}${+m[1] === tuong(new Date()).getFullYear() ? "" : "/" + m[1]}` : ten;
}
export const hoaDau = (chu) => chu.charAt(0).toUpperCase() + chu.slice(1);
