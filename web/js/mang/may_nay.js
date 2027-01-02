// Trang Máy này: sức khoẻ máy, chương trình Zero đang mở, dọn chương trình còn sót và tệp tạm.
import { h, nut, NET, khoiLoi, bao, baoLoi, hoiXoa, hop } from "../dom.js";
import { goi, lay, phien } from "../goi.js";
import { co } from "../tep/xem.js";
import { cacSo } from "../o-so.js";
import { anh } from "../xung-ho.js";
import { ngayGio } from "../ngay-gio.js";
import { oNhaZero } from "../nha-zero.js";

NET.may_nay = "M4 3h16a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2ZM8 21h8M12 17v4";
const bn = (p) => Math.round(p) + "%", lau = (s) => (s < 3600 ? `${Math.max(1, Math.round(s / 60))} phút` : s < 172800 ? `${Math.round(s / 3600)} giờ` : `${Math.round(s / 86400)} ngày`);
const thanh = (ten, phan) => h("progress", { max: "100", value: phan, "aria-label": ten });
const O_NHO = 20 * 1024 ** 3; // ổ ảo, thẻ nhớ: từ hai ổ trở lên thì gộp một ô
const SAP_DAY = 20 * 1024 ** 3; // ổ còn ít hơn chừng này chỗ trống mới đáng nhắc, ổ vài TB thì 5% vẫn còn rất nhiều

const sapDay = (d) => d.con < SAP_DAY && d.con / d.tong < 0.1;
// Một câu kết luận trước, số sau: máy có gì phải lo không
function ketLuan(r) {
  const lo = [r.canh?.hong && "Lớp canh đang hỏng nên Zero chưa gửi gì ra ngoài.", ...r.dia.filter(sapDay).map((d) => `Ổ ${d.o.replace(":", "")} sắp đầy, còn ${co(d.con)}.`), r.ram.dung / r.ram.tong >= 0.9 && "Bộ nhớ gần hết, Zero có thể chậm.", r.cpu >= 90 && "Máy đang bận hết sức nên Zero trả lời chậm hơn."].filter(Boolean);
  return lo.length ? lo.join(" ") : "Máy đang khoẻ, không có gì phải lo.";
}

// Lớp canh giữ cửa gửi ra ngoài: đang chạy hay đang hỏng, từ lúc nào, vì sao
const veCanh = (c) => c && h("section", { class: "the-kinh khoi", "aria-label": "Lớp canh" }, h("h2", {}, "Lớp canh"), h("p", {}, c.hong ? `Lớp canh đang hỏng từ ${ngayGio(c.tu * 1000)}: ${c.ly_do}.` : "Lớp canh đang chạy tốt."),
  h("p", { class: "nho" }, c.hong ? "Trong lúc này Zero không gửi gì ra ngoài. Zero đang tự thử lại, chạy lại thì báo ở chuông. Quá mười phút chưa được thì tắt Zero rồi mở lại." : "Phần này soát mọi thứ trước khi Zero gửi ra ngoài."));
// Số lần trước, nhớ trong máy người xem: mở trang là bày ngay kèm giờ đo, đo xong thì thay tại chỗ. Không giữ dòng lệnh hay đường dẫn, và nút nào làm việc trên số cũ thì khoá
const KHOA = () => "zero.may-nay." + phien.toi?.nguoi.ma, docNho = () => { try { return JSON.parse(localStorage.getItem(KHOA())) || {}; } catch { return {}; } };
const nho = (them) => { try { localStorage.setItem(KHOA(), JSON.stringify({ ...docNho(), ...them })); } catch { /* hết chỗ thì lần sau đợi như lần đầu */ } };
const khoaNut = (o) => o.querySelectorAll("button, input").forEach((x) => { x.disabled = true; });
async function ve(goc) {
  const than = h("div", { class: "khoi" }), oTat = h("section", { class: "the-kinh khoi", "aria-label": "Tắt Zero" }), oTam = h("section", { class: "the-kinh khoi", "aria-label": "Tệp tạm" }), oNha = oNhaZero();
  goc.append(than);
  let hen;
  async function nap() {
    clearTimeout(hen);
    if (!goc.isConnected) return;
    let r; try { r = await lay("/may-nay"); } catch (e) { return than.replaceChildren(khoiLoi(e, nap)); }
    nho({ luc: Date.now(), may: { ...r, con_sot: r.con_sot.map((c) => ({ ...c, lenh: "" })) } });
    veSo(r);
  }
  function veSo(r, luc) { // luc: giờ đo của số cũ, đang đo lại
    if (than.querySelector("input:checked")) { hen = setTimeout(nap, 8000); return; } // đang chọn để dừng: đừng vẽ lại dưới tay người ta
    const oDia = (d) => ({ ten: h("span", { class: "o-ten-o", title: d.o }, `Ổ ${d.o.split("/").pop() || d.o}`), so: co(d.con), dv: "trống", canh: sapDay(d), them: thanh(`Ổ ${d.o} đã dùng`, (1 - d.con / d.tong) * 100), giai: `Trên ${co(d.tong)}.${d.du_lieu ? " Dữ liệu của Zero nằm ở đây" + (sapDay(d) ? ", hết chỗ là không lưu được." : ".") : ""}` });
    const nho_ = r.dia.filter((d) => d.tong < O_NHO && !d.du_lieu), lon = nho_.length > 1 ? r.dia.filter((d) => !nho_.includes(d)) : r.dia, tenO = (d) => d.o.replace(":", "");
    const oKhac = nho_.length > 1 && { ten: "Ổ khác", so: co(nho_.reduce((t, d) => t + d.con, 0)), dv: "trống", canh: nho_.some(sapDay), them: thanh("Các ổ nhỏ đã dùng", (1 - nho_.reduce((t, d) => t + d.con, 0) / nho_.reduce((t, d) => t + d.tong, 0)) * 100), giai: `${nho_.map(tenO).join(", ")}, mỗi ổ dưới 20 GB.` };
    than.replaceChildren(h("section", { class: "the-kinh khoi tren-giay", "aria-label": "Sức khoẻ" }, h("h2", { class: "mn2-ket" }, ketLuan(r)), cacSo([...[...lon].sort((a, b) => sapDay(b) - sapDay(a)).map(oDia), oKhac,
      { ten: "Bộ nhớ", so: bn((r.ram.dung / r.ram.tong) * 100), dv: "đang dùng", canh: r.ram.dung / r.ram.tong >= 0.9, them: thanh("Bộ nhớ", (r.ram.dung / r.ram.tong) * 100), giai: `${co(r.ram.dung)} trên ${co(r.ram.tong)}, riêng Zero ${co(r.zero.ram)}.` },
      { ten: "Bộ xử lý", so: bn(r.cpu), dv: "đang dùng", canh: r.cpu >= 90, them: thanh("Bộ xử lý", r.cpu), giai: "Cao một lúc là thường." }]), h("p", { class: "nho" }, luc ? `Số đo lúc ${ngayGio(luc)}, đang đo lại.` : `Máy mở đã ${lau(Date.now() / 1000 - r.bat_may)}, Zero mở đã ${lau(Date.now() / 1000 - r.zero.tu)}.`)),
    veCanh(r.canh), h("section", { class: "the-kinh khoi", "aria-label": "Chương trình" }, h("h2", {}, "Zero đang mở"), r.zero.con.length ? h("ul", { class: "mn2-ds" }, r.zero.con.map((c) => h("li", {}, h("div", {}, h("strong", {}, c.ten), h("p", { class: "nho" }, [c.viec, `mở đã ${lau(c.lau)}`].filter(Boolean).join(" · "))), h("span", { class: "cl-dem" }, co(c.ram)))))
      : h("p", {}, "Không có chương trình nào ngoài chính Zero.")), conSot(r.con_sot));
    if (!oTat.firstChild || oTat.dataset.cu) oTat.replaceChildren(h("h2", {}, "Tắt Zero"), h("p", {}, `Zero chạy ngầm từ ${ngayGio(r.zero.tu)}. Đóng trình duyệt thì Zero vẫn chạy${r.tu_mo_lai ? ", bị tắt ngang thì tự mở lại" : ""}.`), h("div", { class: "hang" }, nut("Tắt Zero", hoiTat, { kieu: "nut-nguy" })));
    luc ? oTat.dataset.cu = "1" : delete oTat.dataset.cu;
    if (luc) return khoaNut(than);
    hen = setTimeout(nap, document.hidden ? 30000 : 8000);
  }
  function hoiTat() {
    const d = hop("Tắt Zero?", h("p", {}, `Việc theo lịch, bot và câu trả lời đang chạy đều ngừng cho tới khi ${anh()} mở lại Zero trên máy này.`), h("div", { class: "hang cuoi" }, nut("Để sau", () => d.close()),
      nut("Tắt Zero", async (e) => {
        e.currentTarget.disabled = true;
        try { await goi("POST", "/may-nay/tat"); } catch (x) { baoLoi(x); return d.close(); }
        clearTimeout(hen);
        document.body.replaceChildren(h("main", { class: "the-kinh khoi mn2-tat" }, h("h2", {}, "Zero đã tắt"), h("p", {}, "Muốn dùng lại thì mở thư mục Zero trên máy chạy Zero, bấm đúp Zero.cmd."), nut("Tải lại trang", () => location.reload())));
      }, { kieu: "nut-nguy" })));
  }
  function conSot(ds) {
    if (!ds.length) return h("section", { class: "the-kinh khoi", "aria-label": "Còn sót" }, h("h2", {}, "Còn sót lại"), h("p", {}, "Không có gì. Chương trình Zero mở trong một lượt mà còn chạy sau khi lượt xong sẽ hiện ở đây."));
    const o = ds.map((c) => h("input", { type: "checkbox", value: c.pid, checked: false, "aria-label": `Chọn ${c.ten}` }));
    const dung = nut("Dừng các mục đã chọn", () => {
      const chon = o.filter((x) => x.checked).map((x) => +x.value);
      if (!chon.length) return bao("Chưa chọn chương trình nào.");
      hoiXoa(`Dừng ${chon.length} chương trình?`, "Dừng ngay, không lưu giúp. Cửa sổ nào còn việc dở thì mở ra lưu trước.", "Dừng", async () => { const { so } = await goi("POST", "/may-nay/dung", { pid: chon }); o.forEach((x) => { x.checked = false; }); bao(`Đã dừng ${so} chương trình.`); await nap(); });
    });
    return h("section", { class: "the-kinh khoi", "aria-label": "Còn sót" }, h("h2", {}, "Còn sót lại"), h("p", { class: "nho" }, `Zero mở những chương trình này trong một lượt và chúng vẫn chạy. Có cửa sổ thì có thể ${anh()} đang dùng.`),
      h("ul", { class: "mn2-ds" }, ds.map((c, i) => h("li", {}, h("label", { class: "o-chon" }, o[i], h("span", {}, h("strong", {}, c.ten), h("span", { class: "nho mn2-lenh", title: c.lenh }, `${c.co_cua_so ? "Có cửa sổ · " : ""}từ ${ngayGio(c.luc)} · ${c.lenh}`))), h("span", { class: "cl-dem" }, co(c.ram))))), h("div", { class: "hang" }, dung,
        nut("Chọn mục không có cửa sổ", () => o.forEach((x, i) => { x.checked = !ds[i].co_cua_so; }), { kieu: "nut-chu" })));
  }
  async function napTam(san) { // san: danh sách nhớ từ lần trước, đang hỏi lại
    const dau = [h("h2", {}, "Tệp tạm quá hạn")];
    try {
      const ds = san || await lay("/may-nay/tam"); if (!san) nho({ tam: ds.map(({ loai, co: c, luc }) => ({ loai, co: c, luc, duong: "" })) });
      const nhom = Object.entries(Object.groupBy(ds, (x) => x.loai)), tong = ds.reduce((t, x) => t + x.co, 0);
      oTam.replaceChildren(...dau, ...(ds.length ? [h("p", {}, `${ds.length} món, ${co(tong)}. Đều do Zero tự sinh ra, không có tệp của ${anh()}.`), h("ul", { class: "cl-ds" }, nhom.map(([ten, x]) => h("li", {}, h("details", { class: "nho" }, h("summary", {}, `${ten}: ${x.length} món, ${co(x.reduce((t, y) => t + y.co, 0))}`), h("ul", { class: "mn2-tam" }, x.slice(0, 100).map((y) => h("li", {}, `${y.duong}, ${co(y.co)}, ${ngayGio(y.luc)}`))))))),
        h("div", { class: "hang" }, nut("Dọn hết", async (e) => { const b = e.currentTarget; b.disabled = true; try { const r = await goi("POST", "/may-nay/tam", { tep: ds.map((x) => x.duong) }); bao(`Đã dọn ${r.so} món, thêm ${co(r.co)} trống.`); } catch (x) { baoLoi(x); } await napTam(); }, { bt: "xoa" }))] : [h("p", {}, "Không có gì để dọn.")]));
      if (san) khoaNut(oTam);
    } catch (e) { oTam.replaceChildren(...dau, khoiLoi(e, () => napTam())); }
  }
  const cu = docNho();
  if (cu.may && cu.tam) { veSo(cu.may, cu.luc); await napTam(cu.tam); goc.append(oNha, oTam, oTat); napTam(); return nap(); }
  const tam = napTam();
  await nap(); await tam; goc.append(oNha, oTam, oTat); // khối trên vẽ xong mới đặt khối dưới, khỏi bị đẩy xuống
}

export const trang = [{ ma: "may-nay", bt: "may_nay", nhom: "may", thu: 2, tu: "tắt zero dừng khởi động lại thoát ổ đĩa bộ nhớ", ve }];
