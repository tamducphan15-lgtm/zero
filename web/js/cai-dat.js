// Trang Cài đặt: tông màu, mật khẩu, người (chỉ Chủ), đăng xuất.
import { h, nut, oMatKhau, oNhap, congTac, bieuMau, khoiLoi, hoiXoa, bao, baoLoi } from "./dom.js";
import { goi, lay, phien } from "./goi.js";
import { gop } from "./mang.js";

const phan = (ten, ...than) => h("section", { class: "the-kinh khoi" }, h("h2", {}, ten), than);
export async function dangXuat() { try { await goi("POST", "/dang-xuat"); location.reload(); } catch (e) { baoLoi(e); } }

export async function trangCaiDat(goc) {
  const { nguoi } = phien.toi;
  const tong = h("div", { class: "chon-tong", role: "radiogroup", "aria-label": "Tông màu" }, [["toi", "Tối"], ["sang", "Sáng"], ["may", "Theo máy"]].map(([m, ten]) =>
    h("label", {}, h("input", { type: "radio", name: "tong", value: m, checked: (localStorage.getItem("zero.tong") || "toi") === m, onchange: () => window.datTong(m) }), h("span", {}, ten))));
  const doiMk = bieuMau([oNhap("Mật khẩu hiện tại", oMatKhau({ name: "cu", autocomplete: "current-password" })), oNhap("Mật khẩu mới", oMatKhau({ name: "moi", autocomplete: "new-password", minlength: "4" }), "Ít nhất 4 ký tự.")],
    "Đổi mật khẩu", async (f) => { await goi("POST", "/mat-khau", { cu: f.elements.cu.value, moi: f.elements.moi.value }); f.reset(); bao("Đã đổi mật khẩu."); });
  goc.append(phan("Giao diện", tong), ...gop.caiDat.filter((c) => !c.chiChu || nguoi.la_chu).map((c) => phan(c.ten, c.ve())), ...(nguoi.la_chu ? [phanKhoiDong(), phanNguoi()] : []), phan("Mật khẩu", doiMk),
    phan("Tài khoản", h("p", { class: "nho" }, `Đang đăng nhập là ${nguoi.ten}.`), h("div", { class: "hang" }, nut("Đăng xuất", dangXuat, { bt: "ra" }))));
}

function phanKhoiDong() {
  const o = h("div", {});
  const nap = () => lay("/khoi-dong").then((r) => o.replaceChildren(congTac(r.bat, "Mở cùng Windows", (bat) => goi("POST", "/khoi-dong", { bat }))), (e) => o.replaceChildren(khoiLoi(e, nap)));
  nap();
  return phan("Mở cùng Windows", h("div", { class: "ud-dau" }, h("p", { class: "nho" },
    "Zero tắt thì không việc theo lịch nào chạy. Bật lên thì mỗi lần đăng nhập Windows, Zero tự mở ở cửa sổ thu nhỏ, không bật trình duyệt."), o));
}

function phanNguoi() {
  const ds = h("ul", { class: "ds-nguoi" });
  const tenNao = (n) => [].concat(n.bo_nao || n.ten_bo_nao || []).map((b) => b.ten || b).join(", ");
  const dong = (n) => {
    const li = h("li", {}, h("div", {}, h("strong", {}, n.ten), h("p", { class: "nho" }, [n.la_chu && "Chủ", tenNao(n)].filter(Boolean).join(" · "))),
      !n.la_chu && nut("Gỡ", () => hoiXoa(`Gỡ ${n.ten}?`, `${n.ten} sẽ không đăng nhập được nữa. Chat và tệp của ${n.ten} vẫn còn trên máy.`, "Gỡ", async () => { await goi("DELETE", "/nguoi/" + n.ma); li.remove(); }), { kieu: "nut-nguy", "aria-label": "Gỡ " + n.ten }));
    return li;
  };
  const taiLai = () => lay("/nguoi").then((r) => ds.replaceChildren(...r.map(dong)), (e) => ds.replaceChildren(h("li", {}, khoiLoi(e, taiLai))));
  taiLai();
  const them = bieuMau([oNhap("Tên", h("input", { type: "text", name: "ten", required: true, maxlength: "60", autocomplete: "off" }), "Cũng là tên để đăng nhập."), oNhap("Mật khẩu", oMatKhau({ name: "mat_khau", autocomplete: "new-password", minlength: "4" }), "Ít nhất 4 ký tự. Đưa cho người đó, họ tự đổi sau."),
    oNhap("Tên bộ não", h("input", { type: "text", name: "ten_bo_nao", maxlength: "60", placeholder: "Bộ não của người này" }))], "Thêm",
  async (f) => { const g = (k) => f.elements[k].value.trim(); await goi("POST", "/nguoi", { ten: g("ten"), mat_khau: f.elements.mat_khau.value, ten_bo_nao: g("ten_bo_nao") || "Bộ não của " + g("ten") }); bao(`Đã thêm ${g("ten")}.`); f.reset(); f.closest("details").open = false; taiLai(); });
  return phan("Người dùng", h("p", { class: "nho" }, "Mỗi người một bộ não riêng, không thấy chat và bài học của nhau. Muốn nhiều người dùng chung một bộ não thì vào trang ", h("a", { href: "#/bo-nao" }, "Các bộ não"), "."), ds, h("details", { class: "them-nguoi" }, h("summary", { class: "nut" }, "Thêm người"), them));
}
