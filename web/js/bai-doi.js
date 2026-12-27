// Nhờ sửa một đoạn thì Zero đưa lại trọn bài trong khối có Sao chép. Trang so bài đó với bản trước trong cùng cuộc rồi tô nền đoạn vừa đổi: model không phải đánh dấu, chữ chép ra vẫn sạch.
import { h } from "./dom.js";

const sach = (x) => x.replace(/[*_`#>]/g, "").replace(/\s+/g, " ").trim().toLowerCase();
const DONG = /(\n+)/, CAU = /(\n+|(?<=[.!?…])\s+)/; // so từng dòng; bài chỉ một đoạn thì so từng câu
const GIONG = 0.3; // phần của bài mới phải có y nguyên ở bản cũ thì mới coi là cùng một bài
const phan = (chu, cat) => new Set(chu.split(cat).map(sach).filter(Boolean));

// el: tin vừa viết xong. cacBai: chữ các câu trả lời trước của Zero trong cuộc, mới nhất đứng đầu
export function toDoanDoi(el, cacBai) {
  for (const o of el.querySelectorAll(".khoi-ma.van code")) {
    const chu = o.textContent;
    for (const cat of [DONG, CAU]) {
      const manh = chu.split(cat), co = manh.filter((x) => sach(x)).length;
      const cu = cacBai.map((b) => phan(b, cat)).find((b) => { const n = manh.filter((x) => sach(x) && b.has(sach(x))).length; return n && n >= co * GIONG; });
      if (!cu) continue;
      o.replaceChildren(...manh.map((x) => (sach(x) && !cu.has(sach(x)) ? h("span", { class: "vua-doi" }, x) : x)));
      break;
    }
  }
}
