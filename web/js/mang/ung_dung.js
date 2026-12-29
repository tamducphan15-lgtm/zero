// Thẻ nối ứng dụng ngay dưới câu trả lời. Khoá chỉ nhập ở đây, không đi qua chat.
import { h, nut, khoiLoi, bieuMau, congTac, baoLoi, gonTen } from "../dom.js";
import { goi, lay, laQuanLy } from "../goi.js";
import { hinhUngDung } from "../hinh-ung-dung.js";
import { theUngDung, formNoi, formTaiKhoan, khoiNho, nutSuaHong } from "../the-ung-dung.js";
import { huyNac } from "../quyen-ung-dung.js";
import { KHOI } from "./cong_su.js";

const khung = (ten, than, ud = { ten }) => h("article", { class: "the-kinh ung-dung", "aria-label": "Nối " + ten }, h("div", { class: "ud-ten" }, hinhUngDung(ud), h("h2", {}, "Nối " + ten)), than);

async function ve(goc, cac) {
  const [co, kho] = await Promise.all([lay("/ket-noi"), cac.some((t) => t.kho) ? lay("/ung-dung/kho") : []]);
  goc.replaceChildren(...cac.map((t) => {
    const cho = h("div"), doi = (k) => cho.replaceChildren(theUngDung(k, { vuaNoi: true })), m = t.kho && kho.find((x) => x.ma === t.kho);
    const k = t.ma ? co.find((x) => x.ma === t.ma) : m ? co.find((x) => x.dich_vu && m.cac_dich_vu.includes(x.dich_vu)) : t.dia_chi && co.find((x) => x.dia_chi === t.dia_chi);
    if (t.nho) cho.append(khung(t.nho, khoiNho(t.nho)));
    else if (k) doi(k);
    else if (m) cho.append(khung(m.ten, formNoi(m, doi), m));
    else if (t.them) { const goc = co.find((x) => x.ma === t.them); if (goc) cho.append(khung("thêm tài khoản " + goc.ten, formTaiKhoan(goc, doi), goc)); }
    else if (t.dia_chi) cho.append(khung(t.ten, bieuMau([h("p", {}, "Zero sẽ nối tới địa chỉ này. Xem có đúng trang của hãng không rồi bấm Nối."), h("p", { class: "nho dia-chi" }, t.dia_chi)], "Nối", async () => doi(await goi("POST", "/ket-noi", { dan_vao: t.dia_chi, ten: t.ten })))));
    return cho;
  }).filter((x) => x.firstChild));
}

// Dòng chuông "KiotViet hết đăng nhập": sửa được ngay tại chỗ
export const nutChuong = (b) => (b.ung_dung && laQuanLy() ? nutSuaHong(b.ung_dung, undefined, "uc-chuong") : null);

// Trang của một chuyên gia: họ dùng được ứng dụng nào. Ứng dụng mở cho mọi người thì thu hẹp ở chính thẻ ứng dụng, ở đây chỉ gạt được ứng dụng đang chọn từng người
KHOI.push(async (o, c) => {
  const ds = await lay(`/chuyen-gia/${c.ma}/ung-dung`), quan = laQuanLy(), thay = quan ? ds : ds.filter((k) => k.duoc);
  if (!ds.length) return;
  o.replaceChildren(h("div", { class: "ud-ten" }, h("h2", {}, "Ứng dụng dùng được")), thay.length ? h("ul", { class: "ds-gan" }, thay.map((k) => h("li", {}, h("div", { class: "ud-ten" }, hinhUngDung(k, 24), h("strong", {}, k.ten), huyNac(k)),
    quan && k.chi_dinh ? congTac(k.duoc, `Cho ${c.ten} dùng ${k.ten}`, (b) => goi("PATCH", `/ket-noi/${k.ma}/quyen`, { ai: ["chuyen_gia", c.ma], duoc: b })) : h("span", { class: "nho cc-chan" }, k.chi_dinh ? "" : "Ai cũng dùng được")))) : h("p", { class: "nho" }, "Chưa được dùng ứng dụng nào."),
  h("p", { class: "nho" }, `Nhờ ${c.ten} thì người nhờ cũng phải được dùng ứng dụng đó.`, quan && [" ", h("a", { href: "#/ung-dung" }, "Đổi mức, đổi ai dùng được")]));
});

// Thẻ hiện ra vì việc đang nhờ cần ứng dụng này: nối xong thì mời chạy lại đúng câu vừa hỏi, một lần, câu cũ thành bản trước
function choLamTiep(goc, tin, khung) {
  if (!tin.mang.noi_roi_lam_tiep || !khung?.laiDuoc?.(tin) || tin.ban?.length > 1) return;
  let hen = 0;
  const xem = async () => {
    const ma = [...goc.querySelectorAll("article[data-ma]")].map((e) => e.dataset.ma);
    if (!ma.length || !khung.laCuoi(tin) || !(await lay("/ket-noi").catch(() => [])).some((k) => ma.includes(k.ma) && k.bat && k.trang_thai === "tot")) return;
    canh.disconnect();
    if (goc.querySelector(".lam-tiep")) return;
    const cau = khung.cauCua(tin).replace(/\s+/g, " "), b = nut("Làm tiếp: " + gonTen(cau, 60), async () => {
      b.disabled = true;
      try { await (khung.laCuoi(tin) ? khung.traLoiLai(tin, "noi-roi-lam-tiep") : khung.gui(cau)); } catch (e) { baoLoi(e); }
      b.disabled = false;
    }, { bt: "chay", kieu: "nut-xac-nhan lam-tiep", title: cau });
    goc.append(b);
  };
  const canh = new MutationObserver(() => { clearTimeout(hen); hen = setTimeout(xem, 200); }); // thẻ tự vẽ lại mỗi khi đăng nhập xong, nhập khoá xong, gạt công tắc
  canh.observe(goc, { childList: true, subtree: true });
}

const da = new Map(); // tin vẽ lại nhiều lần: giữ nguyên thẻ đang nhập dở
export function duoiTin(tin, khung) {
  const cac = tin.trang_thai !== "dang" && tin.mang?.ung_dung;
  if (!cac?.length) return null;
  const khoa = tin.ma + JSON.stringify(cac);
  if (!da.has(khoa)) {
    const goc = h("div", { class: "noi-trong-chat" });
    choLamTiep(goc, tin, khung);
    ve(goc, cac).catch((e) => goc.replaceChildren(khoiLoi(e)));
    da.set(khoa, goc);
  }
  return da.get(khoa);
}
