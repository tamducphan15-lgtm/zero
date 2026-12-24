// Cửa vào: lần đầu đặt tên và mật khẩu, những lần sau đăng nhập.
import { h, oMatKhau, oNhap, bieuMau } from "./dom.js";
import { goi } from "./goi.js";

export function moCua(lanDau, vao) {
  const o = (t) => h("input", { type: "text", required: true, maxlength: "60", ...t });
  const than = lanDau
    ? [oNhap("Tên của anh chị", o({ name: "ten", autocomplete: "username" }), "Zero sẽ gọi bằng tên này, cũng là tên để đăng nhập."), oNhap("Mật khẩu", oMatKhau({ name: "mat_khau", autocomplete: "new-password", minlength: "4" }), "Ít nhất 4 ký tự."),
      h("details", { class: "nho" }, h("summary", {}, "Đặt tên cho kho riêng (không bắt buộc)"), oNhap("Tên kho", o({ name: "ten_bo_nao", value: "Bộ não chính" }), "Zero gọi kho này là bộ não: nơi giữ chat, tệp và trí nhớ của riêng anh chị."))]
    : [oNhap("Tên", o({ name: "ten", autocomplete: "username" })), oNhap("Mật khẩu", oMatKhau({ name: "mat_khau", autocomplete: "current-password" }))];
  const oMa = oNhap("Mã sáu số", o({ name: "ma_so", required: false, inputmode: "numeric", autocomplete: "one-time-code", maxlength: "7" }), "Mở ứng dụng xác thực trên điện thoại để xem mã.");
  oMa.hidden = true;
  if (!lanDau) than.push(oMa);
  const form = bieuMau(than, lanDau ? "Bắt đầu" : "Đăng nhập", async (f) => {
    const gui = { ten: f.elements.ten.value.trim(), mat_khau: f.elements.mat_khau.value };
    if (lanDau) gui.ten_bo_nao = f.elements.ten_bo_nao.value.trim() || "Bộ não chính";
    if (!oMa.hidden) gui.ma_so = f.elements.ma_so.value;
    try { vao(await goi("POST", lanDau ? "/lan-dau" : "/dang-nhap", gui)); } catch (e) {
      if (e.ma !== 428) throw e;
      oMa.hidden = false; oMa.querySelector("input").focus(); // mật khẩu đúng rồi, còn thiếu mã
    }
  });
  const el = h("main", { class: "cua" }, h("div", { class: "hop-cua" }, h("div", { class: "hieu" }, "ZERO"), h("h1", {}, lanDau ? "Chào anh chị, đặt tên và mật khẩu là xong" : "Đăng nhập"), form));
  requestAnimationFrame(() => el.querySelector("input")?.focus());
  return el;
}
