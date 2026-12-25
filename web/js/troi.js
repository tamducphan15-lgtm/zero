// Danh sách vừa đổi thì thứ còn lại trôi từ chỗ cũ tới chỗ mới, và chưa nhận bấm ngay: thứ vừa trôi tới dưới ngón tay không bị bấm nhầm.
const KHOA_BAM = 400, giam = matchMedia("(prefers-reduced-motion: reduce)");
export function khoaBam(o, lau = KHOA_BAM) {
  o.style.pointerEvents = "none"; clearTimeout(o.henMo); o.henMo = setTimeout(() => { o.style.pointerEvents = ""; }, lau);
}
// o: khung chứa. cac: hàm trả về các phần tử cần trôi, gọi trước và sau `lam`. ten: cách nhận ra cùng một thứ khi nó được vẽ lại
export function troi(o, cac, lam, ten = (e) => e.dataset.ma || e) {
  const cu = new Map(cac().map((e) => [ten(e), e.getBoundingClientRect().top]));
  lam(); khoaBam(o);
  if (giam.matches || !cu.size) return;
  for (const e of cac()) {
    const y = cu.has(ten(e)) ? cu.get(ten(e)) - e.getBoundingClientRect().top : null;
    if (y === null) e.animate({ opacity: [0, 1] }, { duration: 150, easing: "ease-out" }); else if (Math.abs(y) > 1) e.animate({ transform: [`translateY(${y}px)`, "none"] }, { duration: 220, easing: "cubic-bezier(0.77, 0, 0.175, 1)" });
  }
}
