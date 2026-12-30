// Một tin trong cuộc trò chuyện: bước đã làm, thẻ hỏi, chữ chạy dần, dòng "Đã nhớ", nút Sao chép và Chưa đúng.
import { moNguoi } from "./nguoi-quen.js";
import { h, boSau, bieu, NET, nut, nutHinh, khoiLoi, chepChu, baoLoi, baoLau } from "./dom.js";
import { goi, lay, laAnh } from "./goi.js";
import { veVao, anhTep, nutTep } from "./markdown.js";
import { toDoanDoi } from "./bai-doi.js";
import { gop } from "./mang.js";
import { va } from "./dang-viet.js";
import { taoDongNghi, doiCho, itDong, RA } from "./dong-nghi.js";
import { taoTheTep } from "./the-tep.js";
import { matTrung } from "./linh-vat/mat.js";
import { ghep } from "./viet-tiep.js";
import { anh, Anh } from "./xung-ho.js";
import { ngayGio } from "./ngay-gio.js";
import { hinhTheoTen, ungDungCua, tenMay } from "./hinh-ung-dung.js";
import { laQuanLy } from "./goi.js";
import { oLoiGui, quenLoiSua } from "./the-gui.js";

NET.dong_ho = "M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0ZM12 6v6l4 2";
NET.chua_dung = "M17 14V2M9 18.12 10 14H4.17a2 2 0 0 1-1.92-2.56l2.33-8A2 2 0 0 1 6.5 2H20a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2h-2.76a2 2 0 0 0-1.79 1.11L12 22a3.13 3.13 0 0 1-3-3.88Z"; // ngón tay chỉ xuống, bộ Lucide

// Mặt trứng mở đầu câu trả lời, của Zero hay của chuyên gia đang trả lời: đang nghĩ, đang làm thì nó thở và đổi nét mặt theo
export const matDau = (tam, ai = null) => h("span", { class: "tin-mat" }, matTrung(ai, { co: 22, tam }));

// Tên tiếng Việt của mọi ô mà công cụ của Zero nhận, vì người ta đọc nó ngay lúc quyết Đồng ý hay Không
export const TEN_O = {
  cam: "Không bao giờ được gửi", khi_co: "Hễ có chữ", phai_co: "Thì phải có", viec_dang_do: "Việc đang dở", command: "Lệnh", file_path: "Tệp", notebook_path: "Tệp", path: "Đường dẫn", url: "Địa chỉ", query: "Tìm", pattern: "Mẫu tìm", content: "Nội dung", old_string: "Chữ cũ", new_string: "Chữ mới", prompt: "Lời giao", description: "Mô tả",
  attachments: "Tệp kèm", attachment: "Tệp kèm", files: "Tệp kèm", file: "Tệp kèm",
  text: "Nội dung", message: "Lời nhắn", body: "Nội dung", subject: "Tiêu đề", title: "Tiêu đề", to: "Gửi tới", cc: "Đồng gửi", bcc: "Gửi kín", from: "Từ", name: "Tên", date: "Ngày", time: "Giờ", start: "Bắt đầu", end: "Kết thúc", location: "Nơi", amount: "Số tiền", price: "Giá", phone: "Số điện thoại", email: "Email", id: "Mã", status: "Trạng thái", quantity: "Số lượng", note: "Ghi chú",
  nguoi_nhan: "Người nhận", so_tien: "Số tiền", so_dien_thoai: "Số điện thoại", tieu_de: "Tiêu đề", dia_chi: "Địa chỉ", noi_dung: "Nội dung", duong_dan: "Tệp", don: "Đơn", khach: "Khách", gia: "Giá", so_luong: "Số lượng",
  tep: "Tệp", trang: "Trang", tu_dong: "Từ dòng", tu: "Từ chữ thứ", tinh: "Công thức", viec: "Việc", o: "Ô", dong: "Các dòng", dinh_dang: "Định dạng", dam: "Đậm", nghieng: "Nghiêng", nen: "Màu nền", mau_chu: "Màu chữ", so: "Số", can: "Căn", xuong_dong: "Xuống dòng", gui: "Gửi luôn", ten: "Tên", muc: "Mục", cach_lam: "Cách làm", ket: "Kết quả", ket_qua: "Kết quả",
  quy_uoc: "Quy ước", dan_them: "Dặn thêm", ma: "Mã", khi_nao: "Khi nào", cac_buoc: "Các bước", che_do: "Kiểu ghi", dung_la: "Đúng là", loi_nguoi_dung: "Câu đã dặn", sai_gi: "Đã sai gì", cau_hoi: "Câu hỏi", thay_cho: "Thay cho", da_co: "Đã có", tu_khoa: "Từ cần tìm", ma_hoi_thoai: "Cuộc trò chuyện", kieu: "Kiểu", loi_giao: "Lời giao", lich: "Lịch",
  luc: "Lúc", sau_phut: "Sau mấy phút", gio: "Giờ", thu: "Thứ", ngay: "Ngày", phut: "Mỗi mấy phút", khi: "Khi", chuyen_gia: "Chuyên gia", quy_trinh: "Quy trình", quyen: "Mức quyền", ung_dung: "Ứng dụng", gui_cho: "Gửi cho", qua_telegram: "Báo qua Telegram", mau: "Câu mẫu", bat: "Đang bật", bo_nao: "Bộ não", mo: "Mở", so_ngay: "Mấy ngày", mat_khau: "Mật khẩu", ban_chup: "Giữ nguyên bản này",
  nguon: "Nguồn", dang_noi: "Đáng nói khi", phong: "Team", vi_sao: "Vì sao", khoa: "Dấu riêng", giao: "Lời giao", mo_ta: "Mô tả", vai: "Cách làm việc", nhan: "Nhãn", sua: "Sửa", tong: "Tông màu", co: "Cỡ chữ", tieng: "Âm thanh", mui_gio: "Múi giờ", tien: "Tiền", lv: "Linh vật", nen_biet_truoc_khi_gui: "Nên biết trước khi gửi", nghe: "Công việc", lv_loai: "Zero là con gì", lv_mau: "Màu của Zero", lv_deo: "Zero đeo gì", lv_mon: "Món ở cạnh", lv_vo: "Vỏ trứng", lv_tinh: "Tính nết", tim: "Tìm", loc: "Lọc", chu: "Nội dung",
  nhom: "Nhóm", duong: "Tệp", ca_thu: "Câu thử", cau: "Câu", dat_la: "Thế nào là đúng", tu_de_nghi: "Zero tự đề nghị", lua_chon: "Lựa chọn", loai: "Loại", giay: "Số giây", buoc: "Bước", can_co: "Cần có", cung: "Làm cùng lúc", xem: "Xem gì", mon: "Món", goi_khac: "Tên gọi khác", ma_ud: "Mã ở ứng dụng", them_tai_khoan: "Thêm tài khoản", ma_nguon: "Mã nguồn", tham_so: "Thông tin đưa vào",
  phai_co: "Phải có", lam: "Làm gì", ten_moi: "Tên mới", nhac_truoc: "Nhắc trước mấy phút", lap: "Lặp lại", thang: "Tháng", sao: "Quan trọng", ghi_chu: "Ghi chú", nghi: "Ngày nghỉ", y: "Ý", trich: "Trích", trai_voi: "Trái với", ten_goi_khac: "Tên khác", lien_quan: "Liên quan", trang_moi: "Trang mới" };
const O_MA = new Set(["command", "pattern", "ma_nguon", "file_path", "path", "notebook_path"]); // chỉ mấy ô này là chữ kiểu máy, còn lại là lời cho người đọc
const tenO = (k) => TEN_O[k] || k.replaceAll("_", " ").replace(/^./, (c) => c.toUpperCase());
// Con số người ta phải đọc kỹ nhất trước khi bấm Đồng ý: tiền thì có dấu chấm và đơn vị, số khác từ năm chữ số thì có dấu chấm, còn mã và số điện thoại giữ nguyên
const O_TIEN = /^(amount|price|money|total|cost|fee|budget|tien|so_tien|tong_tien|gia|phi|ngan_sach)$|_(amount|price|total|cost|fee|budget)$/i, O_DON_VI = /^(currency|currency_code|tien_te|don_vi_tien)$/i;
const O_KHONG_CHAM = /(^|_)(id|ids|ma|code|phone|tel|mobile|dien_thoai|sdt|zip|postal|postcode|account|stk|tai_khoan|number|serial|sku|time|timestamp|ts|year|nam)($|_)|[a-z](Id|Code|Phone|Number|Account|Time)$/i;
function chuSo(k, v, cung) {
  const la = typeof v === "number" && Number.isFinite(v), tien = O_TIEN.test(k) && (la || typeof v === "string" && /^-?\d{1,15}(\.\d+)?$/.test(v.trim()));
  const viet = (n) => n.toLocaleString("vi-VN", { maximumFractionDigits: 20 });
  if (tien) { const dv = String(Object.entries(cung || {}).find(([t]) => O_DON_VI.test(t))?.[1] || "VND").toUpperCase(); return { tien, chu: `${viet(Number(v))}\u00a0${/^(VND|VNĐ|Đ|ĐỒNG)$/.test(dv) ? "đ" : dv}` }; }
  return { chu: la && Math.abs(v) >= 1e4 && !O_KHONG_CHAM.test(k) ? viet(v) : null };
}
const chuGiaTri = (v) => (typeof v === "string" ? v : JSON.stringify(v, function (k, x) { return !k || Array.isArray(this) ? x : chuSo(k, x, this).chu ?? x; }, 2));

const O_TEP = /^(attachments?|files?|tep_kem)$/i; // tệp sắp gửi kèm: bấm mở ra xem được trước khi đồng ý
const veMang = (k, v) => { const ds = [].concat(v); return !ds.length || !ds.every((x) => typeof x === "string") ? null : O_TEP.test(k) && ds.every((x) => /\.\w{2,5}$/.test(x)) ? ds.map((x) => nutTep(x)) : Array.isArray(v) ? ds.join(", ") : null; };

export function veThamSo(o) {
  if (o == null || o === "") return h("p", { class: "nho" }, "Không có.");
  if (typeof o !== "object" || Array.isArray(o)) return h("pre", { tabindex: "0" }, chuGiaTri(o));
  const cap = Object.entries(o);
  if (!cap.length) return h("p", { class: "nho" }, "Không kèm thông tin nào.");
  return h("dl", { class: "tham-so" }, cap.map(([k, v]) => { const s = chuSo(k, v, o), m = veMang(k, v); return [h("dt", {}, tenO(k)), h("dd", { class: s.tien ? "tien" : m ? null : O_MA.has(k) || typeof v === "object" ? "ma-may" : null }, m ?? s.chu ?? (typeof v === "boolean" ? (v ? "Có" : "Không") : chuGiaTri(v)))]; }));
}
// Thứ sắp làm, trên thẻ hỏi: chỉ có một ô thì nhãn là thừa
function veSapLam(o) {
  const cap = o && typeof o === "object" && !Array.isArray(o) ? Object.entries(o) : [];
  return cap.length === 1 && typeof cap[0][1] === "string" && !O_MA.has(cap[0][0]) ? h("p", { class: "the-noi", tabindex: "0" }, cap[0][1]) : veThamSo(o);
}

const CHUA_CHAY = { het_han: "chưa ai bấm nên chưa làm", cho_muon: "chưa chạy, đang chờ bấm", dong_y: "bấm sau, chạy ở câu dưới" };

function veBuoc(b, cu, the) {
  const el = cu || h("details", {}, h("summary"), h("div", { class: "buoc-than" }));
  const loi = b.trang_thai === "loi", khong = b.trang_thai === "tu_choi";
  const ghi = loi ? "lỗi" : khong ? CHUA_CHAY[the?.trang_thai] || "đã từ chối" : b.nguoi_sua ? `${anh()} đã sửa lời rồi gửi` : the?.trang_thai === "dong_y" ? "đã đồng ý" : "";
  if (cu && b.trang_thai === "dang" && cu.classList.contains("dang") && !ghi) cu.querySelector(".buoc-nhan").textContent = b.nhan;
  else el.children[0].replaceChildren(b.trang_thai === "dang" ? h("span", { class: "xoay" }) : bieu(loi ? "canh_bao" : khong ? "dong" : "xong", 14),
    ...(ungDungCua(b.ten) ? [hinhTheoTen(ungDungCua(b.ten))] : []), h("span", { class: "buoc-nhan", title: tenMay(b.ten) }, b.nhan), ...(ghi ? [h("span", { class: "buoc-ghi" }, ghi)] : []), bieu("mui_ten", 14));
  el.className = "buoc " + b.trang_thai;
  const than = el.children[1], mayLam = b.ten === "mcp__zero__run", veThan = () => than.replaceChildren(...(b.nhan === "Xem cách làm tốt nhất" ? [h("p", { class: "nho" }, "Zero đọc lại cách làm có sẵn cho loại việc này trước khi bắt tay.")] : [...(mayLam ? [] : [h("h4", {}, "Đã gửi"), veThamSo(b.tham_so)]), ...(b.trang_thai === "dang" ? [] : [h("h4", {}, loi ? "Lỗi" : "Kết quả"), typeof b.ket_qua === "object" ? veThamSo(b.ket_qua) : h("pre", { tabindex: "0" }, b.ket_qua || "Không có gì trả về.")]), ...(mayLam ? [h("details", { class: "viec-xong" }, h("summary", {}, bieu("mui_ten", 16), "Xem lệnh máy"), veThamSo(b.tham_so))] : [])]));
  el.ontoggle = () => { if (el.open) veThan(); }; // việc dài có cả nghìn bước: ruột bước nào thì mở ra mới vẽ
  if (el.open) veThan();
  return el;
}

const XU_LY = { dong_y: "Đã đồng ý", khong: "Đã từ chối", het_han: "Chưa ai bấm nên Zero chưa làm" };

const xuLy = (t) => (t.gui && t.trang_thai === "dong_y" ? "Đã bấm Gửi" : XU_LY[t.trang_thai]);
const conBam = (t) => t.trang_thai === "cho" || t.trang_thai === "cho_muon";

// Điều phần canh muốn người bấm biết. Dòng đáng lo đứng trên lời sẽ gửi, có dấu; dòng để yên tâm thì nằm dưới hàng nút, không chen giữa người đọc và lá thư
const LO = /^(LƯU Ý|.*KHÔNG THẤY)/;
const veDong = (d, nhan) => {
  const ai = Object.entries(nhan).find(([, x]) => d.startsWith(x.hien + ":") || d.includes(`(${x.hien}): `)); // dòng nói về một người thì đổi được mức của họ ngay đây
  return h("li", {}, d.replace(/^LƯU Ý: (.)/, (_, c) => c.toUpperCase()), ai && [" ", nut("Mức gửi", async () => {
    try { const co = (await lay("/nguoi-quen?ung=" + encodeURIComponent(ai[1].ung))).find((x) => x.khoa === ai[0]), k = (await lay("/ket-noi")).find((x) => x.ma === ai[1].ung); moNguoi(co || { ...ai[1], khoa: ai[0], ten: ai[1].ten || ai[1].hien, hien: ai[1].ten ? ai[1].hien : "", ten_ung: k?.ten || "ứng dụng này", muc: "" }); } catch (e) { baoLoi(e); }
  }, { kieu: "nut-chu", "aria-label": "Mức gửi cho " + (ai[1].ten || ai[1].hien) })]);
};
const veCanCu = (chu, nhan = {}) => {
  const ds = (chu || "").split("\n").filter(Boolean), lo = ds.filter((d) => LO.test(d)), yen = ds.filter((d) => !LO.test(d) && !/^Nên xem kỹ/.test(d));
  return { lo: lo.length > 0 && h("div", { class: "the-lo" }, h("strong", {}, `Trước khi bấm, ${anh()} nên biết`), h("ul", { "aria-label": "Nên biết trước khi bấm" }, lo.map((d) => veDong(d, nhan)))),
    yen: yen.length > 0 && h("ul", { class: "the-can-cu", "aria-label": "Zero đã soát" }, yen.map((d) => veDong(d, nhan))) };
};

// Thư đi rồi không rút lại được: phải thấy cả đầu thẻ (điều nên biết, người nhận) lẫn cuối thư thì nút chính mới là Gửi. Trước đó nút là "Xem hết thư", bấm là cuộn tới phần chưa thấy
function doiDocHet(the, cuoi, hang, xong) {
  let dau = false, het = false;
  const xem = () => {
    const n = hang.getBoundingClientRect();
    if (!the.isConnected || !n.height || [...the.querySelectorAll("textarea")].some((o) => o.scrollHeight > o.clientHeight + 4)) return; // ô chữ chưa kịp nới đủ cao thì thẻ còn ngắn, đo lúc này là nhầm
    dau ||= the.getBoundingClientRect().top >= 40; het ||= cuoi.getBoundingClientRect().bottom <= n.top + 6;
    if (dau && het) { thoi(); xong(); }
  };
  const doi = new ResizeObserver(xem), thoi = () => { doi.disconnect(); removeEventListener("scroll", xem, true); };
  doi.observe(the); addEventListener("scroll", xem, true);
  return () => (dau ? cuoi.scrollIntoView({ block: "center", behavior: "smooth" }) : the.scrollIntoView({ block: "start", behavior: "smooth" }));
}

// coLuon: nơi gọi nhận được lời "từ giờ thôi hỏi việc này" (đối số thứ ba của traLoi)
export function veThe(t, traLoi, { coLuon } = {}) {
  if (!conBam(t)) {
    return h("details", { class: "buoc the-xong" }, h("summary", {}, bieu(t.trang_thai === "dong_y" ? "xong" : "dong", 14),
      h("span", { class: "buoc-nhan", title: tenMay(t.cong_cu) }, `${XU_LY[t.trang_thai]}: ${t.nhan}`), bieu("mui_ten", 14)), h("div", { class: "buoc-than" }, veThamSo(t.tham_so)));
  }
  const gui = oLoiGui(t, tenO, veThamSo, () => { nutCo.disabled = !gui.du(); }), CO = gui ? "Gửi" : "Đồng ý";
  const bam = (dongY, luon) => async () => {
    khoa(true);
    if (dongY) nutCo.replaceChildren(bieu("xong", 16), gui ? "Đang gửi" : "Đã đồng ý");
    try { await traLoi(dongY && gui ? { ...t, tham_so: gui.sau(), sua: gui.lay() } : t, dongY, luon); quenLoiSua(t.ma); } catch (e) { khoa(false); nutCo.replaceChildren(CO); baoLoi(e); }
  };
  let doc = !gui, toi;
  const nutCo = nut(doc ? CO : "Xem hết thư", () => (doc ? bam(true)() : toi()), { kieu: "nut-xac-nhan nut-dong-y" }), nutKhong = nut("Không", bam(false)), nutLuon = coLuon && t.luon === "duoc" && laQuanLy() && nut("Luôn đồng ý việc này", bam(true, true), { kieu: "nut-luon" });
  const khoa = (k) => { nutCo.disabled = nutKhong.disabled = k; if (nutLuon) nutLuon.disabled = k; gui?.khoa(k); };
  const { lo, yen } = veCanCu(t.can_cu, t.nhan_ai), cuoi = h("span", { class: "the-cuoi", "aria-hidden": "true" }), hang = h("div", { class: "hang the-nut" }, nutCo, nutLuon, nutKhong);
  const the = h("section", { class: "the-hoi", "aria-label": "Zero hỏi trước khi làm", "data-the": t.ma },
    h("div", { class: "the-dau" }, bieu("hoi", 20), h("strong", { title: tenMay(t.cong_cu) }, gui?.ten || t.nhan)),
    t.trang_thai === "cho_muon" && h("p", { class: "the-muon" }, `Chưa làm. Bấm được tới ${ngayGio(+new Date(t.luc) + 864e5)}.`),
    lo,
    ...(t.cong_cu === "Bash" ? [h("p", { class: "nho" }, "Đồng ý là cho làm đúng một lần này."), h("details", { class: "viec-xong" }, h("summary", {}, bieu("mui_ten", 16), "Xem lệnh máy"), veThamSo(t.tham_so))]
      : gui ? [gui.el, cuoi] : [h("p", { class: "nho" }, "Đồng ý thì Zero làm đúng việc này:"), veSapLam(t.tham_so)]), hang, yen, t.luon === "luon_hoi" && h("p", { class: "nho" }, "Việc này lần nào cũng hỏi."));
  if (gui) toi = doiDocHet(the, cuoi, hang, () => { doc = true; if (!nutCo.disabled || !gui.du()) nutCo.replaceChildren(CO); });
  return the;
}

// Đoạn dán dài đi trong câu như một khối có rào: hiện gọn thành thẻ, bấm mới mở ra
const RAO_DAI = /(^|\n\n)(`{3,})\n([\s\S]*?)\n\2(?=\n\n|$)/g;
function veChuNguoi(chu) {
  const ra = [];
  let cuoi = 0;
  for (const m of chu.matchAll(RAO_DAI)) {
    if (m[3].length < 600 && m[3].split("\n").length < 12) continue;
    ra.push(chu.slice(cuoi, m.index).trim(), h("details", { class: "doan-dan" }, h("summary", {}, bieu("chep", 15), h("span", {}, m[3].trim().split("\n")[0]), h("small", {}, `${m[3].length.toLocaleString("vi-VN")} chữ`)), h("pre", { tabindex: "0" }, m[3])));
    cuoi = m.index + m[0].length;
  }
  return [...ra, chu.slice(cuoi).trim()].filter(Boolean);
}

const TEN_LENH = { plan: "ke-hoach", goal: "muc-tieu" }; // tên người dùng thấy, khi khác mã nằm trong sổ

// Câu có nhiều bản, vì đã sửa hay đã trả lời lại: "‹ 2/2 ›", lật thì mọi tin sau nó đổi theo. tin.ban là mã tin đứng đầu của từng bản. Cuộc của người khác trong dự án thì chỉ họ lật được
NET.trai = "m15 18-6-6 6-6"; NET.phai = "m9 18 6-6-6-6";
function veBan(tin, khung) {
  const ds = tin.ban || [], i = ds.indexOf(tin.ma);
  if (i < 0 || !khung?.latBan || !khung.cuaToi()) return null;
  const sang = (d, hinh, nhan) => nutHinh(hinh, nhan, () => khung.latBan(tin, ds[i + d], d), { class: "nho-hinh", disabled: !ds[i + d], "data-sang": d });
  return h("span", { class: "tin-ban", role: "group", "aria-label": `Bản ${i + 1} trên ${ds.length}` }, sang(-1, "trai", "Bản trước"), h("span", { "aria-hidden": "true" }, `${i + 1}/${ds.length}`), sang(1, "phai", "Bản sau"));
}

// khung: {suaCau(tin, el), latBan(tin, mã, hướng), cuaToi()}, trống ở trang chỉ xem
export function veTinNguoi(tin, khung) {
  const ai = tin.nguoi && h("p", { class: "tin-ai" }, tin.nguoi);
  const chu = h("div", { class: "bong-nguoi" }, tin.lenh && h("span", { class: "tin-lenh" }, "/" + (TEN_LENH[tin.lenh] || tin.lenh)), h("div", { class: "van-tho" }, veChuNguoi(tin.chu || "")));
  const chep = nutHinh("chep", "Sao chép", () => chepChu(tin.chu, chep), { class: "nho-hinh nut-chep" });
  return h("article", { class: "tin nguoi" + (tin.noi ? " noi-vao" : ""), "aria-label": "Tin của " + (tin.nguoi || anh()) }, ai,
    tin.theo_lich && h("p", { class: "tin-lich" }, bieu("viec", 14), `Việc theo lịch, hẹn ${ngayGio(tin.theo_lich.hen)}${tin.theo_lich.tre ? ", chạy trễ" : ""}`),
    tin.trich && h("blockquote", { class: "tin-trich", title: tin.trich }, tin.trich.replace(/\s+/g, " ")), tin.tep?.length ? h("div", { class: "tep-gui" }, tin.tep.map((d) => (laAnh(d) ? anhTep(d) : nutTep(d)))) : null,
    tin.chu && chu, h("div", { class: "tin-nut" }, h("time", {}, ngayGio(tin.luc)), tin.noi && h("span", { class: "nho" }, "Nối vào câu đang làm"), tin.chu && chep, khung?.suaCau && tin.ma && !tin.noi && !tin.theo_lich && nutHinh("sua", "Sửa và hỏi lại", (e) => khung.suaCau(tin, e.currentTarget.closest(".tin")), { class: "nho-hinh" }), veBan(tin, khung)));
}

// ---------- cảm xúc: "Chưa tốt" và "Sai" thì mở luôn ô sửa để Zero học ----------
export const CAM_XUC = { dung_y: ["\u{1F44D}", "Đúng ý"], thich: ["\u2764\uFE0F", "Thích"], vui: ["\u{1F604}", "Vui"], bat_ngo: ["\u{1F62E}", "Bất ngờ"], chua_tot: ["\u{1F615}", "Chưa tốt"], sai: ["\u{1F44E}", "Sai"] };
// Dưới câu trả lời chỉ còn những nút hay dùng, còn lại nằm sau ba chấm. Thả cảm xúc rồi thì mặt đó hiện ra ngoài, bấm vào cũng mở bảng này.
function nutBaCham(tin, khung, canSua, nutThem) {
  let m = null;
  const mat = h("button", { type: "button", class: "nut-chu cam-xuc", "aria-haspopup": "menu", onclick: () => mo(mat) }), cham = nutHinh("ba_cham", "Việc khác với câu này", () => mo(cham), { class: "nho-hinh", "aria-haspopup": "menu" });
  const viec = nutThem.filter((e) => e.matches("button")), phu = nutThem.filter((e) => !e.matches("button")), dong = () => m?.hidePopover(); // nút của các mảng giữ nguyên qua mỗi lần mở, vì nút Đọc to nhớ mình đang đọc
  viec.forEach((b) => { b.setAttribute("role", "menuitem"); b.addEventListener("click", dong); });
  const veMat = () => { const c = CAM_XUC[tin.cam_xuc]; mat.hidden = !c; mat.replaceChildren(c ? h("span", {}, c[0]) : ""); mat.title = c ? "Đã thả: " + c[1] : ""; mat.setAttribute("aria-label", mat.title || "Thả cảm xúc"); };
  async function chon(k) {
    const cu = tin.cam_xuc;
    tin.cam_xuc = cu === k ? "" : k; veMat();
    try { await goi("POST", `/tin/${tin.ma}/cam-xuc`, { ten: tin.cam_xuc }); } catch (e) { tin.cam_xuc = cu; veMat(); return baoLoi(e); }
    if (["chua_tot", "sai"].includes(tin.cam_xuc)) canSua();
  }
  async function ghim() {
    dong();
    try { await goi("POST", `/tin/${tin.ma}/ghim`, { bat: !tin.ghim }); } catch (e) { return baoLoi(e); }
    tin.ghim = !tin.ghim; khung.doiGhim?.(tin);
  }
  function mo(neo) {
    const o = m = h("div", { class: "tin-don", popover: "auto", role: "menu", "aria-label": "Việc khác với câu này" },
      h("div", { class: "td-cx" }, Object.entries(CAM_XUC).map(([k, [hinh, ten]]) => h("button", { type: "button", role: "menuitemradio", "aria-checked": String(tin.cam_xuc === k), title: ten, "aria-label": ten, onclick: () => { dong(); chon(k); } }, hinh))),
      h("button", { type: "button", role: "menuitem", class: "nut-chu", onclick: ghim }, bieu("cam", 16), tin.ghim ? "Bỏ ghim" : "Ghim câu trả lời này"), viec, h("p", { class: "td-phu" }, phu, h("span", {}, [ngayGio(tin.luc), baoLau(tin.ms)].filter(Boolean).join(" · "))));
    o.addEventListener("toggle", (e) => { if (e.newState === "closed") { if (m === o) m = null; boSau(o); } });
    o.addEventListener("keydown", (e) => {
      const muc = [...o.querySelectorAll("button")], i = muc.indexOf(document.activeElement), d = { ArrowDown: 1, ArrowRight: 1, ArrowUp: -1, ArrowLeft: -1 }[e.key], toi = e.key === "Home" ? 0 : e.key === "End" ? muc.length - 1 : d ? (i + d + muc.length) % muc.length : -1;
      if (toi >= 0) { e.preventDefault(); muc[toi].focus(); }
    });
    document.body.append(o); o.showPopover();
    const b = neo.getBoundingClientRect(), len = b.bottom + o.offsetHeight + 8 > innerHeight;
    o.style.left = Math.max(8, Math.min(b.left, innerWidth - o.offsetWidth - 8)) + "px"; o.style.top = (len ? Math.max(8, b.top - o.offsetHeight - 6) : b.bottom + 6) + "px";
    o.querySelector("button").focus();
  }
  veMat();
  return [mat, cham];
}

// Zero tự soát trước khi giao ("soát" là tên duy nhất người dùng thấy cho việc này): dấu nhỏ ở chân tin, bấm vào xem đã nghi gì, sửa gì.
const DANG_KIEM = { dang: "Đang soát lại", viet_lai: "Đang sửa chỗ chưa đúng", lam_not: "Đang làm nốt phần còn thiếu" };
const DAU_KIEM = { dat: "Đã soát", da_sua: "Đã soát và sửa", con_nghi: "Chưa chắc", bo_qua: "Chưa soát xong" };
// Gạch chân các cụm trong bài mà không đụng vào chữ, nên chữ đang bôi không mất. Trình duyệt chưa có CSS.highlights thì thôi
function toCum(o, cum, ten = "dang-soat") {
  const ds = cum?.length ? cum.flatMap((c) => timCum(o, c)) : [];
  if (window.CSS?.highlights) ds.length ? CSS.highlights.set(ten, new Highlight(...ds)) : CSS.highlights.delete(ten);
  return ds.length;
}
// Cụm chép từ markdown, còn trên trang thì dấu đậm, dấu ô bảng đã mất và chữ nằm rải ở nhiều nút: so bằng chữ và số, bỏ qua dấu cách và dấu định dạng
const BO = /[\s*_`#>|~\\]/, bo = (c) => [...c.replace(/^\s*(?:[-+•*]|\d{1,3}[.)])\s+/gm, "").replace(/!?\[([^\]\n]*)\]\([^)\n]*\)/g, "$1").replace(/\[\[([^\]\n|]*)(?:\|([^\]\n]*))?\]\]/g, (_, a, b) => b || a)].filter((x) => !BO.test(x)).join("");
function timCum(o, c) {
  const cho = [], ds = [], can = bo(c);
  if (!can) return ds;
  let chu = "";
  for (const w = document.createTreeWalker(o, NodeFilter.SHOW_TEXT); w.nextNode();) for (let i = 0; i < w.currentNode.data.length; i++) if (!BO.test(w.currentNode.data[i])) { chu += w.currentNode.data[i]; cho.push([w.currentNode, i]); }
  for (let i = chu.indexOf(can); i >= 0; i = chu.indexOf(can, i + can.length)) {
    if (/\d/.test(can[0]) && /[\d.,]/.test(chu[i - 1] || "") && cho[i - 1][0] === cho[i][0] && cho[i - 1][1] === cho[i][1] - 1) continue; // "870" không phải phần đuôi của "1870"
    const [a, x] = cho[i], [b, y] = cho[i + can.length - 1], r = new Range(); r.setStart(a, x); r.setEnd(b, y + 1); ds.push(r);
  }
  return ds;
}
// Trong một chỗ sửa dài, chỉ những câu thật sự đổi
const cauDoi = ({ cu, moi }) => { const tach = (c) => c.split(/(?<=[.!?:])\s+|\n+/).filter((x) => x.trim()), co = new Set(tach(cu)); return tach(moi).filter((x) => !co.has(x)); };
// Một chỗ đã sửa: bỏ phần đầu, phần cuối giống nhau để thấy đúng chữ đã đổi
function veSua({ cu, moi }) {
  const a = cu.split(/\s+/), b = moi.split(/\s+/);
  let d = 0, c = 0;
  while (d < a.length && d < b.length && a[d] === b[d]) d++;
  while (c < a.length - d && c < b.length - d && a.at(-1 - c) === b.at(-1 - c)) c++;
  const quanh = (x) => x.join(" ").replace(/\*\*|\|/g, ""), giua = (x) => quanh(x.slice(d, x.length - c));
  return h("li", {}, d > 0 && quanh((d > 6 ? ["…"] : []).concat(a.slice(Math.max(0, d - 6), d))) + " ", giua(a) && h("del", {}, giua(a)), " ", giua(b) && h("ins", {}, giua(b)), c > 0 && " " + quanh(a.slice(a.length - c, a.length - c + 6).concat(c > 6 ? ["…"] : [])));
}
const LOI_KIEM = {
  dat: (k) => (k.dieu.length ? "Zero nghi mấy chỗ dưới đây, một model khác đối chiếu lại với các bước đã chạy thì thấy đúng." : "Một model khác đã đối chiếu câu trả lời với các bước đã chạy, không thấy chỗ sai."),
  da_sua: (k) => (k.sua?.length ? "Zero soát lại thấy chưa khớp nên đã sửa đúng chỗ đó, phần còn lại giữ nguyên." : "Bản đầu có chỗ sai. Zero đã viết lại một lần, không làm lại việc nào."),
  con_nghi: (k) => (k.dung ? `${Anh()} bấm Dừng lúc Zero đang sửa chỗ chưa chắc này.` : "Zero đã xem lại mà vẫn thấy chỗ chưa chắc."),
  bo_qua: (k) => (k.dung ? `${Anh()} bấm Dừng lúc Zero đang soát lại. Câu trả lời đã viết xong và giữ nguyên.` : "Lượt soát bị dừng hoặc quá lâu nên chưa xong. Câu trả lời giữ nguyên như lúc đầu."),
};
const canNoi = (k) => k.ket_qua === "con_nghi" || (k.ket_qua === "bo_qua" && k.dieu.length > 0); // code đã nghi mà chưa ai soát lại thì cũng phải nói
const loiNghi = (k) => (k.dieu.findLast((d) => d.loai === "model") || k.dieu.at(-1))?.chi_tiet;

function veKiem(k) {
  const truoc = k.truoc && h("div", { class: "van-ban" });
  if (truoc) veVao(truoc, k.truoc);
  const dieu = canNoi(k) ? k.dieu.filter((d) => d.chi_tiet !== loiNghi(k)) : k.dieu; // điều chính đã hiện ngay trên câu trả lời
  return h("div", { class: "kiem-than" }, h("p", {}, LOI_KIEM[k.ket_qua](k)), k.sua?.length > 0 && h("ul", { class: "cho-sua" }, k.sua.map(veSua)), dieu.length > 0 && h("ul", {}, dieu.map((d) => h("li", {}, d.chi_tiet))),
    truoc && h("details", {}, h("summary", {}, bieu("mui_ten", 14), "Xem bản đầu"), truoc), k.ms > 1500 && h("p", { class: "nho" }, `Soát mất ${baoLau(k.ms)}.`));
}

// Hết lượt, hay hãng đang hỏng: nói đúng thứ nào hết, mấy giờ có lại, và lối đi tiếp ngay. n: khuôn của `phieu_nghi` ở máy chủ.
// phu(còn đợi hay không): câu nói thêm. nhanDoi: chữ trên nút đổi model. bam(mã model, trống là model cũ): việc của hai nút, trống là chỉ để đọc
function veNghi(n, { phu, nhanDoi, nhanLai, bam }) {
  const nay = Date.now(), luc = n.co_lai ? +new Date(n.co_lai) : 0, conCho = luc > nay;
  const dau = n.ly_do !== "hết lượt" ? n.cau : conCho ? `${n.ten} hết lượt tới ${ngayGio(n.co_lai)}` : luc ? `${n.ten} đã có lượt lại` : `${n.ten} đã hết lượt`;
  const lam = (ma, chu) => async (e) => {
    const b = e.currentTarget, cac = [...el.querySelectorAll(".hang .nut")], cu = [...b.childNodes];
    cac.forEach((x) => { x.disabled = true; }); b.replaceChildren(h("span", { class: "xoay" }), chu);
    try { await bam(ma); } catch (x) { cac.forEach((y) => { y.disabled = false; }); b.replaceChildren(...cu); baoLoi(x); }
  };
  const doi = bam && n.doi && (conCho || !luc) && nut(`${nhanDoi} ${n.doi.ten}`, lam(n.doi.ma, `Đang chuyển sang ${n.doi.ten}`), { kieu: "nut-xac-nhan" });
  const el = h("section", { class: "nghi-may", role: "status" }, bieu("dong_ho", 18), h("div", { class: "bao-than" }, h("strong", {}, dau + "."), h("p", { class: "nho" }, phu(conCho)),
    bam && h("div", { class: "hang" }, doi, nut(nhanLai, lam("", "Đang thử lại"), { bt: "thu_lai", kieu: doi || conCho ? "" : "nut-xac-nhan" })),
    n.goc && h("details", {}, h("summary", { class: "nut-chu" }, bieu("mui_ten", 14), "Xem lời Claude báo"), h("p", { class: "nghi-goc", lang: "en" }, n.goc))));
  if (conCho) setTimeout(() => el.parentNode && el.replaceWith(veNghi(n, { phu, nhanDoi, nhanLai, bam })), Math.min(luc, new Date(nay).setHours(24, 0, 0, 0)) - nay + 500); // tới giờ, hay qua nửa đêm thì "sáng mai" thành "sáng nay"
  return el;
}

// Việc dài làm theo mục: một thanh tiến độ cho cả việc, mở ra xem từng mục.
const MUC = { xong: ["xong", "Xong"], bo: ["canh_bao", "Bỏ qua"], cho: ["lich", "Chưa làm"] };
// Người dùng đi đâu đó rồi quay lại: một dòng kể việc đã làm thêm được gì từ lúc đó. Mỗi máy nhớ lần cuối nó thấy thẻ này (`luc` là giờ mục xong gần nhất, do máy chủ ghi).
function taoTuLucDi(tep) { // tep: các tệp đã ra tới giờ. null: người chỉ đọc, không kể
  const o = h("p", { class: "dai-tu", role: "status", hidden: true });
  let d, di = true; // di: vừa đi về, chưa so với lần trước
  const khoa = () => "zero.dai." + d.ma;
  const ke = (ds) => ds.slice(0, 2).join(", ") + (ds.length > 2 ? ` và ${ds.length - 2} ${ds.nhom} nữa` : "");
  async function so() {
    if (!tep || !d) return;
    if (document.hidden || !the?.offsetWidth) { di = true; return; } // đang ở thẻ khác, cuộc khác, trang khác
    const cu = JSON.parse(localStorage.getItem(khoa()) || "null"), nay = tep(), ve = di;
    di = false;
    d.trang_thai === "xong" ? localStorage.removeItem(khoa()) : localStorage.setItem(khoa(), JSON.stringify({ luc: d.luc, tep: nay }));
    if (!ve) return;
    const tepMoi = cu ? nay.filter((x) => !cu.tep.includes(x)) : [];
    let muc = [];
    if (cu && d.luc > cu.luc) try { muc = (await lay(`/viec-dai/${d.ma}/muc`)).filter((m) => m.luc > cu.luc); } catch { return; }
    const xong = muc.filter((m) => m.trang_thai === "xong").map((m) => m.ten), bo = muc.length - xong.length;
    const cau = [xong.length && `xong ${xong.length} mục (${ke(Object.assign(xong, { nhom: "mục" }))})`, bo && `bỏ qua ${bo} mục`, tepMoi.length && `ra ${tepMoi.length} tệp (${ke(Object.assign(tepMoi.map((x) => x.split("/").pop()), { nhom: "tệp" }))})`].filter(Boolean);
    o.hidden = !cau.length; o.replaceChildren(...(cau.length ? [h("strong", {}, `Từ lúc ${anh()} đi: `), cau.join(", ") + "."] : []));
  }
  let the = null;
  const doi = () => { if (!o.isConnected) document.removeEventListener("visibilitychange", doi); so(); };
  // Cuộc đã mở thì được cất rồi gắn lại nguyên thẻ cũ: bề rộng về 0 là vừa đi, có lại là vừa về
  const nhin = new ResizeObserver(() => { if (the.offsetWidth) document.addEventListener("visibilitychange", doi); so(); });
  return { el: o, gan(e) { the = e; nhin.observe(e); }, ve(moi) { d = moi; requestAnimationFrame(so); } }; // đợi các thẻ tệp vẽ xong
}

function taoDai(bam, tep) { // bam: như của veNghi
  const ten = h("strong", {}), dem = h("span", { class: "nho" }), thanh = h("progress", {}), cho = h("div", { class: "nho" }), ds = h("ul", { class: "ds-muc", tabindex: "0", "aria-label": "Các mục" });
  let d, choCu = null;
  const docMuc = async () => {
    try {
      ds.replaceChildren(...(await lay(`/viec-dai/${d.ma}/muc`)).map((m) => h("li", { class: m.trang_thai }, bieu(MUC[m.trang_thai][0], 14),
        h("span", {}, m.ten, h("span", { class: "an-mat" }, `, ${MUC[m.trang_thai][1]}`), m.ket_qua && h("span", { class: "nho" }, m.ket_qua)))));
    } catch (e) { ds.replaceChildren(h("li", {}, e.message)); }
  };
  const mo = h("details", { ontoggle: () => { if (mo.open) docMuc(); } }, h("summary", { class: "nut-chu" }, bieu("mui_ten", 14), "Xem từng mục"), ds), tuDi = taoTuLucDi(tep);
  const el = h("section", { class: "viec-dai", "aria-label": "Tiến độ" }, h("div", { class: "dai-dau" }, ten, dem), thanh, tuDi.el, cho, mo);
  tuDi.gan(el);
  return { el, ve(moi) {
    d = moi;
    const bo = d.bo.length, xong = d.xong + (d.ghi || 0), choNay = JSON.stringify(d.nghi || d.cho);
    ten.textContent = d.ten;
    dem.textContent = `${xong} trên ${d.tong} mục` + (bo ? `, bỏ qua ${bo}` : "");
    thanh.max = d.tong; thanh.value = xong + bo; thanh.setAttribute("aria-label", dem.textContent);
    if (choNay !== choCu) { // đang đợi mà vẽ lại thì phần xem thêm đang mở bị gập
      choCu = choNay; cho.hidden = !d.cho;
      cho.replaceChildren(d.nghi ? veNghi(d.nghi, { nhanDoi: "Làm tiếp ngay bằng", nhanLai: "Thử lại ngay", bam,
        phu: () => [`Zero tự ${d.nghi.co_lai ? "làm tiếp" : "thử lại"} lúc ${ngayGio(d.nghi.tiep)}, ${xong ? `${xong} mục đã xong giữ nguyên` : "không mất gì"}.`, bam && d.nghi.doi && `Muốn xong sớm thì để ${d.nghi.doi.ten} làm nốt, chỉ riêng việc này đổi model.`].filter(Boolean).join(" ") }) : d.cho);
    }
    el.classList.toggle("dung", d.trang_thai === "dung");
    if (mo.open) docMuc();
    tuDi.ve(d);
  } };
}

const NGHI_LAI = 5000, LAU = 12, CHUA_DAP = 30, QUA_LAU = 60, DOC = 10_000; // mili giây chữ đứng yên thì là đang nghĩ tiếp; giây im hẳn thì nói thêm một câu; giây im thì nói đúng đang đợi gì; đọc cho trình đọc màn hình thưa nhất chừng này mili giây một lần
const CHAM = 240, NHANH = 420, KIP = 3.5; // chữ chảy: ít nhất, nhiều nhất bao nhiêu ký tự mỗi giây; tụt sau quá thì trong chừng này giây phải kịp

// viec: {sua(tin, dung_la), thuLai(tin), traLoiThe(the, dong_y, luon) trả về việc làm tiếp nếu bấm muộn, boCho(tin), vietTiep(tin), doi(), voi() mã chuyên gia của cuộc, chiXem: chỉ để đọc}. truoc: câu bị cắt ngang mà câu này viết tiếp, vẽ liền thành một bài
export function taoTinZero(tin, the, viec, truoc = null) {
  const oBuoc = h("div", { class: "cac-buoc" }), oThe = h("div", { class: "cac-the" }), oDai = h("div"), oDau = h("div"), oNghi = h("div"), oYc = h("div"), oY = h("ol"), oKhoi = h("div", { class: "tin-khoi" }), oGom = h("details", { class: "gom", hidden: true }, h("summary", {}, h("span"), bieu("mui_ten", 14)), h("div", { class: "gom-than" }, oYc, oY)), oChu = h("div", { class: "van-ban" }), oDuoi = h("div", { class: "tin-duoi" }), oTep = h("div", { class: "cac-tep" });
  const ten = tin.ai?.ten || "Zero", mat = matDau("ranh", tin.ai), oAi = tin.ai && tin.ai.ma !== viec.voi?.() && h("p", { class: "tin-ai" }, mat, ten);
  let lucDoc = -1e9;
  const noi = (chu) => { if (dang() && song() && performance.now() - lucDoc > DOC) { lucDoc = performance.now(); viec.noi?.(chu); } };
  const dongNghi = taoDongNghi((chu) => dangDai() || noi(chu)), theTep = new Map(), cacY = [], vuaBam = new Set(); // vuaBam: thẻ bấm ngay tại đây, để lại một dòng ở đúng chỗ thẻ
  const el = h("article", { class: "tin zero", "aria-label": "Tin của " + ten }, oAi || mat, oGom, oDai, oDau, oBuoc, oThe, oTep, oNghi, oChu, oDuoi, oKhoi), oBan = veBan(tin, viec);
  if (oBan) el.insertBefore(h("div", { class: "hang-ban" }, oBan), oGom);
  const buocEl = new Map(), buocCo = new Map(), theCo = new Map(the.map((t) => [t.ma, t]));
  const noiVao = (chu) => (truoc ? ghep(truoc.chu, chu || "") : chu || "");
  let tho = tin.chu || "", dich = noiVao(tho), hien = dich.length, khung = 0, dongHo = 0, matNoi = false, doiLuot = false, tu = tin.luc, kip = 0, dangKiem = "", chuKiem = "", cumNgo = [], soatRoi = false, nho = tin.bai_hoc || [], lucChu = 0, lucVe = 0, choKet = null, vePha = () => {}; // lucChu: chữ vừa tới lúc nào, 0 là sau đó đã sang việc khác; choKet: câu đã xong ở máy chủ, chữ còn đang chảy nốt
  const soat = () => dang() && !!dich && (dangKiem === "dang" || dangKiem === "viet_lai"); // chữ đã đủ, Zero chỉ còn soát: bài đọc được, chép được như đã xong
  const lucSoat = () => soat() && hien >= dich.length; // bày hàng soát thì đợi chữ chảy hết đã
  const dang = () => tin.trang_thai === "dang", boY = () => dongNghi.het(), song = () => performance.now() > kip; // song: đang diễn ra trước mắt, không phải phát lại lúc mở cuộc

  let dongCuoi = 0, demGiay = null; // lần cuối có gì mới từ máy chủ; nhịp mỗi giây của câu đang chạy
  const doiTheDoi = (t) => t.cong_cu === "doi_model" && !!daiNay, hoiThat = () => [...theCo.values()].some((t) => t.trang_thai === "cho" && !doiTheDoi(t)); // thẻ xin sang máy khác của việc dài không giữ việc lại: việc vẫn tự thử và tự chạy

  const veDau = () => { oDau.replaceChildren(...gop.dauTin.map((f) => f(tin, viec)).filter(Boolean)); oYc.replaceChildren(); veGom(); if (!viec.chiXem) for (const f of gop.khoiTin) { const e = f(tin, viec); if (e && e.parentNode !== oKhoi) oKhoi.append(e); } };

  // Có câu trả lời rồi thì mọi thứ đứng trước nó gập thành MỘT dòng: "Zero nghĩ 39 giây, 2 bước, xong cả 3 phần". Mở ra mới thấy từng phần. Phần nào chưa xong thì vẫn ở ngoài vì đó là điều phải thấy
  let daGom = false, nghiMs = null;
  const oUd = h("span", { class: "gom-ud" }), udCo = new Set(); // logo các ứng dụng đã dùng, đứng ngay ở dòng gập
  function veGom() {
    const phan = tin.mang?.yeu_cau || [], theo = el.querySelector(".cg-theo"), xongHet = phan.length > 0 && phan.every((x) => x.ket === "xong"), yc = el.querySelector(".yeu-cau");
    if (yc) { const vao = daGom && xongHet; if (vao) yc.open = true; if (vao !== oYc.contains(yc)) (vao ? oYc : oDau).append(yc); }
    if (theo && daGom !== oYc.contains(theo)) (daGom ? oYc : oDau).prepend(theo);
    if (daGom !== oGom.contains(oBuoc)) daGom ? oY.before(oBuoc) : oThe.before(oBuoc);
    const loi = dang() || tin.trang_thai === "xong" && !(tin.kiem && canNoi(tin.kiem)) ? 0 : [...buocCo.values()].filter((x) => x.trang_thai === "loi").length, khong = [...buocCo.values()].filter((x) => x.trang_thai === "tu_choi").length, nghi = cacY.length && nghiMs != null;
    oGom.hidden = !daGom || !nghi && !buocEl.size && !oYc.firstChild;
    if (oGom.hidden) return;
    for (const c of cacY.slice(oY.children.length)) oY.append(h("li", {}, c));
    const co = [nghi && `nghĩ ${baoLau(nghiMs)}`, buocEl.size && `${nghi ? "" : "đã làm "}${buocEl.size} bước`, oYc.querySelector(".yeu-cau") && `xong cả ${phan.length} phần`].filter(Boolean);
    oGom.firstChild.firstChild.replaceChildren(`${ten} ${co.join(", ")}`, ...(loi ? [h("em", {}, `, ${loi} bước lỗi`)] : []), khong ? `, ${khong} bước không làm` : "", oUd);
    for (const b of buocCo.values()) { const u = ungDungCua(b.ten); if (u && !udCo.has(u) && udCo.size < 4) { udCo.add(u); oUd.append(hinhTheoTen(u)); } }
  }
  const gom = (co) => { if (daGom !== co) doiCho(oGom, () => { daGom = co; if (!co) oGom.open = false; veGom(); demBuoc(); }); };

  let dai = null, daiNay = null, docDai = [-1, 0]; // docDai: máy đọc đã nói tới mục mấy, lúc nào
  const dangDai = () => dang() && daiNay?.trang_thai === "dang" && daiNay.tong > 0 && [daiNay.xong + (daiNay.ghi || 0) + daiNay.bo.length, daiNay.tong];
  const lamNgay = (model) => goi("POST", `/model/tin/${tin.ma}`, { model });
  const veDai = (d) => { if (!d) return; daiNay = d; if (!dai) { dai = taoDai(viec.chiXem ? null : lamNgay, viec.chiXem ? null : () => [...theTep].filter(([, v]) => !v.el.classList.contains("dang")).map(([d_]) => d_)); oDai.append(dai.el); } dai.ve(d); };

  function themBuoc(b) {
    if (b.ten === "mcp__zero__theo_chuyen_gia" && b.trang_thai !== "loi") return; // dòng "Làm theo cách của" ở trên đã nói
    const cu = buocEl.get(b.ma);
    buocCo.set(b.ma, b);
    const e = veBuoc(b, cu, [...theCo.values()].find((t) => t.buoc === b.ma));
    if (!cu) {
      buocEl.set(b.ma, e); oBuoc.append(e);
      if (dang() && song() && !itDong.matches) e.animate([{ opacity: 0, transform: "translateY(6px)" }, { opacity: 1, transform: "none" }], { duration: 200, easing: RA });
    }
    if (b.tep) veTep(b);
    if (buocEl.size === 2 && !cu) {
      const nutXem = h("button", { type: "button", class: "nut-chu xem-buoc", "aria-expanded": "false", onclick: () => { oBuoc.classList.toggle("thu"); demBuoc(); } }, bieu("mui_ten", 14), h("span"));
      oBuoc.prepend(nutXem);
      oBuoc.classList.add("thu");
    }
    demBuoc(); veGom();
  }
  // Đang làm thì thấy ba bước mới nhất, bấm mới thấy cả dãy
  const demBuoc = () => { const n = oBuoc.querySelector(".xem-buoc"); if (!n) return; const thu = oBuoc.classList.contains("thu"); n.hidden = daGom || buocEl.size < 5; n.setAttribute("aria-expanded", String(!thu)); n.lastChild.textContent = thu ? `Xem cả ${buocEl.size} bước` : `Thu gọn ${buocEl.size} bước`; };
  // ---------- tệp Zero đang làm ra: mỗi tệp một thẻ, sửa nhiều lần vẫn một thẻ ----------
  const theCua = (t) => { if (!theTep.has(t.duong)) { const v = taoTheTep(t.duong, t.moi); theTep.set(t.duong, v); oTep.append(v.el); if (dang() && song() && !itDong.matches) v.el.animate([{ opacity: 0, transform: "scale(0.97)" }, { opacity: 1, transform: "none" }], { duration: 220, easing: RA }); } return theTep.get(t.duong); };
  function veTep(b) {
    if (b.trang_thai === "loi" || b.trang_thai === "tu_choi") { // chưa lần nào ghi được thì không có tệp nào để khoe
      const con = [...buocCo.values()].some((x) => x.ma !== b.ma && x.tep?.duong === b.tep.duong && x.trang_thai === "xong");
      if (!con) { theTep.get(b.tep.duong)?.el.remove(); theTep.delete(b.tep.duong); }
      return;
    }
    const v = theCua(b.tep);
    if (b.trang_thai === "dang") v.dang(); else v.xong({ so: b.tep.so, song: dang() && song(), chiXem: viec.chiXem });
  }
  // Lượt xong mới biết bản trước của tệp nào. Tệp đã có thẻ thì khối "Zero đã sửa" ở dưới không nhắc lại
  function gopTep() {
    const ds = tin.mang?.tep;
    if (!ds?.length) return;
    tin.tep_da_doi = ds;
    for (const x of ds) if (!x.rac) { if (!theTep.has(x.duong)) { const v = taoTheTep(x.duong, !!x.moi); theTep.set(x.duong, v); oTep.append(v.el); } theTep.get(x.duong).xong({ ban: x.ban, tu: x.tu, vao: x.vao, chiXem: viec.chiXem }); } // tệp đổi bằng lệnh máy không có bước ghi riêng, vẫn có thẻ như mọi tệp khác
    tin.mang = { ...tin.mang, tep: ds.filter((x) => x.rac || !theTep.has(x.duong)) };
  }

  // Thẻ đã bấm xong thì nằm luôn trong dòng của bước đó, không hiện hai dòng cho một việc. Vừa đồng ý mà Zero còn đang làm thì để lại một dòng nói vậy.
  const vuaLuon = new Set(); // thẻ vừa bấm Luôn đồng ý: nói lại ngay tại chỗ, vì lời báo nổi trên điện thoại chỉ đủ vài chữ
  // Thẻ quá hạn: nói thật là chưa làm. "Làm lại" bày lại đúng thẻ đó để đọc rồi mới bấm, không tự làm
  const quaHan = (t) => t.trang_thai === "het_han" && !viec.chiXem;
  const veQuaHan = (t) => { const b = nut("Làm lại", async () => { b.disabled = true; try { ra.the(await goi("POST", `/the/${t.ma}/mo-lai`)); const moi = oThe.querySelector(`[data-the="${t.ma}"]`), o = moi?.querySelector("input, textarea"); if (moi && !o) moi.tabIndex = -1; (o || moi)?.focus(); } catch (e) { b.disabled = false; baoLoi(e); } }, { kieu: "nut-chu" }); return h("p", { class: "the-gon" }, bieu("dong_ho", 16), h("span", {}, `Chưa ai bấm nên Zero chưa làm: ${t.nhan}`), b); };
  const veCacThe = () => oThe.replaceChildren(...[...theCo.values()].filter((t) => !(t.cong_cu === "doi_model" && t.trang_thai === "het_han") && (quaHan(t) || conBam(t) || vuaBam.has(t.ma) || vuaLuon.has(t.ma) || dang() && t.trang_thai === "dong_y" || !buocCo.has(t.buoc))).map((t) => quaHan(t) ? veQuaHan(t) : vuaLuon.has(t.ma) && !conBam(t) ? h("p", { class: "the-gon", role: "status" }, bieu("xong", 16), h("span", {}, "Đã đồng ý. Từ giờ Zero tự làm việc này, không hỏi nữa. Đổi lại ở Ứng dụng.")) : dang() && t.trang_thai === "dong_y" ? h("p", { class: "the-gon", role: "status" }, bieu("xong", 16), h("span", {}, `${xuLy(t)}, ${ten} đang làm tiếp`))
    : vuaBam.has(t.ma) && !conBam(t) ? h("p", { class: "the-gon", role: "status" }, bieu(t.trang_thai === "dong_y" ? "xong" : "dong", 16), h("span", {}, `${xuLy(t)}: ${t.nhan}`)) : veThe(t, bamThe, { coLuon: true })));
  async function bamThe(t, dongY, luon) {
    if (luon) vuaLuon.add(t.ma); // ghi trước: máy chủ báo thẻ đổi có khi về trước lời đáp
    let noiTiep;
    try { noiTiep = await viec.traLoiThe(t, dongY, luon); } catch (e) { vuaLuon.delete(t.ma); throw e; }
    if (!dang()) vuaBam.add(t.ma);
    ra.the({ ...t, trang_thai: dongY ? "dong_y" : "khong" });
    noiTiep?.(oThe);
  }

  // Chữ tới theo từng cục, chảy ra đều theo giây: tụt sau thì nhanh lên chứ không đổ ụp. Phần đuôi còn dở đi qua `va` nên dấu thô không lộ.
  const veChu = () => veVao(oChu, dang() || hien < dich.length ? va(dich.slice(0, hien)) : dich);
  function buoc() {
    khung = 0;
    if (hien < dich.length) {
      const con = dich.length - hien, giay = Math.min(0.1, lucVe ? (performance.now() - lucVe) / 1000 : 0.016);
      hien = document.hidden || itDong.matches || !song() ? dich.length : Math.min(dich.length, hien + Math.max(1, Math.round(giay * Math.max(CHAM, Math.min(NHANH, con / 0.5), con / KIP))));
      lucVe = performance.now();
      veChu();
      viec.doi();
    }
    if (hien < dich.length) hen(); else { lucVe = 0; if (soat()) { toCum(oChu, cumNgo); veDuoi(); viec.doi(); } if (choKet) ketThuc(choKet); }
  }
  const hen = () => { if (!khung) khung = document.hidden ? setTimeout(buoc, 60) : requestAnimationFrame(buoc); };
  oChu.addEventListener("pointerdown", () => { if (choKet) { hien = dich.length; veChu(); hen(); } }); // sốt ruột thì bấm vào chữ, phần còn lại hiện hết

  // Đang ở pha nào, đọc từ chính các sự kiện của câu này
  function pha() {
    if (matNoi) return "Mất kết nối, đang nối lại";
    if (daiNay?.nghi) return `${daiNay.nghi.ly_do === "hết lượt" ? "Đang đợi lượt" : "Đang đợi"}, tự làm tiếp lúc ${ngayGio(daiNay.nghi.tiep)}`;
    if (hoiThat()) return `Đang đợi ${anh()} bấm`;
    if (dangKiem && (lucSoat() || !soat())) return chuKiem || DANG_KIEM[dangKiem];
    const vi = !dich && tin.mang?.cho?.vi; if (vi === "hang") return "Đang đợi câu trước xong"; if (vi === "thu_lai") return "Đang gọi lại Claude"; if (vi === "goi" && !cacY.length && !buocCo.size && Date.now() - new Date(tu) > QUA_LAU * 1000) return `Đang đợi ${tin.mang.cho.ten} trả lời`;
    const muc = dangDai(); if (muc && muc[0] < muc[1]) return `Đang làm, xong ${muc[0]} trên ${muc[1]} mục`;
    const b = [...buocCo.values()].findLast((x) => x.trang_thai === "dang");
    return b ? `${ten} đang làm` : `${ten} đang ${choKet || lucChu && performance.now() - lucChu < NGHI_LAI ? "viết" : "nghĩ"}`;
  }

  // Im lâu thì nói đúng điều đang xảy ra, theo dấu máy chủ gửi kèm (`dang_cho` ở luot.py). g: giây từ lúc hỏi
  function loiDoiLau(g) {
    const c = tin.mang?.cho || {}, ten_ = c.ten || "Claude", chuaCo = !dich && !cacY.length && !buocCo.size, im = chuaCo ? g : Math.floor((Date.now() - dongCuoi) / 1000), lau = baoLau(im * 1000); // chưa có gì thì đồng hồ ngay trên câu này đã nói số giây
    if (matNoi || daiNay?.nghi || hoiThat()) return "";
    if (c.vi === "thu_lai") return `Máy chủ Claude đang bận, Zero tự gọi lại lần ${c.lan}${c.toi_da ? ` trên ${c.toi_da}` : ""}.`;
    if (im < QUA_LAU) return chuaCo && g >= CHUA_DAP && (c.vi || "goi") === "goi" ? `${ten_} chưa đáp, đợi thêm chút nữa nhé. Xong ${ten} báo ngay ở đây.` : chuaCo && g >= LAU && c.vi !== "hang" ? `Câu này cần nghĩ kỹ. Cứ làm việc khác, xong ${ten} báo ngay ở đây.` : "";
    if (c.vi === "hang") return "Zero còn đang làm câu trước trong cuộc này, xong là tới câu này.";
    if ([...buocCo.values()].some((x) => x.trang_thai === "dang")) return `Bước này vẫn đang chạy, ${lau} rồi chưa có gì mới.`;
    if (!chuaCo) return `${ten_} chưa gửi thêm gì, đã đợi ${lau}.`;
    return c.vi === "nghi" ? `${ten_} vẫn đang nghĩ, chưa viết ra chữ nào. Cứ làm việc khác, xong ${ten} báo ngay ở đây.` : `Đã hỏi mà ${ten_} chưa đáp gì, có thể bên đó đang chậm.`;
  }

  const nutChep = () => { const b = nutHinh("chep", "Sao chép", () => chepChu(dich, b), { class: "nho-hinh nut-chep" }); return b; };
  const nutVietTiep = () => { const b = nut("Viết tiếp", async () => { b.disabled = true; try { await viec.vietTiep(tin); } catch (e) { baoLoi(e); } b.disabled = false; }, { bt: "xuong" }); return b; };
  const veMat = () => { // chỉ vẽ lại khi nét mặt đổi
    const song_ = dang() && !doiLuot && !lucSoat() && !daiNay?.nghi, tam = !song_ ? "ranh" : hoiThat() ? "can" : [...buocCo.values()].some((x) => x.trang_thai === "dang") ? "lam" : "nghi";
    el.classList.toggle("song", song_);
    if (mat.dataset.tam !== tam) { mat.dataset.tam = tam; mat.replaceChildren(...matDau(tam, tin.ai).childNodes); }
  };
  const chayDongHo = () => { clearInterval(dongHo); demGiay(); dongHo = setInterval(() => (el.isConnected ? demGiay() : clearInterval(dongHo)), 1000); }; // rời trang thì nghỉ, quay lại có `nhip` bật tiếp
  function veDuoi() {
    clearInterval(dongHo); vePha = () => {}; demGiay = null; veMat();
    const k = !dang() && tin.kiem;
    oNghi.replaceChildren(...(k && canNoi(k) ? [h("p", { class: "con-nghi", role: "note" }, bieu("canh_bao", 16), h("span", {}, h("strong", {}, "Zero chưa chắc chỗ này: "), loiNghi(k)))] : []));
    const con = [];
    if (dang() && doiLuot) {
      con.push(h("div", { class: "dang-chay" }, "Làm ngay sau câu trên", nut("Bỏ câu này", () => viec.boCho(tin), { kieu: "nut-chu" })));
    } else if (lucSoat()) {
      const oPha = h("span", { class: "pha" }, pha()), thoi = nut("Thôi soát", async () => { thoi.disabled = true; try { await goi("POST", `/tin/${tin.ma}/dung`); } catch (e) { thoi.disabled = false; baoLoi(e); } }, { kieu: "nut-chu", title: "Giữ nguyên câu trả lời như đang có" });
      vePha = () => { const p = pha(); if (oPha.textContent !== p) oPha.textContent = p; };
      con.push(...nho.map(dongNho), h("div", { class: "hang-soat" }, nutChep(), h("div", { class: "dang-chay" }, oPha), !viec.chiXem && thoi));
    } else if (dang()) {
      const oPha = h("span", { class: "pha" }), lau = h("span", { class: "nho" }), oCau = h("span"), dungLau = !viec.chiXem && nut("Dừng", async () => { dungLau.disabled = true; try { await goi("POST", `/tin/${tin.ma}/dung`); } catch (e) { dungLau.disabled = false; baoLoi(e); } }, { kieu: "nut-chu" }), cauLau = h("p", { class: "nho cau-lau", hidden: true }, oCau, dungLau);
      const daGiay = () => Math.floor((Date.now() - new Date(tu)) / 1000), veCau = () => { const c = loiDoiLau(daGiay()); cauLau.hidden = !c; if (oCau.textContent !== c) oCau.textContent = c; if (dungLau) dungLau.hidden = !c || c.startsWith("Câu này cần"); };
      vePha = () => { const p = pha(); if (oPha.textContent !== p) oPha.textContent = p; const b = [...buocCo.values()].findLast((x) => x.trang_thai === "dang"); veMat(); veCau(); };
      const dem = () => { const g = daGiay(); lau.textContent = g >= 5 && !daiNay?.nghi ? baoLau(g * 1000) : ""; vePha();
        const muc = dangDai(), nay = performance.now(); // việc dài: máy đọc nói tiến độ, mỗi mười mục hay mỗi phút, không đọc đồng hồ và không đọc từng mục
        if (muc) { if (song() && (Math.floor(muc[0] / 10) !== Math.floor(docDai[0] / 10) || nay - docDai[1] > 60_000)) { docDai = [muc[0], nay]; viec.noi?.(`${daiNay.ten}, xong ${muc[0]} trên ${muc[1]} mục`); } }
        else if (g >= 10) noi([[...buocCo.values()].findLast((x) => x.trang_thai === "dang")?.nhan || oPha.textContent, lau.textContent].join(", ")); };
      demGiay = dem; chayDongHo();
      const doi = !viec.chiXem && daiNay?.nghi?.doi, nutDoi = doi && nut(`Làm ngay bằng ${doi.ten}`, async () => { nutDoi.disabled = true; try { await lamNgay(doi.ma); } catch (e) { nutDoi.disabled = false; baoLoi(e); } }, { kieu: "nut-chu lam-ngay" }); // việc đã ghi nhiều tệp thì thẻ tiến độ nằm khuất phía trên, chỗ này mới là chỗ mắt tới
      con.push(h("div", { class: "dang-chay" }, oPha, lau, nutDoi), dongNghi.el, cauLau, ...nho.map(dongNho));
    } else {
      const nghi = tin.trang_thai === "loi" && tin.mang?.nghi_may;
      if (nghi) con.push(veNghi(nghi, { nhanDoi: "Trả lời bằng", nhanLai: tin.dai ? "Làm tiếp" : "Thử lại", bam: tin.da_lai || viec.chiXem ? null : (model) => viec.thuLai(tin, model),
        phu: (conCho) => (nghi.ly_do !== "hết lượt" ? tin.loi?.split(". ").slice(1).join(". ") || "Đợi vài phút rồi thử lại." : nghi.co_lai && !conCho ? "Gửi lại câu này được rồi." : [!nghi.co_lai && "Claude không báo mấy giờ có lại.", nghi.doi ? `${nghi.doi.ten} trong cùng gói vẫn dùng được, bấm thì chỉ câu này đổi model.` : nghi.ten === "Gói Claude" && "Cả gói cùng hết nên model Claude nào cũng phải đợi."].filter(Boolean).join(" ") || "Tới giờ đó thì gửi lại câu này.") }));
      else if (tin.trang_thai === "loi") con.push(khoiLoi({ loi: tin.loi || "Lượt này bị lỗi, Zero chưa làm xong.", cach_sua: tin.cach_sua }, tin.da_lai || viec.chiXem ? null : () => viec.thuLai(tin), tin.dai ? "Làm tiếp" : "Thử lại"));
      if (tin.trang_thai === "dung") con.push(h("div", { class: "hang" }, h("p", { class: "nho" }, "Đã dừng theo yêu cầu."), tin.dai?.trang_thai === "dung" && nut("Làm tiếp", () => viec.thuLai(tin), { bt: "thu_lai" }), !tin.dai && dich && viec.vietTiep && !viec.chiXem && nutVietTiep()));
      if (tin.cat_cut && tin.trang_thai === "xong") con.push(h("div", { class: "hang" }, h("p", { class: "nho" }, "Câu trả lời dài quá mức một lần viết nên đứt ở cuối."), viec.vietTiep && !viec.chiXem && nutVietTiep()));
      con.push(...nho.map(dongNho));
      if (tin.sua_cach) con.push(h("div", { class: "da-nho" }, bieu("bai_hoc", 16), h("span", { class: "ba-dong" }, h("strong", {}, `Đã ghi vào cách làm "${tin.sua_cach.ten}": `), tin.sua_cach.dung_la), h("a", { class: "nut-chu", href: "#/ky-nang/cach-lam:" + tin.sua_cach.ma }, "Xem")));
      const sua = nutHinh("chua_dung", "Chưa đúng", () => moSua(sua), { class: "nho-hinh", title: "Chưa đúng: dạy Zero làm đúng, lần sau nhớ" });
      const tuDung = k?.dung && k.ket_qua === "bo_qua", oKiem = h("div", { hidden: true }), dauKiem = k?.model && h("button", { type: "button", class: "nut-chu dau-kiem " + (tuDung ? "da-dung" : k.ket_qua), "aria-expanded": "false", onclick: () => {
        oKiem.hidden = !oKiem.hidden;
        if (!oKiem.firstChild) oKiem.append(veKiem(k));
        dauKiem.setAttribute("aria-expanded", String(!oKiem.hidden));
      } }, bieu(k.ket_qua === "dat" || k.ket_qua === "da_sua" ? "xong" : tuDung ? "dung" : "canh_bao", 14), tuDung ? `${Anh()} đã dừng soát` : k.ket_qua === "da_sua" && k.sua?.length ? `Đã sửa ${k.sua.length} chỗ` : DAU_KIEM[k.ket_qua]);
      con.push(h("div", { class: "tin-nut" }, dich && nutChep(), !viec.chiXem && [tin.trang_thai !== "loi" && sua, tin.trang_thai !== "loi" && viec.laiDuoc?.(tin) && nutHinh("thu_lai", "Trả lời lại", () => viec.traLoiLai(tin), { class: "nho-hinh nut-lai", title: "Trả lời lại câu này, câu cũ vẫn xem lại được" }), tin.chu && nutBaCham(tin, viec, () => { if (!el.querySelector(".o-sua")) moSua(sua); }, gop.nutTin.map((f) => f(tin, viec)).filter(Boolean))], h("span", { class: "day" }), dauKiem, viec.chiXem && h("time", {}, ngayGio(tin.luc))), oKiem, ...(viec.chiXem ? [] : gop.duoiTin.map((f) => f(tin, viec)).filter(Boolean)), ...(tin.hoi_luu ? [hoiLuu(tin.hoi_luu)] : []));
    }
    oDuoi.replaceChildren(...con);
  }

  // Lời người dặn thì đã nhớ, rút lại được. Điều Zero tự rút ra mới là nháp, người bấm Nhớ mới dùng. Điều đã dặn mà vẫn sai thì nói thẳng.
  function dongNho(bh) {
    const o = h("div", { class: "da-nho" + (bh.lan ? " nhac-lai" : "") });
    const lam = (viecLam, xong) => async (e) => {
      const b = e.currentTarget; b.disabled = true;
      try { await viecLam(); xong(); } catch (x) { b.disabled = false; baoLoi(x); }
    };
    const ve = () => {
      if (bh.lan) return o.replaceChildren(bieu("thu_lai", 16), h("span", { class: "ba-dong" }, h("strong", {}, `Đã dặn rồi mà Zero vẫn sai, lần nhắc thứ ${bh.lan}: `), bh.dung_la),
        ...(bh.lan >= 3 ? [h("a", { class: "nut-chu", href: "#/bai-hoc" }, "Xem đề xuất")] : []));
      if (bh.bo) return o.replaceChildren(bieu("dong", 16), h("span", {}, "Đã bỏ, Zero không giữ quy định này."), nut("Nhớ lại", lam(() => goi("POST", `/bai-hoc/${bh.ma}/lay-lai`), () => { bh.bo = false; ve(); }), { kieu: "nut-chu" }));
      const bo = lam(() => goi("DELETE", "/bai-hoc/" + bh.ma), () => { bh.bo = true; ve(); });
      const nhan = lam(() => goi("PATCH", "/bai-hoc/" + bh.ma, { bat: true }), () => { bh.bat = true; ve(); });
      o.replaceChildren(bieu("bai_hoc", 16), h("span", { class: "ba-dong" }, h("strong", {}, bh.bat ? "Đã nhớ: " : "Zero đề nghị nhớ: "), bh.dung_la),
        ...(bh.bat ? [nut("Hoàn tác", bo, { kieu: "nut-chu" })] : [nut("Nhớ", nhan, { kieu: "nut-chu" }), nut("Bỏ", bo, { kieu: "nut-chu" })]));
    };
    ve();
    return o;
  }

  // Loại việc này làm mấy lần rồi: hỏi đúng một lần có lưu thành cách làm không.
  function hoiLuu(c) {
    const o = h("div", { class: "da-nho hoi-luu" });
    const tra = (luu) => async () => {
      o.querySelectorAll("button").forEach((b) => { b.disabled = true; });
      try { await goi("POST", "/cach-lam/" + c.ma, { luu }); } catch (e) { baoLoi(e); if (e.ma !== 409) return o.querySelectorAll("button").forEach((b) => { b.disabled = false; }); }
      tin.hoi_luu = null;
      o.replaceChildren(bieu(luu ? "xong" : "dong", 16), h("span", {}, luu ? "Đã lưu. Lần sau Zero làm theo cách này." : "Zero không hỏi lại việc này nữa."), ...(luu ? [h("a", { class: "nut-chu", href: "#/bai-hoc" }, "Xem ở Quy định")] : []));
    };
    o.append(bieu("bai_hoc", 16), h("div", {}, h("p", {}, "Việc này làm mấy lần rồi. Lưu thành cách làm ", h("strong", {}, c.ten), " để lần sau làm y như vậy?"),
      h("details", {}, h("summary", { class: "nut-chu" }, bieu("mui_ten", 14), "Xem các bước"), h("p", { class: "ban-moi" }, c.cac_buoc)),
      h("div", { class: "hang" }, nut("Lưu", tra(true), { kieu: "nut-xac-nhan" }), nut("Không", tra(false)))));
    return o;
  }

  function moSua(nutSua) {
    const co = el.querySelector(".o-sua");
    if (co) { co.remove(); return; }
    const o = h("textarea", { rows: "2", placeholder: "Ví dụ: Giá phải viết 1.250.000 đ, có dấu chấm" });
    const dong = () => { f.remove(); nutSua.focus(); }, nutGui = h("button", { type: "submit", class: "nut nut-xac-nhan" }, "Gửi");
    const f = h("form", { class: "o-sua", onsubmit: async (e) => {
      e.preventDefault();
      if (!o.value.trim()) return o.focus();
      f.querySelectorAll("button,textarea").forEach((x) => { x.disabled = true; });
      nutGui.replaceChildren(h("span", { class: "xoay" }), "Đang ghi");
      try { await viec.sua(tin, o.value.trim()); f.remove(); } catch (x) { f.querySelectorAll("button,textarea").forEach((y) => { y.disabled = false; }); nutGui.replaceChildren("Gửi"); baoLoi(x); }
    }, onkeydown: (e) => { if (e.key === "Escape") dong(); if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) f.requestSubmit(); } },
    h("label", {}, "Thế nào mới đúng?", o), h("p", { class: "nho" }, "Zero trả lời lại ngay và nhớ cho những lần sau."),
    h("div", { class: "hang" }, nutGui, nut("Thôi", dong)));
    el.append(f);
    o.focus();
    f.scrollIntoView({ block: "nearest" });
  }

  const yTruoc = truoc?.nghi?.y || [], msTruoc = truoc?.nghi?.ms || 0;
  if (truoc) { // phần đã làm trước khi dừng nằm sẵn trong dòng gập, không diễn lại
    kip = Infinity; (truoc.buoc || []).forEach(themBuoc); kip = 0;
    for (const x of truoc.tep_da_doi || truoc.mang?.tep || []) if (!x.rac) { const v = theTep.get(x.duong) || taoTheTep(x.duong, !!x.moi); if (!theTep.has(x.duong)) { theTep.set(x.duong, v); oTep.append(v.el); } v.xong({ ban: x.ban, tu: x.tu, vao: x.vao, chiXem: viec.chiXem }); }
  }
  // Bày trọn trạng thái của `tin` trong một lần vẽ. Câu đang chạy thì máy chủ gửi kèm `tiep`: trạng thái này đã gồm mọi sự kiện tới số `den`, luồng chỉ còn kể phần sau đó
  function bay() {
    const t = tin.tiep;
    dongCuoi = t ? Date.now() - (t.im || 0) : dang() && tin.luc ? +new Date(tin.luc) : Date.now();
    kip = Infinity; tho = tin.chu || ""; dich = noiVao(tho); hien = dich.length;
    (tin.buoc || []).forEach(themBuoc);
    cacY.splice(0, Infinity, ...yTruoc, ...(tin.nghi?.y || [])); oY.replaceChildren();
    nghiMs = tin.nghi?.ms != null ? msTruoc + tin.nghi.ms : yTruoc.length ? msTruoc : null;
    daGom = !!dich && (!dang() || !!truoc || !!t?.gom);
    if (t) { [dangKiem, chuKiem, cumNgo] = t.kiem || ["", "", []]; soatRoi = soat(); lucChu = t.gom ? performance.now() - NGHI_LAI : 0; t.y ? dongNghi.them(t.y, true) : dongNghi.het(); }
    gopTep(); veDai(tin.dai); veDau(); veCacThe(); veBai(); demBuoc(); if (soatRoi) toCum(oChu, cumNgo); veDuoi();
    kip = 0;
  }
  bay();

  // Bài vừa được sửa sau khi soát: khối nào không đổi thì đứng yên, khối đổi thì mờ vào trên nền sáng rồi nền tan
  function veBai(vuaSua = false) {
    const doi = veVao(oChu, tin.trang_thai === "dung" ? va(dich) : dich); // dừng giữa một dấu định dạng thì dấu thô cũng không lộ
    if (tin.trang_thai === "xong") toDoanDoi(oChu, viec.baiTruoc?.(tin) || []);
    if (vuaSua && song()) doi.forEach((e) => { e.classList.add("vua-sua"); e.addEventListener("animationend", () => e.classList.remove("vua-sua"), { once: true }); });
  }
  function ketThuc(t) {
    choKet = null; tin = t; nho = t.bai_hoc || nho; boY(); if (soatRoi) toCum(oChu);
    for (const c of theCo.values()) if (c.trang_thai === "cho") c.trang_thai = "het_han";
    cancelAnimationFrame(khung); clearTimeout(khung); khung = 0;
    tho = t.chu || ""; dich = noiVao(tho); hien = dich.length;
    (t.buoc || []).forEach(themBuoc);
    if (t.nghi) { cacY.splice(0, Infinity, ...yTruoc, ...t.nghi.y); nghiMs = msTruoc + t.nghi.ms; oY.replaceChildren(); }
    gom(!!dich);
    for (const v of theTep.values()) if (v.el.classList.contains("dang")) v.el.remove(); // đứt giữa lúc ghi: tệp chưa có thật
    gopTep(); veDai(t.dai); veDau();
    veCacThe(); veBai(soatRoi && !!t.kiem?.truoc); veDuoi(); viec.doi();
  }

  const ra = {
    el, get tin() { return tin; }, get dangSoat() { return soat(); },
    // Nối lại sau khi đứt luồng: tới thẳng chỗ hiện tại
    nap(t, the) { matNoi = false; el.querySelector(".viec-dai")?.classList.remove("mat-noi"); /* máy chủ vừa trả lời là đã nối lại, không đợi tới sự kiện kế */ cancelAnimationFrame(khung); clearTimeout(khung); khung = 0; lucVe = 0; tin = t; nho = t.bai_hoc || nho; for (const x of the) theCo.set(x.ma, x); bay(); viec.doi(); },
    nhip() { if (demGiay) chayDongHo(); }, // khung vừa trở lại trang
    xepHang(c) { if (doiLuot && !c) tu = Date.now(); doiLuot = c; veDuoi(); },
    nghi(y) { if (cacY.at(-1) !== y) cacY.push(y); lucChu = 0; dongNghi.them(y); vePha(); viec.doi(); },
    ghi(sk) { theCua(sk).ghi(sk); viec.doi(); },
    chu(them) {
      if (!lucChu) { boY(); nghiMs = msTruoc + Date.now() - new Date(tu); gom(true); veGom(); }
      tho += them; dich = noiVao(tho); lucChu = performance.now(); vePha(); if (dich.length > hien) hen();
    },
    chuMoi() { lucChu = 0; boY(); tho = ""; dich = noiVao(""); hien = dich.length; veVao(oChu, dich); },
    dai(d) { const doi = !!daiNay?.nghi !== !!d.nghi; veDai(d); if (doi) veDuoi(); else vePha(); viec.doi(); },
    mang(ten, du) { tin.mang = { ...tin.mang, [ten]: du }; if (ten === "cho") return vePha(); veDau(); viec.doi(); },
    buoc(b) { lucChu = 0; if (b.trang_thai === "dang") gom(false); if (b.tep && !buocCo.get(b.ma)?.tep) boY(); /* bắt đầu ghi tệp: ý trước đó là chuyện cũ */ themBuoc(b); vePha(); viec.doi(); },
    the(t) { const co = theCo.get(t.ma)?.trang_thai === t.trang_thai; theCo.set(t.ma, t); if (buocCo.has(t.buoc)) themBuoc(buocCo.get(t.buoc)); if (!co) doiCho(oThe, veCacThe); vePha(); viec.doi(); },
    nho(bh) { nho = [...nho.filter((x) => x.ma !== bh.ma), bh]; veDuoi(); viec.doi(); },
    kiem(tt, chu = "", ngo = []) { dangKiem = tt; chuKiem = chu; cumNgo = ngo; if (soat()) { soatRoi = true; if (hien >= dich.length) toCum(oChu, cumNgo); } veDuoi(); viec.doi(); },
    chuSua(chu, sua = []) { // Zero vừa sửa đúng chỗ sai trong bài đã viết xong
      cancelAnimationFrame(khung); clearTimeout(khung); khung = 0; lucVe = 0;
      if (hien < dich.length) veVao(oChu, dich); // chữ còn đang chảy: bày nốt bản cũ trước, kẻo đoạn cuối mới ra dở bị coi là vừa sửa
      tho = chu; dich = noiVao(tho); hien = dich.length; toCum(oChu);
      const cau = (sua || []).flatMap(cauDoi); // đổi câu nào thì chỉ câu đó sáng nền, câu bên cạnh trong cùng đoạn đứng yên
      veBai(!!sua && !cau.length); // sua trống hẳn: chỉ là lời làm dở vừa về khung các bước, không có gì để chỉ vào
      if (cau.length && song() && toCum(oChu, cau, "vua-sua")) oChu.animate([{ "--sang": "100%" }, { "--sang": "100%", offset: 0.4 }, { "--sang": "0%" }], { duration: 1400, easing: "ease-out" }).onfinish = () => toCum(oChu, null, "vua-sua");
      viec.doi();
    },
    mat(m) { if (m !== matNoi) { matNoi = m; el.querySelector(".viec-dai")?.classList.toggle("mat-noi", m); veDuoi(); } }, // dòng báo ở dưới có khi bị các thẻ tệp đẩy khuất, nên thẻ việc cũng nói
    xong(t) { // câu đã xong mà chữ còn chảy dở thì cho chảy nốt rồi mới khép lại
      if (t.trang_thai === "xong" && song() && !document.hidden && !itDong.matches && noiVao(t.chu).length > hien && noiVao(t.chu).startsWith(dich.slice(0, hien))) {
        if (!lucChu) boY();
        choKet = t; dich = noiVao(t.chu); lucChu ||= performance.now(); hen();
      } else ketThuc(t);
    },
  };
  for (const k of ["nghi", "ghi", "chu", "chuMoi", "dai", "mang", "buoc", "the", "kiem", "chuSua"]) { const f = ra[k]; ra[k] = (...a) => { dongCuoi = Date.now(); return f(...a); }; }
  return ra;
}
