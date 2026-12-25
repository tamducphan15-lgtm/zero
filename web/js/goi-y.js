// Màn chào của một cuộc mới: lời chào trên ô soạn, dưới ô soạn là một hàng viên bấm là có sẵn chữ, theo ứng dụng đang nối.
import { h, bieu, nut, nutHinh, thuong, bieuMau, oNhap, oMatKhau, hop, bao } from "./dom.js";
import { goi, lay } from "./goi.js";

// [chữ trên viên, câu vào ô soạn]
const THEO_UNG_DUNG = [
  [/\b(lich|calendar|event)/, () => ["Lịch tuần này", "Tuần này tôi có lịch gì? Chỉ ra chỗ trùng giờ."]],
  [/\b(g?mail|outlook|email)/, () => ["Email cần trả lời", "Hôm nay có email nào cần trả lời? Soạn sẵn câu trả lời cho tôi xem."]],
  [/\b(pos|ban hang|don hang|orders?|shop|sale|kiot|sapo|haravan)/, (t) => ["Doanh thu tuần này", `Doanh thu tuần này trong ${t} so với tuần trước thế nào, vì sao?`]],
  [/\b(ads?|quang cao)\b/, () => ["Quảng cáo tuần này", "Quảng cáo tuần này tốn bao nhiêu, mẫu nào nên tắt?"]],
  [/\b(sheets?|excel|bang tinh)/, (t) => ["Bảng tính mới nhất", `Đọc bảng mới nhất trong ${t} rồi tóm tắt số đáng chú ý.`]],
  [/\b(zalo|telegram|slack|chat|messages?)/, (t) => ["Tin nhắn hôm nay", `Tóm tắt tin nhắn hôm nay trong ${t}, việc nào cần trả lời trước?`]],
  [/\b(drive|notion|docs?|tai lieu)/, (t) => ["Tài liệu vừa sửa", `Tìm trong ${t} tài liệu sửa gần đây nhất và tóm tắt.`]],
  [/\b(tasks?|todo|viec|jira|trello|asana|linear)/, (t) => ["Việc sắp tới hạn", `Việc nào trong ${t} sắp tới hạn? Xếp theo thứ tự nên làm.`]],
];
const CHUNG = [
  ["Tóm tắt một tệp", "Đọc tệp tôi gửi, tóm tắt và chỉ ra chỗ cần chú ý."],
  ["Lập bảng chi tiêu", "Lập bảng Excel theo dõi chi tiêu tháng này, có sẵn công thức cộng."],
  ["Soạn tin dời hẹn", "Soạn tin nhắn ngắn, lịch sự để dời lịch hẹn sang ngày khác."],
  ["Xếp việc ngày mai", "Xếp giúp tôi việc ngày mai từ những điều tôi kể."],
];

// Thẻ chào của lần đầu: Zero dùng được chưa, bắt đầu ở đâu. Đóng lại, hay đã có cuộc nào, là thôi hiện.
function theChao(nguoi, dong) {
  const batDau = "Gõ việc cần nhờ ở ô trên, hoặc bấm một câu mẫu.", dau = h("p", {}, "Zero đã sẵn sàng. " + batDau);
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

export const loiChao = (nguoi) => h("div", { class: "mo-dau" }, h("h1", {}, `Chào ${nguoi.ten}, làm gì trước?`));

// Những thứ nằm dưới ô soạn, theo thứ tự hiện
export async function goiYDau(phien, dien) {
  const { nguoi, claude } = phien.toi; // lấy trước khi đợi: phiên hết giữa chừng thì phien.toi trống
  const [coNoi, cuoc] = await Promise.all([lay("/ket-noi").catch(() => null), lay("/hoi-thoai").catch(() => null)]);
  const khoaChao = "zero.da_chao." + nguoi.ma, dong = () => localStorage.setItem(khoaChao, "1");
  if (cuoc?.length) dong();
  const chao = cuoc && claude?.san_sang && !localStorage.getItem(khoaChao) && theChao(nguoi, dong);
  const cua = cuoc?.filter((c) => !c.viec) || [], gan = cua.reduce((a, c) => (!a || c.luc > a.luc ? c : a), null), tiep = cua.find((c) => c.dang_chay) || gan; // cuộc ghim đứng đầu danh sách chưa chắc là cuộc mới nhất
  const rieng = (coNoi || []).filter((k) => k.bat && k.trang_thai === "tot").map((k) => {
    const chu = thuong(k.ten + " " + k.cong_cu.map((c) => c.ten.replaceAll("_", " ")).join(" "));
    return (THEO_UNG_DUNG.find(([mau]) => mau.test(chu))?.[1] || ((t) => [`Có gì mới ở ${t}`, `Trong ${t} hôm nay có gì cần chú ý?`]))(k.ten);
  });
  const cau = [...new Map([...rieng, ...CHUNG].map((c) => [c[0], c])).values()].slice(0, tiep ? 3 : 4);
  const [ngan, du] = tiep ? (tiep.dang_chay ? ["Đang dở: ", "Tiếp cuộc đang dở: "] : tiep.chua_doc ? ["Chưa đọc: ", "Có câu trả lời chưa đọc: "] : ["Tiếp: ", "Tiếp cuộc gần nhất: "]) : [];
  return [h("ul", { class: "goi-y" }, tiep && h("li", {}, h("a", { class: "tiep-cuoc", href: "#/tro-chuyen/" + tiep.ma, title: du + tiep.ten, "aria-label": du + tiep.ten }, bieu("chat", 16), h("span", {}, ngan, h("strong", {}, tiep.ten)))), cau.map(([ten, c]) => h("li", {}, h("button", { type: "button", title: c, onclick: () => dien(c) }, ten)))),
    claude && !claude.san_sang && h("div", { class: "bao loi", role: "alert" }, bieu("canh_bao"), h("div", { class: "bao-than" }, h("p", {}, "Zero chưa trả lời được: " + (claude.loi || "Claude Code chưa sẵn sàng.")))), chao].filter(Boolean);
}
