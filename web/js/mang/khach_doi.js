// Hàng khách đang đợi ngay trong chat: mỗi khách một thẻ, thẻ đầu mở, thẻ sau gập còn ba dòng. Đọc, sửa, bấm Gửi. Đường gửi và đường soạn là của trang Khách.
// Sổ của câu trả lời chỉ có mã cuộc chat (tin.mang.khach_doi.ma), còn thẻ hỏi máy chủ tình trạng lúc này, nên mở lại hôm sau vẫn đúng.
import { h, bieu, nut, oNhap, baoLoi } from "../dom.js";
import { goi, lay, phien } from "../goi.js";
import { ngayGio, hoaDau } from "../ngay-gio.js";
import { anh } from "../xung-ho.js";
import { TEN_KENH, doiLau, nguonCau, anhTin, suaTheoHua } from "./khach.js";

const NHIP = 2500, NHIP_XONG = 15000, CUNG_LUC = 4, KHOA_ENTER = 450; // mili giây hỏi lại khi còn khách đợi, khi đã hết; số câu nhờ soạn một lúc; vừa đổi thẻ thì phím Gửi đang đè chưa tính
const laChuot = () => matchMedia("(hover: hover)").matches;
const NHO = (ma) => "zero.hk." + ma;
const docNho = (ma) => { try { return JSON.parse(localStorage.getItem(NHO(ma))); } catch { return null; } };
const quenNho = (ma) => localStorage.removeItem(NHO(ma));
const HOI = () => `Hỏi ${anh()} một điều`;
const daSo = new Map(); // (cuộc, câu) → câu này có hứa đổi đơn không: mở lại cuộc trò chuyện thì khỏi hỏi model lần nữa
const cau = (...x) => x.filter(Boolean).join(" ");
const tenDieu = (y) => hoaDau(y.replace(/\s*\([^)]*$/, "").replace(/[?. ]+$/, "")); // tên điều bị cắt giữa ngoặc thì bỏ cả ngoặc

function taoThe(ma, hang) {
  let s = null, co = null, dangSoan = false, dangGui = false, daGui = false, boQua = false, mo = false, daNhac = false, khoaEnter = 0, thuSoan = "", loiSoan = "", don = null, dangSoDon = false, loiCu = "", dien = [], ghiNho = true, bo = "", moCa = false, soCa = 0;
  // co: lời soạn đang nằm trong ô, {chu, luc, zero, vuong, vi_sao}. don: đơn mà lời này hứa đổi. loiCu: lời người đã sửa mà khách nhắn thêm nên phải cất đi. dien: điều vừa đáp mà bảo đừng nhớ. bo: lời soạn theo đơn cũ, viết lại không được thì cũng không bày ra nữa
  const oTen = h("strong"), oPhu = h("span", { class: "hk-phu" }), oHuy = h("span", { class: "huy" }), oNoi = h("span", { class: "hk-noi" }), oLoi = h("span", { class: "hk-loi" });
  const idThan = "hk" + ma + Math.random().toString(36).slice(2, 7);
  const dau = h("button", { type: "button", class: "hk-dau", "aria-expanded": "false", "aria-controls": idThan, onclick: () => { if (s?.mo) mo ? datMo(false) : hang.chiMo(the); } }, h("span", { class: "hk-hang" }, oTen, oPhu, oHuy, bieu("mui_ten", 14)), oNoi, oLoi);
  const oBao = h("p", { class: "hk-bao", role: "status" }), oKhach = h("blockquote", { class: "hk-khach" }), oCa = h("div", { class: "hk-ca", hidden: true }), oHoi = h("div"), oNhac = h("div", { class: "hk-nhac" }), oNguon = h("ul", { class: "kh-nguon nho", "aria-label": "Zero lấy ở đâu" });
  const o = h("textarea", { rows: "2", placeholder: "Trả lời khách", oninput: () => { thoiNhac(); luu(); cao(); veNut(); hang.doi(); }, onkeydown: (e) => {
    if (e.key === "Enter" && (e.ctrlKey || e.metaKey) && !e.isComposing) { e.preventDefault(); if (performance.now() > khoaEnter) guiPhim(); }
    else if (e.key === "Escape") { e.preventDefault(); e.stopPropagation(); datMo(false); dau.focus(); }
  } });
  const nutGui = nut("Gửi", () => guiRoiSang(), { kieu: "nut-xac-nhan", title: "Ctrl Enter: gửi rồi sang khách kế" }), nutBo = nut("Bỏ qua", () => { boQua = true; ve(); hang.sang(the); }, { title: "Để khách này lại, khách vẫn đang đợi" });
  const nutCa = nut("Mở cả cuộc", () => { moCa = !moCa; veCa(); }, { kieu: "nut-chu", "aria-expanded": "false" }), nutSoan = nut("Soạn lại", () => soan({}), { kieu: "nut-chu" });
  const than = h("div", { class: "hk-than", id: idThan, hidden: true }, oKhach, oCa, oBao, oHoi, o, oNhac, oNguon, h("div", { class: "hang hk-nut" }, nutGui, nutBo, h("span", { class: "day" }), nutSoan, nutCa));
  const el = h("li", { class: "hk-the" }, dau, than);

  const cao = () => { if (CSS.supports("field-sizing", "content")) return; o.style.height = "auto"; o.style.height = o.scrollHeight + 2 + "px"; };
  const daSua = () => (co ? o.value !== co.chu : !!o.value.trim());
  const hong = () => (s?.mo && s.tra?.vai === "nguoi" && s.tra.sau_khach && s.tra.trang_thai === "hong" ? s.tra : null);
  const thieu = () => (!hong() && co?.zero?.thieu_y?.[0]) || null;
  const luu = () => { daSua() && o.value.trim() && s ? localStorage.setItem(NHO(ma), JSON.stringify({ chu: o.value, so: s.hoi_so })) : quenNho(ma); };
  const nhac = () => (don ? `${don.hua.xin ? "Khách xin đổi" : "Lời này hứa"} ${don.hua.moi}, ${don.kieu === "don" ? "đơn" : "lịch"} ${don.so} đang ghi ${don.hua.cu}.` : thieu() ? s.het_han : s.het_han || co?.vuong || "");
  const thoiNhac = () => { daNhac = false; oNhac.classList.remove("nhin"); };
  const du = () => !!(s?.mo && !boQua && !dangGui && !daGui && !dangSoan && !dangSoDon && !hong() && co && !co.vuong && !don && !s.het_han && o.value.trim());

  function datLoi(n) { // đặt lời Zero soạn vào ô
    co = { ...n }; o.value = n.chu; don = null; thoiNhac(); luu(); cao();
    if (document.activeElement === o) khoaEnter = performance.now() + KHOA_ENTER; // lời vừa đổi dưới tay người đang bấm thì chưa gửi
    if (n.chu && s.don_mo) soDon(n.chu);
  }
  async function soDon(chu) {
    const khoa = ma + chu + JSON.stringify(s.moc.don); dangSoDon = true;
    try { if (!daSo.has(khoa)) daSo.set(khoa, goi("POST", "/don-khach/doi-theo-cau", { cuoc: ma, chu }).then((r) => r.don)); const d = await daSo.get(khoa); if (o.value === chu) don = d?.hua ? d : null; } catch { daSo.delete(khoa); } // không so được thì thôi, như trang Khách
    dangSoDon = false; ve(); hang.doi();
  }

  async function soan(theo) {
    if (dangSoan) return;
    dangSoan = true; loiSoan = ""; ve();
    try { await goi("POST", `/bot-khach/soan/${ma}`, theo); if (!theo.san) quenSua(); } catch (e) { loiSoan = cau(e.loi || String(e), e.cach_sua); }
    dangSoan = false; await hang.nap(); ve(); hang.doi();
    if (!theo.san && mo && laChuot()) vaoO();
  }
  const quenSua = () => { co = null; o.value = ""; quenNho(ma); };

  // Máy chủ vừa nói tình trạng mới. Khách nhắn thêm, người khác trả lời, đơn đổi: báo ngay trên thẻ và lời cũ không còn gửi được
  function capNhat(t) {
    const cu = s; s = t;
    if (!cu) {
      const n = docNho(ma);
      if (n?.so === t.hoi_so && t.mo) o.value = n.chu; else if (n) { loiCu = t.mo ? n.chu : ""; quenNho(ma); }
      if (!o.value && hong()) o.value = hong().chu;
    } else {
      const donDoi = Object.entries(cu.moc.don).some(([m, d]) => t.moc.don[m] !== d);
      if (cu.mo && !t.mo && !daGui && !dangGui) { catLoi(); bao(t.tra?.sau_khach ? `${t.tra.nguoi || (t.tra.vai === "bot" ? "Bot" : "Có người")} vừa trả lời khách này.` : "Khách này không còn phải đợi."); }
      else if (t.hoi_so > cu.hoi_so && t.mo) { catLoi(); daGui = boQua = false; dien = []; bao(t.co_bot && t.tu_soan ? "Khách vừa nhắn thêm. Zero đang soạn lại." : "Khách vừa nhắn thêm."); }
      else if (donDoi && t.mo && !dangSoan && (co || o.value)) {
        const daCoMoi = t.dang_lai || t.nhap && t.nhap.luc !== cu.nhap?.luc; // máy chủ đã tự viết lại theo đơn mới, hay đang viết
        if (!daCoMoi) bo = t.nhap?.luc || ""; catLoi(); bao(t.co_bot ? "Đơn vừa đổi. Zero đang soạn lại theo đơn mới." : "Đơn vừa đổi."); if (!daCoMoi && t.co_bot) { ve(); soan({}); return; }
      }
    }
    if (!t.mo) { if (cu?.mo || !cu) { co = null; datMo(false); } }
    else if (t.nhap && !dangSoan && t.nhap.luc !== bo && !daSua() && (!co || co.chu !== t.nhap.chu || co.luc !== t.nhap.luc)) {
      const truocThieu = co?.zero?.thieu_y?.length;
      datLoi({ ...t.nhap, vuong: t.vuong });
      if (truocThieu && !t.vuong && !dien.length && hang.vuaDay !== ma) bao(`Zero viết lại được nhờ điều ${anh()} vừa trả lời.`);
      else if (/đang soạn lại/.test(oBao.textContent)) bao(oBao.textContent.replace(/Zero đang soạn lại/, "Zero đã soạn lại"));
    } else if (co && t.nhap?.luc === co.luc) co.vuong = t.vuong;
    if (t.mo && !t.nhap && !o.value.trim() && !co && !hong() && !dangSoan && !dangGui && t.co_bot && t.tu_soan) {
      const lan = t.hoi_so + t.dang_lai;
      if (thuSoan !== lan) { thuSoan = lan; hang.xepSoan(() => soan({ san: true })); }
    }
    ve(); if (moCa && soCa !== t.moc.so) veCa();
  }
  function catLoi() { if (daSua() && o.value.trim() && !daGui) loiCu = o.value; co = don = null; o.value = ""; quenNho(ma); thoiNhac(); }
  const bao = (chu) => { oBao.textContent = chu; };

  // ---------- gửi ----------
  async function gui() {
    const chu = o.value.trim(), h_ = hong(), moc = s.moc;
    if (!chu || dangGui || daGui) return null;
    dangGui = true; bao(""); ve(); hang.doi();
    let loi = null;
    try {
      const t = h_ && h_.chu === chu ? await goi("POST", `/khach/tin/${h_.ma}/gui-lai`, { moc }) : await goi("POST", `/khach/cuoc/${ma}/gui`, { chu, moc });
      if (t.trang_thai === "xong") { daGui = true; quenNho(ma); loiCu = ""; } else loi = t.loi || "Kênh không nhận tin này.";
    } catch (e) { loi = cau(e.loi || String(e), e.cach_sua); }
    dangGui = false; await hang.nap(); // 409: khách vừa nhắn thêm hay ai đó đã trả lời, thẻ tự nói và soạn lại
    if (loi && !oBao.textContent && !hong()) bao(loi);
    ve(); hang.doi();
    return { ma, ten: ten(), loi };
  }
  function guiRoiSang() {
    if (!o.value.trim()) return (oHoi.querySelector("input[type=text]") || o).focus();
    if (dangGui || daGui) return;
    const cho = gui(); hang.sang(the);
    cho.then((r) => { if (r?.loi) hang.ket([r]); });
  }
  function guiPhim() { // như Enter ở trang Khách: còn điều Zero chưa biết thì tới ô đó, còn lời nhắc thì đọc đã
    if (!daSua() && thieu()) return oHoi.querySelector("input[type=text]")?.focus();
    if (!daSua() && nhac() && !daNhac) { daNhac = true; khoaEnter = performance.now() + KHOA_ENTER; oNhac.classList.add("nhin"); nutGui.replaceChildren("Gửi dù vậy"); return; }
    guiRoiSang();
  }

  // ---------- vẽ ----------
  const ten = () => s?.ten || "Khách chưa rõ tên";
  function tinhTrang() {
    if (dangGui || daGui && s.mo) return ["Đang gửi", ""];
    if (!s.mo) return [s.tra?.sau_khach && s.tra.trang_thai !== "hong" ? "Đã trả lời" : "Không còn đợi", "tot"];
    if (hong()) return ["Chưa gửi được", "loi"];
    if (boQua) return ["Để lại", ""];
    if (dangSoan || s.dang_lai || !co && !o.value && !loiSoan && s.co_bot && s.tu_soan) return ["Đang soạn", ""];
    if (thieu()) return [HOI(), "cho"];
    if (nhac()) return ["Đọc kỹ", "cho"];
    if (dangSoDon) return ["Đang so với đơn", ""];
    return o.value.trim() ? ["Gửi được", "tot"] : ["Chưa có lời", ""];
  }
  const datMo = (m) => { mo = m && !!s?.mo; than.hidden = !mo; dau.setAttribute("aria-expanded", String(mo)); el.classList.toggle("mo", mo); if (mo) cao(); };
  function ve() {
    if (!s) return;
    const [chu, loai] = tinhTrang(), noi = s.noi.trim();
    oTen.textContent = ten(); oPhu.textContent = [TEN_KENH[s.loai_kenh], s.cho && `đợi ${doiLau(s.cho_luc)}`].filter(Boolean).join(", ");
    oHuy.className = "huy " + loai; oHuy.replaceChildren(...(chu.startsWith("Đang") ? [h("span", { class: "xoay" })] : []), chu);
    el.classList.toggle("xong", !s.mo); el.classList.toggle("thieu", !!thieu()); dau.setAttribute("aria-disabled", String(!s.mo));
    oNoi.textContent = s.mo ? noi.replace(/\s*\n\s*/g, " / ") : ""; oKhach.textContent = noi;
    oLoi.textContent = !s.mo ? (s.tra?.sau_khach ? `${ngayGio(s.tra.luc)}${s.tra.nguoi ? ", " + s.tra.nguoi : ""}: ${s.tra.chu || "Đã gửi ảnh"}` : "") : thieu() ? "Zero chưa biết: " + tenDieu(thieu().y).replace(/^./, (c) => c.toLowerCase()) : o.value;
    veHoi(); veNut();
    const n = nhac(), l = hong();
    oNhac.replaceChildren(...[l && h("p", { class: "nhac hk-loi-gui" }, bieu("canh_bao", 16), h("span", {}, l.loi)), n && h("p", { class: "nhac" }, bieu("canh_bao", 16), h("span", {}, n)),
      don && nut(`Sửa ${don.kieu === "don" ? "đơn" : "lịch"} luôn`, async (e) => { const b = e.currentTarget; b.disabled = true; try { if (await suaTheoHua(don)) await hang.nap(); else location.hash = "#/khach/" + ma; } catch (x) { baoLoi(x); b.disabled = false; } }, { bt: "sua" }),
      loiSoan && !o.value && h("p", { class: "nho" }, loiSoan), !s.co_bot && h("p", { class: "nho" }, "Lập một bot ở trang Khách thì Zero soạn sẵn được."),
      loiCu && h("p", { class: "nho hk-cu" }, "Lời đang sửa dở vẫn còn. ", nut("Lấy lại để sửa tiếp", () => { o.value = loiCu; loiCu = ""; luu(); ve(); o.focus(); }, { kieu: "nut-chu" }))].filter(Boolean));
    oNguon.replaceChildren(...(daSua() ? [] : nguonCau(co?.zero?.nguon || [])));
    if (mo) cao();
  }
  function veNut() {
    nutGui.disabled = dangGui || !o.value.trim(); nutGui.replaceChildren(hong()?.chu === o.value.trim() ? "Gửi lại" : daNhac ? "Gửi dù vậy" : "Gửi");
    nutSoan.hidden = !s?.co_bot; nutSoan.disabled = dangSoan; nutSoan.textContent = dangSoan ? "Đang soạn" : co || o.value ? "Soạn lại" : "Zero soạn";
    o.setAttribute("aria-label", "Trả lời " + ten()); o.placeholder = dangSoan || tinhTrang()[0] === "Đang soạn" ? "Zero đang soạn sẵn câu trả lời" : thieu() ? "Trả lời điều ở trên, Zero viết lời này" : "Trả lời khách";
  }
  // Zero chưa biết: hỏi đúng một câu mỗi lần, qua đúng đường "Zero chưa biết" của trang Khách
  let dauHoi = "";
  function veHoi() {
    const x = thieu(), dauMoi = x && !dangSoan ? x.y + co.luc : dangSoan && dauHoi ? dauHoi : "";
    oHoi.querySelectorAll("button, input").forEach((b) => { b.disabled = dangSoan; });
    if (dauMoi === dauHoi) return;
    dauHoi = dauMoi;
    if (!x) return oHoi.replaceChildren();
    const con = co.zero.thieu_y.length, lech = x.chon?.length === 2;
    const dap = (chu) => { if (!chu.trim()) return oDap.focus(); const nho = ghiNho && !dien.length, them = { y: x.y, dap: chu, day: oDay.value.trim() || x.day || x.y }; if (!nho) dien.push(them); hang.vuaDay = ma; bao(`Zero đang viết lại với điều ${anh()} vừa trả lời.`); soan({ dien: nho ? [them] : dien, nho }).then(() => bao("")); };
    const oDap = h("input", { type: "text", maxlength: "400", "aria-label": tenDieu(x.y), placeholder: "Đáp một lần, Zero viết lại" }), oDay = h("input", { type: "text", maxlength: "200", value: x.day || x.y }), oNho = oNhap("Nhớ khi khách hỏi", oDay); oNho.hidden = !ghiNho;
    oHoi.replaceChildren(h("form", { class: "hk-hoi", onsubmit: (e) => { e.preventDefault(); dap(oDap.value); }, onkeydown: (e) => { if (e.key === "Escape") { e.preventDefault(); e.stopPropagation(); o.focus(); } } },
      h("p", {}, h("strong", {}, tenDieu(x.y) + "?"), con > 1 && h("span", { class: "nho" }, ` Còn ${con - 1} điều nữa sau câu này.`)),
      lech && h("div", { class: "hang", role: "group", "aria-label": "Chọn bên đúng" }, x.chon.map((c) => nut(`${c.o}: ${c.chu}`, () => dap(c.chu)))),
      h("div", { class: "hang" }, oDap, h("button", { class: "nut" }, "Trả lời")),
      !dien.length && h("label", { class: "o-chon" }, h("input", { type: "checkbox", checked: ghiNho, onchange: (e) => { ghiNho = e.currentTarget.checked; oNho.hidden = !ghiNho; } }), "Nhớ cho lần sau, bot cũng biết"), !dien.length && oNho));
    if (mo && laChuot() && (document.activeElement === o || document.activeElement === document.body) && el.closest(".hk")?.contains(document.activeElement)) oDap.focus({ preventScroll: true });
  }
  async function veCa() {
    nutCa.textContent = moCa ? "Gập cuộc chat" : "Mở cả cuộc"; nutCa.setAttribute("aria-expanded", String(moCa)); oCa.hidden = !moCa; oKhach.hidden = moCa;
    if (!moCa) return;
    soCa = s.moc.so;
    try {
      const c = await lay(`/khach/cuoc/${ma}?xem_truoc=true`);
      const ol = h("ol", { class: "kh-tin", tabindex: "0", "aria-label": "Cuộc chat với " + ten() }, c.tin.map((t) => h("li", { class: "kh-bong " + (t.vai === "khach" ? "vao" : "ra") + (t.vai === "bot" ? " bot" : "") + (t.trang_thai === "hong" ? " hong" : "") }, h("div", { class: "kh-than-bong" }, t.chu && h("p", { class: "kh-chu" }, t.chu), t.tep.map((x) => anhTin(t, x.i))), h("p", { class: "nho" }, [t.vai === "bot" ? "Bot" : t.vai === "nguoi" ? t.nguoi : "", ngayGio(t.luc), t.trang_thai === "hong" && "chưa tới khách"].filter(Boolean).join(" · ")))));
      oCa.replaceChildren(ol, h("a", { class: "nut-chu", href: "#/khach/" + ma, onclick: () => { if (daSua() && o.value.trim()) localStorage.setItem("zero.kh." + ma, o.value); } }, "Sang trang Khách, xem cả hồ sơ và đơn"));
      ol.scrollTop = ol.scrollHeight;
    } catch (e) { oCa.replaceChildren(h("p", { class: "nho" }, cau(e.loi, e.cach_sua))); }
  }
  const vaoO = () => { khoaEnter = performance.now() + KHOA_ENTER; (oHoi.querySelector("input[type=text]:not(:disabled)") || o).focus({ preventScroll: true }); };
  const the = { ma, el, capNhat, du, gui, datMo, ten, chu: () => o.value.trim(), kenh: () => TEN_KENH[s.loai_kenh], tinhTrang: () => s && tinhTrang()[0], cho: () => !!s?.mo && !dangGui && !daGui, conLam: () => !!s?.mo && !boQua && !dangGui && !daGui, xong: () => daGui || !!s && !s.mo, hong: () => !!hong() && !dangGui, dangGui: () => dangGui, vao() { if (boQua) { boQua = false; ve(); } if (laChuot()) vaoO(); el.scrollIntoView({ block: "nearest", behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" }); }, boLai() { boQua = false; ve(); } };
  return the;
}

function taoHang(dsMa) {
  const cac = new Map(), oDem = h("h3", { tabindex: "-1" }), oPhu = h("span", { class: "nho" }), nutNhieu = nut("", () => moHoi(), { hidden: true }), oHoi = h("div", { class: "hk-gui", role: "group", "aria-label": "Sẽ gửi cho ai", hidden: true }), oKet = h("div", { class: "hk-ket", role: "status" }), ol = h("ol", { class: "hk-ds" });
  const nutThem = nut("", async () => { them(khachMoi); await nap(); }, { kieu: "nut-chu", hidden: true }), oCu = h("p", { class: "nho hk-cu-hon", hidden: true }, "Hàng khách đã bày lại ở câu bên dưới. ", nut("Mở ở đây", () => { giuMo = true; nap(); }, { kieu: "nut-chu" }));
  const el = h("section", { class: "hk", "aria-label": "Khách đang đợi" }, oCu, h("header", { class: "hk-tren" }, h("div", {}, oDem, oPhu), nutNhieu), oHoi, oKet, ol, nutThem);
  let hen = 0, so = 0, khachMoi = [], giuMo = false, dauTien = true, chon = null, dangLoat = false; // chon: đang hỏi "sẽ gửi cho ai", [{the, chu}] đúng như đang bày
  const doiSoan = []; let dangSoan = 0;
  const hang = {
    vuaDay: "", nap: () => nap(), doi: () => veTren(), ket: (kq) => veKet(kq),
    xepSoan(viec) { doiSoan.push(viec); const chay = async () => { if (dangSoan >= CUNG_LUC || !doiSoan.length) return; dangSoan += 1; try { await doiSoan.shift()(); } finally { dangSoan -= 1; chay(); } }; chay(); },
    chiMo(the) { for (const t of cac.values()) t.datMo(t === the); the.vao(); },
    sang(the) { // khách kế còn việc, hết lượt thì vòng lại từ đầu; hết hẳn thì con trỏ về dòng đếm để máy đọc nói ra
      const ds = [...cac.values()], i = ds.indexOf(the), ke = [...ds.slice(i + 1), ...ds.slice(0, i)].find((t) => t.conLam());
      if (ke) hang.chiMo(ke); else { the.datMo(false); veTren(); oDem.focus({ preventScroll: true }); }
    },
  };
  const them = (ds) => { for (const m of ds) if (!cac.has(m)) { const t = taoThe(m, hang); cac.set(m, t); ol.append(t.el); } el.dataset.ma = [...cac.keys()].join(); };

  function veTren() {
    if (dauTien) return;
    const ds = [...cac.values()], cho = ds.filter((t) => t.cho()).length, xong = ds.filter((t) => t.xong()).length, soanDo = ds.filter((t) => t.cho() && t.tinhTrang().startsWith("Đang")).length, du = ds.filter((t) => t.du());
    const dem = cho ? `${xong ? "Còn " : ""}${cho} khách đang đợi` : ds.some((t) => t.dangGui()) ? "Đang gửi câu cuối" : xong ? "Đã trả lời hết" : "Không còn khách nào đợi";
    if (oDem.textContent !== dem) oDem.textContent = dem;
    const dem_ = (chu) => ds.filter((t) => t.conLam() && t.tinhTrang() === chu).length, hoi = dem_(HOI()), ky = dem_("Đọc kỹ");
    oPhu.textContent = [cho > 0 && du.length > 0 && `${du.length} gửi được`, hoi > 0 && `${hoi} cần ${anh()} trả lời một điều`, ky > 0 && `${ky} cần đọc kỹ`, soanDo > 0 && `đang soạn ${soanDo}`].filter(Boolean).join(", ");
    nutNhieu.hidden = du.length < 2 || !!chon; nutNhieu.textContent = `Gửi ${du.length} câu đã đủ`; nutNhieu.disabled = dangLoat;
    nutThem.hidden = !khachMoi.length; nutThem.textContent = `Bày thêm ${khachMoi.length} khách đang đợi`;
    if (chon && !dangLoat) veHoi();
  }
  // Bấm "Gửi N câu đã đủ": kể sẽ gửi cho ai, lời gì, rồi mới gửi. Trong lúc đọc mà thẻ nào đổi thì rút ra khỏi danh sách
  function moHoi() { chon = [...cac.values()].filter((t) => t.du()).map((the) => ({ the, chu: the.chu() })); oKet.replaceChildren(); dauHoi = ""; veTren(); const b = oHoi.querySelector(".nut-xac-nhan"); b.dataset.tu = performance.now() + KHOA_ENTER; b.focus({ preventScroll: true }); oHoi.scrollIntoView({ block: "nearest" }); }
  const thoiHoi = () => { chon = null; dauHoi = ""; oHoi.hidden = true; oHoi.replaceChildren(); veTren(); };
  let dauHoi = "";
  function veHoi() {
    const con = chon.filter((x) => x.the.du() && x.the.chu() === x.chu), rut = chon.filter((x) => !con.includes(x)).map((x) => x.the.ten()), dau = JSON.stringify([con.map((x) => x.the.ma), rut]);
    if (dau === dauHoi) return;
    dauHoi = dau; oHoi.hidden = false; const dangO = oHoi.contains(document.activeElement);
    const b = nut(`Gửi ${con.length} câu`, () => { if (performance.now() > +(b.dataset.tu || 0)) guiLoat(con.map((x) => x.the)); }, { kieu: "nut-xac-nhan", disabled: !con.length });
    oHoi.replaceChildren(h("p", {}, h("strong", {}, `Sẽ gửi cho ${con.length} khách:`)), h("ul", {}, con.map((x) => h("li", {}, h("strong", {}, x.the.ten()), h("span", { class: "nho" }, " qua " + x.the.kenh()), h("p", {}, x.chu)))),
      rut.length > 0 && h("p", { class: "nhac" }, bieu("canh_bao", 16), h("span", {}, `${rut.join(", ")} vừa có thay đổi nên không gửi trong lượt này.`)) || "", h("div", { class: "hang" }, b, nut("Thôi", () => { thoiHoi(); nutNhieu.focus({ preventScroll: true }); })));
    if (dangO) { b.dataset.tu = performance.now() + KHOA_ENTER; b.focus({ preventScroll: true }); }
  }
  oHoi.addEventListener("keydown", (e) => { if (e.key === "Escape") { e.preventDefault(); e.stopPropagation(); thoiHoi(); nutNhieu.focus({ preventScroll: true }); } });
  async function guiLoat(ds) {
    dangLoat = true; chon = null; oHoi.hidden = true; oHoi.replaceChildren(); oDem.focus({ preventScroll: true });
    const kq = [];
    for (const t of ds) { oKet.replaceChildren(h("p", {}, h("span", { class: "xoay" }), `Đang gửi câu ${kq.length + 1} trên ${ds.length}`)); const r = await t.gui(); if (r) kq.push(r); }
    dangLoat = false; veKet(kq, true); veTren();
    const ke = [...cac.values()].find((t) => t.conLam()); if (ke) { for (const t of cac.values()) t.datMo(t === ke); if (document.activeElement === oDem && laChuot()) ke.vao(); }
  }
  function veKet(kq, loat) {
    const loi = kq.filter((r) => r.loi), xong = kq.length - loi.length, laiDuoc = loi.map((r) => cac.get(r.ma)).filter((t) => t.hong());
    oKet.replaceChildren(...[loat && xong > 0 && h("p", { class: "hk-duoc" }, bieu("xong", 16), h("span", {}, `Đã gửi ${xong} câu.`)), ...loi.map((r) => h("p", { class: "nhac hk-loi-gui" }, bieu("canh_bao", 16), h("span", {}, h("strong", {}, r.ten), ` chưa nhận được: ${r.loi}`))),
      laiDuoc.length > 0 && nut(`Thử lại ${laiDuoc.length} câu`, () => guiLoat(laiDuoc.filter((t) => t.hong())), { bt: "thu_lai" })].filter(Boolean));
  }

  // Hàng này đã bày trọn ở một câu mới hơn thì gập lại, kẻo hai chỗ cùng gửi cho một khách
  function coMoiHon() {
    const ds = [...document.querySelectorAll(".hk")], sau = new Set(ds.slice(ds.indexOf(el) + 1).flatMap((x) => (x.dataset.ma || "").split(",")));
    return !giuMo && sau.size > 0 && [...cac.keys()].every((m) => sau.has(m) || !cac.get(m).cho() && !dauTien);
  }
  async function nap() {
    clearTimeout(hen); const lan = ++so;
    let r = null;
    try { r = await lay("/khach-doi?ma=" + [...cac.keys()].join()); } catch (e) { if (dauTien) { oDem.textContent = "Chưa xem được khách đang đợi"; oPhu.textContent = cau(e.loi, e.cach_sua); } }
    if (lan !== so) return; // đã có lần hỏi mới hơn, sau lúc bấm gửi
    if (r) {
      const ve = new Map(r.the.map((t) => [t.ma, t]));
      for (const [m, t] of cac) if (ve.has(m)) t.capNhat(ve.get(m)); else { t.el.remove(); cac.delete(m); } // khách đã xoá dữ liệu
      khachMoi = r.them;
      if (dauTien) { dauTien = false; const t = [...cac.values()].find((x) => x.conLam()); t?.datMo(true); }
      veTren();
    }
    const gap = coMoiHon(); el.classList.toggle("cu", gap); oCu.hidden = !gap;
    if (el.isConnected) hen = setTimeout(nhip, [...cac.values()].some((t) => t.cho()) ? NHIP : NHIP_XONG);
  }
  const nhip = () => { if (!el.isConnected) return; if (document.hidden || !el.offsetParent) { hen = setTimeout(nhip, NHIP); return; } nap(); };
  them(dsMa);
  oDem.textContent = "Đang xem khách đang đợi";
  return { el, them, nap };
}

const daTao = new Map(); // mã câu trả lời → hàng khách: câu trả lời vẽ lại nhiều lần mà chữ đang gõ trong thẻ còn nguyên
export function khoiTin(tin) {
  const ds = tin.mang?.khach_doi?.ma;
  if (!ds?.length || phien.chung) return null;
  let c = daTao.get(tin.ma);
  if (!c) { daTao.set(tin.ma, c = taoHang(ds)); if (daTao.size > 12) daTao.delete(daTao.keys().next().value); setTimeout(c.nap); } else { c.them(ds); if (!c.el.isConnected || c.so !== ds.length) setTimeout(c.nap); }
  c.so = ds.length;
  return c.el;
}
