// Thẻ của một tệp Zero làm ra: hiện từ lúc bắt đầu ghi, từng dòng chạy vào trước mắt, xong thì sáng lên và mở được ngay.
import { h, bieu, nut, nutHinh, bao, baoLoi } from "./dom.js";
import { goi, lay, moTep, tenTep, phien } from "./goi.js";
import { gop } from "./mang.js";
import { coTen, datTen, tenMuc } from "./ten-cho.js";
import { doiCho, itDong, RA } from "./dong-nghi.js";
import { moCho } from "./tep/xem.js";

const LOAI = [[/\.(xlsx|xlsm|csv|tsv)$/i, "bang", "Bảng tính", "dòng"], [/\.docx$/i, "van", "Văn bản Word"], [/\.md$/i, "van", "Ghi chú"], [/\.pptx$/i, "van", "Bài trình bày"], [/\.html?$/i, "van", "Trang web"], [/\.(txt|rtf)$/i, "van", "Văn bản"]];
const loaiCua = (ten) => LOAI.find(([m]) => m.test(ten)) || [null, "van", "Tệp"];
const NS = "http://www.w3.org/2000/svg";
function hinhTep(kieu) { // tờ giấy có ô kẻ cho bảng, có dòng chữ cho văn bản
  const s = document.createElementNS(NS, "svg"), net = kieu === "bang" ? "M8 11h16M8 17h16M8 23h16M13.5 7v20" : "M9 11h14M9 16h14M9 21h9";
  s.setAttribute("viewBox", "0 0 32 34"); s.setAttribute("class", "tt-hinh"); s.setAttribute("aria-hidden", "true");
  for (const [d, lop] of [["M7 2h13l7 7v21a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2Z", "to"], [net, "net"]]) { const p = document.createElementNS(NS, "path"); p.setAttribute("d", d); p.setAttribute("class", lop); s.append(p); }
  return s;
}

// Bấm Mở: chính thẻ nở ra thành ngăn xem bên cạnh
async function noRa(the, duong) {
  const mo = () => (gop.moTep[0] || moTep)(duong).catch(baoLoi);
  if (!document.startViewTransition || itDong.matches) return mo();
  the.style.viewTransitionName = "the-tep"; document.body.classList.add("dang-no");
  let ngan;
  const v = document.startViewTransition(async () => { the.style.viewTransitionName = ""; await mo(); if (matchMedia("(max-width: 860px)").matches) the.style.visibility = "hidden"; /* màn hẹp: ngăn phủ kín cuộc, thẻ thật mà còn hiện dưới nó thì thấy hai thẻ */ ngan = document.querySelector(".ngan-xem:not([hidden])"); if (ngan) ngan.style.viewTransitionName = "the-tep"; });
  await v.finished.catch(() => {});
  if (ngan) ngan.style.viewTransitionName = "";
  the.style.visibility = "";
  document.body.classList.remove("dang-no");
}

export function taoTheTep(duong, moi) {
  const quyDinh = /(^|\/)QUY-DINH\.md$/i.test(duong), mang = quyDinh ? duong.split("/").slice(0, -1).join("/") : "", tenQd = () => (mang ? "Quy định " + tenMuc(mang) : "Quy định chung"), ten = quyDinh ? "Quy định" : tenTep(duong), [, kieu, tenLoai, donVi] = loaiCua(ten);
  const phu = h("span", { class: "tt-phu" }), xem = h("div", { class: "tt-xem", "aria-hidden": "true", hidden: true }), trong = h("div", { class: "tt-trong" }), nutCho = h("div", { class: "hang" });
  xem.append(trong);
  const el = h("section", { class: "the-tep dang", "aria-label": "Tệp " + ten, "data-duong": duong }, h("div", { class: "tt-dau" }, hinhTep(kieu), h("div", { class: "tt-chu" }, h("strong", { title: duong }, ten), phu), nutCho), xem);
  let chu = "", soDong = 0, xong = false, soCuoi = 0;
  if (quyDinh) { const dat = () => { el.querySelector("strong").textContent = tenQd(); }; coTen() ? dat() : lay("/mang-viec").then((mv) => { if (mv) { datTen(mv.ten); dat(); } }, () => {}); }
  const vietO = (c) => c.startsWith("=") ? h("i", {}, "tự tính") : /^-?\d{4,}$/.test(c) ? (+c).toLocaleString("vi-VN") : /^\d{4}-\d\d-\d\d$/.test(c) ? c.split("-").reverse().join("/") : c;
  const dongBang = (o) => h("div", { class: "tt-dong" }, o.map((c) => h("span", {}, vietO(c))));
  function vaoCuoi(cac) {
    const cao = trong.offsetHeight;
    trong.append(...cac);
    while (trong.children.length > 24) trong.firstChild.remove();
    if (!itDong.matches && cao) { trong.animate([{ transform: `translateY(${Math.min(60, Math.max(0, trong.offsetHeight - cao))}px)` }, { transform: "none" }], { duration: 260, easing: RA }); }
  }
  return { el, moi,
    ghi({ hang, chu: them, so }) { // phần vừa viết thêm, lúc tệp còn đang ghi
      if (xong) return;
      if (hang?.length) vaoCuoi(hang.map(dongBang));
      if (them) {
        chu += them;
        const dong = chu.split("\n"), moiXong = dong.slice(soDong, -1).filter((d) => d.trim()); soDong = dong.length - 1;
        if (kieu === "bang") { if (moiXong.length) vaoCuoi(moiXong.map((d) => dongBang(d.split(/[,;\t]/).slice(0, 8)))); }
        else { if (!trong.firstChild) trong.append(h("p")); trong.firstChild.textContent = chu.slice(-1200).replace(/[*#`|]+/g, "").replace(/\n{2,}/g, "\n"); }
      }
      if (trong.childElementCount) xem.hidden = false;
      phu.textContent = "Zero đang ghi" + (so > 1 ? `, ${so} dòng` : "");
    },
    dang() { if (!phu.textContent) phu.textContent = "Zero đang ghi"; },
    // song: người ta đang nhìn nó xong, không phải mở lại cuộc cũ. ban: mã bản trước để hoàn tác, chỉ có khi tệp đã có từ trước
    // tu, vao: tệp chỉ được dời chỗ, từ đường dẫn nào, vào mảng việc nào
    xong({ so, song, ban, tu, vao, chiXem }) {
      const lanDau = !xong; xong = true;
      soCuoi = so || soCuoi;
      const dem = donVi && soCuoi > 1 ? `, ${soCuoi} ${donVi}` : "";
      const lam = () => {
        el.classList.remove("dang"); xem.hidden = true; trong.replaceChildren();
        phu.textContent = quyDinh ? "Zero đã ghi quy định, nơi lấy số" : tu ? (vao ? "Đã xếp vào " + vao : "Zero đã dời chỗ") : `${moi ? "Zero đã tạo" : "Zero đã sửa"} · ${tenLoai}${dem}`;
        const mo = phien.coTep(duong) && nut("Mở", () => { if (quyDinh) location.hash = duong.includes("/") ? "#/tep/" + duong.split("/").slice(0, -1).map(encodeURIComponent).join("/") : "#/bai-hoc"; else noRa(el, duong); }, { kieu: "tt-mo", title: "Mở " + ten }), tra = (tu || ban && !moi && !quyDinh) && !chiXem && nut("Hoàn tác", () => (tu ? veCho(tra) : hoanTac(tra)), { kieu: "nut-chu", bt: "thu_lai" });
        if (!nutCho.childElementCount || tra && !nutCho.querySelector(".nut-chu")) nutCho.replaceChildren(...[tra, !quyDinh && !phien.chung && nutHinh("mo_ngoai", "Mở thư mục chứa tệp", () => moCho(duong)), mo].filter(Boolean));
      };
      async function veCho(n) {
        n.disabled = true;
        try { await goi("POST", "/tep/ve-cho", { duong, ve: tu }); n.replaceChildren(bieu("xong", 15), "Đã về chỗ cũ"); } catch (e) { n.disabled = false; baoLoi(e); }
      }
      async function hoanTac(n) {
        n.disabled = true;
        try {
          const r = await goi("POST", `/tep/ban/${ban}/lay-lai`);
          n.replaceChildren(bieu("xong", 15), "Đã về bản trước");
          bao(`${ten} đã về như trước câu này.`, r.truoc ? { nutThem: ["Làm lại", async () => { await goi("POST", `/tep/ban/${r.truoc}/lay-lai`); n.disabled = false; n.replaceChildren(bieu("thu_lai", 15), "Hoàn tác"); }], lau: 9000 } : {});
        } catch (e) { n.disabled = false; baoLoi(e); }
      }
      if (!song || !lanDau) return lam();
      doiCho(xem, lam); el.classList.add("vua-xong");
    } };
}
