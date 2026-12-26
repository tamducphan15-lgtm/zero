// Thẻ của một ứng dụng và biểu mẫu nối mới. Trang Ứng dụng và khối dưới câu trả lời cùng dùng.
import { h, bieu, nut, congTac, oMatKhau, oNhap, khoiLoi, bieuMau, hoiXoa, bao, baoLoi, thuong } from "./dom.js";
import { goi, lay } from "./goi.js";
import { ngayGio } from "./ngay-gio.js";
import { hinhUngDung } from "./hinh-ung-dung.js";
import { anh, Anh } from "./xung-ho.js";

const TT = { tot: ["Đang chạy", "tot"], loi: ["Chưa nối được", "loi"], can_khoa: ["Cần khoá", "cho"], dang_nhap: ["Cần đăng nhập", "cho"] };
const xoay = (chu) => [h("span", { class: "xoay" }), chu];
const oKhoa = (ten, nhan, an = true) => oNhap(nhan, an ? oMatKhau({ name: ten, autocomplete: "off", spellcheck: "false" }) : h("input", { name: ten, required: true, autocomplete: "off", spellcheck: "false", autocapitalize: "off" }));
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

// Nối một mục trong kho. xong(k) nhận ứng dụng vừa nối.
export function formNoi(m, xong) {
  const buoc = () => [m.lay.length > 0 && h("ol", { class: "cac-buoc-noi" }, m.lay.map((b) => h("li", {}, b))), m.trang && h("a", { href: m.trang, target: "_blank", rel: "noopener", class: "nut" }, bieu("ra"), "Mở trang của hãng")];
  const noi = (than) => goi("POST", "/ung-dung/kho/" + m.ma, than);
  const oDan = () => bieuMau([buoc(), m.khoa.map((k) => oKhoa(k.ten, k.nhan, k.an))], "Nối", async (f) => xong(await noi({ khoa: chuTrong(f) })));
  const dau = [m.cach !== "dang_nhap" || !m.luu_y ? null : h("p", {}, m.luu_y)];
  if (m.cach === "ma_rieng") return h("div", { class: "khoi" }, m.luu_y && h("p", {}, m.luu_y), bieuMau([buoc(), oMaRieng(m.ve)], "Đăng nhập", async (f) => {
    const w = moCua(), than = chuTrong(f);
    let k;
    try { k = await noi({}); await sangTrangHang(w, k.ma, than); } catch (e) { w?.close(); throw e; }
    xong({ ...k, dang_doi: true });
  }));
  if (m.cach !== "dang_nhap") return h("div", { class: "khoi" }, m.luu_y && h("p", {}, m.luu_y), oDan());
  const loi = h("div");
  return h("div", { class: "khoi" }, dau, h("p", { class: "nho" }, `Trang đăng nhập của ${m.qua || m.ten} mở ra ở cửa sổ mới. Chọn đúng tài khoản rồi bấm cho phép.`), loi,
    h("div", { class: "hang" }, nut("Đăng nhập", async (e) => {
      const b = e.currentTarget, w = moCua();
      b.disabled = true; loi.replaceChildren();
      try {
        const k = await noi({});
        if (k.trang_thai === "dang_nhap") { const url = await sangTrangHang(w, k.ma); xong({ ...k, dang_doi: true, url: w ? null : url }); } else { w?.close(); xong(k); }
      } catch (x) { w?.close(); loi.replaceChildren(khoiLoi(x)); }
      b.disabled = false;
    }, { bt: "ra", kieu: "nut-xac-nhan" })),
    m.khoa.length > 0 && h("details", { class: "nho" }, h("summary", {}, "Nối bằng khoá thay cho đăng nhập"), oDan()));
}

export const formTaiKhoan = (k, xong) => bieuMau([h("p", { class: "nho" }, `Tài khoản mới của ${k.ten} có đăng nhập và khoá riêng. Tên này để ${anh()} nói với Zero dùng tài khoản nào.`),
  oNhap("Tên tài khoản", h("input", { name: "ten", required: true, maxlength: "60", placeholder: "Ví dụ: Shop quận 1", autocomplete: "off" }))], "Thêm tài khoản", async (f) => xong(await goi("POST", `/ket-noi/${k.ma}/tai-khoan`, { ten: f.elements.ten.value.trim() })));

// vuaNoi: mở sẵn danh sách việc. them(k): chỗ đặt thẻ của tài khoản mới. go(): sau khi gỡ.
export function theUngDung(k, { vuaNoi, them, go } = {}) {
  const el = h("article", { class: "the-kinh ung-dung", "aria-label": k.ten, "data-ma": k.ma });
  let doi = Boolean(k.dang_doi), hen = 0, mo = "", hinh = null, hinhCua = "";
  const veHinh = () => { const cua = `${k.hinh} ${k.ten}`; if (cua !== hinhCua) { hinhCua = cua; hinh = hinhUngDung(k); } return hinh; }; // thẻ vẽ lại sau mỗi cú bấm: hình cũ giữ nguyên, khỏi nháy
  const ve = (moi) => { k = { ...moi, url: moi.url ?? (doi ? k.url : null) }; el.classList.toggle("tat", !k.bat); el.setAttribute("aria-label", k.ten); el.replaceChildren(...than()); };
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
      if (moi.trang_thai === "tot" && !dangTot) bao(`Đã nối ${moi.ten}. Dùng được ngay trong chat.`);
      return;
    }
    hen = setTimeout(hoiLai, 2000);
  }
  let doiTu = Date.now();
  const batDauDoi = (url) => { doi = true; doiTu = Date.now(); xinLuc = 0; k.url = url; ve(k); hen = setTimeout(hoiLai, 1500); };
  window.addEventListener("focus", () => { if (doi && el.isConnected) hoiLai(); });

  const dangNhap = async (than, nutBam) => {
    const w = moCua();
    if (nutBam) nutBam.disabled = true;
    try { const url = await sangTrangHang(w, k.ma, than); batDauDoi(w ? null : url); } catch (x) {
      if (!nutBam) throw x;
      nutBam.disabled = false;
      const moi = await lay("/ket-noi").then((ds) => ds.find((c) => c.ma === k.ma), () => null); // hãng không cho tự đăng ký thì thẻ hiện ô Client ID
      if (moi) ve(moi);
      if (!k.dang_nhap?.can_ma) baoLoi(x);
    }
  };

  const oDangNhap = () => h("div", { class: "khoi" },
    h("p", {}, k.loi || `${k.ten} cần ${anh()} đăng nhập.`), k.cach_sua && !doi && !k.dang_nhap?.can_ma && h("p", { class: "nho" }, k.cach_sua),
    doi ? h("div", { class: "khoi" }, h("p", { class: "nho", role: "status" }, xoay(`Đang đợi ${anh()} cho phép ở cửa sổ vừa mở`)), k.url && h("a", { class: "nut", href: k.url, target: "_blank", rel: "noopener" }, bieu("ra"), "Mở trang đăng nhập"), xaMay(),
      h("div", { class: "hang" }, nut("Mở lại trang đăng nhập", (e) => dangNhap({}, e.currentTarget))))
      : k.dang_nhap?.can_ma ? bieuMau([h("p", { class: "nho" }, `${k.ten} bắt mỗi người tạo một ứng dụng riêng ở trang nhà phát triển của họ, chỉ làm một lần.`), oMaRieng(k.dang_nhap.ve)], "Đăng nhập", (f) => dangNhap(chuTrong(f)))
        : h("div", { class: "hang" }, nut("Đăng nhập", (e) => dangNhap({}, e.currentTarget), { bt: "ra", kieu: "nut-xac-nhan" })),
    !doi && h("details", { class: "nho" }, h("summary", {}, "Nối bằng khoá thay cho đăng nhập"), oDien(khoaThay())));
  const khoaThay = () => (k.o_khoa.length ? k.o_khoa : ["Authorization"]);
  // Trang của hãng quay về localhost, tức là máy chạy Zero. Mở Zero từ điện thoại thì chép địa chỉ đó về đây.
  const xaMay = () => !["localhost", "127.0.0.1"].includes(location.hostname) && bieuMau([h("p", { class: "nho" }, `${Anh()} đang mở Zero từ máy khác. Bấm cho phép xong, trang cuối sẽ báo không mở được: chép trọn địa chỉ ở thanh trên cùng của trang đó rồi dán vào đây.`),
    oNhap("Địa chỉ trang cuối", h("input", { name: "dc", required: true, autocomplete: "off" }))], "Xong", async (f) => {
    const q = URL.canParse(f.elements.dc.value.trim()) && new URL(f.elements.dc.value.trim()).search;
    if (!q || !q.includes("state=")) throw { loi: "Địa chỉ này không phải trang cuối của lần đăng nhập.", cach_sua: "Chép trọn địa chỉ, có cả phần sau dấu hỏi." };
    await fetch("/api/ket-noi/dang-nhap/ve" + q); await hoiLai();
  });
  const oDien = (ten, nhanNut = "Lưu khoá và nối") => bieuMau(ten.map((t) => oKhoa(t, k.nhan[t] || t)), nhanNut, async (f) => { await sua({ bi_mat: chuTrong(f) }); if (k.trang_thai === "tot") bao(`Đã nối ${k.ten}.`); });

  function than() {
    const [chu, kieu] = k.bat ? TT[k.trang_thai] || ["Đang nối", ""] : ["Đang tắt", ""];
    return [
      h("div", { class: "ud-dau" }, h("div", { class: "ud-ten" }, veHinh(), h("h2", {}, k.ten), h("span", { class: "huy " + kieu }, chu)), congTac(k.bat, `Bật ${k.ten}`, (b) => sua({ bat: b }))),
      k.dia_chi && h("p", { class: "nho dia-chi" }, k.dia_chi),
      k.trang_thai === "loi" && khoiLoi({ loi: k.loi || "Không nối được ứng dụng này.", cach_sua: k.cach_sua }),
      k.trang_thai === "dang_nhap" && oDangNhap(),
      k.trang_thai === "can_khoa" && h("div", { class: "khoi" }, h("p", {}, k.loi || "Ứng dụng này cần khoá để vào."), k.cach_sua && h("p", { class: "nho" }, k.cach_sua), oDien(k.can_khoa)),
      k.cong_cu?.length > 0 && congCu(),
      k.trang_thai === "tot" && k.goi_loi && h("div", { class: "con-nghi" }, bieu("canh_bao", 16), h("p", {}, `Lần gọi gần nhất báo lỗi: ${k.goi_loi}`)),
      !k.bat && k.trang_thai === "tot" && h("p", {}, "Đang tắt nên Zero chưa dùng. Gạt công tắc ở góc trên để bật."),
      (k.goi_luc || k.trang_thai === "tot") && h("p", { class: "nho" }, k.goi_luc ? `Dùng gần nhất: ${ngayGio(k.goi_luc)}` : "Chưa dùng lần nào"),
      h("div", { class: "hang" }, k.bat && ["tot", "loi"].includes(k.trang_thai) && nut("Thử", thu, { bt: "thu_lai" }), nut("Thêm tài khoản", () => batKhung("tai_khoan")), nut("Đổi tên, khoá", () => batKhung("sua")),
        nut("Gỡ", () => hoiXoa(`Gỡ ${k.ten}?`, "Zero không dùng được ứng dụng này nữa và quên khoá đã nhập. Dữ liệu bên trong ứng dụng không đổi.", "Gỡ", async () => { await goi("DELETE", "/ket-noi/" + k.ma); doi = false; el.remove(); go?.(); }), { kieu: "nut-nguy" })),
      mo === "tai_khoan" && h("div", { class: "khung-sua" }, formTaiKhoan(k, (moi) => { mo = ""; ve(k); them ? them(moi) : el.after(theUngDung(moi)); })),
      mo === "sua" && khungSua(),
    ].filter(Boolean);
  }
  const batKhung = (ten) => { mo = mo === ten ? "" : ten; ve(k); el.querySelector(".khung-sua input")?.focus(); };
  function khungSua() {
    return h("div", { class: "khung-sua khoi" },
      bieuMau([oNhap("Tên", h("input", { name: "ten", required: true, maxlength: "60", value: k.ten, autocomplete: "off" }))], "Lưu tên", async (f) => { mo = ""; await sua({ ten: f.elements.ten.value.trim() }); bao("Đã đổi tên."); }),
      k.dang_nhap?.da_vao && h("div", { class: "hang" }, nut("Đăng nhập tài khoản khác", (e) => { dangTot = true; k.trang_thai = "dang_nhap"; k.loi = "Chọn tài khoản khác ở trang của hãng. Tài khoản cũ vẫn dùng cho tới khi đăng nhập xong."; k.cach_sua = ""; mo = ""; dangNhap({}, e.currentTarget); }, { bt: "ra" })),
      k.trang_thai === "tot" && k.o_khoa.length > 0 && oDien(k.o_khoa, "Đổi khoá"));
  }

  function congCu() {
    const hoi = () => k.cong_cu.filter((c) => c.hoi_truoc).length, dem = h("span"), demLai = () => { dem.textContent = `${k.cong_cu.length} việc làm được` + (hoi() ? `, ${hoi()} việc hỏi trước` : ""); };
    demLai();
    const ul = h("ul", { class: "ds-cong-cu" }, k.cong_cu.map((c) => h("li", { "data-tim": thuong(`${c.ten.replaceAll("_", " ")} ${c.mo_ta || ""}`) },
      h("div", { class: "cc-chu" }, h("strong", {}, c.ten.replaceAll("_", " ")), c.mo_ta && h("p", { class: "nho", title: c.mo_ta }, c.mo_ta)),
      congTac(c.hoi_truoc, `Hỏi trước khi chạy ${c.ten.replaceAll("_", " ")}`, async (b) => { await goi("PATCH", `/ket-noi/${k.ma}/cong-cu/${encodeURIComponent(c.ten)}`, { hoi_truoc: b }); c.hoi_truoc = b; demLai(); }))));
    const tim = k.cong_cu.length > 8 && h("input", { type: "search", placeholder: "Tìm việc", "aria-label": "Tìm việc trong " + k.ten, oninput: (e) => { const t = thuong(e.target.value.trim()); for (const li of ul.children) li.hidden = !li.dataset.tim.includes(t); } });
    return h("details", { class: "cong-cu", open: vuaNoi && k.cong_cu.length <= 8 }, h("summary", {}, bieu("mui_ten", 16), dem),
      h("div", { class: "cc-dau" }, tim, h("span", { class: "nho" }, "Hỏi trước khi chạy")), ul);
  }
  ve(k);
  if (doi) hen = setTimeout(hoiLai, 1500);
  return el;
}
