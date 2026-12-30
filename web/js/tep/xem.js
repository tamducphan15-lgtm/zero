// Xem và sửa một tệp: dùng chung cho trang Tệp và ngăn cạnh khung chat. Kèm các hộp đổi tên, chuyển chỗ, xoá, bản trước.
import { h, boSau, conTroVao, bieu, nut, nutHinh, khoiLoi, bao, baoLoi, hop, oNhap, bieuMau, thuong } from "../dom.js";
import { goi, lay, phien, diaChiTep, tenTep, laAnh } from "../goi.js";
import { veVao } from "../markdown.js";
import { gop } from "../mang.js";
import { bieuDo } from "../the-hien.js";
import { ngayGio } from "../ngay-gio.js";
import { anh, goiDung } from "../xung-ho.js";
import { tenCho, tenMuc, cacMang } from "../ten-cho.js";

export const diaTrang = (duong) => "#/tep" + (duong ? "/" + encodeURIComponent(duong) : "");
export const diaTai = (ds) => phien.chung ? diaChiTep(ds[0]) + "tai=1" : "/api/tep/tai?" + ds.map((d) => "duong=" + encodeURIComponent(d)).join("&") + "&bo_nao=" + encodeURIComponent(phien.boNao);
export const co = (n) => { let i = 0; while (n >= 1000 && i < 3) { n /= 1024; i++; } return `${n.toLocaleString("vi-VN", { maximumFractionDigits: i && n < 10 ? 1 : 0 })} ${["byte", "KB", "MB", "GB"][i]}`; };
const chaCua = (duong) => duong.slice(0, Math.max(0, duong.lastIndexOf("/")));
const q = (duong) => "duong=" + encodeURIComponent(duong);

// Nút mở một bảng việc nhỏ. ds() trả về [hình, tên, việc hoặc địa chỉ tải về]
// tam: ở điện thoại thì là tấm trượt từ đáy
export function thucDon(ten, hinh, ds, { chu, tam } = {}) {
  const n = chu ? nut(ten, mo, { bt: hinh, "aria-haspopup": "menu" }) : nutHinh(hinh, ten, mo, { "aria-haspopup": "menu" });
  function mo() {
    const m = h("div", { class: "tep-don" + (tam ? " tam-day" : ""), popover: "auto", role: "menu" }, ds().filter(Boolean).map(([bt, chu_, viec, nguy]) => typeof viec === "string"
      ? h("a", { role: "menuitem", href: viec, download: "", onclick: () => m.hidePopover() }, bieu(bt), chu_) : h("button", { type: "button", role: "menuitem", class: nguy && "nguy", onclick: () => { m.hidePopover(); viec(); } }, bieu(bt), chu_)));
    m.addEventListener("toggle", (e) => { if (e.newState === "closed") boSau(m); });
    m.addEventListener("keydown", (e) => {
      const muc = [...m.children], i = muc.indexOf(document.activeElement), d = { ArrowDown: 1, ArrowUp: -1 }[e.key];
      if (d) { e.preventDefault(); muc[(i + d + muc.length) % muc.length].focus(); }
    });
    (n.closest("dialog") || document.body).append(m);
    m.showPopover();
    const b = n.getBoundingClientRect(), r = m.getBoundingClientRect();
    m.style.left = Math.max(8, Math.min(b.left, innerWidth - r.width - 8)) + "px";
    m.style.top = (b.bottom + r.height + 8 > innerHeight ? Math.max(8, b.top - r.height - 4) : b.bottom + 4) + "px";
    conTroVao(m.firstChild);
  }
  return n;
}

// ---------- đổi tên, chuyển chỗ, xoá ----------
export function doiTen(duong, xong) {
  const md = /\.md$/i.test(duong), cu = md ? tenTep(duong).slice(0, -3) : tenTep(duong), o = h("input", { type: "text", required: true, value: cu, maxlength: 180, autocomplete: "off" });
  const d = hop("Đổi tên", bieuMau([oNhap("Tên mới", o, md && "Ghi chú khác có nối tới ghi chú này thì liên kết đổi theo.")], "Đổi tên", async () => {
    const r = await goi("POST", "/tep/doi-ten", { duong, ten: o.value });
    d.close(); xong(r.duong);
    if (md && r.duong !== duong) baoDoiTen(r, async () => { const v = await goi("POST", "/tep/doi-ten", { duong: r.duong, ten: cu }); if (location.hash === tai) xong(v.duong); });
    const tai = location.hash; // đã sang chỗ khác rồi mới bấm Hoàn tác thì không kéo người về
  }));
  o.focus(); o.setSelectionRange(0, cu.lastIndexOf(".") > 0 ? cu.lastIndexOf(".") : cu.length);
}

const keTen = (ds) => ds.slice(0, 2).join(", ") + (ds.length > 2 ? ` và ${ds.length - 2} ghi chú khác` : "");
const baoDoiTen = (r, hoanTac) => bao([`Đã đổi tên thành "${tenTep(r.duong).slice(0, -3)}".`, r.lien_ket && `Đã sửa ${r.lien_ket} liên kết ở ${keTen(r.o)}.`, r.sot.length && `Chưa sửa được liên kết ở ${keTen(r.sot)} vì tệp đang mở ở chương trình khác.`].filter(Boolean).join(" "), { hoanTac });

export async function chuyenCho(ds, xong) {
  let moi;
  const mang = cacMang(), daLam = ds.every((d) => /(^|\/)_du-an\//.test(d) && !d.includes("/_du-lieu/")); // thư mục trợ lý: chọn mảng việc là đủ, nguồn vẫn là nguồn, thứ đã làm vẫn là thứ đã làm
  try { moi = mang ? (daLam ? mang.map((m) => (m.startsWith("_du-an/") ? m : m + "/_du-an")) : [...mang.map((m) => m + "/_du-lieu"), "_du-lieu"]) : ["", ...await lay("/tep/thu-muc")].filter((t) => !ds.some((d) => t === d || t.startsWith(d + "/"))); } catch (e) { return baoLoi(e); }
  const loc = h("input", { type: "search", placeholder: mang ? "Tìm mảng việc" : "Tìm thư mục", "aria-label": mang ? "Tìm mảng việc" : "Tìm thư mục", oninput: ve }), ul = h("ul", { class: "tep-chon" });
  const d = hop(ds.length === 1 ? `Chuyển ${tenTep(ds[0])} tới` : `Chuyển ${ds.length} món tới`, loc, ul);
  function ve() {
    const tu = thuong(loc.value.trim());
    ul.replaceChildren(...moi.filter((t) => thuong(t + " " + tenCho(t)).includes(tu)).slice(0, 300).map((t) => h("li", {}, h("button", { type: "button", disabled: ds.every((x) => chaCua(x) === t), onclick: async () => {
      try { const r = await goi("POST", "/tep/chuyen", { duong: ds, toi: t }); d.close(); bao(`Đã chuyển vào ${t ? tenCho(t) : "Tệp"}.`); xong(r.duong[0]); } catch (e) { baoLoi(e); }
    } }, bieu("thu_muc"), t === "_du-lieu" && mang ? "Dùng chung cho mọi việc" : t ? tenCho(t) : "Tệp (ngoài cùng)"))));
  }
  ve();
}

export const layLai = async (ma) => (await goi("POST", "/tep/lay-lai", { ma })).duong;
export async function boTep(ds, xong) {
  try {
    const { ma } = await goi("POST", "/tep/xoa", { duong: ds });
    bao(`${ds.length === 1 ? tenMuc(ds[0]) : ds.length + " món"} đã vào thùng rác, giữ 30 ngày.`, { hoanTac: async () => { const ve = await layLai(ma); xong(true, ve); } });
    xong(false);
  } catch (e) { baoLoi(e); }
}

const VI = { nguoi: "Trước khi anh chị sửa", zero: "Trước khi Zero sửa", doi_ten: "Trước khi sửa liên kết theo tên mới", tai_len: "Trước khi tải bản mới lên", dua_sang: "Trước khi nhận bản mới từ trợ lý khác", lay_lai: "Trước khi quay về bản cũ", cua_toi: "Phần anh chị gõ lúc hai nơi cùng sửa", harness: "Zero tự chụp lại" };
const CO_CHU = /\.(md|markdown|txt|csv|tsv|html?|json|js|py|css|xml|ya?ml|log)$/i; // bản cũ của loại này đọc được ngay thành chữ
async function cacBan(duong, xong) {
  let ds;
  try { ds = await lay("/tep/ban?" + q(duong)); } catch (e) { return baoLoi(e); }
  const d = hop("Các bản trước", h("p", { class: "nho" }, "Lấy lại một bản cũ thì bản đang dùng cũng được giữ, nên đổi ý vẫn quay lại được."), ds.length ? h("ul", { class: "tep-ban" }, ds.map((b) => h("li", {},
    h("div", {}, h("strong", {}, ngayGio(b.luc)), h("p", { class: "nho" }, [goiDung(VI[b.vi] || ""), b.co != null && co(b.co)].filter(Boolean).join(" · "))),
    CO_CHU.test(duong) && nut("Xem", async () => {
      try { const { chu } = await lay("/tep/ban/" + b.ma + "?" + q(duong)); hop(`${tenTep(duong)}, ${ngayGio(b.luc)}`, chu == null ? h("p", {}, "Tệp loại này chỉ xem được sau khi lấy lại.") : h("pre", { class: "tep-tho" }, chu || "(trống)")); } catch (e) { baoLoi(e); }
    }, { kieu: "nut-chu" }),
    nut("Lấy lại", async () => { try { await goi("POST", `/tep/ban/${b.ma}/lay-lai`, { duong }); d.close(); bao("Đã quay về bản đã chọn."); xong(); } catch (e) { baoLoi(e); } }))))
    : h("p", {}, "Chưa có bản nào. Từ lần sửa tới, bản trước sẽ nằm ở đây."));
}

// ---------- xem từng loại ----------
const doc = {
  md: (t, o) => { o.classList.add("van-ban"); veVao(o, t.chu.replace(/^---\n([\s\S]*?)\n---(?:\n|$)/, "```yaml\n$1\n```\n") || "*Ghi chú trống.*", chaCua(t.duong)); },
  chu: (t, o) => { o.append(h("pre", { class: "tep-tho", tabindex: "0" }, t.chu || "(trống)")); },
  html: (t, o) => { o.classList.add("kin"); o.append(h("iframe", { sandbox: "allow-scripts", src: diaChiTep(t.duong), title: t.ten })); },
  anh: (t, o) => { o.classList.add("giua-o"); o.append(h("img", { src: moiNhat(t), alt: t.ten })); },
  video: (t, o) => { o.classList.add("giua-o"); o.append(h("video", { src: moiNhat(t), controls: true, playsinline: "", preload: "metadata" })); },
  am_thanh: (t, o) => { o.classList.add("giua-o"); o.append(h("audio", { src: moiNhat(t), controls: true, preload: "metadata" })); },
  pdf: (t, o) => {
    if (navigator.pdfViewerEnabled === false) return khongXem(t, o, "Trình duyệt này không mở PDF ngay trong trang.");
    o.classList.add("kin"); o.append(h("iframe", { src: moiNhat(t), title: t.ten }));
  },
  khac: (t, o) => khongXem(t, o, "Chưa xem được loại tệp này trên trang."),
  bang: xemBang, word: xemWord, slide: xemSlide,
};
const moiNhat = (t) => diaChiTep(t.duong) + "&m=" + t.moc; // đổi địa chỉ khi tệp đổi, để trình duyệt không vẽ lại bản cũ
const khongXem = (t, o, chu) => o.append(h("div", { class: "trong" }, h("p", {}, chu), h("a", { class: "nut", href: diaTai([t.duong]), download: "" }, bieu("tai_ve"), `Tải về, ${co(t.co)}`)));

// Số mà tệp không đặt dạng ("t") thì từ 10.000 trở lên có dấu chấm cho dễ đọc, trừ cột mang mã: 20261201 là mã đơn, không phải hai mươi triệu. Chỉ là cách hiện, tệp không đổi
const COT_MA = /^(mã|id\b|sku|sđt|điện thoại|mst|cccd|cmnd|stk|số (điện thoại|tài khoản|đơn|phiếu|hoá đơn|hóa đơn|hợp đồng|thẻ|lô)|phone|code)/i;
const chamNghin = (x) => x.replace(/^-?\d{5,}(?=,|$)/, (n) => n.replace(/\B(?=(\d{3})+$)/g, "."));

async function xemBang(t, o, xem) {
  let cotMa = new Set();
  const ve = async (ten, tu = 1, than) => {
    const b = await lay(`/tep/bang?${q(t.duong)}&trang=${encodeURIComponent(ten)}&tu=${tu}`);
    xem.trangTinh = b.trang.length > 1 ? b.ten : "";
    if (!than) cotMa = new Set(b.hang[0]?.[1].flatMap((_, c) => (COT_MA.test((b.hang.slice(0, 20).find(([, os]) => os[c] && !os[c][1].includes("p") && COT_MA.test(os[c][0])) || [, []])[1][c]?.[0] || "") ? [c] : [])));
    const laSo = (x) => !!x && x[1].includes("p"), phai = (x, i, c) => laSo(x) || !(x[2] > 1) && laSo(b.hang[i + 1]?.[1][c]); // tên cột canh theo cột số bên dưới nó
    const hang = b.hang.map(([r, os], i) => h("tr", {}, h("th", { scope: "row" }, r), os.map((x, c) => x === 0 ? null : x === null ? h("td") : h("td", { style: x[2] > 1 ? `max-width:min(100cqw - 56px, var(--o-tran) * ${x[2]})` : null, class: [phai(x, i, c) && "phai", laSo(x) && "so", x[1].includes("d") && "dam"].filter(Boolean).join(" "), colspan: x[2] > 1 ? x[2] : null, rowspan: x[3] > 1 ? x[3] : null }, x[1].includes("t") && !cotMa.has(c) ? chamNghin(x[0]) : x[0]))));
    if (than) than.append(...hang);
    else {
      const chu = (c) => (c > 26 ? String.fromCharCode(64 + Math.floor((c - 1) / 26)) : "") + String.fromCharCode(65 + (c - 1) % 26);
      than = h("tbody", {}, hang);
      const cotSo = b.rong.map((_, c) => { const o_ = b.hang.map(([, os]) => os[c]).filter((x) => x && x[0] !== ""), so = o_.filter(laSo).length; return so > 0 && so * 2 >= o_.length - 1; }), dauSo = cotSo.indexOf(true), nSo = cotSo.filter(Boolean).length; // trừ một ô tên cột
      o.replaceChildren(h("div", { class: "tep-bang", tabindex: "0", role: "region", "aria-label": "Trang tính " + b.ten }, hang.length ? h("table", { style: `--truoc:${Math.max(1, dauSo)};--cot-so:${nSo};--cot-chu:${Math.max(1, cotSo.length - nSo)}` }, h("thead", {}, h("tr", {}, h("th"), b.rong.map((w, i) => h("th", { scope: "col", style: w ? `min-width:min(${w}ch, var(--o-tran))` : null }, chu(i + 1))))), than) : h("p", { class: "nho giua" }, "Trang tính này trống.")),
        (b.cot_thieu > 0 || b.hinh > 0) && h("p", { class: "nho" }, b.cot_thieu > 0 && `Còn ${b.cot_thieu} cột bên phải chưa hiện. `, b.hinh > 0 && `Có ${b.hinh} hình chỉ xem được trong Excel.`) || "",
        ...(b.bieu_do?.length ? [h("div", { class: "tep-bieu-do", tabindex: "0", role: "region", "aria-label": "Biểu đồ trong trang tính" }, b.bieu_do.map(bieuDo).filter(Boolean))] : []),
        ...(b.trang.length > 1 ? [h("div", { class: "tep-the-trang", role: "group", "aria-label": "Các trang tính" }, b.trang.map((s) => nut(s.ten + (s.an ? " (đang ẩn)" : ""), () => ve(s.ten).catch(baoLoi), { kieu: "nut-chu", "aria-pressed": String(s.ten === b.ten) })))] : []));
      o.querySelectorAll(":scope > :empty").forEach((x) => x.remove());
    }
    if (b.tiep) {
      const them = h("tr", {}, h("td", { colspan: "20" }, nut(`Xem tiếp từ dòng ${b.tiep}`, async (e) => { e.currentTarget.disabled = true; try { await ve(b.ten, b.tiep, than); them.remove(); } catch (x) { baoLoi(x); e.target.disabled = false; } })));
      than.append(them);
    }
  };
  o.classList.add("day-o");
  await ve("");
}

const KIEU_CHU = { d: "strong", n: "em", g: "u", x: "del" };
const trongAnh = (t, ten) => `${phien.goc}/tep/trong?${q(t.duong)}&ten=${encodeURIComponent(ten)}&bo_nao=${encodeURIComponent(phien.boNao)}`;
const veChu = (t, chu) => chu.map(([c, k]) => k === "a" ? h("img", { src: trongAnh(t, c), alt: "Ảnh trong tệp", loading: "lazy" }) : [...k].reduce((trong_, x) => h(KIEU_CHU[x], {}, trong_), c));

async function xemWord(t, o) {
  const w = await lay("/tep/word?" + q(t.duong));
  const khoi = (k) => k.bang ? h("div", { class: "khung-bang", tabindex: "0" }, h("table", {}, k.bang.map((d) => h("tr", {}, d.map((x) => h("td", { colspan: x.gop[0], rowspan: x.gop[1] }, x.khoi.map(khoi)))))))
    : h(k.bac ? "h" + Math.min(6, k.bac + 2) : "p", { class: [k.bac && "de" + k.bac, k.canh && "canh-" + k.canh, k.muc && "w-muc"].filter(Boolean).join(" "), style: k.muc ? `--lui:${k.lui}` : null }, k.muc && h("span", { class: "w-dau" }, k.muc), k.muc ? h("span", {}, veChu(t, k.chu)) : veChu(t, k.chu));
  o.classList.add("van-ban", "tep-word");
  o.append(...w.chu_y.map((c) => h("p", { class: "con-nghi" }, bieu("canh_bao", 16), h("span", {}, c))), ...(w.khoi.length ? w.khoi.map(khoi) : [h("p", { class: "nho" }, "Tài liệu này không có chữ.")]));
}

async function xemSlide(t, o) {
  const s = await lay("/tep/slide?" + q(t.duong));
  const hinh = (x) => h("div", { class: "s-o" + (x.neo ? " neo-" + x.neo : ""), style: `--x:${x.o[0]}%;--y:${x.o[1]}%;--w:${x.o[2]}%;--h:${x.o[3]}%` }, x.anh ? h("img", { src: trongAnh(t, x.anh), alt: "Ảnh trong slide", loading: "lazy" })
    : x.bang ? h("table", {}, x.bang.map((d) => h("tr", {}, d.map((c) => h("td", {}, c))))) : x.doan.map((d) => h("p", { class: [d.canh && "canh-" + d.canh, d.cham && "cham"].filter(Boolean).join(" "), style: `--co:${(d.co / s.rong * 100).toFixed(2)}cqw;--lui:${d.lui || 0}` }, veChu(t, d.chu))));
  o.classList.add("tep-slide");
  o.append(...s.trang.map((g, i) => h("section", { "aria-label": `Slide ${i + 1}` }, h("p", { class: "nho" }, `Slide ${i + 1} trong ${s.trang.length}${g.an ? ", đang ẩn" : ""}`),
    h("div", { class: "s-khung" }, h("div", { class: "s-trang", style: `--ty:${s.ty_le}` }, g.hinh.map(hinh))), g.ghi && h("p", { class: "s-ghi" }, h("strong", {}, "Ghi chú: "), g.ghi))));
}

// Vẽ một tệp vào `o`. Trang xem công khai cũng gọi ở đây.
export const veTep = (t, o, xem = {}) => (doc[t.kieu] || doc.khac)(t, o, xem);

// ---------- khung xem ----------
// kq: { hoiZero, dong, trongNgan, sua, xong, dia, ve }. xong: có nút Xong thay cho Đọc, Sửa, luôn ở chế độ gõ. dia: địa chỉ của tệp sau khi đổi tên. ve: chỗ về sau khi xoá. Trả về { el, duong, trangTinh, doanSua(), thoiBoi(), luuNgay(), roi() }
export function taoXem(t, kq) {
  const ten = h("h2", {}), noi = h("p", { class: "nho tep-noi", role: "status" }), bao_ = h("div"), nutDoi = h("div", { class: "chon-tong tep-doi" });
  const el = h("section", { class: "tep-xem", "aria-label": "Tệp đang xem" });
  let sua = null, dangSua = false, luot = 0, song = true, vao = !kq.trongNgan;
  const xem = { el, trangTinh: "", get duong() { return t.duong; }, doanSua: () => sua && sua.doan(), thoiBoi: () => sua?.thoiBoi(), luuNgay: async () => { await sua?.luu(); }, roi() { song = false; clearInterval(nhip); sua?.roi(); } };

  const suaDuoc = () => t.chu != null && !t.cat;
  const doiCho = (moi) => { if (!moi || moi === t.duong) return; if (kq.trongNgan) { t = { ...t, duong: moi, ten: tenTep(moi) }; ve(); } else location.hash = (kq.dia || diaTrang)(moi); };
  const roiDi = (coLai) => { if (coLai) return napLai(); if (kq.dong) kq.dong(); else location.hash = kq.ve || diaTrang(chaCua(t.duong)); };
  const viec = () => [["tai_ve", "Tải về", diaTai([t.duong])], ...gop.viecTep.map((f) => f(t)), ["thu_lai", "Các bản trước", async () => { await xem.luuNgay(); cacBan(t.duong, napLai); }], ["sua", "Đổi tên", async () => { await xem.luuNgay(); doiTen(t.duong, doiCho); }],
    ["thu_muc", "Chuyển chỗ", async () => { await xem.luuNgay(); chuyenCho([t.duong], doiCho); }], (kq.trongNgan || kq.xong) && ["tep", "Mở ở trang Tệp", () => { location.hash = diaTrang(t.duong); }], ["xoa", "Xoá", async () => { await xem.luuNgay(); boTep([t.duong], roiDi); }]];

  function ve() {
    ten.textContent = kq.xong ? t.ten.replace(/\.md$/i, "") : t.ten; ten.title = t.duong;
    nutDoi.hidden = !suaDuoc() || !!kq.xong;
    nutDoi.replaceChildren(...[["Đọc", false], ["Sửa", true]].map(([chu, v]) => h("label", {}, h("input", { type: "radio", name: "doi" + t.duong, checked: v === dangSua, onchange: async () => { dangSua = v; if (!v) await sua?.luu(); veThan(v); } }), h("span", {}, chu))));
    el.replaceChildren(h("div", { class: "tep-xem-dau" }, ten, nutDoi, kq.xong && nut("Xong", async (e) => { e.currentTarget.disabled = true; await xem.luuNgay(); kq.xong(); }, { bt: "xong", kieu: "nut-xac-nhan" }), kq.hoiZero && nut("Hỏi Zero", () => kq.hoiZero(), { bt: "chat", kieu: "tep-hoi", title: "Hỏi Zero về tệp này" }), !kq.trongNgan && gop.viecTep.map((f) => f(t)).filter((v) => v?.[0] === "chia_se").map(([bt, , lam]) => nut("Chia sẻ", lam, { bt, kieu: "tep-hoi", title: "Chia sẻ tệp này bằng liên kết" })), thucDon("Tuỳ chọn cho tệp này", "ba_cham", viec), kq.dong && nutHinh("dong", "Đóng", kq.dong)), noi, ...gop.dauTep.map((f) => f(t, napLai)).filter(Boolean), bao_, el.querySelector(":scope > .tep-than") || h("div", { class: "tep-than" }));
    veThan(vao);
    vao = false;
  }

  async function veThan(vaoGo) {
    const l = ++luot, moi = h("div", { class: "tep-than" });
    bao_.replaceChildren();
    if (dangSua && suaDuoc()) {
      sua ??= taoSua(t, { noi, bao_, xoaMat: roiDi, doi: (chu, moc) => { Object.assign(t, { chu, moc, co: new Blob([chu]).size, luc: Date.now() / 1000 }); } });
      moi.classList.add("kin"); moi.append(sua.el); thayThan(moi); return sua.hien(vaoGo);
    }
    noi.textContent = `${co(t.co)} · sửa ${ngayGio(t.luc)}` + (t.cat ? " · tệp dài, chỉ hiện phần đầu" : "");
    try {
      const cho = setTimeout(() => { if (l === luot) moi.append(h("p", { class: "nho giua" }, "Đang mở")); if (l === luot) thayThan(moi); }, 250);
      try { await veTep(t, moi, xem); } finally { clearTimeout(cho); }
      moi.querySelector(":scope > .nho.giua")?.remove();
      for (const f of gop.duoiTep) { const e = f(t); if (e) moi.append(e); }
    } catch (e) { moi.replaceChildren(khoiLoi(e, () => veThan()), h("a", { class: "nut", href: diaTai([t.duong]), download: "" }, bieu("tai_ve"), "Tải về")); }
    if (l === luot) thayThan(moi);
  }
  function thayThan(moi) { const cu = el.querySelector(":scope > .tep-than"); if (cu === moi) return; const c = cu.scrollTop; cu.replaceWith(moi); moi.scrollTop = c; }

  async function napLai() {
    try {
      const moi = await lay("/tep/mo?" + q(t.duong));
      if (!song) return;
      t = moi;
      if (sua && suaDuoc()) sua.nhan(t.chu, t.moc); else { sua?.roi(); sua = null; dangSua = false; }
      ve();
    } catch (e) { baoLoi(e); }
  }

  // Zero hay chương trình khác vừa ghi tệp này thì vẽ lại; đang có chữ chưa lưu thì để phần lưu xử lý chỗ lệch.
  const nhip = setInterval(async () => {
    if (!song || document.hidden || !el.isConnected || sua?.ban()) return;
    const truoc = t.moc;
    let r;
    try { r = await lay("/tep/moc?" + q(t.duong)); } catch { return; }
    if (!song || truoc !== t.moc || r.moc === t.moc || sua?.ban()) return;
    if (r.moc) return napLai();
    t.moc = null; bao_.replaceChildren(h("p", { class: "con-nghi" }, bieu("canh_bao", 16), h("span", {}, "Tệp này vừa bị xoá, đổi tên hoặc chuyển đi.")));
  }, 3000);
  if (suaDuoc() && (kq.sua || !t.chu)) dangSua = true; // tệp vừa tạo: vào gõ luôn
  if (suaDuoc() && docNhap(t.duong)) dangSua = true;
  ve();
  return xem;
}

// ---------- sửa ----------
const khoaNhap = (duong) => `zero.nhap-tep.${phien.boNao}.${duong}`;
function docNhap(duong) { try { return JSON.parse(localStorage.getItem(khoaNhap(duong))); } catch { return null; } }

const dangSuaHet = new Set();
export const luuHet = () => Promise.all([...dangSuaHet].map((s) => s.luu()));

function taoSua(t, { noi, bao_, xoaMat, doi }) {
  const laMd = t.kieu === "md", o = h("textarea", { class: laMd ? "" : "mono", spellcheck: "false", "aria-label": "Nội dung " + t.ten, placeholder: laMd ? "Viết ở đây. Tự lưu khi ngừng gõ. Gõ [[ để nối tới ghi chú khác." : "" });
  let moc = t.moc, daLuu = t.chu, hen, dang = null, lech = false, song = true;
  o.value = t.chu;
  const nhap = docNhap(t.duong);
  if (nhap && nhap.chu !== t.chu) { o.value = nhap.chu; moc = nhap.moc; } // lần trước tắt trang khi chưa lưu kịp
  const ghiNhap = () => { try { if (o.value === daLuu) localStorage.removeItem(khoaNhap(t.duong)); else localStorage.setItem(khoaNhap(t.duong), JSON.stringify({ chu: o.value, moc })); } catch { /* hết chỗ nháp thì vẫn còn bản tự lưu */ } };
  const noiRa = (chu) => { if (song) noi.textContent = chu; };

  async function luu(ep) {
    clearTimeout(hen);
    if (dang) { await dang; return luu(ep); }
    if (lech && !ep || o.value === daLuu && !ep) return;
    const chu = o.value;
    noiRa("Đang lưu");
    dang = goi("PUT", "/tep/chu", { duong: t.duong, chu, moc: ep ? null : moc }).then((r) => {
      moc = r.moc; daLuu = chu; lech = false; bao_.replaceChildren(); doi(chu, moc); ghiNhap(); noiRa("Đã lưu " + ngayGio(Date.now()));
    }, (e) => {
      if (e.du?.kia) return hienLech(e.du.kia);
      noiRa("Chưa lưu được. Chữ vẫn giữ ở máy này."); bao_.replaceChildren(khoiLoi(e, e.ma === 409 ? null : () => luu())); // bị từ chối thì thử lại cũng vậy, chữ vẫn nằm trong ô
      if (song && !e.ma) hen = setTimeout(luu, 5000); // mất mạng thì tự thử lại
    });
    await dang; dang = null;
    if (!lech && o.value !== daLuu && song) hen = setTimeout(luu, 900);
  }

  function hienLech(kia) {
    lech = true; noiRa("Đang tạm ngừng lưu");
    const con = kia.moc != null;
    const lay_ = async () => {
      try {
        await goi("POST", "/tep/ban", { duong: t.duong, chu: o.value });
        o.value = daLuu = kia.chu; moc = kia.moc; lech = false; bao_.replaceChildren(); doi(kia.chu, kia.moc); ghiNhap();
        noiRa("Đang dùng bản kia"); bao(`Phần của ${anh()} nằm trong Các bản trước.`);
      } catch (e) { baoLoi(e); }
    };
    bao_.replaceChildren(h("div", { class: "con-nghi tep-lech", role: "alert" }, bieu("canh_bao", 16), h("div", {}, h("p", {}, con ? "Tệp này vừa được sửa ở nơi khác. Chọn bản nào thì bản còn lại vẫn nằm trong Các bản trước." : "Tệp này vừa bị xoá, đổi tên hoặc chuyển đi."),
      h("div", { class: "hang" }, nut(con ? "Giữ bản của tôi" : "Ghi lại vào chỗ cũ", () => luu(true)), con ? nut("Lấy bản kia", lay_) : nut("Bỏ phần đang gõ", () => { daLuu = o.value; ghiNhap(); xoaMat(); }), con && nut("Xem bản kia", () => hop("Bản ở nơi khác", h("pre", { class: "tep-tho" }, kia.chu || "(trống)")), { kieu: "nut-chu" })))));
  }

  // Ghi qua lệnh của trình duyệt để Ctrl + Z vẫn lùi được
  const thayChu = (tu, den, chu, a = tu + chu.length, b = a) => { o.focus(); o.setSelectionRange(tu, den); if (!(chu ? document.execCommand("insertText", false, chu) : tu === den || document.execCommand("delete"))) { o.setRangeText(chu); o.dispatchEvent(new Event("input")); } o.setSelectionRange(a, b); };
  const boc = (dau, mau) => () => {
    const [a, b] = [o.selectionStart, o.selectionEnd], n = dau.length, trong = o.value.slice(a, b) || mau;
    if (o.value.slice(a - n, a) === dau && o.value.slice(b, b + n) === dau) return thayChu(a - n, b + n, trong, a - n, a - n + trong.length);
    thayChu(a, b, dau + trong + dau, a + n, a + n + trong.length);
  };
  const DAU = /^(\s*)(#{1,6} |[-*+] \[[ xX]\] |[-*+] |\d+[.)] |> )?/;
  const dauDong = (mau) => () => { // thêm dấu đầu các dòng đang chọn, bấm lần nữa thì bỏ
    const a = o.value.lastIndexOf("\n", o.selectionStart - 1) + 1, z = o.value.indexOf("\n", o.selectionEnd), b = z < 0 ? o.value.length : z;
    const dong = o.value.slice(a, b).split("\n"), dat = (i) => (mau === "1. " ? `${i + 1}. ` : mau), bo = dong.every((d, i) => (DAU.exec(d)[2] || "") === dat(i));
    const moi = dong.map((d, i) => d.replace(DAU, (_, lui) => lui + (bo ? "" : dat(i)))).join("\n");
    thayChu(a, b, moi, dong.length > 1 ? a : a + moi.length, a + moi.length);
  };
  async function chenAnh(ds) {
    for (const f of ds) {
      const goc = chaCua(t.duong), ten = f.name && f.name !== "image.png" ? f.name : `anh-${Date.now()}.png`;
      noiRa("Đang tải ảnh lên");
      try {
        const r = await fetch(`/api/tep/len?${q((goc ? goc + "/" : "") + "anh/" + ten)}`, { method: "PUT", headers: { "X-Bo-Nao": phien.boNao }, body: f }), d = await r.json();
        if (!r.ok) throw d;
        const trong = d.duong.slice(goc ? goc.length + 1 : 0);
        thayChu(o.selectionStart, o.selectionEnd, `![${tenTep(trong).replace(/\.\w+$/, "").replace(/[[\]]/g, "")}](<${trong}>)`);
      } catch (e) { baoLoi(e.loi ? e : { loi: "Không tải được ảnh lên.", cach_sua: "Thử lại." }); }
    }
  }
  const chon = h("input", { type: "file", accept: "image/*", multiple: true, class: "an-mat", tabindex: "-1", "aria-hidden": "true", onchange: () => { chenAnh([...chon.files]); chon.value = ""; } });
  const lienKet = () => { const a = o.selectionStart, chu = o.value.slice(a, o.selectionEnd) || "tên liên kết"; thayChu(a, o.selectionEnd, `[${chu}](https://)`, a + chu.length + 3, a + chu.length + 11); };
  const goiTen = laMd && goiYTen(o, tenTep(t.duong).replace(/\.md$/i, ""), thayChu);
  const thanh = laMd && h("div", { class: "tep-cong-cu", role: "toolbar", "aria-label": "Định dạng" }, [["tieu_de", "Tiêu đề", dauDong("## ")], ["dam", "Đậm", boc("**", "chữ đậm")], ["nghieng", "Nghiêng", boc("*", "chữ nghiêng")], ["ds", "Danh sách", dauDong("- ")], ["ds_so", "Danh sách đánh số", dauDong("1. ")],
    ["tick", "Việc cần làm", dauDong("- [ ] ")], ["trich", "Trích dẫn", dauDong("> ")], ["wiki", "Nối tới ghi chú khác", goiTen.mo], ["lien_ket", "Liên kết tới trang web", lienKet], ["anh", "Chèn ảnh", () => chon.click()]].map(([b, ten, lam]) => nutHinh(b, ten, lam, { onmousedown: (e) => e.preventDefault() })), chon); // giữ con trỏ và bàn phím điện thoại

  o.addEventListener("input", () => { ghiNhap(); if (lech) return; noiRa("Đang gõ"); clearTimeout(hen); hen = setTimeout(luu, 900); });
  o.addEventListener("select", () => document.dispatchEvent(new Event("tep-boi")));
  if (laMd) {
    let keMuc = null; // xuống dòng trong danh sách thì sang mục kế, mục trống thì thôi danh sách
    o.addEventListener("beforeinput", (e) => {
      keMuc = null;
      if (e.inputType !== "insertLineBreak" || e.isComposing || o.selectionStart !== o.selectionEnd) return;
      const a = o.selectionStart, dau = o.value.lastIndexOf("\n", a - 1) + 1, m = /^(\s*)([-*+] (?:\[[ xX]\] )?|(\d+)([.)]) |> )/.exec(o.value.slice(dau, a));
      if (!m) return;
      const tiep = m[1] + (m[3] ? `${+m[3] + 1}${m[4]} ` : m[2].replace(/\[[xX]\]/, "[ ]"));
      keMuc = dau + m[0].length === a ? [dau, a + 1, ""] : [a + 1, a + 1, tiep];
    });
    o.addEventListener("input", () => { if (keMuc) { const k = keMuc; keMuc = null; thayChu(...k); } });
    o.addEventListener("keydown", (e) => { const k = (e.ctrlKey || e.metaKey) && !e.altKey && { b: boc("**", "chữ đậm"), i: boc("*", "chữ nghiêng") }[e.key.toLowerCase()]; if (k) { e.preventDefault(); k(); } });
    const anhCua = (ds) => [...ds].filter((f) => laAnh(f.name));
    o.addEventListener("paste", (e) => { const ds = anhCua(e.clipboardData.files); if (ds.length && !e.clipboardData.getData("text/plain")) { e.preventDefault(); chenAnh(ds); } });
    o.addEventListener("dragover", (e) => { if (e.dataTransfer.types.includes("Files")) e.preventDefault(); });
    o.addEventListener("drop", (e) => { if (e.dataTransfer.files.length) { e.preventDefault(); e.stopPropagation(); chenAnh(anhCua(e.dataTransfer.files)); } });
  }
  o.addEventListener("keydown", (e) => { if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "s") { e.preventDefault(); luu(); } });
  const anDi = () => { if (document.hidden) luu(); };
  document.addEventListener("visibilitychange", anDi);
  // iPhone không co trang khi bàn phím hiện: tự chừa chỗ để thanh định dạng nằm trên bàn phím
  const vung = window.visualViewport, chua = () => el.style.setProperty("--ban-phim", Math.max(0, innerHeight - vung.height - vung.offsetTop) + "px");
  vung?.addEventListener("resize", chua);

  const el = h("div", { class: "tep-sua" }, o, goiTen && goiTen.el, thanh);
  const ra = {
    el, luu, ban: () => o.value !== daLuu || !!dang, doan: () => (o.isConnected ? o.value.slice(o.selectionStart, o.selectionEnd) : null),
    nhan(chu, m) { const [a, b, c] = [o.selectionStart, o.selectionEnd, o.scrollTop]; if (o.value !== chu) { o.value = chu; o.setSelectionRange(a, b); o.scrollTop = c; } daLuu = chu; moc = m; ghiNhap(); },
    hien(vaoGo) { noiRa(o.value === daLuu ? "Tự lưu khi ngừng gõ" : "Có phần chưa lưu"); if (o.value !== daLuu) luu(); if (vaoGo && !matchMedia("(hover: none)").matches) setTimeout(() => o.focus()); },
    thoiBoi: () => o.setSelectionRange(o.selectionEnd, o.selectionEnd),
    roi() { luu().finally(() => dangSuaHet.delete(ra)); song = false; document.removeEventListener("visibilitychange", anDi); vung?.removeEventListener("resize", chua); },
  };
  dangSuaHet.add(ra);
  return ra;
}
// Gõ `[[` thì hiện tên các ghi chú, lọc theo chữ gõ tiếp. Bảng nằm sát trên thanh định dạng nên trên điện thoại không bị bàn phím che.
function goiYTen(o, tenNay, thayChu) {
  const ul = h("ul", { class: "tep-goi-ten", role: "listbox", "aria-label": "Nối tới ghi chú", hidden: true });
  let ds = null, thay = [], chon = 0, bo = -1; // bo: chỗ `[[` người dùng đã bấm Esc
  const cho = () => { const a = o.selectionStart; if (a !== o.selectionEnd) return null; const m = /\[\[([^[\]\n|#]*)$/.exec(o.value.slice(0, a)); return m && { tu: a - m[1].length, den: a, chu: m[1] }; };
  const dong = () => { ul.hidden = true; ul.replaceChildren(); };
  const dat = (ten) => { const c = cho(); if (!c) return dong(); const du = o.value.startsWith("]]", c.den) ? 2 : 0; dong(); thayChu(c.tu, c.den + du, ten + "]]"); };
  const danhDau = () => [...ul.children].forEach((li, i) => { li.setAttribute("aria-selected", String(i === chon)); if (i === chon) li.scrollIntoView({ block: "nearest" }); });
  async function xem() {
    const c = cho();
    if (!c || c.tu === bo) return dong();
    if (!ds) { ds = []; try { ds = (await lay("/tep/tim?q=.md")).thay.map((t) => tenTep(t.duong).replace(/\.md$/i, "")); } catch { ds = null; return; } return xem(); }
    const tim = thuong(c.chu.trim()), la = (t) => thuong(t).startsWith(tim);
    thay = ds.filter((t) => t !== tenNay && thuong(t).includes(tim)).sort((a, b) => la(b) - la(a)).slice(0, 20);
    if (tim && !thay.some((t) => thuong(t) === tim)) thay.push(c.chu.trim());
    chon = 0;
    ul.hidden = !thay.length;
    ul.replaceChildren(...thay.map((t) => h("li", { role: "option", onmousedown: (e) => e.preventDefault(), onclick: () => dat(t) }, bieu(ds.includes(t) ? "wiki" : "them", 16), h("span", {}, t), !ds.includes(t) && h("span", { class: "nho" }, "chưa có, tạo sau"))));
    danhDau();
  }
  o.addEventListener("input", () => { if (!cho()) bo = -1; xem(); });
  o.addEventListener("click", xem);
  o.addEventListener("blur", dong);
  o.addEventListener("keydown", (e) => {
    if (ul.hidden || e.isComposing) return;
    const d = { ArrowDown: 1, ArrowUp: -1 }[e.key];
    if (d) { chon = (chon + d + thay.length) % thay.length; danhDau(); }
    else if (e.key === "Enter" || e.key === "Tab") dat(thay[chon]);
    else if (e.key === "Escape") { bo = cho()?.tu ?? -1; dong(); } else return;
    e.preventDefault(); e.stopImmediatePropagation();
  });
  return { el: ul, mo: () => { const a = o.selectionStart, chu = o.value.slice(a, o.selectionEnd).replace(/[[\]\n|#]/g, ""); bo = -1; thayChu(a, o.selectionEnd, "[[" + chu); xem(); } };
}
