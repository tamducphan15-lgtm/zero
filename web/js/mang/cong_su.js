// Chuyên gia: trang xem, tạo, sửa; bảng Nhịp; phần việc họ làm hiện trên câu trả lời; gọi bằng @tên; model riêng cho một cuộc.
import { matTrung } from "../linh-vat/mat.js";
import { boSau, conTroVao, datNutDau, h, bieu, nut, nutHinh, khoiLoi, bieuMau, oNhap, bao, baoLoi, hop, thuong, escDong, khungDs, conTrong, NET } from "../dom.js";
import { goi, lay, phien } from "../goi.js";
import { anhCg, theoLuong } from "../luong.js";
import { khoiRieng } from "../rieng.js";
import { thucDon } from "../tep/xem.js";
import { ngayGio } from "../ngay-gio.js";

NET.chuyen_gia = "M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2M13 7a4 4 0 1 1-8 0 4 4 0 0 1 8 0ZM22 21v-2a4 4 0 0 0-3-3.87M16 3.13a4 4 0 0 1 0 7.75";
NET.lien_ket = "M10 13a5 5 0 0 0 7.5.5l3-3a5 5 0 0 0-7-7l-1.7 1.7M14 11a5 5 0 0 0-7.5-.5l-3 3a5 5 0 0 0 7 7l1.7-1.7";
NET.model = "M7 5h10a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2ZM10 10h4v4h-4zM9 2v3M15 2v3M9 19v3M15 19v3M2 9h3M2 15h3M19 9h3M19 15h3";
NET.cham = "M12 8.500a3.500 3.500 0 1 0 0 7 3.500 3.500 0 0 0 0-7Z";
NET.sao = "m12 2 3.1 6.3 6.9 1-5 4.9 1.2 6.8-6.2-3.2L5.8 21 7 14.2 2 9.3l6.9-1Z";
const MUC = [["", "Theo bộ não"], ["low", "Nhanh"], ["medium", "Vừa"], ["high", "Kỹ"], ["xhigh", "Rất kỹ"], ["max", "Kỹ nhất"]];
const D = "/chuyen-gia";
export const chonO = (cap, chon) => h("select", {}, cap.map(([v, t]) => h("option", { value: v, selected: v === chon }, t)));
export const bam = (viec) => async (e) => { const b = e.currentTarget; b.disabled = true; try { await viec(); } catch (x) { baoLoi(x); } b.disabled = false; };
export function taiTep(ten, vat) {
  const a = h("a", { href: URL.createObjectURL(new Blob([JSON.stringify(vat, null, 1)], { type: "application/json" })), download: ten });
  a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 5000);
}
export function chonTepJson(xong) {
  const o = h("input", { type: "file", accept: ".json", onchange: async () => {
    let vat;
    try { vat = JSON.parse(await o.files[0].text()); } catch { return bao("Tệp này không đọc được.", { loi: true }); }
    xong(vat).catch(baoLoi);
  } });
  o.click();
}

// Hàng đầu của trang chỉ có một danh sách ngắn: ô tìm bên trái, nút chính bên phải, như hàng đầu của khungDs
export function hangDau(dau, ...nut) { const o = h("div", { class: "kd-dau kd-gon" }, dau); datNutDau(h("div", { class: "kd-nut" }, nut), o); return o; }

// Chữ của nút chính: điện thoại chỉ hiện phần đầu để nhường chỗ cho ô tìm
export const chuGon = (dau, con) => h("span", {}, dau, h("span", { class: "chi-rong" }, " " + con));

// ---------- ảnh: kéo để chọn khung, thanh trượt để phóng ----------
function catAnh(tep, xong) {
  const CO = 256, anh = new Image(), ve = h("canvas", { width: CO, height: CO, class: "cg-khung", tabindex: "0", role: "img", "aria-label": "Khung ảnh. Kéo, hoặc dùng phím mũi tên để dời." });
  const c = ve.getContext("2d"), phong = h("input", { type: "range", min: "1", max: "4", step: "0.02", value: "1", "aria-label": "Phóng to" });
  let x = 0, y = 0;
  const to = () => (CO / Math.min(anh.width, anh.height)) * phong.value;
  const lai = () => {
    const t = to(), rx = (anh.width * t - CO) / 2, ry = (anh.height * t - CO) / 2;
    x = Math.max(-rx, Math.min(rx, x)); y = Math.max(-ry, Math.min(ry, y));
    c.clearRect(0, 0, CO, CO); c.drawImage(anh, CO / 2 - (anh.width * t) / 2 + x, CO / 2 - (anh.height * t) / 2 + y, anh.width * t, anh.height * t);
  };
  const doi = (dx, dy) => { x += dx; y += dy; lai(); };
  ve.addEventListener("pointerdown", (e) => ve.setPointerCapture(e.pointerId));
  ve.addEventListener("pointermove", (e) => { if (ve.hasPointerCapture(e.pointerId)) { const k = CO / ve.clientWidth; doi(e.movementX * k, e.movementY * k); } });
  ve.addEventListener("keydown", (e) => { const d = { ArrowLeft: [-8, 0], ArrowRight: [8, 0], ArrowUp: [0, -8], ArrowDown: [0, 8] }[e.key]; if (d) { e.preventDefault(); doi(...d); } });
  phong.addEventListener("input", lai);
  anh.onerror = () => bao("Ảnh này không mở được.", { loi: true });
  anh.onload = () => {
    const d = hop("Chọn khung ảnh", ve, phong, h("div", { class: "hang cuoi" }, nut("Thôi", () => d.close()), nut("Dùng ảnh này", () => { xong(ve.toDataURL("image/webp", 0.85)); d.close(); }, { kieu: "nut-xac-nhan" })));
    lai();
  };
  anh.src = URL.createObjectURL(tep);
}

// ---------- biểu mẫu tạo, sửa ----------
async function mau(c, gui, thoi, nhanNut) {
  const giong = await lay("/giong");
  const ten = h("input", { type: "text", required: true, maxlength: "60", value: c.ten || "" }), moTa = h("input", { type: "text", maxlength: "300", value: c.mo_ta || "" });
  const vai = h("textarea", { rows: "9", required: true, value: c.vai || "" }), muc = chonO(MUC, c.muc || ""), nhan = h("input", { type: "text", value: (c.nhan || []).join(", ") });
  const oGiong = chonO([["", "Theo giọng chung"], ...giong.giong.map((g) => [g.ma, g.ten])], giong.dat.rieng[c.ma] || "");
  let anh; // chưa đụng tới thì không gửi
  const xem = h("span", { class: "cg-anh-xem" }, anhCg({ ten: "?", ...c }, "to")), tep = h("input", { type: "file", accept: "image/*", class: "an-mat", tabindex: "-1", onchange: () => { if (tep.files[0]) catAnh(tep.files[0], (a) => { anh = a; xem.replaceChildren(h("span", { class: "anh-cg to" }, h("img", { src: a, alt: "" }))); }); tep.value = ""; } });
  return bieuMau([h("div", { class: "hang" }, xem, tep, nut("Chọn ảnh", () => tep.click()), (c.anh || c.ma) && nut("Bỏ ảnh", () => { anh = ""; xem.replaceChildren(anhCg({ ten: ten.value || "?" }, "to")); }, { kieu: "nut-chu" })),
    oNhap("Tên", ten, "Gọi bằng @ rồi tên này."), oNhap("Làm gì", moTa, "Một câu. Zero đọc câu này để biết lúc nào nên nhờ."),
    oNhap("Cách làm việc", vai, "Làm gì trước, kiểm gì, luôn giữ điều gì, không làm gì, kết quả trông ra sao."),
    h("div", { class: "cg-hai" }, oNhap("Suy nghĩ", muc), oNhap("Giọng đọc", oGiong)), oNhap("Nhãn", nhan, "Cách nhau bằng dấu phẩy.")], nhanNut, async () => {
    const kq = await gui({ ten: ten.value, mo_ta: moTa.value, vai: vai.value, muc: muc.value, nhan: nhan.value.split(","), ...(anh === undefined ? {} : { anh }) });
    if (oGiong.value !== (giong.dat.rieng[kq.ma] || "")) await goi("PATCH", "/giong", { moi: { rieng: { ...giong.dat.rieng, [kq.ma]: oGiong.value } } });
    quenDs(); await thoi(kq);
  }, nut("Thôi", () => thoi(null)));
}

// ---------- trang ----------
let dsGoi = null, taiGoi = 0; // danh sách cho bảng gọi @; ai vừa được thêm, sửa, bỏ thì đọc lại
const quenDs = () => { dsGoi = null; };
let veNut = false; // vừa Esc khỏi ô thêm: con trỏ về lại nút Thêm
const di = (con) => { location.hash = "#/chuyen-gia" + (con ? "/" + con : ""); };

async function ve(goc, con) {
  try {
    if (con === "moi") { const o = h("section", { class: "the-kinh" }); escDong(o, () => { if (![...o.querySelectorAll("input[type=text], textarea")].some((x) => x.value.trim())) { veNut = true; di(""); } else bao("Đang viết dở. Bấm Thôi nếu muốn bỏ."); }); goc.append(o); o.append(...[h("h1", {}, "Thêm chuyên gia"), await mau({}, (t) => goi("POST", D, t), (kq) => { di(kq?.ma && !kq.cho ? kq.ma : ""); if (kq?.cho) bao("Đã gửi Quản lý duyệt."); else if (kq?.ma) bao(`Đã có ${kq.ten}. Thêm bảng giá, quy định hay mẫu ở phần Tài liệu riêng để ${kq.ten} làm đúng.`, { lau: 9000 }); }, "Tạo")]); goc.querySelector("input[required]").focus(); return; }
    if (con && con !== "nhip") return await veHoSo(goc, con);
    await veDs(goc, con);
  } catch (e) { goc.replaceChildren(khoiLoi(e, () => { goc.replaceChildren(); ve(goc, con); })); }
}

// Cột lọc: mọi người, ai đang làm gì (địa chỉ #/chuyen-gia/nhip), rồi các nhãn; ghim, đợi duyệt, thùng rác chỉ có khi có gì
// Người làm sẵn cho việc văn phòng và cửa tiệm hay gặp: bấm một cái là có, sửa lại được như mọi chuyên gia
const LAM_SAN = [
  ["Kế toán công nợ", "Soát công nợ, nhắc hạn, soạn thư nhắc nợ.", "Lo công nợ phải thu. Luôn mở tệp mới nhất rồi mới nói số, tính lại từng khách, tách phần quá hạn và quá hạn mấy ngày. Thư nhắc nợ: lịch sự, nêu số hoá đơn, số tiền, hạn trả, cách thanh toán. Số nào hai nơi lệch nhau thì chỉ ra cả hai, không tự chọn."],
  ["Báo giá và đơn hàng", "Lập báo giá, theo đơn tới lúc giao.", "Lập báo giá từ bảng giá đang có. Ghi rõ số lượng, đơn giá, thành tiền, đã gồm VAT chưa, giao trong bao lâu, báo giá có hạn tới ngày nào. Thiếu điều nào thì hỏi, không tự điền. Không hứa giảm giá khi chưa được đồng ý."],
  ["Trợ lý chăm khách", "Trả lời khách, xử lý lời chê, mời quay lại.", "Trả lời khách ấm áp, ngắn, đúng điều họ hỏi. Khách chê: nhận phần đúng, xin lỗi một lần, nói cách xử lý cụ thể, không đổ lỗi. Đền bù hay ưu đãi thì để người quản lý quyết. Giá, giờ mở cửa, chính sách phải lấy từ tài liệu."],
  ["Viết bài đăng", "Bài Facebook, Zalo, lời chào hàng.", "Viết bài đăng tiếng Việt tự nhiên, câu ngắn, mở đầu bằng điều khách quan tâm, một lời mời làm ở cuối. Mỗi lần đưa một bài hoàn chỉnh. Không phóng đại, không hứa điều sản phẩm không có, không dùng quá hai biểu tượng cảm xúc."],
  ["Thư ký hành chính", "Công văn, biên bản họp, lịch hẹn.", "Soạn công văn đúng thể thức, biên bản họp gồm: đã chốt gì, ai làm, hạn nào. Giữ giọng trang trọng, chính xác. Tên, chức danh, ngày tháng chưa chắc thì để chỗ trống có ghi chú, không đoán."],
  ["Nhân sự", "Tin tuyển người, lịch làm, thông báo nội bộ.", "Viết tin tuyển dụng rõ việc, giờ làm, quyền lợi. Xếp lịch làm công bằng, chỉ ra ca thiếu người. Lương, hồ sơ cá nhân là thông tin kín: không đưa vào thư hay tệp gửi nhiều người."],
];
async function veDs(goc, con) {
  let kho = null, loc = con || "";
  const tim = h("input", { type: "search", placeholder: "Tìm chuyên gia", "aria-label": "Tìm chuyên gia", oninput: () => khung.chon("") }), nutThem = nut(chuGon("Thêm", "chuyên gia"), () => di("moi"), { bt: "them", kieu: "nut-xac-nhan" });
  if (veNut) { veNut = false; requestAnimationFrame(() => nutThem.focus({ preventScroll: true })); }
  const nutKhac = thucDon("Việc khác", "ba_cham", () => [["nhap_vao", "Nhập từ tệp", () => chonTepJson(async (tep) => { const c = await goi("POST", D + "/nhap", { tep }); bao(`Đã nhập ${c.ten}.`); await lai(); })]]);
  const khung = khungDs({ nhan: "Lọc chuyên gia", tim, nut: [nutThem, nutKhac], doi: (ma) => { loc = ma; if (ma) tim.value = ""; if (khung.el.isConnected) history.replaceState(history.state, "", "#/chuyen-gia" + (ma === "nhip" ? "/nhip" : "")); if (kho) bay(); } });
  khung.el.classList.add("kd-gon");
  function dem() {
    const coNhan = (n) => kho.ds.filter((c) => c.nhan.includes(n)).length;
    khung.datLoc([{ ma: "", ten: "Mọi người", bt: "chuyen_gia", so: kho ? kho.ds.length : "\u2007" }, { ma: "nhip", ten: "Ai đang làm gì", bt: "lam_viec" }, ...(!kho ? [] : [
      kho.ds.some((c) => c.ghim) && { ma: "ghim", ten: "Đã ghim", bt: "sao", so: kho.ds.filter((c) => c.ghim).length }, kho.cho.length && { ma: "cho", ten: "Đợi duyệt", bt: "hoi", so: kho.cho.length },
      ...[...new Set(kho.ds.flatMap((c) => c.nhan))].filter((n) => coNhan(n) > 1).map((n, i) => ({ ma: "nhan:" + n, ten: n, bt: "cham", so: coNhan(n), nhom: !i && "Nhãn" })), kho.rac.length && { ma: "rac", ten: "Thùng rác", bt: "xoa", so: kho.rac.length, nhom: "Đã bỏ" }].filter(Boolean))]);
  }
  const lai = async () => { quenDs(); kho = await lay(D); dem(); khung.chon(khung.el.querySelector(`[data-ma="${CSS.escape(loc)}"]`) ? loc : ""); };
  // Bấm vào thẻ là trò chuyện. Việc ít dùng hơn nằm trong nút ba chấm
  const the = (c) => h("li", { class: "the-kinh cg-the bam-duoc" + (c.ghim ? " ghim" : "") }, h("a", { class: "cg-mo", href: "#/tro-chuyen/cg." + c.ma }, anhCg(c), h("div", {}, h("strong", {}, c.ten), h("p", {}, c.mo_ta))),
    h("div", { class: "hang" }, c.de_nghi && h("span", { class: "huy cho" }, "Có đề nghị sửa"), c.nhan.slice(0, 2).map((n) => h("span", { class: "huy" }, n)), c.nhan.length > 2 && h("span", { class: "huy", title: c.nhan.slice(2).join(", ") }, `+${c.nhan.length - 2}`),
      h("span", { class: "day hang" }, c.ghim && h("span", { class: "cg-ghim", title: "Đã ghim" }, bieu("sao", 16)), thucDon("Tuỳ chọn cho " + c.ten, "ba_cham", () => [["chat", "Trò chuyện", () => { location.hash = "#/tro-chuyen/cg." + c.ma; }], ["tep", "Hồ sơ và tài liệu", () => di(c.ma)],
        kho.quan_ly && ["sao", c.ghim ? "Bỏ ghim" : "Ghim lên đầu", () => goi("PATCH", `${D}/${c.ma}`, { ghim: !c.ghim }).then(lai, baoLoi)]]))));
  const theCho = (c) => h("section", { class: "the-kinh ung-dung" }, h("div", { class: "ud-ten" }, h("h2", {}, c.ten), h("span", { class: "huy cho" }, "Đợi duyệt")), h("p", {}, c.mo_ta), h("p", { class: "nho" }, `${c.ai} đề xuất.`),
    h("details", { class: "nho" }, h("summary", {}, "Xem cách làm việc"), h("p", { class: "ban-moi" }, c.vai)), kho.quan_ly && h("div", { class: "hang" }, nut("Duyệt", bam(async () => { await goi("POST", `${D}/${c.ma}/duyet`, { dong_y: true }); await lai(); }), { kieu: "nut-xac-nhan" }), nut("Không", bam(async () => { await goi("POST", `${D}/${c.ma}/duyet`, { dong_y: false }); await lai(); }))));
  const theRac = (c) => h("li", {}, h("div", {}, h("strong", {}, c.ten), h("p", { class: "nho" }, `Bỏ ${ngayGio(c.bo_luc)}, giữ 30 ngày.`)), nut("Lấy lại", bam(async () => { await goi("POST", `${D}/${c.ma}/lay-lai`); await lai(); })));
  const mauCau = () => { localStorage.setItem(`zero.nhap.${phien.boNao}.moi`, JSON.stringify({ chu: "Lập cho tôi một chuyên gia lo báo giá", tep: [] })); location.hash = "#/tro-chuyen"; };
  function lamSan() {
    const con_ = LAM_SAN.filter(([ten]) => !kho.ds.some((c) => c.ten === ten) && !kho.rac.some((c) => c.ten === ten)); // đã bỏ rồi thì đừng mời lại
    return con_.length > 0 && h("section", { class: "khoi cg-san" }, h("h2", {}, "Có sẵn, bấm là dùng"), h("ul", { class: "cg-luoi" }, con_.map(([ten, mo_ta, vai]) => h("li", { class: "the-kinh cg-the san" }, h("div", { class: "cg-mo" }, matTrung({ ten }, { co: 48, tam: "ranh" }), h("div", {}, h("strong", {}, ten), h("p", {}, mo_ta))),
      h("div", { class: "hang" }, nut("Thêm", bam(async () => { await goi("POST", D, { ten, mo_ta, vai }); bao(`Đã thêm ${ten}.`); await lai(); }), { kieu: "day" }))))));
  }
  function bay() {
    if (loc === "nhip") return veNhip(khung.ds);
    if (loc === "rac") return khung.ds.replaceChildren(h("ul", { class: "ds-gan" }, kho.rac.map(theRac)));
    const t = thuong(tim.value.trim()), ds = kho.ds.filter((c) => (loc === "ghim" ? c.ghim : !loc.startsWith("nhan:") || c.nhan.includes(loc.slice(5))) && thuong([c.ten, c.mo_ta, ...c.nhan].join(" ")).includes(t));
    khung.ds.replaceChildren(...(t || !["", "cho"].includes(loc) ? [] : kho.cho.map(theCho)), ...(loc === "cho" ? [] : ds.length ? [h("ul", { class: "cg-luoi" }, ds.map(the))]
      : [t ? conTrong("Không có chuyên gia nào khớp.") : conTrong("Chưa có chuyên gia nào. Chọn người làm sẵn bên dưới, hoặc nói với Zero:", nut("Lập cho tôi một chuyên gia lo báo giá", mauCau))]), ...(loc || t || !kho.quan_ly ? [] : [lamSan()].filter(Boolean)));
  }
  dem(); goc.append(khung.el);
  kho = await lay(D);
  if (!kho.quan_ly) { nutThem.lastChild.textContent = "Đề xuất chuyên gia"; nutKhac.remove(); }
  dem(); khung.chon(loc);
}

// Thứ các phần khác của trang góp thêm: huy hiệu trên thẻ, khối trong hồ sơ.
export const KHOI = [(o, c) => khoiRieng(o, "/chuyen-gia/" + c.ma, c.ten, c.quan_ly)];

async function veHoSo(goc, ma) {
  const c = await lay(`${D}/${ma}`), lai = () => { goc.replaceChildren(); return ve(goc, ma); };
  const tren = h("section", { class: "the-kinh ung-dung" });
  const xem = () => tren.replaceChildren(h("div", { class: "cg-dau" }, anhCg(c, "to"), h("div", {}, h("h1", {}, c.ten), h("p", {}, c.mo_ta), h("div", { class: "hang" }, c.nhan.map((n) => h("span", { class: "huy" }, n)), c.muc && h("span", { class: "huy" }, "Suy nghĩ: " + MUC.find(([m]) => m === c.muc)[1])))),
    h("div", { class: "hang" }, h("a", { class: "nut nut-xac-nhan", href: "#/tro-chuyen/cg." + ma }, "Trò chuyện"), nut(c.quan_ly ? "Sửa" : "Đề nghị sửa", bam(sua), { bt: "sua" }),
      thucDon("Tuỳ chọn cho " + c.ten, "ba_cham", () => [["tai_ve", "Xuất ra tệp", async () => { try { taiTep(`${c.ten}.json`, await lay(`${D}/${ma}/xuat`)); } catch (e) { baoLoi(e); } }], c.quan_ly && ["xoa", "Bỏ vào thùng rác", async () => { try { await goi("DELETE", `${D}/${ma}`); quenDs(); di(""); bao(`Đã bỏ ${c.ten} vào thùng rác.`, { hoanTac: async () => { await goi("POST", `${D}/${ma}/lay-lai`); di(ma); } }); } catch (e) { baoLoi(e); } }, true]])), h("h3", {}, "Cách làm việc"), h("p", { class: "van-tho cg-vai" }, c.vai));
  const sua = async () => tren.replaceChildren(h("h1", {}, "Sửa " + c.ten), await mau(c, (t) => goi("PATCH", `${D}/${ma}`, t), async (kq) => { await lai(); if (kq && !c.quan_ly) bao("Đã gửi Quản lý. Bản đang dùng giữ nguyên tới khi được duyệt."); }, c.quan_ly ? "Lưu" : "Gửi đề nghị"));
  xem();
  goc.append(h("a", { class: "nut-chu cg-ve", href: "#/chuyen-gia" }, bieu("mui_ten", 14), "Mọi chuyên gia"), tren);
  const dung = (b, co) => bam(async () => { await goi("POST", `${D}/${ma}/ban/${b.ma}`, { dung: co }); await lai(); });
  const khac = (b) => [["Tên", "ten"], ["Làm gì", "mo_ta"], ["Cách làm việc", "vai"]].filter(([, k]) => b.ban[k] !== c[k]).map(([t, k]) => [h("p", { class: "nho" }, t), h("p", { class: "ban-moi" }, b.ban[k])]);
  for (const b of c.ban.filter((x) => x.kieu === "de_nghi")) goc.append(h("section", { class: "the-kinh ung-dung" }, h("div", { class: "ud-ten" }, h("h2", {}, `${b.ai} đề nghị sửa`), h("span", { class: "huy cho" }, "Chưa dùng")), b.vi_sao && h("p", {}, b.vi_sao), khac(b),
    h("div", { class: "hang" }, nut("Dùng bản này", dung(b, true), { kieu: "nut-xac-nhan" }), nut("Bỏ", dung(b, false)))));
  // Hỏi máy chủ cùng lúc, khối nào đủ chữ mới đặt vào trang: khối trên về muộn không đẩy khối dưới
  const khoi = KHOI.map((f) => { const o = h("section", { class: "the-kinh ung-dung" }); return f(o, c, lai).catch((e) => o.replaceChildren(khoiLoi(e))).then(() => o); });
  for (const o of khoi) goc.append(await o);
  const cu = c.ban.filter((x) => x.kieu === "cu");
  if (cu.length) goc.append(h("details", { class: "viec-xong" }, h("summary", {}, bieu("mui_ten", 16), `Các bản trước (${cu.length})`), h("ul", { class: "ds-the" }, cu.map((b) => h("li", { class: "the-kinh ung-dung" }, h("p", { class: "nho" }, `Dùng tới ${ngayGio(b.luc)}`), khac(b), h("div", { class: "hang" }, nut("Quay lại bản này", dung(b, true))))))));
}

// Việc từng người đang làm, vừa làm, sắp làm. Số lượt tính trong 30 ngày qua
async function veNhip(cho) {
  const khung = h("div"), KQ = { xong: "", loi: "Hỏng", dung: "Đã dừng" };
  cho.replaceChildren(khung);
  const viec = (v) => [v.hoi_thoai ? h("a", { href: `#/tro-chuyen/${v.hoi_thoai}/${v.tin}` }, v.ten || "Cuộc chưa đặt tên") : v.ten, h("span", { class: "nho" }, [ngayGio(v.luc), v.vi, KQ[v.trang_thai]].filter(Boolean).join(" · "))];
  const dong = (c) => h("li", {}, h("a", { class: "cg-mo", href: "#/chuyen-gia/" + c.ma }, anhCg(c), h("strong", {}, c.ten)), h("dl", {}, h("div", {}, h("dt", {}, "Đang làm"), h("dd", {}, c.dang.length ? c.dang.map((v) => h("p", { class: "dang" }, viec(v))) : "Không")),
    h("div", {}, h("dt", {}, "Vừa làm"), h("dd", {}, c.gan ? viec(c.gan) : "Chưa có")), h("div", {}, h("dt", {}, "Sắp làm"), h("dd", {}, c.toi ? [c.toi.ten, h("span", { class: "nho" }, ngayGio(c.toi.luc))] : "Không có lịch")), h("div", {}, h("dt", { title: "Trong 30 ngày qua" }, "Lượt"), h("dd", {}, String(c.luot)))));
  const nap = async () => {
    const ds = await lay(D + "/nhip"), co = ds.filter((c) => c.dang.length || c.gan || c.toi), im = ds.filter((c) => !co.includes(c)), moKhung = khung.querySelector("details")?.open;
    khung.replaceChildren(co.length ? h("ul", { class: "cg-nhip the-kinh" }, co.map(dong)) : h("p", { class: "nho" }, "30 ngày qua chưa ai làm việc gì."), im.length ? h("details", { class: "viec-xong", open: moKhung }, h("summary", {}, bieu("mui_ten", 16), `Chưa làm gì (${im.length})`), h("p", {}, im.map((c) => c.ten).join(", "))) : "");
  };
  await nap().catch((e) => khung.replaceChildren(khoiLoi(e, () => veNhip(cho))));
  const hen = setInterval(() => { if (!khung.isConnected) return clearInterval(hen); if (!document.hidden) nap().catch(() => {}); }, 5000);
}

export const trang = [{ dsCon: ["nhip"], ma: "chuyen-gia", ten: "Chuyên gia", bt: "chuyen_gia", nhom: "lam", thu: 6, rong: true, tenThe: "Mọi chuyên gia", tu: "nhân viên trợ lý nhịp", ta: "Mỗi người giỏi một nghề. Bấm để nói chuyện riêng, hoặc cứ hỏi Zero, Zero tự nhờ. Trong trò chuyện gõ @ rồi tên để gọi đúng người.", cach: ["Bấm Thêm chuyên gia, viết nghề và cách làm việc. Nói với Zero cũng được.", "Mở Hồ sơ, tài liệu để thêm bảng giá, quy định, mẫu.", "Xem ai đang bận ở dòng Ai đang làm gì."], ve }];

// ---------- phần việc của chuyên gia, trên câu trả lời ----------
const TT = { cho: "đợi tới lượt", dang: "đang làm", xong: "xong", loi: "chưa xong", dung: "đã dừng" }, hang = new Map();
function taoPhan() {
  const dau = h("summary"), than = h("div", { class: "cg-phan" });
  let v, huy = null, daMo = "";
  const nap = async () => {
    if (!el.open || !v.hoi_thoai || daMo === v.tin) return;
    daMo = v.tin;
    try {
      const { taoTinZero } = await import("../tin.js"), t = (await lay("/hoi-thoai/" + v.hoi_thoai)).tin.find((x) => x.ma === v.tin);
      const o = taoTinZero({ ...t, ai: null }, [], { doi() {}, chiXem: true });
      than.replaceChildren(h("details", { class: "nho" }, h("summary", {}, "Lời giao"), h("p", { class: "van-tho" }, v.giao)), o.el);
      if (t.trang_thai === "dang") { huy = new AbortController(); theoLuong(v.hoi_thoai, o, huy.signal); }
    } catch (e) { daMo = ""; than.replaceChildren(khoiLoi(e, nap)); }
  };
  const el = h("details", { class: "buoc cg-viec", ontoggle: () => { if (el.open) nap(); else if (huy) { huy.abort(); huy = null; daMo = ""; } } }, dau, than);
  return { el, dat(moi) {
    v = moi;
    el.classList.toggle("loi", v.trang_thai === "loi");
    dau.replaceChildren(anhCg(v, "nho"), h("span", { class: "buoc-nhan" }, h("strong", {}, v.ten), " " + (TT[v.trang_thai] || "") + ": " + v.giao), v.trang_thai === "dang" || v.trang_thai === "cho" ? h("span", { class: "xoay" }) : "", bieu("mui_ten", 14));
    if (!v.hoi_thoai) than.replaceChildren(h("p", { class: "nho" }, "Chưa bắt đầu."));
    nap();
  } };
}
export function dauTin(tin) {
  const theo = (tin.mang?.cong_su || []).filter((v) => v.trang_thai === "theo"), ds = (tin.mang?.cong_su || []).filter((v) => v.trang_thai !== "theo");
  if (theo.length && !ds.length) return h("p", { class: "nho cg-theo" }, "Làm theo cách của ", theo.map((v) => h("a", { href: "#/chuyen-gia/" + v.ma }, anhCg(v, "nho"), v.ten)));
  if (!ds.length) return null;
  if (!hang.has(tin.ma)) hang.set(tin.ma, []);
  const co = hang.get(tin.ma);
  ds.forEach((v, i) => (co[i] ??= taoPhan()).dat(v));
  return h("div", { class: "cg-cac-phan", role: "group", "aria-label": "Các chuyên gia" }, co.map((x) => x.el));
}

// ---------- thẻ dưới câu trả lời: đề xuất chuyên gia, hẹn ngày xem lại ----------
export function duoiTin(tin) {
  const cg = tin.trang_thai === "xong" && tin.mang?.de_xuat_cg, hen = tin.trang_thai === "xong" && tin.mang?.hen;
  if (!cg && !hen) return null;
  const o = h("div", { class: "cg-duoi" });
  const lam = (duong, kho, moi) => bam(async () => { Object.assign(kho, moi(await goi("POST", D + duong, { tin: tin.ma })), { xong: 1 }); quenDs(); ve_(); });
  const ve_ = () => o.replaceChildren(...[
    cg && (cg.xong ? h("div", { class: "da-nho" }, bieu("chuyen_gia", 16), h("span", {}, h("strong", {}, cg.ten), cg.sua ? " có một bản mới đang đợi thử." : cg.cho ? " đã gửi Quản lý duyệt." : ` đã có mặt. Gõ @${cg.ten} để hỏi.`), cg.vua_lap && nut("Hoàn tác", bam(async () => { await goi("DELETE", `${D}/${cg.chuyen_gia}`); quenDs(); o.replaceChildren(h("div", { class: "da-nho" }, bieu("dong", 16), h("span", {}, `Đã bỏ ${cg.ten}. Lấy lại được trong 30 ngày ở trang Chuyên gia.`))); }), { kieu: "nut-chu" }), h("a", { class: "nut-chu", href: "#/chuyen-gia/" + cg.chuyen_gia }, "Xem"))
      : h("section", { class: "the-hoi", "aria-label": "Đề xuất chuyên gia" }, h("div", { class: "the-dau" }, bieu("chuyen_gia", 20), h("strong", {}, (cg.sua ? "Sửa cách làm việc của " : "Thêm chuyên gia ") + cg.ten)), h("p", {}, cg.vi_sao || cg.mo_ta), h("details", {}, h("summary", { class: "nut-chu" }, "Xem cách làm việc"), h("p", { class: "ban-moi" }, cg.vai)),
        h("div", { class: "hang" }, nut(cg.sua ? "Đưa vào hồ sơ" : "Tạo", lam("/de-xuat", cg, (r) => ({ chuyen_gia: r.ma, cho: !!r.cho })), { kieu: "nut-xac-nhan" })))),
    hen && (hen.xong ? h("div", { class: "da-nho" }, bieu("viec", 16), h("span", {}, `Đã đặt: ${hen.ten}, ${hen.luc}.`), h("a", { class: "nut-chu", href: "#/viec" }, "Xem"))
      : h("div", { class: "hang cg-hen" }, h("span", {}, hen.ten), nut("Đặt lịch " + hen.luc.replace("Một lần, ", ""), lam("/hen", hen, () => ({})), { bt: "viec" })))].filter(Boolean));
  ve_();
  return o;
}

// ---------- ô soạn: gọi @tên, chọn model cho cuộc này ----------
let khoaModel = ""; // chỗ nhớ lựa chọn của cuộc đang mở
const docModel = () => { try { return JSON.parse(localStorage.getItem(khoaModel)); } catch { return null; } };
export const kemGui = () => { const m = docModel(); return m ? { cong_su: { may: m.may, model: m.model } } : {}; };

let model = { nao: "", luc: 0, ds: [] }; // các máy của bộ não đang mở, lần đọc gần nhất
const layModel = async () => { const nao = phien.boNao; model = { nao, ds: await lay("/model/cuoc"), luc: Date.now() }; localStorage.setItem("zero.model_dang." + nao, tenDang()); return model.ds; };
const tenDang = () => (model.nao === phien.boNao && model.ds[0]?.dang) || localStorage.getItem("zero.model_dang." + phien.boNao) || "Model";

// Tên model đang trả lời, đứng cạnh nút gửi; bấm là đổi cho riêng cuộc này
function nutModel(soan) {
  const ten = h("span"), b = h("button", { type: "button", class: "soan-model", "aria-haspopup": "menu", onclick: bam(mo) }, ten, bieu("mui_xuong", 14));
  async function mo() {
    const ds = await layModel(), nay = docModel();
    const chon = (moi) => () => { if (moi) localStorage.setItem(khoaModel, JSON.stringify(moi)); else localStorage.removeItem(khoaModel); m.hidePopover(); veLai(); if (!matchMedia("(pointer: coarse)").matches) soan.o.focus(); };
    const dong = (ten_, nghia, moi, co) => h("button", { type: "button", role: "menuitemradio", "aria-checked": String(co), onclick: chon(moi) }, h("span", {}, ten_, nghia && h("small", {}, nghia)), co && bieu("xong", 16));
    const m = h("div", { class: "tep-don don-model", popover: "auto", role: "menu", "aria-label": "Model cho cuộc này" }, dong("Theo bộ não", ds[0]?.dang && "Đang là " + ds[0].dang, null, !nay),
      ds.filter((x) => x.model.length).map((x) => [h("p", {}, x.ten), x.model.map((c) => dong(c.ten, c.nghia, { may: x.may, model: c.ma, ten: c.ten }, nay?.may === x.may && nay.model === c.ma))]),
      phien.toi.nguoi.la_chu && h("a", { role: "menuitem", href: "#/model", onclick: () => m.hidePopover() }, "Mức suy luận, model của bộ não", bieu("mui_ten", 14)));
    m.addEventListener("beforetoggle", (e) => { if (e.newState === "closed" && m.contains(document.activeElement)) b.focus({ preventScroll: true }); }); // đóng bằng Esc thì con trỏ về nút đã mở
    m.addEventListener("toggle", (e) => { if (e.newState === "closed") boSau(m); });
    m.addEventListener("keydown", (e) => { const cac = [...m.querySelectorAll("button, a")], d = { ArrowDown: 1, ArrowUp: -1 }[e.key]; if (d) { e.preventDefault(); cac[(cac.indexOf(document.activeElement) + d + cac.length) % cac.length].focus(); } });
    document.body.append(m); m.showPopover();
    const r = b.getBoundingClientRect(), len = r.top > innerHeight - r.bottom; // phía nào rộng hơn thì mở về phía đó
    m.style.maxHeight = (len ? r.top : innerHeight - r.bottom) - 16 + "px";
    m.style.left = Math.max(8, Math.min(r.right, innerWidth - 8) - m.offsetWidth) + "px"; m.style.top = (len ? r.top - m.offsetHeight - 6 : r.bottom + 6) + "px";
    conTroVao(m.querySelector("[aria-checked=true]") || m.querySelector("button"));
    veLai();
  }
  const veLai = () => { const m = docModel(); ten.textContent = m ? m.ten : tenDang(); b.classList.toggle("co-model", !!m); b.title = m ? `Cuộc này dùng ${m.ten}, bấm để đổi` : "Đổi model cho cuộc này"; b.setAttribute("aria-label", `Model: ${ten.textContent}. Đổi model cho cuộc này`); };
  soan.chonModel = () => b.click();
  soan.mucThem.push(["chuyen_gia", "Gọi một chuyên gia", () => soan.go("@"), () => !soan.o.value]);
  soan.o.addEventListener("doi-cuoc", ({ detail: { moi, mo: moCuoc } }) => {
    const cu = docModel(), khoaCu = khoaModel;
    khoaModel = moi.replace("zero.nhap.", "zero.model.");
    if (!moCuoc && cu) { localStorage.removeItem(khoaCu); localStorage.setItem(khoaModel, JSON.stringify(cu)); } // cuộc mới vừa có mã: mang lựa chọn theo
    veLai();
    if (model.nao !== phien.boNao || Date.now() - model.luc > 60_000) layModel().then(veLai, () => {}); // mạng lỗi thì giữ tên lần trước
  });
  return b;
}

function goiTen(soan) {
  const o = soan.o, bang = h("ul", { class: "cg-goi", role: "listbox", "aria-label": "Gọi chuyên gia", hidden: true });
  let khop = [], i = 0, tu = 0, lan = 0, khongAi = ""; // khongAi: tên đang gõ mà không ai khớp
  const dong = () => { bang.hidden = true; khop = []; khongAi = ""; };
  const chon = (c) => { const sau = o.value.slice(o.selectionStart); o.value = `${o.value.slice(0, tu)}@${c.ten} ${sau.trimStart()}`; const den = tu + c.ten.length + 2; dong(); o.focus(); o.setSelectionRange(den, den); o.dispatchEvent(new Event("input")); };
  const veBang = () => { bang.hidden = !khop.length && !khongAi; bang.replaceChildren(...khop.map((c, j) => h("li", { role: "option", "aria-selected": String(j === i), onpointerdown: (e) => { e.preventDefault(); chon(c); } }, anhCg(c, "nho"), h("span", {}, h("strong", {}, c.ten), " ", h("span", { class: "nho" }, c.mo_ta)))),
    ...(khongAi ? [h("li", { class: "cg-khong-ai", role: "option", "aria-selected": "false", onpointerdown: (e) => { e.preventDefault(); if (!soan.goiDuoc) { dong(); di("moi"); } } }, h("span", {}, `Chưa có ai tên ${khongAi}${soan.goiDuoc ? " trong team này" : ""}.`), !soan.goiDuoc && h("strong", {}, "Thêm chuyên gia"))] : [])); };
  const doc = async () => { dsGoi = (await lay(D)).ds; taiGoi = Date.now(); };
  // Gõ đầu một từ bất kỳ trong tên cũng ra: "@Thương" thấy Cô Thương
  const tim = (ds, q) => ds.filter((c) => (" " + thuong(c.ten)).includes(" " + q)).slice(0, 6);
  o.addEventListener("input", async () => {
    const m = /(^|\s)@([^@\n]{0,40})$/.exec(o.value.slice(0, o.selectionStart)), lan_ = ++lan;
    if (!m || (!soan.goiDuoc && o.value.slice(0, m.index).trim())) return dong(); // cuộc thường: chỉ gọi ở đầu câu
    const q = thuong(m[2]), cu = taiGoi;
    let ds = soan.goiDuoc;
    if (!ds) try {
      if (!dsGoi || Date.now() - taiGoi > 30000) await doc();
      if (!tim(dsGoi, q).length && q && taiGoi === cu && Date.now() - taiGoi > 2000) await doc(); // có thể vừa thêm ở máy khác, hay Zero vừa lập
      ds = dsGoi;
    } catch { return; }
    if (lan_ !== lan) return;
    tu = m.index + m[1].length; i = 0; khop = tim(ds, q);
    khongAi = !khop.length && m[2].trim() && m[2].trim().split(/\s+/).length < 3 && !ds.some((c) => q.startsWith(thuong(c.ten))) ? m[2].trim() : "";
    veBang();
  });
  o.addEventListener("keydown", (e) => {
    if (bang.hidden || e.isComposing) return;
    if (khongAi) { // cả ô mới có một cái tên chưa ai mang: Enter lúc này là gõ dở, chưa phải gửi
      if (e.key === "Escape") dong(); else if (e.key !== "Enter" || e.shiftKey || o.value.trim() !== "@" + khongAi) return;
      e.preventDefault(); e.stopImmediatePropagation(); return;
    }
    if (e.key === "ArrowDown" || e.key === "ArrowUp") { i = (i + (e.key === "ArrowDown" ? 1 : khop.length - 1)) % khop.length; veBang(); } else if (e.key === "Enter" || e.key === "Tab") chon(khop[i]); else if (e.key === "Escape") dong(); else return;
    e.preventDefault(); e.stopImmediatePropagation();
  }, true);
  o.addEventListener("blur", dong);
  soan.el.prepend(bang);
}
export const oSoan = (soan) => { goiTen(soan); return nutModel(soan); };

// ---------- nhờ một chuyên gia khác góp ý câu trả lời này ----------
export const nutTin = (tin, khung) => tin.trang_thai === "xong" && tin.chu && khung.gui && nut("Góp ý", bam(async () => {
  const ds = (khung.phong?.() || (await lay(D)).ds).filter((c) => c.ma !== (tin.ai?.ma || ""));
  if (!ds.length) return bao("Chưa có chuyên gia nào để hỏi ý.", { nutThem: ["Thêm", () => di("moi")] });
  const d = hop("Nhờ ai góp ý?", h("div", { class: "ds-gan" }, ds.map((c) => h("button", { type: "button", class: "cg-mo cg-chon", onclick: () => { d.close(); khung.gui(`@${c.ten} đọc câu trả lời ngay trên rồi góp ý: chỗ nào chưa đúng, còn thiếu gì, nên sửa ra sao.`).catch(() => {}); } }, anhCg(c), h("span", {}, h("strong", {}, c.ten), c.mo_ta && h("span", { class: "nho" }, c.mo_ta))))));
}), { bt: "chuyen_gia", kieu: "nut-chu", title: "Nhờ một chuyên gia đọc lại câu này" });
