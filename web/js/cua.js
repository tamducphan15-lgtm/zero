// Cửa vào: lần đầu đặt tên và mật khẩu, những lần sau đăng nhập.
import { h, oMatKhau, oNhap, bieuMau } from "./dom.js";
import { goi } from "./goi.js";

export function moCua(lanDau, vao) {
  const o = (t) => h("input", { type: "text", required: true, maxlength: "60", ...t });
  const than = lanDau
    ? [oNhap("Tên của anh chị", o({ name: "ten", autocomplete: "username" }), "Zero sẽ gọi bằng tên này, cũng là tên để đăng nhập."), oNhap("Mật khẩu", oMatKhau({ name: "mat_khau", autocomplete: "new-password", minlength: "8" }), "Ít nhất 8 ký tự."),
      h("details", { class: "nho" }, h("summary", {}, "Đổi tên bộ não"), oNhap("Tên bộ não", o({ name: "ten_bo_nao", value: "Bộ não chính" }), "Nơi Zero giữ chat, tệp và bài học của riêng anh chị."))]
    : [oNhap("Tên", o({ name: "ten", autocomplete: "username" })), oNhap("Mật khẩu", oMatKhau({ name: "mat_khau", autocomplete: "current-password" }))];
  const form = bieuMau(than, lanDau ? "Bắt đầu" : "Đăng nhập", async (f) => {
    const gui = { ten: f.elements.ten.value.trim(), mat_khau: f.elements.mat_khau.value };
    if (lanDau) gui.ten_bo_nao = f.elements.ten_bo_nao.value.trim() || "Bộ não chính";
    vao(await goi("POST", lanDau ? "/lan-dau" : "/dang-nhap", gui));
  });
  const el = h("main", { class: "cua" }, h("div", { class: "hop-cua" }, h("div", { class: "hieu" }, "ZERO"), h("h1", {}, lanDau ? "Chào anh chị, đặt tên và mật khẩu là xong" : "Đăng nhập"), form));
  requestAnimationFrame(() => el.querySelector("input")?.focus());
  return el;
}
