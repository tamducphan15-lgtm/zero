// Mảng việc trong thư mục trợ lý: trang đầu của Tài liệu, trang của một mảng, danh sách cách làm riêng và sổ đã gửi. Đọc thẳng thư mục, không giữ bản nào ở trang.
import { h, bieu, nut, hop, hoiXoa, bieuMau, oNhap, bao, baoLoi, khoiLoi, conTrong, khungDs, thuong } from "./dom.js";
import { goi, lay, tenTep } from "./goi.js";
import { sangCuocMoi } from "./cuoc-moi.js";
import { veCoSan } from "./co-san.js";
import { diaTrang, thucDon, boTep, taoXem } from "./tep/xem.js";
import { trangQuyDinh } from "./quy-dinh.js";
import { anh, Anh } from "./xung-ho.js";
import { ngayGio } from "./ngay-gio.js";
import { veThamSo } from "./tin.js";
import { hoiTaiDay, cuocCuaMang } from "./mang-cuoc.js";
import { datTen, coTen, tenCho, tenGon, tenMuc } from "./ten-cho.js";

export async function layMang(duong = "") {
  const mv = await lay("/mang-viec?duong=" + encodeURIComponent(duong));
  if (mv) datTen(mv.ten); else if (!coTen()) await layMang(); // mở thẳng một thư mục con: vẫn cần tên của các mảng
  return mv;
}
export const choTaiLen = (mv) => (mv.duong ? mv.duong + "/_du-lieu" : "_tha-vao-day");

const khi = (x) => "khi " + x.replace(/^khi\s+/i, "").replace(/^./, (c) => c.toLowerCase()); // "Khi nào: Khi viết bảng hiệu" thì không nói "khi" hai lần
const dem = (n, chu) => n > 0 && `${n} ${chu}`;
const keSo = (m) => [dem(m.nguon + (m.lay_so || 0), "nguồn"), dem(m.da_lam, "thứ đã làm"), dem(m.quy_dinh, "quy định"), dem(m.cach_lam, "cách làm riêng"), dem(m.khac, "tệp khác")].filter(Boolean).join(", ") || "Chưa có gì";

// ---------- trang đầu ----------
const dongMang = (m) => h("li", {}, h("a", { class: "cd-dong mv-dong", href: diaTrang(m.duong) }, bieu("thu_muc", 20), h("span", {}, h("strong", {}, m.ten), h("span", { class: "nho" }, keSo(m)), m.khi_nao && h("span", { class: "nho mot-dong" }, "Dùng " + khi(m.khi_nao))),
  m.luc > 0 && h("time", { class: "nho" }, ngayGio(m.luc, { gon: true }))));

const HIEN = 8; // tệp bày sẵn mỗi phần
function phan(tieu, ds, dong, { trong, nut: cacNut, tong = ds.length, bt, tren } = {}) {
  const ul = h("ul", { class: "tep-dong" }, ds.slice(0, HIEN).map(dong)), con = ds.length - HIEN, soTep = (cac) => cac.reduce((s, x) => s + (x.thu_muc ? x.co : 1), 0), an = tong - soTep(ds); // an: số tệp máy chủ không gửi xuống
  const them = con > 0 && nut(an > 0 ? `Xem thêm ${con} trong ${tong - soTep(ds.slice(0, HIEN))} tệp còn lại` : `Xem thêm ${con}`, () => { ul.append(...ds.slice(HIEN).map(dong)); them.replaceWith(an > 0 ? h("p", { class: "nho" }, `Còn ${an} tệp cũ hơn, gõ tên ở ô Tìm để thấy.`) : ""); }, { kieu: "nut-chu" });
  return h("section", { class: "mv-phan", "aria-label": tieu }, h("div", { class: "ud-dau" }, h("h2", {}, bieu(bt, 18), tieu, tong > 0 && h("small", {}, tong)), cacNut), tren, ds.length ? [ul, them] : trong && h("p", { class: "nho" }, trong));
}

// Bấm là nhờ luôn: câu đã đủ ý, bắt bấm Gửi thêm một lần thì người ta tưởng đã xong mà bỏ đi
async function nhoXep(so, ten, coThuMuc) {
  try {
    const { ma } = await goi("POST", "/hoi-thoai");
    await goi("POST", `/hoi-thoai/${ma}/tin`, { chu: so === 1 && ten ? `Xếp giúp tệp ${ten} vào đúng chỗ.` : `Xếp giúp ${so} tệp chưa xếp vào đúng chỗ.${coThuMuc ? " Thư mục nào đã chia sẵn thì giữ nguyên cách chia." : ""}`, tep: [] });
    location.hash = "#/tro-chuyen/" + ma;
  } catch (e) { baoLoi(e); }
}
export const daNhan = (n, coThuMuc) => bao(`Đã nhận ${n === 1 ? "một tệp" : n + " tệp"}${coThuMuc ? ", còn nguyên từng thư mục" : ". Zero sẽ tự xếp ở lần nhờ việc tới"}.`, { nutThem: ["Xếp ngay", () => nhoXep(n, "", coThuMuc)] });

// cay: phần cây thư mục, trang Tài liệu vẽ. Trợ lý chưa có tệp nào thì trống
export function veGoc(mv, dong, napLai, cay) {
  const nutMoi = nut("Mảng việc mới", () => formMang(), { bt: "them", kieu: "nut-chu" });
  const oMat = h("div", { class: "mv-cach" });
  setTimeout(() => baoMat(oMat, napLai));
  return [
    oMat,
    mv.so_chua_xep > 0 && phan("Chưa xếp", mv.chua_xep, dong, { tong: mv.so_chua_xep, bt: "nhap_vao", nut: nut("Nhờ Zero xếp", (e) => { e.currentTarget.disabled = true; nhoXep(mv.so_chua_xep, tenTep(mv.chua_xep[0].duong), mv.chua_xep.some((x) => x.thu_muc)); }, { kieu: "nut-xac-nhan" }) }),
    cay,
    h("section", { class: "mv-phan", "aria-label": "Mảng việc" }, h("div", { class: "ud-dau" }, h("h2", {}, bieu("thu_muc", 18), "Mảng việc"), nutMoi), mv.mang.length ? h("ul", { class: "cd-ds" }, mv.mang.map(dongMang)) :
      h("div", { class: "mv-dau" }, h("p", {}, mv.so_chung ? `Chưa có mảng việc nào. ${Anh()} nhờ một việc, như làm báo giá, thì Zero tự mở mảng cho việc đó.` : `Chưa có mảng việc nào. ${Anh()} thả bảng giá, danh sách khách, mẫu thư vào đây, Zero đọc rồi tự chia theo việc như Bán hàng, Kế toán.`))),
    mv.so_trong_chat > 0 && phan("Tệp trong chat", mv.trong_chat, dong, { tong: mv.so_trong_chat, bt: "chat" }),
  ].filter(Boolean);
}

function formMang(mv, xong) {
  const o = h("input", { type: "text", name: "ten", required: true, maxlength: "60", autocomplete: "off", value: mv?.ten_mang || "", placeholder: "Bán hàng" }), khi = h("input", { type: "text", name: "khi", maxlength: "200", autocomplete: "off", value: mv?.khi_nao || "", placeholder: "báo giá, trả lời khách, theo dõi đơn" });
  const d = hop(mv ? "Đổi tên mảng việc" : "Mảng việc mới", bieuMau([oNhap("Tên", o), oNhap("Gồm những việc gì", khi, "Zero dựa vào câu này để biết lúc nào dùng tài liệu và quy định ở đây.")], mv ? "Lưu" : "Tạo", async () => {
    const r = await goi(mv ? "PATCH" : "POST", "/mang-viec", { ten: o.value, khi_nao: khi.value, ...(mv && { duong: mv.duong }) });
    d.close();
    if (mv) xong(); else location.hash = diaTrang(r.duong);
  }));
  o.focus();
}

// ---------- một mảng ----------
// Zero lấy số nào ở đâu, nó tự ghi khi làm việc. Muốn đổi thì nói với Zero
const dongSo = (x) => h("li", {}, x.khong ? h("strong", {}, "Không dùng: ") : [h("strong", {}, x.nhan), x.nhan && ": "], x.duong ? h("a", { href: diaTrang(x.duong) }, tenGon(x.ten)) : tenGon(x.ten), x.con && `${x.ten ? ", " : ""}${x.con}`, x.mat && !x.khong && h("span", { class: "nho nhac" }, bieu("canh_bao", 14), "Không thấy tệp này nữa"));

export function veMang(mv, dong, napLai, trenMay) { // trenMay: việc mở thư mục này trên máy
  const oQuyDinh = h("div", { class: "mv-cach" }), xoa = () => hoiXoa(`Xoá mảng ${mv.ten_mang}?`, `Mọi tài liệu, quy định và cách làm trong đó vào thùng rác, giữ 30 ngày. Từ câu sau Zero thôi theo các quy định này. Các cuộc trò chuyện vẫn còn.`, "Xoá", async () => {
    await boTep([mv.duong], (lai, ve) => { location.hash = diaTrang(lai ? ve[0] : ""); }); // về tên khác khi chỗ cũ đã có mảng trùng tên
  });
  // Tệp đã bày thành dòng thì mục Nguồn không kê nó lần nữa, lời ghi về nó nằm ngay ở dòng đó
  const coDong = new Set(mv.nguon.map((x) => x.duong)), ghi = Object.fromEntries(mv.lay_so.filter((x) => x.duong).map((x) => [x.duong, x])), lay_so = mv.lay_so.filter((x) => !coDong.has(x.duong));
  const nhanCua = (x) => { const g = ghi[x.duong]; return g && (g.khong ? "Không dùng" + (g.con ? ", " + g.con : "") : [g.nhan !== tenTep(x.duong).replace(/\.[^.]+$/, "") && g.nhan, g.con].filter(Boolean).join(", ")); };
  lay("/quy-dinh").then((d) => trangQuyDinh(oQuyDinh, d, mv.duong), (e) => oQuyDinh.append(khoiLoi(e)));
  return [
    h("div", { class: "ud-dau mv-ten" }, h("div", {}, h("h1", {}, mv.ten_mang), mv.khi_nao && h("p", { class: "nho" }, "Zero dùng phần này " + khi(mv.khi_nao))),
      h("div", { class: "hang" }, h("a", { class: "nut-chu", href: diaTrang(mv.duong) + "?cay" }, "Xem theo thư mục"), thucDon("Tuỳ chọn cho " + mv.ten_mang, "ba_cham", () => [["sua", "Đổi tên", () => formMang(mv, napLai)], ...trenMay, ["xoa", "Xoá mảng việc", xoa, "nguy"]]))),
    hoiTaiDay(mv), cuocCuaMang(mv),
    mv.con.length > 0 && h("section", { class: "mv-phan", "aria-label": "Việc con" }, h("h2", {}, "Việc con"), h("ul", { class: "cd-ds" }, mv.con.map(dongMang))),
    phan("Nguồn", mv.nguon.map((x) => ({ ...x, nhan: nhanCua(x) })), dong, { tong: mv.so.nguon, bt: "tep", tren: lay_so.length > 0 && h("ul", { class: "mv-so" }, lay_so.map(dongSo)), trong: lay_so.length ? "" : "Chưa có nguồn nào. Thả bảng giá, danh sách khách, mẫu thư vào đây, Zero tra ở đó trước khi nói một con số." }),
    phan("Đã làm ra", mv.da_lam, dong, { tong: mv.so.da_lam, bt: "xong", trong: "Chưa có gì. Báo giá, thư, bảng tính Zero làm cho việc này sẽ nằm ở đây.", nut: h("a", { class: "nut-chu", href: "#/da-gui" }, "Thư đã gửi") }),
    mv.khac.length > 0 && phan("Tệp khác", mv.khac, dong, { tong: mv.so.khac, bt: "tep" }),
    oQuyDinh,
    khoiCachLam(mv.cach_lam, napLai),
    mv.cat.length > 0 && h("p", { class: "nho mv-phan" }, h("span", {}, "Bản cũ đã cất: ", mv.cat.map((x, i) => [i > 0 && ", ", h("a", { href: diaTrang(x.duong) }, `${x.so} tệp ở ${tenCho(x.duong.replace(/\/luu-tru$/, "").slice(mv.duong.length + 1) || mv.duong)}`)]))),
  ].filter(Boolean);
}

// ---------- cách làm riêng ----------
const CHUA_CO = () => `Chưa có. Zero vốn có cách làm chung cho mọi việc. Muốn làm theo cách của mình thì ${anh()} nói "từ nay việc này làm theo các bước sau".`;
function dongCachLam(x, napLai) {
  const mo = async () => {
    const o = h("div"), d = hop(x.ten, o);
    d.classList.add("mv-hop");
    try { o.append(taoXem(await lay("/tep/mo?duong=" + encodeURIComponent(x.duong)), { trongNgan: true, dong: () => d.close(), dia: () => {}, ve: "" }).el); d.addEventListener("close", napLai); } catch (e) { o.append(khoiLoi(e)); }
  };
  return h("li", { class: "qd-dong" + (x.tat ? " tat" : "") }, h("div", {}, h("button", { type: "button", class: "nut-chu mv-mo", onclick: mo }, h("strong", {}, x.ten)), x.khi_nao && h("p", { class: "nho" }, (x.kiem ? "Soát lại " : "Dùng ") + khi(x.khi_nao))),
    h("div", { class: "hang" }, nut("Xem", mo, { "aria-label": "Xem " + x.ten }), nut(x.tat ? "Bật lại" : "Tắt", async (e) => {
      e.currentTarget.disabled = true;
      try { await goi("POST", "/cach-lam-rieng/tat", { duong: x.xoa, tat: !x.tat }); bao(x.tat ? `Zero dùng lại ${x.ten}.` : `Đã tắt ${x.ten}. Zero không dùng tới khi bật lại.`); } catch (er) { baoLoi(er); }
      napLai();
    }, { "aria-label": (x.tat ? "Bật lại " : "Tắt ") + x.ten }), nut("Bỏ", () => boTep([x.xoa], napLai), { bt: "xoa", kieu: "nut-nguy", "aria-label": "Bỏ " + x.ten })));
}
// Thứ bị xoá ngoài Zero, như bằng Explorer: harness đã chụp nên còn lấy lại được
export function dongMat(x, xong) {
  const ten = x.ten || (x.mang ? tenMuc(x.duong) : tenTep(x.duong)), lam = (duong, noi) => async (e) => { const o = e.currentTarget; o.disabled = true; try { await goi("POST", duong, { duong: x.duong }); bao(noi); xong(); } catch (er) { o.disabled = false; baoLoi(er); } };
  return h("li", { class: "qd-dong" }, h("div", {}, h("strong", {}, /^QUY-DINH\.md$/i.test(ten) ? "Quy định " + (x.duong.includes("/") ? tenCho(x.duong.replace(/\/[^/]*$/, "")) : "chung") : ten), h("p", { class: "nho" }, `${x.mang ? `Cả mảng việc, ${x.so} tệp` : tenCho(x.duong.split("/").slice(0, -1).join("/")) || "Tài liệu"}. Không còn từ ${ngayGio(x.luc)}.`)),
    h("div", { class: "hang" }, nut("Lấy lại", lam("/tep/mat/lay-lai", `${ten} đã về chỗ cũ.`), { kieu: "nut-xac-nhan", "aria-label": "Lấy lại " + ten }), nut("Tôi cố ý xoá", lam("/tep/mat/bo", "Đã hiểu, Zero không nhắc nữa."), { kieu: "nut-chu" })));
}
// Mất cả mảng hay mất quy định thì nói ngay ở trang đầu. Mất một tệp lẻ thì nằm trong Thùng rác, kẻo dọn dẹp bình thường cũng bị hỏi
export async function baoMat(o, xong) {
  const ds = (await lay("/tep/mat").catch(() => [])).filter((x) => x.mang || /(^|\/)QUY-DINH\.md$/i.test(x.duong));
  if (ds.length && o.isConnected) o.replaceChildren(h("section", { class: "mv-phan mv-mat", "aria-label": "Vừa bị xoá" }, h("div", { class: "ud-dau" }, h("h2", {}, bieu("canh_bao", 18), "Không thấy trên máy nữa"), ds.length > 1 && nut("Lấy lại tất cả", async (e) => { e.currentTarget.disabled = true; try { for (const x of ds) await goi("POST", "/tep/mat/lay-lai", { duong: x.duong }); bao("Đã lấy lại tất cả."); } catch (er) { baoLoi(er); } xong(); }, { kieu: "nut-xac-nhan" })), h("ul", { class: "qd-ds" }, ds.map((x) => dongMat(x, xong)))));
}

const khoiCachLam = (ds, napLai) => h("section", { class: "mv-phan", "aria-label": "Cách làm riêng" }, h("h2", {}, bieu("ky_nang", 18), "Cách làm riêng", ds.length > 0 && h("small", {}, ds.length)),
  ds.length ? h("ul", { class: "qd-ds" }, ds.map((x) => dongCachLam(x, napLai))) : h("p", { class: "nho" }, CHUA_CO()));

export async function trangCachLam(goc) {
  let r, loc = "";
  const oTim = h("input", { type: "search", placeholder: "Tìm kỹ năng", "aria-label": "Tìm kỹ năng", oninput: () => r && ve() });
  const cuaToi = () => {
    const q = thuong(oTim.value.trim()), ds = r.ds.filter((x) => thuong(`${x.ten} ${x.khi_nao}`).includes(q)), dung = ds.filter((x) => !x.tat), tat = ds.filter((x) => x.tat), nhom = [...new Set(dung.map((x) => x.mang))].sort((a, b) => (a !== "") - (b !== "") || a.localeCompare(b, "vi"));
    if (!ds.length) return [conTrong(q ? "Không có gì khớp." : CHUA_CO())];
    return [...nhom.map((m) => h("section", { class: "the-kinh khoi" }, h("h2", {}, m || "Mọi việc"), h("ul", { class: "qd-ds" }, dung.filter((x) => x.mang === m).map((x) => dongCachLam(x, nap))))),
      tat.length > 0 && h("section", { class: "the-kinh khoi" }, h("h2", {}, "Đang tắt"), h("ul", { class: "qd-ds" }, tat.map((x) => dongCachLam(x, nap))))].filter(Boolean);
  };
  const ve = () => khung.ds.replaceChildren(...(loc ? veCoSan(r.san, "ky-nang", oTim.value, nap) : cuaToi()));
  async function nap() {
    const dau = !r;
    try { r = await lay("/cach-lam-rieng"); } catch (e) { return khung.ds.replaceChildren(khoiLoi(e, nap)); }
    r.san = r.san.filter((x) => x.trang === "ky-nang");
    khung.datLoc([{ ma: "", ten: "Của tôi", so: r.ds.length }, { ma: "co-san", ten: "Có sẵn", so: r.san.length }]);
    if (dau && !r.ds.length) khung.chon("co-san"); else ve(); // chưa có gì của mình thì bày ngay thứ dùng được
  }
  const cTep = h("input", { type: "file", accept: ".zip,.skill", class: "an-mat", tabindex: "-1", "aria-hidden": "true", onchange: () => { const f = cTep.files[0]; cTep.value = ""; if (f) nhan(f); } });
  const gui = (f, ghi) => { const m = new FormData(); m.append("goi", f); if (ghi) m.append("ghi", "true"); return goi("POST", "/cach-lam-rieng/goi", m); };
  async function nhan(f) {
    let r;
    try { r = await gui(f); } catch (e) { return baoLoi(e); }
    const la = r.ds.some((x) => x.kich_ban.length || x.ra_ngoai.length);
    const d = hop("Thêm cách làm từ gói", h("ul", { class: "khoi" }, r.ds.map((x) => h("li", {}, h("strong", {}, x.ten), x.khi_nao && h("p", { class: "nho" }, x.khi_nao)))),
      h("p", {}, "Zero sẽ làm theo hướng dẫn trong gói này. Chỉ thêm gói của người " + anh() + " tin."), la && h("p", { class: "nho nhac" }, bieu("canh_bao", 14), "Trong gói có đoạn mã hoặc địa chỉ web. Zero chỉ chạy mã trong vùng cách ly, không có mạng."),
      h("div", { class: "hang cuoi" }, nut("Thôi", () => d.close()), nut("Thêm", async (e) => { e.currentTarget.disabled = true; try { await gui(f, true); d.close(); await nap(); bao("Đã thêm cách làm."); } catch (x) { d.close(); baoLoi(x); } }, { kieu: "nut-xac-nhan" })));
  }
  const khung = khungDs({ nhan: "Lọc kỹ năng", tim: oTim, nut: [nut("Thêm từ gói", () => cTep.click(), { bt: "nhap_vao", kieu: "hep-hinh" }), nut("Nhờ Zero viết", () => sangCuocMoi("Viết giúp một cách làm riêng cho việc này: "), { kieu: "nut-xac-nhan" })], doi: (ma) => { loc = ma; if (r) ve(); } });
  goc.append(cTep, khung.el);
  await nap();
}

// ---------- đã gửi ----------
const RA_SAO = { tra: ["Đã xong", "tot"], loi: ["Báo lỗi", "loi"], cho: ["Đợi bấm", "cho"], khong: ["Không gửi", ""], khong_ro: ["Chưa rõ", "cho"] };
const GIAI = { khong_ro: "Máy tắt đúng lúc đó nên chưa biết đã tới nơi chưa. Xem lại trong ứng dụng trước khi gửi lại.", cho: "Mở cuộc trò chuyện để bấm.", khong: "Không có gì ra khỏi máy." };
const tieuCua = (v) => { const k = Object.keys(v).find((x) => /subject|title|summary|tieu_?de/i.test(x)); return k && String(v[k]); };
export async function trangDaGui(goc) {
  const r = (await lay("/da-gui")) || { ds: [] }, ul = h("ul", { class: "ds-the mv-gui" }), o = h("input", { type: "search", placeholder: "Tìm người nhận, nội dung", "aria-label": "Tìm trong những gì đã gửi", oninput: () => { const q = thuong(o.value.trim()); for (const li of ul.children) li.hidden = !li.tim.includes(q); } });
  if (!r.ds.length) return goc.append(conTrong("Chưa có gì ra khỏi máy. Thư, lịch, ghi chú Zero gửi đi ở ứng dụng khác sẽ được ghi lại ở đây. Thử nhờ một thư:", nut("Soạn thư hẹn gặp khách", () => sangCuocMoi("Soạn thư ngắn hẹn gặp khách tuần này, hỏi tôi gửi cho ai và mấy giờ."))));
  ul.append(...r.ds.map((v) => {
    const [chu, mau] = v.gui && v.tinh_trang === "tra" ? ["Đã gửi", "tot"] : RA_SAO[v.tinh_trang], tieu = v.khach ? `${v.ai} gửi: ${v.vao.body}` : tieuCua(v.vao);
    return Object.assign(h("li", { class: "the-kinh" }, h("details", {}, h("summary", {}, h("span", { class: "mv-gui-ten" }, h("strong", {}, v.nhan.join(", ") || v.ten), h("span", { class: "nho mot-dong" }, tieu || v.nho.replace(/^(Việc hẹn giờ "[^"]*").*/s, "$1"))), h("span", { class: "huy " + mau }, chu), h("time", { class: "nho" }, ngayGio(v.luc.replace(" ", "T"), { gon: true }))),
      v.khach ? [h("p", { class: "nhieu-dong" }, v.vao.body), h("p", { class: "nho" }, `${v.ai} đọc rồi bấm gửi qua ${v.vao.kenh}.${v.vao.files ? ` Kèm ảnh ${v.vao.files.join(", ")}.` : ""}`)] : veThamSo(v.vao), GIAI[v.tinh_trang] && h("p", { class: "nho" }, GIAI[v.tinh_trang]), v.tra && (!v.khach || v.tinh_trang === "loi") && h("p", { class: "nho" }, "Ứng dụng trả lời: ", v.tra), v.nho && h("p", { class: "nho" }, /^Việc hẹn giờ "/.test(v.nho) ? v.nho.match(/^Việc hẹn giờ "[^"]*"/)[0] : `Lúc đó ${v.ai || anh()} nhờ: "${v.nho}"`)))
      , { tim: thuong([v.nhan, v.ten, v.nho, JSON.stringify(v.vao)].join(" ")) });
  }));
  goc.append(h("div", { class: "kd-dau" }, o), ul);
}
