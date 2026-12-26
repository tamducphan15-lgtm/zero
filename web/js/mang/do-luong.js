// Trang Chất lượng: Zero đúng bao nhiêu, sai vì đâu, tốn bao nhiêu; và nút đưa câu đã sửa vào bộ đề của bộ não.
import { h, bieu, nut, khoiLoi, bao, baoLoi } from "../dom.js";
import { goi, lay, phien } from "../goi.js";
import { oSo, voiTruoc } from "../o-so.js";
import { ngayGio } from "../ngay-gio.js";

const ngayThang = (iso) => iso.slice(8, 10) + "/" + iso.slice(5, 7);
const tien = (n) => (n > 0 && n < 0.01 ? "dưới 0,01" : n.toLocaleString("vi-VN", { minimumFractionDigits: 2, maximumFractionDigits: 2 })) + " đô";
const so = (n) => String(n);

const SO = [ // khoá, tên, cách viết, tăng là tốt hay xấu, lệch bao nhiêu mới đáng nói, một ý giải thích, đơn vị
  ["dung_ngay", "Đúng ngay", so, true, 5, "Dùng được luôn, không phải sửa.", "trên 100 câu"],
  ["sua", "Phải sửa", so, false, 3, "Câu trả lời bị bảo là chưa đúng.", "trên 100 câu"],
  ["chan", "Tự bắt lỗi", so, null, 3, "Zero thấy sai và sửa trước khi giao.", "trên 100 câu"],
  ["tien", "Tiền một câu đúng", (n) => tien(n).replace(" đô", ""), false, 0.02, "Theo giá bán lẻ. Gói tháng không phải trả thêm.", "đô"],
  ["dem", "Nhớ sẵn", (n) => n + "%", true, 5, "Phần khỏi phải đọc lại. Tụt mạnh là chậm và tốn hơn."],
];
const NGUON = {
  model: ["Claude", "Claude dừng giữa chừng hoặc không viết được câu trả lời."], zero: ["Zero", "Lỗi trong chính Zero, cần sửa code."],
  ha_tang: ["Mạng và máy chủ", "Mất mạng, hết lượt, máy chủ Claude trục trặc hoặc Zero bị tắt. Thường gửi lại là được."],
  ung_dung: ["Ứng dụng đã nối", "Ứng dụng báo lỗi nên việc không xong."], khong_ro: ["Chưa rõ", "Câu hỏng từ trước khi Zero ghi nguồn lỗi."],
};
const BAT = { noi_xong: "nói đã làm mà chưa làm", hua_suong: "hứa làm sau", tep_khong_co: "đưa tệp không có", so_la: "số không thấy trong dữ liệu", giau_loi: "không nhắc bước hỏng", khong_tim: "nói không có mà chưa tra" };

const oDiem = ([khoa, ten, viet, cao, lech, giai, dv], nay, truoc) => oSo(nay[khoa] == null ? { ten, so: "Chưa đủ", giai: "Cần thêm vài câu trả lời nữa." }
  : { ten, so: viet(nay[khoa]), dv, giai, voi: truoc?.[khoa] == null ? null : Math.abs(nay[khoa] - truoc[khoa]) < lech ? { chu: "Như tuần trước" } : voiTruoc(nay[khoa], truoc[khoa], { viet, cao, ky: "tuần trước" }) });

function cot([khoa, ten, viet], tuan) {
  const ds = tuan.slice(tuan.findIndex((t) => t[khoa] != null));
  if (ds.filter((t) => t[khoa] != null).length < 2) return null; // một cột thì chưa có gì để so
  const cao = khoa === "dung_ngay" ? 100 : Math.max(...ds.map((t) => t[khoa] || 0));
  return h("figure", { class: "bieu-do" }, h("figcaption", { class: "nho" }, `${ten}, theo tuần`), h("ol", {}, ds.map((t) => {
    const co = t[khoa] != null;
    return h("li", { title: `Tuần từ ${ngayThang(t.tu)}: ${t.cau} câu` + (co ? `, ${ten.toLowerCase()} ${viet(t[khoa])}` : ", chưa đủ để tính") },
      h("span", { class: "bd-so" }, co ? viet(t[khoa]).replace(" đô", "") : "ít"), h("span", { class: "bd-cot" + (co ? "" : " it"), style: `height:${co ? Math.max(2, (t[khoa] / cao) * 64) : 2}px` }), h("span", { class: "bd-ngay" }, ngayThang(t.tu)));
  })));
}

function veDiem(d) {
  const cuoi = d.tuan.findLastIndex((t) => t.cau >= d.du_cau), nay = d.tuan[cuoi], hienTai = d.tuan.at(-1);
  const goc = h("section", { class: "the-kinh khoi tren-giay", "aria-label": "Bảng điểm" });
  if (!nay) {
    goc.append(h("h2", {}, "Chưa đủ câu trả lời để chấm điểm"), h("p", {}, hienTai.cau ? `Tuần này mới có ${hienTai.cau} câu. ` : "Tuần này chưa có câu nào. ", `Một tuần cần ít nhất ${d.du_cau} câu thì con số mới đáng tin.`));
    return goc;
  }
  const laNay = nay === hienTai;
  goc.append(h("h2", {}, laNay ? `Tuần này, ${nay.cau} câu trả lời` : `Tuần từ ${ngayThang(nay.tu)}, ${nay.cau} câu trả lời`),
    ...(laNay ? [] : [h("p", { class: "nho" }, `Tuần này mới có ${hienTai.cau} câu, chưa đủ để tính nên đang hiện tuần gần nhất đủ ${d.du_cau} câu.`)]),
    h("dl", { class: "cac-so nam" }, SO.map((m) => oDiem(m, nay, d.tuan[cuoi - 1]))));
  const bd = [cot(SO[0], d.tuan), cot([SO[3][0], "Tiền một câu đúng (đô)", tien], d.tuan)].filter(Boolean);
  if (bd.length) goc.append(h("div", { class: "cl-bieu" }, bd));
  return goc;
}

function veViDau(d) {
  const dong = (ten, dem, giai, loi) => h("li", {}, h("div", { class: "cl-dong" }, h("strong", {}, ten), h("span", { class: "cl-dem" }, dem)), giai && h("p", { class: "nho" }, giai), loi && h("p", { class: "nho ba-dong", title: loi }, "Gần nhất: ", loi));
  return h("section", { class: "the-kinh khoi", "aria-label": "Sai vì đâu" }, h("h2", {}, "Sai vì đâu, trong bốn tuần qua"),
    d.hong.length ? h("ul", { class: "cl-ds" }, d.hong.map((x) => dong(NGUON[x.nguon]?.[0] || x.nguon, `${x.so} câu hỏng`, NGUON[x.nguon]?.[1], x.gan_nhat))) : h("p", {}, d.tuan.slice(-4).some((t) => t.cau) ? "Không có câu nào hỏng giữa chừng." : "Chưa có câu nào để xem."),
    d.bat.length > 0 && h("p", {}, "Bộ kiểm hay bắt: ", d.bat.map((b) => `${BAT[b.loai] || b.loai} (${b.so})`).join(", "), "."),
    d.cong_cu.length > 0 && h("h3", {}, "Công cụ hay hỏng nhất"),
    d.cong_cu.length > 0 && h("ul", { class: "cl-ds" }, d.cong_cu.map((c) => dong(c.ten, `${c.hong} trong ${c.tong} lần`, null, c.loi))));
}

function veChung(c) {
  return h("section", { class: "the-kinh khoi", "aria-label": "Bộ đề chuẩn" }, h("h2", {}, `Bộ đề chuẩn: đúng ${c.thuong.dat + c.kin.dat} trong ${c.thuong.tong + c.kin.tong} câu`),
    h("p", {}, `Câu thường đúng ${c.thuong.dat} trong ${c.thuong.tong}, câu giữ kín đúng ${c.kin.dat} trong ${c.kin.tong}. Câu giữ kín không ai xem khi sửa Zero: nhóm này thấp hơn hẳn thì Zero mới chỉ thuộc đề.`),
    h("p", { class: "nho" }, c.so_sanh), c.truot.length > 0 && h("p", { class: "nho" }, "Trượt: ", c.truot.join("; "), "."),
    h("p", { class: "nho" }, `Đo ${ngayGio(c.luc)}, bản code ${c.ban}, lời dẫn ${c.dan}, ${c.model}, hết ${tien(c.tien)}.`));
}

function veDe(d, nap) {
  const l = d.lan, xoa = async (e) => {
    e.currentTarget.disabled = true;
    try { await goi("DELETE", "/de/" + d.ma); } catch (x) { baoLoi(x); }
    nap();
  };
  const doi = l && d.truoc && l.dat !== d.truoc.dat ? (l.dat ? " Lần trước chưa đạt." : " Lần trước đạt.") : "";
  return h("li", {}, h("p", { class: "ba-dong", title: d.cau }, h("strong", {}, d.cau)), h("p", { class: "nho nhieu-dong" }, "Phải đạt: ", d.dat_la),
    h("div", { class: "hang" }, l ? h("span", { class: "huy " + (l.dat ? "tot" : "loi") }, l.dat ? "Đạt" : "Chưa đạt") : h("span", { class: "huy" }, "Chưa chạy"), l && h("span", { class: "nho cl-vi" }, l.vi_sao, doi, " ", ngayGio(l.luc)),
      nut("Bỏ câu này", xoa, { bt: "xoa", kieu: "nut-chu day" })));
}

function veBoDe(d, nap) {
  const t = d.dang_do, chay = nut(t?.dang ? "Đang chạy" : "Chạy bộ đề", async () => {
    chay.disabled = true;
    try { await goi("POST", "/de/chay"); } catch (e) { baoLoi(e); }
    nap();
  }, { bt: "thu_lai", disabled: !!t?.dang, title: "Hỏi lại từng câu ở lượt sạch, model khác chấm" });
  return h("section", { class: "the-kinh khoi", "aria-label": "Bộ đề của bộ não này" }, h("h2", {}, "Bộ đề của bộ não này"),
    d.de.length ? h("div", { class: "hang" }, chay, h("span", { class: "nho", role: "status" }, t?.dang ? `Xong ${t.xong} trong ${t.tong} câu, đúng ${t.dat}.` : t ? `Lần vừa chạy: đúng ${t.dat} trong ${t.tong} câu.` : `${d.de.length} câu đã từng sai. Chạy lại sau mỗi lần Zero thay đổi.`))
      : h("p", {}, "Chưa có câu nào. Sửa một câu trả lời, rồi bấm ", h("strong", {}, "Thêm vào bộ đề"), " dưới câu trả lời mới. Từ đó Zero có thể hỏi lại câu này để xem còn sai không."),
    t?.dang && h("progress", { max: t.tong, value: t.xong, "aria-label": "Tiến độ chạy bộ đề" }), t?.loi && !t.dang && khoiLoi({ loi: t.loi }), d.de.length > 0 && h("ul", { class: "cl-ds" }, d.de.map((x) => veDe(x, nap))));
}

async function trangChatLuong(goc) {
  const than = h("div", { class: "ds-the chat-luong" });
  goc.append(than);
  let hen;
  async function nap() {
    clearTimeout(hen);
    let d;
    try { d = await lay("/chat-luong"); } catch (e) { than.replaceChildren(khoiLoi(e, nap)); return; }
    than.replaceChildren(...[veDiem(d), veViDau(d), d.chung && veChung(d.chung), veBoDe(d, nap)].filter(Boolean));
    if (d.dang_do?.dang) hen = setTimeout(() => goc.isConnected && nap(), 1500);
  }
  await nap();
}

export const trang = [{ get ta() { return "Zero trả lời đúng tới đâu, sai vì đâu." + (phien.toi?.nguoi.la_chu ? " Tiền thì xem ở thẻ Chi phí." : ""); }, ma: "chat-luong", ten: "Chất lượng", bt: "do_luong", get trong() { return phien.toi?.nguoi.la_chu ? "model" : "tri-nho"; }, thu: 20, ve: trangChatLuong }];

// Chỉ hiện dưới câu trả lời lại sau khi bị sửa.
export const nutTin = (tin) => {
  if (!tin.sua_cach && !(tin.bai_hoc || []).some((b) => b.cau_hoi && (b.lan || b.nguon === "nguoi"))) return null;
  const n = nut("Thêm vào bộ đề", async () => {
    n.disabled = true;
    try { await goi("POST", "/de", { tin: tin.ma }); n.replaceChildren(bieu("xong"), "Đã vào bộ đề"); bao("Đã thêm vào bộ đề.", { nutThem: ["Xem", () => { location.hash = "#/chat-luong"; }] }); } catch (e) { n.disabled = false; baoLoi(e); }
  }, { bt: "do_luong", kieu: "nut-chu", title: "Để dành câu này, sau này hỏi lại xem Zero còn sai không" });
  return n;
};
