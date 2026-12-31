// Nút "Kiểm tra kết nối" và dòng kết quả dưới từng ứng dụng. Máy đọc thử một việc chỉ xem, xem zero/mang/kiem_ung_dung.py
import { h, nut, hop, bieuMau, baoLoi, bao } from "./dom.js";
import { goi, lay } from "./goi.js";
import { ngayGio } from "./ngay-gio.js";
import { sangCuocMoi } from "./cuoc-moi.js";

const KQ = {
  duoc: ["Dùng được", "tot"], dang_nhap: ["Phải đăng nhập lại", "loi"], het_luot: ["Hết lượt tạm thời", "cho", "Hãng tự mở lại sau, thường là hôm sau."], thieu_quyen: ["Thiếu quyền", "loi", "Đăng nhập lại rồi cho phép đủ mục hãng hỏi."],
  khong_noi: ["Không nối được", "loi", "Hãng đang bận hoặc mất mạng."], chua_ro: ["Nối được", "", "Chưa có gì để Zero đọc thử. Nhờ một việc cần tới nó là biết chắc."],
};

export function nutKiem(so, xong) {
  return nut("Kiểm tra kết nối", () => {
    const n = so();
    if (!n) return bao("Chưa có ứng dụng nào đang bật.");
    const d = hop("Kiểm tra kết nối", bieuMau([h("p", {}, `Zero đọc thử một mục ở ${n === 1 ? "ứng dụng đang bật" : `cả ${n} ứng dụng đang bật`}. Chỉ đọc rồi bỏ, không gửi, không sửa gì.`)], "Kiểm ngay", async (f) => {
      const b = f.querySelector("[type=submit]"); b.replaceChildren(h("span", { class: "xoay" }), "Đang kiểm");
      try { await goi("POST", "/ung-dung/kiem"); await xong(); d.close(); } finally { b.textContent = "Kiểm ngay"; }
    }, nut("Thôi", () => d.close())));
  }, { bt: "thu_lai" });
}

export async function napKiem(noi) {
  try { const kq = await lay("/ung-dung/kiem"); for (const { k, the } of noi) if (kq[k.ma]) the.datKiem(kq[k.ma]); } catch (e) { baoLoi(e); }
}

// Mỗi tài khoản một dòng. sua(e): cách sửa của chính ứng dụng; ứng dụng nằm trong một cổng thì nhờ Zero lấy đường đăng nhập của cổng đó
export const dongKiem = (k, ds, sua) => h("ul", { class: "uc-kiem", "aria-label": `Kết quả kiểm ${k.ten}` }, ds.map((x) => {
  const [chu, kieu, them] = KQ[x.kq], ten = [x.ten, x.tai_khoan].filter(Boolean).join(", ");
  const nutSua = !["dang_nhap", "thieu_quyen"].includes(x.kq) ? null : x.ten ? nut("Đăng nhập lại", () => sangCuocMoi(`Đăng nhập lại ${ten} trong ${k.ten} giúp tôi.`), { "aria-label": `Đăng nhập lại ${ten}` })
    : !k.hong && nut("Đăng nhập lại", sua); // đang hỏng thì nút sửa đã nằm trên dòng của ứng dụng
  return h("li", {}, h("span", { class: "uc-kiem-chu" }, ten && h("strong", {}, ten), h("span", { class: ("huy " + kieu).trim() }, chu), h("span", { class: "nho" }, `Kiểm ${ngayGio(x.luc, { gon: true }).toLowerCase()}`), them && h("span", { class: "nho" }, them)), nutSua);
}));
