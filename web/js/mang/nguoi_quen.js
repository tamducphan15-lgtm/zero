// Lời dưới câu trả lời vừa gửi cho ai. Danh sách người nằm ở từng ứng dụng, xem web/js/nguoi-quen.js.
import { duoiGui } from "../nguoi-quen.js";

export const duoiTin = (tin) => (tin.mang?.nguoi_quen && tin.trang_thai !== "dang" ? duoiGui(tin.mang.nguoi_quen) : null);
