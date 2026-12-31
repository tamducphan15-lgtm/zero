// Thư mục tài liệu của các trợ lý nằm ở đâu trên máy: lời mời dời ở màn chào, và hộp xác nhận dùng chung với khối ở Cài đặt (mang/cho_tai_lieu.js).
import { h, bieu, nut, nutHinh, hop, khoiLoi, bao, baoLoi } from "./dom.js";
import { goi, lay, phien } from "./goi.js";

export const NHA = "cai-dat/tai-lieu-cua-zero-nam-o-dau";
export const canhMay = (dv, cho) => h("p", { class: "con-nghi" }, bieu("canh_bao", 16), h("span", {}, h("strong", {}, `Tài liệu sẽ tự tải lên ${dv}. `), `${cho} đang được ${dv} chép lên mạng. Có hồ sơ của khách thì cân nhắc chọn chỗ khác.`));

// Mở thư mục trên máy chạy Zero. Người bấm ngồi ở máy khác thì chỉ nói nó ở đâu
export async function moThuMuc(duong) {
  try { const r = await goi("POST", duong); if (!r.mo) bao(`Thư mục nằm trên máy chạy Zero: ${r.duong}`, { lau: 9000 }); } catch (e) { baoLoi(e); }
}

// cho: thư mục sẽ chứa các trợ lý. dv: dịch vụ đang tự tải chỗ đó lên mạng, trống là không. chon: người dùng vừa tự chọn chỗ này. xong(): đã bắt đầu dời
export function hopDoi({ cho, dv, chon, ten }, xong) {
  const loi = h("div");
  const d = hop("Dời tài liệu ra chỗ dễ thấy", h("div", { class: "khoi" }, h("p", {}, `${ten.length > 1 ? `${ten.length} trợ lý, mỗi trợ lý` : "Trợ lý này có"} một thư mục mang đúng tên: ${ten.join(", ")}.`), h("p", { class: "ctl-duong" }, cho), dv && canhMay(dv, cho),
    h("p", { class: "nho" }, "Zero chép sang, so từng tệp rồi mới đổi chỗ. Bản cũ giữ tới lần mở Zero sau. Trong lúc dời, chưa nhờ các trợ lý này được. Chỉ tài liệu đi, phần mềm và dữ liệu của Zero ở lại. Muốn dời hết thì vào trang Máy này."), loi,
    h("div", { class: "hang cuoi" }, nut("Thôi", () => d.close()), nut(dv ? `Vẫn dời lên ${dv}` : "Dời", async (e) => {
      const b = e.currentTarget; b.disabled = true; loi.replaceChildren();
      try { await goi("POST", "/cho-tai-lieu/doi", { ...(chon && { cho }), ...(dv && { dong_y_len_mang: true }) }); d.close(); await xong(); } catch (x) { loi.replaceChildren(khoiLoi(x)); b.disabled = false; }
    }, { kieu: "nut-xac-nhan" }))));
}

// Màn chào của Chủ, khi còn trợ lý nằm trong thư mục riêng của Zero. Đóng một lần là thôi mời, ở Cài đặt vẫn còn nút
export async function moiDoi() {
  const khoa = "zero.moi_doi." + phien.toi.nguoi.ma;
  if (!phien.toi.nguoi.la_chu || localStorage.getItem(khoa)) return null;
  const r = await lay("/cho-tai-lieu/moi").catch(() => null);
  if (!r?.cu) return null;
  const o = h("section", { class: "chao-dau moi-doi", "aria-label": "Dời tài liệu ra chỗ dễ thấy" }, h("p", {}, "Tài liệu của Zero đang nằm sâu trong máy. Dời ra thư mục mang tên từng trợ lý thì mở bằng File Explorer là thấy, thả tệp vào là trợ lý dùng được."),
    h("div", { class: "hang" }, nut("Dời ra ngoài", async () => {
      try { const x = await lay("/cho-tai-lieu"); hopDoi({ cho: x.cho, dv: x.dam_may, ten: x.tro_ly.filter((t) => t.o === "cu").map((t) => t.ten) }, () => { location.hash = "#/" + NHA; }); } catch (e) { baoLoi(e); }
    }, { bt: "thu_muc" })), nutHinh("dong", "Đóng lời mời", () => { localStorage.setItem(khoa, "1"); o.remove(); }));
  return o;
}
