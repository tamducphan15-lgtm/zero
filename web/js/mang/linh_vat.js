// Linh vật: bật, tắt, chọn dáng, nối tâm trạng với việc thật. Phần 3D chỉ tải khi trang đã vẽ xong và đang rảnh tay.
import { h, congTac, bao, nut } from "../dom.js";
import { lay, phien } from "../goi.js";
import { trungPhang } from "../linh-vat/phang.js";
import { DO, LOAI, MON, TINH, VO, batTat, cacDo, cacMon } from "../linh-vat/nhan-vat.js";
import { banDangCo, banNgauNhien, giongToi } from "../linh-vat/no.js";
import { aoLinhVat } from "../linh-vat/mat.js";
import { nghe, nhip } from "../linh-vat/nhip.js";
import { chonAnh } from "../giao-dien/anh.js";
import { anh } from "../xung-ho.js";

const gd = window.giaoDien, itDong = () => matchMedia("(prefers-reduced-motion: reduce)").matches;
const tenZero = () => gd.dat.ten || "Zero", bat = () => gd.dat.lv !== "tat";
const ao = aoLinhVat;

let than = null, dangTai = null, thoi = null;
const khuya = () => { const g = new Date().getHours(); return g >= 23 || g < 5; };
// Tính nết đổi lời nói lúc rảnh, lúc xong và độ nhún nhảy. Câu về việc thật thì giữ nguyên, ai cũng cần rõ
const TINH_NET = {
  diu: { ranh: "Đang rảnh", khuya: () => `Khuya rồi, ${anh()} nghỉ sớm nhé`, xong: "Xong", nay: 1 }, vui: { ranh: "Sẵn sàng, có gì vui không", khuya: () => `Khuya rồi, mai làm tiếp cho khoẻ ${anh()} ơi`, xong: "Xong rồi nè!", nay: 1.35 },
  nghich: { ranh: "Đang đếm vỏ trứng", khuya: () => `Zero ngáp ba cái rồi đó ${anh()}`, xong: "Dễ ợt!", nay: 1.6 }, diem: { ranh: "Đang rảnh", khuya: () => "Khuya rồi", xong: "Xong", nay: 0.5 },
};
const tinh = () => TINH_NET[gd.dat.lv_tinh] || TINH_NET.diu;
const LOI = { ranh: () => (nhip.can ? `${nhip.can} việc cần ${anh()}` : khuya() ? tinh().khuya() : tinh().ranh), can: () => `Đợi ${anh()} bấm một chỗ`, nghi: () => nhip.buoc || "Đang nghĩ", lam: () => nhip.buoc || "Đang làm" };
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
  if (gui) than.nay(3.6 * tinh().nay);
  if (canMoi) than.noiChu("Cần bấm");
  if (xong === "xong") { than.thoangQua("xong", 2600); than.nay(6.5 * tinh().nay); if (doi > 10000) than.noiChu(tinh().xong); } // đợi ngắn thì người ta đang nhìn, khỏi nói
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
const TEN_MAU = { cam: "Cam", kem: "Kem", bien: "Xanh biển", la: "Xanh lá", hong: "Hồng", tim: "Tím", nang: "Vàng nắng", ngoc: "Xanh ngọc" };
const NHOM = [["lv_loai", "Là ai", LOAI, "loai"], ["lv_mau", "Màu", TEN_MAU, "mau"], ["lv_deo", "Đeo gì", DO, "deo"], ["lv_mon", "Ở cạnh", MON, "mon"], ["lv_vo", "Vỏ trứng", VO, "vo"], ["lv_tinh", "Tính nết", TINH, ""]];
const TINH_LA = { diu: "Nhẹ nhàng, hay nhắc nghỉ", vui: "Tươi tắn, mừng cùng khi xong", nghich: "Hay đùa một câu", diem: "Ít lời, vào thẳng việc" };
let nhomMo = "lv_loai";

export const caiDat = [{ ten: "Linh vật", thu: 1, tu: "hình dáng khuôn mặt quả trứng thú cưng nhân vật avatar mèo gấu con giáp tuổi nghề tính nết hoa văn", ve() {
  const goc = h("div", { class: "khoi", id: "linh-vat" }), cauDoi = h("p", { class: "nho", role: "status" }), kyNiem = h("p", { class: "nho" });
  lay("/linh-vat/ky-niem").then((r) => { kyNiem.textContent = r.ngay ? `Ở cùng ${anh()} ${r.ngay} ngày, đã xong ${r.viec.toLocaleString("vi")} câu.` : `Hôm nay là ngày đầu tiên ở cùng ${anh()}.`; }, () => {});
  const dangChon = (muc, ds) => (gd.dat[muc] in ds ? gd.dat[muc] : Object.keys(ds)[0]);
  const giong = giongToi((moi, chu) => { gd.doi(moi); cauDoi.textContent = chu; than?.nay(4); });
  const NHIEU = { lv_deo: cacDo, lv_mon: cacMon }; // đeo, bày được nhiều thứ một lúc
  const nhom = ([muc, ten, ds, o], a) => {
    const nhieu = NHIEU[muc]?.(gd.dat[muc]), co = (m) => (nhieu ? (m === "khong" ? !nhieu.length : nhieu.includes(m)) : dangChon(muc, ds) === m);
    const chon = (m) => { gd.doi({ [muc]: nhieu ? batTat(muc, nhieu.join(","), m) : m }); than?.nay(3 * tinh().nay); };
    return h("div", { class: "khoi" }, nhieu && h("p", { class: "nho" }, muc === "lv_deo" ? "Chọn được nhiều thứ cùng lúc. Mũ thì đội một chiếc." : "Bày được hai món, mỗi bên một món."),
      h("fieldset", { class: "lv-chon" }, h("legend", { class: "an-mat" }, ten), Object.entries(ds).map(([m, chu]) => h("label", {}, h("input", { type: nhieu ? "checkbox" : "radio", name: muc, value: m, checked: co(m), onchange: () => chon(m) }),
        h("span", {}, o ? trungPhang({ loai: a.loai, mau: a.mau, [o]: m, co: 96 }) : null, h("span", {}, chu), o ? null : h("small", {}, TINH_LA[m]))))));
  };
  const ve = () => {
    const a = ao(), dang = document.activeElement?.closest?.("#linh-vat") && document.activeElement, cu = dang && [dang.name, dang.value, dang.dataset.nhom];
    goc.replaceChildren(h("div", { class: "ud-dau" }, h("p", { class: "nho" }, `Zero của riêng ${anh()}. Nét mặt đổi theo việc đang làm. Bấm vào nó để mở menu nhanh, kéo để đổi chỗ.`), congTac(bat(), "Hiện linh vật", (b) => gd.doi({ lv: b ? "bat" : "tat" }))),
      h("div", { class: "lv-xem" }, trungPhang({ ...a, co: 190 }), h("div", { class: "khoi" }, h("p", { class: "no-ten" }, moTa(a)), kyNiem, giong, cauDoi,
        h("div", { class: "hang" }, nut("Nở bạn khác", () => { const cu = banDangCo(); gd.doi(banNgauNhien(gd.dat)); cauDoi.textContent = ""; than?.nay(5); bao("Đã nở bạn khác.", { hoanTac: () => gd.doi(cu) }); }, { bt: "thu_lai" }), chonAnh("linh_vat", `Dùng ảnh của ${anh()}`, true)))),
      h("div", { class: "kd-dong lv-nhom", role: "group", "aria-label": "Phần muốn đổi" }, NHOM.map(([m, ten]) => h("button", { type: "button", "data-nhom": m, "aria-pressed": String(m === nhomMo), onclick: () => { nhomMo = m; ve(); } }, ten))),
      nhom(NHOM.find((n) => n[0] === nhomMo), a), ...(bat() && itDong() ? [h("p", { class: "nho" }, "Máy đang bật Giảm chuyển động nên linh vật đứng yên, chỉ đổi nét mặt.")] : []));
    if (cu?.[2]) goc.querySelector(`[data-nhom=${cu[2]}]`)?.focus();
    else if (cu?.[0]) goc.querySelector(`[name=${cu[0]}][value=${cu[1]}]`)?.focus();
    else dang?.isConnected && dang.focus();
  };
  ve();
  const doi = () => (goc.isConnected ? ve() : removeEventListener("tong", doi));
  setTimeout(() => addEventListener("tong", doi));
  return goc;
} }];

// "Hổ vàng nắng, đội mũ bảo hộ, có cờ lê ở cạnh"
function moTa(a) {
  const nho = (x) => x[0].toLowerCase() + x.slice(1);
  const deo = cacDo(a.deo).map((d) => `${/^(mu|non_la|dau_bep|bao_ho|vuong_mien|tot_nghiep)$/.test(d) ? "đội" : d === "hoa" ? "cài" : "đeo"} ${nho(DO[d])}`), mon = cacMon(a.mon).map((m) => nho(MON[m]));
  return [`${LOAI[a.loai]} ${nho(TEN_MAU[a.mau])}`, ...deo, mon.length && `có ${mon.join(" và ")} ở cạnh`, a.vo !== "tron" && `vỏ ${nho(VO[a.vo])}`].filter(Boolean).join(", ") + ".";
}
