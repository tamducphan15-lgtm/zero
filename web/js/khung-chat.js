// Khung trò chuyện: mở một cuộc, gửi, theo luồng, nối lại, giữ chỗ đang đọc.
import { h, boSau, bieu, nut, nutHinh, NET, khoiLoi, bao, baoLoi, datTieuDe, hop } from "./dom.js";
import { goi, goiMotLan, maTu, lay, phien, LoiGoi, tenTep } from "./goi.js";
import { theoLuong } from "./luong.js";
import { veTinNguoi, taoTinZero, matDau } from "./tin.js";
import { taoSoan } from "./soan.js";
import { goiYDau, loiChao } from "./goi-y.js";
import { veVao } from "./markdown.js";
import { gop } from "./mang.js";
import { itDong, RA, TRUOT } from "./dong-nghi.js";
import { thucDon } from "./tep/xem.js";
import { matTrung } from "./linh-vat/mat.js";
import { CAU_VIET_TIEP, ghep } from "./viet-tiep.js";
import { baoLuon } from "./quyen-ung-dung.js";
import { anh } from "./xung-ho.js";
import { toiCau } from "./toi-cau.js";

const phongLoi = Promise.race([Promise.all([400, 600].map((d) => document.fonts.load(`${d} 16px "Source Serif 4"`, "aạưđ"))), new Promise((r) => setTimeout(r, 800))]).catch(() => {}); // phông của lời Zero về rồi mới bày câu trả lời, không thì chữ xuống dòng lại và cả màn xô
NET.mui_xuong = "m6 9 6 6 6-6";
const KHUC = 24, MUC_LUC_TU = 4; // vẽ sẵn chừng này tin cuối, cuộn lên thì vẽ thêm từng khúc; từ chừng này câu hỏi thì có mục lục

// ds: {lamMoi(), datTen(ma, ten), dangChay(ma, bool), cua(chuyen gia), viec() thực đơn của cuộc đang mở, trống ở trang Code: tên phiên đã nằm trên đầu trang đó}; diToi(ma): đổi địa chỉ khi vừa tạo cuộc mới
export function taoKhungChat(ds, diToi) {
  let ma = null, dangXem = null, bam = true, cuoi = 0, luot = null, dsCho = [], dau = null, tuMinh = false, voi = null, phong = null, duAn = null; // duAn: dự án của cuộc này; phong: team đang mở, vài người có thể trả lời cùng lúc; voi: chuyên gia của cuộc này, trống là Zero; dau: dấu của cuộc lúc vừa đọc; tuMinh: chính trang này vừa làm nó đổi; luot: đang chạy; dsCho: đã gửi, đợi tới lượt
  let sapMo = null, lanMo = 0; // sapMo: cuộc mới của chuyên gia hay dự án đang hỏi máy chủ là của ai; câu gửi sớm phải đợi, không thì rơi ra ngoài dự án
  let ds_ = [], gon = null, dauVe = 0, theTheo = new Map(), cauCuoi = new Map(); // ds_: mọi tin của cuộc; dauVe: tin đầu tiên đã vẽ ra trang
  const nhoCuoc = new Map(), GIU_CUOC = 8; // các cuộc vừa rời đi, giữ nguyên thứ đã vẽ để quay lại là thấy ngay
  let cuaToi = true; // cuộc của chính mình, không phải của người khác trong dự án
  let banGoc = null; // cuộc đang mở như máy chủ vừa trả, để biết có gì đổi không
  const cung = new Set(); // các câu đang chạy ở đây, ngoài team thì chỉ một
  const dangLam = () => [...cung].filter((v) => !v.dangSoat); // câu đã viết xong, chỉ còn soát, thì không giữ câu kế lại
  const trong = h("div", { class: "cot" }), bao_ = h("div", { class: "cot" });
  const dem = h("div", { class: "dem-doc", "aria-hidden": "true" }), cuon = h("div", { class: "cuon", tabindex: "-1" }, trong, dem), noi = h("p", { class: "an-mat", role: "status", "aria-live": "polite" });
  const nutXuong = nutHinh("xuong", "Xuống cuối", () => { ghim = null; yen = false; bam = true; theo(); }, { class: "nut-xuong", hidden: true });
  const phu = h("div", { class: "phu-tha", hidden: true }, bieu("ghim", 28), "Thả tệp vào đây để gửi cho Zero");
  const soan = taoSoan({ gui, noiDuoc: () => !phong && dangLam().length > 0, loiMoi: () => (el.classList.contains("man-chao") ? `Hôm nay Zero giúp gì cho ${anh()}?` : ""), dung: () => (dangLam().length ? dangLam() : [...cung]).forEach((v) => goi("POST", `/tin/${v.tin.ma}/dung`).catch((e) => { baoLoi(e); soan.chay(true); })) });
  const oVoi = h("div", { class: "dau-cuoc", hidden: true }), oTen = h("div", { class: "dau-ten-cuoc", hidden: true }), oDau = h("div", { class: "dau-tin", hidden: true }), oChia = h("div", { class: "dau-chia", hidden: true }), oTenNho = h("div", { class: "ten-nho" }), dauCot = h("div", { class: "dau-cot" }, oVoi, oTen, oDau, oChia), canh = h("div", { class: "canh-tren" });
  const nutTrich = nut("Hỏi về đoạn này", () => { const c = getSelection().toString().trim(); getSelection().removeAllRanges(); nutTrich.hidden = true; if (c) soan.trich(c.slice(0, 6000)); }, { bt: "trich_doan", kieu: "nut-trich", hidden: true, onpointerdown: (e) => e.preventDefault() });
  const duoi = h("div", { class: "duoi-soan" });
  const el = h("section", { class: "chat", "aria-label": "Trò chuyện" }, dauCot, cuon, nutTrich, h("div", { class: "neo-xuong" }, nutXuong), bao_, soan.el, duoi, phu, noi);
  let ghim = null; // câu vừa gửi, nằm yên ở đầu màn trong lúc câu trả lời dài thêm phía dưới
  const veDuoiChao = () => goiYDau(phien, (chu, kemTep) => (kemTep ? soan.kemTep(chu) : soan.dien(chu))).then((e) => { if (el.classList.contains("man-chao")) duoi.replaceChildren(...e); });
  const manChao = (co) => { el.classList.toggle("man-chao", co); duoi.replaceChildren(); soan.veLoiMoi(); }; // cuộc mới với Zero: lời chào và ô soạn nằm giữa màn, câu mẫu ngay dưới; gửi câu đầu là ô soạn về đáy

  const vo = h("div", { class: "chat-vo" }, el, h("aside", { class: "ngan-xem", "aria-label": "Tệp đang xem", hidden: true })); // mảng tệp vẽ vào ngăn bên cạnh

  // ---------- cuộn: gửi xong thì câu hỏi lên đầu màn rồi màn đứng yên, chữ dài thêm phía dưới. Bấm "Xuống cuối" hay tự cuộn tới đáy thì mới theo chữ mới ----------
  const CHO_VIET = 160; // "Viết tiếp": dưới chữ cuối còn chừng này thì khỏi cuộn
  const HO = 16; // khoảng trên câu đang ghim
  let lech = 0; // ghim một chỗ ở giữa câu trả lời dài thì đây là khoảng từ đầu câu tới chỗ đó
  let dem0 = 18; // đệm trên của khung cuộn
  const conLai = () => dem0 + trong.offsetHeight - cuon.scrollTop - cuon.clientHeight; // chữ thật còn bao nhiêu ở dưới mép, không kể khoảng đệm
  const cachDinh = (e) => { let y = 0; for (let x = e; x && x !== trong; x = x.offsetParent) y += x.offsetTop; return y; };
  const choGhim = () => dem0 + cachDinh(ghim) + lech - HO; // theo bố cục, không theo mắt: lúc đang trượt vẫn đúng
  const veDem = () => { const c = ghim?.isConnected ? Math.max(0, Math.ceil(choGhim() + cuon.clientHeight - dem0 - trong.offsetHeight)) : 0; if (dem.offsetHeight !== c) dem.style.height = c + "px"; };
  const hienXuong = () => { nutXuong.hidden = bam || conLai() < 80; nutXuong.classList.toggle("con-chu", cung.size > 0); };
  // Về đáy. Có thẻ đang đợi mà cao hơn màn thì dừng ở đầu thẻ: đáy là hàng nút, đầu mới là điều phải đọc trước
  const dauThe = () => { const the = cuon.querySelector(".the-hoi"); return the && the !== daDoc ? cuon.scrollTop + the.getBoundingClientRect().top - cuon.getBoundingClientRect().top - 64 : Infinity; };
  let daDoc = null; // thẻ mà người dùng đã tự cuộn tới: từ đó nó đứng yên, chỗ đọc và chữ đang gõ là của họ
  const veCuoi = () => { cuon.scrollTop = Math.min(cuon.scrollHeight, dauThe()); cuoi = cuon.scrollTop; nutXuong.hidden = true; };
  let yen = false; // người chưa tự cuộn kể từ lúc ghim: thứ gì phía trên cao thêm thì câu ghim vẫn ở đúng chỗ
  const veGhim = () => { cuon.scrollTop = choGhim(); cuoi = cuon.scrollTop; };
  const theo = () => { if (!cuon.clientHeight) return; /* đang ở trang khác: giữ chỗ cuộn */ veDem(); if (daDoc?.isConnected) hienXuong(); else if (bam) veCuoi(); else { if (yen && ghim?.isConnected) veGhim(); hienXuong(); } };
  function ghimVao(e, truot = true, giua = 0) { // đưa e lên đầu màn: cuộn tới nơi ngay, mắt thì thấy cả cuộc trượt lên
    ghim = e; lech = giua; bam = false; yen = true;
    const truoc = e.getBoundingClientRect().top;
    veDem(); veGhim(); hienXuong();
    const d = Math.min(truoc - e.getBoundingClientRect().top, cuon.clientHeight);
    if (truot && !itDong.matches && Math.abs(d) > 2) trong.animate([{ transform: `translateY(${d}px)` }, { transform: "none" }], { duration: 280, easing: TRUOT });
  }
  let henDoc;
  cuon.addEventListener("scroll", () => {
    if (Math.abs(cuon.scrollTop - cuoi) > 2) { yen = false; daDoc = cuon.querySelector(".the-hoi"); }
    const len = cuon.scrollTop < cuoi - 2;
    if (len) { nutXuong.classList.add("dang-doc"); clearTimeout(henDoc); henDoc = setTimeout(() => nutXuong.classList.remove("dang-doc"), 700); } else if (cuon.scrollTop > cuoi + 2) nutXuong.classList.remove("dang-doc");
    if (len) bam = false;
    else if (cuon.scrollTop > cuoi + 1 && conLai() < 24 && !dem.offsetHeight) bam = true;
    cuoi = cuon.scrollTop;
    hienXuong(); nhoCho();
  }, { passive: true });
  cuon.addEventListener("click", (e) => { if (e.target.closest("summary")) { bam = false; yen = false; } }, true); // mở xem một bước: đừng kéo nó đi
  // Khung rộng hẹp đổi (mở tệp bên cạnh, xoay máy) thì chữ xuống dòng lại: giữ đúng câu đang đọc ở đúng chỗ của nó
  let moc = null, rongCu = 0;
  const nhoCho = () => { const dau = cuon.getBoundingClientRect().top, day = dau + cuon.clientHeight; moc = null; for (const t of trong.children) { const r = t.getBoundingClientRect(); if (r.bottom <= dau + 8) continue; if (r.top > day) break; const con = [...t.querySelectorAll(":scope > .van-ban > *")].find((k) => k.getBoundingClientRect().bottom > dau + 8), e = con || t; moc = [e, e.getBoundingClientRect().top - dau]; break; } };
  new ResizeObserver(theo).observe(trong);
  new ResizeObserver(() => {
    if (!cuon.clientWidth) return;
    const doi = rongCu && rongCu !== cuon.clientWidth && !bam && !(yen && ghim) && moc?.[0].isConnected; rongCu = cuon.clientWidth;
    dem0 = parseFloat(getComputedStyle(cuon).paddingTop); veDem();
    if (doi) { cuon.scrollTop += moc[0].getBoundingClientRect().top - cuon.getBoundingClientRect().top - moc[1]; cuoi = cuon.scrollTop; hienXuong(); } else theo();
  }).observe(cuon);

  trong.addEventListener("gui-cau", (e) => gui(e.detail.cau, []).catch(e.detail.hong)); // biểu mẫu trong câu trả lời

  // ---------- cuộc dài: chỉ vẽ khúc cuối, cuộn lên tới đâu vẽ tới đó ----------
  const dapDau = (cau) => ds_.find((t) => t.vai === "zero" && t.tra_loi_cho === cau.ma && !(t.trang_thai === "loi" && t.da_lai));
  // Câu z viết tiếp câu nào đang dở ngay trước nó. Có thì cả hai vẽ thành một bài liền, tin "Viết tiếp" ở giữa không hiện
  function dangDo(z) {
    const i = phong ? -1 : ds_.findIndex((t) => t.ma === z.tra_loi_cho), cu = ds_[i - 1];
    if (i < 1 || ds_[i].chu !== CAU_VIET_TIEP || cu.vai !== "zero" || !cu.chu || cu.trang_thai !== "dung" && !cu.cat_cut || (dapDau(ds_[i]) ?? z) !== z) return null;
    const t = dangDo(cu); if (!t) return cu;
    const gop2 = (a, b) => [...(a || []), ...(b || [])];
    return { chu: ghep(t.chu, cu.chu), buoc: gop2(t.buoc, cu.buoc), tep_da_doi: gop2(t.tep_da_doi || t.mang?.tep, cu.tep_da_doi || cu.mang?.tep), nghi: { y: gop2(t.nghi?.y, cu.nghi?.y), ms: (t.nghi?.ms || 0) + (cu.nghi?.ms || 0) } };
  }
  const daGop = (t) => { const cau = t.vai === "nguoi" ? t : ds_[ds_.indexOf(t) + 1], z = cau?.vai === "nguoi" && cau.chu === CAU_VIET_TIEP && dapDau(cau); return !!z && !!dangDo(z); };
  function veTin(t) {
    const duoi = gon?.sau === t.ma ? [veGon()] : [];
    if (daGop(t)) return duoi;
    if (t.vai === "nguoi") { const e = veTinNguoi(t, viec); e.dataset.ma = t.ma; return [e, ...duoi]; }
    const v = taoTinZero(t, theTheo.get(t.ma) || [], viec, dangDo(t)); v.el.dataset.ma = t.ma;
    if (t.trang_thai === "dang") chay.push(v);
    return [t.da_lai && t.trang_thai === "xong" ? banTruoc(v.el, t) : v.el, ...duoi];
  }
  // Chỗ cuộc đã nén bằng /gon: tin phía trên vẫn xem được, Zero thì đọc bản nén
  function veGon() {
    const than = h("div", { class: "van-ban" });
    veVao(than, gon.chu);
    const bo = nut("Bỏ bản nén", async () => { try { await goi("DELETE", `/hoi-thoai/${ma}/gon`); mo(ma, { giu: true }); } catch (e) { baoLoi(e); } }, { kieu: "nut-chu" });
    return h("details", { class: "vach-gon" }, h("summary", {}, bieu("cat", 15), "Từ đây trở lên Zero nhớ bằng bản nén", bieu("mui_ten", 14)), than, bo);
  }
  let chay = [];
  function veTu(i) { // vẽ thêm các tin từ thứ i, đứng yên chỗ đang xem
    if (i >= dauVe) return;
    const cao = cuon.scrollHeight, cho = cuon.scrollTop, khuc = ds_.slice(i, dauVe).flatMap(veTin);
    dauVe = i; canh.after(...khuc); canh.hidden = i === 0;
    if (!bam) cuon.scrollTop = cuoi = cho + cuon.scrollHeight - cao;
  }
  new IntersectionObserver((v) => { if (v.at(-1).isIntersecting && dauVe > 0 && canh.isConnected) { veTu(Math.max(0, dauVe - KHUC / 2)); } }, { root: cuon, rootMargin: "1200px 0px 0px 0px" }).observe(canh);
  function toiTin(m, nhay = true, chu = "") { // chu: chữ đã tìm, có thì tới đúng câu mang chữ đó trong tin
    const i = ds_.findIndex((t) => t.ma === m);
    if (i < 0) return false;
    veTu(Math.max(0, i - 4));
    const e = [...trong.children].find((x) => x.dataset.ma && ds_.findIndex((t) => t.ma === x.dataset.ma) >= i); // tin đã nối vào bài sau thì tới bài đó
    bam = false; e.scrollIntoView({ block: "start" }); if (chu && toiCau(e, chu, cuon)) nhay = false; cuoi = cuon.scrollTop;
    if (nhay) { e.classList.remove("chi-vao"); void e.offsetWidth; e.classList.add("chi-vao"); }
    return true;
  }

  // ---------- thanh ghim và mục lục ----------
  const gonChu = (chu) => chu.replace(/```[\s\S]*?```/g, " ").replace(/[*_#>`|]|\[(?=[^\]]*\]\()|\]\([^)]*\)/g, "").replace(/\s+/g, " ").trim();
  function veDau() {
    const ghim = ds_.filter((t) => t.ghim), hoi = ds_.filter((t) => t.vai === "nguoi" && t.chu && !daGop(t)), huong = ds_.findLast((t) => t.mang?.dich), dich = huong?.mang.dich;
    const conHuong = dich && dich.trang_thai !== "dat";
    oDau.hidden = !ghim.length && !conHuong && hoi.length < MUC_LUC_TU;
    if (oDau.hidden) return;
    const bang = (ten, bt, ds) => nut(ten, (e) => {
      const m = h("div", { class: "bang-muc", popover: "auto", "aria-label": ten }, ds().map((t) => h("button", { type: "button", onclick: () => { m.hidePopover(); toiTin(t.ma); } }, gonChu(t.chu).slice(0, 160) || "(tệp gửi kèm)")));
      m.addEventListener("toggle", (x) => { if (x.newState === "closed") boSau(m); });
      const b = e.currentTarget.getBoundingClientRect(); document.body.append(m); m.showPopover();
      m.style.top = b.bottom + 4 + "px"; m.style.left = Math.max(8, Math.min(b.left, innerWidth - m.offsetWidth - 8)) + "px";
      const dau = cuon.getBoundingClientRect().top, dang = [...trong.children].filter((x) => x.dataset.ma && x.getBoundingClientRect().top < dau + 80).map((x) => x.dataset.ma), i = ds().findLastIndex((t) => dang.includes(t.ma));
      const muc = m.children[Math.max(0, i)]; muc.setAttribute("aria-current", "true"); muc.scrollIntoView({ block: "center" });
    }, { bt, kieu: "nut-chu" });
    const cuoiGhim = ghim.at(-1);
    oDau.replaceChildren(...[conHuong && h("button", { type: "button", class: "ghim-dong", onclick: () => toiTin(huong.ma), title: "Tới mục tiêu" }, bieu("dich", 14), h("span", {}, `Đang hướng tới: ${dich.viec}, vòng ${dich.vong} trên ${dich.toi_da}`)), cuoiGhim && h("button", { type: "button", class: "ghim-dong", onclick: () => toiTin(cuoiGhim.ma), title: "Tới câu đã ghim" }, bieu("cam", 14), h("span", {}, gonChu(cuoiGhim.chu).slice(0, 200))), ghim.length > 1 && bang(`${ghim.length} câu ghim`, "cam", () => ghim),
      h("span", { class: "day" }), hoi.length >= MUC_LUC_TU && bang(`Mục lục, ${hoi.length} câu`, "muc_luc", () => hoi)].filter(Boolean));
  }

  // ---------- bôi một đoạn trong câu trả lời để hỏi tiếp ----------
  document.addEventListener("selectionchange", () => {
    const c = getSelection(), o = c.rangeCount && !c.isCollapsed && (c.anchorNode.closest ? c.anchorNode : c.anchorNode.parentElement)?.closest(".zero > .van-ban");
    if (!o || !trong.contains(o) || !o.contains(c.focusNode)) { nutTrich.hidden = true; return; }
    const r = c.getRangeAt(0).getBoundingClientRect(), k = el.getBoundingClientRect(), tay = matchMedia("(pointer: coarse)").matches;
    nutTrich.hidden = false; // cảm ứng: bảng của máy hiện phía trên đoạn bôi nên nút nằm phía dưới
    nutTrich.style.top = Math.max(4, Math.min(k.height - 160, (tay || r.top - k.top < 60 ? r.bottom + 10 : r.top - 46) - k.top)) + "px";
    nutTrich.style.left = Math.max(8, Math.min(k.width - 180, r.left + r.width / 2 - 80 - k.left)) + "px";
  });

  // ---------- kéo thả tệp ----------
  let sauKeo = 0;
  const coTep = (e) => e.dataTransfer?.types.includes("Files");
  el.addEventListener("dragenter", (e) => { if (coTep(e)) { e.preventDefault(); sauKeo++; phu.hidden = false; } });
  el.addEventListener("dragover", (e) => { if (coTep(e)) e.preventDefault(); });
  el.addEventListener("dragleave", (e) => { if (coTep(e) && --sauKeo <= 0) { sauKeo = 0; phu.hidden = true; } });
  el.addEventListener("drop", (e) => { if (coTep(e)) { e.preventDefault(); sauKeo = 0; phu.hidden = true; soan.nhanTep(e.dataTransfer.files); } });

  // ---------- vẽ ----------
  const viec = {
    doi: theo, doiGhim(tin) { const t = ds_.find((x) => x.ma === tin.ma); if (t) t.ghim = tin.ghim; veDau(); }, suaCau, voi: () => voi?.ma, phong: () => phong?.chuyen_gia,
    gui: (chu) => gui(chu, []), cuaToi: () => cuaToi,
    async vietTiep(tin) { // chỗ đang dở lên đầu màn, chữ mới dài thêm ngay dưới nó
      const luc = ma;
      if (luot || phong || ds_.at(-1)?.ma !== tin.ma) return gui(CAU_VIET_TIEP, []);
      const trang = Object.assign({}, ...await Promise.all(gop.kemGui.map((f) => f()))), r = await guiTin(`/hoi-thoai/${encodeURIComponent(luc)}/tin`, { chu: CAU_VIET_TIEP, tep: [], trang });
      if (ma !== luc) return;
      if (r.da_nhan) return mo(luc, { giu: true });
      const cu = [...trong.children].find((x) => x.dataset.ma === tin.ma); ds_.push(r.tin_nguoi);
      const v = themZero(r.tin_zero, []); cu?.replaceWith(v.el); veDau();
      const cuoiBai = v.el.querySelector(".van-ban").lastElementChild?.getBoundingClientRect(), k = cuon.getBoundingClientRect();
      if (cuoiBai && cuoiBai.bottom > k.top && k.bottom - cuoiBai.bottom >= CHO_VIET) { bam = false; yen = false; theo(); } // dưới chữ cuối còn chỗ thì màn đứng yên
      else ghimVao(v.el, true, cuoiBai ? cuoiBai.bottom - v.el.getBoundingClientRect().top - cuon.clientHeight * 0.4 : 0); // cuộn thì chừa lại phần cũ ở nửa trên màn
      theoDoi(v);
    },
    async traLoiThe(t, dong_y, luon) {
      const luc = ma;
      let r;
      tuMinh = true;
      try { r = await goi("POST", "/the/" + t.ma, { dong_y, luon, sua: t.sua }); if (r.luon) baoLuon(r.luon); } catch (e) { if (e.ma === 409 && ma === luc) { bam = true; mo(luc, { giu: true }); } throw e; }
      return r.tin_zero && ma === luc ? (neo) => { // thẻ vừa bấm co lại tại chỗ, việc làm tiếp hiện ngay dưới; chỉ khi chỗ đó khuất dưới mép mới cuộn, và cuộn tới đúng dòng "Đã đồng ý"
        const v = themZero(r.tin_zero, []); bam = false; yen = false;
        if (v.el.getBoundingClientRect().bottom > cuon.getBoundingClientRect().bottom - 24) ghimVao(neo);
        if (!itDong.matches) v.el.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 160, delay: 200, fill: "backwards", easing: RA }); // đợi thẻ co xong, kẻo dòng mới đè lên thẻ
        theoDoi(v);
      } : null;
    },
    async thuLai(tin, model) { // model: đổi riêng câu này, hay riêng việc này. Câu ở giữa cuộc thì câu trả lời hiện ngay chỗ đó, không ở cuối
      const luc = ma, giua = ds_.at(-1)?.ma !== tin.ma;
      let r;
      try { r = model ? await goi("POST", `/model/tin/${tin.ma}`, { model }) : await goi("POST", `/tin/${tin.ma}/thu-lai`); } catch (e) { baoLoi(e); if ([404, 409].includes(e.ma) && ma === luc) mo(luc, { giu: true }); return; }
      if (ma === luc) mo(luc, giua ? { giu: true, tin: r.tin_zero.ma } : {});
    },
    async boCho(tin) {
      try { await goi("POST", `/tin/${tin.ma}/dung`); } catch (e) { return baoLoi(e); }
      const v = dsCho.find((x) => x.tin.ma === tin.ma);
      if (v) { dsCho = dsCho.filter((x) => x !== v); v.xepHang(false); v.xong({ ...tin, trang_thai: "dung" }); }
    },
    noi(chu) { noi.textContent = chu; },
    laiDuoc: (tin) => cuaToi && !phong && !tin.dai && !ds_.find((t) => t.ma === tin.tra_loi_cho)?.theo_lich,
    baiTruoc: (tin) => { const i = ds_.findIndex((t) => t.ma === tin.ma); return ds_.slice(0, i < 0 ? ds_.length : i).filter((t) => t.vai === "zero" && t.chu).slice(-10).reverse().map((t) => t.chu); },
    laCuoi: (tin) => ds_.at(-1)?.ma === tin.ma, cauCua: (tin) => ds_.find((t) => t.ma === tin.tra_loi_cho)?.chu || "",
    // dau: tên của nút vừa bấm, khi bấm nó mấy lần hay ở mấy cửa sổ cũng chỉ được ra một câu trả lời mới. Trống là nút Trả lời lại, bấm mấy lần có mấy bản
    async traLoiLai(tin, dau) {
      if (luot) return bao(DOI_XONG);
      let goc = tin; // câu "Viết tiếp" nối vào bài trước: làm lại cả bài, không chỉ đoạn nối
      while (dangDo(goc)) goc = ds_[ds_.findIndex((t) => t.ma === goc.tra_loi_cho) - 1];
      const lam = async (tra_tep) => {
        const luc = ma, duong = `/tin/${goc.ma}/tra-loi-lai`, r = await (dau ? goi("POST", duong, { tra_tep, ma_tin: maTu(goc.ma, dau) }) : lamLai(duong, { tra_tep }));
        if (ma !== luc) return;
        if (r.da_nhan) return mo(luc, { giu: true });
        boTu(goc.ma);
        const v = themZero(r.tin_zero, []), hoi = phanTu(goc.tra_loi_cho);
        r.tin_them.forEach(themNguoi); veDau();
        ghimVao(hoi || v.el); theoDoi(v); ds.lamMoi();
        if (!matchMedia("(pointer: coarse)").matches) soan.o.focus({ preventScroll: true }); // nút vừa bấm đi theo câu cũ
      };
      try {
        const { tep, da_lam } = await lay(`/tin/${goc.ma}/tra-loi-lai`);
        if (!da_lam.length && !tep.length) return await lam(false);
        const chon = (tra) => async () => { d.close(); try { await lam(tra); } catch (e) { baoLoi(e); } };
        const d = hop("Lần trước Zero đã làm việc thật", h("p", {}, "Trả lời lại thì Zero viết câu mới và được dặn không làm lại những việc này:"), dsDaLam(da_lam),
          tep.length > 0 && h("p", {}, `Muốn làm lại từ đầu thì trả ${tep.length > 1 ? `${tep.length} tệp đã sửa` : tenTep(tep[0])} về bản trước câu này. Bản đang có vẫn được giữ.`),
          h("div", { class: "hang cuoi" }, tep.length ? [nut("Trả tệp về, làm lại", chon(true)), nut("Giữ tệp, trả lời lại", chon(false), { kieu: "nut-xac-nhan" })] : [nut("Thôi", () => d.close()), nut("Trả lời lại", chon(false), { kieu: "nut-xac-nhan" })]));
      } catch (e) { baoLoi(e); }
    },
    // Lật sang bản khác của một câu: chỗ vừa bấm đứng yên dưới tay, từ câu đó trở đi đổi hết
    latBan(tin, sang, huong) {
      if (dangLat) return;
      if (luot || trong.querySelector(".dang-gui")) return bao(DOI_XONG);
      const khoa = [...trong.querySelectorAll(".tin-ban button:not(:disabled)")], dang = document.activeElement;
      khoa.forEach((b) => { b.disabled = true; }); // bấm đúp hay bấm hai chỗ thì chỉ lật một lần
      dangLat = viec.lat(tin, sang, huong).finally(() => { dangLat = null; khoa.forEach((b) => { b.disabled = false; }); if (khoa.includes(dang) && dang.isConnected && document.activeElement === document.body) dang.focus({ preventScroll: true }); });
    },
    async lat(tin, sang, huong) {
      const luc = ma, cho = phanTu(tin.ma).getBoundingClientRect().top - cuon.getBoundingClientRect().top;
      try { await goi("POST", `/tin/${sang}/xem-ban`); } catch (e) { return baoLoi(e); }
      if (ma !== luc) return;
      bam = false; await mo(luc, { giu: true, keTu: sang });
      const e = ma === luc && phanTu(sang); if (!e) return;
      ghimVao(e, false, HO - cho);
      if (!itDong.matches) for (let x = e; x; x = x.nextElementSibling) x.animate([{ opacity: 0.35 }, { opacity: 1 }], { duration: 160, easing: RA });
      const o = e.querySelector(".tin-ban"), nut_ = o?.querySelector(`[data-sang="${huong}"]:not(:disabled)`) || o?.querySelector("button:not(:disabled)");
      nut_?.focus({ preventScroll: true }); noi.textContent = o?.getAttribute("aria-label") || "";
    },
    async sua(tin, dung_la) {
      const luc = ma, r = await goi("POST", `/tin/${tin.ma}/sua`, { dung_la });
      if (ma !== luc) return;
      const cu = [...trong.children].find((x) => x.dataset.ma === tin.ma); // bản sai thôi chiếm chỗ của bản đúng
      if (cu) { tin.da_lai = true; const cho = document.createComment(""); cu.replaceWith(cho); cho.replaceWith(banTruoc(cu, tin)); } // banTruoc ôm `cu` vào trong nó, nên phải giữ chỗ trước rồi mới ôm
      const v = themZero(r.tin_zero, []); ghimVao(v.el); theoDoi(v);
    },
  };
  // Câu trả lời đã có bản mới hơn: còn một dòng, mở ra vẫn đọc được
  const banTruoc = (e, tin) => { const o = h("details", { class: "ban-truoc" }, h("summary", {}, "Bản trước", bieu("mui_ten", 14)), e); o.dataset.ma = tin.ma; return o; };
  let dangLat = null; // đang lật sang bản khác: câu gửi lúc này phải đợi, để nó vào đúng bản
  const lamLai = goiMotLan((than, ma_tin) => ({ ...than, ma_tin })), guiTin = goiMotLan((than, ma_tin) => ({ ...than, trang: { ...than.trang, ma_tin } }));
  const dsDaLam = (ds) => h("ul", { class: "ds-tep-tua" }, ds.map((x) => h("li", {}, bieu(x.endsWith("(có thể đã chạy)") ? "canh_bao" : "xong", 15), x)));
  const phanTu = (m) => [...trong.children].find((x) => x.dataset.ma === m), DOI_XONG = "Đợi Zero trả lời xong đã, hoặc bấm Dừng.";
  function boTu(m) { // bỏ khỏi màn tin này và mọi tin sau nó
    const i = ds_.findIndex((t) => t.ma === m), bo = new Set(ds_.slice(i).map((t) => t.ma)), con = [...trong.children], tu = con.findIndex((x) => bo.has(x.dataset.ma));
    ds_ = ds_.slice(0, i); if (tu >= 0) con.slice(tu).forEach((x) => x.remove());
    if (bo.has(gon?.sau)) gon = null;
  }
  function themNguoi(tin) { const e = veTinNguoi(tin, viec); if (tin.ma) { e.dataset.ma = tin.ma; ds_.push(tin); veDau(); } trong.append(e); return e; }
  function themZero(tin, the) { const v = taoTinZero(tin, the.filter((t) => t.tin === tin.ma), viec, dangDo(tin)); v.el.dataset.ma = tin.ma; ds_.push(tin); trong.append(v.el); return v; }

  // Sửa một câu đã gửi ngay trong bong bóng của nó: các tin khác đứng yên tới khi bấm Gửi, rồi phần dưới viết lại trong chính cuộc này
  function suaCau(tin, e) {
    if (luot || e.querySelector(".o-sua")) return luot && bao(DOI_XONG);
    const o = h("textarea", { rows: "1", value: tin.chu, "aria-label": "Sửa câu này" }), cao = () => { o.style.height = "auto"; o.style.height = o.scrollHeight + "px"; };
    const dong = () => { f.remove(); e.classList.remove("dang-sua-cau"); mo_(false); e.querySelector(".tin-nut button")?.focus(); };
    const sau = () => { const i = [...trong.children].indexOf(e); return [...trong.children].slice(i + 1); }, mo_ = (co) => sau().forEach((x) => x.classList.toggle("sap-thay", co)); // các tin sẽ viết lại thì mờ đi cho thấy trước
    const lam = async (tra_tep) => {
      const luc = ma;
      let r;
      try { r = await lamLai(`/tin/${tin.ma}/hoi-lai`, { chu: o.value.trim(), tra_tep }); } catch (x) {
        if (![404, 405].includes(x.ma)) throw x;
        const n = await goi("POST", `/tin/${tin.ma}/tua-lai`, { tra_tep }); // máy chủ chưa biết sửa tại chỗ
        await goi("POST", `/hoi-thoai/${encodeURIComponent(n.ma)}/tin`, { chu: o.value.trim(), tep: n.tep });
        ds.lamMoi(); location.hash = "#/tro-chuyen/" + n.ma; return;
      }
      if (ma !== luc) return;
      if (r.da_nhan) return mo(luc, { giu: true });
      boTu(tin.ma);
      ghimVao(themNguoi(r.tin_nguoi)); theoDoi(themZero(r.tin_zero, [])); ds.lamMoi();
      if (!matchMedia("(pointer: coarse)").matches) soan.o.focus({ preventScroll: true });
    };
    const gui_ = async () => {
      if (!o.value.trim()) return o.focus();
      const khoa = (k) => f.querySelectorAll("button, textarea").forEach((x) => { x.disabled = k; });
      khoa(true);
      try {
        const { tep, da_lam } = await lay(`/tin/${tin.ma}/tua-lai`);
        if (!tep.length && !da_lam.length) return await lam(false);
        khoa(false);
        const chon = (tra) => async () => { d.close(); khoa(true); try { await lam(tra); } catch (x) { khoa(false); baoLoi(x); } };
        const d = hop(tep.length ? "Zero đã sửa tệp sau câu này" : "Zero đã làm việc thật sau câu này", da_lam.length > 0 && [h("p", {}, "Sửa câu không rút lại được những việc dưới đây. Zero được dặn chỉ làm lại việc nào khi câu mới cần nó khác đi:"), dsDaLam(da_lam)],
          tep.length > 0 && [h("p", {}, "Trả các tệp dưới đây về bản trước câu này không? Bản đang có vẫn được giữ."), h("ul", { class: "ds-tep-tua" }, tep.map((t) => h("li", {}, bieu("tep", 15), t)))],
          h("div", { class: "hang cuoi" }, tep.length ? [nut("Để nguyên tệp", chon(false)), nut("Trả về bản trước", chon(true), { kieu: "nut-xac-nhan" })] : [nut("Thôi", () => d.close()), nut("Gửi câu mới", chon(false), { kieu: "nut-xac-nhan" })]));
      } catch (x) { khoa(false); baoLoi(x); }
    };
    const f = h("form", { class: "o-sua o-sua-cau", onsubmit: (x) => { x.preventDefault(); gui_(); }, onkeydown: (x) => { if (x.isComposing) return; if (x.key === "Escape") { x.stopPropagation(); dong(); } if (x.key === "Enter" && !x.shiftKey && !matchMedia("(pointer: coarse)").matches) { x.preventDefault(); gui_(); } } }, o,
      h("div", { class: "hang" }, nut("Tách thành cuộc mới", () => tuaLai(tin), { kieu: "nut-chu", title: "Cuộc này giữ nguyên, câu đang sửa sang một cuộc mới" }), h("span", { class: "day" }), nut("Thôi", dong), h("button", { type: "submit", class: "nut nut-xac-nhan" }, "Gửi")));
    o.addEventListener("input", cao); e.classList.add("dang-sua-cau"); e.append(f); mo_(true); cao(); o.focus(); o.setSelectionRange(o.value.length, o.value.length); bam = false; f.scrollIntoView({ block: "nearest" });
  }

  // Mở nhánh mới từ một câu. Zero đã sửa tệp sau câu đó thì hỏi có trả tệp về không.
  async function tuaLai(tin) {
    const lam = async (tra_tep) => {
      const r = await goi("POST", `/tin/${tin.ma}/tua-lai`, { tra_tep });
      localStorage.setItem(`zero.nhap.${phien.boNao}.${r.ma}`, JSON.stringify({ chu: r.chu, tep: r.tep }));
      ds.lamMoi(); location.hash = "#/tro-chuyen/" + r.ma;
      bao("Đã mở cuộc mới, cuộc cũ còn nguyên." + (r.da_tra.length ? ` ${r.da_tra.length} tệp đã về bản trước.` : "") + (r.khong_tra.length ? ` Chưa trả lại được: ${r.khong_tra.map(tenTep).join(", ")}.` : ""));
    };
    try {
      const { tep } = await lay(`/tin/${tin.ma}/tua-lai`);
      if (!tep.length) return await lam(false);
      const chon = (tra) => async () => { d.close(); try { await lam(tra); } catch (e) { baoLoi(e); } };
      const d = hop("Zero đã sửa tệp sau câu này", h("p", {}, "Trả các tệp dưới đây về bản trước câu này không? Bản đang có vẫn được giữ, mở tệp rồi vào Các bản trước để lấy lại."), h("ul", { class: "ds-tep-tua" }, tep.map((t) => h("li", {}, bieu("tep", 15), t))),
        h("div", { class: "hang cuoi" }, nut("Để nguyên tệp", chon(false)), nut("Trả về bản trước", chon(true), { kieu: "nut-xac-nhan" })));
    } catch (e) { baoLoi(e); }
  }

  function thoat() { dangXem?.abort(); dangXem = luot = null; dsCho = []; cung.clear(); chay = []; soan.chay(false); nutTrich.hidden = true; bao_.replaceChildren(); datTieuDe({ can: false }); el.classList.remove("dang-mo"); }

  // ---------- đầu cột: cuộc này với ai, trong dự án nào, tên cuộc bấm là đổi được ----------
  const veVoi = (di, ...con) => { oVoi.hidden = false; oVoi.replaceChildren(h("a", di, ...con)); };
  let tenNay = "", dangDoiTen = false;
  // cua: tên này của cuộc nào. Thanh bên báo tên cuộc sắp mở trước khi khung này rời cuộc cũ, nhận bừa thì cuộc cũ được cất đi với tên của cuộc kia
  function tenCuoc(ten, cua = ma) {
    if (cua !== ma) return;
    tenNay = ten || "";
    if (dangDoiTen) return;
    oTen.hidden = !ds.viec || !ma || !tenNay || !!phong;
    if (oTen.hidden) return void (oTen.replaceChildren(), oTenNho.replaceChildren(tenNay));
    const muc = () => ds.viec(tenNay).map((v) => (v[0] === "sua" ? [v[0], v[1], doiTen] : v));
    const nho = thucDon(h("span", {}, tenNay), "mui_xuong", muc, { chu: true, tam: true }); nho.title = "Tuỳ chọn cho cuộc này"; oTenNho.replaceChildren(nho);
    oTen.replaceChildren(h("button", { type: "button", class: "ten-cuoc", title: "Đổi tên cuộc này", onclick: doiTen }, tenNay), thucDon("Tuỳ chọn cho cuộc này", "mui_xuong", muc));
  }
  // Nút chia sẻ ở góc phải; cuộc đang có liên kết mở thì mang chấm
  function veChia(dang) {
    oChia.hidden = !ds.viec || !ma || !!phong;
    oChia.replaceChildren(...(oChia.hidden ? [] : gop.viecCuoc.map((f) => f({ ma })).filter(Boolean).map(([bt, ten, viec_]) => nutHinh(bt, `${ten} cuộc này${dang ? ", đang có liên kết mở" : ""}`, viec_, { class: dang ? "co-cham" : null }))));
  }
  addEventListener("chia-se", (e) => { if (ma && e.detail?.goc === ma) veChia(e.detail.dang); });
  function doiTen() {
    const cuoc = ma, cu = tenNay, o = h("input", { type: "text", value: cu, maxlength: "200", "aria-label": "Tên cuộc trò chuyện" });
    let xong = false;
    const thoi = async (ghi) => {
      if (xong) return;
      xong = true; dangDoiTen = false;
      const moi = o.value.trim(), doi = ghi && moi && moi !== cu;
      if (ma === cuoc) tenCuoc(doi ? moi : tenNay);
      if (!doi) return;
      ds.datTen(cuoc, moi);
      try { await goi("PATCH", "/hoi-thoai/" + encodeURIComponent(cuoc), { ten: moi }); } catch (e) { ds.datTen(cuoc, cu); if (ma === cuoc) tenCuoc(cu); baoLoi(e); }
    };
    dangDoiTen = true;
    o.addEventListener("keydown", (e) => { if (e.isComposing) return; if (e.key === "Enter") thoi(true); if (e.key === "Escape") { e.stopPropagation(); thoi(false); } });
    o.addEventListener("blur", () => thoi(true));
    (oTen.checkVisibility() ? oTen : oTenNho).replaceChildren(o); o.focus(); o.select();
  }

  function datPhong(p) {
    voi = null; duAn = null; phong = p; ds.cua({ ma: "team", ten: "Các team", phong: true }); soan.datTen(/^team\s/i.test(p.ten) ? p.ten : "team " + p.ten); soan.goiDuoc = p.chuyen_gia;
    veVoi({ href: "#/team/" + p.ma, title: "Mở việc của team" }, h("span", { class: "hang-mat" }, p.chuyen_gia.slice(0, 4).map((c) => matTrung(c, { co: 20 }))), h("strong", {}, p.ten), h("span", { class: "dau-ai" }, p.chuyen_gia.map((c) => c.ten).join(", ") + (p.nguoi.length > 1 ? " cùng " + p.nguoi.map((n) => n.ten).join(", ") : "")));
  }

  // d: dự án của cuộc, trống là không. Cuộc trong dự án thì cột bên trái là các cuộc của dự án đó
  function datVoi(c, d = null) {
    voi = c; phong = null; duAn = d; soan.goiDuoc = null; ds.cua(d ? { ...d, duAn: true } : c); soan.datTen(c?.ten || "Zero");
    if (d) return veVoi({ href: "#/du-an/" + d.ma, title: "Mở dự án" }, bieu(NET[d.hinh] ? d.hinh : "thu_muc", 16), h("strong", {}, d.ten), c && h("span", { class: "dau-ai" }, c.ten + " trả lời"));
    if (c) return veVoi({ href: "#/chuyen-gia/" + c.ma, title: "Mở hồ sơ. " + (c.mo_ta || "") }, matTrung(c, { co: 20 }), h("strong", {}, c.ten));
    oVoi.hidden = true; oVoi.replaceChildren();
  }

  // Rời một cuộc: cất nguyên các tin đã vẽ. Cuộc đang chạy cũng cất: quay lại là thấy ngay khung lúc rời đi, máy chủ trả lời thì thay một lần bằng khung mới
  function catCuoc() {
    nhoCuoc.delete(ma);
    const dang = ds_.some((t) => t.trang_thai === "dang");
    if (!ma || !ds_.length || !banGoc && !dang || trong.querySelector(".dang-gui, .o-sua")) return;
    nhoCuoc.set(ma, { banGoc, dang, chay: [...cung], ds_, gon, dauVe, theTheo, cauCuoi, voi, phong, duAn, cuaToi, chia: !!oChia.querySelector(".co-cham"), ten: tenNay, bam, cuoi, con: [...trong.children] });
    if (nhoCuoc.size > GIU_CUOC) nhoCuoc.delete(nhoCuoc.keys().next().value);
  }
  const veCho = () => { if (bam) veCuoi(); else { cuon.scrollTop = cuoi; hienXuong(); } };

  // m: mã cuộc, trống là cuộc mới với Zero, "cg.<mã>" là cuộc mới với chuyên gia đó. tin: mở đúng câu đó, chu: tới đúng chữ này trong câu. Câu nằm ở bản khác thì lật cuộc về bản đó. giu: đọc lại cuộc đang mở, đứng yên chỗ đang xem. keTu: câu này phải có trên trang.
  async function mo(m, { tin, chu, giu, keTu, daLat } = {}) {
    if (m && m === ma && cung.size && !giu && !tin) { phong ? datPhong(phong) : datVoi(voi, duAn); cung.forEach((v) => v.nhip()); return veCho(); } // từ trang khác về cuộc đang chạy: nó vẫn chạy tiếp ở đây từ nãy
    let choCu = giu && !bam ? cuon.scrollTop : null, daVe = giu ? ds_.length - dauVe + 2 : 0;
    if (!giu) catCuoc();
    const san = !giu && !tin && nhoCuoc.get(m);
    thoat(); banGoc = null;
    const lan = ++lanMo; sapMo = null;
    const moiVoi = m?.startsWith("cg.") ? m.slice(3) : null, moiDuAn = m?.startsWith("da.") ? m.slice(3) : null;
    ma = moiVoi || moiDuAn ? null : m; bam = choCu === null; ghim = null; yen = false; veDem(); dau = null; tuMinh = false; if (!ma) cuaToi = true; if (!giu) { tenCuoc(ds.ten?.(m)); veChia(false); }
    const nhap = `${phien.boNao}.${m || "moi"}`;
    if (!giu) { ds_ = []; gon = null; dauVe = 0; veDau(); trong.replaceChildren(); nutXuong.hidden = true; soan.moNhap(nhap); manChao(!m); }
    if (moiVoi) {
      sapMo = lay("/chuyen-gia/" + encodeURIComponent(moiVoi));
      try { const c = await sapMo; if (lan !== lanMo) return; if (ma === null) datVoi(c); if (ma === null && !trong.children.length) { trong.append(h("div", { class: "mo-dau" }, matTrung(c, { co: 72 }), h("h1", {}, `Nhắn cho ${c.ten}`), h("p", {}, `Cuộc này chỉ có ${anh()} và ` + c.ten + ". Dặn điều gì ở đây thì chỉ " + c.ten + " nhớ."))); } } catch (e) { trong.replaceChildren(khoiLoi(e)); }
      return;
    }
    if (moiDuAn) {
      sapMo = lay("/du-an/" + encodeURIComponent(moiDuAn));
      try { const d = await sapMo; if (lan !== lanMo) return; if (ma === null) datVoi(d.chuyen_gia, d); if (ma === null && !trong.children.length) { trong.append(h("div", { class: "mo-dau" }, bieu(NET[d.hinh] ? d.hinh : "thu_muc", 36), h("h1", {}, d.ten), h("p", {}, d.huong_dan ? "Zero đã có hướng dẫn, tài liệu và điều đã dặn của dự án này." : "Dự án chưa có hướng dẫn. Viết vài dòng để cuộc nào ở đây cũng theo."), !d.huong_dan && d.cua_toi && h("a", { class: "nut", href: "#/du-an/" + d.ma }, "Viết hướng dẫn"))); } } catch (e) { trong.replaceChildren(khoiLoi(e)); }
      return;
    }
    if (!m) { // lời chào vẽ ngay, phần phải hỏi máy chủ đều nằm dưới ô soạn nên về muộn cũng không đẩy ô soạn đi
      datVoi(null); if (giu) return;
      trong.append(loiChao(phien.toi.nguoi, () => soan.veLoiMoi())); veDuoiChao(); return;
    }
    if (san) {
      ({ ds_, gon, dauVe, theTheo, cauCuoi, bam, cuoi } = san); trong.replaceChildren(...san.con); banGoc = san.banGoc;
      cuaToi = san.cuaToi; if (san.phong) datPhong(san.phong); else datVoi(san.voi, san.duAn);
      ds.datTen(m, san.ten); tenCuoc(san.ten); veChia(san.chia); veDau(); veDem(); veCho();
      if (san.dang) { soan.chay(true); san.chay.forEach((v) => v.nhip()); }
    } else if (!giu) el.classList.add("dang-mo"); // chưa đọc xong thì khung tin để ẩn: hàng dự án, mục lục và tin hiện ra cùng một lúc, không thứ nào đẩy thứ nào
    try {
      const [ht] = await Promise.all([lay("/hoi-thoai/" + encodeURIComponent(m)), phongLoi]), p = ht.loai === "team" && await lay("/team/" + encodeURIComponent(m));
      if (ma !== m) return;
      if (ht.cuoc) return location.replace(`#/tro-chuyen/${encodeURIComponent(ht.cuoc)}/${tin || ht.tin}`); // mã của một bản đã cất: sang cuộc của nó
      if (tin && !daLat && !ht.tin.some((t) => t.ma === tin) && await goi("POST", `/tin/${tin}/xem-ban`).then(() => true, () => false)) return ma === m && await mo(m, { tin, chu, daLat: true });
      const goc = JSON.stringify([ht, p]);
      if (san) {
        if (goc === san.banGoc && !san.dang) { tenCuoc(ht.ten); dau = ht.dau; if (!document.hidden) ds.daDoc(m); return; } // không có gì mới: màn đứng yên
        choCu = bam ? null : cuon.scrollTop; daVe = ds_.length - dauVe + 2;
      }
      banGoc = goc; theTheo = Map.groupBy(ht.the, (t) => t.tin); const khoaLai = (t) => `${t.tra_loi_cho} ${t.ai?.ma || ""}`; cauCuoi = new Map(ht.tin.map((t) => [khoaLai(t), t.ma])); chay = []; // câu đã được trả lời lại thì tin lỗi cũ thôi mời thử lại
      ht.tin.forEach((t) => { /* trong team, mỗi người trả lời cùng một câu là một câu riêng */ t.da_lai = cauCuoi.get(khoaLai(t)) !== t.ma; });
      ds_ = ht.tin; gon = ht.gon; dauVe = ds_.length; cuaToi = ht.cua_toi;
      if (p) datPhong(p); else datVoi(ht.chuyen_gia, ht.du_an); ds.datTen(m, ht.ten); tenCuoc(ht.ten); veChia(ht.chia_se); dau = ht.dau;
      const dangO = ds_.findIndex((t) => t.trang_thai === "dang"); // câu đang chạy thì phải có trên trang để theo
      trong.replaceChildren(canh); veTu(Math.max(0, Math.min(ds_.length - Math.max(KHUC, daVe), dangO < 0 ? 1e9 : dangO - 1, keTu ? ds_.findIndex((t) => t.ma === keTu) - 4 : 1e9))); canh.hidden = dauVe === 0; veDau();
      if (!ht.tin.length) trong.append(h("p", { class: "nho giua" }, p ? "Gõ @ để gọi đúng người. Không gọi ai thì một người trả lời thay cả team." : soan.trong() ? "Cuộc này chưa có tin nào." : `Câu của ${anh()} nằm ở ô soạn, sửa rồi gửi.`));
      if (tin && toiTin(tin, true, chu)) { /* đã tới đúng câu */ } else if (choCu !== null) cuon.scrollTop = cuoi = choCu; else veCuoi();
      if (san?.dang && !chay.length) { soan.chay(false); ds.dangChay(m, false); } // nó xong lúc mình đang ở cuộc khác
      chay.splice(0).forEach(theoDoi);
      if (!document.hidden) ds.daDoc(m);
    } catch (e) { if (ma !== m) return; if (san && !san.dang) baoLoi(e); else { soan.chay(false); trong.replaceChildren(khoiLoi(e, () => mo(m))); } } finally { if (ma === m) el.classList.remove("dang-mo"); }
  }

  let chuaGui = null; // câu vừa gửi mà không nghe được lời đáp, chữ đã trả về ô soạn. ma, cuoc: mã của tin và cuộc của nó, trống là chưa kịp gửi. khoa, nhap: bản nháp của ô soạn lúc trả chữ về
  const khoaNhap = () => `${phien.boNao}.${ma || "moi"}`, docNhap = (k) => localStorage.getItem("zero.nhap." + k);
  function ghiChuaGui(chu) {
    const t = guiTin.treo?.chu === chu ? guiTin.treo : null, c = chuaGui = { ma: t?.ma, cuoc: t && decodeURIComponent(t.duong.split("/")[2]) };
    setTimeout(() => { c.khoa = khoaNhap(); c.nhap = docNhap(c.khoa); }); // ô soạn nhận lại chữ ngay sau đây
  }
  addEventListener("noi-lai", async (e) => {
    const c = chuaGui;
    if (!c || !el.isConnected || !c.ma && soan.trong()) return;
    e.preventDefault();
    let toi = false; // Zero có khi đã nhận rồi, chỉ lời đáp bị rơi
    try { toi = !!c.ma && (await lay("/hoi-thoai/" + encodeURIComponent(c.cuoc))).tin.some((t) => t.ma === c.ma); } catch (x) { if (x.ma !== 404) return; } // lại đứt: lần nối sau hỏi tiếp
    if (chuaGui !== c) return; // trong lúc hỏi thì người dùng đã tự gửi lại
    if (!toi) return soan.trong() ? bao("Nối lại rồi.", { lau: 2000 }) : bao(`Nối lại rồi. Câu của ${anh()} chưa gửi, còn nguyên ở ô soạn.`, { nutThem: ["Gửi lại", () => soan.el.querySelector(".nut-gui:not(.nut-dung)").click()] });
    chuaGui = guiTin.treo = null;
    if (docNhap(c.khoa) === c.nhap) { localStorage.removeItem("zero.nhap." + c.khoa); if (khoaNhap() === c.khoa) soan.moNhap(c.khoa); } // viết thêm rồi thì để nguyên chữ của họ
    ds.lamMoi(); if (ma === c.cuoc) await mo(ma, { giu: true });
    bao(`Nối lại rồi. Câu của ${anh()} đã tới Zero.`, { lau: 3000 });
  });
  // them: {trich} đoạn đang hỏi, {noi} nối vào câu đang làm, {lenh} câu gõ bằng dấu /, {thoai} đang gọi thoại
  async function gui(chu, tep, { trich, noi, lenh, ...them } = {}) {
    if (dangLat) await dangLat;
    bao_.replaceChildren();
    chuaGui = null;
    const cuMan = { tren: [...trong.children], duoi: [...duoi.children], chao: el.classList.contains("man-chao") }; // gửi câu đầu mà không tới được thì bày lại đúng màn này
    const luc = ma, soanCu = !luc && soan.el.getBoundingClientRect().top, lanGui = lanMo, noiLap0 = sapMo ? null : duAn ? `/du-an/${duAn.ma}/cuoc` : voi ? `/chuyen-gia/${voi.ma}/cuoc` : "/hoi-thoai";
    if (!luc) {
      if (!itDong.matches) for (const x of [el.querySelector(".chao-ban"), duoi]) { // lời chào và bàn mờ đi trong lúc ô soạn trượt xuống, không tắt phụt. Chép cả khung dưới ô soạn: bàn đo bề rộng khung đó để biết xếp mấy cột
        const r = x?.getBoundingClientRect(); if (!r?.height || r.top > innerHeight) continue;
        const b = x.cloneNode(true), kieu = getComputedStyle(x); Object.assign(b.style, { display: kieu.display, flexDirection: kieu.flexDirection, gap: kieu.gap, padding: kieu.padding, overflow: "hidden" }); b.inert = true; b.setAttribute("aria-hidden", "true"); b.className += " bong-di"; Object.assign(b.style, { top: r.top + "px", left: r.left + "px", width: r.width + "px", height: r.height + "px" });
        soan.el.before(b); b.scrollTop = x.scrollTop; b.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 60, easing: "ease-out", fill: "forwards" }).finished.finally(() => b.remove());
      }
      trong.replaceChildren(); manChao(false);
    }
    trong.querySelector(":scope > .nho.giua")?.remove();
    const tam = themNguoi({ chu, tep, trich, noi, lenh: lenh?.ma, luc: Date.now() });
    tam.classList.add("dang-gui");
    const tamCho = !(noi && luot) && !dangLam().length && h("article", { class: "tin zero song", "aria-hidden": "true" }, matDau("nghi", voi), h("div", { class: "dang-chay" }, h("span", { class: "pha" }, `${voi?.ten || "Zero"} đang nghĩ`))); // Zero nhận lời ngay khi bấm, không đợi máy chủ đáp
    if (tamCho && !phong) trong.append(tamCho);
    if (noi && luot) { bam = true; veCuoi(); } else ghimVao(tam, !!luc);
    // Câu đầu: đợi lời chào tắt hẳn đã. Tin thật về thay tin tạm thì hiện tiếp từ đúng quãng của tin tạm
    const vao = (e, cu) => { const a = !itDong.matches && e?.animate([{ opacity: 0, transform: "translateY(4px)" }, { opacity: 1, transform: "none" }], luc ? { duration: 160, easing: RA } : { duration: 140, delay: 60, fill: "backwards", easing: RA }); if (a && cu) a.currentTime = cu.currentTime; return a; };
    const bongCua = (e) => (luc ? e.querySelector(".bong-nguoi") : e), hienCau = vao(bongCua(tam)), hienCho = tamCho && !luc && vao(tamCho);
    if (!itDong.matches) {
      if (!luc) { const d = soanCu - soan.el.getBoundingClientRect().top; if (d) soan.el.animate([{ transform: `translateY(${d}px)` }, { transform: "none" }], { duration: 280, easing: TRUOT }); } // từ giữa màn về đáy
    }
    try {
      const trang = Object.assign({}, ...await Promise.all(gop.kemGui.map((f) => f())), trich && { trich }, lenh && { lenh });
      if (!luc) {
        await sapMo;
        const moi = String((await goi("POST", noiLap0 ?? (lanGui !== lanMo ? "/hoi-thoai" : duAn ? `/du-an/${duAn.ma}/cuoc` : voi ? `/chuyen-gia/${voi.ma}/cuoc` : "/hoi-thoai"))).ma);
        if (lanGui !== lanMo) { // vừa gửi đã sang chỗ khác: câu vẫn đi tới cuộc mới, còn trang người ta đang xem thì không bị kéo về
          await guiTin(`/hoi-thoai/${encodeURIComponent(moi)}/tin`, { chu, tep, trang, ...them });
          ds.lamMoi();
          if (ma === null) veDuoiChao(); // đang ở màn chào thì viên "Đang dở" hiện ra ngay
          return;
        }
        ma = moi; soan.doiKhoa(`${phien.boNao}.${ma}`); diToi(ma); veChia(false);
      }
      const guiCho = ma, r = await guiTin(`/hoi-thoai/${encodeURIComponent(ma)}/${noi && luot ? "noi" : "tin"}`, { chu, tep, trang, ...them });
      ds.lamMoi();
      if (ma !== guiCho) return r;
      if (r.da_nhan) { await mo(ma, { giu: true }); return r; } // lần trước Zero đã nhận câu này: bày đúng thứ đang có
      const that = themNguoi(r.tin_nguoi);
      if (ghim === tam) ghim = that;
      tam.replaceWith(that); tamCho && tamCho.remove(); hienCau && vao(bongCua(that), hienCau);
      for (const t of [r.tin_zero, ...(r.tin_khac || [])].filter(Boolean)) { const v = themZero(t, []); if (hienCho) vao(v.el, hienCho); theoDoi(v); }
      theo();
      return r;
    } catch (e) {
      tam.remove(); tamCho && tamCho.remove();
      if (!luc && ma === null && lanGui === lanMo) { el.querySelectorAll(".bong-di").forEach((b) => b.remove()); trong.replaceChildren(...cuMan.tren); if (cuMan.chao) { manChao(true); duoi.replaceChildren(...cuMan.duoi); } bam = true; theo(); }
      ghiChuaGui(chu);
      if (e instanceof LoiGoi) bao_.replaceChildren(khoiLoi(e));
      throw e;
    }
  }

  function lamTiep() { const sau = dsCho.shift(); sau.xepHang(false); theoDoi(sau); }
  async function theoDoi(v) {
    if (dangLam().length && !phong) { v.xepHang(true); dsCho.push(v); return; }
    const huy = (cung.size && dangXem) || (dangXem = new AbortController()), cuoc = ma, ten = v.tin.ai?.ten || "Zero";
    tuMinh = true;
    luot = v; cung.add(v); soan.chay(true); ds.dangChay(cuoc, true); noi.textContent = ten + " đang trả lời";
    const cho = v.tin.tiep && theTheo.get(v.tin.ma)?.find((t) => t.trang_thai === "cho"); // mở lại đúng lúc Zero đang hỏi hay đang soát
    if (cho) noi.textContent = "Zero hỏi: " + cho.nhan;
    if (!dangLam().length) soan.soat();
    const tin = await theoLuong(cuoc, v, huy.signal, (sk) => {
      if (sk.kieu === "the" && sk.the.trang_thai === "cho") { noi.textContent = "Zero hỏi: " + sk.the.nhan; if (document.hidden) datTieuDe({ can: true }); }
      else if (sk.kieu === "kiem") { if (!dangLam().length) { noi.textContent = sk.chu || "Zero đang soát lại câu trả lời"; soan.soat(); if (!phong && dsCho.length) lamTiep(); } } // câu đang đợi chạy luôn, không đợi soát xong
      else if (sk.kieu === "ten") { ds.datTen(cuoc, sk.ten); if (ma === cuoc) tenCuoc(sk.ten); }
      else if (sk.kieu === "mang" && sk.ten === "dich") { const t = ds_.find((x) => x.ma === v.tin.ma); if (t) { t.mang = { ...t.mang, dich: sk.du }; veDau(); } }
    });
    if (!tin) return;
    Object.assign(ds_.find((t) => t.ma === tin.ma) || {}, tin); veDau();
    cung.delete(v); luot = [...cung].at(-1) || null; ds.lamMoi();
    if (luot) { if (!dangLam().length) soan.soat(); return; }
    if (dsCho.length) return lamTiep();
    soan.chay(false); ds.dangChay(cuoc, false);
    noi.textContent = tin.trang_thai === "xong" ? `${ten} đã trả lời. ${gonChu(tin.chu || "").split(/(?<=[.!?])\s/)[0].slice(0, 240)}` : tin.trang_thai === "dung" ? "Đã dừng" : "Zero gặp lỗi";
    datTieuDe({ can: false });
    if (!document.hidden) ds.daDoc(cuoc);
    if (tin.trang_thai === "xong" && !phong && !tin.mang?.hoi && !document.hidden && soan.trong()) goi("POST", `/tin/${tin.ma}/goi-y`).then((r) => { if (ma === cuoc && !luot && r.cau) soan.goiY(r.cau); }, () => {});
  }
  document.addEventListener("visibilitychange", () => { if (document.hidden) return; datTieuDe({ can: false }); if (ma && !luot && el.isConnected) ds.daDoc(ma); });

  // Esc dừng Zero. Nghe trước mọi nơi khác: có thứ gì đang mở thì phím này là để đóng nó.
  const DANG_MO = "dialog[open], :popover-open, body.mo-ngan, .bang-chuong:not([hidden]), .cg-goi:not([hidden]), .lv-menu:not([hidden])";
  document.addEventListener("keydown", (e) => {
    if (e.key !== "Escape" || e.repeat || e.isComposing || !el.isConnected || !cung.size || document.querySelector(DANG_MO)) return;
    if (!soan.el.contains(e.target) && e.target.closest("input, textarea, select, .ngan-xem")) return; // đang gõ ở ô khác hay đang xem tệp
    if (soan.dung()) e.preventDefault();
  }, true);

  // Việc theo lịch hay máy khác vừa thêm tin, bấm thẻ ở cuộc đang mở: đọc lại. Đang làm dở ở đây thì để yên.
  function xemDau(m, moi) {
    if (m !== ma || luot || !moi || trong.querySelector(".dang-gui, .o-sua")) return;
    if (moi.endsWith(" hoi-tat") && !ds_.at(-1)?.mang?.ky_nang_tat) mo(m, { giu: true }); // câu trả lời ngắn quá nên xong trước, Zero mới xem ra có kỹ năng đang tắt
    else if (tuMinh && / @(\S+)/.exec(moi)?.[1].split(",").some((x) => !ds_.some((t) => t.ma === x))) mo(m, { giu: true }); // vừa tự gửi mà nơi khác cũng gửi cùng lúc: còn câu trang chưa thấy
    else if (tuMinh || dau === null) { dau = moi; tuMinh = false; } else if (moi !== dau) mo(m, { giu: true });
  }

  soan.cuoc = () => ma; soan.moLai = () => mo(ma, { giu: true }); soan.veTin = (r) => { ghimVao(themNguoi(r.tin_nguoi)); theoDoi(themZero(r.tin_zero, [])); };
  viec.moLai = () => mo(ma, { giu: true }); viec.themCau = soan.veTin;
  return { el: vo, soan, mo, thoat, xemDau, tenCuoc, tenNho: oTenNho, get ma() { return ma; } };
}
