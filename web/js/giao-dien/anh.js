// Chọn ảnh riêng (logo, khuôn mặt linh vật): thu nhỏ ngay ở trang rồi mới gửi.
import { h, nut, baoLoi } from "../dom.js";
import { goi } from "../goi.js";

const gd = window.giaoDien;

async function thuNho(tep, vuong) {
  const a = await createImageBitmap(tep).catch(() => { throw { loi: "Không đọc được ảnh này.", cach_sua: "Chọn ảnh PNG, JPG hay WebP." }; });
  const m = Math.min(a.width, a.height), [w, c] = vuong ? [m, m] : [a.width, a.height], ty = Math.min(1, 512 / Math.max(w, c));
  const o = Object.assign(document.createElement("canvas"), { width: Math.max(1, Math.round(w * ty)), height: Math.max(1, Math.round(c * ty)) });
  o.getContext("2d").drawImage(a, (a.width - w) / 2, (a.height - c) / 2, w, c, 0, 0, o.width, o.height);
  return new Promise((r) => o.toBlob(r, "image/webp", 0.9));
}
export const diaChiAnh = (loai) => (gd.dat.anh?.[loai] ? `/api/giao-dien/anh/${loai}?${gd.dat.anh[loai]}` : "");

// vuong: chỉ giữ phần vuông ở giữa
export function chonAnh(loai, nhan, vuong) {
  const tep = h("input", { type: "file", accept: "image/png,image/jpeg,image/webp", hidden: true, "aria-label": nhan, onchange: async () => {
    try { const f = new FormData(); f.append("tep", await thuNho(tep.files[0], vuong), loai + ".webp"); gd.nhan(await goi("POST", "/giao-dien/anh/" + loai, f)); } catch (e) { baoLoi(e); }
  } });
  const bo = async () => { try { gd.nhan(await goi("DELETE", "/giao-dien/anh/" + loai)); } catch (e) { baoLoi(e); } };
  return h("div", { class: "hang" }, tep, nut(diaChiAnh(loai) ? "Đổi ảnh khác" : nhan, () => tep.click()), diaChiAnh(loai) && nut("Bỏ ảnh", bo, { kieu: "nut-chu" }));
}
