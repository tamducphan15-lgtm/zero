// Trang Ứng dụng, trang mẫu của khungDs: cột lọc bên trái, bên phải là ô tìm, ứng dụng đã nối rồi tới lưới ứng dụng nối được. Thứ ngoài kho thì dán địa chỉ ở nút "Thêm ứng dụng khác".
import { h, nut, bieu, oNhap, khoiLoi, hop, bao, thuong, khungDs, conTrong, CHUA_BIET } from "./dom.js";
import { goi, lay, phien } from "./goi.js";
import { theTelegram } from "./telegram.js";
import { theUngDung, formNoi } from "./the-ung-dung.js";
import { hinhUngDung } from "./hinh-ung-dung.js";
import { anh } from "./xung-ho.js";

const CACH = { dang_nhap: "Đăng nhập là xong", khoa: "Cần chép một mã", lenh: "Cần cài thêm trên máy", ma_rieng: "Tạo mã rồi đăng nhập" };
const HAY = ["gmail", "google-lich", "kiotviet", "pancake-pos"]; // hàng đầu: thứ người bán hàng hay nối trước
const HINH = { "Bán hàng": "cua_hang", "Quảng cáo và khách hàng": "do_luong", "Google": "email", "Nối nhiều ứng dụng": "do_thi", "Công việc": "viec", "Trang web và kỹ thuật": "ma_nguon", "Vẽ ảnh": "sua" };
const TAT_CA = "", DA_NOI = "da-noi", CHUA_NOI = "chua-noi", TELEGRAM = "telegram"; // các dòng lọc còn lại mang tên nhóm của kho

// con: mã một ứng dụng trong kho, từ Ctrl K: mở sẵn hộp nối, đã nối thì đưa tới thẻ của nó
export async function trangUngDung(goc, con) {
  const tim = h("input", { type: "search", placeholder: innerWidth > 860 ? "Tìm ứng dụng, ví dụ Gmail, KiotViet" : "Tìm ứng dụng", "aria-label": "Tìm ứng dụng", oninput: () => khung.chon(TAT_CA) }); // gõ là tìm trong mọi ứng dụng
  const khung = khungDs({ nhan: "Lọc ứng dụng", tim, nut: nut(h("span", {}, "Thêm", h("span", { class: "chi-may" }, " ứng dụng khác")), moDan, { bt: "them" }), doi: (ma) => { loc = ma; if (ma) tim.value = ""; bay(); } });
  const oNoi = h("div", { class: "ds-the" }), hay = h("div", { class: "kho-luoi" }), oHay = h("section", { class: "kho-phan" }, h("h2", {}, "Hay dùng"), hay), luoi = h("div", { class: "kho-luoi" }), tenLuoi = h("h2", {}, "Mọi ứng dụng"), oLuoi = h("section", { class: "kho-phan" }, tenLuoi, luoi), oTrong = h("div"), telegram = theTelegram();
  let loc = TAT_CA, kho = [], noi = []; // noi: ứng dụng đã nối, mới nhất đứng đầu, kèm thẻ của nó
  goc.append(khung.el);

  const nhomCua = (k) => kho.find((m) => m.dich_vu === k.dich_vu)?.nhom, daNoi = (m) => noi.some(({ k }) => k.dich_vu && k.dich_vu === m.dich_vu);
  const them = (k, moi) => { const co = noi.findIndex((x) => x.k.ma === k.ma); if (co >= 0) noi.splice(co, 1)[0].the.remove(); const the = theUngDung(k, { hinh: () => hinhUngDung(kho.find((m) => m.dich_vu === k.dich_vu)?.ma || k.dich_vu, k.ten), vuaNoi: moi, them: moiNoi, go: () => { noi = noi.filter((x) => x.the !== the); dem(); bay(); } }); noi[moi ? "unshift" : "push"]({ k, the }); oNoi[moi ? "prepend" : "append"](the); return the; };
  function moiNoi(k) {
    const the = them(k, true);
    dem(); khung.chon(DA_NOI);
    if (k.trang_thai === "tot") bao(`Đã nối ${k.ten}. Dùng được ngay trong chat.`);
    the.scrollIntoView({ block: "nearest" });
    the.querySelector("form input")?.focus();
  }

  const moNoi = (m) => { const d = hop("Nối " + m.ten, formNoi(m, (k) => { d.close(); moiNoi(k); })); return d; };
  const muc = (m) => h("button", { type: "button", class: "kho-muc bam-duoc", onclick: () => moNoi(m) }, hinhUngDung(m.ma, m.ten), h("span", { class: "kho-than" }, h("strong", {}, m.ten), h("span", { class: "nho" }, m.mo_ta), h("span", { class: "kho-cach" + (m.cach === "dang_nhap" ? " de" : "") }, CACH[m.cach])));
  function dem(biet = true) {
    const chua = kho.filter((m) => !daNoi(m)), cua = (n) => chua.filter((m) => m.nhom === n).length + noi.filter(({ k }) => nhomCua(k) === n).length;
    khung.datLoc([{ ma: TAT_CA, ten: "Tất cả", bt: "luoi", so: biet ? chua.length + noi.length : CHUA_BIET }, { ma: DA_NOI, ten: "Đã nối", bt: "xong", so: biet ? noi.length : CHUA_BIET }, { ma: CHUA_NOI, ten: "Chưa nối", bt: "ung_dung", so: biet ? chua.length : CHUA_BIET },
      ...[...new Set(kho.map((m) => m.nhom))].map((n, i) => ({ ma: n, ten: n, bt: HINH[n], so: cua(n), nhom: !i && "Loại" })), { ma: TELEGRAM, ten: "Telegram", bt: "chat" }]);
  }
  // Bày đúng những gì dòng lọc và ô tìm đang chọn
  function bay() {
    const t = thuong(tim.value.trim()), hop_ = (nhom) => [TAT_CA, nhom].includes(loc), khop = (...chu) => thuong(chu.join(" ")).includes(t);
    for (const { k, the } of noi) the.hidden = !(loc === DA_NOI || hop_(nhomCua(k))) || !khop(k.ten, nhomCua(k) || "");
    const ra = kho.filter((m) => !daNoi(m) && (loc === CHUA_NOI || hop_(m.nhom)) && khop(m.ten, m.mo_ta, m.ten_khac, m.nhom));
    const dau = loc === TAT_CA && !t ? HAY.map((ma) => ra.find((m) => m.ma === ma)).filter(Boolean) : []; // đang tìm hay đang lọc thì một danh sách là đủ
    hay.replaceChildren(...dau.map(muc)); oHay.hidden = !dau.length; tenLuoi.hidden = !dau.length;
    luoi.replaceChildren(...ra.filter((m) => !dau.includes(m)).map(muc));
    telegram.hidden = !hop_(TELEGRAM) || !khop("Telegram nhắn tin");
    oNoi.hidden = noi.every(({ the }) => the.hidden); oLuoi.hidden = !ra.length;
    oTrong.replaceChildren(...(!oNoi.hidden || ra.length || !telegram.hidden ? [] : [loc === DA_NOI ? conTrong("Chưa nối ứng dụng nào.", nut("Xem ứng dụng nối được", () => khung.chon(CHUA_NOI)))
      : t ? conTrong("Ở đây chưa có sẵn ứng dụng này.", nut("Nhờ Zero tìm cách nối", () => { localStorage.setItem(`zero.nhap.${phien.boNao}.moi`, JSON.stringify({ chu: `Tìm giúp tôi cách nối ${tim.value.trim()} với Zero.`, tep: [] })); location.hash = "#/tro-chuyen"; }, { bt: "chat" })) : conTrong("Mục này chưa có gì.")]));
  }

  // ---------- ứng dụng ngoài kho: dán thứ hãng đưa ----------
  function moDan() {
    const loi = h("div"), o = h("textarea", { rows: "3", required: true, spellcheck: "false", autocapitalize: "off", placeholder: "https://mcp.vidu.com/mcp", class: "o-dan" });
    const nutNoi = h("button", { type: "submit", class: "nut nut-xac-nhan" }, "Nối"), tt = h("span", { class: "nho", role: "status" });
    const f = h("form", { class: "khoi", onsubmit: noiDan }, oNhap("Dán địa chỉ, câu lệnh, đoạn JSON, hoặc lệnh curl mẫu", o), loi, h("div", { class: "hang" }, nutNoi, tt),
      h("div", { class: "nho khoi" }, h("p", {}, "Mở tài liệu của ứng dụng, chép nguyên phần họ đưa. Dạng nào dưới đây cũng được:"),
        h("ul", { class: "cac-dang" }, h("li", {}, "Địa chỉ MCP, hoặc địa chỉ tài liệu API (OpenAPI, Swagger)"), h("li", {}, "Câu lệnh bắt đầu bằng npx, uvx"), h("li", {}, "Đoạn JSON có chữ mcpServers"), h("li", {}, `Vài lệnh curl mẫu trong tài liệu API, kèm khoá của ${anh()}`))));
    o.addEventListener("keydown", (e) => { if (e.key === "Enter" && !e.shiftKey && !e.isComposing && /^(https?:\/\/\S+|\S+ [^\n]*)$/.test(o.value.trim()) && !/^(\{|curl)/.test(o.value.trim())) { e.preventDefault(); f.requestSubmit(); } });
    async function noiDan(e) {
      e.preventDefault();
      if (!o.value.trim()) return o.focus();
      loi.replaceChildren(); nutNoi.disabled = o.disabled = true;
      tt.replaceChildren(h("span", { class: "xoay" }), "Đang nối và đọc danh sách việc làm được");
      try { const moi = [].concat(await goi("POST", "/ket-noi", { dan_vao: o.value.trim() })); d.close(); moi.forEach(moiNoi); } catch (x) { loi.replaceChildren(khoiLoi(x)); }
      nutNoi.disabled = o.disabled = false; tt.replaceChildren();
    }
    const d = hop("Thêm ứng dụng khác", f);
    o.focus();
  }

  const nap = async (d) => { try { return await lay(d); } catch (e) { khung.ds.append(khoiLoi(e)); return []; } };
  dem(false); // cột lọc có sẵn chỗ, dữ liệu về mới bày danh sách: không gì bị đẩy đi
  const [co, cac] = await Promise.all([nap("/ket-noi"), nap("/ung-dung/kho")]);
  kho = cac; co.forEach((k) => them(k)); dem(); bay(); khung.ds.append(oNoi, oHay, oLuoi, oTrong, telegram);
  const can = con && goc.isConnected && kho.find((m) => m.ma === con);
  if (can) {
    history.replaceState(null, "", "#/ung-dung"); // lần sau tìm lại đúng ứng dụng này vẫn mở
    const co_ = noi.find(({ k }) => k.dich_vu === can.dich_vu);
    if (co_) { khung.chon(DA_NOI); co_.the.scrollIntoView({ block: "nearest" }); } else moNoi(can);
  }
  // Trang Dọn bớt công cụ ở thẻ bên cạnh, ở đây chỉ nhắc khi thật sự có chỗ nên tắt
  if (phien.toi.nguoi.la_chu) lay("/bo-cong-cu").then(({ dong, con }) => dong.length && khung.ds.append(h("p", { class: "da-nho" }, bieu("hoi", 16), h("span", {}, `Có ${dong.length + con} chỗ nên tắt bớt để Zero chọn đúng hơn.`), h("a", { class: "nut-chu", href: "#/ra-cong-cu" }, "Xem"))), () => {});
}
