// Khung trò chuyện: mở một cuộc, gửi, theo luồng, nối lại, giữ chỗ đang đọc.
import { h, bieu, nut, nutHinh, NET, khoiLoi, bao, baoLoi, datTieuDe, hop } from "./dom.js";
import { goi, lay, phien, LoiGoi, tenTep } from "./goi.js";
import { theoLuong, anhCg } from "./luong.js";
import { veTinNguoi, taoTinZero } from "./tin.js";
import { taoSoan } from "./soan.js";
import { goiYDau, loiChao } from "./goi-y.js";
import { veVao } from "./markdown.js";
import { gop } from "./mang.js";

const KHUC = 24, MUC_LUC_TU = 4; // vẽ sẵn chừng này tin cuối, cuộn lên thì vẽ thêm từng khúc; từ chừng này câu hỏi thì có mục lục

// ds: {lamMoi(), datTen(ma, ten), dangChay(ma, bool), cua(chuyen gia)}; diToi(ma): đổi địa chỉ khi vừa tạo cuộc mới
export function taoKhungChat(ds, diToi) {
  let ma = null, dangXem = null, bam = true, cuoi = 0, luot = null, dsCho = [], dau = null, tuMinh = false, voi = null, phong = null, duAn = null; // duAn: dự án của cuộc này; phong: team đang mở, vài người có thể trả lời cùng lúc; voi: chuyên gia của cuộc này, trống là Zero; dau: dấu của cuộc lúc vừa đọc; tuMinh: chính trang này vừa làm nó đổi; luot: đang chạy; dsCho: đã gửi, đợi tới lượt
  let sapMo = null, lanMo = 0; // sapMo: cuộc mới của chuyên gia hay dự án đang hỏi máy chủ là của ai; câu gửi sớm phải đợi, không thì rơi ra ngoài dự án
  let ds_ = [], gon = null, dauVe = 0, theTheo = new Map(), cauCuoi = new Map(); // ds_: mọi tin của cuộc; dauVe: tin đầu tiên đã vẽ ra trang
  const cung = new Set(); // các câu đang chạy ở đây, ngoài team thì chỉ một
  const trong = h("div", { class: "cot" }), bao_ = h("div", { class: "cot" });
  const cuon = h("div", { class: "cuon", tabindex: "-1" }, trong), noi = h("p", { class: "an-mat", role: "status", "aria-live": "polite" });
  const nutXuong = nut("Xuống cuối", () => { bam = true; veCuoi(); }, { bt: "xuong", kieu: "nut-xuong", hidden: true });
  const phu = h("div", { class: "phu-tha", hidden: true }, bieu("ghim", 28), "Thả tệp vào đây để gửi cho Zero");
  const soan = taoSoan({ gui, noiDuoc: () => !phong && cung.size > 0, dung: () => cung.forEach((v) => goi("POST", `/tin/${v.tin.ma}/dung`).catch((e) => { baoLoi(e); soan.chay(true); })) });
  const oVoi = h("div", { class: "dau-cuoc", hidden: true }), oDau = h("div", { class: "dau-tin", hidden: true }), canh = h("div", { class: "canh-tren" });
  const nutTrich = nut("Hỏi về đoạn này", () => { const c = getSelection().toString().trim(); getSelection().removeAllRanges(); nutTrich.hidden = true; if (c) soan.trich(c.slice(0, 6000)); }, { bt: "trich_doan", kieu: "nut-trich", hidden: true, onpointerdown: (e) => e.preventDefault() });
  const duoi = h("div", { class: "duoi-soan" });
  const el = h("section", { class: "chat", "aria-label": "Trò chuyện" }, oVoi, oDau, cuon, nutTrich, h("div", { class: "neo-xuong" }, nutXuong), bao_, soan.el, duoi, phu, noi);
  const manChao = (co) => { el.classList.toggle("man-chao", co); duoi.replaceChildren(); }; // cuộc mới với Zero: lời chào và ô soạn nằm giữa màn, câu mẫu ngay dưới; gửi câu đầu là ô soạn về đáy

  const vo = h("div", { class: "chat-vo" }, el, h("aside", { class: "ngan-xem", "aria-label": "Tệp đang xem", hidden: true })); // mảng tệp vẽ vào ngăn bên cạnh

  // ---------- cuộn: đang ở đáy thì theo chữ mới, đã cuộn lên thì đứng yên ----------
  const conLai = () => cuon.scrollHeight - cuon.scrollTop - cuon.clientHeight;
  const veCuoi = () => { cuon.scrollTop = cuon.scrollHeight; cuoi = cuon.scrollTop; nutXuong.hidden = true; };
  const theo = () => { if (bam) veCuoi(); else nutXuong.hidden = conLai() < 80; };
  cuon.addEventListener("scroll", () => {
    if (conLai() < 2) bam = true;
    else if (cuon.scrollTop < cuoi - 2) bam = false;
    else if (conLai() < 24) bam = true;
    cuoi = cuon.scrollTop;
    nutXuong.hidden = bam || conLai() < 80;
  }, { passive: true });
  cuon.addEventListener("click", (e) => { if (e.target.closest("summary")) bam = false; }, true); // mở xem một bước: đừng kéo nó đi
  new ResizeObserver(theo).observe(trong);
  new ResizeObserver(theo).observe(cuon);

  trong.addEventListener("gui-cau", (e) => gui(e.detail.cau, []).catch(e.detail.hong)); // biểu mẫu trong câu trả lời

  // ---------- cuộc dài: chỉ vẽ khúc cuối, cuộn lên tới đâu vẽ tới đó ----------
  function veTin(t) {
    const duoi = gon?.sau === t.ma ? [veGon()] : [];
    if (t.vai === "nguoi") { const e = veTinNguoi(t, viec); e.dataset.ma = t.ma; return [e, ...duoi]; }
    const v = taoTinZero(t, theTheo.get(t.ma) || [], viec); v.el.dataset.ma = t.ma;
    if (t.trang_thai === "dang") chay.push(v);
    return [v.el, ...duoi];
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
  function toiTin(m, nhay = true) {
    const i = ds_.findIndex((t) => t.ma === m);
    if (i < 0) return false;
    veTu(Math.max(0, i - 4));
    const e = [...trong.children].find((x) => x.dataset.ma === m);
    bam = false; e.scrollIntoView({ block: "start" }); cuoi = cuon.scrollTop;
    if (nhay) { e.classList.remove("chi-vao"); void e.offsetWidth; e.classList.add("chi-vao"); }
    return true;
  }

  // ---------- thanh ghim và mục lục ----------
  const gonChu = (chu) => chu.replace(/```[\s\S]*?```/g, " ").replace(/[*_#>`|]|\[(?=[^\]]*\]\()|\]\([^)]*\)/g, "").replace(/\s+/g, " ").trim();
  function veDau() {
    const ghim = ds_.filter((t) => t.ghim), hoi = ds_.filter((t) => t.vai === "nguoi" && t.chu), huong = ds_.findLast((t) => t.mang?.dich), dich = huong?.mang.dich;
    const conHuong = dich && dich.trang_thai !== "dat";
    oDau.hidden = !ghim.length && !conHuong && hoi.length < MUC_LUC_TU;
    if (oDau.hidden) return;
    const bang = (ten, bt, ds) => nut(ten, (e) => {
      const m = h("div", { class: "bang-muc", popover: "auto", "aria-label": ten }, ds().map((t) => h("button", { type: "button", onclick: () => { m.hidePopover(); toiTin(t.ma); } }, gonChu(t.chu).slice(0, 160) || "(tệp gửi kèm)")));
      m.addEventListener("toggle", (x) => { if (x.newState === "closed") m.remove(); });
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
    doi: theo, doiGhim(tin) { const t = ds_.find((x) => x.ma === tin.ma); if (t) t.ghim = tin.ghim; veDau(); }, tuaLai, voi: () => voi?.ma, phong: () => phong?.chuyen_gia,
    gui: (chu) => gui(chu, []),
    async traLoiThe(t, dong_y) {
      const luc = ma;
      let r;
      tuMinh = true;
      try { r = await goi("POST", "/the/" + t.ma, { dong_y }); } catch (e) { if (e.ma === 409 && ma === luc) { bam = true; mo(luc, { giu: true }); } throw e; }
      return r.tin_zero && ma === luc ? () => { bam = true; theoDoi(themZero(r.tin_zero, [])); } : null;
    },
    async thuLai(tin) {
      const luc = ma;
      try { await goi("POST", `/tin/${tin.ma}/thu-lai`); } catch (e) { return baoLoi(e); }
      if (ma === luc) mo(luc);
    },
    async boCho(tin) {
      try { await goi("POST", `/tin/${tin.ma}/dung`); } catch (e) { return baoLoi(e); }
      const v = dsCho.find((x) => x.tin.ma === tin.ma);
      if (v) { dsCho = dsCho.filter((x) => x !== v); v.xepHang(false); v.xong({ ...tin, trang_thai: "dung" }); }
    },
    async sua(tin, dung_la) {
      const luc = ma, r = await goi("POST", `/tin/${tin.ma}/sua`, { dung_la });
      if (ma !== luc) return;
      bam = true; theoDoi(themZero(r.tin_zero, []));
    },
  };
  function themNguoi(tin) { const e = veTinNguoi(tin, viec); if (tin.ma) { e.dataset.ma = tin.ma; ds_.push(tin); veDau(); } trong.append(e); return e; }
  function themZero(tin, the) { const v = taoTinZero(tin, the.filter((t) => t.tin === tin.ma), viec); v.el.dataset.ma = tin.ma; ds_.push(tin); trong.append(v.el); return v; }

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

  function thoat() { dangXem?.abort(); dangXem = luot = null; dsCho = []; cung.clear(); chay = []; soan.chay(false); nutTrich.hidden = true; bao_.replaceChildren(); datTieuDe({ can: false }); }

  function datPhong(p) {
    voi = null; duAn = null; phong = p; ds.cua({ ma: "team", ten: "Các team", phong: true }); soan.datTen(/^team\s/i.test(p.ten) ? p.ten : "team " + p.ten); soan.goiDuoc = p.chuyen_gia;
    oVoi.hidden = false;
    oVoi.replaceChildren(h("div", {}, h("strong", {}, p.ten), h("p", { class: "nho" }, p.chuyen_gia.map((c) => c.ten).join(", ") + (p.nguoi.length > 1 ? " cùng " + p.nguoi.map((n) => n.ten).join(", ") : ""))), h("a", { class: "nut", href: "#/team/" + p.ma }, "Việc của team"));
  }

  // d: dự án của cuộc, trống là không. Cuộc trong dự án thì cột bên trái là các cuộc của dự án đó
  function datVoi(c, d = null) {
    voi = c; phong = null; duAn = d; soan.goiDuoc = null; ds.cua(d ? { ...d, duAn: true } : c); soan.datTen(c?.ten || "Zero");
    oVoi.hidden = !c && !d;
    if (d) return oVoi.replaceChildren(bieu(NET[d.hinh] ? d.hinh : "thu_muc", 20), h("div", {}, h("strong", {}, d.ten), c && h("p", { class: "nho" }, c.ten + " trả lời")), h("a", { class: "nut", href: "#/du-an/" + d.ma }, "Dự án"));
    oVoi.replaceChildren(...(c ? [anhCg(c), h("div", {}, h("strong", {}, c.ten), c.mo_ta && h("p", { class: "nho" }, c.mo_ta)), h("a", { class: "nut", href: "#/chuyen-gia/" + c.ma }, "Hồ sơ")] : []));
  }

  // m: mã cuộc, trống là cuộc mới với Zero, "cg.<mã>" là cuộc mới với chuyên gia đó. tin: mở đúng câu đó. giu: đọc lại cuộc đang mở, đứng yên chỗ đang xem.
  async function mo(m, { tin, giu } = {}) {
    const choCu = giu && !bam ? cuon.scrollTop : null, daVe = giu ? ds_.length - dauVe + 2 : 0;
    thoat();
    const lan = ++lanMo; sapMo = null;
    const moiVoi = m?.startsWith("cg.") ? m.slice(3) : null, moiDuAn = m?.startsWith("da.") ? m.slice(3) : null;
    ma = moiVoi || moiDuAn ? null : m; bam = choCu === null; dau = null; tuMinh = false;
    const nhap = `${phien.boNao}.${m || "moi"}`;
    if (!giu) { ds_ = []; gon = null; dauVe = 0; veDau(); trong.replaceChildren(); nutXuong.hidden = true; soan.moNhap(nhap); manChao(!m); }
    if (moiVoi) {
      sapMo = lay("/chuyen-gia/" + encodeURIComponent(moiVoi));
      try { const c = await sapMo; if (lan !== lanMo) return; if (ma === null) datVoi(c); if (ma === null && !trong.children.length) { trong.append(h("div", { class: "mo-dau" }, h("h1", {}, `Nhắn cho ${c.ten}`), h("p", {}, "Cuộc này chỉ có anh chị và " + c.ten + ". Dặn điều gì ở đây thì chỉ " + c.ten + " nhớ."))); } } catch (e) { trong.replaceChildren(khoiLoi(e)); }
      return;
    }
    if (moiDuAn) {
      sapMo = lay("/du-an/" + encodeURIComponent(moiDuAn));
      try { const d = await sapMo; if (lan !== lanMo) return; if (ma === null) datVoi(d.chuyen_gia, d); if (ma === null && !trong.children.length) { trong.append(h("div", { class: "mo-dau" }, h("h1", {}, d.ten), h("p", {}, d.huong_dan ? "Zero đã có hướng dẫn, tài liệu và điều đã dặn của dự án này." : "Dự án chưa có hướng dẫn. Viết vài dòng để cuộc nào ở đây cũng theo."), !d.huong_dan && d.cua_toi && h("a", { class: "nut", href: "#/du-an/" + d.ma }, "Viết hướng dẫn"))); } } catch (e) { trong.replaceChildren(khoiLoi(e)); }
      return;
    }
    if (!m) { // lời chào vẽ ngay, phần phải hỏi máy chủ đều nằm dưới ô soạn nên về muộn cũng không đẩy ô soạn đi
      datVoi(null); if (giu) return;
      trong.append(loiChao(phien.toi.nguoi)); goiYDau(phien, (chu) => soan.dien(chu)).then((e) => { if (el.classList.contains("man-chao")) duoi.replaceChildren(...e); }); return;
    }
    const cho = setTimeout(() => { if (ma === m) trong.append(h("p", { class: "nho giua" }, "Đang mở")); }, 250);
    try {
      const ht = await lay("/hoi-thoai/" + encodeURIComponent(m)), p = ht.loai === "team" && await lay("/team/" + encodeURIComponent(m));
      if (ma !== m) return;
      theTheo = Map.groupBy(ht.the, (t) => t.tin); cauCuoi = new Map(ht.tin.map((t) => [t.tra_loi_cho, t.ma])); chay = []; // câu đã được trả lời lại thì tin lỗi cũ thôi mời thử lại
      ht.tin.forEach((t) => { t.da_lai = cauCuoi.get(t.tra_loi_cho) !== t.ma; });
      ds_ = ht.tin; gon = ht.gon; dauVe = ds_.length;
      if (p) datPhong(p); else datVoi(ht.chuyen_gia, ht.du_an); ds.datTen(m, ht.ten); dau = ht.dau;
      const dangO = ds_.findIndex((t) => t.trang_thai === "dang"); // câu đang chạy thì phải có trên trang để theo
      trong.replaceChildren(canh); veTu(Math.max(0, Math.min(ds_.length - Math.max(KHUC, daVe), dangO < 0 ? 1e9 : dangO - 1))); canh.hidden = dauVe === 0; veDau();
      if (!ht.tin.length) trong.append(h("p", { class: "nho giua" }, p ? "Gõ @ để gọi đúng người. Không gọi ai thì một người trả lời thay cả team." : soan.trong() ? "Cuộc này chưa có tin nào." : "Câu của anh chị nằm ở ô soạn, sửa rồi gửi."));
      if (tin && toiTin(tin)) { /* đã tới đúng câu */ } else if (choCu !== null) cuon.scrollTop = cuoi = choCu; else veCuoi();
      chay.splice(0).forEach((v) => { v.batKip(); theoDoi(v); });
      if (!document.hidden) ds.daDoc(m);
    } catch (e) { if (ma === m) trong.replaceChildren(khoiLoi(e, () => mo(m))); } finally { clearTimeout(cho); }
  }

  // them: {trich} đoạn đang hỏi, {noi} nối vào câu đang làm, {lenh} câu gõ bằng dấu /, {thoai} đang gọi thoại
  async function gui(chu, tep, { trich, noi, lenh, ...them } = {}) {
    bao_.replaceChildren(); bam = true;
    const luc = ma;
    if (!luc) { trong.replaceChildren(); manChao(false); }
    trong.querySelector(":scope > .nho.giua")?.remove();
    const tam = themNguoi({ chu, tep, trich, noi, lenh: lenh?.ma, luc: Date.now() });
    tam.classList.add("dang-gui");
    veCuoi();
    try {
      const trang = Object.assign({}, ...await Promise.all(gop.kemGui.map((f) => f())), trich && { trich }, lenh && { lenh });
      if (!luc) {
        await sapMo;
        const moi = String((await goi("POST", duAn ? `/du-an/${duAn.ma}/cuoc` : voi ? `/chuyen-gia/${voi.ma}/cuoc` : "/hoi-thoai")).ma);
        if (ma !== null) return;
        ma = moi; soan.doiKhoa(`${phien.boNao}.${ma}`); diToi(ma);
      }
      const guiCho = ma, r = await goi("POST", `/hoi-thoai/${encodeURIComponent(ma)}/${noi && luot ? "noi" : "tin"}`, { chu, tep, trang, ...them });
      ds.lamMoi();
      if (ma !== guiCho) return r;
      tam.replaceWith(themNguoi(r.tin_nguoi));
      for (const t of [r.tin_zero, ...(r.tin_khac || [])].filter(Boolean)) theoDoi(themZero(t, []));
      return r;
    } catch (e) {
      tam.remove();
      if (e instanceof LoiGoi) bao_.replaceChildren(khoiLoi(e));
      throw e;
    }
  }

  async function theoDoi(v) {
    if (luot && !phong) { v.xepHang(true); dsCho.push(v); return; }
    const huy = (cung.size && dangXem) || (dangXem = new AbortController()), cuoc = ma, ten = v.tin.ai?.ten || "Zero";
    tuMinh = true;
    luot = v; cung.add(v); soan.chay(true); ds.dangChay(cuoc, true); noi.textContent = ten + " đang trả lời";
    const tin = await theoLuong(cuoc, v, huy.signal, (sk) => {
      if (sk.kieu === "the" && sk.the.trang_thai === "cho") { noi.textContent = "Zero hỏi: " + sk.the.nhan; if (document.hidden) datTieuDe({ can: true }); }
      else if (sk.kieu === "kiem") noi.textContent = "Zero đang kiểm lại câu trả lời";
      else if (sk.kieu === "ten") ds.datTen(cuoc, sk.ten);
      else if (sk.kieu === "mang" && sk.ten === "dich") { const t = ds_.find((x) => x.ma === v.tin.ma); if (t) { t.mang = { ...t.mang, dich: sk.du }; veDau(); } }
    });
    if (!tin) return;
    Object.assign(ds_.find((t) => t.ma === tin.ma) || {}, tin); veDau();
    cung.delete(v); luot = [...cung].at(-1) || null; ds.lamMoi();
    if (luot) return;
    const sau = dsCho.shift();
    if (sau) { sau.xepHang(false); theoDoi(sau); return; }
    soan.chay(false); ds.dangChay(cuoc, false);
    noi.textContent = tin.trang_thai === "xong" ? ten + " đã trả lời xong" : tin.trang_thai === "dung" ? "Đã dừng" : "Zero gặp lỗi";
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
    if (tuMinh || dau === null) { dau = moi; tuMinh = false; } else if (moi !== dau) mo(m, { giu: true });
  }

  soan.cuoc = () => ma; soan.moLai = () => mo(ma, { giu: true }); soan.veTin = (r) => { bam = true; themNguoi(r.tin_nguoi); theoDoi(themZero(r.tin_zero, [])); };
  viec.moLai = () => mo(ma, { giu: true }); viec.themCau = soan.veTin;
  return { el: vo, soan, mo, thoat, xemDau, get ma() { return ma; } };
}
