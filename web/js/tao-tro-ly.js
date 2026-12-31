// Hộp Tạo trợ lý: làm gì, ai dùng được, tài liệu nào. Chỉ câu đầu bắt buộc.
import { h, nut, nutHinh, hop, bieuMau, oNhap, bao, khoiLoi } from "./dom.js";
import { hoiHop } from "./dau-hoi.js";
import { goi, lay, phien } from "./goi.js";
import { anh, Anh } from "./xung-ho.js";
import { hoaDau } from "./ngay-gio.js";
import { matTrung } from "./linh-vat/mat.js";
import { LOAI, MAU } from "./linh-vat/nhan-vat.js";
import { sangCuocMoi } from "./cuoc-moi.js";
import { taiLen, tepThat } from "./mang/tep.js";
import { co as coTep } from "./tep/xem.js";

const batKy = (ds, tru) => { const con = ds.filter((x) => !tru.includes(x)); return (con.length ? con : ds)[Math.floor(Math.random() * (con.length || ds.length))]; };
const hinhMoi = (tru = []) => { const ds = [...phien.toi.bo_nao, ...tru]; return { hinh: batKy(Object.keys(LOAI), ds.map((b) => b.hinh)), mau: batKy(Object.keys(MAU), ds.map((b) => b.mau)) }; };
const tenTu = (viec) => { const c = viec.trim().replace(/\s+/g, " "); return hoaDau(c.length <= 40 ? c : c.slice(0, 41).replace(/\s+\S*$/, "")); };

// Đổi hình của một trợ lý đang có: bấm tới khi ưng rồi lưu
export function chonHinh(b, luu) {
  let moi = b.hinh ? { hinh: b.hinh, mau: b.mau } : hinhMoi();
  const mat = h("div", { class: "tl-chon-hinh" }), ve = () => mat.replaceChildren(matTrung({ ma: b.ma, ten: b.ten, ...moi }, { co: 96, tam: "ranh" }));
  const d = hop("Đổi hình", bieuMau([mat, nut("Hình khác", () => { moi = hinhMoi([moi]); ve(); }, { bt: "thu_lai" })], "Dùng hình này", async () => { await luu(moi); d.close(); }, nut("Thôi", () => d.close())));
  ve();
}

export function taoTroLy() {
  let ve = hinhMoi(), tep = [], cacNguoi = [];
  const mat = h("span", { class: "tl-mat" }), viec = h("input", { type: "text", name: "viec", required: true, maxlength: "200", autocomplete: "off", placeholder: "Ví dụ: theo dõi công nợ" });
  const veMat = () => mat.replaceChildren(matTrung({ ma: "moi", ten: viec.value, ...ve }, { co: 64, tam: "ranh" }));
  const loai = () => d.querySelector("[name=loai]:checked").value;
  const oLoai = h("div", { class: "chon-tong", role: "radiogroup", "aria-label": "Trợ lý làm việc với ai" }, [["nha", "Người trong nhà"], ["khach", "Trả lời khách"]].map(([m, ten]) => h("label", {}, h("input", { type: "radio", name: "loai", value: m, checked: m === "nha", onchange: () => doi() }), h("span", {}, ten))));
  const ghiKhach = h("p", { class: "nho", hidden: true }, `Khách chưa thấy gì. ${Anh()} thử trước, ưng rồi mới bật.`);

  const oNguoi = h("div", { class: "tl-nguoi" }), ghiNguoi = h("p", { class: "nho" }), goiY = h("div", { class: "tl-goi-y", hidden: true });
  const chonNguoi = () => cacNguoi.filter((n) => oNguoi.querySelector(`[value="${n.ma}"]`)?.checked);
  const ghiTep = h("p", { class: "nho", role: "status" }), boTep = nutHinh("dong", "Bỏ các tệp vừa chọn", () => { tep = []; doi(); });
  const oChon = (nhan, them, tenTep) => { const o = h("input", { type: "file", multiple: true, class: "an-mat", tabindex: "-1", "aria-hidden": "true", ...them, onchange: () => { tep = [...tep, ...[...o.files].map((f) => ({ f, duong: tenTep(f) }))].filter((t) => tepThat(t.duong)); o.value = ""; doi(); } }); return [nut(nhan, () => o.click(), { bt: them.webkitdirectory === "" ? "thu_muc" : "tep" }), o]; };

  function doi() {
    const ai = chonNguoi(), ten = ai.map((n) => n.ten).join(", "), khach = loai() === "khach";
    ghiKhach.hidden = !khach;
    ghiNguoi.textContent = ai.length ? `${ten} sẽ thấy mọi tài liệu và quy định ở đây. Trò chuyện của ai người nấy thấy.` : `Chỉ mình ${anh()}. ${cacNguoi.length ? "Thêm người sau cũng được." : "Máy này chưa có ai khác."}`;
    ghiTep.textContent = tep.length ? `${tep.length.toLocaleString("vi-VN")} tệp, ${coTep(tep.reduce((t, x) => t + x.f.size, 0))}` : "Chưa có thì thả vào sau.";
    boTep.hidden = !tep.length;
    // Cùng người, cùng dữ liệu thì một trợ lý là đủ
    const can = JSON.stringify([phien.toi.nguoi.ten, ...ai.map((n) => n.ten)].sort()), co = !khach && !tep.length && viec.value.trim() && phien.toi.bo_nao.find((b) => b.loai === "nha" && JSON.stringify([...b.ai].sort()) === can);
    goiY.hidden = !co;
    if (co) goiY.replaceChildren(h("p", {}, h("strong", {}, co.ten), " cũng chỉ những người này dùng. Chung tài liệu thì làm luôn ở đó, khỏi tạo mới."), nut(`Làm ở ${co.ten}`, async () => { const cau = viec.value.trim(); d.close(); if (co.ma !== phien.boNao) await phien.doiNao(co.ma); sangCuocMoi(cau); }));
  }

  const mau = bieuMau([
    h("div", { class: "tl-dau" }, h("div", { class: "tl-mat-cot" }, mat, nut("Đổi hình", () => { ve = hinhMoi([ve]); veMat(); }, { kieu: "nut-chu" })), h("div", { class: "khoi" }, oNhap("Làm gì?", viec), oLoai, ghiKhach)),
    h("fieldset", { class: "tl-cau" }, h("legend", {}, "Ai dùng được?"), oNguoi, ghiNguoi, goiY),
    h("fieldset", { class: "tl-cau" }, h("legend", {}, "Tài liệu nào?"), h("div", { class: "hang" }, oChon("Chọn tệp", {}, (f) => f.name), oChon("Chọn thư mục", { webkitdirectory: "" }, (f) => f.webkitRelativePath)), h("div", { class: "hang tl-tep" }, ghiTep, boTep)),
  ], "Tạo trợ lý", async (f) => {
    const nutGui = f.querySelector("[type=submit]"), ten = tenTu(viec.value);
    if (!ten) return viec.focus();
    nutGui.textContent = "Đang tạo";
    try {
      const { ma } = await goi("POST", "/tro-ly", { ten, viec: viec.value, loai: loai(), ...ve, cac_nguoi: chonNguoi().map((n) => n.ma) });
      if (tep.length) taiLen(tep, (n) => { bao(`Đã đưa ${n.toLocaleString("vi-VN")} tệp vào ${ten}.`); return true; }, ma);
      await phien.napTroLy(); d.close();
      const khach = loai() === "khach";
      await phien.doiNao(ma, khach ? "#/khach" : "#/tro-chuyen");
      bao(`Đã tạo ${ten}.${khach ? "" : " Kể việc đầu tiên ở ô soạn."}`);
    } finally { nutGui.textContent = "Tạo trợ lý"; }
  }, nut("Thôi", () => d.close()));
  mau.addEventListener("dragover", (e) => { if (e.dataTransfer.types.includes("Files")) e.preventDefault(); });
  mau.addEventListener("drop", (e) => { if (!e.dataTransfer.files.length) return; e.preventDefault(); tep = [...tep, ...[...e.dataTransfer.files].map((f) => ({ f, duong: f.name }))]; doi(); });
  viec.addEventListener("input", () => { veMat(); doi(); });

  const d = hoiHop(hop("Tạo trợ lý", mau), "tao-tro-ly");
  veMat(); doi(); viec.focus();
  lay("/tro-ly").then((r) => {
    cacNguoi = r.nguoi.filter((n) => n.ma !== phien.toi.nguoi.ma);
    oNguoi.replaceChildren(...cacNguoi.map((n) => h("label", { class: "o-chon" }, h("input", { type: "checkbox", value: n.ma, onchange: doi }), h("span", {}, n.ten)))); doi();
  }, (e) => oNguoi.replaceChildren(khoiLoi(e)));
}
