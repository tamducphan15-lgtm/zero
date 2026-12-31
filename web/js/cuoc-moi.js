// Mở cuộc mới, ô soạn có sẵn câu này, con trỏ ở cuối, chưa gửi. Ô đó đang có chữ viết dở thì trả lại được.
import { bao } from "./dom.js";
import { goi, phien } from "./goi.js";
import { gop } from "./mang.js";

export function sangCuocMoi(chu) {
  const khoa = `zero.nhap.${phien.boNao}.moi`, cu = localStorage.getItem(khoa);
  localStorage.setItem(khoa, JSON.stringify({ chu, tep: [] }));
  location.hash = "#/tro-chuyen";
  if (cu) bao("Đã thay câu đang viết dở ở cuộc mới.", { hoanTac: () => { localStorage.setItem(khoa, cu); dispatchEvent(new HashChangeEvent("hashchange", { oldURL: location.href, newURL: location.href })); } });
}

// Gửi câu này luôn ở một cuộc mới rồi sang cuộc đó. lenh: { ma, cach_lam } của kỹ năng nó dùng
export async function nhoNgay(chu, lenh) {
  const trang = Object.assign({}, ...await Promise.all(gop.kemGui.map((f) => f())), { lenh });
  delete trang.tep_mo; // tệp mở cạnh cuộc trước, không phải của câu này
  const { ma } = await goi("POST", "/hoi-thoai");
  await goi("POST", `/hoi-thoai/${ma}/tin`, { chu, tep: [], trang });
  location.hash = "#/tro-chuyen/" + ma;
}
