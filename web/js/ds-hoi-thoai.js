// Các cuộc trò chuyện. Hai dáng của cùng một danh sách: "Gần đây" trên thanh bên (chỉ tên, cuộc ghim đứng đầu), và trang Mọi cuộc (tìm, chọn nhiều cuộc để xoá, Đã cất, thùng rác 30 ngày). Cả hai mở, đổi tên tại chỗ, ghim và kéo xếp được.
import { h, bieu, nut, nutHinh, bao, baoLoi, hoiXoa, gonTen, khungDs, conTrong, datCon, toChu, choTim } from "./dom.js";
import { goi, lay, phien } from "./goi.js";
import { thucDon } from "./tep/xem.js";
import { oDuAn, chuyenDuAn } from "./du-an.js";
import { ngayGio } from "./ngay-gio.js";
import { troi } from "./troi.js";
import { gop } from "./mang.js";

const CHUA_TEN = "Cuộc trò chuyện mới", TEN_KHO = { cat: "Đã cất", rac: "Thùng rác" };
const duong = (ma) => "/hoi-thoai/" + encodeURIComponent(ma), CUOC = (ma) => "/cuoc/" + encodeURIComponent(ma);

const GAN = 40; // thanh bên bày bấy nhiêu cuộc, còn nữa thì "Xem tất cả"

// baoTen(ten, ma): tên của cuộc đang mở, để tiêu đề hiện theo. day: { goc, doiXong } thì là trang Mọi cuộc vẽ vào goc, bỏ trống là danh sách trên thanh bên; doiXong: vừa đổi gì thì thanh bên đọc lại
export function taoDsHoiThoai(moCuoc, baoTen, day) {
  let ds = [], cua = null, kho = "", chon = null, // cua: đang xem các cuộc với chuyên gia này, trống là với Zero; kho: "" | "cat" | "rac"
    tenChon = null, hen = 0, lanTai = 0, dangSua = null, keo = null, daTai = false; // daTai: đã có danh sách lần đầu
  const moiCua = () => (cua ? (cua.duAn ? "da." : "cg.") + cua.ma : null); // cuộc mới ở chỗ đang xem
  const oTim = h("input", { type: "search", placeholder: "Tìm trong các cuộc", "aria-label": "Lọc danh sách cuộc, tìm cả trong nội dung", oninput: () => { clearTimeout(hen); daChon.clear(); hen = setTimeout(() => { ghiTim(); lamMoi(); }, 200); } });
  // Chữ đang tìm nằm ở địa chỉ (?tim=...): mở một kết quả rồi bấm lùi thì vẫn còn các kết quả đó
  let khopVoi = ""; // các cuộc đang bày là kết quả của chữ này
  if (day) try { oTim.value = decodeURIComponent(/[?&]tim=([^&]*)/.exec(location.hash)?.[1] || ""); } catch { /* người gõ tay một dấu % */ }
  function ghiTim() {
    if (!day?.goc.isConnected) return;
    const [d, q = ""] = location.hash.split("?"), tim = oTim.value.trim(), kem = [tim && "tim=" + encodeURIComponent(tim), ...q.split("&").filter((x) => !x.startsWith("tim="))].filter(Boolean);
    history.replaceState(history.state, "", d + (kem.length ? "?" + kem.join("&") : ""));
  }
  const khung = h("div", { class: "ht-ds" + (day ? " ht-day" : ""), style: "visibility:hidden" });
  const oCua = h("div", { class: "ht-cua", hidden: true }), duAn = day ? null : oDuAn(); // khung đặt duAn.el vào dưới các trang
  const xemHet = h("a", { class: "ht-het", href: "#/cac-cuoc" }, "Xem tất cả");
  const noi = h("p", { class: "an-mat", role: "status" }); // việc đổi ngay trên màn thì mắt đã thấy, chỉ trình đọc màn hình cần nghe
  const el = h("aside", { class: "cot-ht", "aria-label": "Các cuộc trò chuyện" }, oCua, khung, xemHet, noi);
  // Trang Mọi cuộc: tích vài cuộc thì hàng viên lọc nhường chỗ cho việc làm được với chúng, cùng kiểu với trang Tệp
  let neo = null; // ô bấm gần nhất: Shift bấm ô khác là lấy cả dải ở giữa
  const daChon = new Set(), boChon = () => { const o = oThanh.contains(document.activeElement); daChon.clear(); ve(); if (o || document.activeElement === document.body) khung.querySelector(".tep-o:not([hidden]) input")?.focus({ preventScroll: true }); }, oThanh = h("div", { class: "hang tep-thanh" });
  let bayRa = [];
  function veThanh() {
    for (const ma of daChon) if (!tim(ma)) daChon.delete(ma);
    const loc = oThanh.parentNode, n = daChon.size;
    loc.classList.toggle("dang-tich", n > 0);
    if (n) oThanh.replaceChildren(...[h("strong", { role: "status" }, `Đã chọn ${n}`), bayRa.some((c) => !daChon.has(c.ma)) && nut(`Chọn hết ${bayRa.length}`, () => { bayRa.forEach((c) => daChon.add(c.ma)); ve(); }), nut(kho === "cat" ? "Đưa ra lại" : "Cất", (e) => { e.currentTarget.disabled = true; cat([...daChon].map(tim), !kho); }, { bt: "cat", kieu: "hep-hinh", title: kho === "cat" ? "Đưa ra lại" : "Cất" }), nut("Xoá", (e) => { e.currentTarget.disabled = true; xoa([...daChon].map(tim)); }, { bt: "xoa", kieu: "nut-nguy hep-hinh" }), nut("Bỏ chọn", boChon, { kieu: "nut-chu day" })].filter(Boolean));
  }
  if (day) {
    const k = khungDs({ nhan: "Lọc các cuộc", tim: oTim, nut: nut("Cuộc mới", () => moCuoc(null), { bt: "them", kieu: "nut-xac-nhan" }), doi: (ma) => { if (ma !== kho) { kho = ma; ds = []; coDs = false; daChon.clear(); if (daTai) { oTim.value = ""; ghiTim(); } khung.replaceChildren(); veThanh(); lamMoi(); } } });
    k.el.querySelector(".kd-loc").append(oThanh);
    k.ds.append(khung); day.goc.append(k.el);
    addEventListener("keydown", function phim(e) {
      if (!khung.isConnected) return removeEventListener("keydown", phim);
      if (e.key === "Escape" && daChon.size && !e.defaultPrevented && !(e.target === oTim && oTim.value) && !document.querySelector("dialog[open], :popover-open")) { e.preventDefault(); boChon(); }
    });
    k.datLoc([{ ma: "", ten: "Tất cả" }, { ma: "cat", ten: "Đã cất" }, { ma: "rac", ten: "Thùng rác" }]);
  }

  const tim = (ma) => ds.find((c) => c.ma === ma);
  // Thay bằng bản mới chứ không sửa vào `c`: dòng đang đổi tên còn cần tên cũ để trả lại khi lỗi.
  function doi(ma, moi) {
    ds = ds.map((c) => (c.ma === ma ? { ...c, ...moi } : c));
    if (moi.ten && ma === chon) tenChon = moi.ten;
    if (dangSua === null) ve();
  }
  const datTen = (ma, ten) => doi(ma, { ten });
  const doiXong = () => { day?.doiXong(); return lamMoi(); };
  // Đổi tên một cuộc: hiện ngay, hỏng thì trả tên cũ
  async function doiTen(ma, ten) {
    const cu = tim(ma)?.ten || tenChon; datTen(ma, ten);
    try { await goi("PATCH", duong(ma), { ten }); } catch (e) { datTen(ma, cu); baoLoi(e); }
    doiXong(); // danh sách tải lại lúc đang gõ còn mang tên cũ
  }
  const nhom = (c) => {
    if (kho) return TEN_KHO[kho];
    if (!day) return "Gần đây";
    if (khopVoi) return "Kết quả"; // xếp theo độ khớp thì không chia theo ngày
    if (c.ghim) return "Đã ghim";
    const n = Math.round((new Date().setHours(0, 0, 0, 0) - new Date(c.luc).setHours(0, 0, 0, 0)) / 864e5);
    return n <= 0 ? "Hôm nay" : n === 1 ? "Hôm qua" : n <= 7 ? "7 ngày qua" : "Cũ hơn";
  };

  // xong: câu báo kèm Hoàn tác; doc: câu chỉ để nghe
  const lam = (ma, than, xong, nguoc, doc) => async () => {
    try { await goi("PATCH", CUOC(ma), than); } catch (e) { return baoLoi(e); }
    if (doc) noi.textContent = doc;
    if (xong) bao(xong, { hoanTac: async () => { await goi("PATCH", CUOC(ma), nguoc); await doiXong(); } });
    doiXong();
  };
  const taiVe = (c) => `/api${duong(c.ma)}/xuat?bo_nao=${phien.boNao}`;
  let vuaGhim = null; // { ma, co }: cuộc vừa ghim hay bỏ ghim, khi danh sách mới về thì các dòng trượt sang chỗ mới thay vì nhảy
  const ghim = (c) => { const viec = lam(c.ma, { ghim: !c.ghim }, null, null, `${c.ghim ? "Đã bỏ ghim" : "Đã ghim"} ${c.ten || CHUA_TEN}`); return ["cam", c.ghim ? "Bỏ ghim" : "Ghim lên đầu", () => { vuaGhim = { ma: c.ma, co: !c.ghim }; return viec(); }]; };
  const viec = (c) => kho === "rac" ? [["thu_lai", "Lấy lại", () => layLai(c)], ["xoa", "Xoá hẳn", () => hoiXoa(`Xoá hẳn "${c.ten}"?`, "Mọi tin trong cuộc này mất luôn, không lấy lại được. Tệp Zero đã làm vẫn còn ở trang Tệp.", "Xoá hẳn", async () => { await goi("DELETE", CUOC(c.ma)); doiXong(); })]]
    : c.nguoi ? [ghim(c), ...gop.viecCuoc.map((f) => f(c)), ["tai_ve", "Xuất ra tệp", taiVe(c)]] : [["sua", "Đổi tên", () => { dangSua = c.ma; ve(); }], ghim(c), ["cham", c.chua_doc ? "Đánh dấu đã đọc" : "Đánh dấu chưa đọc", lam(c.ma, { da_doc: c.chua_doc }, null, null, `${c.chua_doc ? "Đã đọc" : "Chưa đọc"}: ${c.ten || CHUA_TEN}`)],
      ["thu_muc", c.du_an ? "Chuyển dự án" : "Đưa vào dự án", () => chuyenDuAn(c, doiXong)], ...gop.viecCuoc.map((f) => f(c)), ["tai_ve", "Xuất ra tệp", taiVe(c)], ["cat", c.cat_luc ? "Đưa ra lại" : "Cất đi", lam(c.ma, { cat: !c.cat_luc }, c.cat_luc ? `Đã đưa ra lại "${gonTen(c.ten)}".` : `Đã cất "${gonTen(c.ten)}".`, { cat: !!c.cat_luc })], ["xoa", "Xoá", () => xoa([c])]];

  // Mỗi cuộc một dòng dựng một lần, đổi gì sửa nấy: danh sách tải lại lúc nào cũng được mà không mất cú bấm đang dở, không mất chỗ con trỏ của người đang mở thực đơn
  const cacO = new Map(), cacNhom = new Map(); // mã cuộc → { li, a, k }; tên nhóm → [h3, ul]
  const soViec = h("small"), oViec = h("details", { class: "ht-viec" }, h("summary", {}, bieu("mui_ten", 14), "Việc Zero tự làm", soViec), h("ul"));
  function dungDong(ma) {
    const a = h("a"), tich = day && h("input", { type: "checkbox", onclick: (e) => { const ds_ = bayRa.map((c) => c.ma), [a, b] = [ds_.indexOf(neo), ds_.indexOf(ma)].sort((x, y) => x - y); for (const m of e.shiftKey && a >= 0 ? ds_.slice(a, b + 1) : [ma]) daChon[tich.checked ? "add" : "delete"](m); neo = ma; ve(); } }), li = h("li", { "data-ma": ma }, day && h("label", { class: "tep-o" }, tich), a, !cua?.phong && h("span", { class: "ht-nut" }, thucDon("Tuỳ chọn", "ba_cham", () => viec(tim(ma))))), o = { li, a, tich, k: "" };
    keoXep(li); cacO.set(ma, o);
    return o;
  }
  function veDong(c) {
    const ten = c.ten || CHUA_TEN;
    if (dangSua === c.ma) {
      let xong = false;
      const o = h("input", { type: "text", value: c.ten || "", "aria-label": "Tên mới", maxlength: "200", class: "ht-sua" });
      const thoi = async (ghi) => {
        if (xong) return; xong = true; dangSua = null;
        const moi = o.value.trim(); if (document.activeElement === o) cho = { ma: c.ma, i: viTri(li) }; // xong bằng phím thì con trỏ về nút của dòng, bấm ra chỗ khác thì thôi
        if (!ghi || !moi || moi === c.ten) return ve();
        doiTen(c.ma, moi);
      };
      o.addEventListener("keydown", (e) => { if (e.isComposing) return; if (e.key === "Enter") thoi(true); if (e.key === "Escape") { e.stopPropagation(); thoi(false); } });
      o.addEventListener("blur", () => thoi(true));
      setTimeout(() => { o.focus(); o.select(); });
      const li = h("li", { class: "ht-dong" }, o); return li;
    }
    const chuaDoc = c.chua_doc && !c.viec && c.ma !== chon && !c.dang_chay;
    const phu = day && [...(c.doan ? [] : [c.nguoi, c.ten_du_an, c.chuyen_gia]), oTim.value && c.cat_luc && "Đã cất", kho === "rac" ? `còn ${Math.max(1, Math.ceil(30 - (Date.now() - new Date(c.rac_luc)) / 864e5))} ngày` : ngayGio(c.luc, { gon: true })].filter(Boolean).join(" · ");
    const { li, a, tich, k } = cacO.get(c.ma) || dungDong(c.ma), dangChon = c.ma === chon, keoDuoc = !!c.ghim && !kho && !oTim.value;
    const moi = JSON.stringify([ten, c.tin, c.ghim, c.dang_chay, c.doan, dangChon, chuaDoc, phu, kho, keoDuoc, khopVoi, daChon.has(c.ma)]);
    if (k === moi) return li;
    cacO.get(c.ma).k = moi;
    li.className = "ht-dong" + (dangChon ? " dang-chon" : "") + (chuaDoc ? " chua-doc" : "") + (daChon.has(c.ma) ? " da-tich" : ""); li.draggable = keoDuoc;
    a.href = "#/tro-chuyen/" + encodeURIComponent(c.ma) + (c.tin ? `/${c.tin}?tim=${encodeURIComponent(khopVoi)}` : ""); a.title = ten;
    if (tich) { tich.checked = daChon.has(c.ma); tich.setAttribute("aria-label", "Chọn " + ten); tich.parentNode.hidden = kho === "rac" || !!c.nguoi; }
    if (dangChon) a.setAttribute("aria-current", "page"); else a.removeAttribute("aria-current");
    a.replaceChildren(...[h("span", { class: "ht-ten" }, ten, c.ghim && !day && h("span", { class: "an-mat" }, ", đã ghim"), chuaDoc && h("span", { class: "an-mat" }, ", chưa đọc")), c.ghim && !day && !kho && h("i", { class: "ht-ghim" }, bieu("cam", 14)), c.dang_chay ? h("span", { class: "ht-chay" }, h("i"), h("span", { class: day ? "" : "an-mat" }, "Đang làm")) : phu && h("span", { class: "ht-luc" }, phu), day && c.doan && h("span", { class: "ht-doan" }, toChu(c.doan, khopVoi, choTim))].filter(Boolean));
    const n = li.querySelector(".ht-nut button"); if (n) { n.title = "Tuỳ chọn cho " + ten; n.setAttribute("aria-label", n.title); }
    return li;
  }

  // Kéo một cuộc đang ghim lên xuống trong nhóm ghim
  function keoXep(li) {
    li.addEventListener("dragstart", (e) => { if (!li.draggable) return; keo = li; e.dataTransfer.effectAllowed = "move"; li.classList.add("dang-keo"); });
    li.addEventListener("dragover", (e) => {
      if (!keo || !li.draggable || keo.parentNode !== li.parentNode) return;
      e.preventDefault();
      if (keo !== li) li[e.offsetY > li.offsetHeight / 2 ? "after" : "before"](keo);
    });
    li.addEventListener("dragend", async () => {
      if (keo !== li) return;
      const ma = [...li.parentNode.children].map((x) => x.dataset.ma).filter((x) => tim(x)?.ghim); // dưới các cuộc ghim là cuộc thường
      li.classList.remove("dang-keo"); keo = null;
      ds = [...ma.map(tim), ...ds.filter((c) => !ma.includes(c.ma))];
      try { await goi("POST", "/cuoc/xep", { cuoc: ma }); day?.doiXong(); } catch (e) { baoLoi(e); lamMoi(); }
    });
  }

  // Dòng đi mất hay đổi chỗ là con trỏ rơi về đầu trang. Nhớ nó đang ở dòng nào, rồi trả về đúng dòng đó; dòng đã đi thì dòng đứng thay chỗ
  let cho = null; // chỗ của dòng vừa đổi tên bằng phím: lúc đó con trỏ nằm trong ô nhập
  const cacDong = () => [...khung.querySelectorAll(".ht-dong")], viTri = (li) => cacDong().indexOf(li);
  function nhoCho() {
    const li = document.activeElement?.closest(".ht-dong");
    if (li && khung.contains(li) && !li.querySelector(".ht-sua")) return { ma: li.dataset.ma, i: viTri(li), ten: document.activeElement.matches("a") };
    return cho;
  }
  function traCho(c) {
    if (!c || dangSua !== null || document.querySelector("dialog[open]") || document.activeElement !== document.body) return;
    const ds = cacDong(), li = ds.find((x) => x.dataset.ma === c.ma) || ds[Math.min(c.i, ds.length - 1)];
    li?.querySelector(c.ten ? "a" : ".ht-nut button")?.focus({ preventScroll: true }); cho = null;
  }

  let coDs = false; // đã nhận được danh sách đang xem chưa. Chưa nhận được thì không nói là chưa có cuộc nào
  function ve() {
    if (!coDs) return void (chon && baoTen((tenChon = tim(chon)?.ten || tenChon) || CHUA_TEN, chon));
    const con = [], giu = nhoCho(), nhomDong = new Map();
    const tuLam = kho || oTim.value ? [] : ds.filter((c) => c.viec && !c.ghim), // chuông đã báo kết quả, trang Mọi cuộc giữ để tìm lại
      thuong = ds.filter((c) => !tuLam.includes(c)), bay = day || cua ? thuong : thuong.slice(0, GAN + thuong.filter((c) => c.ghim).length);
    for (const c of bay) { const n = nhom(c); if (!nhomDong.has(n)) nhomDong.set(n, []); nhomDong.get(n).push(veDong(c)); }
    for (const [n, dong] of nhomDong) {
      if (!cacNhom.has(n)) cacNhom.set(n, [h("h3", {}, n), h("ul")]);
      datCon(cacNhom.get(n)[1], dong); con.push(...cacNhom.get(n));
    }
    if (!con.length) con.push(...(day && !kho && !oTim.value && !tuLam.length ? [conTrong("Chưa có cuộc nào. Hỏi Zero một câu là cuộc đầu tiên nằm ở đây.", nut("Cuộc mới", () => moCuoc(null)))] : [h("p", { class: "nho" }, oTim.value ? "Không thấy cuộc nào khớp." : kho === "rac" ? "Thùng rác trống. Cuộc đã xoá nằm đây 30 ngày." : kho ? "Chưa cất cuộc nào." : "Chưa có cuộc nào.")]));
    if (day && tuLam.length) { soViec.textContent = tuLam.length; datCon(oViec.lastChild, tuLam.map(veDong)); con.push(oViec); }
    datCon(khung, con);
    if (day) { bayRa = kho === "rac" ? [] : bay.filter((c) => !c.nguoi); veThanh(); }
    traCho(giu);
    xemHet.hidden = !!cua || !ds.length;
    duAn?.nap();
    if (chon) baoTen((tenChon = tim(chon)?.ten || tenChon) || CHUA_TEN, chon);
  }

  async function layLai(c) { try { await goi("POST", duong(c.ma) + "/lay-lai"); } catch (e) { return baoLoi(e); } bao(`Đã lấy lại "${gonTen(c.ten)}".`); doiXong(); }
  // Làm một việc với từng cuộc, trả về các cuộc làm được. Cuộc nào không được thì báo lý do, các cuộc kia vẫn xong
  async function tungCuoc(cac, viec) {
    const kq = await Promise.allSettled(cac.map((c) => viec(c.ma))), hong = kq.find((x) => x.status === "rejected");
    if (hong) baoLoi(hong.reason);
    return cac.filter((_, i) => kq[i].status === "fulfilled");
  }
  async function xoa(cac) {
    const xong = await tungCuoc(cac, (m) => goi("DELETE", duong(m))), ma = xong.map((c) => c.ma), dangMo = ma.includes(chon) && chon;
    if (!xong.length) return ve();
    ds = ds.filter((x) => !ma.includes(x.ma)); ve(); day?.doiXong();
    if (dangMo) moCuoc(moiCua());
    bao(`${xong.length > 1 ? xong.length + " cuộc" : `"${gonTen(xong[0].ten || CHUA_TEN)}"`} đã vào thùng rác, giữ 30 ngày.`, { hoanTac: async () => { await tungCuoc(xong, (m) => goi("POST", duong(m) + "/lay-lai")); await doiXong(); if (dangMo) moCuoc(dangMo); } });
  }

  async function cat(cac, vao) {
    const dat = (vao_) => (m) => goi("PATCH", CUOC(m), { cat: vao_ }), xong = await tungCuoc(cac, dat(vao)), ma = xong.map((c) => c.ma);
    if (!xong.length) return ve();
    if (!oTim.value) ds = ds.filter((x) => !ma.includes(x.ma));
    daChon.clear(); ve();
    bao(`Đã ${vao ? "cất" : "đưa ra lại"} ${xong.length > 1 ? xong.length + " cuộc" : `"${gonTen(xong[0].ten || CHUA_TEN)}"`}.`, { hoanTac: async () => { await tungCuoc(xong, dat(!vao)); await doiXong(); } });
    await doiXong();
  }

  async function lamMoi() {
    const lan = ++lanTai, tu = oTim.value.trim(), cungDuAn = daTai || day || duAn.nap(); // lần đầu thì hiện cùng lúc với các dự án nằm trên, để chúng về sau không đẩy các cuộc xuống
    try {
      const r = cua?.phong ? (await lay("/team")).ds.map((p) => ({ ma: p.ma, ten: p.ten, luc: p.luc, dang_chay: p.dang })) : await lay((cua ? `/${cua.duAn ? "du-an" : "chuyen-gia"}/${cua.ma}/cuoc?` : `/hoi-thoai?kho=${kho}&`) + "tim=" + encodeURIComponent(tu));
      if (!daTai) await cungDuAn;
      if (lan !== lanTai || keo) return;
      daTai = coDs = true; khung.style.visibility = "";
      khopVoi = tu; ds = r.map((c) => ({ ...c, ma: String(c.ma) }));
      if (dangSua !== null) return;
      if (vuaGhim && !!tim(vuaGhim.ma)?.ghim === vuaGhim.co) { vuaGhim = null; troi(khung, cacDong, ve); } else ve();
    } catch (e) { if (lan === lanTai && !ds.length && e.ma !== 401) khung.style.visibility = "", khung.replaceChildren(h("p", { class: "nho" }, e.loi), nut("Thử lại", lamMoi)); }
  }
  if (!day) addEventListener("noi-lai", () => { if (!coDs) lamMoi(); }); // danh sách lỡ mất vì Zero đang mở lại thì tự lấy, khỏi bấm Thử lại
  // Cuộc khác còn chạy nền thì lâu lâu xem lại để dấu "Đang làm" tắt đúng lúc.
  if (!day) setInterval(() => { if (!document.hidden && ds.some((c) => c.dang_chay && c.ma !== chon)) lamMoi(); }, 4000);

  // Dòng Dự án sáng lên khi đang ở trang một dự án, hay ở một cuộc nằm trong dự án
  let daMo = null;
  const toDuAn = () => duAn.chon(daMo || cua?.duAn && cua.ma);

  return {
    trangDuAn(ma) { daMo = ma; toDuAn(); },
    el, duAn: duAn?.el, lamMoi, datTen, ganDay: () => (cua || kho || oTim.value ? [] : ds.filter((c) => !c.viec && c.ma !== chon).sort((a, b) => (a.luc < b.luc ? 1 : -1)).slice(0, 3)), // cho Ctrl K
    ten: (ma) => tim(ma)?.ten || "", viec: (ten) => (chon ? viec(tim(chon) || { ma: chon, ten }) : []), // vừa mở trang thì danh sách chưa kịp về, mà nút tuỳ chọn đã bấm được
    daDoc(ma) { goi("PATCH", CUOC(ma), { da_doc: true }).catch(() => {}); if (tim(ma)?.chua_doc) doi(ma, { chua_doc: false }); },
    cua(c) {
      if (c?.ma === cua?.ma) return;
      cua = c; toDuAn(); ds = []; coDs = false; oTim.value = ""; kho = "";
      oCua.hidden = !c;
      oCua.replaceChildren(...(c ? [h("a", { class: "nut-chu", href: "#/tro-chuyen" }, bieu("mui_ten", 14), "Về Zero"), h("div", {}, h("strong", {}, c.ten), !c.phong && nutHinh("them", "Cuộc mới với " + c.ten, () => moCuoc(moiCua())))] : []));
      khung.replaceChildren(); cacO.clear(); lamMoi();
    },
    chon(ma) { if (ma !== chon) tenChon = null; chon = ma; if (dangSua === null) ve(); },
    dangChay(ma, co) { const c = tim(ma); if (c && c.dang_chay !== co) doi(ma, { dang_chay: co }); },
  };
}
