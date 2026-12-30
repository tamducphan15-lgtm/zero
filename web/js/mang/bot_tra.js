// Bot khách được tra cứu: người quản bot chọn thứ nào, trường nào bot được nói, và xem lại từng lần bot đã tra. Luật ở zero/mang/bot_tra.py.
import { h, bieu, nut, nutHinh, khoiLoi, oNhap, hop, bao, baoLoi, congTac, bieuMau } from "../dom.js";
import { goi, lay } from "../goi.js";
import { dsChonTep } from "../rieng.js";
import { ngayGio } from "../ngay-gio.js";
import { chonO } from "./cong_su.js";

const D = "/bot-tra/";
const KET = { thay: (l) => l.thay.replace(/^- /gm, ""), khong_thay: () => "Không thấy món này", thieu: () => "Khách chưa nhắn đủ mã đơn và 4 số cuối điện thoại", sai: () => "Mã đơn và 4 số cuối không khớp, bot không nói gì về đơn", hong: (l) => `Không tra được: ${l.thay}. Người trực tự kiểm lại` };
export const dongLan = (l) => h("p", {}, h("strong", {}, `Đã tra ${l.ten}${l.hoi ? ": " + l.hoi : ""}. `), KET[l.ket](l));

export async function veTra(o, bot) {
  let r;
  try { r = await lay(D + bot); } catch (e) { return o.replaceChildren(khoiLoi(e)); }
  const doi = async (viec) => { try { r = await viec(); } catch (e) { baoLoi(e); } ve(); };
  function ve() {
    const mo = o.querySelector("details")?.open;
    o.replaceChildren(...[
      h("div", { class: "ud-ten" }, h("h2", {}, "Bot được tra cứu"), nut("Thêm thứ được tra", () => them(bot, r, (moi) => { r = moi; ve(); }), { bt: "them" })),
      h("p", { class: "nho" }, `${r.ds.length ? "" : "Chưa cho bot tra gì. "}Bot chỉ xem đúng những thứ bật ở đây, không sửa, không gửi, không đặt gì thay khách.`),
      r.ds.length > 0 && h("ul", { class: "ds-gan" }, r.ds.map((n) => h("li", {}, h("div", {}, h("strong", {}, n.ten), h("p", { class: "nho" }, [n.tu, n.noi.length && `bot được nói: ${n.noi.join(", ")}`].filter(Boolean).join(", ") || "Món, tổng tiền, giờ hẹn, tình trạng của đơn trong chính cuộc chat đó"), n.vuong && h("p", { class: "nhac" }, bieu("canh_bao", 15), h("span", {}, n.vuong + " Bot đang không tra được."))),
        h("div", { class: "hang bt-nut" }, congTac(n.bat, `Cho bot tra ${n.ten}`, async (b) => { r = await goi("PATCH", `${D}${bot}/${n.ma}`, { bat: b }); }), nutHinh("xoa", `Bỏ ${n.ten}`, () => doi(() => goi("DELETE", `${D}${bot}/${n.ma}`))))))),
      r.lan.length > 0 && h("details", { class: "cong-cu", open: mo }, h("summary", {}, bieu("mui_ten", 16), "Các lần bot đã tra"), h("ul", { class: "ds-gan" }, r.lan.map((l) => h("li", {}, h("div", {}, h("p", { class: "nho" }, `${ngayGio(l.luc)}, ${l.cuoc ? l.khach || "một khách" : "nhắn thử"}`), dongLan(l)), l.cuoc && h("a", { class: "nut-chu", href: "#/khach/" + l.cuoc }, "Mở cuộc chat"))))),
    ].filter(Boolean));
  }
  ve();
}

// ---------- thêm một thứ ----------
function them(bot, r, xong) {
  const than = h("div", { class: "khoi" }), d = hop("Cho bot tra gì?", than);
  const gui = async (t) => { xong(await goi("POST", D + bot, t)); d.close(); bao("Bot tra được từ bây giờ. Nhắn thử cho bot để xem."); };
  const muc = (ten, giai, lam) => h("button", { type: "button", class: "kho-muc bam-duoc", onclick: lam }, h("span", { class: "kho-than" }, h("strong", {}, ten), h("span", { class: "nho" }, giai)));
  const dau = () => than.replaceChildren(...[
    !r.ds.some((n) => n.kieu === "don_minh") && muc("Đơn và lịch của chính khách", "Khách hỏi đơn tới đâu thì bot đọc đơn gắn với đúng cuộc chat đó. Đơn của người khác thì không.", () => gui({ kieu: "don_minh" }).catch(baoLoi)),
    muc("Bảng trong tệp", "Tồn kho, bảng giá đang để trong một tệp Excel hay csv của Zero.", chonBang),
    muc("Tra món ở ứng dụng", "Tồn kho, giá ở phần mềm bán hàng đã nối.", () => chonApp("mon")),
    muc("Tra đơn ở ứng dụng", "Khách nhắn đúng cả mã đơn lẫn 4 số cuối điện thoại trên đơn thì bot mới nói.", () => chonApp("don"))].filter(Boolean));
  const veLai = () => nut("Quay lại", dau, { kieu: "nut-chu" });

  function chonBang() {
    than.replaceChildren(h("p", {}, "Chọn tệp có bảng, hàng đầu là tên cột."), dsChonTep(async (tep) => { try { truong("bang", { tep }, (await goi("POST", `${D}${bot}/xem-thu`, { kieu: "bang", dat: { tep } })).truong, tep.split("/").pop().replace(/\.\w+$/, "")); } catch (e) { baoLoi(e); } }), veLai());
  }

  async function chonApp(kieu) {
    let ds;
    try { ds = await lay(`${D}${bot}/ung-dung`); } catch (e) { return baoLoi(e); }
    if (!ds.length) return than.replaceChildren(h("p", {}, "Chưa có ứng dụng nào đang chạy mà có việc chỉ để xem."), h("div", { class: "hang" }, h("a", { class: "nut", href: "#/ung-dung", onclick: () => d.close() }, "Nối ứng dụng"), veLai()));
    const cho = kieu === "mon" ? ["{mon}", "Tên món khách hỏi"] : ["{ma_don}", "Mã đơn khách nhắn"], app = chonO(ds.map((u) => [u.ma, u.ten]), ds[0].ma), viec = h("select", {}), oTs = h("div", { class: "khoi" });
    const thu = h("input", { type: "text", required: true, autocomplete: "off", placeholder: kieu === "mon" ? "Ví dụ: Áo thun polo" : "Ví dụ: DH1024" }), u = () => ds.find((x) => x.ma === app.value), c = () => u().cong_cu.find((x) => x.ten === viec.value);
    let ts = [];
    const veTs = () => {
      let daDat = false;
      ts = c().tham_so.map((p) => {
        const san = !daDat && (kieu === "mon" ? /q$|query|search|name|keyword|ten|tu_?khoa|product|item|mon/i : /code|order|ma|number|id/i).test(p.ten); if (san) daDat = true;
        const o = chonO([["", "Để trống"], cho, ["dien", "Điền sẵn"]], san ? cho[0] : ""), chu = h("input", { type: "text", hidden: true, "aria-label": "Giá trị điền sẵn của " + p.ten }); o.onchange = () => { chu.hidden = o.value !== "dien"; if (!chu.hidden) chu.focus(); };
        return { ten: p.ten, o, chu, el: oNhap(p.ten + (p.can ? " (bắt buộc)" : ""), h("div", { class: "hang bt-ts" }, o, chu), p.mo_ta) };
      });
      oTs.replaceChildren(...(ts.length ? ts.map((t) => t.el) : [h("p", { class: "nho" }, "Việc này không cần điền gì.")]));
    };
    const veViec = () => { viec.replaceChildren(...u().cong_cu.map((x) => h("option", { value: x.ten }, x.viec))); veTs(); };
    app.onchange = veViec; viec.onchange = veTs; veViec();
    than.replaceChildren(bieuMau([oNhap("Ứng dụng", app), oNhap("Việc để tra", viec, "Chỉ hiện việc chắc chắn là để xem."), oTs, oNhap(kieu === "mon" ? "Thử với một món đang có" : "Thử với một mã đơn đang có", thu, "Zero tra thử một lần để thấy có những ô nào. Kết quả chỉ hiện ở đây.")], "Tra thử", async () => {
      const dat = { ung_dung: app.value, cong_cu: viec.value, tham_so: Object.fromEntries(ts.map((t) => [t.ten, t.o.value === "dien" ? t.chu.value : t.o.value]).filter(([, v]) => v)) };
      truong(kieu, dat, (await goi("POST", `${D}${bot}/xem-thu`, { kieu, dat, thu: thu.value })).truong, `${kieu === "mon" ? "Hàng" : "Đơn"} ở ${u().ten}`);
    }, veLai()));
  }

  // Các ô có trong kết quả: ô nào là tên món hay mã đơn, ô nào bot được nói
  function truong(kieu, dat, ds, tenSan) {
    const chonMot = (nhan, mau, ghi) => { const o = chonO([["", "Chọn"], ...ds.map((t) => [t.o, `${t.o} (${t.mau.slice(0, 24)})`])], ds.find((t) => mau.test(t.o))?.o || ""); return { o, el: oNhap(nhan, o, ghi) }; };
    const dau_ = kieu === "don" ? { o_ma: chonMot("Ô nào là mã đơn", /(^|[._])(code|ma|number|order.?(id|code|no))|mã/i), o_sdt: chonMot("Ô nào là số điện thoại trên đơn", /phone|mobile|sdt|tel|điện thoại/i, "Chỉ để so với 4 số cuối khách nhắn. Bot không bao giờ nói ra.") }
      : { o_ten: chonMot(kieu === "bang" ? "Cột nào là tên món" : "Ô nào là tên món", /name|ten|title|tên|món|hàng/i) };
    const ten = h("input", { type: "text", required: true, maxlength: "60", value: tenSan });
    const dong = ds.map((t) => {
      const tich = h("input", { type: "checkbox", disabled: t.cam, "aria-label": "Bot được nói " + t.o }), goi_ = h("input", { type: "text", maxlength: "40", hidden: true, value: t.o.split(".").pop().replaceAll("_", " "), "aria-label": `Bot gọi ô ${t.o} là` });
      tich.onchange = () => { goi_.hidden = !tich.checked; };
      return { t, tich, goi_, el: h("li", {}, h("label", { class: "o-chon" }, tich, h("span", {}, h("strong", {}, t.o), h("span", { class: "nho bt-mau" }, t.cam ? "Chuyện trong nhà, bot không được nói" : t.mau + (t.kin ? " (thường là chuyện riêng, cân nhắc)" : "")))), goi_) };
    });
    than.replaceChildren(bieuMau([oNhap("Tên để nhớ", ten), Object.values(dau_).map((x) => x.el), h("p", {}, h("strong", {}, "Bot được nói những ô nào? "), "Ô không tích thì bot không hề thấy."), h("ul", { class: "bt-truong" }, dong.map((x) => x.el))], "Cho bot tra", () => gui({
      kieu, ten: ten.value, dat: { ...dat, ...Object.fromEntries(Object.entries(dau_).map(([k, x]) => [k, x.o.value])), noi: dong.filter((x) => x.tich.checked).map((x) => [x.t.o, x.goi_.value]) },
    }), veLai()));
  }
  dau();
}
