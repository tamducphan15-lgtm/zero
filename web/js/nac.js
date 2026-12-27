// Nút lùi đóng lớp nổi trên cùng (hộp thoại, ô tìm, ngăn kéo, ngăn xem tệp, bảng chọn trên điện thoại), trang phía sau đứng yên.
// Lớp nào mở cũng thêm một nấc vào lịch sử, mang số thứ tự ở state.nac, và các nấc luôn nằm trên cùng. Sau mỗi lần đổi, số nấc được đưa về bằng số lớp đang mở, nên đóng bằng nút X, Esc hay bấm ra ngoài thì không để lại nấc thừa.
const lop = []; // các lớp đang mở, lớp trên cùng đứng cuối: { el, mo(): còn mở không, dong() }
const duoi = []; // duoi[i]: địa chỉ của trang lúc nấc i + 1 được thêm vào
let dangSang = false; // đang thay nấc trên cùng bằng một trang mới, không phải lùi: trang mới có khi đúng là địa chỉ cũ
let dangLui = null; // đang tự lùi: { giu } là lùi vì lớp vừa đóng, trang phía sau phải đứng yên
let boQua = null, hen = 0; // boQua: { url } địa chỉ vừa lùi về, sự kiện đổi địa chỉ của lần lùi đó thì nuốt đi
let truocLui = "", laLui = true; // địa chỉ của trang ngay trước lần lùi này; lần đổi địa chỉ vừa rồi có phải là lùi, tới không. Sang trang cũng bắn popstate, có khi tới đúng địa chỉ của nấc dưới. Trình duyệt không có `navigation` thì đành coi như lùi
const soNac = () => history.state?.nac || 0, nhip = () => { clearTimeout(hen); hen = setTimeout(khop); }; // đợi hết cú bấm này: vừa đóng hộp vừa sang trang thì sang trang trước đã
// Lùi để đóng lớp thì trang phía sau giữ địa chỉ của nó. Trả ngay chứ không đợi hashchange: hashchange tới sau cả trăm mili giây, bấm sang đúng địa chỉ cũ trong lúc đó thì trình duyệt tưởng đã ở đó rồi
const giuDiaChi = () => {
  if (!window.navigation) { const x = boQua = { url: location.href, sau: true }; setTimeout(() => { if (boQua === x) boQua = null; }, 100); return; } // không biết địa chỉ trước: đợi hashchange nói
  if (!truocLui || location.href === truocLui) return;
  boQua = { url: location.href };
  history.replaceState(history.state, "", truocLui);
};
const lui = (n, giu) => { const x = dangLui = { giu }; history.go(-n); setTimeout(() => { if (dangLui === x) { dangLui = null; khop(); } }, 1000); }; // có lần sang trang khác chen vào là trình duyệt huỷ lần lùi, không báo gì

function khop() {
  if (dangLui) return; // lùi xong thì gọi lại
  for (let i = lop.length - 1; i >= 0; i--) if (!lop[i].mo()) lop.splice(i, 1);
  if (soNac() > lop.length) return lui(soNac() - lop.length, true);
  while (soNac() < lop.length) { duoi[soNac()] = location.href; history.pushState({ ...history.state, nac: soNac() + 1 }, ""); }
}

// Gọi ngay sau khi mở một lớp, và gọi lopDong() sau khi đóng nó, đóng bằng cách nào cũng được
export function lopMo(el, mo, dong) {
  if (!lop.some((x) => x.el === el)) lop.push({ el, mo, dong });
  khop();
}
export const lopDong = nhip;
export const lopYen = async () => { do await new Promise((r) => setTimeout(r)); while (dangLui); khop(); while (dangLui) await new Promise((r) => setTimeout(r)); }; // đợi các nấc rút hết, trước khi thay địa chỉ của trang

addEventListener("popstate", () => {
  if (dangLui && laLui) {
    if (dangLui.giu) giuDiaChi();
    dangLui = null;
    return khop(); // làm ngay: đang gõ dồn thì hẹn giờ bị đẩy lùi, lớp vừa mở chưa kịp có nấc
  }
  if (dangSang || !laLui) return nhip();
  const so = soNac();
  if (so > lop.length) return lui(so - lop.length); // bấm tới một nấc mà lớp của nó đã đóng
  if (so < lop.length && duoi[so] === location.href) { giuDiaChi(); for (const x of lop.splice(so).reverse()) x.dong(); }
  nhip();
});
addEventListener("hashchange", (e) => { // chỉ đóng một lớp thì trang phía sau không vẽ lại. Lúc lớp còn mở trang đã đổi địa chỉ (chọn một viên lọc, cuộc mới nhận mã) thì giữ địa chỉ mới đó
  const bo = boQua?.url === e.newURL && boQua; boQua = null;
  if (!bo) return;
  e.stopImmediatePropagation();
  if (bo.sau && location.href === e.newURL) history.replaceState(history.state, "", e.oldURL);
});
// Sang trang từ trong một lớp: trang mới thay luôn nấc của lớp đó. Trình duyệt cũ không có `navigation` thì nấc nằm lại phía dưới, lùi tới là tự bỏ qua
window.navigation?.addEventListener("navigate", (e) => {
  if (e.navigationType === "traverse") { laLui = true; truocLui = location.href; } else if (e.hashChange) laLui = false;
  if (e.navigationType !== "push" || !e.hashChange || !e.cancelable || !soNac()) return;
  e.preventDefault();
  if (dangLui) return void lopYen().then(() => { location.href = e.destination.url; }); // nấc cũ đang rút: rút xong mới sang
  dangSang = true; setTimeout(() => { dangSang = false; }); location.replace(e.destination.url);
});
// Bảng chọn: trên điện thoại nó phủ gần hết màn nên nút lùi cũng đóng nó
const nho = matchMedia("(max-width: 860px)");
export const bangMo = (el, mo, dong) => { if (nho.matches) lopMo(el, mo, dong); };
document.addEventListener("toggle", (e) => {
  const m = e.target; if (m.popover !== "auto") return;
  if (e.newState !== "open") lopDong(); else bangMo(m, () => m.matches(":popover-open"), () => m.hidePopover());
}, true);
nhip(); // tải lại trang lúc một lớp đang mở: lớp mất rồi thì nấc của nó cũng bỏ
