// Tệp của bộ não: trang duyệt, thùng rác, ngăn xem cạnh chat, nút hoàn tác dưới câu trả lời. Phần xem và sửa một tệp ở tep/xem.js.
import { h, bieu, nut, nutHinh, NET, khoiLoi, bao, baoLoi, hop, oNhap, bieuMau, thuong, toChu, khungDs, conTrong, CHUA_BIET } from "../dom.js";
import { goi, lay, phien, tenTep, LoiGoi } from "../goi.js";
import { nutTep } from "../markdown.js";
import { gop } from "../mang.js";
import { diaTrang, diaTai, co, thucDon, taoXem, boTep, doiTen, chuyenCho, layLai, luuHet } from "../tep/xem.js";
import { anh } from "../xung-ho.js";
import { ngayGio } from "../ngay-gio.js";
import { lopMo, lopDong } from "../nac.js";
import { laMoi, layMang, veGoc, veMang, choTaiLen, daNhan, dongMat } from "../mang-viec.js";
import { tenMuc, tenCho, tenGon } from "../ten-cho.js";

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
const LOAI = [["thu_muc", "Thư mục", "thu_muc"], ["ghi", "Ghi chú", "wiki"], ["van", "Văn bản", "tep"], ["bang", "Bảng tính", "bang"], ["anh", "Ảnh", "anh"], ["phim", "Phim, âm thanh", "phim"], ["khac", "Loại khác", "tep"]]; // đuôi nào thuộc loại nào: máy chủ xếp, /tep/loai
const layTep = (duong) => lay("/tep/mo?duong=" + encodeURIComponent(duong));
const ghep = (cha, ten) => (cha ? cha + "/" : "") + ten;
const sapTen = new Intl.Collator("vi", { numeric: true }).compare;

// ---------- trang Tệp ----------
const RAC = ":rac"; // tên tệp thật không bao giờ có dấu hai chấm
const choCuon = new Map(); // thư mục → chỗ đang cuộn, để bấm quay lại vẫn đứng đúng dòng cũ
let sap = ["ten", 1];

const TRONG_THU_MUC = ":day"; // đang đứng trong một thư mục: không dòng nào sáng, đường dẫn phía trên nói đang ở đâu
const diaLoai = (ma) => diaTrang("") + (ma && "?loc=" + ma);

// Cột lọc đếm và lọc trong mọi thư mục, ở thư mục nào hay trong thùng rác cũng vẫn các dòng đó. Trả về hàm hỏi lại số đếm
let demCu = {}; // bộ não → số đếm lần trước, để đi qua lại các thư mục không thấy cột nhấp nháy
function cotLoc(khung) {
  const bo = phien.boNao, bay = (r) => {
    const cac = LOAI.filter(([ma]) => (!r || r.dem[ma]) && !(ma === "thu_muc" && laMoi()));
    khung.datLoc([{ ma: "", ten: "Tất cả", bt: "luoi", so: r ? r.tong : CHUA_BIET }, { ma: RAC, ten: "Thùng rác", bt: "xoa", so: r ? r.rac : CHUA_BIET }, ...(cac.length > 1 ? cac : []).map(([ma, ten, bt], i) => ({ ma, ten, bt, so: r ? r.dem[ma] : CHUA_BIET, nhom: !i && "Loại" }))]);
  };
  const hoi = async (loai = "") => { const r = await lay("/tep/loai?loai=" + loai); demCu = { [bo]: r }; if (khung.el.isConnected) bay(r); return r; };
  bay(demCu[bo]);
  return hoi;
}

const TEN_HIEN = { "gui-len": "Đã gửi lên" }; // tên thư mục do máy đặt, hiện bằng chữ người đọc
const tenHien = (p) => TEN_HIEN[p] || p, choHien = (duong) => laMoi() ? tenCho(duong.split("/").slice(0, -1).join("/")) : duong.split("/").slice(0, -1).map(tenHien).join("/");
function duongDi(duong, boCuoi) { // boCuoi: trang bên dưới đã có tên của chỗ này
  const phan = duong.split("/").filter(Boolean), bay = boCuoi ? phan.slice(0, -1) : phan, nhan = (p, i) => (laMoi() ? tenMuc(phan.slice(0, i + 1).join("/")) : tenHien(p));
  return h("nav", { class: "tep-duong", "aria-label": "Đang ở" }, h("a", { href: diaTrang("") }, boCuoi ? "‹ Tài liệu" : "Tài liệu"),
    bay.map((p, i) => laMoi() && !i && p === "_du-an" && phan.length > 1 ? null : [h("span", { "aria-hidden": "true" }, "/"), boCuoi || i < phan.length - 1 ? h("a", { href: diaTrang(phan.slice(0, i + 1).join("/")) }, nhan(p, i)) : h("span", { "aria-current": "page" }, nhan(p, i))]));
}

async function trangTep(goc) {
  let [duong, kem] = location.hash.replace(/^#\/tep\/?/, "").split("?"); // `?sua`: mở ra là gõ luôn. Dấu ? trong tên tệp thì đã mã hoá
  try { duong = decodeURIComponent(duong); } catch { /* người gõ tay một dấu % */ }
  if (duong === RAC) return veRac(goc);
  let t, mv;
  const cua = phien.toi?.bo_nao.find((b) => b.ma === phien.boNao)?.tai_lieu_cua;
  if (cua && !duong) return goc.append(conTrong(`Tài liệu ở đây là của ${cua}. Cần xem tệp nào thì nhờ ${cua} chia sẻ.`));
  try { [t, mv] = await Promise.all([layTep(duong), layMang(duong)]); } catch (e) {
    return goc.append(duongDi(duong), khoiLoi(e, () => { goc.replaceChildren(); trangTep(goc); }));
  }
  if (!goc.isConnected) return;
  if (t.kieu !== "thu_muc") return goc.append(duongDi(t.duong.slice(0, Math.max(0, t.duong.lastIndexOf("/")))), taoXem(t, { hoiZero: () => { location.hash = "#/tro-chuyen"; moCanhChat(t, true); }, sua: kem === "sua" }).el);
  veThuMuc(goc, t, { mv, tim: kem?.startsWith("tim=") ? decodeURIComponent(kem.slice(4)) : "" });
}

// tim: chữ đang tìm, nằm ở địa chỉ nên tải lại trang hay bấm lùi vẫn còn. moi: tên các mục vừa tải lên
function veThuMuc(goc, t, { tim = "", moi: vuaLen, mv } = {}) { // mv: đang ở trang đầu hay ở một mảng việc của thư mục trợ lý
  const napLai = async (_, vuaLen) => { try { const [moi, mvMoi] = await Promise.all([layTep(t.duong), layMang(t.duong)]); if (!goc.isConnected) return; choCuon.set(t.duong, goc.parentNode.scrollTop); goc.replaceChildren(); veThuMuc(goc, moi, { mv: mvMoi, tim: oTim.value.trim(), moi: vuaLen }); } catch (e) { baoLoi(e); } };
  const chon = new Set(), oDs = h("div", { class: "tep-ds" }), oDau = h("div", { class: "tep-dau" }), oThanh = h("div", { class: "hang tep-thanh", hidden: true });
  let loc = "", muc = t.muc; // muc: các dòng đang bày, [tên, là thư mục, cỡ, lúc sửa, đường dẫn nếu ở thư mục khác]
  const oTim = h("input", { type: "search", value: tim, placeholder: "Tìm trong mọi tệp", "aria-label": "Tìm trong mọi tệp, theo tên và nội dung" });
  const cTep = h("input", { type: "file", multiple: true, class: "an-mat", tabindex: "-1", "aria-hidden": "true", onchange: () => { nhan([...cTep.files].map((f) => ({ f, ten: f.name }))); cTep.value = ""; } });
  const cThuMuc = h("input", { type: "file", webkitdirectory: "", class: "an-mat", tabindex: "-1", "aria-hidden": "true", onchange: () => { nhan([...cThuMuc.files].map((f) => ({ f, ten: f.webkitRelativePath || f.name }))); cThuMuc.value = ""; } });
  const nhan = (ds) => taiLen(ds.map(({ f, ten }) => ({ f, duong: ghep(mv ? choTaiLen(mv) : t.duong, ten) })), (n, len, thayMay) => { if (mv) { if (n) mv.duong ? bao(thayMay ? `Đã thay ${n === 1 ? "bản mới" : n + " tệp"}. Bản cũ vẫn giữ trong Các bản trước.` : `Đã thêm ${n === 1 ? "một nguồn" : n + " nguồn"} vào ${mv.ten_mang}.`) : daNhan(n); if (goc.isConnected) napLai(); return true; } if (goc.isConnected) napLai(false, new Set(len.map((d) => (t.duong ? d.slice(t.duong.length + 1) : d).split("/")[0]))); });

  // Đang chọn vài tệp thì hàng tên cột nhường chỗ cho các việc làm được với chúng
  const veThanh = () => {
    const ds = [...chon];
    oDau.hidden = !!ds.length; oThanh.hidden = !ds.length;
    if (ds.length) oThanh.replaceChildren(h("strong", { role: "status" }, `Đã chọn ${ds.length}`),
      nut("Chuyển", () => chuyenCho(ds, napLai), { bt: "thu_muc", kieu: "hep-hinh" }), h("a", { class: "nut hep-hinh", href: diaTai(ds), download: "" }, bieu("tai_ve"), "Tải về"),
      nut("Xoá", () => boTep(ds, napLai), { bt: "xoa", kieu: "nut-nguy" }), nut("Bỏ chọn", () => { chon.clear(); ve(); }, { kieu: "nut-chu day" }));
  };
  const nutMoi = thucDon("Mới", "them", () => mv ? [["sua", "Ghi chú", () => tao(choTaiLen(mv), "ghi chú", ".md")], ["tep", "Tệp chữ khác", () => tao(choTaiLen(mv), "tệp", ".txt")]] : [["sua", "Ghi chú", () => tao(t.duong, "ghi chú", ".md")], ["tep", "Tệp chữ khác", () => tao(t.duong, "tệp", ".txt")], ["thu_muc", "Thư mục", () => tao(t.duong, "thư mục", "", napLai)]], { chu: true }), nutLen = thucDon("Tải lên", "tai_len", () => [["tep", "Chọn tệp", () => cTep.click()], ["thu_muc", "Chọn cả thư mục", () => cThuMuc.click()]], { chu: true });
  nutMoi.classList.add("hep-hinh"); nutLen.classList.add("nut-xac-nhan");

  const dong = ([ten, thuMuc, kb, luc, duong = ghep(t.duong, ten)], { doan, tim, gon, nhan } = {}) => {
    const kemCha = !gon && (tim || (loc && duong.includes("/"))), o = !tim && h("input", { type: "checkbox", "aria-label": "Chọn " + ten, checked: chon.has(duong), onchange: () => { chon[o.checked ? "add" : "delete"](duong); li.classList.toggle("dang-chon", o.checked); veThanh(); } });
    const li = h("li", { class: [chon.has(duong) && "dang-chon", !tim && !loc && vuaLen?.has(ten) && "vua-len"].filter(Boolean).join(" ") }, o && h("label", { class: "tep-o" }, o),
      h("a", { href: diaTrang(duong) }, bieu(hinhCua(ten, thuMuc), 20), h("span", { class: "tep-chinh" }, h("span", { class: "tep-ten-dong" }, duong.includes("/") ? (mv ? tenGon(ten) : ten) : tenHien(ten)), nhan && h("small", {}, nhan), kemCha && h("small", {}, choHien(duong) || "Tài liệu"), doan && h("small", { class: "tep-doan" }, toChu(doan, oTim.value.trim().split(/\s+/)))),
        !doan && h("span", { class: "tep-co" }, thuMuc || mv && kb < 1000 ? "" : co(kb)), h("time", {}, ngayGio(luc, { gon: true }))),
      thucDon("Tuỳ chọn cho " + ten, "ba_cham", () => [["sua", "Đổi tên", () => doiTen(duong, napLai)], ["thu_muc", "Chuyển chỗ", () => chuyenCho([duong], napLai)], ["tai_ve", thuMuc ? "Tải về dạng zip" : "Tải về", diaTai([duong])], ...(thuMuc ? [] : gop.viecTep.map((f) => f({ duong, ten }))), ["xoa", "Xoá", () => boTep([duong], napLai)]]));
    return li;
  };

  // Thư mục hàng nghìn tệp: vẽ dần từng khúc khi cuộn tới
  let canh;
  const oMoi = h("div", { class: "khoi", hidden: true });
  if (!t.duong) lay("/tep/gan-day").then((r) => { // người ta nhớ vừa làm gì, không nhớ nó nằm ở đâu. Chỉ bày khi có tệp nằm sâu trong thư mục
    if (r.some((x) => x.duong.includes("/"))) { oMoi.replaceChildren(h("h2", { class: "tep-muc" }, "Mới nhất"), h("ul", { class: "tep-dong" }, r.map((x) => dong([tenTep(x.duong), false, x.co, x.luc, x.duong], { tim: true }))), ...(mv ? [] : [h("h2", { class: "tep-muc" }, "Tất cả")])); anMoi(); }
  }, () => {});
  const anMoi = () => { oMoi.hidden = !oMoi.children.length || Boolean(loc || oTim.value.trim()); };
  function ve() {
    canh?.disconnect(); veThanh(); anMoi();
    if (mv && !loc) { const cua = (x) => dong([tenTep(x.duong), false, x.co, x.luc, x.duong], { gon: true, nhan: x.nhan }); return oDs.replaceChildren(oThanh, ...(mv.duong ? veMang(mv, cua, napLai) : veGoc(mv, cua, napLai))); }
    if (!muc.length) return oDs.replaceChildren(conTrong(loc ? "Không còn tệp nào thuộc loại này." : (t.duong ? "Thư mục trống." : "Chưa có tệp nào.") + " Kéo tệp thả vào đây, hay chọn từ máy.", !loc && nut("Chọn tệp", () => cTep.click(), { bt: "tai_len" })));
    const [cot, chieu] = sap, so = { ten: (a, b) => sapTen(a[0], b[0]), co: (a, b) => a[2] - b[2], luc: (a, b) => a[3] - b[3] }[cot];
    const ds = [...muc].sort((a, b) => b[1] - a[1] || so(a, b) * chieu || sapTen(a[0], b[0])), ul = h("ul", { class: "tep-dong" }), moc = h("div", { class: "tep-moc" });
    oDau.replaceChildren(...[["ten", "Tên"], ["co", "Cỡ"], ["luc", "Sửa lúc"]].map(([k, chu]) => h("button", { type: "button", class: "nut-chu", "aria-pressed": String(k === cot), title: "Xếp theo " + chu.toLowerCase(), onclick: () => { sap = [k, k === cot ? -chieu : k === "ten" ? 1 : -1]; ve(); } }, chu, k === cot && bieu(chieu > 0 ? "len" : "xuong", 14))));
    let n = 0;
    const them = (toi = n + 200) => { ul.append(...ds.slice(n, toi).map((m) => dong(m))); n = Math.max(n, toi); if (n >= ds.length) { canh.disconnect(); moc.remove(); } };
    canh = new IntersectionObserver((v) => v.some((x) => x.isIntersecting) && them(), { root: goc.parentNode, rootMargin: "800px" });
    oDs.replaceChildren(oDau, oThanh, ul, moc);
    const cho = (!loc && choCuon.get(t.duong)) || 0;
    const len = vuaLen ? ds.findIndex((m) => vuaLen.has(m[0])) : -1;
    them(Math.max(200, Math.ceil(cho / 44) + 40, len + 40)); canh.observe(moc);
    if (cho) goc.parentNode.scrollTop = cho;
    if (len >= 0) { ul.children[len].scrollIntoView({ block: "nearest" }); setTimeout(() => { vuaLen = null; ul.querySelectorAll(".vua-len").forEach((li) => li.classList.remove("vua-len")); }, 2500); }
  }

  let hen, lan = 0;
  oTim.addEventListener("input", () => { clearTimeout(hen); hen = setTimeout(() => { loc = ""; muc = t.muc; khung.sang(t.duong ? TRONG_THU_MUC : ""); timNgay(); }, 200); }); // gõ là tìm trong mọi tệp
  async function xemLoai(ma) {
    const luot = ++lan;
    loc = ma; oTim.value = ""; chon.clear();
    try { const r = await hoiDem(ma); if (luot !== lan || !goc.isConnected) return; muc = r.muc; ve(); } catch (e) { if (luot === lan) oDs.replaceChildren(khoiLoi(e, () => xemLoai(ma))); }
  }
  async function timNgay() {
    const q = oTim.value.trim(), luot = ++lan;
    if (!goc.isConnected) return;
    anMoi();
    history.replaceState(history.state, "", diaTrang(t.duong) + (q ? "?tim=" + encodeURIComponent(q) : ""));
    if (oDuong) oDuong.hidden = !!q; // kết quả tới từ mọi thư mục
    if (!q) return ve();
    const hoi = (trong) => lay(`/tep/tim?trong=${trong}&q=${encodeURIComponent(q)}`);
    const khoi = (tieu, r) => r.thay.length > 0 && h("div", { class: "khoi" }, h("h2", { class: "tep-muc" }, tieu), h("ul", { class: "tep-dong" }, r.thay.map((x) => dong([tenTep(x.duong), x.thu_muc, x.co, x.luc, x.duong], { tim: true, doan: x.doan }))), r.con > 0 && h("p", { class: "nho" }, `Còn ${r.con} tệp nữa. Gõ thêm chữ để thu hẹp.`));
    try {
      const ten = await hoi("ten");
      if (luot !== lan) return;
      canh?.disconnect(); chon.clear(); veThanh();
      oDs.replaceChildren(...[khoi("Theo tên", ten), h("p", { class: "nho", role: "status" }, h("span", { class: "xoay" }), "Đang tìm trong nội dung")].filter(Boolean));
      const chu = await hoi("chu");
      if (luot !== lan) return;
      // Tệp khớp cả tên lẫn nội dung thì hiện một lần, đoạn trích nằm ngay dưới tên
      const doan = new Map(chu.thay.map((x) => [x.duong, x.doan])), daCo = new Set(ten.thay.map((x) => x.duong));
      ten.thay.forEach((x) => { x.doan = doan.get(x.duong); });
      const con = [khoi("Theo tên", ten), khoi("Trong nội dung", { ...chu, thay: chu.thay.filter((x) => !daCo.has(x.duong)) })].filter(Boolean);
      oDs.replaceChildren(...(con.length ? con : [h("p", { class: "nho giua", role: "status" }, `Không tệp nào có "${q}" trong tên hay nội dung.`)]));
    } catch (e) { if (luot === lan) oDs.replaceChildren(khoiLoi(e, timNgay)); }
  }

  const khung = khungDs({ nhan: "Lọc tệp", tim: oTim, nut: [nutMoi, nutLen], doi: (ma) => {
    clearTimeout(hen);
    if (ma === RAC || t.duong) { location.hash = ma === RAC ? diaTrang(RAC) : diaLoai(ma); return; } // loại nào cũng xem từ ngoài cùng, bấm lùi là về lại thư mục này
    if (ma) { history.replaceState(history.state, "", diaTrang("")); return xemLoai(ma); } // chữ tìm rời địa chỉ, khung ghi tiếp loại vào
    loc = oTim.value = ""; muc = t.muc; chon.clear(); timNgay();
  } }), oDuong = t.duong && duongDi(t.duong, !!mv);
  const vung = h("section", { class: "tep-trang", "aria-label": "Tệp" }, khung.el, cTep, cThuMuc);
  const hoiDem = cotLoc(khung), loaiDau = !t.duong && !tim && LOAI.find(([ma]) => location.hash.endsWith("?loc=" + ma))?.[0];
  if (t.duong) khung.sang(TRONG_THU_MUC);
  khung.ds.append(...(mv ? [oDuong, oDs, oMoi] : [oDuong, oMoi, oDs]).filter(Boolean));
  let sau = 0;
  const coTep = (e) => e.dataTransfer?.types.includes("Files");
  vung.addEventListener("dragenter", (e) => { if (coTep(e)) { e.preventDefault(); sau++; vung.classList.add("tha"); } });
  vung.addEventListener("dragover", (e) => { if (coTep(e)) e.preventDefault(); });
  vung.addEventListener("dragleave", (e) => { if (coTep(e) && --sau <= 0) { sau = 0; vung.classList.remove("tha"); } });
  vung.addEventListener("drop", async (e) => { if (coTep(e)) { e.preventDefault(); sau = 0; vung.classList.remove("tha"); nhan(await gomTha(e.dataTransfer)); } });
  goc.append(vung);
  if (loaiDau) { khung.sang(loaiDau); xemLoai(loaiDau); } else {
    hoiDem().catch(() => {}); // số đếm là phần phụ, hỏng thì danh sách vẫn dùng được
    if (tim) timNgay(); else ve();
  }
  goc.parentNode.addEventListener("scroll", () => { if (goc.contains(vung) && !oTim.value && !loc) choCuon.set(t.duong, goc.parentNode.scrollTop); }, { passive: true });
}

function tao(cha, loai, duoi, xong) {
  const o = h("input", { type: "text", required: true, maxlength: 180, autocomplete: "off", value: "" });
  const d = hop("Tạo " + loai, bieuMau([oNhap("Tên", o, duoi === ".md" ? `Nằm trong ${cha ? "thư mục " + tenTep(cha) : "Tệp, ngoài các thư mục"}. Mở được ở cả Wiki.` : duoi && `Không gõ đuôi thì Zero thêm ${duoi}.`)], "Tạo", async () => {
    const ten = o.value.trim() + (duoi && !/\.\w{1,8}$/.test(o.value.trim()) ? duoi : "");
    const r = await goi("POST", "/tep/tao", { duong: ghep(cha, ten), thu_muc: !duoi });
    d.close();
    if (duoi) location.hash = diaTrang(r.duong); else xong();
  }));
  o.focus();
}

async function veRac(goc) {
  let so;
  const oTim = h("input", { type: "search", placeholder: "Tìm trong thùng rác", "aria-label": "Tìm trong thùng rác", oninput: () => { const q = thuong(oTim.value.trim()); for (const li of ul.children) li.hidden = !thuong(li.textContent).includes(q); } });
  const khung = khungDs({ nhan: "Lọc tệp", tim: oTim, doi: (ma) => { if (ma !== RAC) location.hash = diaLoai(ma); } }), ul = h("ul", { class: "tep-dong" });
  goc.append(khung.el);
  const hoiDem = cotLoc(khung), dem = () => hoiDem().catch(() => {});
  khung.chon(RAC);
  const oMat = h("div"), xetMat = () => laMoi() && lay("/tep/mat").then((ds) => oMat.replaceChildren(...(ds.length ? [h("section", { class: "mv-phan", "aria-label": "Xoá ngoài Zero" }, h("h2", {}, "Xoá ngoài Zero"), h("p", { class: "nho" }, "Các tệp này mất đi trong Explorer hay ở chương trình khác. Zero còn giữ bản cuối."), h("ul", { class: "qd-ds" }, ds.map((x) => dongMat(x, xetMat))))] : [])), () => {});
  const bay = () => khung.ds.replaceChildren(...(so ? [h("p", { class: "nho" }, "Mỗi món nằm đây 30 ngày kể từ lúc xoá, sau đó máy bỏ hẳn."), ul] : [conTrong("Thùng rác trống.")]), oMat);
  try {
    const [ds] = await Promise.all([lay("/tep/rac"), layMang()]);
    so = ds.length; dem(); bay(); xetMat();
    ul.append(...ds.map((r) => {
      const con = Math.max(0, Math.ceil(30 - (Date.now() - new Date(r.luc)) / 864e5));
      const li = h("li", {}, h("div", { class: "tep-rac" }, bieu(hinhCua(r.duong, r.thu_muc), 20), h("span", { class: "tep-chinh" }, h("span", { class: "tep-ten-dong" }, r.ten || tenMuc(r.duong)), h("small", {}, `${r.duong.includes("/") ? choHien(r.duong) + " · " : ""}${co(r.co)} · còn ${con} ngày`))),
        nut("Lấy lại", async (e) => { e.currentTarget.disabled = true; try { const [d] = await layLai([r.ma]); li.remove(); so--; dem(); if (!so) bay(); bao(`Đã lấy lại ${tenTep(d)}.`, { nutThem: ["Mở", () => { location.hash = diaTrang(d); }] }); } catch (x) { e.target.disabled = false; baoLoi(x); } }, { bt: "thu_lai" }));
      return li;
    }));
  } catch (e) { khung.ds.append(khoiLoi(e)); }
}

export const trang = [{ cachMoi: ["Thả tệp vào trang này, rồi bấm Nhờ Zero xếp. Zero đọc và chia theo từng mảng việc.", "Mở một mảng việc để xem nguồn, thứ đã làm ra, quy định và cách làm riêng của nó."], taCaCon: true, ma: "tep", ten: "Tệp", bt: "tep", nhom: "nao", thu: 2, rong: true, ta: "Mọi tài liệu: Excel, Word, PDF, ảnh, ghi chú. Bỏ vào đây, hỏi trong trò chuyện là Zero mở ra đọc.",
  cach: ["Kéo tệp thả vào trang, hoặc bấm Tải lên. Tệp Zero làm trong trò chuyện cũng nằm ở đây.", "Điều muốn viết ra để dùng lại thì viết ở Wiki.", "Điều về anh chị thì cứ nói trong trò chuyện, Zero tự nhớ."], ve: trangTep }];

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

// `xong(số tệp, đường dẫn các tệp đã lên)` trả về đúng khi đã tự báo cho người dùng. `boMoi`: mã một bộ não còn trống để nhận, bỏ trống là bộ não đang mở. Đổi bộ não giữa chừng thì tệp vẫn vào đúng chỗ ban đầu.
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
      try { v.toi = (await guiTep(v, bo, thay, (n) => { v.da = n; ve(); })).duong; v.da = v.f.size; xongRoi++; } catch (e) { v.da = 0; if (e) hong.push([v, e]); }
      ve();
    }
  }));
  removeEventListener("beforeunload", giuTrang);
  the.remove(); dispatchEvent(new Event("tep-len"));
  const daBao = xong(xongRoi, ds.filter((v) => v.toi).map((v) => v.toi), thay);
  if (hong.length) hop(`${hong.length} tệp chưa tải lên được`, h("ul", { class: "khoi" }, hong.slice(0, 20).map(([v, e]) => h("li", {}, h("strong", {}, tenTep(v.duong)), h("p", { class: "nho" }, e.loi, " ", e.cach_sua)))),
    h("div", { class: "hang cuoi" }, nut("Thử lại các tệp này", (e) => { e.target.closest("dialog").close(); taiLen(hong.map(([v]) => ({ f: v.f, duong: v.duong })), xong, boMoi); }, { kieu: "nut-xac-nhan" })));
  else if (!daBao) bao(dung ? `Đã dừng. ${xongRoi} tệp đã lên.` : ds.length === 1 ? `Đã tải lên ${tenTep(ds[0].toi)}.` : `Đã tải lên ${xongRoi.toLocaleString("vi-VN")} tệp.`);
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
  const xem = taoXem(t, { dong: dongDep, trongNgan: true, hoiZero: () => { an(); document.querySelector(".soan textarea")?.focus(); } });
  canhChat = { xem, doan: "" };
  o.replaceChildren(xem.el);
  if (o.hidden && !chiGan && !document.body.classList.contains("dang-no")) vaoNgan(o);
  if (!(chiGan && hep.matches)) {
    o.hidden = false; themNac(o);
  }
  veChip();
}
// Mở một thứ không phải tệp vào ngăn cạnh khung chat, như trang HTML nằm trong câu trả lời
export function moCanh(ten, than, them) {
  if (canhChat) { canhChat.xem.roi(); canhChat = null; veChip(); }
  const o = ngan();
  o.replaceChildren(h("div", { class: "tep-xem canh-tam" }, h("div", { class: "hang canh-dau" }, h("strong", {}, ten), h("span", { class: "day" }), them, nutHinh("dong", "Đóng", dongDep)), than));
  if (o.hidden) vaoNgan(o);
  o.hidden = false; themNac(o);
}
// Nút lùi đóng ngăn trước, chưa rời cuộc
const themNac = (o) => lopMo(o, () => o.isConnected && !o.hidden, dong);
function an() { const o = ngan(); if (o && !o.hidden && hep.matches) { o.hidden = true; lopDong(); } }
function dong() { const o = ngan(); canhChat?.xem.roi(); canhChat = null; if (o) { o.hidden = true; o.replaceChildren(); } veChip(); lopDong(); }
// Ngăn vào từ mép phải và ra lại đúng đường đó. Mở từ thẻ tệp thì đóng là thu về thẻ
const itDong = matchMedia("(prefers-reduced-motion: reduce)");
const vaoNgan = (o) => { if (!itDong.matches) o.animate([{ opacity: 0, transform: "translateX(32px)" }, { opacity: 1, transform: "none" }], { duration: 280, easing: "cubic-bezier(0.32, 0.72, 0, 1)" }); };
function dongDep() {
  const o = ngan();
  if (!o || o.hidden || itDong.matches || !document.startViewTransition) return dong();
  const the = canhChat && [...document.querySelectorAll(".the-tep")].findLast((x) => x.dataset.duong === canhChat.xem.duong), r = the?.getBoundingClientRect(), ten = r && r.bottom > 60 && r.top < innerHeight - 60 ? "the-tep" : "ngan-xem";
  o.style.viewTransitionName = ten;
  if (the && hep.matches) the.style.visibility = "hidden"; // ngăn phủ kín màn: thẻ nằm sẵn dưới nó mà hiện cùng lúc với thẻ đang thu về thì thành hai thẻ
  const v = document.startViewTransition(() => { o.style.viewTransitionName = ""; dong(); if (the) the.style.visibility = ""; if (ten === "the-tep") the.style.viewTransitionName = ten; });
  v.finished.catch(() => {}).then(() => { if (the) the.style.viewTransitionName = ""; });
}
export const roiNao = async () => { await luuHet(); if (canhChat) dong(); };
addEventListener("keydown", (e) => { // Esc trong ô soạn thì ô soạn lo, trong ô đang sửa thì ô đó lo
  if (e.key !== "Escape" || e.defaultPrevented || e.isComposing || !(ngan()?.hidden === false) || document.querySelector("dialog[open], :popover-open") || e.target.closest?.("input, textarea, select, [contenteditable=true]")) return;
  e.preventDefault(); dongDep();
});

// Chữ đang bôi trong ngăn xem được nhớ lại, vì bấm sang ô soạn là trình duyệt bỏ bôi.
document.addEventListener("selectionchange", () => {
  const c = getSelection(), o = ngan();
  if (!canhChat || !o || !c.rangeCount || !o.contains(c.anchorNode) || c.anchorNode === o || !c.anchorNode.parentElement?.closest(".tep-than")) return;
  canhChat.doan = c.toString().trim(); veChip();
});

const doanBoi = () => canhChat && (canhChat.xem.doanSua() ?? canhChat.doan);
export const kemGui = async () => {
  if (!canhChat) return {};
  const c = canhChat, tep_mo = { duong: c.xem.duong, doan: doanBoi() || "", trang: c.xem.trangTinh || "" }; // giữ lấy trước: đang lưu mà người ta sang cuộc khác thì tệp này đã đóng
  c.doan = ""; c.xem.thoiBoi(); veChip(); // đoạn bôi chỉ đi với một câu, tệp thì đi tiếp
  await c.xem.luuNgay(); // Zero phải đọc được chữ vừa gõ
  return { tep_mo };
};

export function oSoan(soan) {
  const o = h("span", { class: "tep-dang-mo" });
  // Tệp mở trong cuộc nào thì đi với cuộc đó: sang cuộc khác hay bấm Cuộc mới là đóng ngăn, không tự gắn vào câu hỏi chuyện khác
  soan.o.addEventListener("doi-cuoc", ({ detail: { cu, moi, mo } }) => { const g = ngan(); if (mo && (cu !== moi || moi.endsWith(".moi")) && (canhChat || g && !g.hidden)) dong(); });
  soan.o.addEventListener("keydown", (e) => { if (e.key === "Escape" && !e.defaultPrevented && !e.isComposing && soan.trong() && ngan()?.hidden === false) { e.preventDefault(); dong(); } });
  veChip = () => {
    if (!canhChat) return o.replaceChildren();
    const ten = tenTep(canhChat.xem.duong), n = (doanBoi() || "").length;
    o.replaceChildren(h("button", { type: "button", class: "nut-chu", title: `Câu hỏi sẽ kèm ${ten}` + (n ? ` và đoạn đang bôi, ${n} ký tự` : ""), onclick: () => { const g = ngan(); if (g?.hidden) { themNac(); g.hidden = false; } } }, bieu("tep", 15), h("span", {}, ten), n > 0 && h("small", {}, "+ đoạn chọn")), nutHinh("dong", "Không hỏi về tệp này nữa", dong));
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
