// Một tin trong cuộc trò chuyện: bước đã làm, thẻ hỏi, chữ chạy dần, nút Sao chép và Chưa đúng.
import { moNguoi } from "./nguoi-quen.js";
import { h, boSau, bieu, NET, nut, nutHinh, khoiLoi, chepChu, baoLoi, baoLau } from "./dom.js";
import { goi, lay, laAnh, moTep } from "./goi.js";
import { veVao, anhTep, nutTep } from "./markdown.js";
import { toDoanDoi } from "./bai-doi.js";
import { gop } from "./mang.js";
import { va } from "./dang-viet.js";
import { taoDongNghi, doiCho, itDong, RA } from "./dong-nghi.js";
import { taoTheTep } from "./the-tep.js";
import { matTrung } from "./linh-vat/mat.js";
import { ghep } from "./viet-tiep.js";
import { anh } from "./xung-ho.js";
import { ngayGio } from "./ngay-gio.js";
import { hinhTheoTen, ungDungCua, tenMay } from "./hinh-ung-dung.js";
import { laQuanLy } from "./goi.js";
import { oLoiGui, quenLoiSua } from "./the-gui.js";
import { nutWord } from "./luu-word.js";
import { chuaNoi, noiClaude } from "./noi-claude.js";

NET.dong_ho = "M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0ZM12 6v6l4 2";
NET.chua_dung = "M17 14V2M9 18.12 10 14H4.17a2 2 0 0 1-1.92-2.56l2.33-8A2 2 0 0 1 6.5 2H20a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2h-2.76a2 2 0 0 0-1.79 1.11L12 22a3.13 3.13 0 0 1-3-3.88Z"; // ngón tay chỉ xuống, bộ Lucide

// Mặt trứng mở đầu câu trả lời: đang nghĩ, đang làm thì nó thở và đổi nét mặt theo
export const matDau = (tam) => h("span", { class: "tin-mat" }, matTrung(null, { co: 22, tam }));

// Tên tiếng Việt của mọi ô mà công cụ của Zero nhận, vì người ta đọc nó ngay lúc quyết Đồng ý hay Không
export const TEN_O = {
  cam: "Không bao giờ được gửi", khi_co: "Hễ có chữ", phai_co: "Thì phải có", viec_dang_do: "Việc đang dở", command: "Lệnh", file_path: "Tệp", notebook_path: "Tệp", path: "Đường dẫn", url: "Địa chỉ", query: "Tìm", pattern: "Mẫu tìm", content: "Nội dung", old_string: "Chữ cũ", new_string: "Chữ mới", prompt: "Lời giao", description: "Mô tả",
  attachments: "Tệp kèm", attachment: "Tệp kèm", files: "Tệp kèm", file: "Tệp kèm",
  text: "Nội dung", message: "Lời nhắn", body: "Nội dung", subject: "Tiêu đề", title: "Tiêu đề", to: "Gửi tới", cc: "Đồng gửi", bcc: "Gửi kín", from: "Từ", name: "Tên", date: "Ngày", time: "Giờ", start: "Bắt đầu", end: "Kết thúc", location: "Nơi", amount: "Số tiền", price: "Giá", phone: "Số điện thoại", email: "Email", id: "Mã", status: "Trạng thái", quantity: "Số lượng", note: "Ghi chú",
  nguoi_nhan: "Người nhận", so_tien: "Số tiền", so_dien_thoai: "Số điện thoại", tieu_de: "Tiêu đề", dia_chi: "Địa chỉ", noi_dung: "Nội dung", duong_dan: "Tệp", don: "Đơn", khach: "Khách", gia: "Giá", so_luong: "Số lượng",
  tep: "Tệp", trang: "Trang", tu_dong: "Từ dòng", tu: "Từ chữ thứ", tinh: "Công thức", viec: "Việc", o: "Ô", dong: "Các dòng", dinh_dang: "Định dạng", dam: "Đậm", nghieng: "Nghiêng", nen: "Màu nền", mau_chu: "Màu chữ", so: "Số", can: "Căn", xuong_dong: "Xuống dòng", gui: "Gửi luôn", ten: "Tên", muc: "Mục", cach_lam: "Cách làm", ket: "Kết quả", ket_qua: "Kết quả",
  quy_uoc: "Quy ước", dan_them: "Dặn thêm", ma: "Mã", khi_nao: "Khi nào", cac_buoc: "Các bước", che_do: "Kiểu ghi", dung_la: "Đúng là", loi_nguoi_dung: "Câu đã dặn", sai_gi: "Đã sai gì", cau_hoi: "Câu hỏi", thay_cho: "Thay cho", da_co: "Đã có", tu_khoa: "Từ cần tìm", ma_hoi_thoai: "Cuộc trò chuyện", kieu: "Kiểu", loi_giao: "Lời giao", lich: "Lịch",
  luc: "Lúc", sau_phut: "Sau mấy phút", gio: "Giờ", thu: "Thứ", ngay: "Ngày", phut: "Mỗi mấy phút", khi: "Khi", quyen: "Mức quyền", ung_dung: "Ứng dụng", gui_cho: "Gửi cho", qua_telegram: "Báo qua Telegram", mau: "Câu mẫu", bat: "Đang bật", bo_nao: "Trợ lý", mo: "Mở", so_ngay: "Mấy ngày", mat_khau: "Mật khẩu", ban_chup: "Giữ nguyên bản này",
  nguon: "Nguồn", dang_noi: "Đáng nói khi", vi_sao: "Vì sao", khoa: "Dấu riêng", giao: "Lời giao", mo_ta: "Mô tả", vai: "Cách làm việc", nhan: "Nhãn", sua: "Sửa", tong: "Tông màu", co: "Cỡ chữ", tieng: "Âm thanh", mui_gio: "Múi giờ", tien: "Tiền", lv: "Linh vật", nen_biet_truoc_khi_gui: "Nên biết trước khi gửi", nghe: "Công việc", lv_loai: "Zero là con gì", lv_mau: "Màu của Zero", lv_deo: "Zero đeo gì", lv_mon: "Món ở cạnh", lv_vo: "Vỏ trứng", lv_tinh: "Tính nết", tim: "Tìm", loc: "Lọc", chu: "Nội dung",
  nhom: "Nhóm", duong: "Tệp", ca_thu: "Câu thử", cau: "Câu", dat_la: "Thế nào là đúng", tu_de_nghi: "Zero tự đề nghị", lua_chon: "Lựa chọn", loai: "Loại", giay: "Số giây", buoc: "Bước", can_co: "Cần có", cung: "Làm cùng lúc", xem: "Xem gì", mon: "Món", goi_khac: "Tên gọi khác", ma_ud: "Mã ở ứng dụng", them_tai_khoan: "Thêm tài khoản", ma_nguon: "Mã nguồn", tham_so: "Thông tin đưa vào",
  thay_doi: "Thay đổi", urls: "Các địa chỉ", phai_co: "Phải có", lam: "Làm gì", ten_moi: "Tên mới", nhac_truoc: "Nhắc trước mấy phút", lap: "Lặp lại", thang: "Tháng", sao: "Quan trọng", ghi_chu: "Ghi chú", nghi: "Ngày nghỉ", y: "Ý", trich: "Trích", trai_voi: "Trái với", ten_goi_khac: "Tên khác", lien_quan: "Liên quan", trang_moi: "Trang mới", nut_model: "Nút Model" };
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
function veSapLam(o, nhan) {
  if (o?.thay_doi) return h("ul", { class: "the-tep-doi", tabindex: "0" }, o.thay_doi.split("\n\n").map((x) => { const [dau, ...dong] = x.split("\n"); return h("li", {}, dau !== nhan && h("strong", {}, dau), dong.map((d) => h("span", {}, d))); }));
  if (Array.isArray(o?.urls)) return h("ul", { class: "the-tep-doi", tabindex: "0" }, o.urls.map((u) => h("li", {}, h("span", {}, u))));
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
const DOI_GOC = "mcp__zero__change_originals"; // thẻ đổi tài liệu gốc: câu đầu và danh sách đã nói đủ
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
  const la = /chưa nhờ gửi/.test(t.can_cu || ""); // lời bảo gửi có thể là của người lạ: nút an toàn đứng nổi hơn
  const nutCo = nut(doc ? CO : "Xem hết thư", () => (doc ? bam(true)() : toi()), { kieu: (la ? "" : "nut-xac-nhan ") + "nut-dong-y" }), nutKhong = nut("Không", bam(false), { kieu: la ? "nut-xac-nhan" : "" }), nutLuon = coLuon && t.luon === "duoc" && laQuanLy() && nut("Luôn đồng ý việc này", bam(true, true), { kieu: "nut-luon" }) || coLuon && t.luon === "ca_trang" && nut(`Đọc cả ${t.noi.join(", ")} trong cuộc này`, bam(true, true), { kieu: "nut-luon" });
  const khoa = (k) => { nutCo.disabled = nutKhong.disabled = k; if (nutLuon) nutLuon.disabled = k; gui?.khoa(k); };
  const { lo, yen } = veCanCu(t.can_cu, t.nhan_ai), cuoi = h("span", { class: "the-cuoi", "aria-hidden": "true" }), hang = h("div", { class: "hang the-nut" }, nutCo, nutLuon, nutKhong);
  const the = h("section", { class: "the-hoi", "aria-label": "Zero hỏi trước khi làm", "data-the": t.ma },
    h("div", { class: "the-dau" }, bieu("hoi", 20), h("strong", { title: tenMay(t.cong_cu) }, gui?.ten || t.nhan)),
    t.trang_thai === "cho_muon" && h("p", { class: "the-muon" }, `Chưa làm. Bấm được tới ${ngayGio(+new Date(t.luc) + 864e5)}.`),
    lo,
    ...(t.cong_cu === "Bash" ? [h("p", { class: "nho" }, "Đồng ý là cho làm đúng một lần này."), h("details", { class: "viec-xong" }, h("summary", {}, bieu("mui_ten", 16), "Xem lệnh máy"), veThamSo(t.tham_so))]
      : gui ? [gui.el, cuoi] : t.cong_cu === DOI_GOC ? [t.tham_so.thay_doi && veSapLam(t.tham_so, t.nhan)] : [h("p", { class: "nho" }, "Đồng ý thì Zero làm đúng việc này:"), veSapLam(t.tham_so)]), hang, yen, t.luon === "luon_hoi" && h("p", { class: "nho" }, "Việc này lần nào cũng hỏi."));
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

const TEN_LENH = { plan: "ke-hoach" }; // tên người dùng thấy, khi khác mã nằm trong sổ

// Câu có nhiều bản, vì đã sửa hay đã trả lời lại: "‹ 2/2 ›", lật thì mọi tin sau nó đổi theo. tin.ban là mã tin đứng đầu của từng bản. Cuộc của người khác thì chỉ họ lật được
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

// Hết lượt, hay hãng đang hỏng: nói đúng thứ nào hết, mấy giờ có lại, và lối đi tiếp ngay. n: khuôn của `phieu_nghi` ở máy chủ.
// hen: {luc: giờ đã hẹn làm lại, trống là chưa hẹn, dat(bật)}, trống là không hẹn được. phu(còn đợi hay không): câu nói thêm. nhanDoi: chữ trên nút đổi model. bam(mã model, trống là model cũ): việc của hai nút, trống là chỉ để đọc
function veNghi(n, { phu, nhanDoi, nhanLai, bam, hen }) {
  const nay = Date.now(), luc = n.co_lai ? +new Date(n.co_lai) : 0, conCho = luc > nay;
  const dau = n.ly_do !== "hết lượt" ? n.cau : conCho ? `${n.ten} hết lượt tới ${ngayGio(n.co_lai)}` : luc ? `${n.ten} đã có lượt lại` : `${n.ten} đã hết lượt`;
  const lam = (ma, chu) => async (e) => {
    const b = e.currentTarget, cac = [...el.querySelectorAll(".hang .nut")], cu = [...b.childNodes];
    cac.forEach((x) => { x.disabled = true; }); b.replaceChildren(h("span", { class: "xoay" }), chu);
    try { await bam(ma); } catch (x) { cac.forEach((y) => { y.disabled = false; }); b.replaceChildren(...cu); baoLoi(x); }
  };
  const doi = bam && n.doi && (conCho || !luc) && nut(`${nhanDoi} ${n.doi.ten}`, lam(n.doi.ma, `Đang chuyển sang ${n.doi.ten}`), { kieu: "nut-xac-nhan" });
  const datHen = (bat) => async (e) => { const b = e.currentTarget; b.disabled = true; try { await hen.dat(bat); } catch (x) { b.disabled = false; baoLoi(x); } };
  const henLai = bam && hen && conCho && (hen.luc ? nut("Thôi, không đợi", datHen(false)) : nut("Làm khi có lượt lại", datHen(true), { bt: "dong_ho", kieu: doi ? "" : "nut-xac-nhan" }));
  const el = h("section", { class: "nghi-may", role: "status" }, bieu("dong_ho", 18), h("div", { class: "bao-than" }, h("strong", {}, dau + "."), h("p", { class: "nho", role: "status" }, hen?.luc ? `Zero tự trả lời câu này lúc ${ngayGio(hen.luc)}. Đóng trang cũng được, miễn là máy đang mở.` : phu(conCho)),
    bam && h("div", { class: "hang" }, doi, henLai, nut(nhanLai, lam("", "Đang thử lại"), { bt: "thu_lai", kieu: doi || henLai || conCho ? "" : "nut-xac-nhan" })),
    n.goc && h("details", {}, h("summary", { class: "nut-chu" }, bieu("mui_ten", 14), "Xem lời Claude báo"), h("p", { class: "nghi-goc", lang: "en" }, n.goc))));
  if (conCho) setTimeout(() => el.parentNode && el.replaceWith(veNghi(n, { phu, nhanDoi, nhanLai, bam, hen })), Math.min(luc, new Date(nay).setHours(24, 0, 0, 0)) - nay + 500); // tới giờ, hay qua nửa đêm thì "sáng mai" thành "sáng nay"
  return el;
}

const LA_QUY_DINH = /(^|\/)QUY-DINH\.md$/i; // Zero tự ghi nơi lấy số vào tờ này ở gần như mọi việc: không phải thứ người ta nhờ, nên không thành thẻ. Dặn điều gì thì câu trả lời đã nói và dẫn sang trang Quy định
const NGHI_LAI = 5000, LAU = 12, CHUA_DAP = 30, QUA_LAU = 60, DOC = 10_000; // mili giây chữ đứng yên thì là đang nghĩ tiếp; giây im hẳn thì nói thêm một câu; giây im thì nói đúng đang đợi gì; đọc cho trình đọc màn hình thưa nhất chừng này mili giây một lần
const CHAM = 240, NHANH = 420, KIP = 3.5; // chữ chảy: ít nhất, nhiều nhất bao nhiêu ký tự mỗi giây; tụt sau quá thì trong chừng này giây phải kịp

// viec: {sua(tin, dung_la), thuLai(tin), traLoiThe(the, dong_y, luon) trả về việc làm tiếp nếu bấm muộn, boCho(tin), vietTiep(tin), doi(), chiXem: chỉ để đọc}. truoc: câu bị cắt ngang mà câu này viết tiếp, vẽ liền thành một bài
// Câu có số hay có tệp vừa làm: nói đã đối chiếu với đâu. Chưa rõ thì nói là chưa rõ, không bao giờ trông như đạt
function daKiem({ ket, nguon, noi }, chiXem) {
  const ten = nguon.flatMap((n, i) => [i ? ", " : "", n.duong && !chiXem ? h("button", { type: "button", class: "kiem-mo", onclick: () => (gop.moTep[0] || moTep)(n.duong).catch(baoLoi) }, n.ten) : n.ten]);
  return h("p", { class: "nho tin-kiem" + (ket === "dat" ? "" : " chua"), role: "note" }, bieu(ket === "dat" ? "xong" : "canh_bao", 14), h("span", {}, ket === "dat" ? ["Số khớp với ", ten, "."] : [nguon.length ? ["Đã mở ", ten, ". "] : "", noi]));
}

export function taoTinZero(tin, the, viec, truoc = null) {
  const oBuoc = h("div", { class: "cac-buoc" }), oThe = h("div", { class: "cac-the" }), oDau = h("div"), oNghi = h("div"), oYc = h("div"), oY = h("ol"), oKhoi = h("div", { class: "tin-khoi" }), oGom = h("details", { class: "gom", hidden: true }, h("summary", {}, h("span"), bieu("mui_ten", 14)), h("div", { class: "gom-than" }, oYc, oY)), oChu = h("div", { class: "van-ban" }), oDuoi = h("div", { class: "tin-duoi" }), oTep = h("div", { class: "cac-tep" });
  const ten = tin.ai || "Zero", mat = matDau("ranh"), oAi = tin.ai && h("p", { class: "tin-ai" }, mat, ten);
  let lucDoc = -1e9;
  const noi = (chu) => { if (dang() && song() && performance.now() - lucDoc > DOC) { lucDoc = performance.now(); viec.noi?.(chu); } };
  const dongNghi = taoDongNghi(noi), theTep = new Map(), cacY = [], vuaBam = new Set(); // vuaBam: thẻ bấm ngay tại đây, để lại một dòng ở đúng chỗ thẻ
  const el = h("article", { class: "tin zero", "aria-label": "Tin của " + ten }, oAi || mat, oGom, oDau, oBuoc, oThe, oTep, oNghi, oChu, oDuoi, oKhoi), oBan = veBan(tin, viec);
  if (oBan) el.insertBefore(h("div", { class: "hang-ban" }, oBan), oGom);
  const buocEl = new Map(), buocCo = new Map(), theCo = new Map(the.map((t) => [t.ma, t]));
  const noiVao = (chu) => (truoc ? ghep(truoc.chu, chu || "") : chu || "");
  let tho = tin.chu || "", dich = noiVao(tho), hien = dich.length, khung = 0, dongHo = 0, matNoi = false, doiLuot = false, tu = tin.luc, kip = 0, lucChu = 0, lucVe = 0, choKet = null, vePha = () => {}; // lucChu: chữ vừa tới lúc nào, 0 là sau đó đã sang việc khác; choKet: câu đã xong ở máy chủ, chữ còn đang chảy nốt
  const dang = () => tin.trang_thai === "dang", boY = () => dongNghi.het(), song = () => performance.now() > kip; // song: đang diễn ra trước mắt, không phải phát lại lúc mở cuộc

  let dongCuoi = 0, demGiay = null; // lần cuối có gì mới từ máy chủ; nhịp mỗi giây của câu đang chạy
  const hoiThat = () => [...theCo.values()].some((t) => t.trang_thai === "cho");

  const veDau = () => { oDau.replaceChildren(...gop.dauTin.map((f) => f(tin, viec)).filter(Boolean)); oYc.replaceChildren(); veGom(); if (!viec.chiXem) for (const f of gop.khoiTin) { const e = f(tin, viec); if (e && e.parentNode !== oKhoi) oKhoi.append(e); } };

  // Có câu trả lời rồi thì mọi thứ đứng trước nó gập thành MỘT dòng: "Zero nghĩ 39 giây, 2 bước, xong cả 3 phần". Mở ra mới thấy từng phần. Phần nào chưa xong thì vẫn ở ngoài vì đó là điều phải thấy
  let daGom = false, nghiMs = null;
  const oUd = h("span", { class: "gom-ud" }), udCo = new Set(); // logo các ứng dụng đã dùng, đứng ngay ở dòng gập
  function veGom() {
    if (daGom !== oGom.contains(oBuoc)) daGom ? oY.before(oBuoc) : oThe.before(oBuoc);
    const loi = dang() || tin.trang_thai === "xong" ? 0 : [...buocCo.values()].filter((x) => x.trang_thai === "loi").length, khong = [...buocCo.values()].filter((x) => x.trang_thai === "tu_choi").length, nghi = cacY.length && nghiMs != null;
    oGom.hidden = !daGom || !nghi && !buocEl.size && !oYc.firstChild;
    if (oGom.hidden) return;
    for (const c of cacY.slice(oY.children.length)) oY.append(h("li", {}, c));
    const co = [nghi && `nghĩ ${baoLau(nghiMs)}`, buocEl.size && `${nghi ? "" : "đã làm "}${buocEl.size} bước`].filter(Boolean);
    oGom.firstChild.firstChild.replaceChildren(`${ten} ${co.join(", ")}`, ...(loi ? [h("em", {}, `, ${loi} bước lỗi`)] : []), khong ? `, ${khong} bước không làm` : "", oUd);
    for (const b of buocCo.values()) { const u = ungDungCua(b.ten); if (u && !udCo.has(u) && udCo.size < 4) { udCo.add(u); oUd.append(hinhTheoTen(u)); } }
  }
  const gom = (co) => { if (daGom !== co) doiCho(oGom, () => { daGom = co; if (!co) oGom.open = false; veGom(); demBuoc(); }); };

  function themBuoc(b) {
    const cu = buocEl.get(b.ma);
    buocCo.set(b.ma, b);
    const e = veBuoc(b, cu, [...theCo.values()].find((t) => t.buoc === b.ma));
    if (!cu) {
      buocEl.set(b.ma, e); oBuoc.append(e);
      if (dang() && song() && !itDong.matches) e.animate([{ opacity: 0, transform: "translateY(6px)" }, { opacity: 1, transform: "none" }], { duration: 200, easing: RA });
    }
    if (b.tep && !LA_QUY_DINH.test(b.tep.duong)) veTep(b);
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
    const ds = tin.mang?.tep?.filter((x) => x.rac || !LA_QUY_DINH.test(x.duong));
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
  // Thư đã đi thì để lại một dòng: gửi cho ai, và đường sang Đã gửi để đọc lại
  const daGui = (t) => Object.keys(t.nhan_ai || {}).length > 0 && t.trang_thai === "dong_y" && buocCo.get(t.buoc)?.trang_thai === "xong";
  const veDaGui = (t) => { const ai = Object.values(t.nhan_ai).map((x) => x.ten || x.hien); return h("p", { class: "the-gon", role: "status" }, bieu("xong", 16), h("span", {}, `Đã gửi tới ${ai.length > 3 ? `${ai.slice(0, 2).join(", ")} và ${ai.length - 2} người nữa` : ai.join(", ")}`), !viec.chiXem && h("a", { class: "nut-chu", href: "#/da-gui" }, "Xem thư")); };
  const veCacThe = () => oThe.replaceChildren(...[...theCo.values()].filter((t) => !(t.cong_cu === "doi_model" && t.trang_thai === "het_han") && (quaHan(t) || daGui(t) || conBam(t) || vuaBam.has(t.ma) || vuaLuon.has(t.ma) || dang() && t.trang_thai === "dong_y" || !buocCo.has(t.buoc))).map((t) => quaHan(t) ? veQuaHan(t) : daGui(t) && !vuaLuon.has(t.ma) ? veDaGui(t) : vuaLuon.has(t.ma) && !conBam(t) ? h("p", { class: "the-gon", role: "status" }, bieu("xong", 16), h("span", {}, t.luon === "ca_trang" ? `Đã cho. Zero đọc được mọi trang của ${t.noi.join(", ")} trong cuộc này. Thu lại ở Cài đặt.` : "Đã đồng ý. Từ giờ Zero tự làm việc này, không hỏi nữa. Đổi lại ở Ứng dụng.")) : dang() && t.trang_thai === "dong_y" ? h("p", { class: "the-gon", role: "status" }, bieu("xong", 16), h("span", {}, `${xuLy(t)}, ${ten} đang làm tiếp`))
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
    if (hien < dich.length) hen(); else { lucVe = 0; if (choKet) ketThuc(choKet); }
  }
  const hen = () => { if (!khung) khung = document.hidden ? setTimeout(buoc, 60) : requestAnimationFrame(buoc); };
  oChu.addEventListener("pointerdown", () => { if (choKet) { hien = dich.length; veChu(); hen(); } }); // sốt ruột thì bấm vào chữ, phần còn lại hiện hết

  // Đang ở pha nào, đọc từ chính các sự kiện của câu này
  function pha() {
    if (matNoi) return "Mất kết nối, đang nối lại";
    if (hoiThat()) return `Đang đợi ${anh()} bấm`;
    const vi = !dich && tin.mang?.cho?.vi; if (vi && tin.mang.cho.chu) return tin.mang.cho.chu; if (vi === "hang") return "Đang đợi câu trước xong"; if (vi === "thu_lai") return "Đang gọi lại Claude"; if (vi === "goi" && !cacY.length && !buocCo.size && Date.now() - new Date(tu) > QUA_LAU * 1000) return `Đang đợi ${tin.mang.cho.ten} trả lời`;
    const b = [...buocCo.values()].findLast((x) => x.trang_thai === "dang");
    return b ? `${ten} đang làm` : `${ten} đang ${choKet || lucChu && performance.now() - lucChu < NGHI_LAI ? "viết" : "nghĩ"}`;
  }

  // Im lâu thì nói đúng điều đang xảy ra, theo dấu máy chủ gửi kèm (`dang_cho` ở luot.py). g: giây từ lúc hỏi
  function loiDoiLau(g) {
    const c = tin.mang?.cho || {}, ten_ = c.ten || "Claude", chuaCo = !dich && !cacY.length && !buocCo.size, im = chuaCo ? g : Math.floor((Date.now() - dongCuoi) / 1000), lau = baoLau(im * 1000); // chưa có gì thì đồng hồ ngay trên câu này đã nói số giây
    if (matNoi || hoiThat()) return "";
    if (c.chu && !dich) return "Đóng trang này cũng được, Zero vẫn làm tiếp trên máy.";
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
    const song_ = dang() && !doiLuot, tam = !song_ ? "ranh" : hoiThat() ? "can" : [...buocCo.values()].some((x) => x.trang_thai === "dang") ? "lam" : "nghi";
    el.classList.toggle("song", song_);
    if (mat.dataset.tam !== tam) { mat.dataset.tam = tam; mat.replaceChildren(...matDau(tam).childNodes); }
  };
  const chayDongHo = () => { clearInterval(dongHo); demGiay(); dongHo = setInterval(() => (el.isConnected ? demGiay() : clearInterval(dongHo)), 1000); }; // rời trang thì nghỉ, quay lại có `nhip` bật tiếp
  function veDuoi() {
    clearInterval(dongHo); vePha = () => {}; demGiay = null; veMat();
    const con = [];
    if (dang() && doiLuot) {
      con.push(h("div", { class: "dang-chay" }, "Làm ngay sau câu trên", nut("Bỏ câu này", () => viec.boCho(tin), { kieu: "nut-chu" })));
    } else if (dang()) {
      const oPha = h("span", { class: "pha" }), lau = h("span", { class: "nho" }), oCau = h("span"), dungLau = !viec.chiXem && nut("Dừng", async () => { dungLau.disabled = true; try { await goi("POST", `/tin/${tin.ma}/dung`); } catch (e) { dungLau.disabled = false; baoLoi(e); } }, { kieu: "nut-chu" }), cauLau = h("p", { class: "nho cau-lau", hidden: true }, oCau, dungLau);
      const daGiay = () => Math.floor((Date.now() - new Date(tu)) / 1000), veCau = () => { const c = loiDoiLau(daGiay()); cauLau.hidden = !c; if (oCau.textContent !== c) oCau.textContent = c; if (dungLau) dungLau.hidden = !c || c.startsWith("Câu này cần"); };
      vePha = () => { const p = pha(); if (oPha.textContent !== p) oPha.textContent = p; veMat(); veCau(); };
      const dem = () => { const g = daGiay(); lau.textContent = g >= 5 ? baoLau(g * 1000) : ""; vePha();
        if (g >= 10) noi([[...buocCo.values()].findLast((x) => x.trang_thai === "dang")?.nhan || oPha.textContent, lau.textContent].join(", ")); };
      demGiay = dem; chayDongHo();
      con.push(h("div", { class: "dang-chay" }, oPha, lau), dongNghi.el, cauLau);
    } else {
      const nghi = tin.trang_thai === "loi" && tin.mang?.nghi_may;
      if (nghi) con.push(veNghi(nghi, { nhanDoi: "Trả lời bằng", nhanLai: "Thử lại", hen: { luc: tin.mang.hen_lai?.luc, dat: async (bat) => { tin.mang = { ...tin.mang, ...await goi("POST", `/tin/${tin.ma}/hen-lai`, { bat }) }; veDuoi(); } }, bam: tin.da_lai || viec.chiXem ? null : (model) => viec.thuLai(tin, model),
        phu: (conCho) => (nghi.ly_do !== "hết lượt" ? tin.loi?.split(". ").slice(1).join(". ") || "Đợi vài phút rồi thử lại." : nghi.co_lai && !conCho ? "Gửi lại câu này được rồi." : [!nghi.co_lai && "Claude không báo mấy giờ có lại.", nghi.doi ? `${nghi.doi.ten} trong cùng gói vẫn dùng được, bấm thì chỉ câu này đổi model.` : nghi.ten === "Gói Claude" && "Cả gói cùng hết nên model Claude nào cũng phải đợi."].filter(Boolean).join(" ") || "Tới giờ đó thì gửi lại câu này.") }));
      else if (tin.trang_thai === "loi" && chuaNoi(tin.loi) && !tin.da_lai && !viec.chiXem) { const lai = () => viec.thuLai(tin); con.push(noiClaude({ xong: lai, thuLai: lai, khoa: tin.ma, sau: "Nối xong, Zero trả lời luôn câu trên." })); }
      else if (tin.trang_thai === "loi" && (viec.chiXem || !tin.mang?.tai_nghe)) con.push(khoiLoi({ loi: tin.loi || "Lượt này bị lỗi, Zero chưa làm xong.", cach_sua: tin.cach_sua }, tin.da_lai || viec.chiXem ? null : () => viec.thuLai(tin), "Thử lại"));
      if (tin.trang_thai === "dung") con.push(h("div", { class: "hang" }, h("p", { class: "nho" }, "Đã dừng theo yêu cầu."), dich && viec.vietTiep && !viec.chiXem && nutVietTiep()));
      if (tin.cat_cut && tin.trang_thai === "xong") con.push(h("div", { class: "hang" }, h("p", { class: "nho" }, "Câu trả lời dài quá mức một lần viết nên đứt ở cuối."), viec.vietTiep && !viec.chiXem && nutVietTiep()));
      if (tin.trang_thai === "xong" && tin.mang?.kiem) con.push(h("div", { class: "the-lo tin-nghi", role: "note" }, h("strong", {}, bieu("canh_bao", 16), "Nên xem lại trước khi dùng"), h("ul", {}, tin.mang.kiem.dieu.map((d) => h("li", {}, d)))));
      if (tin.trang_thai === "xong" && tin.mang?.da_kiem && !tin.mang.kiem) con.push(daKiem(tin.mang.da_kiem, viec.chiXem));
      const sua = nutHinh("chua_dung", "Chưa đúng", () => moSua(sua), { class: "nho-hinh", title: "Chưa đúng: dạy Zero làm đúng, lần sau nhớ" });
      con.push(h("div", { class: "tin-nut" }, dich && nutChep(), dich && !viec.chiXem && tin.trang_thai !== "loi" && nutWord(tin, (duong) => theCua({ duong, moi: true }).xong({})), !viec.chiXem && [tin.trang_thai !== "loi" && sua, tin.trang_thai !== "loi" && viec.laiDuoc?.(tin) && nutHinh("thu_lai", "Trả lời lại", () => viec.traLoiLai(tin), { class: "nho-hinh nut-lai", title: "Trả lời lại câu này, câu cũ vẫn xem lại được" }), tin.chu && nutBaCham(tin, viec, () => { if (!el.querySelector(".o-sua")) moSua(sua); }, gop.nutTin.map((f) => f(tin, viec)).filter(Boolean))], h("span", { class: "day" }), viec.chiXem && h("time", {}, ngayGio(tin.luc))), ...(viec.chiXem ? [] : gop.duoiTin.map((f) => f(tin, viec)).filter(Boolean)));
    }
    oDuoi.replaceChildren(...con);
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
    if (t) { lucChu = t.gom ? performance.now() - NGHI_LAI : 0; t.y ? dongNghi.them(t.y, true) : dongNghi.het(); }
    gopTep(); veDau(); veCacThe(); veBai(); demBuoc(); veDuoi();
    kip = 0;
  }
  bay();

  function veBai() {
    veVao(oChu, tin.trang_thai === "dung" ? va(dich) : dich); // dừng giữa một dấu định dạng thì dấu thô cũng không lộ
    if (tin.trang_thai === "xong") toDoanDoi(oChu, viec.baiTruoc?.(tin) || []);
  }
  function ketThuc(t) {
    choKet = null; tin = t; boY();
    for (const c of theCo.values()) if (c.trang_thai === "cho") c.trang_thai = "het_han";
    cancelAnimationFrame(khung); clearTimeout(khung); khung = 0;
    tho = t.chu || ""; dich = noiVao(tho); hien = dich.length;
    (t.buoc || []).forEach(themBuoc);
    if (t.nghi) { cacY.splice(0, Infinity, ...yTruoc, ...t.nghi.y); nghiMs = msTruoc + t.nghi.ms; oY.replaceChildren(); }
    gom(!!dich);
    for (const v of theTep.values()) if (v.el.classList.contains("dang")) v.el.remove(); // đứt giữa lúc ghi: tệp chưa có thật
    gopTep(); veDau();
    veCacThe(); veBai(); veDuoi(); viec.doi();
  }

  const ra = {
    el, get tin() { return tin; },
    // Nối lại sau khi đứt luồng: tới thẳng chỗ hiện tại
    nap(t, the) { matNoi = false; /* máy chủ vừa trả lời là đã nối lại, không đợi tới sự kiện kế */ cancelAnimationFrame(khung); clearTimeout(khung); khung = 0; lucVe = 0; tin = t; for (const x of the) theCo.set(x.ma, x); bay(); viec.doi(); },
    nhip() { if (demGiay) chayDongHo(); }, // khung vừa trở lại trang
    xepHang(c) { if (doiLuot && !c) tu = Date.now(); doiLuot = c; veDuoi(); },
    nghi(y) { if (cacY.at(-1) !== y) cacY.push(y); lucChu = 0; dongNghi.them(y); vePha(); viec.doi(); },
    ghi(sk) { theCua(sk).ghi(sk); viec.doi(); },
    chu(them) {
      if (!lucChu) { boY(); nghiMs = msTruoc + Date.now() - new Date(tu); gom(true); veGom(); }
      tho += them; dich = noiVao(tho); lucChu = performance.now(); vePha(); if (dich.length > hien) hen();
    },
    chuMoi() { lucChu = 0; boY(); tho = ""; dich = noiVao(""); hien = dich.length; veVao(oChu, dich); },
    mang(ten, du) { tin.mang = { ...tin.mang, [ten]: du }; if (ten === "cho") return vePha(); veDau(); viec.doi(); },
    buoc(b) { lucChu = 0; if (b.trang_thai === "dang") gom(false); if (b.tep && !buocCo.get(b.ma)?.tep) boY(); /* bắt đầu ghi tệp: ý trước đó là chuyện cũ */ themBuoc(b); if ([...theCo.values()].some((t) => t.buoc === b.ma && daGui(t))) veCacThe(); vePha(); viec.doi(); },
    the(t) { const co = theCo.get(t.ma)?.trang_thai === t.trang_thai; theCo.set(t.ma, t); if (buocCo.has(t.buoc)) themBuoc(buocCo.get(t.buoc)); if (!co) doiCho(oThe, veCacThe); vePha(); viec.doi(); },
    chuSua(chu) { // lời làm dở vừa về khung các bước, bài còn lại đúng phần trả lời
      cancelAnimationFrame(khung); clearTimeout(khung); khung = 0; lucVe = 0;
      tho = chu; dich = noiVao(tho); hien = dich.length;
      veBai(); viec.doi();
    },
    mat(m) { if (m !== matNoi) { matNoi = m; veDuoi(); } },
    xong(t) { // câu đã xong mà chữ còn chảy dở thì cho chảy nốt rồi mới khép lại
      if (t.trang_thai === "xong" && song() && !document.hidden && !itDong.matches && noiVao(t.chu).length > hien && noiVao(t.chu).startsWith(dich.slice(0, hien))) {
        if (!lucChu) boY();
        choKet = t; dich = noiVao(t.chu); lucChu ||= performance.now(); hen();
      } else ketThuc(t);
    },
  };
  for (const k of ["nghi", "ghi", "chu", "chuMoi", "mang", "buoc", "the", "chuSua"]) { const f = ra[k]; ra[k] = (...a) => { dongCuoi = Date.now(); return f(...a); }; }
  return ra;
}
