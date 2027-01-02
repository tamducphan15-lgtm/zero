// Khách: hộp thư mọi kênh, đơn và lịch, nối kênh, số liệu. Danh sách bên trái, cuộc chat ở giữa, hồ sơ bên phải; màn hẹp thì mỗi lúc một phần.
import { h, bieu, nut, nutHinh, congTac, khoiLoi, oMatKhau, bieuMau, oNhap, bao, baoLoi, hop, hoiXoa, chepChu, datTieuDe, khungDs, conTrong, thuong, NET, khopTim, locDs } from "../dom.js";
import { goi, lay, phien, dayTep } from "../goi.js";
import { thucDon } from "../tep/xem.js";
import { chonO, bam, hangDau } from "./model_cuoc.js";
import { luoiKenh, hinhKenh, cacBuoc, bangKiem, formDien, noiBangNut, veHuongDan } from "./noi_kenh.js";
import { daiDo, veTao } from "./tao_chatbot.js";
import { cacSo, voiTruoc } from "../o-so.js";
import { ngayGio, hoaDau } from "../ngay-gio.js";
import { anh, Anh } from "../xung-ho.js";
import { nutHoi } from "../dau-hoi.js";
import { veBotKhach } from "./bot_khach.js";

NET.khach = "M22 12h-6l-2 3h-4l-2-3H2M5.45 5.11 2 12v6a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-6l-3.45-6.89A2 2 0 0 0 16.76 4H7.24a2 2 0 0 0-1.79 1.11Z";
NET.loc = "M3 6h18M7 12h10M10 18h4";
NET.dinh = "M12 17v5M9 10.76a2 2 0 0 1-1.11 1.79l-1.78.9A2 2 0 0 0 5 15.24V16h14v-.76a2 2 0 0 0-1.11-1.79l-1.78-.9A2 2 0 0 1 15 10.76V7h1a2 2 0 0 0 0-4H8a2 2 0 0 0 0 4h1Z";
NET.nguoi_dung = "M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2M16 7a4 4 0 1 1-8 0 4 4 0 0 1 8 0Z";
const hep = matchMedia("(max-width: 860px)");
const D = "/khach", AI = { cho: ["Chờ trả lời", "cho"], nguoi: ["Người đang lo", ""], "": ["", ""] };
export const TEN_KENH = { telegram: "Telegram", messenger: "Messenger", zalo_oa: "Zalo OA", zalo_bot: "Zalo Bot", zalo: "Zalo", instagram: "Instagram", whatsapp: "WhatsApp", threads: "Threads", web: "Website" };
export const tien = (v) => Math.round(v).toLocaleString("vi-VN") + "\u00a0đ";
export const doiLau = (luc) => { const p = Math.max(0, Math.round((Date.now() - new Date(luc)) / 6e4)); return p < 1 ? "vừa xong" : p < 60 ? `${p} phút` : p < 2880 ? `${Math.floor(p / 60)} giờ` + (p % 60 && p < 600 ? ` ${p % 60} phút` : "") : `${Math.floor(p / 1440)} ngày`; };
const TAB = [["", "Hộp thư"], ["don", "Đơn và lịch"], ["bot", "Cách trả lời"], ["kenh", "Kênh"], ["so-lieu", "Số liệu"]];
const RIENG = { tao: "bot", "huong-dan": "kenh" }; // trang mở riêng, nằm dưới một thẻ
const xung = () => anh(); // trong cuộc chat, `anh` là các tấm ảnh đang đợi gửi
const laChuot = () => matchMedia("(hover: hover)").matches; // điện thoại: đưa con trỏ vào ô là bàn phím ảo bật lên che tin
export const viet = (n, le = 1) => n.toLocaleString("vi-VN", { maximumFractionDigits: le });

// Ô nhập tiền: gõ 85000, 85.000 hay 85k đều được, rời ô thì hiện 85.000. Trống là null, không đọc được là NaN
export function soTien(o) {
  const m = /^(\d+(?:[.,]\d+)?)(k|nghìn|ngàn|tr|triệu)?$/.exec(o.value.trim().toLowerCase().replace(/\s|đồng$|vnđ$|đ$/g, "").replace(/[.,](?=\d{3}(?!\d))/g, ""));
  return !o.value.trim() ? null : m ? Math.round(Number(m[1].replace(",", ".")) * ({ k: 1e3, "nghìn": 1e3, "ngàn": 1e3, tr: 1e6, "triệu": 1e6 }[m[2]] || 1)) : NaN;
}
export function oTien(v, them = {}) {
  const o = h("input", { type: "text", inputmode: "numeric", autocomplete: "off", value: v == null ? "" : viet(v, 0), onchange: () => { if (soTien(o)) o.value = viet(soTien(o), 0); }, ...them });
  return h("div", { class: "kh-tien" }, o, h("span", { "aria-hidden": "true" }, "đ"));
}

// Danh sách vài dòng, không có gì để tìm: bên trái là đang có mấy, bên phải là nút chính. Từ sáu mục thì bên trái là ô tìm. ds: chỗ chứa các thẻ
export function dauDs(chu, ds, ten, ...nut) {
  const o = hangDau(ds.children.length < 6 ? h("p", { class: "nho" }, chu) : h("input", { type: "search", placeholder: ten, "aria-label": ten, oninput: (e) => locDs(e.target, ds) }), ...nut); return o;
}

const toiThe = (el) => el.querySelector("[aria-current]")?.scrollIntoView({ inline: "center", block: "nearest" }); // thẻ đang mở phải thấy trọn
function theKhach(dang) {
  const el = h("nav", { class: "kh-tab", "aria-label": "Phần của trang Khách" }, TAB.map(([m, t]) => h("a", { href: "#/khach" + (m && "/" + m), "aria-current": m === dang ? "page" : null }, t, m === "don" && [h("span", { class: "an-mat" }, " "), h("span", { class: "kh-so kh-so-don" })])));
  veSoDon(el);
  const nhin = () => el.classList.toggle("con-nua", el.scrollLeft + el.clientWidth < el.scrollWidth - 12); // còn thẻ khuất bên phải thì mép mờ dần
  el.addEventListener("scroll", nhin, { passive: true });
  new ResizeObserver(nhin).observe(el);
  if (dang) datTieuDe({ muc: `${TAB.find(([m]) => m === dang)[1]} · Khách` });
  requestAnimationFrame(() => toiThe(el));
  document.getElementById("cho-i")?.replaceChildren(nutHoi("khach" + (dang && "/" + dang))); // trang này tự vẽ hàng thẻ nên tự đặt dấu ? của từng thẻ
  return h("div", { class: "the-trang kh-the" }, el);
}

async function ve(goc, con) {
  const rieng = RIENG[con];
  const tab = rieng || (TAB.some(([m]) => m === con) ? con : ""), than = h("div", { class: "kh-than" + (tab ? "" : " kh-day") }), con2 = decodeURIComponent(location.hash.split("/")[3] || "");
  goc.append(theKhach(tab), than);
  if (rieng) return (con === "tao" ? lay(D + "/kenh").then((r) => veTao(than, con2, phanNoi(r))) : (than.classList.add("trang-con"), veHuongDan(than, con2))).catch((e) => than.replaceChildren(khoiLoi(e, () => { goc.replaceChildren(); ve(goc, con); })));
  if (tab === "bot") return veBotKhach(than, con2);
  try { await { "": veHop, don: veDon, kenh: veKenh, "so-lieu": veSoLieu }[tab](than, tab ? con2 : con); } catch (e) { than.replaceChildren(khoiLoi(e, () => { goc.replaceChildren(); ve(goc, con); })); }
}

// Mấy cuộc đang chờ người, mấy đơn đợi xác nhận, để thanh bên, tên thẻ và thẻ Đơn và lịch có số dù đang ở trang nào
let henDem, soChuong, soDon = 0, napDon = null; // napDon: trang Đơn và lịch đang mở thì nạp lại ngay khi số đổi
const chuDon = () => `Xem ${soDon} đơn đợi xác nhận`;
const veSoDon = (o) => {
  const x = o.querySelector(".kh-so-don"), ke = o.querySelector(".kh-ke-don"), chu = String(soDon || "");
  if (x && x.textContent !== chu) { x.textContent = chu; toiThe(x.closest(".kh-tab")); } // số về làm hàng thẻ dài ra
  if (ke) { ke.hidden = !soDon; ke.textContent = chuDon(); } // dòng này hiện lúc vừa trả lời xong, đơn mới có khi về sau đó
};
async function dem() {
  clearTimeout(henDem);
  const muc = document.querySelector('.muc[href="#/khach"]');
  if (muc && phien.toi) try {
    const { cho, don } = await lay(D + "/dem");
    if (don !== soDon) { soDon = don; veSoDon(document); napDon?.(); }
    datTieuDe({ cho });
    cho ? muc.setAttribute("data-moi", cho) : muc.removeAttribute("data-moi");
    muc.title = "Khách" + (cho ? `, ${cho} cuộc đang chờ người` : "") + (don ? `, ${don} đơn hay lịch đợi xác nhận` : "");
  } catch { /* lần sau hỏi lại */ }
  clearTimeout(henDem); henDem = setTimeout(dem, !muc ? 500 : document.hidden ? 20000 : 5000);
  soChuong ??= new MutationObserver(dem); soChuong.observe(document.querySelector("title"), { childList: true }); // số ở chuông vừa đổi thì chấm đổi theo ngay
}
dem();

// ---------- hộp thư ----------
// Ai đang lo cuộc này. Đơn đợi xác nhận là một huy hiệu riêng: khách đó không còn đợi câu trả lời
const huyAi = (c, chu) => [c.gap && h("span", { class: "huy loi kh-gap" }, c.gap), c.xong_chuyen && c.ai !== "cho" ? h("span", { class: "huy" }, "Đã xong chuyện") : c.ai && (c.ai === "cho" || !c.don_cho) && h("span", { class: "huy " + (c.qua_gio ? "loi" : AI[c.ai][1]) }, chu || AI[c.ai][0]), c.don_cho > 0 && h("span", { class: "huy cho kh-huy-don" }, "Đơn đợi xác nhận")];
const LOC = [["", "Tất cả"], ["cho", "Chờ trả lời"], ["chua_doc", "Chưa đọc"], ["qua_gio", "Quá giờ"], ["nguoi", "Người lo"]], BAY = 3; // BAY: mấy viên bày sẵn, còn lại nằm sau nút Lọc thêm cùng kênh và nhãn

// Đơn đang khoá vì đợi so câu với đơn, mà quá hạn không nghe gì từ máy chủ (rớt mạng): mở nút lại, nhắc người tự đọc. Máy chủ vẫn chặn nếu câu đó đã tới nơi và còn đang so.
// ds: các đơn đang hiện, ve: vẽ lại. Gọi hàm trả về mỗi lần có tin mới từ máy chủ, và lúc vừa bấm Gửi
const HAN_IM = 10000;
function hanSoat(ds, ve) {
  let hen;
  return () => { clearTimeout(hen); if (ds().some((d) => d.soat === "dang")) hen = setTimeout(() => { for (const d of ds()) if (d.soat === "dang") d.soat = "chua"; ve(); }, HAN_IM); };
}

let hopDangMo = null; // việc của Hộp thư đang mở khi địa chỉ đổi. Nghe từ lúc nạp tệp này, tức trước khung trang, thì mới giữ lại được
addEventListener("hashchange", (e) => hopDangMo?.(e));

const MOI_LAN = 80; // mỗi lần lấy thêm chừng này cuộc: cuộn gần tới cuối danh sách thì xin tiếp
async function veHop(than, con) {
  const st = { tim: "", loc: "", kenh: "", nhan: "", so: MOI_LAN, ma: con || "" };
  const oLoc = h("div", { class: "kh-loc", role: "group", "aria-label": "Lọc cuộc chat" }), oDs = h("ul", { class: "kh-ds" }), oGiua = h("section", { class: "kh-giua", "aria-label": "Cuộc chat" }), oPhai = h("aside", { class: "kh-phai", "aria-label": "Hồ sơ khách" });
  let hen, henTim, dauDs = "", mo = null, cacCuoc = [], veDong = "", moSan = !con && innerWidth > 860 && laChuot(), xemTruoc = false; // moSan: máy tính vào trang mà chưa chọn cuộc nào thì mở sẵn khách đang đợi đứng đầu danh sách. xemTruoc: đang mở sẵn như vậy, chưa ai bấm hay gõ nên cuộc đó chưa tính là đã đọc
  const chonKenh = h("select", { "aria-label": "Kênh", hidden: true, onchange: (e) => { st.kenh = e.target.value; tuDau(); } }), chonNhan = h("select", { "aria-label": "Nhãn", hidden: true, onchange: (e) => { st.nhan = e.target.value; tuDau(); } });
  // Các bộ lọc ít dùng: một bảng nhỏ mở từ nút ở cuối hàng viên
  const oThemLoc = h("div", { class: "kh-loc-them", popover: "auto", id: "kh-loc-them", "aria-label": "Lọc thêm" }), dsThem = h("div", { class: "kh-loc" }), nutThem = nutHinh("loc", "Lọc thêm", null, { class: "kh-nut-loc", popovertarget: "kh-loc-them" });
  oThemLoc.append(dsThem, chonKenh, chonNhan);
  oThemLoc.addEventListener("beforetoggle", (e) => { if (e.newState !== "open") return; const b = nutThem.getBoundingClientRect(); oThemLoc.style.top = b.bottom + 4 + "px"; oThemLoc.style.left = Math.max(8, Math.min(b.left, innerWidth - 268)) + "px"; });
  const khung = h("div", { class: "kh" }, h("section", { class: "kh-trai", "aria-label": "Các cuộc chat" }, h("input", { type: "search", placeholder: "Tên, số, chữ trong tin", "aria-label": "Tìm khách", oninput: (e) => { st.tim = e.target.value; clearTimeout(henTim); henTim = setTimeout(tuDau, 250); } }), oLoc, oThemLoc, oDs), oGiua, oPhai);
  const vien = (dem) => ([m, t]) => h("button", { type: "button", "aria-pressed": String(st.loc === m), onclick: () => { st.loc = m; if (!m) st.kenh = st.nhan = ""; if (oThemLoc.matches(":popover-open")) oThemLoc.hidePopover(); tuDau(); } }, t, m && m !== "chua_doc" && dem[m] > 0 && h("span", { class: "kh-so" }, dem[m])); // chưa đọc thì tên khách đã đậm lên, số để dành cho việc phải làm
  function veLoc(dem) {
    const bay = LOC.slice(0, BAY), xa = LOC.slice(BAY).find(([m]) => m === st.loc), them = [st.kenh && "kênh", st.nhan && "nhãn"].filter(Boolean);
    if (xa) bay[BAY - 1] = xa; // đang chọn một viên ở xa thì viên đó ra hàng, để thấy mình đang lọc gì
    nutThem.classList.toggle("dang", them.length > 0); nutThem.title = "Lọc thêm" + (them.length ? ", đang lọc theo " + them.join(" và ") : ""); nutThem.setAttribute("aria-label", nutThem.title);
    oLoc.replaceChildren(...bay.map(vien(dem)), nutThem); dsThem.replaceChildren(...LOC.filter((x) => !bay.includes(x)).map(vien(dem)));
  }
  veLoc({});
  const chuaKenh = conTrong("Chưa nối kênh nào nên chưa có tin khách.", h("a", { class: "nut nut-xac-nhan", href: "#/khach/tao" }, bieu("them"), "Nối kênh khách"));
  khung.classList.add("cho"); chuaKenh.hidden = true;
  // Người của tiệm vào nhầm trợ lý riêng: chỉ đường sang nơi đang có khách đợi, thay cho lời mời tạo bot trong sổ riêng
  let noiKhac = null;
  const xemNoiKhac = () => noiKhac ??= lay(D + "/noi-khac").then(([x]) => x && chuaKenh.replaceChildren(...conTrong(["Khách của tiệm nằm ở ", h("strong", {}, x.ten), `, đang có ${x.cho} người đợi.`], nut("Sang " + x.ten, () => phien.doiNao(x.ma), { kieu: "nut-xac-nhan" })).childNodes), () => {});
  than.append(chuaKenh, khung);

  const dong = (c) => h("li", {}, h("a", { class: "kh-dong" + (c.chua_doc ? " moi" : ""), "data-ma": c.ma, href: "#/khach/" + c.ma, "aria-current": c.ma === st.ma ? "true" : null, onclick: (e) => { e.preventDefault(); moCuoc(c.ma); } },
    h("span", { class: "kh-dong-dau" }, c.ghim && bieu("dinh", 13), h("strong", {}, c.ten || "Khách chưa rõ tên"), h("span", { class: "nho" }, ngayGio(c.luc, { gon: true }))),
    h("span", { class: "kh-cuoi" }, c.cuoi && (c.cuoi.vai === "khach" ? "" : c.cuoi.vai === "bot" ? "Bot: " : "Tiệm: ") + c.cuoi.chu),
    h("span", { class: "kh-dong-cuoi" }, h("span", { class: "nho" }, TEN_KENH[c.loai_kenh] + (c.kieu === "binh_luan" ? ", bình luận" : "")), huyAi(c, c.ai === "cho" && c.cho_luc && (doiLau(c.cho_luc) === "vừa xong" ? "Vừa nhắn, chờ người" : `Chờ ${doiLau(c.cho_luc)}`)), c.cuoi?.hong && h("span", { class: "huy loi" }, "Chưa gửi được"), c.nhan.map((x) => h("span", { class: "huy" }, x)))));

  // Dòng nào không đổi gì thì giữ nguyên dòng cũ: bốn giây hỏi lại một lần, vẽ lại cả danh sách là đang cuộn thì khựng
  let dongCu = new Map(), dangNap = null, conNua = false;
  const cacDong = (ds) => { const phut = Math.floor(Date.now() / 6e4), moi = new Map(ds.map((c) => { const dau = JSON.stringify([c, c.ma === st.ma, phut]), cu = dongCu.get(c.ma); return [c.ma, cu?.dau === dau ? cu : { dau, el: dong(c) }]; })); dongCu = moi; return [...moi.values()].map((x) => x.el); };
  const xepDong = (o, ds) => { ds.forEach((x, i) => { if (o.children[i] !== x) o.insertBefore(x, o.children[i] || null); }); while (o.children.length > ds.length) o.lastChild.remove(); };
  oDs.addEventListener("scroll", () => { if (conNua && !dangNap && oDs.scrollHeight - oDs.scrollTop - oDs.clientHeight < 1200) { st.so += MOI_LAN; nap(); } }, { passive: true });

  const tuDau = () => { st.so = MOI_LAN; oDs.scrollTop = 0; return nap(); }; // đổi bộ lọc hay chữ tìm
  async function nap() {
    clearTimeout(hen);
    if (!khung.isConnected) return;
    const lan = dangNap = {};
    if (!document.hidden) try {
      const r = await lay(`${D}/cuoc?` + new URLSearchParams({ tim: st.tim, loc: st.loc, kenh: st.kenh, nhan: st.nhan, so: st.so }));
      if (dangNap !== lan) return; // đã hỏi câu mới hơn, câu này về muộn thì bỏ
      dangNap = null; conNua = r.con;
      const oNut = document.getElementById("dau-nut"); if (r.quan_ly && khung.isConnected && oNut && !oNut.childElementCount) oNut.append(h("a", { class: "nut", href: "#/khach/tao" }, bieu("bot"), "Nối kênh khách"));
      const dau = JSON.stringify([r, st.ma, Math.floor(Date.now() / 6e4)]);
      if (dau !== dauDs) {
        dauDs = dau; cacCuoc = r.ds;
        if (!r.kenh.length && !r.ds.length) await xemNoiKhac();
        khung.hidden = !(chuaKenh.hidden = r.kenh.length > 0 || r.ds.length > 0); if (khung.classList.contains("cho")) { khung.classList.remove("cho"); if (!xemTruoc) mo?.vao(); } // cuộc chat về trước danh sách thì lúc đó khung còn ẩn, con trỏ chưa vào được
        veLoc(r.dem);
        const o = (sel, dau_, ds, co) => { sel.hidden = ds.length < (sel === chonKenh ? 2 : 1); sel.replaceChildren(h("option", { value: "" }, dau_), ...ds.map(([v, t]) => h("option", { value: v, selected: v === co }, t))); };
        o(chonKenh, "Mọi kênh", r.kenh.map((k) => [k.ma, `${TEN_KENH[k.loai]}: ${k.ten}`]), st.kenh); o(chonNhan, "Mọi nhãn", r.nhan.map((x) => [x, x]), st.nhan);
        const cuon = oDs.scrollTop, dangO = oDs.contains(document.activeElement) && document.activeElement.dataset.ma;
        xepDong(oDs, r.ds.length ? cacDong(r.ds) : [h("li", { class: "kh-rong" }, st.loc === "cho" && !st.tim && !st.kenh && !st.nhan ? "Đã trả lời hết, không ai đang đợi." : st.tim || st.loc || st.kenh || st.nhan ? "Không có cuộc nào khớp." : "Chưa có khách nào nhắn.")]);
        oDs.scrollTop = cuon;
        if (veDong || dangO) oDs.querySelector(`[data-ma="${CSS.escape(veDong || dangO)}"]`)?.focus({ preventScroll: !veDong });
        veDong = "";
        const san = moSan && !st.ma && !st.tim && !st.loc && r.ds.find((c) => c.ai === "cho")?.ma; moSan = false;
        if (san) return moCuoc(san, true, true);
      }
    } catch (e) { if (dangNap === lan) dangNap = null; khung.classList.remove("cho"); if (!oDs.children.length) oDs.replaceChildren(h("li", {}, khoiLoi(e, nap))); }
    clearTimeout(hen); hen = setTimeout(nap, 4000);
  }

  // Mở một cuộc từ danh sách là thêm một bước lùi. Đổi từ cuộc này sang cuộc khác thì không, nên lùi một lần luôn về danh sách.
  function moCuoc(ma, theoDiaChi, truoc) {
    const tuDs = !st.ma || xemTruoc, cu = xemTruoc && st.ma;
    if (!theoDiaChi) history[ma && tuDs ? "pushState" : "replaceState"](ma && tuDs ? { khDs: 1 } : history.state, "", "#/khach" + (ma ? "/" + ma : ""));
    xemTruoc = !!truoc; if (ma) moSan = false;
    if (ma && ma === cu) { mo.that(); dauDs = ""; return nap(); } // đúng cuộc đang mở sẵn: giữ nguyên, chỉ tính là đã mở
    veDong = !ma && st.ma && laChuot() ? st.ma : ""; // mở lại một cuộc trước khi danh sách kịp về thì dòng đó thôi giành con trỏ của ô trả lời
    st.ma = ma; mo?.thoi(); theDay.hidden = true; xemDay();
    khung.classList.toggle("co-cuoc", !!ma);
    oPhai.replaceChildren();
    if (!ma) datTieuDe({ muc: "" });
    if (!ma) { mo = null; oGiua.replaceChildren(h("div", { class: "kh-rong" }, bieu("khach", 28), h("p", {}, "Chọn một cuộc chat ở bên trái."))); } else mo = cuocChat(ma, oGiua, oPhai, nap, veDs, xemTruoc, { tim: keTiep, day, da: (m, co) => { if (co) daTra.set(m, cacCuoc.find((c) => c.ma === m)?.cho_luc); else daTra.delete(m); }, mo: (m, troi) => { oGiua.classList.toggle("troi", !!troi); return moCuoc(m); } });
    dauDs = ""; return nap();
  }
  // Khách đang đợi kế tiếp trong danh sách, hết thì vòng lên đầu. daTra: người vừa trả lời mà danh sách chưa kịp nạp lại, kèm lúc họ bắt đầu đợi
  const daTra = new Map();
  const keTiep = () => { const i = cacCuoc.findIndex((c) => c.ma === st.ma); return [...cacCuoc.slice(i + 1), ...cacCuoc.slice(0, Math.max(i, 0))].find((c) => c.ai === "cho" && daTra.get(c.ma) !== c.cho_luc); };
  // Bấm hay gõ vào cuộc đang mở sẵn là đã mở nó
  const cham = (e) => { if (xemTruoc && !(e.type === "keydown" && ["Tab", "Shift", "Escape", "Control", "Alt", "Meta"].includes(e.key))) moCuoc(st.ma); };
  for (const x of [oGiua, oPhai]) for (const k of ["pointerdown", "keydown"]) x.addEventListener(k, cham, true);
  // Vừa dạy Zero một điều ngay trong lúc trả lời: khách nào đang đợi nhờ đó có câu trả lời ngay. Số lấy từ các câu Zero đã thật sự viết lại, không đoán
  const theDay = h("div", { class: "kh-vua-day", role: "status", hidden: true }), vuaDay = new Set(); let henDay;
  const dongDay = () => { clearTimeout(henDay); vuaDay.clear(); theDay.hidden = true; theDay.replaceChildren(); };
  async function xemDay() {
    clearTimeout(henDay);
    if (!vuaDay.size || !khung.isConnected) return;
    let r; try { r = await lay("/bot-khach/day"); } catch { henDay = setTimeout(xemDay, 4000); return; }
    const moi = r.dieu.filter((x) => vuaDay.has(x.ma)), nho = [...new Set(moi.flatMap((x) => x.giup))].filter((m) => r.khach[m]?.cho), ten = moi.map((x) => x.y).join(", ");
    if (!moi.length || !nho.length && !r.dang.length && !moi.some((x) => x.cuoc === st.ma)) return dongDay();
    const oDay = moi.some((x) => x.cuoc === st.ma), nhoDay = moi.filter((x) => x.giup.includes(st.ma)); // đang ở đúng cuộc vừa dạy, hay ở một khách nhờ đó mà có câu trả lời. Khách khác thì không nhắc
    const mo_ = (m) => h("button", { type: "button", class: "nut-chu", onclick: () => moCuoc(m) }, r.khach[m].ten || "khách chưa rõ tên");
    const chu = !oDay ? [bieu("xong", 16), h("p", {}, `Có sẵn câu trả lời nhờ điều ${anh()} vừa dạy: ${nhoDay.map((x) => x.y).join(", ")}.`)] : r.dang.length ? [h("span", { class: "xoay" }), h("p", {}, `Đã nhớ ${ten}. Đang viết lại câu để sẵn cho ${r.dang.length} khách.`)]
      : nho.length ? [bieu("xong", 16), h("p", {}, h("strong", {}, `${Anh()} vừa dạy Zero ${moi.length} điều, ${nho.length} khách đang đợi có sẵn câu trả lời nhờ đó.`), " ", nho.slice(0, 3).map((m, i) => [i > 0 && ", ", mo_(m)]), nho.length > 3 && ` và ${nho.length - 3} khách nữa`)]
        : [bieu("xong", 16), h("p", {}, `Đã nhớ ${ten}. Khách sau hỏi là có sẵn câu trả lời.`)];
    const dau = JSON.stringify([ten, r.dang.length, nho, st.ma]);
    if (theDay.dataset.dau !== dau) { theDay.dataset.dau = dau; theDay.replaceChildren(...chu, nutHinh("dong", "Đóng", dongDay)); }
    theDay.hidden = !oDay && !nhoDay.length;
    henDay = setTimeout(xemDay, r.dang.length ? 1200 : 5000);
  }
  const day = { the: theDay, them: (ds) => { for (const m of ds) vuaDay.add(m); xemDay(); },
    vua: (ma, y) => setTimeout(async () => { try { const ds = (await lay("/bot-khach/day")).dieu.filter((x) => x.cuoc === ma && y.some((z) => z.replace(/[?:. ]+$/, "") === x.y)).map((x) => x.ma); if (ds.length) day.them(ds); } catch { /* câu soạn về cũng kèm mã */ } }, 400) }; // vua: điều đã vào trí nhớ từ lúc bấm, khỏi đợi câu của khách này viết xong mới báo
  const veDs = () => { if (history.state?.khDs) history.back(); else moCuoc(""); };
  // Lùi, tới, hay bấm một dòng ở chuông trong lúc đang ở Hộp thư: chỉ đổi cuộc, giữ nguyên bộ lọc và chỗ đang cuộn
  hopDangMo = (e) => {
    if (!khung.isConnected) return;
    const [, trang, c = ""] = location.hash.split("/");
    if (trang !== "khach" || c in RIENG || TAB.some(([m]) => m && m === c)) return void mo?.thoi();
    e.stopImmediatePropagation();
    if (c !== (xemTruoc ? "" : st.ma)) moCuoc(c, true); // cuộc đang mở sẵn thì địa chỉ vẫn là của danh sách: báo đổi trễ không được đóng nó
  };
  // Con trỏ không ở ô nào mà bấm Esc thì cũng về danh sách, như khi đang ở ô trả lời
  const thoat = (e) => { if (!khung.isConnected) return removeEventListener("keydown", thoat); if (e.key === "Escape" && !e.defaultPrevented && st.ma && !xemTruoc && document.activeElement === document.body && !document.querySelector("dialog[open]")) veDs();
    if (e.key.toLowerCase() === "e" && !e.ctrlKey && !e.metaKey && !e.altKey && !document.activeElement.matches("input, textarea, select, [contenteditable]") && !document.querySelector("dialog[open]")) { const c = keTiep(); if (c) { e.preventDefault(); moCuoc(c.ma); } } };
  addEventListener("keydown", thoat);
  oDs.addEventListener("keydown", (e) => {
    const d = { ArrowDown: 1, ArrowUp: -1 }[e.key], ds = [...oDs.querySelectorAll(".kh-dong")], i = ds.indexOf(document.activeElement);
    if (d && i >= 0) { e.preventDefault(); ds[i + d]?.focus(); }
  });
  st.ma = "";
  await moCuoc(con || "", true);
}

export function anhTin(t, i) {
  const dc = `/api/khach/tep/${t.ma}/${i}?bo_nao=${encodeURIComponent(phien.boNao)}`;
  return h("button", { type: "button", class: "kh-anh", "aria-label": "Xem ảnh lớn", onclick: () => hop("Ảnh", h("img", { class: "anh-lon", src: dc, alt: "Ảnh trong cuộc chat" })) }, h("img", { src: dc, alt: "Ảnh trong cuộc chat", loading: "lazy" }));
}

// Dưới câu Zero soạn: ý nào lấy ở tệp nào, để người đọc tin rồi mới gửi
export function nguonCau(ds) {
  return [...Map.groupBy(ds, (x) => x.ten).entries()].map(([ten, n]) => h("li", {}, h("span", {}, ten), ": " + n.map((x) => x.y).join(", ")));
}
const daSoanTruoc = new Set(); let soDay = 0; // khách kế đã nhờ Zero soạn trước rồi: mỗi tin mới của họ một lần, dạy thêm điều gì (soDay) thì hỏi lại

// Một cuộc chat: vẽ khung một lần, sau đó chỉ thêm tin mới, để chữ đang gõ và chỗ đang đọc không nhảy
function cuocChat(ma, oGiua, oPhai, napDs, dong, xemTruoc, ke) {
  let song = true, hen, c, dauPhai = "", dauTren = "", dauTin = "", anh = [], moc = null, donDoi = "", cauBao = "", cauSan = null, thuSoan = 0, khoaEnter = 0; // moc: số tin của cuộc chat lúc chữ trong ô hiện ra, gửi kèm để không đè lên người vừa trả lời. donDoi: đơn lúc so câu này với nó. cauBao: câu báo lại khách soạn sẵn sau khi bấm Giữ như cũ. cauSan: câu để sẵn trong ô, chưa ai sửa. thuSoan: số của tin cuối đã có câu để sẵn
  const oDau = h("header", { class: "kh-dau" }), oDonCho = h("button", { type: "button", class: "kh-don-cho", hidden: true, onclick: () => moHoSo() }), oDoi = h("div", { class: "kh-doi", role: "status" }), oTin = h("ol", { class: "kh-tin", "aria-live": "polite" }), oNhap_ = h("div"), oAnh = h("div", { class: "tep-cho" }), oGhi = h("p", { class: "nho kh-ghi", role: "status" }), oKe = h("div", { class: "kh-ke", role: "status", hidden: true });
  const o = h("textarea", { rows: "1", placeholder: "Trả lời khách", "aria-label": "Trả lời khách", value: localStorage.getItem("zero.kh." + ma) || "", oninput: () => { moc = o.value ? moc ?? c?.moc.so : null; cauSan = null; khoaEnter = 0; thoiNhac(); cao(); oDoi.replaceChildren(); if (o.value) oKe.hidden = true; o.value ? localStorage.setItem("zero.kh." + ma, o.value) : localStorage.removeItem("zero.kh." + ma); },
    onkeydown: (e) => { if (e.key === "Escape" && (!o.value.trim() || o.value === cauSan) && !anh.length) { e.preventDefault(); dong(); } else if (e.key === "Enter" && !e.shiftKey && !e.isComposing && !matchMedia("(hover: none)").matches) { e.preventDefault(); if (performance.now() < khoaEnter) return; if (cauSan != null && o.value === cauSan && conThieu()) return conThieu().focus(); if (canXem()) return chiNhac(); const sang = !o.value.trim() && !anh.length && !oKe.hidden && oKe.querySelector("button"); (sang || nutGui).click(); } } });
  // Trả lời xong thì mời sang người kế ngay lúc bấm, không đợi máy chủ
  let soKe = 0; // tin cuối của cuộc này lúc dòng mời sang người kế hiện ra
  const moiKe = () => { const cuoi = c?.tin.at(-1)?.so || 0; moiSang(ke.tim()); soKe = cuoi; };
  const moiSang = (c) => { oKe.hidden = false; const het = h("span", {}, "Đã trả lời hết khách đang chờ.");
    oKe.replaceChildren(...(c ? [nut(h("span", { class: "kh-ke-ten" }, `Tiếp: ${c.ten || "khách chưa rõ tên"}`), () => ke.mo(c.ma), { bt: "mui_ten" }), c.cho_luc && h("span", { class: "nho kh-ke-cho" }, `Chờ ${doiLau(c.cho_luc).replace(/(giờ) .*/, "$1")}`), laChuot() && h("kbd", {}, "Enter")].filter(Boolean) : [bieu("xong", 16), het, h("a", { class: "kh-ke-don", href: "#/khach/don", hidden: !soDon }, chuDon())].filter(Boolean)));
    if (!c) keCong(het).catch(() => {}); };
  // Hết khách thì kể lại hôm nay đã dạy Zero được gì, và mấy khách nhờ đó khỏi phải đợi
  async function keCong(o) {
    const r = await lay("/bot-khach/day"), nho = new Set(r.dieu.flatMap((x) => x.giup));
    if (r.dieu.length) o.textContent += ` Hôm nay ${xung()} dạy Zero ${r.dieu.length} điều, ` + (nho.size ? `${nho.size} khách có sẵn câu trả lời nhờ đó.` : "khách sau hỏi là có sẵn.");
  }
  const ghiChu = (chu, vang) => { oGhi.className = vang ? "nhac kh-ghi" : "nho kh-ghi"; oGhi.replaceChildren(...(chu && vang ? [bieu("canh_bao", 16), h("span", {}, chu)] : chu ? [chu] : [])); };
  const cao = () => { if (CSS.supports("field-sizing", "content")) return; o.style.height = "auto"; o.style.height = o.scrollHeight + 2 + "px"; }; // trình duyệt chưa tự nới ô theo chữ thì nới bằng tay
  const chonAnh = h("input", { type: "file", accept: "image/*", multiple: true, class: "an-mat", tabindex: "-1", "aria-hidden": "true", onchange: async () => { for (const f of chonAnh.files) try { anh.push(await dayTep(f)); } catch (e) { baoLoi(e); } chonAnh.value = ""; veAnh(); } });
  const veAnh = () => oAnh.replaceChildren(...anh.map((a) => h("div", { class: "tep-the" }, bieu("tep", 16), h("span", { class: "tep-ten" }, a.ten), nutHinh("dong", "Bỏ " + a.ten, () => { anh = anh.filter((x) => x !== a); veAnh(); }))));
  // Bấm Gửi là khoá luôn nút xác nhận đơn, không đợi máy chủ: người làm nhanh bấm xác nhận liền tay thì khách nhận hai tin trái nhau
  const gui = async (chu, tep, luc) => {
    c.don?.forEach((d) => { if (["nhap", "chot"].includes(d.trang_thai) && !d.giao_luc) { d.soat = "dang"; d.soat_khach = false; } }); veLaiDon(); demHan(); oCuoi = true; ke.da(ma, true); moiKe();
    let t;
    try { t = await goi("POST", `${D}/cuoc/${ma}/gui`, { chu, tep, moc: { so: luc, don: c.moc.don } }); if (t.trang_thai === "hong") { oKe.hidden = true; ke.da(ma, false); baoLoi({ loi: "Chưa gửi được.", cach_sua: t.loi }); } } catch (e) { oKe.hidden = true; ke.da(ma, false); throw e; } finally { await nap(); napDs(); dem(); }
    return t.trang_thai !== "hong";
  };
  const nutGui = nut("Gửi", bam(async () => { if (!o.value.trim() && !anh.length) return o.focus(); const chu = o.value, cuaZero = tuZero, nguyen = cauSan, luc = moc ?? c.moc.so;
    datO(""); xoaSan(); // trống ngay để Enter lần nữa là sang khách kế, không gửi lại
    if (dangSoan) { dangSoan = null; nutSoan.disabled = false; nutSoan.lastChild.textContent = "Zero soạn"; ghiChu(""); } thuSoan = c.tin.at(-1)?.so; // tin này trả lời rồi: câu Zero đang soạn dở về muộn thì bỏ, không hiện vào ô để người ta gửi lần nữa
    let xong; try { xong = await gui(chu, anh.map((a) => a.duong_dan), luc); } catch (e) {
      if (chu === nguyen) { thuSoan = 0; nap(); } else { datO(chu); moc = c.moc.so; } // người đã đọc lời báo và tin mới rồi thì bấm lần nữa là gửi. Câu để sẵn chưa ai sửa mà không đi được: Lấy câu đúng lúc này, đừng đưa lại câu cũ
      throw e;
    }
    if (!xong) { o.focus(); return; }
    ghiChu(""); oDoi.replaceChildren(); anh = []; localStorage.removeItem("zero.kh." + ma); veAnh(); o.focus();
    // Gửi câu soạn sẵn thì khách kế tự trồi lên. Còn đơn đang mở thì ở lại xem đơn
    const sau = ke.tim();
    if (cuaZero && sau && laChuot() && !c.don?.some((d) => ["nhap", "chot"].includes(d.trang_thai) && !d.giao_luc)) setTimeout(() => { if (song && !o.value && !oKe.hidden) ke.mo(sau.ma, true); }, 700); }), { kieu: "nut-xac-nhan" });
  const dien = (chu) => { oCuoi = true; o.value = chu; o.dispatchEvent(new Event("input")); o.focus(); }; // soạn sẵn cho người đọc lại: câu khách hỏi phải còn thấy để so
  const baoKhach = (chu, deLen) => { if (!chu || o.value.trim() && !(deLen && o.value === cauSan)) return false; xoaSan(); dien(cauBao = chu); return true; }; // deLen: được thay câu Zero để sẵn mà chưa ai sửa
  // ---------- câu soạn sẵn ----------
  const oNguon = h("ul", { class: "kh-nguon nho", "aria-label": "Zero lấy ở đâu" }), oDien = h("div", { class: "kh-dien" }), nutChep = nutHinh("chep", "Chép câu trả lời", () => chepChu(o.value, nutChep));
  const datO = (chu) => { o.value = chu; moc = chu ? c.moc.so : null; thoiNhac(); cao(); };
  // Câu để sẵn có lời nhắc phải xem: Enter lần đầu chỉ đưa mắt tới lời nhắc và đổi chữ trên nút, Enter lần nữa mới gửi. Bấm chuột vào Gửi thì gửi luôn
  let daNhac = false;
  const dangNhac = () => [oGhi.classList.contains("nhac") && oGhi, oNguon.querySelector(".nhac") && oNguon, oDoi].filter((x) => x && x.childElementCount);
  const canXem = () => !daNhac && cauSan != null && o.value === cauSan && dangNhac().length > 0;
  const chiNhac = () => { daNhac = true; khoaEnter = performance.now() + 400; for (const x of dangNhac()) x.classList.add("nhin"); dangNhac()[0].scrollIntoView({ block: "nearest" }); nutGui.lastChild.textContent = "Gửi dù vậy"; };
  const thoiNhac = () => { daNhac = false; for (const x of [oGhi, oNguon, oDoi]) x.classList.remove("nhin"); nutGui.lastChild.textContent = "Gửi"; };
  const conThieu = () => oDien.querySelector("input[type=text]"); // ô đầu tiên của điều Zero chưa biết
  const vaoO = () => (conThieu() || o).focus({ preventScroll: true }); // còn điều Zero chưa biết thì con trỏ ở ngay ô phải điền
  let soThieu = 0; // câu đang để sẵn còn mấy điều chưa biết
  let tuZero = false; // chữ trong ô khởi đầu từ câu để sẵn, dù người đã sửa
  const xoaSan = () => { cauSan = null; tuZero = false; oNguon.replaceChildren(); oDien.replaceChildren(); };
  function datSan(chu, z, ghi) {
    oCuoi = true; datO(chu); requestAnimationFrame(() => { o.scrollTop = 0; }); cauSan = chu; tuZero = !!chu; soThieu = z?.thieu_y.length || 0; khoaEnter = performance.now() + 500; // câu vừa hiện dưới ngón tay đang bấm Enter thì chưa gửi
    oNguon.replaceChildren(...nguonCau(z?.nguon || [])); veDien(z?.thieu_y || []); const xem = z?.xem && `${z.xem} ${Anh()} xem lại giúp.`, nhac = [soThieu ? "" : z?.luu_y, z?.nhac, xem].filter(Boolean).join(" "); ghiChu(ghi ?? nhac, !!nhac); // điều còn thiếu đã nằm ở ô điền, khỏi nhắc lần nữa
    if (soThieu && laChuot() && document.activeElement === o) vaoO();
    if (chu) xemDoi(chu, !!z?.thieu_y.length).catch(() => {});
  }
  // Điều Zero chưa biết: điền ngay tại đây, Zero viết lại cả câu, và nhớ thì khách sau hỏi là có sẵn
  function veDien(ds) {
    if (!ds.length) return oDien.replaceChildren();
    const lech = ds.find((x) => x.chon?.length === 2), xong = (dap, y) => { if (nho.checked) ke.day.vua(ma, [y]); return soan({ dien: [{ y, dap, day: y }], nho: nho.checked }); }; // hai nơi ghi khác nhau: bấm một bên là xong, khỏi gõ
    // day: câu khách hỏi sẽ nhớ kèm câu trả lời, đủ tên món. Nhớ mỗi "thời gian may" thì khách hỏi món khác cũng nghe đúng câu đó
    const nho = h("input", { type: "checkbox", checked: true, onchange: () => { for (const [, , d] of cac) d.parentElement.hidden = !nho.checked; } }), cac = ds.map((x) => [x, h("input", { type: "text", maxlength: "400", placeholder: "Zero chưa biết, trả lời sao với khách?" }), h("input", { type: "text", class: "kh-nho-cau", maxlength: "200", value: x.day || x.y })]);
    const hai = (x, i, d) => [oNhap(x.y.charAt(0).toUpperCase() + x.y.slice(1), i), oNhap("Nhớ khi khách hỏi", d)];
    const [dau, nhoDau, ...sau] = cac.flatMap((x) => hai(...x)), bung = () => f.classList.remove("gon"); // lúc đầu chỉ một dòng, gõ mới bung ra: chỗ đó để đọc tin của khách
    const f = h("form", { class: "gon", oninput: bung, onkeydown: (e) => { if (e.key === "Escape") { e.preventDefault(); e.stopPropagation(); o.focus(); } }, onsubmit: (e) => { e.preventDefault(); const dien = cac.filter(([, i]) => i.value.trim()).map(([x, i, d]) => ({ y: x.y, dap: i.value, day: d.value.trim() || x.day || x.y })); if (!dien.length) return cac[0][1].focus(); if (nho.checked) ke.day.vua(ma, dien.map((x) => x.day)); soan({ dien, nho: nho.checked }); } },
      h("p", { class: "nho" }, h("strong", {}, "Zero chưa biết. "), lech ? (lech.chon[0].trang ? `Trang ${lech.chon[0].trang} đang ghi hai bản, theo bản nào?` : "Hai nơi ghi khác nhau, theo bên nào?") : "Điền rồi Enter, Zero viết lại."), lech && h("div", { class: "hang", role: "group", "aria-label": "Chọn bên đúng cho " + lech.y }, lech.chon.map((c) => nut(`${c.o}: ${c.chu}`, () => xong(c.chu, lech.day || lech.y)))), dau, nhoDau, sau, cac.length > 1 && nut(`và ${cac.length - 1} điều nữa`, () => { bung(); cac[1][1].focus(); }, { kieu: "nut-chu" }),
      h("div", { class: "hang" }, h("label", { class: "o-chon" }, nho, "Nhớ cho lần sau"), h("span", { class: "day" }), h("button", { class: "nut" }, "Viết lại")));
    oDien.replaceChildren(f);
  }
  let dangSoan = null;
  const roi = new AbortController(); // rời cuộc này thì thôi giữ đường nối đợi câu soạn: máy chủ vẫn soạn tiếp và để sẵn. Trình duyệt chỉ có sáu đường, lật nhanh vài khách là hết, trang nào mở sau cũng đứng mấy giây
  async function soan(than, dang = "Zero đang soạn sẵn câu trả lời") {
    const luc = dangSoan = {}, truoc = o.value;
    nutSoan.disabled = true; nutSoan.lastChild.textContent = "Đang soạn"; oDien.querySelectorAll("button").forEach((x) => { x.disabled = true; });
    ghiChu(""); oGhi.replaceChildren(h("span", { class: "xoay" }), " " + dang);
    try {
      const r = await goi("POST", `/bot-khach/soan/${ma}`, than, than.san ? roi.signal : undefined);
      if (r.day) { soDay += 1; ke.day.them(r.day); }
      if (!song || dangSoan !== luc) return;
      if (o.value !== truoc) return ghiChu(""); // người đã tự gõ trong lúc đợi thì không đè lên
      datSan(r.chu, r); localStorage.removeItem("zero.kh." + ma);
      if (!than.san && laChuot()) { (conThieu() || o).focus(); o.scrollTop = 0; } // câu dài thì đọc từ đầu
      soanTruoc();
    } catch (e) { if (song && dangSoan === luc) { ghiChu([e.loi || String(e), e.cach_sua].filter(Boolean).join(" ")); oDien.querySelectorAll("button").forEach((x) => { x.disabled = false; }); } } finally { if (dangSoan === luc) { dangSoan = null; nutSoan.disabled = false; nutSoan.lastChild.textContent = o.value ? "Soạn lại" : "Zero soạn"; } veCan(); }
  }
  // Khách kế được soạn trước trong lúc người đọc cuộc này, để gửi xong sang là có sẵn
  function soanTruoc() {
    const k = ke.tim(), khoa = k && k.ma + k.luc + soDay;
    if (!k || !c.co_bot || !c.tu_soan || daSoanTruoc.has(khoa) || k.cuoi?.vai !== "khach" && !k.can) return;
    daSoanTruoc.add(khoa); goi("POST", `/bot-khach/soan/${k.ma}`, { san: true }, roi.signal).catch(() => {});
  }
  const ghiSan = (n) => (n.zero ? undefined : `${n.vi_sao}. Đọc lại rồi hãy gửi.`);
  // Mở một khách đang đợi: có câu để sẵn thì đặt vào ô, chưa có thì Zero soạn. Không gửi gì khi chưa ai bấm
  function deSan() {
    const n = c.nhap, cuoi = c.tin.at(-1), dung = n && !n.cu && !n.dang_lai, theo = { don: "Zero đang viết lại theo đơn vừa sửa", nguon: "Bảng giá hay quy định vừa đổi, Zero đang viết lại" }[n?.dang_lai];
    if (cauSan != null && (!n || n.cu || theo) && o.value === cauSan && !dangSoan) { datO(""); xoaSan(); ghiChu(""); if (theo) thuSoan = 0; } // khách nhắn thêm, ai đó đã trả lời, hay đơn vừa đổi: câu cũ hết dùng được
    if (cauSan != null && o.value === cauSan && !dangSoan && dung && (n.chu !== cauSan || n.zero && n.zero.thieu_y.length < soThieu) && ![...oDien.querySelectorAll("input[type=text]:not(.kh-nho-cau)")].some((x) => x.value)) datSan(n.chu, n.zero, ghiSan(n)); // máy chủ đã viết lại vì bảng giá, đơn hay điều vừa dạy đổi: câu mới vào thay
    if (o.value.trim() || dangSoan || anh.length) return;
    if (thuSoan === cuoi?.so) return; // tin này đã có câu để sẵn, hay đã thử soạn: người xoá đi thì thôi
    if (dung) { thuSoan = cuoi.so; datSan(n.chu, n.zero, ghiSan(n)); nutSoan.lastChild.textContent = "Soạn lại"; soanTruoc(); return; }
    if (n?.dang_lai) { thuSoan = cuoi?.so; soan({ san: true }, theo || `Zero đang viết lại với điều ${xung()} vừa dạy`); return; }
    if (c.ai === "cho") soanTruoc(); // câu này còn đang viết thì khách kế cũng bắt đầu được rồi
    if (c.ai !== "cho" || !c.co_bot || !c.tu_soan || !c.cho_luc && !c.can || cuoi?.vai !== "khach" && !c.can) return;
    thuSoan = cuoi?.so; soan({ san: true });
  }
  const nutAnh = nutHinh("ghim", "Gửi ảnh", () => chonAnh.click());
  const nutSoan = nut("Zero soạn", bam(async () => {
    const cuoi = c.tin.at(-1);
    if (cuoi && cuoi.vai !== "khach" && !(c.can && cuoi.vai === "bot")) { ghiChu("Khách chưa hỏi gì mới, Zero chưa có gì để soạn."); return; }
    await soan({});
  }), { bt: "sua" });
  const nutRieng = nut("Nhắn riêng", bam(async () => { if (!o.value.trim()) return bao("Viết tin riêng vào ô trước đã."); const r = await goi("POST", `${D}/cuoc/${ma}/nhan-rieng`, { chu: o.value }); dien(""); bao("Đã nhắn riêng cho khách.", { nutThem: ["Mở cuộc đó", () => { location.hash = "#/khach/" + r.cuoc; }] }); }));
  const sua = (t) => bam(async () => { await goi("PATCH", `${D}/cuoc/${ma}`, t); await nap(); napDs(); });
  oGiua.replaceChildren(h("p", { class: "nho giua" }, "Đang mở"));

  const moHoSo = () => { const o = h("div", { class: "kh-phai trong-hop" }), ve = () => veHoSo(o, c, async () => { await nap(); napDs(); if (o.isConnected && !dangGo(o)) ve(); }, baoKhach); o.veLai = ve; hop("Hồ sơ khách", o); ve(); };
  // Màn hẹp không có cột hồ sơ: đơn cần xem thì có một dòng ngay dưới tên khách
  function veDonCho() {
    const d = c.don?.find((x) => x.hua || x.xin_huy) || c.don?.find((x) => x.trang_thai === "nhap"), dau = d ? `${d.kieu === "don" ? "Đơn" : "Lịch"} ${d.so} ${d.xin_huy ? "khách xin huỷ" : d.hua ? (d.hua.xin ? "khách xin đổi" : "chưa sửa theo lời hứa") : "đợi xác nhận"}${d.phai_tra ? ", " + tien(d.phai_tra) : ""}` : "";
    if ((oDonCho.dataset.dau || "") === dau) return;
    oDonCho.hidden = !d; oDonCho.dataset.dau = dau; oDonCho.replaceChildren(h("span", {}, dau), h("strong", {}, "Xem"));
  }
  // Câu sắp gửi nhận lời đổi giờ, địa chỉ hay món của đơn: mời sửa đơn luôn. Không bấm mà cứ gửi thì đơn vẫn nhắc
  async function xemDoi(chu, thieu) {
    if (!c.don?.some((d) => ["nhap", "chot"].includes(d.trang_thai) && !d.giao_luc)) return;
    const { don: d } = await goi("POST", "/don-khach/doi-theo-cau", { cuoc: ma, chu });
    if (!d || !song || o.value !== chu) return;
    if (!thieu) ghiChu(""); // dòng này nói đủ chỗ phải xem kỹ, khỏi hai lời nhắc chồng nhau
    thoiNhac(); // lời nhắc mới, chưa ai xem
    const loai = d.kieu === "don" ? "đơn" : "lịch"; donDoi = JSON.stringify(c.moc.don);
    oDoi.replaceChildren(h("span", {}, `${d.hua.xin ? "Khách xin đổi" : "Xem kỹ trước khi gửi: câu này hứa"} ${d.hua.moi}, ${loai} ${d.so} đang ghi ${d.hua.cu}.`), nut(`Sửa ${loai} luôn`, bam(async () => { if (await suaTheoHua(d)) { await nap(); oDoi.textContent = `Đã sửa ${loai} ${d.so}: ${d.hua.moi}.`; } else { moHoSo(); document.querySelector(`dialog .kh-don[data-ma="${d.ma}"]`)?.sua(d.hua.doi); } }), { bt: "sua" }));
  }

  // Khách đã đặt mà chưa thấy đơn: Zero đọc lại cả cuộc rồi lên bản nháp
  async function lenDon() {
    const doi = bao("Zero đang đọc cuộc này để lên đơn.");
    try { const r = await goi("POST", "/xet-don", { cuoc: ma }); doi?.(); await nap(); dem(); bao(!r.ma ? "Zero chưa thấy khách chọn món nào trong cuộc này." : r.co_san ? `Đơn ${r.so} đã có sẵn, đợi xác nhận.` : `Đã lên đơn ${r.so}. Xem lại rồi xác nhận.`); if (r.ma && song && !oPhai.offsetParent) moHoSo(); } catch (e) { doi?.(); baoLoi(e); }
  }
  function veTren() {
    const dau = JSON.stringify([c.ten, c.ai, c.don_cho, c.che_do, c.ghim, c.can, c.het_han, c.luat, c.bot, c.cho_luc, c.bai, c.don?.map((d) => d.trang_thai)]);
    if (dau === dauTren) return; dauTren = dau;
    const CHE = [["", c.bot ? "Bot: theo cài đặt chung" : "Chưa có bot"], ["soan", "Bot bật"], ["tat", "Bot tắt"]], che = chonO(CHE, c.che_do); // điện thoại: ô này nằm trong nút ba chấm, chừa chỗ cho tên khách
    if (c.bot) che.title = "Cài đặt chung là chế độ đã đặt cho bot " + c.bot_ten;
    che.setAttribute("aria-label", "Bot ở cuộc này"); che.disabled = !c.bot; che.onchange = () => sua({ che_do: che.value })({ currentTarget: che });
    const lam = (t) => () => sua(t)({ currentTarget: {} });
    oDau.replaceChildren(nutHinh("mui_ten", "Về danh sách", dong, { class: "kh-ve" }), h("div", { class: "kh-ai" }, h("h2", {}, c.ten || "Khách chưa rõ tên"), h("div", { class: "kh-duoi-ten" }, huyAi({ ...c, gap: "" }, c.ai === "nguoi" && c.nguoi && c.nguoi + " đang lo").find(Boolean), h("span", { class: "nho", title: c.ten_kenh }, TEN_KENH[c.loai_kenh]))),
      che, nutHinh("nguoi_dung", "Hồ sơ khách", moHoSo, { class: "kh-mo-hs" }),
      thucDon("Tuỳ chọn cho cuộc này", "ba_cham", () => [c.ai === "cho" && ["xong", "Không cần trả lời", () => { moiKe(); lam({ xong: true })(); }],
        c.co_bot && !c.don?.some((d) => d.cuoc === ma && d.trang_thai === "nhap") && ["viec", "Lên đơn từ cuộc này", lenDon],
        ["dinh", c.ghim ? "Bỏ ghim" : "Ghim lên đầu", lam({ ghim: !c.ghim })],
        ...(c.bot && hep.matches ? CHE.map(([ma, ten]) => [ma === (c.che_do || "") ? "xong" : "bot", ten + (ma === (c.che_do || "") ? ", đang dùng" : ""), lam({ che_do: ma })]) : [])]));
    oNhap_.replaceChildren(...[c.bai && h("p", { class: "kh-bai nho" }, "Bình luận dưới bài: ", c.bai), oCan = c.can && h("details", { class: "con-nghi kh-can" }, h("summary", {}, bieu("canh_bao", 17), h("span", {}, h("strong", {}, "Cần người trả lời. "), c.can))) || null, c.het_han ? h("p", { class: "nhac" }, bieu("canh_bao", 16), c.het_han) : c.luat && h("p", { class: "nho kh-luat" }, c.luat)].filter(Boolean));
    nutRieng.hidden = c.kieu !== "binh_luan" || c.loai_kenh !== "messenger"; nutAnh.hidden = !c.gui_anh; nutSoan.hidden = !c.co_bot;
  }
  // Dải "Cần người trả lời" chỉ còn khi Zero không có câu nào: có câu để sẵn thì điều còn thiếu đã nằm ở ô điền ngay dưới
  let oCan = null;
  const veCan = () => { if (oCan) oCan.hidden = !!c.nhap?.zero || !!dangSoan; };
  const veTin = (t) => h("li", { class: "kh-bong " + (t.vai === "khach" ? "vao" : "ra") + (t.vai === "bot" ? " bot" : "") + (t.trang_thai === "hong" ? " hong" : "") }, h("div", { class: "kh-than-bong" }, t.chu && h("p", { class: "kh-chu" }, t.chu), t.tep.map((x) => anhTin(t, x.i))),
    h("p", { class: "nho" }, t.vai === "bot" && bieu("bot", 13), [t.vai === "bot" ? "Bot" : t.vai === "nguoi" ? t.nguoi || "Trong ứng dụng của kênh" : "", ngayGio(t.luc), t.trang_thai === "dang" ? "đang gửi" : ""].filter(Boolean).join(" · ")), t.loi && h("div", { class: "kh-loi" }, h("span", {}, t.loi), t.trang_thai === "hong" && nut("Gửi lại", bam(async () => { await goi("POST", `${D}/tin/${t.ma}/gui-lai`); await nap(); }), { kieu: "nut-chu" })));
  let cu = [], oCuoi = true, caoTin = 0;
  // Ô soạn cao lên thì khung tin ngắn lại: đang đọc tin cuối thì tin cuối vẫn phải thấy đủ. Khung vừa đổi cỡ thì chỗ cuộn chưa kịp canh, không phải người kéo lên
  oTin.addEventListener("scroll", () => { if (oTin.clientHeight === caoTin) oCuoi = oTin.scrollHeight - oTin.scrollTop - oTin.clientHeight < 80; }, { passive: true });
  const giuDay = new ResizeObserver(() => { caoTin = oTin.clientHeight; if (oCuoi) oTin.scrollTop = oTin.scrollHeight; });
  const veLaiDon = () => { for (const x of [oPhai, document.querySelector("dialog .kh-phai")]) if (x?.childElementCount && !dangGo(x)) (x.veLai || (() => veHoSo(oPhai, c, nap, baoKhach)))(); dauPhai = ""; };
  const demHan = hanSoat(() => c?.don || [], () => { if (song) veLaiDon(); });
  function veCac(cuoiCung) {
    const dau = JSON.stringify([cu, c.tin]); if (dau === dauTin) return; dauTin = dau;
    const truoc = oTin.scrollHeight; oCuoi ||= !!cuoiCung;
    const moi = new Set(c.tin.map((t) => t.ma)), ds = [...cu.filter((t) => !moi.has(t.ma)), ...c.tin];
    oTin.replaceChildren(...[(ds[0] && (cu.length ? cu.con : c.con_cu)) && h("li", { class: "giua" }, nut("Xem tin cũ hơn", bam(async () => { const r = await lay(`${D}/cuoc/${ma}?truoc=${ds[0].so}`); const x = [...r.tin, ...ds]; x.con = r.con_cu; cu = x; veCac(); oTin.scrollTop = oTin.scrollHeight - truoc; }), { kieu: "nut-chu" })), ...ds.map(veTin)].filter(Boolean));
    if (oCuoi) oTin.scrollTop = oTin.scrollHeight;
  }
  async function nap() {
    clearTimeout(hen);
    if (!song || !oGiua.isConnected) return;
    if (!document.hidden || !c) try {
      const lanDau = !c; c = await lay(`${D}/cuoc/${ma}` + (xemTruoc ? "?xem_truoc=true" : ""));
      if (!song) return;
      demHan();
      if (o.value) moc ??= c.moc.so;
      if (oDoi.childElementCount && donDoi !== JSON.stringify(c.moc.don)) oDoi.replaceChildren(); // đơn vừa sửa hay xác nhận xong: lời nhắc so với đơn cũ hết đúng
      if (cauBao && !c.don?.some((d) => d.giu)) { if (o.value === cauBao) { o.value = ""; o.dispatchEvent(new Event("input")); } cauBao = ""; } // tin xác nhận đã nói rõ với khách rồi thì câu soạn sẵn thành thừa
      if (lanDau) oGiua.replaceChildren(oDau, oDonCho, oTin, h("footer", { class: "kh-soan", "data-o-day": "" }, ke.day.the, oKe, oNhap_, oAnh, o, h("div", { class: "hang kh-nut-gui" }, nutAnh, chonAnh, nutSoan, nutRieng, h("span", { class: "day" }), nutChep, nutGui), oGhi, oNguon, oDien, oDoi));
      if (lanDau) cao();
      if (lanDau) datTieuDe({ muc: `${c.ten || "Khách chưa rõ tên"} · Khách` });
      veTren(); veDonCho(); veCac(lanDau); deSan(); veCan();
      if (!oKe.hidden && !oKe.querySelector("button")) { const t = c.tin.at(-1); if (t?.vai === "khach" && t.so > soKe) oKe.hidden = true; else if (ke.tim()) moiKe(); } // vừa nói "đã trả lời hết" mà khách nhắn thêm, hay có khách khác nhắn, thì câu đó hết đúng
      if (lanDau) giuDay.observe(oTin);
      if (lanDau && !xemTruoc && laChuot() && (document.activeElement === document.body || document.activeElement.closest(".kh-ds"))) vaoO();
      const dau = JSON.stringify([c.ho_so, c.don, c.nhan]);
      if (dau !== dauPhai) { const hopDon = document.querySelector("dialog .kh-phai"); if (!dangGo(oPhai)) { dauPhai = dau; veHoSo(oPhai, c, nap, baoKhach); } if (hopDon?.veLai && !dangGo(hopDon)) hopDon.veLai(); }
    } catch (e) { if (!c) return oGiua.replaceChildren(khoiLoi(e, nap)); if (e.ma === 404) return dong(); }
    clearTimeout(hen); if (song) hen = setTimeout(nap, c?.don?.some((d) => d.soat === "dang") ? 1000 : 2500);
  }
  nap();
  return { vao: () => { if (c && laChuot() && document.activeElement === document.body) vaoO(); }, that: () => { xemTruoc = false; if (laChuot() && !oGiua.contains(document.activeElement) && !oPhai.contains(document.activeElement)) vaoO(); return nap(); }, thoi: () => { song = false; roi.abort(); clearTimeout(hen); giuDay.disconnect(); } };
}

const dangGo = (o) => o.contains(document.activeElement) && document.activeElement.matches("input, textarea") || !!o.querySelector(".kh-sua-don"); // đang gõ dở trong hồ sơ hay đơn thì đừng vẽ lại
const O_HS = [["ten", "Tên"], ["dien_thoai", "Điện thoại"], ["email", "Email"], ["dia_chi", "Địa chỉ"], ["ghi", "Điều đáng nhớ"]];
function veHoSo(o, c, lai, baoKhach) {
  const s = c.ho_so, D_ = `${D}/ho-so/${s.ma}`, xong = async (viec) => { try { await viec(); await lai(); } catch (e) { baoLoi(e); } };
  const oNhan = h("input", { type: "text", placeholder: "Thêm nhãn rồi Enter", "aria-label": "Thêm nhãn", onkeydown: (e) => { if (e.key === "Enter" && oNhan.value.trim()) { e.preventDefault(); const v = oNhan.value; oNhan.blur(); xong(() => goi("PATCH", `${D}/cuoc/${c.ma}`, { nhan: [...c.nhan, v] })); } } });
  const ghi = h("textarea", { rows: "2", placeholder: "Khách không thấy", "aria-label": "Ghi chú nội bộ", value: o.querySelector('[aria-label="Ghi chú nội bộ"]')?.value || "" }); // thẻ đơn đổi thì cả cột vẽ lại, ghi chú đang viết dở phải còn
  const don = c.don?.length > 0 && h("div", { class: "kh-nhom" }, h("h3", {}, "Đơn và lịch"), c.don.map((d) => theDon(d, lai, true, baoKhach))), canXem = c.don?.some((d) => d.trang_thai === "nhap" || d.hua || d.xin_huy); // đơn còn đợi người thì đứng đầu, khỏi cuộn qua các ô hồ sơ
  o.replaceChildren(...[canXem && don, h("div", { class: "khoi" }, O_HS.map(([k, t]) => { const x = h(k === "ghi" ? "textarea" : "input", { value: s[k], ...(k === "ghi" ? { rows: "2" } : { type: "text" }), onchange: () => xong(() => goi("PATCH", D_, { [k]: x.value })) }); return oNhap(t, x); })),
    h("div", { class: "kh-nhom" }, h("h3", {}, "Nhãn"), c.nhan.length > 0 && h("div", { class: "hang" }, c.nhan.map((x) => h("span", { class: "huy kh-nhan" }, x, h("button", { type: "button", "aria-label": "Bỏ nhãn " + x, onclick: () => xong(() => goi("PATCH", `${D}/cuoc/${c.ma}`, { nhan: c.nhan.filter((y) => y !== x) })) }, bieu("dong", 12))))), oNhan),
    !canXem && don,
    s.giong.length > 0 && h("div", { class: "kh-nhom" }, h("h3", {}, "Có thể là một người"), s.giong.map((g) => h("div", { class: "hang" }, h("span", {}, `${g.ten || "Chưa rõ tên"} ${g.dien_thoai}`), nut("Gộp lại", () => xong(() => goi("POST", D_ + "/gop", { voi: g.ma })))))),
    h("div", { class: "kh-nhom" }, h("h3", {}, "Ghi chú nội bộ"), s.ghi_chu.map((g) => h("div", { class: "kh-gc" }, h("p", { class: "kh-chu" }, g.chu), h("p", { class: "nho" }, `${g.nguoi} · ${ngayGio(g.luc)}`), nutHinh("dong", "Bỏ ghi chú", () => xong(() => goi("DELETE", `${D}/ghi-chu/${g.ma}`))))), ghi, nut("Lưu ghi chú", () => ghi.value.trim() ? xong(async () => { await goi("POST", D_ + "/ghi-chu", { chu: ghi.value }); ghi.value = ""; }) : ghi.focus())),
    s.cuoc.length > 1 && h("div", { class: "kh-nhom" }, h("h3", {}, "Các cuộc chat"), s.cuoc.map((x) => h("a", { href: "#/khach/" + x.ma }, `${TEN_KENH[x.loai]}, ${ngayGio(x.luc, { gon: true })}`))),
    h("div", { class: "kh-nhom" }, h("div", { class: "hang" }, nut("Gộp với khách khác", () => hopGop(s, D_, xong), { kieu: "nut-chu" }), s.da_gop && nut(`Tách ${s.da_gop.ten || "hồ sơ vừa gộp"} ra`, () => xong(() => goi("POST", `${D}/tach/${s.da_gop.ma}`)), { kieu: "nut-chu" }),
      nut("Xoá dữ liệu khách này", () => hoiXoa("Xoá dữ liệu của " + (s.ten || "khách này"), "Mọi tin nhắn, ảnh, ghi chú và hồ sơ mất hẳn, không lấy lại được. Đơn đã xác nhận ở lại nhưng bỏ tên, số và địa chỉ.", "Xoá hẳn", async () => { await goi("DELETE", D_); document.querySelectorAll("dialog").forEach((d) => d.close()); location.hash = "#/khach"; bao("Đã xoá dữ liệu khách."); }), { kieu: "nut-chu" })))].filter(Boolean));
}

function hopGop(s, D_, xong) {
  const ds = h("ul", { class: "ds-gan" }), o = h("input", { type: "search", "aria-label": "Tìm khách", placeholder: "Tên hoặc số điện thoại", oninput: async () => { const r = await lay(`${D}/ho-so?tim=` + encodeURIComponent(o.value)); ds.replaceChildren(...r.filter((x) => x.ma !== s.ma).map((x) => h("li", {}, h("span", {}, `${x.ten || "Chưa rõ tên"} ${x.dien_thoai}`), nut("Gộp", () => { d.close(); xong(() => goi("POST", D_ + "/gop", { voi: x.ma })); })))); } });
  const d = hop("Gộp với khách khác", h("p", { class: "nho" }, "Hai hồ sơ thành một, các cuộc chat nằm chung. Tách lại được."), o, ds);
}

// ---------- đơn và lịch ----------
// Sửa đơn đúng theo điều tiệm vừa hứa với khách. Món mới chưa có giá thì trả sai: phải mở form để điền giá
export async function suaTheoHua(d) {
  if (d.hua.doi.mon?.some((m) => m.gia == null)) return false;
  await goi("PATCH", "/don-khach/" + d.ma, d.hua.doi);
  return true;
}
// Thẻ đơn được vẽ lại sau mỗi việc, con trỏ rơi về thân trang: đưa nó tới việc kế
const conTro = (chon) => { if (laChuot() && document.activeElement === document.body) document.querySelector(chon)?.focus({ preventScroll: true }); };
let tatLuu; // lời báo "Đã lưu", "giữ như cũ" còn đang hiện thì nhường chỗ cho lời báo của bước sau. Để ngoài thẻ vì lưu xong thẻ được vẽ lại
export function theDon(d, lai, gon, baoKhach) {
  const D_ = "/don-khach/" + d.ma, laDon = d.kieu === "don", loai = laDon ? "đơn" : "lịch", el = h("article", { class: gon ? "kh-don" : "the-kinh ung-dung", "data-ma": d.ma });
  // Tin báo khách về đơn: hiện đúng chữ sẽ gửi, sửa được, bấm Gửi mới đi. gui(chu, moc) hỏng thì hộp còn đó, chữ đã sửa còn nguyên
  async function xemTin(tieu, phu, gui) {
    let r = await lay(D_ + "/tin-xac-nhan");
    const o = h("textarea", { rows: String(Math.min(12, r.chu.split("\n").length + 1)), "aria-label": "Tin sẽ gửi khách" }, r.chu), sai = h("p", { class: "kh-sai", role: "alert" });
    const nutGui = nut("Gửi", async () => {
      if (!o.value.trim()) return o.focus();
      nutGui.disabled = true; sai.textContent = "";
      try { await gui(o.value, r.moc); x.close(); } catch (e) { sai.textContent = [e.loi || String(e), e.cach_sua].filter(Boolean).join(" "); r = await lay(D_ + "/tin-xac-nhan").catch(() => r); await lai(); }
      nutGui.disabled = false;
    }, { kieu: "nut-xac-nhan" });
    const x = hop(tieu, h("p", { class: "nho" }, `${d.ten || d.ten_khach || "Khách"} sẽ nhận đúng tin này. Sửa được trước khi gửi.`), o, sai, h("div", { class: "hang" }, nutGui, phu && nut("Chỉ xác nhận", (e) => { x.close(); return phu(e); }), nut("Thôi", () => x.close(), { kieu: "nut-chu" })));
    x.classList.add("kh-hop-tin"); nutGui.focus();
  }
  const chot = (bao_, vanNhan) => bam(async () => {
    if (d.qua_gio && !vanNhan) return hoiGio(bao_);
    tatLuu?.();
    if (bao_ && d.cuoc) return xemTin(`Xác nhận ${loai} ${d.so}`, chot(false, vanNhan), (chu, moc) => chotXong({ bao: true, van_nhan: !!vanNhan, chu, moc }));
    await chotXong({ bao: false, van_nhan: !!vanNhan });
  });
  async function chotXong(than) {
    let r;
    try { r = await goi("POST", D_ + "/chot", than); } catch (e) { await lai(); throw e; } // máy khác vừa gửi khách một câu: vẽ lại cho thấy vì sao chưa bấm được
    const cua = `Đã xác nhận ${loai} của ${d.ten || d.ten_khach || "khách"}`;
    if (r.tin?.trang_thai === "hong") baoLoi({ loi: cua + ", nhưng chưa báo được cho khách.", cach_sua: r.tin.loi }); else bao(cua + (r.tin ? " và nhắn khách." : ". Khách chưa được báo."));
    dem(); await lai(); conTro(".kh-soan textarea");
  }
  // Giờ hẹn đã trôi qua: hỏi lại trước khi nhận, kẻo hứa một giờ không ai làm kịp
  const cauHoiGio = `Dạ ${d.qua_gio} qua mất rồi ạ, mình muốn ${laDon ? (d.lay ? "lấy" : "em giao") : "hẹn"} tối nay hay ngày mai, lúc mấy giờ ạ?`;
  const hoiGio = (bao_) => { const dong = (viec) => (e) => { x.close(); return viec?.(e); }, x = hop(`Giờ khách hẹn đã qua: ${d.qua_gio}`, h("p", {}, "Nên hỏi lại khách giờ mới rồi hãy xác nhận."),
    h("div", { class: "hang" }, baoKhach && nut("Hỏi lại khách", dong(() => { document.querySelectorAll("dialog").forEach((y) => y.close()); if (!baoKhach(cauHoiGio, true)) bao("Ô trả lời đang có chữ. Gửi hay xoá câu đó trước đã."); }), { kieu: "nut-xac-nhan" }), nut("Sửa giờ", dong(() => sua())), nut("Vẫn xác nhận", dong(() => chot(bao_, true)({ currentTarget: {} })), { kieu: "nut-chu" }))); };
  const guiBan = () => { tatLuu?.(); return xemTin(d.bao === "moi" ? "Gửi khách bản mới" : `Báo khách về ${loai} ${d.so}`, null, guiXong); };
  const guiXong = async (chu, moc) => { const r = await goi("POST", D_ + "/bao", { chu, moc }); if (r.tin.trang_thai === "hong") baoLoi({ loi: "Chưa gửi được cho khách.", cach_sua: r.tin.loi }); else bao(`Đã gửi ${loai} cho khách.`); Object.assign(d, r); xem(); await lai(); };
  const giao = (roi) => bam(async () => { await goi("POST", D_ + "/giao", { roi }); if (roi) bao(laDon ? `Đơn ${d.so} đã giao.` : `Lịch ${d.so}: khách đã tới.`, { hoanTac: async () => { await goi("POST", D_ + "/giao", { roi: false }); await lai(); } }); await lai(); });
  const tt = { nhap: ["Đợi xác nhận", "cho"], chot: [d.giao_luc ? (laDon ? "Đã giao" : "Khách đã tới") : d.tu_chot ? "Bot tự xác nhận" : "Đã xác nhận", "tot"], bo: [d.khach_huy ? "Khách huỷ" : "Đã bỏ", ""] };
  // Món tiệm bán vài giá mà khách chưa nói cỡ: mỗi giá một nút, bấm là đơn có giá
  const chonCo = (m, i) => h("div", { class: "kh-chon-co", role: "group", "aria-label": "Chọn giá cho " + m.ten }, h("p", {}, h("strong", {}, m.ten), m.chon.some((c) => /cỡ|size|^\s*(?:nhỏ|vừa|lớn|S|M|L|XL)\s*$|\d\s*(?:cm|ml|lít|kg|g)\b/i.test(c.co)) ? ": khách chưa nói cỡ." : ": khách chưa nói loại nào."),
    h("div", { class: "hang" }, m.chon.map((c, j) => nut(`${c.co.charAt(0).toUpperCase() + c.co.slice(1)} ${tien(c.gia)}`, bam(async () => { try { Object.assign(d, await goi("POST", D_ + "/chon", { mon: i, chon: j })); xem(); } finally { await lai(); } conTro(`[data-ma="${d.ma}"] :is(.kh-chon-co, .hang) > button:not(:disabled)`); })))));
  function xem() {
    const [chu, mau] = tt[d.trang_thai], nhap = d.trang_thai === "nhap", choBao = d.bao && !d.giao_luc && !d.hua && !d.xin_huy, soat = d.soat === "dang", khoa = !!d.chan || !!d.hua || d.xin_huy || soat;
    const canCo = nhap ? d.mon.flatMap((m, i) => (m.gia == null && m.chon ? [[m, i]] : [])) : [], duCo = canCo.length > 0 && d.mon.every((m) => m.gia != null || m.chon), chan = duCo ? (d.chan.endsWith("phí giao") ? "phí giao" : "") : d.chan, thieu = duCo || !laDon ? d.thieu.filter((x) => x !== "giá") : d.thieu; // giá đã có nút bấm ở trên thì khỏi nhắc lại ở dòng Còn thiếu. Lịch đặt bàn thì không cần giá
    // Ba dòng: mấy món, bao nhiêu tiền, giao khi nào cho ai ở đâu. Ghi chú dài thì gập lại
    const chuaPhi = laDon && !d.lay && !!d.dia_chi && d.phi == null, dai = (d.ghi || "").length > 80, hen = d.hen ? (!laDon ? "Hẹn " : d.lay ? "Khách tới lấy " : "Giao ") + d.hen : laDon && d.lay ? "Khách tới lấy tại tiệm" : "", nguoi = [d.ten || d.ten_khach, d.dien_thoai, d.dia_chi, !dai && d.ghi].filter(Boolean).join(", ");
    el.replaceChildren(...[h("div", { class: "ud-ten" }, h("strong", {}, `${laDon ? "Đơn" : "Lịch"} ${d.so}`), h("span", { class: "huy " + mau }, chu), !gon && d.cuoc && h("a", { class: "nut-chu", href: "#/khach/" + d.cuoc }, "Mở cuộc chat"), h("span", { class: "nho kh-luc" }, ngayGio(d.luc) + (d.nguoi ? ` · ${d.nguoi} xử lý` : ""))),
      d.nhu && h("p", { class: "nho" }, `Như đơn ${d.nhu}, giá theo hôm nay.`), d.mon.length > 0 && h("ul", { class: "kh-mon" }, d.mon.map((m) => h("li", {}, `${m.sl} ${m.ten}${m.ghi ? ` (${m.ghi})` : ""}${m.gia && (m.sl > 1 || d.mon.length > 1) ? " x " + tien(m.gia) : m.gia === 0 ? " (tặng)" : ""}`))),
      ...canCo.map(([m, i]) => chonCo(m, i)),
      (d.tong > 0 || d.phi != null) && h("p", { class: "kh-dong-tien" }, d.tong > 0 && [chuaPhi ? "Tiền hàng: " : "Tổng: ", h("strong", {}, tien(chuaPhi ? d.tong : d.phai_tra))], d.phi != null ? (d.tong > 0 ? ", " : "") + (d.phi ? (d.tong > 0 ? "gồm giao " : "Phí giao: ") + tien(d.phi) : "miễn phí giao") : chuaPhi && ", chưa có phí giao"), d.phi_lech && !d.giao_luc && h("div", { class: "kh-hua" }, h("p", {}, "Phí giao khác số đã báo khách: ", h("strong", {}, tien(d.phi_bao)), "."), h("div", { class: "hang" }, nut("Dùng " + tien(d.phi_bao), bam(async () => { await goi("PATCH", D_, { phi: d.phi_bao }); await lai(); })))),
      d.qua_gio && h("p", { class: "nhac" }, bieu("canh_bao", 16), h("span", {}, `${d.qua_gio} đã qua. Hỏi lại khách giờ mới.`)), (hen || nguoi) && h("p", {}, hen && [h("strong", {}, hen), nguoi && ", "], nguoi), dai && h("details", { class: "viec-xong kh-ghi-don" }, h("summary", {}, bieu("mui_ten", 16), "Ghi chú của đơn"), h("p", { class: "nho nhieu-dong" }, d.ghi)),
      d.xin_huy && h("div", { class: "kh-hua" }, h("p", {}, h("strong", {}, `Khách xin huỷ ${loai} này.`)), h("div", { class: "hang" }, nut(`Bỏ ${loai}`, bam(async () => { await goi("POST", D_ + "/bo"); dem(); await lai(); }), { kieu: "nut-xac-nhan" }), nut(`Giữ ${loai}`, bam(async () => { await goi("POST", D_ + "/bo-hua"); await lai(); }), { kieu: "nut-chu" }))),
      d.trang_thai === "bo" && h("div", { class: "hang" }, nut(`Lấy lại ${loai}`, bam(async () => { await goi("POST", D_ + "/lay-lai"); bao(`${laDon ? "Đơn" : "Lịch"} ${d.so} đợi xác nhận lại.`); dem(); await lai(); }), { bt: "thu_lai" })),
      d.hua && !d.xin_huy && h("div", { class: "kh-hua" }, h("p", {}, d.hua.xin ? "Khách xin đổi: " : "Vừa hứa với khách: ", h("strong", {}, d.hua.moi), `. ${laDon ? "Đơn" : "Lịch"} còn ghi ${d.hua.cu}.`), h("div", { class: "hang" }, nut(`Sửa ${loai} theo lời ${d.hua.xin ? "khách" : "hứa"}`, bam(async () => { if (!await suaTheoHua(d)) return sua(d.hua.doi); bao(`Đã sửa ${loai} ${d.so}: ${d.hua.moi}.` + (d.hua.doi.dia_chi && laDon ? " Xem lại phí giao." : "")); await lai(); }), { kieu: "nut-xac-nhan" }), nut("Giữ như cũ", bam(async () => { const r = await goi("POST", D_ + "/bo-hua"); tatLuu = bao(`${laDon ? "Đơn" : "Lịch"} ${d.so} giữ như cũ. ` + (baoKhach?.(r.cau_bao) ? "Đã soạn sẵn câu báo lại khách. Bấm xác nhận luôn thì tin xác nhận cũng nói rõ." : "Nhớ báo lại khách.")); await lai(); }), { kieu: "nut-chu" }))),
      ...(nhap ? [true, false] : []).map((la) => { const ten = (d.xem || []).filter((t) => la === d.mon.some((m) => m.ten === t && m.gia == null && !m.chon)).join(", "); return ten && h("p", { class: "nhac" }, la ? `Bảng giá chưa có ${ten}. Khách có đặt món này, điền giá rồi xác nhận.` : `Zero chưa chắc khách lấy ${ten} hay mới hỏi giá. Đọc lại cuộc chat rồi xác nhận hay bỏ.`); }),
      nhap && thieu.length > 0 && h("p", { class: "nhac" }, "Còn thiếu: " + thieu.join(", ") + (chan ? `. Bấm Sửa, điền ${chan} rồi mới xác nhận được.` : "")), choBao && h("p", { class: "nhac" }, (d.giu ? `Khách còn nghĩ là ${d.giu.nghi}.` : d.bao === "moi" ? "Đã sửa, khách chưa có bản mới." : "Khách chưa được báo.") + (d.chan ? ` Bấm Sửa, điền ${d.chan} rồi mới gửi được.` : "")),
      nhap && d.giu && !d.hua && h("p", { class: "nhac" }, `Khách còn nghĩ là ${d.giu.nghi}. Tin xác nhận sẽ xin lỗi và nói rõ là ${d.giu.that}.`),
      d.soat === "chua" && h("p", { class: "nhac" }, d.soat_khach ? "Zero chưa đọc được tin khách vừa nhắn. Đọc lại xem khách có xin đổi gì không." : `Zero chưa soát được câu vừa gửi. Đọc lại xem có khác ${loai} không.`),
      d.trang_thai !== "bo" && h("div", { class: "hang" }, nhap && [nut("Xác nhận, báo khách", chot(true), { kieu: d.hua || d.xin_huy ? "" : "nut-xac-nhan", disabled: khoa }), nut("Chỉ xác nhận", chot(false), { disabled: khoa })], choBao && nut(d.bao === "moi" ? "Gửi khách bản mới" : "Báo khách", bam(guiBan), { disabled: !!d.chan || soat }), d.trang_thai === "chot" && !d.giao_luc && nut(laDon ? "Đã giao" : "Khách đã tới", giao(true), { bt: "xong" }),
        d.giao_luc ? nut(laDon ? "Chưa giao" : "Khách chưa tới", giao(false), { kieu: "nut-chu" }) : nut("Sửa", () => sua(), { bt: "sua" }), (nhap || d.tu_chot) && nut("Bỏ", bam(async () => { await goi("POST", D_ + "/bo"); dem(); await lai(); }), { kieu: "nut-chu" })),
      soat && !d.hua && h("p", { class: "nho kh-dang", role: "status" }, h("span", { class: "xoay" }), d.soat_khach ? "Khách vừa nhắn, đang xem có xin đổi gì không" : `Đang so câu vừa gửi với ${loai}`)].filter(Boolean)); // nằm dưới hàng nút: dòng này hiện rồi tắt mà nút không nhảy
  }
  function sua(theo) { // theo: điều vừa hứa với khách, điền sẵn vào form
    // Đơn như lúc mở ô sửa. Lưu thì chỉ gửi ô đã đổi: khách nhắn đổi trong lúc này là bot đã ghi vào đơn, gửi cả đơn là đè mất
    const monGon = (ds) => ds.map((m) => ({ ten: m.ten, sl: m.sl, gia: m.gia ?? null, ghi: m.ghi })), nen = { mon: monGon(d.mon), phi: d.phi ?? null, lay: !!d.lay, luc: d.hen || "", ...Object.fromEntries(["ten", "dien_thoai", "dia_chi", "ghi"].map((k) => [k, d[k] || ""])) }, bang = (a, b) => JSON.stringify(a) === JSON.stringify(b);
    const oDs = h("div", { class: "khoi" }), cac = [];
    function themMon(m = { sl: 1, ten: "", gia: null }) {
      const sl = h("input", { type: "text", inputmode: "numeric", value: String(m.sl) }), ten = h("input", { type: "text", maxlength: "120", value: m.ten }), gia = oTien(m.gia), sai = h("p", { class: "kh-sai", role: "alert" });
      const dong = { sl, ten, gia: gia.firstChild, sai, ghi: m.ghi, el: h("div", { class: "kh-mot-mon" }, oNhap("Tên món", ten), oNhap("Số lượng", sl), oNhap("Đơn giá", gia), nutHinh("xoa", "Bỏ món này", () => { cac.splice(cac.indexOf(dong), 1); dong.el.remove(); }), sai) };
      cac.push(dong); oDs.append(dong.el); return dong;
    }
    (theo?.mon || d.mon).forEach((m) => themMon(m)); if (!cac.length && laDon) themMon();
    // Dòng nào chưa đúng thì báo ngay dưới dòng đó, không gửi gì đi
    function doc() {
      const co = cac.filter((x) => x.ten.value.trim() || x.gia.value.trim()); let dau;
      const hong = (x, o, chu) => { x.sai.textContent = chu; o.setAttribute("aria-invalid", "true"); dau ??= o; };
      for (const x of cac) { x.sai.textContent = ""; for (const o of [x.sl, x.ten, x.gia]) o.removeAttribute("aria-invalid"); }
      for (const x of co) {
        if (!x.ten.value.trim()) hong(x, x.ten, "Món này chưa có tên.");
        else if (!/^[1-9]\d{0,5}$/.test(x.sl.value.trim())) hong(x, x.sl, /^-?\d+$/.test(x.sl.value.trim()) ? "Số lượng phải từ 1 trở lên." : "Số lượng viết bằng số, ví dụ 3.");
        else if (Number.isNaN(soTien(x.gia))) hong(x, x.gia, "Đơn giá viết bằng số, ví dụ 85.000.");
        else if (laDon && soTien(x.gia) === null) hong(x, x.gia, "Món này chưa có giá. Gõ giá, ví dụ 25.000. Tặng kèm thì gõ 0.");
      }
      if (laDon && !co.length) { const x = cac[0] || themMon(); hong(x, x.ten, "Đơn cần ít nhất một món. Không bán nữa thì bấm Thôi rồi bấm Bỏ."); }
      saiPhi.textContent = !oLay.checked && Number.isNaN(soTien(phi.firstChild)) ? "Phí giao viết bằng số, ví dụ 20.000. Miễn phí thì gõ 0." : "";
      if (saiPhi.textContent) dau ??= phi.firstChild;
      if (dau) { dau.focus(); throw { loi: "Chưa lưu. Sửa chỗ báo đỏ ở trên rồi bấm Lưu.", cach_sua: null }; }
      return co.map((x) => ({ ten: x.ten.value, sl: Number(x.sl.value), gia: soTien(x.gia), ghi: x.ghi }));
    }
    const phi = oTien(d.phi), saiPhi = h("p", { class: "kh-sai", role: "alert" });
    const oTruong = { ten: "Tên khách", dien_thoai: "Điện thoại", dia_chi: "Địa chỉ", luc: laDon ? "Giao lúc" : "Giờ hẹn", ghi: "Ghi chú" }, o = Object.fromEntries(Object.keys(oTruong).map((k) => [k, h("input", { type: "text", value: theo?.[k] ?? ((k === "luc" ? d.hen : d[k]) || ""), placeholder: k === "luc" ? "Ví dụ: chiều 25/12" : "" })]));
    const oLay = h("input", { type: "checkbox", checked: !!d.lay && !theo?.dia_chi, onchange: () => veLay() }), oPhi = h("div", {}, oNhap("Phí giao", phi, d.phi_bao != null ? `Đã báo khách ${tien(d.phi_bao)}.` : "Miễn phí thì gõ 0. Có địa chỉ giao thì cần ô này mới xác nhận được."), saiPhi), cacO = Object.fromEntries(Object.entries(oTruong).map(([k, t]) => [k, oNhap(t, o[k], k === "ghi" ? "Khách thấy dòng này trong tin xác nhận." : undefined)]));
    const veLay = () => { if (!laDon) return; oPhi.hidden = cacO.dia_chi.hidden = oLay.checked; cacO.luc.firstChild.textContent = oLay.checked ? "Lấy lúc" : "Giao lúc"; };
    veLay();
    const f = bieuMau([oDs, h("div", {}, nut("Thêm món", () => themMon().ten.focus(), { bt: "them" })), laDon && h("label", { class: "o-chon" }, oLay, "Khách tới lấy tại tiệm"), laDon && oPhi, ...Object.values(cacO)].filter(Boolean), "Lưu", async () => {
      const daChot = d.trang_thai === "chot";
      const nay = { mon: monGon(doc()), ...(laDon ? { phi: oLay.checked ? null : soTien(phi.firstChild), lay: oLay.checked } : {}), ...Object.fromEntries(Object.entries(o).map(([k, x]) => [k, x.value])) }, khac = Object.keys(nay).filter((k) => !bang(nay[k], nen[k]));
      const lay_ = (x) => Object.fromEntries(khac.map((k) => [k, x[k]]));
      Object.assign(d, await goi("PATCH", D_, { ...lay_(nay), nen: lay_(nen) }));
      const them = !khac.includes("lay") && [["mon", monGon(d.mon)], ["luc", d.hen || ""], ["dia_chi", d.dia_chi || ""], ["dien_thoai", d.dien_thoai || ""]].some(([k, v]) => !khac.includes(k) && !bang(v, nen[k])); // khách đổi ô khác trong lúc người đang sửa
      xem(); const doi = daChot && d.bao === "moi"; tatLuu = bao(them ? "Đã lưu. Khách cũng vừa đổi đơn trong lúc này, xem lại rồi hãy xác nhận." : "Đã lưu.", doi && !d.chan ? { nutThem: ["Gửi khách bản mới", guiBan] } : {}); await lai(); conTro(`[data-ma="${d.ma}"] > .hang > button:not(:disabled)`);
    }, nut("Thôi", xem));
    f.classList.add("kh-sua-don"); el.replaceChildren(f);
    if (d.chan && laDon && d.mon.length) (cac.find((x) => !x.gia.value) || { gia: phi.firstChild }).gia.focus(); // tới thẳng ô còn thiếu
    else if (laChuot()) f.querySelector("input").focus();
  }
  xem(); el.sua = sua;
  return el;
}

async function veDon(than) {
  const MOT_TRANG = 200; let so = MOT_TRANG, henTim;
  let loc = "nhap", hen, oTrong = null, r = null; const the = new Map(); // the: mã đơn → thẻ đang hiện. r: danh sách nhận lần cuối
  const ds = h("div", { class: "ds-the" }), tim = h("input", { type: "search", placeholder: "Tìm tên khách, số điện thoại, món", "aria-label": "Tìm đơn", oninput: () => { so = MOT_TRANG; clearTimeout(henTim); henTim = setTimeout(() => nap().catch(baoLoi), 250); if (r) ve_(r); } });
  const khung = khungDs({ nhan: "Lọc đơn", tim, nut: null, doi: (ma) => { if (ma === loc) return; loc = ma; so = MOT_TRANG; the.clear(); oTrong = null; ds.replaceChildren(); nap().catch(baoLoi); } });
  const dem = (so) => khung.datLoc([["", "Tất cả", "luoi"], ["nhap", "Đợi xác nhận", "hoi"], ["chot", "Đã xác nhận", "xong"], ["giao", "Đã giao, đã tới", "cua_hang"], ["bo", "Đã bỏ", "xoa"]].map(([ma, ten, bt]) => ({ ma, ten, bt, so: so ? so[ma] : "\u2007" })));
  khung.el.classList.add("kd-gon"); khung.ds.append(ds); than.append(khung.el); dem(); khung.chon(loc);
  async function nap() {
    clearTimeout(hen);
    if (!ds.isConnected) return;
    const cua = loc, chuTim = tim.value.trim(), soXin = so; let moi;
    try { if (!document.hidden || !ds.children.length) moi = await lay("/don-khach?" + new URLSearchParams({ loc: cua, tim: chuTim, so: soXin })); } catch (e) { if (!ds.children.length) throw e; } // mất mạng giữa chừng thì giữ các thẻ đang có, lần sau hỏi lại
    if (cua !== loc || chuTim !== tim.value.trim() || soXin !== so) return;
    clearTimeout(hen); if (moi) { r = { ...moi, tim: thuong(chuTim) }; demHan(); ve_(r); }
    hen = setTimeout(nap, r?.ds.some((d) => d.soat === "dang") ? 1000 : 4000);
  }
  function ve_(r) {
    dem(r.dem);
    // Thẻ nào không đổi thì để yên, form đang gõ dở thì không đụng: đơn mới chỉ chen thêm vào
    const t = thuong(tim.value.trim()), khop = (d) => khopTim([d.ten, d.ten_khach, d.dien_thoai, d.dia_chi, d.ghi, ...(d.mon || []).map((m) => m.ten)].filter(Boolean).join(" "), t);
    const con = r.ds.filter((d) => !t || t === r.tim || khop(d) || the.get(d.ma)?.el.querySelector(".kh-sua-don")).map((d) => { const dau = JSON.stringify(d), co = the.get(d.ma); if (co && (co.dau === dau || co.el.querySelector(".kh-sua-don"))) return co.el; const el = theDon(d, nap); the.set(d.ma, { dau, el }); return el; });
    if (!con.length && t && t !== r.tim) return; // máy chủ đang tìm trong mọi đơn
    if (con.length && r.con) con.push(xemThem);
    if (!con.length) con.push(t ? conTrong("Không có đơn nào khớp ở mục này.", loc && nut("Tìm trong tất cả", () => khung.chon(""))) : oTrong ??= !r.dem[""] ? chuaTungCo(r.quan_ly) : loc === "nhap" ? conTrong("Không có đơn hay lịch nào đang đợi.", nut("Xem đơn đã xác nhận", () => khung.chon("chot"))) : conTrong("Chưa có đơn hay lịch nào ở mục này."));
    for (const el of [...ds.children]) if (!con.includes(el) && !el.querySelector(".kh-sua-don")) el.remove();
    con.forEach((el, i) => { if (ds.children[i] !== el) ds.insertBefore(el, ds.children[i] || null); });
  }
  const xemThem = h("div", { class: "hang giua" }, nut("Xem thêm đơn cũ hơn", bam(async () => { so += MOT_TRANG; await nap(); })));
  // Tiệm chưa từng có đơn nào: nói đơn từ đâu mà ra. Chưa có kênh thì mời nối
  function chuaTungCo(quan) {
    const o = conTrong("Khách chốt món trong tin nhắn là đơn tự hiện ở đây, tiệm chỉ việc xác nhận.");
    if (quan) lay(D + "/kenh").then((k) => k.ds.length || o.append(h("a", { class: "nut nut-xac-nhan", href: "#/khach/kenh" }, bieu("them"), "Nối kênh nhắn tin")), () => {});
    return o;
  }
  const demHan = hanSoat(() => r?.ds || [], () => ve_(r));
  napDon = () => nap().catch(() => {});
  await nap();
}

// ---------- kênh ----------
// Biểu mẫu dán mã, hay quét QR, của một kênh. k: kênh đang nối cần thay mã. xong(k): vừa nối xong. thoi: nút bỏ
function formMa(l, k, xong, thoi) {
  const o = l.o.map((x) => [x, x.kin ? oMatKhau({ autocomplete: "off", required: !x.tuy }) : h("input", { type: "text", autocomplete: "off", required: !x.tuy, value: k?.dien[x.ten] || "", readonly: !!k && l.ma === "web" && x.ten === "ten_mien" })]);
  const chep = nut("Chép hướng dẫn", () => chepChu([`Nối ${l.ten} với Zero`, "", "Lấy các mã:", ...l.cac_buoc.map((x, i) => `${i + 1}. ${x}`), "", "Các mã cần gửi lại: " + l.o.map((x) => x.nhan).join(", ") + ".", "", "Sau khi nối:", ...l.buoc_sau.map((x, i) => `${i + 1}. ${x}`)].join("\n"), chep), { bt: "chep" });
  return h("div", { class: "khoi" }, cacBuoc(l.cac_buoc), l.nang && h("div", {}, chep), l.qr ? khoiQr(xong, thoi) : bieuMau(o.map(([x, i]) => oNhap(x.nhan, i, x.chi)), k ? "Lưu" : "Nối", async () => {
    const m = await goi("POST", D + "/kenh", { loai: l.ma, o: Object.fromEntries(o.map(([x, i]) => [x.ten, (i.matches("input") ? i : i.querySelector("input")).value])), ma: k?.ma || "" }); bao(k ? "Đã lưu." : `Đã nối ${m.ten}.`); await xong(m);
  }, thoi && nut("Thôi", thoi)), !k && l.buoc_sau.length > 0 && h("details", { class: "cong-cu" }, h("summary", {}, bieu("mui_ten", 16), "Sau khi nối còn phải làm"), cacBuoc(l.buoc_sau)));
}

// Mọi cách nối một loại kênh: lời phải đọc trước, nút của hãng nếu có, rồi biểu mẫu. xong(các mã kênh vừa nối)
const phanNoi = (r) => {
  const f = (l, xong, thoi) => {
    const tay = () => formMa(l, null, (k) => xong([k.ma]), l.dang_nhap ? null : thoi);
    return [l.rui_ro && h("div", { class: "bao" }, bieu("canh_bao"), h("p", {}, h("strong", {}, "Đọc trước khi nối. "), l.rui_ro)), l.nang && h("p", { class: "nho" }, l.nang),
      l.nhan !== "hoi" && !r.mo_ra && h("p", { class: "con-nghi" }, bieu("canh_bao", 16), h("span", {}, "Kênh này cần tên miền riêng thì khách mới nhắn tới được. ", h("a", { href: "#/tu-xa" }, "Bật ở Dùng từ xa"), ".")), l.dang_nhap ? noiBangNut(l, { xong, thoi, tay }) : tay()].filter(Boolean);
  };
  f.diaChi = (k, l) => { const b = nut("Chép", () => chepChu(k.dia_chi, b), { bt: "chep" }); return h("div", { class: "nk-chep" }, h("span", { class: "nho" }, "Địa chỉ nhận tin. " + l.dan_dia_chi), h("div", { class: "hang" }, h("code", { class: "dia-chi" }, k.dia_chi), b)); };
  return f;
};

async function veKenh(than, mo) {
  const choBot = location.hash.split("/")[4] || "", duoi = choBot && "/" + choBot; // đi từ dải bước của một bot sang nối kênh thì nối xong giao luôn cho bot đó và về lại trang của nó
  const r = await lay(D + "/kenh"); if (!than.isConnected) return; // đã sang thẻ khác: đừng đặt nút của thẻ này lên đầu trang đó
  const lai = () => { than.replaceChildren(); return veKenh(than).catch(baoLoi); }, loai = Object.fromEntries(r.loai.map((k) => [k.ma, k])), noi = phanNoi(r), ve_ = choBot ? "#/khach/bot/" + choBot : "#/khach/kenh";
  than.classList.toggle("trang-con", !!mo && r.quan_ly);
  if (r.quan_ly && mo) {
    const l = loai[mo], quay = h("a", { class: "nut-chu cg-ve", href: ve_ }, bieu("mui_ten", 14), choBot ? "Về bot" : "Mọi kênh");
    const xong = async (ds) => { if (choBot) for (const m of ds) await goi("PATCH", `${D}/kenh/${m}`, { bot: decodeURIComponent(choBot) }); location.hash = ve_; };
    return than.append(quay, h("section", { class: "the-kinh khoi" }, l ? [h("div", { class: "tb-ten" }, hinhKenh(l), h("h1", { tabindex: "-1" }, "Nối " + l.ten)), ...noi(l, xong, () => { location.hash = ve_; })] : [h("h1", {}, "Khách nhắn vào đâu?"), luoiKenh(r.loai.filter((x) => !x.ngung), (x) => "#/khach/kenh/" + x.ma + duoi)]));
  }
  const ds = h("div", { class: "ds-the kh-luoi" }, r.ds.map((k) => theKenh(k, loai[k.loai], r, lai))), nutTao = r.quan_ly && h("a", { class: "nut nut-xac-nhan", href: "#/khach/tao" }, bieu("them"), "Nối kênh khách");
  if (r.ds.length) than.append(dauDs(`${r.ds.length} kênh đã nối`, ds, "Tìm kênh", nutTao), ds); else if (r.quan_ly) than.append(hangDau(h("p", { class: "nho" }, "Chưa nối kênh nào. Dễ nhất là Zalo Bot hoặc Telegram, bấm vào là có từng bước."), nutTao)); else return than.append(conTrong("Chưa nối kênh nào. Nhờ Chủ hay Quản lý nối giúp, nối xong tin khách hiện ở Hộp thư."));
  if (r.quan_ly) { daiDo(than); than.append(h("section", { class: "khoi", "aria-label": "Nối thêm kênh" }, h("h2", { class: "nk-tieu" }, r.ds.length ? "Nối thêm" : "Nối được những nơi này"), luoiKenh(r.loai.filter((x) => !x.ngung), (x) => "#/khach/kenh/" + x.ma))); }
  const cho = h("input", { type: "number", min: "1", max: "1440", value: String(r.cho_phut), onchange: async () => { try { await goi("PATCH", D + "/dat", { cho_phut: Number(cho.value) }); bao("Đã lưu."); } catch (e) { baoLoi(e); } }, disabled: !r.quan_ly });
  if (r.ds.length) than.append(h("section", { class: "the-kinh kh-hen" }, oNhap("Khách đợi quá bao nhiêu phút thì báo", cho, "Báo Quản lý ở chuông và Telegram. Quá hai giờ thì báo lần nữa.")));
}

function khoiQr(lai, dong) {
  const el = h("div", { class: "khoi" }), dongY = h("input", { type: "checkbox", required: true, "data-loi": "Đọc rồi tích vào ô này trước." }); let hen, lan = 0;
  const dung = () => { lan++; clearTimeout(hen); };
  const boMa = () => { dung(); goi("DELETE", D + "/zalo/qr").catch(() => {}); if (dong) dong(); else el.replaceChildren(...dau); };
  const mo = bam(async () => {
    if (!dongY.reportValidity()) return;
    dung(); const nay = lan;
    await goi("POST", D + "/zalo/qr");
    const nutThoi = nut("Thôi", boMa), con = h("p", { class: "nho" }); let ma = "";
    const hongAnh = () => { dung(); const loi = khoiLoi({ loi: "Có mã rồi nhưng trang không vẽ được ảnh mã.", cach_sua: "Lấy mã mới, hoặc mở mã ở cửa sổ khác rồi quét ở đó." }, mo, "Lấy mã mới");
      loi.querySelector(".hang").append(h("a", { class: "nut", href: `/api/khach/zalo/qr.png?bo_nao=${encodeURIComponent(phien.boNao)}`, target: "_blank", rel: "noopener" }, "Mở mã ở cửa sổ khác")); el.replaceChildren(loi, h("div", {}, nutThoi)); };
    // Khung vuông có sẵn chỗ, câu bảo quét chỉ hiện khi ảnh đã vẽ xong
    const veMa = (src) => {
      const chu = h("p", { role: "status" }, h("span", { class: "xoay" }), "Đang vẽ mã"), anh = h("img", { alt: "Mã QR đăng nhập Zalo", src, onerror: hongAnh, onload: () => { if (!anh.naturalWidth) return hongAnh(); chu.replaceChildren("Mở Zalo trên điện thoại bằng nick phụ, quét mã này."); con.scrollIntoView({ block: "nearest" }); } });
      el.replaceChildren(h("div", { class: "kh-qr" }, anh), chu, con, h("div", {}, nutThoi));
    };
    el.replaceChildren(h("p", { role: "status" }, h("span", { class: "xoay" }), "Đang mở chương trình nối Zalo, lần đầu có thể mất vài phút."), h("div", {}, nutThoi));
    const nhin = async () => {
      if (!el.isConnected) return goi("DELETE", D + "/zalo/qr").catch(() => {});
      const x = await lay(D + "/zalo/qr").catch(() => null);
      if (nay !== lan) return;
      if (x?.trang_thai === "xong") { bao("Đã nối Zalo."); return lai({ ma: x.kenh }); }
      if (x?.trang_thai === "loi") return el.replaceChildren(khoiLoi({ loi: x.loi }, mo, "Lấy mã mới"));
      if (x?.qr && x.qr !== ma) veMa(ma = x.qr);
      if (nay !== lan) return;
      if (x?.qr) con.textContent = `Mã còn dùng được ${x.con} giây.`;
      hen = setTimeout(nhin, 1500);
    };
    await nhin();
  });
  el.append(h("label", { class: "o-chon" }, dongY, "Tôi đã đọc và chấp nhận nick này có thể bị khoá"), h("div", { class: "hang" }, nut("Hiện mã QR", mo, { kieu: "nut-xac-nhan" }), dong && nut("Thôi", dong)));
  const dau = [...el.childNodes];
  lay(D + "/zalo/may").then((x) => x.loi && !lan && el.prepend(khoiLoi(x)), () => {}); // thiếu Node.js thì biết trước khi bấm
  return el;
}

// Kênh Zero đã ngừng: chỉ còn để đọc cuộc cũ, nói rõ và cho gỡ đi
function theNgung(k, l, D_, r, lai) {
  return h("section", { class: "the-kinh khoi" }, h("div", { class: "ud-dau" }, h("h3", {}, k.ten), h("span", { class: "huy" }, "Đã ngừng")), h("p", { class: "nho" }, l.nang),
    r.quan_ly && h("div", { class: "hang" }, nut("Gỡ kênh này", () => hoiXoa(`Gỡ ${k.ten}?`, "Cuộc cũ với khách vẫn còn ở Hộp thư.", "Gỡ", async () => { await goi("DELETE", D_); await lai(); }), { kieu: "nut-chu" })));
}

function theKenh(k, l, r, lai) {
  const D_ = `${D}/kenh/${k.ma}`, nhung = `<script src="${k.goc}/s/khung/${k.ngoai}/nhung.js" async></` + "script>", oDuoi = h("div", { class: "khoi" });
  if (l.ngung) return theNgung(k, l, D_, r, lai);
  const [tt, mau] = !k.co_khoa ? ["Chưa có mã", "loi"] : !k.bat ? ["Đang tắt", ""] : k.trang_thai === "loi" ? ["Hỏng", "loi"] : k.trang_thai === "mang" ? ["Mất mạng, đang thử lại", "cho"] : !k.ngoai_duoc || k.thieu.includes("bi_mat_oa") ? ["Chưa nhận được tin", "cho"] : k.tin_luc || l.nhan === "hoi" ? ["Đang nhận tin", "tot"] : ["Chưa có tin nào", "cho"];
  const bot = r.bot.find((b) => b.ma === k.bot), giao = async (ma) => { await goi("PATCH", D_, { bot: ma }); bao(ma ? `${r.bot.find((b) => b.ma === ma).ten} trực ở ${k.ten}.` : "Kênh này chưa có bot trực."); await lai(); };
  const duoi = (...con) => { oDuoi.replaceChildren(...con); oDuoi.querySelector("input, select")?.focus(); }, dongDuoi = () => oDuoi.replaceChildren();
  const kiem = () => duoi(...[k.dia_chi && k.ngoai_duoc && k.loai !== "messenger" && phanNoi(r).diaChi(k, l), bangKiem(k, { quan: r.quan_ly, dien: () => duoi(formDien(k, l, lai)) })].filter(Boolean));
  const doiBot = () => { const c = chonO([["", "Không có bot"], ...r.bot.map((b) => [b.ma, b.ten])], k.bot); duoi(bieuMau([oNhap("Bot trực", c)], "Lưu", () => giao(c.value), nut("Thôi", dongDuoi))); };
  const thayMa = () => duoi(h("h3", {}, k.loai === "web" ? "Sửa câu chào" : "Dán mã mới"), formMa(l, k, lai, dongDuoi)), noiLai = () => duoi(noiBangNut(l, { xong: lai, thoi: dongDuoi, tay: () => formMa(l, k, lai) }));
  const chep = (chu, xong) => async () => { const b = h("button"); await chepChu(chu, b); bao(xong); };
  const them = r.quan_ly && thucDon("Việc với " + k.ten, "ba_cham", () => [k.loai !== "zalo" && ["xong", "Kiểm tra kết nối", kiem], r.bot.length > 0 && ["bot", bot ? "Đổi bot trực" : "Giao cho bot", doiBot], k.loai === "web" && ["website", "Xem thử khung chat", () => open(`/s/khung/${k.ngoai}`, "_blank", "noopener")],
    k.loai === "web" && k.ngoai_duoc && ["chep", "Chép đoạn mã", chep(nhung, "Đã chép. Dán vào trước chữ </body> của website.")], k.dia_chi && k.ngoai_duoc && ["chep", "Chép địa chỉ nhận tin", chep(k.dia_chi, "Đã chép. " + l.dan_dia_chi)],
    l.dang_nhap ? ["thu_lai", l.dang_nhap === "zalo" ? "Cấp quyền lại" : "Đăng nhập lại", noiLai] : [k.loai === "web" ? "sua" : "thu_lai", l.qr ? "Quét lại mã" : k.loai === "web" ? "Sửa câu chào" : "Thay mã", thayMa],
    ["xoa", "Gỡ kênh", () => hoiXoa("Gỡ " + k.ten, "Zero quên mã và thôi nhận tin từ đây. Các cuộc chat cũ được cất đi, nối lại đúng tài khoản này thì hiện lại.", "Gỡ kênh", async () => { await goi("DELETE", D_); await lai(); }), true]]);
  const nhac = k.loi ? [`${k.loi} ${k.cach_sua}`, nut("Kiểm tra kết nối", kiem)] : !k.ngoai_duoc ? [k.loai === "web" ? "Khách chưa thấy khung chat vì Zero chưa có tên miền riêng." : "Zero chưa có tên miền riêng nên khách chưa nhắn tới được.", h("a", { class: "nut", href: "#/tu-xa" }, "Bật tên miền")] : k.thieu.includes("bi_mat_oa") ? ["Còn thiếu OA Secret Key và địa chỉ nhận tin.", nut("Làm nốt", kiem)] : !k.tin_luc && l.nhan === "goi" ? ["Nhờ một nick khác nhắn thử. Tin không về thì kiểm tra kết nối.", nut("Kiểm tra kết nối", kiem)] : null;
  return h("article", { class: "the-kinh ung-dung" + (k.bat ? "" : " tat") }, h("div", { class: "nk-kenh" }, hinhKenh(l), h("div", { class: "nk-than" }, h("div", { class: "ud-ten" }, h("h2", {}, k.ten), h("span", { class: "huy " + mau }, tt)), h("p", { class: "nho" }, `${l.ten}${k.tin_luc ? `, tin gần nhất ${ngayGio(k.tin_luc)}` : ""}. `,
      bot ? h("a", { href: "#/khach/bot/" + bot.ma }, `${bot.ten} trực${bot.che_do === "tat" ? ", đang tắt" : ""}`) : "Chưa có bot trực.")),
    r.quan_ly && congTac(k.bat, "Nhận tin từ " + k.ten, async (bat) => { await goi("PATCH", D_, { bat }); await lai(); }), them),
  k.bat && nhac && h("div", { class: "con-nghi nk-nhac" }, bieu("canh_bao", 16), h("p", {}, nhac[0]), r.quan_ly && nhac[1]),
  !bot && r.quan_ly && h("div", { class: "hang" }, r.bot.slice(0, 2).map((b) => nut(`Giao cho ${b.ten}`, bam(() => giao(b.ma)), { bt: "bot" })), !r.bot.length && nut("Soạn sẵn cho kênh này", bam(async () => { await goi("PUT", "/tao-chatbot", { kenh: k.ma }); location.hash = "#/khach/tao"; }), { bt: "bot" })), oDuoi);
}

// ---------- số liệu ----------
async function veSoLieu(than) {
  const o = h("div", { class: "ds-the" }), chon = h("div", { class: "chon-tong", role: "radiogroup", "aria-label": "Kỳ" }, [[7, "7 ngày"], [30, "30 ngày"], [90, "90 ngày"]].map(([n, t]) => h("label", {}, h("input", { type: "radio", name: "ky-khach", checked: n === 7, onchange: () => nap(n).catch(baoLoi) }), h("span", {}, t))));
  than.append(chon, o);
  const giay = (s) => (s == null ? "chưa có" : s < 90 ? `${s} giây` : s < 5400 ? `${Math.round(s / 60)} phút` : `${viet(s / 3600)} giờ`);
  async function nap(n) {
    const r = await lay(`${D}/thong-ke?ngay=${n}`), max = Math.max(1, ...r.ngay.map((x) => x.n)), buoc = Math.ceil(r.ngay.length / 10), bang = (ten, cap) => cap.length > 0 && h("section", { class: "the-kinh" }, h("h2", {}, ten), h("ul", { class: "ds-nguoi" }, cap.sort((a, b) => b[1] - a[1]).map(([k, v]) => h("li", {}, h("span", {}, k), h("strong", {}, v)))));
    const ky = { ky: `${n} ngày trước` };
    o.replaceChildren(...[h("p", { class: "so-ket" }, `${n} ngày qua có ${r.cuoc} khách nhắn, ${n} ngày trước đó ${r.truoc.cuoc}.`, r.doi_giay != null && ` Khách đợi chừng ${giay(r.doi_giay)}.`), cacSo([{ ten: "Khách nhắn", so: r.cuoc, dv: "khách", voi: voiTruoc(r.cuoc, r.truoc.cuoc, { cao: true, ...ky }) }, { ten: "Thường phải đợi", so: giay(r.doi_giay), voi: voiTruoc(r.doi_giay, r.truoc.doi_giay, { cao: false, viet: giay, ...ky }) },
      r.don && { ten: "Đơn đã xác nhận", so: r.don.chot, dv: "đơn" }, r.don?.tien > 0 && { ten: "Tiền đơn", so: tien(r.don.tien) }, { ten: "Tin của khách", so: r.tin.khach, voi: voiTruoc(r.tin.khach, r.truoc.tin.khach, { cao: true, ...ky }), giai: `Tiệm trả lời ${r.tin.bot + r.tin.nguoi}` }]),
      h("section", { class: "the-kinh" }, h("h2", {}, "Tin của khách mỗi ngày"), h("figure", { class: "bieu-do kh-bd" + (r.ngay.length > 31 ? " day" : "") }, h("ol", {}, r.ngay.map((x, i) => h("li", { class: i === r.ngay.length - 1 ? "nay" : null, title: `${x.ngay.slice(8)}/${x.ngay.slice(5, 7)}: ${x.n} tin` }, r.ngay.length <= 10 && h("span", { class: "bd-so" }, x.n), h("span", { class: "bd-cot", style: `height:${Math.max(2, (x.n / max) * 120)}px;--i:${i}` }), h("span", { class: "bd-ngay" }, i === r.ngay.length - 1 && r.ngay.length <= 10 ? "Hôm nay" : i % buoc === 0 ? `${x.ngay.slice(8)}/${x.ngay.slice(5, 7)}` : "\u00a0")))))),
      bang("Vì sao phải tự xem kỹ", Object.entries(r.goi || {})), bang("Khách theo kênh", Object.entries(r.kenh).map(([k, v]) => [TEN_KENH[k], v])), r.bot?.giay && h("p", { class: "nho" }, `Bot soạn một câu mất chừng ${viet(r.bot.giay)} giây. Tiền AI trong kỳ: ${r.bot.tien > 0 && r.bot.tien < 0.01 ? "dưới 0,01" : viet(r.bot.tien, 2)} đô.`)].filter(Boolean));
  }
  await nap(7);
}

// Các thẻ khai thêm ở đây để ô tìm nhanh (Ctrl K) ra được; hàng thẻ thì trang này tự vẽ. Thẻ Cách trả lời khai ở bot_khach.js
const THE_TIM = [["", "Hộp thư", "email", "tin nhắn khách chat inbox trả lời"], ["don", "Đơn và lịch", "viec", "đơn hàng đặt hàng xác nhận lịch hẹn khách"], ["kenh", "Kênh", "lien_ket", "nối telegram zalo oa messenger facebook fanpage instagram whatsapp website nhắn tin"], ["so-lieu", "Số liệu", "do_luong", "thống kê khách nhắn bao nhiêu"], ["tao", "Nối kênh khách", "bot", "tạo chatbot lập bot trực fanpage zalo oa messenger soạn sẵn câu trả lời"]];
export const trang = [...THE_TIM.map(([m, ten, bt, tu], i) => ({ ma: "khach/" + m, nhu: "khach" + (m && "/" + m), ten, bt, tu, trong: "khach", thu: i })), { ma: "khach", bt: "khach", nhom: "lam", thu: 5, rong: true, tuThe: true, ve }];
