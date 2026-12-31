// Thẻ xin phép cho tin và thư gửi đi: bày nguyên lời sẽ gửi, sửa được ngay tại chỗ, cả địa chỉ email người nhận. Các thứ khác chỉ để đọc.
import { h, oNhap } from "./dom.js";

const TIEU_DE = /^(subject|title|tieu_?de)$/i;
// Chữ đang sửa của từng thẻ nằm trong trình duyệt như chữ đang gõ ở ô soạn: thẻ vẽ lại, sang trang khác hay tải lại trang đều còn. Bấm xong thẻ thì bỏ
const KHOA = (ma) => "zero.the." + ma, doc = (ma) => { try { return JSON.parse(localStorage.getItem(KHOA(ma))) || {}; } catch { return {}; } };
export const quenLoiSua = (ma) => localStorage.removeItem(KHOA(ma));
const ghi = (ma, chu) => { try { Object.keys(chu).length ? localStorage.setItem(KHOA(ma), JSON.stringify(chu)) : quenLoiSua(ma); } catch { /* hết chỗ thì chữ vẫn còn trong ô */ } };

// t.gui: {qua: tên ứng dụng, o: đường tới từng ô chữ sửa được, toi: đường tới từng ô địa chỉ email sửa được}, trống là thẻ thường. veKhac(cặp): vẽ các ô chỉ để đọc. Trả về {el, ten, lay()}: lay() là [{o, chu}] đúng như đang hiện
export function oLoiGui(t, tenO, veKhac, doi) {
  if (!t.gui) return null;
  const nho = new Map(Object.entries(doc(t.ma)));
  const goc = (d) => d.reduce((x, k) => x[k], t.tham_so), khoa = (d) => d.join("\u0000"), trong = (d) => (nho.get(khoa(d)) ?? goc(d));
  const bo = (o, duong) => Object.fromEntries(Object.entries(o).filter(([k]) => ![...t.gui.o, ...t.gui.toi].some((d) => khoa(d) === khoa([...duong, k]))).map(([k, v]) => [k, v && typeof v === "object" && !Array.isArray(v) ? bo(v, [...duong, k]) : v]).filter(([, v]) => !(v && typeof v === "object" && !Object.keys(v).length)));
  const laToi = (d) => t.gui.toi.includes(d), xep = [...t.gui.toi, ...[...t.gui.o].sort((a, b) => TIEU_DE.test(b.at(-1)) - TIEU_DE.test(a.at(-1)))]; // người nhận, tiêu đề, rồi nội dung
  const cao = (o) => { if (o.matches("textarea") && !CSS.supports("field-sizing", "content")) { o.style.height = "auto"; o.style.height = o.scrollHeight + 2 + "px"; } };
  // Đang gõ ở cuối ô mà hàng nút dính đáy che mất dòng đó thì cuộn thêm vừa đủ
  const hienDong = (o) => {
    const hang = o.closest(".the-hoi")?.querySelector(".the-nut")?.getBoundingClientRect(), lech = hang && o.selectionStart === o.value.length ? o.getBoundingClientRect().bottom + 10 - hang.top : 0;
    if (lech <= 0) return;
    let c = o.parentElement; while (c && !/auto|scroll/.test(getComputedStyle(c).overflowY)) c = c.parentElement;
    (c || document.scrollingElement).scrollTop += lech;
  };
  const cac = xep.map((d) => {
    const mot = laToi(d) || TIEU_DE.test(d.at(-1)), o = h(mot ? "input" : "textarea", { ...(mot ? { type: laToi(d) ? "email" : "text", ...(laToi(d) && { required: true, autocomplete: "off", "data-loi": "Địa chỉ email chưa đúng.", onchange: () => o.checkValidity() }) } : { rows: "2" }), value: trong(d), oninput: () => { o.value === goc(d) ? nho.delete(khoa(d)) : nho.set(khoa(d), o.value); ghi(t.ma, Object.fromEntries(nho)); cao(o); doi(); hienDong(o); } });
    return [d, o];
  });
  const khac = bo(t.tham_so, []);
  const el = h("div", { class: "loi-gui" }, Object.keys(khac).length > 0 && veKhac(khac), cac.map(([d, o]) => oNhap(tenO(d.at(-1)), o)));
  new ResizeObserver(() => cac.forEach(([, o]) => cao(o))).observe(el); // vừa hiện ra hay đổi bề rộng thì ô cao đúng bằng chữ
  return { el, ten: t.gui.qua && "Gửi qua " + t.gui.qua, lay: () => cac.map(([d, o]) => ({ o: d, chu: o.value })), du: () => cac.every(([, o]) => o.value.trim() && o.validity.valid), khoa: (k) => cac.forEach(([, o]) => { o.disabled = k; }), sau: () => { const ts = structuredClone(t.tham_so); for (const [d, o] of cac) d.slice(0, -1).reduce((x, k) => x[k], ts)[d.at(-1)] = o.value; return ts; } };
}
