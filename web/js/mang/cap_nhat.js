// Khối Cập nhật Zero ở trang Cài đặt: xem có gì mới, kiểm trước, rồi mới chuyển.
import { h, bieu, nut, khoiLoi, bao, hoiXoa, lucNao } from "../dom.js";
import { goi, lay } from "../goi.js";

function ve() {
  const o = h("div", { class: "khoi" }, h("p", { class: "nho" }, "Đang xem có bản mới không"));
  let hen;
  async function nap() {
    clearTimeout(hen);
    let r;
    try { r = await lay("/cap-nhat"); } catch (e) { return o.replaceChildren(khoiLoi(e, nap)); }
    const v = r.viec, san = v.san && v.san === r.den;
    const lam = (viec) => async (e) => { const b = e.currentTarget; b.disabled = true; try { await viec(); } catch (x) { o.append(khoiLoi(x)); } b.disabled = false; };
    o.replaceChildren(...[r.nay && h("div", {}, h("p", {}, `Đang chạy bản ngày ${r.nay}.`), h("details", { class: "nho" }, h("summary", {}, "Chi tiết cho người làm phần mềm"), h("p", {}, `Mã bản ${r.ma}`))), r.truoc?.trang_thai === "ve_cu" && h("p", { class: "con-nghi" }, bieu("canh_bao", 16), h("span", {}, `Lần cập nhật ${lucNao(r.truoc.luc, true)} không mở được nên Zero đã về bản cũ.`)),
      r.ly_do ? h("p", {}, r.ly_do) : !r.den ? h("p", { class: "nho" }, "Đây là bản mới nhất.") : [h("p", {}, h("strong", {}, r.moi.length ? `Có bản mới, ${r.moi.length} thay đổi:` : "Có bản mới.")), h("ul", { class: "cn-moi" }, r.moi.map((t) => h("li", {}, t)))],
      v.dang && h("p", { role: "status" }, h("span", { class: "xoay" }), ` ${v.buoc || "Đang chuẩn bị"}. Trang khác vẫn dùng bình thường.`), v.loi && khoiLoi({ loi: v.loi, cach_sua: v.cach_sua }),
      r.den && !r.ly_do && !v.dang && h("div", { class: "hang" }, san ? nut("Chuyển sang bản mới", () => hoiXoa("Chuyển sang bản mới?", r.tu_mo_lai ? "Zero sao lưu, tắt rồi tự mở lại, chừng một phút. Không mở được thì tự về bản cũ." : "Zero sao lưu rồi chuyển. Sau đó anh chị đóng cửa sổ Zero và mở lại. Không mở được thì tự về bản cũ.", "Chuyển", async () => {
        const k = await goi("POST", "/cap-nhat/chuyen", { den: r.den });
        if (!k.tu_mo_lai) return bao("Đã chuyển. Đóng cửa sổ Zero rồi mở lại.", { lau: 20000 });
        o.replaceChildren(h("p", { role: "status" }, h("span", { class: "xoay" }), " Zero đang mở lại, trang tự tải khi xong."));
        await new Promise((x) => setTimeout(x, 4000));
        for (;;) { try { await lay("/toi"); return location.reload(); } catch (e) { if (e.ma === 401) return location.reload(); await new Promise((x) => setTimeout(x, 1500)); } }
      }), { kieu: "nut-xac-nhan" }) : nut("Kiểm bản mới", lam(async () => { await goi("POST", "/cap-nhat/kiem"); await nap(); }), { kieu: "nut-xac-nhan" })),
      san && h("p", { class: "nho" }, "Bản mới đã qua hết bài kiểm và mở được bản sao dữ liệu của máy này.")].flat().filter(Boolean));
    if (v.dang && o.isConnected) hen = setTimeout(nap, 2500);
  }
  nap();
  return o;
}

export const caiDat = [{ ten: "Cập nhật Zero", thu: 90, chiChu: true, ve }];
