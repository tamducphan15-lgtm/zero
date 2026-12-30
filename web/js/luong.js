// Theo luồng của một câu trả lời.
import { lay, dongSuKien } from "./goi.js";

const ngu = (ms) => new Promise((r) => setTimeout(r, ms));
const DUA = { nghi: (v, sk) => v.nghi(sk.chu), ghi: (v, sk) => v.ghi(sk), chu: (v, sk) => v.chu(sk.them), chu_moi: (v) => v.chuMoi(), mang: (v, sk) => v.mang(sk.ten, sk.du), buoc: (v, sk) => v.buoc(sk.buoc),
  the: (v, sk) => v.the(sk.the), chu_sua: (v, sk) => v.chuSua(sk.chu) };

// v: thứ taoTinZero trả về. Đứt mạng thì nối lại từ sự kiện cuối; máy chủ mất luồng thì đọc lại tin đã lưu. Trả về tin đã xong, trống là bị bỏ ngang.
export async function theoLuong(cuoc, v, tinHieu, nghe = () => {}) {
  let n = v.tin.tiep?.den ?? -1; // câu mở lại giữa chừng đã mang sẵn trạng thái tới sự kiện này
  for (let lan = 0; !tinHieu.aborted; lan++) {
    try {
      if (lan) {
        await ngu(Math.min(6000, 400 * 2 ** Math.min(lan, 4)));
        const ht = await lay("/hoi-thoai/" + encodeURIComponent(cuoc)), t = ht.tin.find((x) => x.ma === v.tin.ma);
        if (tinHieu.aborted) return null;
        if (t && t.trang_thai !== "dang") { v.xong(t); return t; }
        if (t?.tiep) { v.nap(t, ht.the.filter((x) => x.tin === t.ma)); n = t.tiep.den; } // Zero vừa mở lại thì luồng của nó đếm lại từ đầu
      }
      for await (const sk of dongSuKien(`/tin/${v.tin.ma}/dong?tu=${Math.max(0, n + 1)}`, tinHieu)) {
        if (tinHieu.aborted) return null;
        if (sk.n <= n) continue;
        n = sk.n; lan = 0; v.mat(false);
        if (sk.kieu === "xong") { v.xong(sk.tin); return sk.tin; }
        DUA[sk.kieu]?.(v, sk);
        nghe(sk);
      }
    } catch (e) {
      if (tinHieu.aborted || e.ma === 401) return null;
    }
    v.mat(true);
  }
  return null;
}
