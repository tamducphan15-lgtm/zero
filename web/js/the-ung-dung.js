// Thẻ của một ứng dụng và biểu mẫu nối mới. Trang Ứng dụng và khối dưới câu trả lời cùng dùng.
import { h, bieu, nut, congTac, oMatKhau, oNhap, khoiLoi, bieuMau, hoiXoa, bao, baoLoi, thuong, conTroVao } from "./dom.js";
import { goi, lay, laQuanLy } from "./goi.js";
import { ngayGio, hoaDau } from "./ngay-gio.js";
import { dongKiem } from "./kiem-ung-dung.js";
import { hinhUngDung } from "./hinh-ung-dung.js";
import { khoiQuyen, boHoi, huyNac, tenNac, noiNac, loiDaNoi } from "./quyen-ung-dung.js";
import { sangCuocMoi } from "./cuoc-moi.js";
import { anh, Anh } from "./xung-ho.js";

const TT = { tot: ["Đang chạy", "tot"], loi: ["Chưa nối được", "loi"], can_khoa: ["Cần khoá", "cho"], dang_nhap: ["Cần đăng nhập", "cho"] };
const xoay = (chu) => [h("span", { class: "xoay" }), chu];
const oKhoa = (ten, nhan, an = true, tuy = false, san = "") => oNhap(nhan, an ? oMatKhau({ name: ten, autocomplete: "off", spellcheck: "false" }) : h("input", { name: ten, required: !tuy, value: san, autocomplete: "off", spellcheck: "false", autocapitalize: "off" }));
const taThem = (c) => (c.mo_ta.startsWith(c.viec) ? c.mo_ta.slice(c.viec.length).replace(/^[\s.:;,]+/, "") : c.mo_ta); // tên việc là câu đầu của lời tả: dòng dưới chỉ còn phần sau
const chuTrong = (f) => Object.fromEntries([...f.elements].filter((o) => o.name && o.value.trim()).map((o) => [o.name, o.value.trim()]));

// Trình duyệt chỉ cho mở cửa sổ ngay lúc bấm, nên mở trống trước, có địa chỉ của hãng rồi mới chuyển tới.
function moCua() {
  const w = window.open("", "_blank");
  if (w) { w.opener = null; w.document.title = "Đang mở trang đăng nhập"; w.document.body.textContent = "Đang mở trang đăng nhập"; }
  return w;
}
async function sangTrangHang(w, ma, than = {}) {
  try {
    const { url } = await goi("POST", `/ket-noi/${ma}/dang-nhap`, than);
    if (!/^https?:/.test(url)) throw { loi: "Trang đăng nhập có địa chỉ lạ nên Zero không mở." };
    if (w && !w.closed) w.location.replace(url);
    return url;
  } catch (e) { w?.close(); throw e; }
}

const diaChiVe = (ve) => h("div", { class: "chep-ve" }, h("code", {}, ve), nut("Chép", async () => { await navigator.clipboard.writeText(ve); bao("Đã chép địa chỉ quay về."); }, { bt: "chep", kieu: "nut-chu" }));
const oMaRieng = (ve) => [h("div", { class: "o" }, h("span", { class: "nho" }, "Địa chỉ quay về, dán vào trang của hãng:"), diaChiVe(ve)), oKhoa("client_id", "Client ID", false),
  h("div", { class: "o" }, oNhap("Client secret (không có thì để trống)", oMatKhau({ name: "client_secret", required: false, autocomplete: "off", spellcheck: "false" })))];

// Đầu hộp nối: nối xong thì hỏi được gì, Zero xem gì, làm thay đổi gì
export const gioiThieu = (m) => h("div", { class: "ud-gioi" }, h("span", { class: "huy" + (m.goc === "Chính hãng" ? " tot" : "") }, m.goc),
  h("ul", { "aria-label": "Câu hỏi mẫu" }, m.hoi.map((c) => h("li", {}, `“${c}”`))),
  h("dl", {}, h("dt", {}, "Xem"), h("dd", {}, m.xem), h("dt", {}, "Làm thay đổi"), h("dd", {}, m.doi || "Không có. Zero chỉ xem."), m.khong && [h("dt", {}, "Không làm được"), h("dd", {}, m.khong)]));

const oSua = (doi) => h("label", { class: "o-chon ud-sua" }, h("input", { type: "checkbox", name: "cho_sua" }), h("span", {}, `Cho Zero làm thay đổi nữa: ${doi}. Để trống thì Zero chỉ xem.`));
const choSua = (f) => Boolean(f.elements.cho_sua?.checked);

// Nối thẳng tới hãng, không qua bên trung gian (Google). Đã tạo mã cho một dịch vụ Google khác thì dùng lại, khỏi nhập
function formThang(m, xong) {
  const t = m.thang;
  return bieuMau([h("p", {}, m.co_ma ? "Zero đã có mã Google từ lần trước nên chỉ cần đăng nhập. Dữ liệu đi thẳng giữa máy này và Google." : t.luu_y),
    !m.co_ma && [h("ol", { class: "cac-buoc-noi" }, t.lay.map((b) => h("li", {}, b))), h("a", { href: t.trang, target: "_blank", rel: "noopener", class: "nut" }, bieu("ra"), "Mở trang của hãng"), oMaRieng(m.ve)], oSua(t.doi)], "Đăng nhập Google", async (f) => {
    const w = moCua(), { client_id, client_secret } = chuTrong(f);
    let k;
    try { k = await goi("POST", "/ung-dung/kho/" + m.ma, { thang: true }); await sangTrangHang(w, k.ma, { client_id, client_secret, cho_sua: choSua(f) }); } catch (e) { w?.close(); throw e; }
    xong({ ...k, dang_doi: true });
  });
}

// Người thường không tự nối được: nhờ Quản lý bằng một cú bấm, họ thấy ở chuông
export function khoiNho(ten, dan = "Chỉ Chủ hay Quản lý nối được ứng dụng cho trợ lý này.") {
  const o = h("div", { class: "khoi" }, h("p", {}, dan), h("div", { class: "hang" }, nut("Nhờ quản lý nối", async (e) => {
    const b = e.currentTarget; b.disabled = true;
    try { await goi("POST", "/ung-dung/nho", { ten }); o.replaceChildren(h("p", { role: "status" }, `Đã nhờ. Quản lý nối ${ten} xong là ${anh()} dùng được.`)); } catch (x) { baoLoi(x); b.disabled = false; }
  }, { kieu: "nut-xac-nhan" })));
  return o;
}

// Nối một mục trong kho. xong(k) nhận ứng dụng vừa nối.
export function formNoi(m, xong) {
  if (!laQuanLy()) return khoiNho(m.ten);
  const buoc = () => [m.lay.length > 0 && h("ol", { class: "cac-buoc-noi" }, m.lay.map((b) => h("li", {}, b))), m.trang && h("a", { href: m.trang, target: "_blank", rel: "noopener", class: "nut" }, bieu("ra"), "Mở trang của hãng")];
  const noi = (than) => goi("POST", "/ung-dung/kho/" + m.ma, than);
  const oDan = () => bieuMau([!m.lay_vao && buoc(), m.khoa.map((k) => oKhoa(k.ten, k.nhan, k.an, k.tuy))], "Nối", async (f) => xong(await noi({ khoa: chuTrong(f) })));
  const dau = [m.cach !== "dang_nhap" || !m.luu_y ? null : h("p", {}, m.luu_y)];
  if (m.cach === "ma_rieng") return h("div", { class: "khoi" }, m.luu_y && h("p", {}, m.luu_y), bieuMau([buoc(), oMaRieng(m.ve)], "Đăng nhập", async (f) => {
    const w = moCua(), than = chuTrong(f);
    let k;
    try { k = await noi({}); await sangTrangHang(w, k.ma, than); } catch (e) { w?.close(); throw e; }
    xong({ ...k, dang_doi: true });
  }));
  if (m.cach !== "dang_nhap") return h("div", { class: "khoi" }, m.luu_y && h("p", {}, m.luu_y), oDan());
  const loi = h("div"), sua = m.xin_sua && oSua(m.doi), ban = m.ban.length > 1 && h("select", {}, m.ban.map((t, i) => h("option", { value: String(i) }, t)));
  return h("div", { class: "khoi" }, dau, m.lay_vao && h("ol", { class: "cac-buoc-noi" }, m.lay.map((b) => h("li", {}, b))), ban && oNhap("Đang dùng", ban), sua, !m.lay_vao && h("p", { class: "nho" }, `Trang đăng nhập của ${m.qua || m.ten} mở ra ở cửa sổ mới. Chọn đúng tài khoản rồi bấm cho phép.`), loi,
    h("div", { class: "hang" }, nut("Đăng nhập", async (e) => {
      const b = e.currentTarget, w = moCua();
      b.disabled = true; loi.replaceChildren();
      try {
        const k = await noi(ban ? { ban: Number(ban.value) } : {});
        if (k.trang_thai === "dang_nhap") { const url = await sangTrangHang(w, k.ma, sua ? { cho_sua: sua.querySelector("input").checked } : {}); xong({ ...k, dang_doi: true, url: w ? null : url }); } else { w?.close(); xong(k); }
      } catch (x) { w?.close(); loi.replaceChildren(khoiLoi(x)); }
      b.disabled = false;
    }, { bt: "ra", kieu: "nut-xac-nhan" })),
    m.thang && h("details", { class: "nho ud-thang" }, h("summary", {}, "Nối thẳng với Google, không qua trung gian"), formThang(m, xong)),
    m.khoa.length > 0 && !m.qua && h("details", { class: "nho" }, h("summary", {}, "Nối bằng khoá thay cho đăng nhập"), oDan()));
}

export const formTaiKhoan = (k, xong) => bieuMau([h("p", { class: "nho" }, `Tài khoản mới của ${k.ten} có đăng nhập và khoá riêng. Tên này để ${anh()} nói với Zero dùng tài khoản nào.`),
  oNhap("Tên tài khoản", h("input", { name: "ten", required: true, maxlength: "60", placeholder: "Ví dụ: Shop quận 1", autocomplete: "off" }))], "Thêm tài khoản", async (f) => xong(await goi("POST", `/ket-noi/${k.ma}/tai-khoan`, { ten: f.elements.ten.value.trim() })));

// Cột "lúc nào" của một dòng: ngắn ở dòng, đủ giờ ở lời rê
export const lucDong = (dau, luc, chua) => (luc ? [[h("span", { class: "uc-dau" }, dau + " "), ngayGio(luc, { gon: true }).toLowerCase()], `${dau} ${ngayGio(luc)}`] : [chua, chua]);

// Một dòng ở mục "Của tiệm". Bấm đâu trên dòng cũng là bấm vào tên. mo: việc khi bấm, thì `dangMo` là ruột có đang mở không; di: địa chỉ của trang khác, thay cho mo
export function dongCua({ hinh, ten, viSao, tt: [chu, kieu], nac, luc: [lucChu, lucDu] = [], sua, mo, dangMo, di }) {
  const nhan = [ten, chu, nac, lucDu].filter(Boolean).join(", ");
  return h("div", { class: "uc-dong" + (viSao ? " hong" : "") }, hinh, h("span", { class: "uc-ten" }, di ? h("a", { class: "uc-mo", href: di, "aria-label": nhan }, ten) : h("button", { type: "button", class: "uc-mo", "aria-expanded": String(!!dangMo), "aria-label": nhan, onclick: mo }, ten), viSao && h("span", { class: "uc-vi" }, viSao)),
    h("span", { class: "uc-tin" }, h("span", { class: "uc-tt" + (kieu ? " huy " + kieu : "") }, chu), h("span", { class: "uc-nac" }, nac), h("span", { class: "uc-luc", title: lucDu }, lucChu)), h("span", { class: "uc-sua" }, sua), bieu("mui_ten", 16));
}

// Nút sửa một ứng dụng đang hỏng, đặt ở nơi khác trang Ứng dụng: thẻ ở trang Việc, dòng chuông. k: { ma, ten, trang_thai, hong }. Thứ cần gõ thì sang đúng ứng dụng đó ở trang Ứng dụng
export function nutSuaHong(k, xong = () => {}, kieu = "nut-xac-nhan") {
  const sang = () => { location.hash = "#/ung-dung/" + k.ma; };
  return nut(k.hong.nut, async (e) => {
    const b = e.currentTarget;
    if (k.trang_thai === "can_khoa" || k.trang_thai === "dang_nhap" && !taiMay()) return sang();
    b.disabled = true;
    try {
      if (k.trang_thai === "dang_nhap") await sangTrangHang(moCua(), k.ma);
      else { const m = await goi("POST", `/ket-noi/${k.ma}/thu`); if (m.trang_thai === "tot") bao(`${k.ten} chạy tốt.`); else baoLoi(m); }
      await xong();
    } catch (x) { if (k.trang_thai === "dang_nhap") sang(); else baoLoi(x); }
    b.disabled = false;
  }, { kieu });
}
const taiMay = () => ["localhost", "127.0.0.1"].includes(location.hostname); // trang của hãng quay về localhost, tức là máy chạy Zero

// vuaNoi: mở sẵn danh sách việc. them(k): chỗ đặt thẻ của tài khoản mới. go(): sau khi gỡ. gon: ở trang Ứng dụng, một dòng, bấm mới mở ruột; doi(k): vừa có dữ liệu mới. el.mo(): mở ruột ra
export function theUngDung(k, { vuaNoi, them, go, gon, doi: doiK } = {}) {
  const el = h("article", { class: "ung-dung " + (gon ? "uc-muc" : "the-kinh"), "aria-label": k.ten, "data-ma": k.ma });
  let dangMo = Boolean(vuaNoi || k.dang_doi), kiem = [];
  let doi = Boolean(k.dang_doi), hen = 0, mo = "", hinh = null, hinhCua = "";
  const veHinh = () => { const cua = `${k.hinh} ${k.ten}`; if (cua !== hinhCua) { hinhCua = cua; hinh = hinhUngDung(k, gon ? 28 : 40); } return hinh; }; // thẻ vẽ lại sau mỗi cú bấm: hình cũ giữ nguyên, khỏi nháy
  const ve = (moi) => { if (moi.trang_thai !== k.trang_thai) kiem = []; k = { ...moi, url: moi.url ?? (doi ? k.url : null) }; el.classList.toggle("tat", !k.bat); el.setAttribute("aria-label", k.ten); el.replaceChildren(...(gon ? dong() : than())); doiK?.(k); };
  const sua = async (than) => ve(await goi("PATCH", "/ket-noi/" + k.ma, than));
  const thu = async (e) => {
    const b = e.currentTarget; b.disabled = true; b.replaceChildren(...xoay("Đang thử"));
    try { ve(await goi("POST", `/ket-noi/${k.ma}/thu`)); if (k.trang_thai === "tot") bao(`${k.ten} chạy tốt.`); } catch (x) { baoLoi(x); ve(k); }
  };

  // Đợi người đăng nhập xong ở cửa sổ kia: hỏi lại mỗi hai giây, quay lại trang thì hỏi ngay, quá 10 phút hay rời trang thì thôi.
  let xinLuc = 0, dangTot = false;
  async function hoiLai() {
    clearTimeout(hen);
    if (!doi || (xinLuc && !el.isConnected) || Date.now() - doiTu > 600000) { doi = false; return; }
    xinLuc = Date.now();
    const moi = await lay("/ket-noi").then((ds) => ds.find((x) => x.ma === k.ma), () => null);
    if (moi && !moi.dang_nhap?.dang_cho) {
      doi = false; ve(moi);
      if (moi.trang_thai === "tot" && !dangTot) bao(loiDaNoi(moi));
      return;
    }
    hen = setTimeout(hoiLai, 2000);
  }
  let doiTu = Date.now();
  const batDauDoi = (url) => { doi = dangMo = true; doiTu = Date.now(); xinLuc = 0; k.url = url; ve(k); hen = setTimeout(hoiLai, 1500); };
  window.addEventListener("focus", () => { if (doi && el.isConnected) hoiLai(); });

  const dangNhap = async (than, nutBam) => {
    const w = moCua();
    if (nutBam) nutBam.disabled = true;
    try { const url = await sangTrangHang(w, k.ma, than); batDauDoi(w ? null : url); } catch (x) {
      if (!nutBam) throw x;
      nutBam.disabled = false;
      const moi = await lay("/ket-noi").then((ds) => ds.find((c) => c.ma === k.ma), () => null); // hãng không cho tự đăng ký thì thẻ hiện ô Client ID
      if (moi) ve(moi);
      if (k.dang_nhap?.can_ma) nhapMa(); else baoLoi(x);
    }
  };

  const oDangNhap = () => h("div", { class: "khoi" },
    h("p", {}, k.loi || `${k.ten} cần ${anh()} đăng nhập.`), k.cach_sua && !gon && !doi && !k.dang_nhap?.can_ma && h("p", { class: "nho" }, k.cach_sua),
    doi ? h("div", { class: "khoi" }, h("p", { class: "nho", role: "status" }, xoay(`Đang đợi ${anh()} cho phép ở cửa sổ vừa mở`)), k.url && h("a", { class: "nut", href: k.url, target: "_blank", rel: "noopener" }, bieu("ra"), "Mở trang đăng nhập"), xaMay(),
      h("div", { class: "hang" }, nut("Mở lại trang đăng nhập", (e) => dangNhap({}, e.currentTarget))))
      : k.dang_nhap?.can_ma ? mo !== "sua" && h("div", { class: "hang" }, nut("Nhập mã riêng", nhapMa, { kieu: "nut-xac-nhan" }))
        : h("div", { class: "hang" }, nut(k.hong?.nut || "Đăng nhập", (e) => dangNhap({}, e.currentTarget), { bt: "ra", kieu: "nut-xac-nhan" })),
    !doi && h("details", { class: "nho" }, h("summary", {}, "Nối bằng khoá thay cho đăng nhập"), oDien(khoaThay())));
  const khoaThay = () => (k.o_khoa.length ? k.o_khoa : ["Authorization"]);
  // Trang của hãng quay về localhost, tức là máy chạy Zero. Mở Zero từ điện thoại thì chép địa chỉ đó về đây.
  const xaMay = () => !taiMay() && bieuMau([h("p", { class: "nho" }, `${Anh()} đang mở Zero từ máy khác. Bấm cho phép xong, trang cuối sẽ báo không mở được: chép trọn địa chỉ ở thanh trên cùng của trang đó rồi dán vào đây.`),
    oNhap("Địa chỉ trang cuối", h("input", { name: "dc", required: true, autocomplete: "off" }))], "Xong", async (f) => {
    const q = URL.canParse(f.elements.dc.value.trim()) && new URL(f.elements.dc.value.trim()).search;
    if (!q || !q.includes("state=")) throw { loi: "Địa chỉ này không phải trang cuối của lần đăng nhập.", cach_sua: "Chép trọn địa chỉ, có cả phần sau dấu hỏi." };
    await fetch("/api/ket-noi/dang-nhap/ve" + q); await hoiLai();
  });
  const oDien = (ten, nhanNut = "Lưu khoá và nối") => bieuMau(ten.map((t) => oKhoa(t, k.nhan[t] || t, !(t in k.o_hien), k.o_tuy.includes(t), k.o_hien[t])), nhanNut, async (f) => { await sua({ bi_mat: chuTrong(f) }); if (k.trang_thai === "tot") bao(loiDaNoi(k)); });

  // Người thường chỉ xem: ứng dụng này làm được gì, nấc nào, có đang chạy không
  function thanXem() {
    const tot = k.bat && k.trang_thai === "tot";
    return [!gon && h("div", { class: "ud-ten" }, veHinh(), h("h2", {}, k.ten), h("span", { class: "huy " + (tot ? "tot" : "cho") }, tot ? "Đang chạy" : "Tạm chưa dùng được"), huyNac(k)), h("p", {}, noiNac(k)), k.cong_cu?.length > 0 && congCu(), gon && tot && hoiThu(),
      !tot && khoiNho(k.ten, "Quản lý cần bật hay đăng nhập lại ứng dụng này.")].filter(Boolean);
  }

  function than() {
    if (!laQuanLy()) return thanXem();
    const [chu, kieu] = k.bat ? TT[k.trang_thai] || ["Đang nối", ""] : ["Đang tắt", ""];
    return [
      gon ? h("label", { class: "uc-bat" }, congTac(k.bat, `Bật ${k.ten}`, (b) => sua({ bat: b })), "Cho Zero dùng") : h("div", { class: "ud-dau" }, h("div", { class: "ud-ten" }, veHinh(), h("h2", {}, k.ten), h("span", { class: "huy " + kieu }, chu), huyNac(k)), congTac(k.bat, `Bật ${k.ten}`, (b) => sua({ bat: b }))),
      k.trang_thai === "loi" && khoiLoi({ loi: k.loi || "Không nối được ứng dụng này.", cach_sua: k.cach_sua }),
      k.trang_thai === "dang_nhap" && oDangNhap(),
      k.trang_thai === "can_khoa" && h("div", { class: "khoi" }, h("p", {}, k.loi || "Ứng dụng này cần khoá để vào."), k.cach_sua && h("p", { class: "nho" }, k.cach_sua), oDien(k.can_khoa)),
      gon && k.bat && k.trang_thai === "tot" && hoiThu(),
      k.cong_cu?.length > 0 && khoiQuyen(k, ve, datHoiLai),
      k.cong_cu?.length > 0 && congCu(),
      k.trang_thai === "tot" && k.goi_loi && h("div", { class: "con-nghi" }, bieu("canh_bao", 16), h("p", {}, `Lần gọi gần nhất báo lỗi: ${k.goi_loi}`)),
      !k.bat && k.trang_thai === "tot" && h("p", {}, "Đang tắt nên Zero chưa dùng."),
      k.trang_thai === "tot" && k.dang_nhap?.xin_sua && h("p", { class: "nho" }, "Đang chỉ xem. ", nut("Cho Zero làm thay đổi nữa", (e) => { dangTot = true; dangNhap({ cho_sua: true }, e.currentTarget); }, { kieu: "nut-chu" })),
      !gon && (k.goi_luc || k.trang_thai === "tot") && h("p", { class: "nho" }, k.goi_luc ? `Dùng gần nhất: ${ngayGio(k.goi_luc)}` : "Chưa dùng lần nào"),
      h("div", { class: "hang" }, k.bat && ["tot", "loi"].includes(k.trang_thai) && nut("Thử", thu, { bt: "thu_lai" }), nut("Thêm tài khoản", () => batKhung("tai_khoan")), nut("Đổi tên, khoá", () => batKhung("sua")),
        nut("Gỡ", () => hoiXoa(`Gỡ ${k.ten}?`, "Zero không dùng được ứng dụng này nữa và quên khoá đã nhập. Dữ liệu bên trong ứng dụng không đổi.", "Gỡ", async () => { await goi("DELETE", "/ket-noi/" + k.ma); doi = false; el.remove(); go?.(); }), { kieu: "nut-nguy" })),
      mo === "tai_khoan" && h("div", { class: "khung-sua" }, formTaiKhoan(k, (moi) => { mo = ""; ve(k); them ? them(moi) : el.after(theUngDung(moi)); })),
      mo === "sua" && khungSua(),
    ].filter(Boolean);
  }
  // Dòng gọn ở trang Ứng dụng. Hỏng thì nút sửa nằm ngay trên dòng; mở ruột ra rồi thì chỗ sửa đã ở trong đó
  function dong() {
    const tot = k.trang_thai === "tot", quan = laQuanLy(), sua_ = quan && k.hong && !dangMo && nut(k.hong.nut, suaNgay);
    return [dongCua({ hinh: veHinh(), ten: k.ten, viSao: k.bat && (k.hong?.cau || !quan && !tot && "Quản lý cần xem lại ứng dụng này."), nac: tenNac(k), luc: lucDong("Dùng", k.goi_luc, "Chưa dùng"), sua: sua_, mo: () => { dangMo = !dangMo; ve(k); conTroVao(el.querySelector(".uc-mo"), { preventScroll: true }); }, dangMo,
      tt: !k.bat ? ["Đang tắt", ""] : tot ? ["Đang chạy", ""] : k.hong ? [hoaDau(k.hong.sao), k.trang_thai === "loi" ? "loi" : "cho"] : ["Tạm chưa dùng được", "cho"] }),
    k.bat && kiem.length > 0 && dongKiem(k, kiem, vaoLai),
    dangMo && h("div", { class: "uc-ruot" }, than())].filter(Boolean);
  }
  const suaNgay = (e) => {
    if (k.trang_thai === "loi") return thu(e);
    if (k.trang_thai === "dang_nhap" && !k.dang_nhap?.can_ma) return dangNhap({}, e.currentTarget);
    if (k.trang_thai === "dang_nhap") nhapMa(); else { el.mo(); el.querySelector(".uc-ruot form input")?.focus(); }
  };
  const vaoLai = (e) => { if (!k.dang_nhap) { el.mo(); return batKhung("sua"); } dangTot = true; return dangNhap({}, e.currentTarget); }; // sổ ghi đang chạy mà lần kiểm bị hãng từ chối
  const nhapMa = () => { mo = ""; dangMo = true; batKhung("sua"); };
  const hoiThu = () => k.hoi?.length > 0 && h("div", { class: "uc-hoi" }, h("span", { class: "gd-nhan" }, "Hỏi thử"), k.hoi.map((c) => nut(c, () => sangCuocMoi(c), { bt: "chat" })));
  el.capNhat = ve;
  el.datKiem = (ds) => { kiem = ds; ve(k); };
  el.mo = () => { dangMo = true; ve(k); };
  const batKhung = (ten) => { mo = mo === ten ? "" : ten; ve(k); el.querySelector(".khung-sua input")?.focus(); };
  function khungSua() {
    return h("div", { class: "khung-sua khoi" },
      k.dang_nhap?.can_ma && bieuMau([h("p", { class: "nho" }, `${k.ten} bắt mỗi người tạo một ứng dụng riêng ở trang nhà phát triển của họ, chỉ làm một lần.`), oMaRieng(k.dang_nhap.ve)], "Đăng nhập", (f) => dangNhap(chuTrong(f))),
      bieuMau([oNhap("Tên", h("input", { name: "ten", required: true, maxlength: "60", value: k.ten, autocomplete: "off" }))], "Lưu tên", async (f) => { mo = ""; await sua({ ten: f.elements.ten.value.trim() }); bao("Đã đổi tên."); }),
      k.dia_chi && h("div", {}, h("p", { class: "nho" }, "Zero đang gọi tới"), h("p", { class: "nho dia-chi" }, k.dia_chi)),
      k.dang_nhap?.da_vao && h("div", { class: "hang" }, nut("Đăng nhập tài khoản khác", (e) => { dangTot = true; k.trang_thai = "dang_nhap"; k.loi = "Chọn tài khoản khác ở trang của hãng. Tài khoản cũ vẫn dùng cho tới khi đăng nhập xong."; k.cach_sua = ""; mo = ""; dangNhap({}, e.currentTarget); }, { bt: "ra" })),
      k.trang_thai === "tot" && k.o_khoa.length > 0 && oDien(k.o_khoa, "Đổi khoá"));
  }

  // Hai nhóm: xem, và làm thay đổi. Mỗi nhóm một dòng nói có mấy việc và đang chạy kiểu nào, muốn đổi từng việc mới mở ra
  function congCu() {
    const quan = laQuanLy(), KIEU = { chay: "làm luôn", the: "hỏi trước", chi_xem: "bị chặn" };
    const nhom = (ten, ds) => {
      if (!ds.length) return null;
      const chu = h("span"), dem = () => { const co = Object.keys(KIEU).map((se) => [ds.filter((c) => c.se === se).length, KIEU[se]]).filter(([n]) => n); chu.textContent = `${ten}: ${ds.length} việc, ${co.length === 1 ? co[0][1] : co.map(([n, t]) => `${n} ${t}`).join(", ")}`; };
      dem();
      const phai = (c, t) => (k.muc && c.loai === "nang" && c.se !== "chi_xem" ? h("span", { class: "nho cc-chan" }, "Lần nào cũng hỏi") : !quan || c.se === "chi_xem" ? c.se !== "chay" && h("span", { class: "nho cc-chan" }, c.se === "the" ? "Hỏi trước" : "Bị chặn")
        : congTac(c.hoi_truoc, `Hỏi trước: ${t}`, async (bat) => { await hoiTruoc(c, bat); dem(); el.querySelector(".ud-bo-hoi")?.replaceWith(boHoi(k, datHoiLai)); }));
      const ul = h("ul", { class: "ds-cong-cu" }, ds.map((c) => { const con = taThem(c); return h("li", { "data-tim": thuong(`${c.viec} ${c.ten.replaceAll("_", " ")} ${c.mo_ta || ""}`) }, h("div", { class: "cc-chu" }, h("strong", { title: c.ten }, c.viec), con && h("p", { class: "nho", title: con }, con)), phai(c, c.viec)); }));
      const tim = ds.length > 8 && h("input", { type: "search", placeholder: "Tìm việc", "aria-label": `Tìm trong nhóm ${ten} của ${k.ten}`, oninput: (e) => { const t = thuong(e.target.value.trim()); for (const li of ul.children) li.hidden = !li.dataset.tim.includes(t); } });
      const coCongTac = quan && ds.some((c) => c.se !== "chi_xem" && !(k.muc && c.loai === "nang"));
      return h("details", { class: "cong-cu", open: vuaNoi && k.cong_cu.length <= 8 }, h("summary", {}, bieu("mui_ten", 16), chu), (tim || coCongTac) && h("div", { class: "cc-dau" }, tim, coCongTac && h("span", { class: "nho" }, "Hỏi trước khi chạy")), ul);
    };
    return h("div", {}, nhom("Xem", k.cong_cu.filter((c) => c.loai === "xem")), nhom("Làm thay đổi", k.cong_cu.filter((c) => c.loai !== "xem")));
  }
  const hoiTruoc = async (c, bat) => { await goi("PATCH", `/ket-noi/${k.ma}/cong-cu/${encodeURIComponent(c.ten)}`, { hoi_truoc: bat }); c.hoi_truoc = bat; c.se = bat ? "the" : "chay"; };
  const datHoiLai = async (c) => { try { await hoiTruoc(c, true); ve(k); bao(`${c.viec}: Zero hỏi lại như cũ.`); } catch (e) { baoLoi(e); } };
  ve(k);
  if (doi) hen = setTimeout(hoiLai, 1500);
  return el;
}
