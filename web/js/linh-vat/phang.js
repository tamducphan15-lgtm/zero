// Bản vẽ phẳng của quả trứng (SVG), không cần 3D: máy yếu, văn phòng trên điện thoại, ô chọn ở Cài đặt. Kèm màu và tâm trạng dùng chung với bản 3D.
export const MAU_LONG = { cam: "#D97757", hong: "#DE7A98", la: "#6FAE7F", bien: "#6B9FCB", nang: "#E3B04B", muc: "#8F8E86" };

// Mỗi tâm trạng là một bộ số; đổi tâm trạng thì lò xo kéo từng số sang chỗ mới. mo: mắt mở, cuoi: mắt nhắm cong lên, mieng: [cong, rộng, há], may: [đậm, nghiêng, nâng], ma: má hồng, sang: lòng sáng lên. nhin: mắt liếc [ngang, dọc], chỉ bản phẳng dùng, bản 3D tự đưa mắt
// Nghiêng dương là lông mày chúc vào giữa, đọc ra cau có: không nét nào được dùng, kể cả lúc cần người bấm
export const TAM = {
  ranh: { mo: 1, cuoi: 1, mieng: [0.06, 0.09, 0], may: [0, 0, 0], ma: 0.55, sang: 0 },
  nghi: { mo: 0.95, cuoi: 1, mieng: [0.03, 0.05, 0], may: [1, -0.12, 0.05], ma: 0.45, sang: 1, nhin: [1.7, -2] },
  lam: { mo: 0.62, cuoi: 1, mieng: [0.035, 0.07, 0], may: [1, -0.25, -0.05], ma: 0.45, sang: 0.7 },
  can: { mo: 1.1, cuoi: 1, mieng: [0.08, 0.1, 0], may: [1, -0.1, 0.1], ma: 0.6, sang: 0.35 },
  xong: { mo: 0, cuoi: 1, mieng: [0.09, 0.14, 1], may: [0, 0, 0.04], ma: 1, sang: 0.2 },
  loi: { mo: 0.85, cuoi: -1, mieng: [-0.055, 0.085, 0], may: [1, -0.5, 0.03], ma: 0.2, sang: 0 },
  khuya: { mo: 0.3, cuoi: -0.8, mieng: [0.03, 0.04, 0], may: [0, 0, -0.02], ma: 0.7, sang: 0 },
};

const VO = { trung: "M32 3C46 3 56 25 56 42a24 22 0 0 1-48 0C8 25 18 3 32 3Z", tron: "M32 8a28 28 0 1 1 0 56 28 28 0 1 1 0-56Z", dau: "M32 3c17 0 21 7 21 31s-4 31-21 31-21-7-21-31S15 3 32 3Z", giot: "M32 1c5 0 26 28 26 43a26 21 0 0 1-52 0C6 29 27 1 32 1Z" };
// Ảnh khuôn mặt [tâm dọc, bán kính]: lớn nhất mà vỏ vẫn còn một viền bao quanh, nên lớn hơn lòng đỏ
const O_ANH = { trung: [40, 22], tron: [36, 25], dau: [34, 19], giot: [41, 22.5] };
const NS = "http://www.w3.org/2000/svg";
const net = (the, thuoc) => { const e = document.createElementNS(NS, the); for (const k in thuoc) e.setAttribute(k, thuoc[k]); return e; };

export function trungPhang({ long = MAU_LONG.cam, dang = "trung", da = "long_do", tam = "ranh", co = 48, anh = "" } = {}) {
  const t = TAM[tam], s = net("svg", { viewBox: "0 0 64 68", width: co * 64 / 68, height: co, "aria-hidden": "true", class: "trung-phang" });
  const dat = da === "dat_nan", muc = da === "man_kinh" ? long : "#2b0f08", ve = (e) => s.append(e);
  ve(net("path", { d: VO[dang], fill: dat ? long : "#f7e6d2" }));
  ve(net("path", { d: VO[dang], fill: "none", stroke: "#7a4a30", "stroke-opacity": 0.3, "stroke-width": 1.2 }));
  if (!dat) ve(net("circle", { cx: 32, cy: 40, r: 17.5, fill: da === "man_kinh" ? "#1d1a28" : long, stroke: "#5a2a14", "stroke-opacity": 0.22, "stroke-width": 1.6 }));
  if (anh && !dat) {
    const id = "ta" + Math.random().toString(36).slice(2), cat = net("clipPath", { id }), [cy, r] = O_ANH[dang];
    cat.append(net("circle", { cx: 32, cy, r })); ve(cat);
    ve(net("image", { href: anh, x: 32 - r, y: cy - r, width: 2 * r, height: 2 * r, preserveAspectRatio: "xMidYMid slice", "clip-path": `url(#${id})` }));
    return s;
  }
  const [nx, ny] = t.nhin || [0, 0];
  for (const b of [-1, 1]) {
    const x = 32 + b * 7.2;
    if (t.mo > 0.4) { ve(net("ellipse", { cx: x + nx, cy: 38 + ny, rx: 2.8, ry: 4.3 * Math.min(1.1, t.mo), fill: muc })); if (da !== "man_kinh") ve(net("circle", { cx: x + nx - (nx ? -0.8 : 0.9), cy: 36.4 + ny, r: 1, fill: "#fff" })); }
    else ve(net("path", { d: `M${x - 3} ${38 + t.cuoi}q3 ${-4 * t.cuoi} 6 0`, fill: "none", stroke: muc, "stroke-width": 1.9, "stroke-linecap": "round" }));
    if (t.may[0] && co >= 40) ve( // nhỏ hơn thì lông mày dính vào mắt, mặt nào cũng ra bực
      net("path", { d: `M${x - 2.4} ${31 - t.may[2] * 20 + b * t.may[1] * 2.6}L${x + 2.4} ${31 - t.may[2] * 20 - b * t.may[1] * 2.6}`, stroke: muc, "stroke-width": 1.3, "stroke-linecap": "round" }));
  }
  const [cong, rong, ha] = t.mieng, w = rong * 30;
  ve(ha > 0.5 ? cong > 0.05 ? net("path", { d: `M${32 - w} 44h${2 * w}a${w} ${w} 0 0 1${-2 * w} 0Z`, fill: muc }) : net("ellipse", { cx: 32, cy: 46, rx: 2, ry: 2.6, fill: muc })
    : net("path", { d: `M${32 - w} ${45 - cong * 12}q${w} ${cong * 60} ${2 * w} 0`, fill: "none", stroke: muc, "stroke-width": 1.7, "stroke-linecap": "round" }));
  return s;
}
