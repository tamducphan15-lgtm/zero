// Tên thư mục của thư mục trợ lý, nói cho người đọc: "_du-an/ban-hang/_du-lieu" là "Bán hàng › Nguồn"
import { phien, tenTep } from "./goi.js";

const PHAN = { "_du-lieu": "Nguồn", "_du-an": "Đã làm ra", _skill: "Cách làm riêng", "_tha-vao-day": "Chưa xếp", "_tep-trong-chat": "Tệp trong chat", "gui-len": "Tệp trong chat", "luu-tru": "Bản cũ đã cất" };
let ten = {}, cua = null; // cua: các tên này của trợ lý nào
export const datTen = (moi) => { ten = moi; cua = phien.boNao; };
export const coTen = () => cua === phien.boNao;
export const cacMang = () => (coTen() && Object.keys(ten).length ? Object.keys(ten) : null); // đường dẫn các mảng việc, trống là còn theo cách cũ
// Tên tệp cho người đọc ở trang của một mảng việc: tệp Zero tự ghi thì gọi bằng lời, ghi chú thì bỏ đuôi
export const tenGon = (ten) => (ten === "dieu-da-day.md" ? "Điều đã dạy" : ten.replace(/\.md$/i, ""));
const GOC = { "_du-lieu": "Dùng chung cho mọi việc", "_du-an": "Mảng việc" }; // hai thư mục này nằm ngoài cùng thì là của mọi mảng
export const tenMuc = (duong) => (coTen() && (ten[duong] || GOC[duong] || PHAN[tenTep(duong)])) || tenTep(duong);
export const tenCho = (duong) => duong.split("/").filter(Boolean).map((_, i, p) => (!i && coTen() && ten[p.slice(0, 2).join("/")] && p[0] === "_du-an" ? "" : tenMuc(p.slice(0, i + 1).join("/")))).filter(Boolean).join(" › ");
