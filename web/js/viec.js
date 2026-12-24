// Trang Việc: mọi thứ chạy phía sau ở một chỗ. Cần anh chị quyết gì, đang chạy gì, sắp tới gì, nên làm gì, đã xong gì.
import { h, bieu, nut, khoiLoi, bieuMau, oNhap, bao, baoLoi, baoLau, lucNao, gonTen, escDong } from "./dom.js";
import { goi, lay } from "./goi.js";
import { veBuoc, quyet } from "./chay-buoc.js";
import { veThe } from "./tin.js";
import { veVao, nutTep } from "./markdown.js";

const THU = ["Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ nhật"];
// [chữ trên nút, việc điền vào ô, phần đặt giờ điền sẵn]
const VI_DU = [["Tóm tắt các tệp mới trong thư mục làm việc", "Tóm tắt các tệp mới trong thư mục làm việc"], ["15 phút nữa nhắc tôi gọi lại cho kho", "Gọi lại cho kho", () => ({ kieu: "nhac", lich: { kieu: "mot_lan", luc: gioMay(Date.now() + 9e5) } })],
  ["7 giờ sáng mỗi ngày báo doanh thu hôm qua", "Báo doanh thu hôm qua", () => ({ lich: { kieu: "ngay", gio: "07:00" } })], ["Mỗi sáng xem tệp đơn hàng, có đơn trễ thì gợi ý việc nên làm", "Xem tệp đơn hàng, có đơn trễ thì gợi ý việc nên làm", () => ({ lich: { kieu: "ngay", gio: "07:00" } })]];
const RA_SAO = { dang: ["Đang làm", ""], xong: ["Xong", "tot"], hong: ["Không làm được", "loi"], chua_lam: ["Chưa làm", "cho"], dung: ["Đã dừng", ""], cho_lai: ["Chưa được, sẽ thử lại", "cho"], cho_nguoi: ["Đợi anh chị", "cho"] };
const CHE_DO = { tat: ["Tắt", "Việc nền và việc theo lịch nằm đợi. Trò chuyện, lời nhắc vẫn chạy."], quan_sat: ["Chỉ xem", "Tới giờ thì Zero chỉ xem và gợi ý, không tự làm."], chay: ["Tự làm", "Tới giờ là làm. Thứ gửi ra ngoài vẫn hỏi theo từng việc."] };
const QUYEN = { doc: ["Chỉ đọc", "Không ghi tệp, không gửi, không sửa gì."], de_xuat: ["Đề xuất", "Làm được, nhưng gửi hay đổi gì ở ngoài cũng luôn hỏi trước."], toan_quyen: ["Toàn quyền", "Làm trọn việc được giao. Lỡ cần gửi ra ngoài thì vẫn hiện thẻ hỏi trước."] };
const GUI_RA = "Việc có gửi ra ngoài: 5 lần đầu Zero soạn, anh chị bấm gửi. Đủ 5 lần liền Zero mới hỏi có cho tự gửi không.";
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
export const tenTeam = (t, dau = "Team") => (/^team\s/i.test(t) ? t : `${dau} ${t}`); // tên đã mở đầu bằng "Team" thì không gọi "Team Team"
const huy = (tt) => h("span", { class: "huy " + RA_SAO[tt][1] }, RA_SAO[tt][0]);
// Bấm là khoá nút tới khi xong, rồi nạp lại trang.
const lam = (nap, viec, noi) => async (e) => {
  const b = e.currentTarget; b.disabled = true;
  try { await viec(); if (noi) bao(noi); await nap(); } catch (x) { baoLoi(x); }
  b.disabled = false;
};

export async function trangViec(goc, maTim) {
  let r, hen, dem, demCu = "";
  const cau = h("textarea", { rows: "2", required: true, maxlength: "4000", "data-loi": "Chưa gõ việc cần giao.", placeholder: "Ví dụ: đọc các tệp trong thư mục Báo giá rồi lập bảng so sánh" });
  const batLai = async () => { await goi("PUT", "/bang-viec/che-do", { che: "chay" }); oCong.dataset.k = ""; await nap(); };
  const baoTat = () => bao("Đã nhận, nhưng công tắc đang Tắt nên việc nằm đợi.", { lau: 9000, ...(r.doi_duoc ? { nutThem: ["Bật lại", batLai] } : {}) });
  const nutGio = nut("Đặt theo giờ", (e) => moGio({}, e.currentTarget), { bt: "viec", "aria-expanded": "false" }), oGio = h("div", { class: "bv-gio", hidden: true });
  const giao = bieuMau([oNhap("Giao việc gì?", cau)], "Giao Zero làm ngay", async () => {
    const v = await goi("POST", "/viec", { ten: "", loi_giao: cau.value.trim(), kieu: "lam", lich: { kieu: "lam_ngay" } });
    cau.value = ""; maTim = v.ma; await nap();
    r.che_do === "tat" ? baoTat() : bao("Đã giao. Xong thì báo ở chuông.");
  }, [nutGio, h("span", { class: "nho" }, "Zero làm nền, xong báo ở chuông.")]);
  // Đặt theo giờ: hỏi giờ ngay dưới ô giao việc, cùng biểu mẫu với chỗ Sửa.
  const veLai = () => (matchMedia("(pointer: coarse)").matches ? nutGio : cau).focus({ preventScroll: true }); // màn cảm ứng thì không vào ô gõ, khỏi bật bàn phím ảo
  function dongGio() { oGio.hidden = true; oGio.replaceChildren(); giao.lastChild.hidden = false; nutGio.setAttribute("aria-expanded", "false"); }
  async function moGio(san, b) {
    b.disabled = true;
    try {
      const f = mauViec({ ten: "", kieu: "lam", gui_cho: "", mau: "", chuyen_gia: "", quy_trinh: "", quyen: "toan_quyen", qua_telegram: false, lich: { kieu: "mot_lan" }, ...san }, await khoMau(), r.co_telegram, "Đặt lịch", async (t) => {
        if (!cau.reportValidity()) return;
        const v = await goi("POST", "/viec", { ...t, loi_giao: cau.value.trim() });
        cau.value = ""; dongGio(); veLai(); maTim = v.ma; await nap();
        r.che_do === "tat" && v.kieu === "lam" ? baoTat() : bao(`Đã đặt "${gonTen(v.ten)}". Lần tới: ${v.lan_toi_chu}.`);
      }, thoiGio, true);
      oGio.replaceChildren(f); oGio.hidden = false; giao.lastChild.hidden = true; nutGio.setAttribute("aria-expanded", "true");
      (cau.value ? f.querySelector("select") : cau).focus({ preventScroll: true });
      f.scrollIntoView({ block: "nearest" });
    } catch (x) { baoLoi(x); }
    b.disabled = false;
  }
  const thoiGio = () => { dongGio(); nutGio.focus({ preventScroll: true }); };
  const oGiao = h("div", { class: "the-kinh khoi" }, giao, oGio);
  escDong(oGiao, () => { if (!oGio.hidden) thoiGio(); });
  const oCong = h("div", { class: "bv-cong" }), cac = new Map();
  const phan = (ten) => { const so = h("span", { class: "bv-so" }), ds = h("div", { class: "ds-the" }); return { ds, so, el: h("section", { class: "bv-phan", hidden: true }, h("h2", {}, ten, " ", so), ds) }; };
  const P = { can: phan("Cần anh chị"), chay: phan("Đang chạy"), goi_y: phan("Gợi ý"), toi: phan("Sắp tới"), tat: phanTat(), xong: phan("Đã xong") };
  function phanTat() { const so = h("span", { class: "bv-so" }), ds = h("div", { class: "ds-the" }); return { ds, so, el: h("details", { class: "viec-xong bv-tat", hidden: true }, h("summary", {}, bieu("mui_ten", 16), "Đang tạm tắt ", so), ds) }; }
  const oDoi = h("p", { class: "hang", hidden: true }, h("span", {}, "Công tắc đang Tắt nên việc tới giờ vẫn nằm đợi."), nut("Bật lại", (e) => lam(nap, batLai)(e), { kieu: "bv-bat" }));
  P.toi.ds.before(oDoi);
  const trong = h("div", { class: "trong", hidden: true }, bieu("viec", 28), h("h2", {}, "Chưa có việc nào"), h("p", {}, "Bấm một câu dưới đây để thử, rồi sửa lại theo ý mình."),
    h("div", { class: "hang" }, VI_DU.map(([c, viec, san]) => nut(c, (e) => { cau.value = viec; san ? moGio(san(), e.currentTarget) : (dongGio(), cau.focus()); cau.scrollIntoView({ block: "center" }); }, { kieu: "nut-vi-du" }))));
  veCong();
  goc.append(oCong, oGiao, P.can.el, P.chay.el, P.goi_y.el, P.toi.el, P.tat.el, P.xong.el, trong);

  function veCong() {
    const che = r?.che_do, k = che + r?.doi_duoc; // chưa có dữ liệu thì vẽ đủ khung mà chưa sáng nấc nào
    if (oCong.dataset.k === k) return;
    oCong.dataset.k = k;
    const giai = h("div", { class: "bv-giai" }, Object.values(CHE_DO).map(([, chu]) => h("p", { class: "nho" }, chu))), xem = (ma) => () => Object.keys(CHE_DO).forEach((m, i) => giai.children[i].classList.toggle("xem", m === ma)); // rê hay tab tới nấc nào thì đọc được nấc đó
    oCong.replaceChildren(h("div", { class: "bv-cong-dau" }, h("strong", { id: "bv-cong" }, "Zero tự làm việc nền"), h("div", { class: "chon-tong", role: "radiogroup", "aria-labelledby": "bv-cong" }, Object.entries(CHE_DO).map(([ma, [ten]]) =>
      h("label", { title: CHE_DO[ma][1], onmouseenter: xem(ma), onmouseleave: xem(che), onfocusin: xem(ma), onfocusout: xem(che) }, h("input", { type: "radio", name: "che-do", value: ma, checked: ma === che, disabled: !r?.doi_duoc, onchange: async () => { try { await goi("PUT", "/bang-viec/che-do", { che: ma }); } catch (e) { baoLoi(e); } oCong.dataset.k = ""; nap(); } }), h("span", {}, ten))))),
    giai); xem(che)();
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
  function xep(p, els) {
    p.el.hidden = !els.length; p.so.textContent = els.length;
    if (els.length !== p.ds.children.length || els.some((e, i) => p.ds.children[i] !== e)) p.ds.replaceChildren(...els);
  }
  function bay() {
    veCong();
    const doiThe = r.can.filter((c) => c.kieu === "the").map((c) => c.viec), chay = r.viec.filter((v) => dangChay(v) && !doiThe.includes(v.ma) || vuaGiao(v)), con = r.viec.filter((v) => !dangChay(v) && !vuaGiao(v) && !xongHan(v) && !(r.can.some((c) => c.viec === v.ma && !["tu_gui", "ra"].includes(c.kieu)) && !v.bat));
    xep(P.can, r.can.map((c) => o("c" + c.kieu + (c.the?.ma || c.lan || c.viec), c, (d) => CAN[d.kieu](d, nap))));
    xep(P.chay, [...chay.map(viecO), ...r.team.map((d) => o("t" + d.ma, { ...d, tat: r.che_do === "tat" }, veTeam)), ...r.dai.map((d) => o("d" + d.ma, d, veDai))]);
    xep(P.goi_y, r.goi_y.map((g) => o("g" + g.ma, g, (d) => veGoiY(d, nap))));
    xep(P.toi, con.filter((v) => v.bat).map(viecO)); xep(P.tat, con.filter((v) => !v.bat).map(viecO));
    oDoi.hidden = !r.doi_duoc || !r.viec.some((v) => v.dang_doi);
    xep(P.xong, r.xong.map((x) => o("x" + x.lan, x, (d) => veXong(d, nap))));
    trong.hidden = Object.values(P).some((p) => !p.el.hidden);
    if (maTim) {
      const e = [...P.can.ds.children].find((x) => x.dataset.viec === maTim) || [...cac].filter(([k, c]) => k.slice(1) === maTim && c.el.isConnected).map(([, c]) => c.el)[0] || [...goc.querySelectorAll("[data-viec]")].find((x) => x.dataset.viec === maTim);
      if (e) { maTim = null; if (P.tat.ds.contains(e)) P.tat.el.open = true; if ("open" in e) e.open = true; e.scrollIntoView({ block: "center" }); e.classList.add("chi-vao"); } else if (!dem) dem = setTimeout(() => { maTim = null; }, 6000);
    }
  }
  async function nap() {
    clearTimeout(hen);
    if (!goc.isConnected) return;
    if (!document.hidden) {
      try {
        r = await lay("/bang-viec");
        const moi = [r.can.length, r.viec.filter((v) => dangChay(v) || vuaGiao(v)).length, r.team.length, r.dai.length].join();
        if (demCu !== moi) { demCu = moi; dispatchEvent(new Event("viec-doi")); } // dòng đếm ở thanh trên đổi theo ngay, không đợi lần hỏi kế
        goc.querySelector(":scope > .bao")?.remove(); bay(); } catch (e) { if (!r) { goc.querySelector(":scope > .bao")?.remove(); goc.append(khoiLoi(e, nap)); } }
    }
    clearTimeout(hen);
    hen = setTimeout(nap, 3000);
  }
  await nap();
}

// ---------- cần anh chị ----------
const moTeam = (d) => h("a", { class: "nut-chu", href: "#/team/" + d.phong }, "Mở team", bieu("mui_ten", 14));
const canThe = (d, ten, ...con) => h("article", { class: "the-kinh viec bv-can", "data-viec": d.viec || "" }, h("h2", {}, ten), con);
// Lệnh máy thì dòng đầu đã nói bằng lời Zero muốn làm gì, dòng lệnh thô gập lại. Thứ gửi bằng ứng dụng thì vẫn bày đủ, vì đó là chữ sẽ tới tay người khác.
function gapLenh(el, t) {
  const dl = t.cong_cu === "Bash" && el.querySelector(":scope > .tham-so");
  if (dl) { dl.previousElementSibling.textContent = "Đồng ý là cho làm đúng một lần này."; const cho = dl.nextElementSibling; cho.before(h("details", { class: "viec-xong" }, h("summary", {}, bieu("mui_ten", 16), "Xem lệnh máy"), dl)); }
  return el;
}
const CAN = {
  the: (d, nap) => canThe(d, d.ten, gapLenh(veThe(d.the, async (t, dongY) => { await goi("POST", "/the/" + t.ma, { dong_y: dongY }); await nap(); }), d.the), mo(d.hoi_thoai, d.the.tin, "Mở cuộc trò chuyện")),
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
        h("div", { class: "hang" }, nut("Nhận phần này", lam_("/phan/" + p.so, { nhan: true }), { kieu: "nut-xac-nhan" }), hoi("Cho làm lại", "Dặn thêm điều gì?", (loi) => lam_("/phan/" + p.so, { nhan: false, loi }))))),
      d.trang_thai === "loi" && [h("p", { class: "nhieu-dong" }, d.loi), h("div", { class: "hang" }, nut("Thử lại", lam_("/lam-lai"), { bt: "thu_lai", kieu: "nut-xac-nhan" }), nut("Bỏ việc", lam_("/bo")))], moTeam(d));
  },
  hong(d, nap) {
    const o = h("div"), chay = () => goi("POST", `/viec/${d.viec}/chay`), nutSua = nut("Sửa lời giao", () => sua(), { bt: "sua" }), thoi = () => { o.replaceChildren(); nutSua.focus(); }, sua = () => {
      const giao = h("textarea", { rows: "3", required: true, maxlength: "4000", value: d.loi_giao, "data-loi": "Chưa viết việc cần làm." });
      o.replaceChildren(bieuMau([oNhap("Việc cần làm", giao)], "Giao lại", async () => { await goi("PATCH", "/viec/" + d.viec, { loi_giao: giao.value.trim() }); await chay(); giao.defaultValue = giao.value; await nap(); }, nut("Thôi", thoi)));
      giao.defaultValue = d.loi_giao; giao.focus();
    };
    escDong(o, thoi);
    return canThe(d, d.ten, h("p", {}, huy("hong"), " ", h("span", { class: "nho" }, lucNao(d.luc, true))), h("p", { class: "nhieu-dong" }, d.loi), o,
    h("div", { class: "hang" }, nutSua, nut("Chạy lại", lam(nap, chay), { bt: "thu_lai" }), nut("Bỏ qua", lam(nap, () => goi("POST", `/bang-viec/lan/${d.lan}/xem`))), mo(d.hoi_thoai, d.tin, "Xem đã làm gì")));
  },
  nghi(d, nap) {
    const o = d.dieu.map((x) => h("label", { class: "o-chon" }, h("input", { type: "checkbox", value: x, checked: true }), h("span", {}, x))), them = h("textarea", { rows: "1", maxlength: "1000", placeholder: "Chỗ khác cần sửa", "aria-label": "Chỗ khác cần sửa" });
    return canThe(d, d.ten, docTaiCho({ chu: d.chu, hoi_thoai: d.hoi_thoai, tin: d.tin }), h("div", { class: "con-nghi" }, bieu("hoi", 18), h("div", { class: "khoi" }, h("strong", {}, "Máy kiểm chưa đạt. Tích chỗ cần làm lại:"), o, them,
      h("div", { class: "hang" }, nut("Dùng kết quả", lam(nap, () => goi("POST", `/bang-viec/lan/${d.lan}/xem`)), { kieu: "nut-xac-nhan" }),
        nut("Làm lại phần đã tích", lam(nap, () => goi("POST", `/bang-viec/lan/${d.lan}/lam-lai`, { cho: [...o.map((x) => x.firstChild).filter((x) => x.checked).map((x) => x.value), them.value] })), { bt: "thu_lai" })))));
  },
  ra: (d, nap) => canThe(d, d.ten, h("p", {}, h("strong", {}, "Còn cần việc này không? "), `Từ ${lucNao(d.tu, true)}: chạy ${d.chay} lần, ${d.co_ich} lần có ích${d.tien ? `, tốn khoảng ${d.tien} đô` : ""}. Chưa trả lời thì việc vẫn chạy.`), h("div", { class: "hang" },
    nut("Vẫn cần", lam(nap, () => goi("POST", `/bang-viec/viec/${d.viec}/ra`, { con_can: true })), { kieu: "nut-xac-nhan" }), nut("Tắt việc này", lam(nap, () => goi("POST", `/bang-viec/viec/${d.viec}/ra`, { con_can: false }), "Đã tắt. Bật lại được ở phần Sắp tới.")))),
  tu_gui: (d, nap) => canThe(d, d.ten, h("p", {}, h("strong", {}, "Cho việc này tự gửi từ lần sau? "), "Anh chị đã bấm Đồng ý 5 lần liền."), h("div", { class: "hang" },
    nut("Cho tự gửi", lam(nap, () => goi("PATCH", "/viec/" + d.viec, { tu_chay: true }), "Từ lần sau việc này tự gửi."), { kieu: "nut-xac-nhan" }), nut("Vẫn hỏi trước", lam(nap, () => goi("PATCH", "/viec/" + d.viec, { tu_chay: false }))))),
};

// ---------- gợi ý, việc dài, đã xong ----------
function veGoiY(g, nap) {
  const giao = h("textarea", { rows: "3", maxlength: "8000", value: g.loi_giao, "aria-label": "Lời giao" });
  giao.defaultValue = g.loi_giao;
  const tuLam = async () => {
    const { doi } = await goi("POST", "/cua-toi", { loai: "viec", ten: g.ten, ghi_chu: g.vi_sao });
    await goi("POST", "/goi-y/" + g.ma, { nhan: false });
    bao("Đã ghi vào Của tôi để anh chị tự làm.", { hoanTac: async () => { if (doi) await goi("POST", "/cua-toi/hoan-tac/" + doi); await goi("POST", `/goi-y/${g.ma}/lay-lai`); await nap(); } });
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
const veDai = (d) => h("article", { class: "the-kinh viec" }, h("h2", {}, d.ten), h("p", {}, h("span", { class: "xoay" }), `Việc dài, xong ${d.xong} trên ${d.tong} mục`), h("progress", { max: d.tong, value: d.xong }), mo(d.hoi_thoai, d.tin, "Mở cuộc trò chuyện"));

// Các lần đã chạy của một việc: vì sao chạy, làm những bước nào, ra gì.
function cacLan(ma, nap) {
  const o = h("div", { class: "khoi" }, h("p", { class: "nho" }, "Đang mở…"));
  const tai = async () => {
    try {
      const ds = await lay("/bang-viec/viec/" + ma);
      o.replaceChildren(...(ds.length ? ds.map((c, i) => h("div", { class: "ket-qua" }, h("p", {}, huy(c.trang_thai), " ", h("span", { class: "nho" }, [lucNao(c.luc, true), c.ms && baoLau(c.ms)].filter(Boolean).join(", "))), h("p", { class: "nho" }, "Vì sao chạy: ", c.vi_sao),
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
    h("summary", {}, h("span", { class: "bv-ten" }, h("strong", {}, x.ten), h("span", { class: "nho bv-mot" }, x.chu)), h("span", { class: "bv-phai" }, x.trang_thai !== "xong" && huy(x.trang_thai), h("span", { class: "nho" }, lucNao(x.luc))), bieu("mui_ten", 16)), than);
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
      return [g.trang_thai === "dang" && h("span", { class: "xoay" }), h("span", { class: "nho" }, g.trang_thai === "cho_lai" ? `Thử lại lúc ${lucNao(g.lai_luc, true)}` : b ? `Bước ${b.thu} trên ${g.cac_buoc.length}: ${b.ten}` : `Đang làm từ ${lucNao(g.luc)}`)];
    }
    if (vuaGiao(v)) return [h("span", { class: "xoay" }), h("span", { class: "nho" }, "Đang bắt đầu")];
    if (!v.bat) return [h("span", { class: "nho" }, "Đang tạm tắt")];
    return [h("span", { class: "nho" }, v.dang_doi ? "Đợi bật công tắc" : v.lan_toi_chu || v.lich_chu)];
  }
  function lanGanNhat() {
    const g = v.gan_nhat;
    if (!g) return null;
    return h("div", { class: "ket-qua" },
      h("p", {}, huy(g.chua_lam ? "chua_lam" : g.trang_thai), " ", h("span", { class: "nho" }, `${lucNao(g.luc, true)}${g.tre ? ", chạy trễ" : ""}`)),
      g.cac_buoc.length ? veBuoc(g.cac_buoc, nap) : v.kieu === "lam" && h("p", { class: "ba-dong" }, ["hong", "cho_lai"].includes(g.trang_thai) ? g.loi : g.chu),
      !g.cac_buoc.length && mo(g.hoi_thoai, g.tin, g.trang_thai === "dang" ? "Xem đang làm" : XEM_DU));
  }
  function ve() {
    dangSua = false;
    el.classList.toggle("tat", !v.bat && !dangChay(v));
    dau.replaceChildren(h("span", { class: "bv-ten" }, h("strong", {}, v.ten), h("span", { class: "nho bv-mot" }, v.kieu === "nhac" ? "Nhắc anh chị" : [v.nguoi_lam + (v.theo_doi ? " theo dõi, có gì mới thì gợi ý" : " làm"), v.ten_quy_trinh && "theo quy trình " + v.ten_quy_trinh].filter(Boolean).join(" "))),
      h("span", { class: "bv-phai" }, trangThai()), bieu("mui_ten", 16));
    than.replaceChildren(...[
      h("p", { class: "viec-lich" }, bieu(v.kieu === "nhac" ? "chuong" : "viec", 15), v.lich.kieu === "lam_ngay" ? "Giao làm ngay" : v.lich_chu, !MOT_LAN.includes(v.lich.kieu) && v.bat && v.lan_toi_chu && !v.dang_doi && `. Lần tới: ${v.lan_toi_chu}`),
      h("p", { class: "nho nhieu-dong" }, v.kieu === "nhac" ? "Câu nhắc: " : "Việc giao: ", v.loi_giao),
      v.kieu === "lam" && h("p", { class: "nho" }, [`Quyền: ${QUYEN[v.quyen][0]}`, v.qua_telegram && "báo kết quả qua Telegram", v.tu_chay && (v.gui_cho === "khach" ? "đang tự gửi khi đúng câu mẫu" : "đang tự gửi, không hỏi trước"), v.model_nhe && `chạy tốt 10 lần liền nên đang dùng model nhẹ hơn (${v.model_nhe})`].filter(Boolean).join(", ")),
      v.gui_cho === "khach" && !v.mau && v.bam_lien >= 5 && h("p", { class: "nho" }, "Muốn việc này tự gửi cho khách thì bấm Sửa rồi thêm câu mẫu."),
      lanGanNhat(),
      h("div", { class: "hang" }, v.kieu === "lam" && !dangChay(v) && !vuaGiao(v) && !v.dang_doi && nut("Chạy ngay", bam(() => goi("POST", duong + "/chay")), { bt: "chay" }), nutSua,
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
    try { kho = await khoMau(); } catch (x) { b.disabled = false; return baoLoi(x); }
    dangSua = true;
    than.replaceChildren(mauViec(v, kho, coTelegram(), "Lưu", async (t) => {
      const { lich, ...con } = t;
      await vaCap(JSON.stringify(v.lich) === JSON.stringify(lich) ? con : t);
      bao(v.lan_toi_chu ? `Đã lưu. Lần tới: ${v.lan_toi_chu}.` : "Đã lưu.");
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
const khoMau = async () => { const [nguoiLam, quyTrinh] = await Promise.all([lay("/quy-trinh/nguoi-lam"), lay("/quy-trinh")]); return { nguoiLam, quyTrinh }; };
// moi: đặt mới, việc cần làm đã gõ ở ô ngoài nên chỉ hỏi giờ và làm hay nhắc, còn lại đã có mặc định và gập lại
function mauViec(v, { nguoiLam, quyTrinh }, coTelegram, nhanNut, gui_, thoi, moi) {
  const chon = (co, cap) => h("select", {}, cap.map(([ma, ten]) => h("option", { value: ma, selected: ma === co }, ten)));
  const ten = h("input", { type: "text", required: !moi, maxlength: "120", value: v.ten, placeholder: moi ? "Để trống thì Zero tự đặt" : null, "data-loi": "Chưa đặt tên việc." }), kieu = chon(v.kieu, [["lam", moi ? "Zero làm" : "Zero làm rồi báo kết quả"], ["nhac", "Chỉ nhắc tôi"]]);
  const giao = !moi && h("textarea", { rows: "3", required: true, value: v.loi_giao, "data-loi": "Chưa viết việc cần làm." }), gui = chon(v.gui_cho, [["", "Không gửi cho ai"], ["nguoi_nha", "Người nhà, nhân viên"], ["khach", "Khách, người ngoài"]]);
  const mau = h("textarea", { rows: "2", value: v.mau, placeholder: "Chào {tên}, mai {giờ} mình có hẹn nhé." });
  const ai = chon(v.chuyen_gia, [["", "Zero"], ...nguoiLam.map((c) => [c.ma, c.ten])]), qt = chon(v.quy_trinh, [["", "Không theo quy trình"], ...quyTrinh.map((q) => [q.ma, q.ten])]), quyen = chon(v.quyen, Object.entries(QUYEN).map(([ma, [t]]) => [ma, t]));
  const tg = h("input", { type: "checkbox", checked: v.qua_telegram, disabled: !coTelegram }), oTg = h("div", { class: "o" + (coTelegram ? "" : " bv-mo") }, h("label", { class: "o-chon" }, tg, "Báo kết quả qua Telegram"),
    h("p", { class: "nho" }, coTelegram ? "Không chọn thì kết quả chỉ hiện ở chuông." : ["Anh chị chưa nối Telegram nên kết quả báo ở chuông. ", h("a", { href: "#/ung-dung" }, "Nối ở trang Ứng dụng"), "."]));
  const oGui = oNhap("Có gửi chữ cho ai khác không", gui), oAi = oNhap("Ai làm", ai), oQt = oNhap("Quy trình", qt), oQuyen = oNhap("Quyền", quyen, " ");
  const oMau = oNhap("Câu mẫu gửi khách", mau, "Chỗ thay đổi để trong ngoặc { }. Bấm Đồng ý 5 lần liền thì Zero được tự gửi, chỉ khi đúng câu này.");
  const anHien = () => { const nhac = kieu.value === "nhac"; [oGui, oTg, oQt, oQuyen].forEach((o) => { o.hidden = nhac; }); oAi.hidden = nhac || !!qt.value || !nguoiLam.length; oQt.hidden ||= !quyTrinh.length; oMau.hidden = oGui.hidden || gui.value !== "khach";
    oQuyen.lastChild.textContent = quyen.value === "toan_quyen" && gui.value ? GUI_RA : QUYEN[quyen.value][1]; };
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
