// Nhân vật của Zero thành phần tử SVG, kèm màu nhấn của trang và các tâm trạng.
import { CAO, DAU_HIEU, RONG, cacDo, cacMon, hinhDo, hinhMon, hinhNV, hinhVo, khung } from "./nhan-vat.js";

export const MAU_LONG = { cam: "#D97757", hong: "#DE7A98", la: "#6FAE7F", bien: "#6B9FCB", nang: "#E3B04B", muc: "#8F8E86" };


const NS = "http://www.w3.org/2000/svg", MAT = { cx: 158, cy: 158, r: 92 }; // MAT: chỗ cái đầu, để đặt ảnh khuôn mặt riêng
const net = (the, thuoc) => { const e = document.createElementNS(NS, the); for (const k in thuoc) e.setAttribute(k, thuoc[k]); return e; };

// Một nhân vật đã nở, thành phần tử SVG chứa hình kết xuất sẵn. bạn: { loai, mau, deo, mon, vo }, xem nhan-vat.js. anh: ảnh khuôn mặt riêng, đặt lên chỗ cái đầu
export function trungPhang({ loai = "ga", mau = "cam", deo = "khong", mon = "khong", vo = "tron", tam = "ranh", co = 48, anh = "" } = {}) {
  const o = khung(co), s = net("svg", { viewBox: o.join(" "), width: co * o[2] / o[3], height: co, "aria-hidden": "true", class: "trung-phang" });
  Object.assign(s.dataset, { loai, mau, deo, mon, vo });
  const hinh = (href, lop) => net("image", { href, width: RONG, height: CAO, class: lop });
  const du = co >= 44; // cỡ nhỏ chỉ cắt lấy mặt, không thấy vỏ với món
  s.append(hinh(hinhNV(loai, mau, tam), "nv-than"));
  if (du && hinhVo(vo, tam)) s.append(hinh(hinhVo(vo, tam), "nv-vo"));
  if (anh) {
    const id = "ta" + Math.random().toString(36).slice(2), { cx, cy, r } = MAT, cat = net("clipPath", { id });
    cat.append(net("circle", { cx, cy, r })); s.append(cat, net("circle", { cx, cy, r: r + 5, fill: "#fff" }), net("image", { href: anh, x: cx - r, y: cy - r, width: 2 * r, height: 2 * r, preserveAspectRatio: "xMidYMid slice", "clip-path": `url(#${id})`, class: "nv-anh" }));
  } else for (const d of cacDo(deo)) s.append(hinh(hinhDo(loai, d, tam), "nv-do"));
  if (du) cacMon(mon).forEach((m, i) => { const e = hinh(hinhMon(m), "nv-mon"); if (i) e.setAttribute("transform", "translate(322 59) scale(-0.85 0.85)"); s.append(e); }); // món thứ hai đứng bên kia, nhỏ hơn chút để không che chữ Z
  if (co >= 56 && DAU_HIEU[tam]) { const g = net("g", {}); g.innerHTML = DAU_HIEU[tam]; s.append(g); }
  return s;
}
