// Tìm nhanh bằng Ctrl K: mọi trang, từng mục trong Cài đặt, lệnh, khách, chuyên gia, việc, cuộc trò chuyện, ghi chú, tệp, ở một ô.
import { h, bieu, thuong } from "./dom.js";
import { lay, phien } from "./goi.js";
import { gop } from "./mang.js";
import { mucCaiDat } from "./cai-dat.js";
import { ngayGio } from "./ngay-gio.js";

// Khớp tới đâu: số nhỏ đứng trước, -1 là không khớp. Tên có trọn cụm vừa gõ thắng tên chỉ có đủ chữ, rồi mới tới từ khác hay gõ và câu giới thiệu
const LONG = 5; // chỉ khớp rời từng chữ trong câu giới thiệu
function hang({ ten, phu = "", tu = "", ta = "" }, q) {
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
    if (!goc.isConnected || Date.now() > het || document.querySelector("dialog[open]") || goc.contains(document.activeElement) || ![document.body, giu].includes(document.activeElement)) return theo.disconnect(); // trang đã tự đặt con trỏ, hay người ta đã bấm chỗ khác
    const o = goc.querySelector(".soan textarea") || [...goc.querySelectorAll(":is(.trang-cot, .trong) :is(a[href], button, input, textarea, select, summary):not([type=radio], [type=checkbox], [type=file], :disabled)")].find((e) => e.checkVisibility({ visibilityProperty: true }));
    if (o) { theo.disconnect(); o.focus({ preventScroll: true }); }
  }, theo = new MutationObserver(thu);
  theo.observe(goc, { childList: true, subtree: true, attributes: true, attributeFilter: ["class", "hidden"] }); thu();
}

const laGhiChu = (t) => !t.thu_muc && /^Wiki\/.*\.md$/i.test(t.duong);
let dangMo = null;
export function timNhanh(trang, soan, { ganDay, cuocMoi, doiTong, dangXuat, doiNao }) {
  if (dangMo?.open) return dangMo.firstChild.select(); // bấm lại, hay giữ phím lâu, thì vẫn ở ô tìm: đóng ở đây là chữ gõ tiếp rơi xuống trang dưới
  const di = (d) => () => { if (location.hash === d) return vaoTrang(); addEventListener("hashchange", () => setTimeout(vaoTrang), { once: true }); location.hash = d; };
  const viec = [
    { hinh: "them", ten: "Cuộc trò chuyện mới", lam: cuocMoi }, { hinh: "sang", ten: "Đổi tông sáng, tối", lam: doiTong },
    ...phien.toi.bo_nao.filter((b) => b.ma !== phien.boNao).map((b) => ({ hinh: "bo_nao", ten: "Sang bộ não " + b.ten, lam: () => doiNao(b.ma) })), { hinh: "ra", ten: "Đăng xuất", lam: dangXuat },
    ...gop.lenh.map((l) => ({ hinh: "chay", ten: l.ten, phu: "/" + l.ma, lam: () => vaoSoan(`/${l.ma} `, document.body.classList.contains("o-chat")) })),
    ...(trang.some((t) => t.ma === "chuyen-gia") ? [{ hinh: "them", ten: "Thêm chuyên gia", lam: di("#/chuyen-gia/moi") }] : [])];
  // Đưa chữ vào ô soạn của một cuộc mới, `oLai` thì của cuộc đang mở. Đợi cuộc đó mở xong mới điền, vì lúc mở nó bày lại nháp cũ; nháp đang có thì giữ
  function vaoSoan(chu, oLai) {
    if (oLai) return soan.dien(chu);
    const dien = () => soan.dien([soan.o.value.trim(), chu].filter(Boolean).join("\n")), dungCho = location.hash === "#/tro-chuyen";
    if (!dungCho) addEventListener("hashchange", () => setTimeout(dien), { once: true });
    cuocMoi(); if (dungCho) dien();
  }
  const cacTrang = trang.map((t) => ({ hinh: t.bt, ten: t.ten, phu: trang.find((m) => m.ma === t.trong)?.ten, lam: di("#/" + t.ma), tu: t.tu, ta: t.ta })), caiDat = mucCaiDat().map((c) => ({ ...c, hinh: "cai_dat", lam: di("#/" + c.den) }));
  // Tên từng ứng dụng nối được: bấm là mở hộp nối của nó
  const cacUngDung = trang.some((t) => t.ma === "ung-dung") ? lay("/ung-dung/kho").then((r) => r.map((m) => ({ hinh: "ung_dung", ten: m.ten, phu: "Ứng dụng", tu: m.ten_khac, lam: di("#/ung-dung/" + m.ma) })), () => []) : [];
  // Người và việc: hỏi máy chủ sau khi ô đã hiện, gõ thì lọc tại chỗ. Trang nào người này không mở được thì thôi
  const co = (ma) => trang.some((t) => t.ma === ma), nap = (ma, d, dung) => (co(ma) ? lay(d).then(dung, () => []) : []);
  const cacNguoi = nap("chuyen-gia", "/chuyen-gia", (r) => r.ds.map((c) => ({ hinh: "chuyen_gia", ten: c.ten, phu: "Trò chuyện", tu: c.mo_ta, lam: di("#/tro-chuyen/cg." + c.ma) })).concat(r.ds.map((c) => ({ hinh: "chuyen_gia", ten: "Hồ sơ " + c.ten, tu: c.ten, lam: di("#/chuyen-gia/" + c.ma) })))),
    cacViec = Promise.all([nap("viec", "/viec", (r) => r.map((v) => ({ hinh: "viec", ten: v.ten, phu: v.lich_chu, tu: v.loi_giao, lam: di("#/viec/" + v.ma) }))), nap("cua-toi", "/cua-toi", (r) => ["viec", "hen", "thoi_quen"].flatMap((k) => r[k] || []).filter((m) => !m.xong_luc).map((m) => ({ hinh: "cua_toi", ten: m.ten, phu: "Của tôi", tu: m.ghi_chu, lam: di("#/cua-toi/" + m.ma) })))]).then((x) => x.flat());
  // Xếp trong từng nhóm rồi xếp cả nhóm theo dòng khớp nhất, nên dòng sáng sẵn luôn là dòng đúng nhất. Đã có tên đúng cụm thì bỏ các dòng khớp rời
  function xep(nhom, q) {
    const r = nhom.map(([ten, ds]) => [ten, ds.map((x) => [x.hang ?? hang(x, q), x]).filter(([k]) => k >= 0).sort((a, b) => a[0] - b[0])]), dau = ([, ds]) => ds[0]?.[0] ?? 9, nhat = Math.min(...r.map(dau));
    return r.map(([ten, ds]) => [ten, ds.filter(([k]) => nhat > 1 || k < LONG)]).sort((a, b) => dau(a) - dau(b)).map(([ten, ds]) => [ten, ds.map(([, x]) => x)]);
  }

  const o = h("input", { type: "text", placeholder: "Tìm trang, khách, việc, cuộc trò chuyện, tệp", "aria-label": "Tìm nhanh", role: "combobox", "aria-expanded": "true", "aria-controls": "tn-ds", autocomplete: "off", spellcheck: "false" });
  const khung = h("div", { class: "tn-ds", id: "tn-ds", role: "listbox", "aria-label": "Kết quả" }), dem = h("p", { class: "an-mat", role: "status" });
  const phim = (ten, viec) => h("span", {}, h("kbd", {}, ten), viec), hoiZero = phim("Tab", "hỏi Zero câu này"), chan = h("div", { class: "tn-chan chi-may", "aria-hidden": "true" }, phim("Enter", "mở"), phim("↑ ↓", "chọn"), hoiZero);
  const tiepTuc = ganDay().map((c) => ({ hinh: "chat", ten: c.ten || "Cuộc trò chuyện mới", phu: ngayGio(c.luc, { gon: true }), lam: di("#/tro-chuyen/" + encodeURIComponent(c.ma)) }));
  const d = dangMo = h("dialog", { class: "tim-nhanh", "aria-label": "Tìm nhanh", onclose: () => d.remove(), onclick: (e) => { if (e.target === d) d.close(); } }, o, khung, chan, dem);
  const KHONG = "Không thấy gì khớp";
  let muc = [], dong = [], i = 0, lan = 0, hen, bamSom = 0; // bamSom: Enter lúc máy chủ chưa tìm xong, có dòng đầu tiên là chọn
  const chon = (x) => { d.close(); x.lam(); };
  const danhDau = () => { muc[i] ? o.setAttribute("aria-activedescendant", muc[i].id) : o.removeAttribute("aria-activedescendant"); muc.forEach((b, j) => { b.setAttribute("aria-selected", String(i === j)); if (i === j) b.scrollIntoView({ block: "nearest" }); }); };
  function ve(nhom, xong = true) {
    const chu = o.value.trim();
    if (xong && chu && !nhom.some(([, ds]) => ds.length)) nhom = [[KHONG, [{ hinh: "chat", ten: `Hỏi Zero: ${chu}`, lam: () => vaoSoan(chu) }]]];
    const giu = i && dong[i]; // đã bấm mũi tên tới dòng nào thì kết quả tới sau không làm nhảy dòng đó
    dong = nhom.flatMap(([, ds]) => ds); i = Math.max(0, dong.indexOf(giu));
    khung.replaceChildren(...nhom.filter(([, ds]) => ds.length).flatMap(([ten, ds]) => [h("h3", {}, ten), ...ds.map((x) => h("button", { type: "button", role: "option", id: "tn-" + dong.indexOf(x), tabindex: "-1", onclick: () => chon(x) }, bieu(x.hinh, 17), h("span", {}, x.ten), x.phu && h("small", {}, x.phu)))]));
    muc = [...khung.querySelectorAll("button")];
    if (!muc.length) khung.append(h("p", { class: "nho giua" }, "Đang tìm…"));
    danhDau(); hoiZero.hidden = !chu;
    if (xong) dem.textContent = !muc.length ? "" : nhom[0][0] === KHONG ? `${KHONG}, bấm Enter để hỏi Zero` : `${muc.length} kết quả`;
    if (bamSom === lan && muc.length) muc[0].click();
  }
  async function tim() {
    const q = thuong(o.value.trim()), nay = ++lan, san = [["Trang", cacTrang], ["Trong Cài đặt", caiDat], ["Lệnh", viec]];
    clearTimeout(hen); hen = 0; i = 0; ve(q ? xep(san, q) : [["Tiếp tục", tiepTuc], ["Lệnh", viec], ["Trang", cacTrang.filter((t) => !t.phu)]], q.length < 2);
    if (q.length < 2) return;
    const [ungDung, nguoi, viecLam, khach, cuoc, tep] = await Promise.all([cacUngDung, cacNguoi, cacViec, co("khach") ? lay("/khach/cuoc?tim=" + encodeURIComponent(q)).then((r) => r.ds, () => []) : [], lay("/hoi-thoai?tim=" + encodeURIComponent(q)).catch(() => []), lay("/tep/tim?trong=ten&q=" + encodeURIComponent(q)).then((r) => r.thay, () => [])]);
    if (nay !== lan) return;
    const tuMay = (x) => { const k = hang({ ten: x.ten }, q); return { ...x, hang: k < 0 ? LONG - 1 : k + 0.5 }; }; // máy chủ đã tìm cả trong lời nhắn; tên khớp ngang nhau thì trang đứng trước
    ve(xep([...san, ["Khách", khach.slice(0, 6).map((k) => tuMay({ hinh: "khach", ten: k.ten || "Khách chưa có tên", phu: k.ai === "cho" ? "Đang đợi" : k.ten_kenh, lam: di("#/khach/" + k.ma) }))], ["Chuyên gia", nguoi], ["Việc", viecLam], ["Ứng dụng nối được", ungDung], ["Cuộc trò chuyện", cuoc.slice(0, 8).map((c) => tuMay({ hinh: "chat", ten: c.ten, phu: ngayGio(c.luc, { gon: true }), lam: di(`#/tro-chuyen/${c.ma}` + (c.tin ? "/" + c.tin : "")) }))],
      ["Ghi chú", tep.filter(laGhiChu).slice(0, 8).map((t) => tuMay({ hinh: "wiki", ten: t.duong.split("/").pop().slice(0, -3), phu: t.duong.split("/").slice(1, -1).join("/"), lam: di("#/wiki/" + encodeURIComponent(t.duong)) }))],
      ["Tệp", tep.filter((t) => !laGhiChu(t)).slice(0, 8).map((t) => tuMay({ hinh: t.thu_muc ? "thu_muc" : "tep", ten: t.duong.split("/").pop(), phu: t.duong.split("/").slice(0, -1).join("/"), lam: di("#/tep/" + encodeURIComponent(t.duong)) }))]], q));
  }
  o.addEventListener("input", () => { clearTimeout(hen); hen = setTimeout(tim, 90); });
  o.addEventListener("keydown", (e) => {
    if (e.isComposing) return;
    if (e.key === "ArrowDown" || e.key === "ArrowUp") { i = (i + (e.key === "ArrowDown" ? 1 : muc.length - 1)) % (muc.length || 1); danhDau(); } else if (e.key === "Enter") { if (hen) tim(); muc[i] ? muc[i].click() : bamSom = lan; } else if (e.key === "Tab" && !e.shiftKey && o.value.trim()) { d.close(); vaoSoan(o.value.trim()); } else return;
    e.preventDefault();
  });
  document.body.append(d); d.showModal(); tim(); o.focus();
}
