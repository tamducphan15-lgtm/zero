// "Viết tiếp" sau một câu bị cắt ngang: phần mới nối thẳng vào chữ đang dở, người đọc chỉ thấy một bài liền.
export const CAU_VIET_TIEP = "Viết tiếp đúng từ chỗ đang dở, không lặp lại phần đã viết.";
const NUA_CHU = /(?<=\s)[\p{L}\p{N}_]+$/u, MO_KHOI = /^(\d{1,3}[.)]\s|[-*+•]\s|#|\|)/, DAU_TREO = /\n[ \t]*(\d{1,3}[.)]|[-*+•]|\|)$/;

// Lúc dừng, máy chủ bỏ chữ cuối còn dở và để lại dấu cách. Câu dừng từ bản cũ chưa có dấu cách đó thì bỏ chữ cuối ở đây, đúng như phần dở kể cho model. Xem `phan_do` trong hoi_thoai.py
export function ghep(cu, moi) {
  const tron = cu.trimEnd(), chu = cu === tron ? tron.replace(NUA_CHU, "") : tron, than = chu.trimEnd(), them = moi.trimStart();
  if (!them || !than) return them || cu; // chữ mới chưa tới thì phần cũ để nguyên, kể cả nửa chữ ở cuối
  const ho = (chu === tron ? cu.slice(tron.length) : chu.slice(than.length)) + moi.slice(0, moi.length - them.length), khoi = MO_KHOI.test(them);
  if (khoi && DAU_TREO.test(than)) return than.replace(DAU_TREO, "\n") + them; // số thứ tự đứng một mình, phần mới đã viết lại nó
  return than + (/\n\s*\n/.test(ho) ? "\n\n" : khoi || ho.includes("\n") ? "\n" : " ") + them;
}
