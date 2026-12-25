// Chuyên gia: trang xem, tạo, sửa; bảng Nhịp; phần việc họ làm hiện trên câu trả lời; gọi bằng @tên; model riêng cho một cuộc.
import { h, bieu, nut, nutHinh, khoiLoi, bieuMau, oNhap, bao, baoLoi, hop, lucNao, thuong, NET } from "../dom.js";
import { goi, lay, phien } from "../goi.js";
import { anhCg, theoLuong } from "../luong.js";
import { khoiRieng } from "../rieng.js";

NET.chuyen_gia = "M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2M13 7a4 4 0 1 1-8 0 4 4 0 0 1 8 0ZM22 21v-2a4 4 0 0 0-3-3.87M16 3.13a4 4 0 0 1 0 7.75";
NET.lien_ket = "M10 13a5 5 0 0 0 7.5.5l3-3a5 5 0 0 0-7-7l-1.7 1.7M14 11a5 5 0 0 0-7.5-.5l-3 3a5 5 0 0 0 7 7l1.7-1.7";
NET.model = "M7 5h10a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2ZM10 10h4v4h-4zM9 2v3M15 2v3M9 19v3M15 19v3M2 9h3M2 15h3M19 9h3M19 15h3";
NET.sao = "m12 2 3.1 6.3 6.9 1-5 4.9 1.2 6.8-6.2-3.2L5.8 21 7 14.2 2 9.3l6.9-1Z";
const MUC = [["", "Theo bộ não"], ["low", "Nhanh"], ["medium", "Vừa"], ["high", "Kỹ"], ["xhigh", "Rất kỹ"], ["max", "Kỹ nhất"]];
const D = "/chuyen-gia";
export const chonO = (cap, chon) => h("select", {}, cap.map(([v, t]) => h("option", { value: v, selected: v === chon }, t)));
export const bam = (viec) => async (e) => { const b = e.currentTarget; b.disabled = true; try { await viec(); } catch (x) { baoLoi(x); } b.disabled = false; };
export function taiTep(ten, vat) {
  const a = h("a", { href: URL.createObjectURL(new Blob([JSON.stringify(vat, null, 1)], { type: "application/json" })), download: ten });
  a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 5000);
}
export function chonTepJson(xong) {
  const o = h("input", { type: "file", accept: ".json", onchange: async () => {
    let vat;
    try { vat = JSON.parse(await o.files[0].text()); } catch { return bao("Tệp này không đọc được.", { loi: true }); }
    xong(vat).catch(baoLoi);
  } });
  o.click();
}

// ---------- ảnh: kéo để chọn khung, thanh trượt để phóng ----------
function catAnh(tep, xong) {
  const CO = 256, anh = new Image(), ve = h("canvas", { width: CO, height: CO, class: "cg-khung", tabindex: "0", role: "img", "aria-label": "Khung ảnh. Kéo, hoặc dùng phím mũi tên để dời." });
  const c = ve.getContext("2d"), phong = h("input", { type: "range", min: "1", max: "4", step: "0.02", value: "1", "aria-label": "Phóng to" });
  let x = 0, y = 0;
  const to = () => (CO / Math.min(anh.width, anh.height)) * phong.value;
  const lai = () => {
    const t = to(), rx = (anh.width * t - CO) / 2, ry = (anh.height * t - CO) / 2;
    x = Math.max(-rx, Math.min(rx, x)); y = Math.max(-ry, Math.min(ry, y));
    c.clearRect(0, 0, CO, CO); c.drawImage(anh, CO / 2 - (anh.width * t) / 2 + x, CO / 2 - (anh.height * t) / 2 + y, anh.width * t, anh.height * t);
  };
  const doi = (dx, dy) => { x += dx; y += dy; lai(); };
  ve.addEventListener("pointerdown", (e) => ve.setPointerCapture(e.pointerId));
  ve.addEventListener("pointermove", (e) => { if (ve.hasPointerCapture(e.pointerId)) { const k = CO / ve.clientWidth; doi(e.movementX * k, e.movementY * k); } });
  ve.addEventListener("keydown", (e) => { const d = { ArrowLeft: [-8, 0], ArrowRight: [8, 0], ArrowUp: [0, -8], ArrowDown: [0, 8] }[e.key]; if (d) { e.preventDefault(); doi(...d); } });
  phong.addEventListener("input", lai);
  anh.onerror = () => bao("Ảnh này không mở được.", { loi: true });
  anh.onload = () => {
    const d = hop("Chọn khung ảnh", ve, phong, h("div", { class: "hang cuoi" }, nut("Thôi", () => d.close()), nut("Dùng ảnh này", () => { xong(ve.toDataURL("image/webp", 0.85)); d.close(); }, { kieu: "nut-xac-nhan" })));
    lai();
  };
  anh.src = URL.createObjectURL(tep);
}

// ---------- biểu mẫu tạo, sửa ----------
async function mau(c, gui, thoi, nhanNut) {
  const giong = await lay("/giong");
  const ten = h("input", { type: "text", required: true, maxlength: "60", value: c.ten || "" }), moTa = h("input", { type: "text", maxlength: "300", value: c.mo_ta || "" });
  const vai = h("textarea", { rows: "9", required: true, value: c.vai || "" }), muc = chonO(MUC, c.muc || ""), nhan = h("input", { type: "text", value: (c.nhan || []).join(", ") });
  const oGiong = chonO([["", "Theo giọng chung"], ...giong.giong.map((g) => [g.ma, g.ten])], giong.dat.rieng[c.ma] || "");
  let anh; // chưa đụng tới thì không gửi
  const xem = h("span", { class: "cg-anh-xem" }, anhCg({ ten: "?", ...c }, "to")), tep = h("input", { type: "file", accept: "image/*", class: "an-mat", tabindex: "-1", onchange: () => { if (tep.files[0]) catAnh(tep.files[0], (a) => { anh = a; xem.replaceChildren(h("span", { class: "anh-cg to" }, h("img", { src: a, alt: "" }))); }); tep.value = ""; } });
  return bieuMau([h("div", { class: "hang" }, xem, tep, nut("Chọn ảnh", () => tep.click()), (c.anh || c.ma) && nut("Bỏ ảnh", () => { anh = ""; xem.replaceChildren(anhCg({ ten: ten.value || "?" }, "to")); }, { kieu: "nut-chu" })),
    oNhap("Tên", ten, "Gọi bằng @ rồi tên này."), oNhap("Làm gì", moTa, "Một câu. Zero đọc câu này để biết lúc nào nên nhờ."),
    oNhap("Cách làm việc", vai, "Làm gì trước, kiểm gì, luôn giữ điều gì, không làm gì, kết quả trông ra sao."),
    h("div", { class: "cg-hai" }, oNhap("Suy nghĩ", muc), oNhap("Giọng đọc", oGiong)), oNhap("Nhãn", nhan, "Cách nhau bằng dấu phẩy.")], nhanNut, async () => {
    const kq = await gui({ ten: ten.value, mo_ta: moTa.value, vai: vai.value, muc: muc.value, nhan: nhan.value.split(","), ...(anh === undefined ? {} : { anh }) });
    if (oGiong.value !== (giong.dat.rieng[kq.ma] || "")) await goi("PATCH", "/giong", { moi: { rieng: { ...giong.dat.rieng, [kq.ma]: oGiong.value } } });
    await thoi(kq);
  }, nut("Thôi", () => thoi(null)));
}

// ---------- trang ----------
const di = (con) => { location.hash = "#/chuyen-gia" + (con ? "/" + con : ""); };
const tab = (chon) => h("nav", { class: "cg-tab", "aria-label": "Phần của trang" }, [["", "Mọi người"], ["nhip", "Ai đang làm gì"]].map(([m, t]) => h("a", { href: "#/chuyen-gia" + (m && "/" + m), "aria-current": m === chon ? "page" : null }, t)));

async function ve(goc, con) {
  try {
    if (con === "nhip") return await veNhip(goc);
    if (con === "moi") { goc.append(h("section", { class: "the-kinh" }, h("h2", {}, "Thêm chuyên gia"), await mau({}, (t) => goi("POST", D, t), (kq) => { di(kq?.ma && !kq.cho ? kq.ma : ""); if (kq?.cho) bao("Đã gửi Quản lý duyệt."); else if (kq?.ma) bao(`Đã có ${kq.ten}. Thêm bảng giá, quy định hay mẫu ở phần Tài liệu riêng để ${kq.ten} làm đúng.`, { lau: 9000 }); }, "Tạo"))); goc.querySelector("input[required]").focus(); return; }
    if (con) return await veHoSo(goc, con);
    await veDs(goc);
  } catch (e) { goc.replaceChildren(khoiLoi(e, () => { goc.replaceChildren(); ve(goc, con); })); }
}

async function veDs(goc) {
  const kho = await lay(D), lai = () => { goc.replaceChildren(); return ve(goc); };
  let nhan = "";
  const cacNhan = [...new Set(kho.ds.flatMap((c) => c.nhan))], luoi = h("ul", { class: "cg-luoi" });
  const the = (c) => h("li", { class: "the-kinh cg-the" + (c.ghim ? " ghim" : "") }, h("a", { class: "cg-mo", href: "#/tro-chuyen/cg." + c.ma }, anhCg(c), h("div", {}, h("strong", {}, c.ten), h("p", {}, c.mo_ta))),
    h("div", { class: "hang" }, c.de_nghi && h("span", { class: "huy cho" }, "Có đề nghị sửa"), ...HUY.map((f) => f(c)).filter(Boolean), c.nhan.map((n) => h("span", { class: "huy" }, n)),
      h("span", { class: "day hang" }, kho.quan_ly && nutHinh("sao", (c.ghim ? "Bỏ ghim " : "Ghim ") + c.ten, bam(async () => { await goi("PATCH", `${D}/${c.ma}`, { ghim: !c.ghim }); await lai(); }), { "aria-pressed": String(c.ghim), class: "cg-ghim" }),
        h("a", { class: "nut cg-ho-so", href: "#/chuyen-gia/" + c.ma, "aria-label": "Hồ sơ và tài liệu của " + c.ten }, bieu("tep", 16), "Hồ sơ, tài liệu"))));
  const veLuoi = () => luoi.replaceChildren(...kho.ds.filter((c) => !nhan || c.nhan.includes(nhan)).map(the));
  const loc = h("div", { class: "hang", role: "group", "aria-label": "Lọc theo nhãn" }, cacNhan.map((n) => { const b = nut(n, () => { nhan = nhan === n ? "" : n; loc.querySelectorAll("button").forEach((x) => x.setAttribute("aria-pressed", String(x.textContent === nhan))); veLuoi(); }, { kieu: "cg-nhan", "aria-pressed": "false" }); return b; }));
  veLuoi();
  goc.append(tab(""), h("div", { class: "hang" }, h("span", { class: "day hang" },
    nut(kho.quan_ly ? "Thêm chuyên gia" : "Đề xuất chuyên gia", () => di("moi"), { bt: "them", kieu: "nut-xac-nhan" }), kho.quan_ly && nut("Nhập từ tệp", () => chonTepJson(async (tep) => { const c = await goi("POST", D + "/nhap", { tep }); bao(`Đã nhập ${c.ten}.`); await lai(); })))), ...(cacNhan.length > 1 ? [loc] : []));
  for (const c of kho.cho) goc.append(h("section", { class: "the-kinh ung-dung" }, h("div", { class: "ud-ten" }, h("h2", {}, c.ten), h("span", { class: "huy cho" }, "Đợi duyệt")), h("p", {}, c.mo_ta), h("p", { class: "nho" }, `${c.ai} đề xuất.`),
    h("details", { class: "nho" }, h("summary", {}, "Xem cách làm việc"), h("p", { class: "ban-moi" }, c.vai)), kho.quan_ly && h("div", { class: "hang" }, nut("Duyệt", bam(async () => { await goi("POST", `${D}/${c.ma}/duyet`, { dong_y: true }); await lai(); }), { kieu: "nut-xac-nhan" }), nut("Không", bam(async () => { await goi("POST", `${D}/${c.ma}/duyet`, { dong_y: false }); await lai(); })))));
  goc.append(kho.ds.length ? luoi : h("div", { class: "trong" }, bieu("chuyen_gia", 28), h("h2", {}, "Chưa có chuyên gia nào"), h("p", {}, "Thêm một người cho nghề anh chị hay cần: kế toán, viết bài, chăm khách. Hoặc nói với Zero: \"Lập cho tôi một chuyên gia lo báo giá\".")));
  if (kho.rac.length) goc.append(h("details", { class: "viec-xong" }, h("summary", {}, bieu("mui_ten", 16), `Thùng rác (${kho.rac.length})`), h("ul", { class: "ds-gan" }, kho.rac.map((c) => h("li", {}, h("div", {}, h("strong", {}, c.ten), h("p", { class: "nho" }, `Bỏ ${lucNao(c.bo_luc, true)}, giữ 30 ngày.`)), nut("Lấy lại", bam(async () => { await goi("POST", `${D}/${c.ma}/lay-lai`); await lai(); })))))));
}

// Thứ các phần khác của trang góp thêm: huy hiệu trên thẻ, khối trong hồ sơ.
export const HUY = [], KHOI = [(o, c) => khoiRieng(o, "/chuyen-gia/" + c.ma, c.ten, c.quan_ly)];

async function veHoSo(goc, ma) {
  const c = await lay(`${D}/${ma}`), lai = () => { goc.replaceChildren(); return ve(goc, ma); };
  const tren = h("section", { class: "the-kinh ung-dung" });
  const xem = () => tren.replaceChildren(h("div", { class: "cg-dau" }, anhCg(c, "to"), h("div", {}, h("h2", {}, c.ten), h("p", {}, c.mo_ta), h("div", { class: "hang" }, c.nhan.map((n) => h("span", { class: "huy" }, n)), c.muc && h("span", { class: "huy" }, "Suy nghĩ: " + MUC.find(([m]) => m === c.muc)[1])))),
    h("p", { class: "ban-moi cg-vai" }, c.vai), h("div", { class: "hang" }, h("a", { class: "nut nut-xac-nhan", href: "#/tro-chuyen/cg." + ma }, "Trò chuyện"), nut(c.quan_ly ? "Sửa" : "Đề nghị sửa", bam(sua), { bt: "sua" }),
      nut("Xuất ra tệp", bam(async () => taiTep(`${c.ten}.json`, await lay(`${D}/${ma}/xuat`)))), c.quan_ly && nut("Bỏ vào thùng rác", bam(async () => { await goi("DELETE", `${D}/${ma}`); di(""); bao(`Đã bỏ ${c.ten} vào thùng rác.`, { hoanTac: async () => { await goi("POST", `${D}/${ma}/lay-lai`); di(ma); } }); }), { bt: "xoa" })));
  const sua = async () => tren.replaceChildren(h("h2", {}, "Sửa " + c.ten), await mau(c, (t) => goi("PATCH", `${D}/${ma}`, t), async (kq) => { await lai(); if (kq && !c.quan_ly) bao("Đã gửi Quản lý. Bản đang dùng giữ nguyên tới khi được duyệt."); }, c.quan_ly ? "Lưu" : "Gửi đề nghị"));
  xem();
  goc.append(h("a", { class: "nut-chu cg-ve", href: "#/chuyen-gia" }, bieu("mui_ten", 14), "Mọi chuyên gia"), tren);
  const dung = (b, co) => bam(async () => { await goi("POST", `${D}/${ma}/ban/${b.ma}`, { dung: co }); await lai(); });
  const khac = (b) => [["Tên", "ten"], ["Làm gì", "mo_ta"], ["Cách làm việc", "vai"]].filter(([, k]) => b.ban[k] !== c[k]).map(([t, k]) => [h("p", { class: "nho" }, t), h("p", { class: "ban-moi" }, b.ban[k])]);
  for (const b of c.ban.filter((x) => x.kieu === "de_nghi")) goc.append(h("section", { class: "the-kinh ung-dung" }, h("div", { class: "ud-ten" }, h("h2", {}, `${b.ai} đề nghị sửa`), h("span", { class: "huy cho" }, "Chưa dùng")), b.vi_sao && h("p", {}, b.vi_sao), khac(b),
    h("div", { class: "hang" }, ...(KHOI.nutBan ? [KHOI.nutBan(c, b, lai)] : []), nut("Dùng bản này", dung(b, true), { kieu: "nut-xac-nhan" }), nut("Bỏ", dung(b, false)))));
  for (const f of KHOI) { const o = h("section", { class: "the-kinh ung-dung" }); goc.append(o); f(o, c, lai).catch((e) => o.replaceChildren(khoiLoi(e))); }
  const cu = c.ban.filter((x) => x.kieu === "cu");
  if (cu.length) goc.append(h("details", { class: "viec-xong" }, h("summary", {}, bieu("mui_ten", 16), `Các bản trước (${cu.length})`), h("ul", { class: "ds-the" }, cu.map((b) => h("li", { class: "the-kinh ung-dung" }, h("p", { class: "nho" }, `Dùng tới ${lucNao(b.luc, true)}`), khac(b), h("div", { class: "hang" }, nut("Quay lại bản này", dung(b, true))))))));
}

async function veNhip(goc) {
  goc.append(tab("nhip"), h("p", { class: "dan" }, "Việc từng người đang làm, vừa làm, sắp làm. Số lượt tính trong 30 ngày qua."));
  const khung = h("div"), KQ = { xong: "", loi: "Hỏng", dung: "Đã dừng" };
  goc.append(khung);
  const viec = (v) => [v.hoi_thoai ? h("a", { href: `#/tro-chuyen/${v.hoi_thoai}/${v.tin}` }, v.ten || "Cuộc chưa đặt tên") : v.ten, h("span", { class: "nho" }, [lucNao(v.luc, true), v.vi, KQ[v.trang_thai]].filter(Boolean).join(" · "))];
  const dong = (c) => h("li", {}, h("a", { class: "cg-mo", href: "#/chuyen-gia/" + c.ma }, anhCg(c), h("strong", {}, c.ten)), h("dl", {}, h("div", {}, h("dt", {}, "Đang làm"), h("dd", {}, c.dang.length ? c.dang.map((v) => h("p", { class: "dang" }, viec(v))) : "Không")),
    h("div", {}, h("dt", {}, "Vừa làm"), h("dd", {}, c.gan ? viec(c.gan) : "Chưa có")), h("div", {}, h("dt", {}, "Sắp làm"), h("dd", {}, c.toi ? [c.toi.ten, h("span", { class: "nho" }, lucNao(c.toi.luc, true))] : "Không có lịch")), h("div", {}, h("dt", {}, "Lượt"), h("dd", {}, String(c.luot)))));
  const nap = async () => {
    const ds = await lay(D + "/nhip"), co = ds.filter((c) => c.dang.length || c.gan || c.toi), im = ds.filter((c) => !co.includes(c)), moKhung = khung.querySelector("details")?.open;
    khung.replaceChildren(co.length ? h("ul", { class: "cg-nhip the-kinh" }, co.map(dong)) : h("p", { class: "nho" }, "30 ngày qua chưa ai làm việc gì."), im.length ? h("details", { class: "viec-xong", open: moKhung }, h("summary", {}, bieu("mui_ten", 16), `Chưa làm gì (${im.length})`), h("p", {}, im.map((c) => c.ten).join(", "))) : "");
  };
  await nap();
  const hen = setInterval(() => { if (!khung.isConnected) return clearInterval(hen); if (!document.hidden) nap().catch(() => {}); }, 5000);
}

export const trang = [{ ma: "chuyen-gia", ten: "Chuyên gia", bt: "chuyen_gia", nhom: "lam", thu: 3, rong: true, tenThe: "Mọi chuyên gia", tu: "nhân viên trợ lý nhịp", ta: "Mỗi người giỏi một nghề. Bấm để nói chuyện riêng, hoặc cứ hỏi Zero, Zero tự nhờ. Trong trò chuyện gõ @ rồi tên để gọi đúng người.", ve }];

// ---------- phần việc của chuyên gia, trên câu trả lời ----------
const TT = { cho: "đợi tới lượt", dang: "đang làm", xong: "xong", loi: "chưa xong", dung: "đã dừng" }, hang = new Map();
function taoPhan() {
  const dau = h("summary"), than = h("div", { class: "cg-phan" });
  let v, huy = null, daMo = "";
  const nap = async () => {
    if (!el.open || !v.hoi_thoai || daMo === v.tin) return;
    daMo = v.tin;
    try {
      const { taoTinZero } = await import("../tin.js"), t = (await lay("/hoi-thoai/" + v.hoi_thoai)).tin.find((x) => x.ma === v.tin);
      const o = taoTinZero({ ...t, ai: null }, [], { doi() {}, chiXem: true });
      than.replaceChildren(h("details", { class: "nho" }, h("summary", {}, "Lời giao"), h("p", { class: "van-tho" }, v.giao)), o.el);
      if (t.trang_thai === "dang") { huy = new AbortController(); theoLuong(v.hoi_thoai, o, huy.signal); }
    } catch (e) { daMo = ""; than.replaceChildren(khoiLoi(e, nap)); }
  };
  const el = h("details", { class: "buoc cg-viec", ontoggle: () => { if (el.open) nap(); else if (huy) { huy.abort(); huy = null; daMo = ""; } } }, dau, than);
  return { el, dat(moi) {
    v = moi;
    el.classList.toggle("loi", v.trang_thai === "loi");
    dau.replaceChildren(anhCg(v, "nho"), h("span", { class: "buoc-nhan" }, h("strong", {}, v.ten), " " + (TT[v.trang_thai] || "") + ": " + v.giao), v.trang_thai === "dang" || v.trang_thai === "cho" ? h("span", { class: "xoay" }) : "", bieu("mui_ten", 14));
    if (!v.hoi_thoai) than.replaceChildren(h("p", { class: "nho" }, "Chưa bắt đầu."));
    nap();
  } };
}
export function dauTin(tin) {
  const theo = (tin.mang?.cong_su || []).filter((v) => v.trang_thai === "theo"), ds = (tin.mang?.cong_su || []).filter((v) => v.trang_thai !== "theo");
  if (theo.length && !ds.length) return h("p", { class: "nho cg-theo" }, "Làm theo cách của ", theo.map((v) => h("a", { href: "#/chuyen-gia/" + v.ma }, anhCg(v, "nho"), v.ten)));
  if (!ds.length) return null;
  if (!hang.has(tin.ma)) hang.set(tin.ma, []);
  const co = hang.get(tin.ma);
  ds.forEach((v, i) => (co[i] ??= taoPhan()).dat(v));
  return h("div", { class: "cg-cac-phan", role: "group", "aria-label": "Các chuyên gia" }, co.map((x) => x.el));
}

// ---------- thẻ dưới câu trả lời: đề xuất chuyên gia, hẹn ngày xem lại ----------
export function duoiTin(tin) {
  const cg = tin.trang_thai === "xong" && tin.mang?.de_xuat_cg, hen = tin.trang_thai === "xong" && tin.mang?.hen;
  if (!cg && !hen) return null;
  const o = h("div", { class: "cg-duoi" });
  const lam = (duong, kho, moi) => bam(async () => { Object.assign(kho, moi(await goi("POST", D + duong, { tin: tin.ma })), { xong: 1 }); ve_(); });
  const ve_ = () => o.replaceChildren(...[
    cg && (cg.xong ? h("div", { class: "da-nho" }, bieu("chuyen_gia", 16), h("span", {}, h("strong", {}, cg.ten), cg.sua ? " có một bản mới đang đợi thử." : cg.cho ? " đã gửi Quản lý duyệt." : " đã có mặt."), h("a", { class: "nut-chu", href: "#/chuyen-gia/" + cg.chuyen_gia }, "Xem"))
      : h("section", { class: "the-hoi", "aria-label": "Đề xuất chuyên gia" }, h("div", { class: "the-dau" }, bieu("chuyen_gia", 20), h("strong", {}, (cg.sua ? "Sửa cách làm việc của " : "Thêm chuyên gia ") + cg.ten)), h("p", {}, cg.vi_sao || cg.mo_ta), h("details", {}, h("summary", { class: "nut-chu" }, "Xem cách làm việc"), h("p", { class: "ban-moi" }, cg.vai)),
        h("div", { class: "hang" }, nut(cg.sua ? "Đưa vào hồ sơ" : "Tạo", lam("/de-xuat", cg, (r) => ({ chuyen_gia: r.ma, cho: !!r.cho })), { kieu: "nut-xac-nhan" })))),
    hen && (hen.xong ? h("div", { class: "da-nho" }, bieu("viec", 16), h("span", {}, `Đã đặt: ${hen.ten}, ${hen.luc}.`), h("a", { class: "nut-chu", href: "#/viec" }, "Xem"))
      : h("div", { class: "hang cg-hen" }, h("span", {}, hen.ten), nut("Đặt lịch " + hen.luc.replace("Một lần, ", ""), lam("/hen", hen, () => ({})), { bt: "viec" })))].filter(Boolean));
  ve_();
  return o;
}

// ---------- ô soạn: gọi @tên, chọn model cho cuộc này ----------
let khoaModel = ""; // chỗ nhớ lựa chọn của cuộc đang mở
const docModel = () => { try { return JSON.parse(localStorage.getItem(khoaModel)); } catch { return null; } };
export const kemGui = () => { const m = docModel(); return m ? { cong_su: { may: m.may, model: m.model } } : {}; };

function nutModel(soan) {
  const b = nutHinh("model", "Model cho cuộc này", bam(async () => {
    const ds = await lay("/model/cuoc"), nay = docModel(), chon = (m) => () => { if (m) localStorage.setItem(khoaModel, JSON.stringify(m)); else localStorage.removeItem(khoaModel); d.close(); veLai(); };
    const dong = (ten, m, co) => nut(ten, chon(m), { kieu: "cg-model", "aria-pressed": String(co) });
    const d = hop("Model cho cuộc này", h("p", { class: "nho" }, "Chỉ đổi cuộc đang mở. Cuộc mới lại theo bộ não."), dong("Theo bộ não" + (ds[0]?.dang ? ` (đang là ${ds[0].dang})` : ""), null, !nay),
      ds.filter((x) => x.model.length).map((x) => [h("p", { class: "nho" }, x.ten), h("div", { class: "hang" }, x.model.map((m) => dong(m.ten, { may: x.may, model: m.ma, ten: m.ten }, nay?.may === x.may && nay.model === m.ma)))]));
  }), { class: "tron" });
  const veLai = () => { const m = docModel(); b.classList.toggle("co-model", !!m); b.title = m ? "Cuộc này dùng " + m.ten : "Model cho cuộc này"; b.setAttribute("aria-label", b.title); };
  soan.chonModel = () => b.click();
  soan.o.addEventListener("doi-cuoc", ({ detail: { moi, mo } }) => {
    const cu = docModel(), khoaCu = khoaModel;
    khoaModel = moi.replace("zero.nhap.", "zero.model.");
    if (!mo && cu) { localStorage.removeItem(khoaCu); localStorage.setItem(khoaModel, JSON.stringify(cu)); } // cuộc mới vừa có mã: mang lựa chọn theo
    veLai();
  });
  return b;
}

function goiTen(soan) {
  const o = soan.o, bang = h("ul", { class: "cg-goi", role: "listbox", "aria-label": "Gọi chuyên gia", hidden: true });
  let ds = null, khop = [], i = 0, tu = 0, tai = 0;
  const dong = () => { bang.hidden = true; khop = []; };
  const chon = (c) => { const sau = o.value.slice(o.selectionStart); o.value = `${o.value.slice(0, tu)}@${c.ten} ${sau.trimStart()}`; const den = tu + c.ten.length + 2; dong(); o.focus(); o.setSelectionRange(den, den); o.dispatchEvent(new Event("input")); };
  const veBang = () => { bang.hidden = !khop.length; bang.replaceChildren(...khop.map((c, j) => h("li", { role: "option", "aria-selected": String(j === i), onpointerdown: (e) => { e.preventDefault(); chon(c); } }, anhCg(c, "nho"), h("span", {}, h("strong", {}, c.ten), " ", h("span", { class: "nho" }, c.mo_ta))))); };
  o.addEventListener("input", async () => {
    const m = /(^|\s)@([^@\n]{0,40})$/.exec(o.value.slice(0, o.selectionStart));
    if (!m || (!soan.goiDuoc && o.value.slice(0, m.index).trim())) return dong(); // cuộc thường: chỉ gọi ở đầu câu
    if (!soan.goiDuoc && (!ds || Date.now() - tai > 30000)) { try { ds = (await lay(D)).ds; tai = Date.now(); } catch { return; } }
    tu = m.index + m[1].length; i = 0;
    khop = (soan.goiDuoc || ds).filter((c) => thuong(c.ten).startsWith(thuong(m[2]))).slice(0, 6); veBang();
  });
  o.addEventListener("keydown", (e) => {
    if (bang.hidden || e.isComposing) return;
    if (e.key === "ArrowDown" || e.key === "ArrowUp") { i = (i + (e.key === "ArrowDown" ? 1 : khop.length - 1)) % khop.length; veBang(); } else if (e.key === "Enter" || e.key === "Tab") chon(khop[i]); else if (e.key === "Escape") dong(); else return;
    e.preventDefault(); e.stopImmediatePropagation();
  }, true);
  o.addEventListener("blur", dong);
  soan.el.prepend(bang);
}
export const oSoan = (soan) => { goiTen(soan); return nutModel(soan); };

// ---------- nhờ một chuyên gia khác góp ý câu trả lời này ----------
export const nutTin = (tin, khung) => tin.trang_thai === "xong" && tin.chu && khung.gui && nut("Góp ý", bam(async () => {
  const ds = (khung.phong?.() || (await lay(D)).ds).filter((c) => c.ma !== (tin.ai?.ma || ""));
  if (!ds.length) return bao("Chưa có chuyên gia nào để hỏi ý.", { nutThem: ["Thêm", () => di("moi")] });
  const d = hop("Nhờ ai góp ý?", h("div", { class: "ds-gan" }, ds.map((c) => h("button", { type: "button", class: "cg-mo cg-chon", onclick: () => { d.close(); khung.gui(`@${c.ten} đọc câu trả lời ngay trên rồi góp ý: chỗ nào chưa đúng, còn thiếu gì, nên sửa ra sao.`).catch(() => {}); } }, anhCg(c), h("span", {}, h("strong", {}, c.ten), c.mo_ta && h("span", { class: "nho" }, c.mo_ta))))));
}), { bt: "chuyen_gia", kieu: "nut-chu", title: "Nhờ một chuyên gia đọc lại câu này" });
