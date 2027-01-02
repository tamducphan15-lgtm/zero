// Bốn bước đầu ở màn chào: nghề, một sản phẩm đã làm đúng, điều không được sai, cách kiểm. Mỗi lúc chỉ bước đang tới có nút (zero/mang/bat_dau.py nói bước nào đã xong).
// Bước nào cũng để sau được. Tắt được cả danh sách, mở lại ở Trợ giúp.
import { h, bieu, nut, baoLoi } from "./dom.js";
import { lay, phien } from "./goi.js";
import { anh, Anh } from "./xung-ho.js";
import { NGHE } from "./linh-vat/nhan-vat.js";

const khoa = () => "zero.bat_dau." + phien.toi.nguoi.ma, khoaSau = () => `zero.bat_dau_sau.${phien.toi.nguoi.ma}.${phien.boNao}`, NGUOI_MOI = 6; // có chừng này cuộc rồi thì không còn là người mới, chỉ hiện khi tự mở lại
const deSau = () => (localStorage.getItem(khoaSau()) || "").split(",").filter(Boolean);
export const tatBatDau = () => localStorage.setItem(khoa(), "tat");
export function moLaiBatDau() {
  localStorage.setItem(khoa(), "mo"); localStorage.removeItem(khoaSau());
  if (location.hash === "#/tro-chuyen") dispatchEvent(new HashChangeEvent("hashchange", { oldURL: location.href, newURL: location.href })); else location.hash = "#/tro-chuyen";
}

// Theo nghề: [sản phẩm mẫu, nguồn số liệu, ví dụ điều không được sai]
const MAU = {
  so_sach: ["một bảng đối chiếu hay báo cáo đã chốt", "sổ cái, sao kê", "không tự sửa số cho khớp, lệch một đồng cũng phải nói"],
  van_phong: ["một công văn hay biên bản đã duyệt", "danh bạ, mẫu của cơ quan", "tên và chức danh phải đúng như danh bạ"],
  ban_hang: ["một báo giá đã gửi khách", "bảng giá, danh sách khách", "không báo giá cũ, không hứa hoàn tiền 100%"],
  bep: ["một tin trả lời khách vừa ý", "menu, bảng giá", "không báo giá cũ, không hứa món đã hết"],
  y_te: ["một tờ dặn người bệnh đã dùng", "danh mục thuốc, lịch khám", "không tự đổi thuốc hay liều"],
  day_hoc: ["một giáo án hay đề đã dạy", "sách, chương trình học", "đáp án nào cũng phải kiểm lại"],
  ky_thuat: ["một dự toán hay báo cáo đã duyệt", "bảng vật tư, đơn giá", "khối lượng phải khớp bản vẽ"],
  phan_mem: ["một ghi chú phát hành hay bản mô tả thay đổi đã dùng", "tài liệu dự án", "không nói đã sửa khi bài kiểm chưa chạy"],
  sang_tao: ["một bài đăng đã duyệt", "bảng giá, hướng dẫn thương hiệu", "không hứa điều chưa chốt với khách"],
};
const CHUNG = ["một sản phẩm đã dùng tốt", "bảng số, danh sách", "con số phải có nguồn"];

// dien(câu, kèm tệp): đặt câu vào ô soạn, có tệp thì mở chỗ chọn tệp trước
export async function dsBatDau(soCuoc, dien, veLai) {
  const dat = localStorage.getItem(khoa());
  if (dat === "tat" || dat !== "mo" && soCuoc >= NGUOI_MOI) return null;
  const xong = await lay("/bat-dau").catch(() => null);
  if (xong && window.giaoDien?.dat.nghe) xong.nghe = true; // vừa chọn xong, máy chủ chưa kịp ghi
  if (!xong || dat !== "mo" && Object.values(xong).every(Boolean)) return null;
  const [mau, nguon, cam] = MAU[window.giaoDien?.dat.nghe] || CHUNG;
  const BUOC = {
    nghe: [`${Anh()} làm nghề gì?`, "Zero lấy ví dụ và cách nói của nghề đó.", chonNghe],
    mau: ["Đưa một thứ đã làm đúng", `Ví dụ ${mau}, kèm ${nguon}. Zero bắt chước theo.`, () => nut("Chọn tệp", () => dien(`Tôi gửi ${mau}, kèm nguồn số liệu. Cất thứ đã làm ra và nguồn vào đúng chỗ, đừng để lẫn. Rồi nói lại ngắn gọn bạn hiểu gì về cách tôi làm: gồm những phần nào, số lấy ở đâu, câu nào lần nào cũng có.`, true))],
    cam: ["Điều gì không bao giờ được sai?", `Ví dụ: ${cam}. Giữ được bằng máy thì Zero khoá lại.`, () => nut("Viết ra", () => dien("Từ nay, điều này không bao giờ được sai: "))],
    kiem: ["Để Zero làm thử", "Zero tự dựng cách kiểm, làm thử một cái, rồi cho xem nó bắt được một lỗi cài sẵn.", () => nut("Làm thử", () => dien("Từ thứ tôi đã làm đúng và nguồn đã đưa, dựng cách kiểm cho loại việc này. Nói bằng lời thường: từ nay kiểm những gì. Rồi làm thử một cái mới, cài một lỗi vào bản sao và cho tôi xem bạn bắt được nó."))],
  };
  function chonNghe() {
    const o = h("select", { "aria-label": "Công việc", onchange() { if (this.value) Promise.resolve(window.giaoDien.doi({ nghe: this.value })).then(veLai, baoLoi); } }, h("option", { value: "" }, "Chọn nghề"), Object.entries(NGHE).map(([ma, [ten]]) => h("option", { value: ma }, ten)));
    o.value = window.giaoDien?.dat.nghe || "";
    return o;
  }
  const sau = deSau(), ds = Object.keys(BUOC).filter((k) => k in xong), con = ds.filter((k) => !xong[k]), toi = con.find((k) => !sau.includes(k)) || con[0];
  const veSau = () => { localStorage.setItem(khoaSau(), [...sau, toi].join(",")); veLai(); };
  return h("div", { class: "bat-dau" }, h("p", { class: "bd-dau" }, h("strong", {}, `Dạy Zero việc của ${anh()}`), h("span", { class: "nho" }, con.length ? `${ds.length - con.length} trên ${ds.length} bước` : "Xong cả rồi. Cứ dùng thôi.")),
    h("ul", {}, ds.map((k, i) => {
      const [cau, giai, lam] = BUOC[k], dang = k === toi;
      return h("li", { class: xong[k] ? "xong" : dang ? "dang" : null, "aria-current": dang ? "step" : null }, h("span", { class: "bd-o", role: "img", "aria-label": xong[k] ? "Đã xong" : "Chưa làm" }, xong[k] ? bieu("xong", 12) : i + 1),
        h("span", {}, cau, dang && h("span", { class: "nho" }, giai)), dang && h("span", { class: "bd-lam" }, lam(), con.length > 1 && nut("Để sau", veSau, { kieu: "nut-chu" })));
    })));
}
