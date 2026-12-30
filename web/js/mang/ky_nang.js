// Trang Kỹ năng: một danh sách gồm kỹ năng đầy đủ và cách làm sẵn, trang riêng của từng cái (bài, thử có và không, bản trước), nhập xuất; và dòng "Đã lưu kỹ năng" dưới câu trả lời.
import { laMoi, trangCachLam } from "../mang-viec.js";
import { h, bieu, NET, nut, nutHinh, congTac, khoiLoi, bieuMau, oNhap, bao, baoLoi, hop, thuong, gonTen, khungDs, conTrong, escDong } from "../dom.js";
import { escForm } from "../esc-form.js";
import { sangCuocMoi } from "../cuoc-moi.js";
import { goi, lay, phien } from "../goi.js";
import { veVao } from "../markdown.js";
import { thucDon } from "../tep/xem.js";
import { Anh } from "../xung-ho.js";
import { ngayGio, hoaDau } from "../ngay-gio.js";

NET.kho_zero = "m7.5 4.27 9 5.15M21 8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16ZM3.3 7l8.7 5 8.7-5M12 22V12";
NET.ky_nang = "M21.42 10.922a1 1 0 0 0-.019-1.838L12.83 5.18a2 2 0 0 0-1.66 0L2.6 9.08a1 1 0 0 0 0 1.832l8.57 3.908a2 2 0 0 0 1.66 0ZM22 10v6M6 12.5V16a6 3 0 0 0 12 0v-3.5";
const TOI = "#/ky-nang/", noi = (ma) => TOI + encodeURIComponent(ma);
const so = (n) => Math.round(n).toLocaleString("vi-VN");
export const mo = (tieuDe, ...con) => h("details", { class: "kn-mo" }, h("summary", {}, bieu("mui_ten", 16), tieuDe), con);
export const bam = (viec) => async (e) => { const b = e.currentTarget; b.disabled = true; try { await viec(); } catch (x) { baoLoi(x); } b.disabled = false; };

const chuThu = (k, dang) => dang?.dang ? "Đang thử" : !k.thu ? "" : k.thu.cu ? "Đã sửa từ lần thử trước" : k.thu.dat ? "Thử đạt" : "Thử chưa đạt";
// Ở danh sách chỉ nói điều cần để ý; đạt hay chưa thử thì mở kỹ năng ra mới thấy
const huyThu = (k, dang) => { const chu = chuThu(k, dang); return ["Đang thử", "Thử chưa đạt"].includes(chu) && h("span", { class: "huy cho" }, chu); };
const dungRa = (d) => d && `Đã dùng ${d.so} lần, gần nhất ${ngayGio(d.gan_nhat)}` + (d.sua ? `, ${d.sua} lần phải sửa` : "") + (d.ngo ? `, ${d.ngo} lần còn chỗ ngờ` : "");
// Mô tả có khi dài cả nghìn chữ: ở danh sách chỉ lấy câu đầu, mở ra mới đọc đủ
export const motCau = (chu, dai = 120) => { const c = chu.replace(/\s+/g, " ").trim(); return gonTen((/^.{20,}?[.;!?](?= |$)/.exec(c)?.[0] || c).replace(/[.;]$/, ""), dai); };
const TU = { tep: "Nhập từ tệp", github: "Từ GitHub", cach_lam: "Từ cách làm", san: "Có sẵn trong Zero" };

// ---------- chọn trong một gói vừa đọc (tệp, thư mục, GitHub) ----------
// `r.tom_tat`: lời hứa trả tóm tắt tiếng Việt, tới sau thì thay vào. `r.nen_chon`: đường dẫn nên lấy. `r.ung_dung`: ứng dụng có trong gói.
export function chonGoi(r, gui, thoi) {
  const ung = r.ung_dung || [], moTa = {}, nen = (k) => r.nen_chon?.includes(k.duong);
  const muc = (k, loai, chon, ta, ...con) => h("li", { "data-tim": thuong(`${k.ten} ${k.khi_nao || k.dia_chi}`) },
    h("label", { class: "o-chon" }, h("input", { type: "checkbox", value: k.duong, "data-loai": loai, checked: chon && !k.loi, disabled: !!k.loi, "aria-label": [k.ten, k.loi || k.da_co && "đã có một cái cùng tên", k.kich_ban?.length > 0 && "chạy trên máy"].filter(Boolean).join(", ") }), h("strong", {}, k.ten),
      k.da_co && !k.loi && h("span", { class: "huy" }, "Đã có một cái cùng tên"), k.loi && h("span", { class: "huy" + (k.loi === "Đã thêm rồi" ? " tot" : " cho") }, k.loi), k.kich_ban?.length > 0 && h("span", { class: "huy" }, "Chạy trên máy")), h("div", { class: "kn-trong" }, ta, con));
  const mucKy = (k) => {
    const bai = h("div", { class: "van-ban" }), ta = h("p", { class: "kn-khi" }, k.khi_nao ? motCau(k.khi_nao) : "Không có mô tả."), du = h("p", { hidden: k.khi_nao.length <= 120 }, k.khi_nao); // câu ngắn thì đã đủ ở ngay trên
    const xem = mo("Xem bài", du, dieuCanBiet(k), bai, k.tep.length > 0 && h("p", { class: "nho" }, `Kèm ${k.tep.length} tệp: ` + k.tep.slice(0, 40).map((t) => t[0]).join(", ") + (k.tep.length > 40 ? "..." : "")));
    xem.addEventListener("toggle", () => { if (!bai.firstChild) veVao(bai, k.chu); }, { once: true });
    moTa[k.duong] = [ta, du];
    return muc(k, "ky_nang", r.nen_chon?.length ? nen(k) : !k.da_co && r.ky_nang.length < 4, ta, xem);
  };
  r.tom_tat?.then((t) => { for (const [d, v] of Object.entries(t)) { const [ta, du] = moTa[d]; ta.replaceChildren(v.tom_tat); du.replaceChildren(v.khi_nao); du.hidden = false; ta.closest("li").dataset.tim += " " + thuong(v.tom_tat + " " + v.khi_nao); } }, () => {});
  const nhat = r.ky_nang.filter(nen), con = r.ky_nang.filter((k) => !nen(k)), conLai = nhat.length > 0 && con.length > 0 && mo(`Còn ${con.length} bài nữa`, h("ul", {}, con.map(mucKy)));
  const ds = h("div", { class: "kn-chon" }, nhat.length > 0 && h("h2", {}, "Nên lấy"), nhat.length > 0 && h("ul", {}, nhat.map(mucKy)), conLai || con.length > 0 && h("ul", {}, con.map(mucKy)),
    ung.length > 0 && h("h2", {}, "Ứng dụng đi kèm"), ung.length > 0 && h("p", { class: "nho" }, `Thêm vào thì để tắt. ${Anh()} xem câu lệnh rồi tự bật ở trang Ứng dụng.`),
    ung.length > 0 && h("ul", {}, ung.map((u) => muc(u, "ung_dung", false, h("p", { class: "nho" }, u.la_lenh ? "Chạy trên máy này: " : "Gọi tới: ", h("code", {}, u.dia_chi)), u.can_khoa.length > 0 && h("p", { class: "nho" }, "Cần khoá: " + u.can_khoa.join(", "))))));
  const dang = (loai) => [...ds.querySelectorAll(`:checked[data-loai=${loai}]`)].map((x) => x.value);
  const nutGui = nut("Thêm", bam(async () => { await gui(dang("ky_nang"), dang("ung_dung")); }), { kieu: "nut-xac-nhan" });
  const doi = () => { const k = dang("ky_nang").length, u = dang("ung_dung").length; nutGui.replaceChildren(["Thêm", [k && `${k} kỹ năng`, u && `${u} ứng dụng`].filter(Boolean).join(", ")].join(" ").trim()); nutGui.disabled = !k && !u; };
  ds.addEventListener("change", doi); doi();
  const loc = h("input", { type: "search", placeholder: `Tìm trong ${r.ky_nang.length} bài`, "aria-label": "Tìm trong các bài", oninput: () => { const tu = thuong(loc.value.trim()); if (tu && conLai) conLai.open = true; for (const li of ds.querySelectorAll("li[data-tim]")) li.hidden = !li.dataset.tim.includes(tu); } });
  return h("div", { class: "khoi" }, r.ky_nang.length + ung.length > 12 && loc, ds, h("div", { class: "hang kn-them" }, nutGui, nut("Thôi", thoi)));
}
export const dieuCanBiet = (k) => (k.kich_ban.length || k.ra_ngoai.length || k.lenh.length) > 0 && h("ul", { class: "nho kn-biet" }, k.kich_ban.length > 0 && h("li", {}, `Có ${k.kich_ban.length} kịch bản chạy trên máy này: ${k.kich_ban.slice(0, 6).join(", ")}${k.kich_ban.length > 6 ? "..." : ""}`),
  k.lenh.length > 0 && h("li", {}, "Bảo chạy lệnh: ", k.lenh.slice(0, 5).join("; ")), k.ra_ngoai.length > 0 && h("li", {}, "Có nhắc tới địa chỉ ngoài: ", k.ra_ngoai.slice(0, 8).join(", ")));

// tep: danh sách tệp; tệp nằm trong một thư mục được thả vào thì mang đường dẫn ở `duong`, chọn qua ô chọn thư mục thì trình duyệt tự ghi
async function docTep(tep) {
  let ds = [...tep];
  const duong = (t) => t.duong || t.webkitRelativePath || t.name;
  if (ds.some((t) => duong(t).includes("/"))) { // thư mục to thì chỉ gửi phần nằm cạnh các SKILL.md
    const goc = ds.filter((t) => /(^|\/)skill\.md$/i.test(duong(t))).map((t) => duong(t).replace(/[^/]*$/, ""));
    ds = ds.filter((t) => goc.some((g) => duong(t).startsWith(g)) && !/(^|\/)(node_modules|\.git|__pycache__)\//.test(duong(t)));
    if (!ds.length) throw { loi: "Không thấy kỹ năng nào trong thư mục đó.", cach_sua: "Mỗi kỹ năng là một thư mục có tệp SKILL.md." };
    if (ds.length > 900) throw { loi: `Thư mục này có tới ${ds.length} tệp.`, cach_sua: "Chọn thư mục nhỏ hơn, hay nén lại thành tệp zip rồi chọn tệp đó." };
  }
  const f = new FormData();
  for (const t of ds) f.append("tep", t, duong(t));
  return goi("POST", "/ky-nang-nhap", f);
}

// Mọi tệp trong thứ vừa thả vào, kể cả thư mục lồng nhau. Phải gọi ngay trong sự kiện thả: xong sự kiện là trình duyệt cất danh sách đi
async function tepTha(dt) {
  const goc = [...dt.items].map((x) => x.webkitGetAsEntry?.()).filter(Boolean), ra = [], het = [...dt.files];
  if (!goc.some((g) => g.isDirectory)) return het;
  const vao = async (e) => {
    if (e.isFile) return void ra.push(Object.assign(await new Promise((ok, hong) => e.file(ok, hong)), { duong: e.fullPath.slice(1) }));
    if (/^(node_modules|\.git|__pycache__)$/.test(e.name)) return;
    for (const doc = e.createReader(); ;) { const con = await new Promise((ok, hong) => doc.readEntries(ok, hong)); if (!con.length) return; for (const x of con) await vao(x); } // mỗi lần đọc trình duyệt chỉ trả tối đa 100 mục
  };
  for (const g of goc) await vao(g);
  return ra;
}

const nhoViet = () => sangCuocMoi("Viết giúp tôi một kỹ năng mới. Việc cần làm: ");

// ---------- danh sách ----------
const IT = 12; // dưới chừng này kỹ năng thì các nhóm đã nằm gọn trong một màn: chỉ cần ô tìm, không cần hàng viên lọc
const TAT_CA = "", DA_XOA = "da-xoa"; // các dòng lọc còn lại: bat, tat, cach_lam, "/" rồi tới tên nhóm
async function veDanhSach(goc) {
  let kho, tim = "", loc = TAT_CA;
  const than = h("div", { class: "ds-the" }), oPhu = h("div");
  const oTim = h("input", { type: "search", placeholder: "Tìm kỹ năng", "aria-label": "Tìm kỹ năng", oninput: () => khung.chon(TAT_CA) }); // gõ là tìm trong mọi kỹ năng
  const dong = () => { const co = oPhu.contains(document.activeElement); oPhu.replaceChildren(); if (co) document.querySelector(".kd-nut button")?.focus({ preventScroll: true }); }, hien = (tieuDe, ...con) => { oPhu.replaceChildren(h("section", { class: "the-kinh khoi", "aria-label": tieuDe }, h("h2", {}, tieuDe), con)); oPhu.querySelector("input,textarea")?.focus(); };
  const nhan = async (doc) => { // doc: hứa của danh sách tệp
    hien("Nhập từ máy", h("p", { class: "nho", role: "status" }, h("span", { class: "xoay" }), "Đang đọc"));
    try { const r = await docTep(await doc); hien("Nhập từ máy", chonGoi(r, async (chon) => { await goi("POST", "/ky-nang-nhap/" + r.cho, { chon }); dong(); await nap(); bao("Đã thêm kỹ năng."); }, dong)); } catch (e) { oPhu.replaceChildren(khoiLoi(e, nhapVao, "Chọn lại")); }
  };
  function nhapVao() {
    const chon = (thuMuc) => () => { const o = h("input", { type: "file", accept: thuMuc ? null : ".zip,.skill,.md", onchange: () => o.files.length && nhan(o.files) }); if (thuMuc) o.webkitdirectory = true; o.click(); };
    const cho = h("div", { class: "kn-tha", ondragover: (e) => { e.preventDefault(); cho.classList.add("sang"); }, ondragleave: (e) => { if (!cho.contains(e.relatedTarget)) cho.classList.remove("sang"); }, ondrop: (e) => { e.preventDefault(); nhan(tepTha(e.dataTransfer)); } },
      h("p", {}, "Chọn tệp zip hay tệp md.", h("span", { class: "kn-keo" }, " Thả cả thư mục vào đây cũng được.")), h("div", { class: "hang" }, nut("Chọn tệp", chon(false), { bt: "tep" }), nut("Chọn thư mục", chon(true), { bt: "thu_muc", kieu: "kn-thu-muc" }), nut("Thôi", dong, { kieu: "nut-chu" })));
    escDong(cho, dong); hien("Nhập từ máy", cho); cho.querySelector("button").focus();
  }
  const tuViet = () => hien("Viết kỹ năng", escForm(formBai({}, async (k) => { const { ma } = await goi("POST", "/ky-nang", k); location.hash = noi(ma); }, dong), dong));
  const them = thucDon("Thêm kỹ năng", "them", () => [["chat", "Nhờ Zero viết", nhoViet], ["sua", "Tự viết", tuViet], ["nhap_vao", "Nhập từ máy", nhapVao]], { chu: true });
  them.classList.add("nut-xac-nhan");
  const khung = khungDs({ nhan: "Lọc kỹ năng", tim: oTim, doi: (ma) => { loc = ma; if (ma) oTim.value = ""; tim = thuong(oTim.value.trim()); if (kho) ve(); }, nut: them });
  goc.append(khung.el); khung.ds.append(oPhu, than);

  const theNhap = (c) => { // Zero thấy việc lặp lại, hỏi có lưu không
    const quyet = (luu) => bam(async () => { await goi("POST", "/cach-lam/" + c.ma, { luu }); bao(luu ? "Đã lưu cách làm." : "Zero không hỏi lại việc này nữa."); await nap(); });
    return h("article", { class: "the-kinh khoi" }, h("div", {}, h("span", { class: "huy cho" }, "Zero đề nghị lưu cách làm"), h("h2", {}, c.ten), h("p", { class: "nho" }, c.khi_nao)), mo("Xem các bước", h("div", { class: "ban-moi nhieu-dong" }, c.cac_buoc)),
      h("div", { class: "hang" }, nut("Lưu", quyet(true), { kieu: "nut-xac-nhan" }), nut("Không", quyet(false))));
  };
  const dongKn = (k) => {
    const lam = k.loai === "cach_lam", duong = lam ? "/cach-lam/" + k.ma : "/ky-nang/" + k.ma;
    const el = h("li", { class: "kn-dong" + (k.bat ? "" : " tat") }, h("a", { href: noi(lam ? "cach-lam:" + k.ma : k.ma), title: k.ten }, h("strong", {}, k.ten), h("span", { class: "kn-khi" }, motCau(k.khi_nao)), !lam && huyThu(k, kho.dang[k.ma]), k.dung && h("small", { title: dungRa(k.dung) }, `${k.dung.so} lần`)),
      k.trang_thai !== "cho" && congTac(k.bat, "Dùng: " + k.ten, async (v) => { await goi("PATCH", duong, { bat: v }); k.bat = v; const goc_ = (lam ? kho.cach_lam : kho.ky_nang).find((x) => x.ma === k.ma); if (goc_) goc_.bat = v; el.classList.toggle("tat", !v); datCot(); }));
    return el; // vừa gạt thì đứng yên tại chỗ để gạt lại được, lần sau mở trang mới về đúng nhóm
  };
  // Đang dùng thì theo nhóm việc, xếp theo tên nhóm; chưa có nhóm và cách làm đứng sau; đang tắt gom hết xuống cuối. Trong nhóm: hay dùng trước, rồi theo tên
  const CACH_LAM = "Cách làm Zero rút ra", KHONG_NHOM = "Chưa xếp nhóm", TAT = "Đang tắt", CUOI = [KHONG_NHOM, CACH_LAM, TAT];
  const cacPhan = (ds) => {
    const phan = Map.groupBy(ds, (k) => !k.bat && k.trang_thai !== "cho" ? TAT : k.loai === "cach_lam" ? CACH_LAM : k.nhom ? hoaDau(k.nhom) : KHONG_NHOM);
    return [...phan].sort(([a], [b]) => CUOI.indexOf(a) - CUOI.indexOf(b) || a.localeCompare(b, "vi")).map(([ten, cac], i) => h("section", { class: "kn-nhom", "aria-labelledby": "kn-n" + i }, h("h2", { id: "kn-n" + i }, ten === KHONG_NHOM && phan.size === 1 ? "Đang dùng" : ten),
      h("ul", {}, cac.sort((a, b) => (b.dung?.so || 0) - (a.dung?.so || 0) || a.ten.localeCompare(b.ten, "vi")).map(dongKn))));
  };
  const THUOC = { [TAT_CA]: () => true, bat: (k) => k.bat, tat: (k) => !k.bat, cach_lam: (k) => k.loai === "cach_lam" }, thuoc = (ma) => THUOC[ma] || ((k) => k.nhom && hoaDau(k.nhom) === hoaDau(ma.slice(1))); // "kế toán" với "Kế toán" là một nhóm
  const layHet = () => [...kho.ky_nang, ...kho.cach_lam.filter((c) => !c.nhap).map((c) => ({ ...c, loai: "cach_lam" }))];
  function datCot() {
    const het = layHet(), dong = (ma, ten, bt, nhom) => ({ ma, ten, bt, nhom, so: het.filter(thuoc(ma)).length }), cacNhom = [...new Map(het.filter((k) => k.nhom).map((k) => [hoaDau(k.nhom), k.nhom])).values()].sort((a, b) => a.localeCompare(b, "vi"));
    const it = het.length < IT, rac = kho.da_xoa.length ? [{ ma: DA_XOA, ten: "Đã xoá", bt: "xoa", so: kho.da_xoa.length }] : [];
    khung.el.classList.toggle("it", it);
    const cac = it ? [dong(TAT_CA, "Tất cả", "luoi"), ...rac] : [dong(TAT_CA, "Tất cả", "luoi"), dong("bat", "Đang dùng", "xong"), dong("tat", "Đang tắt", "dung"), dong("cach_lam", "Cách làm", "bai_hoc"), ...rac, ...cacNhom.map((n, i) => dong("/" + n, hoaDau(n), "ky_nang", !i && "Nhóm"))];
    if (!cac.some((c) => c.ma === loc)) loc = TAT_CA; // vừa lấy lại hay xoá cái cuối cùng của mục đang xem
    khung.datLoc(cac); khung.sang(loc);
  }
  function ve() {
    datCot();
    const het = layHet(), khop = (k) => !tim || tim.split(/\s+/).every((t) => thuong(`${k.ten} ${k.khi_nao} ${k.nhom || ""} ${k.ma}`).includes(t));
    const ds = loc === DA_XOA ? [] : het.filter((k) => thuoc(loc)(k) && khop(k)), nhap = !tim && [TAT_CA, "cach_lam"].includes(loc) ? kho.cach_lam.filter((c) => c.nhap) : [];
    than.replaceChildren(...[...nhap.map(theNhap), ds.length > 0 && h("div", { class: "kn-ds" }, cacPhan(ds)),
      loc === DA_XOA ? h("section", { class: "the-kinh khoi", "aria-label": "Đã xoá" }, h("div", { class: "kn-rac-dau" }, h("h2", {}, "Đã xoá"), nut("Về mọi kỹ năng", () => khung.chon(TAT_CA), { kieu: "nut-chu" })), h("p", { class: "nho" }, "Giữ 30 ngày kể từ lúc xoá."), h("ul", { class: "kn-rac" }, kho.da_xoa.map((d) => h("li", {}, h("span", {}, d.ten, d.luc && h("span", { class: "nho" }, " " + ngayGio(d.luc, { gon: true }))),
        nut("Lấy lại", bam(async () => { await goi("POST", `/${d.loai === "ky_nang" ? "ky-nang" : "cach-lam"}/${d.ma}/lay-lai`); await nap(); }), { kieu: "nut-chu" })))))
        : !ds.length && !nhap.length && conTrong(tim ? "Không có kỹ năng nào khớp." : het.length ? "Mục này chưa có kỹ năng nào." : "Kỹ năng là cách làm Zero học thuộc. Kể một việc hay làm, Zero viết lại giúp.", ...(!het.length && !tim ? [nut("Kể một việc", nhoViet, { bt: "chat" }), phien.toi.nguoi.la_chu && h("a", { class: "nut-chu", href: "#/kho-zero" }, "Xem cái có sẵn ở Kho Zero")] : [])),
      loc !== DA_XOA && !tim && het.length < IT && kho.da_xoa.length > 0 && nut(`Đã xoá (${kho.da_xoa.length})`, () => khung.chon(DA_XOA), { bt: "xoa", kieu: "nut-chu kn-toi-rac" })].filter(Boolean));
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
  return bieuMau([oNhap("Tên", ten), oNhap("Khi nào dùng", khi, "Zero chỉ nhìn câu này để biết lúc nào mở ra: việc gì, hay nói chữ nào."), !lam && oNhap("Nhóm", nhom, "Không bắt buộc, như bán hàng, kế toán."),
    oNhap(lam ? "Các bước" : "Bài hướng dẫn", chu, lam ? "Chỗ thay đổi mỗi lần thì viết trong ngoặc nhọn, như {tháng}." : "Ghi quy ước riêng, một ví dụ trọn vẹn, chỗ hay sai. Điều ai cũng biết thì khỏi.")], "Lưu", () => gui({ ten: ten.value, khi_nao: khi.value, chu: chu.value, ...(lam ? {} : { nhom: nhom.value }) }), nut("Thôi", thoi));
}

const veLai = () => h("a", { class: "nut-chu kn-ve", href: "#/ky-nang" }, h("span", { class: "kn-lui" }, bieu("mui_ten", 16)), "Mọi kỹ năng");
const xoaRoi = (duong) => async () => { try { await goi("DELETE", duong); } catch (e) { return baoLoi(e); } location.hash = "#/ky-nang"; bao("Đã xoá. Lấy lại được trong 30 ngày.", { hoanTac: async () => { await goi("POST", duong + "/lay-lai"); dispatchEvent(new HashChangeEvent("hashchange", { oldURL: location.href, newURL: location.href })); } }); };
// Đầu trang của một kỹ năng hay một cách làm: tên, dùng khi nào, công tắc, Dùng ngay, Sửa, và thực đơn ba chấm. cau: hứa của câu mẫu đặt sẵn vào ô soạn, trống thì đặt câu theo tên
const DOI_CAU = 1200; // mili giây: câu mẫu soạn từ lúc mở trang, bấm sớm quá thì đợi thêm chừng này rồi thôi
function dauMot(k, { phu, doiBat, sua, viec, cau }) {
  const dai = k.khi_nao.length > 260, ta = h("p", { class: "kn-ta" + (dai ? " gon" : "") }, k.khi_nao), chuBat = h("span", { "aria-hidden": "true" });
  const dung = nut("", async () => {
    dung.disabled = true; dung.replaceChildren(h("span", { class: "xoay" }), "Đang mở");
    try {
      if (!k.bat) { await doiBat(true); datBat(true); }
      const mau = await Promise.race([cau, new Promise((r) => setTimeout(r, DOI_CAU))]) || `Dùng cách "${k.ten}" giúp tôi:`;
      sangCuocMoi(mau.replace(/:$/, ": "));
    } catch (e) { dung.disabled = false; datBat(k.bat); baoLoi(e); }
  }, { kieu: "nut-xac-nhan" });
  const datBat = (v) => { k.bat = v; chuBat.replaceChildren(v ? "Đang dùng" : "Đang tắt"); dung.replaceChildren(v ? "Dùng ngay" : "Bật và dùng ngay"); };
  datBat(k.bat);
  const nutDu = dai && nut("Xem đủ", () => { const gon = ta.classList.toggle("gon"); nutDu.replaceChildren(gon ? "Xem đủ" : "Thu gọn"); nutDu.setAttribute("aria-expanded", String(!gon)); }, { kieu: "nut-chu", "aria-expanded": "false" });
  return h("header", { class: "kn-dau" }, h("h1", {}, k.ten), h("div", { class: "kn-lam" }, k.trang_thai !== "cho" && h("label", { class: "kn-bat" }, chuBat, congTac(k.bat, "Dùng: " + k.ten, async (v) => { await doiBat(v); datBat(v); })), k.trang_thai !== "cho" && dung, nut("Sửa", sua), thucDon("Việc khác", "ba_cham", () => viec)),
    h("div", { class: "kn-noi" }, ta, nutDu, phu.filter(Boolean).length > 0 && h("p", { class: "nho" }, phu.filter(Boolean).join(" · "))));
}
// Phần phụ của trang chi tiết: một dòng gập, tên bên trái, tình trạng bên phải. moRoi nhớ phần đang mở để vẽ lại vẫn mở
function gap(moRoi, khoa, ten, phu, ...con) {
  const d = h("details", { class: "kn-gap", open: moRoi.has(khoa) }, h("summary", {}, bieu("mui_ten", 16), h("h2", {}, ten), phu && h("small", {}, phu)), h("div", { class: "khoi" }, con));
  d.addEventListener("toggle", () => moRoi[d.open ? "add" : "delete"](khoa));
  return d;
}
const xemBan = (b, ten, lui) => { const d = hop(ten, h("p", { class: "nho" }, b.khi_nao), h("div", { class: "ban-moi nhieu-dong kn-ban" }, b.chu ?? b.cac_buoc), h("div", { class: "hang cuoi" }, nut("Dùng lại bản này", bam(async () => { await lui(); d.close(); }), { kieu: "nut-xac-nhan" }))); };

// ---------- một cách làm ----------
async function veCachLam(goc, ma) {
  const duong = "/cach-lam/" + ma, el = h("div", { class: "ds-the" }), moRoi = new Set();
  goc.append(veLai(), el);
  async function nap() {
    const [ds, ban] = await Promise.all([lay("/ky-nang"), lay(duong + "/ban")]), c = ds.cach_lam.find((x) => x.ma === ma);
    if (!c) throw { loi: "Không có cách làm này." };
    const luu = (k) => goi("PATCH", duong, { ten: k.ten, khi_nao: k.khi_nao, cac_buoc: k.chu ?? k.cac_buoc }).then(nap);
    const sua = () => { el.replaceChildren(h("h1", {}, "Sửa cách làm"), h("section", { class: "the-kinh" }, formBai({ ...c, chu: c.cac_buoc }, luu, nap, true))); el.querySelector("input").focus(); };
    const doi = async () => { try { const r = await goi("POST", "/ky-nang-tu-cach-lam/" + ma); location.hash = noi(r.ma); } catch (e) { baoLoi(e); } };
    el.replaceChildren(...[dauMot(c, { phu: ["Cách làm Zero rút ra", dungRa(c.dung)], doiBat: (v) => goi("PATCH", duong, { bat: v }), sua, cau: c.cau, viec: [["ky_nang", "Đổi thành kỹ năng", doi], ["xoa", "Xoá", xoaRoi(duong), true]] }),
      h("section", { class: "kn-than", "aria-label": "Các bước" }, h("p", { class: "nhieu-dong" }, c.cac_buoc)),
      ban.length > 0 && h("div", { class: "kn-phu" }, gap(moRoi, "ban", "Bản trước", String(ban.length), h("ul", { class: "kn-rac" }, ban.map((b) => h("li", {}, h("span", {}, ngayGio(b.luc)), nut("Xem", () => xemBan(b, b.ten, () => luu(b)), { kieu: "nut-chu" }))))))].filter(Boolean));
  }
  try { await nap(); } catch (e) { el.replaceChildren(khoiLoi(e)); }
}

// ---------- một kỹ năng ----------
const CAO_GAP = 460; // bài cao hơn chừng này một nửa thì gập lại, có nút Xem hết
async function veMot(goc, ma) {
  const duong = "/ky-nang/" + encodeURIComponent(ma), el = h("div", { class: "ds-the" }), oKiem = h("div"), moRoi = new Set();
  let k, dangSua = "", cauMau, khiMau;
  goc.append(veLai(), el);
  const sua = async (than) => { await goi("PATCH", duong, than); dangSua = ""; await nap(true); };
  const tienDo = (t) => h("div", { class: "khoi" }, h("p", { class: "nho", role: "status" }, h("span", { class: "xoay" }), t.buoc + (t.tong ? `, xong ${t.xong} trên ${t.tong} lượt` : "") + ". Rời trang cũng không sao."), t.tong > 0 && h("progress", { max: t.tong, value: t.xong, "aria-label": "Tiến độ" }));

  function phanThu() {
    const t = k.dang, dangChay = t?.dang, l = k.lan_thu, soCa = k.ca.lam?.length || 0;
    const chay = nut(l ? "Thử lại" : "Thử", bam(async () => { await goi("POST", duong + "/thu"); await nap(); }), { bt: "thu_lai", disabled: !!dangChay });
    const mot = (x) => h("li", {}, h("span", { class: "huy " + (x.dat ? "tot" : "loi") }, x.dat == null ? "Hỏng" : x.dat ? "Đúng" : "Sai"), " ", x.vi_sao, x.tra && mo("Câu trả lời", h("div", { class: "ban-moi nhieu-dong" }, x.tra)));
    const dem = (ds) => `${ds.filter((x) => x.dat).length}/${ds.length}`, [cu, moi] = l?.so_voi ? ["Bản cũ", "Bản mới"] : ["Không có", "Có kỹ năng"];
    const moDuoc = l && l.ca.flatMap((c) => c.moi).filter((x) => x.dat != null);
    return h("section", { class: "khoi", "aria-label": "Có ích thật không" }, h("h3", {}, "Có nó thì làm tốt hơn không?"), !l && h("p", {}, `Zero làm ${soCa || 3} việc mẫu, lúc có lúc không có kỹ năng này, rồi chấm xem bên nào đúng hơn. Mất vài phút.`),
      l && h("p", {}, h("span", { class: "huy " + (l.dat ? "tot" : "cho") }, l.dat ? "Đạt" : "Chưa đạt"), " ", l.chu, l.ban !== k.ban && h("span", { class: "nho" }, " Đây là kết quả của bản trước khi sửa.")),
      l && mo("Xem từng câu thử", h("table", { class: "kn-bang" }, h("thead", {}, h("tr", {}, h("th", {}, "Câu thử"), h("th", {}, cu), h("th", {}, moi))), h("tbody", {}, l.ca.map((c) => h("tr", {}, h("td", {}, c.cau), h("td", {}, dem(c.cu)), h("td", {}, dem(c.moi)))))),
        h("p", { class: "nho" }, `Mở đúng lúc ${moDuoc.filter((x) => x.mo).length} trên ${moDuoc.length} lần.`, l.tu?.[0] > 0 && ` Mỗi câu tốn ${so(l.tu[1])} token, không có thì ${so(l.tu[0])}` + (l.tien?.[0] > 0 ? ` (tiền quy đổi ${l.tien[1] >= l.tien[0] ? "thêm" : "bớt"} ${Math.abs(Math.round((l.tien[1] / l.tien[0] - 1) * 100))}%).` : "."), ` Thử ${ngayGio(l.luc)}.`),
        l.ca.map((c) => h("div", { class: "khoi kn-ca" }, h("strong", {}, c.cau), h("p", { class: "nho nhieu-dong" }, "Đúng là: ", c.dat_la), h("p", { class: "nho" }, moi), h("ul", {}, c.moi.map(mot)), h("p", { class: "nho" }, cu), h("ul", {}, c.cu.map(mot))))),
      t?.loi && !dangChay && khoiLoi({ loi: t.loi }), dangChay && t.viec === "thu" ? tienDo(t) : dangSua !== "ca" && h("div", { class: "hang" }, chay, nut(soCa ? `Sửa câu thử (${soCa})` : "Tự ghi câu thử", () => { dangSua = "ca"; veKiem(); }, { bt: "sua", disabled: !!dangChay })), dangSua === "ca" && formCa());
  }
  function formCa() {
    const cum = h("div", { class: "khoi" });
    const them = (c = { cau: "", dat_la: "" }) => cum.append(h("fieldset", { class: "kn-o-ca" }, h("legend", { class: "nho" }, "Một câu thử"), oNhap("Câu nhờ", h("textarea", { rows: "3", value: c.cau }), "Đủ dữ liệu ngay trong câu, nói như thường ngày."), oNhap("Thế nào là đúng", h("textarea", { rows: "2", value: c.dat_la })), nut("Bỏ câu này", (e) => e.currentTarget.closest("fieldset").remove(), { kieu: "nut-chu" })));
    (k.ca.lam?.length ? k.ca.lam : [undefined]).forEach((c) => them(c));
    const dong = (x) => h("textarea", { rows: "4", value: (k.ca[x] || []).join("\n") }), nenMo = dong("mo"), khong = dong("khong"), tach = (o) => o.value.split("\n");
    return bieuMau([cum, nut("Thêm câu thử", () => them(), { bt: "them" }), oNhap("Câu nên mở kỹ năng này", nenMo, "Mỗi dòng một câu. Để trống thì Zero tự soạn."), oNhap("Câu nghe giống mà không nên mở", khong)], "Lưu câu thử",
      () => sua({ ca: { lam: [...cum.children].map((f) => { const [a, b] = f.querySelectorAll("textarea"); return { cau: a.value, dat_la: b.value }; }), mo: tach(nenMo), khong: tach(khong) } }), nut("Thôi", () => { dangSua = ""; veKiem(); }));
  }
  function phanMoTa() {
    const t = k.dang, l = k.lan_chon, dangChay = t?.dang, con = l && l.moi !== k.khi_nao;
    return h("section", { class: "khoi", "aria-label": "Có được mở đúng lúc không" }, h("h3", {}, "Zero có mở nó đúng lúc không?"), h("p", {}, "Zero chỉ nhìn câu nằm ngay dưới tên kỹ năng để biết lúc mở. Bấm nút này thì Zero viết thử một câu khác, rồi đo xem câu nào dễ nhận ra hơn."),
      l && con && h("div", { class: "ban-moi khoi" }, h("p", {}, h("strong", {}, "Câu Zero viết lại: "), l.moi), h("p", { class: "nho" }, `Chọn đúng ${l.dung[1]} trên ${l.tong} lần, câu đang dùng đúng ${l.dung[0]}.`),
        h("div", { class: "hang" }, nut("Dùng câu này", bam(() => sua({ khi_nao: l.moi }))))),
      l && mo("Từng câu đã đo", h("ul", { class: "kn-do" }, l.cau.map((c) => h("li", {}, c.cau, h("span", { class: "nho" }, ` ${c.nen ? "nên mở" : "không nên mở"}, đang dùng đúng ${c.cu}/3, viết lại đúng ${c.moi}/3`))))),
      dangChay && t.viec === "mo_ta" ? tienDo(t) : h("div", { class: "hang" }, nut("Viết lại và đo", bam(async () => { await goi("POST", duong + "/mo-ta"); await nap(); }), { bt: "thu_lai", disabled: !!dangChay })));
  }
  function veKiem() {
    if (k.dang?.dang || k.dang?.loi) moRoi.add("kiem");
    oKiem.replaceChildren(gap(moRoi, "kiem", "Kiểm xem có ích không", chuThu(k, k.dang) || "Chưa thử", phanThu(), phanMoTa()));
  }

  // Bài dài thì có mục lục và gập bớt, bấm một mục hay nút Xem hết là bung ra
  function phanBai() {
    const bai = h("div", { class: "van-ban kn-bai" });
    veVao(bai, k.chu);
    const tron = (chu) => thuong(chu).replace(/[^a-z0-9]/g, "");
    if (bai.firstChild?.matches?.(".de1") && tron(bai.firstChild.textContent) === tron(k.ten)) bai.firstChild.remove(); // tên đã ở ngay trên
    const muc = [...bai.querySelectorAll(":scope > :is(.de1, .de2)")];
    const bung = () => { moRoi.add("bai"); bai.classList.remove("gon"); nutHet.hidden = true; };
    const nutHet = nut("Xem hết bài", () => { bung(); const o = [...bai.children].find((e) => e.offsetTop > CAO_GAP) || bai; o.tabIndex = -1; o.focus({ preventScroll: true }); }, { hidden: true });
    bai.addEventListener("focusin", (e) => { if (bai.classList.contains("gon") && e.target.getBoundingClientRect().bottom > bai.getBoundingClientRect().bottom) bung(); });
    const mucLuc = muc.length > 2 && h("nav", { class: "kn-muc-luc", "aria-label": "Mục lục" }, h("h3", {}, "Trong bài"), h("ul", {}, muc.map((e) => h("li", {}, h("button", { type: "button", onclick: () => { bung(); e.tabIndex = -1; e.focus({ preventScroll: true }); e.scrollIntoView({ block: "start" }); } }, e.textContent)))));
    const o = h("section", { class: "kn-than" + (mucLuc ? " co-muc" : ""), "aria-label": "Bài hướng dẫn" }, h("div", {}, h("p", { class: "nho" }, "Zero làm theo bài này"), bai, nutHet), mucLuc);
    o.do = () => {
      if (bai.offsetHeight <= CAO_GAP * 1.5) { mucLuc && mucLuc.remove(); o.classList.remove("co-muc"); } else if (!moRoi.has("bai")) { bai.classList.add("gon"); nutHet.hidden = false; }
    };
    return o;
  }
  function phanPhu() {
    const g = k.nguon, biet = dieuCanBiet(k), xem = async (t) => { try { hop(t, h("pre", { class: "kn-tep" }, (await lay(`${duong}/tep?duong=${encodeURIComponent(t)}`)).chu)); } catch (e) { baoLoi(e); } };
    veKiem();
    return h("div", { class: "kn-phu" }, oKiem,
      k.tep.length > 0 && gap(moRoi, "tep", "Tệp kèm", String(k.tep.length), h("ul", { class: "kn-tep-ds" }, k.tep.map(([t, c]) => h("li", {}, h("button", { type: "button", class: "nut-tep", onclick: () => xem(t) }, t), h("span", { class: "nho" }, c < 1024 ? ` ${c} byte` : ` ${so(c / 1024)} KB`))))),
      (biet || g.repo) && gap(moRoi, "biet", "Điều cần biết", k.kich_ban.length ? "Có kịch bản chạy trên máy" : "", biet, g.repo && h("p", { class: "nho" }, "Lấy từ ", h("a", { href: "https://github.com/" + g.repo, target: "_blank", rel: "noopener" }, g.repo), `, bản ${g.commit.slice(0, 7)}` + (g.giay_phep ? `, giấy phép ${g.giay_phep}.` : ", không ghi giấy phép."))),
      k.cac_ban.length > 1 && gap(moRoi, "ban", "Bản trước", String(k.cac_ban.length - 1), h("ul", { class: "kn-rac" }, k.cac_ban.filter((b) => b.so !== k.ban).map((b) => h("li", {}, h("span", {}, `Bản ${b.so}`, h("span", { class: "nho" }, ` ${ngayGio(b.luc)}${b.vi ? ". " + b.vi : ""}`)),
        nut("Xem", async () => { try { xemBan(await lay(`${duong}/ban/${b.so}`), `Bản ${b.so}`, async () => { await goi("POST", `${duong}/ban/${b.so}`); await nap(true); }); } catch (e) { baoLoi(e); } }, { kieu: "nut-chu" }))))));
  }
  function ve() {
    if (dangSua === "bai") { el.replaceChildren(h("h1", {}, "Sửa kỹ năng"), h("section", { class: "the-kinh" }, formBai(k, sua, () => { dangSua = ""; ve(); }))); return; }
    const bai = phanBai();
    if (khiMau !== k.khi_nao && k.trang_thai !== "cho") { khiMau = k.khi_nao; cauMau = goi("POST", duong + "/cau-mau").then((r) => r.cau, () => ""); }
    el.replaceChildren(dauMot(k, { cau: cauMau, phu: [k.nhom && hoaDau(k.nhom), TU[k.nguon.loai], dungRa(k.dung)], doiBat: (v) => goi("PATCH", duong, { bat: v }), sua: () => { dangSua = "bai"; ve(); el.querySelector("form input")?.focus(); },
      viec: [["tai_ve", "Xuất thành tệp zip", `/api${duong}/xuat?bo_nao=${encodeURIComponent(phien.boNao)}`], ["xoa", "Xoá", xoaRoi(duong), true]] }), bai, phanPhu());
    bai.do();
  }
  let hen;
  async function nap(het) {
    clearTimeout(hen);
    const cu = k;
    try { k = await lay(duong); } catch (e) { el.replaceChildren(khoiLoi(e)); return; }
    if (!dangSua) het || !cu || cu.ban !== k.ban || cu.trang_thai !== k.trang_thai ? ve() : veKiem(); // đang thử thì mỗi hai giây hỏi lại một lần, chỉ vẽ lại phần đó để người đang đọc bài không bị giật
    if (k.dang?.dang) hen = setTimeout(() => goc.isConnected && nap(), 2000);
  }
  await nap();
}

const ve = (goc, con) => { const ma = con && decodeURIComponent(con); return !ma ? (laMoi() ? trangCachLam(goc) : veDanhSach(goc)) : ma.startsWith("cach-lam:") ? veCachLam(goc, ma.slice(9)) : veMot(goc, ma); };
export const trang = [{ ma: "ky-nang", ten: "Kỹ năng", tenThe: "Mọi kỹ năng", bt: "ky_nang", nhom: "nang", thu: 1, ta: "Cách làm riêng cho một loại việc, như viết bảng hiệu. Gặp đúng việc là Zero mở ra làm theo.",
  cach: ["Bấm Thêm kỹ năng, chọn Nhờ Zero viết rồi kể việc cần làm, kèm một bản mẫu anh chị ưng ý.", "Zero viết xong thì dùng được từ câu sau.", "Muốn biết có đáng giữ không thì mở kỹ năng, vào Kiểm xem có ích không."], ve }];

// ---------- dưới câu trả lời ----------
export function duoiTin(tin, khung) {
  if (tin.trang_thai === "dang") return null;
  const cac = tin.mang?.ky_nang || [], ra = [...cac.map((k) => h("div", { class: "da-nho" }, bieu("ky_nang", 16), h("span", { class: "ba-dong" }, h("strong", {}, k.cho ? "Đang tự thử kỹ năng: " : k.ban > 1 ? "Đã sửa kỹ năng: " : "Đã lưu kỹ năng: "), k.ten),
    !k.cho && nut("Thử", bam(async () => { await goi("POST", `/ky-nang/${k.ma}/thu`); location.hash = noi(k.ma); }), { kieu: "nut-chu" }), h("a", { class: "nut-chu", href: noi(k.ma) }, "Xem"))), dangSoan.get(tin.ma), hoiBat(tin, khung)].filter(Boolean);
  return ra.length ? h("div", {}, ra) : null;
}

// Kỹ năng đang tắt mà trúng việc: hỏi một câu. Bật thì trả lời lại đúng câu này bằng kỹ năng đó, câu cũ thành bản trước
function hoiBat(tin, khung) {
  const k = tin.mang?.ky_nang_tat;
  if (!k || k.tra || tin.ban?.length > 1) return null;
  const tra = (bat) => bam(async () => { await goi("POST", `/tin/${tin.ma}/ky-nang-tat`, { bat }); k.tra = bat ? "bat" : "khong"; const cau = o.closest(".tin"); o.remove(); if (!bat) return void cau?.querySelector('[aria-label="Việc khác với câu này"]')?.focus(); if (khung.laiDuoc?.(tin)) await khung.traLoiLai(tin, "bat-ky-nang"); else bao(`Đã bật ${k.ten}.`); });
  const o = h("div", { class: "da-nho hoi-luu" }, bieu("ky_nang", 16), h("div", {}, h("p", {}, "Có kỹ năng ", h("strong", {}, k.ten), " đang tắt. Bật và dùng luôn?"), h("div", { class: "hang" }, nut("Bật và dùng", tra(true), { kieu: "nut-xac-nhan" }), nut("Không", tra(false)))));
  return o;
}

// "Lưu cách làm này thành kỹ năng" ở ba chấm: Zero đọc lại cuộc, soạn sẵn ngay dưới câu trả lời, người bấm Lưu mới lưu. Bản soạn giữ ở đây, tin có vẽ lại vẫn còn
const dangSoan = new Map(), RIENG = /^mcp__zero__(?!doc_tep$|ghi_bang$|ghi_van_ban$)/;
const coViec = (tin) => tin.trang_thai === "xong" && tin.buoc?.some((b) => b.trang_thai === "xong" && !RIENG.test(b.ten)) && !tin.buoc.some((b) => /__(mo|luu)_(ky_nang|cach_lam)$/.test(b.ten) && b.trang_thai === "xong"); // đã làm theo một kỹ năng, hay vừa lưu rồi, thì thôi
export const nutTin = (tin, khung) => coViec(tin) && khung.gui ? laMoi() ? nut("Lưu cách làm này", () => khung.gui("Ghi lại cách làm vừa rồi để lần sau gặp việc như vậy thì làm y như thế."), { bt: "ky_nang", kieu: "nut-chu" }) : nut("Lưu cách làm này thành kỹ năng", () => soanTuTin(tin), { bt: "ky_nang", kieu: "nut-chu" }) : null;
function soanTuTin(tin) {
  const co = dangSoan.get(tin.ma), o = co || h("div", { class: "da-nho hoi-luu", role: "status" }), hien = () => { if (!o.isConnected) document.querySelector(`.tin.zero[data-ma="${tin.ma}"] > .tin-duoi`)?.append(o); o.scrollIntoView({ block: "nearest" }); };
  if (co) return hien();
  const dong = () => { dangSoan.delete(tin.ma); o.remove(); }, ve = (...con) => o.replaceChildren(bieu("ky_nang", 16), h("div", {}, con));
  async function soan() {
    ve(h("p", {}, h("span", { class: "xoay" }), "Zero đang đọc lại cuộc này để viết kỹ năng"));
    try { mau(await goi("POST", "/ky-nang-tu-tin/" + tin.ma)); } catch (e) { ve(khoiLoi(e, soan), h("div", { class: "hang" }, nut("Thôi", dong))); }
  }
  const luu = async (k) => { const { ma } = await goi("POST", "/ky-nang", k); dangSoan.set(tin.ma, o); o.replaceChildren(bieu("xong", 16), h("span", { class: "ba-dong" }, h("strong", {}, "Đã lưu kỹ năng: "), k.ten), h("a", { class: "nut-chu", href: noi(ma) }, "Xem")); o.classList.remove("hoi-luu"); };
  function mau(k) {
    const bai = h("div", { class: "van-ban kn-ban" });
    veVao(bai, k.chu);
    ve(h("p", {}, "Lưu thành kỹ năng ", h("strong", {}, k.ten), "?"), h("p", { class: "nho" }, k.khi_nao), mo("Xem các bước", bai),
      h("div", { class: "hang" }, nut("Lưu", bam(() => luu(k)), { kieu: "nut-xac-nhan" }), nut("Sửa trước", () => { const d = hop("Sửa rồi lưu", formBai(k, async (moi) => { await luu(moi); d.close(); }, () => d.close())); }), nut("Không", dong)));
  }
  dangSoan.set(tin.ma, o); hien(); soan();
}
