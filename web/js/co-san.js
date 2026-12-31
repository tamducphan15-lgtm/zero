// Phần "Có sẵn" của trang Kỹ năng và trang Quy định: mỗi tờ của harness một dòng, có câu nhờ mẫu bấm là chạy, nội dung gốc mở ra xem, và làm bản riêng. Tên và câu mẫu ở zero/co_san.py.
import { h, bieu, nut, hop, bieuMau, oNhap, bao, baoLoi, khoiLoi, conTrong, thuong } from "./dom.js";
import { goi, lay } from "./goi.js";
import { nhoNgay } from "./cuoc-moi.js";
import { veVao } from "./markdown.js";
import { anh } from "./xung-ho.js";

const GIAI = {
  "ky-nang": () => `Những việc Zero đã biết làm. Bấm câu mẫu là Zero làm luôn, hoặc gõ / trong ô trò chuyện để chọn. Nói bình thường cũng được, Zero tự chọn cách hợp.`,
  "bai-hoc": () => `Zero luôn theo những luật này. Điều ${anh()} dặn ở phần Của tôi thì đứng trên.`,
};

const LUAT_CHUNG = (x) => !x.ma.includes("/"); // luật áp cho mọi việc thì đổi bằng quy định, không có bản riêng

function hopBanRieng(x, nap) {
  const o = h("textarea", { name: "chu", rows: "4", required: true, maxlength: "3000", placeholder: "Trả lời ngắn, tối đa năm dòng." });
  const d = hop(`Bản riêng: ${x.ten}`, bieuMau([oNhap("Muốn làm khác ở chỗ nào", o, "Mỗi dòng một điều. Chỗ không ghi thì Zero vẫn làm như bản có sẵn.")], "Lưu", async () => {
    await goi("POST", "/cach-lam-rieng/ban-rieng", { ma: x.ma, chu: o.value });
    d.close(); await nap(); bao(`Đã có bản riêng của ${x.ten}. Sửa hay tắt ở trang Kỹ năng, phần Của tôi.`);
  }));
  o.focus();
}

function dong(x, nap) {
  const rieng = x.rieng && !x.rieng.tat && x.rieng, than = h("div", { class: "van-ban" }), ma = x.ma.split("/").pop();
  const chay = async (e) => { const b = e.currentTarget; b.disabled = true; try { await nhoNgay(x.mau, { ma, cach_lam: (rieng || x).duong }); } catch (er) { baoLoi(er); } b.disabled = false; };
  const mo = async (e) => { if (!e.target.open || than.childElementCount) return; try { veVao(than, (await lay("/cach-lam-rieng/goc?ma=" + encodeURIComponent(x.ma))).chu); } catch (er) { than.replaceChildren(khoiLoi(er)); } };
  return h("li", { class: "cs-dong" }, h("strong", {}, x.ten), rieng && h("span", { class: "huy tot" }, `Đang dùng bản riêng của ${anh()}`), h("p", { class: "nho" }, `Dùng khi ${x.khi_nao}`),
    x.mau && h("button", { type: "button", class: "nut-chu cs-mau", onclick: chay }, bieu("chat", 16), h("span", {}, x.mau)),
    h("details", { class: "viec-xong", ontoggle: mo }, h("summary", {}, bieu("mui_ten", 16), "Xem nội dung gốc"),
      h("div", { class: "cs-goc" }, h("div", { class: "ud-dau" }, h("p", { class: "nho" }, "Viết cho Zero đọc, không sửa được ở đây." + (LUAT_CHUNG(x) ? " Muốn khác đi thì thêm quy định ở phần Của tôi." : "")), LUAT_CHUNG(x) ? null : x.rieng ? h("a", { class: "nut", href: "#/ky-nang" }, "Mở bản riêng") : nut("Làm bản riêng của tôi", () => hopBanRieng(x, nap), { bt: "sua" })), than)));
}

// san: mọi tờ có sẵn; trang: "ky-nang" | "bai-hoc"; tim: chữ đang gõ ở ô tìm. Trả về các khối để đặt vào danh sách
export function veCoSan(san, trang, tim, nap) {
  const q = thuong(tim.trim()), hien = san.filter((x) => thuong(`${x.ten} ${x.khi_nao} ${x.mau}`).includes(q)), nhom = [...new Set(hien.map((x) => x.nhom))];
  if (!hien.length) return [conTrong("Không có gì khớp.")];
  return [h("p", { class: "nho" }, GIAI[trang]()), ...nhom.map((n) => h("section", { class: "the-kinh khoi" }, h("h2", {}, n), h("ul", { class: "qd-ds" }, hien.filter((x) => x.nhom === n).map((x) => dong(x, nap)))))];
}
