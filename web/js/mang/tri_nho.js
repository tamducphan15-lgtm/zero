// Trí nhớ: dòng "Đã nhớ" dưới câu trả lời, và trang xem, tìm, sửa, xoá điều Zero đang biết cùng sổ người, cửa hàng.
import { h, bieu, nut, nutHinh, khoiLoi, bieuMau, oNhap, bao, baoLoi, thuong, escDong, khungDs, conTrong } from "../dom.js";
import { goi, lay } from "../goi.js";
import { anh } from "../xung-ho.js";
import { ngayGio } from "../ngay-gio.js";

const noi = (d) => (d.ten ? [h("strong", {}, d.ten), d.chu && ", " + d.chu] : d.chu);
const ngay = (iso) => ngayGio(iso, { gio: false });

// Điều mới có vẻ trái điều cũ: người chọn, chưa chọn thì Zero chưa dùng.
function hoi(d, xong) {
  const tra = (cach) => async (e) => {
    const cac = e.currentTarget.parentNode.querySelectorAll("button");
    cac.forEach((b) => { b.disabled = true; });
    try { xong(cach, (await goi("POST", `/tri-nho/${d.ma}/quyet`, { chon: cach })).con); } catch (x) { baoLoi(x); cac.forEach((b) => { b.disabled = false; }); }
  };
  return h("div", { class: "nho-hoi" }, h("p", {}, d.hoi), h("p", { class: "nho" }, "Vừa nói: ", noi(d)), d.truoc && h("p", { class: "nho" }, "Đang nhớ: ", d.truoc),
    h("div", { class: "hang" }, nut("Thay điều cũ", tra("thay"), { kieu: "nut-xac-nhan" }), nut("Cả hai đều đúng", tra("giu")), nut("Bỏ điều mới", tra("bo"))));
}

// ---------- dưới câu trả lời ----------
function veDong(d) {
  const o = h("div", { class: "da-nho" });
  const ve = (hinh, dau, sau, ...cacNut) => o.replaceChildren(bieu(hinh, 16), h("span", { class: "ba-dong" }, h("strong", {}, dau), sau), ...cacNut);
  const bam = (chu, viec) => nut(chu, async (e) => { const b = e.currentTarget; b.disabled = true; try { await viec(); } catch (x) { b.disabled = false; baoLoi(x); } }, { kieu: "nut-chu" });
  const daNho = () => ve("tri_nho", d.truoc ? "Đã nhớ lại cho đúng: " : "Đã nhớ: ", [noi(d), d.truoc && h("span", { class: "nho" }, " Trước là: " + d.truoc)], h("a", { class: "nut-chu", href: "#/tri-nho" }, "Xem trong Trí nhớ"), bam("Hoàn tác", async () => {
    const { con } = await goi("POST", `/tri-nho/${d.ma}/hoan-tac`, { tin: d.tin });
    if (con) ve("dong", "Đã về điều cũ: ", noi(con));
    else ve("dong", "", "Đã bỏ, Zero không nhớ điều này.", bam("Nhớ lại", async () => { await goi("POST", `/tri-nho/${d.ma}/lay-lai`); daNho(); }));
  }));
  if (!d.hoi) daNho();
  else {
    o.classList.add("nhac-lai");
    o.append(bieu("hoi", 16), hoi(d, (cach, con) => { o.classList.remove("nhac-lai"); if (!con) return ve("dong", "", "Đã bỏ, Zero giữ điều cũ."); Object.assign(d, con, { truoc: cach === "thay" ? d.truoc : "" }); daNho(); }));
  }
  return o;
}

const daXin = new WeakMap(), cho = new Map();
let hen = 0;
async function nap(lo, doi, lan = 0) {
  let r;
  try { r = await goi("POST", "/tri-nho/cua-tin", { tin: [...lo.keys()], doi }); } catch { return; } // dòng phụ, hỏng thì trang Trí nhớ vẫn có đủ
  for (const d of r.dieu) if (!r.dang.includes(d.tin)) lo.get(d.tin)?.append(veDong(d));
  const con = new Map([...lo].filter(([m, o]) => r.dang.includes(m) && o.isConnected));
  if (con.size && lan < 5) nap(con, true, lan + 1); // còn đang xem ở nền: máy chủ giữ lời gọi này tới lúc xong
}
export const duoiTin = (tin) => {
  if (daXin.has(tin)) return daXin.get(tin);
  const o = h("div", { "aria-live": "polite" });
  daXin.set(tin, o); cho.set(tin.ma, o);
  hen ||= setTimeout(() => { hen = 0; const lo = new Map(cho); cho.clear(); nap(lo, false); }, 20);
  return o;
};

// ---------- trang ----------
const TAT_CA = "", CAN_XEM = "can-xem", DA_XOA = "da-xoa", MOI_NHOM = 8; // các dòng lọc còn lại mang mã loại
const HINH = { ban_than: "tai_khoan", ua_thich: "mat_cuoi", kinh_doanh: "lam_viec", quyet_dinh: "xong", nguoi: "tai_khoan", cua_hang: "cua_hang", nha_cung_cap: "kho_zero", san_pham: "luoi", tai_khoan: "do_luong" };
async function ve(goc) {
  let kho, tim = "", loc = TAT_CA;
  const than = h("div", { class: "ds-the" }), oThem = h("div", { hidden: true });
  const oTim = h("input", { type: "search", placeholder: "Tìm trong trí nhớ", "aria-label": "Tìm trong trí nhớ", oninput: () => khung.chon(TAT_CA) }); // gõ là tìm trong mọi điều
  const dongThem = () => { oThem.hidden = true; oThem.replaceChildren(); nutThem.focus({ preventScroll: true }); };
  const nutThem = nut("Thêm", () => { if (!oThem.hidden) return dongThem(); oThem.hidden = false; oThem.replaceChildren(oViet()); oThem.querySelector("textarea").focus(); }, { bt: "them", kieu: "nut-xac-nhan" });
  const khung = khungDs({ nhan: "Lọc trí nhớ", tim: oTim, nut: nutThem, doi: (ma) => { loc = ma; if (ma) oTim.value = ""; tim = thuong(oTim.value.trim()); if (kho) veHet(); } });
  goc.append(khung.el); khung.ds.append(oThem, than);

  escDong(oThem, dongThem);
  // Thêm: viết một câu là đủ, Zero tự xếp loại như khi nghe trong trò chuyện. Ai muốn tự chọn thì mở phần chi tiết.
  function oViet() {
    const chu = h("textarea", { rows: "2", maxlength: "600", required: true }), cho = h("span", { class: "nho", role: "status" });
    return h("div", { class: "the-kinh khoi" }, bieuMau([oNhap("Điều cần nhớ", chu, "Ví dụ: Tiệm nghỉ mùng 1 Tết. Zero tự xếp vào đúng loại, xếp sai thì bấm Sửa để đổi.")], "Lưu", async () => {
      cho.replaceChildren(h("span", { class: "xoay" }), "Zero đang xếp loại");
      let d;
      try { d = await goi("POST", "/tri-nho/tu-xep", { chu: chu.value }); } finally { cho.replaceChildren(); }
      dongThem(); await napLai();
      bao(d.xep_tam ? `Đã nhớ. Zero chưa xếp được loại nên để tạm ở mục ${d.ten_loai}.` : `Đã nhớ, xếp vào mục ${d.ten_loai}.`);
    }, [nut("Thôi", dongThem), cho]),
    h("details", { class: "nho-chi-tiet" }, h("summary", {}, bieu("mui_ten", 16), "Tự chọn loại và điền chi tiết"), mau(null, async (t) => { await goi("POST", "/tri-nho", t); dongThem(); await napLai(); }, dongThem)));
  }

  // d trống là thêm mới
  function mau(d, gui, thoi) {
    const so = (l) => l in kho.loai_so, nhom = (ten, o) => h("optgroup", { label: ten }, Object.entries(o).map(([k, v]) => h("option", { value: k, selected: d?.loai === k }, v)));
    const loai = h("select", { onchange: () => doiLoai() }, [nhom("Điều nhớ", kho.loai), nhom("Người, cửa hàng, sản phẩm", kho.loai_so)]);
    const ten = h("input", { type: "text", maxlength: "120", value: d?.ten || "" }), chu = h("textarea", { rows: "2", maxlength: "600", value: d?.chu || "" });
    const khac = h("input", { type: "text", value: (d?.goi_khac || []).join(", ") }), maUd = h("textarea", { rows: "2", value: Object.entries(d?.ma_ud || {}).map(([k, v]) => `${k}: ${v}`).join("\n") });
    const oTen = oNhap("Tên", ten), oChu = oNhap("Điều cần nhớ", chu), oKhac = oNhap("Tên gọi khác", khac, "Cách nhau bằng dấu phẩy."), oMa = oNhap("Mã trong phần mềm bán hàng (không bắt buộc)", maUd, "Mỗi dòng một phần mềm, ví dụ KiotViet: NCC04.");
    const doiLoai = () => { const s = so(loai.value); [oTen, oKhac, oMa].forEach((o) => { o.hidden = !s; }); ten.required = s; chu.required = !s; oChu.querySelector("label").textContent = s ? "Là ai, là gì" : "Điều cần nhớ"; };
    doiLoai();
    return bieuMau([oNhap("Loại", loai), oTen, oChu, oKhac, oMa], "Lưu", () => gui({ loai: loai.value, ten: ten.value, chu: chu.value, goi_khac: khac.value.split(","),
      ma_ud: Object.fromEntries(maUd.value.split("\n").map((x) => x.split(/:(.*)/s).slice(0, 2).map((y) => (y || "").trim())).filter(([k, v]) => k && v)) }), nut("Thôi", thoi));
  }

  function dong(d) {
    const el = h("li", { class: "nho-dong" });
    const xoa = async () => { await goi("DELETE", "/tri-nho/" + d.ma); await napLai(); bao("Đã xoá. Lấy lại được trong 30 ngày.", { hoanTac: async () => { await goi("POST", `/tri-nho/${d.ma}/lay-lai`); napLai(); } }); };
    const xem = () => {
      const ma = Object.entries(d.ma_ud);
      el.replaceChildren(h("div", { class: "nho-than" }, h("p", {}, noi(d)),
        d.goi_khac.length > 0 && h("p", { class: "nho" }, "Còn gọi: " + d.goi_khac.join(", ")), ma.length > 0 && h("p", { class: "nho" }, "Mã: " + ma.map(([k, v]) => `${k} ${v}`).join(", ")),
        h("p", { class: "nho" }, `Ghi ${ngay(d.luc)}`, d.hoi_thoai && [" · ", h("a", { href: `#/tro-chuyen/${d.hoi_thoai}/${d.nguon}` }, "Xem lúc nói")]),
        d.cu.length > 0 && h("details", { class: "nho" }, h("summary", {}, bieu("mui_ten", 14), `Đã đổi ${d.cu.length} lần`), h("ul", {}, d.cu.map((c) => h("li", {}, `${ngay(c.tu)} tới ${ngay(c.den)}: `, noi(c)))))),
      h("div", { class: "nho-nut" }, nutHinh("sua", "Sửa", sua), nutHinh("xoa", "Xoá", () => xoa().catch(baoLoi))));
    };
    const sua = () => { el.replaceChildren(mau(d, async (t) => { await goi("PATCH", "/tri-nho/" + d.ma, t); await napLai(); }, xem)); el.querySelector("textarea").focus(); };
    xem();
    return el;
  }

  const the = (ten, ...con) => h("section", { class: "the-kinh nho-nhom", "aria-label": ten }, h("h2", {}, ten), con);
  function canXem(d) {
    const cu = kho.dieu.find((x) => x.ma === d.hoi_ve);
    if (d.hoi) return h("li", {}, hoi({ ...d, truoc: cu?.chu }, napLai));
    const lam = (viec) => async (e) => { e.currentTarget.disabled = true; try { await viec(); } catch (x) { baoLoi(x); } napLai(); };
    return h("li", { class: "nho-hoi" }, h("p", {}, noi(d)), h("p", { class: "nho" }, `Ghi từ ${ngay(d.luc)}. Còn đúng không?`),
      h("div", { class: "hang" }, nut("Vẫn đúng", lam(() => goi("PATCH", "/tri-nho/" + d.ma, { van_dung: true })), { bt: "xong" }), nut("Hết đúng, xoá đi", lam(() => goi("DELETE", "/tri-nho/" + d.ma)))));
  }
  const canXemDs = () => kho.dieu.filter((d) => d.hoi || d.qua_han);
  function datCot() {
    const so = (k) => kho.dieu.filter((d) => !d.hoi && d.loai === k).length;
    const nhom = (o, ten) => Object.entries(o).filter(([k]) => so(k)).map(([k, t], i) => ({ ma: k, ten: t, bt: HINH[k], so: so(k), nhom: !i && ten }));
    const cac = [{ ma: TAT_CA, ten: "Tất cả", bt: "luoi", so: kho.dieu.filter((d) => !d.hoi).length }, { ma: CAN_XEM, ten: "Cần xem", bt: "hoi", so: canXemDs().length }, ...(kho.da_xoa.length ? [{ ma: DA_XOA, ten: "Đã xoá", bt: "xoa", so: kho.da_xoa.length }] : []), ...nhom(kho.loai, "Điều nhớ"), ...nhom(kho.loai_so, "Người, cửa hàng")];
    if (!cac.some((c) => c.ma === loc)) loc = TAT_CA; // vừa xoá điều cuối cùng của loại đang xem
    khung.datLoc(cac); khung.sang(loc);
  }
  function veHet() {
    const khop = (d) => !tim || tim.split(/\s+/).every((t) => thuong([d.ten, d.chu, ...d.goi_khac, ...Object.values(d.ma_ud)].join(" ")).includes(t));
    if (loc === DA_XOA) return than.replaceChildren(the("Đã xoá", h("p", { class: "nho" }, "Giữ 30 ngày kể từ lúc xoá."), h("ul", {}, kho.da_xoa.map((d) => h("li", { class: "nho-dong" },
      h("div", { class: "nho-than" }, h("p", {}, noi(d)), h("p", { class: "nho" }, `Xoá ${ngayGio(d.xoa_luc)}`)), nut("Lấy lại", () => goi("POST", `/tri-nho/${d.ma}/lay-lai`).then(napLai, baoLoi), { kieu: "nut-chu" }))))));
    const xem = tim || ![TAT_CA, CAN_XEM].includes(loc) ? [] : canXemDs(), ds = loc === CAN_XEM ? [] : kho.dieu.filter((d) => !d.hoi && khop(d) && (!loc || d.loai === loc));
    // Đang xem tất cả thì mỗi loại hiện vài điều đầu, phần còn lại nằm ở dòng lọc của loại đó
    const nhom = (o) => Object.entries(o).map(([k, ten]) => [k, ten, ds.filter((d) => d.loai === k)]).filter(([, , x]) => x.length).map(([k, ten, x]) => { const gon = !loc && !tim && x.length > MOI_NHOM; return the(ten, h("ul", {}, (gon ? x.slice(0, MOI_NHOM) : x).map(dong)), gon && nut(`Xem tất cả ${x.length}`, () => khung.chon(k), { kieu: "nut-chu" })); });
    than.replaceChildren(...[xem.length > 0 && the(`Cần ${anh()} xem`, h("ul", {}, xem.map(canXem))), ...nhom(kho.loai), ...nhom(kho.loai_so),
      !ds.length && !xem.length && (tim ? h("p", { class: "nho giua" }, "Không có điều nào khớp.") : loc === CAN_XEM ? conTrong("Không có gì phải xem lại. Zero đang nhớ đúng.") : conTrong("Zero chưa nhớ điều gì. Nói một điều như \"Shop mình nghỉ Chủ nhật\" là Zero ghi lại.", h("a", { class: "nut", href: "#/tro-chuyen" }, "Mở trò chuyện")))].filter(Boolean));
  }
  async function napLai() {
    try { kho = await lay("/tri-nho"); } catch (e) { than.replaceChildren(khoiLoi(e, napLai)); return; }
    nutThem.disabled = false;
    datCot(); veHet();
  }
  nutThem.disabled = true;
  await napLai();
}

export const trang = [{ ma: "tri-nho", ten: "Trí nhớ", tenThe: "Điều đã nhớ", bt: "tri_nho", nhom: "nao", thu: 3, ta: "Điều Zero tự nhớ khi anh chị nói ra, như giờ mở cửa, tên người quen. Không nhớ chữ trong tệp.",
  cach: ["Cứ trò chuyện như thường. Nói một điều còn đúng lâu dài là Zero tự ghi lại, hiện một dòng dưới câu trả lời.", "Muốn ghi tay thì bấm Thêm, viết một câu.", "Sai thì sửa hay xoá ở đây, lấy lại được trong 30 ngày."], ve }];
