// Trang Việc: việc theo lịch, đặt bằng một câu, xem kết quả, chạy ngay, sửa, tạm tắt, xoá lấy lại được.
import { h, bieu, nut, congTac, khoiLoi, bieuMau, oNhap, bao, baoLoi, lucNao } from "./dom.js";
import { goi, lay } from "./goi.js";
import { veBuoc } from "./chay-buoc.js";

const THU = ["Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ nhật"];
const VI_DU = ["15 phút nữa nhắc tôi gọi lại cho kho", "7 giờ sáng mỗi ngày báo doanh thu hôm qua", "8 giờ thứ Hai hằng tuần tóm tắt việc tuần trước"];
const RA_SAO = { dang: ["Đang làm", ""], xong: ["Xong", "tot"], hong: ["Không làm được", "loi"], dung: ["Đã dừng", ""], cho_lai: ["Chưa được, sẽ thử lại", "cho"], cho_nguoi: ["Đợi anh chị", "cho"] };
const MOT_LAN = ["mot_lan", "lam_ngay"], KHONG_GIO = [...MOT_LAN, "su_kien"];
const xongHan = (v) => !v.bat && MOT_LAN.includes(v.lich.kieu) && v.gan_nhat && !["dang", "cho_nguoi", "cho_lai"].includes(v.gan_nhat.trang_thai);

export async function trangViec(goc, maTim) {
  const oCau = h("textarea", { rows: "2", required: true, maxlength: "4000", placeholder: "Ví dụ: 7 giờ sáng mỗi ngày báo doanh thu hôm qua" });
  oCau.addEventListener("keydown", (e) => { if (e.key === "Enter" && !e.shiftKey && !e.isComposing) { e.preventDefault(); oCau.form.requestSubmit(); } });
  const tao = bieuMau([oNhap("Việc gì, lúc nào?", oCau, "Zero đặt xong sẽ nói lại lần tới là khi nào để anh chị xem đã đúng chưa.")], "Đặt việc", async () => {
    const ht = (await goi("POST", "/hoi-thoai")).ma;
    await goi("POST", `/hoi-thoai/${ht}/tin`, { chu: "Đặt việc theo lịch: " + oCau.value.trim(), tep: [] });
    location.hash = "#/tro-chuyen/" + ht;
  });
  tao.classList.add("the-kinh");
  const ds = h("div", { class: "ds-the" }), dsXong = h("div", { class: "ds-the" }), nhanXong = h("span"), cac = new Map();
  const daXong = h("details", { class: "viec-xong", hidden: true }, h("summary", {}, bieu("mui_ten", 16), nhanXong), dsXong);
  goc.append(h("p", { class: "dan" }, "Những việc Zero tự làm hoặc nhắc đúng giờ. Kết quả hiện ở chuông. Máy tắt lúc tới giờ thì Zero làm bù khi mở lại."), tao, ds, daXong);

  const trong = () => h("div", { class: "trong" }, bieu("viec", 28), h("h2", {}, "Chưa đặt việc nào"), h("p", {}, "Bấm một câu dưới đây để thử, rồi sửa lại theo ý mình."),
    h("div", { class: "hang" }, VI_DU.map((c) => nut(c, () => { oCau.value = c; oCau.focus(); }, { kieu: "nut-vi-du" }))));

  let hen;
  async function nap() {
    clearTimeout(hen);
    if (!goc.isConnected) return;
    if (!document.hidden) {
      try { bay(await lay("/viec")); } catch (e) { if (!cac.size) ds.replaceChildren(khoiLoi(e, nap)); }
    }
    clearTimeout(hen);
    hen = setTimeout(nap, 3000);
  }
  function xep(khung, els) { if (els.length !== khung.children.length || els.some((e, i) => khung.children[i] !== e)) khung.replaceChildren(...els); }
  function bay(co) {
    for (const v of co) cac.has(v.ma) ? cac.get(v.ma).moi(v) : cac.set(v.ma, the(v, nap));
    for (const ma of cac.keys()) if (!co.some((v) => v.ma === ma)) cac.delete(ma);
    const el = (v) => cac.get(v.ma).el, xong = co.filter(xongHan), con = co.filter((v) => !xongHan(v));
    con.length ? xep(ds, con.map(el)) : ds.querySelector(".trong") || ds.replaceChildren(trong());
    xep(dsXong, xong.map(el));
    daXong.hidden = !xong.length;
    nhanXong.textContent = `Đã xong (${xong.length})`;
    if (maTim && cac.has(maTim)) {
      const e = cac.get(maTim).el;
      maTim = null;
      if (dsXong.contains(e)) daXong.open = true;
      e.scrollIntoView({ block: "center" }); e.classList.add("chi-vao");
    }
  }
  await nap();
}

function the(v, nap) {
  const duong = "/viec/" + v.ma, el = h("article", { class: "the-kinh viec" });
  let dangSua = false;
  const lam = (viecLam, noi) => async (e) => {
    const b = e.currentTarget; b.disabled = true;
    try { await viecLam(); if (noi) bao(noi); await nap(); } catch (x) { baoLoi(x); }
    b.disabled = false;
  };
  const vaCap = async (than) => { v = await goi("PATCH", duong, than); ve(); };

  function lanGanNhat() {
    const g = v.gan_nhat;
    if (!g) return null;
    const [ten, mau] = g.cho_bam ? ["Đang chờ anh chị bấm", "cho"] : RA_SAO[g.trang_thai];
    const noi = g.trang_thai === "hong" || g.trang_thai === "cho_lai" ? g.loi : g.chu;
    return h("div", { class: "ket-qua" },
      h("p", { role: "status" }, g.trang_thai === "dang" && !g.cho_bam && h("span", { class: "xoay" }), h("span", { class: "huy " + mau }, ten), " ",
        h("span", { class: "nho" }, `${lucNao(g.luc, true)}${g.tre ? ", chạy trễ" : ""}${g.lai_luc ? `, thử lại lúc ${lucNao(g.lai_luc, true)}` : ""}`)),
      g.cac_buoc.length ? veBuoc(g.cac_buoc, nap) : noi && v.kieu === "lam" && h("p", { class: "ba-dong" }, noi),
      g.hoi_thoai && !g.cac_buoc.length && h("a", { class: "nut-chu", href: `#/tro-chuyen/${g.hoi_thoai}/${g.tin}` }, g.cho_bam ? "Mở để bấm" : "Mở câu trả lời", bieu("mui_ten", 14)));
  }
  function tuGui() {
    if (v.hoi_tu_chay) return h("div", { class: "con-nghi hoi-tu-chay" }, bieu("hoi", 18), h("div", { class: "khoi" }, h("p", {}, h("strong", {}, "Cho việc này tự gửi từ lần sau? "), "Anh chị đã bấm Đồng ý 5 lần liền."),
      h("div", { class: "hang" }, nut("Cho tự gửi", lam(() => vaCap({ tu_chay: true }), "Từ lần sau việc này tự gửi."), { kieu: "nut-xac-nhan" }), nut("Vẫn hỏi trước", lam(() => vaCap({ tu_chay: false }))))));
    if (v.tu_chay) return h("p", { class: "nho hang" }, v.gui_cho === "khach" ? "Đang tự gửi khi đúng câu mẫu." : "Đang tự gửi, không hỏi trước.", nut("Hỏi lại trước khi gửi", lam(() => vaCap({ tu_chay: false })), { kieu: "nut-chu" }));
    if (v.gui_cho === "khach" && !v.mau && v.bam_lien >= 5) return h("p", { class: "nho" }, "Muốn việc này tự gửi cho khách thì bấm Sửa rồi thêm câu mẫu.");
    return null;
  }
  const dangChay = () => v.gan_nhat?.trang_thai === "dang";
  function ve() {
    dangSua = false;
    el.classList.toggle("tat", !v.bat && !xongHan(v));
    el.replaceChildren(...[
      h("div", { class: "ud-dau" }, h("div", {}, h("h2", {}, v.ten), h("p", { class: "viec-lich" }, bieu(v.kieu === "nhac" ? "chuong" : "viec", 15), v.lich_chu)),
        !xongHan(v) && congTac(v.bat, "Bật việc: " + v.ten, (bat) => vaCap({ bat }))),
      v.bat ? !KHONG_GIO.includes(v.lich.kieu) && h("p", {}, "Lần tới: ", h("strong", {}, v.lan_toi_chu)) : !xongHan(v) && h("p", { class: "nho" }, "Đang tạm tắt."),
      h("p", { class: "nho ba-dong", title: v.loi_giao }, v.kieu === "nhac" ? "Câu nhắc: " : "Việc giao: ", v.loi_giao),
      v.qua_telegram && v.kieu === "lam" && h("p", { class: "nho" }, "Báo kết quả qua Telegram."),
      tuGui(), lanGanNhat(),
      h("div", { class: "hang" }, nut("Chạy ngay", lam(() => goi("POST", duong + "/chay")), { bt: "thu_lai", disabled: dangChay() }), nut("Sửa", sua, { bt: "sua" }),
        nut("Xoá", (e) => xoa(e.currentTarget), { bt: "xoa", kieu: "nut-nguy" })),
    ].filter(Boolean));
  }
  async function xoa(b) {
    b.disabled = true;
    try { await goi("DELETE", duong); } catch (e) { b.disabled = false; return baoLoi(e); }
    bao(`Đã xoá việc "${v.ten.slice(0, 40)}".`, { hoanTac: async () => { await goi("POST", duong + "/lay-lai"); await nap(); } });
    nap();
  }
  function sua() {
    dangSua = true;
    const chon = (co, cap) => h("select", {}, cap.map(([ma, ten]) => h("option", { value: ma, selected: ma === co }, ten)));
    const ten = h("input", { type: "text", required: true, maxlength: "120", value: v.ten }), kieu = chon(v.kieu, [["lam", "Zero làm rồi báo kết quả"], ["nhac", "Chỉ nhắc tôi"]]);
    const giao = h("textarea", { rows: "3", required: true, value: v.loi_giao }), gui = chon(v.gui_cho, [["", "Không gửi cho ai"], ["nguoi_nha", "Người nhà, nhân viên"], ["khach", "Khách, người ngoài"]]);
    const mau = h("textarea", { rows: "2", value: v.mau, placeholder: "Chào {tên}, mai {giờ} mình có hẹn nhé." });
    const tg = h("input", { type: "checkbox", checked: v.qua_telegram }), oTg = h("div", { class: "o" }, h("label", { class: "o-chon" }, tg, "Báo kết quả qua Telegram"), h("p", { class: "nho" }, "Không chọn thì kết quả chỉ hiện ở chuông. Cần gắn Telegram ở trang Ứng dụng trước."));
    const oGui = oNhap("Có gửi chữ cho ai khác không", gui);
    const oMau = oNhap("Câu mẫu gửi khách", mau, "Chỗ thay đổi để trong ngoặc { }. Bấm Đồng ý 5 lần liền thì Zero được tự gửi, chỉ khi đúng câu này.");
    const anHien = () => { oGui.hidden = oTg.hidden = kieu.value === "nhac"; oMau.hidden = oGui.hidden || gui.value !== "khach"; };
    kieu.addEventListener("change", anHien); gui.addEventListener("change", anHien); anHien();
    const l = oLich(v.lich);
    el.replaceChildren(bieuMau([oNhap("Tên việc", ten), oNhap("Tới giờ thì", kieu), oNhap("Việc cần làm, hoặc câu nhắc", giao), l.el, oTg, oGui, oMau], "Lưu", async () => {
      const lich = l.doc(), cu = JSON.stringify(v.lich) === JSON.stringify(lich);
      await vaCap({ ten: ten.value, kieu: kieu.value, loi_giao: giao.value, gui_cho: kieu.value === "nhac" ? "khong" : gui.value || "khong", mau: mau.value, qua_telegram: tg.checked, ...(cu ? {} : { lich }) });
      bao(v.lan_toi_chu ? `Đã lưu. Lần tới: ${v.lan_toi_chu}.` : "Đã lưu.");
      nap();
    }, nut("Thôi", ve)));
    ten.focus();
  }
  ve();
  return {
    el,
    moi(m) {
      if (dangSua || el.querySelector(".ket-qua textarea") || JSON.stringify(m) === JSON.stringify(v)) return;
      const o = el.contains(document.activeElement) && document.activeElement.textContent; // vẽ lại mà không làm mất chỗ đang đứng của bàn phím
      v = m; ve();
      if (o) [...el.querySelectorAll("button,a")].find((b) => b.textContent === o)?.focus();
    },
  };
}

const haiSo = (n) => String(n).padStart(2, "0");
const maiSang = () => { const d = new Date(Date.now() + 864e5); return `${d.getFullYear()}-${haiSo(d.getMonth() + 1)}-${haiSo(d.getDate())}T08:00`; };

// Ô chọn lịch: loại nào thì hiện đúng những ô loại đó cần.
function oLich(l) {
  const LOAI = [["mot_lan", "Một lần"], ["ngay", "Mỗi ngày"], ["tuan", "Mỗi tuần"], ["thang", "Mỗi tháng"], ["moi", "Cứ mấy phút một lần"], ["su_kien", "Khi có sự kiện"], ["lam_ngay", "Làm ngay, chạy phía sau"]];
  const kieu = h("select", {}, LOAI.map(([ma, ten]) => h("option", { value: ma, selected: ma === l.kieu }, ten)));
  const luc = h("input", { type: "datetime-local", required: true, value: (l.luc || maiSang()).slice(0, 16) }), gio = h("input", { type: "time", required: true, value: l.gio || "08:00" });
  const so = (v, min, max) => h("input", { type: "number", min, max, required: true, value: String(v) }), ngay = so(l.ngay || 1, "1", "31"), phut = so(l.phut || 60, "5", "44640");
  const thu = THU.map((ten, i) => h("label", { class: "o-thu" }, h("input", { type: "checkbox", value: String(i), checked: (l.thu || [0]).includes(i) }), h("span", {}, ten)));
  const khi = h("input", { type: "text", maxlength: "200", value: l.khi || "", placeholder: "có đơn mới" });
  const oGio = oNhap("Giờ", gio), than = h("div", { class: "khoi" });
  const O = {
    mot_lan: [oNhap("Ngày giờ", luc)], ngay: [oGio], tuan: [h("fieldset", { class: "cac-thu" }, h("legend", {}, "Vào các ngày"), thu), oGio],
    thang: [oNhap("Ngày trong tháng", ngay, "Tháng không có ngày này thì chạy vào ngày cuối tháng."), oGio], moi: [oNhap("Số phút giữa hai lần", phut, "Ít nhất 5 phút.")], su_kien: [oNhap("Khi nào", khi)], lam_ngay: [],
  };
  const DOC = {
    mot_lan: () => ({ luc: l.luc?.slice(0, 16) === luc.value ? l.luc : luc.value }), ngay: () => ({ gio: gio.value }),
    tuan: () => ({ thu: thu.map((x) => x.firstChild).filter((x) => x.checked).map((x) => Number(x.value)), gio: gio.value }),
    thang: () => ({ ngay: Number(ngay.value), gio: gio.value }), moi: () => ({ phut: Number(phut.value) }), su_kien: () => ({ khi: khi.value }), lam_ngay: () => ({}),
  };
  const ve = () => than.replaceChildren(...O[kieu.value]);
  kieu.addEventListener("change", ve); ve();
  return { el: h("div", { class: "khoi" }, oNhap("Lặp lại", kieu), than), doc: () => ({ kieu: kieu.value, ...DOC[kieu.value]() }) };
}
