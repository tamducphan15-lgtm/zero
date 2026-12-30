// Trang Việc: mọi thứ chạy phía sau ở một chỗ. Cần anh chị quyết gì, đang chạy gì, sắp tới gì, nên làm gì, đã xong gì.
import { h, conTrong, bieu, nut, khoiLoi, bieuMau, oNhap, bao, baoLoi, baoLau, gonTen, escDong, khungDs, thuong } from "./dom.js";
import { goi, lay, phien, laQuanLy } from "./goi.js";
import { veBuoc, quyet } from "./chay-buoc.js";
import { veThe } from "./tin.js";
import { baoLuon } from "./quyen-ung-dung.js";
import { nutSuaHong, khoiNho } from "./the-ung-dung.js";
import { veVao, nutTep } from "./markdown.js";
import { troi, khoaBam } from "./troi.js";
import { anh, Anh } from "./xung-ho.js";
import { laMoi } from "./mang-viec.js";
import { ngayGio } from "./ngay-gio.js";

const THU = ["Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ nhật"];
const RA_SAO = { dang: ["Đang làm", ""], xong: ["Xong", "tot"], hong: ["Chưa làm được", "loi"], chua_lam: ["Chưa làm", "cho"], dung: ["Đã dừng", ""], cho_lai: ["Chưa được, sẽ thử lại", "cho"], get cho_nguoi() { return [`Đợi ${anh()}`, "cho"]; } };
const CHE_DO = { tat: ["Tắt", "Việc nền và việc theo lịch nằm đợi. Trò chuyện, lời nhắc vẫn chạy."], quan_sat: ["Chỉ xem", "Tới giờ thì Zero chỉ xem và gợi ý, không tự làm."], chay: ["Tự làm", "Tới giờ là làm. Gửi cho người ngoài thì vẫn hỏi trước."] };
const QUYEN = { doc: ["Chỉ đọc", "Không ghi tệp, không gửi, không sửa gì."], de_xuat: ["Đề xuất", "Làm được, nhưng gửi hay đổi gì ở ngoài cũng luôn hỏi trước."], get toan_quyen() { return ["Toàn quyền", laMoi() ? "Làm trọn việc được giao. Người trong nhà thì gửi luôn, người ngoài thì hỏi trước." : "Làm trọn việc được giao. Lỡ cần gửi ra ngoài thì vẫn hỏi trước."]; } };
const guiRa = () => `Việc có gửi ra ngoài: 5 lần đầu Zero soạn, ${anh()} bấm gửi. Đủ 5 lần liền Zero mới hỏi có cho tự gửi không.`;
const MOT_LAN = ["mot_lan", "lam_ngay"], DANG = ["dang", "cho_lai"];
const xongHan = (v) => !v.bat && MOT_LAN.includes(v.lich.kieu) && v.gan_nhat;
const dangChay = (v) => DANG.includes(v.gan_nhat?.trang_thai);
const vuaGiao = (v) => v.lich.kieu === "lam_ngay" && v.bat && !v.gan_nhat && !v.dang_doi; // vừa bấm làm ngay, vài giây nữa mới bắt đầu
const XEM_DU = "Xem đủ trong Trò chuyện";
const veChu = (chu) => { const o = h("div", { class: "van-ban bv-chu" }); veVao(o, chu); return o; };
const mo = (ht, tin, chu) => ht && h("a", { class: "nut-chu", href: `#/tro-chuyen/${ht}${tin ? "/" + tin : ""}` }, chu, bieu("mui_ten", 14));
// Trọn thứ cần đọc trước khi bấm, ngay trong thẻ: cao chừng 12 dòng rồi cuộn, dài hơn thì có nút mở hết.
function docTaiCho(d) {
  const chu = veChu(d.chu), khung = h("div", { class: "bv-doc", tabindex: "0", role: "region", "aria-label": d.ten || "Kết quả" }, chu);
  const het = nut("Mở hết", () => { const mo_ = khung.classList.toggle("het"); het.textContent = mo_ ? "Thu lại" : "Mở hết"; }, { kieu: "nut-chu", hidden: true });
  new ResizeObserver(() => { if (!khung.classList.contains("het")) het.hidden = khung.scrollHeight <= khung.clientHeight + 4; }).observe(khung);
  return h("div", { class: "ket-qua" }, d.ten && h("p", { class: "nho" }, "Kết quả bước ", d.ten), khung, d.tep?.length > 0 && h("div", { class: "hang" }, h("span", { class: "nho" }, "Tệp đã ghi:"), d.tep.map((t) => nutTep(t))),
    h("div", { class: "hang" }, het, mo(d.hoi_thoai, d.tin, "Mở trong Trò chuyện")));
}
// Đọc lại lịch thành một câu nói, để hiểu sai thì thấy ngay: "Mỗi tuần thứ Hai, thứ Tư, thứ Sáu lúc 06:30"
const thuCua = (l) => (l.thu.length > 2 && l.thu.at(-1) - l.thu[0] === l.thu.length - 1 ? [l.thu[0], l.thu.at(-1)] : l.thu).map((t) => THU[t].replace("Thứ", "thứ"));
const noiLich = (l, chu) => l.kieu === "ngay" ? `Mỗi ngày lúc ${l.gio}` : l.kieu === "tuan" ? `Mỗi tuần ${thuCua(l).join(l.thu.length > 2 && thuCua(l).length === 2 ? " tới " : ", ")} lúc ${l.gio}` : l.kieu === "thang" ? `Mỗi tháng ngày ${l.ngay} lúc ${l.gio}` : chu;
const lichChu = (v) => (v.lich.kieu === "mot_lan" && v.lich.luc ? "Một lần, " + ngayGio(v.lich.luc) : v.lich_chu);
export const tenTeam = (t, dau = "Team") => (/^team\s/i.test(t) ? t : `${dau} ${t}`); // tên đã mở đầu bằng "Team" thì không gọi "Team Team"
const huy = (tt) => h("span", { class: "huy " + RA_SAO[tt][1] }, RA_SAO[tt][0]);
// Bấm là khoá nút tới khi xong, rồi nạp lại trang.
const lam = (nap, viec, noi) => async (e) => {
  const b = e.currentTarget; b.disabled = true;
  try { await viec(); if (noi) bao(noi); await nap(); } catch (x) { baoLoi(x); }
  b.disabled = false;
};

export async function trangViec(goc, maTim) {
  let r, hen, dem, lanNap = 0, demCu = "", loc = "", vaoCan = maTim === "can"; // #/viec/can: tới từ dòng "5 cần anh chị" ở thanh trên
  if (vaoCan) maTim = null;
  const tim = h("input", { type: "search", placeholder: "Tìm việc", "aria-label": "Tìm việc", oninput: () => khung.chon("") }); // gõ là tìm trong mọi việc
  const cau = h("textarea", { rows: "2", required: true, maxlength: "4000", "data-loi": "Chưa gõ việc cần giao.", placeholder: "Ví dụ: đọc các tệp trong thư mục Báo giá rồi lập bảng so sánh" });
  const batLai = async () => { await goi("PUT", "/bang-viec/che-do", { che: "chay" }); await nap(); };
  const baoTat = () => bao("Đã nhận, nhưng công tắc đang Tắt nên việc nằm đợi.", { lau: 9000, ...(r.doi_duoc ? { nutThem: ["Bật lại", batLai] } : {}) });
  const nutGio = nut("Đặt theo giờ", (e) => (oGio.hidden ? moGio({}, e.currentTarget) : doiO(dongGiao)), { bt: "viec", kieu: "bv-nut-gio", title: "Đặt theo giờ", "aria-expanded": "false" }), oGio = h("div", { class: "bv-gio", hidden: true });
  // Câu có giờ hay lặp lại ("7 giờ tối mỗi ngày...") thì nút chính thành Đặt lịch, mở biểu mẫu giờ điền sẵn theo câu. Lúc bấm hỏi lại máy chủ một lần nên gõ xong bấm ngay cũng không chạy nhầm
  // Có giờ mà không chắc là lời hẹn ("tiệm mở cửa từ 7 giờ sáng") thì vẫn làm ngay, chỉ mách thêm một dòng
  let hoi, hen_ = null; // hen_: lịch đọc được trong câu đang gõ
  const docCau = async () => { const chu = cau.value.trim(); if (!chu) return null; try { return await goi("POST", "/bang-viec/doc-cau", { cau: chu }); } catch { return null; } };
  const doiNut = (r_) => { hen_ = r_?.lich ? r_ : null; giao.querySelector("[type=submit]").textContent = hen_ ? "Đặt lịch" : "Giao Zero làm ngay"; nutNgay.hidden = !hen_; oHen.textContent = hen_ ? `Câu này hẹn giờ: ${noiLich(hen_.lich, hen_.chu)}.` : r_?.co_gio ? "Muốn hẹn giờ thì bấm Đặt theo giờ." : ""; };
  cau.addEventListener("input", () => { clearTimeout(hoi); hoi = setTimeout(async () => { const chu = cau.value, r_ = await docCau(); if (cau.value === chu) doiNut(r_); }, 250); });
  let ngay = false;
  const nutNgay = nut("Làm ngay một lần", () => { ngay = true; giao.requestSubmit(); }, { hidden: true }), oHen = h("p", { class: "nho", "aria-live": "polite" });
  const giao = bieuMau([oNhap("Giao việc gì?", cau), oHen], "Giao Zero làm ngay", async () => {
    const chay = ngay; ngay = false;
    if (!chay) { doiNut(await docCau()); if (hen_) return moGio({}, nutGio); }
    const v = await goi("POST", "/viec", { ten: "", loi_giao: cau.value.trim(), kieu: "lam", lich: { kieu: "lam_ngay" } });
    cau.value = ""; doiNut(null); dongGiao(true); maTim = v.ma; await nap();
    r.che_do === "tat" ? baoTat() : bao("Đã giao. Xong thì báo ở chuông.");
  }, [nutNgay, nut("Thôi", () => doiO(dongGiao))]);
  // Hai nút ở hàng đầu mở cùng một ô giao việc: làm ngay, hoặc hỏi thêm giờ bằng đúng biểu mẫu của chỗ Sửa. Đóng lại thì chữ đang gõ còn nguyên
  // Có việc đợi người bấm thì nút cam của trang là nút ở thẻ đó, Giao việc lùi về nút phụ. Vẽ đúng vai từ khung hình đầu theo lần xem trước; chưa xem lần nào thì là nút phụ
  const KHOA_VAI = "zero.viec_can." + phien.boNao;
  const datVai = (can) => {
    localStorage.setItem(KHOA_VAI, can ? "1" : "0");
    if (nutGiao.classList.contains("nut-xac-nhan") === !can) return;
    if (!daCoSo) { nutGiao.style.transition = "none"; requestAnimationFrame(() => requestAnimationFrame(() => { nutGiao.style.transition = ""; })); } // số vừa về lần đầu: đổi vai trong một khung hình, không phai qua màu khác
    nutGiao.classList.toggle("nut-xac-nhan", !can);
  };
  let daCoSo = false;
  const nutGiao = nut("Giao việc", () => { const mo = oGiao.hidden || !oGio.hidden; doiO(() => { dongGiao(); if (mo) moGiao(nutGiao); }); if (mo) cau.focus({ preventScroll: true }); }, { bt: "them", kieu: "bv-giao" + (localStorage.getItem(KHOA_VAI) === "0" ? " nut-xac-nhan" : ""), "aria-expanded": "false" });
  // Ô giao việc mở ra hay đóng lại thì các mục bên dưới trôi theo, không rơi cái rụp
  const doiO = (lam_) => troi(khung.ds, () => [...khung.ds.children].filter((x) => !x.hidden), lam_);
  function moGiao(b) { oGiao.hidden = false; b.setAttribute("aria-expanded", "true"); }
  // ve: đưa con trỏ về nút đã mở ô này. Lúc gửi thì nút gửi bị khoá nên con trỏ đã rơi ra ngoài ô, phải nói rõ
  function dongGiao(ve) { const co = (ve || oGiao.contains(document.activeElement)) && (oGio.hidden ? nutGiao : nutGio); oGiao.hidden = oGio.hidden = true; oGio.replaceChildren(); giao.lastChild.hidden = false; for (const b of [nutGiao, nutGio]) b.setAttribute("aria-expanded", "false"); if (co) co.focus({ preventScroll: true }); }
  async function moGio(san, b) {
    b.disabled = true;
    try {
      if (!r) await nap();
      if (!san.lich) { const r_ = await docCau(); if (r_?.lich) { san = { ...san, lich: r_.lich, kieu: r_.kieu }; if (r_.loi_giao) { cau.value = r_.loi_giao; doiNut(null); } } }
      const f = mauViec({ ten: "", kieu: "lam", gui_cho: "", mau: "", chuyen_gia: "", quy_trinh: "", quyen: "toan_quyen", qua_telegram: false, lich: { kieu: "mot_lan" }, ...san }, await khoMau(), r.co_telegram, "Đặt lịch", async (t) => {
        if (!cau.reportValidity()) return;
        const v = await goi("POST", "/viec", { ...t, loi_giao: cau.value.trim() });
        cau.value = ""; doiNut(null); dongGiao(true); maTim = v.ma; await nap();
        r.che_do === "tat" && v.kieu === "lam" ? baoTat() : bao(`Đã đặt "${gonTen(v.ten)}". ${noiLich(v.lich, lichChu(v))}.` + (MOT_LAN.includes(v.lich.kieu) ? "" : ` Lần tới: ${ngayGio(v.lan_toi)}.`), { lau: 9000 });
      }, () => doiO(dongGiao), true);
      doiO(() => { dongGiao(); moGiao(nutGio); oGio.replaceChildren(f); oGio.hidden = false; giao.lastChild.hidden = true; });
      (cau.value ? f.querySelector(san.lich ? "[type=submit]" : "select") : cau).focus({ preventScroll: true });
      f.scrollIntoView({ block: "nearest" });
    } catch (x) { baoLoi(x); }
    b.disabled = false;
  }
  const oGiao = h("div", { class: "the-kinh khoi", hidden: true }, giao, oGio);
  escDong(oGiao, () => doiO(dongGiao));
  const oCong = h("div", { class: "bv-cong" }), cac = new Map(); let nacBam = "", dangGhi = false; // nacBam: nấc vừa bấm mà máy chủ chưa ghi xong
  const phan = (ten) => { const so = h("span", { class: "bv-so" }), ds = h("div", { class: "ds-the" }); return { ds, so, el: h("section", { class: "bv-phan", hidden: true }, h("h2", {}, ten), ds) }; }; // số nằm ở viên lọc
  const P = { can: phan(`Cần ${anh()}`), chay: phan("Đang chạy"), goi_y: phan("Gợi ý"), toi: phan("Sắp tới"), tat: phanTat(), xong: phan("Đã xong") };
  function phanTat() { const so = h("span", { class: "bv-so" }), ds = h("div", { class: "ds-the" }); return { ds, so, el: h("details", { class: "viec-xong bv-tat", hidden: true }, h("summary", {}, bieu("mui_ten", 16), "Đang tạm tắt ", so), ds) }; }
  const LOC = [["can", `Cần ${anh()}`, "hoi"], ["chay", "Đang chạy", "chay"], ["goi_y", "Gợi ý", "bai_hoc"], ["toi", "Sắp tới", "viec"], ["tat", "Đang tạm tắt", "dung"], ["xong", "Đã xong", "xong"]], GON = 5; // GON: số việc đã xong hiện sẵn khi đang xem tất cả
  const nutHet = nut("", () => { khung.chon("xong"); goc.closest(".trang-cuon")?.scrollTo(0, 0); }, { kieu: "nut-chu bv-het", hidden: true });
  P.xong.el.append(nutHet);
  const khung = khungDs({ nhan: "Lọc việc", tim, nut: [nutGio, nutGiao], doi: (ma) => { loc = ma; maTim = null; if (ma) tim.value = ""; if (r) bay(); } });
  khung.el.classList.add("kd-gon");
  const dem_ = (so) => khung.datLoc([{ ma: "", ten: "Tất cả", bt: "luoi", so: so ? Object.values(so).reduce((a, b) => a + b, 0) : "\u2007" }, ...LOC.map(([ma, ten, bt]) => ({ ma, ten, bt, so: so ? so[ma] : "\u2007" }))]); // chưa có dữ liệu thì chừa chỗ một chữ số
  dem_();
  const oDoi = h("p", { class: "hang", hidden: true }, h("span", {}, "Công tắc đang Tắt nên việc tới giờ vẫn nằm đợi."), nut("Bật lại", (e) => lam(nap, batLai)(e), { kieu: "bv-bat" }));
  P.toi.ds.before(oDoi);
  const trong = conTrong("Chưa có việc nào. Bấm thử:", nut("7 giờ sáng mỗi ngày báo doanh thu hôm qua", (e) => { cau.value = "Báo doanh thu hôm qua"; moGio({ lich: { kieu: "ngay", gio: "07:00" } }, e.currentTarget); cau.scrollIntoView({ block: "center" }); }));
  const khongCo = conTrong("Không có việc nào ở mục này."); P.goi_y.el.id = "bv-goi-y";
  trong.hidden = khongCo.hidden = true;
  const veCong = dungCong(); veCong();
  // Công tắc này ít khi đụng tới: có việc đợi người bấm thì nhường chỗ, đứng dưới danh sách. Chưa có số thì đứng như lần xem trước
  const datCong = (can) => { const cho = can ? khung.ds : khung.el.querySelector(".kd-loc"); if (oCong.parentNode !== cho && !oCong.contains(document.activeElement)) cho.append(oCong); };
  // Lời nhắc, lịch hẹn nằm ở thẻ Của tôi: đứng ở Mọi việc cũng phải thấy là có, kẻo tưởng Zero chưa ghi
  const oCuaToi = h("p", { class: "nho bv-cua-toi", hidden: true }); let coCuaToi = false;
  const veCuaToi = () => { oCuaToi.hidden = !coCuaToi || Boolean(loc); };
  lay("/cua-toi").then((d) => {
    const ds = [...(d.viec || []), ...(d.hen || [])].filter((m) => !m.xong_luc).sort((a, b) => (a.han || "9").localeCompare(b.han || "9"));
    if (ds.length) { coCuaToi = true; oCuaToi.replaceChildren(bieu("chuong", 15), ` ${Anh()} tự làm: ${ds.length} việc. Gần nhất: `, h("a", { href: "#/cua-toi/" + ds[0].ma }, ds[0].ten + (ds[0].han ? `, ${ngayGio(ds[0].han)}` : "")), ". ", h("a", { class: "nut-chu", href: "#/cua-toi" }, "Xem cả")); }
    if (r) bay();
  }, () => {});
  khung.ds.append(oGiao, oCuaToi, P.can.el, P.chay.el, P.goi_y.el, P.toi.el, P.tat.el, P.xong.el, khongCo, trong);
  datCong(localStorage.getItem(KHOA_VAI) === "1");
  goc.append(khung.el);

  // Dựng một lần rồi chỉ đổi nấc đang sáng: trang hỏi máy chủ 3 giây một lần, dựng lại đúng lúc người đang bấm là mất cú bấm
  function dungCong() {
    const giai = h("div", { class: "bv-giai" }, Object.values(CHE_DO).map(([, chu]) => h("p", { class: "nho" }, chu))), dang = () => nacBam || r?.che_do; // rê hay tab tới nấc nào thì đọc được nấc đó
    const xem = (ma) => Object.keys(CHE_DO).forEach((m, i) => giai.children[i].classList.toggle("xem", m === ma)), thoi = () => xem(dang());
    const nac = Object.entries(CHE_DO).map(([ma, [ten, chu]]) => { const o = h("input", { type: "radio", name: "che-do", value: ma, onchange: () => { nacBam = ma; ghiNac(); } }); return { ma, o, el: h("label", { title: chu, onmouseenter: () => xem(ma), onmouseleave: thoi, onfocusin: () => xem(ma), onfocusout: thoi }, o, h("span", {}, ten)) }; });
    oCong.append(h("div", { class: "bv-cong-dau" }, h("strong", { id: "bv-cong" }, "Zero tự làm việc nền"), h("div", { class: "chon-tong", role: "radiogroup", "aria-labelledby": "bv-cong" }, nac.map((n) => n.el))), giai);
    let sang = null;
    return () => {
      oCong.classList.toggle("cho", !r); // chưa có dữ liệu thì đủ khung mà chưa sáng nấc nào
      for (const n of nac) { n.o.checked = n.ma === dang(); n.o.disabled = !r?.doi_duoc; }
      if (sang !== dang()) { sang = dang(); thoi(); }
    };
  }
  // Mỗi lúc một lời ghi: bấm hai nấc liền nhau thì nấc bấm sau tới máy chủ sau
  async function ghiNac() {
    if (dangGhi) return;
    dangGhi = true;
    try { for (let ma; ma !== nacBam;) await goi("PUT", "/bang-viec/che-do", { che: (ma = nacBam) }); } catch (e) { baoLoi(e); }
    dangGhi = false; nacBam = ""; nap();
  }
  // Ô nào chữ y nguyên thì giữ nguyên phần tử, ô đang gõ dở thì không vẽ lại.
  function o(khoa, d, ve) {
    const k = JSON.stringify(d), cu = cac.get(khoa);
    if (cu && (cu.k === k || [...cu.el.querySelectorAll("textarea, input[type=text]")].some((x) => x === document.activeElement || x.value !== x.defaultValue && x.offsetParent))) return cu.el;
    const el = ve(d), cacMo = cu ? [...cu.el.querySelectorAll("details")].map((x) => x.open) : [];
    if (cu?.el.open) el.open = true;
    el.querySelectorAll("details").forEach((x, i) => { if (cacMo[i]) x.open = true; });
    cac.set(khoa, { k, el });
    return el;
  }
  const viecO = (v) => { const c = cac.get("v" + v.ma); if (c) { c.moi(v); return c.el; } const m = the(v, nap, () => r.co_telegram); cac.set("v" + v.ma, m); return m.el; };
  // Bấm xong một thẻ ở "Cần anh chị" hay "Gợi ý" thì chỗ đó đứng yên một nhịp và nói vừa làm gì, rồi thu còn một dòng, rồi mới nhường chỗ: thẻ kế không trượt tới ngay dưới ngón tay
  const DA = { "Gửi thẻ": "Đã bấm Gửi", "Nhận": "Đã nhận", "Đồng ý": "Đã đồng ý, Zero đang làm", "Không": "Đã bỏ", "Bỏ qua": "Đã bỏ qua", "Bỏ việc": "Đã bỏ việc", "Chạy lại": "Đang chạy lại", "Thử lại": "Đang thử lại", "Làm lại phần đã tích": "Đã giao làm lại", "Cho làm lại": "Đã giao làm lại", "Để tôi tự làm": "Đã ghi vào Của tôi", "Vẫn cần": "Việc này vẫn chạy", "Tắt việc này": "Đã tắt việc này", "Cho tự gửi": "Từ lần sau việc này tự gửi", "Vẫn hỏi trước": "Lần sau vẫn hỏi trước", "Gửi": "Đã giao làm lại" };
  let vuaBam = null; const giuCho = []; // vuaBam: thẻ vừa có nút được bấm. giuCho: các chỗ đang đứng yên {khoa, i, el}
  goc.addEventListener("click", (e) => { const b = e.target.closest("button"), t = b?.closest(".bv-can, #bv-goi-y .viec"); if (t && b.textContent.trim() in DA) vuaBam = { luc: performance.now(), el: t, chu: b.closest(".the-hoi") && b.textContent.trim() === "Gửi" ? "Gửi thẻ" : b.textContent.trim(), ten: t.querySelector("h2")?.textContent || "" }; }, true);
  function giuLai(khoa, cu, els, lan) {
    const v = vuaBam, i = v && performance.now() - v.luc < 15000 ? cu.indexOf(v.el) : -1;
    if (i >= 0 && !els.includes(v.el)) {
      vuaBam = null;
      const cao = v.el.offsetHeight, el = h("div", { class: "the-kinh bv-da", role: "status", tabindex: "-1", style: `height:${cao}px` }, bieu("xong", 18), h("span", {}, h("strong", {}, DA[v.chu]), `: ${gonTen(v.ten)}`)), g = { khoa, i, el };
      const bo = () => { const j = giuCho.indexOf(g); if (j >= 0) { giuCho.splice(j, 1); if (r) bay(); } };
      if (["Nhận", "Bỏ qua"].includes(v.chu) && lan) el.append(nut("Hoàn tác", async () => { try { await goi("POST", `/bang-viec/lan/${lan}/xem`, { bo_dau: true }); bo(); await nap(); } catch (x) { baoLoi(x); } }, { kieu: "nut-chu" }));
      giuCho.push(g);
      setTimeout(() => { khoaBam(P[khoa].ds); el.style.height = "44px"; }, 1200);
      setTimeout(() => { khoaBam(P[khoa].ds); el.style.height = "0"; el.classList.add("di"); setTimeout(bo, 200); }, 5200);
      if (document.activeElement === document.body || v.el.contains(document.activeElement)) requestAnimationFrame(() => el.focus({ preventScroll: true }));
    }
    for (const g of giuCho) if (g.khoa === khoa) els.splice(Math.min(g.i, els.length), 0, g.el);
    return els;
  }
  // cac_: [chữ để tìm, vẽ thẻ]. Trả về số việc của mục đó, chưa kể ô tìm
  function xep(khoa, cac_) {
    const p = P[khoa], t = thuong(tim.value.trim()), hop = !loc || loc === khoa ? cac_.filter(([chu]) => thuong(chu).includes(t)) : [], gon = khoa === "xong" && !loc && !t && hop.length > GON, els = (gon ? hop.slice(0, GON) : hop).map(([, ve]) => ve());
    if (["can", "goi_y"].includes(khoa)) giuLai(khoa, [...p.ds.children], els, vuaBam?.el.dataset.lan);
    p.el.hidden = !els.length; p.so.textContent = hop.length;
    if (khoa === "xong") { nutHet.hidden = !gon; nutHet.textContent = `Xem tất cả ${hop.length} việc`; }
    if (els.length !== p.ds.children.length || els.some((e, i) => p.ds.children[i] !== e)) p.ds.replaceChildren(...els);
    return cac_.length;
  }
  function bay() {
    veCong(); datCong(r.can.length > 0);
    if (vaoCan) { vaoCan = false; if (r.can.length) return khung.chon("can"); }
    if (maTim) { // mở thẳng một việc: bỏ lọc đang chọn; việc đã xong nằm sau nút Xem tất cả thì mở mục Đã xong
      const noi = r.xong.slice(GON).some((x) => x.viec === maTim) && !r.viec.some((v) => v.ma === maTim && !xongHan(v)) ? "xong" : "", m = maTim;
      if (loc !== noi || tim.value) { tim.value = ""; khung.chon(noi); maTim = m; }
    }
    const doiThe = r.can.filter((c) => c.kieu === "the").map((c) => c.viec), chay = r.viec.filter((v) => dangChay(v) && !doiThe.includes(v.ma) || vuaGiao(v)), con = r.viec.filter((v) => !dangChay(v) && !vuaGiao(v) && !xongHan(v) && !(r.can.some((c) => c.viec === v.ma && !["tu_gui", "ra"].includes(c.kieu)) && !v.bat));
    const viec = (v) => [v.ten + " " + v.loi_giao, () => viecO(v)];
    const so = {
      can: xep("can", r.can.map((c) => [c.ten, () => o("c" + c.kieu + (c.the?.ma || c.lan || c.ung_dung?.ma || c.viec), c, (d) => CAN[d.kieu](d, nap))])),
      chay: xep("chay", [...chay.map(viec), ...r.team.map((d) => [d.ten, () => o("t" + d.ma, { ...d, tat: r.che_do === "tat" }, veTeam)]), ...r.dai.map((d) => [d.ten, () => o("d" + d.ma, d, veDai)])]),
      goi_y: xep("goi_y", r.goi_y.map((g) => [g.ten + " " + g.vi_sao, () => o("g" + g.ma, g, (d) => veGoiY(d, nap))])),
      toi: xep("toi", con.filter((v) => v.bat).map(viec)), tat: xep("tat", con.filter((v) => !v.bat).map(viec)),
      xong: xep("xong", r.xong.map((x) => [x.ten + " " + x.chu, () => o("x" + x.lan, x, (d) => veXong(d, nap))])),
    };
    dem_(so);
    if (loc === "tat") P.tat.el.open = true;
    oDoi.hidden = !r.doi_duoc || !r.viec.some((v) => v.dang_doi);
    veCuaToi();
    trong.hidden = Object.values(so).some(Boolean) || !oCuaToi.hidden;
    khongCo.hidden = !trong.hidden || (!oCuaToi.hidden && !tim.value.trim()) || Object.values(P).some((p) => !p.el.hidden);
    khongCo.firstChild.textContent = tim.value.trim() ? "Không có việc nào khớp." : "Không có việc nào ở mục này.";
    if (maTim) {
      const e = [...P.can.ds.children].find((x) => x.dataset.viec === maTim) || [...cac].filter(([k, c]) => k.slice(1) === maTim && c.el.isConnected).map(([, c]) => c.el)[0] || [...goc.querySelectorAll("[data-viec]")].find((x) => x.dataset.viec === maTim);
      if (e) { maTim = null; if (P.tat.ds.contains(e)) P.tat.el.open = true; if ("open" in e) e.open = true; e.scrollIntoView({ block: "center" }); e.classList.add("chi-vao"); } else if (!dem) dem = setTimeout(() => { maTim = null; }, 6000);
    }
  }
  async function nap() {
    clearTimeout(hen);
    if (!goc.isConnected) return;
    const lan = ++lanNap;
    if (!document.hidden) {
      try {
        const moi_ = await lay("/bang-viec"); if (lan !== lanNap) return; // đã hỏi lại sau đó: câu trả lời này cũ rồi
        r = moi_; datVai(r.can.length > 0); daCoSo = true;
        const moi = [r.can.length, r.viec.filter((v) => dangChay(v) || vuaGiao(v)).length, r.team.length, r.dai.length].join();
        if (demCu !== moi) { demCu = moi; dispatchEvent(new Event("viec-doi")); } // dòng đếm ở thanh trên đổi theo ngay, không đợi lần hỏi kế
        goc.querySelector(":scope > .bao")?.remove(); bay(); } catch (e) { if (lan !== lanNap) return; if (!r) { goc.querySelector(":scope > .bao")?.remove(); goc.append(khoiLoi(e, nap)); } }
    }
    clearTimeout(hen);
    hen = setTimeout(nap, 3000);
  }
  await nap();
}

// ---------- cần anh chị ----------
const moTeam = (d) => h("a", { class: "nut-chu", href: "#/team/" + d.phong }, "Mở team", bieu("mui_ten", 14));
const canThe = (d, ten, ...con) => h("article", { class: "the-kinh viec bv-can", "data-viec": d.viec || "", "data-lan": d.lan || "" }, h("h2", {}, ten), con);
// Lệnh máy thì dòng đầu đã nói bằng lời Zero muốn làm gì, dòng lệnh thô gập lại. Thứ gửi bằng ứng dụng thì vẫn bày đủ, vì đó là chữ sẽ tới tay người khác.
function gapLenh(el, t) {
  const dl = t.cong_cu === "Bash" && el.querySelector(":scope > .tham-so");
  if (dl) { dl.previousElementSibling.textContent = "Đồng ý là cho làm đúng một lần này."; const cho = dl.nextElementSibling; cho.before(h("details", { class: "viec-xong" }, h("summary", {}, bieu("mui_ten", 16), "Xem lệnh máy"), dl)); }
  return el;
}
const CAN = {
  the: (d, nap) => canThe(d, d.ten, gapLenh(veThe(d.the, async (t, dongY, luon) => { const r = await goi("POST", "/the/" + t.ma, { dong_y: dongY, luon, sua: t.sua }); if (r.luon) baoLuon(r.luon); await nap(); }, { coLuon: true }), d.the), mo(d.hoi_thoai, d.the.tin, "Mở cuộc trò chuyện")),
  buoc(d, nap) {
    const doi = d.cac_buoc.filter((b) => ["hoi", "hong"].includes(b.trang_thai));
    return canThe(d, d.ten, d.doc.map(docTaiCho),
      doi.map((b) => h("div", { class: "khoi" }, h("p", { class: "nhieu-dong" }, h("strong", {}, b.ten + ": "), b.loi), quyet(b, nap))),
      h("details", { class: "viec-xong" }, h("summary", {}, bieu("mui_ten", 16), "Các bước"), veBuoc(d.cac_buoc, nap)));
  },
  team(d, nap) {
    const V = "/team/viec/" + d.ma, lam_ = (duong, than) => lam(nap, () => goi("POST", V + duong, than));
    const hoi = (nhan, goiY, gui) => { const o = h("div", { class: "hang" }), dau = nut(nhan, () => { const chu = h("textarea", { rows: "2", maxlength: "4000", "aria-label": goiY, placeholder: goiY }); o.replaceChildren(chu, nut("Gửi", (e) => { if (chu.value.trim()) gui(chu.value)(e); else chu.focus(); }, { kieu: "nut-xac-nhan" }), nut("Thôi", () => o.replaceChildren(dau))); chu.focus(); }); o.append(dau); return o; };
    return canThe(d, d.ten, h("p", { class: "nho" }, `${tenTeam(d.ten_team)} làm`),
      d.trang_thai === "nghiem_thu" && [h("div", { class: "ket-qua" }, veChu(d.ket)), d.nghi && h("p", { class: "nhac" }, "Người kiểm còn ngờ: " + d.nghi), h("div", { class: "hang" }, nut("Nhận", lam_("/nhan"), { kieu: "nut-xac-nhan" }), hoi("Làm lại", "Chỗ nào chưa được?", (loi) => lam_("/lam-lai", { loi })))],
      d.trang_thai === "hoi" && d.phan.filter((p) => p.trang_thai === "chua_dat").map((p) => h("div", { class: "khoi" }, h("p", { class: "nhieu-dong" }, h("strong", {}, `Phần của ${p.ten} chưa đạt: `), p.nhan_xet),
        h("div", { class: "hang" }, nut("Nhận", lam_("/phan/" + p.so, { nhan: true }), { kieu: "nut-xac-nhan" }), hoi("Cho làm lại", "Dặn thêm điều gì?", (loi) => lam_("/phan/" + p.so, { nhan: false, loi }))))),
      d.trang_thai === "loi" && [h("p", { class: "nhieu-dong" }, d.loi), h("div", { class: "hang" }, nut("Thử lại", lam_("/lam-lai"), { bt: "thu_lai", kieu: "nut-xac-nhan" }), nut("Bỏ việc", lam_("/bo")))], moTeam(d));
  },
  hong(d, nap) {
    const o = h("div"), chay = () => goi("POST", `/viec/${d.viec}/chay`), nutSua = nut("Sửa lời giao", () => sua(), { bt: "sua" }), thoi = () => { o.replaceChildren(); nutSua.focus(); }, sua = () => {
      const giao = h("textarea", { rows: "3", required: true, maxlength: "4000", value: d.loi_giao, "data-loi": "Chưa viết việc cần làm." });
      o.replaceChildren(bieuMau([oNhap("Việc cần làm", giao)], "Giao lại", async () => { await goi("PATCH", "/viec/" + d.viec, { loi_giao: giao.value.trim() }); await chay(); giao.defaultValue = giao.value; await nap(); }, nut("Thôi", thoi)));
      giao.defaultValue = d.loi_giao; giao.focus();
    };
    escDong(o, thoi);
    return canThe(d, d.ten, h("p", {}, huy("hong"), " ", h("span", { class: "nho" }, ngayGio(d.luc))), h("p", { class: "nhieu-dong" }, d.loi), o,
    h("div", { class: "hang" }, nutSua, nut("Chạy lại", lam(nap, chay), { bt: "thu_lai" }), nut("Bỏ qua", lam(nap, () => goi("POST", `/bang-viec/lan/${d.lan}/xem`))), mo(d.hoi_thoai, d.tin, "Xem đã làm gì")));
  },
  nghi(d, nap) {
    const o = d.dieu.map((x) => h("label", { class: "o-chon" }, h("input", { type: "checkbox", value: x, checked: true }), h("span", {}, x))), them = h("textarea", { rows: "1", maxlength: "1000", placeholder: "Chỗ khác cần sửa", "aria-label": "Chỗ khác cần sửa" });
    return canThe(d, d.ten, docTaiCho({ chu: d.chu, hoi_thoai: d.hoi_thoai, tin: d.tin }), h("div", { class: "con-nghi" }, bieu("hoi", 18), h("div", { class: "khoi" }, h("strong", {}, "Máy kiểm chưa đạt. Tích chỗ cần làm lại:"), o, them,
      h("div", { class: "hang" }, nut("Nhận", lam(nap, () => goi("POST", `/bang-viec/lan/${d.lan}/xem`)), { kieu: "nut-xac-nhan" }),
        nut("Làm lại phần đã tích", lam(nap, () => goi("POST", `/bang-viec/lan/${d.lan}/lam-lai`, { cho: [...o.map((x) => x.firstChild).filter((x) => x.checked).map((x) => x.value), them.value] })), { bt: "thu_lai" })))));
  },
  ung_dung: (d, nap) => canThe(d, d.ten, h("p", {}, d.chu), laQuanLy() ? h("div", { class: "hang" }, nutSuaHong(d.ung_dung, nap), h("a", { class: "nut-chu", href: "#/ung-dung/" + d.ung_dung.ma }, "Mở ứng dụng", bieu("mui_ten", 14))) : khoiNho(d.ung_dung.ten, "Quản lý sửa được ứng dụng này.")),
  ra: (d, nap) => canThe(d, d.ten, h("p", {}, h("strong", {}, "Còn cần việc này không? "), `Từ ${ngayGio(d.tu)}: chạy ${d.chay} lần, ${d.co_ich} lần có ích${d.tien ? `, tốn khoảng ${d.tien} đô` : ""}. Chưa trả lời thì việc vẫn chạy.`), h("div", { class: "hang" },
    nut("Vẫn cần", lam(nap, () => goi("POST", `/bang-viec/viec/${d.viec}/ra`, { con_can: true })), { kieu: "nut-xac-nhan" }), nut("Tắt việc này", lam(nap, () => goi("POST", `/bang-viec/viec/${d.viec}/ra`, { con_can: false }), "Đã tắt. Bật lại được ở mục Đang tạm tắt.")))),
  tu_gui: (d, nap) => canThe(d, d.ten, h("p", {}, h("strong", {}, "Cho việc này tự gửi từ lần sau? "), `${Anh()} đã bấm Đồng ý 5 lần liền.`), h("div", { class: "hang" },
    nut("Cho tự gửi", lam(nap, () => goi("PATCH", "/viec/" + d.viec, { tu_chay: true }), "Từ lần sau việc này tự gửi."), { kieu: "nut-xac-nhan" }), nut("Vẫn hỏi trước", lam(nap, () => goi("PATCH", "/viec/" + d.viec, { tu_chay: false }))))),
};

// ---------- gợi ý, việc dài, đã xong ----------
function veGoiY(g, nap) {
  const giao = h("textarea", { rows: "3", maxlength: "8000", value: g.loi_giao, "aria-label": "Lời giao" });
  giao.defaultValue = g.loi_giao;
  const tuLam = async () => {
    const { doi } = await goi("POST", "/cua-toi", { loai: "viec", ten: g.ten, ghi_chu: g.vi_sao });
    await goi("POST", "/goi-y/" + g.ma, { nhan: false });
    bao(`Đã ghi vào Của tôi để ${anh()} tự làm.`, { hoanTac: async () => { if (doi) await goi("POST", "/cua-toi/hoan-tac/" + doi); await goi("POST", `/goi-y/${g.ma}/lay-lai`); await nap(); } });
  };
  return h("article", { class: "the-kinh viec", "data-viec": g.ma }, h("h2", {}, g.ten), h("p", { class: "nhieu-dong" }, g.vi_sao), h("p", { class: "nho" }, [g.nguon && "Thấy ở: " + g.nguon, g.lich_chu].filter(Boolean).join(". ")),
    h("div", { class: "ket-qua" }, h("p", { class: "ba-dong" }, h("strong", {}, `Nếu nhận, ${g.nguoi_lam} sẽ làm: `), g.loi_giao), !g.viec && h("p", { class: "nho" }, "Chỗ nào cần gửi hay nhắn cho ai thì hiện thẻ hỏi trước, không tự gửi.")),
    h("details", { class: "viec-xong" }, h("summary", {}, bieu("mui_ten", 16), g.viec ? "Xem đủ lời giao" : "Xem đủ và sửa lời giao"), g.viec ? h("p", { class: "nho nhieu-dong" }, g.loi_giao) : giao),
    h("div", { class: "hang" }, nut(g.lich_chu ? "Đặt việc này" : `Giao ${g.nguoi_lam} làm`, lam(nap, async () => { giao.defaultValue = giao.value; await goi("POST", "/goi-y/" + g.ma, { nhan: true, loi_giao: giao.value }); }, "Đã nhận."), { kieu: "nut-xac-nhan" }), nut("Để tôi tự làm", lam(nap, tuLam)),
      nut("Không", lam(nap, async () => {
        await goi("POST", "/goi-y/" + g.ma, { nhan: false });
        bao("Đã bỏ. Chuyện này không nêu lại nữa.", { hoanTac: async () => { await goi("POST", `/goi-y/${g.ma}/lay-lai`); await nap(); } });
      }))));
}
const TEAM = { cho: "đợi tới lượt", lam: "đang làm", gop: "đang ghép kết quả" };
function veTeam(d) {
  const dat = d.phan.filter((p) => p.trang_thai === "dat").length;
  return h("article", { class: "the-kinh viec", "data-viec": d.ma }, h("h2", {}, d.ten), h("p", {}, !d.tat && h("span", { class: "xoay" }), `${tenTeam(d.ten_team)} ${d.tat ? "đợi bật công tắc" : TEAM[d.trang_thai]}` + (d.phan.length ? `, xong ${dat} trên ${d.phan.length} phần` : "")), moTeam(d));
}
const veDai = (d) => h("article", { class: "the-kinh viec" }, h("h2", {}, d.ten), h("p", {}, !d.nghi && h("span", { class: "xoay" }), `Việc dài, xong ${d.xong} trên ${d.tong} mục`), d.cho && h("p", { class: "nho" }, d.cho), h("progress", { max: d.tong, value: d.xong }), mo(d.hoi_thoai, d.tin, "Mở cuộc trò chuyện"));

// Các lần đã chạy của một việc: vì sao chạy, làm những bước nào, ra gì.
function cacLan(ma, nap) {
  const o = h("div", { class: "khoi" }, h("p", { class: "nho" }, "Đang mở…"));
  const tai = async () => {
    try {
      const ds = await lay("/bang-viec/viec/" + ma);
      o.replaceChildren(...(ds.length ? ds.map((c, i) => h("div", { class: "ket-qua" }, h("p", {}, huy(c.trang_thai), " ", h("span", { class: "nho" }, [ngayGio(c.luc), c.ms && baoLau(c.ms)].filter(Boolean).join(", "))), h("p", { class: "nho" }, "Vì sao chạy: ", c.vi_sao),
        c.loi && h("p", { class: "nhieu-dong" }, c.loi), c.cac_buoc.length ? veBuoc(c.cac_buoc, async () => { await tai(); await nap(); }) : c.chu && (i ? h("details", { ontoggle: (e) => { if (e.target.open && e.target.children.length < 2) e.target.append(veChu(c.chu)); } }, h("summary", {}, bieu("mui_ten", 16), "Kết quả")) : veChu(c.chu)),
        c.tep.length > 0 && h("div", { class: "hang" }, h("span", { class: "nho" }, "Tệp đã ghi:"), c.tep.map((t) => nutTep(t))),
        c.buoc.length > 0 && h("details", {}, h("summary", {}, bieu("mui_ten", 16), `${c.buoc.length} thao tác`), h("ul", { class: "bv-buoc" }, c.buoc.map((b) => h("li", { class: "nho" }, bieu(b.xong ? "xong" : "dong", 14), b.nhan)))),
        !c.cac_buoc.length && mo(c.hoi_thoai, c.tin, XEM_DU))) : [h("p", { class: "nho" }, "Chưa chạy lần nào.")]));
    } catch (e) { o.replaceChildren(khoiLoi(e, tai)); }
  };
  tai();
  return o;
}
async function ketTeam(than, x) {
  try { const v = (await lay(`/team/${x.phong}/viec`)).find((y) => y.ma === x.viec); than.replaceChildren(h("p", { class: "nho" }, `${tenTeam(x.ten_team)} làm`), v ? h("div", { class: "ket-qua" }, veChu(v.ket)) : "", moTeam(x)); } catch (e) { than.replaceChildren(khoiLoi(e)); }
}
function veXong(x, nap) {
  const than = h("div", { class: "khoi" });
  return h("details", { class: "the-kinh bv-dong", "data-viec": x.viec, ontoggle: (e) => { if (e.target === e.currentTarget && e.target.open && !than.children.length) x.phong ? ketTeam(than, x) : than.append(cacLan(x.viec, nap)); } },
    h("summary", {}, h("span", { class: "bv-ten" }, h("strong", {}, x.ten), h("span", { class: "nho bv-ket" }, x.chu)), h("span", { class: "bv-phai" }, x.trang_thai !== "xong" && huy(x.trang_thai), h("span", { class: "nho" }, ngayGio(x.luc, { gon: true }))), bieu("mui_ten", 16)), than);
}

// ---------- một việc: đang chạy hay sắp tới ----------
function the(v, nap, coTelegram) {
  const duong = "/viec/" + v.ma, dau = h("summary"), than = h("div", { class: "khoi" }), el = h("details", { class: "the-kinh viec bv-dong", "data-viec": v.ma }, dau, than);
  let dangSua = false, moLan = false;
  const bam = (viecLam, noi) => lam(nap, viecLam, noi);
  const nutSua = nut("Sửa", sua, { bt: "sua" }), thoiSua = () => { ve(); nutSua.focus(); };
  const vaCap = async (t) => { v = await goi("PATCH", duong, t); ve(); };

  function trangThai() {
    const g = v.gan_nhat;
    if (dangChay(v)) {
      const b = g.cac_buoc.find((x) => x.trang_thai === "dang");
      return [g.trang_thai === "dang" && h("span", { class: "xoay" }), h("span", { class: "nho" }, g.trang_thai === "cho_lai" ? `Thử lại lúc ${ngayGio(g.lai_luc)}` : b ? `Bước ${b.thu} trên ${g.cac_buoc.length}: ${b.ten}` : `Đang làm từ ${ngayGio(g.luc, { gon: true })}`)];
    }
    if (vuaGiao(v)) return [h("span", { class: "xoay" }), h("span", { class: "nho" }, "Đang bắt đầu")];
    if (!v.bat) return [h("span", { class: "nho" }, "Đang tạm tắt")];
    return [h("span", { class: "nho" }, v.dang_doi ? "Đợi bật công tắc" : v.lan_toi ? ngayGio(v.lan_toi) : lichChu(v))];
  }
  function lanGanNhat() {
    const g = v.gan_nhat;
    if (!g) return null;
    return h("div", { class: "ket-qua" },
      h("p", {}, huy(g.chua_lam ? "chua_lam" : g.trang_thai), " ", h("span", { class: "nho" }, `${ngayGio(g.luc)}${g.tre ? ", chạy trễ" : ""}`)),
      g.cac_buoc.length ? veBuoc(g.cac_buoc, nap) : v.kieu === "lam" && h("p", { class: "bv-ket" }, ["hong", "cho_lai"].includes(g.trang_thai) ? g.loi : g.chu),
      !g.cac_buoc.length && mo(g.hoi_thoai, g.tin, g.trang_thai === "dang" ? "Xem đang làm" : XEM_DU));
  }
  function ve() {
    dangSua = false;
    el.classList.toggle("tat", !v.bat && !dangChay(v));
    dau.replaceChildren(h("span", { class: "bv-ten" }, h("strong", {}, v.ten), h("span", { class: "nho bv-mot" }, v.kieu === "nhac" ? `Nhắc ${anh()}` : [v.nguoi_lam + (v.theo_doi ? " theo dõi, có gì mới thì gợi ý" : " làm"), v.ten_quy_trinh && "theo quy trình " + v.ten_quy_trinh].filter(Boolean).join(" "))),
      h("span", { class: "bv-phai" }, trangThai()), bieu("mui_ten", 16));
    than.replaceChildren(...[
      h("p", { class: "viec-lich" }, bieu(v.kieu === "nhac" ? "chuong" : "viec", 15), v.lich.kieu === "lam_ngay" ? "Giao làm ngay" : lichChu(v), !MOT_LAN.includes(v.lich.kieu) && v.bat && v.lan_toi && !v.dang_doi && `. Lần tới: ${ngayGio(v.lan_toi)}${v.le ? `, đúng ${v.le}` : ""}`),
      lanGanNhat(),
      v.kieu === "nhac" ? h("p", { class: "nho nhieu-dong" }, "Câu nhắc: ", v.loi_giao) : v.loi_giao.length < 160 && !v.loi_giao.includes("\n") ? h("p", { class: "nho" }, "Việc giao: ", v.loi_giao) : h("details", { class: "viec-xong" }, h("summary", {}, bieu("mui_ten", 16), "Xem lời giao cho Zero"), h("p", { class: "nho nhieu-dong" }, v.loi_giao)),
      v.kieu === "lam" && h("p", { class: "nho" }, [v.tu_chay ? (v.gui_cho === "khach" ? "Đang tự gửi khi đúng câu mẫu." : "Đang tự gửi, không hỏi trước.") : QUYEN[v.quyen][1], v.qua_telegram && "Báo kết quả qua Telegram.", v.model_nhe && `Chạy tốt 10 lần liền nên đang dùng model nhẹ hơn (${v.model_nhe}).`].filter(Boolean).join(" ")),
      v.gui_cho === "khach" && !v.mau && v.bam_lien >= 5 && !laMoi() && h("p", { class: "nho" }, "Muốn việc này tự gửi cho khách thì bấm Sửa rồi thêm câu mẫu."),
      h("div", { class: "hang" }, v.kieu === "lam" && !dangChay(v) && !vuaGiao(v) && !v.dang_doi && nut("Chạy ngay", bam(() => goi("POST", duong + "/chay")), { bt: "chay" }), nutSua,
        !MOT_LAN.includes(v.lich.kieu) && v.bat && v.lan_toi && nut("Bỏ qua lần tới", bam(async () => { v = await boQua(v); })),
        !MOT_LAN.includes(v.lich.kieu) && nut(v.bat ? "Tạm tắt" : "Bật lại", bam(() => vaCap({ bat: !v.bat }))), v.tu_chay && nut("Hỏi lại trước khi gửi", bam(() => vaCap({ tu_chay: false }))),
        nut("Xoá", (e) => xoa(e.currentTarget), { bt: "xoa", kieu: "nut-nguy" })),
      v.kieu === "lam" && v.gan_nhat && h("details", { class: "viec-xong", open: moLan, ontoggle: (e) => { if (e.target !== e.currentTarget) return; moLan = e.target.open; if (moLan && e.target.children.length < 2) e.target.append(cacLan(v.ma, nap)); } }, h("summary", {}, bieu("mui_ten", 16), "Các lần đã chạy")),
    ].filter(Boolean));
  }
  async function xoa(b) {
    b.disabled = true;
    try { await goi("DELETE", duong); } catch (e) { b.disabled = false; return baoLoi(e); }
    bao(`Đã xoá việc "${gonTen(v.ten)}".`, { hoanTac: async () => { await goi("POST", duong + "/lay-lai"); await nap(); } });
    nap();
  }
  async function sua(e) {
    const b = e.currentTarget; b.disabled = true;
    let kho;
    try { kho = await khoMau(v); } catch (x) { b.disabled = false; return baoLoi(x); }
    dangSua = true;
    than.replaceChildren(mauViec(v, kho, coTelegram(), "Lưu", async (t) => {
      const { lich, ...con } = t;
      await vaCap(JSON.stringify(v.lich) === JSON.stringify(lich) ? con : t);
      bao(v.lan_toi ? `Đã lưu. Lần tới: ${ngayGio(v.lan_toi)}.` : "Đã lưu.");
      nutSua.focus(); nap();
    }, thoiSua));
    escDong(than.firstChild, thoiSua); b.disabled = false;
    than.querySelector("input").focus();
  }
  ve();
  return {
    el,
    moi(m) {
      if (dangSua || moLan || than.querySelector("textarea") || JSON.stringify(m) === JSON.stringify(v)) return;
      const o = el.contains(document.activeElement) && document.activeElement.textContent; // vẽ lại mà không làm mất chỗ đang đứng của bàn phím
      v = m; ve();
      if (o) [...el.querySelectorAll("button,a,summary")].find((b) => b.textContent === o)?.focus();
    },
  };
}

// ---------- biểu mẫu của một việc: dùng khi đặt mới và khi sửa ----------
const khoMau = async (v) => { if (laMoi() && !v?.chuyen_gia && !v?.quy_trinh) return { nguoiLam: [], quyTrinh: [] }; const [nguoiLam, quyTrinh] = await Promise.all([lay("/quy-trinh/nguoi-lam"), lay("/quy-trinh")]); return { nguoiLam, quyTrinh }; };
// moi: đặt mới, việc cần làm đã gõ ở ô ngoài nên chỉ hỏi giờ và làm hay nhắc, còn lại đã có mặc định và gập lại
function mauViec(v, { nguoiLam, quyTrinh }, coTelegram, nhanNut, gui_, thoi, moi) {
  const chon = (co, cap) => h("select", {}, cap.map(([ma, ten]) => h("option", { value: ma, selected: ma === co }, ten)));
  const ten = h("input", { type: "text", required: !moi, maxlength: "120", value: v.ten, placeholder: moi ? "Để trống thì Zero tự đặt" : null, "data-loi": "Chưa đặt tên việc." }), kieu = chon(v.kieu, [["lam", moi ? "Zero làm" : "Zero làm rồi báo kết quả"], ["nhac", "Chỉ nhắc tôi"]]);
  const giao = !moi && h("textarea", { rows: "3", required: true, value: v.loi_giao, "data-loi": "Chưa viết việc cần làm." }), gui = chon(v.gui_cho, [["", "Không gửi cho ai"], ["nguoi_nha", "Người nhà, nhân viên"], ["khach", "Khách, người ngoài"]]);
  const mau = h("textarea", { rows: "2", value: v.mau, placeholder: "Chào {tên}, mai {giờ} mình có hẹn nhé." });
  const ai = chon(v.chuyen_gia, [["", "Zero"], ...nguoiLam.map((c) => [c.ma, c.ten])]), qt = chon(v.quy_trinh, [["", "Không theo quy trình"], ...quyTrinh.map((q) => [q.ma, q.ten])]), quyen = chon(v.quyen, Object.entries(QUYEN).map(([ma, [t]]) => [ma, t]));
  const tg = h("input", { type: "checkbox", checked: v.qua_telegram, disabled: !coTelegram }), oTg = h("div", { class: "o" + (coTelegram ? "" : " bv-mo") }, h("label", { class: "o-chon" }, tg, "Báo kết quả qua Telegram"),
    h("p", { class: "nho" }, coTelegram ? "Không chọn thì kết quả chỉ hiện ở chuông." : [`${Anh()} chưa nối Telegram nên kết quả báo ở chuông. `, h("a", { href: "#/ung-dung" }, "Nối ở trang Ứng dụng"), "."]));
  const oGui = oNhap("Có gửi chữ cho ai khác không", gui), oAi = oNhap("Ai làm", ai), oQt = oNhap("Quy trình", qt), oQuyen = oNhap("Quyền", quyen, " ");
  const oMau = oNhap("Câu mẫu gửi khách", mau, "Chỗ thay đổi để trong ngoặc { }." + (laMoi() ? "" : " Bấm Đồng ý 5 lần liền thì Zero được tự gửi, chỉ khi đúng câu này."));
  const anHien = () => { const nhac = kieu.value === "nhac"; [oGui, oTg, oQt, oQuyen].forEach((o) => { o.hidden = nhac; }); oAi.hidden = nhac || !!qt.value || !nguoiLam.length; oQt.hidden ||= !quyTrinh.length; oGui.hidden ||= laMoi(); oMau.hidden = nhac || gui.value !== "khach";
    oQuyen.lastChild.replaceChildren(quyen.value === "toan_quyen" && gui.value && !laMoi() ? guiRa() : QUYEN[quyen.value][1], laMoi() && quyen.value === "toan_quyen" ? h("a", { href: "#/bai-hoc" }, " Xem, thêm người trong nhà") : ""); };
  [kieu, gui, qt, quyen].forEach((x) => x.addEventListener("change", anHien)); anHien();
  const l = oLich(v.lich, v.nguon), oTen = oNhap("Tên việc", ten), oKieu = oNhap("Tới giờ thì", kieu);
  return bieuMau(moi ? [h("div", { class: "bv-hai" }, l.oKhi, oKieu), l.than, h("details", { class: "viec-xong" }, h("summary", {}, bieu("mui_ten", 16), "Lựa chọn khác"), h("div", { class: "khoi" }, oTen, oQuyen, oQt, oAi, oGui, oMau, oTg, l.ghi))]
    : [oTen, oKieu, oNhap("Việc cần làm, hoặc câu nhắc", giao), oQt, oAi, l.oKhi, l.than, l.ghi, oQuyen, oTg, oGui, oMau], nhanNut, () =>
    gui_({ ten: ten.value, kieu: kieu.value, ...(moi ? {} : { loi_giao: giao.value }), gui_cho: kieu.value === "nhac" ? "khong" : gui.value || "khong", mau: mau.value, qua_telegram: tg.checked, quyen: quyen.value, quy_trinh: qt.value, chuyen_gia: qt.value ? "" : ai.value, lich: l.doc() }), nut("Thôi", thoi));
}

const haiSo = (n) => String(n).padStart(2, "0");
const gioMay = (luc) => { const d = new Date(luc); return `${d.getFullYear()}-${haiSo(d.getMonth() + 1)}-${haiSo(d.getDate())}T${haiSo(d.getHours())}:${haiSo(d.getMinutes())}`; };
const maiSang = () => gioMay(Date.now() + 864e5).slice(0, 11) + "08:00";

// Ô chọn lịch: loại nào thì hiện đúng những ô loại đó cần. nguon: nguồn sự kiện đang gọi việc này
export function oLich(l, nguon) {
  const LOAI = [["mot_lan", "Một lần"], ["ngay", "Mỗi ngày"], ["tuan", "Mỗi tuần"], ["thang", "Mỗi tháng"], ["moi", "Cứ mấy phút một lần"], ["su_kien", "Khi có sự kiện"], ["lam_ngay", "Làm ngay"]].filter(([ma]) => !["su_kien", "lam_ngay"].includes(ma) || ma === l.kieu);
  const kieu = h("select", {}, LOAI.map(([ma, ten]) => h("option", { value: ma, selected: ma === l.kieu }, ten)));
  const luc = h("input", { type: "datetime-local", required: true, value: (l.luc || maiSang()).slice(0, 16) }), gio = h("input", { type: "time", required: true, value: l.gio || "08:00" });
  const so = (v, min, max) => h("input", { type: "number", min, max, required: true, value: String(v) }), ngay = so(l.ngay || 1, "1", "31"), phut = so(l.phut || 60, "5", "44640");
  const thu = THU.map((ten, i) => h("label", { class: "o-thu" }, h("input", { type: "checkbox", value: String(i), checked: (l.thu || [0]).includes(i) }), h("span", {}, ten)));
  // Ô ngày hiện theo kiểu của trình duyệt, có máy tháng đứng trước ngày: đọc lại bằng chữ để khỏi nhầm
  const docLuc = h("p", { class: "nho", "aria-live": "polite" }), veLuc = () => { const d = new Date(luc.value); docLuc.textContent = luc.value ? `Chạy lúc ${luc.value.slice(11, 16)}, ${THU[(d.getDay() + 6) % 7]} ${d.getDate()}/${d.getMonth() + 1}/${d.getFullYear()}.` : ""; };
  luc.addEventListener("input", veLuc); veLuc();
  phut.dataset.loi = "Ít nhất 5 phút một lần."; luc.dataset.loi = "Chưa chọn ngày giờ."; gio.dataset.loi = "Chưa chọn giờ.";
  const oSk = nguon ? h("p", {}, "Chạy mỗi khi có tin từ ", h("strong", {}, nguon.ten), ". ", h("a", { href: "#/su-kien/" + nguon.ma }, "Sửa nơi báo tin này")) : h("p", {}, "Việc này chưa gắn với nơi báo tin nào nên chưa tự chạy. ", h("a", { href: "#/su-kien" }, "Thêm nơi báo tin ở thẻ Sự kiện"));
  const oGio = oNhap("Giờ", gio), than = h("div", { class: "khoi" });
  const O = {
    mot_lan: [oNhap("Ngày giờ", luc), docLuc], ngay: [oGio], tuan: [h("fieldset", { class: "cac-thu" }, h("legend", {}, "Vào các ngày"), thu), oGio],
    thang: [oNhap("Ngày trong tháng", ngay, "Tháng không có ngày này thì chạy vào ngày cuối tháng."), oGio], moi: [oNhap("Số phút giữa hai lần", phut, "Ít nhất 5 phút.")], su_kien: [oSk], lam_ngay: [],
  };
  const DOC = {
    mot_lan: () => ({ luc: l.luc?.slice(0, 16) === luc.value ? l.luc : luc.value }), ngay: () => ({ gio: gio.value }),
    tuan: () => ({ thu: thu.map((x) => x.firstChild).filter((x) => x.checked).map((x) => Number(x.value)), gio: gio.value }),
    thang: () => ({ ngay: Number(ngay.value), gio: gio.value }), moi: () => ({ phut: Number(phut.value) }), su_kien: () => ({ khi: l.khi || "" }), lam_ngay: () => ({}),
  };
  const ve = () => than.replaceChildren(...O[kieu.value]);
  kieu.addEventListener("change", ve); ve();
  return { oKhi: oNhap("Khi nào chạy", kieu), than, ghi: l.kieu !== "su_kien" && h("p", { class: "nho" }, "Zero chạy theo giờ chọn ở đây, không theo giờ viết trong câu. Muốn chạy khi nơi khác có tin thì thêm ở ", h("a", { href: "#/su-kien" }, "thẻ Sự kiện"), "."), doc: () => ({ kieu: kieu.value, ...DOC[kieu.value]() }) };
}

// Bỏ đúng lần sắp tới, các lần sau giữ nguyên. Đổi ý thì hoàn tác
export async function boQua(v, xong = () => {}) {
  const r = await goi("POST", `/viec/${v.ma}/bo-qua`);
  bao(`Đã bỏ qua lần ${ngayGio(r.cu)}. Lần tới: ${r.lan_toi_chu}.`, { hoanTac: async () => xong(await goi("POST", `/viec/${v.ma}/bo-qua`, { lay_lai: r.cu })) });
  return r;
}
