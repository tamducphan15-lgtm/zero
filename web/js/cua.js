// Cửa vào: lần đầu đặt tên và mật khẩu, những lần sau đăng nhập.
import { h, oMatKhau, oNhap, bieuMau, baoLoi } from "./dom.js";
import { goi } from "./goi.js";
import { matTrung } from "./linh-vat/mat.js";

export function moCua(lanDau, vao) {
  const o = (t) => h("input", { type: "text", required: true, maxlength: "60", ...t });
  const than = lanDau
    ? [oNhap("Tên của anh chị", o({ name: "ten", autocomplete: "username" }), "Zero sẽ gọi bằng tên này, cũng là tên để đăng nhập."), oNhap("Mật khẩu", oMatKhau({ name: "mat_khau", autocomplete: "new-password", minlength: "4" }), "Ít nhất 4 ký tự."),
      h("details", { class: "nho" }, h("summary", {}, "Đặt tên cho bộ não (không bắt buộc)"), oNhap("Tên bộ não", o({ name: "ten_bo_nao", value: "Bộ não chính" }), "Bộ não là nơi giữ trò chuyện, tài liệu và quy định của riêng anh chị."))]
    : [oNhap("Tên", o({ name: "ten", autocomplete: "username" })), oNhap("Mật khẩu", oMatKhau({ name: "mat_khau", autocomplete: "current-password" }))];
  const oMa = oNhap("Mã sáu số", o({ name: "ma_so", required: false, inputmode: "numeric", autocomplete: "one-time-code", maxlength: "7" }), "Mở ứng dụng xác thực trên điện thoại để xem mã.");
  oMa.hidden = true;
  if (!lanDau) than.push(oMa);
  const form = bieuMau(than, lanDau ? "Bắt đầu" : "Đăng nhập", async (f) => {
    const gui = { ten: f.elements.ten.value.trim(), mat_khau: f.elements.mat_khau.value };
    if (lanDau) gui.ten_bo_nao = f.elements.ten_bo_nao.value.trim() || "Bộ não chính";
    if (!oMa.hidden) gui.ma_so = f.elements.ma_so.value;
    try { vao(await goi("POST", lanDau ? "/lan-dau" : "/dang-nhap", gui)); } catch (e) {
      if (e.ma !== 428) { theo("loi"); throw e; }
      oMa.hidden = false; oMa.querySelector("input").focus(); // mật khẩu đúng rồi, còn thiếu mã
    }
  });
  // Quả trứng nhìn người ta gõ: tới ô mật khẩu thì nhắm mắt, sai thì mếu
  const trung = h("div", { class: "cua-trung" }), doiMat = (tam) => { const m = matTrung(null, { co: 96, tam }); m.classList.add("moi"); trung.replaceChildren(m); };
  let tam = "ranh"; const theo = (moi) => { if (moi !== tam) doiMat(tam = moi); };
  form.addEventListener("focusin", (e) => theo(e.target.name === "mat_khau" && e.target.type === "password" ? "khuya" : "ranh"));
  form.addEventListener("input", (e) => { if (e.target.name !== "mat_khau") theo("ranh"); });
  trung.append(matTrung(null, { co: 96, tam }));
  // Quên mật khẩu: mã sáu số hiện trên màn hình của chính máy chạy Zero, gõ vào đây là đặt được mật khẩu mới
  let dat;
  const quen = !lanDau && h("button", { type: "button", class: "nut-chu cua-quen", onclick: async () => {
    const ten = form.querySelector("[name=ten]").value.trim();
    if (!ten) { form.querySelector("[name=ten]").focus(); return baoLoi({ loi: "Gõ tên của anh chị ở ô trên trước." }); }
    try { await goi("POST", "/quen-mat-khau", { ten }); } catch (e) { return baoLoi(e); }
    const moi = bieuMau([h("p", {}, "Một cửa sổ nhỏ có mã sáu số vừa hiện trên màn hình máy này."), oNhap("Mã sáu số", o({ name: "ma_so", inputmode: "numeric", autocomplete: "one-time-code", maxlength: "7" })), oNhap("Mật khẩu mới", oMatKhau({ name: "moi", autocomplete: "new-password", minlength: "4" }))], "Đặt mật khẩu mới", async (f) => { vao(await goi("POST", "/dat-lai-mat-khau", { ten, ma_so: f.elements.ma_so.value, moi: f.elements.moi.value })); });
    (form.isConnected ? form : dat).replaceWith(moi); dat = moi; quen.textContent = "Lấy mã khác"; moi.querySelector("input").focus();
  } }, "Quên mật khẩu");
  const el = h("main", { class: "cua" }, h("div", { class: "hop-cua" }, h("h1", {}, lanDau ? "Chào anh chị, đặt tên và mật khẩu là xong" : "Chào anh chị, vào nhà thôi"), h("div", {}, trung, form), quen));
  requestAnimationFrame(() => el.querySelector("input")?.focus());
  return el;
}
