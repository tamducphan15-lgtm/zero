// Tìm nhanh bằng Ctrl K: mọi trang, từng mục trong Cài đặt, lệnh, khách, chuyên gia, việc, cuộc trò chuyện, ghi chú, tệp, ở một ô.
import { h, bieu, thuong, toChu, choTim, moHop } from "./dom.js";
import { lopDong } from "./nac.js";
import { lay, phien } from "./goi.js";
import { gop } from "./mang.js";
import { mucCaiDat } from "./cai-dat.js";
import { ngayGio } from "./ngay-gio.js";
import { hinhUngDung } from "./hinh-ung-dung.js";

// Khớp tới đâu: số nhỏ đứng trước, -1 là không khớp. Tên có trọn cụm vừa gõ thắng tên chỉ có đủ chữ, rồi mới tới từ khác hay gõ và câu giới thiệu
// Gõ có dấu mà tên chỉ khớp khi bỏ dấu ("giá" với "Chuyên gia") thì đứng sau mọi tên khớp đúng dấu: cộng thêm LECH_DAU
const LECH_DAU = 10, DAU = "\u0300\u0301\u0303\u0309\u0323", coDau = (chu) => chu.normalize("NFD").toLowerCase().replace(new RegExp(`(o)([${DAU}])([ae])(?![a-z])|(u)([${DAU}])(y)(?![a-z])`, "g"), "$1$3$2$4$6$5"); // "khóa" và "khoá" là một
let goDau = ""; // chữ đang gõ còn nguyên dấu, trống nếu gõ không dấu
const lech = (...chu) => goDau && !goDau.split(/\s+/).filter((c) => bot(thuong(c)) !== "" && !DEM_MOT.test(thuong(c))).every((c) => coDau(chu.join(" ")).includes(c)) ? LECH_DAU : 0;
const DEM_MOT = /^(thang|tuan|hom|nay|dang|doi|xem|mo|duyet)$/; // chữ đệm thì không xét dấu
const LONG = 5; // chỉ khớp rời từng chữ trong câu giới thiệu
function hang(x, q) { const k = hangTho(x, q); return k < 0 ? k : k + lech(x.ten, ...(k > 2 ? [x.phu, x.tu, x.ta] : [])); }
// Người ta gõ như nói: "chi phi thang nay", "khach dang doi". Không gì khớp trọn thì bỏ các chữ đệm rồi khớp lại, đứng dưới mọi thứ khớp trọn
const DEM = /\b(thang nay|tuan nay|hom nay|dang|doi|xem|mo|duyet|giup toi|cho toi|o dau|bao nhieu)\b/g, bot = (q) => q.replace(DEM, " ").replace(/\s+/g, " ").trim() || q;
function hangTho(x, q) { const k = hangTron(x, q), g = bot(q), n = g === q ? -1 : hangTron(x, g); return n < 0 ? k : Math.min(k < 0 ? LONG : k, n + 2.5); }
function hangTron({ ten, phu = "", tu = "", ta = "" }, q) {
  const n = thuong(ten), chu = q.split(/\s+/), du = (...o) => { const s = " " + thuong(o.join(" ")).replace(/[^a-z0-9/]+/g, " "); return chu.every((c) => s.includes(" " + c)); };
  if (n === q) return 0;
  if ((" " + n).includes(" " + q)) return 1;
  if (n.includes(q)) return 2;
  if (du(ten, phu)) return 3;
  return q.length < 3 ? -1 : du(ten, tu) ? 4 : du(ten, ta) ? LONG : -1; // gõ mới một hai chữ thì chỉ xét tên cho khỏi nhiễu
}

// Sang trang bằng phím thì con trỏ cũng sang: đợi trang vẽ xong rồi vào chỗ đầu tiên bấm được. Bỏ qua nút chọn tròn vì phím mũi tên ở đó là đổi luôn lựa chọn; màn cảm ứng thì thôi, khỏi bật bàn phím ảo
function vaoTrang() {
  if (matchMedia("(pointer: coarse)").matches) return;
  const goc = document.getElementById("trang"), het = Date.now() + 4000, giu = document.activeElement;
  const thu = () => {
    if (!goc.isConnected || Date.now() > het || document.querySelector("dialog[open]")) return theo.disconnect();
    if (goc.contains(document.activeElement)) return; // đã vào trang. Vẫn canh tới hết giờ: trang vẽ lại là thứ đang giữ con trỏ biến mất
    if (![document.body, giu].includes(document.activeElement)) return theo.disconnect(); // người ta đã sang chỗ khác
    const o = goc.querySelector(".soan textarea") || [...goc.querySelectorAll(":is(.trang-cot, .trong) :is(a[href], button, input, textarea, select, summary):not([type=radio], [type=checkbox], [type=file], :disabled)")].find((e) => e.checkVisibility({ visibilityProperty: true }));
    o?.focus({ preventScroll: true });
  }, theo = new MutationObserver(thu);
  theo.observe(goc, { childList: true, subtree: true, attributes: true, attributeFilter: ["class", "hidden"] }); thu();
  addEventListener("pointerdown", () => theo.disconnect(), { once: true, capture: true });
}

const laGhiChu = (t) => !t.thu_muc && /^Wiki\/.*\.md$/i.test(t.duong);
let dangMo = null;
export function timNhanh(trang, soan, { ganDay, cuocMoi, doiTong, dangXuat, doiNao }) {
  if (dangMo?.open) return dangMo.firstChild.select(); // bấm lại, hay giữ phím lâu, thì vẫn ở ô tìm: đóng ở đây là chữ gõ tiếp rơi xuống trang dưới
  const di = (d) => () => { if (location.hash === d) return vaoTrang(); addEventListener("hashchange", () => setTimeout(vaoTrang), { once: true }); location.hash = d; };
  const viec = [
    { hinh: "them", ten: "Cuộc trò chuyện mới", lam: cuocMoi }, { hinh: "sang", ten: "Đổi tông sáng, tối", lam: doiTong },
    ...phien.toi.bo_nao.filter((b) => b.ma !== phien.boNao).map((b) => ({ hinh: "bo_nao", ten: "Sang bộ não " + b.ten, lam: () => doiNao(b.ma) })), { hinh: "ra", ten: "Đăng xuất", lam: dangXuat },
    ...gop.lenh.map((l) => ({ hinh: "chay", ten: l.ten, phu: "/" + l.ma, lam: l.ma === "giup" ? l.chay : () => vaoSoan(`/${l.ma} `, document.body.classList.contains("o-chat")) })),
    ...(trang.some((t) => t.ma === "chuyen-gia") ? [{ hinh: "them", ten: "Thêm chuyên gia", lam: di("#/chuyen-gia/moi") }] : []),
    ...(trang.some((t) => t.ma === "wiki" || t.ma === "do-thi") ? [{ hinh: "wiki", ten: "Mọi ghi chú", phu: "Wiki", lam: di("#/wiki") }] : [])]; // dòng Wiki mở đồ thị
  // Đưa chữ vào ô soạn của một cuộc mới, `oLai` thì của cuộc đang mở. Đợi cuộc đó mở xong mới điền, vì lúc mở nó bày lại nháp cũ; nháp đang có thì giữ
  function vaoSoan(chu, oLai) {
    if (oLai) return soan.dien(chu);
    const dien = () => soan.dien([soan.o.value.trim(), chu].filter(Boolean).join("\n")), dungCho = location.hash === "#/tro-chuyen";
    if (!dungCho) addEventListener("hashchange", () => setTimeout(dien), { once: true });
    cuocMoi(); if (dungCho) dien();
  }
  const THEM_TU = { khach: "khách đang đợi chưa trả lời tin nhắn hộp thư" }; // màn chào đã là lệnh "Cuộc trò chuyện mới" nên không đứng thêm ở đây dưới tên Trò chuyện
  const cacTrang = trang.filter((t) => t.ma !== "tro-chuyen").map((t) => { const phu = trang.find((m) => m.ma === t.trong)?.ten; return { hinh: t.bt, ten: t.ten, phu: phu === t.ten ? null : phu, lam: () => { t.mo?.(); di("#/" + t.ma)(); }, tu: [t.tu, THEM_TU[t.ma]].filter(Boolean).join(" "), ta: t.ta }; }), caiDat = mucCaiDat().map((c) => ({ ...c, hinh: "cai_dat", lam: di("#/" + c.den) }));
  // Tên từng ứng dụng nối được: bấm là mở hộp nối của nó
  const cacUngDung = trang.some((t) => t.ma === "ung-dung") ? lay("/ung-dung/kho").then((r) => r.map((m) => ({ ud: m, ten: m.ten, phu: "Ứng dụng", tu: m.ten_khac, lam: di("#/ung-dung/" + m.ma) })), () => []) : [];
  // Người và việc: hỏi máy chủ sau khi ô đã hiện, gõ thì lọc tại chỗ. Trang nào người này không mở được thì thôi
  const co = (ma) => trang.some((t) => t.ma === ma), nap = (ma, d, dung) => (co(ma) ? lay(d).then(dung, () => []) : []);
  const cacNguoi = nap("chuyen-gia", "/chuyen-gia", (r) => r.ds.map((c) => ({ hinh: "chuyen_gia", ten: c.ten, phu: "Trò chuyện", tu: c.mo_ta, lam: di("#/tro-chuyen/cg." + c.ma) })).concat(r.ds.map((c) => ({ hinh: "chuyen_gia", ten: "Hồ sơ " + c.ten, tu: c.ten, lam: di("#/chuyen-gia/" + c.ma) })))),
    cacViec = Promise.all([nap("viec", "/viec", (r) => r.map((v) => ({ hinh: "viec", ten: v.ten, phu: v.lich_chu, tu: v.loi_giao, lam: di("#/viec/" + v.ma) }))), nap("cua-toi", "/cua-toi", (r) => ["viec", "hen", "thoi_quen"].flatMap((k) => r[k] || []).filter((m) => !m.xong_luc).map((m) => ({ hinh: "cua_toi", ten: m.ten, phu: "Của tôi", tu: m.ghi_chu, lam: di("#/cua-toi/" + m.ma) })))]).then((x) => x.flat());
  // Xếp trong từng nhóm rồi xếp cả nhóm theo dòng khớp nhất, nên dòng sáng sẵn luôn là dòng đúng nhất. Đã có tên đúng cụm thì bỏ các dòng khớp rời
  function xep(nhom, q) {
    const r = nhom.map(([ten, ds]) => [ten, ds.map((x) => [x.hang ?? hang(x, q), x]).filter(([k]) => k >= 0).sort((a, b) => a[0] - b[0])]), dau = ([, ds]) => ds[0]?.[0] ?? 99, nhat = Math.min(...r.map(dau));
    const giu = r.map(([ten, ds]) => [ten, ds.filter(([k]) => nhat > 1 || k % LECH_DAU < LONG)]), dung = ([k]) => k < LECH_DAU, lechDau = nhat < LECH_DAU ? giu.flatMap(([, ds]) => ds.filter((x) => !dung(x))).sort((a, b) => a[0] - b[0]).slice(0, 8) : [];
    return [...(nhat < LECH_DAU ? giu.map(([ten, ds]) => [ten, ds.filter(dung)]) : giu).sort((a, b) => dau(a) - dau(b)), ["Khác dấu", lechDau]].map(([ten, ds]) => [ten, ds.map(([, x]) => x)]);
  }

  const o = h("input", { type: "text", placeholder: "Tìm trang, khách, việc, cuộc trò chuyện, tệp", "aria-label": "Tìm nhanh", role: "combobox", "aria-expanded": "true", "aria-controls": "tn-ds", autocomplete: "off", spellcheck: "false" });
  const khung = h("div", { class: "tn-ds", id: "tn-ds", role: "listbox", "aria-label": "Kết quả" }), dem = h("p", { class: "an-mat", role: "status" });
  const phim = (ten, viec) => h("span", {}, h("kbd", {}, ten), viec), hoiZero = phim("Tab", "hỏi Zero câu này"), chan = h("div", { class: "tn-chan chi-may", "aria-hidden": "true" }, phim("Enter", "mở"), phim("↑ ↓", "chọn"), hoiZero);
  const tiepTuc = ganDay().map((c) => ({ hinh: "chat", ten: c.ten || "Cuộc trò chuyện mới", phu: ngayGio(c.luc, { gon: true }), lam: di("#/tro-chuyen/" + encodeURIComponent(c.ma)) }));
  const d = dangMo = h("dialog", { class: "tim-nhanh", "aria-label": "Tìm nhanh", onclose: () => { d.remove(); lopDong(); }, onclick: (e) => { if (e.target === d) d.close(); } }, o, khung, chan, dem);
  const KHONG = "Không thấy gì khớp";
  let muc = [], dong = [], i = 0, lan = 0, hen, bamSom = 0; // bamSom: Enter lúc máy chủ chưa tìm xong, có dòng đầu tiên là chọn
  let mangMang = []; // cuộc chỉ trúng vài từ, đứng dưới lời mời hỏi Zero nên Enter không bao giờ tự mở nhầm
  const chon = (x) => { d.close(); x.lam(); };
  const danhDau = () => { muc[i] ? o.setAttribute("aria-activedescendant", muc[i].id) : o.removeAttribute("aria-activedescendant"); muc.forEach((b, j) => { b.setAttribute("aria-selected", String(i === j)); if (i === j) b.scrollIntoView({ block: "nearest" }); }); };
  function ve(nhom, xong = true) {
    const chu = o.value.trim();
    if (xong && chu && !nhom.some(([, ds]) => ds.length)) nhom = [[KHONG, [{ hinh: "chat", ten: `Hỏi Zero: ${chu}`, lam: () => vaoSoan(chu) }]], ["Có thể là", mangMang]];
    const giu = i && dong[i]; // đã bấm mũi tên tới dòng nào thì kết quả tới sau không làm nhảy dòng đó
    dong = nhom.flatMap(([, ds]) => ds); i = Math.max(0, dong.indexOf(giu));
    khung.replaceChildren(...nhom.filter(([, ds]) => ds.length).flatMap(([ten, ds]) => [h("h3", {}, ten), ...ds.map((x) => h("button", { type: "button", role: "option", id: "tn-" + dong.indexOf(x), tabindex: "-1", onclick: () => chon(x) }, x.ud ? hinhUngDung(x.ud, 20) : bieu(x.hinh, 17), h("span", {}, x.ten), x.phu && h("small", {}, x.phu), x.doan && h("span", { class: "tn-doan" }, toChu(x.doan, x.khop, choTim))))]));
    muc = [...khung.querySelectorAll("button")];
    if (!muc.length) khung.append(h("p", { class: "nho giua" }, "Đang tìm…"));
    danhDau(); hoiZero.hidden = !chu;
    if (xong) dem.textContent = !muc.length ? "" : nhom[0][0] === KHONG ? `${KHONG}, bấm Enter để hỏi Zero` : `${muc.length} kết quả`;
    if (bamSom === lan && muc.length) muc[0].click();
    clearTimeout(henCo); if (xong) henCo = setTimeout(coLai, 300);
  }
  // Đang gõ thì khung đứng yên một cỡ, ngừng gõ một nhịp mới co hay giãn về vừa kết quả
  let henCo = 0;
  const giuCo = () => { clearTimeout(henCo); d.getAnimations().forEach((a) => a.cancel()); if (d.open) d.style.height = d.offsetHeight + "px"; };
  function coLai() {
    if (!d.open) return;
    const cu = d.offsetHeight; d.style.height = ""; const moi = d.offsetHeight;
    if (moi !== cu && !matchMedia("(prefers-reduced-motion: reduce)").matches) d.animate({ height: [cu + "px", moi + "px"] }, { duration: 120, easing: "cubic-bezier(0.23, 1, 0.32, 1)" });
  }
  async function tim() {
    const q = thuong(o.value.trim()), nay = ++lan, tho = coDau(o.value.trim()); goDau = /[\u0300-\u036f]/.test(tho) || tho.includes("đ") ? tho : "";
    let khop = o.value.trim(); // tìm cuộc thì gửi nguyên chữ đang gõ, như trang Mọi cuộc; không ra gì mới bỏ chữ đệm ("duyệt bảng giá"), vì bỏ trước thì "đổi sữa" chỉ còn "sữa"
    const timCuoc = (chu) => lay("/hoi-thoai?tim=" + encodeURIComponent(chu)).catch(() => []);
    // Nhớ mang máng: cả cụm không ra gì thì tìm từng từ, cuộc nào trúng nhiều từ hơn đứng trước
    const timRoi = async () => {
      const tu = [...new Set(khop.split(/\s+/).filter((x) => x.length > 1))].slice(0, 5); if (tu.length < 2) return [];
      const dem = new Map(); (await Promise.all(tu.map(timCuoc))).forEach((r) => r.slice(0, 40).forEach((c) => { const x = dem.get(c.ma) || { c, n: 0 }; x.n++; dem.set(c.ma, x); }));
      return [...dem.values()].filter((x) => x.n >= Math.ceil(tu.length / 2)).sort((a, b) => b.n - a.n).slice(0, 5).map((x) => x.c);
    };
    const san = [["Trang", cacTrang], ["Trong Cài đặt", caiDat], ["Lệnh", viec]];
    clearTimeout(hen); hen = 0; i = 0; ve(q ? xep(san, q) : [["Tiếp tục", tiepTuc], ["Lệnh", viec], ["Trang", cacTrang.filter((t) => !t.phu)]], q.length < 2);
    if (q.length < 2) return;
    const [ungDung, nguoi, viecLam, khach, cuoc, tep] = await Promise.all([cacUngDung, cacNguoi, cacViec, co("khach") ? lay("/khach/cuoc?tim=" + encodeURIComponent(bot(q))).then((r) => r.ds, () => []) : [], timCuoc(khop).then((r) => (r.length || bot(q) === q ? r : timCuoc(khop = bot(q)))), lay("/tep/tim?trong=ten&q=" + encodeURIComponent(bot(q))).then(async ({ thay }) => (thay.length > 2 || q.length < 3 ? thay : [...new Map([...thay, ...(await lay("/tep/tim?trong=chu&q=" + encodeURIComponent(bot(q)))).thay.slice(0, 5)].map((x) => [x.duong, x])).values()]), () => [])]);
    mangMang = [];
    const roi = cuoc.length || tep.length ? [] : await timRoi();
    if (nay !== lan) return;
    const tuMay = (x) => { const k = hang({ ten: x.ten }, q); return { ...x, hang: k < 0 ? LONG - 1 : k + 0.5 }; }; // máy chủ đã tìm cả trong lời nhắn; tên khớp ngang nhau thì trang đứng trước
    let duoi = 0; // các cuộc giữ đúng thứ tự máy chủ xếp, như trang Mọi cuộc
    const tuCuoc = (c) => { const k = hang({ ten: c.ten }, q); duoi = Math.max(duoi, (c.tin || k < 0 ? LONG - 1 : (k % LECH_DAU) + 0.5) + (c.lech_dau ? LECH_DAU : 0)); return { hinh: "chat", ten: c.ten, phu: ngayGio(c.luc, { gon: true }), doan: c.doan, khop, hang: duoi, lam: di(`#/tro-chuyen/${c.ma}` + (c.tin ? `/${c.tin}?tim=${encodeURIComponent(khop)}` : "")) }; };
    mangMang = roi.map(tuCuoc);
    ve(xep([...san, ["Khách", khach.slice(0, 6).map((k) => tuMay({ hinh: "khach", ten: k.ten || "Khách chưa có tên", phu: k.ai === "cho" ? "Đang đợi" : k.ten_kenh, lam: di("#/khach/" + k.ma) }))], ["Chuyên gia", nguoi], ["Việc", viecLam], ["Ứng dụng nối được", ungDung], ["Cuộc trò chuyện", cuoc.slice(0, 8).map(tuCuoc)],
      ["Ghi chú", tep.filter(laGhiChu).slice(0, 8).map((t) => tuMay({ hinh: "wiki", ten: t.duong.split("/").pop().slice(0, -3), phu: t.duong.split("/").slice(1, -1).join("/"), lam: di("#/wiki/" + encodeURIComponent(t.duong)) }))],
      ["Tệp", tep.filter((t) => !laGhiChu(t)).slice(0, 8).map((t) => tuMay({ hinh: t.thu_muc ? "thu_muc" : "tep", ten: t.duong.split("/").pop(), phu: t.duong.split("/").slice(0, -1).join("/").replace(/^gui-len/, "Đã gửi lên"), lam: di("#/tep/" + encodeURIComponent(t.duong)) }))]], q));
  }
  o.addEventListener("input", () => { giuCo(); clearTimeout(hen); hen = setTimeout(tim, 90); });
  o.addEventListener("keydown", (e) => {
    if (e.isComposing) return;
    if (e.key === "ArrowDown" || e.key === "ArrowUp") { i = (i + (e.key === "ArrowDown" ? 1 : muc.length - 1)) % (muc.length || 1); danhDau(); } else if (e.key === "Enter") { if (hen) tim(); muc[i] ? muc[i].click() : bamSom = lan; } else if (e.key === "Tab" && !e.shiftKey && o.value.trim()) { d.close(); vaoSoan(o.value.trim()); } else return;
    e.preventDefault();
  });
  moHop(d); tim(); o.focus();
}
