// Bot khách được tra ở ứng dụng nào: người quản lý chọn một việc đọc, thử bằng câu mẫu, chọn trường bot được biết, rồi mới lưu. Luật ở zero/mang/tra_khach.py.
import { h, bieu, nut, nutHinh, khoiLoi, oNhap, hop, bao, baoLoi, congTac, bieuMau } from "../dom.js";
import { goi, lay } from "../goi.js";
import { ngayGio } from "../ngay-gio.js";
import { chonO, bam } from "./model_cuoc.js";

const KIN = { gia_von: "Giống giá vốn hay chuyện trong nhà", nguoi: "Thông tin của một người", ghi_chu: "Ghi chú, có khi do người lạ gõ vào", mat_ma: "Mật mã, không bao giờ cho bot biết" };
const KET = { thay: "Bot đã nhận", khong: "Không có, hay không khớp khách này", thieu: "Khách chưa nhắn đủ mã đơn và số điện thoại", khoa: "Sai quá ba lần trong một giờ, thôi tra", hong: "Chưa tra được" };
const TU = { bot: "Bot điền theo lời khách", co_dinh: "Luôn là", khach: "Số điện thoại của khách, Zero điền", "": "Để trống" };

// Chữ bot nhận là một bảng gạch đứng, bày lại thành bảng thật cho người đọc. Không phải bảng thì là một câu
function bangChu(chu) {
  const dong = chu.split("\n"), o = (d) => d.slice(2, -2).split(" | ");
  if (!chu.startsWith("| ")) return h("p", { class: "tk-chu" }, chu);
  const hang = dong.slice(2).filter((d) => d.startsWith("| "));
  return h("div", { class: "tk-chu" }, h("table", {}, h("thead", {}, h("tr", {}, o(dong[0]).map((x) => h("th", {}, x)))), h("tbody", {}, hang.map((d) => h("tr", {}, o(d).map((x) => h("td", {}, x)))))), dong.at(-1).startsWith("(") && h("p", { class: "nho" }, dong.at(-1)));
}

export async function veTra(o, bot) {
  const D = "/tra-khach/" + bot;
  let r;
  const ve = () => o.replaceChildren(...[
    h("div", { class: "ud-ten" }, h("h2", {}, "Được tra ở ứng dụng nào"), r.ung_dung.some((u) => u.viec.length) && nut("Thêm việc tra", () => soan(D, r, null, nhan), { bt: "them" })),
    h("p", { class: "nho" }, `${r.ds.length ? "" : "Chưa bật việc nào. "}Bot chỉ đọc, chỉ những việc bật ở đây.`),
    !r.ung_dung.length && h("p", {}, "Trợ lý này chưa nối ứng dụng nào. ", h("a", { href: "#/ung-dung" }, "Nối phần mềm bán hàng")),
    r.ung_dung.length > 0 && !r.ung_dung.some((u) => u.viec.length) && h("p", {}, "Ứng dụng đang nối không có việc nào chắc chắn chỉ để đọc."),
    r.ds.length > 0 && h("ul", { class: "ds-gan" }, r.ds.map(dong)),
    r.lan.length > 0 && h("details", { class: "cong-cu" }, h("summary", {}, bieu("mui_ten", 16), "Các lần đã tra"), h("ul", { class: "ds-gan" }, r.lan.map(lan)))].filter(Boolean));
  const nhan = (moi) => { r = moi; ve(); };
  const dong = (v) => h("li", {}, h("div", {}, h("strong", {}, v.ten), h("p", { class: "nho" }, `${v.ung_dung || "Ứng dụng đã gỡ"}. Bot biết: ${v.ra.join(", ")}.${v.dat.cua_khach ? " Chỉ đơn của chính khách đang nhắn." : ""}`), v.vuong && h("p", { class: "nhac" }, bieu("canh_bao", 15), h("span", {}, v.vuong))),
    h("div", { class: "hang tk-nut" }, congTac(v.bat, "Cho bot tra " + v.ten, async (bat) => { r = await goi("PATCH", `${D}/${v.ma}`, { bat }); }), nutHinh("sua", "Sửa " + v.ten, () => soan(D, r, v, nhan)), nutHinh("xoa", "Bỏ " + v.ten, bam(async () => nhan(await goi("DELETE", `${D}/${v.ma}`))))));
  const lan = (l) => h("li", {}, h("div", {}, h("p", { class: "nho" }, `${ngayGio(l.luc)}, ${l.cuoc ? l.khach || "một khách" : "nhắn thử"}`), h("p", {}, h("strong", {}, `${l.viec} ở ${l.ung_dung}. `), `${l.hoi ? l.hoi + ". " : ""}${KET[l.ket]}.`), l.thay && bangChu(l.thay)), l.cuoc && h("a", { class: "nut-chu", href: "#/khach/" + l.cuoc }, "Mở cuộc chat"));
  try { nhan(await lay(D)); } catch (e) { o.replaceChildren(khoiLoi(e)); }
}

function soan(D, r, cu, xong) {
  const ung = r.ung_dung.filter((u) => u.viec.length), app = chonO(ung.map((u) => [u.ma, u.ten]), cu?.ket_noi), viec = h("select", {});
  const oKhongKe = h("p", { class: "nho" }), oTs = h("div", { class: "khoi" }), oKq = h("div", { class: "khoi" }), oSdt = h("input", { type: "tel", autocomplete: "off", required: true });
  const u = () => ung.find((x) => x.ma === app.value), v = () => u().viec.find((x) => x.ten === viec.value);
  let ts = [];
  const veTs = () => {
    let coBot = false;
    const san = cu && cu.ket_noi === app.value && cu.cong_cu === viec.value ? cu.dat.tham_so : null;
    ts = v().tham_so.map((t) => {
      const laSo = v().ve_nguoi && /phone|mobile|sdt|tel|contactnumber/i.test(t.ten), doan = laSo ? "khach" : (t.can || v().tham_so.length === 1) && !coBot ? "bot" : t.can ? "co_dinh" : "";
      const tu = san ? san[t.ten]?.tu || "" : doan;
      coBot ||= tu === "bot";
      const o = chonO(Object.entries(TU).filter(([k]) => (k || !t.can) && (k !== "khach" || v().ve_nguoi)), tu), chu = { required: true, autocomplete: "off", "aria-label": "Giá trị của " + t.nhan };
      const gia = t.chon.length ? h("select", chu, t.chon.map((c) => h("option", { value: c, selected: c === san?.[t.ten]?.gia }, c))) : h("input", { type: "text", ...chu, value: san?.[t.ten]?.gia || "" });
      const mau = h("input", { type: "text", required: true, autocomplete: "off", "aria-label": "Thử với " + t.nhan, placeholder: v().ve_nguoi ? "Thử với, ví dụ DH1024" : "Thử với, ví dụ Áo len" });
      const doi = () => { for (const [x, k] of [[gia, "co_dinh"], [mau, "bot"]]) { x.hidden = o.value !== k; x.disabled = x.hidden; } };
      o.onchange = doi; doi();
      return { ten: t.ten, o, gia, mau, el: oNhap(t.nhan[0].toUpperCase() + t.nhan.slice(1), h("div", { class: "tk-ts" }, o, gia, mau), t.mo_ta) };
    });
    oTs.replaceChildren(...ts.map((t) => t.el), ...(v().ve_nguoi ? [oNhap("Số điện thoại trên đơn đó", oSdt, "Để thử như chính khách nhắn. Zero không lưu số này.")] : []));
    oKq.replaceChildren();
  };
  const veViec = () => {
    viec.replaceChildren(...u().viec.map((x) => h("option", { value: x.ten, selected: x.ten === cu?.cong_cu }, x.nhan)));
    oKhongKe.textContent = u().khong_ke ? `${u().khong_ke} việc khác không kê ở đây vì ghi được, hay không chắc là chỉ đọc.` : "";
    veTs();
  };
  app.onchange = veViec; viec.onchange = veTs;
  const than = () => ({ ket_noi: app.value, cong_cu: viec.value, sdt: v().ve_nguoi ? oSdt.value : "", tham_so: Object.fromEntries(ts.filter((t) => t.o.value).map((t) => [t.ten, { tu: t.o.value, ...(t.o.value === "co_dinh" ? { gia: t.gia.value } : {}) }])), mau: Object.fromEntries(ts.filter((t) => t.o.value === "bot").map((t) => [t.ten, t.mau.value])) });

  // Đã có kết quả thử: chọn trường, xem đúng chữ bot nhận, rồi lưu
  function veKq(gui, k) {
    const nhan = h("div", { role: "region", "aria-label": "Bot sẽ nhận được", tabindex: "0", class: "tk-nhan" }, bangChu(k.nhan)), ten = h("input", { type: "text", required: true, maxlength: "60", value: cu?.ten || "", placeholder: v().ve_nguoi ? "Tình trạng đơn" : "Tồn kho" });
    const o = k.truong.map((t) => ({ t, tich: h("input", { type: "checkbox", checked: k.ra.includes(t.o), disabled: t.cam, "aria-label": "Cho bot biết " + t.ten }) }));
    const khop = k.khop && Object.fromEntries(["so", "ma"].map((x) => [x, chonO(k.chon_khop[x].map((c) => [c, k.truong.find((t) => t.o === c).ten]), k.khop[x])]));
    const chon = () => ({ ra: o.filter((x) => x.tich.checked).map((x) => x.t.o), ...(khop ? { khop: { so: khop.so.value, ma: khop.ma.value } } : {}) });
    let lan = 0;
    const xem = async () => { const so = ++lan; try { const m = await goi("POST", D + "/thu", { ...gui, ...chon() }); if (so === lan) nhan.replaceChildren(bangChu(m.nhan || "Chưa chọn trường nào.")); } catch (e) { if (so === lan) baoLoi(e); } };
    for (const x of [...o.map((x) => x.tich), ...(khop ? Object.values(khop) : [])]) x.onchange = xem;
    oKq.replaceChildren(bieuMau([
      khop && h("p", {}, "Đây là chuyện của từng người nên bot chỉ nhận đơn của chính khách đang nhắn: khách phải nhắn đúng cả mã đơn lẫn số điện thoại trên đơn. Không khớp thì bot nghe như không có đơn đó."),
      khop && oNhap("Số điện thoại trên đơn là ô", khop.so), khop && oNhap("Mã đơn là ô", khop.ma),
      h("fieldset", { class: "tk-truong" }, h("legend", {}, "Bot được biết"), h("p", { class: "nho" }, "Ô không tích thì không tới bot."), o.map(({ t, tich }) => h("label", { class: "o-chon" }, tich, h("span", {}, t.ten, h("span", { class: "nho" }, t.mau), t.kin && h("span", { class: "nho tk-kin" }, t.cam && t.kin === "nguoi" ? "Thông tin của một người, không cho bot biết ở việc này" : KIN[t.kin]))))),
      h("div", {}, h("h3", {}, "Bot sẽ nhận được"), nhan), oNhap("Tên để nhớ", ten)].filter(Boolean),
    "Lưu và bật", async () => { xong(await goi("POST", D, { ...gui, ...chon(), ten: ten.value, ma: cu?.ma })); d.close(); bao("Bot tra được từ câu kế tiếp. Nhắn thử ở trên để xem."); }));
    oKq.querySelector("fieldset").scrollIntoView({ block: "nearest" });
  }
  const thu = bieuMau([oNhap("Ứng dụng", app), oNhap("Việc để tra", viec), oKhongKe, oTs], "Thử", async () => {
    const gui = than(), giu = cu && cu.ket_noi === gui.ket_noi && cu.cong_cu === gui.cong_cu ? { ra: cu.dat.ra, ...(cu.dat.khop ? { khop: cu.dat.khop } : {}) } : {};
    veKq(gui, await goi("POST", D + "/thu", { ...gui, ...giu }));
  });
  thu.addEventListener("input", () => oKq.replaceChildren()); // đổi cách gọi thì kết quả thử cũ không còn đúng
  const d = hop(cu ? "Sửa " + cu.ten : "Cho bot tra gì?", thu, oKq);
  veViec();
}
