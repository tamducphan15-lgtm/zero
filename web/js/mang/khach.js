// Khách: hộp thư mọi kênh, đơn và lịch, nối kênh, số liệu. Danh sách bên trái, cuộc chat ở giữa, hồ sơ bên phải; màn hẹp thì mỗi lúc một phần.
import { h, bieu, nut, nutHinh, congTac, khoiLoi, bieuMau, oNhap, bao, baoLoi, hop, hoiXoa, chepChu, lucNao, NET } from "../dom.js";
import { goi, lay, phien, dayTep } from "../goi.js";
import { chonO, bam } from "./cong_su.js";

NET.khach = "M22 12h-6l-2 3h-4l-2-3H2M5.45 5.11 2 12v6a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-6l-3.45-6.89A2 2 0 0 0 16.76 4H7.24a2 2 0 0 0-1.79 1.11Z";
NET.dinh = "M12 17v5M9 10.76a2 2 0 0 1-1.11 1.79l-1.78.9A2 2 0 0 0 5 15.24V16h14v-.76a2 2 0 0 0-1.11-1.79l-1.78-.9A2 2 0 0 1 15 10.76V7h1a2 2 0 0 0 0-4H8a2 2 0 0 0 0 4h1Z";
NET.nguoi_dung = "M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2M16 7a4 4 0 1 1-8 0 4 4 0 0 1 8 0Z";
const D = "/khach", AI = { cho: ["Chờ người", "cho"], bot: ["Bot đang lo", "tot"], nguoi: ["Người đang lo", ""], "": ["", ""] };
export const TEN_KENH = { telegram: "Telegram", messenger: "Messenger", zalo_oa: "Zalo OA", zalo_bot: "Zalo Bot", zalo: "Zalo", threads: "Threads", web: "Website" };
export const tien = (v) => Math.round(v).toLocaleString("vi-VN") + "đ";
export const doiLau = (luc) => { const p = Math.max(0, Math.round((Date.now() - new Date(luc)) / 6e4)); return p < 1 ? "vừa xong" : p < 90 ? `${p} phút` : p < 2880 ? `${Math.round(p / 60)} giờ` : `${Math.round(p / 1440)} ngày`; };
const TAB = [["", "Hộp thư"], ["don", "Đơn và lịch"], ["bot", "Bot trả lời"], ["kenh", "Kênh"], ["so-lieu", "Số liệu"]];
// Hàng thẻ của trang Khách, dùng cả ở trang Bot khách (là một thẻ của trang này)
export const theKhach = (dang) => h("nav", { class: "kh-tab", "aria-label": "Phần của trang Khách" }, TAB.map(([m, t]) => h("a", { href: m === "bot" ? "#/bot-khach" : "#/khach" + (m && "/" + m), "aria-current": m === dang ? "page" : null }, t)));

async function ve(goc, con) {
  const tab = TAB.some(([m]) => m === con && m !== "bot") ? con : "", than = h("div", { class: "kh-than" + (tab ? "" : " kh-day") });
  goc.append(theKhach(tab), than);
  try { await { "": veHop, don: veDon, kenh: veKenh, "so-lieu": veSoLieu }[tab](than, con); } catch (e) { than.replaceChildren(khoiLoi(e, () => { goc.replaceChildren(); ve(goc, con); })); }
}

// ---------- hộp thư ----------
const LOC = [["", "Tất cả"], ["cho", "Chờ người"], ["qua_gio", "Quá giờ"], ["chua_doc", "Chưa đọc"], ["bot", "Bot lo"], ["nguoi", "Người lo"]];

async function veHop(than, con) {
  const st = { tim: "", loc: "", kenh: "", nhan: "", ma: con || "" };
  const oLoc = h("div", { class: "kh-loc", role: "group", "aria-label": "Lọc cuộc chat" }), oDs = h("ul", { class: "kh-ds" }), oGiua = h("section", { class: "kh-giua", "aria-label": "Cuộc chat" }), oPhai = h("aside", { class: "kh-phai", "aria-label": "Hồ sơ khách" });
  let hen, henTim, dauDs = "", mo = null;
  const chonKenh = h("select", { "aria-label": "Kênh", onchange: (e) => { st.kenh = e.target.value; nap(); } }), chonNhan = h("select", { "aria-label": "Nhãn", onchange: (e) => { st.nhan = e.target.value; nap(); } });
  const khung = h("div", { class: "kh" }, h("section", { class: "kh-trai", "aria-label": "Các cuộc chat" }, h("input", { type: "search", placeholder: "Tên, số điện thoại, chữ trong tin", "aria-label": "Tìm khách", oninput: (e) => { st.tim = e.target.value; clearTimeout(henTim); henTim = setTimeout(nap, 250); } }), oLoc, h("div", { class: "kh-chon" }, chonKenh, chonNhan), oDs), oGiua, oPhai);
  than.append(khung);

  const dong = (c) => h("li", {}, h("a", { class: "kh-dong" + (c.chua_doc ? " moi" : ""), href: "#/khach/" + c.ma, "aria-current": c.ma === st.ma ? "true" : null, onclick: (e) => { e.preventDefault(); moCuoc(c.ma); } },
    h("span", { class: "kh-dong-dau" }, c.ghim && bieu("dinh", 13), h("strong", {}, c.ten || "Khách chưa rõ tên"), h("span", { class: "nho" }, lucNao(c.luc))),
    h("span", { class: "kh-cuoi" }, c.cuoi && (c.cuoi.vai === "khach" ? "" : c.cuoi.vai === "bot" ? "Bot: " : "Tiệm: ") + c.cuoi.chu),
    h("span", { class: "kh-dong-cuoi" }, h("span", { class: "nho" }, TEN_KENH[c.loai_kenh] + (c.kieu === "binh_luan" ? ", bình luận" : "")), c.ai && h("span", { class: "huy " + (c.qua_gio ? "loi" : AI[c.ai][1]) }, c.ai === "cho" && c.cho_luc ? `Chờ ${doiLau(c.cho_luc)}` : AI[c.ai][0]), c.cuoi?.hong && h("span", { class: "huy loi" }, "Chưa gửi được"), c.nhan.map((x) => h("span", { class: "huy" }, x)))));

  async function nap() {
    clearTimeout(hen);
    if (!khung.isConnected) return;
    if (!document.hidden) try {
      const r = await lay(`${D}/cuoc?` + new URLSearchParams({ tim: st.tim, loc: st.loc, kenh: st.kenh, nhan: st.nhan })), dau = JSON.stringify([r, st.ma, Math.floor(Date.now() / 6e4)]);
      if (dau !== dauDs) {
        dauDs = dau;
        oLoc.replaceChildren(...LOC.map(([m, t]) => h("button", { type: "button", "aria-pressed": String(st.loc === m), onclick: () => { st.loc = m; nap(); } }, t, m && r.dem[m] > 0 && h("span", { class: "kh-so" }, r.dem[m]))));
        const o = (sel, dau_, ds, co) => { sel.hidden = ds.length < (sel === chonKenh ? 2 : 1); sel.replaceChildren(h("option", { value: "" }, dau_), ...ds.map(([v, t]) => h("option", { value: v, selected: v === co }, t))); };
        o(chonKenh, "Mọi kênh", r.kenh.map((k) => [k.ma, `${TEN_KENH[k.loai]}: ${k.ten}`]), st.kenh); o(chonNhan, "Mọi nhãn", r.nhan.map((x) => [x, x]), st.nhan);
        const cuon = oDs.scrollTop;
        oDs.replaceChildren(...(r.ds.length ? r.ds.map(dong) : [h("li", { class: "kh-rong" }, r.kenh.length ? (st.tim || st.loc || st.kenh || st.nhan ? "Không có cuộc nào khớp." : "Chưa có khách nào nhắn.") : [h("p", {}, "Chưa nối kênh nào."), h("a", { class: "nut", href: "#/khach/kenh" }, "Nối kênh đầu tiên")])]));
        oDs.scrollTop = cuon;
      }
    } catch (e) { if (!oDs.children.length) oDs.replaceChildren(h("li", {}, khoiLoi(e, nap))); }
    clearTimeout(hen); hen = setTimeout(nap, 4000);
  }

  function moCuoc(ma) {
    st.ma = ma; mo?.thoi();
    history.replaceState(null, "", "#/khach" + (ma ? "/" + ma : ""));
    khung.classList.toggle("co-cuoc", !!ma);
    oPhai.replaceChildren();
    if (!ma) { mo = null; oGiua.replaceChildren(h("div", { class: "kh-rong" }, bieu("khach", 28), h("p", {}, "Chọn một cuộc chat ở bên trái."))); } else mo = cuocChat(ma, oGiua, oPhai, nap, () => moCuoc(""));
    dauDs = ""; return nap();
  }
  await moCuoc(st.ma);
}

function anhTin(t, i) {
  const dc = `/api/khach/tep/${t.ma}/${i}?bo_nao=${encodeURIComponent(phien.boNao)}`;
  return h("button", { type: "button", class: "kh-anh", "aria-label": "Xem ảnh lớn", onclick: () => hop("Ảnh", h("img", { class: "anh-lon", src: dc, alt: "Ảnh trong cuộc chat" })) }, h("img", { src: dc, alt: "Ảnh trong cuộc chat", loading: "lazy" }));
}

// Một cuộc chat: vẽ khung một lần, sau đó chỉ thêm tin mới, để chữ đang gõ và chỗ đang đọc không nhảy
function cuocChat(ma, oGiua, oPhai, napDs, dong) {
  let song = true, hen, c, dauPhai = "", dauTren = "", dauTin = "", anh = [];
  const oDau = h("header", { class: "kh-dau" }), oTin = h("ol", { class: "kh-tin", "aria-live": "polite" }), oNhap_ = h("div"), oAnh = h("div", { class: "tep-cho" }), oGhi = h("p", { class: "nho kh-ghi" });
  const o = h("textarea", { rows: "2", placeholder: "Trả lời khách", "aria-label": "Trả lời khách", value: localStorage.getItem("zero.kh." + ma) || "", oninput: () => { o.value ? localStorage.setItem("zero.kh." + ma, o.value) : localStorage.removeItem("zero.kh." + ma); },
    onkeydown: (e) => { if (e.key === "Enter" && !e.shiftKey && !e.isComposing && !matchMedia("(hover: none)").matches) { e.preventDefault(); nutGui.click(); } } });
  const chonAnh = h("input", { type: "file", accept: "image/*", multiple: true, class: "an-mat", tabindex: "-1", "aria-hidden": "true", onchange: async () => { for (const f of chonAnh.files) try { anh.push(await dayTep(f)); } catch (e) { baoLoi(e); } chonAnh.value = ""; veAnh(); } });
  const veAnh = () => oAnh.replaceChildren(...anh.map((a) => h("div", { class: "tep-the" }, bieu("tep", 16), h("span", { class: "tep-ten" }, a.ten), nutHinh("dong", "Bỏ " + a.ten, () => { anh = anh.filter((x) => x !== a); veAnh(); }))));
  const gui = async (chu, tep = []) => { const t = await goi("POST", `${D}/cuoc/${ma}/gui`, { chu, tep }); if (t.trang_thai === "hong") baoLoi({ loi: "Chưa gửi được.", cach_sua: t.loi }); await nap(); napDs(); };
  const nutGui = nut("Gửi", bam(async () => { if (!o.value.trim() && !anh.length) return o.focus(); await gui(o.value, anh.map((a) => a.duong_dan)); o.value = ""; anh = []; localStorage.removeItem("zero.kh." + ma); veAnh(); o.focus(); }), { kieu: "nut-xac-nhan" });
  const dien = (chu) => { o.value = chu; o.dispatchEvent(new Event("input")); o.focus(); };
  const nutAnh = nutHinh("ghim", "Gửi ảnh", () => chonAnh.click());
  const nutSoan = nut("Zero soạn", bam(async () => { nutSoan.lastChild.textContent = "Đang soạn"; try { const r = await goi("POST", `/bot-khach/soan/${ma}`); dien(r.chu); oGhi.textContent = r.luu_y ? "Xem kỹ trước khi gửi: " + r.luu_y : ""; } finally { nutSoan.lastChild.textContent = "Zero soạn"; } }), { bt: "sua" });
  const nutRieng = nut("Nhắn riêng", bam(async () => { if (!o.value.trim()) return bao("Viết tin riêng vào ô trước đã."); const r = await goi("POST", `${D}/cuoc/${ma}/nhan-rieng`, { chu: o.value }); dien(""); bao("Đã nhắn riêng cho khách.", { nutThem: ["Mở cuộc đó", () => { location.hash = "#/khach/" + r.cuoc; }] }); }));
  const sua = (t) => bam(async () => { await goi("PATCH", `${D}/cuoc/${ma}`, t); await nap(); napDs(); });
  oGiua.replaceChildren(h("p", { class: "nho giua" }, "Đang mở"));

  function veTren() {
    const dau = JSON.stringify([c.ten, c.ai, c.che_do, c.ghim, c.can, c.nhap, c.het_han, c.bot, c.cho_luc, c.bai]);
    if (dau === dauTren) return; dauTren = dau;
    const che = chonO([["", c.bot ? "Theo " + (c.bot_ten || "bot") : "Chưa có bot"], ["tu", "Bot tự trả lời"], ["soan", "Bot soạn, đợi duyệt"], ["tat", "Tắt bot ở đây"]], c.che_do);
    che.setAttribute("aria-label", "Bot ở cuộc này"); che.disabled = !c.bot; che.onchange = () => sua({ che_do: che.value })({ currentTarget: che });
    oDau.replaceChildren(nutHinh("mui_ten", "Về danh sách", dong, { class: "kh-ve" }), h("div", { class: "kh-ai" }, h("h2", {}, c.ten || "Khách chưa rõ tên"), h("p", { class: "nho" }, `${TEN_KENH[c.loai_kenh]}: ${c.ten_kenh}`)),
      h("div", { class: "kh-nut" }, c.ai && h("span", { class: "huy " + AI[c.ai][1] }, c.ai === "nguoi" && c.nguoi ? c.nguoi + " đang lo" : AI[c.ai][0]), che, c.ai === "cho" && nut("Không cần trả lời", sua({ xong: true }), { kieu: "nut-chu" }), c.bot && c.che !== "tat" && (c.ai === "nguoi" || c.can || c.nguoi) && nut("Giao lại bot", sua({ lo: "bot" }), { kieu: "nut-chu" }), c.ai === "bot" && nut("Để tôi lo", sua({ lo: "nguoi" }), { kieu: "nut-chu" }),
        nutHinh("dinh", c.ghim ? "Bỏ ghim" : "Ghim lên đầu", sua({ ghim: !c.ghim }), { "aria-pressed": String(c.ghim) }), nutHinh("nguoi_dung", "Hồ sơ khách", () => { const d = hop("Hồ sơ khách", h("div", { class: "kh-phai trong-hop" })); veHoSo(d.querySelector(".kh-phai"), c, nap); }, { class: "kh-mo-hs" })));
    const n = c.nhap;
    oNhap_.replaceChildren(...[c.bai && h("p", { class: "kh-bai nho" }, "Bình luận dưới bài: ", c.bai), c.can && h("div", { class: "con-nghi" }, bieu("canh_bao", 17), h("p", {}, h("strong", {}, "Cần người trả lời. "), c.can)), c.het_han && h("p", { class: "nhac" }, bieu("canh_bao", 16), c.het_han),
      n && h("div", { class: "kh-nhap" }, h("p", { class: "nho" }, h("strong", {}, "Bot soạn sẵn"), n.cu ? ". Khách đã nhắn thêm sau câu này." : n.vi_sao ? ". Chưa gửi vì có chỗ chưa chắc, xem lại trước." : ". Bấm Gửi luôn là khách nhận được."), h("p", { class: "kh-chu" }, n.chu),
        h("div", { class: "hang" }, !n.vi_sao && nut("Gửi luôn", bam(() => gui(n.chu)), { kieu: "nut-xac-nhan" }), nut("Sửa rồi gửi", () => dien(n.chu))))].filter(Boolean));
    nutRieng.hidden = c.kieu !== "binh_luan" || c.loai_kenh !== "messenger"; nutAnh.hidden = !c.gui_anh; nutSoan.hidden = !c.co_bot;
  }
  const veTin = (t) => h("li", { class: "kh-bong " + (t.vai === "khach" ? "vao" : "ra") + (t.trang_thai === "hong" ? " hong" : "") }, h("div", { class: "kh-than-bong" }, t.chu && h("p", { class: "kh-chu" }, t.chu), t.tep.map((x) => anhTin(t, x.i))),
    h("p", { class: "nho" }, [t.vai === "bot" ? "Bot" : t.vai === "nguoi" ? t.nguoi || "Trong ứng dụng của kênh" : "", lucNao(t.luc, true), t.trang_thai === "dang" ? "đang gửi" : ""].filter(Boolean).join(" · ")), t.loi && h("div", { class: "kh-loi" }, h("span", {}, t.loi), t.trang_thai === "hong" && nut("Gửi lại", bam(async () => { await goi("POST", `${D}/tin/${t.ma}/gui-lai`); await nap(); }), { kieu: "nut-chu" })));
  let cu = [];
  function veCac(cuoiCung) {
    const dau = JSON.stringify([cu, c.tin, c.soan]); if (dau === dauTin) return; dauTin = dau;
    const oCuoi = cuoiCung || oTin.scrollHeight - oTin.scrollTop - oTin.clientHeight < 80, truoc = oTin.scrollHeight;
    const moi = new Set(c.tin.map((t) => t.ma)), ds = [...cu.filter((t) => !moi.has(t.ma)), ...c.tin];
    oTin.replaceChildren(...[(ds[0] && (cu.length ? cu.con : c.con_cu)) && h("li", { class: "giua" }, nut("Xem tin cũ hơn", bam(async () => { const r = await lay(`${D}/cuoc/${ma}?truoc=${ds[0].so}`); const x = [...r.tin, ...ds]; x.con = r.con_cu; cu = x; veCac(); oTin.scrollTop = oTin.scrollHeight - truoc; }), { kieu: "nut-chu" })), ...ds.map(veTin), c.soan && h("li", { class: "nho kh-dang" }, h("span", { class: "xoay" }), "Bot đang soạn")].filter(Boolean));
    if (oCuoi) oTin.scrollTop = oTin.scrollHeight;
  }
  async function nap() {
    clearTimeout(hen);
    if (!song || !oGiua.isConnected) return;
    if (!document.hidden || !c) try {
      const lanDau = !c; c = await lay(`${D}/cuoc/${ma}`);
      if (!song) return;
      if (lanDau) oGiua.replaceChildren(oDau, oTin, h("footer", { class: "kh-soan" }, oNhap_, oAnh, o, oGhi, h("div", { class: "hang" }, nutAnh, chonAnh, nutSoan, nutRieng, h("span", { class: "day" }), nutGui)));
      veTren(); veCac(lanDau);
      const dau = JSON.stringify([c.ho_so, c.don, c.nhan]);
      if (dau !== dauPhai && !oPhai.contains(document.activeElement)) { dauPhai = dau; veHoSo(oPhai, c, nap); }
    } catch (e) { if (!c) return oGiua.replaceChildren(khoiLoi(e, nap)); if (e.ma === 404) return dong(); }
    clearTimeout(hen); if (song) hen = setTimeout(nap, c?.soan ? 1000 : 2500);
  }
  nap();
  return { thoi: () => { song = false; clearTimeout(hen); } };
}

const O_HS = [["ten", "Tên"], ["dien_thoai", "Điện thoại"], ["email", "Email"], ["dia_chi", "Địa chỉ"], ["ghi", "Điều đáng nhớ"]];
function veHoSo(o, c, lai) {
  const s = c.ho_so, D_ = `${D}/ho-so/${s.ma}`, xong = async (viec) => { try { await viec(); await lai(); } catch (e) { baoLoi(e); } };
  const oNhan = h("input", { type: "text", placeholder: "Thêm nhãn rồi Enter", "aria-label": "Thêm nhãn", onkeydown: (e) => { if (e.key === "Enter" && oNhan.value.trim()) { e.preventDefault(); const v = oNhan.value; oNhan.blur(); xong(() => goi("PATCH", `${D}/cuoc/${c.ma}`, { nhan: [...c.nhan, v] })); } } });
  const ghi = h("textarea", { rows: "2", placeholder: "Khách không thấy", "aria-label": "Ghi chú nội bộ" });
  o.replaceChildren(...[h("div", { class: "khoi" }, O_HS.map(([k, t]) => { const x = h(k === "ghi" ? "textarea" : "input", { value: s[k], ...(k === "ghi" ? { rows: "2" } : { type: "text" }), onchange: () => xong(() => goi("PATCH", D_, { [k]: x.value })) }); return oNhap(t, x); })),
    h("div", { class: "kh-nhom" }, h("h3", {}, "Nhãn"), c.nhan.length > 0 && h("div", { class: "hang" }, c.nhan.map((x) => h("span", { class: "huy kh-nhan" }, x, h("button", { type: "button", "aria-label": "Bỏ nhãn " + x, onclick: () => xong(() => goi("PATCH", `${D}/cuoc/${c.ma}`, { nhan: c.nhan.filter((y) => y !== x) })) }, bieu("dong", 12))))), oNhan),
    c.don?.length > 0 && h("div", { class: "kh-nhom" }, h("h3", {}, "Đơn và lịch"), c.don.map((d) => theDon(d, lai, true))),
    s.giong.length > 0 && h("div", { class: "kh-nhom" }, h("h3", {}, "Có thể là một người"), s.giong.map((g) => h("div", { class: "hang" }, h("span", {}, `${g.ten || "Chưa rõ tên"} ${g.dien_thoai}`), nut("Gộp lại", () => xong(() => goi("POST", D_ + "/gop", { voi: g.ma })))))),
    h("div", { class: "kh-nhom" }, h("h3", {}, "Ghi chú nội bộ"), s.ghi_chu.map((g) => h("div", { class: "kh-gc" }, h("p", { class: "kh-chu" }, g.chu), h("p", { class: "nho" }, `${g.nguoi} · ${lucNao(g.luc, true)}`), nutHinh("dong", "Bỏ ghi chú", () => xong(() => goi("DELETE", `${D}/ghi-chu/${g.ma}`))))), ghi, nut("Lưu ghi chú", () => ghi.value.trim() ? xong(() => goi("POST", D_ + "/ghi-chu", { chu: ghi.value })) : ghi.focus())),
    s.cuoc.length > 1 && h("div", { class: "kh-nhom" }, h("h3", {}, "Các cuộc chat"), s.cuoc.map((x) => h("a", { href: "#/khach/" + x.ma }, `${TEN_KENH[x.loai]}, ${lucNao(x.luc)}`))),
    h("div", { class: "kh-nhom" }, h("div", { class: "hang" }, nut("Gộp với khách khác", () => hopGop(s, D_, xong), { kieu: "nut-chu" }), s.da_gop && nut(`Tách ${s.da_gop.ten || "hồ sơ vừa gộp"} ra`, () => xong(() => goi("POST", `${D}/tach/${s.da_gop.ma}`)), { kieu: "nut-chu" }),
      nut("Xoá dữ liệu khách này", () => hoiXoa("Xoá dữ liệu của " + (s.ten || "khách này"), "Mọi tin nhắn, ảnh, ghi chú và hồ sơ mất hẳn, không lấy lại được. Đơn đã xác nhận ở lại nhưng bỏ tên, số và địa chỉ.", "Xoá hẳn", async () => { await goi("DELETE", D_); document.querySelectorAll("dialog").forEach((d) => d.close()); location.hash = "#/khach"; bao("Đã xoá dữ liệu khách."); }), { kieu: "nut-chu" })))].filter(Boolean));
}

function hopGop(s, D_, xong) {
  const ds = h("ul", { class: "ds-gan" }), o = h("input", { type: "search", "aria-label": "Tìm khách", placeholder: "Tên hoặc số điện thoại", oninput: async () => { const r = await lay(`${D}/ho-so?tim=` + encodeURIComponent(o.value)); ds.replaceChildren(...r.filter((x) => x.ma !== s.ma).map((x) => h("li", {}, h("span", {}, `${x.ten || "Chưa rõ tên"} ${x.dien_thoai}`), nut("Gộp", () => { d.close(); xong(() => goi("POST", D_ + "/gop", { voi: x.ma })); })))); } });
  const d = hop("Gộp với khách khác", h("p", { class: "nho" }, "Hai hồ sơ thành một, các cuộc chat nằm chung. Tách lại được."), o, ds);
}

// ---------- đơn và lịch ----------
export function theDon(d, lai, gon) {
  const D_ = "/don-khach/" + d.ma, mon = d.mon.map((m) => `${m.sl} ${m.ten}${m.gia ? " x " + tien(m.gia) : ""}`), el = h("article", { class: gon ? "kh-don" : "the-kinh ung-dung" });
  const chot = (bao_) => bam(async () => { const r = await goi("POST", D_ + "/chot", { bao: bao_ }); if (r.tin?.trang_thai === "hong") baoLoi({ loi: "Đã xác nhận, nhưng chưa báo được cho khách.", cach_sua: r.tin.loi }); await lai(); });
  const xem = () => el.replaceChildren(...[h("div", { class: "ud-ten" }, h("strong", {}, `${d.kieu === "don" ? "Đơn" : "Lịch"} ${d.so}`), h("span", { class: "huy " + { nhap: "cho", chot: "tot", bo: "" }[d.trang_thai] }, { nhap: "Đợi xác nhận", chot: d.tu_chot ? "Bot tự chốt" : "Đã xác nhận", bo: "Đã bỏ" }[d.trang_thai]), !gon && d.cuoc && h("a", { class: "nut-chu", href: "#/khach/" + d.cuoc }, "Mở cuộc chat")),
    mon.length > 0 && h("ul", { class: "kh-mon" }, mon.map((m) => h("li", {}, m))), d.tong > 0 && h("p", {}, "Tiền hàng: ", h("strong", {}, tien(d.tong))), d.kieu === "lich" && d.hen && h("p", {}, "Hẹn: ", h("strong", {}, d.hen)),
    h("p", { class: "nho" }, [d.ten || d.ten_khach, d.dien_thoai, d.dia_chi, d.ghi].filter(Boolean).join(", ")), d.trang_thai === "nhap" && d.thieu.length > 0 && h("p", { class: "nhac" }, "Còn thiếu: " + d.thieu.join(", ")), h("p", { class: "nho" }, lucNao(d.luc, true) + (d.nguoi ? ` · ${d.nguoi} xử lý` : "")),
    d.trang_thai !== "bo" && h("div", { class: "hang" }, d.trang_thai === "nhap" && [nut("Xác nhận, báo khách", chot(true), { kieu: "nut-xac-nhan" }), nut("Chỉ xác nhận", chot(false))], (d.trang_thai === "nhap" || d.tu_chot) && [nut("Sửa", sua, { bt: "sua" }), nut("Bỏ", bam(async () => { await goi("POST", D_ + "/bo"); await lai(); }), { kieu: "nut-chu" })])].filter(Boolean));
  function sua() {
    const oMon = h("textarea", { rows: String(Math.max(2, d.mon.length + 1)), value: d.mon.map((m) => [m.sl, m.ten, m.gia || ""].join(" | ")).join("\n") }), oTruong = { ten: "Tên", dien_thoai: "Điện thoại", dia_chi: "Địa chỉ", ...(d.kieu === "lich" ? { luc: "Giờ hẹn" } : {}), ghi: "Ghi chú" }, o = Object.fromEntries(Object.keys(oTruong).map((k) => [k, h("input", { type: "text", value: (k === "luc" ? d.hen : d[k]) || "" })]));
    el.replaceChildren(bieuMau([oNhap("Các món", oMon, "Mỗi dòng một món: số lượng | tên | giá"), ...Object.entries(oTruong).map(([k, t]) => oNhap(t, o[k]))], "Lưu", async () => {
      await goi("PATCH", D_, { mon: oMon.value.split("\n").filter((x) => x.trim()).map((x) => { const [sl, ten, gia] = x.split("|").map((y) => y.trim()); return { sl: Number(sl), ten, gia: gia ? Number(gia.replace(/[.,\sđ]/g, "")) : null }; }), ...Object.fromEntries(Object.entries(o).map(([k, x]) => [k, x.value])) }); await lai();
    }, nut("Thôi", xem)));
  }
  xem();
  return el;
}

async function veDon(than) {
  let loc = "nhap";
  const oTren = h("div", { class: "khoi" }), ds = h("div", { class: "ds-the" }), chon = chonO([["nhap", "Đợi xác nhận"], ["chot", "Đã xác nhận"], ["bo", "Đã bỏ"], ["", "Tất cả"]], loc);
  chon.setAttribute("aria-label", "Lọc đơn"); chon.classList.add("kh-chon-loc"); chon.onchange = () => { loc = chon.value; nap(); };
  than.append(h("p", { class: "dan" }, "Khách nhắn muốn mua hay đặt lịch thì bot lên bản nháp, giá lấy từ bảng giá. Anh chị xem rồi bấm xác nhận."), oTren, chon, ds);
  async function nap() {
    const r = await lay("/don-khach?loc=" + loc);
    oTren.replaceChildren(...["don", "lich"].filter((k) => r.tu_chot[k].chuoi || r.tu_chot[k].bat).map((k) => { const t = r.tu_chot[k], ten = k === "don" ? "đơn" : "lịch"; return h("div", { class: "the-kinh hang" }, h("p", { class: "kh-dai" }, t.bat ? `Bot đang tự chốt ${ten}. Sửa hay bỏ một bản là về lại bấm tay.` : t.chuoi >= r.du ? `${r.du} ${ten} liền đúng, không phải sửa. Cho bot tự chốt không?` : `Bot lên đúng liền ${t.chuoi} trên ${r.du} ${ten}. Đủ thì trang hỏi có cho tự chốt không.`),
      (t.bat || t.chuoi >= r.du) && r.quan_ly && congTac(t.bat, `Bot tự chốt ${ten}`, async (bat) => { await goi("PUT", "/don-khach/tu-chot/" + k, { bat }); await nap(); })); }));
    ds.replaceChildren(...(r.ds.length ? r.ds.map((d) => theDon(d, nap)) : [h("div", { class: "trong" }, h("p", {}, "Không có đơn hay lịch nào ở mục này."))]));
  }
  await nap();
}

// ---------- kênh ----------
async function veKenh(than) {
  const r = await lay(D + "/kenh"), lai = () => { than.replaceChildren(); return veKenh(than).catch(baoLoi); }, loai = Object.fromEntries(r.loai.map((k) => [k.ma, k])), oMoi = h("div");
  than.append(h("p", { class: "dan" }, "Mỗi tài khoản nối ở đây thì tin khách nhắn vào đó về hộp thư chung. Máy tắt thì không nhận được tin, khách phải nhắn lại."), oMoi, h("div", { class: "ds-the" }, r.ds.map((k) => theKenh(k, loai[k.loai], r, lai, moForm))));
  const nutThem = nut("Nối kênh", () => moForm(), { bt: "them", kieu: "nut-xac-nhan" });
  function moForm(k) {
    if (k) return veForm(loai[k.loai], k);
    oMoi.replaceChildren(h("section", { class: "the-kinh khoi" }, h("h2", {}, "Khách nhắn vào đâu?"), h("ul", { class: "kh-loai" }, r.loai.map((l) => h("li", {}, h("button", { type: "button", onclick: () => veForm(l) }, h("strong", {}, l.ten), h("span", { class: "nho" }, l.rui_ro ? "Có rủi ro khoá nick" : l.nhan === "hoi" ? "Nối là chạy ngay" : "Cần mở Zero ra ngoài"))))), h("div", {}, nut("Thôi", dong))));
  }
  const dong = () => oMoi.replaceChildren(...(r.quan_ly ? [nutThem] : []));
  function veForm(l, k) {
    const o = l.o.map((x) => [x, h("input", { type: /mật|token|secret|key|Mã truy cập/i.test(x.nhan) ? "password" : "text", autocomplete: "off", required: !x.tuy })]);
    const dau = [h("h2", {}, (k ? "Thay khoá: " : "Nối ") + (k?.ten || l.ten)), l.rui_ro && h("div", { class: "bao" }, bieu("canh_bao"), h("p", {}, h("strong", {}, "Đọc trước khi nối. "), l.rui_ro)), h("ol", { class: "kh-buoc" }, l.cac_buoc.map((x) => h("li", {}, x)))];
    oMoi.replaceChildren(h("section", { class: "the-kinh khoi" }, dau, l.nhan !== "hoi" && !["mien", "tailscale"].includes(r.cach) && h("p", { class: "nhac" }, bieu("canh_bao", 16), h("span", {}, "Zero chưa mở ra ngoài nên lúc này kênh này chưa nhận được tin. ", h("a", { href: "#/tu-xa" }, "Mở trang Dùng từ xa"), ".")),
      l.qr ? khoiQr(lai, dong) : bieuMau(o.map(([x, i]) => oNhap(x.nhan, i, x.chi)), k ? "Thay khoá" : "Nối", async () => { const m = await goi("POST", D + "/kenh", { loai: l.ma, o: Object.fromEntries(o.map(([x, i]) => [x.ten, i.value])), ma: k?.ma || "" }); bao(`Đã nối ${m.ten}.`); await lai(); }, nut("Thôi", dong))));
    oMoi.scrollIntoView({ block: "nearest" });
  }
  dong();
  if (!r.ds.length) than.append(h("div", { class: "trong" }, bieu("khach", 28), h("h2", {}, "Chưa nối kênh nào"), h("p", {}, "Dễ nhất là Telegram hoặc Zalo Bot: tạo bot, dán token là xong, không cần tên miền.")));
  const cho = h("input", { type: "number", min: "1", max: "1440", value: String(r.cho_phut), onchange: async () => { try { await goi("PATCH", D + "/dat", { cho_phut: Number(cho.value) }); bao("Đã lưu."); } catch (e) { baoLoi(e); } }, disabled: !r.quan_ly });
  than.append(h("section", { class: "the-kinh kh-hen" }, oNhap("Khách đợi quá bao nhiêu phút thì báo", cho, "Báo Quản lý ở chuông và Telegram, bất kể giờ. Quá hai giờ thì báo lần nữa.")));
}

function khoiQr(lai, dong) {
  const el = h("div", { class: "khoi" }), dongY = h("input", { type: "checkbox" }); let hen;
  const mo = bam(async () => {
    if (!dongY.checked) return bao("Tích vào ô đã đọc rủi ro trước.");
    await goi("POST", D + "/zalo/qr");
    const nhin = async () => {
      if (!el.isConnected) return goi("DELETE", D + "/zalo/qr").catch(() => {});
      const x = await lay(D + "/zalo/qr").catch(() => null);
      if (x?.trang_thai === "xong") { bao("Đã nối Zalo."); return lai(); }
      if (x?.trang_thai === "loi") return el.replaceChildren(khoiLoi({ loi: x.loi }, mo, "Lấy mã mới"));
      el.replaceChildren(x?.qr ? h("img", { class: "kh-qr", src: x.qr, alt: "Mã QR đăng nhập Zalo" }) : h("p", {}, h("span", { class: "xoay" }), "Đang mở chương trình nối Zalo, lần đầu có thể mất một hai phút."), x?.qr && h("p", {}, "Mở Zalo trên điện thoại bằng nick phụ, quét mã này."), h("div", {}, nut("Thôi", () => { clearTimeout(hen); goi("DELETE", D + "/zalo/qr").catch(() => {}); dong(); })));
      hen = setTimeout(nhin, 1500);
    };
    await nhin();
  });
  el.append(h("label", { class: "o-chon" }, dongY, "Tôi đã đọc và chấp nhận nick này có thể bị khoá"), h("div", { class: "hang" }, nut("Hiện mã QR", mo, { kieu: "nut-xac-nhan" }), nut("Thôi", dong)));
  return el;
}

function theKenh(k, l, r, lai, moForm) {
  const D_ = `${D}/kenh/${k.ma}`, goc = location.protocol + "//" + location.host, nhung = `<script src="${goc}/s/khung/${k.ngoai}/nhung.js" async></` + "script>";
  const chep = (chu, nhan) => { const b = nut(nhan, () => chepChu(chu, b), { bt: "chep" }); return b; };
  return h("article", { class: "the-kinh ung-dung" + (k.bat ? "" : " tat") }, h("div", { class: "ud-dau" }, h("div", {}, h("div", { class: "ud-ten" }, h("h2", {}, k.ten), h("span", { class: "huy " + (!k.co_khoa || k.trang_thai === "loi" ? "loi" : k.trang_thai === "mang" ? "cho" : "tot") }, !k.co_khoa ? "Chưa có khoá" : { tot: "Đang nối", loi: "Hỏng", mang: "Mất mạng, đang nối lại" }[k.trang_thai])), h("p", { class: "nho" }, l.ten + (k.tin_luc ? `, tin gần nhất ${lucNao(k.tin_luc, true)}` : ", chưa có tin nào"))),
    r.quan_ly && congTac(k.bat, "Nhận tin từ " + k.ten, async (bat) => { await goi("PATCH", D_, { bat }); await lai(); })), k.loi && h("div", { class: "con-nghi" }, bieu("canh_bao", 17), h("p", {}, k.loi, " ", k.cach_sua)),
    k.dia_chi && h("div", { class: "khoi" }, h("p", { class: "nho" }, "Địa chỉ nhận tin. " + l.dan_dia_chi), h("p", { class: "dia-chi" }, k.dia_chi), !k.ngoai_duoc && h("p", { class: "nhac" }, bieu("canh_bao", 16), h("span", {}, "Địa chỉ này mới gọi được trong nhà. Bật tên miền ở trang ", h("a", { href: "#/tu-xa" }, "Dùng từ xa"), " trước khi dán.")), h("div", {}, chep(k.dia_chi, "Chép địa chỉ"))),
    k.loai === "web" && h("div", { class: "khoi" }, h("p", { class: "nho" }, "Dán đoạn này vào trước thẻ đóng body của website. Mở trang này bằng đúng tên miền của Zero rồi mới chép."), h("p", { class: "dia-chi" }, nhung), h("div", { class: "hang" }, chep(nhung, "Chép đoạn mã"), h("a", { class: "nut", href: `/s/khung/${k.ngoai}`, target: "_blank", rel: "noopener" }, "Xem thử khung chat"))),
    k.loai === "zalo" && h("p", { class: "nho" }, "Nick cá nhân, nối theo cách Zalo không cho phép, có thể bị khoá."), h("p", { class: "nho" }, k.bot ? h("a", { href: "#/bot-khach/" + k.bot }, "Có bot trực") : ["Chưa có bot trực. ", h("a", { href: "#/bot-khach" }, "Giao cho một bot")]),
    r.quan_ly && h("div", { class: "hang" }, nut(l.qr ? "Quét lại mã" : "Thay khoá", () => moForm(k)), nut("Gỡ", () => hoiXoa("Gỡ " + k.ten, "Zero quên khoá và thôi nhận tin từ đây. Các cuộc chat cũ được cất đi, nối lại đúng tài khoản này thì hiện lại.", "Gỡ kênh", async () => { await goi("DELETE", D_); await lai(); }), { kieu: "nut-chu" })));
}

// ---------- số liệu ----------
async function veSoLieu(than) {
  const o = h("div", { class: "ds-the" }), chon = h("div", { class: "chon-tong", role: "radiogroup", "aria-label": "Kỳ" }, [[7, "7 ngày"], [30, "30 ngày"], [90, "90 ngày"]].map(([n, t]) => h("label", {}, h("input", { type: "radio", name: "ky-khach", checked: n === 7, onchange: () => nap(n).catch(baoLoi) }), h("span", {}, t))));
  than.append(chon, o);
  const giay = (s) => (s == null ? "chưa có" : s < 90 ? `${s} giây` : s < 5400 ? `${Math.round(s / 60)} phút` : `${Math.round(s / 360) / 10} giờ`);
  async function nap(n) {
    const r = await lay(`${D}/thong-ke?ngay=${n}`), so = (ten, v, truoc) => h("div", { class: "kh-o-so" }, h("dt", {}, ten), h("dd", {}, String(v)), truoc != null && h("dd", { class: "nho" }, "kỳ trước " + truoc)), max = Math.max(1, ...r.ngay.map((x) => x.n)), buoc = Math.ceil(r.ngay.length / 10), bang = (ten, cap) => cap.length > 0 && h("section", { class: "the-kinh" }, h("h2", {}, ten), h("ul", { class: "ds-nguoi" }, cap.sort((a, b) => b[1] - a[1]).map(([k, v]) => h("li", {}, h("span", {}, k), h("strong", {}, v)))));
    o.replaceChildren(...[h("dl", { class: "kh-cac-so" }, so("Khách nhắn", r.cuoc, r.truoc.cuoc), so("Tin của khách", r.tin.khach, r.truoc.tin.khach), so("Thường phải đợi", giay(r.doi_giay), giay(r.truoc.doi_giay)), so("Bot trả lời", r.tin.bot, r.truoc.tin.bot), so("Người trả lời", r.tin.nguoi, r.truoc.tin.nguoi), r.don && so("Đơn đã xác nhận", r.don.chot + (r.don.tien ? `, ${tien(r.don.tien)}` : ""))),
      h("section", { class: "the-kinh" }, h("h2", {}, "Tin của khách mỗi ngày"), h("figure", { class: "bieu-do kh-bd" + (r.ngay.length > 31 ? " day" : "") }, h("ol", {}, r.ngay.map((x, i) => h("li", { title: `${x.ngay.slice(8)}/${x.ngay.slice(5, 7)}: ${x.n} tin` }, r.ngay.length <= 10 && h("span", { class: "bd-so" }, x.n), h("span", { class: "bd-cot", style: `height:${Math.max(2, (x.n / max) * 120)}px` }), h("span", { class: "bd-ngay" }, i % buoc === 0 ? `${x.ngay.slice(8)}/${x.ngay.slice(5, 7)}` : "\u00a0")))))),
      bang("Vì sao bot gọi người", Object.entries(r.goi)), bang("Khách theo kênh", Object.entries(r.kenh).map(([k, v]) => [TEN_KENH[k], v])), r.bot?.giay && h("p", { class: "nho" }, `Bot soạn một câu mất chừng ${r.bot.giay} giây. Tiền AI trong kỳ: ${r.bot.tien} đô.`)].filter(Boolean));
  }
  await nap(7);
}

export const trang = [{ ma: "khach", ten: "Khách", bt: "khach", nhom: "lam", thu: 2, rong: true, tuThe: true, ve }];
