// Trang người ngoài thấy khi mở một liên kết chia sẻ. Phần vẽ tệp và chữ là của Zero, chỉ đổi nơi lấy dữ liệu.
import { h, bieu, nut, nutHinh, NET, khoiLoi, bao, bieuMau, oNhap, oMatKhau } from "./dom.js";
import { phien, goi, lay, tenTep, LoiGoi } from "./goi.js";
import { gop } from "./mang.js";
import { veVao } from "./markdown.js";
import { veTinNguoi } from "./tin.js";
import { veTep, diaTai } from "./tep/xem.js";

NET.tai_ve = "M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4M7 10l5 5 5-5M12 15V3";
NET.quay_lai = "m15 18-6-6 6-6";
const goc = document.getElementById("goc"), tin = JSON.parse(document.getElementById("tin").textContent);
const cat = "zero.chia-se." + tin.dia_chi, chuan = (d) => d.normalize("NFC").toLowerCase();
let nd, dauCu = "";

const khung = (...than) => goc.replaceChildren(h("main", { class: "cua" }, h("div", { class: "hop-cua" }, h("div", { class: "hieu" }, "ZERO"), than)));
const hong = (e) => { nd = null; khung(h("h1", {}, e.loi || "Không mở được trang này"), h("p", { class: "nho giua" }, e.cach_sua || "Thử tải lại trang.")); };

function hoiKhoa() {
  const o = oMatKhau({ autocomplete: "off" });
  khung(h("h1", {}, "Trang này có mật khẩu"), bieuMau([oNhap("Mật khẩu người gửi đã đưa", o)], "Mở", async () => {
    phien.goc = "/s/" + tin.dia_chi;
    const { khoa } = await goi("POST", "/mo", { mat_khau: o.querySelector("input").value });
    try { sessionStorage.setItem(cat, khoa); } catch { /* trình duyệt chặn lưu thì tải lại phải gõ lại */ }
    await vao(khoa);
  }));
  o.querySelector("input").focus();
}

async function vao(khoa) {
  phien.chung = `/s/${tin.dia_chi}/${khoa}`;
  phien.goc = phien.chung + "/api";
  try { nd = await layNoiDung(); } catch (e) {
    if (e.ma !== 403) return hong(e);
    try { sessionStorage.removeItem(cat); } catch { /* như trên */ }
    return hoiKhoa();
  }
  dauCu = dauCua(nd);
  ve();
}

const dauCua = (x) => x.ten + (x.tep?.moc || "") + x.kem.join();
async function layNoiDung(lai) {
  const r = await fetch(phien.chung + "/noi-dung" + (lai ? "?lai=1" : "")).catch(() => { throw new LoiGoi("Không nối được tới Zero của người gửi.", "Máy đó có thể đang tắt. Thử lại sau."); }), d = await r.json().catch(() => ({}));
  if (!r.ok) throw new LoiGoi(d.loi || "Không mở được trang này", d.cach_sua, r.status);
  return d;
}

async function ve() {
  const con = nd.loai === "chat" && location.hash.startsWith("#tep=") ? decodeURIComponent(location.hash.slice(5)) : "", than = h("div", { class: "tep-than" });
  let t = nd.tep;
  const kem = new Set(nd.kem.map(chuan));
  phien.coTep = (d) => !!d && kem.has(chuan(d));
  document.title = nd.ten;
  const tong = nutHinh(document.documentElement.dataset.theme === "light" ? "toi" : "sang", "Đổi tông sáng, tối", () => { window.datTong(document.documentElement.dataset.theme === "light" ? "toi" : "sang"); ve(); });
  try {
    if (con) t = await lay("/tep/mo?duong=" + encodeURIComponent(con));
    goc.replaceChildren(h("main", { class: "chung" }, h("header", { class: "chung-dau" }, con ? h("a", { class: "nut-hinh", href: "#", "aria-label": "Về cuộc chat", title: "Về cuộc chat" }, bieu("quay_lai")) : h("span", { class: "chung-hieu", "aria-hidden": "true" }), h("h1", {}, con ? t.ten : nd.ten),
      t && h("a", { class: "nut", href: diaTai([t.duong]), download: "", title: "Tải về" }, bieu("tai_ve"), h("span", {}, "Tải về")), tong), than,
    h("footer", { class: "nho" }, `Gửi từ Zero, xem được tới ${new Date(nd.het_han * 1000).toLocaleDateString("vi-VN")}`)));
    if (t) await veTep(t, than);
    else { than.classList.add("chung-chat"); than.append(...nd.tin.map(veTin)); }
  } catch (e) { than.replaceChildren(khoiLoi(e, ve)); }
}

function veTin(x) {
  if (x.vai === "nguoi") return veTinNguoi(x);
  const o = h("div", { class: "van-ban" });
  veVao(o, x.chu);
  return h("article", { class: "tin zero", "aria-label": "Zero trả lời" }, o);
}

gop.moTep.push(async (duong, thay) => { // liên kết trong ghi chú, trong chat
  const d = [duong, thay].find(phien.coTep);
  if (!d) return bao(`${tenTep(duong)} không nằm trong phần được chia sẻ.`);
  if (nd.loai === "chat") location.hash = "tep=" + encodeURIComponent(d); else open(diaTai([d]).replace(/tai=1$/, ""), "_blank", "noopener");
});
addEventListener("hashchange", () => nd && ve());

// Trang để mở lâu: tệp có bản mới thì vẽ lại, liên kết bị thu hồi thì đóng luôn
async function ngo() {
  if (!nd || document.hidden) return;
  try {
    const moi = await layNoiDung(true);
    if (dauCua(moi) !== dauCu) { nd = moi; dauCu = dauCua(moi); ve(); }
  } catch (e) { if (e.ma) hong(e); }
}
document.addEventListener("visibilitychange", ngo);
setInterval(ngo, 20000);

let cu = null;
try { cu = sessionStorage.getItem(cat); } catch { /* như trên */ }
if (tin.loi) hong(tin); else if (tin.khoa || cu) vao(tin.khoa || cu); else hoiKhoa();
