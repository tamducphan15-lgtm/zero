// Khung chat của khách trên website: gửi chữ, hỏi tin mới vài giây một lần. Mã phiên nằm trong kho riêng của khung này, website không đọc được.
import { h, nutHinh } from "./dom.js";
import { trungPhang } from "./linh-vat/phang.js";

const T = JSON.parse(document.getElementById("tin").textContent), CHO = "zero.khach." + T.ma, goc = document.getElementById("goc");
const GOC = "/s/khung/" + T.ma;
let ma, tu = 0, hen;
const ghiMa = (m) => { ma = m; try { localStorage.setItem(CHO, m); } catch { /* trình duyệt chặn kho: mở lại trang thì là cuộc mới */ } };
try { ma = localStorage.getItem(CHO); } catch { ma = null; }
const lay = async (cach, duong, than) => {
  let tra;
  try { tra = await fetch(GOC + duong, { method: cach, headers: { "X-Phien": ma || "", ...(than ? { "Content-Type": "application/json" } : {}) }, body: than && JSON.stringify(than) }); } catch { throw { loi: "Mất kết nối, thử lại sau một chút." }; }
  const d = await tra.json().catch(() => ({}));
  if (!tra.ok) throw { loi: d.loi || "Chưa gửi được.", ma: tra.status };
  return d;
};

const ds = h("ol", { class: "kh-tin", "aria-live": "polite" }), dangSoan = h("li", { class: "nho kh-dang", hidden: true }, h("span", { class: "xoay" }), h("span", {})), daGui = h("li", { class: "nho kh-dang", hidden: true }, "Đã gửi. Tiệm sẽ trả lời ở đây."), loi = h("p", { class: "kk-loi", role: "alert" });
const o = h("textarea", { rows: "1", maxlength: "2000", placeholder: "Nhắn cho " + T.ten, "aria-label": "Tin nhắn", onkeydown: (e) => { if (e.key === "Enter" && !e.shiftKey && !e.isComposing) { e.preventDefault(); gui(); } } });
const bong = (vai, chu, anh, dau) => h("li", { class: "kh-bong " + (vai === "khach" ? "ra" : "vao"), "data-ma": dau }, h("div", { class: "kh-than-bong" }, chu && h("p", { class: "kh-chu" }, chu), anh));
goc.replaceChildren(h("header", { class: "kk-dau" }, trungPhang({ co: 28 }), h("div", {}, h("h1", {}, T.ten), h("p", {}, T.bot ? "Trợ lý AI trả lời, có nhân viên khi cần" : "Nhắn ở đây, tiệm trả lời trong khung này")), window.parent !== window && nutHinh("dong", "Đóng khung chat", () => parent.postMessage("zero-dong", "*"))), ds, loi, h("div", { class: "kk-go" }, o, nutHinh("mui_ten", "Gửi", () => gui(), { class: "kk-gui" })));
ds.append(...[T.chao && h("li", { class: "kk-chao" }, T.chao), dangSoan, daGui].filter(Boolean));
const cuoi = () => { ds.append(dangSoan, daGui); ds.scrollTop = ds.scrollHeight; };

// Bot đang trực thì gửi xong thấy ngay là có người soạn, không đợi máy chủ. Không có bot thì nói là tin đã tới tiệm.
let henLau;
function soan(co) {
  if (co === !dangSoan.hidden) return;
  dangSoan.hidden = !co; clearTimeout(henLau);
  if (co) { dangSoan.lastChild.textContent = "Đang soạn tin"; henLau = setTimeout(() => { dangSoan.lastChild.textContent = "Tiệm đang xem, anh chị đợi chút ạ."; }, 8000); }
  cuoi();
}

async function nap() {
  clearTimeout(hen);
  if (ma && !document.hidden) try {
    const r = await lay("GET", "/tin?tu=" + tu);
    for (const t of r.tin) {
      tu = t.so; ds.querySelector(`[data-ma="${CSS.escape(t.ma_tin || "-")}"]`)?.remove();
      ds.append(bong(t.vai, t.chu, Array.from({ length: t.anh }, (_, i) => h("a", { class: "kh-anh", href: `${GOC}/anh/${t.ma}/${i}`, target: "_blank", rel: "noopener" }, h("img", { src: `${GOC}/anh/${t.ma}/${i}`, alt: "Ảnh tiệm gửi" }))), t.ma));
    }
    soan(r.soan); if (r.tin.length) cuoi();
    if (r.tin.length) daGui.hidden = r.soan || r.tin.at(-1).vai !== "khach";
    if (r.soan) daGui.hidden = true;
    loi.textContent = "";
  } catch (e) { if (e.ma === 401) ghiMa(""); else loi.textContent = e.loi; }
  hen = setTimeout(nap, dangSoan.hidden ? 2500 : 1000);
}

let dangGui = false;
async function gui() {
  const chu = o.value.trim(); if (!chu || dangGui) return;
  dangGui = true; loi.textContent = "";
  const maTin = crypto.randomUUID?.() || String(Math.random()).slice(2) + Date.now(), b = bong("khach", chu, null, maTin);
  b.classList.add("cho"); o.value = ""; ds.append(b); daGui.hidden = true; cuoi(); soan(T.bot);
  try {
    if (!ma) ghiMa((await lay("POST", "/vao")).phien);
    await lay("POST", "/tin", { chu, ma_tin: maTin });
    await nap();
  } catch (e) { soan(false); b.remove(); o.value = chu; loi.textContent = e.loi; }
  dangGui = false; o.focus();
}
document.addEventListener("visibilitychange", () => { if (!document.hidden) nap(); });
nap();
