// Tệp ghi âm cuộc họp: xin tải bộ nghe một lần, nhờ làm biên bản từ trang Tài liệu, bấm mốc giờ [03:12] là nghe đúng đoạn đó. Phần nghe ở zero/mang/ghi_am.py.
import { h, bao, baoLoi, nut, nutHinh, bieu } from "../dom.js";
import { goi, lay, phien, tenTep } from "../goi.js";

const DUOI = /\.(m4a|mp3|wav|ogg|oga|opus|aac|flac|mp4|mov|webm)$/i; // cùng danh sách với DUOI ở zero/nghe_tep.py
export const laGhiAm = (duong) => DUOI.test(duong);

export async function lamBienBan(ds) {
  try {
    const { ma } = await goi("POST", "/hoi-thoai");
    await goi("POST", `/hoi-thoai/${ma}/tin`, { chu: "Làm biên bản cuộc họp này.", tep: ds });
    location.hash = "#/tro-chuyen/" + ma;
  } catch (e) { baoLoi(e); }
}
export const daNhanGhiAm = (ds) => bao(`Đã nhận ${ds.length === 1 ? tenTep(ds[0]) : ds.length + " tệp ghi âm"}.`, { nutThem: ["Làm biên bản", () => lamBienBan(ds)] });
export const viecTep = (t) => (laGhiAm(t.duong) && !phien.chung ? ["mic", "Làm biên bản cuộc họp", () => lamBienBan([t.duong])] : null);

// ---------- xin tải bộ nghe ----------
export function khoiTin(tin, viec) {
  const xin = tin.trang_thai === "loi" && !tin.da_lai && tin.mang?.tai_nghe;
  if (!xin || phien.chung) return null;
  const b = nut(`Tải bộ nghe, ${xin.mb} MB, rồi nghe luôn`, async () => {
    b.disabled = true;
    try { await goi("POST", "/giong/tai/nghe"); await viec.thuLai(tin); } catch (e) { b.disabled = false; baoLoi(e); }
  }, { bt: "tai_ve", kieu: "nut-xac-nhan" });
  return h("section", { class: "ga-xin", "aria-label": "Cần tải bộ nghe" }, bieu("mic", 20), h("div", {}, h("p", {}, `Zero cần tải bộ nghe tiếng Việt, một lần, ${xin.mb} MB.`), h("p", { class: "nho" }, "Tiếng được nghe ngay trên máy này, không gửi đi đâu."), b));
}

// ---------- bấm mốc giờ ----------
let may = null; // một máy phát cho cả trang
function ngheTu(ban, giay, neo) {
  if (!may) {
    const am = h("audio", { controls: true, preload: "metadata" }), ten = h("strong", { class: "mot-dong" });
    may = h("section", { class: "ga-may", "aria-label": "Nghe lại đoạn ghi âm" }, h("div", { class: "ga-dau" }, ten, nutHinh("dong", "Đóng", () => { am.pause(); may.remove(); })), am);
    Object.assign(may, { am, ten });
    am.addEventListener("error", () => baoLoi({ loi: "Không phát được đoạn này.", cach_sua: "Tệp ghi âm có thể đã bị xoá hay đổi chỗ ngoài Zero." }));
    addEventListener("hashchange", () => { am.pause(); may.remove(); });
  }
  const { am, ten } = may;
  if (am.dataset.ma !== ban.ma) { am.dataset.ma = ban.ma; am.src = `/api/ghi-am/${ban.ma}/tieng?bo_nao=${encodeURIComponent(phien.boNao)}`; }
  ten.textContent = ban.ten;
  document.body.append(may);
  const b = neo.getBoundingClientRect(), r = may.getBoundingClientRect();
  may.style.left = Math.max(8, Math.min(b.left, innerWidth - r.width - 8)) + "px";
  may.style.top = (b.bottom + r.height + 12 > innerHeight ? Math.max(8, b.top - r.height - 6) : b.bottom + 6) + "px";
  am.currentTime = Math.max(0, giay - 1); // sớm hơn một giây để không mất chữ đầu
  am.play().catch(() => {}); // lỗi tệp đã có `error` lo, còn bị bấm tiếp khi chưa kịp phát thì không phải lỗi
}

const giayCua = (moc) => moc.split(":").reduce((s, x) => s * 60 + +x, 0);
// Đổi mỗi mốc trong ngoặc vuông thành nút. Nhiều bản ghi thì mốc thuộc về bản được nhắc tên gần nhất phía trước
function ganMoc(o, ds) {
  const di = document.createTreeWalker(o, NodeFilter.SHOW_TEXT, (n) => (n.parentElement.closest("button, a, audio") ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT)), cac = [];
  while (di.nextNode()) cac.push(di.currentNode);
  let ban = ds[0];
  for (const n of cac) {
    ban = ds.find((d) => n.data.includes(d.ten)) || ban;
    if (!/\[[^\]]*\d:\d\d[^\]]*\]/.test(n.data)) continue;
    const cua = ban;
    n.replaceWith(...n.data.split(/(\[[^\]]*\d:\d\d[^\]]*\])/).flatMap((x, i) => (i % 2 ? x.split(/((?:\d{1,2}:)?\d{1,2}:\d\d)/).map((y, j) => (j % 2 ? h("button", { type: "button", class: "ga-moc", title: "Nghe đoạn này", "aria-label": `Nghe từ ${y}`, onclick: (e) => ngheTu(cua, giayCua(y), e.currentTarget) }, y) : y)) : [x])));
  }
}
const CO_MOC = /\[[^\]]*\d:\d\d[^\]]*\]/;

// Khối trống, chỉ để biết phần chữ bên trên đã vẽ xong
export function duoiTin(tin) {
  const ds = tin.mang?.ghi_am;
  if (!ds?.length || !CO_MOC.test(tin.chu || "")) return null;
  const moc = h("span", { hidden: true });
  setTimeout(() => { const o = moc.closest(".tin")?.querySelector(".van-ban"); if (o) ganMoc(o, ds); });
  return moc;
}

export function duoiTep(t) {
  if (phien.chung) return null;
  if (["am_thanh", "video"].includes(t.kieu) && laGhiAm(t.duong)) return h("p", { class: "ga-duoi" }, nut("Làm biên bản cuộc họp", (e) => { e.currentTarget.disabled = true; lamBienBan([t.duong]); }, { bt: "mic", kieu: "nut-xac-nhan" }));
  if (!["word", "md", "chu"].includes(t.kieu)) return null;
  const moc = h("span", { hidden: true });
  setTimeout(async () => {
    const o = moc.parentElement;
    if (!o || !CO_MOC.test(o.textContent)) return;
    try { const ds = await lay("/ghi-am?duong=" + encodeURIComponent(t.duong)), nhac = ds.filter((d) => o.textContent.includes(d.ten)); if (nhac.length || ds.length === 1) ganMoc(o, nhac.length ? nhac : ds); } catch { /* không có bản ghi thì mốc giờ là chữ thường */ }
  });
  return moc;
}
