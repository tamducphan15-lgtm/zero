// Khối Cập nhật Zero ở trang Cài đặt. Bản đã qua bài kiểm trên máy này: bấm một lần là xong. Bản chưa qua: kiểm trước, đạt rồi bấm chuyển.
import { h, bieu, nut, khoiLoi, baoLoi, hop, lucNao, baoLau } from "../dom.js";
import { goi, lay } from "../goi.js";

const CHO_MO_LAI = 180000; // Zero im lâu hơn chừng này thì thôi đợi, nói cho người ta biết

function daQua({ luc, so }) {
  const [gio, ngay] = lucNao(luc, true).split(" ").reverse();
  return `Bản này đã qua ${so.toLocaleString("vi-VN")} bài kiểm lúc ${gio} ${!ngay ? "hôm nay" : /\d/.test(ngay) ? `ngày ${ngay}` : "hôm qua"} trên máy này.`;
}

let nho = null; // câu trả lời lần trước: mở lại trang thì bày ngay, hỏi lại rồi thay tại chỗ
function ve() {
  const o = h("div", { class: "khoi" }, h("p", { class: "nho" }, "Đang xem có bản mới không"));
  let hen, truoc, imTu, batDau;
  async function nap(cu) {
    clearTimeout(hen);
    let r;
    try { r = cu?.viec ? cu : nho = await lay("/cap-nhat"); } catch (e) {
      if (truoc && !o.isConnected) return;
      if (truoc?.sang && e.ma === 401) return location.reload();
      imTu ||= Date.now();
      if (!truoc?.dang || Date.now() - imTu > CHO_MO_LAI) { truoc = imTu = null; return o.replaceChildren(khoiLoi(e, nap)); }
      hen = setTimeout(nap, 500);
      return;
    }
    if (truoc && !o.isConnected) return; // người ta đã sang trang khác: không tải lại trang đó
    const v = r.viec, san = v.san && v.san === r.den, nhanh = r.da_kiem;
    imTu = null;
    if (truoc?.dang && truoc.sang && !v.dang && !v.loi && !v.da_chuyen) return location.reload();
    if (v.dang) hen = setTimeout(nap, 1000);
    if (v.dang && truoc?.dang && truoc.thu === v.thu) return;
    batDau = v.dang ? batDau || Date.now() - r.giay * 1000 : 0;
    truoc = v;
    const bam = (duong, than) => async () => { await goi("POST", duong, than); await nap(); };
    const xong = r.tu_mo_lai ? "Zero sao lưu, tắt rồi tự mở lại." : "Zero sao lưu rồi chuyển. Sau đó anh chị đóng cửa sổ Zero và mở lại.";
    const hoi = (tieuDe, nhan, lam) => nut(nhan, () => {
      const d = hop(tieuDe, h("p", {}, `${xong} Bản mới không mở được thì Zero tự về bản cũ, dữ liệu giữ nguyên.`), h("div", { class: "hang cuoi" }, nut("Để sau", () => d.close()),
        nut(nhan, async (e) => { e.currentTarget.disabled = true; try { await lam(); } catch (x) { baoLoi(x); } d.close(); }, { kieu: "nut-xac-nhan" })));
    }, { kieu: "nut-xac-nhan" });
    o.replaceChildren(...[r.nay && h("div", {}, h("p", {}, `Đang chạy bản ngày ${r.nay}.`), h("details", { class: "nho" }, h("summary", {}, "Chi tiết cho người làm phần mềm"), h("p", {}, `Mã bản ${r.ma}`))), r.truoc?.trang_thai === "ve_cu" && h("p", { class: "con-nghi" }, bieu("canh_bao", 16), h("span", {}, `Lần cập nhật ${lucNao(r.truoc.luc, true)} không mở được nên Zero đã về bản cũ.`)),
      v.da_chuyen ? h("p", { role: "status" }, h("strong", {}, "Đã chuyển sang bản mới. Đóng cửa sổ Zero rồi mở lại để dùng.")) : r.ly_do ? h("p", {}, r.ly_do) : !r.den ? h("p", { class: "nho" }, "Đây là bản mới nhất.") : [h("p", {}, h("strong", {}, r.moi.length ? `Có bản mới, ${r.moi.length} thay đổi:` : "Có bản mới.")), h("ul", { class: "cn-moi" }, r.moi.map((t) => h("li", {}, t)))],
      v.dang && dangLam(v), v.loi && khoiLoi({ loi: v.loi, cach_sua: v.cach_sua }),
      r.den && !r.ly_do && !v.dang && !v.da_chuyen && [
        h("p", { class: "nho" }, san ? "Bản mới đã qua hết bài kiểm và mở được bản sao dữ liệu của máy này." : nhanh ? daQua(nhanh) : "Bản này chưa qua bài kiểm trên máy này nên phải kiểm trước, mất vài phút. Trong lúc đó anh chị vẫn dùng Zero bình thường."),
        h("div", { class: "hang" }, san ? hoi("Chuyển sang bản mới?", "Chuyển sang bản mới", bam("/cap-nhat/chuyen", { den: r.den })) : nhanh ? hoi("Cập nhật Zero?", "Cập nhật", bam("/cap-nhat/kiem", { chuyen: true }))
          : nut("Kiểm bản mới", async (e) => { const b = e.currentTarget; b.disabled = true; try { await bam("/cap-nhat/kiem")(); } catch (x) { o.append(khoiLoi(x)); } b.disabled = false; }, { kieu: "nut-xac-nhan" }))]].flat().filter(Boolean));
  }
  function dangLam(v) {
    const dem = h("span", {}, baoLau(Date.now() - batDau)), nhip = setInterval(() => { if (!dem.isConnected) return clearInterval(nhip); dem.textContent = baoLau(Date.now() - batDau); }, 1000);
    return h("div", {}, h("p", { role: "status" }, h("span", { class: "xoay" }), ` Bước ${v.thu || 1} trên ${v.tong}: ${v.buoc || "Đang chuẩn bị"}`),
      h("p", { class: "nho" }, "Đã mất ", dem, v.sang ? ". Zero mở lại xong thì trang tự tải lại." : ". Trang khác vẫn dùng bình thường."));
  }
  const cu = nho; nap(cu).then(() => cu && nap());
  return o;
}

export const caiDat = [{ ten: "Cập nhật Zero", thu: 90, chiChu: true, ve }];
