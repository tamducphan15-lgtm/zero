// Câu Zero soạn hộ (bài đăng, tin nhắn, thư) nằm trong khối trích: mỗi khối một nút chép riêng, khỏi bôi đen. Nút chỉ có hình nên không lẫn vào chữ của bài.
import { h, nutHinh, chepChu } from "../dom.js";

// Chạy khi câu trả lời đã viết xong. Khối trích nằm ở phần chữ phía trên, nên đợi thẻ này được đặt vào câu trả lời rồi mới tìm
export function duoiTin(tin) {
  if (!/^\s{0,3}>/m.test(tin.chu || "")) return null;
  const moc = h("span", { hidden: true });
  queueMicrotask(() => {
    for (const k of moc.closest(".tin.zero")?.querySelectorAll(":scope > .van-ban > blockquote:not(:has(> .trich-chep))") || []) {
      const nut = nutHinh("chep", "Chép đoạn này", () => chepChu([...k.children].filter((x) => x !== nut).map((x) => x.innerText).join("\n\n").replace(/\u00a0/g, " ").trim(), nut), { class: "trich-chep" });
      k.append(nut);
    }
  });
  return moc;
}
