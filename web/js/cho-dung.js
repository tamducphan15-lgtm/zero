// Mỗi trang đứng ở đâu, xếp theo bước người dùng đang ở: nhờ việc, theo dõi việc, tìm lại tài liệu, trả lời khách. Còn lại nằm trong Cài đặt.
// Trang mới không khai ở đây thì tự rơi vào "Nâng cao": thêm tính năng không bao giờ làm thanh bên dài ra.
import { h, bieu, nut } from "./dom.js";
import { gop } from "./mang.js";
import { goiDung } from "./xung-ho.js";

// nhom "lam": bày trên thanh bên. trong: là một thẻ ở đầu trang đó. phan: phần nào của Cài đặt
const CHO = {
  viec: { nhom: "lam", thu: 1 }, "cua-toi": { trong: "viec", thu: 2 },
  tep: { nhom: "lam", thu: 3, tenTim: "Tệp", tu: "tài liệu file excel word pdf ảnh thư mục" }, "chia-se": { trong: "tep", thu: 5 },
  khach: { nhom: "lam", thu: 5 }, "da-gui": { nhom: "lam", thu: 4 },
  "cac-cuoc": { an: true, timRa: true }, "tro-ly": { an: true, timRa: true, nhom: "rieng" },
  "ung-dung": { phan: "lam-gi", thu: 1 },
  "bai-hoc": { phan: "nho-gi", thu: 1 },
  "cai-dat": { phan: "cua-toi", thu: 1 }, nguoi: { phan: "cua-toi", thu: 2 },
  "ky-nang": { thu: 2 }, model: { thu: 3 }, "may-nay": { thu: 4 }, code: { thu: 5 },
};
// Thanh bên theo loại trợ lý, từ trên xuống. "don" là thẻ Đơn của trang Khách
export const HANG = { nha: ["tro-chuyen", "viec", "tep", "da-gui", "khach"], khach: ["khach", "don", "tep", "da-gui", "viec"] };
const PHAN = [["lam-gi", "Zero được làm gì"], ["nho-gi", "Zero nhớ gì"], ["cua-toi", "Của tôi"], ["nang-cao", "Nâng cao"]];
const KHOA = "zero.hay_dung", DU_LAN = 2; // mở từ ô Tìm chừng này lần thì trang đó tự lên thanh bên

const docGhim = () => { try { return JSON.parse(localStorage.getItem(KHOA)) || {}; } catch { return {}; } };
const ghiGhim = (d) => localStorage.setItem(KHOA, JSON.stringify(d));
// Người làm phần mềm có sẵn trang Code ngoài thanh bên, khỏi phải đi tìm. Tự gỡ rồi (-1) thì thôi
export const laGhim = (ma) => { const lan = docGhim()[ma] || 0; return lan >= DU_LAN || lan >= 0 && ma === "code" && window.giaoDien?.dat.nghe === "phan_mem"; };
export function moTuTim(ma) { const d = docGhim(); if ((d[ma] || 0) < 0) return; d[ma] = (d[ma] || 0) + 1; ghiGhim(d); } // đã tự gỡ thì thôi tự hiện
const datGhim = (ma, co) => ghiGhim({ ...docGhim(), [ma]: co ? DU_LAN : -1 });

export function xepCho(ds) {
  for (const t of ds) {
    if (t.dang) continue; // đăng nhập lại thì khung dựng lần nữa trên đúng các trang đó
    t.dang = ds.find((m) => m.ma === t.trong) || { ma: t.ma }; // trang mẹ vốn có: kiểu dáng ở CSS gắn theo nó, dù trang đổi chỗ đứng
    const x = gop.huongDan.trang[t.nhu || t.ma], c = CHO[t.ma]; // nhu: địa chỉ khác của cùng một trang
    Object.assign(t, { ten: t.ten || x.ten, tenThe: x.the, ta: x.ta, chiChu: x.chi_chu });
    if (c) Object.assign(t, { nhom: undefined, ...("trong" in c || c.nhom || c.phan ? { trong: undefined } : {}), ...c });
    if (!t.trong && t.nhom !== "lam" && !t.an) { t.nhom = "cd"; t.phan ??= "nang-cao"; }
  }
  return ds;
}

// Trang Cài đặt: bốn phần, mỗi trang một dòng nói nó để làm gì. Thẻ của Giao diện và báo tin (Sao lưu, Dùng từ xa, Cập nhật) cũng có dòng riêng: đọc tên trang mẹ không ai đoán ra chúng ở đó
export function trangTatCa(cacTrang, doi) {
  return (goc) => {
    const ve = () => goc.replaceChildren(...PHAN.map(([ma, ten]) => [ten, cacTrang().filter((t) => (t.trong ? "cua-toi" : t.phan) === ma).sort((a, b) => (a.thu ?? 50) - (b.thu ?? 50))]).filter(([, ds]) => ds.length).map(([ten, ds]) => h("section", { class: "cd-phan" }, h("h2", {}, ten),
      h("ul", { class: "cd-ds" }, ds.map((t) => h("li", {}, h("a", { href: "#/" + t.ma, class: "cd-dong" }, bieu(t.bt, 20), h("span", {}, h("strong", {}, t.ten), h("span", { class: "nho" }, goiDung(t.ta || "").split(/(?<=[.!?])\s/)[0]))),
        !t.trong && nut(laGhim(t.ma) ? "Bỏ khỏi thanh bên" : "Để ở thanh bên", () => { datGhim(t.ma, !laGhim(t.ma)); doi(); ve(); }, { kieu: "nut-chu cd-ghim", "aria-label": `${laGhim(t.ma) ? "Bỏ khỏi" : "Để ở"} thanh bên: ${t.ten}` })))))));
    ve();
  };
}
