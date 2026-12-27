// Mở cuộc mới, ô soạn có sẵn câu này, con trỏ ở cuối, chưa gửi. Ô đó đang có chữ viết dở thì trả lại được.
import { bao } from "./dom.js";
import { phien } from "./goi.js";

export function sangCuocMoi(chu) {
  const khoa = `zero.nhap.${phien.boNao}.moi`, cu = localStorage.getItem(khoa);
  localStorage.setItem(khoa, JSON.stringify({ chu, tep: [] }));
  location.hash = "#/tro-chuyen";
  if (cu) bao("Đã thay câu đang viết dở ở cuộc mới.", { hoanTac: () => { localStorage.setItem(khoa, cu); dispatchEvent(new HashChangeEvent("hashchange", { oldURL: location.href, newURL: location.href })); } });
}
