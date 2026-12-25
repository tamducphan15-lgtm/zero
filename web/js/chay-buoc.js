// Các bước của một lần chạy quy trình: tới đâu, ai làm, ra gì, và chỗ đang đợi người quyết. Dùng ở trang Việc và trang Quy trình.
import { h, bieu, nut, baoLoi, baoLau } from "./dom.js";
import { goi } from "./goi.js";
import { goiDung } from "./xung-ho.js";

export const LOAI = { lam: "Làm", kiem: "Kiểm", duyet: "Duyệt" };
const RA_SAO = { cho: ["Chưa tới", ""], dang: ["Đang làm", ""], xong: ["Xong", "tot"], bo: ["Bỏ qua", ""], hoi: ["Đợi anh chị", "cho"], hong: ["Chưa làm được", "loi"], dung: ["Đã dừng", ""] };
const NUT = { duyet: { nhan: "Nhận", sua: "Sửa lại" }, kiem: { nhan: "Nhận", sua: "Làm lại" }, lam: { sua: "Làm lại bước này", nhan: "Đi tiếp, khỏi làm lại" } };

export function quyet(b, xong) {
  const o = h("div", { class: "hang" }), gui = async (viec, chu = "") => {
    const cac = [...o.querySelectorAll("button")];
    cac.forEach((x) => { x.disabled = true; });
    try { await goi("POST", "/quy-trinh/buoc/" + b.ma, { viec, chu }); await xong(); } catch (e) { baoLoi(e); cac.forEach((x) => { x.disabled = false; }); }
  };
  if (b.trang_thai === "hoi" && b.loi.startsWith("Đang đợi bấm thẻ")) return h("div", { class: "hang" }, h("a", { class: "nut nut-xac-nhan", href: `#/tro-chuyen/${b.hoi_thoai}/${b.tin}` }, "Mở để bấm"));
  const bam = {
    nhan: () => gui("nhan"),
    sua: () => {
      const chu = h("textarea", { rows: "2", maxlength: "2000", required: b.loai === "duyet", "aria-label": "Cần sửa gì", placeholder: b.loai === "duyet" ? "Cần sửa gì?" : "Dặn thêm, để trống cũng được" });
      o.replaceChildren(chu, nut("Gửi", () => { if (chu.reportValidity()) gui("sua", chu.value); }, { kieu: "nut-xac-nhan" }), nut("Thôi", ve));
      chu.focus();
    },
  };
  function ve() {
    o.replaceChildren(...Object.entries(NUT[b.loai]).filter(([k]) => k === "nhan" || b.lam_duoc).map(([k, ten], i) => nut(ten, bam[k], { kieu: i ? "" : "nut-xac-nhan" })),
      ...(b.trang_thai === "dung" ? [] : [nut("Dừng", () => gui("dung"), { kieu: "nut-nguy" })]));
  }
  ve();
  return o;
}

export const veBuoc = (ds, xong) => h("ol", { class: "ds-buoc" }, ds.map((b, i) => {
  const [chu, mau] = RA_SAO[b.trang_thai], doi = ["hoi", "hong", "dung"].includes(b.trang_thai);
  return h("li", { class: "buoc-chay b-" + b.trang_thai }, h("span", { class: "so-buoc" }, b.trang_thai === "xong" ? bieu("xong", 14) : String(b.thu)), h("div", { class: "bc-than" },
    h("p", {}, h("strong", {}, b.ten), " ", h("span", { class: "huy " + mau }, goiDung(chu))),
    h("p", { class: "nho" }, [LOAI[b.loai], b.loai !== "duyet" && b.nguoi_lam, i && ds[i - 1].chang === b.chang && "cùng lúc với bước trên", b.ms && baoLau(b.ms), b.so_lan > 0 && `đã làm lại ${b.so_lan} lần`].filter(Boolean).join(", ")),
    b.loi && b.trang_thai !== "xong" && h("p", { class: "nhieu-dong" }, b.loi),
    b.nghi && h("p", { class: "nho" }, "Máy tự kiểm thấy chỗ chưa chắc, mở ra xem."),
    b.chu && b.trang_thai !== "cho" && h("p", { class: "nho ba-dong" }, b.chu),
    b.tin && h("a", { class: "nut-chu", href: `#/tro-chuyen/${b.hoi_thoai}/${b.tin}` }, b.trang_thai === "dang" ? "Xem đang làm" : "Mở trong Trò chuyện", bieu("mui_ten", 14)),
    doi && quyet(b, xong)));
}));
