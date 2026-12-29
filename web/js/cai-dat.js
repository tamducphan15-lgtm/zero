// Trang Cài đặt (thẻ Chung, Giọng nói, Cập nhật), trang Model, trang Tài khoản. Các mảng góp khối qua `caiDat`.
import { h, nut, thuong, oMatKhau, oNhap, congTac, bieuMau, khoiLoi, hoiXoa, hop, bao, baoLoi } from "./dom.js";
import { goi, lay, phien } from "./goi.js";
import { gop } from "./mang.js";

const maMuc = (ten) => thuong(ten).replace(/[^a-z0-9]+/g, "-");
const phan = (ten, ...than) => h("section", { class: "the-kinh khoi" + (ten === "Model" ? " tren-giay" : ""), "data-muc": maMuc(ten) }, ten === "Model" ? null : h("h2", {}, ten), than); // khối Model đứng một mình dưới thẻ "Chọn model", khỏi nói lại
export async function dangXuat() { try { await goi("POST", "/dang-xuat"); location.reload(); } catch (e) { baoLoi(e); } }

// Khối của mảng nằm ở trang nào. Khối không có tên ở đây thì nằm ở thẻ Chung
const THE = { "Đăng nhập và thiết bị": "nguoi", "Model": "model", "Giọng nói": "giong-noi", "Cập nhật Zero": "cap-nhat" };
const cua = (the) => gop.caiDat.filter((c) => (THE[c.ten] || "cai-dat") === the && (!c.chiChu || phien.toi.nguoi.la_chu));
const xemNgay = (goc, con) => {
  const e = con && goc.querySelector(`[data-muc="${CSS.escape(con)}"]`);
  e?.scrollIntoView({ block: "start" });
  const ten = e?.matches("section") && (e.querySelector("h2") || e); if (ten) ten.tabIndex = -1;
  (ten || e?.querySelector("input:checked") || e?.querySelector("input, select, button"))?.focus({ preventScroll: true }); // tới tận một ô thì đổi được ngay bằng phím, tới một khối thì đứng ở tên khối
};
// Mọi khối tìm được ở Ctrl K. `tu`: những từ khác người ta hay gõ
export function mucCaiDat() {
  const chu = phien.toi.nguoi.la_chu, m = (ten, den, tu = "") => ({ ten, den, tu });
  return [...(chu ? [m("Thêm người", "nguoi/them", "người thân người dùng tài khoản thành viên mật khẩu"), m("Mở cùng Windows", "cai-dat/mo-cung-windows", "khởi động tự mở")] : []), m("Zero gọi tôi là", "nguoi/xung-ho", "xưng hô anh chị cô bạn tên gọi"), m("Đổi mật khẩu", "nguoi/mat-khau", "tài khoản đăng nhập"), ...(chu ? [m("Tự soạn sẵn", "khach/bot", "soạn sẵn câu trả lời cho khách")] : []), m("Tạo bộ não", "bo-nao", "thêm bộ não mới"),
    ...["cai-dat", ...Object.values(THE)].flatMap((the) => cua(the).flatMap((c) => [m(c.ten, `${the}/${maMuc(c.ten)}`, c.tu), ...(c.o || []).map(([ten, tu]) => m(ten, `${the}/${maMuc(ten)}`, tu))]))];
}

// Địa chỉ cũ của khối đã sang trang khác, như #/cai-dat/model, #/model/giong-noi: đưa tới chỗ mới
function sangNha(day, con) {
  const nha = con && Object.values(THE).find((t) => t !== day && cua(t).some((c) => maMuc(c.ten) === con));
  if (nha) location.replace(`#/${nha}/${con}`);
  return nha;
}
// con: mã khối muốn xem ngay, như #/cai-dat/linh-vat
export function trangCaiDat(goc, con) {
  if (sangNha("cai-dat", con)) return;
  const ds = [...cua("cai-dat").map((c) => [c.ten, c.ve]), ...(phien.toi.nguoi.la_chu ? [["Mở cùng Windows", khoiKhoiDong]] : [])];
  goc.append(h("nav", { class: "muc-luc", "aria-label": "Các mục trong trang này" }, ds.map(([ten]) => h("a", { class: "nut-chu", href: "#/cai-dat/" + maMuc(ten) }, ten))), ...ds.map(([ten, ve]) => phan(ten, ve())));
  xemNgay(goc, con);
}
// Trang chỉ gồm các khối của một nhà trong THE
export const trangKhoi = (the) => (goc, con) => { if (sangNha(the, con)) return; goc.append(...cua(the).map((c) => phan(c.ten, c.ve()))); xemNgay(goc, con); };

export function trangNguoi(goc, con) {
  const { nguoi } = phien.toi;
  const doiMk = bieuMau([oNhap("Mật khẩu hiện tại", oMatKhau({ name: "cu", autocomplete: "current-password" })), oNhap("Mật khẩu mới", oMatKhau({ name: "moi", autocomplete: "new-password", minlength: "4" }), "Ít nhất 4 ký tự.")],
    "Đổi mật khẩu", async (f) => { await goi("POST", "/mat-khau", { cu: f.elements.cu.value, moi: f.elements.moi.value }); f.reset(); bao("Đã đổi mật khẩu."); });
  const oGoi = h("input", { type: "text", name: "goi", maxlength: "20", autocomplete: "off", placeholder: "anh chị", value: nguoi.goi || "" });
  const xungHo = bieuMau([oNhap("Zero gọi tôi là", oGoi, "Ví dụ: anh, chị, cô, sếp. Để trống thì Zero gọi là anh chị.")], "Lưu", async () => { const { goi: moi } = await goi("PUT", "/toi", { goi: oGoi.value }); nguoi.goi = oGoi.value = moi; bao(moi ? `Từ giờ Zero gọi là ${moi}.` : "Zero gọi là anh chị như cũ."); });
  goc.append(...[nguoi.la_chu && phanNguoi(con === "them"), phan("Xưng hô", xungHo), phan("Mật khẩu", h("p", { class: "nho" }, `Đang đăng nhập là ${nguoi.ten}.`), doiMk, h("div", { class: "hang" }, nut("Đăng xuất máy này", dangXuat, { bt: "ra" }))), ...cua("nguoi").map((c) => phan(c.ten, c.ve()))].filter(Boolean));
  if (con !== "them") xemNgay(goc, con);
}

function khoiKhoiDong() {
  const o = h("div", {});
  const nap = () => lay("/khoi-dong").then((r) => o.replaceChildren(congTac(r.bat, "Mở cùng Windows", (bat) => goi("POST", "/khoi-dong", { bat }))), (e) => o.replaceChildren(khoiLoi(e, nap)));
  nap();
  return h("div", { class: "ud-dau" }, h("p", { class: "nho" },
    "Zero tắt thì không việc theo lịch nào chạy. Bật lên thì mỗi lần đăng nhập Windows, Zero tự mở và chạy ngầm, không bật trình duyệt."), o);
}

function phanNguoi(moThem) {
  const ds = h("ul", { class: "ds-nguoi" });
  const tenNao = (n) => [].concat(n.bo_nao || n.ten_bo_nao || []).map((b) => b.ten || b).join(", ");
  let moi = new Map(); // ai đang chạy trong thư mục trợ lý, và thư mục đó. Bỏ cùng công tắc khi mọi người đã chuyển sang
  const oMoi = (n) => n.ma && h("label", { class: "hang nho" }, congTac(moi.has(n.ma), "Dùng thư mục trợ lý cho " + n.ten, async (bat) => { await goi("POST", "/tro-ly", { nguoi: n.ma, bat }); await taiLai(); bao(bat ? `${n.ten} chuyển sang cách mới, tính từ câu kế tiếp.` : `${n.ten} về cách cũ. Tài liệu trong thư mục vẫn còn.`); }), h("span", {}, "Thử cách làm việc mới", moi.has(n.ma) && h("span", { class: "nho" }, ". Quy định và tài liệu của cách này nằm ở " + moi.get(n.ma))));
  const dong = (n) => {
    const li = h("li", {}, h("div", {}, h("strong", {}, n.ten), h("p", { class: "nho" }, [n.la_chu && "Chủ", tenNao(n)].filter(Boolean).join(" · ")), oMoi(n)),
      !n.la_chu && nut("Gỡ", () => hoiXoa(`Gỡ ${n.ten}?`, `${n.ten} sẽ không đăng nhập được nữa. Chat và tệp của ${n.ten} vẫn còn trên máy.`, "Gỡ", async () => { await goi("DELETE", "/nguoi/" + n.ma); li.remove(); }), { kieu: "nut-nguy", "aria-label": "Gỡ " + n.ten }));
    return li;
  };
  const NHO = "zero.so_nguoi"; // giữ sẵn đủ số dòng như lần trước, danh sách về không đẩy ô mật khẩu xuống
  for (let i = Math.min(8, +localStorage.getItem(NHO) || 2); i > 0; i--) ds.append(i === 1 ? dong({ ten: phien.toi.nguoi.ten, la_chu: true, bo_nao: "\u00a0" }) : h("li", { style: "visibility:hidden" }, h("div", {}, h("strong", {}, "\u00a0"), h("p", { class: "nho" }, "\u00a0")), nut("\u00a0")));
  const taiLai = () => Promise.all([lay("/nguoi"), lay("/tro-ly")]).then(([r, m]) => { moi = new Map(m.map((x) => [x.nguoi, x.thu_muc])); localStorage.setItem(NHO, r.length); ds.replaceChildren(...r.map(dong)); }, (e) => ds.replaceChildren(h("li", {}, khoiLoi(e, taiLai))));
  taiLai();
  // Cho vào chung là cho người khác xem chuyện của tiệm nên mặc định tắt, và nói rõ bộ não nào, ai đang xem được
  const nao = phien.toi.bo_nao.find((b) => b.ma === phien.boNao);
  function oChung() {
    const ghi = h("p", { class: "nho" }, "Mở Zero là vào đây trước. Người này xem được khách, đơn, tệp và Wiki ở đây.");
    lay("/bo-nao").then((r) => { const ai = r.ds.find((b) => b.ma === nao.ma)?.nguoi || []; ghi.append(` Đang có ${ai.length} người xem được: ${ai.map((x) => x.ten).join(", ")}.`); }, () => {});
    return h("div", { class: "o dung-chung" }, h("div", { class: "hang" }, h("span", {}, "Cho dùng chung ", h("strong", {}, nao.ten)), congTac(false, "Cho dùng chung " + nao.ten, () => {})), ghi);
  }
  const mau = () => bieuMau([oNhap("Tên", h("input", { type: "text", name: "ten", required: true, maxlength: "60", autocomplete: "off" }), "Cũng là tên để đăng nhập."), oNhap("Mật khẩu", oMatKhau({ name: "mat_khau", autocomplete: "new-password", minlength: "4" }), "Ít nhất 4 ký tự. Đưa cho người đó, họ tự đổi sau."),
    oNhap("Tên bộ não", h("input", { type: "text", name: "ten_bo_nao", maxlength: "60", placeholder: "Bộ não của người này" }), "Chỗ riêng của người này."), oChung()], "Thêm",
  async (f) => { const g = (k) => f.elements[k].value.trim(); await goi("POST", "/nguoi", { ten: g("ten"), mat_khau: f.elements.mat_khau.value, ten_bo_nao: g("ten_bo_nao") || "Bộ não của " + g("ten"), dung_chung: f.querySelector(".cong-tac").checked ? nao.ma : null }); bao(`Đã thêm ${g("ten")}. Đưa ${g("ten")} tên đăng nhập và mật khẩu vừa đặt.`, { nutThem: ["Cho vào từ máy khác", () => { location.hash = "#/tu-xa"; }] }); f.closest("dialog").close(); taiLai(); });
  const them = () => { const d = hop("Thêm người", mau()); d.querySelector("form input").focus(); d.addEventListener("close", () => { if (location.hash === "#/nguoi/them") history.replaceState(history.state, "", "#/nguoi"); }); }; // trả địa chỉ về để lần sau Ctrl K "Thêm người" lại mở được
  if (moThem) setTimeout(them);
  return phan("Người dùng", h("p", { class: "nho" }, "Mỗi người một bộ não riêng, không thấy trò chuyện và quy định của nhau. Muốn nhiều người dùng chung một bộ não thì vào trang ", h("a", { href: "#/bo-nao" }, "Các bộ não"), "."), ds, h("div", { class: "hang" }, nut("Thêm người", them, { bt: "them" })));
}
