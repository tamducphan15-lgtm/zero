// Mọi lời gọi tới máy chủ đi qua đây: tiêu đề bộ não, lỗi đọc được, luồng NDJSON, tệp.

// goc: nơi nhận lời gọi. chung: gốc của liên kết chia sẻ khi đang ở trang xem công khai, coTep: tệp nào mở được ở đó (js/xem-chung.js)
export const phien = { toi: null, boNao: null, hetPhien: () => {}, goc: "/api", chung: "", coTep: () => true };

export class LoiGoi extends Error {
  constructor(loi, cach_sua, ma = 0) { super(loi); Object.assign(this, { loi, cach_sua, ma }); }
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
    throw new LoiGoi("Không nối được tới Zero.", "Kiểm tra Zero còn đang mở trên máy rồi thử lại.");
  }
  if (tra.ok) return tra;
  const l = await tra.json().catch(() => ({}));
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

// Gọi người dùng giữa câu: "anh", "chị", "cô"; chưa chọn, hay người ngoài xem liên kết chia sẻ, thì "anh chị"
export const xung = (n = phien.toi?.nguoi) => n?.goi || "anh chị";
