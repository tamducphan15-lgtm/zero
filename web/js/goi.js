// Mọi lời gọi tới máy chủ đi qua đây: tiêu đề bộ não, lỗi đọc được, luồng NDJSON, tệp.

export const phien = { toi: null, boNao: null, hetPhien: () => {} };

export class LoiGoi extends Error {
  constructor(loi, cach_sua, ma = 0) { super(loi); Object.assign(this, { loi, cach_sua, ma }); }
}

async function gui(phuong, duong, than, tinHieu) {
  const dau = {};
  if (phien.boNao) dau["X-Bo-Nao"] = phien.boNao;
  if (than && !(than instanceof FormData)) { dau["Content-Type"] = "application/json"; than = JSON.stringify(than); }
  let tra;
  try {
    tra = await fetch("/api" + duong, { method: phuong, headers: dau, body: than, signal: tinHieu, credentials: "same-origin" });
  } catch (e) {
    if (e.name === "AbortError") throw e;
    throw new LoiGoi("Không nối được tới Zero.", "Kiểm tra Zero còn đang mở trên máy rồi thử lại.");
  }
  if (tra.ok) return tra;
  const l = await tra.json().catch(() => ({}));
  if (tra.status === 401 && phien.toi) phien.hetPhien();
  throw new LoiGoi(l.loi || "Zero gặp lỗi khi làm việc này.", l.cach_sua || (l.loi ? null : "Thử lại. Nếu vẫn lỗi, tắt Zero rồi mở lại."), tra.status);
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

const daTai = new Map(); // thẻ <img> không gửi được tiêu đề bộ não nên ảnh cũng tải bằng fetch
export function diaChiTep(duong) {
  if (!daTai.has(duong)) {
    const hen = gui("GET", "/tep?duong_dan=" + encodeURIComponent(duong)).then(async (t) => URL.createObjectURL(await t.blob()));
    hen.catch(() => daTai.delete(duong));
    daTai.set(duong, hen);
  }
  return daTai.get(duong);
}
export async function taiVe(duong) {
  const a = document.createElement("a");
  a.href = await diaChiTep(duong);
  a.download = tenTep(duong);
  a.click();
}
export function dayTep(tep, ten) {
  const f = new FormData();
  f.append("tep", tep, ten || tep.name);
  return goi("POST", "/tep", f);
}
