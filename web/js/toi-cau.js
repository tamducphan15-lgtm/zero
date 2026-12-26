// Bấm một kết quả tìm: cuộn tới đúng câu có chữ khớp trong tin vừa mở, tô chữ đó cho tới cú bấm hay phím kế tiếp.
import { choKhop } from "./dom.js";

const TEN = "tim-thay";

// tin: phần tử của tin; chu: chữ đã tìm. Trả về false khi chữ không hiện ra ở tin này (nằm trong tên tệp, trong địa chỉ liên kết), lúc đó nơi gọi để tin ở đầu màn như thường
export function toiCau(tin, chu, cuon) {
  const nut = [], di = document.createTreeWalker(tin, NodeFilter.SHOW_TEXT, (n) => (n.parentElement.closest("button, .an-mat, svg, script, style") ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT));
  let dai = 0;
  while (di.nextNode()) { nut.push([dai, di.currentNode]); dai += di.currentNode.length; }
  const [cho] = choKhop(nut.map(([, n]) => n.data).join(""), [chu]);
  if (!cho) return false;
  const toi = (i) => { const [dau, n] = nut.findLast(([d]) => d <= i); return [n, i - dau]; };
  const vung = document.createRange(); vung.setStart(...toi(cho[0])); const [n, i] = toi(cho[1] - 1); vung.setEnd(n, i + 1);
  const o = vung.startContainer.parentElement;
  for (let d = o.closest("details"); d; d = d.parentElement.closest("details")) d.open = true;
  o.scrollIntoView({ block: "center" }); // đoạn dài có khung cuộn riêng thì khung đó cũng cuộn tới
  cuon.scrollTop += vung.getBoundingClientRect().top - cuon.getBoundingClientRect().top - cuon.clientHeight / 3;
  if (window.CSS?.highlights) {
    CSS.highlights.set(TEN, new Highlight(vung));
    const xoa = new AbortController();
    for (const k of ["pointerdown", "keydown"]) addEventListener(k, () => { CSS.highlights.delete(TEN); xoa.abort(); }, { capture: true, signal: xoa.signal });
  }
  return true;
}
