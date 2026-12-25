// Cột các cuộc trò chuyện: tìm, mở, đổi tên tại chỗ, ghim và kéo xếp, chưa đọc, cất, thùng rác 30 ngày.
import { h, bieu, nut, bao, baoLoi, lucNao, hoiXoa, gonTen } from "./dom.js";
import { goi, lay, phien } from "./goi.js";
import { thucDon } from "./tep/xem.js";
import { oDuAn, chuyenDuAn } from "./du-an.js";

const CHUA_TEN = "Cuộc trò chuyện mới", TEN_KHO = { cat: "Đã cất", rac: "Thùng rác" };
const duong = (ma) => "/hoi-thoai/" + encodeURIComponent(ma), CUOC = (ma) => "/cuoc/" + encodeURIComponent(ma);

// baoTen(ten): tên cuộc đang mở, để thanh trên hiện theo
export function taoDsHoiThoai(moCuoc, baoTen) {
  let ds = [], cua = null, kho = "", chon = null, // cua: đang xem các cuộc với chuyên gia này, trống là với Zero; kho: "" | "cat" | "rac"
    tenChon = null, hen = 0, lanTai = 0, dangSua = null, keo = null, moViec = false, daTai = false; // moViec: nhóm việc Zero tự làm đang mở; daTai: đã có danh sách lần đầu
  const moiCua = () => (cua ? (cua.duAn ? "da." : "cg.") + cua.ma : null); // cuộc mới ở chỗ đang xem
  const oTim = h("input", { type: "search", placeholder: "Lọc các cuộc", "aria-label": "Lọc danh sách cuộc, tìm cả trong nội dung", oninput: () => { clearTimeout(hen); hen = setTimeout(lamMoi, 200); } });
  const khung = h("div", { class: "ht-ds", style: "visibility:hidden" });
  const nutMoi = nut("Cuộc mới", () => moCuoc(moiCua()), { bt: "them", kieu: "nut-moi" });
  const oCua = h("div", { class: "ht-cua", hidden: true }), oKho = h("div", { class: "ht-kho" }), duAn = oDuAn();
  const el = h("aside", { class: "cot-ht", "aria-label": "Các cuộc trò chuyện" }, oCua, h("div", { class: "ht-dau" }, nutMoi, oTim), h("div", { class: "ht-cuon" }, duAn.el, khung, oKho)); // hai hộp này chỉ thành hộp thật ở điện thoại: nút mới và ô lọc chung một hàng, phần còn lại cuộn chung

  const tim = (ma) => ds.find((c) => c.ma === ma);
  // Thay bằng bản mới chứ không sửa vào `c`: dòng đang đổi tên còn cần tên cũ để trả lại khi lỗi.
  function doi(ma, moi) {
    ds = ds.map((c) => (c.ma === ma ? { ...c, ...moi } : c));
    if (moi.ten && ma === chon) tenChon = moi.ten;
    if (dangSua === null) ve();
  }
  const datTen = (ma, ten) => doi(ma, { ten });
  const nhom = (c) => {
    if (kho) return TEN_KHO[kho];
    if (c.ghim && !oTim.value) return "Đã ghim";
    const n = Math.round((new Date().setHours(0, 0, 0, 0) - new Date(c.luc).setHours(0, 0, 0, 0)) / 864e5);
    return n <= 0 ? "Hôm nay" : n === 1 ? "Hôm qua" : n <= 7 ? "7 ngày qua" : "Cũ hơn";
  };

  const lam = (ma, than, noi, nguoc) => async () => {
    try { await goi("PATCH", CUOC(ma), than); } catch (e) { return baoLoi(e); }
    if (noi) bao(noi, { hoanTac: async () => { await goi("PATCH", CUOC(ma), nguoc); await lamMoi(); } });
    lamMoi();
  };
  const taiVe = (c) => `/api${duong(c.ma)}/xuat?bo_nao=${phien.boNao}`;
  const viec = (c) => kho === "rac" ? [["thu_lai", "Lấy lại", () => layLai(c)], ["xoa", "Xoá hẳn", () => hoiXoa(`Xoá hẳn "${c.ten}"?`, "Mọi tin trong cuộc này mất luôn, không lấy lại được. Tệp Zero đã làm vẫn còn ở trang Tệp.", "Xoá hẳn", async () => { await goi("DELETE", CUOC(c.ma)); lamMoi(); })]]
    : c.nguoi ? [["cam", c.ghim ? "Bỏ ghim" : "Ghim lên đầu", lam(c.ma, { ghim: !c.ghim })], ["tai_ve", "Xuất ra tệp", taiVe(c)]] : [["sua", "Đổi tên", () => { dangSua = c.ma; ve(); }], ["cam", c.ghim ? "Bỏ ghim" : "Ghim lên đầu", lam(c.ma, { ghim: !c.ghim })], ["cham", c.chua_doc ? "Đánh dấu đã đọc" : "Đánh dấu chưa đọc", lam(c.ma, { da_doc: c.chua_doc })],
      ["thu_muc", c.du_an ? "Chuyển dự án" : "Đưa vào dự án", () => chuyenDuAn(c, lamMoi)], ["tai_ve", "Xuất ra tệp", taiVe(c)], ["cat", c.cat_luc ? "Đưa ra lại" : "Cất đi", lam(c.ma, { cat: !c.cat_luc }, c.cat_luc ? `Đã đưa ra lại "${gonTen(c.ten)}".` : `Đã cất "${gonTen(c.ten)}".`, { cat: !!c.cat_luc })], ["xoa", "Xoá", () => xoa(c)]];

  function veDong(c) {
    const ten = c.ten || CHUA_TEN;
    if (dangSua === c.ma) {
      let xong = false;
      const o = h("input", { type: "text", value: c.ten || "", "aria-label": "Tên mới", maxlength: "200", class: "ht-sua" });
      const thoi = async (ghi) => {
        if (xong) return; xong = true; dangSua = null;
        const moi = o.value.trim();
        if (!ghi || !moi || moi === c.ten) return ve();
        datTen(c.ma, moi);
        try { await goi("PATCH", duong(c.ma), { ten: moi }); } catch (e) { datTen(c.ma, c.ten); baoLoi(e); }
        lamMoi(); // danh sách tải lại lúc đang gõ còn mang tên cũ
      };
      o.addEventListener("keydown", (e) => { if (e.isComposing) return; if (e.key === "Enter") thoi(true); if (e.key === "Escape") { e.stopPropagation(); thoi(false); } });
      o.addEventListener("blur", () => thoi(true));
      setTimeout(() => { o.focus(); o.select(); });
      return h("li", { class: "ht-dong" }, o);
    }
    const chuaDoc = c.chua_doc && !c.viec && c.ma !== chon && !c.dang_chay;
    const phu = c.doan || [c.nguoi, !cua && c.ten_du_an, !cua && c.chuyen_gia, oTim.value && c.cat_luc && "Đã cất", kho === "rac" ? `còn ${Math.max(1, Math.ceil(30 - (Date.now() - new Date(c.rac_luc)) / 864e5))} ngày` : lucNao(c.luc)].filter(Boolean).join(" · ");
    const li = h("li", { class: "ht-dong" + (c.ma === chon ? " dang-chon" : "") + (chuaDoc ? " chua-doc" : ""), "data-ma": c.ma },
      h("a", { href: "#/tro-chuyen/" + encodeURIComponent(c.ma) + (c.tin ? "/" + c.tin : ""), title: ten, "aria-current": c.ma === chon ? "page" : null },
        h("span", { class: "ht-ten" }, ten, chuaDoc && h("span", { class: "an-mat" }, ", chưa đọc")), c.dang_chay ? h("span", { class: "ht-chay" }, h("i"), "Đang làm") : h("span", { class: "ht-luc" + (c.doan ? " ht-doan" : "") }, phu)),
      !cua?.phong && h("span", { class: "ht-nut" }, thucDon("Việc với " + ten, "ba_cham", () => viec(c))));
    if (c.ghim && !kho && !oTim.value) keoXep(li);
    return li;
  }

  // Kéo một cuộc đang ghim lên xuống trong nhóm ghim
  function keoXep(li) {
    li.draggable = true;
    li.addEventListener("dragstart", (e) => { keo = li; e.dataTransfer.effectAllowed = "move"; li.classList.add("dang-keo"); });
    li.addEventListener("dragover", (e) => {
      if (!keo || keo.parentNode !== li.parentNode) return;
      e.preventDefault();
      if (keo !== li) li[e.offsetY > li.offsetHeight / 2 ? "after" : "before"](keo);
    });
    li.addEventListener("dragend", async () => {
      const ma = [...li.parentNode.children].map((x) => x.dataset.ma);
      li.classList.remove("dang-keo"); keo = null;
      ds = [...ma.map(tim), ...ds.filter((c) => !ma.includes(c.ma))];
      try { await goi("POST", "/cuoc/xep", { cuoc: ma }); } catch (e) { baoLoi(e); lamMoi(); }
    });
  }

  function ve() {
    const cuon = khung.scrollTop, con = [];
    let ten = "", ul;
    const tuLam = kho || oTim.value ? [] : ds.filter((c) => c.viec && !c.ghim); // chuông đã báo kết quả, ở đây chỉ để tìm lại
    for (const c of ds) {
      if (tuLam.includes(c)) continue;
      const n = nhom(c);
      if (n !== ten) con.push(h("h3", {}, (ten = n)), (ul = h("ul", {})));
      ul.append(veDong(c));
    }
    khung.replaceChildren(...(con.length ? con : [h("p", { class: "nho giua" }, oTim.value ? "Không thấy cuộc nào khớp." : kho === "rac" ? "Thùng rác trống. Cuộc đã xoá nằm đây 30 ngày." : kho ? "Chưa cất cuộc nào." : "Chưa có cuộc nào.")]));
    if (tuLam.length) khung.append(h("details", { class: "ht-viec", open: moViec || tuLam.some((c) => c.ma === chon), ontoggle: (e) => { moViec = e.target.open; } }, h("summary", {}, bieu("mui_ten", 14), "Việc Zero tự làm", h("small", {}, tuLam.length)), h("ul", {}, tuLam.map(veDong))));
    khung.scrollTop = cuon;
    oKho.replaceChildren(...(cua ? [] : kho ? [nut("Về danh sách", () => sangKho(""), { bt: "mui_ten", kieu: "nut-chu ht-ve" })] : [nut("Đã cất", () => sangKho("cat"), { bt: "cat", kieu: "nut-chu" }), nut("Thùng rác", () => sangKho("rac"), { bt: "xoa", kieu: "nut-chu" })]));
    duAn.hien(!cua && !kho && !oTim.value);
    if (chon) baoTen((tenChon = tim(chon)?.ten || tenChon) || CHUA_TEN);
  }
  function sangKho(k) { kho = k; ds = []; oTim.value = ""; ve(); lamMoi(); }

  async function layLai(c) { try { await goi("POST", duong(c.ma) + "/lay-lai"); } catch (e) { return baoLoi(e); } bao(`Đã lấy lại "${gonTen(c.ten)}".`); lamMoi(); }
  async function xoa(c) {
    const dangMo = c.ma === chon;
    try { await goi("DELETE", duong(c.ma)); } catch (e) { return baoLoi(e); }
    ds = ds.filter((x) => x.ma !== c.ma); ve();
    if (dangMo) moCuoc(moiCua());
    bao(`"${gonTen(c.ten || CHUA_TEN)}" đã vào thùng rác, giữ 30 ngày.`, { hoanTac: async () => { await goi("POST", duong(c.ma) + "/lay-lai"); await lamMoi(); if (dangMo) moCuoc(c.ma); } });
  }

  async function lamMoi() {
    const lan = ++lanTai, cungDuAn = daTai || lay("/du-an").catch(() => {}); // lần đầu thì hiện cùng lúc với khối Dự án nằm trên, để khối đó về sau không đẩy các cuộc xuống
    try {
      const r = cua?.phong ? (await lay("/team")).ds.map((p) => ({ ma: p.ma, ten: p.ten, luc: p.luc, dang_chay: p.dang })) : await lay((cua ? `/${cua.duAn ? "du-an" : "chuyen-gia"}/${cua.ma}/cuoc?` : `/hoi-thoai?kho=${kho}&`) + "tim=" + encodeURIComponent(oTim.value.trim()));
      if (!daTai) await cungDuAn;
      if (lan !== lanTai || keo) return;
      daTai = true; khung.style.visibility = "";
      ds = r.map((c) => ({ ...c, ma: String(c.ma) })); if (dangSua === null) ve();
    } catch (e) { if (lan === lanTai && !ds.length && e.ma !== 401) khung.style.visibility = "", khung.replaceChildren(h("p", { class: "nho giua" }, e.loi), nut("Thử lại", lamMoi)); }
  }
  // Cuộc khác còn chạy nền thì lâu lâu xem lại để dấu "Đang làm" tắt đúng lúc.
  setInterval(() => { if (!document.hidden && ds.some((c) => c.dang_chay && c.ma !== chon)) lamMoi(); }, 4000);

  return {
    el, lamMoi, datTen, ganDay: () => (cua || kho || oTim.value ? [] : ds.filter((c) => !c.viec && c.ma !== chon).sort((a, b) => (a.luc < b.luc ? 1 : -1)).slice(0, 3)), // cho Ctrl K
    viec: () => (tim(chon) ? viec(tim(chon)) : []),
    daDoc(ma) { goi("PATCH", CUOC(ma), { da_doc: true }).catch(() => {}); if (tim(ma)?.chua_doc) doi(ma, { chua_doc: false }); },
    cua(c) {
      if (c?.ma === cua?.ma) return;
      cua = c; ds = []; oTim.value = ""; kho = "";
      oCua.hidden = !c; nutMoi.hidden = oTim.hidden = !!c?.phong;
      oCua.replaceChildren(...(c ? [h("a", { class: "nut-chu", href: "#/tro-chuyen" }, bieu("mui_ten", 14), "Về Zero"), h("strong", {}, c.ten)] : []));
      khung.replaceChildren(); duAn.hien(!cua); lamMoi();
    },
    chon(ma) { if (ma !== chon) tenChon = null; chon = ma; if (dangSua === null) ve(); },
    dangChay(ma, co) { const c = tim(ma); if (c && c.dang_chay !== co) doi(ma, { dang_chay: co }); },
  };
}
