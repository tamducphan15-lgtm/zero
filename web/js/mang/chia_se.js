// Chia sẻ bằng liên kết: hộp tạo (từ một tệp hay một câu trả lời) và trang Chia sẻ.
import { h, bieu, nut, NET, khoiLoi, bao, baoLoi, hop, oNhap, oMatKhau, bieuMau, chepChu, lucNao } from "../dom.js";
import { goi, lay, phien } from "../goi.js";
import { veQr } from "../qr.js";
import { dsChonTep, nutTaiTep } from "../rieng.js";

NET.chia_se = "M4 12v8a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-8M16 6l-4-4-4 4M12 2v13";
NET.qr = "M4 3h4a1 1 0 0 1 1 1v4a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1ZM16 3h4a1 1 0 0 1 1 1v4a1 1 0 0 1-1 1h-4a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1ZM4 15h4a1 1 0 0 1 1 1v4a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1v-4a1 1 0 0 1 1-1ZM21 16h-3a2 2 0 0 0-2 2v3M21 21v.01M12 7v3a2 2 0 0 1-2 2H7M3 12h.01M12 3h.01M12 16v.01M16 12h1M21 12v.01M12 21v-1";

const HAN = [[1, "1 ngày"], [7, "7 ngày"], [30, "30 ngày"], [90, "90 ngày"], [365, "1 năm"]];
const chonHan = (sau = "") => h("select", { name: "so_ngay" }, sau && h("option", { value: "" }, sau), HAN.map(([n, ten]) => h("option", { value: n, selected: !sau && n === 30 }, ten)));
const CHO = { may: "Zero chưa mở ra ngoài, nên liên kết chỉ mở được trên chính máy đang chạy Zero.", nha: "Liên kết chỉ mở được trong cùng mạng nhà.", tailscale: "Liên kết chỉ mở được trên thiết bị đã vào mạng Tailscale của anh chị." };
const noiCho = (cach) => CHO[cach] && h("p", { class: "con-nghi" }, bieu("canh_bao", 16), h("span", {}, CHO[cach], phien.toi.nguoi.la_chu ? [" Muốn người ở xa mở được thì vào ", h("a", { href: "#/tu-xa", onclick: (e) => e.target.closest("dialog")?.close() }, "Dùng từ xa"), "."] : " Muốn người ở xa mở được thì nhờ Chủ bật Dùng từ xa."));
const chon2 = (ten, ds, doi) => h("div", { class: "chon-tong", role: "radiogroup", "aria-label": ten }, ds.map(([v, chu], i) => h("label", {}, h("input", { type: "radio", name: ten, value: v, checked: !i, onchange: doi }), h("span", {}, chu))));

function hienQr(c) {
  hop("Mã QR", h("div", { class: "chia-qr" }, veQr(c.url, "Mã QR mở " + c.ten), h("p", { class: "dia-chi" }, c.url)));
}
const cacNut = (c) => {
  const chep = nut("Sao chép", () => chepChu(c.url, chep), { bt: "chep" });
  return [chep, navigator.share && nut("Gửi", () => navigator.share({ title: c.ten, url: c.url }).catch(() => {}), { bt: "chia_se" }), nut("Mã QR", () => hienQr(c), { bt: "qr" }), h("a", { class: "nut", href: "/s/" + c.dia_chi, target: "_blank", rel: "noopener" }, "Mở thử")];
};

async function moChiaSe(cai_gi) {
  let x;
  try { x = await goi("POST", "/chia-se/xem-truoc", cai_gi); } catch (e) { return baoLoi(e); }
  const laChat = x.loai === "chat", d = hop(laChat ? "Chia sẻ cuộc chat" : "Chia sẻ " + x.ten), than = d.querySelector(".hop-than");
  const kem = h("div", {}), oKem = h("input", { type: "checkbox", name: "kem_tep", checked: true });
  const veKem = () => {
    const ds = x.kem.slice(0, 6).join(", ") + (x.kem.length > 6 ? ` và ${x.kem.length - 6} tệp nữa` : "");
    kem.hidden = !x.kem.length;
    kem.replaceChildren(laChat ? h("label", { class: "chia-kem" }, oKem, h("span", {}, `Cho xem cả ${x.kem.length} tệp được nhắc tới: ${ds}`)) : h("p", { class: "nho" }, `Đi cùng ${x.kem.length} tệp, người có liên kết đọc được hết: ${ds}`));
  };
  veKem();
  const f = bieuMau([
    laChat ? chon2("Phần chia sẻ", [["", "Tới câu này"], ["1", "Cả cuộc"]], async (e) => { cai_gi = { ...cai_gi, het_cuoc: !!e.target.value }; try { x = await goi("POST", "/chia-se/xem-truoc", cai_gi); veKem(); } catch (l) { baoLoi(l); } })
      : chon2("Bản chia sẻ", [["1", "Luôn là bản mới nhất"], ["", "Giữ nguyên bản lúc này"]]),
    laChat && h("p", { class: "nho" }, "Người xem chỉ thấy câu hỏi và câu trả lời, không thấy các bước Zero đã làm. Chat tiếp về sau không hiện ở liên kết này."),
    kem, oNhap("Hạn", chonHan()),
    h("details", { class: "chia-them" }, h("summary", { class: "nut-chu" }, bieu("mui_ten", 14), "Mật khẩu, tên, địa chỉ"), h("div", { class: "khoi" },
      oNhap("Mật khẩu", oMatKhau({ name: "mat_khau", required: false, minlength: "4", autocomplete: "new-password", placeholder: "Không đặt thì ai có liên kết cũng xem được" })),
      oNhap("Tên người xem thấy", h("input", { type: "text", name: "ten", maxlength: "120", placeholder: x.ten, autocomplete: "off" })),
      oNhap("Địa chỉ ngắn", h("input", { type: "text", name: "dia_chi", maxlength: "80", placeholder: "bao-gia-thang-12", autocomplete: "off", autocapitalize: "none" }), `Liên kết sẽ là ${x.dau} rồi tới chữ này. Bỏ trống thì Zero tự đặt.`)))],
  "Tạo liên kết", async (fm) => {
    const g = (k) => fm.elements[k]?.value || undefined, song = fm.elements["Bản chia sẻ"]?.value;
    const c = await goi("POST", "/chia-se", { ...cai_gi, ten: g("ten"), mat_khau: g("mat_khau"), dia_chi: g("dia_chi"), so_ngay: +g("so_ngay"), song: !!song, kem_tep: oKem.checked });
    d.querySelector("h2").textContent = "Đã có liên kết";
    than.replaceChildren(...[noiCho(x.cach), h("input", { type: "text", readonly: true, value: c.url, class: "dia-chi", "aria-label": "Liên kết", onfocus: (e) => e.target.select() }), h("div", { class: "hang" }, cacNut(c)),
      h("p", { class: "nho" }, `Hết hạn ${new Date(c.het_han * 1000).toLocaleDateString("vi-VN")}. Xem lượt xem, gia hạn hay thu hồi ở trang `, h("a", { href: "#/chia-se", onclick: () => d.close() }, "Chia sẻ"), ".")].filter(Boolean));
    dispatchEvent(new Event("chia-se"));
  });
  than.append(f);
}

function chonTep() {
  const xong = (duong) => { d.close(); return moChiaSe({ duong }); };
  const d = hop("Chia sẻ tệp nào?", nutTaiTep(xong, { kieu: "" }), dsChonTep(xong));
}

async function trangChiaSe(goc) {
  const napLai = async () => {
    let r;
    try { r = await lay("/chia-se"); } catch (e) { return goc.replaceChildren(khoiLoi(e, napLai)); }
    const dang = r.ds.filter((c) => c.trang_thai === "dang"), tat = r.ds.filter((c) => c.trang_thai !== "dang");
    goc.replaceChildren(...[noiCho(r.cach), h("div", {}, nut("Chọn tệp để chia sẻ", chonTep, { bt: "chia_se", kieu: "nut-xac-nhan" })), dang.length ? h("ul", { class: "ds-the" }, dang.map(the))
      : h("div", { class: "trong" }, h("h2", {}, "Chưa chia sẻ gì"), h("p", {}, "Chọn một tệp để lấy liên kết gửi đi. Muốn chia sẻ một câu trả lời thì bấm Chia sẻ ngay dưới câu đó.")),
    tat.length > 0 && h("details", { class: "chia-tat" }, h("summary", { class: "nut-chu" }, bieu("mui_ten", 14), `Đã tắt hoặc hết hạn (${tat.length})`), h("p", { class: "nho" }, "Giữ 30 ngày rồi bỏ hẳn."), h("ul", { class: "ds-the" }, tat.map(the)))].filter(Boolean));
  };
  const lam = (viec) => async () => { try { await viec(); } catch (e) { baoLoi(e); } napLai(); };
  const the = (c) => {
    const con = Math.ceil((c.het_han * 1000 - Date.now()) / 864e5), dang = c.trang_thai === "dang", sua = (t) => goi("PATCH", "/chia-se/" + c.ma, t);
    return h("li", { class: "the-kinh khoi chia-the" }, h("div", {}, h("div", { class: "ud-ten" }, h("h2", {}, c.ten), c.co_mat_khau && h("span", { class: "huy" }, "Có mật khẩu"), !dang && h("span", { class: "huy loi" }, c.trang_thai === "tat" ? "Đã tắt" : "Hết hạn")),
      h("p", { class: "dia-chi" }, c.url),
      h("p", { class: "nho" }, [c.luot_xem ? `${c.luot_xem} lượt xem, lần cuối ${lucNao(c.xem_cuoi, true)}` : "Chưa ai xem", dang && (con > 1 ? `còn ${con} ngày` : "hết hạn trong hôm nay"), c.loai === "chat" ? "cuộc chat" : c.song ? "luôn là bản mới nhất" : "bản lúc " + lucNao(c.luc, true), c.nguoi && `${c.nguoi} tạo`].filter(Boolean).join(" · ")),
      c.mat_tep && h("p", { class: "nhac" }, bieu("canh_bao", 16), "Tệp gốc đã bị xoá hoặc chuyển đi, người xem không mở được.")),
    h("div", { class: "hang" }, dang ? [cacNut(c), nut("Sửa", () => suaLienKet(c, napLai), { bt: "sua" }), nut("Thu hồi", lam(async () => { await sua({ bat: false }); bao(`Đã thu hồi ${c.ten}, không ai mở được nữa.`, { hoanTac: lam(() => sua({ bat: true })) }); }), { kieu: "nut-nguy" })]
      : c.trang_thai === "tat" && con > 0 ? nut("Mở lại", lam(() => sua({ bat: true })), { bt: "thu_lai" }) : nut("Mở lại 30 ngày", lam(() => sua({ bat: true, so_ngay: 30 })), { bt: "thu_lai" })));
  };
  const nghe = () => (goc.isConnected ? napLai() : removeEventListener("chia-se", nghe));
  addEventListener("chia-se", nghe);
  await napLai();
}

function suaLienKet(c, xong) {
  const mk = oMatKhau({ name: "mat_khau", required: false, minlength: "4", autocomplete: "new-password", placeholder: c.co_mat_khau ? "Giữ mật khẩu đang có" : "Chưa đặt" }), bo = h("input", { type: "checkbox", name: "bo" });
  const d = hop("Sửa liên kết", bieuMau([oNhap("Tên người xem thấy", h("input", { type: "text", name: "ten", required: true, maxlength: "120", value: c.ten })), oNhap("Hạn", chonHan(`Giữ tới ${new Date(c.het_han * 1000).toLocaleDateString("vi-VN")}`), "Chọn số ngày thì tính lại từ hôm nay."),
    oNhap("Mật khẩu", mk), c.co_mat_khau && h("label", { class: "chia-kem" }, bo, h("span", {}, "Bỏ mật khẩu")),
    oNhap("Địa chỉ ngắn", h("input", { type: "text", name: "dia_chi", required: true, maxlength: "80", value: c.dia_chi, autocapitalize: "none" }), "Đổi địa chỉ thì liên kết đã gửi trước đó không mở được nữa.")], "Lưu", async (f) => {
    const g = (k) => f.elements[k].value;
    await goi("PATCH", "/chia-se/" + c.ma, { ten: g("ten"), so_ngay: g("so_ngay") ? +g("so_ngay") : undefined, mat_khau: bo.checked ? "" : g("mat_khau") || undefined, dia_chi: g("dia_chi") === c.dia_chi ? undefined : g("dia_chi") });
    d.close(); xong();
  }));
}

export const trang = [{ ta: "Các liên kết đã gửi cho người ngoài: ai xem, còn hạn bao lâu, thu hồi lúc nào cũng được.", ma: "chia-se", ten: "Chia sẻ", bt: "chia_se", trong: "tep", thu: 30, ve: trangChiaSe }];
export const viecTep = (t) => ["chia_se", "Chia sẻ bằng liên kết", () => moChiaSe({ duong: t.duong })];
export const nutTin = (tin) => tin.chu && tin.trang_thai !== "loi" ? nut("Chia sẻ", () => moChiaSe({ tin: tin.ma, het_cuoc: false }), { bt: "chia_se", kieu: "nut-chu" }) : null;
