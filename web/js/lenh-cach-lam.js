// Gõ / ở ô soạn: cách làm của người dùng, rồi kỹ năng Zero có sẵn, rồi lệnh của Zero. Chọn một dòng rồi viết thêm việc cần làm, hay gửi luôn.
import { thuong } from "./dom.js";
import { lay, phien } from "./goi.js";
import { gop } from "./mang.js";

const nho = new Map(); // trợ lý → cách làm đọc lần trước, để gõ / là thấy ngay

const maTu = (x) => { const phan = x.duong.split("/"), ten = phan.pop(); return thuong(ten === "SKILL.md" ? phan.pop() : ten.slice(0, -3)).replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "") || "cach-lam"; };

function thanhLenh(ds) {
  const da = new Set(gop.lenh.flatMap((l) => [l.ma, l.cu]));
  return ds.map((x) => {
    const goc = maTu(x);
    let ma = goc;
    for (let i = 2; da.has(ma); i++) ma = `${goc}-${i}`;
    da.add(ma);
    return { ma, ten: x.ten, khi: x.khi_nao || x.mang, goi: "việc cần làm", cachLam: x.duong, nhom: x.goi ? "Có sẵn" : "Của tôi", nhanTep: true,
      chay: (soan, chu, tep) => soan.viec.gui(chu.trim() || `Dùng cách làm ${x.ten}.`, tep, { lenh: { ma, cach_lam: x.duong } }) };
  });
}

export const daNap = () => nho.has(phien.boNao);
export const cacLenh = () => [...(nho.get(phien.boNao) || []), ...gop.lenh];
// Câu bắt đầu bằng / đang gọi lệnh nào: { lenh, chu: phần viết thêm }. Nhận cả mã "/soi-lai" lẫn tên "/Soi lại", có dấu hay không
export function lenhTrong(cau) {
  const ma = /^\/([a-z0-9-]+)(?:\s+([\s\S]*))?$/.exec(cau), dung = ma && cacLenh().find((l) => l.ma === ma[1] || l.cu === ma[1]);
  if (dung) return { lenh: dung, chu: ma[2] || "" };
  if (cau[0] !== "/") return null;
  const dau = (l) => new RegExp(`^/\\S+(?:\\s+\\S+){${l.ten.trim().split(/\s+/).length - 1}}(?=\\s|$)`).exec(cau)?.[0];
  const theoTen = cacLenh().filter((l) => l.cachLam && thuong(dau(l) || "").replace(/\s+/g, " ") === "/" + thuong(l.ten)).sort((a, b) => b.ten.length - a.ten.length)[0];
  return theoTen ? { lenh: theoTen, chu: cau.slice(dau(theoTen).length).trim() } : null;
}
// Trả về true khi danh sách vừa đọc xong. Đọc hỏng thì các lệnh của Zero vẫn dùng được
export async function napCachLam() {
  const nao = phien.boNao;
  try {
    const { ds, san } = await lay("/cach-lam-rieng");
    nho.set(nao, thanhLenh([...ds.filter((x) => !x.kiem && !x.tat), ...san.filter((x) => x.goi && (!x.rieng || x.rieng.tat))]));
    return true;
  } catch { return false; }
}
