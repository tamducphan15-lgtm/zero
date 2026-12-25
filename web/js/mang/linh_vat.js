// Linh vật: bật, tắt, chọn dáng, nối tâm trạng với việc thật. Phần 3D chỉ tải khi trang đã vẽ xong và đang rảnh tay.
import { h, congTac, bao } from "../dom.js";
import { phien } from "../goi.js";
import { MAU_LONG, trungPhang } from "../linh-vat/phang.js";
import { nghe, nhip } from "../linh-vat/nhip.js";
import { chonAnh, diaChiAnh } from "../giao-dien/anh.js";
import { anh } from "../xung-ho.js";

const gd = window.giaoDien, itDong = () => matchMedia("(prefers-reduced-motion: reduce)").matches;
const tenZero = () => gd.dat.ten || "Zero", bat = () => gd.dat.lv !== "tat";
const long = () => MAU_LONG[gd.dat.lv_mau && gd.dat.lv_mau !== "theo" ? gd.dat.lv_mau : gd.dat.mau || "cam"];
const ao = () => ({ dang: gd.dat.lv_dang || "trung", da: gd.dat.lv_da || "long_do", long: long(), sang: document.documentElement.dataset.theme === "light", anh: diaChiAnh("linh_vat") });

let than = null, dangTai = null, thoi = null;
const khuya = () => { const g = new Date().getHours(); return g >= 23 || g < 5; };
const LOI = { ranh: () => (nhip.can ? `${nhip.can} việc cần ${anh()}` : khuya() ? `Khuya rồi, ${anh()} nghỉ sớm nhé` : "Đang rảnh"), can: () => `Đợi ${anh()} bấm một chỗ`, nghi: () => nhip.buoc || "Đang nghĩ", lam: () => nhip.buoc || "Đang làm" };
const loi = () => LOI[nhip.trang_thai]() + (nhip.dang > 1 ? `, và ${nhip.dang - 1} việc khác` : "");

function menu() {
  const di = (d) => () => { location.hash = d; }, goiNut = document.querySelector('.soan [aria-label="Gọi thoại với Zero"]');
  return [
    (nhip.can || nhip.dang) && ["viec", nhip.can ? `Xem ${nhip.can} việc cần ${anh()}` : "Xem việc đang chạy", di("#/viec")],
    ["chat", "Cuộc trò chuyện mới", () => { di("#/tro-chuyen")(); setTimeout(() => document.querySelector(".soan textarea")?.focus(), 60); }],
    goiNut && ["goi", "Gọi thoại", () => goiNut.click()],
    [document.documentElement.dataset.theme === "light" ? "toi" : "sang", document.documentElement.dataset.theme === "light" ? "Đổi sang tông tối" : "Đổi sang tông sáng", () => window.datTong(document.documentElement.dataset.theme === "light" ? "toi" : "sang")],
    ["cai_dat", "Đổi hình dáng", di("#/cai-dat/linh-vat")],
    ["dong", "Cho nghỉ, ẩn đi", () => { gd.doi({ lv: "tat" }); bao("Đã ẩn linh vật.", { hoanTac: () => gd.doi({ lv: "bat" }) }); }],
  ].filter(Boolean);
}

let batDau = 0; // lúc Zero bắt đầu bận, để biết người ta đã đợi bao lâu
function theoNhip(n, { xong, gui, canMoi }) {
  const doi = batDau ? performance.now() - batDau : 0;
  batDau = n.dang ? batDau || performance.now() : 0;
  than.datLoi(tenZero(), loi());
  than.datTam(n.trang_thai === "ranh" ? (khuya() ? "khuya" : "ranh") : n.trang_thai);
  if (gui) than.nay(3.6);
  if (canMoi) than.noiChu("Cần bấm");
  if (xong === "xong") { than.thoangQua("xong", 2600); than.nay(6.5); if (doi > 10000) than.noiChu("Xong"); } // đợi ngắn thì người ta đang nhìn, khỏi nói
  else if (xong === "loi") { than.thoangQua("loi", 6000); than.lac(); than.noiChu("Bị lỗi"); }
  else if (xong) than.gat(); // người ta bấm Dừng
}

// Hiện khi đã đăng nhập, đang bật. Ở Trò chuyện thì mặt trứng đã có trong cuộc, ở Văn phòng nó ngồi bàn của mình, đồ thị và phiên code tràn hết màn: những chỗ đó nó nghỉ
const NGHI = /^#\/(?:tro-chuyen|van-phong|do-thi|code\/.)/;
async function xet() {
  const co = !!phien.toi && bat() && !document.querySelector(".cua") && location.hash.length > 2 && !NGHI.test(location.hash);
  if (!than) {
    if (!co || dangTai) return;
    dangTai = true;
    const { taoThan } = await import("../linh-vat/than.js");
    than = await taoThan({ menu, loi });
    dangTai = null; than.macAo(ao());
    return xet();
  }
  if (co && !thoi) { than.nghi(false); thoi = nghe(theoNhip); theoNhip(nhip, {}); }
  else if (!co && thoi) { thoi(); thoi = null; than.nghi(true); }
}
const ranhTay = () => (window.requestIdleCallback || ((f) => setTimeout(f, 300)))(() => xet().catch((e) => { dangTai = null; console.warn("Linh vật không mở được", e); }), { timeout: 4000 });

// Khung trang dựng lại khi đăng nhập, hết phiên hay đổi bộ não
new MutationObserver(() => {
  if (!document.querySelector(".than, .cua")) return;
  than?.theoThan();
  than ? xet() : setTimeout(ranhTay, 500);
}).observe(document.getElementById("goc"), { childList: true });
addEventListener("hashchange", () => (than ? xet() : phien.toi && ranhTay()));
addEventListener("tong", () => { if (!than) return bat() && phien.toi && ranhTay(); than.macAo(ao()); than.datLoi(tenZero(), loi()); xet(); });

// ---------- Cài đặt ----------
const DANG = [["trung", "Quả trứng"], ["tron", "Tròn"], ["dau", "Hạt đậu"], ["giot", "Giọt nước"]], DA = [["long_do", "Lòng đỏ"], ["dat_nan", "Đất nặn"], ["man_kinh", "Màn kính"]];
const MAU = [["theo", "Theo màu nhấn"], ["cam", "Cam"], ["hong", "Hồng"], ["la", "Xanh lá"], ["bien", "Xanh biển"], ["nang", "Vàng nắng"], ["muc", "Mực"]];

export const caiDat = [{ ten: "Linh vật", thu: 1, tu: "hình dáng khuôn mặt quả trứng thú cưng", ve() {
  const goc = h("div", { class: "khoi", id: "linh-vat" });
  const nhom = (muc, ten, ds, hinh) => h("fieldset", { class: "lv-chon" }, h("legend", {}, ten), ds.map(([m, chu]) => h("label", {}, h("input", { type: "radio", name: muc, value: m, checked: (gd.dat[muc] || ds[0][0]) === m, onchange: () => { gd.doi({ [muc]: m }); than?.nay(3); } }), h("span", {}, hinh(m), chu))));
  const ve = () => {
    const a = ao(), dang = document.activeElement?.closest?.("#linh-vat") && [document.activeElement.name, document.activeElement.value];
    goc.replaceChildren(...[h("div", { class: "ud-dau" }, h("p", { class: "nho" }, "Nét mặt đổi theo việc Zero đang làm, bấm vào để mở menu nhanh. Trên máy tính nó đứng ở lề trang, kéo lên xuống hay sang bên kia đều được. Trên điện thoại nó ngồi ở thanh trên. Lúc trò chuyện thì nó vào hẳn trong cuộc."), congTac(bat(), "Hiện linh vật", (co) => gd.doi({ lv: co ? "bat" : "tat" }))),
      ...(bat() ? [nhom("lv_dang", "Dáng", DANG, (m) => trungPhang({ ...a, anh: "", dang: m })), nhom("lv_da", "Kiểu", DA, (m) => trungPhang({ ...a, anh: "", da: m })),
        nhom("lv_mau", "Màu", MAU, (m) => trungPhang({ ...a, anh: "", long: m === "theo" ? MAU_LONG[gd.dat.mau || "cam"] : MAU_LONG[m], co: 40 })),
        h("div", { class: "o" }, h("span", { class: "gd-nhan" }, "Khuôn mặt"), chonAnh("linh_vat", `Dùng ảnh của ${anh()}`, true), a.anh && a.da === "dat_nan" && h("p", { class: "nho" }, "Kiểu Đất nặn không có chỗ cho ảnh. Chọn Lòng đỏ hay Màn kính để thấy ảnh.")),
        itDong() && h("p", { class: "nho" }, "Máy đang bật Giảm chuyển động nên linh vật đứng yên, chỉ đổi nét mặt.")] : [])].filter(Boolean));
    if (dang?.[0]) goc.querySelector(`[name=${dang[0]}][value=${dang[1]}]`)?.focus();
  };
  ve();
  const doi = () => (goc.isConnected ? ve() : removeEventListener("tong", doi));
  setTimeout(() => addEventListener("tong", doi));
  return goc;
} }];
