// Wiki: xem, tìm ghi chú; chỗ cần người xem; dòng "Đã ghi vào Wiki" dưới câu trả lời.
import { h, bieu, nut, nutHinh, khoiLoi, bieuMau, oNhap, bao, baoLoi, hop, khungDs, conTrong, congTac, CHUA_BIET } from "../dom.js";
import { goi, lay, phien, dayTep } from "../goi.js";
import { veVao, nutTep, noiWiki } from "../markdown.js";
import { thucDon, taoXem, doiTen, chuyenCho, boTep, diaTrang } from "../tep/xem.js";
import { Anh, anh } from "../xung-ho.js";
import { ngayGio, tenGhiChu } from "../ngay-gio.js";
import { motCho, veGiaMoi } from "./gia_moi.js";

const ngay = (iso) => iso.slice(8, 10) + "/" + iso.slice(5, 7) + "/" + iso.slice(0, 4);
const dia = (duong) => "#/wiki/" + encodeURIComponent(duong);
const sangSua = (duong) => location.replace(dia(duong) + "?sua"); // thay địa chỉ chứ không thêm, để nút lùi về thẳng chỗ trước đó
const TRONG_WIKI = /^Wiki\//; // Zero để ghi chú mới ở đây, nên tầng này không nói thêm điều gì
const thuMuc = (duong) => duong.replace(TRONG_WIKI, "").split("/").slice(0, -1).join(" / ");
const lamNut = (viec) => async (e) => { const b = e.currentTarget; b.disabled = true; try { await viec(); } catch (x) { baoLoi(x); b.disabled = false; } };
const moHomNay = async () => { location.hash = dia((await goi("POST", "/wiki/hom-nay")).duong); };

// ---------- dưới câu trả lời ----------
export function duoiTin(tin) {
  if (!tin.mang?.wiki) return null;
  const o = h("div", { "aria-live": "polite" });
  const xem = async (lan) => {
    let r;
    try { r = await lay("/wiki/cua-tin?tin=" + encodeURIComponent(tin.ma)); } catch { return; } // dòng phụ, hỏng thì trang Wiki vẫn có đủ
    if (r.dang && lan < 3 && o.isConnected) return xem(lan + 1);
    if (!r.trang.length) return;
    const dong = h("div", { class: "da-nho" }, bieu("wiki", 16), h("span", { class: "ba-dong" }, h("strong", {}, r.trang.every((t) => t.moi) ? "Đã ghi vào Wiki: " : "Đã bổ sung Wiki: "),
      r.trang.map((t, i) => [i ? ", " : "", noiWiki(t.duong, t.ten)])), nut("Hoàn tác", lamNut(async () => {
      await goi("POST", "/wiki/hoan-tac", { ma: tin.ma });
      dong.replaceChildren(bieu("dong", 16), h("span", { class: "ba-dong" }, "Đã đưa Wiki về như trước câu này."));
    }), { kieu: "nut-chu" }));
    const phieu = h("div", { class: "khoi" }), gia = h("div", { class: "khoi" }), veGia = () => veGiaMoi(gia, tin.ma).catch(() => {}); // số mới mà không trái ý nào trong Wiki thì phiếu không có dòng, nhưng bảng giá vẫn có thể còn số cũ
    o.className = "khoi"; o.replaceChildren(dong, phieu, gia);
    vePhieu(phieu, tin.ma, veGia).catch(() => {}); // dòng phụ: hỏng thì trang Wiki vẫn liệt kê các chỗ lệch
    veGia();
  };
  setTimeout(xem, 20, 0);
  return o;
}

// Phiếu chốt: mỗi chỗ bản mới khác điều đang có là một dòng, bấm một bên là Wiki, điều đã dặn, điều bot biết đổi cùng lúc. Trên đó, trang có chuyện riêng thì nói ai đang xem được
async function vePhieu(o, tin, doiGia) {
  const r = await lay("/phieu-chot?tin=" + encodeURIComponent(tin)), P = "/phieu-chot";
  if (r.kin.length && r.ai.length) {
    const kin = h("div", { class: "con-nghi pc-kin" }, bieu("canh_bao", 17), h("p", {}, h("strong", {}, `${r.ai.join(", ")} đang xem được bộ não này. `), r.kin.map((t, i) => [i ? ", " : "", noiWiki(t.duong, t.ten)]), " có chuyện riêng."),
      nut("Để ở bộ não riêng", lamNut(async () => { const x = await goi("POST", P + "/de-rieng", { tin, duong: r.kin.map((t) => t.duong) }); kin.replaceChildren(bieu("xong", 17), h("p", {}, `Đã để ${x.trang} ghi chú${x.tai_lieu ? ` và ${x.tai_lieu} tệp đi kèm` : ""}, cùng mọi bản trước, sang bộ não ${x.bo_nao.ten}, chỉ ${anh()} xem được.` + (x.lien_ket ? ` Đã xoá ${x.lien_ket} liên kết chia sẻ tới đó.` : "") + (x.ve_truoc.length ? ` ${x.ve_truoc.join(", ")} vẫn ở đây, chỉ bỏ phần vừa thêm.` : "") + (x.o_lai.length ? ` Còn ở lại vì chỗ khác đang dùng: ${x.o_lai.join(", ")}.` : ""))); })));
    o.append(kin);
  }
  if (!r.dong.length) return;
  const the = h("section", { class: "the-kinh khoi", "aria-label": "Chỗ cần chốt" }), ds = h("ul", { class: "tb-bi pc-ds" }), dau = h("h3", {});
  const demLai = () => { const con = ds.querySelectorAll("[data-cho]").length; dau.textContent = con ? `${con} chỗ khác với điều đang có` : "Đã chốt hết"; };
  const dong = (x) => {
    const li = h("li", { "data-cho": x.da ? null : "" });
    const ben = (nhan, chu) => h("p", {}, h("span", { class: "nho" }, nhan + ": "), chu), cu = x.dan ? `Điều ${anh()} đã dặn` : "Đang có";
    const chon = (giu) => lamNut(async () => { await goi("POST", P, { tin, khoa: x.khoa, giu }); await veLai(x.khoa); });
    li.append(h("strong", {}, noiWiki(x.duong, x.ten)), ...(x.da
      ? [h("p", {}, x.da === "ca_hai" ? "Giữ cả hai: " : x.da === "cu" ? "Giữ bản cũ: " : x.sap ? "Giữ cả hai, bản mới tính từ ngày ghi trong đó: " : "Theo bản mới: ", h("strong", {}, x.da === "ca_hai" ? `${x.cu}; ${x.moi}` : x.da === "cu" ? x.cu : x.moi)),
        h("div", { class: "hang" }, h("span", { class: "nho" }, `Đã sửa ${x.da_sua.join(", ")}.`), nut("Hoàn tác", lamNut(async () => { await goi("POST", P + "/hoan-tac", { ma: x.ma }); await veLai(x.khoa); }), { kieu: "nut-chu" }))]
      : [ben(cu, x.cu), ben("Bản mới", x.moi), x.se_doi?.length > 0 && h("details", { class: "nho" }, h("summary", {}, `Theo bản mới thì đổi luôn ${x.se_doi.length} chỗ đang ghi số cũ`), h("ul", { class: "gm-ds" }, x.se_doi.map((c) => motCho(c)))), h("div", { class: "hang" }, x.hai_dieu && nut("Giữ cả hai", chon("ca_hai")), nut(x.sap ? "Đúng, đổi từ ngày đó" : "Theo bản mới", chon("moi")), nut("Giữ bản cũ", chon("cu")))]));
    return li;
  };
  // Chốt một dòng có thể giải quyết luôn dòng khác nói về cùng câu đã dặn: đọc lại cả phiếu, giữ thứ tự đang đứng
  const thuTu = r.dong.map((x) => x.khoa), cho_ = (x) => { const i = thuTu.indexOf(x.khoa); return i < 0 ? 1e9 : i; };
  const veLai = async (khoa) => { const moi = (await lay("/phieu-chot?tin=" + encodeURIComponent(tin))).dong.sort((a, b) => cho_(a) - cho_(b)); ds.replaceChildren(...moi.map(dong)); demLai(); doiGia(); ds.children[moi.findIndex((x) => x.khoa === khoa)]?.querySelector("button")?.focus({ preventScroll: true }); };
  ds.append(...r.dong.map(dong)); demLai(); the.append(dau, ds); o.append(the);
}

// ---------- một ghi chú ----------
// Nơi người đọc mở ghi chú: hình đồ thị, hay danh sách kèm viên lọc đang chọn. Đi tiếp từ ghi chú này sang ghi chú kia thì vẫn về nơi đầu. Giữ trong lịch sử của trang, nên bấm lùi hay tải lại không lẫn
const DS = "#/wiki", noiDi = (hash) => (/^#\/do-thi/.test(hash) ? "#/do-thi" : /^#\/wiki(?=$|\?|\/can-xem)/.test(hash) ? hash : null);
let noiMo = DS;
addEventListener("hashchange", (e) => { const cu = new URL(e.oldURL).hash; noiMo = noiDi(cu) ?? (/^#\/wiki\//.test(cu) ? noiMo : DS); });
const cuaVe = () => { noiMo = history.state?.tu ?? noiMo; if (history.state?.tu !== noiMo) history.replaceState({ ...history.state, tu: noiMo }, ""); return noiMo; };

async function veSua(goc, duong) {
  let t;
  try { t = await lay("/tep/mo?duong=" + encodeURIComponent(duong)); } catch (e) { goc.append(khoiLoi(e, () => { goc.replaceChildren(); veSua(goc, duong); })); return; }
  if (!goc.isConnected) return;
  goc.append(taoXem(t, { sua: true, xong: () => location.replace(dia(duong)), dia: (d) => dia(d) + "?sua", ve: cuaVe() }).el);
}

async function veMot(goc, ten) {
  const khung = h("article", { class: "ds-the" });
  const ve = cuaVe(), nutVe = goc.parentElement.querySelector(".dau-trang.ve a"); // đường về ở đầu trang do khung dựng, mặc định về danh sách
  nutVe.href = ve; if (ve === "#/do-thi") nutVe.lastChild.data = "Đồ thị";
  goc.append(khung);
  async function nap() {
    let t;
    try { t = await lay("/wiki/trang?ten=" + encodeURIComponent(ten)); } catch (e) { khung.replaceChildren(khoiLoi(e, nap)); return; }
    khung.replaceChildren(...(t.co ? co(t) : chua(t)));
  }
  const chua = (t) => [h("h1", { class: "wiki-ten" }, t.ten), h("div", { class: "trong" }, bieu("wiki", 28), h("h2", {}, "Chưa có ghi chú này"),
    t.gan.length > 0 && h("p", {}, "Tên gần giống: ", t.gan.map((g, i) => [i ? ", " : "", noiWiki(g.duong, g.ten)])),
    t.nhac_o.length > 0 && h("p", {}, "Được nhắc ở: ", t.nhac_o.map((g, i) => [i ? ", " : "", noiWiki(g.duong, g.ten)])),
    nut("Tạo ghi chú", lamNut(async () => { const { duong } = await goi("POST", "/wiki/xu-ly", { viec: "tao", den: t.ten }); sangSua(duong); }), { bt: "them", kieu: "nut-xac-nhan" }))];
  function co(t) {
    const than = h("div", { class: "van-ban" }), dc = [t.duong];
    veVao(than, t.chu, t.duong.split("/").slice(0, -1).join("/"));
    const thieu = new Set(t.thieu);
    than.querySelectorAll(".noi-wiki").forEach((a) => { if (thieu.has(a.dataset.ten)) { a.classList.add("thieu"); a.title = "Chưa có ghi chú này, bấm để tạo"; } });
    const nguon = t.nguon.map((n) => h("li", { id: "nguon-" + n.so, tabindex: "-1" }, h("span", { class: "so-nguon" }, n.so), h("div", {},
      h("div", { class: "hang" }, !n.tep ? h("strong", {}, n.ten) : /^https?:/.test(n.tep) ? h("a", { href: n.tep, target: "_blank", rel: "noopener noreferrer" }, n.ten) : n.con ? nutTep(n.tep, n.ten) : h("span", {}, n.ten, h("span", { class: "nho" }, " (tệp không còn)")), h("span", { class: "nho" }, n.ghi)),
      n.trich && h("blockquote", {}, n.trich))));
    gan(than, t.nguon);
    const laNgay = /^Ghi chú ngày\//.test(t.duong), dauTrang = /^# (.+)\n?/.exec(t.chu);
    if (dauTrang) than.firstChild?.remove();
    return [h("header", { class: "wiki-dau-trang" }, h("h1", { class: "wiki-ten" }, dauTrang ? dauTrang[1] : tenGhiChu(t.ten)),
      h("p", { class: "nho" }, [thuMuc(t.duong), t.sua ? `sửa ${ngayGio(t.sua)}` : "chưa có chữ nào", t.ten_khac.length && "còn gọi: " + t.ten_khac.join(", ")].filter(Boolean).join(" · "), t.xem_lai && [" · ", h("span", { class: t.qua_han ? "huy cho" : "" }, (t.qua_han ? "Quá hạn xem lại từ " : "xem lại ") + ngay(t.xem_lai))]),
      h("div", { class: "hang" }, !t.chua_co_tep && nut("Sửa", () => sangSua(t.duong), { bt: "sua" }),
        t.qua_han && nut("Vẫn đúng", lamNut(async () => { await goi("POST", "/wiki/xu-ly", { viec: "van_dung", duong: t.duong }); nap(); }), { bt: "xong" }), !t.chua_co_tep && [h("a", { class: "nut", href: "#/do-thi/" + encodeURIComponent(t.duong) }, bieu("do_thi"), "Xem trong đồ thị"),
          thucDon("Tuỳ chọn cho ghi chú này", "ba_cham", () => [["sua", "Đổi tên", () => doiTen(t.duong, (d) => location.replace(dia(d)))], ["thu_muc", "Chuyển chỗ", () => chuyenCho(dc, (d) => location.replace(dia(d)))],
            ["tep", "Mở ở trang Tệp", () => { location.hash = diaTrang(t.duong); }], ["xoa", "Xoá", () => boTep(dc, (coLai) => { location.hash = coLai ? dia(t.duong) : ve; })]])]), oBot(t, nap)),
    t.chu.trim() ? than : h("p", { class: "nho" }, "Ghi chú còn trống. Bấm Sửa để viết."),
    laNgay && ghiNhanh(nap),
    nguon.length > 0 && h("section", { class: "wiki-phan", "aria-label": "Nguồn" }, h("h3", {}, "Nguồn"), h("ol", { class: "wiki-nguon" }, nguon)),
    t.nhac_toi.length > 0 && h("section", { class: "wiki-phan", "aria-label": "Được nhắc ở" }, h("h3", {}, `${t.nhac_toi.length} ghi chú khác nhắc tới ghi chú này`),
      h("ul", { class: "wiki-ds" }, t.nhac_toi.map((n) => h("li", {}, h("a", { href: dia(n.duong) }, h("strong", {}, tenGhiChu(n.ten)), n.doan && h("span", { class: "nho" }, doanVan(n.doan)))))))].filter(Boolean);
  }
  await nap();
}

// Dấu "Bot được dùng": bot tự trả lời khách chỉ đọc ghi chú có dấu này. Người không quản bot thì chỉ thấy là đang bật
function oBot(t, nap) {
  const b = t.bot;
  if (!b || !b.quan && !b.bat) return null;
  const dat = async (than) => { try { await goi("PUT", "/bot-khach/trang", than); } finally { await nap(); document.querySelector(".wiki-bot input")?.focus({ preventScroll: true }); } }, phep = () => dat({ bat: [{ duong: t.duong, dau: b.dau }] });
  const canNhac = b.nhac.length > 0 && h("p", { class: "nhac nho" }, bieu("canh_bao", 15), h("span", {}, `Cân nhắc trước khi bật: ${b.nhac.join(", ")}.`));
  return h("section", { class: "wiki-bot", "aria-label": "Bot trả lời khách" },
    h("label", { class: "wiki-bot-dau" }, bieu("bot", 18), h("strong", {}, "Bot được dùng"), h("span", { class: "nho" }, b.bat ? "Bot nói được với khách điều ghi ở đây." : "Đang tắt, bot tự trả lời khách không thấy ghi chú này."), b.quan && congTac(b.bat, "Bot được dùng ghi chú này", (bat) => (bat ? phep() : dat({ tat: [t.duong] })))),
    b.bo > 0 && h("p", { class: "nho" }, `${b.bo} dòng có chữ về chuyện trong nhà, bot vẫn bỏ qua.`),
    !b.bat && canNhac,
    b.trai > 0 && h("p", { class: "nhac nho" }, bieu("canh_bao", 15), h("span", {}, `Có ${b.trai} ý đang trái nhau, bot không nói tới khi ${anh()} chọn bên đúng ở mục Cần xem.`)),
    b.moi.length > 0 && h("div", { class: "wiki-bot-moi" }, h("p", {}, h("strong", {}, `${b.moi.length} dòng mới, bot chưa dùng`)), h("ul", {}, b.moi.slice(0, 6).map((d) => h("li", {}, dongTron(d)))), b.moi.length > 6 && h("p", { class: "nho" }, `và ${b.moi.length - 6} dòng nữa ở dưới`), canNhac, b.quan && nut("Cho bot dùng cả phần mới", lamNut(phep), { bt: "xong" })));
}
export const dongTron = (d) => d.replace(/^([-*]|\d+\.) /, "").replace(/\*\*|__|`/g, ""); // một dòng ghi chú để đọc lướt, bỏ dấu định dạng

const doanVan = (s) => s.replace(/!?\[\[([^\]|]+)(?:\|([^\]]*))?\]\]/g, (_, a, b) => b || a).replace(/\*\*|__|`/g, "");

// Số nguồn `[^1]` trong chữ thành nút nhỏ: bấm thì xuống đúng dòng nguồn.
function gan(than, nguon) {
  const biet = new Map(nguon.map((n) => [String(n.so), n])), nut = document.createTreeWalker(than, NodeFilter.SHOW_TEXT), ds = [];
  while (nut.nextNode()) if (/\[\^\d+\]/.test(nut.currentNode.data) && !nut.currentNode.parentElement.closest("pre, code")) ds.push(nut.currentNode);
  for (const n of ds) n.replaceWith(...n.data.replace(/ (?=\[\^)/g, "\u00a0").split(/(\[\^\d+\])/).map((c) => {
    const so = /^\[\^(\d+)\]$/.exec(c)?.[1];
    return so ? h("button", { type: "button", class: "so-nguon", "aria-label": "Nguồn " + so, title: biet.get(so)?.trich || "", onclick: () => { const o = document.getElementById("nguon-" + so); o?.scrollIntoView({ block: "center" }); o?.focus({ preventScroll: true }); } }, so) : c;
  }));
}

function ghiNhanh(xong) {
  const o = h("input", { type: "text", placeholder: "Ghi nhanh một dòng", "aria-label": "Ghi nhanh một dòng", maxlength: "2000" });
  const f = h("form", { class: "wiki-tim", onsubmit: async (e) => { e.preventDefault(); if (!o.value.trim()) return; try { await goi("POST", "/wiki/hom-nay", { chu: o.value }); await xong(); document.querySelector(".wiki-tim input")?.focus(); } catch (x) { baoLoi(x); } } }, o, h("button", { class: "nut", type: "submit" }, "Ghi"));
  return f;
}

export function ghiChuMoi() {
  const ten = h("input", { type: "text", required: true, maxlength: "90" });
  // Tài liệu đi qua Trò chuyện: mở cuộc mới, tệp kèm sẵn, câu nhờ gõ sẵn, chỉ còn bấm Gửi
  const chonTep = h("input", { type: "file", multiple: true, class: "an-mat", tabindex: "-1", "aria-hidden": "true", onchange: async () => {
    try { const tep = []; for (const f of chonTep.files) tep.push((await dayTep(f)).duong_dan); localStorage.setItem(`zero.nhap.${phien.boNao}.moi`, JSON.stringify({ chu: tep.length > 1 ? "Đưa các tài liệu này vào Wiki" : "Đưa tài liệu này vào Wiki", tep })); d.close(); location.hash = "#/tro-chuyen"; } catch (e) { baoLoi(e); }
  } });
  const d = hop("Ghi chú mới", bieuMau([oNhap("Tên ghi chú", ten, "Lưu trong thư mục Wiki của trang Tệp.")], "Tạo", async () => { const { duong } = await goi("POST", "/wiki/xu-ly", { viec: "tao", den: ten.value }); d.close(); location.hash = dia(duong) + "?sua"; }),
    h("div", { class: "hang wiki-san" }, h("span", { class: "nho" }, "Có sẵn tài liệu? Zero đọc rồi viết thành ghi chú."), chonTep, nut("Đưa tài liệu vào", () => chonTep.click(), { bt: "ghim" })));
  ten.focus();
}

// ---------- danh sách ----------
const TAT_CA = "", CAN_XEM = "can-xem", MOI_LAN = 60; // các dòng lọc còn lại là "/" rồi tới tên thư mục

async function veDanhSach(goc, xemTruoc) {
  let hen, lan = 0, tong = CHUA_BIET, can = CHUA_BIET, cacNhom = [], het; // tong, can: số ghi chú, số chỗ cần xem
  const than = h("div", { class: "ds-the" });
  const oTim = h("input", { type: "search", placeholder: "Tìm trong ghi chú", "aria-label": "Tìm trong ghi chú", oninput: () => { clearTimeout(hen); hen = setTimeout(() => khung.chon(TAT_CA), 160); } }); // gõ là tìm trong mọi ghi chú
  const khung = khungDs({ nhan: "Lọc ghi chú", tim: oTim, nut: [nut("Hôm nay", lamNut(moHomNay), { bt: "viec", kieu: "hep-hinh", title: "Mở ghi chú hôm nay" }), nut("Thêm", ghiChuMoi, { bt: "them", kieu: "nut-xac-nhan", title: "Tạo một ghi chú mới" })],
    doi: (ma) => { clearTimeout(hen); if (ma) oTim.value = ""; if (xemTruoc && ma !== CAN_XEM) history.replaceState(history.state, "", "#/wiki"); ma === CAN_XEM ? napSoat() : ma ? napNhom(ma.slice(1)) : napDs(); } });
  goc.append(khung.el); khung.ds.append(than);
  const datCot = () => khung.datLoc([{ ma: TAT_CA, ten: "Tất cả", bt: "luoi", so: tong }, { ma: CAN_XEM, ten: "Cần xem", bt: "hoi", so: can }, ...cacNhom.map(([t, n], i) => ({ ma: "/" + t, ten: t || "Chưa xếp", bt: "thu_muc", so: n, nhom: !i && "Thư mục" }))]);
  // Mọi ghi chú, chỉ tên, thư mục và ngày tạo, mới trước
  const layHet = () => (het ??= lay("/wiki/do-thi").then((d) => d.cham.map(([duong, ten, nhom, tao]) => ({ duong, ten, nhom, sua: tao })).reverse()).catch((e) => { het = null; throw e; }));

  const dong = (t) => h("li", {}, h("a", { href: dia(t.duong) }, h("strong", {}, tenGhiChu(t.ten)), t.qua_han && h("span", { class: "huy cho" }, "Quá hạn"), h("span", { class: "nho phu" }, [thuMuc(t.duong), ngayGio(t.sua, { gon: true })].filter(Boolean).join(" · ")), t.doan && h("span", { class: "nho" }, doanVan(t.doan))));
  // con(): lấy phần chưa hiện, chỉ gọi khi bấm Xem tất cả
  function bayDs(ds, so, con) {
    const ul = h("ul", { class: "wiki-ds" }, ds.map(dong)), xem = nut(`Xem tất cả ${so.toLocaleString("vi-VN")} ghi chú`, lamNut(async () => { ul.append(...(await con()).map(dong)); xem.remove(); }), { kieu: "nut-chu xem-het" });
    than.replaceChildren(ul, ...(so > ds.length ? [xem] : []));
  }
  async function napNhom(ten) {
    const nay = ++lan;
    let ds;
    try { ds = (await layHet()).filter((t) => t.nhom === ten); } catch (e) { if (nay === lan) than.replaceChildren(khoiLoi(e, () => napNhom(ten))); return; }
    if (nay === lan) bayDs(ds.slice(0, MOI_LAN), ds.length, () => ds.slice(MOI_LAN));
  }
  async function napDs() {
    const nay = ++lan, q = oTim.value.trim();
    let r;
    try { r = await lay("/wiki?q=" + encodeURIComponent(q)); } catch (e) { if (nay === lan) than.replaceChildren(khoiLoi(e, napDs)); return; }
    if (nay !== lan) return;
    tong = r.tong; datCot();
    if (r.ds.length) { const da = new Set(r.ds.map((t) => t.duong)); bayDs(r.ds, q ? r.ds.length : r.tong, async () => (await layHet()).filter((t) => !da.has(t.duong))); }
    else than.replaceChildren(q ? h("p", { class: "nho giua" }, "Không có ghi chú nào khớp.") : conTrong("Wiki chưa có ghi chú nào.", h("a", { class: "nut", href: "#/tro-chuyen" }, "Nhờ Zero viết từ một tài liệu")));
    if (r.tai_lieu) than.append(h("p", { class: "nho giua" }, `${r.tai_lieu.toLocaleString("vi-VN")} tài liệu của bot và chuyên gia nằm ở `, h("a", { href: diaTrang("Tài liệu") }, "trang Tệp, thư mục Tài liệu"), "."));
  }

  // Mỗi loại: tên, giải thích, một dòng cho mỗi chỗ. Nút nào cũng chỉ đụng một chỗ và hoàn tác được.
  async function napSoat() {
    const nay = ++lan;
    let s;
    try { s = await lay("/wiki/soat"); } catch (e) { than.replaceChildren(khoiLoi(e, napSoat)); return; }
    datDem(s);
    if (nay !== lan) return;
    const lam = (chu, than_, bt) => nut(chu, lamNut(async () => { const { ma } = await goi("POST", "/wiki/xu-ly", than_); await napSoat(); bao("Đã xong.", { hoanTac: async () => { await goi("POST", "/wiki/hoan-tac", { ma }); napSoat(); } }); }), { bt });
    const trang = (d) => h("a", { class: "noi-wiki", href: dia(d.duong) }, tenGhiChu(d.ten));
    const LOAI = [
      ["mau_thuan", "Hai nguồn nói khác nhau", "Zero giữ cả hai và nói rõ khi trả lời. Chọn bên đúng thì bên kia bị gạch, vẫn xem lại được.", (d) => [h("p", {}, trang(d)), h("ul", { class: "wiki-hai" }, h("li", {}, d.cu), h("li", {}, d.moi)),
        h("div", { class: "hang" }, lam("Dòng trên đúng", { viec: "chon", duong: d.duong, so: d.so, giu: "cu" }), lam("Dòng dưới đúng", { viec: "chon", duong: d.duong, so: d.so, giu: "moi" }), lam("Cả hai đều đúng", { viec: "chon", duong: d.duong, so: d.so, giu: "ca_hai" }))]],
      ["trung", "Hai ghi chú nói gần như cùng một chuyện", "Gộp thì ý và nguồn dồn về một ghi chú, tên kia thành tên gọi khác.", (d) => [h("p", {}, trang(d), " và ", trang({ duong: d.vao, ten: d.ten_vao })), h("div", { class: "hang" }, lam(`Gộp vào ${d.ten_vao}`, { viec: "gop", duong: d.duong, den: d.vao }), lam(`Gộp vào ${d.ten}`, { viec: "gop", duong: d.vao, den: d.duong }))]],
      ["qua_han", "Tới hạn xem lại", "Zero vẫn dùng nhưng nói rõ là ghi từ lâu.", (d) => [h("p", {}, trang(d), h("span", { class: "nho" }, ` hạn ${ngay(d.tu)}`)), h("div", { class: "hang" }, lam("Vẫn đúng", { viec: "van_dung", duong: d.duong }, "xong"))]],
      ["lien_ket_chet", "Liên kết tới ghi chú chưa có", "", (d) => [h("p", {}, h("strong", {}, d.ten), h("span", { class: "nho" }, " nhắc ở "), d.o.map((o, i) => [i ? ", " : "", trang(o)]), d.so > d.o.length && h("span", { class: "nho" }, ` và ${d.so - d.o.length} chỗ nữa`)),
        h("div", { class: "hang" }, d.gan.map((g) => lam(`Nối sang ${g.ten}`, { viec: "noi_sang", duong: g.duong, den: d.ten }, "wiki")), lam("Tạo ghi chú", { viec: "tao", den: d.ten }, "them"), d.so === 1 && lam("Bỏ liên kết", { viec: "bo_lien_ket", duong: d.o[0].duong, den: d.ten }))]],
      ["khong_nguon", "Ghi chú Zero viết mà không ghi nguồn", `Chưa rõ điều này lấy từ đâu. ${Anh()} đọc lại, đúng thì xác nhận là hết báo.`, (d) => [h("p", {}, trang(d)), h("div", { class: "hang" }, lam("Đúng rồi", { viec: "xac_nhan", duong: d.duong }, "xong"), nut("Nhờ Zero tìm nguồn", () => {
        localStorage.setItem(`zero.nhap.${phien.boNao}.moi`, JSON.stringify({ chu: `Tìm trong các tệp của tôi xem ghi chú [[${d.ten}]] lấy từ đâu, rồi ghi nguồn vào ghi chú đó.`, tep: [] })); location.hash = "#/tro-chuyen"; }, { bt: "chat" }))]],
      ["mo_coi", "Ghi chú đứng một mình", "Chưa nối với ghi chú nào nên khó gặp lại.", (d) => [h("p", {}, trang(d)), d.gan && h("div", { class: "hang" }, lam(`Nối với ${d.gan.ten}`, { viec: "noi", duong: d.duong, den: d.gan.duong }))]]];
    const co = LOAI.filter(([k]) => s[k].length);
    than.replaceChildren(...(co.length ? co.map(([k, ten, giai, ve]) => {
      const ul = h("ul", {}), them = (tu) => { ul.append(...s[k].slice(tu, tu + 20).map((d) => h("li", {}, ve(d)))); con.hidden = ul.children.length >= s[k].length; };
      const con = nut("Xem thêm", () => them(ul.children.length), { kieu: "nut-chu" });
      them(0);
      return h("section", { class: "the-kinh wiki-soat", "aria-label": ten }, h("h2", {}, ten, " ", h("span", { class: "huy" }, s[k].length)), giai && h("p", { class: "nho" }, giai), ul, con);
    }) : [conTrong("Wiki gọn gàng cả rồi, không có gì phải dọn.")]));
  }
  const datDem = (s) => { can = Object.values(s).reduce((a, x) => a + x.length, 0); datCot(); };
  datCot();
  if (xemTruoc) khung.chon(CAN_XEM); else { await napDs(); lay("/wiki/soat").then(datDem, () => {}); }
  layHet().then((ds) => { if (!goc.isConnected) return; const dem = new Map(); for (const t of ds) dem.set(t.nhom, (dem.get(t.nhom) || 0) + 1); cacNhom = dem.size > 1 ? [...dem].sort((a, b) => !a[0] - !b[0] || b[1] - a[1]) : []; if (tong === CHUA_BIET) tong = ds.length; datCot(); }, () => {});
}

const ve = (goc, con) => { const [d, kem] = (con || "").split("?"), ten = decodeURIComponent(d); return !ten || ten === "can-xem" ? veDanhSach(goc, ten === "can-xem") : kem === "sua" ? veSua(goc, ten) : veMot(goc, ten); };
export const trang = [{ chiCu: (con) => "#/tep" + (!con ? "" : /\.\w+$/.test(con) ? "/" + con : "?tim=" + con), ma: "wiki", ten: "Wiki", tenThe: "Mọi ghi chú", tenVe: "Mọi ghi chú", moDau: "do-thi", bt: "wiki", nhom: "nao", thu: 1, ta: "Sổ ghi chú để dùng lại: công thức, quy định, kinh nghiệm. Tài liệu gốc như Excel, PDF thì bỏ vào Tệp.",
  cach: ["Bấm Thêm để tự viết một ghi chú.", "Hoặc gửi một tài liệu vào trò chuyện rồi bảo \"đưa vào Wiki\", Zero chắt ra ghi chú có ghi nguồn.", "Lần sau hỏi, Zero trả lời theo các ghi chú này."], ve }];
export const lenh = [{ ma: "hom-nay", ten: "Mở ghi chú hôm nay", chay: () => moHomNay().catch(baoLoi) }];
