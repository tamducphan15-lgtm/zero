// Trang Việc: mọi thứ chạy phía sau ở một chỗ. Cần anh chị quyết gì, đang chạy gì, sắp tới gì, nên làm gì, đã xong gì.
import { h, bieu, nut, khoiLoi, bieuMau, oNhap, bao, baoLoi, baoLau, lucNao } from "./dom.js";
import { goi, lay } from "./goi.js";
import { veBuoc, quyet } from "./chay-buoc.js";
import { veThe } from "./tin.js";

const THU = ["Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ nhật"];
const VI_DU = ["Tóm tắt các tệp mới trong thư mục làm việc", "15 phút nữa nhắc tôi gọi lại cho kho", "7 giờ sáng mỗi ngày báo doanh thu hôm qua", "Mỗi sáng xem tệp đơn hàng, có đơn trễ thì gợi ý việc nên làm"];
const RA_SAO = { dang: ["Đang làm", ""], xong: ["Xong", "tot"], hong: ["Không làm được", "loi"], dung: ["Đã dừng", ""], cho_lai: ["Chưa được, sẽ thử lại", "cho"], cho_nguoi: ["Đợi anh chị", "cho"] };
const CHE_DO = { tat: ["Tắt", "Việc nền và việc theo lịch nằm đợi. Trò chuyện, lời nhắc vẫn chạy."], quan_sat: ["Quan sát", "Tới giờ thì Zero chỉ xem và gợi ý, không tự làm."], chay: ["Tự chạy", "Tới giờ là làm. Thứ gửi ra ngoài vẫn hỏi theo từng việc."] };
const QUYEN = { doc: ["Chỉ đọc", "Không ghi tệp, không gửi, không sửa gì."], de_xuat: ["Đề xuất", "Làm được, nhưng gửi hay đổi gì ở ngoài cũng luôn hỏi trước."], toan_quyen: ["Toàn quyền", "Bấm Đồng ý 5 lần liền thì hỏi có cho tự gửi không."] };
const MOT_LAN = ["mot_lan", "lam_ngay"], DANG = ["dang", "cho_lai"];
const xongHan = (v) => !v.bat && MOT_LAN.includes(v.lich.kieu) && v.gan_nhat;
const dangChay = (v) => DANG.includes(v.gan_nhat?.trang_thai);
const mo = (ht, tin, chu) => ht && h("a", { class: "nut-chu", href: `#/tro-chuyen/${ht}${tin ? "/" + tin : ""}` }, chu, bieu("mui_ten", 14));
const huy = (tt) => h("span", { class: "huy " + RA_SAO[tt][1] }, RA_SAO[tt][0]);
// Bấm là khoá nút tới khi xong, rồi nạp lại trang.
const lam = (nap, viec, noi) => async (e) => {
  const b = e.currentTarget; b.disabled = true;
  try { await viec(); if (noi) bao(noi); await nap(); } catch (x) { baoLoi(x); }
  b.disabled = false;
};

export async function trangViec(goc, maTim) {
  let r, hen, dem;
  const cau = h("textarea", { rows: "2", required: true, maxlength: "4000", placeholder: "Ví dụ: đọc các tệp trong thư mục Báo giá rồi lập bảng so sánh" });
  const giao = bieuMau([oNhap("Giao việc gì?", cau)], "Làm ngay phía sau", async () => {
    const v = await goi("POST", "/viec", { ten: "", loi_giao: cau.value.trim(), kieu: "lam", lich: { kieu: "lam_ngay" } });
    cau.value = ""; maTim = v.ma; await nap();
    bao(r.che_do === "tat" ? "Đã nhận, nhưng công tắc đang Tắt nên việc nằm đợi." : "Đã giao. Xong thì báo ở chuông.");
  }, nut("Đặt theo giờ", async (e) => {
    if (!cau.reportValidity()) return;
    const b = e.currentTarget; b.disabled = true;
    try {
      const ht = (await goi("POST", "/hoi-thoai")).ma;
      await goi("POST", `/hoi-thoai/${ht}/tin`, { chu: "Đặt việc theo lịch: " + cau.value.trim(), tep: [] });
      location.hash = "#/tro-chuyen/" + ht;
    } catch (x) { baoLoi(x); b.disabled = false; }
  }, { bt: "viec" }));
  const oCong = h("div", { class: "bv-cong" }), cac = new Map();
  const phan = (ten) => { const so = h("span", { class: "bv-so" }), ds = h("div", { class: "ds-the" }); return { ds, so, el: h("section", { class: "bv-phan", hidden: true }, h("h2", {}, ten, " ", so), ds) }; };
  const P = { can: phan("Cần anh chị"), chay: phan("Đang chạy"), goi_y: phan("Gợi ý"), toi: phan("Sắp tới"), xong: phan("Đã xong") };
  const trong = h("div", { class: "trong", hidden: true }, bieu("viec", 28), h("h2", {}, "Chưa có việc nào"), h("p", {}, "Bấm một câu dưới đây để thử, rồi sửa lại theo ý mình."),
    h("div", { class: "hang" }, VI_DU.map((c) => nut(c, () => { cau.value = c; cau.focus(); }, { kieu: "nut-vi-du" }))));
  goc.append(oCong, h("div", { class: "the-kinh" }, giao), P.can.el, P.chay.el, P.goi_y.el, P.toi.el, P.xong.el, trong);

  function veCong() {
    const k = r.che_do + r.doi_duoc;
    if (oCong.dataset.k === k) return;
    oCong.dataset.k = k;
    oCong.replaceChildren(h("div", { class: "bv-cong-dau" }, h("strong", { id: "bv-cong" }, "AI tự vận hành"), h("div", { class: "chon-tong", role: "radiogroup", "aria-labelledby": "bv-cong" }, Object.entries(CHE_DO).map(([ma, [ten]]) =>
      h("label", {}, h("input", { type: "radio", name: "che-do", value: ma, checked: ma === r.che_do, disabled: !r.doi_duoc, onchange: async () => { try { await goi("PUT", "/bang-viec/che-do", { che: ma }); } catch (e) { baoLoi(e); } oCong.dataset.k = ""; nap(); } }), h("span", {}, ten))))),
    h("p", { class: "nho" }, CHE_DO[r.che_do][1]));
  }
  // Ô nào chữ y nguyên thì giữ nguyên phần tử, ô đang gõ dở thì không vẽ lại.
  function o(khoa, d, ve) {
    const k = JSON.stringify(d), cu = cac.get(khoa);
    if (cu && (cu.k === k || [...cu.el.querySelectorAll("textarea, input[type=text]")].some((x) => x === document.activeElement || x.value !== x.defaultValue && x.offsetParent))) return cu.el;
    const el = ve(d), moRa = cu?.el.open;
    if (moRa) el.open = true;
    cac.set(khoa, { k, el });
    return el;
  }
  const viecO = (v) => { const c = cac.get("v" + v.ma); if (c) { c.moi(v); return c.el; } const m = the(v, nap); cac.set("v" + v.ma, m); return m.el; };
  function xep(p, els) {
    p.el.hidden = !els.length; p.so.textContent = els.length;
    if (els.length !== p.ds.children.length || els.some((e, i) => p.ds.children[i] !== e)) p.ds.replaceChildren(...els);
  }
  function bay() {
    veCong();
    const chay = r.viec.filter(dangChay), toi = r.viec.filter((v) => !dangChay(v) && !xongHan(v) && !(r.can.some((c) => c.viec === v.ma && !["tu_gui", "ra"].includes(c.kieu)) && !v.bat));
    xep(P.can, r.can.map((c) => o("c" + c.kieu + (c.the?.ma || c.lan || c.viec), c, (d) => CAN[d.kieu](d, nap))));
    xep(P.chay, [...chay.map(viecO), ...r.dai.map((d) => o("d" + d.ma, d, veDai))]);
    xep(P.goi_y, r.goi_y.map((g) => o("g" + g.ma, g, (d) => veGoiY(d, nap))));
    xep(P.toi, toi.map(viecO));
    xep(P.xong, r.xong.map((x) => o("x" + x.lan, x, (d) => veXong(d, nap))));
    trong.hidden = Object.values(P).some((p) => !p.el.hidden);
    if (maTim) {
      const e = [...cac].filter(([k, c]) => k.slice(1) === maTim && c.el.isConnected).map(([, c]) => c.el)[0] || [...goc.querySelectorAll("[data-viec]")].find((x) => x.dataset.viec === maTim);
      if (e) { maTim = null; if ("open" in e) e.open = true; e.scrollIntoView({ block: "center" }); e.classList.add("chi-vao"); } else if (!dem) dem = setTimeout(() => { maTim = null; }, 6000);
    }
  }
  async function nap() {
    clearTimeout(hen);
    if (!goc.isConnected) return;
    if (!document.hidden) {
      try { r = await lay("/bang-viec"); goc.querySelector(":scope > .bao")?.remove(); bay(); } catch (e) { if (!r) { goc.querySelector(":scope > .bao")?.remove(); goc.append(khoiLoi(e, nap)); } }
    }
    clearTimeout(hen);
    hen = setTimeout(nap, 3000);
  }
  await nap();
}

// ---------- cần anh chị ----------
const canThe = (d, ten, ...con) => h("article", { class: "the-kinh viec bv-can", "data-viec": d.viec || "" }, h("h2", {}, ten), con);
const CAN = {
  the: (d, nap) => canThe(d, d.ten, veThe(d.the, async (t, dongY) => { await goi("POST", "/the/" + t.ma, { dong_y: dongY }); await nap(); }), mo(d.hoi_thoai, d.the.tin, "Mở cuộc trò chuyện")),
  buoc(d, nap) {
    const doi = d.cac_buoc.filter((b) => ["hoi", "hong"].includes(b.trang_thai)), truoc = d.cac_buoc.filter((b) => b.loai === "lam" && b.trang_thai === "xong" && b.thu < doi[0].thu).pop();
    return canThe(d, d.ten, truoc && h("div", { class: "ket-qua" }, h("p", { class: "nho" }, "Kết quả bước ", truoc.ten), h("p", { class: "ba-dong" }, truoc.chu), mo(truoc.hoi_thoai, truoc.tin, "Xem đủ")),
      doi.map((b) => h("div", { class: "khoi" }, h("p", { class: "nhieu-dong" }, h("strong", {}, b.ten + ": "), b.loi), quyet(b, nap))),
      h("details", { class: "viec-xong" }, h("summary", {}, bieu("mui_ten", 16), "Các bước"), veBuoc(d.cac_buoc, nap)));
  },
  hong: (d, nap) => canThe(d, d.ten, h("p", {}, huy("hong"), " ", h("span", { class: "nho" }, lucNao(d.luc, true))), h("p", { class: "nhieu-dong" }, d.loi),
    h("div", { class: "hang" }, nut("Chạy lại", lam(nap, () => goi("POST", `/viec/${d.viec}/chay`)), { bt: "thu_lai", kieu: "nut-xac-nhan" }), nut("Bỏ qua", lam(nap, () => goi("POST", `/bang-viec/lan/${d.lan}/xem`))), mo(d.hoi_thoai, d.tin, "Xem đã làm gì"))),
  nghi(d, nap) {
    const o = d.dieu.map((x) => h("label", { class: "o-chon" }, h("input", { type: "checkbox", value: x, checked: true }), h("span", {}, x))), them = h("textarea", { rows: "1", maxlength: "1000", placeholder: "Chỗ khác cần sửa", "aria-label": "Chỗ khác cần sửa" });
    return canThe(d, d.ten, h("p", { class: "ba-dong" }, d.chu), mo(d.hoi_thoai, d.tin, "Xem đủ"), h("div", { class: "con-nghi" }, bieu("hoi", 18), h("div", { class: "khoi" }, h("strong", {}, "Máy kiểm chưa đạt. Tích chỗ cần làm lại:"), o, them,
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
  return h("article", { class: "the-kinh viec", "data-viec": g.ma }, h("h2", {}, g.ten), h("p", { class: "nhieu-dong" }, g.vi_sao), h("p", { class: "nho" }, [g.nguon && "Thấy ở: " + g.nguon, g.nguoi_lam + " làm", g.lich_chu].filter(Boolean).join(". ")),
    h("details", { class: "viec-xong" }, h("summary", {}, bieu("mui_ten", 16), "Lời giao"), g.viec ? h("p", { class: "nho nhieu-dong" }, g.loi_giao) : giao),
    h("div", { class: "hang" }, nut(g.lich_chu ? "Đặt việc này" : "Làm việc này", lam(nap, async () => { giao.defaultValue = giao.value; await goi("POST", "/goi-y/" + g.ma, { nhan: true, loi_giao: giao.value }); }, "Đã nhận."), { kieu: "nut-xac-nhan" }),
      nut("Không", lam(nap, async () => {
        await goi("POST", "/goi-y/" + g.ma, { nhan: false });
        bao("Đã bỏ. Chuyện này không nêu lại nữa.", { hoanTac: async () => { await goi("POST", `/goi-y/${g.ma}/lay-lai`); await nap(); } });
      }))));
}
const veDai = (d) => h("article", { class: "the-kinh viec" }, h("h2", {}, d.ten), h("p", {}, h("span", { class: "xoay" }), `Việc dài, xong ${d.xong} trên ${d.tong} mục`), h("progress", { max: d.tong, value: d.xong }), mo(d.hoi_thoai, d.tin, "Mở cuộc trò chuyện"));

// Các lần đã chạy của một việc: vì sao chạy, làm những bước nào, ra gì.
function cacLan(ma, nap) {
  const o = h("div", { class: "khoi" }, h("p", { class: "nho" }, "Đang mở…"));
  const tai = async () => {
    try {
      const ds = await lay("/bang-viec/viec/" + ma);
      o.replaceChildren(...(ds.length ? ds.map((c) => h("div", { class: "ket-qua" }, h("p", {}, huy(c.trang_thai), " ", h("span", { class: "nho" }, [lucNao(c.luc, true), c.ms && baoLau(c.ms)].filter(Boolean).join(", "))), h("p", { class: "nho" }, "Vì sao chạy: ", c.vi_sao),
        c.loi && h("p", { class: "nhieu-dong" }, c.loi), c.cac_buoc.length ? veBuoc(c.cac_buoc, async () => { await tai(); await nap(); }) : c.chu && h("p", {}, c.chu),
        c.buoc.length > 0 && h("details", {}, h("summary", {}, bieu("mui_ten", 16), `${c.buoc.length} thao tác`), h("ul", { class: "bv-buoc" }, c.buoc.map((b) => h("li", { class: "nho" }, bieu(b.xong ? "xong" : "dong", 14), b.nhan)))),
        !c.cac_buoc.length && mo(c.hoi_thoai, c.tin, "Mở câu trả lời"))) : [h("p", { class: "nho" }, "Chưa chạy lần nào.")]));
    } catch (e) { o.replaceChildren(khoiLoi(e, tai)); }
  };
  tai();
  return o;
}
function veXong(x, nap) {
  const than = h("div", { class: "khoi" });
  return h("details", { class: "the-kinh bv-dong", "data-viec": x.viec, ontoggle: (e) => { if (e.target === e.currentTarget && e.target.open && !than.children.length) than.append(cacLan(x.viec, nap)); } },
    h("summary", {}, h("span", { class: "bv-ten" }, h("strong", {}, x.ten), h("span", { class: "nho bv-mot" }, x.chu)), h("span", { class: "bv-phai" }, x.trang_thai !== "xong" && huy(x.trang_thai), h("span", { class: "nho" }, lucNao(x.luc))), bieu("mui_ten", 16)), than);
}

// ---------- một việc: đang chạy hay sắp tới ----------
function the(v, nap) {
  const duong = "/viec/" + v.ma, dau = h("summary"), than = h("div", { class: "khoi" }), el = h("details", { class: "the-kinh viec bv-dong", "data-viec": v.ma }, dau, than);
  let dangSua = false, moLan = false;
  const bam = (viecLam, noi) => lam(nap, viecLam, noi);
  const vaCap = async (t) => { v = await goi("PATCH", duong, t); ve(); };

  function trangThai() {
    const g = v.gan_nhat;
    if (dangChay(v)) {
      const b = g.cac_buoc.find((x) => x.trang_thai === "dang");
      return [g.trang_thai === "dang" && h("span", { class: "xoay" }), h("span", { class: "nho" }, g.trang_thai === "cho_lai" ? `Thử lại lúc ${lucNao(g.lai_luc, true)}` : b ? `Bước ${b.thu} trên ${g.cac_buoc.length}: ${b.ten}` : `Đang làm từ ${lucNao(g.luc)}`)];
    }
    if (!v.bat) return [h("span", { class: "nho" }, "Đang tạm tắt")];
    return [h("span", { class: "nho" }, v.dang_doi ? "Đợi bật công tắc" : v.lan_toi_chu || v.lich_chu)];
  }
  function lanGanNhat() {
    const g = v.gan_nhat;
    if (!g) return null;
    return h("div", { class: "ket-qua" },
      h("p", {}, huy(g.trang_thai), " ", h("span", { class: "nho" }, `${lucNao(g.luc, true)}${g.tre ? ", chạy trễ" : ""}`)),
      g.cac_buoc.length ? veBuoc(g.cac_buoc, nap) : v.kieu === "lam" && h("p", { class: "ba-dong" }, ["hong", "cho_lai"].includes(g.trang_thai) ? g.loi : g.chu),
      !g.cac_buoc.length && mo(g.hoi_thoai, g.tin, g.trang_thai === "dang" ? "Xem đang làm" : "Mở câu trả lời"));
  }
  function ve() {
    dangSua = false;
    el.classList.toggle("tat", !v.bat && !dangChay(v));
    dau.replaceChildren(h("span", { class: "bv-ten" }, h("strong", {}, v.ten), h("span", { class: "nho bv-mot" }, v.kieu === "nhac" ? "Nhắc anh chị" : [v.nguoi_lam + (v.theo_doi ? " theo dõi, có gì mới thì gợi ý" : " làm"), v.ten_quy_trinh && "theo quy trình " + v.ten_quy_trinh].filter(Boolean).join(" "))),
      h("span", { class: "bv-phai" }, trangThai()), bieu("mui_ten", 16));
    than.replaceChildren(...[
      h("p", { class: "viec-lich" }, bieu(v.kieu === "nhac" ? "chuong" : "viec", 15), v.lich_chu, v.bat && v.lan_toi_chu && !v.dang_doi && `. Lần tới: ${v.lan_toi_chu}`),
      h("p", { class: "nho nhieu-dong" }, v.kieu === "nhac" ? "Câu nhắc: " : "Việc giao: ", v.loi_giao),
      v.kieu === "lam" && h("p", { class: "nho" }, [`Quyền: ${QUYEN[v.quyen][0]}`, v.qua_telegram && "báo kết quả qua Telegram", v.tu_chay && (v.gui_cho === "khach" ? "đang tự gửi khi đúng câu mẫu" : "đang tự gửi, không hỏi trước"), v.model_nhe && `chạy tốt 10 lần liền nên đang dùng model nhẹ hơn (${v.model_nhe})`].filter(Boolean).join(", ")),
      v.gui_cho === "khach" && !v.mau && v.bam_lien >= 5 && h("p", { class: "nho" }, "Muốn việc này tự gửi cho khách thì bấm Sửa rồi thêm câu mẫu."),
      lanGanNhat(),
      h("div", { class: "hang" }, v.kieu === "lam" && !dangChay(v) && nut("Chạy ngay", bam(() => goi("POST", duong + "/chay")), { bt: "chay" }), nut("Sửa", sua, { bt: "sua" }),
        !MOT_LAN.includes(v.lich.kieu) && nut(v.bat ? "Tạm tắt" : "Bật lại", bam(() => vaCap({ bat: !v.bat }))), v.tu_chay && nut("Hỏi lại trước khi gửi", bam(() => vaCap({ tu_chay: false }))),
        nut("Xoá", (e) => xoa(e.currentTarget), { bt: "xoa", kieu: "nut-nguy" })),
      v.kieu === "lam" && v.gan_nhat && h("details", { class: "viec-xong", open: moLan, ontoggle: (e) => { if (e.target !== e.currentTarget) return; moLan = e.target.open; if (moLan && e.target.children.length < 2) e.target.append(cacLan(v.ma, nap)); } }, h("summary", {}, bieu("mui_ten", 16), "Các lần đã chạy")),
    ].filter(Boolean));
  }
  async function xoa(b) {
    b.disabled = true;
    try { await goi("DELETE", duong); } catch (e) { b.disabled = false; return baoLoi(e); }
    bao(`Đã xoá việc "${v.ten.slice(0, 40)}".`, { hoanTac: async () => { await goi("POST", duong + "/lay-lai"); await nap(); } });
    nap();
  }
  async function sua(e) {
    const b = e.currentTarget; b.disabled = true;
    let nguoiLam, quyTrinh;
    try { [nguoiLam, quyTrinh] = await Promise.all([lay("/quy-trinh/nguoi-lam"), lay("/quy-trinh")]); } catch (x) { b.disabled = false; return baoLoi(x); }
    dangSua = true;
    const chon = (co, cap) => h("select", {}, cap.map(([ma, ten]) => h("option", { value: ma, selected: ma === co }, ten)));
    const ten = h("input", { type: "text", required: true, maxlength: "120", value: v.ten }), kieu = chon(v.kieu, [["lam", "Zero làm rồi báo kết quả"], ["nhac", "Chỉ nhắc tôi"]]);
    const giao = h("textarea", { rows: "3", required: true, value: v.loi_giao }), gui = chon(v.gui_cho, [["", "Không gửi cho ai"], ["nguoi_nha", "Người nhà, nhân viên"], ["khach", "Khách, người ngoài"]]);
    const mau = h("textarea", { rows: "2", value: v.mau, placeholder: "Chào {tên}, mai {giờ} mình có hẹn nhé." });
    const ai = chon(v.chuyen_gia, [["", "Zero"], ...nguoiLam.map((c) => [c.ma, c.ten])]), qt = chon(v.quy_trinh, [["", "Không theo quy trình"], ...quyTrinh.map((q) => [q.ma, q.ten])]), quyen = chon(v.quyen, Object.entries(QUYEN).map(([ma, [t]]) => [ma, t]));
    const tg = h("input", { type: "checkbox", checked: v.qua_telegram }), oTg = h("div", { class: "o" }, h("label", { class: "o-chon" }, tg, "Báo kết quả qua Telegram"), h("p", { class: "nho" }, "Không chọn thì kết quả chỉ hiện ở chuông. Cần gắn Telegram ở trang Ứng dụng trước."));
    const oGui = oNhap("Có gửi chữ cho ai khác không", gui), oAi = oNhap("Ai làm", ai), oQt = oNhap("Quy trình", qt), oQuyen = oNhap("Quyền", quyen, " ");
    const oMau = oNhap("Câu mẫu gửi khách", mau, "Chỗ thay đổi để trong ngoặc { }. Bấm Đồng ý 5 lần liền thì Zero được tự gửi, chỉ khi đúng câu này.");
    const anHien = () => { const nhac = kieu.value === "nhac"; [oGui, oTg, oQt, oQuyen].forEach((o) => { o.hidden = nhac; }); oAi.hidden = nhac || !!qt.value || !nguoiLam.length; oQt.hidden ||= !quyTrinh.length; oMau.hidden = oGui.hidden || gui.value !== "khach";
      oQuyen.lastChild.textContent = QUYEN[quyen.value][1]; };
    [kieu, gui, qt, quyen].forEach((x) => x.addEventListener("change", anHien)); anHien();
    const l = oLich(v.lich);
    than.replaceChildren(bieuMau([oNhap("Tên việc", ten), oNhap("Tới giờ thì", kieu), oNhap("Việc cần làm, hoặc câu nhắc", giao), oQt, oAi, l.el, oQuyen, oTg, oGui, oMau], "Lưu", async () => {
      const lich = l.doc(), cu = JSON.stringify(v.lich) === JSON.stringify(lich);
      await vaCap({ ten: ten.value, kieu: kieu.value, loi_giao: giao.value, gui_cho: kieu.value === "nhac" ? "khong" : gui.value || "khong", mau: mau.value, qua_telegram: tg.checked, quyen: quyen.value, quy_trinh: qt.value, chuyen_gia: qt.value ? "" : ai.value, ...(cu ? {} : { lich }) });
      bao(v.lan_toi_chu ? `Đã lưu. Lần tới: ${v.lan_toi_chu}.` : "Đã lưu.");
      nap();
    }, nut("Thôi", ve)));
    ten.focus();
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
