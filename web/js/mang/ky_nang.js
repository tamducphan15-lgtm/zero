// Trang Kỹ năng: một danh sách gồm kỹ năng đầy đủ và cách làm sẵn, trang riêng của từng cái (bài, thử có và không, bản trước), nhập xuất; và dòng "Đã lưu kỹ năng" dưới câu trả lời.
import { h, bieu, NET, nut, nutHinh, congTac, khoiLoi, bieuMau, oNhap, bao, baoLoi, hop, thuong, khungDs, conTrong } from "../dom.js";
import { escForm } from "../esc-form.js";
import { goi, lay, phien } from "../goi.js";
import { veVao } from "../markdown.js";
import { thucDon } from "../tep/xem.js";
import { Anh } from "../xung-ho.js";
import { ngayGio } from "../ngay-gio.js";

NET.kho_zero = "m7.5 4.27 9 5.15M21 8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16ZM3.3 7l8.7 5 8.7-5M12 22V12";
NET.ky_nang = "M21.42 10.922a1 1 0 0 0-.019-1.838L12.83 5.18a2 2 0 0 0-1.66 0L2.6 9.08a1 1 0 0 0 0 1.832l8.57 3.908a2 2 0 0 0 1.66 0ZM22 10v6M6 12.5V16a6 3 0 0 0 12 0v-3.5";
const TOI = "#/ky-nang/", noi = (ma) => TOI + encodeURIComponent(ma);
const so = (n) => Math.round(n).toLocaleString("vi-VN");
export const mo = (tieuDe, ...con) => h("details", { class: "kn-mo" }, h("summary", {}, bieu("mui_ten", 16), tieuDe), con);
export const bam = (viec) => async (e) => { const b = e.currentTarget; b.disabled = true; try { await viec(); } catch (x) { baoLoi(x); } b.disabled = false; };

function huyThu(k, dang) {
  if (dang?.dang) return h("span", { class: "huy cho" }, "Đang thử");
  if (!k.thu) return null; // gần như cái nào cũng chưa thử: thứ ai cũng có thì thôi nói
  if (k.thu.cu) return h("span", { class: "huy" }, "Đã sửa từ lần thử trước");
  return h("span", { class: "huy " + (k.thu.dat ? "tot" : "cho") }, k.thu.dat ? "Thử đạt" : "Thử chưa đạt");
}
const dungRa = (d) => !d ? "Chưa dùng lần nào" : `Đã dùng ${d.so} lần, gần nhất ${ngayGio(d.gan_nhat)}` + (d.sua ? `, ${d.sua} lần phải sửa` : "") + (d.ngo ? `, ${d.ngo} lần còn chỗ ngờ` : "");
const TU = { tep: "Nhập từ tệp", github: "Từ GitHub", cach_lam: "Từ cách làm", san: "Có sẵn trong Zero" };

// ---------- chọn trong một gói vừa đọc (tệp, thư mục, GitHub) ----------
// `r.tom_tat`: lời hứa trả tóm tắt tiếng Việt, tới sau thì thay vào. `r.nen_chon`: đường dẫn nên lấy. `r.ung_dung`: ứng dụng có trong gói.
export function chonGoi(r, gui, thoi) {
  const ung = r.ung_dung || [], moTa = {}, muc = (k, loai, ...con) => {
    const nen = r.nen_chon?.length ? r.nen_chon.includes(k.duong) : loai === "ky_nang" && !k.da_co && r.ky_nang.length < 4;
    return h("li", { "data-tim": thuong(`${k.ten} ${k.khi_nao || k.dia_chi}`) }, h("label", { class: "o-chon" }, h("input", { type: "checkbox", value: k.duong, "data-loai": loai, checked: nen && !k.loi, disabled: !!k.loi }), h("strong", {}, k.ten),
      k.da_co && !k.loi && h("span", { class: "huy" }, "Đã có một cái cùng tên"), k.loi && h("span", { class: "huy" + (k.loi === "Đã thêm rồi" ? "" : " cho") }, k.loi)), h("div", { class: "kn-trong" }, con));
  };
  const dsKy = r.ky_nang.map((k) => {
    const bai = h("div", { class: "van-ban" }), xem = mo(`Xem bài hướng dẫn${k.tep.length ? ` và ${k.tep.length} tệp kèm` : ""}`, bai, k.tep.length > 0 && h("p", { class: "nho" }, k.tep.slice(0, 40).map((t) => t[0]).join(", ") + (k.tep.length > 40 ? "..." : "")));
    xem.addEventListener("toggle", () => { if (!bai.firstChild) veVao(bai, k.chu); }, { once: true });
    return muc(k, "ky_nang", moTa[k.duong] = h("p", {}, k.khi_nao || "Không có mô tả."), dieuCanBiet(k), xem);
  });
  if (r.nen_chon?.length) dsKy.sort((a, b) => b.querySelector("input").checked - a.querySelector("input").checked);
  r.tom_tat?.then((t) => { for (const [d, v] of Object.entries(t)) { moTa[d].replaceChildren(v.tom_tat); moTa[d].closest("li").dataset.tim += " " + thuong(v.tom_tat + " " + v.khi_nao); } }, () => {});
  const ds = h("div", { class: "kn-chon" }, dsKy.length > 0 && h("ul", {}, dsKy), ung.length > 0 && h("h3", {}, "Ứng dụng đi kèm"), ung.length > 0 && h("p", { class: "nho" }, `Thêm vào thì để tắt. ${Anh()} xem câu lệnh rồi tự bật ở trang Ứng dụng.`),
    ung.length > 0 && h("ul", {}, ung.map((u) => muc(u, "ung_dung", h("p", { class: "nho" }, u.la_lenh ? "Chạy trên máy này: " : "Gọi tới: ", h("code", {}, u.dia_chi)), u.can_khoa.length > 0 && h("p", { class: "nho" }, "Cần khoá: " + u.can_khoa.join(", "))))));
  const dang = (loai) => [...ds.querySelectorAll(`:checked[data-loai=${loai}]`)].map((x) => x.value);
  const nutGui = nut("Thêm", bam(async () => { await gui(dang("ky_nang"), dang("ung_dung")); }), { kieu: "nut-xac-nhan" });
  const doi = () => { const k = dang("ky_nang").length, u = dang("ung_dung").length; nutGui.replaceChildren(["Thêm", [k && `${k} kỹ năng`, u && `${u} ứng dụng`].filter(Boolean).join(", ")].join(" ").trim()); nutGui.disabled = !k && !u; };
  ds.addEventListener("change", doi); doi();
  const loc = h("input", { type: "search", placeholder: "Lọc trong danh sách", "aria-label": "Lọc trong danh sách", oninput: () => { for (const li of ds.querySelectorAll("li[data-tim]")) li.hidden = !li.dataset.tim.includes(thuong(loc.value.trim())); } });
  return h("div", { class: "khoi" }, h("p", {}, `Có ${[r.ky_nang.length && `${r.ky_nang.length} kỹ năng`, ung.length && `${ung.length} ứng dụng`].filter(Boolean).join(" và ")} trong đó. Chọn cái cần, kỹ năng thêm xong là dùng được ngay.`),
    r.ky_nang.length + ung.length > 12 && loc, ds, h("div", { class: "hang" }, nutGui, nut("Thôi", thoi)));
}
export const dieuCanBiet = (k) => (k.kich_ban.length || k.ra_ngoai.length || k.lenh.length) > 0 && h("ul", { class: "nho kn-biet" }, k.kich_ban.length > 0 && h("li", {}, `Có ${k.kich_ban.length} kịch bản chạy trên máy này: ${k.kich_ban.slice(0, 6).join(", ")}${k.kich_ban.length > 6 ? "..." : ""}`),
  k.lenh.length > 0 && h("li", {}, "Bảo chạy lệnh: ", k.lenh.slice(0, 5).join("; ")), k.ra_ngoai.length > 0 && h("li", {}, "Có nhắc tới địa chỉ ngoài: ", k.ra_ngoai.slice(0, 8).join(", ")));

async function docTep(tep) {
  let ds = [...tep];
  const duong = (t) => t.webkitRelativePath || t.name;
  if (ds[0]?.webkitRelativePath) { // thư mục to thì chỉ gửi phần nằm cạnh các SKILL.md
    const goc = ds.filter((t) => /(^|\/)skill\.md$/i.test(duong(t))).map((t) => duong(t).replace(/[^/]*$/, ""));
    ds = ds.filter((t) => goc.some((g) => duong(t).startsWith(g)) && !/(^|\/)(node_modules|\.git|__pycache__)\//.test(duong(t)));
    if (!ds.length) throw { loi: "Không thấy kỹ năng nào trong thư mục đó.", cach_sua: "Mỗi kỹ năng là một thư mục có tệp SKILL.md." };
    if (ds.length > 900) throw { loi: `Thư mục này có tới ${ds.length} tệp.`, cach_sua: "Chọn thư mục nhỏ hơn, hay nén lại thành tệp zip rồi chọn tệp đó." };
  }
  const f = new FormData();
  for (const t of ds) f.append("tep", t, duong(t));
  return goi("POST", "/ky-nang-nhap", f);
}

const nhoViet = () => {
  localStorage.setItem(`zero.nhap.${phien.boNao}.moi`, JSON.stringify({ chu: "Viết giúp tôi một kỹ năng mới. Việc cần làm: ", tep: [] }));
  location.hash = "#/tro-chuyen";
};

// ---------- danh sách ----------
const TAT_CA = "", DA_XOA = "da-xoa"; // các dòng lọc còn lại: bat, tat, cach_lam, "/" rồi tới tên nhóm
async function veDanhSach(goc) {
  let kho, tim = "", loc = TAT_CA;
  const than = h("div", { class: "ds-the" }), oPhu = h("div");
  const oTim = h("input", { type: "search", placeholder: "Tìm kỹ năng", "aria-label": "Tìm kỹ năng", oninput: () => khung.chon(TAT_CA) }); // gõ là tìm trong mọi kỹ năng
  const dong = () => { const co = oPhu.contains(document.activeElement); oPhu.replaceChildren(); if (co) document.querySelector(".kd-nut button")?.focus({ preventScroll: true }); }, hien = (tieuDe, ...con) => { oPhu.replaceChildren(h("section", { class: "the-kinh khoi", "aria-label": tieuDe }, h("h2", {}, tieuDe), con)); oPhu.querySelector("input,textarea")?.focus(); };
  const chonTep = (thuoc) => { const o = h("input", { type: "file", ...thuoc, onchange: async () => {
    if (!o.files.length) return;
    hien("Nhập kỹ năng", h("p", { class: "nho", role: "status" }, h("span", { class: "xoay" }), "Đang đọc"));
    try { const r = await docTep(o.files); hien("Nhập kỹ năng", chonGoi(r, async (chon) => { await goi("POST", "/ky-nang-nhap/" + r.cho, { chon }); dong(); await nap(); bao("Đã thêm kỹ năng."); }, dong)); } catch (e) { oPhu.replaceChildren(khoiLoi(e)); }
  } }); if (thuoc.thu_muc) o.webkitdirectory = true; o.click(); };
  const tuViet = () => hien("Viết kỹ năng", escForm(formBai({}, async (k) => { const { ma } = await goi("POST", "/ky-nang", k); location.hash = noi(ma); }, dong), dong));
  const khung = khungDs({ nhan: "Lọc kỹ năng", tim: oTim, doi: (ma) => { loc = ma; if (ma) oTim.value = ""; tim = thuong(oTim.value.trim()); if (kho) ve(); },
    nut: [nut("Tự viết", tuViet, { bt: "sua", kieu: "chi-may" }), nut(h("span", {}, "Nhờ ", h("span", { class: "chi-may" }, "Zero "), "viết"), nhoViet, { bt: "chat", kieu: "nut-xac-nhan" }), thucDon("Cách thêm khác", "ba_cham", () => [innerWidth <= 860 && ["sua", "Tự viết", tuViet], ["nhap_vao", "Nhập tệp zip", () => chonTep({ accept: ".zip,.skill,.md" })], ["thu_muc", "Nhập thư mục", () => chonTep({ thu_muc: 1 })]])] });
  goc.append(khung.el); khung.ds.append(oPhu, than);

  const theNhap = (c) => { // Zero thấy việc lặp lại, hỏi có lưu không
    const quyet = (luu) => bam(async () => { await goi("POST", "/cach-lam/" + c.ma, { luu }); bao(luu ? "Đã lưu cách làm." : "Zero không hỏi lại việc này nữa."); await nap(); });
    return h("article", { class: "the-kinh khoi" }, h("div", {}, h("span", { class: "huy cho" }, "Zero đề nghị lưu cách làm"), h("h2", {}, c.ten), h("p", { class: "nho" }, c.khi_nao)), h("div", { class: "ban-moi nhieu-dong" }, c.cac_buoc),
      h("div", { class: "hang" }, nut("Lưu", quyet(true), { kieu: "nut-xac-nhan" }), nut("Không", quyet(false))));
  };
  const dongKn = (k) => {
    const lam = k.loai === "cach_lam", duong = lam ? "/cach-lam/" + k.ma : "/ky-nang/" + k.ma;
    const el = h("li", { class: "kn-dong" + (k.bat ? "" : " tat") }, h("a", { href: noi(lam ? "cach-lam:" + k.ma : k.ma) }, h("span", { class: "kn-ten" }, h("strong", {}, k.ten), k.trang_thai !== "cho" && h("span", { class: "huy kn-tat" }, "Đang tắt"), lam ? h("span", { class: "huy" }, "Cách làm") : huyThu(k, kho.dang[k.ma])),
      h("span", { class: "kn-khi" }, k.khi_nao), h("span", { class: "nho" }, [k.nhom, TU[k.nguon?.loai], dungRa(k.dung)].filter(Boolean).join(" · "))),
    k.trang_thai !== "cho" && congTac(k.bat, "Dùng: " + k.ten, async (v) => { await goi("PATCH", duong, { bat: v }); k.bat = v; const goc_ = (lam ? kho.cach_lam : kho.ky_nang).find((x) => x.ma === k.ma); if (goc_) goc_.bat = v; el.classList.toggle("tat", !v); datCot(); }));
    return el;
  };
  const THUOC = { [TAT_CA]: () => true, bat: (k) => k.bat, tat: (k) => !k.bat, cach_lam: (k) => k.loai === "cach_lam" }, thuoc = (ma) => THUOC[ma] || ((k) => "/" + k.nhom === ma);
  const layHet = () => [...kho.ky_nang, ...kho.cach_lam.filter((c) => !c.nhap).map((c) => ({ ...c, loai: "cach_lam" }))];
  function datCot() {
    const het = layHet(), dong = (ma, ten, bt, nhom) => ({ ma, ten, bt, nhom, so: het.filter(thuoc(ma)).length }), cacNhom = [...new Set(het.map((k) => k.nhom).filter(Boolean))].sort((a, b) => a.localeCompare(b, "vi"));
    const cac = [dong(TAT_CA, "Tất cả", "luoi"), dong("bat", "Đang dùng", "xong"), dong("tat", "Đang tắt", "dung"), dong("cach_lam", "Cách làm", "bai_hoc"), ...(kho.da_xoa.length ? [{ ma: DA_XOA, ten: "Đã xoá", bt: "xoa", so: kho.da_xoa.length }] : []), ...cacNhom.map((n, i) => dong("/" + n, n, "ky_nang", !i && "Nhóm"))];
    if (!cac.some((c) => c.ma === loc)) loc = TAT_CA; // vừa lấy lại hay xoá cái cuối cùng của mục đang xem
    khung.datLoc(cac); khung.sang(loc);
  }
  function ve() {
    datCot();
    const het = layHet(), khop = (k) => !tim || tim.split(/\s+/).every((t) => thuong(`${k.ten} ${k.khi_nao} ${k.nhom || ""} ${k.ma}`).includes(t));
    const ds = loc === DA_XOA ? [] : het.filter((k) => thuoc(loc)(k) && khop(k)).sort((a, b) => (b.dung?.gan_nhat || b.luc).localeCompare(a.dung?.gan_nhat || a.luc)), nhap = !tim && [TAT_CA, "cach_lam"].includes(loc) ? kho.cach_lam.filter((c) => c.nhap) : [];
    than.replaceChildren(...[...nhap.map(theNhap), ds.length > 0 && h("ul", { class: "the-kinh kn-ds" }, ds.map(dongKn)),
      loc === DA_XOA ? h("section", { class: "the-kinh", "aria-label": "Đã xoá" }, h("p", { class: "nho" }, "Giữ 30 ngày kể từ lúc xoá."), h("ul", { class: "kn-rac" }, kho.da_xoa.map((d) => h("li", {}, h("span", {}, d.ten, d.luc && h("span", { class: "nho" }, " " + ngayGio(d.luc, { gon: true }))),
        nut("Lấy lại", bam(async () => { await goi("POST", `/${d.loai === "ky_nang" ? "ky-nang" : "cach-lam"}/${d.ma}/lay-lai`); await nap(); }), { kieu: "nut-chu" })))))
        : !ds.length && !nhap.length && conTrong(tim ? "Không có kỹ năng nào khớp." : het.length ? "Mục này chưa có kỹ năng nào." : "Kỹ năng là cách làm Zero học thuộc. Kể một việc hay làm, Zero viết lại giúp.", ...(!het.length && !tim ? [nut("Kể một việc", nhoViet, { bt: "chat" }), phien.toi.nguoi.la_chu && h("a", { class: "nut-chu", href: "#/kho-zero" }, "Xem cái có sẵn ở Kho Zero")] : []))].filter(Boolean));
    if (Object.values(kho.dang).some((t) => t.dang)) setTimeout(() => goc.isConnected && nap(), 3000);
  }
  async function nap() {
    try { kho = await lay("/ky-nang"); } catch (e) { than.replaceChildren(khoiLoi(e, nap)); return; }
    ve();
  }
  await nap();
}

function formBai(k, gui, thoi, lam) {
  const ten = h("input", { type: "text", value: k.ten || "", required: true, maxlength: "100" }), khi = h("textarea", { rows: "2", required: !lam, maxlength: "1024", value: k.khi_nao || "" }), nhom = h("input", { type: "text", value: k.nhom || "", maxlength: "40" }), chu = h("textarea", { rows: "14", required: true, value: k.chu || "" });
  return bieuMau([oNhap("Tên", ten), oNhap("Khi nào dùng", khi, "Zero chỉ nhìn câu này để biết lúc nào mở ra. Ghi việc gì, hay nói những chữ nào."), !lam && oNhap("Nhóm", nhom, "Không bắt buộc, như bán hàng, kế toán."),
    oNhap(lam ? "Các bước" : "Bài hướng dẫn", chu, lam ? "Chỗ thay đổi mỗi lần thì viết trong ngoặc nhọn, như {tháng}." : "Quy ước riêng, khuôn đầu ra kèm một ví dụ trọn vẹn, chỗ hay sai. Điều ai cũng biết thì khỏi ghi.")], "Lưu", () => gui({ ten: ten.value, khi_nao: khi.value, chu: chu.value, ...(lam ? {} : { nhom: nhom.value }) }), nut("Thôi", thoi));
}

const veLai = () => h("a", { class: "nut-chu kn-ve", href: "#/ky-nang" }, h("span", { class: "kn-lui" }, bieu("mui_ten", 16)), "Mọi kỹ năng");
const xoaRoi = (duong) => bam(async () => { await goi("DELETE", duong); location.hash = "#/ky-nang"; bao("Đã xoá. Lấy lại được trong 30 ngày.", { hoanTac: async () => { await goi("POST", duong + "/lay-lai"); dispatchEvent(new HashChangeEvent("hashchange")); } }); });
const xemBan = (b, ten, lui) => { const d = hop(ten, h("p", { class: "nho" }, b.khi_nao), h("div", { class: "ban-moi nhieu-dong kn-ban" }, b.chu ?? b.cac_buoc), h("div", { class: "hang cuoi" }, nut("Dùng lại bản này", bam(async () => { await lui(); d.close(); }), { kieu: "nut-xac-nhan" }))); };

// ---------- một cách làm ----------
async function veCachLam(goc, ma) {
  const duong = "/cach-lam/" + ma, el = h("div", { class: "ds-the" });
  goc.append(veLai(), el);
  async function nap() {
    const [ds, ban] = await Promise.all([lay("/ky-nang"), lay(duong + "/ban")]), c = ds.cach_lam.find((x) => x.ma === ma);
    if (!c) throw { loi: "Không có cách làm này." };
    const luu = (k) => goi("PATCH", duong, { ten: k.ten, khi_nao: k.khi_nao, cac_buoc: k.chu ?? k.cac_buoc }).then(nap), the = h("section", { class: "the-kinh khoi" });
    const sua = () => { the.replaceChildren(formBai({ ...c, chu: c.cac_buoc }, luu, nap, true)); the.querySelector("input").focus(); };
    the.append(h("div", { class: "ud-dau" }, h("div", {}, h("span", { class: "huy" }, "Cách làm Zero rút ra"), h("h1", {}, c.ten), h("p", {}, c.khi_nao)), congTac(c.bat, "Dùng: " + c.ten, (v) => goi("PATCH", duong, { bat: v }))),
      h("div", { class: "ban-moi nhieu-dong" }, c.cac_buoc), h("p", { class: "nho" }, dungRa(c.dung)),
      h("div", { class: "hang" }, nut("Sửa", sua, { bt: "sua" }), nut("Đổi thành kỹ năng", bam(async () => { const r = await goi("POST", "/ky-nang-tu-cach-lam/" + ma); location.hash = noi(r.ma); }), { title: "Để thử có và không, thêm tệp mẫu, và dùng chung cho cả bộ não" }), nut("Xoá", xoaRoi(duong), { bt: "xoa", kieu: "nut-nguy" })));
    el.replaceChildren(the, ...(ban.length ? [h("section", { class: "the-kinh" }, mo(`Bản trước (${ban.length})`, h("ul", { class: "kn-rac" }, ban.map((b) => h("li", {}, h("span", {}, ngayGio(b.luc)), nut("Xem", () => xemBan(b, b.ten, () => luu(b)), { kieu: "nut-chu" }))))))] : []));
  }
  try { await nap(); } catch (e) { el.replaceChildren(khoiLoi(e)); }
}

// ---------- một kỹ năng ----------
async function veMot(goc, ma) {
  const duong = "/ky-nang/" + encodeURIComponent(ma), el = h("div", { class: "ds-the" });
  let k, dangSua = "";
  goc.append(veLai(), el);
  const the = (ten, ...con) => h("section", { class: "the-kinh khoi", "aria-label": ten }, h("h2", {}, ten), con);
  const sua = async (than) => { await goi("PATCH", duong, than); dangSua = ""; await nap(); };
  const tienDo = (t) => h("div", { class: "khoi" }, h("p", { class: "nho", role: "status" }, h("span", { class: "xoay" }), t.buoc + (t.tong ? `, xong ${t.xong} trên ${t.tong} lượt` : "") + ". Rời trang cũng không sao."), t.tong > 0 && h("progress", { max: t.tong, value: t.xong, "aria-label": "Tiến độ" }));

  function phanThu() {
    const t = k.dang, dangChay = t?.dang, l = k.lan_thu, soCa = k.ca.lam?.length || 0;
    const chay = nut(l ? "Thử lại" : "Thử", bam(async () => { await goi("POST", duong + "/thu"); await nap(); }), { bt: "thu_lai", disabled: !!dangChay });
    const mot = (x) => h("li", {}, h("span", { class: "huy " + (x.dat ? "tot" : "loi") }, x.dat == null ? "Hỏng" : x.dat ? "Đúng" : "Sai"), " ", x.vi_sao, x.tra && mo("Câu trả lời", h("div", { class: "ban-moi nhieu-dong" }, x.tra)));
    const dem = (ds) => `${ds.filter((x) => x.dat).length}/${ds.length}`, [cu, moi] = l?.so_voi ? ["Bản cũ", "Bản mới"] : ["Không có", "Có kỹ năng"];
    const moDuoc = l && l.ca.flatMap((c) => c.moi).filter((x) => x.dat != null);
    return the("Có ích thật không", !l && h("p", {}, `Zero hỏi ${soCa || 3} câu mẫu, mỗi câu ba lần có kỹ năng và ba lần không, rồi để model khác chấm. Mất vài phút.`),
      l && h("p", {}, h("span", { class: "huy " + (l.dat ? "tot" : "cho") }, l.dat ? "Đạt" : "Chưa đạt"), " ", l.chu, l.ban !== k.ban && h("span", { class: "nho" }, " Đây là kết quả của bản trước khi sửa.")),
      l && h("table", { class: "kn-bang" }, h("thead", {}, h("tr", {}, h("th", {}, "Câu thử"), h("th", {}, cu), h("th", {}, moi))), h("tbody", {}, l.ca.map((c) => h("tr", {}, h("td", {}, c.cau), h("td", {}, dem(c.cu)), h("td", {}, dem(c.moi)))))),
      l && h("p", { class: "nho" }, `Mở đúng lúc ${moDuoc.filter((x) => x.mo).length} trên ${moDuoc.length} lần.`, l.tu?.[0] > 0 && ` Mỗi câu tốn ${so(l.tu[1])} token, không có thì ${so(l.tu[0])}` + (l.tien?.[0] > 0 ? ` (tiền quy đổi ${l.tien[1] >= l.tien[0] ? "thêm" : "bớt"} ${Math.abs(Math.round((l.tien[1] / l.tien[0] - 1) * 100))}%).` : "."), ` Thử ${ngayGio(l.luc)}.`),
      l && mo("Từng lần chấm", l.ca.map((c) => h("div", { class: "khoi kn-ca" }, h("strong", {}, c.cau), h("p", { class: "nho nhieu-dong" }, "Đúng là: ", c.dat_la), h("p", { class: "nho" }, moi), h("ul", {}, c.moi.map(mot)), h("p", { class: "nho" }, cu), h("ul", {}, c.cu.map(mot))))),
      t?.loi && !dangChay && khoiLoi({ loi: t.loi }), dangChay && t.viec === "thu" ? tienDo(t) : dangSua !== "ca" && h("div", { class: "hang" }, chay, nut(soCa ? `Sửa câu thử (${soCa})` : "Tự ghi câu thử", () => { dangSua = "ca"; ve(); }, { bt: "sua", disabled: !!dangChay })), dangSua === "ca" && formCa());
  }
  function formCa() {
    const cum = h("div", { class: "khoi" });
    const them = (c = { cau: "", dat_la: "" }) => cum.append(h("fieldset", { class: "kn-o-ca" }, h("legend", { class: "nho" }, "Một câu thử"), oNhap("Câu nhờ", h("textarea", { rows: "3", value: c.cau }), "Đủ dữ liệu ngay trong câu, nói như thường ngày."), oNhap("Thế nào là đúng", h("textarea", { rows: "2", value: c.dat_la })), nut("Bỏ câu này", (e) => e.currentTarget.closest("fieldset").remove(), { kieu: "nut-chu" })));
    (k.ca.lam?.length ? k.ca.lam : [undefined]).forEach((c) => them(c));
    const dong = (x) => h("textarea", { rows: "4", value: (k.ca[x] || []).join("\n") }), nenMo = dong("mo"), khong = dong("khong"), tach = (o) => o.value.split("\n");
    return bieuMau([cum, nut("Thêm câu thử", () => them(), { bt: "them" }), oNhap("Câu nên mở kỹ năng này", nenMo, "Mỗi dòng một câu. Để trống thì Zero tự soạn."), oNhap("Câu nghe giống mà không nên mở", khong)], "Lưu câu thử",
      () => sua({ ca: { lam: [...cum.children].map((f) => { const [a, b] = f.querySelectorAll("textarea"); return { cau: a.value, dat_la: b.value }; }), mo: tach(nenMo), khong: tach(khong) } }), nut("Thôi", () => { dangSua = ""; ve(); }));
  }
  function phanMoTa() {
    const t = k.dang, l = k.lan_chon, dangChay = t?.dang, con = l && l.moi !== k.khi_nao;
    return the("Có được mở đúng lúc không", h("p", {}, "Zero chỉ nhìn câu này để quyết định: ", h("em", {}, k.khi_nao || "(chưa có)")),
      l && con && h("div", { class: "ban-moi khoi" }, h("p", {}, h("strong", {}, "Câu Zero viết lại: "), l.moi), h("p", { class: "nho" }, `Chọn đúng ${l.dung[1]} trên ${l.tong} lần, câu đang dùng đúng ${l.dung[0]}.`),
        h("div", { class: "hang" }, nut("Dùng câu này", bam(() => sua({ khi_nao: l.moi })), { kieu: l.dung[1] > l.dung[0] ? "nut-xac-nhan" : "" }))),
      l && mo("Từng câu đã đo", h("ul", { class: "kn-do" }, l.cau.map((c) => h("li", {}, c.cau, h("span", { class: "nho" }, ` ${c.nen ? "nên mở" : "không nên mở"}, đang dùng đúng ${c.cu}/3, viết lại đúng ${c.moi}/3`))))),
      dangChay && t.viec === "mo_ta" ? tienDo(t) : h("div", { class: "hang" }, nut("Viết lại và đo", bam(async () => { await goi("POST", duong + "/mo-ta"); await nap(); }), { bt: "thu_lai", disabled: !!dangChay })));
  }
  function phanBai() {
    if (dangSua === "bai") return h("section", { class: "the-kinh" }, formBai(k, sua, () => { dangSua = ""; ve(); }));
    const bai = h("div", { class: "van-ban kn-bai" });
    veVao(bai, k.chu);
    const xem = async (t) => { try { hop(t, h("pre", { class: "kn-tep" }, (await lay(`${duong}/tep?duong=${encodeURIComponent(t)}`)).chu)); } catch (e) { baoLoi(e); } };
    return the("Bài hướng dẫn", bai, k.tep.length > 0 && mo(`Tệp kèm (${k.tep.length})`, h("ul", { class: "kn-tep-ds" }, k.tep.map(([t, c]) => h("li", {}, h("button", { type: "button", class: "nut-tep", onclick: () => xem(t) }, t), h("span", { class: "nho" }, c < 1024 ? ` ${c} byte` : ` ${so(c / 1024)} KB`))))), dieuCanBiet(k),
      k.cac_ban.length > 1 && mo(`Bản trước (${k.cac_ban.length - 1})`, h("ul", { class: "kn-rac" }, k.cac_ban.filter((b) => b.so !== k.ban).map((b) => h("li", {}, h("span", {}, `Bản ${b.so}`, h("span", { class: "nho" }, ` ${ngayGio(b.luc)}${b.vi ? ". " + b.vi : ""}`)),
        nut("Xem", async () => { try { xemBan(await lay(`${duong}/ban/${b.so}`), `Bản ${b.so}`, async () => { await goi("POST", `${duong}/ban/${b.so}`); await nap(); }); } catch (e) { baoLoi(e); } }, { kieu: "nut-chu" }))))));
  }
  function ve() {
    const g = k.nguon, dau = h("section", { class: "the-kinh khoi" }, h("div", { class: "ud-dau" }, h("div", {}, h("div", { class: "hang" }, huyThu(k, k.dang), k.nhom && h("span", { class: "huy" }, k.nhom)), h("h1", {}, k.ten), h("p", {}, k.khi_nao)),
      k.trang_thai !== "cho" && congTac(k.bat, "Dùng: " + k.ten, async (v) => { await goi("PATCH", duong, { bat: v }); k.bat = v; })),
    h("p", { class: "nho" }, dungRa(k.dung), g.loai && ". " + TU[g.loai] + (g.repo ? ` ${g.repo}, bản ${g.commit.slice(0, 7)}` : "") + (g.giay_phep ? `, giấy phép ${g.giay_phep}` : "")),
    h("div", { class: "hang" }, nut("Sửa", () => { dangSua = "bai"; ve(); el.querySelector("form input")?.focus(); }, { bt: "sua" }), h("a", { class: "nut", href: `/api${duong}/xuat?bo_nao=${encodeURIComponent(phien.boNao)}`, download: "" }, bieu("tep"), "Xuất zip"), nut("Xoá", xoaRoi(duong), { bt: "xoa", kieu: "nut-nguy" })));
    el.replaceChildren(dau, ...(dangSua === "bai" ? [phanBai()] : [phanThu(), phanMoTa(), phanBai()]));
  }
  let hen;
  async function nap() {
    clearTimeout(hen);
    try { k = await lay(duong); } catch (e) { el.replaceChildren(khoiLoi(e)); return; }
    if (!dangSua) ve();
    if (k.dang?.dang) hen = setTimeout(() => goc.isConnected && nap(), 2000);
  }
  await nap();
}

const ve = (goc, con) => { const ma = con && decodeURIComponent(con); return !ma ? veDanhSach(goc) : ma.startsWith("cach-lam:") ? veCachLam(goc, ma.slice(9)) : veMot(goc, ma); };
export const trang = [{ ma: "ky-nang", ten: "Kỹ năng", tenThe: "Mọi kỹ năng", bt: "ky_nang", nhom: "nang", thu: 1, ta: "Cách làm riêng cho một loại việc, như viết bảng hiệu. Gặp đúng việc là Zero mở ra làm theo.",
  cach: ["Bấm Nhờ Zero viết rồi kể việc cần làm, kèm một bản mẫu anh chị ưng ý.", "Zero viết xong thì dùng được từ câu sau.", "Mở kỹ năng, bấm Thử để biết có nó thì kết quả có khá hơn thật không."], ve }];

// ---------- dưới câu trả lời ----------
export function duoiTin(tin) {
  const cac = tin.trang_thai !== "dang" && tin.mang?.ky_nang;
  return cac?.length ? h("div", {}, cac.map((k) => h("div", { class: "da-nho" }, bieu("ky_nang", 16), h("span", { class: "ba-dong" }, h("strong", {}, k.cho ? "Đang tự thử kỹ năng: " : k.ban > 1 ? "Đã sửa kỹ năng: " : "Đã lưu kỹ năng: "), k.ten),
    !k.cho && nut("Thử", bam(async () => { await goi("POST", `/ky-nang/${k.ma}/thu`); location.hash = noi(k.ma); }), { kieu: "nut-chu" }), h("a", { class: "nut-chu", href: noi(k.ma) }, "Xem")))) : null;
}
