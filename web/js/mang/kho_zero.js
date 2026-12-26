// Trang Kho Zero: lấy kỹ năng, ứng dụng từ GitHub (xem trước, chọn, ghim), xem bản mới khác gì, gỡ, và mấy kho nên dùng. Chỉ Chủ.
import { h, bieu, nut, khoiLoi, bieuMau, oNhap, bao, hop, thuong, khungDs, conTrong } from "../dom.js";
import { goi, lay } from "../goi.js";
import { bam, chonGoi, mo } from "./ky_nang.js";
import { anh, Anh } from "../xung-ho.js";
import { ngayGio } from "../ngay-gio.js";

const ngan = (ban) => ban.slice(0, 7), giayPhep = (ds) => { // [""] là cả kho không ghi; có "" lẫn tên khác là vài mục không ghi
  const co = ds.filter(Boolean), thieu = ds.includes("");
  return [co.length && `Giấy phép ${co.join(", ")}.`, thieu && `${co.length ? "Có mục" : "Kho"} không ghi giấy phép, đọc kỹ trước khi dùng cho việc kinh doanh.`].filter(Boolean).join(" ");
};
const CUA = { anthropics: "Anthropic, hãng làm ra Claude", coreyhaines31: "Corey Haines", trussary: "Trussary", obsidianmd: "Obsidian", mattpocock: "Matt Pocock", obra: "Jesse Vincent", addyosmani: "Addy Osmani" };
const kyNang = (ma) => "#/ky-nang/" + encodeURIComponent(ma);

function khoiKhac(dong) { // từng dòng thêm, bớt
  return h("pre", { class: "kz-khac" }, dong.map((d) => h("span", { class: d[0] === "+" ? "them" : d[0] === "-" ? "bot" : d.startsWith("@@") ? "moc" : "" }, d.startsWith("@@") ? "..." : d || " ", "\n")));
}

const TAT_CA = "", DANG_DUNG = "dang-dung", CO_SAN = "co-san", HINH = { "Văn phòng": "tep", "Số liệu": "do_luong", "Bán hàng": "cua_hang", "Viết": "sua", "Kinh doanh": "lam_viec", "Thiết kế": "sang", "Lập trình": "ma_nguon" }; // các dòng lọc còn lại mang tên nhóm

async function ve(goc) {
  let r, loc = TAT_CA;
  const oPhu = h("div"), than = h("div", { class: "ds-the" });
  const oTim = h("input", { type: "search", placeholder: "Tìm trong kho", "aria-label": "Tìm trong kho", oninput: () => khung.chon(TAT_CA) });
  const khung = khungDs({ nhan: "Lọc kho", tim: oTim, nut: nut("Thêm từ GitHub", moDan, { bt: "them" }), doi: (ma) => { loc = ma; if (ma) oTim.value = ""; if (r) bay(); } });
  goc.append(khung.el); khung.ds.append(oPhu, than);
  function moDan() {
    const o = h("input", { type: "text", required: true, placeholder: "https://github.com/ten/kho", autocapitalize: "off", spellcheck: "false" });
    const d = hop("Thêm từ GitHub", bieuMau([oNhap("Địa chỉ GitHub của một bộ kỹ năng", o, `Zero tải về cho ${anh()} xem, chọn xong mới thêm.`)], "Xem", async () => { d.close(); xem(o.value.trim()); }));
    o.focus();
  }
  const dong = () => oPhu.replaceChildren();

  async function xem(diaChi) {
    oPhu.replaceChildren(h("p", { class: "nho", role: "status" }, h("span", { class: "xoay" }), "Đang tải và đọc"));
    oPhu.scrollIntoView({ block: "nearest" });
    try {
      const r = await goi("POST", "/kho-zero/xem", { dia_chi: diaChi }), doi = h("p", { class: "nho", role: "status" }, h("span", { class: "xoay" }), "Đang tóm tắt bằng tiếng Việt. Chọn trước cũng được.");
      r.tom_tat = lay("/kho-zero/xem/" + r.cho);
      r.tom_tat.catch(() => {}).then(() => doi.remove());
      oPhu.replaceChildren(h("section", { class: "the-kinh khoi", "aria-label": "Xem trước" }, h("div", {}, h("h2", {}, r.repo), h("p", { class: "nho" }, `Bản ${ngan(r.ban)}. ` + giayPhep(r.giay_phep))), r.ky_nang.length > 0 && doi,
        chonGoi(r, async (ky, ung) => {
          const d = await goi("POST", "/kho-zero/xem/" + r.cho, { ky_nang: ky, ung_dung: ung });
          dong(); await nap();
          bao("Đã thêm." + (d.ung_dung ? " Ứng dụng đang tắt, xem rồi bật ở trang Ứng dụng." : "") + (d.co_san.length ? ` ${d.co_san.join(", ")} đã nối từ trước nên giữ nguyên.` : ""));
        }, dong)));
    } catch (e) { oPhu.replaceChildren(khoiLoi(e)); }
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
  h("ul", { class: "kn-rac" }, g.muc.map((m) => h("li", {}, h("a", { href: m.loai === "ky_nang" ? kyNang(m.ma) : "#/ung-dung" }, m.ten), h("span", { class: "nho" }, `${m.loai === "ung_dung" ? "Ứng dụng, b" : "B"}ản ${ngan(m.ban)}${m.giay_phep ? ", " + m.giay_phep : ""}`)))),
  h("div", { class: "hang" }, g.moi ? nut("Xem khác gì", bam(() => xemMoi(g)), { kieu: "nut-xac-nhan" }) : !g.ghim && nut("Xem có bản mới không", bam(async () => { const r = await goi("POST", `/kho-zero/${g.ma}/kiem`); await nap(); if (!r.moi) bao(`Những thứ ${anh()} đang giữ vẫn là bản mới nhất.`); }), { bt: "thu_lai" }),
    nut("Gỡ", bam(() => xemGo(g)), { bt: "xoa", kieu: "nut-nguy" })));

  async function nap() {
    try { r = await lay("/kho-zero"); } catch (e) { than.replaceChildren(khoiLoi(e, nap)); return; }
    if (loc === DANG_DUNG && !r.nguon.length) khung.sang(loc = TAT_CA);
    bay();
  }
  const the = (ten, nhom, moTa, chan, nutBam) => h("article", { class: "the-kinh khoi kz-goi" }, h("div", {}, h("h3", {}, ten), h("p", { class: "nho" }, nhom)), h("p", {}, moTa), h("div", { class: "hang" }, nutBam, chan && h("span", { class: "nho" }, chan)));
  const theSan = (k) => the(k.ten, "Có sẵn trong Zero", k.khi_nao, "", k.da_co ? h("span", { class: "huy tot" }, "Đã thêm") : nut("Thêm", bam(async () => { await goi("POST", "/kho-zero/san/" + k.duong); await nap(); bao("Đã thêm."); }), { bt: "them" }));
  const theGoi = (g) => the(g.ten, g.nhom, g.mo_ta, "Của " + (CUA[g.dia_chi.split("/")[3]] || g.dia_chi.split("/")[3]), nut("Xem rồi thêm", () => xem(g.dia_chi)));
  function bay() {
    const cacNhom = [...new Set(r.goi_y.map((g) => g.nhom))], q = thuong(oTim.value.trim()), khop = (...chu) => thuong(chu.join(" ")).includes(q);
    khung.datLoc([{ ma: TAT_CA, ten: "Tất cả", bt: "luoi", so: r.nguon.length + r.san.length + r.goi_y.length }, { ma: DANG_DUNG, ten: "Đang dùng", bt: "xong", so: r.nguon.length }, { ma: CO_SAN, ten: "Có sẵn trong Zero", bt: "kho_zero", so: r.san.length }, ...cacNhom.map((n, i) => ({ ma: n, ten: n, bt: HINH[n], so: r.goi_y.filter((g) => g.nhom === n).length, nhom: !i && "Bộ nên có" }))]);
    const hop_ = (ma) => [TAT_CA, ma].includes(loc), nguon = hop_(DANG_DUNG) ? r.nguon.filter((g) => khop(g.repo, ...g.muc.map((m) => m.ten))) : [];
    const luoi = [...(hop_(CO_SAN) ? r.san.filter((k) => khop(k.ten, k.khi_nao)).map(theSan) : []), ...r.goi_y.filter((g) => hop_(g.nhom) && khop(g.ten, g.nhom, g.mo_ta)).map(theGoi)];
    than.replaceChildren(...[...nguon.map(theNguon), luoi.length > 0 && h("div", { class: "kz-luoi" }, luoi), !nguon.length && !luoi.length && conTrong(loc === DANG_DUNG ? "Chưa lấy bộ nào từ GitHub." : "Không có bộ nào khớp.")].filter(Boolean));
  }
  await nap();
}

export const trang = [{ ma: "kho-zero", ten: "Kho Zero", bt: "kho_zero", trong: "ky-nang", thu: 9, chiChu: true, cach: ["Bấm Xem rồi thêm ở một bộ, Zero tải về và tóm tắt bằng tiếng Việt.", "Chọn cái cần, bấm Thêm. Zero giữ đúng bản đó cho tới khi anh chị bấm cập nhật."], ta: "Kỹ năng người khác viết sẵn. Xem trước, chọn cái cần rồi thêm, dùng được ngay.", ve }];
