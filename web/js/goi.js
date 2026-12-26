// Mọi lời gọi tới máy chủ đi qua đây: tiêu đề bộ não, lỗi đọc được, luồng NDJSON, tệp.

// goc: nơi nhận lời gọi. chung: gốc của liên kết chia sẻ khi đang ở trang xem công khai, coTep: tệp nào mở được ở đó (js/xem-chung.js)
export const phien = { toi: null, boNao: null, hetPhien: () => {}, goc: "/api", chung: "", coTep: () => true };

export class LoiGoi extends Error {
  constructor(loi, cach_sua, ma = 0) { super(loi); Object.assign(this, { loi, cach_sua, ma }); }
}

// ---------- mất nối ----------
// Người canh mở lại Zero sau 10 tới 16 giây. Trong lúc đó trang tự thử lại, nối được thì tự gỡ mọi lời báo mất nối đang hiện và làm lại việc đang đợi ở nút Thử lại
const QUA_LAU = 60000;
const MAT = { mo: ["Zero đang tự mở lại, chừng mười giây."], lau: ["Zero vẫn chưa mở lại được.", "Trên máy chạy Zero, mở thư mục Zero rồi bấm đúp Zero.cmd."], mang: ["Máy này đang mất mạng.", "Có mạng lại là Zero tự nối."] };
let matTu = 0; // lúc bắt đầu mất nối, 0 là đang nối được
const kieuMat = () => (!navigator.onLine && !/^(localhost|127\.)/.test(location.hostname) ? "mang" : Date.now() - matTu > QUA_LAU ? "lau" : "mo");
const chuMat = () => { const [loi, ...cach] = MAT[kieuMat()]; if (document.querySelector(".soan textarea")) cach.push("Chữ đang gõ vẫn còn ở ô soạn."); return [loi, cach.join(" ")]; };
const loiMat = () => [...document.querySelectorAll(".bao-noi.loi:not(.di), .bao.loi")].filter((o) => Object.values(MAT).some(([loi]) => o.querySelector("span, p")?.textContent.startsWith(loi)));

async function canhNoi() {
  for (;;) {
    await new Promise((r) => setTimeout(r, 1000));
    try { if ((await fetch(phien.chung || "/api/ban", { cache: "no-store" })).status < 502) break; } catch { /* chưa lên */ }
    const [loi, cach] = chuMat();
    for (const o of loiMat()) {
      if (o.matches(".bao-noi")) { const chu = `${loi} ${cach}`.trim(), s = o.querySelector("span"); if (s.textContent !== chu) s.textContent = chu; continue; }
      const [p, nho] = o.querySelectorAll("p"); if (p.textContent !== loi) p.textContent = loi; if (nho && nho.textContent !== cach) nho.textContent = cach;
    }
  }
  matTu = 0;
  const ds = loiMat();
  if (!ds.length) return;
  for (const o of ds) { const b = o.querySelector("button"); b ? b.click() : o.remove(); } // lời báo nổi: nút Đóng. Lời báo trong trang: nút Thử lại
  if (dispatchEvent(new Event("noi-lai", { cancelable: true }))) (await import("./dom.js")).bao("Nối lại rồi.", { lau: 2000 }); // khung chat còn câu chưa gửi được thì tự nói
}
export function matNoi(them) {
  if (!matTu) { matTu = Date.now(); canhNoi(); }
  const [loi, cach] = chuMat();
  return new LoiGoi(loi, [cach, them].filter(Boolean).join(" ") || null);
}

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
  throw Object.assign(new LoiGoi(l.loi || "Zero gặp lỗi khi làm việc này.", l.cach_sua || (l.loi ? null : "Thử lại. Nếu vẫn lỗi, tắt Zero rồi mở lại."), tra.status), { du: l });
}

export const goi = async (phuong, duong, than) => (await gui(phuong, duong, than)).json();
export const lay = (duong) => goi("GET", duong);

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

// ---------- tệp trong bộ não ----------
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

