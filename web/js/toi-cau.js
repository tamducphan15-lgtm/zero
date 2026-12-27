// Bấm một kết quả tìm: cuộn tới đúng câu có chữ khớp trong tin vừa mở, tô chữ đó cho tới cú bấm hay phím kế tiếp.
import { choTim } from "./dom.js";

const TEN = "tim-thay";

// tin: phần tử của tin; chu: chữ đã tìm. Trả về false khi chữ không hiện ra ở tin này (nằm trong tên tệp, trong địa chỉ liên kết), lúc đó nơi gọi để tin ở đầu màn như thường
export function toiCau(tin, chu, cuon) {
  const nut = [], di = document.createTreeWalker(tin, NodeFilter.SHOW_TEXT, (n) => (n.parentElement.closest("button, .an-mat, svg, script, style") ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT));
  let dai = 0;
  while (di.nextNode()) { nut.push([dai, di.currentNode]); dai += di.currentNode.length; }
  const cac = choTim(nut.map(([, n]) => n.data).join(""), chu), quanh = (a) => cac.filter(([b]) => b >= a && b < a + 120);
  if (!cac.length) return false;
  const khop = cac.map(([a]) => quanh(a)).reduce((x, y) => (y.length > x.length ? y : x)); // chỗ có nhiều từ đứng gần nhau nhất
  const toi = (i) => { const [dau, n] = nut.findLast(([d]) => d <= i); return [n, i - dau]; };
  const cacVung = khop.map(([a, b]) => { const v = document.createRange(), [n, i] = toi(b - 1); v.setStart(...toi(a)); v.setEnd(n, i + 1); return v; }), vung = cacVung[0], o = vung.startContainer.parentElement;
  for (let d = o.closest("details"); d; d = d.parentElement.closest("details")) d.open = true;
  o.scrollIntoView({ block: "center" }); // đoạn dài có khung cuộn riêng thì khung đó cũng cuộn tới
  cuon.scrollTop += vung.getBoundingClientRect().top - cuon.getBoundingClientRect().top - cuon.clientHeight / 3;
  if (window.CSS?.highlights) {
    CSS.highlights.set(TEN, new Highlight(...cacVung));
    const xoa = new AbortController();
    for (const k of ["pointerdown", "keydown"]) addEventListener(k, () => { CSS.highlights.delete(TEN); xoa.abort(); }, { capture: true, signal: xoa.signal });
  }
  return true;
}
