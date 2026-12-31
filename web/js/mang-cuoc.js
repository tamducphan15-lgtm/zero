// Cuộc trò chuyện của một mảng việc: ô hỏi và danh sách cuộc ở trang mảng, tìm trong mảng, tên mảng ở đầu cuộc, đưa cuộc vào, ra, hay thành một mảng mới.
import { h, bieu, nut, nutHinh, hop, bieuMau, oNhap, bao, baoLoi, khoiLoi, toChu, choTim, thuong, gonTen } from "./dom.js";
import { goi, goiMotLan, lay, phien, tenTep } from "./goi.js";
import { gop } from "./mang.js";
import { taoSoan } from "./soan.js";
import { diaTrang, thucDon } from "./tep/xem.js";
import { ngayGio } from "./ngay-gio.js";

const HIEN = 6; // cuộc bày sẵn ở trang mảng
const cuaCuoc = (ma) => `/cuoc/${encodeURIComponent(ma)}`;
const doiRoi = () => dispatchEvent(new Event("doi-mang")); // cuộc vừa vào hay ra một mảng: trang mảng và đầu cuộc vẽ lại

// ---------- hỏi ngay ở trang mảng ----------
const guiTin = goiMotLan((than, ma_tin) => ({ ...than, trang: { ...than.trang, ma_tin } }));
let oHoi = null; // { khoa, soan }: trang vẽ lại vì có tệp mới thì vẫn đúng ô đang gõ
export function hoiTaiDay(mv) {
  const khoa = `${phien.boNao}.mang:${mv.duong}`;
  if (oHoi?.khoa !== khoa) oHoi = taoOHoi(khoa, mv);
  const { soan } = oHoi, dang = document.activeElement;
  setTimeout(() => { if (!soan.el.isConnected) return; soan.moNhap(khoa); if (dang !== soan.o) { soan.o.blur(); if (dang.isConnected) dang.focus({ preventScroll: true }); } }); // moNhap kéo con trỏ về ô gõ: người đang làm chỗ khác thì trả lại
  return soan.el;
}
function taoOHoi(khoa, mv) {
  let cuoc = null; // cuộc đã mở cho câu chưa tới nơi: gửi lại thì vào đúng nó
  const soan = taoSoan({
    ngoaiCuoc: true, noiDuoc: () => false, dung() {}, loiMoi: () => `Hỏi hay nhờ việc trong ${mv.ten_mang}`,
    async gui(chu, tep, { lenh } = {}) {
      try {
        const trang = Object.assign({}, ...await Promise.all(gop.kemGui.map((f) => f())), lenh && { lenh });
        delete trang.tep_mo; // tệp mở cạnh cuộc trước, không phải của câu này
        cuoc ??= (await goi("POST", "/mang-viec/cuoc", { duong: mv.duong })).ma;
        soan.doiKhoa(`${phien.boNao}.${cuoc}`); // model vừa chọn ở đây đi theo cuộc mới
        await guiTin(`/hoi-thoai/${cuoc}/tin`, { chu, tep, trang });
        oHoi = null; location.hash = "#/tro-chuyen/" + cuoc;
      } catch (e) { soan.doiKhoa(khoa); baoLoi(e); throw e; }
    },
  });
  soan.cuoc = () => null; soan.veLoiMoi();
  soan.el.classList.add("mv-hoi");
  return { khoa, soan };
}

// ---------- các cuộc của mảng ----------
const dongCuoc = (c, tim, viec) => h("li", {}, h("a", { class: "cd-dong mv-dong", href: `#/tro-chuyen/${c.ma}` + (c.tin ? `/${c.tin}?tim=${encodeURIComponent(tim)}` : "") }, bieu("chat", 18),
  h("span", {}, h("span", { class: "mv-cuoc-ten" }, c.ten), c.doan && h("span", { class: "nho" }, toChu(c.doan, tim, choTim))), c.dang_chay ? h("span", { class: "nho day" }, "Đang làm") : h("time", { class: "nho" }, ngayGio(c.luc, { gon: true }))), viec && thucDon("Tuỳ chọn cho " + c.ten, "ba_cham", () => viec(c)));
const dongHen = (v) => h("li", {}, h("a", { class: "cd-dong mv-dong", href: "#/viec/" + v.ma }, bieu("viec", 18), h("span", {}, h("span", { class: "mv-cuoc-ten" }, v.ten), h("span", { class: "nho" }, v.bat ? v.lich_chu + (v.cong_tat ? ", việc nền đang tắt" : "") : "Đang tạm tắt")), v.bat && v.lan_toi && h("time", { class: "nho" }, ngayGio(v.lan_toi, { gon: true }))));

export function cuocCuaMang(mv) {
  const o = h("div", { class: "mv-cach mv-cuoc" });
  const raKhoi = async (c) => {
    try { await goi("POST", cuaCuoc(c.ma) + "/mang", { duong: "" }); } catch (e) { return baoLoi(e); }
    doiRoi(); bao(`Đã đưa "${gonTen(c.ten)}" ra khỏi mảng. Cuộc vẫn còn trong Trò chuyện.`, { hoanTac: async () => { await goi("POST", cuaCuoc(c.ma) + "/mang", { duong: mv.duong }); doiRoi(); } });
  };
  const viec = (c) => [["thu_muc", "Đưa sang mảng khác", () => chonMang(c)], ["ra", "Đưa ra khỏi mảng này", () => raKhoi(c)]];
  async function nap() {
    try {
      const { cuoc, viec: hen } = await lay("/mang-viec/cuoc?duong=" + encodeURIComponent(mv.duong)), ul = h("ul", { class: "cd-ds" }, cuoc.slice(0, HIEN).map((c) => dongCuoc(c, "", viec)));
      const them = cuoc.length > HIEN && nut(`Xem thêm ${cuoc.length - HIEN}`, () => { ul.append(...cuoc.slice(HIEN).map((c) => dongCuoc(c, "", viec))); them.remove(); }, { kieu: "nut-chu" });
      o.replaceChildren(h("section", { class: "mv-phan", "aria-label": "Trò chuyện" }, h("div", { class: "ud-dau" }, h("h2", {}, bieu("chat", 18), "Trò chuyện", cuoc.length > 0 && h("small", {}, cuoc.length)), nut("Đưa cuộc cũ vào", () => themCuoc(mv, cuoc), { kieu: "nut-chu", bt: "them" })),
        ...(cuoc.length ? [ul, them].filter(Boolean) : [h("p", { class: "nho" }, "Chưa có cuộc nào. Hỏi ở ô trên thì cuộc nằm lại đây.")])),
      hen.length ? h("section", { class: "mv-phan", "aria-label": "Việc hẹn giờ" }, h("h2", {}, bieu("viec", 18), "Việc hẹn giờ", h("small", {}, hen.length)), h("ul", { class: "cd-ds" }, hen.map(dongHen))) : "");
    } catch (e) { o.replaceChildren(khoiLoi(e, nap)); }
  }
  addEventListener("doi-mang", function doi() { if (o.isConnected) nap(); else removeEventListener("doi-mang", doi); });
  nap();
  return o;
}
export const timCuoc = async (mv, tim) => {
  const { cuoc } = await lay(`/mang-viec/cuoc?duong=${encodeURIComponent(mv.duong)}&tim=${encodeURIComponent(tim)}`);
  return cuoc.length > 0 && h("div", { class: "khoi" }, h("h2", { class: "tep-muc" }, "Trong các cuộc trò chuyện"), h("ul", { class: "cd-ds" }, cuoc.map((c) => dongCuoc(c, tim))));
};

// Chọn vài cuộc cũ đưa vào mảng này
async function themCuoc(mv, daCo) {
  let ds;
  try { ds = (await lay("/hoi-thoai?kho=&tim=")).filter((c) => !c.viec && !daCo.some((x) => x.ma === c.ma)); } catch (e) { return baoLoi(e); }
  const ul = h("ul", { class: "mv-chon" }, ds.map((c) => Object.assign(h("li", {}, h("label", { class: "o-chon" }, h("input", { type: "checkbox", value: c.ma }), h("span", {}, c.ten), h("time", { class: "nho" }, ngayGio(c.luc, { gon: true })))), { tim: thuong(c.ten) })));
  const oTim = h("input", { type: "search", placeholder: "Tìm theo tên cuộc", "aria-label": "Tìm theo tên cuộc", oninput: () => { const q = thuong(oTim.value.trim()); for (const li of ul.children) li.hidden = !li.tim.includes(q); } });
  const d = hop(`Đưa cuộc cũ vào ${mv.ten_mang}`, ds.length ? bieuMau([oTim, ul], "Đưa vào", async () => {
    for (const x of ul.querySelectorAll(":checked")) await goi("POST", cuaCuoc(x.value) + "/mang", { duong: mv.duong });
    d.close(); doiRoi();
  }) : h("p", {}, "Không còn cuộc nào ở ngoài mảng này."));
}

// ---------- đưa một cuộc vào mảng ----------
export async function chonMang(c) {
  let r;
  try { r = await lay(cuaCuoc(c.ma) + "/mang"); } catch (e) { return baoLoi(e); }
  const chuyen = (duong) => async () => {
    try { await goi("POST", cuaCuoc(c.ma) + "/mang", { duong }); } catch (e) { return baoLoi(e); }
    d.close(); doiRoi(); bao(duong ? `Đã đưa cuộc vào ${r.cac[duong]}.` : "Đã đưa cuộc ra khỏi mảng.", duong ? { nutThem: ["Mở mảng", () => { location.hash = diaTrang(duong); }] } : {});
  };
  const cac = Object.entries(r.cac).sort((a, b) => a[1].localeCompare(b[1], "vi")), dong = (hinh, chu, viec, phu) => h("li", {}, h("button", { type: "button", class: "cd-dong", onclick: viec, disabled: !viec }, bieu(hinh, 18), h("span", {}, chu, phu && h("span", { class: "nho" }, phu))));
  const d = hop(r.duong ? "Đổi mảng việc của cuộc này" : "Đưa cuộc này vào mảng việc", cac.length > 0 && h("ul", { class: "cd-ds mv-chon" }, cac.map(([duong, ten]) => dong("thu_muc", ten, duong !== r.duong && chuyen(duong), duong === r.duong && "Cuộc đang ở đây"))),
    h("ul", { class: "cd-ds" }, dong("them", "Đưa cuộc này thành một mảng việc", () => { d.close(); thanhMang(c, r.tep); }, r.tep.length ? `${r.tep.length} tệp của cuộc đi theo` : "Lập mảng mới, cuộc này nằm trong đó"), r.duong && dong("ra", `Đưa ra khỏi ${r.ten}`, chuyen(""))));
}
function thanhMang(c, tep) {
  const o = h("input", { type: "text", required: true, maxlength: "60", autocomplete: "off", value: gonTen(c.ten || "", 57) }), khi = h("input", { type: "text", maxlength: "200", autocomplete: "off", placeholder: "báo giá, trả lời khách, theo dõi đơn" });
  const d = hop("Đưa cuộc này thành một mảng việc", bieuMau([oNhap("Tên mảng", o), oNhap("Gồm những việc gì", khi, "Zero dựa vào câu này để biết lúc nào dùng tài liệu và quy định ở đây."),
    tep.length > 0 && h("div", {}, h("p", { class: "nho" }, "Các tệp này chuyển vào mảng:"), h("ul", { class: "ds-tep-tua" }, tep.slice(0, 6).map((t) => h("li", {}, bieu("tep", 15), tenTep(t))), tep.length > 6 && h("li", {}, `và ${tep.length - 6} tệp nữa`)))].filter(Boolean), "Tạo mảng việc", async () => {
    const r = await goi("POST", cuaCuoc(c.ma) + "/thanh-mang", { ten: o.value, khi_nao: khi.value });
    d.close(); doiRoi(); location.hash = diaTrang(r.duong);
    if (r.hong.length) bao(`Chưa chuyển được ${r.hong.map(tenTep).join(", ")}. Đóng tệp đó ở chương trình khác rồi chuyển lại ở trang Tài liệu.`, { lau: 12000 });
  }));
  o.select();
}

// ---------- ở đầu một cuộc ----------
// el: tên mảng, bấm là về trang mảng. moi: lời mời khi Zero vừa ghi tệp vào một mảng mà cuộc còn ở ngoài
export function nhanMang() {
  const el = h("div", { class: "dau-cuoc", hidden: true }), moi = h("div", { class: "mv-moi", hidden: true });
  let cuoc = null, daXem = null; // daXem: cuộc mà nhãn đang nói tới
  async function xem(ma, lai) {
    if (ma === daXem && !lai) return;
    if (ma !== daXem) el.hidden = moi.hidden = true;
    cuoc = daXem = ma;
    if (!ma) return;
    let r;
    try { r = await lay(cuaCuoc(ma) + "/mang"); } catch { return void (daXem = null); } // nhãn là phần phụ, lần sau hỏi lại
    if (cuoc !== ma) return;
    el.hidden = !r.duong; moi.hidden = !r.moi;
    if (r.duong) el.replaceChildren(h("a", { href: diaTrang(r.duong), title: `Về trang mảng việc ${r.ten}` }, bieu("thu_muc", 15), h("span", {}, r.ten)));
    if (r.moi) {
      const dat = (duong, noi) => async () => { moi.hidden = true; try { await goi("POST", cuaCuoc(ma) + "/mang", { duong }); if (noi) bao(noi); doiRoi(); } catch (e) { baoLoi(e); xem(ma, true); } };
      moi.replaceChildren(bieu("thu_muc", 15), h("span", {}, `Zero vừa ghi tệp vào ${r.moi.ten}.`), nut("Đưa cuộc này vào đó", dat(r.moi.duong, `Đã đưa cuộc vào ${r.moi.ten}.`)), nutHinh("dong", "Thôi, để cuộc ở ngoài", dat("")));
    }
  }
  addEventListener("doi-mang", () => cuoc && xem(cuoc, true));
  return { el, moi, xem };
}
