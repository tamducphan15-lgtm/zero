// Team ("phong" trong mã): nhóm làm việc chung của vài chuyên gia và người được mời. Trang phòng là chỗ giao việc cho cả nhóm, xem từng phần, nghiệm thu; chat của phòng nằm ở trang Trò chuyện.
import { h, bieu, nut, khoiLoi, bieuMau, oNhap, bao, baoLoi, hop, thuong, conTrong, NET } from "../dom.js";
import { escForm } from "../esc-form.js";
import { goi, lay } from "../goi.js";
import { anhCg } from "../luong.js";
import { khoiRieng } from "../rieng.js";
import { veVao } from "../markdown.js";
import { tenTeam } from "../viec.js";
import { thucDon } from "../tep/xem.js";
import { chonO, bam, taiTep, chonTepJson, hangDau } from "./cong_su.js";
import { anh } from "../xung-ho.js";
import { ngayGio } from "../ngay-gio.js";

NET.team = "M3 21V8l9-5 9 5v13M8 21v-5h8v5M9 11h.01M15 11h.01";
const D = "/team", di = (con) => { location.hash = "#/team" + (con ? "/" + con : ""); };

let sapGiao = ""; // vừa bấm Giao việc ở danh sách: mở team ra là gõ được luôn
let san = {}; // câu mẫu ở trang trống: mở biểu mẫu với chữ điền sẵn
async function ve(goc, con) {
  try {
    if (con === "moi") return goc.append(veQuay(), h("section", { class: "the-kinh" }, h("h1", {}, "Lập team"), escForm(mau(await lay(D), san, (t) => goi("POST", D, t), (kq) => di(kq?.ma || ""), "Lập team"), () => di("")))), goc.querySelector("form input").focus();
    await (con ? vePhong(goc, con) : veDs(goc));
  } catch (e) { goc.replaceChildren(khoiLoi(e, () => { goc.replaceChildren(); ve(goc, con); })); }
}
const veQuay = () => h("a", { class: "nut-chu cg-ve", href: "#/team" }, bieu("mui_ten", 14), "Mọi team");
const cacAnh = (ds) => h("span", { class: "tm-anh hang-mat" }, ds.slice(0, 5).map((c) => anhCg(c)), ds.length > 5 && h("span", { class: "nho" }, `+${ds.length - 5}`));

async function veDs(goc) {
  let kho;
  const lai = async () => { kho = await lay(D); nutLap.disabled = !kho.chuyen_gia.length; nutKhac.hidden = !kho.quan_ly; bay(); };
  const tim = h("input", { type: "search", placeholder: "Tìm team", "aria-label": "Tìm team", oninput: () => kho && bay() }), o = h("div", { class: "khoi" }), nutLap = nut("Lập team", () => { san = {}; di("moi"); }, { bt: "them", kieu: "nut-xac-nhan" });
  const nutKhac = thucDon("Việc khác", "ba_cham", () => [["nhap_vao", "Nhập từ tệp", () => chonTepJson(async (tep) => { const p = await goi("POST", D + "/nhap", { tep }); bao(`Đã nhập ${tenTeam(p.ten, "team")}.`); await lai(); })]]);
  // Mỗi team một dải ngang: ai trong đó, lo việc gì, việc gần nhất tới đâu, và nút giao việc
  const the = (p) => h("li", { class: "the-kinh tm-dai bam-duoc" }, h("div", { class: "tm-ai" }, cacAnh(p.chuyen_gia), h("span", { class: "nho" }, p.chuyen_gia.map((c) => c.ten).join(", "))),
    h("div", { class: "tm-lo" }, h("a", { class: "cg-mo", href: "#/team/" + p.ma }, h("h2", {}, p.ten)), p.muc_dich && h("p", { class: "nho" }, p.muc_dich)),
    h("div", { class: "tm-gan" }, p.gan ? [h("p", {}, p.gan.ten), h("p", { class: "hang" }, h("span", { class: "huy" + (["hoi", "nghiem_thu", "loi"].includes(p.gan.trang_thai) ? " cho" : p.gan.trang_thai === "xong" ? " tot" : "") }, TT[p.gan.trang_thai]), h("span", { class: "nho" }, ngayGio(p.gan.luc)))] : h("p", { class: "nho" }, "Chưa giao việc nào.")),
    h("div", { class: "hang tm-nut" }, h("a", { class: "nut", href: "#/team/" + p.ma, onclick: () => { sapGiao = p.ma; } }, "Giao việc"), h("a", { class: "nut-chu", href: "#/tro-chuyen/" + p.ma, "aria-label": "Trò chuyện trong " + tenTeam(p.ten, "team") }, "Trò chuyện")));
  const trong = () => (!kho.chuyen_gia.length ? conTrong("Team cần ít nhất một chuyên gia.", h("a", { class: "nut", href: "#/chuyen-gia/moi" }, "Thêm chuyên gia"))
    : conTrong("Chưa có team nào. Bấm thử:", nut("Ra mắt sản phẩm: một người tính giá, một người viết bài", () => { san = { ten: "Ra mắt sản phẩm", muc_dich: "Một người tính giá, một người viết bài." }; di("moi"); })));
  function bay() {
    const t = thuong(tim.value.trim()), ds = kho.ds.filter((p) => thuong([p.ten, p.muc_dich, ...p.chuyen_gia.map((c) => c.ten)].join(" ")).includes(t));
    o.replaceChildren(ds.length ? h("ul", { class: "ds-the" }, ds.map(the), !t && h("li", { class: "tm-them" }, h("button", { type: "button", onclick: () => nutLap.click() }, bieu("them", 18), "Lập team cho một việc lớn"))) : t ? conTrong("Không có team nào khớp.") : trong(),
      kho.rac.length ? h("details", { class: "viec-xong" }, h("summary", {}, bieu("mui_ten", 16), `Team đã bỏ (${kho.rac.length})`), h("ul", { class: "ds-gan" }, kho.rac.map((p) => h("li", {}, h("strong", {}, p.ten), nut("Lấy lại", bam(async () => { await goi("POST", `${D}/${p.ma}/lay-lai`); await lai(); })))))) : "");
  }
  goc.append(hangDau(tim, nutLap, nutKhac), o); // vẽ trước khi hỏi máy chủ để nút (i) có chỗ đứng ở hàng này
  await lai();
}

const danhDau = (ds, chon, doi) => h("div", { class: "tm-chon" }, ds.map((x) => h("label", {}, h("input", { type: "checkbox", value: x.ma, checked: chon.includes(x.ma), onchange: doi }), x.anh !== undefined && anhCg(x, "nho"), h("span", {}, x.ten))));
const daChon = (o) => [...o.querySelectorAll("input:checked")].map((x) => x.value);

// kho: {chuyen_gia, nguoi} của GET /team
function mau(kho, p, gui, thoi, nhanNut) {
  const ten = h("input", { type: "text", required: true, maxlength: "80", value: p.ten || "" }), mucDich = h("textarea", { rows: "3", maxlength: "600", value: p.muc_dich || "" });
  const oTruong = h("div"), cach = chonO([["cung_luc", "Cùng lúc"], ["lan_luot", "Lần lượt, người sau đọc người trước"]], p.cach);
  let truong = p.truong || "";
  const veTruong = () => { const co = daChon(cg); if (!co.includes(truong)) truong = ""; const o = chonO([["", "Zero"], ...kho.chuyen_gia.filter((c) => co.includes(c.ma)).map((c) => [c.ma, c.ten])], truong); o.addEventListener("change", () => { truong = o.value; }); oTruong.replaceChildren(oNhap("Trưởng nhóm", o, "Chia việc, ghép kết quả, và trả lời khi không ai được gọi tên.")); };
  const cg = danhDau(kho.chuyen_gia, (p.chuyen_gia || []).map((c) => c.ma), veTruong), nguoi = danhDau(kho.nguoi, (p.nguoi || []).map((n) => n.ma));
  veTruong();
  return bieuMau([oNhap("Tên team", ten), oNhap("Team này lo việc gì", mucDich, "Cả team đọc đoạn này trước mỗi việc."), h("fieldset", { class: "tm-nhom" }, h("legend", {}, "Chuyên gia"), cg), oTruong, oNhap("Khi gọi tên vài người", cach),
    kho.nguoi.length > 0 && h("fieldset", { class: "tm-nhom" }, h("legend", {}, "Mời người dùng"), nguoi, h("p", { class: "nho" }, "Ai được mời thì thấy hết chat, tài liệu và việc của team."))].filter(Boolean),
  nhanNut, async () => thoi(await gui({ ten: ten.value, muc_dich: mucDich.value, chuyen_gia: daChon(cg), truong, cach: cach.value, nguoi: daChon(nguoi) })), nut("Thôi", () => thoi(null)));
}

// ---------- một phòng ----------
const TT = { cho: "Đợi tới lượt", lam: "Đang làm", gop: "Đang ghép lại", get hoi() { return `Cần ${anh()} quyết`; }, nghiem_thu: "Đợi nghiệm thu", xong: "Đã nhận", loi: "Chưa làm được" };
const TP = { cho: "Đợi", dang: "Đang làm", kiem: "Đang kiểm", dat: "Đạt", chua_dat: "Chưa đạt" };

async function vePhong(goc, ma) {
  const p = await lay(`${D}/${ma}`), lai = () => { goc.replaceChildren(); return ve(goc, ma); };
  const tren = h("section", { class: "the-kinh ung-dung" });
  const dau = () => tren.replaceChildren(h("h1", {}, p.ten), p.muc_dich && h("p", { class: "van-tho" }, p.muc_dich), h("ul", { class: "tm-nguoi" }, p.chuyen_gia.map((c) => h("li", {}, h("a", { class: "cg-mo", href: "#/chuyen-gia/" + c.ma }, anhCg(c, "nho"), h("span", {}, c.ten, c.ma === p.truong && h("span", { class: "nho" }, " trưởng nhóm")))))),
    h("p", { class: "nho" }, p.nguoi.length > 1 ? "Người trong team: " + p.nguoi.map((n) => n.ten).join(", ") + "." : `Team này chỉ ${anh()} thấy.`),
    h("div", { class: "hang" }, h("a", { class: "nut", href: "#/tro-chuyen/" + ma }, "Trò chuyện trong team"), p.cua_toi && nut("Sửa team", bam(async () => { const kho = await lay(D); tren.replaceChildren(h("h1", {}, "Sửa team"), mau(kho, p, (t) => goi("PATCH", `${D}/${ma}`, t), lai, "Lưu")); }), { bt: "sua" }),
      thucDon("Việc khác với " + tenTeam(p.ten, "team"), "ba_cham", () => [["tai_ve", "Xuất ra tệp", async () => { try { taiTep(`${p.ten}.json`, await lay(`${D}/${ma}/xuat`)); } catch (e) { baoLoi(e); } }], p.cua_toi && ["xoa", "Bỏ team", async () => { try { await goi("DELETE", `${D}/${ma}`); di(""); bao(`Đã bỏ ${tenTeam(p.ten, "team")}.`, { hoanTac: async () => { await goi("POST", `${D}/${ma}/lay-lai`); di(ma); } }); } catch (e) { baoLoi(e); } }, true]])));
  dau();
  const oDe = h("textarea", { rows: "3", "aria-label": "Việc giao cho cả team", placeholder: "Việc cần làm, tệp nào, kết quả phải có gì" });
  const oViec = h("ul", { class: "ds-the" }), rieng = h("section", { class: "the-kinh ung-dung" });
  goc.append(veQuay(), tren, h("section", { class: "the-kinh ung-dung" }, h("h2", {}, "Giao việc cho cả team"), p.tat && h("p", { class: "nhac" }, "Công tắc \"Zero tự làm việc nền\" đang Tắt nên việc giao ở đây nằm đợi. Bật lại ở ", h("a", { href: "#/viec" }, "trang Việc"), "."), oDe, h("div", { class: "hang" }, nut("Giao việc", bam(async () => { await goi("POST", `${D}/${ma}/viec`, { de: oDe.value }); oDe.value = ""; await nap(); }), { kieu: "nut-xac-nhan" }), h("span", { class: "nho" }, "Team làm nền. Theo dõi ở đây hay ở trang Việc, xong thì báo ở chuông."))));
  const coRieng = khoiRieng(rieng, `${D}/${ma}`, tenTeam(p.ten, "team"), true).catch((e) => rieng.replaceChildren(khoiLoi(e)));

  const the = new Map(); // giữ nguyên thẻ của việc chưa đổi: đang gõ lời dặn, đang mở xem thì không mất
  async function nap() {
    const ds = await lay(`${D}/${ma}/viec`);
    for (const v of ds) { const dau_ = JSON.stringify(v), cu = the.get(v.ma); if (cu?.dau !== dau_) the.set(v.ma, { dau: dau_, el: veViec(v, nap, cu?.el) }); }
    const moi = ds.map((v) => the.get(v.ma).el);
    if (moi.length !== oViec.children.length || moi.some((e, i) => e !== oViec.children[i])) oViec.replaceChildren(...moi);
  }
  await Promise.all([nap(), coRieng]); goc.append(oViec, rieng); // đủ chữ rồi mới đặt vào trang, khỏi khối trên đẩy khối dưới
  if (sapGiao === ma) { sapGiao = ""; oDe.focus({ preventScroll: true }); oDe.scrollIntoView({ block: "center" }); }
  const hen = setInterval(() => { if (!oViec.isConnected) return clearInterval(hen); if (!document.hidden) nap().catch(() => {}); }, 2500);
}

function hoiLoi(tieuDe, nhan, gui) {
  const o = h("textarea", { rows: "4", "aria-label": nhan });
  const d = hop(tieuDe, oNhap(nhan, o), h("div", { class: "hang cuoi" }, nut("Thôi", () => d.close()), nut("Làm lại", bam(async () => { await gui(o.value); d.close(); }), { kieu: "nut-xac-nhan" })));
  o.focus();
}

function veViec(v, nap, cu) {
  const V = `${D}/viec/${v.ma}`, viec = (duong, than) => bam(async () => { await goi("POST", V + duong, than); await nap(); });
  const phan = (p) => h("li", { class: "tm-phan " + p.trang_thai }, h("div", { class: "tm-dau" }, anhCg(p, "nho"), h("strong", {}, p.ten), h("span", { class: "huy" + (p.trang_thai === "dat" ? " tot" : p.trang_thai === "chua_dat" ? " cho" : "") }, TP[p.trang_thai]),
      p.lan > 0 && h("span", { class: "nho" }, `đã làm lại ${p.lan} lần`), (p.trang_thai === "dang" || p.trang_thai === "kiem") && h("span", { class: "xoay" })),
    h("details", { "data-mo": "p" + p.so, open: !!cu?.querySelector(`[data-mo="p${p.so}"][open]`) }, h("summary", { class: "nut-chu" }, p.giao.split("\n")[0]), h("p", { class: "van-tho" }, p.giao), h("p", { class: "nho" }, "Đạt khi:"), h("p", { class: "van-tho" }, p.tieu_chi), p.can.length > 0 && h("p", { class: "nho" }, `Dùng kết quả của phần ${p.can.join(", ")}.`)),
    p.nhan_xet && (p.trang_thai === "chua_dat" || p.lan > 0) && h("p", { class: "nho" }, "Người kiểm: " + p.nhan_xet), p.hoi_thoai && h("a", { class: "nut-chu", href: `#/tro-chuyen/${p.hoi_thoai}/${p.tin}` }, "Xem phần làm"),
    p.trang_thai === "chua_dat" && h("div", { class: "hang" }, nut("Nhận", viec(`/phan/${p.so}`, { nhan: true })), nut("Cho làm lại", () => hoiLoi("Làm lại phần của " + p.ten, "Dặn thêm điều gì?", async (loi) => { await goi("POST", `${V}/phan/${p.so}`, { nhan: false, loi }); await nap(); }))));
  const ket = v.ket && h("div", { class: "van-ban" });
  if (ket) veVao(ket, v.ket);
  return h("li", { class: "the-kinh ung-dung tm-viec" }, h("div", { class: "ud-ten" }, h("h3", {}, v.ten), h("span", { class: "huy" + (["hoi", "nghiem_thu", "loi"].includes(v.trang_thai) ? " cho" : "") }, TT[v.trang_thai])), h("p", { class: "nho" }, [v.ai, ngayGio(v.luc)].filter(Boolean).join(" · ")),
    v.de.length > v.ten.length + 1 && h("details", {}, h("summary", { class: "nut-chu" }, "Xem lời giao"), h("p", { class: "van-tho" }, v.de)), v.loi && h("p", { class: "nhac" }, v.loi),
    v.phan.length ? h("ol", { class: "tm-phan-ds" }, v.phan.map(phan)) : ["cho", "lam"].includes(v.trang_thai) && h("p", { class: "nho" }, "Trưởng nhóm sẽ chia phần khi tới lượt."),
    ket && (v.trang_thai === "nghiem_thu" ? ket : v.trang_thai === "xong" && h("details", {}, h("summary", { class: "nut-chu" }, "Xem kết quả"), ket)), v.nghi && v.trang_thai === "nghiem_thu" && h("p", { class: "nhac" }, "Người kiểm còn ngờ: " + v.nghi),
    v.trang_thai !== "xong" && h("div", { class: "hang" }, v.trang_thai === "nghiem_thu" && [nut("Nhận", viec("/nhan"), { kieu: "nut-xac-nhan" }), nut("Làm lại", () => hoiLoi("Làm lại", "Chỗ nào chưa được?", async (loi) => { await goi("POST", V + "/lam-lai", { loi }); await nap(); }))],
      v.trang_thai === "loi" && nut("Thử lại", viec("/lam-lai")), nut("Bỏ việc", viec("/bo"), { kieu: "nut-chu" })));
}

export const trang = [{ ma: "team", ten: "Team", bt: "team", trong: "chuyen-gia", thu: 4, rong: true, tu: "nhóm phòng ban giao việc", ta: "Một việc cần vài nghề: team tự chia phần, có người kiểm riêng, anh chị nhận kết quả.", cach: ["Bấm Lập team, chọn vài chuyên gia và một trưởng nhóm.", "Mở team rồi giao việc cho cả nhóm. Trưởng nhóm chia phần.", "Xong thì báo ở chuông, anh chị xem rồi nhận hay cho làm lại."], ve }];
