// Trang Của tôi: việc mình tự làm, lịch hẹn, thói quen. Của riêng từng người, kể cả Chủ cũng không xem được của người khác.
import { NET, h, bieu, nut, nutHinh, congTac, khoiLoi, bieuMau, oNhap, bao, baoLoi, hop, thuong, gonTen, escDong, khungDs, conTrong } from "../dom.js";
import { goi, lay } from "../goi.js";
import { troi } from "../troi.js";
import { ngayGio, hoaDau } from "../ngay-gio.js";

Object.assign(NET, {
  cua_toi: "M22 11.1V12a10 10 0 1 1-5.9-9.1M22 4 12 14l-3-3",
  lich: "M8 2v4M16 2v4M3 10h18M5 4h14a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2Z",
  sao: "m12 2 3.1 6.3 6.9 1-5 4.9 1.2 6.8-6.2-3.2L5.8 21 7 14.2 2 9.3l6.9-1Z",
  huy_hieu: "M18 8A6 6 0 1 1 6 8a6 6 0 0 1 12 0ZM15.5 12.9 17 22l-5-3-5 3 1.5-9.1",
  tia: "M13 2 3 14h9l-1 8 10-12h-9Z",
});
const THU = ["T2", "T3", "T4", "T5", "T6", "T7", "CN"], THU_DAI = ["thứ Hai", "thứ Ba", "thứ Tư", "thứ Năm", "thứ Sáu", "thứ Bảy", "Chủ nhật"];
const LOAI = [["viec", "Việc cần làm"], ["hen", "Lịch hẹn"], ["thoi_quen", "Thói quen"]];
const NHAC = [["-1", "Không nhắc"], ["0", "Đúng giờ"], ["10", "Trước 10 phút"], ["30", "Trước 30 phút"], ["60", "Trước 1 giờ"], ["120", "Trước 2 giờ"], ["1440", "Trước 1 ngày"]];
const LAP = [["", "Không lặp"], ["ngay", "Mỗi ngày"], ["tuan", "Mỗi tuần"], ["thang", "Mỗi tháng"], ["nam", "Mỗi năm"]];
const duong = (m) => "/cua-toi/" + m.ma;
const ngayMay = (d) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;

// Lời nhắc trong chuông và thông báo nổi có nút xong ngay tại chỗ
const daBam = new Set(); // chuông vẽ lại danh sách sau mỗi lần có tin, nút đã bấm thì vẫn là đã xong
export function nutChuong(b) {
  if (!b.viec.startsWith("cua-toi/")) return null;
  const khoa = b.viec.slice(8), xong = () => { o.disabled = true; o.replaceChildren(bieu("xong", 15), "Đã xong"); };
  const o = nut("Xong", async (e) => {
    e.stopPropagation(); o.disabled = true;
    try { bao((await goi("POST", "/cua-toi/nhac", { khoa })).chu); daBam.add(khoa); xong(); lamMoi?.(); } catch (x) { o.disabled = false; baoLoi(x); }
  }, { bt: "xong", kieu: "vt-nhac-xong" });
  if (daBam.has(khoa)) xong();
  return o;
}

let lamMoi; // trang đang mở thì nạp lại sau khi bấm ở chuông

// ---------- chữ ngày giờ ----------
function noiHan(han, nay) {
  const chu = ngayGio(han, { nay: new Date(nay.slice(0, 10) + "T12:00") });
  return han.length > 10 ? chu : hoaDau(chu);
}
// Việc đã quá hạn: "Trễ 6 ngày", trong hôm nay thì nói giờ đã qua
function noiTre(han, nay) { const n = Math.round((new Date(nay.slice(0, 10)) - new Date(han.slice(0, 10))) / 864e5); return n > 0 ? `Trễ ${n} ngày` : `Trễ, hẹn ${noiHan(han, nay)}`; }

// ---------- chúc mừng: nhẹ, một giây, không chắn gì ----------
// Lời chúc và câu báo vừa xong là một lời báo, để "Hoàn tác" không bị lời chúc thay mất
function mung(cho, ds, vua = "", hoanTac) {
  if (!ds?.length) return;
  bao([vua, h("strong", {}, ds.join(". ") + "!"), " Giỏi lắm."], { hoanTac });
  if (matchMedia("(prefers-reduced-motion: reduce)").matches || !cho?.isConnected) return;
  const r = cho.getBoundingClientRect(), phao = h("div", { class: "vt-phao", "aria-hidden": "true", style: `left:${r.left + r.width / 2}px;top:${r.top + r.height / 2}px` },
    Array.from({ length: 14 }, (_, i) => h("i", { style: `--g:${i * 26}deg;--x:${34 + (i % 4) * 11}px` })));
  document.body.append(phao);
  setTimeout(() => phao.remove(), 900);
}

const oTich = (co, nhan, doi, them = {}) => {
  const o = h("input", { type: "checkbox", class: "vt-tich", "aria-label": nhan, checked: co, ...them });
  o.addEventListener("change", async () => {
    o.disabled = true;
    try { await doi(o.checked, o); } catch (e) { o.checked = !o.checked; baoLoi(e); }
    o.disabled = false;
  });
  return o;
};
const chonThu = (co, nhan) => {
  const o = THU.map((t, i) => h("input", { type: "checkbox", checked: co.includes(i), "aria-label": THU_DAI[i] }));
  return { el: h("div", { class: "cac-thu", role: "group", "aria-label": nhan }, o.map((x, i) => h("label", { class: "o-thu" }, x, h("span", {}, THU[i])))), doc: () => o.flatMap((x, i) => (x.checked ? [i] : [])) };
};
const chon = (ds, co) => h("select", {}, ds.map(([m, t]) => h("option", { value: m, selected: m === co }, t)));

// ---------- sửa đủ mọi phần ----------
function hopSua(m, xong) {
  const quen = m.loai === "thoi_quen", ten = h("input", { type: "text", required: true, maxlength: "200", value: m.ten }), ghi = h("textarea", { rows: "3", maxlength: "4000", value: m.ghi_chu });
  const ngay = h("input", { type: "date", value: (m.han || "").slice(0, 10), required: m.loai === "hen" }), gio = h("input", { type: "time", value: (m.han || "").slice(11), required: m.loai === "hen" });
  const cNhac = m.nhac_truoc == null ? "-1" : String(m.nhac_truoc), nhac = chon(NHAC.some(([p]) => p === cNhac) ? NHAC : [...NHAC, [cNhac, `Trước ${cNhac} phút`]], cNhac);
  const lap = chon(LAP, m.lap?.kieu || ""), thuLap = chonThu(m.lap?.thu || [], "Lặp vào"), oThu = h("div", {}, thuLap.el), thu = chonThu(m.thu.length ? m.thu : [0, 1, 2, 3, 4, 5, 6], "Ngày phải làm");
  const nghi = h("input", { type: "number", min: "0", max: "15", value: String(m.nghi) }), sao = h("input", { type: "checkbox", checked: m.sao }), buoc = h("textarea", { rows: "3", value: m.buoc.map((b) => b.ten).join("\n"), placeholder: "Mỗi dòng một bước" });
  const docHan = h("p", { class: "nho", "aria-live": "polite" }), veHan = () => { docHan.textContent = ngay.value ? `Vào ${noiHan(ngay.value + (gio.value ? "T" + gio.value : ""), ngayMay(new Date())).replace(/^Hôm|^Ngày/, (x) => x.toLowerCase())}.` : ""; };
  for (const o of [ngay, gio]) o.addEventListener("input", veHan); veHan();
  const veLap = () => { oThu.hidden = lap.value !== "tuan"; };
  lap.addEventListener("change", veLap); veLap();
  function docLap(d) {
    if (!lap.value) return null;
    const n = new Date((d || ngayMay(new Date())) + "T00:00"), t = thuLap.doc();
    return { kieu: lap.value, gio: gio.value || "08:00", ...(lap.value === "tuan" ? { thu: t.length ? t : [(n.getDay() + 6) % 7] } : {}), ...(["thang", "nam"].includes(lap.value) ? { ngay: n.getDate() } : {}), ...(lap.value === "nam" ? { thang: n.getMonth() + 1 } : {}) };
  }
  const d = hop("Sửa " + LOAI.find(([k]) => k === m.loai)[1].toLowerCase(), bieuMau([
    oNhap("Tên", ten),
    quen ? [h("p", { class: "sk-nhan" }, "Ngày phải làm"), thu.el, oNhap("Mỗi tháng được nghỉ mấy ngày mà không đứt chuỗi", nghi)] : [
      h("div", { class: "vt-hai" }, oNhap("Ngày", ngay), oNhap("Giờ", gio)), docHan, h("div", { class: "vt-hai" }, oNhap("Nhắc", nhac), oNhap("Lặp lại", lap)), oThu,
      m.loai === "viec" && h("label", { class: "o-chon" }, sao, "Việc quan trọng"), m.loai === "viec" && oNhap("Các bước nhỏ", buoc)],
    oNhap("Ghi chú", ghi)], "Lưu", async () => {
    const luc = ngay.value ? ngay.value + (gio.value ? "T" + gio.value : "") : "", cuBuoc = new Map(m.buoc.map((b) => [b.ten, b.xong])), lapMoi = docLap(ngay.value), doiLap = JSON.stringify(lapMoi) !== JSON.stringify(m.lap && { ...m.lap });
    await goi("PATCH", duong(m), { ten: ten.value, ghi_chu: ghi.value, ...(quen ? { thu: thu.doc(), nghi: Number(nghi.value) || 0 }
      : { nhac_truoc: Number(nhac.value), ...(luc !== (m.han || "") ? { luc } : {}), ...(doiLap ? { lap: lapMoi || {} } : {}), sao: sao.checked, buoc: buoc.value.split("\n").map((t) => t.trim()).filter(Boolean).map((t) => ({ ten: t, xong: !!cuBuoc.get(t) })) }) });
    d.close(); await xong();
  }, nut("Thôi", () => d.close())));
  ten.focus(); ten.select();
}

// ---------- một mục ----------
function dongMuc(m, k) {
  const chiTiet = h("div", { class: "vt-chi-tiet khoi", hidden: true }), nutMo = nutHinh("mui_ten", "Xem thêm: " + m.ten, () => mo(chiTiet.hidden), { class: "vt-mo", "aria-expanded": "false" });
  const mo = (co) => { chiTiet.hidden = !co; nutMo.setAttribute("aria-expanded", String(co)); co ? k.dangMo.add(m.ma) : k.dangMo.delete(m.ma); };
  const lam = (viec) => async (e) => { const b = e.currentTarget; b.disabled = true; try { await viec(); } catch (x) { baoLoi(x); } b.disabled = false; };
  const hoanTac = (doi) => async () => { await goi("POST", "/cua-toi/hoan-tac/" + doi); await k.napLai(); }, lui = (doi, chu) => doi && bao(chu, { hoanTac: hoanTac(doi) });
  const tich = async (co, o, ngay) => {
    const r = await goi("POST", duong(m) + "/xong", { co, ngay });
    const quen = m.loai === "thoi_quen", vua = `Xong: ${gonTen(m.ten)}. `;
    if (co) { o.classList.add("vua"); mung(o, r.mung, quen ? "" : vua, !quen && r.doi ? hoanTac(r.doi) : undefined); }
    if (!quen && !(co && r.mung.length)) lui(r.doi, co ? vua.trim() : "Đã bỏ dấu xong.");
    // Việc vừa xong đứng yên cho mắt kịp thấy dấu tích, mờ đi, rồi dòng dưới mới trôi lên
    const di = co && !quen && el.isConnected;
    if (di) { k.giu = performance.now() + 700; el.classList.add("vt-xong"); await new Promise((x) => setTimeout(x, 450)); el.classList.add("vt-di"); await new Promise((x) => setTimeout(x, 150)); k.giu = 0; k.troi = true; } else await new Promise((x) => setTimeout(x, co ? 260 : 0));
    await k.nap();
  };
  const xoa = lam(async () => { const r = await goi("DELETE", duong(m)); await k.nap(); lui(r.doi, `Đã xoá "${gonTen(m.ten)}".`); });
  const xongBuoc = m.buoc.filter((b) => b.xong).length, zero = m.zero;
  const phu = [m.han && h("span", { class: m.qua && m.loai === "viec" ? "vt-qua" : "" }, m.qua && m.loai === "viec" ? noiTre(m.han, k.nay) : noiHan(m.han, k.nay)), m.lap_chu && h("span", {}, "Lặp ", m.lap_chu), m.buoc.length > 0 && h("span", {}, `${xongBuoc}/${m.buoc.length} bước`),
    zero && h("span", { class: "vt-zero" }, { doi: "Zero sắp làm", dang: "Zero đang làm", cho_lai: "Zero đang làm", xong: "Zero đã làm, xem kết quả", hong: "Zero chưa làm được", chua_lam: "Chưa làm, thẻ hỏi chưa được Đồng ý", dung: "Đã dừng" }[zero.trang_thai] || "Đã giao Zero")];
  if (m.loai === "thoi_quen") phu.push(h("span", {}, m.chuoi ? `${m.chuoi} ngày liền` : "Chưa có chuỗi"), m.chuoi > 0 && m.toi_moc && h("span", {}, `còn ${m.toi_moc - m.chuoi} tới mốc ${m.toi_moc}`), m.nghi > 0 && h("span", {}, `còn được nghỉ ${m.con_nghi} ngày`));
  const hom = k.nay.slice(0, 10), xongHom = m.loai === "thoi_quen" && m.tuan.at(-1).xong;
  chiTiet.append(...[m.ghi_chu && h("p", { class: "vt-ghi" }, m.ghi_chu),
    m.buoc.length > 0 && h("ul", { class: "vt-buoc" }, m.buoc.map((b, i) => h("li", {}, h("label", { class: "o-chon" }, oTich(b.xong, b.ten, async (co) => { await goi("PATCH", duong(m), { buoc: m.buoc.map((x, j) => (j === i ? { ...x, xong: co } : x)) }); await k.nap(); }), h("span", {}, b.ten))))),
    m.loai === "thoi_quen" && h("div", { class: "vt-tuan", role: "group", "aria-label": "Bảy ngày qua" }, m.tuan.map((t) => h("label", { class: t.can ? "" : "khong-can" }, h("span", {}, THU[t.thu]), oTich(t.xong, `${THU_DAI[t.thu]} ${t.ngay.slice(8)}/${t.ngay.slice(5, 7)}`, (co, o) => tich(co, o, t.ngay))))),
    m.dai_nhat > m.chuoi && h("p", { class: "nho" }, `Dài nhất từng có: ${m.dai_nhat} ngày.`),
    h("div", { class: "hang" }, !m.xong_luc && nut("Sửa", () => hopSua(m, k.nap), { bt: "sua" }),
      m.loai === "viec" && !m.xong_luc && (zero ? nut("Lấy về tự làm", lam(async () => { await goi("POST", duong(m) + "/lay-ve"); await k.nap(); }), { bt: "thu_lai" })
        : nut("Giao cho Zero", lam(async () => { await goi("POST", duong(m) + "/giao"); await k.nap(); bao("Zero làm trong vòng một phút nữa, xong thì báo ở chuông."); }), { bt: "tia" })),
      zero?.hoi_thoai && h("a", { class: "nut", href: `#/tro-chuyen/${zero.hoi_thoai}${zero.tin ? "/" + zero.tin : ""}` }, "Xem Zero làm"), nut("Xoá", xoa, { bt: "xoa", kieu: "nut-nguy" }))].filter(Boolean));
  const el = h("li", { "data-ma": m.ma, class: m.xong_luc || xongHom ? "vt-xong" : "" }, h("div", { class: "vt-dong" },
    oTich(!!m.xong_luc || xongHom, (m.loai === "thoi_quen" ? "Hôm nay đã làm: " : "Xong: ") + m.ten, (co, o) => tich(co, o, m.loai === "thoi_quen" ? hom : undefined)),
    h("div", { class: "vt-than", onclick: () => mo(chiTiet.hidden) }, h("p", { class: "vt-ten" }, m.sao && h("span", { class: "vt-sao", role: "img", "aria-label": "Quan trọng" }, bieu("sao", 15)), m.ten), phu.some(Boolean) && h("p", { class: "vt-phu" }, phu)), nutMo), chiTiet);
  if (k.dangMo.has(m.ma)) mo(true);
  return el;
}

const khoiMuc = (ten, ds, k, them) => ds.length > 0 && h("section", { class: "vt-nhom" }, h("h3", {}, ten, h("span", { class: "an-mat" }, ", "), h("span", { class: "nho" }, String(ds.length))), h("ul", { class: "vt-ds" }, ds.map((m) => dongMuc(m, k))), them);

// ---------- thêm nhanh ----------
// Nút "Thêm mới" ở hàng đầu mở ô này, thêm xong thì ô còn đó để thêm tiếp. mo(loại, chữ, giờ) mở sẵn đúng loại
function themNhanh(k) {
  let loai = "viec";
  const ten = h("input", { type: "text", required: true, maxlength: "200", "aria-label": "Tên" }), ngay = h("input", { type: "date", "aria-label": "Ngày" }), gio = h("input", { type: "time", "aria-label": "Giờ" }), thu = chonThu([0, 1, 2, 3, 4, 5, 6], "Ngày phải làm"), them = h("div", { class: "vt-luc" }), doc = h("p", { class: "nho", "aria-live": "polite", hidden: true });
  const lucChon = () => (ngay.value || gio.value ? (ngay.value || ngayMay(new Date())) + (gio.value ? "T" + gio.value : "") : "");
  // Ô ngày hiện theo kiểu của trình duyệt, có máy tháng đứng trước ngày: đọc lại bằng chữ để khỏi nhầm
  const veDoc = () => { const l = loai !== "thoi_quen" && lucChon(); doc.hidden = !l; if (l) doc.textContent = `Vào ${noiHan(l, ngayMay(new Date())).replace(/^Hôm nay|^Ngày mai/, (x) => x.toLowerCase())}.`; };
  for (const o of [ngay, gio]) o.addEventListener("input", veDoc);
  const ve = () => {
    ten.placeholder = { viec: "Việc cần làm, ví dụ: Gọi ngân hàng", hen: "Hẹn gì, ví dụ: Thợ sửa máy lạnh", thoi_quen: "Muốn đều đặn việc gì, ví dụ: Đi bộ 20 phút" }[loai];
    ngay.required = gio.required = loai === "hen";
    them.replaceChildren(...(loai === "thoi_quen" ? [thu.el] : [ngay, gio])); veDoc();
  };
  ve();
  const chonLoai = h("div", { class: "chon-tong", role: "radiogroup", "aria-label": "Loại" }, LOAI.map(([m, t]) => h("label", {}, h("input", { type: "radio", name: "vt-loai", value: m, checked: m === loai, onchange: () => { loai = m; ve(); ten.focus(); } }), h("span", {}, t))));
  const nutMo = nut("Thêm mới", () => (el.hidden ? mo(k.loai) : dong()), { bt: "them", kieu: "nut-xac-nhan", "aria-expanded": "false" });
  const mo = (loai_, chu = ten.value, gio_ = gio.value) => { if (loai_) { loai = loai_; chonLoai.querySelector(`[value="${loai}"]`).checked = true; ve(); } ten.value = chu; gio.value = gio_; veDoc(); el.hidden = false; nutMo.setAttribute("aria-expanded", "true"); ten.focus(); };
  const dong = () => { el.hidden = true; nutMo.setAttribute("aria-expanded", "false"); nutMo.focus(); };
  const f = bieuMau([chonLoai, h("div", { class: "vt-them" }, ten, them), doc], "Thêm", async () => {
    const luc = loai !== "thoi_quen" && lucChon();
    const r = await goi("POST", "/cua-toi", { loai, ten: ten.value, ...(luc ? { luc } : {}), ...(loai === "thoi_quen" ? { thu: thu.doc() } : {}) });
    if (!r.doi) bao("Mục này đã có sẵn.");
    ten.value = ngay.value = gio.value = ""; veDoc(); k.hien(loai); await k.nap(); ten.focus();
  }, nut("Thôi", () => dong()));
  const el = h("div", { class: "the-kinh vt-o-them", hidden: true }, f);
  escDong(el, dong);
  return { el, nut: nutMo, mo };
}

// ---------- trang ----------
async function ve(goc, maTim) {
  const k = { dangMo: new Set(maTim ? [maTim] : []), nay: "", nap, napLai: () => { cu = ""; return nap(); }, ngay: "" }, oTuan = h("div", { class: "vt-ngay", role: "group", "aria-label": "Xem theo ngày" }), dau = h("div", { class: "vt-dau" }), trai = h("div", { class: "vt-cot" }), phai = h("div", { class: "vt-cot" }), cuoi = h("div"), hai = h("div", { class: "vt-hai-cot" }, trai, phai), them = themNhanh(k);
  const tim = h("input", { type: "search", placeholder: "Tìm việc, hẹn, thói quen", "aria-label": "Tìm trong Của tôi", oninput: () => khung.chon("") }), khop = (...chu) => thuong(chu.join(" ")).includes(thuong(tim.value.trim()));
  const khung = khungDs({ nhan: "Lọc Của tôi", tim, nut: them.nut, doi: (ma) => { loc = ma; k.loai = LOAI.some(([l]) => l === ma) ? ma : ""; if (ma) tim.value = ""; if (!["", "viec", "hen"].includes(ma)) k.ngay = ""; if (dNay) dung(dNay); } });
  k.hien = (loai) => { if (tim.value || !["", loai].includes(loc)) { tim.value = ""; khung.chon(""); } }; // vừa thêm một mục mà đang lọc thứ khác thì về Tất cả để thấy nó
  const datLoc = (so = {}) => khung.datLoc([["", "Tất cả", "luoi"], ["viec", "Việc cần làm", "cua_toi"], ["hen", "Lịch hẹn", "lich"], ["thoi_quen", "Thói quen", "tia"], ["qua", "Quá hạn", "canh_bao", "Việc theo hạn"], ["hom", "Hôm nay", "chuong"], ["sau", "Sắp tới", "viec"], ["khong", "Không hạn", "trich_doan"], ["xong", "Đã xong", "xong"]].map(([ma, ten, bt, nhom]) => ({ ma, ten, bt, nhom, so: so[ma] ?? "\u2007" }))); // chưa có dữ liệu thì chừa chỗ một chữ số
  let loc = "", cu = "", hen, ngoai = { ten: "", ds: [] }, loiNgoai = "", lanNgoai = 0;
  goc.classList.add("vt-trang");
  dau.append(h("p", { class: "vt-hom" }, "\u00a0")); // giữ chỗ cho câu đầu và bảy ngày, dữ liệu về là ô Thêm không tụt xuống
  veTuan({ nay: ngayMay(new Date()), viec: [], hen: [] });
  datLoc(); khung.el.classList.add("kd-gon");
  khung.ds.append(them.el, h("div", { class: "vt-tren" }, dau, oTuan), hai, cuoi);
  goc.append(khung.el);

  let dNay;
  const trongNgay = (m) => !k.ngay || m.han?.slice(0, 10) === k.ngay;
  // Bảy ngày tới, mỗi ô một ngày, bấm thì chỉ hiện ngày đó, bấm lần nữa thì hiện lại tất cả.
  function veTuan(d) {
    const cac = Array.from({ length: 7 }, (_, i) => { const x = new Date(d.nay.slice(0, 10) + "T12:00"); x.setDate(x.getDate() + i); return x; });
    if (k.ngay && !cac.some((x) => ngayMay(x) === k.ngay)) k.ngay = "";
    const muc = [...d.viec, ...d.hen, ...ngoai.ds];
    oTuan.replaceChildren(...cac.map((x, i) => {
      const ma = ngayMay(x), so = muc.filter((m) => m.han?.slice(0, 10) === ma).length, ten = i ? THU[(x.getDay() + 6) % 7] : "Nay";
      return h("button", { type: "button", "aria-pressed": String(k.ngay === ma), "data-ngay": ma, "aria-label": `${THU_DAI[(x.getDay() + 6) % 7]} ${x.getDate()}/${x.getMonth() + 1}, ${so ? so + " mục" : "trống"}`, onclick: () => { if (!dNay) return; k.ngay = k.ngay === ma ? "" : ma; dung(dNay); oTuan.querySelector(`[data-ngay="${ma}"]`)?.focus(); } },
        h("span", { class: "nho" }, ten), h("strong", {}, String(x.getDate())), h("span", { class: "vt-cham" }, so ? String(so) : ""));
    }));
  }
  function dung(d) {
    dNay = d;
    const nay = d.nay, hom = nay.slice(0, 10), t = d.thanh_tich;
    k.nay = nay;
    veTuan(d);
    const v = d.viec, qua = v.filter((m) => m.qua), homNay = v.filter((m) => !m.qua && m.han?.slice(0, 10) === hom), sau = v.filter((m) => m.han?.slice(0, 10) > hom), khong = v.filter((m) => !m.han);
    const henNay = d.hen.filter((m) => m.han.slice(0, 10) === hom && !m.qua), conQuen = d.thoi_quen.filter((m) => m.tuan.at(-1).can && !m.tuan.at(-1).xong);
    const con = [qua.length + homNay.length && `${qua.length + homNay.length} việc`, henNay.length && `${henNay.length} lịch hẹn`, conQuen.length && `${conQuen.length} thói quen`].filter(Boolean);
    dau.replaceChildren(h("p", { class: "vt-hom" }, t.hom_nay_sach ? "Hôm nay xong hết rồi. Nghỉ tay thôi." : con.length ? `Hôm nay còn ${con.join(", ")}.` : "Hôm nay trống. Cứ thong thả."),
      ...(d.cai.mung && (t.huy_hieu.length || t.sach_lien > 1) ? [h("div", { class: "vt-huy" }, t.sach_lien > 1 && h("span", { class: "huy tot" }, `${t.sach_lien} ngày sạch liền`), t.huy_hieu.map((x) => h("span", { class: "huy" }, bieu("huy_hieu", 14), x)), t.ke && h("span", { class: "nho" }, t.ke))] : []));
    datLoc({ "": v.length + soHen(d) + d.thoi_quen.length, viec: v.length, hen: soHen(d), thoi_quen: d.thoi_quen.length, qua: qua.length, hom: homNay.length, sau: sau.length, khong: khong.length, xong: d.xong.length + d.lap_xong.length });
    const loc_ = (ds) => ds.filter((m) => khop(m.ten, m.ghi_chu || "")), xong = loc_(d.xong), lapXong = loc_(d.lap_xong), nhom = { qua: ["Quá hạn", loc_(qua)], hom: ["Hôm nay", loc_(homNay)], sau: ["Sắp tới", loc_(sau)], khong: ["Không hạn", loc_(khong)] };
    const oXong = () => [h("ul", { class: "vt-ds" }, xong.map((m) => dongMuc(m, k)), lapXong.map((m) => h("li", { class: "vt-xong" }, h("div", { class: "vt-dong" }, h("p", { class: "vt-ten" }, m.ten), h("span", { class: "nho" }, "hôm nay, việc lặp")))))], coXong = xong.length + lapXong.length;
    trai.hidden = ["hen", "thoi_quen"].includes(loc); phai.hidden = !["", "hen", "thoi_quen"].includes(loc); oTuan.hidden = !["", "viec", "hen"].includes(loc);
    hai.classList.toggle("mot", trai.hidden || phai.hidden);
    const theoNgay = loc_(v.filter(trongNgay)), khong_ = (chu) => h("p", { class: "nho" }, tim.value.trim() ? "Không có việc nào khớp." : chu);
    trai.replaceChildren(...(loc === "xong" ? [coXong ? h("section", { class: "vt-nhom" }, h("h3", {}, "Đã xong", h("span", { class: "an-mat" }, ", "), h("span", { class: "nho" }, String(coXong))), oXong()) : khong_("Chưa có việc nào xong.")]
      : nhom[loc] ? [khoiMuc(...nhom[loc], k) || khong_("Không có việc nào ở mục này.")]
      : [...(k.ngay ? [khoiMuc(noiHan(k.ngay, nay), theoNgay, k), !theoNgay.length && khong_("Ngày này chưa có việc nào."), nut("Xem tất cả", () => { k.ngay = ""; dung(d); }, { kieu: "nut-chu vt-tat-ca" })]
        : Object.values(nhom).map(([ten, ds]) => khoiMuc(ten, ds, k))),
      !v.length ? conTrong("Chưa có việc nào. Bấm thử:", nut("Gọi ngân hàng lúc 4 giờ chiều", () => them.mo("viec", "Gọi ngân hàng", "16:00"))) : !k.ngay && !loc_(v).length && khong_(""),
      coXong > 0 && h("details", { class: "viec-xong", open: k.moXong, ontoggle: (e) => { k.moXong = e.target.open; } }, h("summary", {}, bieu("mui_ten", 16), `Đã xong (${coXong})`), oXong())]).filter(Boolean));
    phai.dataset.nay = nay;
    vePhai(d);
    cuoi.replaceChildren(veCai(d));
  }
  const conHen = (d) => d.hen.filter((m) => !m.qua || m.han.slice(0, 10) === d.nay.slice(0, 10)), soHen = (d) => conHen(d).length + ngoai.ds.length;
  function vePhai(d) {
    const nay = d.nay, cac = [...conHen(d).filter(trongNgay).filter((m) => khop(m.ten, m.ghi_chu || "")).map((m) => [m.han, dongMuc(m, k)]), ...ngoai.ds.filter(trongNgay).filter((x) => khop(x.ten)).map((x) => [x.han, h("li", {}, h("div", { class: "vt-dong vt-ngoai" }, bieu("lich", 18), h("div", { class: "vt-than" }, h("p", { class: "vt-ten" }, x.link ? h("a", { href: x.link, target: "_blank", rel: "noopener noreferrer" }, x.ten) : x.ten), h("p", { class: "vt-phu" }, h("span", {}, noiHan(x.han, nay)), h("span", {}, ngoai.ten)))))])];
    cac.sort((a, b) => (a[0] < b[0] ? -1 : 1));
    const nhom = (ten, ds, trong) => h("section", { class: "vt-nhom" }, h("h3", {}, ten), ds.length ? h("ul", { class: "vt-ds" }, ds) : h("p", { class: "nho" }, trong));
    const quen = d.thoi_quen.filter((m) => khop(m.ten, m.ghi_chu || "")), dangTim = tim.value.trim();
    phai.replaceChildren(...(loc === "thoi_quen" ? [] : [nhom("Lịch hẹn", cac.map((x) => x[1]), dangTim ? "Không có hẹn nào khớp." : k.ngay ? "Ngày này chưa có hẹn nào." : "Chưa có hẹn nào sắp tới."), ...(loiNgoai ? [h("p", { class: "nho" }, loiNgoai)] : [])]),
      ...(loc === "hen" ? [] : [nhom("Thói quen", quen.map((m) => dongMuc(m, k)), dangTim ? "Không có thói quen nào khớp." : "Chưa có thói quen nào.")]));
  }
  function veCai(d) {
    const oLich = h("div");
    const moLich = async () => {
      const ds = await lay("/cua-toi/cac-lich");
      if (!ds.length) return oLich.replaceChildren(h("p", { class: "nho" }, "Chưa có ứng dụng lịch nào đang nối. ", h("a", { href: "#/ung-dung" }, "Nối ở trang Ứng dụng"), ", ví dụ Google Calendar qua Composio."));
      const s = chon([["", "Không xem lịch khác"], ...ds.map((x) => [x.ung_dung, x.ten])], d.cai.lich_ngoai.ung_dung || "");
      s.addEventListener("change", async () => { try { await goi("PATCH", "/cua-toi/cai", { lich_ngoai: s.value }); lanNgoai = 0; cu = ""; await nap(); } catch (e) { baoLoi(e); } });
      oLich.replaceChildren(oNhap("Xem kèm lịch từ", s, "Chỉ đọc. Zero không sửa gì ở lịch đó."));
    };
    return h("details", { class: "viec-xong vt-cai", open: k.moCai, ontoggle: (e) => { k.moCai = e.target.open; if (k.moCai) moLich().catch(baoLoi); } }, h("summary", {}, bieu("mui_ten", 16), "Tuỳ chọn"),
      h("div", { class: "khoi" }, h("label", { class: "hang" }, congTac(d.cai.mung, "Chúc mừng và huy hiệu", async (co) => { await goi("PATCH", "/cua-toi/cai", { mung: co }); await nap(); }), h("span", {}, "Chúc mừng và huy hiệu")), oLich));
  }
  async function napNgoai(d) {
    if (!d.cai.lich_ngoai.ung_dung) { ngoai = { ten: "", ds: [] }; loiNgoai = ""; return; }
    if (Date.now() - lanNgoai < 3e5) return;
    lanNgoai = Date.now();
    try { ngoai = await lay("/cua-toi/lich-ngoai"); loiNgoai = ""; } catch (e) { loiNgoai = [e.loi, e.cach_sua].filter(Boolean).join(" "); }
    if (goc.isConnected) dung(dNay || d);
  }
  async function nap() {
    clearTimeout(hen);
    if (!goc.isConnected) return;
    if (!document.hidden) try {
      const d = await lay("/cua-toi"), moi = JSON.stringify({ ...d, nay: d.nay.slice(0, 15) });
      if (k.giu > performance.now()) { hen = setTimeout(nap, 700); return; } // đang có một việc vừa tích đứng đợi mờ đi
      if (moi !== cu && !goc.querySelector("select:focus")) { cu = moi; if (k.troi) troi(hai, () => [...hai.querySelectorAll("li[data-ma], .vt-nhom > h3")].filter((x) => x.checkVisibility()), () => dung(d), (x) => x.dataset.ma || x.firstChild.data); else dung(d); }
      k.troi = false;
      napNgoai(d);
      if (maTim) { const t = goc.querySelector(`[data-ma="${CSS.escape(maTim)}"]`); maTim = null; if (t) { t.scrollIntoView({ block: "center" }); t.classList.add("chi-vao"); } }
    } catch (e) { if (!cu) trai.replaceChildren(khoiLoi(e, nap)); }
    clearTimeout(hen);
    hen = setTimeout(nap, 5000);
  }
  lamMoi = nap;
  await nap();
}

// ---------- dưới câu trả lời ----------
export function duoiTin(tin) {
  const cac = tin.trang_thai !== "dang" && tin.mang?.viec_toi;
  return cac?.length ? h("div", {}, cac.map((c) => {
    const o = h("div", { class: "da-nho vt-bn" });
    let doi = c.doi, lui = false, xong = false;
    const bam = (viec) => async (e) => { const b = e.currentTarget; b.disabled = true; try { await viec(b); ve(); } catch (x) { b.disabled = false; b.checked = false; baoLoi(x); } };
    const ve = () => o.replaceChildren(...[bieu(lui ? "dong" : "xong", 16), h("span", {}, h("strong", {}, lui ? "Đã hoàn tác: " : c.chu + ": "), c.dong, ".", c.mung?.length > 0 && !lui && h("strong", {}, " " + c.mung.join(". ") + "!")),
      !lui && !xong && c.loai === "viec" && ["Đã thêm", "Đã sửa"].includes(c.chu) && h("label", { class: "o-chon vt-tich-chat" }, h("input", { type: "checkbox", class: "vt-tich", onchange: bam(async (b) => { const r = await goi("POST", duong(c) + "/xong", { co: true }); xong = true; doi = r.doi; mung(b, r.mung); }) }), "Xong"),
      xong && !lui && h("span", { class: "huy tot" }, "Xong"),
      nut(lui ? "Làm lại" : "Hoàn tác", bam(async () => { doi = (await goi("POST", "/cua-toi/hoan-tac/" + doi)).doi; lui = !lui; }), { kieu: "nut-chu" }), h("a", { class: "nut-chu", href: "#/cua-toi/" + c.ma }, "Xem")].filter(Boolean));
    ve();
    if (!c.nhac || lui) return o;
    const nhom = h("div", {}, o); // có giờ nhắc: nhắc mà không ai nghe thì như không nhắc
    import("./thong_bao_day.js").then((m) => m.moiBao()).then((x) => x && nhom.append(x), () => {});
    return nhom;
  })) : null;
}

export const trang = [{ ma: "cua-toi", ten: "Của tôi", bt: "cua_toi", nhom: "lam", rong: true, taCaCon: true, thu: 2, tu: "nhắc việc cần làm lịch hẹn thói quen", ta: "Việc anh chị tự làm, lịch hẹn, thói quen. Việc để Zero làm thay thì ở trang Việc.", cach: ["Bấm Thêm mới, chọn việc, lịch hẹn hay thói quen.", "Nói với Zero cũng được, như \"nhắc tôi 4 giờ chiều gọi ngân hàng\".", "Tới giờ thì Zero nhắc. Thói quen chỉ hiện ở đây, không nhắn nhắc."], ve }];
