// Gõ / ở ô soạn: các cách làm của trợ lý đang mở đứng trước lệnh của Zero. Chọn một cách làm rồi viết thêm việc cần làm, hay gửi luôn.
import { thuong } from "./dom.js";
import { lay, phien } from "./goi.js";
import { gop } from "./mang.js";

const nho = new Map(); // trợ lý → cách làm đọc lần trước, để gõ / là thấy ngay

const maTu = (x) => { const phan = x.duong.split("/"), ten = phan.pop(); return thuong(ten === "SKILL.md" ? phan.pop() : ten.slice(0, -3)).replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "") || "cach-lam"; };

function thanhLenh(ds) {
  const da = new Set(gop.lenh.flatMap((l) => [l.ma, l.cu]));
  return ds.filter((x) => !x.kiem && !x.tat).map((x) => {
    const goc = maTu(x);
    let ma = goc;
    for (let i = 2; da.has(ma); i++) ma = `${goc}-${i}`;
    da.add(ma);
    return { ma, ten: x.ten, khi: x.khi_nao || x.mang, goi: "việc cần làm", cachLam: x.duong, nhanTep: true,
      chay: (soan, chu, tep) => soan.viec.gui(chu.trim() || `Dùng cách làm ${x.ten}.`, tep, { lenh: { ma, cach_lam: x.duong } }) };
  });
}

export const cacLenh = () => [...(nho.get(phien.boNao) || []), ...gop.lenh];
// Trả về true khi danh sách vừa đọc xong. Đọc hỏng thì các lệnh của Zero vẫn dùng được
export async function napCachLam() {
  const nao = phien.boNao;
  try { nho.set(nao, thanhLenh((await lay("/cach-lam-rieng")).ds)); return true; } catch { return false; }
}
