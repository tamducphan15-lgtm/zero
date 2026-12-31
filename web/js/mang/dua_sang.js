// Đưa một tệp sang trợ lý khác, và dòng "Bản gốc đã đổi" ở cả hai bên. Không có gì tự chép: lần nào cũng là người bấm.
import { h, bieu, nut, hop, bieuMau, oNhap, bao, baoLoi, khoiLoi } from "../dom.js";
import { hoiHop } from "../dau-hoi.js";
import { goi, lay, phien, tenTep } from "../goi.js";
import { Anh } from "../xung-ho.js";
import { matTroLy, aiDung } from "../doi-tro-ly.js";
import { diaTrang, luuHet, veTep } from "../tep/xem.js";

const D = "/dua-sang", q = (duong) => "duong=" + encodeURIComponent(duong);
const GIONG = { gia_von: "giống giá vốn", nguoi: "giống danh sách người" };
const keCot = (ds) => ds.map((x) => x.cot).join(", ");

// Các chỗ người phải xem trước khi khách nghe được. el: khối để bày, chon(): điều đã chốt cho từng chỗ. moi: đang đưa bản mới nên có cả cột thường
function oCot(ds, bang, moi) {
  const khongDoc = ds.some((x) => x.vi === "khong_doc"), nhieuTrang = new Set(ds.map((x) => x.trang)).size > 1;
  if (khongDoc) return { el: h("p", { class: "nho" }, `Zero không đọc được tệp này nên không biết trong đó có gì phải giấu khách. ${Anh()} xem kỹ rồi hãy đưa.`), chon: () => ds.map((x) => ({ trang: x.trang, cot: x.cot, bo: false })) };
  if (!bang) return { el: h("div", { class: "khoi" }, h("p", {}, h("strong", {}, moi ? "Bản mới có thêm chỗ khách không nên nghe" : "Trong tệp có chỗ khách không nên nghe")),
    h("ul", { class: "ds-dong" }, ds.slice(0, 6).map((x) => h("li", {}, x.cot, h("small", {}, GIONG[x.vi])))), ds.length > 6 && h("p", { class: "nho" }, `Và ${ds.length - 6} chỗ nữa.`),
    h("label", { class: "o-chon" }, h("input", { type: "checkbox", required: true, "data-loi": "Chưa đồng ý thì chưa đưa được. Hoặc xoá các dòng đó khỏi tệp trước." }), h("span", {}, "Khách nghe được những điều này"))), chon: () => ds.map((x) => ({ trang: x.trang, cot: x.cot, bo: false })) };
  const o = ds.map((x) => h("input", { type: "checkbox", checked: Boolean(x.vi) }));
  return { el: h("fieldset", { class: "ds-cot" }, h("legend", {}, moi ? "Bản mới có cột chưa xem. Bỏ cột nào?" : "Khách không nên thấy. Bỏ cột nào?"),
    ds.map((x, i) => h("label", { class: "o-chon" }, o[i], h("span", {}, "Bỏ cột ", h("strong", {}, x.cot), h("small", {}, [GIONG[x.vi], nhieuTrang && `trang ${x.trang}`].filter(Boolean).join(", "))))),
    h("p", { class: "nho" }, "Chỉ bỏ ở bản đưa sang. Tệp ở đây giữ nguyên.")), chon: () => ds.map((x, i) => ({ trang: x.trang, cot: x.cot, bo: o[i].checked })) };
}

const hoiTrung = (ten, ben) => new Promise((tra) => {
  let y = null;
  const chon = (v) => () => { y = v; d.close(); };
  const d = hop(`${ben} đã có ${ten}`, h("p", {}, "Giữ cả hai thì bên đó có hai tệp gần trùng tên, dễ dùng nhầm bản cũ. Thay thì bản cũ vẫn lấy lại được ở Các bản trước."), h("div", { class: "hang cuoi" }, nut("Thôi", chon(null)), nut("Giữ cả hai", chon(false)), nut("Thay", chon(true), { kieu: "nut-xac-nhan" })));
  d.addEventListener("close", () => tra(y));
});

async function moDua(duong) {
  let r;
  try { await luuHet(); r = await lay(`${D}?${q(duong)}`); } catch (e) { return baoLoi(e); }
  const ten = tenTep(duong), cac = r.toi.map((x) => ({ ...phien.toi.bo_nao.find((b) => b.ma === x.ma), viec: x.viec })).filter((x) => x.ten);
  if (!cac.length) return bao("Chưa có trợ lý nào khác để đưa sang.");
  let den = null, cot = null;
  const oViec = h("select", { name: "viec", onchange: () => veViecMoi() }), oTen = h("input", { type: "text", name: "viec_moi", maxlength: "60", autocomplete: "off" }), khungTen = oNhap("Tên việc mới", oTen), khungViec = h("div", { class: "khoi", hidden: true }, oNhap("Dùng cho việc nào?", oViec), khungTen);
  const khungCot = h("div", { hidden: true }), ghi = h("p", { class: "nho", hidden: true }), xem = h("div", { class: "tep-than ds-xem" });
  function veViecMoi() { khungTen.hidden = oViec.value !== ""; oTen.required = !khungTen.hidden; }
  function chonDen(x) {
    den = x; khungViec.hidden = false;
    oViec.replaceChildren(...x.viec.map((v) => h("option", { value: v.duong }, v.ten)), h("option", { value: "" }, "Việc mới"));
    oViec.value = x.viec[0]?.duong || ""; oTen.value = x.loai === "khach" ? "Bán hàng" : ""; oViec.closest(".o").hidden = !x.viec.length;
    veViecMoi();
    cot = x.loai === "khach" && r.kin.length ? oCot(r.kin, r.bang) : null;
    khungCot.hidden = !cot; khungCot.replaceChildren(...(cot ? [cot.el] : []));
    ghi.textContent = x.loai === "khach" ? "Zero dùng tệp này để trả lời khách." : x.ai.length > 1 ? `${x.ai.filter((t) => t !== phien.toi.nguoi.ten).join(", ")} sẽ đọc được tệp này.` : "";
    ghi.hidden = !ghi.textContent;
  }
  const dong = (x) => h("label", { class: "ds-ben" }, h("input", { type: "radio", name: "toi", value: x.ma, required: true, "data-loi": "Chọn một trợ lý.", onchange: () => chonDen(x) }), matTroLy(x, 32), h("span", { class: "tl-chu" }, h("strong", {}, x.ten), h("small", {}, x.loai === "khach" && h("span", { class: "huy" }, "Trả lời khách"), h("span", {}, aiDung(x)))));
  const d = hop(`Đưa ${ten} sang`, bieuMau([h("div", { class: "ds-cac", role: "radiogroup", "aria-label": "Trợ lý nhận" }, cac.map(dong)), khungViec, khungCot, ghi, h("section", { class: "ds-gi", "aria-label": "Trong tệp có gì" }, h("h3", {}, "Trong tệp có gì"), xem)], "Đưa sang", async () => {
    const chon = cot?.chon() || [], than = { duong, toi: den.ma, viec: oViec.value || null, viec_moi: oViec.value ? null : oTen.value.trim(), cot: chon };
    let ra = await goi("POST", D, than);
    if (ra.trung) { const thay = await hoiTrung(ra.trung, den.ten); if (thay == null) return; ra = await goi("POST", D, { ...than, thay }); }
    d.close();
    const bo = chon.filter((x) => x.bo);
    bao(`Đã đưa ${ten} sang ${den.ten}.${bo.length ? ` Đã bỏ cột ${keCot(bo)}.` : ""}`, { nutThem: ["Mở bên đó", async () => { await phien.doiNao(den.ma); location.hash = diaTrang(ra.duong); }] });
  }, nut("Thôi", () => d.close())));
  hoiHop(d, "dua-sang");
  if (cac.length === 1) { d.querySelector("[name=toi]").checked = true; chonDen(cac[0]); }
  try { await veTep(await lay("/tep/mo?" + q(duong)), xem); } catch (e) { xem.replaceChildren(khoiLoi(e)); }
}

export const viecTep = (t) => phien.toi?.bo_nao.length > 1 && ["ra", "Đưa sang trợ lý khác", () => moDua(t.duong)];

// ---------- bản gốc đổi ----------
async function duaLai(x, xong) {
  const gui = async (than) => {
    const r = await goi("POST", `${D}/${x.ma}/lai`, than);
    if (!r.hoi) { bao(`${x.den ? "Tệp ở đây" : r.ben} đã dùng bản mới. Bản cũ lấy lại được ở Các bản trước.`); xong(); }
    return r;
  };
  const r = await gui({});
  if (!r.hoi) return;
  const cot = r.hoi.length ? oCot(r.hoi, r.bang, true) : null;
  const d = hop(`Đưa bản mới của ${x.ten}`, bieuMau([r.sua_tay && h("p", {}, `Bản ở ${r.ben} đã có người sửa sau lần đưa trước. Đưa bản mới thì phần sửa đó không còn trong tệp, nhưng lấy lại được ở Các bản trước.`), cot?.el], "Đưa bản mới", async () => {
    const lai = await gui({ cot: cot?.chon() || [], biet_sua: r.sua_tay || null });
    d.close();
    if (lai.hoi) duaLai(x, xong).catch(baoLoi); // vừa có người sửa thêm trong lúc hộp này mở
  }, nut("Thôi", () => d.close())));
}

function dongBao(x, xong) {
  const bam = (viec) => async (e) => { const o = e.currentTarget; o.disabled = true; try { await viec(); } catch (er) { baoLoi(er); } o.disabled = false; };
  return x.mat
    ? h("li", {}, bieu("canh_bao", 16), h("span", {}, h("strong", {}, "Bản gốc không còn. "), `Không thấy ${x.ten} ở ${x.ben} nữa, nên Zero không biết bản ở đây còn đúng không.`), nut("Thôi nhắc", bam(async () => { await goi("DELETE", `${D}/${x.ma}`); xong(); }), { "aria-label": `Thôi nhắc về ${x.ten}` }))
    : h("li", {}, bieu("canh_bao", 16), h("span", {}, h("strong", {}, "Bản gốc đã đổi. "), x.den ? `${x.ten} ở ${x.ben} mới hơn bản ở đây.` : `${x.viec ? `Việc ${x.viec} của ${x.ben}` : x.ben} đang dùng bản cũ của ${x.ten}.`), nut("Đưa bản mới", bam(() => duaLai(x, xong)), { kieu: "nut-xac-nhan", "aria-label": `Đưa bản mới của ${x.ten}` }));
}

export function dauTep(t, napLai) {
  if (!(phien.toi?.bo_nao.length > 1)) return null;
  const o = h("ul", { class: "ds-bao", hidden: true, "aria-label": "Bản gốc đã đổi" });
  lay(`${D}/bao?${q(t.duong)}`).then((ds) => { o.hidden = !ds.length; o.replaceChildren(...ds.map((x) => dongBao(x, napLai))); }, () => {});
  return o;
}
