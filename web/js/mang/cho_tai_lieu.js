// Khối "Tài liệu của Zero nằm ở đâu" ở Cài đặt: đường dẫn, mở, đổi chỗ, tiến độ dời, và trợ lý nào đang không thấy thư mục.
import { h, nut, hop, khoiLoi, bao } from "../dom.js";
import { goi, lay } from "../goi.js";
import { chonThuMuc } from "../chon-thu-muc.js";
import { canhMay, hopDoi, moThuMuc } from "../cho-tai-lieu.js";

function ve() {
  const o = h("div", { class: "khoi" });
  let hen;
  async function nap() {
    clearTimeout(hen);
    let r;
    try { r = await lay("/cho-tai-lieu"); } catch (e) { return o.replaceChildren(khoiLoi(e, nap)); }
    o.replaceChildren(...veKhoi(r, nap).filter(Boolean));
    if (r.viec.dang) hen = setTimeout(() => o.isConnected && nap(), 700);
  }
  nap();
  return o;
}

function veKhoi(r, nap) {
  const v = r.viec, mat = r.tro_ly.filter((t) => t.o === "mat"), doi = r.tro_ly.filter((t) => t.o === "cu" || t.o === "tot" && t.khac_cho), tatCa = r.tro_ly.map((t) => t.ten);
  const doiCho = () => chonThuMuc("Để tài liệu của Zero ở đâu", "Để ở đây", async (d) => { const x = await goi("POST", "/cho-tai-lieu/xem-cho", { cho: d }); if (x.cho === r.cho && !doi.length) throw { loi: "Tài liệu đang ở đúng chỗ này rồi." }; hopDoi({ cho: x.cho, dv: x.dam_may, chon: true, ten: tatCa }, nap); });
  if (v.dang) {
    const phan = v.tong ? Math.min(100, Math.round((v.xong / v.tong) * 100)) : 0;
    return [h("p", { role: "status" }, `Đang dời ${v.ten}, ${phan}%.`), h("progress", { max: "100", value: phan, "aria-label": "Tiến độ dời tài liệu" }), h("p", { class: "nho" }, "Cứ để Zero mở. Lỡ tắt giữa chừng thì tài liệu vẫn ở chỗ cũ.")];
  }
  return [h("p", { class: "ctl-duong" }, r.cho), r.dam_may && canhMay(r.dam_may, r.cho),
    h("p", { class: "nho" }, "Mỗi trợ lý một thư mục mang đúng tên. Thả tệp vào đó là trợ lý dùng được."),
    v.loi ? khoiLoi(v) : v.da > 0 && !doi.length && h("p", { role: "status" }, "Đã dời xong. Bản cũ tự bỏ ở lần mở Zero sau."),
    doi.length > 0 && h("p", {}, `${doi.map((t) => t.ten).join(", ")} chưa nằm ở đây.`),
    mat.length > 0 && h("ul", { class: "ds-nguoi cd-tl" }, mat.map((t) => h("li", {}, h("div", {}, h("strong", {}, t.ten), h("p", { class: "nho" }, `Không thấy thư mục ${t.duong}. Trợ lý này đang nghỉ tới khi thấy lại.`)), h("div", { class: "hang" },
      nut("Chỉ lại", () => chonThuMuc(`Thư mục của ${t.ten} giờ ở đâu`, "Là thư mục này", async (d) => { await goi("POST", "/cho-tai-lieu/chi-lai", { tro_ly: t.ma, cho: d }); bao(`Đã thấy lại tài liệu của ${t.ten}.`); await nap(); }), { "aria-label": `Chỉ lại thư mục của ${t.ten}` }),
      nut("Lấy lại", () => hoiLayLai(t, nap), { "aria-label": `Lấy lại tài liệu của ${t.ten}` }))))),
    h("div", { class: "hang" }, r.tai_cho && !doi.length && nut("Mở thư mục", () => moThuMuc("/cho-tai-lieu/mo-goc"), { bt: "thu_muc" }), doi.length > 0 && nut("Dời ra đây", () => hopDoi({ cho: r.cho, dv: r.dam_may, ten: doi.map((t) => t.ten) }, nap), { bt: "thu_muc" }), nut("Đổi chỗ", doiCho))];
}

const hoiLayLai = (t, nap) => {
  const d = hop(`Lấy lại tài liệu của ${t.ten}?`, h("div", { class: "khoi" }, h("p", {}, "Zero tạo lại thư mục và đưa mọi tệp về như lần làm việc cuối. Chỉ bấm khi thư mục đã bị xoá thật. Đang ở ổ chưa cắm hay vừa dời đi thì cắm lại, hoặc bấm Chỉ lại."), h("div", { class: "hang cuoi" }, nut("Thôi", () => d.close()),
    nut("Lấy lại", async () => { try { const { so } = await goi("POST", "/cho-tai-lieu/lay-lai", { tro_ly: t.ma }); bao(`Đã lấy lại ${so} tệp.`); } catch (e) { bao(e.loi, { loi: true }); } d.close(); await nap(); }, { kieu: "nut-xac-nhan" }))));
};

export const caiDat = [{ ten: "Tài liệu của Zero nằm ở đâu", thu: 5, chiChu: true, tu: "thư mục documents ổ đĩa dời đổi chỗ onedrive explorer tệp ở đâu", ve }];
