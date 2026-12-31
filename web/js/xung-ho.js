// Gọi người đang dùng đúng cách họ đã chọn ở màn chào: "anh", "chị", "cô". Chưa chọn, hay người ngoài xem liên kết chia sẻ, thì "anh chị". Chỉ gọi lúc vẽ: lúc nạp tệp chưa biết ai đăng nhập.
import { phien } from "./goi.js";
import { hoaDau } from "./ngay-gio.js";

export const anh = () => phien.toi?.nguoi?.goi || "anh chị";
export const Anh = () => hoaDau(anh());
export const goiDung = (chu) => chu.replace(/anh chị/g, anh()).replace(/Anh chị/g, Anh()); // cho lời đã viết sẵn trong hằng số

// Vừa đổi tên hay cách gọi: `moi` là lời máy chủ đáp. Mọi chỗ đang hiện tên nghe "doi-goi" mà vẽ lại
export function doiToi(moi) {
  const { nguoi, bo_nao } = phien.toi;
  if (moi.ten) for (const b of bo_nao) b.ai = b.ai.map((t) => (t === nguoi.ten ? moi.ten : t));
  Object.assign(nguoi, moi, moi.ten && { hoi_ten: false });
  dispatchEvent(new Event("doi-goi"));
}

// Gọi kèm tên ở lời chào: "anh Bình", "sếp Bình". Cách gọi có tên riêng ("cô Ba") hay biệt danh ("Bống") thì dùng nguyên. Chưa chọn, hay chọn "bạn", thì chỉ còn tên
const TIENG = ["anh", "chị", "sếp", "thầy", "cô", "chú", "bác", "ông", "bà", "cậu", "dì", "dượng", "thím", "mợ", "em"];
export const xungTen = ({ goi, ten }) => (!goi || goi === "bạn" ? ten : TIENG.includes(goi) ? `${goi} ${ten}` : goi);
