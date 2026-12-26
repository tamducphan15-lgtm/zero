// Trang Chi phí: tốn bao nhiêu, vì đâu, gói Claude còn bao nhiêu, đặt trần, ba chỗ tốn nhất kèm cách bớt.
import { h, bieu, nut, NET, khoiLoi, bao, bieuMau, oNhap } from "../dom.js";
import { goi, lay } from "../goi.js";
import { cacSo } from "../o-so.js";
import { ngayGio } from "../ngay-gio.js";

NET.chi_phi = "M12 2v20M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6";
const so = (n) => (n > 0 && n < 0.01 ? "dưới 0,01" : n.toLocaleString("vi-VN", { minimumFractionDigits: 2, maximumFractionDigits: 2 })), tien = (n) => so(n) + " đô";
const chu = (n) => (n >= 1e6 ? (n / 1e6).toLocaleString("vi-VN", { maximumFractionDigits: 1 }) + " triệu" : n >= 1e3 ? Math.round(n / 1e3).toLocaleString("vi-VN") + " nghìn" : String(n));
const ngayThang = (iso) => iso.slice(8, 10) + "/" + iso.slice(5, 7);
const KY = [[1, "Hôm nay"], [7, "7 ngày"], [30, "30 ngày"], [90, "90 ngày"]];
const CHIEU = [["nguon", "Nguồn"], ["viec", "Việc"], ["chuyen_gia", "Ai làm"], ["model", "Model"], ["bo_nao", "Bộ não"]];

async function ve(goc) {
  let ky = 30, chieu = "nguon", r;
  const than = h("div", { class: "khoi" });
  const chon = (ten, ds, dang, doi) => h("div", { class: "chon-tong cp-chon", role: "radiogroup", "aria-label": ten }, ds.map(([m, t]) => h("label", {}, h("input", { type: "radio", name: ten, value: m, checked: m === dang, onchange: () => doi(m) }), h("span", {}, t))));
  goc.append(chon("Kỳ", KY, ky, (m) => { ky = m; nap(); }), than);
  async function nap() {
    try { r = await lay("/chi-phi?ngay=" + ky); } catch (e) { return than.replaceChildren(khoiLoi(e, nap)); }
    than.replaceChildren(...[tong(), goiThang(), r.ton.length > 0 && tonNhat(), r.ngay.length > 1 && r.lan > 0 && theoNgay(), r.lan > 0 && bocTach(), tran()].filter(Boolean));
  }

  const tong = () => { const khach = r.nguon.find((x) => x.ten === "Bot khách"), san = r.nguon.find((x) => x.ten === "Soạn sẵn cho khách"); return h("section", { class: "the-kinh khoi tren-giay chat-luong", "aria-label": "Tổng" }, cacSo([
    { ten: "Bộ não này", so: so(r.tong), dv: "đô", giai: `${r.lan.toLocaleString("vi-VN")} lượt dùng AI, kể cả việc nền.${khach ? ` Bot khách ${tien(khach.tien)}.` : ""}${san ? ` Soạn sẵn cho khách ${tien(san.tien)}, chừng ${tien(san.tien / san.lan)} một câu.` : ""}` },
    { ten: "Hôm nay, cả máy", so: so(r.hom_nay), dv: "đô", giai: `Tháng này ${tien(r.thang_nay)}.` },
    r.ca_may !== r.tong && { ten: `Cả máy, ${KY.find(([m]) => m === ky)[1].toLowerCase()}`, so: so(r.ca_may), dv: "đô", giai: "Cộng mọi bộ não." },
    { ten: "Chữ AI đã đọc", so: chu(r.vao), giai: r.vao ? `${Math.round((r.dem / r.vao) * 100)}% là phần nhớ sẵn, rẻ hơn nhiều.` : null }]),
    h("p", { class: "nho" }, "Tính theo giá bán lẻ của Claude. Dùng gói tháng thì không phải trả thêm: con số này cho biết gói đang được dùng nhiều hay ít.",
      r.khong_tien.lan > 0 && ` ${r.khong_tien.lan} lượt không kèm giá (ChatGPT, hay máy gọi bằng khoá), ${chu(r.khong_tien.chu)} chữ, chưa cộng vào đây.`)); };

  const goiThang = () => h("section", { class: "the-kinh khoi", "aria-label": "Gói Claude" }, h("h2", {}, "Gói Claude"), r.goi.length ? h("ul", { class: "cp-goi" }, r.goi.map((g) => {
    const phan = g.da_qua ? 0 : Math.round(g.dung * 100);
    return h("li", { class: phan >= 80 ? "nhieu" : null }, h("div", { class: "cl-dong" }, h("strong", {}, g.ten), h("span", { class: "cl-dem" }, g.da_qua ? "Đã có lượt mới" : `Đã dùng ${phan}%`)), h("progress", { max: "100", value: phan, "aria-label": g.ten }),
      h("p", { class: "nho" }, g.da_qua ? "Số mới sẽ có ở câu trả lời tới." : `Có lượt lại lúc ${ngayGio(g.het_han)}. Claude báo lúc ${ngayGio(g.luc)}.`));
  })) : h("p", {}, "Chưa có số. Claude báo số này ở mỗi câu trả lời, hỏi Zero một câu là có."));

  const tonNhat = () => h("section", { class: "the-kinh khoi", "aria-label": "Ba chỗ tốn nhất" }, h("h2", {}, r.ton.length > 1 ? `${r.ton.length} chỗ tốn nhất` : "Chỗ tốn nhất"), h("ol", { class: "cl-ds cp-ton" }, r.ton.map((t) => h("li", {},
    h("div", { class: "cl-dong" }, h("strong", {}, t.ten), h("span", { class: "cl-dem" }, `${tien(t.tien)}, ${t.phan}%`)), h("p", { class: "nho" }, `${t.loai} · ${t.gom}`), h("p", {}, t.cach), h("div", { class: "hang" }, t.doi && h("a", { class: "nut", href: "#/model" }, bieu("model", 16), `Đổi sang ${t.doi}`), t.mo && h("a", { class: "nut-chu", href: t.mo }, "Mở", bieu("mui_ten", 14)))))));

  const theoNgay = () => {
    const co = r.tong > 0, gia = (n) => (co ? n.tien : n.chu), cao = Math.max(...r.ngay.map(gia)) || 1, viet = (n) => (co ? tien(n.tien) : chu(n.chu) + " chữ"), dinh = r.ngay.reduce((a, b) => (gia(b) > gia(a) ? b : a));
    return h("section", { class: "the-kinh khoi", "aria-label": "Theo ngày" }, h("h2", {}, "Theo ngày"), h("p", { class: "nho" }, `Nhiều nhất là ngày ${ngayThang(dinh.ngay)}, ${viet(dinh)}.`),
      h("ol", { class: "cp-ngay" }, r.ngay.map((n) => h("li", { title: `${ngayThang(n.ngay)}: ${viet(n)}, ${n.lan} lượt`, "aria-hidden": n.lan ? null : "true" }, n.lan > 0 && h("span", { class: "an-mat" }, `${ngayThang(n.ngay)}: ${viet(n)}`), h("span", { class: "cp-cot", style: `height:${gia(n) ? Math.max(3, (gia(n) / cao) * 100) : 0}%` })))),
      h("div", { class: "cp-truc", "aria-hidden": "true" }, h("span", {}, ngayThang(r.ngay[0].ngay)), h("span", {}, ngayThang(r.ngay.at(-1).ngay))));
  };

  function bocTach() {
    const o = h("ul", { class: "cp-tach" });
    const veDs = () => { const ds = r[chieu], cao = Math.max(...ds.map((x) => x.tien || x.chu / 1e9), 1e-9); o.replaceChildren(...(ds.length ? ds.map((x) => h("li", {}, h("div", { class: "cl-dong" }, h("span", {}, x.ten), h("span", { class: "cl-dem" }, x.tien ? tien(x.tien) : `${chu(x.chu)} chữ`, h("span", { class: "nho" }, ` · ${x.lan} lượt`))),
      h("span", { class: "cp-thanh", style: `width:${Math.max(0.5, ((x.tien || x.chu / 1e9) / cao) * 100)}%` }))) : [h("li", { class: "nho" }, "Kỳ này chưa có việc nào.")])); };
    veDs();
    return h("section", { class: "the-kinh khoi", "aria-label": "Tốn vào đâu" }, h("h2", {}, "Tốn vào đâu"), chon("Xem theo", CHIEU, chieu, (m) => { chieu = m; veDs(); }), o);
  }

  function tran() {
    const o = (n, v) => h("input", { type: "number", name: n, min: "0.01", step: "0.01", inputmode: "decimal", value: v ?? "", placeholder: "Không đặt" });
    const phanh = h("input", { type: "checkbox", name: "phanh", checked: r.dat.phanh });
    return h("section", { class: "the-kinh khoi", "aria-label": "Trần chi phí" }, h("h2", {}, "Đặt trần cho cả máy"), h("p", { class: "nho" }, "Tới 50, 80 và 100% thì Zero nhắc ở chuông và Telegram, mỗi mốc một lần."), bieuMau([h("div", { class: "cp-tran" }, oNhap("Mỗi ngày (đô)", o("ngay", r.dat.ngay)), oNhap("Mỗi tháng (đô)", o("thang", r.dat.thang))),
      h("label", { class: "o-chon" }, phanh, h("span", {}, "Chạm trần thì tắt việc tự chạy. Trò chuyện và lời nhắc vẫn chạy."))], "Lưu", async (f) => {
      const g = (k) => (f.elements[k].value ? +f.elements[k].value : null);
      await goi("PUT", "/chi-phi/tran", { ngay: g("ngay"), thang: g("thang"), phanh: phanh.checked }); bao("Đã lưu mức trần."); await nap();
    }));
  }
  await nap();
}

export const trang = [{ ta: "Tốn bao nhiêu tiền AI, vì việc gì, và đặt mức trần cho cả máy.", ma: "chi-phi", ten: "Chi phí", bt: "chi_phi", trong: "model", thu: 10, chiChu: true, tu: "tiền tháng này tốn bao nhiêu hạn mức", ve }];
