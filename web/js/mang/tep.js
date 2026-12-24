// Tệp của bộ não: trang duyệt, thùng rác, ngăn xem cạnh chat, nút hoàn tác dưới câu trả lời. Phần xem và sửa một tệp ở tep/xem.js.
import { h, bieu, nut, nutHinh, NET, khoiLoi, bao, baoLoi, hop, oNhap, bieuMau, lucNao } from "../dom.js";
import { goi, lay, phien, tenTep, LoiGoi } from "../goi.js";
import { nutTep } from "../markdown.js";
import { gop } from "../mang.js";
import { diaTrang, diaTai, co, thucDon, taoXem, boTep, doiTen, chuyenCho, layLai, luuHet } from "../tep/xem.js";

Object.assign(NET, { // nét của Lucide như các hình ở dom.js
  thu_muc: "M4 20a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h3.9a2 2 0 0 1 1.69.9l.81 1.2a2 2 0 0 0 1.67.9H20a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2Z",
  tai_ve: "M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4M7 10l5 5 5-5M12 15V3",
  tai_len: "M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4M17 8l-5-5-5 5M12 3v12",
  ba_cham: "M11 5a1 1 0 1 0 2 0a1 1 0 1 0-2 0M11 12a1 1 0 1 0 2 0a1 1 0 1 0-2 0M11 19a1 1 0 1 0 2 0a1 1 0 1 0-2 0",
  anh: "M5 3h14a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2ZM11 9a2 2 0 1 1-4 0 2 2 0 0 1 4 0ZM21 15l-3.1-3.1a2 2 0 0 0-2.8 0L6 21",
  bang: "M5 3h14a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2ZM3 9h18M3 15h18M12 3v18",
  phim: "M4 4h16a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2ZM10 9l5 3-5 3Z",
  tieu_de: "M6 4v16M18 4v16M6 12h12", dam: "M6 4h7a4 4 0 0 1 0 8H6ZM6 12h8a4 4 0 0 1 0 8H6Z", nghieng: "M19 4h-9M14 20H5M15 4 9 20",
  ds: "M8 6h13M8 12h13M8 18h13M3 6h.01M3 12h.01M3 18h.01", ds_so: "M10 6h11M10 12h11M10 18h11M4 6h1v4M4 10h2M6 18H4c0-1 2-2 2-3s-1-1.5-2-1",
  tick: "m9 11 3 3L22 4M21 12v7a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11", trich: "M17 6H3M21 12H8M21 18H8M3 12v6",
  lien_ket: "M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71",
});
const HINH = [[/\.(png|jpe?g|gif|webp|bmp|svg|avif|ico)$/i, "anh"], [/\.(xlsx|xlsm|csv|tsv)$/i, "bang"], [/\.(mp4|webm|mov|m4v|mp3|wav|m4a|ogg)$/i, "phim"]];
const hinhCua = (ten, thuMuc) => (thuMuc ? "thu_muc" : HINH.find(([m]) => m.test(ten))?.[1] || "tep");
const layTep = (duong) => lay("/tep/mo?duong=" + encodeURIComponent(duong));
const ghep = (cha, ten) => (cha ? cha + "/" : "") + ten;
const sapTen = new Intl.Collator("vi", { numeric: true }).compare;

// ---------- trang Tệp ----------
const RAC = ":rac"; // tên tệp thật không bao giờ có dấu hai chấm
const choCuon = new Map(); // thư mục → chỗ đang cuộn, để bấm quay lại vẫn đứng đúng dòng cũ
let sap = ["ten", 1];

function duongDi(duong) {
  const phan = duong.split("/").filter(Boolean);
  return h("nav", { class: "tep-duong", "aria-label": "Đang ở" }, h("a", { href: diaTrang("") }, "Tệp"),
    phan.map((p, i) => [h("span", { "aria-hidden": "true" }, "/"), i < phan.length - 1 ? h("a", { href: diaTrang(phan.slice(0, i + 1).join("/")) }, p) : h("span", { "aria-current": "page" }, p)]));
}

async function trangTep(goc) {
  let [duong, kem] = location.hash.slice("#/tep/".length).split("?"); // `?sua`: mở ra là gõ luôn. Dấu ? trong tên tệp thì đã mã hoá
  try { duong = decodeURIComponent(duong); } catch { /* người gõ tay một dấu % */ }
  if (duong === RAC) return veRac(goc);
  let t;
  try { t = await layTep(duong); } catch (e) {
    return goc.append(duongDi(duong), khoiLoi(e, () => { goc.replaceChildren(); trangTep(goc); }));
  }
  if (!goc.isConnected) return;
  if (t.kieu !== "thu_muc") return goc.append(duongDi(t.duong.slice(0, Math.max(0, t.duong.lastIndexOf("/")))), taoXem(t, { hoiZero: () => { location.hash = "#/tro-chuyen"; moCanhChat(t, true); }, sua: kem === "sua" }).el);
  veThuMuc(goc, t);
}

function veThuMuc(goc, t) {
  const napLai = async () => { try { const moi = await layTep(t.duong); if (!goc.isConnected) return; choCuon.set(t.duong, goc.parentNode.scrollTop); goc.replaceChildren(); veThuMuc(goc, moi); } catch (e) { baoLoi(e); } };
  const chon = new Set(), oDs = h("div", { class: "tep-ds" }), oThanh = h("div", { class: "hang tep-thanh" });
  const oTim = h("input", { type: "search", placeholder: "Tìm trong mọi tệp", "aria-label": "Tìm trong mọi tệp, theo tên và nội dung" });
  const cTep = h("input", { type: "file", multiple: true, class: "an-mat", tabindex: "-1", "aria-hidden": "true", onchange: () => { nhan([...cTep.files].map((f) => ({ f, ten: f.name }))); cTep.value = ""; } });
  const cThuMuc = h("input", { type: "file", webkitdirectory: "", class: "an-mat", tabindex: "-1", "aria-hidden": "true", onchange: () => { nhan([...cThuMuc.files].map((f) => ({ f, ten: f.webkitRelativePath || f.name }))); cThuMuc.value = ""; } });
  const nhan = (ds) => taiLen(ds.map(({ f, ten }) => ({ f, duong: ghep(t.duong, ten) })), () => goc.isConnected && napLai());

  const veThanh = () => {
    const ds = [...chon];
    oThanh.replaceChildren(...(ds.length ? [h("strong", { role: "status" }, `Đã chọn ${ds.length}`),
      nut("Chuyển", () => chuyenCho(ds, napLai), { bt: "thu_muc" }), h("a", { class: "nut", href: diaTai(ds), download: "" }, bieu("tai_ve"), "Tải về"),
      nut("Xoá", () => boTep(ds, napLai), { bt: "xoa", kieu: "nut-nguy" }), nut("Bỏ chọn", () => { chon.clear(); ve(); }, { kieu: "nut-chu day" })]
      : [thucDon("Mới", "them", () => [["sua", "Ghi chú", () => tao(t.duong, "ghi chú", ".md")], ["tep", "Tệp chữ khác", () => tao(t.duong, "tệp", ".txt")], ["thu_muc", "Thư mục", () => tao(t.duong, "thư mục", "", napLai)]], { chu: true }),
        thucDon("Tải lên", "tai_len", () => [["tep", "Chọn tệp", () => cTep.click()], ["thu_muc", "Chọn cả thư mục", () => cThuMuc.click()]], { chu: true }),
        h("a", { class: "nut-chu day", href: diaTrang(RAC) }, bieu("xoa", 15), `Thùng rác${t.rac ? ` (${t.rac})` : ""}`)]));
  };

  const dong = ([ten, thuMuc, kb, luc], { duong = ghep(t.duong, ten), doan, kemCha } = {}) => {
    const o = !doan && !kemCha && h("input", { type: "checkbox", "aria-label": "Chọn " + ten, checked: chon.has(duong), onchange: () => { chon[o.checked ? "add" : "delete"](duong); li.classList.toggle("dang-chon", o.checked); veThanh(); } });
    const li = h("li", { class: chon.has(duong) && "dang-chon" }, o && h("label", { class: "tep-o" }, o),
      h("a", { href: diaTrang(duong) }, bieu(hinhCua(ten, thuMuc), 20), h("span", { class: "tep-chinh" }, h("span", { class: "tep-ten-dong" }, ten), kemCha && h("small", {}, duong.includes("/") ? duong.slice(0, duong.lastIndexOf("/")) : "Tệp"), doan && h("small", { class: "tep-doan" }, doan)),
        !doan && h("span", { class: "tep-co" }, thuMuc ? "" : co(kb)), h("time", {}, lucNao(luc))),
      thucDon("Việc với " + ten, "ba_cham", () => [["sua", "Đổi tên", () => doiTen(duong, napLai)], ["thu_muc", "Chuyển chỗ", () => chuyenCho([duong], napLai)], ["tai_ve", thuMuc ? "Tải về dạng zip" : "Tải về", diaTai([duong])], ...(thuMuc ? [] : gop.viecTep.map((f) => f({ duong, ten }))), ["xoa", "Xoá", () => boTep([duong], napLai)]]));
    return li;
  };

  // Thư mục hàng nghìn tệp: vẽ dần từng khúc khi cuộn tới
  let canh;
  function ve() {
    canh?.disconnect(); veThanh();
    if (!t.muc.length) return oDs.replaceChildren(h("div", { class: "trong" }, h("h2", {}, t.duong ? "Thư mục trống" : "Chưa có tệp nào"), h("p", {}, "Kéo tệp thả vào đây, hoặc bấm Tải lên. Nhờ Zero làm tệp trong khung chat thì tệp cũng nằm ở đây.")));
    const [cot, chieu] = sap, so = { ten: (a, b) => sapTen(a[0], b[0]), co: (a, b) => a[2] - b[2], luc: (a, b) => a[3] - b[3] }[cot];
    const ds = [...t.muc].sort((a, b) => b[1] - a[1] || so(a, b) * chieu || sapTen(a[0], b[0])), ul = h("ul", { class: "tep-dong" }), moc = h("div", { class: "tep-moc" });
    const dau = [["ten", "Tên"], ["co", "Cỡ"], ["luc", "Sửa lúc"]].map(([k, chu]) => h("button", { type: "button", class: "nut-chu", "aria-pressed": String(k === cot), title: "Xếp theo " + chu.toLowerCase(), onclick: () => { sap = [k, k === cot ? -chieu : k === "ten" ? 1 : -1]; ve(); } }, chu, k === cot && bieu(chieu > 0 ? "len" : "xuong", 14)));
    let n = 0;
    const them = (toi = n + 200) => { ul.append(...ds.slice(n, toi).map((m) => dong(m))); n = Math.max(n, toi); if (n >= ds.length) { canh.disconnect(); moc.remove(); } };
    canh = new IntersectionObserver((v) => v.some((x) => x.isIntersecting) && them(), { root: goc.parentNode, rootMargin: "800px" });
    oDs.replaceChildren(h("div", { class: "tep-dau" }, dau), ul, moc);
    const cho = choCuon.get(t.duong) || 0;
    them(Math.max(200, Math.ceil(cho / 44) + 40)); canh.observe(moc);
    if (cho) goc.parentNode.scrollTop = cho;
  }

  let hen, lan = 0;
  oTim.addEventListener("input", () => { clearTimeout(hen); hen = setTimeout(timNgay, 200); });
  async function timNgay() {
    const q = oTim.value.trim(), luot = ++lan;
    if (!q) return ve();
    const hoi = (trong) => lay(`/tep/tim?trong=${trong}&q=${encodeURIComponent(q)}`);
    const khoi = (tieu, r, kem) => [h("h2", { class: "tep-muc" }, tieu), r.thay.length ? h("ul", { class: "tep-dong" }, r.thay.map((x) => dong([tenTep(x.duong), x.thu_muc, x.co, x.luc], { duong: x.duong, kemCha: true, doan: kem && (x.doan || " ") }))) : h("p", { class: "nho" }, "Không thấy."), r.con > 0 && h("p", { class: "nho" }, `Còn ${r.con} tệp nữa. Gõ thêm chữ để thu hẹp.`)];
    try {
      const ten = await hoi("ten");
      if (luot !== lan) return;
      const oChu = h("div", { class: "khoi" }, h("p", { class: "nho", role: "status" }, h("span", { class: "xoay" }), "Đang tìm trong nội dung"));
      canh?.disconnect(); chon.clear(); veThanh();
      oDs.replaceChildren(h("div", { class: "khoi" }, khoi("Theo tên", ten)), oChu);
      const chu = await hoi("chu");
      if (luot === lan) oChu.replaceChildren(...khoi("Trong nội dung", chu, true).filter(Boolean));
    } catch (e) { if (luot === lan) oDs.replaceChildren(khoiLoi(e, timNgay)); }
  }

  const khung = h("section", { class: "tep-trang", "aria-label": "Tệp" }, h("div", { class: "tep-tren" }, duongDi(t.duong), oTim), oThanh, oDs, cTep, cThuMuc);
  let sau = 0;
  const coTep = (e) => e.dataTransfer?.types.includes("Files");
  khung.addEventListener("dragenter", (e) => { if (coTep(e)) { e.preventDefault(); sau++; khung.classList.add("tha"); } });
  khung.addEventListener("dragover", (e) => { if (coTep(e)) e.preventDefault(); });
  khung.addEventListener("dragleave", (e) => { if (coTep(e) && --sau <= 0) { sau = 0; khung.classList.remove("tha"); } });
  khung.addEventListener("drop", async (e) => { if (coTep(e)) { e.preventDefault(); sau = 0; khung.classList.remove("tha"); nhan(await gomTha(e.dataTransfer)); } });
  goc.append(khung);
  ve();
  goc.parentNode.addEventListener("scroll", () => { if (goc.contains(khung) && !oTim.value) choCuon.set(t.duong, goc.parentNode.scrollTop); }, { passive: true });
}

function tao(cha, loai, duoi, xong) {
  const o = h("input", { type: "text", required: true, maxlength: 180, autocomplete: "off", value: "" });
  const d = hop("Tạo " + loai, bieuMau([oNhap("Tên", o, duoi && `Không gõ đuôi thì Zero thêm ${duoi}.`)], "Tạo", async () => {
    const ten = o.value.trim() + (duoi && !/\.\w{1,8}$/.test(o.value.trim()) ? duoi : "");
    const r = await goi("POST", "/tep/tao", { duong: ghep(cha, ten), thu_muc: !duoi });
    d.close();
    if (duoi) location.hash = diaTrang(r.duong); else xong();
  }));
  o.focus();
}

async function veRac(goc) {
  goc.append(duongDi("Thùng rác"), h("p", { class: "dan" }, "Mỗi món nằm đây 30 ngày kể từ lúc xoá, sau đó máy bỏ hẳn."));
  const than = h("div"); goc.append(than);
  try {
    const ds = await lay("/tep/rac");
    than.append(ds.length ? h("ul", { class: "tep-dong" }, ds.map((r) => {
      const con = Math.max(0, Math.ceil(30 - (Date.now() - new Date(r.luc)) / 864e5));
      const li = h("li", {}, h("div", { class: "tep-rac" }, bieu(hinhCua(r.duong, r.thu_muc), 20), h("span", { class: "tep-chinh" }, h("span", { class: "tep-ten-dong" }, tenTep(r.duong)), h("small", {}, `${r.duong.includes("/") ? r.duong.slice(0, r.duong.lastIndexOf("/")) + " · " : ""}${co(r.co)} · còn ${con} ngày`))),
        nut("Lấy lại", async (e) => { e.currentTarget.disabled = true; try { const [d] = await layLai([r.ma]); li.remove(); bao(`Đã lấy lại ${tenTep(d)}.`, { nutThem: ["Mở", () => { location.hash = diaTrang(d); }] }); } catch (x) { e.target.disabled = false; baoLoi(x); } }, { bt: "thu_lai" }));
      return li;
    })) : h("div", { class: "trong" }, h("h2", {}, "Thùng rác trống")));
  } catch (e) { than.append(khoiLoi(e)); }
}

export const trang = [{ ma: "tep", ten: "Tệp", bt: "tep", nhom: "nao", thu: 5, rong: true, ve: trangTep }];

// ---------- tải lên: một ngăn nhỏ ở góc, đổi trang vẫn chạy tiếp ----------
async function gomTha(dt) { // phải đọc hết các mục trước khi chờ gì, sau đó trình duyệt dọn chúng
  const goc = [...dt.items].map((i) => i.webkitGetAsEntry?.()).filter(Boolean), ra = [];
  if (!goc.length) return [...dt.files].map((f) => ({ f, ten: f.name }));
  const di = async (e, cha) => {
    if (e.isFile) return ra.push({ f: await new Promise((r, x) => e.file(r, x)), ten: cha + e.name });
    const doc = e.createReader();
    for (;;) {
      const ds = await new Promise((r, x) => doc.readEntries(r, x));
      if (!ds.length) return;
      for (const c of ds) await di(c, cha + e.name + "/");
    }
  };
  for (const e of goc) await di(e, "");
  return ra;
}

const guiTep = (v, bo, thay, tien) => new Promise((duoc, hong) => {
  const x = v.x = new XMLHttpRequest();
  x.open("PUT", `/api/tep/len?duong=${encodeURIComponent(v.duong)}&thay=${thay}&luc=${v.f.lastModified / 1000}`);
  x.setRequestHeader("X-Bo-Nao", bo);
  x.upload.onprogress = (e) => tien(e.loaded);
  x.onload = () => { let d = {}; try { d = JSON.parse(x.response); } catch { /* máy chủ tắt giữa chừng */ } x.status === 200 ? duoc(d) : hong(new LoiGoi(d.loi || "Không tải lên được.", d.cach_sua, x.status)); };
  x.onerror = () => hong(new LoiGoi("Đứt kết nối khi đang tải lên.", "Thử lại."));
  x.onabort = () => hong(null);
  x.send(v.f);
});

const hoiTrung = (trung) => new Promise((tra) => {
  let y = null;
  const chon = (v) => () => { y = v; d.close(); };
  const d = hop(trung.length === 1 ? `Đã có ${tenTep(trung[0])}` : `${trung.length} tệp đã có ở đây`, h("p", {}, "Thay thì bản cũ vẫn được giữ, mở tệp rồi vào Các bản trước để lấy lại."),
    h("div", { class: "hang cuoi" }, nut("Thôi", chon(null)), nut("Giữ cả hai", chon(false)), nut("Thay", chon(true), { kieu: "nut-xac-nhan" })));
  d.addEventListener("close", () => tra(y));
});

const rac = /(^|\/)(\.git|node_modules|__pycache__|\.venv)\/|(^|\/)(~\$[^/]*|desktop\.ini|thumbs\.db|\.DS_Store)$/i; // máy tự sinh, không phải của người dùng
export const tepThat = (duong) => !rac.test(duong);

// `xong(số tệp)` trả về đúng khi đã tự báo cho người dùng. `boMoi`: mã một bộ não còn trống để nhận, bỏ trống là bộ não đang mở. Đổi bộ não giữa chừng thì tệp vẫn vào đúng chỗ ban đầu.
export async function taiLen(ds, xong, boMoi = "") {
  const bo = boMoi || phien.boNao;
  ds = ds.filter((v) => tepThat(v.duong));
  if (!ds.length) return bao("Không có tệp nào để tải lên.");
  let trung = [], thay = false;
  if (!boMoi) try { trung = await goi("POST", "/tep/co-chua", { duong: ds.map((v) => v.duong) }); } catch (e) { return baoLoi(e); }
  if (trung.length && (thay = await hoiTrung(trung)) === null) return;
  const tong = ds.reduce((s, v) => s + v.f.size, 0) || 1, hang = [...ds], hong = [];
  let xongRoi = 0, dung = false;
  const dem = h("strong"), thanh = h("progress", { max: tong, value: 0, "aria-label": "Tiến độ tải lên" }), nho = h("p", { class: "nho mot-dong", role: "status" });
  const huy = nut("Dừng", () => { dung = true; ds.forEach((v) => v.x?.abort()); }, { kieu: "nut-chu" });
  const the = h("div", { class: "tep-tai", role: "group", "aria-label": "Đang tải lên" }, h("div", { class: "hang" }, dem, huy), thanh, nho);
  document.body.append(the);
  const ve = () => { const da = ds.reduce((s, v) => s + (v.da || 0), 0); thanh.value = da; dem.textContent = `${Math.min(100, Math.floor(da / tong * 100))}%`; nho.textContent = `${xongRoi} trong ${ds.length} tệp, ${co(da)} trên ${co(tong)}`; };
  const giuTrang = (e) => e.preventDefault();
  addEventListener("beforeunload", giuTrang); ve();
  await Promise.all([1, 2, 3].map(async () => {
    for (let v; !dung && (v = hang.shift());) {
      try { await guiTep(v, bo, thay, (n) => { v.da = n; ve(); }); v.da = v.f.size; xongRoi++; } catch (e) { v.da = 0; if (e) hong.push([v, e]); }
      ve();
    }
  }));
  removeEventListener("beforeunload", giuTrang);
  the.remove(); dispatchEvent(new Event("tep-len"));
  const daBao = xong(xongRoi);
  if (hong.length) hop(`${hong.length} tệp chưa tải lên được`, h("ul", { class: "khoi" }, hong.slice(0, 20).map(([v, e]) => h("li", {}, h("strong", {}, tenTep(v.duong)), h("p", { class: "nho" }, e.loi, " ", e.cach_sua)))),
    h("div", { class: "hang cuoi" }, nut("Thử lại các tệp này", (e) => { e.target.closest("dialog").close(); taiLen(hong.map(([v]) => ({ f: v.f, duong: v.duong })), xong, boMoi); }, { kieu: "nut-xac-nhan" })));
  else if (!daBao) bao(dung ? `Đã dừng. ${xongRoi} tệp đã lên.` : ds.length === 1 ? `Đã tải lên ${tenTep(ds[0].duong)}.` : `Đã tải lên ${xongRoi.toLocaleString("vi-VN")} tệp.`);
}

// ---------- ngăn xem cạnh khung chat ----------
let canhChat = null, veChip = () => {}; // { xem, doan }: tệp đang gắn với khung chat, đi kèm mỗi câu hỏi
const hep = matchMedia("(max-width: 860px)");
const ngan = () => document.querySelector(".chat-vo > .ngan-xem");

// Mở một tệp: đang ở khung chat thì mở ngay bên cạnh, còn lại thì sang trang Tệp. `thay` là chỗ thử tiếp khi `duong` không có.
export async function moTep(duong, thay = "") {
  let t;
  try { t = await layTep(duong); } catch (e) { if (!thay || e.ma !== 404) throw e; t = await layTep(thay); }
  if (t.kieu !== "thu_muc" && document.body.classList.contains("o-chat")) moCanhChat(t); else location.hash = diaTrang(t.duong);
}

function moCanhChat(t, chiGan = false) {
  const o = ngan();
  if (!o) return setTimeout(() => moCanhChat(t, chiGan)); // trang chat còn đang dựng
  canhChat?.xem.roi();
  const xem = taoXem(t, { dong, trongNgan: true, hoiZero: () => { an(); document.querySelector(".soan textarea")?.focus(); } });
  canhChat = { xem, doan: "" };
  o.replaceChildren(xem.el);
  if (!(chiGan && hep.matches)) {
    if (o.hidden && hep.matches) history.pushState({ xem: 1 }, ""); // nút Quay lại của điện thoại đóng ngăn này trước
    o.hidden = false;
  }
  veChip();
}
// Mở một thứ không phải tệp vào ngăn cạnh khung chat, như trang HTML nằm trong câu trả lời
export function moCanh(ten, than, them) {
  if (canhChat) dong();
  const o = ngan();
  o.replaceChildren(h("div", { class: "tep-xem canh-tam" }, h("div", { class: "hang canh-dau" }, h("strong", {}, ten), h("span", { class: "day" }), them, nutHinh("dong", "Đóng", dong)), than));
  if (o.hidden && hep.matches) history.pushState({ xem: 1 }, "");
  o.hidden = false;
}
function an() { const o = ngan(); if (o && !o.hidden && hep.matches) { o.hidden = true; if (history.state?.xem) history.back(); } }
function dong() { an(); const o = ngan(); canhChat?.xem.roi(); canhChat = null; if (o) { o.hidden = true; o.replaceChildren(); } veChip(); }
export const roiNao = async () => { await luuHet(); if (canhChat) dong(); };
addEventListener("popstate", () => { const o = ngan(); if (o && !o.hidden && hep.matches && !history.state?.xem) dong(); });

// Chữ đang bôi trong ngăn xem được nhớ lại, vì bấm sang ô soạn là trình duyệt bỏ bôi.
document.addEventListener("selectionchange", () => {
  const c = getSelection(), o = ngan();
  if (!canhChat || !o || !c.rangeCount || !o.contains(c.anchorNode) || c.anchorNode === o || !c.anchorNode.parentElement?.closest(".tep-than")) return;
  canhChat.doan = c.toString().trim(); veChip();
});

const doanBoi = () => canhChat && (canhChat.xem.doanSua() ?? canhChat.doan);
export const kemGui = async () => {
  if (!canhChat) return {};
  await canhChat.xem.luuNgay(); // Zero phải đọc được chữ vừa gõ
  const tep_mo = { duong: canhChat.xem.duong, doan: doanBoi() || "", trang: canhChat.xem.trangTinh || "" };
  canhChat.doan = ""; canhChat.xem.thoiBoi(); veChip(); // đoạn bôi chỉ đi với một câu, tệp thì đi tiếp
  return { tep_mo };
};

export function oSoan() {
  const o = h("span", { class: "tep-dang-mo" });
  veChip = () => {
    if (!canhChat) return o.replaceChildren();
    const ten = tenTep(canhChat.xem.duong), n = (doanBoi() || "").length;
    o.replaceChildren(h("button", { type: "button", class: "nut-chu", title: `Câu hỏi sẽ kèm ${ten}` + (n ? ` và đoạn đang bôi, ${n} ký tự` : ""), onclick: () => { const g = ngan(); if (g?.hidden) { if (hep.matches) history.pushState({ xem: 1 }, ""); g.hidden = false; } } }, bieu("tep", 15), h("span", {}, ten), n > 0 && h("small", {}, "+ đoạn chọn")), nutHinh("dong", "Không hỏi về tệp này nữa", dong));
  };
  document.addEventListener("tep-boi", () => veChip());
  veChip();
  return o;
}

// ---------- dưới câu trả lời: Zero đã đổi tệp nào ----------
export function duoiTin(tin) {
  const ds = tin.trang_thai !== "dang" && tin.mang?.tep;
  if (!ds?.length) return null;
  const mot = ({ duong, ban, rac }) => {
    const li = h("li", {}, h("span", { class: "nho" }, rac ? "Zero đã xoá" : "Zero đã sửa"), rac ? h("strong", {}, tenTep(duong)) : nutTep(duong));
    const n = nut(rac ? "Lấy lại" : "Hoàn tác", async () => {
      n.disabled = true;
      try {
        if (rac) { const [d] = await layLai([rac]); n.replaceChildren(bieu("xong", 15), "Đã lấy lại"); return bao(`Đã lấy lại ${tenTep(d)}.`); }
        const r = await goi("POST", `/tep/ban/${ban}/lay-lai`);
        n.replaceChildren(bieu("xong", 15), "Đã về bản trước");
        bao(`${tenTep(duong)} đã về như trước câu này.`, r.truoc ? { nutThem: ["Làm lại", async () => { await goi("POST", `/tep/ban/${r.truoc}/lay-lai`); n.disabled = false; n.replaceChildren(bieu("thu_lai", 15), "Hoàn tác"); }], lau: 9000 } : {});
      } catch (e) { n.disabled = false; baoLoi(e); }
    }, { kieu: "nut-chu" });
    n.prepend(bieu("thu_lai", 15)); li.append(n);
    return li;
  };
  return h("ul", { class: "tep-da-sua" }, ds.slice(0, 5).map(mot), ds.length > 5 && h("li", {}, h("details", {}, h("summary", { class: "nho" }, `Và ${ds.length - 5} tệp nữa`), h("ul", {}, ds.slice(5).map(mot)))));
}
