// Logo của ứng dụng, một hàm vẽ cho mọi chỗ. Máy chủ chọn hình nào (zero/hinh_ung_dung.py) và trả địa chỉ ở `hinh`; chưa có logo chính thức thì chữ cái đầu trên một màu tính từ tên, nên cùng một ứng dụng lúc nào cũng cùng một ô.
// Ô có sẵn cỡ từ đầu nên hình về sau không đẩy gì. Hình chỉ đi qua thẻ img, không chèn SVG vào trang.
import { h } from "./dom.js";
import { phien } from "./goi.js";

const MAU = ["#1668c7", "#17805a", "#a8611a", "#7547d8", "#c5372c", "#2c6e60", "#b2411f", "#5058c4"];
const HOI_LAI = [1500, 3000, 6000, 12000, 25000]; // logo của ứng dụng vừa nối còn đang tìm: mỗi lần hỏi là một lời gọi ngắn, không giữ kết nối

// ud: { ten, hinh, hinh_cho } như máy chủ trả ở /ket-noi và /ung-dung/kho
export function hinhUngDung({ ten, hinh, hinh_cho: cho }, co = 40) {
  const chu = (ten || "?").trim(), mau = MAU[[...chu].reduce((t, c) => t + c.codePointAt(0), 0) % MAU.length];
  const o = h("span", { class: "hinh-ud", "aria-hidden": "true", style: `--mau-ud:${mau};--co-ud:${co}px` }), dauChu = document.createTextNode([...chu][0].toUpperCase());
  if (!hinh) { o.append(dauChu); return o; }
  let lan = 0;
  const img = h("img", { src: hinh, alt: "", width: String(co), height: String(co), decoding: "async", draggable: "false",
    onload: () => { o.classList.add("co-logo"); dauChu.remove(); },
    onerror: () => { o.classList.remove("co-logo"); o.prepend(dauChu); if (cho && lan < HOI_LAI.length) setTimeout(() => { if (o.isConnected) img.src = `${hinh}&lan=${lan}`; }, HOI_LAI[lan++]); else img.remove(); } });
  if (cho) o.append(dauChu); else o.classList.add("co-logo"); // đã biết có logo: để ô trắng trong lúc tải, khỏi nháy chữ cái
  o.append(img);
  return o;
}

// Bước công cụ chỉ mang tên máy `mcp__<ứng dụng>__<việc>`: trả tên ứng dụng, trống là công cụ của chính Zero
export const ungDungCua = (congCu) => { const [dau, ten] = (congCu || "").split("__"); return dau === "mcp" && ten !== "zero" ? ten : ""; };
// Tên máy của việc đó, cho lời rê: chữ người đọc lấy ở lời tả của hãng
export const tenMay = (congCu) => (ungDungCua(congCu) ? congCu.split("__").slice(2).join("__") : null);
export const hinhTheoTen = (ten, co = 16) => hinhUngDung({ ten, hinh: phien.chung || !phien.boNao ? "" : `/api/ung-dung/hinh-theo-ten/${encodeURIComponent(ten)}?bo_nao=${encodeURIComponent(phien.boNao)}` }, co);
