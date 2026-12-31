// Mọi lời gọi tới máy chủ đi qua đây: tiêu đề trợ lý, lỗi đọc được, luồng NDJSON, tệp.

// goc: nơi nhận lời gọi. chung: gốc của liên kết chia sẻ khi đang ở trang xem công khai, coTep: tệp nào mở được ở đó (js/xem-chung.js)
export const phien = { toi: null, boNao: null, hetPhien: () => {}, goc: "/api", chung: "", coTep: () => true };

// Chủ, hay Quản lý của trợ lý đang mở. Chỉ để giấu nút cho gọn, máy chủ mới là nơi chặn
export const laQuanLy = () => Boolean(phien.toi?.nguoi.la_chu || phien.toi?.bo_nao.find((b) => b.ma === phien.boNao)?.quan_ly);

export class LoiGoi extends Error {
  constructor(loi, cach_sua, ma = 0) { super(loi); Object.assign(this, { loi, cach_sua, ma }); }
}

// ---------- mất nối ----------
// Người canh mở lại Zero sau 10 tới 16 giây. Trong lúc đó trang tự thử lại, nối được thì tự gỡ mọi lời báo mất nối đang hiện và làm lại việc đang đợi ở nút Thử lại
const QUA_LAU = 60000;
const MAT = { mo: ["Zero đang tự mở lại, chừng mười giây."], lau: ["Zero vẫn chưa mở lại được.", "Cứ để yên thêm vài phút, Zero vẫn đang tự thử. Nếu vẫn chưa được thì tới máy chạy Zero, mở thư mục Zero rồi bấm đúp Zero.cmd."], mang: ["Máy này đang mất mạng.", "Có mạng lại là Zero tự nối."] };
let matTu = 0; // lúc bắt đầu mất nối, 0 là đang nối được
// Lỗi mang `mat` (khoá của MAT) thì dom.js vẽ theo đúng chặng đó và đánh dấu [data-mat], để chỗ này tìm lại được
function loiMat(them) {
  const mat = !navigator.onLine && !/^(localhost|127\.)/.test(location.hostname) ? "mang" : Date.now() - matTu > QUA_LAU ? "lau" : "mo", [loi, cach] = MAT[mat];
  return Object.assign(new LoiGoi(loi, [cach, document.querySelector(".soan textarea") && "Chữ đang gõ vẫn còn ở ô soạn.", them].filter(Boolean).join(" ") || null), { mat });
}
const dangBao = () => [...document.querySelectorAll("[data-mat]:not(.di)")];

async function canhNoi() {
  for (;;) {
    await new Promise((r) => setTimeout(r, 1000));
    try { if ((await fetch(phien.chung || "/api/ban", { cache: "no-store" })).status < 502) break; } catch { /* chưa lên */ }
    const cu = dangBao(), e = loiMat();
    if (cu.some((o) => o.dataset.mat !== e.mat)) { const { datMat } = await import("./dom.js"); cu.forEach((o) => datMat(o, e)); }
  }
  matTu = 0;
  const ds = dangBao();
  for (const o of ds) { const b = o.querySelector("button"); b ? b.click() : o.remove(); } // lời báo nổi: nút Đóng. Lời báo trong trang: nút Thử lại
  if (dispatchEvent(new Event("noi-lai", { cancelable: true })) && ds.length) (await import("./dom.js")).bao("Nối lại rồi.", { lau: 2000 }); // khung chat còn câu chưa gửi được thì tự nói
}
export function matNoi(them) {
  if (!matTu) { matTu = Date.now(); canhNoi(); }
  return loiMat(them);
}

let dangXemLai = false;
async function gui(phuong, duong, than, tinHieu) {
  const dau = {};
  if (phien.boNao) dau["X-Bo-Nao"] = phien.boNao;
  if (document.hidden) dau["X-An"] = "1"; // người dùng đã rời trang: máy chủ biết để đẩy thông báo tới điện thoại
  if (than && !(than instanceof FormData)) { dau["Content-Type"] = "application/json"; than = JSON.stringify(than); }
  let tra;
  try {
    tra = await fetch(phien.goc + duong, { method: phuong, headers: dau, body: than, signal: tinHieu, credentials: "same-origin" });
  } catch (e) {
    if (e.name === "AbortError") throw e;
    throw matNoi();
  }
  if (tra.ok) return tra;
  const l = await tra.json().catch(() => ({}));
  if (!l.loi && tra.status > 501) throw matNoi(); // đường từ xa trả lời thay vì Zero đang tắt
  if (tra.status === 401 && phien.toi) phien.hetPhien();
  if (tra.status === 403 && phien.napTroLy && !dangXemLai) { dangXemLai = true; phien.napTroLy().catch(() => {}).finally(() => { dangXemLai = false; }); } // trợ lý đang mở vừa bị xoá ở cửa sổ khác thì sang trợ lý còn lại
  throw Object.assign(new LoiGoi(l.loi || "Zero gặp lỗi khi làm việc này.", l.cach_sua || (l.loi ? null : "Thử lại. Nếu vẫn lỗi, tắt Zero rồi mở lại."), tra.status), { du: l });
}

export const goi = async (phuong, duong, than, tinHieu) => (await gui(phuong, duong, than, tinHieu)).json();
export const lay = (duong) => goi("GET", duong);

// Lời gọi tạo ra một tin thì mang sẵn mã của tin đó. Đứt nối giữa chừng, không ai biết Zero đã nhận chưa: gọi lại đúng việc ấy là gọi với đúng mã cũ, Zero thấy mã đã có thì trả về tin đã nhận chứ không làm lần hai.
// dat(than, ma): chỗ đặt mã trong thân. `treo`: lời gọi chưa nghe được lời đáp, {duong, chu, ma}, trống là không có. Câu nối vào việc đang làm mà việc đó vừa xong thì gửi lại thành câu thường: vẫn là một câu.
export function goiMotLan(dat) {
  const ra = async (duong, than) => {
    const viec = JSON.stringify([duong.replace(/\/noi$/, "/tin"), than.chu, than.tep, than.tra_tep]);
    if (ra.treo?.viec !== viec) ra.treo = { viec, duong, chu: than.chu, ma: [...crypto.getRandomValues(new Uint8Array(6))].map((b) => b.toString(16).padStart(2, "0")).join("") };
    try { const r = await goi("POST", duong, dat(than, ra.treo.ma)); ra.treo = null; return r; } catch (e) { if (e.ma >= 400 && e.ma < 500) ra.treo = null; throw e; } // Zero đã từ chối thì chắc chắn chưa nhận
  };
  ra.treo = null;
  return ra;
}

// Mã của tin mới tính ra từ mã tin cũ và tên của nút: cửa sổ nào tính cũng ra đúng mã đó, nên hai cửa sổ cùng bấm một nút thì Zero nhận ra là một việc. Cộng chứ không đảo bit, để bấm tiếp ở tin mới không quay về mã cũ
export const maTu = (ma, nut) => [...ma].map((c, i) => ((parseInt(c, 16) + nut.charCodeAt(i % nut.length) * 2 + 1) & 15).toString(16)).join("");

export async function* dongSuKien(duong, tinHieu) {
  const doc = (await gui("GET", duong, null, tinHieu)).body.pipeThrough(new TextDecoderStream()).getReader();
  let con = "";
  for (;;) {
    const { done, value } = await doc.read();
    if (done) return;
    const dong = (con + value).split("\n");
    con = dong.pop();
    for (const d of dong) if (d.trim()) yield JSON.parse(d);
  }
}

// ---------- tệp trong trợ lý ----------
export const tenTep = (duong) => duong.split(/[\\/]/).pop();
export const laAnh = (duong) => /\.(png|jpe?g|gif|webp|bmp|svg|avif)$/i.test(duong);

export const diaChiTep = (duong) => phien.chung ? `${phien.chung}/tep/${duong.split("/").map(encodeURIComponent).join("/")}?` : `/api/tep?duong_dan=${encodeURIComponent(duong)}&bo_nao=${encodeURIComponent(phien.boNao)}`;

const XEM_DUOC = /\.(pdf|png|jpe?g|gif|webp|bmp|svg|avif|html?|txt|mp4|webm|mp3|wav)$/i;
// Hỏi máy chủ trước: tệp không có thì báo đúng lý do thay vì mở ra một trang trống.
export async function moTep(duong) {
  const thu = new AbortController();
  await gui("GET", diaChiTep(duong).slice(4), null, thu.signal);
  thu.abort();
  const a = document.createElement("a");
  a.href = diaChiTep(duong);
  if (XEM_DUOC.test(duong)) Object.assign(a, { target: "_blank", rel: "noopener" }); else a.download = tenTep(duong);
  a.click();
}
export function dayTep(tep, ten) {
  const f = new FormData();
  f.append("tep", tep, ten || tep.name);
  return goi("POST", "/tep", f);
}

