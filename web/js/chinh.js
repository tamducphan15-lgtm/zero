// Khởi động: hỏi máy chủ mình là ai, dựng khung, đổi trang theo địa chỉ.
import { h, bieu, nutHinh, nutI, khoiLoi, bao, datTieuDe, conTroVao } from "./dom.js";
import { matTrung } from "./linh-vat/mat.js";
import { lay, phien } from "./goi.js";
import { moCua } from "./cua.js";
import { taoDsHoiThoai } from "./ds-hoi-thoai.js";
import { taoKhungChat } from "./khung-chat.js";
import { trangUngDung } from "./ung-dung.js";
import { trangViec } from "./viec.js";
import { taoChuong } from "./chuong.js";
import { trangQuyDinh } from "./quy-dinh.js";
import { trangCaiDat, trangNguoi, trangKhoi, dangXuat } from "./cai-dat.js";
import { gop, napMang } from "./mang.js";
import { timNhanh } from "./tim-nhanh.js";
import { goiDung } from "./xung-ho.js";
import { xepCho, trangTatCa, laGhim, moTuTim, TA_CAI_DAT, HANG } from "./cho-dung.js";
import { lopMo, lopDong, lopYen } from "./nac.js";
import { taoChoDoi, troLyDang } from "./doi-tro-ly.js";
import { taoTroLy } from "./tao-tro-ly.js";

const CO_SAN = [
  { ma: "viec", ten: "Việc", tenThe: "Mọi việc", ta: "Việc Zero làm thay anh chị: làm ngay, tới giờ, lặp lại, hay khi có chuyện xảy ra.", cach: ["Bấm Giao việc, gõ việc cần làm. Zero làm nền, xong báo ở chuông. Câu có giờ như \"7 giờ tối mỗi ngày\" thì Zero mời đặt lịch.", "Muốn có giờ thì bấm Đặt theo giờ: một lần, mỗi ngày, mỗi tuần.", "Nhắc một câu cũng được, như \"15 phút nữa nhắc tôi gọi lại cho kho\"."], bt: "viec", nhom: "lam", thu: 1, taCaCon: true, ve: trangViec },
  { ma: "cac-cuoc", ten: "Trò chuyện", ta: "Mọi cuộc trò chuyện với Zero. Tìm được cả trong lời nhắn. Cuộc đã cất và đã xoá cũng nằm ở đây.", tu: "danh sách đã cất thùng rác lịch sử", bt: "chat", trong: "tro-chuyen", an: true, timRa: true, ve: (goc) => veCacCuoc(goc) },
  { ma: "ung-dung", ten: "Ứng dụng", tenThe: "Mọi ứng dụng", ta: "Nối lịch, email, phần mềm bán hàng, bảng tính. Nối xong, hỏi câu sau là Zero dùng được.", tu: "kết nối tài khoản ngoài liên kết", taCaCon: true, bt: "ung_dung", nhom: "nang", thu: 2, ve: trangUngDung },
  { ma: "bai-hoc", ten: "Quy định", tu: "bài học luật dặn từ nay không bao giờ", ta: "Điều anh chị đã dặn, và điều Zero rút ra khi bị sửa. Cách làm cho việc lặp lại thì ở Kỹ năng.", cach: ["Khi Zero trả lời chưa đúng, bấm Chưa đúng ngay dưới câu đó.", "Viết thế nào mới đúng, ví dụ: Giá phải viết 1.250.000 đ.", "Zero trả lời lại và nhớ cho lần sau. Nói thẳng trong chat cũng được."], bt: "bai_hoc", trong: "tri-nho", thu: 10, ve: async (goc) => trangQuyDinh(goc, await lay("/quy-dinh")) },
  { ma: "model", ten: "Model, chi phí", tenThe: "Chọn model", tu: "tiền tốn claude chatgpt trí tuệ", ta: "Bộ máy Zero dùng để nghĩ. Đổi lúc nào cũng được, quy định và tệp giữ nguyên.", bt: "model", nhom: "may", thu: 1, taCaCon: true, chiChu: true, ve: trangKhoi("model") },
  { ma: "cai-dat", ten: "Cài đặt", tenThe: "Chung", ta: "Màu sắc, cỡ chữ, linh vật và cách Zero báo tin.", bt: "cai_dat", nhom: "may", thu: 3, taCaCon: true, ve: trangCaiDat },
  { ma: "giong-noi", ten: "Giọng nói", ta: "Giọng Zero dùng để đọc và để nghe anh chị nói.", bt: "mic", trong: "cai-dat", thu: 10, tu: "đổi giọng đọc nghe nói", taCaCon: true, ve: trangKhoi("giong-noi") },
  { ma: "cap-nhat", ten: "Cập nhật", ta: "Xem Zero có bản mới không, kiểm trước rồi mới chuyển. Dữ liệu giữ nguyên.", tu: "phiên bản mới nâng cấp", bt: "thu_lai", trong: "cai-dat", thu: 40, taCaCon: true, chiChu: true, ve: trangKhoi("cap-nhat") },
  { ma: "nguoi", ten: "Tài khoản", tenThe: "Người dùng", ta: "Ai được vào Zero này, mật khẩu của anh chị, và những máy đang đăng nhập.", tu: "người dùng đăng nhập thành viên mật khẩu", bt: "tai_khoan", nhom: "may", thu: 4, taCaCon: true, ve: trangNguoi }];
let veGhim = () => {}; // khung đặt vào: vẽ lại các trang người dùng để ở thanh bên
let veCacCuoc = () => {}; // khung đặt vào: vẽ trang Mọi cuộc
const LA_CD = "cai-dat-chung"; // trang Cài đặt: bốn phần, liệt kê mọi trang không đứng ở thanh bên, xem cho-dung.js
let TRANG = [], MUC = []; // TRANG: mọi trang mở được. MUC: các mục trên thanh bên, trang có `trong` thì nằm ở thẻ đầu trang mẹ
const khai = (ma) => [...CO_SAN, ...gop.trang].find((t) => t.ma === ma), nhomCua = (t) => t.nhom || khai(t.trong)?.nhom || "cd"; // người ít quyền không có trang mẹ thì thẻ con lên thanh bên, đúng nhóm của mẹ
const xepTrang = () => { // các nhóm theo thứ tự cố định, trong nhóm theo số thứ tự của từng trang
  const ds = xepCho([...CO_SAN, ...gop.trang]).filter((t) => !t.chiChu || phien.toi.nguoi.la_chu).sort((a, b) => (a.thu ?? 50) - (b.thu ?? 50)), la = (t) => !ds.some((m) => m.ma === t.trong);
  MUC = [{ ma: "tro-chuyen", ten: "Trò chuyện", bt: "chat", dia: "#/cac-cuoc" }, ...["lam", "cd"].flatMap((n) => ds.filter((t) => !t.an && la(t) && nhomCua(t) === n)), { ma: LA_CD, ten: "Cài đặt", bt: "cai_dat", nhom: "goc", ta: TA_CAI_DAT(), ve: trangTatCa(() => MUC.filter((t) => t.phan), () => veGhim()) }];
  TRANG = [...MUC.flatMap((m) => [m, ...ds.filter((t) => !t.an && t.trong === m.ma)]), ...ds.filter((t) => t.an)];
};
// Địa chỉ của trang đã bỏ, còn nằm trong lời nhắn, chuông và dấu trang cũ: dẫn sang trang thay nó
const SANG = { "bo-nao": "tro-ly", "do-thi": "tep", "du-an": "tep", team: "viec", "quy-trinh": "viec", "chuyen-gia": "ky-nang", "van-phong": "ky-nang", "kho-zero": "ky-nang", "tri-nho": "bai-hoc", wiki: (con) => "tep" + (!con ? "" : /\.\w+$/.test(con) ? "/" + con : "?tim=" + con) };
// Địa chỉ không mở được thì nói vì sao, không lẳng lặng đưa về màn chào
const khongVao = (ma) => {
  const co = khai(ma);
  return { ma, ten: co?.ten || "Không có trang này", ve: (goc) => goc.append(h("div", { class: "trong" }, h("h2", {}, co ? `Trang ${co.ten} chỉ Chủ mở được` : "Không có trang này"),
    h("p", {}, co ? goiDung("Tài khoản của anh chị vẫn dùng đủ phần Trò chuyện, tệp và việc của mình. Cần xem trang này thì nhờ Chủ.") : "Địa chỉ có thể đã đổi hoặc gõ thiếu."), h("a", { class: "nut", href: "#/tro-chuyen" }, "Về màn chào"))) };
};
const cuaVao = (t) => (TRANG.some((x) => x.ma === t.moDau) ? t.moDau : t.ma); // `moDau`: trang mẹ khai thẻ con mở ra trước, thẻ đó cũng đứng đầu hàng thẻ
const meCua = (t) => MUC.find((m) => m.ma === t.trong) || t;
const goc = document.getElementById("goc");
const hienCua = (lanDau) => { document.querySelectorAll("dialog").forEach((d) => d.close()); goc.replaceChildren(moCua(lanDau, vao)); };

// Đợi phông chữ về rồi mới dựng trang: dựng bằng phông của máy trước thì lúc đổi phông mọi hàng xê dịch. Chậm quá thì thôi đợi
const chuVe = Promise.all(["400 16px 'Be Vietnam Pro'", "500 16px 'Be Vietnam Pro'", "600 16px 'Be Vietnam Pro'", "500 28px 'Source Serif 4'"].map((d) => document.fonts.load(d, "aạưđ"))).catch(() => {});

const choCu = new Map(); // trợ lý → địa chỉ đang xem lúc rời đi, để quay lại đúng chỗ, còn nguyên chữ gõ dở
async function vao(toi) {
  phien.toi = toi; choCu.clear();
  await Promise.all([napMang(), Promise.race([chuVe, new Promise((r) => setTimeout(r, 800))])]);
  const cu = localStorage.getItem("zero.bo_nao");
  phien.boNao = String((toi.bo_nao.find((b) => String(b.ma) === cu) || toi.bo_nao[0])?.ma ?? "");
  xepTrang();
  phien.hetPhien = () => { boNghe.abort(); phien.toi = null; hienCua(false); };
  dungKhung();
}

let boNghe = new AbortController();
function dungKhung() {
  boNghe.abort(); boNghe = new AbortController(); // đăng nhập lại thì khung cũ thôi nghe địa chỉ
  const tieuDe = h("div", { class: "tieu-de" }), trang = h("main", { class: "trang", id: "trang" });
  const di = (ma) => { const d = "#/tro-chuyen" + (ma ? "/" + encodeURIComponent(ma) : ""); if (location.hash === d) doiTrang(); else location.hash = d; dongNgan(); };
  const h1Cuoc = h("h1", { class: "an-mat" }); // tên cuộc đang mở, cho trình đọc màn hình; màn chào thì lời chào là h1
  const ds = taoDsHoiThoai(di, (ten, ma) => { h1Cuoc.textContent = ten; datTieuDe({ muc: ten }); if (tieuDe.firstChild !== chat.tenNho) tieuDe.replaceChildren(chat.tenNho); chat.tenCuoc(ten, ma); });
  const chat = taoKhungChat(ds, (ma) => { history.replaceState(history.state, "", "#/tro-chuyen/" + encodeURIComponent(ma)); ds.chon(ma); });
  veCacCuoc = (goc) => taoDsHoiThoai(di, () => {}, { goc, doiXong: ds.lamMoi }).lamMoi();

  const muc = MUC.map((t) => h("a", { class: "muc", href: t.dia || "#/" + cuaVao(t), title: t.ten, "data-trang": t.ma }, bieu(t.bt, 18), h("span", {}, t.ten)));
  const cua = (nhom) => muc.filter((_, i) => i && nhomCua(MUC[i]) === nhom);
  // Thanh bên chỉ có việc hằng ngày. Trang trong Cài đặt nằm sẵn ở `kho` để mang được dấu có thứ mới, người dùng để ra ngoài thì chuyển lên `ghim`
  const ghim = h("div", { class: "cac-muc" }), khoCd = h("div", { hidden: true });
  veGhim = () => { const [ngoai, trong] = [true, false].map((co) => cua("cd").filter((m) => laGhim(m.dataset.trang) === co)); ghim.replaceChildren(...ngoai); khoCd.replaceChildren(...trong); };
  veGhim();
  // Hàng trang theo loại trợ lý (HANG). Khách ở trợ lý trong nhà chỉ có chỗ khi đã nối một kênh, Việc ở trợ lý khách chỉ khi có việc cần bấm, hay đang mở trang đó
  const troLy = troLyDang(), laKhach = troLy.loai === "khach", mucMa = (ma) => muc[MUC.findIndex((m) => m.ma === ma)];
  const mucDon = laKhach && h("a", { class: "muc", href: "#/khach/don", title: "Đơn", "data-trang": "don" }, bieu("viec", 18), h("span", {}, "Đơn"));
  const hang = HANG[troLy.loai].map((ma) => (ma === "don" ? mucDon : mucMa(ma))).filter(Boolean), mucPhu = mucMa(laKhach ? "viec" : "khach");
  const cacMuc = h("nav", { class: "cac-muc", "aria-label": "Các trang" }, hang, cua("lam").filter((m) => !hang.includes(m)), ghim, khoCd);
  if (mucPhu) mucPhu.hidden = laKhach || !troLy.co_khach;
  // Người ta bấm thu thì nhớ. Trang ba cột trên màn vừa thì khung tự thu cho đủ chỗ, rời trang đó lại như cũ, cả hai lần đều trượt như lúc bấm nút
  const thu = () => { const t = document.body.classList.toggle("thu-ben"); localStorage.setItem("zero.thu_ben", t ? "1" : ""); };
  const datThu = (ma) => {
    const c = document.body.classList, moMan = maTruoc === undefined; if (moMan) c.add("thu-ngay"); // vừa mở Zero thì đứng sẵn đúng chỗ, sang trang thì trượt
    c.toggle("thu-ben", !!localStorage.getItem("zero.thu_ben") || ma === "khach" && innerWidth < 1440); if (moMan) { ngan.offsetWidth; c.remove("thu-ngay"); }
  };

  // Việc cần người bấm: con số cam ở mục Việc, bấm là tới đúng danh sách đó. noi: câu đủ cho lời rê và trình đọc màn hình
  const mucViec = mucMa("viec"), demViec = (can, noi, noiKhac) => {
    choDoi.datSo({ ...noiKhac, [phien.boNao]: can }); coMoi();
    const ten = ["Việc", noi].filter(Boolean).join(": ");
    if (mucViec.title === ten) return;
    mucViec.href = can ? "#/viec/can" : "#/viec"; mucViec.title = ten; mucViec.setAttribute("aria-label", ten);
    can ? mucViec.setAttribute("data-moi", can) : mucViec.removeAttribute("data-moi");
    if (laKhach) mucViec.hidden = !can && !mucViec.hasAttribute("aria-current");
  };

  const mucCd = mucMa(LA_CD), choDoi = taoChoDoi();
  // Thẻ người dùng ở đáy: bấm mở thực đơn các trang của máy, tông, đăng xuất
  const { nguoi } = phien.toi;
  const TONG = [["sang", "Sáng"], ["toi", "Tối"], ["may", "Tự động"]], tongDang = () => localStorage.getItem("zero.tong") || "may";
  const chonTong = h("div", { class: "chon-tong mn-tong", role: "radiogroup", "aria-label": "Tông màu" }, TONG.map(([ma, ten]) => h("label", {}, h("input", { type: "radio", name: "tong-nhanh", value: ma, onchange: () => window.datTong(ma) }), h("span", {}, ten))));
  const menu = h("div", { class: "menu-nguoi", id: "menu-nguoi", popover: "auto", role: "dialog", "aria-label": "Máy và tài khoản", onclick: (e) => { if (e.target.closest("a, .mn-ra")) menu.hidePopover(); } },
    h("nav", { class: "mn-trang", "aria-label": "Hệ thống" }, h("a", { class: "muc", href: "#/cai-dat/linh-vat" }, matTrung(null, { co: 18, tam: "ranh", caAnh: true }), h("span", {}, "Đổi linh vật")), mucCd), chonTong, h("button", { type: "button", class: "muc mn-ra", onclick: dangXuat }, bieu("ra", 18), h("span", {}, "Đăng xuất")));
  const nutNguoi = h("button", { type: "button", class: "nut-nguoi", title: nguoi.ten + ": cài đặt, đăng xuất", "aria-label": "Tài khoản " + nguoi.ten, popovertarget: "menu-nguoi", "aria-haspopup": "dialog", "aria-expanded": "false" },
    matTrung(null, { co: 30, tam: "ranh", caAnh: true }), h("span", { class: "ng-chu" }, h("strong", {}, nguoi.ten), h("small", {}, "Tài khoản và cài đặt")), bieu("mui_len", 16));
  menu.addEventListener("toggle", (e) => { const mo = e.newState === "open", dau = mo && menu.querySelector("button, a"); nutNguoi.setAttribute("aria-expanded", String(mo)); if (dau) conTroVao(dau); });
  menu.addEventListener("beforetoggle", (e) => { if (e.newState !== "open") return; const b = nutNguoi.getBoundingClientRect(); menu.style.left = Math.max(8, b.left) + "px"; menu.style.bottom = innerHeight - b.top + 6 + "px"; });

  const dauBen = h("div", { class: "ben-dau" }, h("a", { class: "hieu", href: laKhach ? "#/khach" : "#/tro-chuyen" }, "Zero"), nutHinh("thu_cot", "Thu gọn hoặc mở thanh bên", thu, { class: "nut-thu", title: "Thu gọn hoặc mở thanh bên (Ctrl B)", "aria-keyshortcuts": "Control+B" }));
  const tenMoi = laKhach ? "Dặn trợ lý này" : "Cuộc mới", mucMoi = h("a", { class: "muc muc-moi", href: "#/tro-chuyen", title: `${tenMoi} (Alt N)`, "aria-keyshortcuts": "Alt+N", onclick: (e) => { if (e.ctrlKey || e.metaKey || e.shiftKey) return; e.preventDefault(); di(null); } }, h("i", {}, bieu("them", 15)), h("span", {}, tenMoi));
  const chan = h("div", { class: "chan-ben" });
  const ngan = h("div", { class: "ngan", id: "ngan", onclick: (e) => { if (e.target.closest("a")?.hash === location.hash) dongNgan(); } }, h("div", { class: "ben" }, dauBen, choDoi.el, mucMoi,
    h("button", { type: "button", class: "muc muc-tim", title: "Tìm trang, cuộc trò chuyện, tệp, lệnh (Ctrl K)", onclick: () => { dongNgan(); moTim(); } }, bieu("tim", 18), h("span", {}, "Tìm"), h("kbd", {}, "Ctrl K")), h("div", { class: "ben-cuon" }, cacMuc, ds.el), chan));
  const nutNgan = nutHinh("thuc_don", "Mở danh sách", () => dongNgan(false), { "aria-expanded": "false", "aria-controls": "ngan" });
  const nho = matchMedia("(max-width: 860px)");
  // Mục nào trên thanh bên có thứ mới, hay chuông có tin chưa đọc, thì nút mở ngăn kéo mang chấm: ở điện thoại thanh bên nằm khuất
  let chuaDoc = 0;
  const coMoi = () => {
    const co = cua("cd").filter((m) => m.dataset.moi != null && !laGhim(m.dataset.trang)), so = co.length ? String(co.reduce((t, m) => t + (+m.dataset.moi || 0), 0) || "") : null;
    if (so === null) mucCd.removeAttribute("data-moi"); else if (mucCd.dataset.moi !== so) mucCd.dataset.moi = so;
    const ds = [...muc.filter((m) => m.dataset.moi != null).map((m) => m.title), choDoi.khac() && `${choDoi.khac()} việc ở trợ lý khác`, chuaDoc && `${chuaDoc} thông báo`].filter(Boolean), nhan = ["Mở danh sách", ...ds].join(", "); nutNgan.classList.toggle("co-moi", ds.length > 0); if (nutNgan.title !== nhan) { nutNgan.title = nhan; nutNgan.setAttribute("aria-label", nhan); }
    nutNguoi.classList.toggle("co-moi", mucCd.dataset.moi != null);
  };
  for (const o of [cacMuc, menu]) new MutationObserver(coMoi).observe(o, { subtree: true, attributes: true, attributeFilter: ["data-moi", "title"] });
  addEventListener("chuong-so", (e) => { if (e.detail !== chuaDoc) { chuaDoc = e.detail; coMoi(); } }, { signal: boNghe.signal });
  // Bấm một trang trong ngăn kéo thì để lúc đổi trang mới đóng
  function dongNgan(dong = true) {
    if (!nho.matches && !dong) return;
    const trongNgan = dong && document.body.classList.contains("mo-ngan") && ngan.contains(document.activeElement);
    document.body.classList.toggle("mo-ngan", !dong); document.querySelector(".than")?.toggleAttribute("inert", !dong); // ngăn mở thì phím không rơi xuống trang nằm dưới màn che
    if (dong) lopDong(); else lopMo(ngan, () => ngan.isConnected && document.body.classList.contains("mo-ngan"), () => dongNgan());
    nutNgan.setAttribute("aria-expanded", String(!dong));
    ngan.inert = nho.matches && dong;
    if (trongNgan) conTroVao(nutNgan);
    if (!dong) conTroVao([...ngan.querySelectorAll("[aria-current]")].find((e) => e.checkVisibility()) || mucMoi);
  }
  nho.addEventListener("change", () => dongNgan(), { signal: boNghe.signal });
  document.addEventListener("keydown", (e) => { if (e.key === "Escape" && document.body.classList.contains("mo-ngan") && !ngan.querySelector(":popover-open")) dongNgan(); }, { signal: boNghe.signal });

  // Ngăn kéo đi theo ngón tay: vuốt trái đủ nhanh hay quá bốn phần mười bề rộng thì đóng
  let keo = null;
  ngan.addEventListener("touchstart", (e) => { keo = nho.matches && e.touches.length === 1 ? { x: e.touches[0].clientX, y: e.touches[0].clientY, dx: 0, luc: performance.now(), theo: false } : null; }, { passive: true });
  ngan.addEventListener("touchmove", (e) => {
    if (!keo) return;
    const dx = e.touches[0].clientX - keo.x, dy = e.touches[0].clientY - keo.y;
    if (!keo.theo) { if (Math.abs(dy) > 10 || dx > 10) return void (keo = null); if (dx > -10) return; keo.theo = true; ngan.style.transition = "none"; }
    keo.dx = Math.min(0, dx + 10); ngan.style.transform = `translateX(${keo.dx}px)`;
  }, { passive: true });
  const buong = () => {
    const k = keo; keo = null; if (!k?.theo) return;
    const dong = -k.dx > ngan.offsetWidth * 0.4 || -k.dx / (performance.now() - k.luc) > 0.11 && -k.dx > 20;
    ngan.offsetWidth; ngan.style.transition = ngan.style.transform = ""; if (dong) dongNgan();
  };
  ngan.addEventListener("touchend", buong); ngan.addEventListener("touchcancel", buong);

  const tuTim = (t) => { const me = meCua(t); if (nhomCua(me) === "cd") { moTuTim(me.ma); veGhim(); } }; // hay tìm tới trang nào thì trang đó tự lên thanh bên
  const moTim = () => timNhanh(TRANG.filter((t) => !t.an || t.timRa).map((t) => ({ ...t, ten: t.tenTim || t.ten, ma: cuaVao(t), mo: () => tuTim(t) })), chat.soan, { ganDay: ds.ganDay, cuocMoi: () => di(null), doiTong, dangXuat, doiNao: (b) => phien.doiNao(b), taoTroLy });
  // Phím tắt của khung, bảng kê ở mang/lenh.js. Cuộc mới là Alt N: Ctrl N và Ctrl Shift O là phím của trình duyệt, còn Ctrl Shift là phím đổi kiểu gõ của bộ gõ tiếng Việt
  const PHIM = { "ctrl KeyK": moTim, "ctrl KeyB": () => (nho.matches ? dongNgan(document.body.classList.contains("mo-ngan")) : thu()), "ctrl Slash": () => gop.lenh.find((l) => l.ma === "giup")?.chay(), "alt KeyN": () => di(null) };
  document.addEventListener("keydown", (e) => {
    const ctrl = e.ctrlKey || e.metaKey, phim = `${ctrl ? "ctrl" : "alt"} ${e.code}`, lam = ctrl !== e.altKey && !e.shiftKey && PHIM[phim];
    if (!lam || lam !== moTim && (e.repeat || e.defaultPrevented || document.querySelector("dialog[open]") || e.target.closest?.(".xterm"))) return; // ô soạn ghi chú có Ctrl B riêng để in đậm, dòng lệnh thì phím nào cũng là của nó
    e.preventDefault(); lam();
  }, { signal: boNghe.signal });

  // Đổi trợ lý không tải lại trang. Chữ gõ dở và tệp đính kèm ở lại trợ lý cũ, quay về là thấy lại đúng chỗ
  phien.doiNao = async (moi) => {
    await Promise.all(gop.roiNao.map((f) => f())); // lưu nốt vào trợ lý cũ: từ dòng `phien.boNao = moi` mọi lời gọi là của trợ lý mới
    dongNgan(); await lopYen(); // ngăn kéo hay bảng chọn vừa mở để đổi: nấc của nó rút hết rồi mới thay địa chỉ của trang
    chat.thoat();
    choCu.set(phien.boNao, location.hash);
    phien.boNao = moi;
    localStorage.setItem("zero.bo_nao", moi);
    xepTrang();
    const nay = location.hash.slice(2).split(/[/?]/)[0], b = troLyDang(), coKhach = b.loai === "khach" || b.co_khach;
    history.replaceState(history.state, "", nay === "khach" && coKhach ? "#/khach" : choCu.get(moi) || (b.loai === "khach" ? "#/khach" : nay !== "khach" && TRANG.some((t) => t.ma === nay) ? "#/" + nay : "#/tro-chuyen"));
    dungKhung();
  };
  // Danh sách trợ lý vừa đổi (tạo, đổi tên, thêm bớt người). Cái đang mở vừa mất thì sang cái đầu
  phien.napTroLy = async () => { phien.toi.bo_nao = (await lay("/toi")).bo_nao; troLyDang() ? choDoi.ve() : await phien.doiNao(phien.toi.bo_nao[0].ma); };
  const doiTong = () => window.datTong(document.documentElement.dataset.theme === "light" ? "toi" : "sang");
  const veTong = () => { for (const o of [...document.querySelectorAll("[name=tong]"), ...chonTong.querySelectorAll("input")]) o.checked = o.value === tongDang(); };
  addEventListener("tong", veTong, { signal: boNghe.signal }); veTong();
  const chuong = taoChuong(chat, () => document.body.classList.contains("o-chat"), ds.lamMoi, demViec, boNghe.signal);
  chan.append(h("div", { class: "chan-hang" }, nutNguoi, chuong), menu);
  // Chỉ điện thoại có thanh trên: mở ngăn kéo, tên trang hay tên cuộc, cuộc mới. Máy tính thì tên trang đứng đầu cột nội dung
  const choI = h("span", { id: "cho-i" }), dau = h("header", { class: "dau" }, nutNgan, tieuDe, h("span", { class: "cho-lv" }), nutHinh("them", "Cuộc mới", () => di(null), { class: "nut-moi-nho" }));
  const datI = () => { if (nho.matches) tieuDe.after(choI); else trang.querySelector(".dau-trang h1")?.after(choI); };
  nho.addEventListener("change", datI, { signal: boNghe.signal });
  const docTrang = h("p", { class: "an-mat", role: "status" }); // đọc tên trang vừa mở cho người dùng trình đọc màn hình
  goc.replaceChildren(docTrang, h("a", { class: "bo-qua", href: "#trang", onclick: (e) => { e.preventDefault(); trang.querySelector("textarea,input,button,a")?.focus(); } }, "Tới nội dung chính"), ngan, h("div", { class: "man-che", onclick: () => dongNgan() }), h("div", { class: "than" }, dau, trang));

  // Làm bằng phím mà thứ vừa bấm biến mất (tích xong một việc, sang thẻ khác) thì con trỏ về thứ đứng thay chỗ nó, không rơi về đầu trang
  const BAM = "a[href], button, input, textarea, select, summary", bamDuoc = () => [...trang.querySelectorAll(BAM)].filter((e) => !e.disabled && e.checkVisibility());
  let bangPhim = false, choPhim = null, dangNhan = false; // dangNhan: phím còn đang đè. Đưa con trỏ sang nút khác ngay lúc này thì chính cú Enter đó bấm luôn nút mới
  document.addEventListener("pointerdown", () => { bangPhim = dangNhan = false; choPhim = null; }, { capture: true, signal: boNghe.signal });
  document.addEventListener("keydown", (e) => { bangPhim = dangNhan = true; if (["Enter", " "].includes(e.key) && trang.contains(e.target)) choPhim = { e: e.target, i: bamDuoc().indexOf(e.target), het: performance.now() + 4000 }; }, { capture: true, signal: boNghe.signal });
  const veCho = () => {
    if (!choPhim || dangNhan || document.activeElement !== document.body || document.querySelector("dialog[open]")) return;
    const { e, i, het } = choPhim; if (performance.now() > het) return void (choPhim = null);
    if (i < 0 || e.isConnected && !e.disabled && e.checkVisibility()) return;
    const ds = bamDuoc(); choPhim = null; ds[Math.min(i, ds.length - 1)]?.focus({ preventScroll: true });
  };
  document.addEventListener("keyup", () => { dangNhan = false; veCho(); }, { capture: true, signal: boNghe.signal });
  new MutationObserver(veCho).observe(trang, { childList: true, subtree: true, attributes: true, attributeFilter: ["hidden", "disabled", "open"] });

  let maTruoc, meTruoc;
  function doiTrang() {
    if (laKhach && !location.hash.slice(2)) history.replaceState(history.state, "", "#/khach"); // mở trợ lý trả lời khách là thấy khách
    const [, ma_, con, tin_] = location.hash.replace(/[?&]loc=[^&]*$/, "").split("/"), [tin, chuTim] = tin_?.split("?tim=") || [], ma = ma_?.split("?")[0] || "tro-chuyen"; // "#/" trơ cũng là Trò chuyện
    if (ma !== maTruoc) document.querySelectorAll("dialog[open]:not(.tim-nhanh)").forEach((d) => d.close()); // sang trang khác thì hộp thoại của trang cũ không được che trang mới. Trừ ô tìm nhanh: Ctrl K bấm ngay sau một cú đổi trang thì ô tìm mở trước khi tới dòng này, đóng nó là chữ đang gõ rơi vào ô soạn
    if (ma !== maTruoc) datThu(ma);
    if (SANG[ma]) return location.replace("#/" + (SANG[ma].call ? SANG[ma](con) : SANG[ma]));
    maTruoc = ma; dongNgan(); // tới bằng đường nào ngăn kéo cũng không che trang mới
    const t = TRANG.find((x) => x.ma === ma) || khongVao(ma), laChat = t === TRANG[0], me = meCua(t), the = TRANG.filter((x) => !x.an && meCua(x) === me).sort((a, b) => (b.ma === me.moDau) - (a.ma === me.moDau));
    muc.forEach((m, i) => (MUC[i] === me && !laChat ? m.setAttribute("aria-current", "page") : m.removeAttribute("aria-current")));
    if (mucPhu && me === MUC[muc.indexOf(mucPhu)]) mucPhu.hidden = false;
    if (mucDon) { const don = ma === "khach" && con === "don"; mucDon.toggleAttribute("aria-current", don); if (don) mucMa("khach").removeAttribute("aria-current"); }
    if (nhomCua(me) === "cd") mucCd.setAttribute("aria-current", "page");
    meTruoc = me;
    document.body.classList.toggle("o-chat", laChat);
    const ten = t.an ? t.ten : me.ten, chiTiet = !!con && !laChat && !t.taCaCon && !t.tuThe && !t.dsCon?.includes(con); // chiTiet: đang mở riêng một mục, đầu trang chỉ còn đường về danh sách
    choI.replaceChildren(...(t.ta && !chiTiet && !t.tuThe && !laChat ? [nutI(t.ta, t.cach)] : [])); // một chỗ cho mọi trang, không trang nào phải chừa chỗ
    tieuDe.replaceChildren(laChat && con ? chat.tenNho : ten); // điện thoại: tên cuộc bấm ra thực đơn của cuộc
    if (docTrang.textContent !== t.ten) docTrang.textContent = t.ten;
    datTieuDe({ trang: t.ten, muc: "" });
    const ht = laChat && con ? decodeURIComponent(con) : null;
    h1Cuoc.hidden = ht === null; ds.chon(laChat ? ht : null);
    if (!laChat) { trang.dataset.ma = t.dang?.ma || me.ma; trang.dataset.me = me.ma; } else { delete trang.dataset.ma; delete trang.dataset.me; }
    if (laChat) { if (chat.el.parentNode !== trang || ht === null || chat.ma !== ht || tin) {
      trang.replaceChildren(h1Cuoc, chat.el); chat.mo(ht, { tin, chu: chuTim && decodeURIComponent(chuTim) });
      if (tin) history.replaceState(history.state, "", "#/tro-chuyen/" + con); // bấm lại đúng dòng đó ở chuông vẫn mở được
    } } else {
      const cot = h("div", { class: "trang-cot" + (chiTiet ? " trang-con" : "") }), dau = h("header", { class: "dau-trang" + (chiTiet ? " ve" : "") }, chiTiet ? h("a", { class: "nut-chu", href: "#/" + t.ma }, bieu("mui_ten", 15), t.tenVe || t.ten) : [nhomCua(me) === "cd" && h("a", { class: "nut-chu cd-ve", href: "#/" + LA_CD }, bieu("mui_ten", 15), "Cài đặt"), h("h1", { tabindex: "-1" }, ten), h("div", { id: "dau-nut" })]);
      let theTrang = null, hang; const giuPhim = bangPhim && trang.contains(document.activeElement); choPhim = null;
      if (the.length > 1 && !me.tuThe && !chiTiet) {
        hang = h("nav", { "aria-label": "Các phần của " + me.ten }, the.map((x) => h("a", { href: "#/" + x.ma, "aria-current": x === t ? "page" : null }, x.tenThe || x.ten)));
        theTrang = h("div", { class: "the-trang" }, hang);
      }
      trang.replaceChildren(h("div", { class: "trang-cuon" }, [dau, theTrang, cot].filter(Boolean))); datI();
      if (hang) {
        const conThe = () => hang.classList.toggle("con", hang.scrollLeft + hang.clientWidth < hang.scrollWidth - 4);
        hang.querySelector("[aria-current]")?.scrollIntoView({ inline: "nearest", block: "nearest" }); hang.onscroll = conThe; new ResizeObserver(conThe).observe(hang); // còn thẻ khuất bên phải thì mờ dần ở mép
      }
      if (giuPhim) (hang?.querySelector("[aria-current]") || dau.querySelector("a, h1")).focus({ preventScroll: true });
      const ve = t.ve(cot, con);
      if (chiTiet) Promise.resolve(ve).then(() => { const ten = cot.querySelector("h1")?.textContent; if (ten && cot.isConnected) datTieuDe({ muc: `${ten} · ${t.ten}` }); }, () => {}); // thẻ trình duyệt mang tên thứ đang mở
    }
  }
  addEventListener("hashchange", doiTrang, { signal: boNghe.signal });
  // Bề rộng rãnh thanh cuộn của máy này, cho trang tràn hết màn (nen.css). Phóng to trang thì rãnh cũng đổi
  const doRanh = () => { const o = h("div", { style: "position:fixed;visibility:hidden;overflow:hidden;scrollbar-gutter:stable;width:60px" }, h("div")); document.body.append(o); document.documentElement.style.setProperty("--ranh", 60 - o.firstChild.offsetWidth + "px"); o.remove(); };
  doRanh(); addEventListener("resize", doRanh, { signal: boNghe.signal });
  dongNgan(); doiTrang(); ds.lamMoi();
}

async function mo() {
  try {
    const toi = await lay("/toi");
    toi.lan_dau ? hienCua(true) : await vao(toi);
  } catch (e) { e.ma === 401 ? hienCua(false) : goc.replaceChildren(h("main", { class: "cua" }, h("div", { class: "hop-cua" }, h("div", { class: "hieu" }, "Zero"), khoiLoi(e, mo)))); }
}
mo();
