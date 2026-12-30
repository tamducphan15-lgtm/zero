// Trang Kho Zero: lấy kỹ năng, ứng dụng từ GitHub (xem trước, chọn, ghim), xem bản mới khác gì, gỡ, và mấy kho nên dùng. Chỉ Chủ.
import { h, bieu, nut, nutHinh, NET, khoiLoi, bieuMau, oNhap, bao, baoLoi, hop, thuong, khungDs, conTrong } from "../dom.js";
import { goi, lay } from "../goi.js";
import { veVao } from "../markdown.js";
import { bam, chonGoi, dieuCanBiet, mo, motCau } from "./ky_nang.js";
import { anh, Anh } from "../xung-ho.js";
import { ngayGio } from "../ngay-gio.js";

const ngan = (ban) => ban.slice(0, 7), giayPhep = (ds) => { // [""] là cả kho không ghi; có "" lẫn tên khác là vài mục không ghi
  const co = ds.filter(Boolean), thieu = ds.includes("");
  return [co.length && `Giấy phép ${co.join(", ")}.`, thieu && `${co.length ? "Có mục" : "Kho"} không ghi giấy phép, đọc kỹ trước khi dùng cho việc kinh doanh.`].filter(Boolean).join(" ");
};
// Hình ở thẻ, ngoài các nét đã có ở dom.js (cũng của bộ Lucide)
NET.loa_goi = "m3 11 18-5v12L3 14v-3ZM11.6 16.8a3 3 0 1 1-5.8-1.6";
NET.anh = "M5 3h14a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2ZM11 9a2 2 0 1 1-4 0 2 2 0 0 1 4 0ZM21 15l-3.086-3.086a2 2 0 0 0-2.828 0L6 21";
NET.may_tinh_tay = "M6 2h12a2 2 0 0 1 2 2v16a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2ZM8 6h8M16 14v4M16 10h.01M12 10h.01M8 10h.01M12 14h.01M8 14h.01M12 18h.01M8 18h.01";
NET.bang_mau = "M12 2C6.5 2 2 6.5 2 12s4.5 10 10 10c.926 0 1.648-.746 1.648-1.688 0-.437-.18-.835-.437-1.125-.29-.289-.438-.652-.438-1.125a1.64 1.64 0 0 1 1.668-1.668h1.996c3.051 0 5.555-2.503 5.555-5.554C21.965 6.012 17.461 2 12 2ZM13.5 6.5h.01M17.5 10.5h.01M8.5 7.5h.01M6.5 12.5h.01";
const hinhBo = (g, co) => h("span", { class: "kz-hinh", "aria-hidden": "true" }, bieu(NET[g.hinh] ? g.hinh : "kho_zero", co));
const boSan = (k) => ({ ...k, ma: k.duong, da: k.da_co, san: true }); // kỹ năng có sẵn trong Zero cũng là một thẻ như các bộ
const soBai = (g) => g.da ? h("small", { class: "kz-da" }, bieu("xong", 14), g.chon ? `Đã thêm ${g.da} bài` : "Đã thêm") : h("small", {}, !g.chon ? "1 bài, có sẵn trong Zero" : !g.tong ? `${g.chon.length} bài nên lấy` : g.tong > g.chon.length ? `${g.tong} bài, nên lấy ${g.chon.length}` : `${g.tong} bài`);
const TRANG = "#/kho-zero", noi = (ma) => TRANG + "/" + encodeURIComponent(ma);
const kyNang = (ma) => "#/ky-nang/" + encodeURIComponent(ma);

function khoiKhac(dong) { // từng dòng thêm, bớt
  return h("pre", { class: "kz-khac" }, dong.map((d) => h("span", { class: d[0] === "+" ? "them" : d[0] === "-" ? "bot" : d.startsWith("@@") ? "moc" : "" }, d.startsWith("@@") ? "..." : d || " ", "\n")));
}

const TAT_CA = "", DANG_DUNG = "dang-dung", CO_SAN = "co-san", LAP_TRINH = "Lập trình"; // các dòng lọc còn lại mang tên nhóm

async function veKho(goc) {
  let r, loc = TAT_CA;
  const than = h("div", { class: "ds-the" });
  const oTim = h("input", { type: "search", placeholder: "Tìm trong kho", "aria-label": "Tìm trong kho", oninput: () => khung.chon(TAT_CA) });
  const khung = khungDs({ nhan: "Lọc kho", tim: oTim, nut: nut("Thêm từ GitHub", moDan, { bt: "them" }), doi: (ma) => { loc = ma; if (ma) oTim.value = ""; if (r) bay(); } });
  goc.append(khung.el); khung.ds.append(than);
  function moDan() {
    const o = h("input", { type: "text", required: true, placeholder: "https://github.com/ten/kho", autocapitalize: "off", spellcheck: "false" });
    const d = hop("Thêm từ GitHub", bieuMau([oNhap("Địa chỉ GitHub của một bộ kỹ năng", o, `Zero tải về cho ${anh()} xem, chọn xong mới thêm.`)], "Xem", async () => { d.close(); location.hash = noi(o.value.trim()); }));
    o.focus();
  }

  async function xemMoi(g) {
    const r = await lay(`/kho-zero/${g.ma}/khac`);
    const muc = r.muc.map((m) => h("section", { class: "khoi kz-muc" }, m.mat ? h("h3", {}, m.ten) : h("label", { class: "o-chon" }, h("input", { type: "checkbox", value: m.ma, checked: !m.da_sua, "aria-label": "Cập nhật " + m.ten }), h("h3", {}, m.ten)), m.mat ? h("p", {}, `Kho không còn mục này nữa. Bản ${anh()} đang giữ vẫn dùng được như cũ.`) : [
      m.da_sua && h("p", { class: "con-nghi" }, bieu("canh_bao", 16), `${Anh()} đã sửa bản đang dùng. Cập nhật thì chỗ sửa mất, bản cũ vẫn lấy lại được ở mục Bản trước.`),
      m.them.kich_ban?.length > 0 && h("p", {}, "Có thêm kịch bản chạy trên máy: ", m.them.kich_ban.join(", ")), m.them.lenh?.length > 0 && h("p", {}, "Bảo chạy thêm lệnh: ", m.them.lenh.join("; ")), m.them.ra_ngoai?.length > 0 && h("p", {}, "Nhắc thêm địa chỉ ngoài: ", m.them.ra_ngoai.join(", ")),
      m.chu.length > 0 && khoiKhac(m.chu), m.tep.map((t) => t.chu.length ? mo(`${t.kieu} ${t.duong}`, khoiKhac(t.chu)) : h("p", { class: "nho" }, `${t.kieu} ${t.duong}`)),
      m.loai === "ung_dung" && h("p", { class: "nho" }, `Cập nhật xong ứng dụng này sẽ tắt, ${anh()} xem lại rồi bật.`)]));
    const d = hop(`${g.repo} có gì mới`, h("p", { class: "nho" }, "Mục nào có dấu chọn thì được cập nhật."), h("div", { class: "khoi kz-moi" }, muc), h("div", { class: "hang cuoi" }, nut("Cập nhật", bam(async () => {
      const chon = [...d.querySelectorAll("input:checked")].map((x) => x.value);
      if (!chon.length) return bao("Chưa chọn mục nào.");
      await goi("POST", `/kho-zero/${g.ma}/cap-nhat`, { ban: r.ban, muc: chon });
      d.close(); await nap(); bao("Đã cập nhật. Bản trước vẫn còn ở trang của từng kỹ năng.");
    }), { kieu: "nut-xac-nhan", disabled: !r.muc.some((m) => m.doi) })));
  }

  async function xemGo(g) {
    const r = await lay(`/kho-zero/${g.ma}/go`);
    const d = hop("Gỡ " + g.repo, h("p", {}, "Những thứ này sẽ không còn dùng được:"), h("ul", { class: "kz-go" }, r.muc.map((m) => h("li", {}, h("strong", {}, m.ten), m.loai === "ky_nang"
      ? h("span", { class: "nho" }, ` ${m.dung ? `Đã dùng ${m.dung} lần.` : "Chưa dùng lần nào."}${m.da_sua ? ` Có chỗ ${anh()} đã sửa.` : ""} Lấy lại được trong 30 ngày ở trang Kỹ năng.`)
      : h("span", { class: "nho" }, ` Ứng dụng${m.bat ? ", đang bật" : ""}. ${m.khoa ? "Mất cả khoá và lần đăng nhập đã lưu, không lấy lại được." : "Muốn dùng lại thì thêm từ đầu."}`)))),
      h("div", { class: "hang cuoi" }, nut("Gỡ hết", bam(async () => { await goi("DELETE", "/kho-zero/" + g.ma); d.close(); await nap(); bao("Đã gỡ."); }), { kieu: "nut-nguy" })));
  }

  const theNguon = (g) => h("article", { class: "the-kinh khoi" }, h("div", {}, g.moi && h("span", { class: "huy cho" }, "Có bản mới"), h("h2", {}, h("a", { href: "https://github.com/" + g.repo, target: "_blank", rel: "noopener" }, g.repo)),
    h("p", { class: "nho" }, g.ghim ? "Ghim đúng một bản, không theo bản mới." : g.xem_luc ? `Xem bản mới lần cuối ${ngayGio(g.xem_luc)}.` : "")),
  h("ul", { class: "kn-rac" }, g.muc.map((m) => h("li", {}, h("a", { href: m.loai === "ky_nang" ? kyNang(m.ma) : "#/ung-dung" }, m.ten), m.loai === "ung_dung" && h("span", { class: "nho" }, "Ứng dụng")))),
  mo("Bản đang giữ và giấy phép", h("ul", { class: "kn-rac nho" }, g.muc.map((m) => h("li", {}, h("span", {}, m.ten), h("span", {}, `Bản ${ngan(m.ban)}, ${m.giay_phep || "không ghi giấy phép"}`))))),
  h("div", { class: "hang" }, g.moi ? nut("Xem khác gì", bam(() => xemMoi(g)), { kieu: "nut-xac-nhan" }) : !g.ghim && nut("Xem có bản mới không", bam(async () => { const r = await goi("POST", `/kho-zero/${g.ma}/kiem`); await nap(); if (!r.moi) bao(`Những thứ ${anh()} đang giữ vẫn là bản mới nhất.`); }), { bt: "thu_lai" }),
    nut("Gỡ", bam(() => xemGo(g)), { bt: "xoa", kieu: "nut-nguy" })));

  async function nap() {
    try { r = await lay("/kho-zero"); } catch (e) { than.replaceChildren(khoiLoi(e, nap)); return; }
    if (loc === DANG_DUNG && !r.nguon.length) khung.sang(loc = TAT_CA);
    bay();
  }
  // Bộ có đúng một bài thì thêm được ngay ở thẻ, khỏi mở ra chọn
  const motBai = (g) => g.san || g.tong === 1;
  const themNgay = (g) => { const b = nutHinh("them", "Thêm " + g.ten, async () => {
    b.disabled = true; b.replaceChildren(h("span", { class: "xoay" }));
    try {
      if (g.san) await goi("POST", "/kho-zero/san/" + g.ma);
      else { const x = await goi("POST", "/kho-zero/xem", { dia_chi: g.dia_chi }); await goi("POST", "/kho-zero/xem/" + x.cho, { ky_nang: x.ky_nang.map((k) => k.duong), ung_dung: [] }); }
      await nap(); than.querySelector(`[data-bo="${CSS.escape(g.ma)}"] a`)?.focus({ preventScroll: true });
    } catch (e) { b.disabled = false; b.replaceChildren(bieu("them")); baoLoi(e); }
  }, { class: "kz-them" }); return b; };
  const the = (g) => h("li", { "data-bo": g.ma }, motBai(g) && !g.da && themNgay(g), h("a", { class: "the-kinh bam-duoc kz-the", href: noi(g.ma) }, hinhBo(g, 22), h("span", { class: "kz-chu" }, h("strong", {}, g.ten), h("span", { class: "kz-ta" }, g.mo_ta.length > 100 ? motCau(g.mo_ta, 90) : g.mo_ta), soBai(g))));
  const luoi = (ds) => h("ul", { class: "kz-luoi" }, ds.map(the));
  const phan = (ten, ds) => ds.length > 0 && h("section", { class: "kz-phan", "aria-label": ten }, h("h2", {}, ten), luoi(ds));
  function bay() {
    const bo = [...r.san.map(boSan), ...r.goi_y], cacNhom = [...new Set(r.goi_y.map((g) => g.nhom))].sort((a, b) => (a === LAP_TRINH) - (b === LAP_TRINH)), q = thuong(oTim.value.trim()), khop = (...chu) => thuong(chu.join(" ")).includes(q);
    khung.datLoc([{ ma: TAT_CA, ten: "Tất cả", bt: "luoi", so: bo.length }, { ma: DANG_DUNG, ten: "Đã thêm", bt: "xong", so: r.nguon.length }, { ma: CO_SAN, ten: "Có sẵn trong Zero", bt: "kho_zero", so: r.san.length }, ...cacNhom.map((n, i) => ({ ma: n, ten: n, so: r.goi_y.filter((g) => g.nhom === n).length, nhom: !i && "Bộ nên có" }))]);
    const nguon = loc === DANG_DUNG || q ? r.nguon.filter((g) => khop(g.repo, ...g.muc.map((m) => m.ten))) : [];
    const ds = bo.filter((g) => (loc === TAT_CA || loc === (g.san ? CO_SAN : g.nhom)) && khop(g.ten, g.nhom || "", g.mo_ta, g.ke_them || "", g.khi_nao || "", ...(g.chon || [])));
    than.replaceChildren(...[...nguon.map(theNguon),
      ...(loc === TAT_CA && !q ? [...r.nguon.filter((g) => g.moi).map((g) => h("div", { class: "con-nghi kz-co-moi" }, h("span", {}, h("strong", {}, g.repo), " có bản mới."), nut("Xem khác gì", bam(() => xemMoi(g)), { kieu: "nut-chu" }))),
        phan("Hợp với tiệm mình", ds.filter((g) => g.hop)), phan("Khi cần việc riêng", ds.filter((g) => !g.hop && g.nhom !== LAP_TRINH)), phan("Cho người lập trình", ds.filter((g) => !g.hop && g.nhom === LAP_TRINH))] : [ds.length > 0 && luoi(ds)]),
      !nguon.length && !ds.length && conTrong(loc === DANG_DUNG ? "Chưa lấy bộ nào từ GitHub." : "Không có bộ nào khớp.")].filter(Boolean));
  }
  await nap();
}

// ---------- xem một bộ: trong kho, có sẵn trong Zero, hay địa chỉ GitHub vừa dán ----------
async function veXem(goc, ma) {
  const el = h("div", { class: "ds-the" });
  goc.append(el);
  let r;
  try { r = await lay("/kho-zero"); } catch (e) { el.replaceChildren(khoiLoi(e)); return; }
  const san = r.san.map(boSan).find((k) => k.ma === ma), g = san || r.goi_y.find((k) => k.ma === ma) || { ten: ma.replace(/^https?:\/\/(www\.)?github\.com\//i, "").split("/").slice(0, 2).join("/"), dia_chi: ma, dan: true };
  const chiTiet = h("p", { class: "nho" }), dau = h("header", { class: "kz-dau" }, hinhBo(g, 26), h("div", { class: "kn-noi" }, h("h1", {}, g.ten), !g.dan && h("p", { class: "kn-ta" }, san ? san.khi_nao : [g.mo_ta, g.ke_them].filter(Boolean).join(" ")), chiTiet));
  const nguonGoc = (them) => chiTiet.replaceChildren(...[[g.cua && `Của ${g.cua}`, them || (g.giay_phep && `giấy phép ${g.giay_phep}.`)].filter(Boolean).join(", ")], " ", h("a", { href: /^https?:/.test(g.dia_chi) ? g.dia_chi : "https://github.com/" + g.dia_chi, target: "_blank", rel: "noopener" }, "Xem trên GitHub"));
  const luuY = g.luu_y && h("p", { class: "con-nghi kz-luu-y" }, bieu("thong_tin", 16), g.luu_y), than = h("div", { class: "khoi" });
  el.replaceChildren(...[dau, luuY, than].filter(Boolean));
  const veKhoLai = () => { location.hash = TRANG; };

  if (san) {
    const bai = h("div", { class: "van-ban" });
    veVao(bai, san.chu); chiTiet.replaceChildren("Có sẵn trong Zero, không cần tải.");
    than.append(...[h("div", { class: "hang" }, san.da ? h("span", { class: "kz-da" }, bieu("xong", 16), "Đã thêm") : nut("Thêm", bam(async () => { await goi("POST", "/kho-zero/san/" + ma); bao("Đã thêm."); veKhoLai(); }), { bt: "them", kieu: "nut-xac-nhan" })), dieuCanBiet(san), mo("Xem bài", bai, san.tep.length > 0 && h("p", { class: "nho" }, `Kèm ${san.tep.length} tệp: ${san.tep.map((t) => t[0]).join(", ")}`))].filter(Boolean));
    return;
  }
  nguonGoc();
  than.append(h("p", { class: "nho", role: "status" }, h("span", { class: "xoay" }), "Đang tải danh sách bài"));
  try {
    const x = await goi("POST", "/kho-zero/xem", { dia_chi: g.dia_chi }), doi = h("p", { class: "nho", role: "status" }, h("span", { class: "xoay" }), "Đang tóm tắt bằng tiếng Việt. Chọn trước cũng được.");
    x.tom_tat = lay("/kho-zero/xem/" + x.cho);
    x.tom_tat.catch(() => {}).then(() => doi.remove());
    nguonGoc(`${x.ky_nang.length} bài. ${g.dan ? `Bản ${ngan(x.ban)}. ` : ""}${giayPhep(x.giay_phep)}`);
    than.replaceChildren(...[x.ky_nang.length > 0 && doi, chonGoi(x, async (ky, ung) => {
      const d = await goi("POST", "/kho-zero/xem/" + x.cho, { ky_nang: ky, ung_dung: ung });
      bao("Đã thêm." + (d.ung_dung ? " Ứng dụng đang tắt, xem rồi bật ở trang Ứng dụng." : "") + (d.co_san.length ? ` ${d.co_san.join(", ")} đã nối từ trước nên giữ nguyên.` : ""));
      veKhoLai();
    }, veKhoLai)].filter(Boolean));
  } catch (e) { if (g.dan) chiTiet.replaceChildren(); than.replaceChildren(khoiLoi(e)); }
}

const ve = (goc, con) => con ? veXem(goc, decodeURIComponent(con)) : veKho(goc);
export const trang = [{ chiCu: () => "#/ky-nang", ma: "kho-zero", ten: "Kho Zero", bt: "kho_zero", trong: "ky-nang", thu: 9, chiChu: true, cach: ["Bấm một bộ để xem trong đó có bài gì.", "Chọn bài cần, bấm Thêm. Zero giữ đúng bản đó cho tới khi anh chị bấm cập nhật."], ta: "Kỹ năng người khác viết sẵn. Xem trước, chọn cái cần rồi thêm, dùng được ngay.", ve }];
