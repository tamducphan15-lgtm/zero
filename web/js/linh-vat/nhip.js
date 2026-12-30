// Zero đang làm gì ngay lúc này. Một vòng hỏi dùng chung cho linh vật và âm thanh; không ai nghe thì không hỏi.
import { lay, phien } from "../goi.js";

const nguoiNghe = new Set();
let hen, vuaCu, lan = 0;
export const nhip = { trang_thai: "ranh", buoc: "", dang: 0, can: 0, vua: null, dau: "" };

async function hoi() {
  clearTimeout(hen);
  if (!nguoiNghe.size || !phien.toi) return;
  const nay = ++lan, nao = phien.boNao;
  try {
    const r = await lay("/linh-vat");
    if (nay !== lan || nao !== phien.boNao) return;
    const truoc = { ...nhip };
    Object.assign(nhip, r);
    // Vừa xong: chỉ tính câu xong sau khi trang đã mở
    const xong = vuaCu !== undefined && r.vua && r.vua.ma !== vuaCu ? r.vua.trang_thai : "";
    const moMan = vuaCu === undefined; // vừa mở trang: việc đợi sẵn từ trước thì thanh bên đã nói, không phải chuyện vừa xảy ra
    vuaCu = r.vua?.ma ?? null;
    bao({ truoc, xong, canMoi: !moMan && (r.can > truoc.can || (r.trang_thai === "can" && truoc.trang_thai !== "can")) });
  } catch (e) { if (e.ma === 401) return; }
  if (nay === lan) hen = setTimeout(hoi, document.hidden ? 15000 : nhip.dang ? 1200 : 4000);
}
const bao = (su) => nguoiNghe.forEach((f) => f(nhip, su));

// Trả về hàm thôi nghe
export function nghe(f) { nguoiNghe.add(f); if (nguoiNghe.size === 1) hoi(); return () => nguoiNghe.delete(f); }
// Vừa bấm gửi: đổi nét mặt ngay, rồi mới hỏi máy chủ
export function vuaGui() {
  if (!nguoiNghe.size) return;
  const truoc = { ...nhip };
  Object.assign(nhip, { trang_thai: "nghi", buoc: "Đang nghĩ", dang: nhip.dang || 1 });
  bao({ truoc, xong: "", gui: true });
  lan++; clearTimeout(hen); hen = setTimeout(hoi, 700);
}
document.addEventListener("visibilitychange", () => { if (!document.hidden) hoi(); });
// Khung trang dựng lại khi đăng nhập hay đổi trợ lý: hỏi lại từ đầu
let cua = "";
new MutationObserver(() => {
  const nay = phien.toi ? phien.toi.nguoi.ma + phien.boNao : "";
  if (nay === cua) return;
  cua = nay; vuaCu = undefined; Object.assign(nhip, { trang_thai: "ranh", buoc: "", dang: 0, can: 0, vua: null, dau: "" }); hoi();
}).observe(document.getElementById("goc"), { childList: true });
