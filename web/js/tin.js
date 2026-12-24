// Một tin trong cuộc trò chuyện: bước đã làm, thẻ hỏi, chữ chạy dần, dòng "Đã nhớ", nút Sao chép và Chưa đúng.
import { h, bieu, nut, nutHinh, khoiLoi, chepChu, baoLoi, lucNao, baoLau } from "./dom.js";
import { goi, lay, laAnh } from "./goi.js";
import { veVao, anhTep, nutTep } from "./markdown.js";
import { gop } from "./mang.js";
import { anhCg } from "./luong.js";

const TEN_O = { command: "Lệnh", file_path: "Tệp", path: "Đường dẫn", url: "Địa chỉ", query: "Tìm", pattern: "Mẫu tìm", content: "Nội dung",
  old_string: "Chữ cũ", new_string: "Chữ mới", prompt: "Lời giao", description: "Mô tả" };
const chuGiaTri = (v) => (typeof v === "string" ? v : JSON.stringify(v, null, 2));

function veThamSo(o) {
  if (o == null || o === "") return h("p", { class: "nho" }, "Không có.");
  if (typeof o !== "object" || Array.isArray(o)) return h("pre", { tabindex: "0" }, chuGiaTri(o));
  const cap = Object.entries(o);
  if (!cap.length) return h("p", { class: "nho" }, "Không kèm thông tin nào.");
  return h("dl", { class: "tham-so" }, cap.map(([k, v]) => [h("dt", {}, TEN_O[k] || k.replaceAll("_", " ")), h("dd", {}, chuGiaTri(v))]));
}

const cham = () => h("span", { class: "cham", "aria-hidden": "true" }, h("i"), h("i"), h("i"));

const CHUA_CHAY = { het_han: "hết hạn, chưa chạy", cho_muon: "chưa chạy, đang chờ bấm", dong_y: "bấm sau, chạy ở câu dưới" };

function veBuoc(b, cu, the) {
  const el = cu || h("details", {}, h("summary"), h("div", { class: "buoc-than" }));
  const loi = b.trang_thai === "loi", khong = b.trang_thai === "tu_choi";
  const ghi = loi ? "lỗi" : khong ? CHUA_CHAY[the?.trang_thai] || "đã từ chối" : the?.trang_thai === "dong_y" ? "đã đồng ý" : "";
  el.className = "buoc " + b.trang_thai;
  el.children[0].replaceChildren(b.trang_thai === "dang" ? h("span", { class: "xoay" }) : bieu(loi ? "canh_bao" : khong ? "dong" : "xong", 14),
    h("span", { class: "buoc-nhan" }, b.nhan), ...(ghi ? [h("span", { class: "buoc-ghi" }, ghi)] : []), bieu("mui_ten", 14));
  const than = el.children[1];
  than.replaceChildren(h("h4", {}, "Đã gửi"), veThamSo(b.tham_so));
  if (b.trang_thai !== "dang") than.append(h("h4", {}, loi ? "Lỗi" : "Kết quả"), typeof b.ket_qua === "object" ? veThamSo(b.ket_qua) : h("pre", { tabindex: "0" }, b.ket_qua || "Không có gì trả về."));
  return el;
}

const XU_LY = { dong_y: "Đã đồng ý", khong: "Đã từ chối", het_han: "Hết hạn, chưa chạy" };

const conBam = (t) => t.trang_thai === "cho" || t.trang_thai === "cho_muon";

export function veThe(t, traLoi) {
  if (!conBam(t)) {
    return h("details", { class: "buoc the-xong" }, h("summary", {}, bieu(t.trang_thai === "dong_y" ? "xong" : "dong", 14),
      h("span", { class: "buoc-nhan" }, `${XU_LY[t.trang_thai]}: ${t.nhan}`), bieu("mui_ten", 14)), h("div", { class: "buoc-than" }, veThamSo(t.tham_so)));
  }
  const bam = (dongY) => async () => {
    khoa(true);
    try { await traLoi(t, dongY); } catch (e) { khoa(false); baoLoi(e); }
  };
  const nutCo = nut("Đồng ý", bam(true), { kieu: "nut-xac-nhan" }), nutKhong = nut("Không", bam(false));
  const khoa = (k) => { nutCo.disabled = nutKhong.disabled = k; };
  return h("section", { class: "the-hoi", "aria-label": "Zero hỏi trước khi làm" },
    h("div", { class: "the-dau" }, bieu("hoi", 20), h("strong", {}, t.nhan)),
    t.trang_thai === "cho_muon" && h("p", { class: "the-muon" }, `Chưa làm. Bấm được tới ${lucNao(+new Date(t.luc) + 864e5, true)}.`),
    ...(t.cong_cu === "Bash" ? [h("p", { class: "nho" }, "Đồng ý là cho làm đúng một lần này."), h("details", { class: "viec-xong" }, h("summary", {}, bieu("mui_ten", 16), "Xem lệnh máy"), veThamSo(t.tham_so))]
      : [h("p", { class: "nho" }, "Bấm Đồng ý thì Zero chạy đúng những dòng này:"), veThamSo(t.tham_so)]), h("div", { class: "hang" }, nutCo, nutKhong));
}

// Đoạn dán dài đi trong câu như một khối có rào: hiện gọn thành thẻ, bấm mới mở ra
const RAO_DAI = /(^|\n\n)(`{3,})\n([\s\S]*?)\n\2(?=\n\n|$)/g;
function veChuNguoi(chu) {
  const ra = [];
  let cuoi = 0;
  for (const m of chu.matchAll(RAO_DAI)) {
    if (m[3].length < 600 && m[3].split("\n").length < 12) continue;
    ra.push(chu.slice(cuoi, m.index).trim(), h("details", { class: "doan-dan" }, h("summary", {}, bieu("chep", 15), h("span", {}, m[3].trim().split("\n")[0]), h("small", {}, `${m[3].length.toLocaleString("vi-VN")} chữ`)), h("pre", { tabindex: "0" }, m[3])));
    cuoi = m.index + m[0].length;
  }
  return [...ra, chu.slice(cuoi).trim()].filter(Boolean);
}

const TEN_LENH = { plan: "ke-hoach", goal: "muc-tieu" }; // tên người dùng thấy, khi khác mã nằm trong sổ

// khung: {tuaLai(tin)}, trống ở trang chỉ xem
export function veTinNguoi(tin, khung) {
  const ai = tin.nguoi && h("p", { class: "tin-ai" }, tin.nguoi);
  const chu = h("div", { class: "bong-nguoi" }, tin.lenh && h("span", { class: "tin-lenh" }, "/" + (TEN_LENH[tin.lenh] || tin.lenh)), h("div", { class: "van-tho" }, veChuNguoi(tin.chu || "")));
  const chep = nut("Sao chép", () => chepChu(tin.chu, chep), { bt: "chep", kieu: "nut-chu" });
  return h("article", { class: "tin nguoi", "aria-label": "Tin của " + (tin.nguoi || "anh chị") }, ai,
    tin.theo_lich && h("p", { class: "tin-lich" }, bieu("viec", 14), `Việc theo lịch, hẹn ${lucNao(tin.theo_lich.hen, true)}${tin.theo_lich.tre ? ", chạy trễ" : ""}`),
    tin.trich && h("blockquote", { class: "tin-trich", title: tin.trich }, tin.trich.replace(/\s+/g, " ")), tin.tep?.length ? h("div", { class: "tep-gui" }, tin.tep.map((d) => (laAnh(d) ? anhTep(d) : nutTep(d)))) : null,
    tin.chu && chu, h("div", { class: "tin-nut" }, tin.noi && h("span", { class: "nho" }, "Nối vào câu đang làm"), tin.chu && chep, khung?.tuaLai && tin.ma && !tin.noi && !tin.theo_lich && nut("Sửa và hỏi lại", () => khung.tuaLai(tin), { bt: "sua", kieu: "nut-chu", title: "Sửa câu này rồi hỏi lại trong một cuộc mới, cuộc cũ còn nguyên" }), h("time", {}, lucNao(tin.luc, true))));
}

// ---------- cảm xúc: "Chưa tốt" và "Sai" thì mở luôn ô sửa để Zero học ----------
export const CAM_XUC = { dung_y: ["\u{1F44D}", "Đúng ý"], thich: ["\u2764\uFE0F", "Thích"], vui: ["\u{1F604}", "Vui"], bat_ngo: ["\u{1F62E}", "Bất ngờ"], chua_tot: ["\u{1F615}", "Chưa tốt"], sai: ["\u{1F44E}", "Sai"] };
function nutCamXuc(tin, canSua) {
  const n = h("button", { type: "button", class: "nut-chu cam-xuc", "aria-haspopup": "menu", onclick: mo });
  const ve = () => { const c = CAM_XUC[tin.cam_xuc], ten = c ? "Đã thả: " + c[1] : "Thả cảm xúc"; n.replaceChildren(c ? h("span", {}, c[0]) : bieu("mat_cuoi", 16)); n.title = ten; n.setAttribute("aria-label", ten); };
  async function chon(k) {
    const cu = tin.cam_xuc;
    tin.cam_xuc = cu === k ? "" : k; ve();
    try { await goi("POST", `/tin/${tin.ma}/cam-xuc`, { ten: tin.cam_xuc }); } catch (e) { tin.cam_xuc = cu; ve(); return baoLoi(e); }
    if (["chua_tot", "sai"].includes(tin.cam_xuc)) canSua();
  }
  function mo() {
    const m = h("div", { class: "cam-xuc-bang", popover: "auto", role: "menu" }, Object.entries(CAM_XUC).map(([k, [hinh, ten]]) => h("button", { type: "button", role: "menuitemradio", "aria-checked": String(tin.cam_xuc === k), title: ten, "aria-label": ten, onclick: () => { m.hidePopover(); chon(k); } }, hinh)));
    m.addEventListener("toggle", (e) => { if (e.newState === "closed") m.remove(); });
    document.body.append(m); m.showPopover();
    const b = n.getBoundingClientRect(), r = m.getBoundingClientRect();
    m.style.left = Math.max(8, Math.min(b.left, innerWidth - r.width - 8)) + "px"; m.style.top = Math.max(8, b.top - r.height - 6) + "px";
    m.firstChild.focus({ focusVisible: false });
  }
  ve();
  return n;
}

function nutGhim(tin, khung) {
  const n = nutHinh("cam", "Ghim câu trả lời này", async () => {
    try { await goi("POST", `/tin/${tin.ma}/ghim`, { bat: !tin.ghim }); } catch (e) { return baoLoi(e); }
    tin.ghim = !tin.ghim; ve(); khung.doiGhim?.(tin);
  }, { class: "nho-hinh" });
  const ve = () => { n.setAttribute("aria-pressed", String(!!tin.ghim)); n.title = tin.ghim ? "Bỏ ghim" : "Ghim câu trả lời này"; n.setAttribute("aria-label", n.title); };
  ve();
  return n;
}

// Zero tự kiểm trước khi giao: dấu nhỏ ở chân tin, bấm vào xem đã nghi gì, sửa gì.
const DANG_KIEM = { dang: "Đang kiểm lại", viet_lai: "Đang sửa chỗ chưa đúng", lam_not: "Đang làm nốt phần còn thiếu" };
const DAU_KIEM = { dat: "Đã kiểm", da_sua: "Đã kiểm và sửa", con_nghi: "Chưa chắc", bo_qua: "Chưa kiểm xong" };
const LOI_KIEM = {
  dat: (k) => (k.dieu.length ? "Zero nghi mấy chỗ dưới đây, một model khác đối chiếu lại với các bước đã chạy thì thấy đúng." : "Một model khác đã đối chiếu câu trả lời với các bước đã chạy, không thấy chỗ sai."),
  da_sua: () => "Bản đầu có chỗ sai. Zero đã viết lại một lần, không làm lại việc nào.",
  con_nghi: (k) => (k.dung ? "Anh chị bấm Dừng lúc Zero đang sửa chỗ chưa chắc này." : "Zero đã xem lại mà vẫn thấy chỗ chưa chắc."),
  bo_qua: (k) => (k.dung ? "Anh chị bấm Dừng lúc Zero đang kiểm lại. Câu trả lời đã viết xong và giữ nguyên." : "Lượt kiểm bị dừng hoặc quá lâu nên chưa xong. Câu trả lời giữ nguyên như lúc đầu."),
};
const canNoi = (k) => k.ket_qua === "con_nghi" || (k.ket_qua === "bo_qua" && k.dieu.length > 0); // code đã nghi mà chưa ai soát lại thì cũng phải nói
const loiNghi = (k) => (k.dieu.findLast((d) => d.loai === "model") || k.dieu.at(-1))?.chi_tiet;

function veKiem(k) {
  const truoc = k.truoc && h("div", { class: "van-ban" });
  if (truoc) veVao(truoc, k.truoc);
  const dieu = canNoi(k) ? k.dieu.filter((d) => d.chi_tiet !== loiNghi(k)) : k.dieu; // điều chính đã hiện ngay trên câu trả lời
  return h("div", { class: "kiem-than" }, h("p", {}, LOI_KIEM[k.ket_qua](k)), dieu.length > 0 && h("ul", {}, dieu.map((d) => h("li", {}, d.chi_tiet))),
    truoc && h("details", {}, h("summary", {}, bieu("mui_ten", 14), "Xem bản đầu"), truoc), k.ms > 1500 && h("p", { class: "nho" }, `Kiểm mất ${baoLau(k.ms)}.`));
}

// Việc dài làm theo mục: một thanh tiến độ cho cả việc, mở ra xem từng mục.
const MUC = { xong: ["xong", "Xong"], bo: ["canh_bao", "Bỏ qua"], cho: ["lich", "Chưa làm"] };
function taoDai() {
  const ten = h("strong", {}), dem = h("span", { class: "nho" }), thanh = h("progress", {}), cho = h("p", { class: "nho" }), ds = h("ul", { class: "ds-muc", tabindex: "0" });
  let d;
  const docMuc = async () => {
    try {
      ds.replaceChildren(...(await lay(`/viec-dai/${d.ma}/muc`)).map((m) => h("li", { class: m.trang_thai }, bieu(MUC[m.trang_thai][0], 14),
        h("span", {}, m.ten, h("span", { class: "an-mat" }, `, ${MUC[m.trang_thai][1]}`), m.ket_qua && h("span", { class: "nho" }, m.ket_qua)))));
    } catch (e) { ds.replaceChildren(h("li", {}, e.message)); }
  };
  const mo = h("details", { ontoggle: () => { if (mo.open) docMuc(); } }, h("summary", { class: "nut-chu" }, bieu("mui_ten", 14), "Xem từng mục"), ds);
  const el = h("section", { class: "viec-dai", "aria-label": "Tiến độ" }, h("div", { class: "dai-dau" }, ten, dem), thanh, cho, mo);
  return { el, ve(moi) {
    d = moi;
    const bo = d.bo.length;
    ten.textContent = d.ten;
    dem.textContent = `${d.xong} trên ${d.tong} mục` + (bo ? `, bỏ qua ${bo}` : "");
    thanh.max = d.tong; thanh.value = d.xong + bo; thanh.setAttribute("aria-label", dem.textContent);
    cho.textContent = d.cho; cho.hidden = !d.cho;
    el.classList.toggle("dung", d.trang_thai === "dung");
    if (mo.open) docMuc();
  } };
}

const NGHI_LAI = 5000, LAU = 15; // mili giây chữ đứng yên thì là đang nghĩ tiếp; giây chưa có chữ nào thì nói thêm một câu
const itDong = matchMedia("(prefers-reduced-motion: reduce)");

// viec: {sua(tin, dung_la), thuLai(tin), traLoiThe(the, dong_y) trả về việc làm tiếp nếu bấm muộn, boCho(tin), doi(), voi() mã chuyên gia của cuộc, chiXem: chỉ để đọc}
export function taoTinZero(tin, the, viec) {
  const oBuoc = h("div", { class: "cac-buoc" }), oThe = h("div", { class: "cac-the" }), oDai = h("div"), oDau = h("div"), oNghi = h("div"), oChu = h("div", { class: "van-ban" }), oDuoi = h("div", { class: "tin-duoi" });
  const ten = tin.ai?.ten || "Zero", oAi = tin.ai && tin.ai.ma !== viec.voi?.() && h("p", { class: "tin-ai" }, anhCg(tin.ai, "nho"), ten);
  const el = h("article", { class: "tin zero", "aria-label": "Tin của " + ten }, oAi, oDai, oDau, oBuoc, oThe, oNghi, oChu, oDuoi);
  const buocEl = new Map(), buocCo = new Map(), theCo = new Map(the.map((t) => [t.ma, t]));
  let dich = tin.chu || "", hien = dich.length, khung = 0, dongHo = 0, matNoi = false, doiLuot = false, tu = tin.luc, kip = 0, dangKiem = "", yNghi = "", henY = 0, nho = tin.bai_hoc || [], lucChu = 0, vePha = () => {}; // yNghi: câu Zero vừa nghĩ tới, có chữ hay sang việc khác là bỏ; lucChu: chữ vừa tới lúc nào, 0 là sau đó đã sang việc khác
  const dang = () => tin.trang_thai === "dang", boY = () => { clearTimeout(henY); yNghi = ""; };

  const veDau = () => oDau.replaceChildren(...gop.dauTin.map((f) => f(tin, viec)).filter(Boolean));

  let dai = null;
  const veDai = (d) => { if (!d) return; if (!dai) { dai = taoDai(); oDai.append(dai.el); } dai.ve(d); };

  function themBuoc(b) {
    const cu = buocEl.get(b.ma);
    buocCo.set(b.ma, b);
    const e = veBuoc(b, cu, [...theCo.values()].find((t) => t.buoc === b.ma));
    if (!cu) { buocEl.set(b.ma, e); oBuoc.append(e); }
    if (buocEl.size === 5 && !cu) {
      oBuoc.classList.add("thu");
      const nutXem = h("button", { type: "button", class: "nut-chu xem-buoc", "aria-expanded": "false", onclick: () => {
        const thu = oBuoc.classList.toggle("thu");
        nutXem.setAttribute("aria-expanded", String(!thu));
        demBuoc();
      } }, bieu("mui_ten", 14), h("span"));
      oBuoc.prepend(nutXem);
    }
    demBuoc();
  }
  const demBuoc = () => { const o = oBuoc.querySelector(".xem-buoc span"); if (o) o.textContent = oBuoc.classList.contains("thu") ? `Xem cả ${buocEl.size} bước` : `Thu gọn ${buocEl.size} bước`; };
  // Thẻ đã bấm xong thì nằm luôn trong dòng của bước đó, không hiện hai dòng cho một việc.
  const veCacThe = () => oThe.replaceChildren(...[...theCo.values()].filter((t) => conBam(t) || !buocCo.has(t.buoc)).map((t) => veThe(t, bamThe)));
  async function bamThe(t, dongY) {
    const noiTiep = await viec.traLoiThe(t, dongY);
    ra.the({ ...t, trang_thai: dongY ? "dong_y" : "khong" });
    noiTiep?.();
  }

  // Chữ tới theo từng cục; mỗi khung hình nhả một phần chỗ còn thiếu nên nhìn chạy đều mà không tụt lại sau.
  function buoc() {
    khung = 0;
    if (hien < dich.length) {
      hien = document.hidden || itDong.matches || performance.now() < kip ? dich.length : Math.min(dich.length, hien + Math.max(2, Math.ceil((dich.length - hien) / 10)));
      veVao(oChu, dich.slice(0, hien));
      viec.doi();
    }
    if (hien < dich.length) hen();
  }
  const hen = () => { if (!khung) khung = document.hidden ? setTimeout(buoc, 60) : requestAnimationFrame(buoc); };

  // Đang ở pha nào, đọc từ chính các sự kiện của câu này
  function pha() {
    if (matNoi) return "Mất kết nối, đang nối lại";
    if ([...theCo.values()].some((t) => t.trang_thai === "cho")) return "Đang đợi anh chị bấm";
    if (dangKiem) return DANG_KIEM[dangKiem];
    const b = [...buocCo.values()].findLast((x) => x.trang_thai === "dang");
    return b ? `${ten} đang làm: ${b.nhan}` : `${ten} đang ${lucChu && performance.now() - lucChu < NGHI_LAI ? "viết" : "nghĩ"}`;
  }

  function veDuoi() {
    clearInterval(dongHo); vePha = () => {};
    const k = !dang() && tin.kiem;
    oNghi.replaceChildren(...(k && canNoi(k) ? [h("p", { class: "con-nghi", role: "note" }, bieu("canh_bao", 16), h("span", {}, h("strong", {}, "Zero chưa chắc chỗ này: "), loiNghi(k)))] : []));
    oChu.classList.toggle("dang-sua", dang() && dangKiem !== "" && dangKiem !== "dang");
    const con = [];
    if (dang() && doiLuot) {
      con.push(h("div", { class: "dang-chay" }, "Làm ngay sau câu trên", nut("Bỏ câu này", () => viec.boCho(tin), { kieu: "nut-chu" })));
    } else if (dang()) {
      const oPha = h("span", { class: "pha" }), lau = h("span", { class: "nho" }), oY = h("p", { class: "y-nghi", "aria-hidden": "true" }), cauLau = h("p", { class: "nho", hidden: true }, `Câu này cần thêm thời gian. Anh chị cứ làm việc khác, ${ten} vẫn làm tiếp và câu trả lời sẽ nằm ở đây.`);
      vePha = () => { const p = pha(); if (oPha.textContent !== p) oPha.textContent = p; if (oY.textContent !== yNghi) oY.textContent = yNghi; oY.hidden = !yNghi; };
      const dem = () => { const g = Math.floor((Date.now() - new Date(tu)) / 1000); lau.textContent = g >= 3 ? baoLau(g * 1000) : ""; cauLau.hidden = g < LAU || dich !== "" || yNghi !== ""; vePha(); };
      dem(); dongHo = setInterval(() => (el.isConnected ? dem() : clearInterval(dongHo)), 1000);
      con.push(h("div", { class: "dang-chay" }, cham(), oPha, lau), oY, cauLau, ...nho.map(dongNho));
    } else {
      if (tin.trang_thai === "loi") con.push(khoiLoi({ loi: tin.loi || "Lượt này bị lỗi, Zero chưa làm xong.", cach_sua: tin.cach_sua }, tin.da_lai || viec.chiXem ? null : () => viec.thuLai(tin), tin.dai ? "Làm tiếp" : "Thử lại"));
      if (tin.trang_thai === "dung") con.push(h("div", { class: "hang" }, h("p", { class: "nho" }, "Đã dừng theo yêu cầu."), tin.dai?.trang_thai === "dung" && nut("Làm tiếp", () => viec.thuLai(tin), { bt: "thu_lai" })));
      if (tin.cat_cut && tin.trang_thai === "xong") con.push(h("div", { class: "hang" }, h("p", { class: "nho" }, "Câu trả lời dài quá mức một lần viết nên đứt ở cuối."), viec.gui && !viec.chiXem && nut("Viết tiếp", () => viec.gui("Viết tiếp đúng từ chỗ đang dở, không lặp lại phần đã viết.").catch(() => {}), { bt: "xuong" })));
      con.push(...nho.map(dongNho));
      if (tin.sua_cach) con.push(h("div", { class: "da-nho" }, bieu("bai_hoc", 16), h("span", { class: "ba-dong" }, h("strong", {}, `Đã ghi vào cách làm "${tin.sua_cach.ten}": `), tin.sua_cach.dung_la), h("a", { class: "nut-chu", href: "#/ky-nang/cach-lam:" + tin.sua_cach.ma }, "Xem")));
      const chep = nut("Sao chép", () => chepChu(tin.chu, chep), { bt: "chep", kieu: "nut-chu" });
      const sua = nut("Chưa đúng", () => moSua(sua), { bt: "bai_hoc", kieu: "nut-chu", title: "Dạy Zero làm đúng, lần sau nhớ" });
      const tuDung = k?.dung && k.ket_qua === "bo_qua", oKiem = h("div", { hidden: true }), dauKiem = k?.model && h("button", { type: "button", class: "nut-chu dau-kiem " + (tuDung ? "da-dung" : k.ket_qua), "aria-expanded": "false", onclick: () => {
        oKiem.hidden = !oKiem.hidden;
        if (!oKiem.firstChild) oKiem.append(veKiem(k));
        dauKiem.setAttribute("aria-expanded", String(!oKiem.hidden));
      } }, bieu(k.ket_qua === "dat" || k.ket_qua === "da_sua" ? "xong" : tuDung ? "dung" : "canh_bao", 14), tuDung ? "Anh chị đã dừng kiểm" : DAU_KIEM[k.ket_qua]);
      con.push(h("div", { class: "tin-nut" }, tin.chu && chep, !viec.chiXem && [tin.trang_thai !== "loi" && sua, tin.chu && [nutCamXuc(tin, () => { if (!el.querySelector(".o-sua")) moSua(sua); }), nutGhim(tin, viec)], gop.nutTin.map((f) => f(tin, viec))], dauKiem, h("time", {}, [lucNao(tin.luc, true), baoLau(tin.ms)].filter(Boolean).join(" · "))), oKiem, ...(viec.chiXem ? [] : gop.duoiTin.map((f) => f(tin, viec)).filter(Boolean)), ...(tin.hoi_luu ? [hoiLuu(tin.hoi_luu)] : []));
    }
    oDuoi.replaceChildren(...con);
  }

  // Lời người dặn thì đã nhớ, rút lại được. Điều Zero tự rút ra mới là nháp, người bấm Nhớ mới dùng. Điều đã dặn mà vẫn sai thì nói thẳng.
  function dongNho(bh) {
    const o = h("div", { class: "da-nho" + (bh.lan ? " nhac-lai" : "") });
    const lam = (viecLam, xong) => async (e) => {
      const b = e.currentTarget; b.disabled = true;
      try { await viecLam(); xong(); } catch (x) { b.disabled = false; baoLoi(x); }
    };
    const ve = () => {
      if (bh.lan) return o.replaceChildren(bieu("thu_lai", 16), h("span", { class: "ba-dong" }, h("strong", {}, `Đã dặn rồi mà Zero vẫn sai, lần nhắc thứ ${bh.lan}: `), bh.dung_la),
        ...(bh.lan >= 3 ? [h("a", { class: "nut-chu", href: "#/bai-hoc" }, "Xem đề xuất")] : []));
      if (bh.bo) return o.replaceChildren(bieu("dong", 16), h("span", {}, "Đã bỏ, Zero không giữ bài học này."), nut("Nhớ lại", lam(() => goi("POST", `/bai-hoc/${bh.ma}/lay-lai`), () => { bh.bo = false; ve(); }), { kieu: "nut-chu" }));
      const bo = lam(() => goi("DELETE", "/bai-hoc/" + bh.ma), () => { bh.bo = true; ve(); });
      const nhan = lam(() => goi("PATCH", "/bai-hoc/" + bh.ma, { bat: true }), () => { bh.bat = true; ve(); });
      o.replaceChildren(bieu("bai_hoc", 16), h("span", { class: "ba-dong" }, h("strong", {}, bh.bat ? "Đã nhớ: " : "Zero đề nghị nhớ: "), bh.dung_la),
        ...(bh.bat ? [nut("Hoàn tác", bo, { kieu: "nut-chu" })] : [nut("Nhớ", nhan, { kieu: "nut-chu" }), nut("Bỏ", bo, { kieu: "nut-chu" })]));
    };
    ve();
    return o;
  }

  // Loại việc này làm mấy lần rồi: hỏi đúng một lần có lưu thành cách làm không.
  function hoiLuu(c) {
    const o = h("div", { class: "da-nho hoi-luu" });
    const tra = (luu) => async () => {
      o.querySelectorAll("button").forEach((b) => { b.disabled = true; });
      try { await goi("POST", "/cach-lam/" + c.ma, { luu }); } catch (e) { baoLoi(e); if (e.ma !== 409) return o.querySelectorAll("button").forEach((b) => { b.disabled = false; }); }
      tin.hoi_luu = null;
      o.replaceChildren(bieu(luu ? "xong" : "dong", 16), h("span", {}, luu ? "Đã lưu. Lần sau Zero làm theo cách này." : "Zero không hỏi lại việc này nữa."), ...(luu ? [h("a", { class: "nut-chu", href: "#/bai-hoc" }, "Xem ở Bài học")] : []));
    };
    o.append(bieu("bai_hoc", 16), h("div", {}, h("p", {}, "Việc này làm mấy lần rồi. Lưu thành cách làm ", h("strong", {}, c.ten), " để lần sau làm y như vậy?"),
      h("details", {}, h("summary", { class: "nut-chu" }, bieu("mui_ten", 14), "Xem các bước"), h("p", { class: "ban-moi" }, c.cac_buoc)),
      h("div", { class: "hang" }, nut("Lưu", tra(true), { kieu: "nut-xac-nhan" }), nut("Không", tra(false)))));
    return o;
  }

  function moSua(nutSua) {
    const co = el.querySelector(".o-sua");
    if (co) { co.remove(); return; }
    const o = h("textarea", { rows: "2", placeholder: "Ví dụ: Giá phải viết 1.250.000đ, có dấu chấm" });
    const dong = () => { f.remove(); nutSua.focus(); }, nutGui = h("button", { type: "submit", class: "nut nut-xac-nhan" }, "Gửi");
    const f = h("form", { class: "o-sua", onsubmit: async (e) => {
      e.preventDefault();
      if (!o.value.trim()) return o.focus();
      f.querySelectorAll("button,textarea").forEach((x) => { x.disabled = true; });
      nutGui.replaceChildren(h("span", { class: "xoay" }), "Đang ghi");
      try { await viec.sua(tin, o.value.trim()); f.remove(); } catch (x) { f.querySelectorAll("button,textarea").forEach((y) => { y.disabled = false; }); nutGui.replaceChildren("Gửi"); baoLoi(x); }
    }, onkeydown: (e) => { if (e.key === "Escape") dong(); if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) f.requestSubmit(); } },
    h("label", {}, "Thế nào mới đúng?", o), h("p", { class: "nho" }, "Zero trả lời lại ngay và nhớ cho những lần sau."),
    h("div", { class: "hang" }, nutGui, nut("Thôi", dong)));
    el.append(f);
    o.focus();
    f.scrollIntoView({ block: "nearest" });
  }

  (tin.buoc || []).forEach(themBuoc);
  veDai(tin.dai); veDau(); veCacThe(); veVao(oChu, dich); veDuoi();

  const ra = {
    el, get tin() { return tin; },
    batKip() { kip = performance.now() + 500; }, // mở lại giữa lượt: phần đã trả lời hiện ngay, không gõ lại từ đầu
    xepHang(c) { if (doiLuot && !c) tu = Date.now(); doiLuot = c; veDuoi(); },
    nghi(y) { clearTimeout(henY); henY = setTimeout(() => { yNghi = y; lucChu = 0; vePha(); viec.doi(); }, 150); }, // chữ tới ngay sau thì thôi, khỏi chớp một dòng
    chu(them) { dich += them; boY(); lucChu = performance.now(); vePha(); if (dich.length > hien) hen(); },
    chuMoi() { lucChu = 0; boY(); dich = ""; hien = 0; veVao(oChu, ""); },
    dai(d) { veDai(d); viec.doi(); },
    mang(ten, du) { tin.mang = { ...tin.mang, [ten]: du }; veDau(); viec.doi(); },
    buoc(b) { lucChu = 0; boY(); themBuoc(b); vePha(); viec.doi(); },
    the(t) { theCo.set(t.ma, t); if (buocCo.has(t.buoc)) themBuoc(buocCo.get(t.buoc)); veCacThe(); veDuoi(); viec.doi(); },
    nho(bh) { nho = [...nho.filter((x) => x.ma !== bh.ma), bh]; veDuoi(); viec.doi(); },
    kiem(tt) { dangKiem = tt; veDuoi(); viec.doi(); },
    mat(m) { if (m !== matNoi) { matNoi = m; veDuoi(); } },
    xong(t) {
      tin = t; nho = t.bai_hoc || nho;
      for (const c of theCo.values()) if (c.trang_thai === "cho") c.trang_thai = "het_han";
      cancelAnimationFrame(khung); clearTimeout(khung); khung = 0;
      dich = t.chu || ""; hien = dich.length;
      (t.buoc || []).forEach(themBuoc);
      veDai(t.dai); veDau();
      veCacThe(); veVao(oChu, dich); veDuoi(); viec.doi();
    },
  };
  return ra;
}
