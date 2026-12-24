// Mục tiêu: hộp đặt tiêu chí khi gõ /muc-tieu, và thẻ "Zero đang hướng tới" trên câu trả lời.
import { h, bieu, nut, bieuMau, oNhap, hop, baoLoi } from "../dom.js";
import { goi } from "../goi.js";

const cauCua = (d) => `${d.viec}\n\nĐạt khi:\n${d.tieu_chi.map((t) => "- " + t).join("\n")}`;

function hoiTieuChi(soan, d, tep) {
  const viec = h("textarea", { rows: "2", required: true, value: d.viec }), tc = h("textarea", { rows: "4", required: true, value: d.tieu_chi.join("\n"), placeholder: "Tệp bai.md dưới 200 chữ\nCó địa chỉ và giờ mở cửa" });
  const vong = h("input", { type: "number", min: "1", max: "20", required: true, value: String(d.vong) }), tien = h("input", { type: "number", min: "0", step: "0.5", value: d.ngan_sach ? String(d.ngan_sach) : "", placeholder: "Không đặt" });
  const x = hop("Làm tới khi đạt", bieuMau([oNhap("Việc cần đạt", viec), oNhap("Đạt khi", tc, "Mỗi dòng một điều kiểm được: con số, tên tệp, phần phải có. Sau mỗi vòng, một phiên riêng mở kết quả ra chấm từng dòng."),
    h("div", { class: "cg-hai" }, oNhap("Tối đa mấy vòng", vong), oNhap("Ngân sách, đô la", tien, "Tính theo giá API, chỉ để biết lúc dừng."))], "Bắt đầu", async () => {
    const g = { viec: viec.value.trim(), tieu_chi: tc.value.split("\n").map((t) => t.replace(/^\s*[-*•]\s*/, "").trim()).filter(Boolean), vong: Number(vong.value), ngan_sach: Number(tien.value) || 0 };
    x.close();
    await soan.viec.gui(cauCua(g), tep, { lenh: { ma: "goal", ...g } }).catch(() => soan.dien("/muc-tieu " + cauCua(g)));
  }, nut("Thôi", () => { x.close(); soan.dien("/muc-tieu " + (d.viec ? cauCua(d) : "")); })));
  (d.viec ? tc : viec).focus();
}

export const lenh = [{ ma: "muc-tieu", cu: "goal", thu: 2, ten: "Làm tới khi đạt tiêu chí", goi: "việc cần đạt, rồi đặt tiêu chí", nhanTep: true, chay: async (soan, chu, tep) => {
  const d = await goi("POST", "/lenh/goal", { chu });
  if (d.viec && d.tieu_chi.length) return soan.viec.gui(cauCua(d), tep, { lenh: { ma: "goal", ...d } });
  hoiTieuChi(soan, d, tep);
} }];

const TT = { lam: "đang làm", kiem: "đang có người kiểm riêng chấm", dat: "đã đạt", het_vong: "hết số vòng mà chưa đạt", het_tien: "hết ngân sách mà chưa đạt", hong: "dừng giữa chừng" };
export function dauTin(tin, khung) {
  const d = tin.mang?.dich;
  if (!d) return null;
  const cuoi = d.lan.at(-1)?.ket || [], dang = tin.trang_thai === "dang", dat = cuoi.filter((k) => k.dat).length;
  const o = h("section", { class: "dich " + (d.trang_thai === "dat" ? "dat" : dang ? "" : "chua"), "aria-label": "Mục tiêu" },
    h("div", { class: "dich-dau" }, bieu("dich", 18), h("strong", {}, d.trang_thai === "dat" ? "Đã tới đích" : "Zero đang hướng tới"), h("span", { class: "nho" }, `Vòng ${d.vong} trên ${d.toi_da}, ${dang || d.trang_thai === "dat" ? TT[d.trang_thai] : TT[d.trang_thai === "lam" || d.trang_thai === "kiem" ? "hong" : d.trang_thai]}`)),
    h("p", {}, d.viec),
    h("ol", {}, d.tieu_chi.map((t, i) => h("li", { class: cuoi[i] ? (cuoi[i].dat ? "dat" : "chua") : "" }, cuoi[i] ? bieu(cuoi[i].dat ? "xong" : "dong", 15) : h("i", { "aria-hidden": "true" }), h("span", {}, t, h("span", { class: "an-mat" }, cuoi[i] ? (cuoi[i].dat ? ", đạt" : ", chưa đạt") : ", chưa chấm"), cuoi[i] && h("span", { class: "nho ba-dong", title: cuoi[i].vi_sao }, cuoi[i].vi_sao))))),
    d.loi && h("p", { class: "nho" }, d.loi),
    d.lan.length > 1 && h("details", {}, h("summary", { class: "nut-chu" }, bieu("mui_ten", 14), `Xem ${d.lan.length} vòng đã chấm`), h("ul", { class: "dich-vong" }, d.lan.map((l) => h("li", {}, h("strong", {}, `Vòng ${l.vong}: đạt ${l.ket.filter((k) => k.dat).length} trên ${l.ket.length}. `), l.ket.map((k, i) => !k.dat && h("p", { class: "nho" }, `${i + 1}. ${k.vi_sao}`)))))),
    d.ngan_sach > 0 && h("p", { class: "nho" }, `Đã dùng ${d.tien.toLocaleString("vi-VN", { maximumFractionDigits: 2 })} trên ${d.ngan_sach.toLocaleString("vi-VN")} đô la.`));
  if (!dang && d.trang_thai !== "dat" && !khung.chiXem) {
    const n = nut(`Làm tiếp ${d.toi_da} vòng nữa`, async () => { n.disabled = true; try { khung.themCau(await goi("POST", `/dich/${tin.ma}/tiep`)); } catch (e) { n.disabled = false; baoLoi(e); } }, { bt: "thu_lai" });
    o.append(h("div", { class: "hang" }, n, h("span", { class: "nho" }, `Đang đạt ${dat} trên ${d.tieu_chi.length} tiêu chí.`)));
  }
  return o;
}
