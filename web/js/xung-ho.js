// Gọi người đang dùng đúng cách họ đã chọn ở màn chào: "anh", "chị"; chưa chọn thì "anh chị". Là hàm vì lúc nạp tệp chưa biết ai đăng nhập.
import { phien } from "./goi.js";
import { xung } from "./goi-y.js";
import { hoaDau } from "./ngay-gio.js";

export const anh = () => xung(phien.toi?.nguoi || {});
export const Anh = () => hoaDau(anh());
