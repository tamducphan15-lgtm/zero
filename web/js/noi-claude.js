// Claude chưa đăng nhập, hay đăng nhập đã hết hạn: chỗ nào báo lỗi đó thì chỗ đó có nút Nối với Claude, nối xong việc đang dở chạy tiếp. Cài và đăng nhập do máy chủ lo (mang/claude_vao.py)
import { h, bieu, nut, hop, baoLoi } from "./dom.js";
import { goi, lay, phien } from "./goi.js";
import { anh } from "./xung-ho.js";

// Lỗi nằm trong sổ chỉ còn là chữ (việc chạy lúc nửa đêm, tin cũ), nên nhận ra nó bằng đúng câu này: CHUA_NOI ở zero/dong_co.py
export const chuaNoi = (chu) => String(chu || "").includes("Zero chưa nối với Claude");

let dangNoi = null; // khoá của nơi vừa bấm nối. Nơi đó vẽ lại (đổi trang rồi quay về) thì theo tiếp, nối xong vẫn chạy đúng việc đang dở

// xong: việc làm tiếp khi nối được. thuLai: thêm nút thử lại mà không nối, cho người đã nối ở chỗ khác. khoa: tên của nơi này, để theo tiếp khi nó vẽ lại
export function noiClaude({ xong, thuLai, khoa = "", sau = "" } = {}) {
  const lai = thuLai && nut("Thử lại", thuLai, { bt: "thu_lai" });
  if (!phien.toi?.nguoi.la_chu) return h("div", { class: "bao loi", role: "alert" }, bieu("canh_bao"), h("div", { class: "bao-than" }, h("p", {}, "Zero chưa trả lời được. Nhờ người quản lý máy mở Zero và nối lại Claude."), lai && h("div", { class: "hang" }, lai)));
  const cau = h("p", { class: "nho", role: "status" }), nutNoi = nut("Nối với Claude", bat, { kieu: "nut-xac-nhan" });
  const o = h("section", { class: "chao-dau noi-claude", "aria-label": "Nối với Claude" }, h("div", { class: "khoi" }, h("h2", {}, "Còn một bước: nối Zero với Claude"),
    h("p", {}, `Zero nghĩ bằng Claude của Anthropic. Bấm nút dưới, trang đăng nhập Claude mở ra, ${anh()} đăng nhập là xong. Cần có gói Claude Pro trở lên. ${sau}`.trim()), cau), h("div", { class: "hang" }, nutNoi, lai));
  async function theo() {
    if (!o.isConnected) return;
    const r = await lay("/claude/dang-nhap").catch(() => null);
    if (!o.isConnected) return;
    if (r?.san_sang) {
      dangNoi = null; phien.toi.claude = { san_sang: true, loi: null };
      return xong ? xong() : o.replaceChildren(h("p", { role: "status" }, "Đã nối với Claude. Làm lại việc vừa rồi là được."));
    }
    if (r && !r.buoc) { dangNoi = null; nutNoi.disabled = false; nutNoi.textContent = "Thử lại"; cau.textContent = r.loi; return; }
    if (r) cau.replaceChildren(r.buoc === "cai" ? "Đang cài Claude vào máy, chừng một phút." : "Đang đợi đăng nhập ở trang vừa mở. ", ...(r.url ? [h("a", { href: r.url, target: "_blank", rel: "noopener" }, "Trang không tự mở thì bấm đây")] : []));
    setTimeout(theo, 1500);
  }
  async function bat() { nutNoi.disabled = true; dangNoi = khoa; try { await goi("POST", "/claude/dang-nhap"); theo(); } catch (e) { nutNoi.disabled = false; dangNoi = null; baoLoi(e); } }
  if (khoa && dangNoi === khoa) { nutNoi.disabled = true; setTimeout(theo); }
  return o;
}

export const hopNoiClaude = () => hop("Nối với Claude", noiClaude());
