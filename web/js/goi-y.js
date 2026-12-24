// Màn mở đầu của một cuộc mới: vài việc bấm là có sẵn chữ trong ô soạn, theo ứng dụng đang nối.
import { h, bieu, thuong } from "./dom.js";
import { lay } from "./goi.js";

const THEO_UNG_DUNG = [
  [/\b(lich|calendar|event)/, () => "Tuần này tôi có lịch gì? Chỉ ra chỗ trùng giờ."],
  [/\b(g?mail|outlook|email)/, () => "Hôm nay có email nào cần trả lời? Soạn sẵn câu trả lời cho tôi xem."],
  [/\b(pos|ban hang|don hang|orders?|shop|sale|kiot|sapo|haravan)/, (t) => `Doanh thu tuần này trong ${t} so với tuần trước thế nào, vì sao?`],
  [/\b(ads?|quang cao)\b/, () => "Quảng cáo tuần này tốn bao nhiêu, mẫu nào nên tắt?"],
  [/\b(sheets?|excel|bang tinh)/, (t) => `Đọc bảng mới nhất trong ${t} rồi tóm tắt số đáng chú ý.`],
  [/\b(zalo|telegram|slack|chat|messages?)/, (t) => `Tóm tắt tin nhắn hôm nay trong ${t}, việc nào cần trả lời trước?`],
  [/\b(drive|notion|docs?|tai lieu)/, (t) => `Tìm trong ${t} tài liệu sửa gần đây nhất và tóm tắt.`],
  [/\b(tasks?|todo|viec|jira|trello|asana|linear)/, (t) => `Việc nào trong ${t} sắp tới hạn? Xếp theo thứ tự nên làm.`],
];
const CHUNG = [
  "Đọc tệp tôi gửi, tóm tắt và chỉ ra chỗ cần chú ý.",
  "Lập bảng Excel theo dõi chi tiêu tháng này, có sẵn công thức cộng.",
  "Soạn tin nhắn ngắn, lịch sự để dời lịch hẹn sang ngày khác.",
  "Xếp giúp tôi việc ngày mai từ những điều tôi kể.",
];

export async function goiYDau(phien, dien) {
  const { nguoi, claude } = phien.toi; // lấy trước khi đợi: phiên hết giữa chừng thì phien.toi trống
  const coNoi = await lay("/ket-noi").catch(() => null);
  const chay = (coNoi || []).filter((k) => k.bat && k.trang_thai === "tot");
  const rieng = [...new Set(chay.map((k) => {
    const chu = thuong(k.ten + " " + k.cong_cu.map((c) => c.ten.replaceAll("_", " ")).join(" "));
    return (THEO_UNG_DUNG.find(([mau]) => mau.test(chu))?.[1] || ((t) => `Trong ${t} hôm nay có gì cần chú ý?`))(k.ten);
  }))].slice(0, 3);
  return h("div", { class: "mo-dau" }, h("h1", {}, `Chào ${nguoi.ten}, làm gì trước?`),
    claude && !claude.san_sang && h("div", { class: "bao loi", role: "alert" }, bieu("canh_bao"), h("div", { class: "bao-than" }, h("p", {}, "Zero chưa trả lời được: " + (claude.loi || "Claude Code chưa sẵn sàng.")))),
    h("ul", { class: "goi-y" }, [...rieng, ...CHUNG].slice(0, 4).map((c) => h("li", {}, h("button", { type: "button", onclick: () => dien(c) }, c)))),
    coNoi && !chay.length && h("p", { class: "nho" }, "Chưa nối ứng dụng nào. ", h("a", { href: "#/ung-dung" }, "Dán một ứng dụng vào"), " để Zero làm việc ngay trong lịch, email, phần mềm bán hàng."));
}
