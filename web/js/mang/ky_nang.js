// Trang Kỹ năng: các cách làm riêng nằm trong thư mục trợ lý, và nút lưu cách làm dưới câu trả lời.
import { nut, NET } from "../dom.js";
import { trangCachLam } from "../mang-viec.js";

NET.ky_nang = "M21.42 10.922a1 1 0 0 0-.019-1.838L12.83 5.18a2 2 0 0 0-1.66 0L2.6 9.08a1 1 0 0 0 0 1.832l8.57 3.908a2 2 0 0 0 1.66 0ZM22 10v6M6 12.5V16a6 3 0 0 0 12 0v-3.5";

export const trang = [{ ma: "ky-nang", ten: "Kỹ năng", tenThe: "Mọi kỹ năng", bt: "ky_nang", nhom: "nang", thu: 1, ta: "Cách làm riêng cho một loại việc, như viết bảng hiệu. Gặp đúng việc là Zero mở ra làm theo.",
  cach: ["Làm xong một việc ưng ý thì bấm Lưu cách làm này ngay dưới câu trả lời.", "Hoặc kể cho Zero cách anh chị vẫn làm, kèm một bản mẫu.", "Lần sau gặp việc như vậy là Zero làm y như thế."], ve: trangCachLam }];

const RIENG = /^mcp__zero__(?!read_file$|write_file$|edit_file$|edit_sheet$|write_doc$|run$)/; // việc sổ sách của Zero thì không có cách làm nào để lưu
const coViec = (tin) => tin.trang_thai === "xong" && tin.buoc?.some((b) => b.trang_thai === "xong" && !RIENG.test(b.ten));
export const nutTin = (tin, khung) => coViec(tin) && khung.gui ? nut("Lưu cách làm này", () => khung.gui("Ghi lại cách làm vừa rồi để lần sau gặp việc như vậy thì làm y như thế."), { bt: "ky_nang", kieu: "nut-chu" }) : null;
