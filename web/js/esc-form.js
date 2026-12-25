// Biểu mẫu dài: Esc là thôi, nhưng đã gõ dở thì giữ lại và nói phải bấm gì.
import { escDong, bao } from "./dom.js";

export function escForm(el, dong) {
  const chu = () => [...el.querySelectorAll("input:not([type=checkbox], [type=radio]), textarea")].map((o) => o.value).join("\n"), dau = chu();
  escDong(el, () => (chu() === dau ? dong() : bao("Đang viết dở. Bấm Thôi nếu muốn bỏ.")));
  return el;
}
