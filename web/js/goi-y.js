// Màn mở đầu của một cuộc mới: vài việc bấm là có sẵn chữ trong ô soạn, theo ứng dụng đang nối.
import { h, bieu, nut, nutHinh, thuong, bieuMau, oNhap, oMatKhau, hop, bao } from "./dom.js";
import { goi, lay } from "./goi.js";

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

const VUA_XONG = 12 * 36e5; // câu trả lời chưa đọc trong chừng này mili giây thì còn đáng nhắc

// Thẻ chào của lần đầu: Zero dùng được chưa, bắt đầu ở đâu. Đóng lại, hay đã có cuộc nào, là thôi hiện.
function theChao(nguoi, dong) {
  const batDau = "Gõ việc cần nhờ ở ô dưới, hoặc bấm một câu mẫu.", dau = h("p", {}, "Zero đã sẵn sàng. " + batDau);
  const than = nguoi.la_chu ? [dau, h("p", {}, "Muốn Zero đọc lịch, email, sổ bán hàng thì nối ở trang ", h("a", { href: "#/ung-dung" }, "Ứng dụng"), ".")]
    : [dau, h("p", {}, `Đây là Zero của riêng ${nguoi.ten}. Người khác không thấy chat và trí nhớ ở đây, riêng Chủ xem được khi cần.`), h("div", { class: "hang" }, h("p", {}, "Mật khẩu đang dùng do Chủ đặt."), nut("Đổi mật khẩu", hopMatKhau))];
  if (nguoi.la_chu) lay("/model").then(({ may: [m] }) => { dau.textContent = `Zero đã sẵn sàng, đang dùng ${m.chon.find((x) => x.ma && x.ma === m.model)?.ten || m.model || m.ten}. ${batDau}`; }, () => {});
  const o = h("section", { class: "chao-dau", "aria-label": "Bắt đầu" }, than, nutHinh("dong", "Đóng lời chào", () => { dong(); o.remove(); }));
  return o;
}

function hopMatKhau() {
  const cu = oMatKhau({ autocomplete: "current-password" }), moi = oMatKhau({ autocomplete: "new-password", minlength: "4" }), gt = (o) => o.querySelector("input").value;
  const d = hop("Đổi mật khẩu", bieuMau([oNhap("Mật khẩu hiện tại", cu), oNhap("Mật khẩu mới", moi, "Ít nhất 4 ký tự.")], "Đổi mật khẩu", async () => { await goi("POST", "/mat-khau", { cu: gt(cu), moi: gt(moi) }); d.close(); bao("Đã đổi mật khẩu."); }));
  cu.querySelector("input").focus();
}

export async function goiYDau(phien, dien) {
  const { nguoi, claude } = phien.toi; // lấy trước khi đợi: phiên hết giữa chừng thì phien.toi trống
  const [coNoi, cuoc] = await Promise.all([lay("/ket-noi").catch(() => null), lay("/hoi-thoai").catch(() => null)]);
  const khoaChao = "zero.da_chao." + nguoi.ma, dong = () => localStorage.setItem(khoaChao, "1");
  if (cuoc?.length) dong();
  const chao = cuoc && claude?.san_sang && !localStorage.getItem(khoaChao) && theChao(nguoi, dong);
  const cua = cuoc?.filter((c) => !c.viec) || [], doDang = cua.find((c) => c.dang_chay) || cua.find((c) => c.chua_doc && Date.now() - new Date(c.luc) < VUA_XONG);
  const chay = (coNoi || []).filter((k) => k.bat && k.trang_thai === "tot");
  const rieng = [...new Set(chay.map((k) => {
    const chu = thuong(k.ten + " " + k.cong_cu.map((c) => c.ten.replaceAll("_", " ")).join(" "));
    return (THEO_UNG_DUNG.find(([mau]) => mau.test(chu))?.[1] || ((t) => `Trong ${t} hôm nay có gì cần chú ý?`))(k.ten);
  }))].slice(0, 3);
  return h("div", { class: "mo-dau" }, h("h1", {}, `Chào ${nguoi.ten}, làm gì trước?`),
    claude && !claude.san_sang && h("div", { class: "bao loi", role: "alert" }, bieu("canh_bao"), h("div", { class: "bao-than" }, h("p", {}, "Zero chưa trả lời được: " + (claude.loi || "Claude Code chưa sẵn sàng.")))),
    doDang && h("a", { class: "tiep-cuoc", href: "#/tro-chuyen/" + doDang.ma, title: doDang.ten }, bieu("chat"), h("span", {}, doDang.dang_chay ? "Tiếp cuộc đang dở: " : "Có câu trả lời chưa đọc: ", h("strong", {}, doDang.ten))), chao,
    h("ul", { class: "goi-y" }, [...rieng, ...CHUNG].slice(0, 4).map((c) => h("li", {}, h("button", { type: "button", onclick: () => dien(c) }, c)))),
    coNoi && !chay.length && !chao && h("p", { class: "nho" }, "Chưa nối ứng dụng nào. ", h("a", { href: "#/ung-dung" }, "Nối một ứng dụng"), " để Zero làm việc ngay trong lịch, email, phần mềm bán hàng."));
}
