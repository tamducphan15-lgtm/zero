// Dùng như ứng dụng: cài lên máy, thông báo đẩy, tự lấy bản mới, bấm thông báo thì mở đúng chỗ.
import { h, bieu, nut, nutHinh, NET, khoiLoi, bao, baoLoi, congTac } from "../dom.js";
import { goi, lay, phien, LoiGoi } from "../goi.js";
import { gop } from "../mang.js";

NET.dien_thoai = "M7 2h10a2 2 0 0 1 2 2v16a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2ZM12 18h.01";
const ua = navigator.userAgent, laIPhone = /iPhone|iPad|iPod/.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1), laAndroid = /Android/.test(ua);
const daCai = () => matchMedia("(display-mode: standalone)").matches || navigator.standalone === true;
const tho = "serviceWorker" in navigator && isSecureContext ? navigator.serviceWorker : null;
tho?.register("/sw.js").catch((e) => console.warn("Chưa giữ được vỏ trang", e));

// ---------- bấm vào thông báo ----------
const tham = new URLSearchParams(location.search);
if (tham.get("nao")) { localStorage.setItem("zero.bo_nao", tham.get("nao")); history.replaceState(null, "", "/" + location.hash); }
tho?.addEventListener("message", async ({ data: { di, nao } }) => {
  if (nao && nao !== phien.boNao && phien.toi?.bo_nao.some((b) => b.ma === nao)) await phien.doiNao(nao);
  if (location.hash === di) dispatchEvent(new HashChangeEvent("hashchange")); else location.hash = di;
});

// ---------- bản mới ----------
let banNay, dangHoi;
const dangGo = () => document.querySelector("dialog[open]") || (document.activeElement?.matches("input,textarea,[contenteditable]") && (document.activeElement.value ?? document.activeElement.textContent));
async function taiLai() { await Promise.all(gop.roiNao.map((f) => f())); location.reload(); }
async function hoiBan() {
  if (dangHoi || document.hidden || !phien.toi) return;
  dangHoi = true;
  try {
    const { ban } = await lay("/ban");
    banNay ??= ban;
    if (ban !== banNay) { banNay = ban; if (dangGo()) bao("Zero vừa có bản mới.", { nutThem: ["Lấy bản mới", taiLai], lau: 60000 }); else await taiLai(); }
  } catch { /* Zero đang mở lại: lần sau hỏi tiếp */ }
  dangHoi = false;
}
document.addEventListener("visibilitychange", hoiBan);
setInterval(hoiBan, 15000);
hoiBan();

// ---------- cài ----------
const buoc = (...ds) => h("ol", { class: "cac-buoc-cai" }, ds.map((b) => h("li", {}, b)));
async function cai() { const m = window.moiCai; window.moiCai = null; await m.prompt(); await m.userChoice; dispatchEvent(new Event("moi-cai")); }
function cachCai() {
  if (daCai()) return [h("p", {}, "Zero đang mở như một ứng dụng trên máy này.")];
  if (window.moiCai) return [h("p", { class: "nho" }, "Có biểu tượng riêng, mở toàn màn hình, nhận được thông báo."), h("div", { class: "hang" }, nut("Cài Zero trên máy này", () => cai().catch(baoLoi), { bt: "nhap_vao", kieu: "nut-xac-nhan" }))];
  if (laIPhone) return [buoc("Mở trang này bằng Safari.", "Bấm nút Chia sẻ, ô vuông có mũi tên đi lên.", "Kéo xuống, chọn Thêm vào MH chính.", "Bấm Thêm. Từ đó mở Zero bằng biểu tượng ngoài màn hình."), !isSecureContext && canHttps("Cài kiểu này chưa nhận được thông báo.")];
  if (!isSecureContext) return [canHttps("Trang đang mở qua địa chỉ http nên trình duyệt chưa cho cài.")];
  if (laAndroid) return [buoc("Mở trang này bằng Chrome.", "Bấm nút ba chấm ở góc trên bên phải.", "Chọn Thêm vào màn hình chính, rồi Cài đặt.")];
  return [buoc("Mở trang này bằng Chrome hoặc Edge.", "Bấm biểu tượng cài đặt ở cuối thanh địa chỉ. Edge thì có thể vào nút ba chấm, chọn Ứng dụng.", "Bấm Cài đặt.")];
}
const canHttps = (chu) => h("p", { class: "con-nghi" }, bieu("canh_bao", 16), h("span", {}, chu + " Cần mở Zero bằng địa chỉ https. ", phien.toi.nguoi.la_chu ? ["Bật ở trang ", h("a", { href: "#/tu-xa" }, "Dùng từ xa"), "."] : "Nhờ Chủ bật ở trang Dùng từ xa."));
function khoiCai() {
  const goc = h("div", { class: "khoi" }), ve = () => goc.replaceChildren(...cachCai().filter(Boolean));
  addEventListener("moi-cai", ve); ve();
  return goc;
}

// Mời cài trên điện thoại mở bằng địa chỉ https: một dòng cuối màn chào, nằm trong dòng chảy nên không che gì. Đóng một lần là thôi hẳn, về sau còn ở trang Cài đặt
if ((laIPhone || laAndroid) && isSecureContext && !daCai() && !localStorage.getItem("zero.nhac_cai")) {
  const thoi = () => { localStorage.setItem("zero.nhac_cai", "1"); nhin.disconnect(); dai.remove(); };
  const dai = h("div", { class: "nhac-cai" }, bieu("dien_thoai"), h("span", {}, "Đưa Zero ra màn hình chính để mở nhanh và nhận thông báo."),
    h("button", { type: "button", class: "nut-chu", onclick: () => { thoi(); window.moiCai ? cai().catch(baoLoi) : location.hash = "#/cai-dat"; } }, "Xem cách"), nutHinh("dong", "Đóng", thoi));
  const nhin = new MutationObserver(() => { const o = document.querySelector(".man-chao > .duoi-soan"); if (o?.firstElementChild && !o.contains(dai)) o.append(dai); }); // màn chào vẽ xong phần của nó rồi mới thêm vào cuối
  nhin.observe(document.body, { childList: true, subtree: true });
}

// ---------- thông báo đẩy ----------
const chu64 = (b) => btoa(String.fromCharCode(...new Uint8Array(b))).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
const may64 = (s) => Uint8Array.from(atob(s.replace(/-/g, "+").replace(/_/g, "/")), (c) => c.charCodeAt(0));
const guiLen = (dk, them) => goi("POST", "/day", { dich: dk.endpoint, p256dh: chu64(dk.getKey("p256dh")), auth: chu64(dk.getKey("auth")), ...them });
const dangKy = async () => (await tho.ready).pushManager.getSubscription();
const duoc = () => tho && "PushManager" in window && "Notification" in window;

// Đăng nhập lại thì nối thiết bị này vào phiên mới. Nó đã bị tắt từ máy khác thì ở đây cũng buông luôn.
if (duoc() && Notification.permission === "granted") dangKy().then(async (dk) => {
  if (dk && !(await lay("/day")).ds.some((t) => t.may_nay) && !(await guiLen(dk, { noi_lai: true })).ds.some((t) => t.may_nay)) await dk.unsubscribe();
}).catch((e) => console.warn("Chưa nối lại được thông báo đẩy", e));

async function batDay(khoa) {
  if (await Notification.requestPermission() !== "granted") throw new LoiGoi("Trình duyệt chưa cho Zero gửi thông báo.", "Bấm vào biểu tượng cạnh địa chỉ trang, cho phép Thông báo, rồi bật lại.");
  const cu = await dangKy(), k = may64(khoa);
  if (cu && chu64(cu.options.applicationServerKey) !== khoa) await cu.unsubscribe(); // đăng ký với khoá của một Zero khác
  return guiLen(await (await tho.ready).pushManager.subscribe({ userVisibleOnly: true, applicationServerKey: k }));
}

// Chỗ vừa đặt lời nhắc: thiết bị này chưa nhận thông báo thì đưa ngay nút bật. Trống là đã bật rồi, hay không có gì làm được ở đây
export async function moiBao() {
  const r = await lay("/day").catch(() => null);
  if (!r || r.ds.some((t) => t.may_nay)) return null;
  const o = h("p", { class: "nho moi-bao" }), cach = () => h("a", { class: "nut-chu", href: "#/cai-dat/thong-bao-day" }, "Xem cách bật"), ten = laIPhone || laAndroid ? "điện thoại" : "máy";
  if (!duoc() || Notification.permission === "denied") o.append(`Tới giờ Zero chỉ báo trong trang, ${ten} này chưa kêu. `, cach());
  else o.append(`Tới giờ Zero mới chỉ báo trong trang. `, nut(`Báo ra ${ten} này`, async (e) => {
    const b = e.currentTarget; b.disabled = true;
    try { await batDay(r.khoa); o.replaceChildren(bieu("xong", 15), ` Xong. Tới giờ ${ten} này sẽ báo, kể cả khi không mở Zero.`); } catch (x) { b.disabled = false; baoLoi(x); }
  }, { bt: "chuong", kieu: "nut-xac-nhan" }));
  return o;
}

function khoiDay() {
  const goc = h("div", { class: "khoi day" });
  const lam = (viec) => async (e) => { const n = e?.currentTarget; if (n) n.disabled = true; try { ve(await viec()); } catch (x) { baoLoi(x); if (n) n.disabled = false; } };
  const tat = (t) => lam(async () => { if (t.may_nay) await (await dangKy())?.unsubscribe(); return goi("DELETE", "/day/" + t.ma); });
  const vaoDay = (r) => {
    if (!duoc()) return laIPhone && !daCai() ? h("p", { class: "nho" }, "iPhone chỉ nhận thông báo khi Zero đã được thêm vào màn hình chính (iOS 16.4 trở lên). Làm theo phần Cài như ứng dụng, mở Zero từ biểu tượng rồi quay lại đây.")
      : isSecureContext ? h("p", { class: "nho" }, "Trình duyệt này không nhận được thông báo đẩy. Dùng Chrome, Edge, Firefox hoặc Safari bản mới.") : canHttps("Trang đang mở qua địa chỉ http nên trình duyệt chưa cho nhận thông báo.");
    if (Notification.permission === "denied") return h("p", { class: "con-nghi" }, bieu("canh_bao", 16), h("span", {}, "Trình duyệt đang chặn thông báo của Zero. Bấm vào biểu tượng cạnh địa chỉ trang, cho phép Thông báo rồi mở lại trang này."));
    return h("div", { class: "hang" }, nut("Bật trên thiết bị này", lam(() => batDay(r.khoa)), { bt: "chuong", kieu: "nut-xac-nhan" }));
  };
  const dong = (r) => (t) => h("li", { class: "day-may" }, h("div", { class: "ud-dau" }, h("strong", {}, t.ten, " ", t.may_nay && h("span", { class: "huy" }, "Thiết bị này")),
    h("div", { class: "hang" }, t.may_nay && nut("Gửi thử", async (e) => { const n = e.currentTarget; n.disabled = true; try { await goi("POST", `/day/${t.ma}/thu`); bao("Đã gửi, thông báo sẽ hiện sau vài giây."); } catch (x) { baoLoi(x); } n.disabled = false; }), nut("Tắt", tat(t)))),
    t.loi && h("p", { class: "con-nghi" }, bieu("canh_bao", 16), h("span", {}, "Lần đẩy gần nhất hỏng. " + t.loi)),
    Object.entries(r.loai).map(([ma, ten]) => h("label", { class: "day-loai" }, h("input", { type: "checkbox", checked: t.loai.includes(ma), onchange: async (e) => {
      const o = e.target; t.loai = o.checked ? [...t.loai, ma] : t.loai.filter((x) => x !== ma);
      try { await goi("PATCH", "/day/" + t.ma, { loai: t.loai }); } catch (x) { o.checked = !o.checked; baoLoi(x); }
    } }), h("span", {}, ten))),
    h("div", { class: "ud-dau" }, h("p", { class: "nho" }, "Giấu nội dung: màn khoá chỉ hiện \"Zero đã trả lời\", không hiện tên cuộc hay câu chữ."), congTac(t.kin, "Giấu nội dung trên " + t.ten, (kin) => goi("PATCH", "/day/" + t.ma, { kin }))));
  function ve(r) {
    goc.replaceChildren(h("p", { class: "nho" }, "Báo ra màn hình điện thoại, máy tính cả khi không mở Zero. Mỗi thiết bị bật và chọn riêng."), ...(r.ds.some((t) => t.may_nay) ? [] : [vaoDay(r)]),
      ...(r.ds.length ? [h("ul", { class: "ds-the" }, [...r.ds].sort((a, b) => b.may_nay - a.may_nay).map(dong(r)))] : []));
  }
  const nap = () => lay("/day").then(ve, (e) => goc.replaceChildren(khoiLoi(e, nap)));
  nap();
  return goc;
}
export const caiDat = [{ ten: "Cài như ứng dụng", thu: 30, ve: khoiCai }, { ten: "Thông báo đẩy", thu: 31, ve: khoiDay }];
