// Lệnh gõ bằng dấu / ở ô soạn. Phần chạy ở máy chủ nằm ở zero/mang/lenh.py, dùng chung với Telegram.
import { h, bao, hop } from "../dom.js";
import { goi, phien } from "../goi.js";
import { gop } from "../mang.js";

const canCuoc = (soan) => { const ma = soan.cuoc(); if (!ma) bao("Chưa có cuộc nào đang mở."); return ma; };

function giup() {
  const phim = [["Ctrl K", "Tìm trang, cuộc trò chuyện, tệp, lệnh"], ["Alt N", "Mở cuộc mới"], ["Ctrl B", "Thu gọn hoặc mở thanh bên"], ["Ctrl /", "Mở bảng này"], ["Enter", "Gửi câu đang gõ"], ["Shift Enter", "Xuống dòng"], ["Esc", "Dừng câu Zero đang trả lời"], ["Tab", "Dùng câu gợi ý chữ mờ"], ["@tên", "Gọi một chuyên gia trả lời câu này"], ["Bôi đen một đoạn", "Hỏi tiếp về đúng đoạn đó"]].slice(matchMedia("(pointer: coarse)").matches ? -2 : 0); // điện thoại không có phím, và ở đó Enter là xuống dòng
  const ds = (dong) => h("dl", { class: "ds-lenh" }, dong.flatMap(([a, b]) => [h("dt", {}, a), h("dd", {}, b)]));
  hop("Lệnh và phím tắt", ds(phim), ds(gop.lenh.map((l) => ["/" + l.ma, l.ten + (l.goi ? ": " + l.goi : "")])), h("p", { class: "nho" }, "Lệnh lập kế hoạch, đặt mục tiêu, nhớ, nén, đổi model, xuất dùng được cả trên Telegram. Ở đó gõ gạch dưới thay gạch ngang, ví dụ /ke_hoach."));
}

export const lenh = [
  { ma: "ke-hoach", cu: "plan", thu: 1, ten: "Chỉ lập kế hoạch, bấm mới làm", goi: "việc cần làm", nhanTep: true, chay: (soan, chu, tep) => { if (!chu.trim()) return soan.dien("/ke-hoach "); return soan.viec.gui(chu, tep, { lenh: { ma: "plan" } }); } },
  { ma: "nho", ten: "Nhớ một điều", goi: "điều cần nhớ, để trống thì mở trang Trí nhớ", chay: (soan, chu) => { if (!chu.trim()) { location.hash = "#/tri-nho"; return; } return soan.viec.gui("Nhớ giúp tôi: " + chu, [], { lenh: { ma: "nho" } }); } },
  { ma: "gon", ten: "Nén cuộc dài, giữ điều đã chốt", chay: async (soan) => {
    const ma = canCuoc(soan);
    if (!ma) return;
    const dong = bao("Đang nén cuộc này, chừng nửa phút.", { lau: 120000 });
    let r;
    try { r = await goi("POST", `/hoi-thoai/${ma}/gon`); } finally { dong(); }
    bao(`Đã nén từ ${r.truoc.toLocaleString("vi-VN")} chữ còn ${r.sau.toLocaleString("vi-VN")} chữ. Tin cũ vẫn xem được như thường.`);
    if (soan.cuoc() === ma) soan.moLai();
  } },
  { ma: "doi-model", cu: "model", ten: "Đổi model cho cuộc này", chay: (soan) => soan.chonModel() },
  { ma: "xuat", ten: "Lấy cả cuộc thành tệp", chay: (soan) => { const ma = canCuoc(soan); if (ma) h("a", { href: `/api/hoi-thoai/${ma}/xuat?bo_nao=${phien.boNao}`, download: "" }).click(); } },
  { ma: "moi", ten: "Mở cuộc mới", chay: () => { location.hash = "#/tro-chuyen"; } },
  { ma: "giup", ten: "Xem mọi lệnh và phím tắt", chay: giup },
];
