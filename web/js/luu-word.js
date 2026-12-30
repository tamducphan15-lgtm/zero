// Nút "Lưu thành Word" dưới câu trả lời. Phần ghi tệp ở zero/mang/luu_word.py.
import { bao, baoLoi, h, NET, nut } from "./dom.js";
import { goi } from "./goi.js";
import { diaTai } from "./tep/xem.js";

NET.luu_word = "M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7ZM14 2v4a2 2 0 0 0 2 2h4M12 18v-6M9 15l3 3 3-3";

// ke(duong): vẽ thẻ của tệp vừa lưu vào chính câu trả lời này
export function nutWord(tin, ke) {
  const b = nut("Word", async () => {
    b.disabled = true;
    try {
      const r = await goi("POST", `/tin/${tin.ma}/word`);
      ke(r.duong);
      bao(`Đã lưu ở mục ${r.viec}.`, { nutThem: ["Tải về", () => h("a", { href: diaTai([r.duong]), download: "" }).click()] });
    } catch (e) { baoLoi(e); }
    b.disabled = false;
  }, { bt: "luu_word", kieu: "nut-chu nut-word", title: "Lưu thành Word", "aria-label": "Lưu thành Word" });
  return b;
}
