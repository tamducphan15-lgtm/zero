// Trang Ứng dụng, trang mẫu của khungDs: ô tìm, hàng lọc, mục "Của tiệm" mỗi thứ đã nối một dòng, cái hỏng đứng trên cùng, rồi tới lưới ứng dụng nối được. Thứ ngoài kho thì dán địa chỉ ở nút "Thêm ứng dụng khác".
// Kênh khách nhắn (Zalo, Messenger...) nối ở trang Khách, dòng và thẻ ở đây chỉ dẫn tới đó. Ứng dụng chưa nối thẳng được chỉ hiện khi gõ đúng tên, kèm lý do và đường khác.
import { h, nut, bieu, datCon, oNhap, khoiLoi, hop, bao, thuong, khungDs, conTrong, CHUA_BIET, bieuMau, khopTim } from "./dom.js";
import { hoiHop } from "./dau-hoi.js";
import { goi, lay, phien, laQuanLy } from "./goi.js";
import { theTelegram } from "./telegram.js";
import { theUngDung, dongCua, lucDong, formNoi, gioiThieu } from "./the-ung-dung.js";
import { loiDaNoi, khoiLoiNho } from "./quyen-ung-dung.js";
import { nutKiem, napKiem } from "./kiem-ung-dung.js";
import { hinhUngDung } from "./hinh-ung-dung.js";
import { sangCuocMoi } from "./cuoc-moi.js";
import { anh, Anh } from "./xung-ho.js";

const CACH = { dang_nhap: "Đăng nhập là xong", khoa: "Cần chép một mã", lenh: "Cần cài thêm trên máy", ma_rieng: "Tạo mã rồi đăng nhập", khong_khoa: "Bấm là dùng được" };
const HAY = ["sepay", "pancake-pos", "kiotviet", "gmail", "google-lich", "ghn"]; // hàng đầu: thứ người bán hàng hay nối trước
const KENH = "Nhắn tin với khách", NHOM = [KENH, "Bán hàng", "Tiền", "Giao hàng", "Quảng cáo và khách hàng", "Google", "Công việc", "Nối nhiều ứng dụng", "Vẽ ảnh", "Trang web và kỹ thuật"]; // thứ tự hàng lọc: việc của tiệm trước
const BAY = 12; // số thẻ bày sẵn ở "Mọi ứng dụng", còn lại sau một nút
const HINH = { [KENH]: "chat", "Tiền": "do_luong", "Giao hàng": "ra", "Bán hàng": "cua_hang", "Quảng cáo và khách hàng": "do_luong", "Google": "email", "Nối nhiều ứng dụng": "do_thi", "Công việc": "viec", "Trang web và kỹ thuật": "ma_nguon", "Vẽ ảnh": "sua" };
const TAT_CA = "", DA_NOI = "da-noi", CHUA_NOI = "chua-noi", TELEGRAM = "telegram"; // các dòng lọc còn lại mang tên nhóm của kho

// con: mã một ứng dụng trong kho, từ Ctrl K, thì mở sẵn hộp nối. Mã một ứng dụng đã nối, từ chuông hay trang Việc, thì mở sẵn dòng của nó
export async function trangUngDung(goc, con) {
  const tim = h("input", { type: "search", placeholder: innerWidth > 860 ? "Tìm ứng dụng, ví dụ Zalo, SePay, Gmail" : "Tìm ứng dụng", "aria-label": "Tìm ứng dụng", oninput: () => khung.chon(TAT_CA) }); // gõ là tìm trong mọi ứng dụng
  const khung = khungDs({ nhan: "Lọc ứng dụng", tim, nut: [laQuanLy() && nut(h("span", {}, "Thêm", h("span", { class: "chi-may" }, " ứng dụng khác")), moDan, { bt: "them" })].filter(Boolean), doi: (ma) => { loc = ma; if (ma) tim.value = ""; bay(); } });
  const dsCua = h("div", { class: "uc-ds" }), oCua = h("section", { class: "kho-phan" }, h("div", { class: "uc-dau-muc" }, h("h2", {}, "Của tiệm"), laQuanLy() && nutKiem(() => noi.filter(({ k }) => k.bat).length, async () => { for (const k of await lay("/ket-noi")) noi.find((x) => x.k.ma === k.ma)?.the.capNhat(k); napKiem(noi); bay(); })), dsCua), hay = h("div", { class: "kho-luoi" }), oHay = h("section", { class: "kho-phan" }, h("h2", {}, "Hay dùng"), hay), luoi = h("div", { class: "kho-luoi" }), tenLuoi = h("h2", {}, "Mọi ứng dụng"), nutHet = nut("", () => { moHet = true; bay(); }), oLuoi = h("section", { class: "kho-phan" }, tenLuoi, luoi, h("div", {}, nutHet)), oTrong = h("div"), oLe = h("div"), telegram = theTelegram({ doi: () => { if (san) { dem(); bay(); } } });
  const luoiKenh = h("div", { class: "kho-luoi" }), oKenh = h("section", { class: "kho-phan" }, h("h2", {}, KENH), luoiKenh), dsChua = h("div", { class: "kho-ds-chua" }), oChua = h("section", { class: "kho-phan" }, h("h2", {}, "Chưa nối thẳng được"), dsChua);
  let loc = TAT_CA, kho = [], kenh = [], chua = [], moHet = false, san = false, noi = []; // noi: ứng dụng đã nối, mới nhất đứng đầu, kèm dòng của nó
  goc.append(khung.el);

  const nhomCua = (k) => kho.find((m) => m.dich_vu === k.dich_vu)?.nhom, daNoi = (m) => noi.some(({ k }) => k.dich_vu && m.cac_dich_vu.includes(k.dich_vu)), quaCau = (m) => m.thang && daNoi(m) && !noi.some(({ k }) => k.dich_vu === m.ma); // quaCau: đang đi qua bên trung gian, còn cách nối thẳng
  const them = (k, moi) => { const co = noi.findIndex((x) => x.k.ma === k.ma); if (co >= 0) noi.splice(co, 1)[0].the.remove(); const m = { k }; m.the = theUngDung(k, { gon: true, vuaNoi: moi, them: moiNoi, doi: (k_) => { m.k = k_; }, go: () => { noi = noi.filter((x) => x !== m); dem(); bay(); } }); noi[moi ? "unshift" : "push"](m); return m.the; };
  function moiNoi(k) {
    const the = them(k, true);
    dem(); khung.chon(DA_NOI); if (loiNho) loiNho.nap();
    if (k.trang_thai === "tot") bao(loiDaNoi(k));
    the.scrollIntoView({ block: "nearest" });
    the.querySelector("form input")?.focus();
  }

  const moNoi = (m) => { const d = hoiHop(hop("Nối " + m.ten, gioiThieu(m), formNoi(m, (k) => { d.close(); moiNoi(k); })), "noi-ung-dung"); d.querySelector(".hop-dau h2").before(hinhUngDung(m, 32)); d.classList.add("uc-hop"); };
  const muc = (m) => h("button", { type: "button", class: "kho-muc bam-duoc", onclick: () => moNoi(m) }, hinhUngDung(m), h("span", { class: "kho-than" }, h("strong", {}, m.ten), h("span", { class: "nho" }, m.mo_ta), quaCau(m) ? h("span", { class: "kho-cach" }, `Đang đi qua ${m.qua}`) : h("span", { class: "kho-cach" + (["dang_nhap", "khong_khoa"].includes(m.cach) && !m.qua ? " de" : "") }, m.qua ? `Đăng nhập qua ${m.qua}, một dịch vụ trung gian` : CACH[m.cach])));
  const hinhKenh = (k, co) => (k.hinh ? hinhUngDung(k, co) : h("span", { class: "hinh-ud kho-web", style: `--co-ud:${co}px`, "aria-hidden": "true" }, bieu("lien_ket", Math.round(co * 0.55))));
  const mucKenh = (k) => h("a", { class: "kho-muc bam-duoc", href: "#/khach/kenh" + (k.quan ? "/" + k.ma : "") }, hinhKenh(k, 40),
    h("span", { class: "kho-than" }, h("strong", {}, k.ten), h("span", { class: "nho" }, k.mo_ta), h("span", { class: "kho-cach" + (k.ma === "zalo" ? " canh" : "") }, k.luu_y)));
  // Kênh khách nhắn đã nối: một dòng cho mỗi loại kênh, bấm là sang trang Khách
  function dongKenh(k) {
    const hong = k.co.filter((x) => x.trang_thai === "loi"), luc = k.co.map((x) => x.tin_luc).sort().at(-1), dem_ = k.co.length > 1 ? `${k.co.length} tài khoản` : "";
    return h("article", { class: "uc-muc", "aria-label": k.ten }, dongCua({ hinh: hinhKenh(k, 28), ten: k.ten, viSao: hong.length > 0 && `${hong.map((x) => x.ten).join(", ")} đang không nhận được tin khách.`, tt: hong.length ? ["Đang hỏng", "loi"] : k.co.every((x) => !x.bat) ? ["Đang tắt", ""] : [dem_ || "Đang chạy", ""],
      nac: "Khách nhắn", luc: lucDong("Tin", luc, "Chưa có tin"), sua: hong.length > 0 && k.quan && h("a", { class: "nut", href: "#/khach/kenh" }, "Nối lại"), di: "#/khach/kenh" }));
  }
  const mucChua = (c) => {
    const thay = c.thay.map((ma) => kho.find((m) => m.ma === ma)).filter(Boolean);
    return h("article", { class: "kho-chua" }, hinhUngDung(c), h("div", { class: "kho-than" }, h("strong", {}, c.ten), h("p", {}, c.vi_sao), (thay.length > 0 || c.tai_lieu) && h("div", { class: "hang" }, thay.map((m) => nut(m.ten, () => (daNoi(m) ? khung.chon(DA_NOI) : moNoi(m)))),
      c.tai_lieu && nut("Nhờ Zero nối bằng tài liệu của hãng", () => sangCuocMoi(`Đọc tài liệu của ${c.ten} ở ${c.tai_lieu}, chỉ tôi cách lấy khoá từng bước, rồi nối ${c.ten} giúp tôi.`), { bt: "chat" }))));
  };
  function dem(biet = true) {
    const chuaNoi = kho.filter((m) => !daNoi(m)), cua = (n) => (n === KENH ? kenh.length : chuaNoi.filter((m) => m.nhom === n).length + noi.filter(({ k }) => nhomCua(k) === n).length), kenhCo = kenh.filter((k) => k.co.length).length, soCo = noi.length + kenhCo + (telegram.hang !== "chua"), soChua = chuaNoi.length + kenh.length - kenhCo;
    khung.datLoc([{ ma: TAT_CA, ten: "Tất cả", bt: "luoi", so: biet ? soChua + soCo : CHUA_BIET }, { ma: DA_NOI, ten: "Đã nối", bt: "xong", so: biet ? soCo : CHUA_BIET }, { ma: CHUA_NOI, ten: "Chưa nối", bt: "ung_dung", so: biet ? soChua : CHUA_BIET },
      ...(biet ? [...new Set([...NHOM, ...kho.map((m) => m.nhom)])] : []).map((n, i) => ({ ma: n, ten: n, bt: HINH[n], so: cua(n), nhom: !i && "Loại" })), { ma: TELEGRAM, ten: "Telegram", bt: "chat" }]);
  }
  // Bày đúng những gì dòng lọc và ô tìm đang chọn
  function bay() {
    const t = thuong(tim.value.trim()), hop_ = (nhom) => [TAT_CA, nhom].includes(loc), nguyenCum = (...chu) => thuong(chu.join(" ")).includes(t);
    // Có ứng dụng khớp nguyên cụm thì chỉ bày chúng: "giao hàng" mà tách từ thì trúng cả lời tả có "giao dịch" và "khách hàng"
    const coCum = noi.some(({ k }) => nguyenCum(k.ten, nhomCua(k) || "")) || [...kho, ...kenh].some((m) => nguyenCum(m.ten, m.mo_ta, m.ten_khac, m.nhom || KENH)), khop = coCum ? nguyenCum : (...chu) => khopTim(chu.join(" "), t);
    // Của tiệm: hỏng trước, rồi đang chạy, rồi đang tắt. Telegram chưa nối thì đứng cuối mục, chưa có gì ở mục này thì xuống cuối trang
    const hien = noi.filter(({ k }) => (loc === DA_NOI || hop_(nhomCua(k))) && khop(k.ten, nhomCua(k) || "")).map(({ k, the }) => [!k.bat ? 3 : k.trang_thai === "tot" ? 1 : 0, the]), kenhNoi = kenh.filter((k) => k.co.length), coCua = noi.length + kenhNoi.length > 0 || telegram.hang !== "chua";
    if (loc === DA_NOI || hop_(KENH)) hien.push(...kenhNoi.filter((k) => khop(k.ten, k.mo_ta, k.ten_khac, KENH)).map((k) => [k.hong ? 0 : 2, k.dong ??= dongKenh(k)]));
    const coTg = (hop_(TELEGRAM) || loc === DA_NOI && telegram.hang !== "chua") && khop("Telegram nhắn tin với Zero"), leTg = coTg && !coCua;
    if (coTg && coCua) hien.push([{ hong: 0, tot: 2, chua: 4 }[telegram.hang], telegram]);
    datCon(dsCua, hien.sort(([a], [b]) => a - b).map(([, el]) => el)); oCua.hidden = !hien.length; datCon(oLe, leTg ? [telegram] : []);
    const ra = kho.filter((m) => (!daNoi(m) || quaCau(m) && (t || loc === m.nhom)) && (loc === CHUA_NOI || hop_(m.nhom)) && khop(m.ten, m.mo_ta, m.ten_khac, m.nhom));
    const raKenh = kenh.filter((k) => !k.co.length && (loc === CHUA_NOI || hop_(KENH)) && khop(k.ten, k.mo_ta, k.ten_khac, KENH)), raChua = t.length > 2 && loc === TAT_CA ? chua.filter((c) => ` ${thuong(`${c.ten} ${c.ten_khac}`).replace(/[(),]/g, " ")}`.includes(" " + t)) : [];
    const dau = loc === TAT_CA && !t ? HAY.map((ma) => ra.find((m) => m.ma === ma)).filter(Boolean) : []; // đang tìm hay đang lọc thì một danh sách là đủ
    hay.replaceChildren(...dau.map(muc)); oHay.hidden = !dau.length; tenLuoi.hidden = !dau.length && !raKenh.length; tenLuoi.textContent = dau.length ? "Mọi ứng dụng" : "Ứng dụng khác";
    luoiKenh.replaceChildren(...raKenh.map(mucKenh)); oKenh.hidden = !raKenh.length;
    dsChua.replaceChildren(...raChua.map(mucChua)); oChua.hidden = !raChua.length;
    const con = ra.filter((m) => !dau.includes(m)), gap = dau.length && !moHet && con.length > BAY + 3; // lúc chưa tìm chưa lọc: bày vài hàng, còn nữa thì bấm
    luoi.replaceChildren(...con.map(muc)); [...luoi.children].forEach((x, i) => { x.hidden = gap && i >= BAY; }); nutHet.hidden = !gap; nutHet.textContent = `Xem cả ${con.length} ứng dụng`;
    oLuoi.hidden = !ra.length;
    oTrong.replaceChildren(...(hien.length || ra.length || raKenh.length || raChua.length || leTg ? [] : [loc === DA_NOI ? conTrong("Chưa nối ứng dụng nào.", nut("Xem ứng dụng nối được", () => khung.chon(CHUA_NOI)))
      : t ? conTrong("Ở đây chưa có sẵn ứng dụng này.", nut("Nhờ Zero tìm cách nối", () => sangCuocMoi(`Tìm giúp tôi cách nối ${tim.value.trim()} với Zero.`), { bt: "chat" })) : conTrong("Mục này chưa có gì.")]));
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
    // Người thường biết tên phần mềm mình dùng, không biết "địa chỉ MCP": hỏi tên trước, chỗ dán mã để sau cho người cần
    const oTen = h("input", { type: "text", required: true, placeholder: "Ví dụ: MISA, Haravan, Base", autocomplete: "off" }), hoi = bieuMau([oNhap(`${Anh()} đang dùng phần mềm gì?`, oTen, "Zero tìm xem nối được không và chỉ từng bước. Chưa nối được thì chỉ cách khác, như xuất tệp Excel rồi gửi vào đây.")], "Tìm cách nối", async () => {
      const q = thuong(oTen.value.trim()), co = kho.find((m) => thuong(`${m.ten} ${m.ten_khac}`).includes(q)); d.close();
      if (co) moNoi(co); else sangCuocMoi(`Tìm giúp tôi cách nối ${oTen.value.trim()} với Zero. Chưa nối được thì chỉ cách khác để Zero làm việc với dữ liệu trong đó.`);
    });
    const d = hop("Thêm ứng dụng khác", hoi, h("details", { class: "viec-xong" }, h("summary", {}, bieu("mui_ten", 16), "Nâng cao: dán mã nối của hãng"), f));
    oTen.focus();
  }

  const loiNho = laQuanLy() && khoiLoiNho((ten) => { const m = kho.find((x) => x.ten === ten); m ? moNoi(m) : moDan(); });
  if (loiNho) khung.ds.append(loiNho.el);
  const nap = async (d) => { try { return await lay(d); } catch (e) { khung.ds.append(khoiLoi(e)); return []; } };
  dem(false); // cột lọc có sẵn chỗ, dữ liệu về mới bày danh sách: không gì bị đẩy đi
  const [co, cac, ngoai, khach] = await Promise.all([nap("/ket-noi"), nap("/ung-dung/kho"), lay("/ung-dung/ngoai-kho").catch(() => null), lay("/khach/kenh").catch(() => null)]); // hai cái sau chỉ thêm phần dẫn đường: hỏng thì trang vẫn dùng được
  kho = cac; chua = ngoai?.chua || [];
  if (ngoai && khach) kenh = khach.loai.map((l) => { const cua = khach.ds.filter((k) => k.loai === l.ma); return { luu_y: "", mo_ta: "Tin khách về trang Khách.", ten_khac: "", ...ngoai.kenh[l.ma], ma: l.ma, ten: l.ten, quan: khach.quan_ly, co: cua, hong: cua.some((k) => k.trang_thai === "loi") }; });
  kenh.sort((a, b) => ["zalo_oa", "zalo_bot", "zalo"].includes(b.ma) - ["zalo_oa", "zalo_bot", "zalo"].includes(a.ma));
  co.forEach((k) => them(k)); if (laQuanLy()) napKiem(noi); san = true; dem(); bay(); khung.ds.append(oCua, oHay, oKenh, oLuoi, oChua, oTrong, oLe);
  const can = con && goc.isConnected && kho.find((m) => m.ma === con), co_ = con && noi.find(({ k }) => k.ma === con || can && k.dich_vu && can.cac_dich_vu.includes(k.dich_vu));
  if (con && goc.isConnected) history.replaceState(history.state, "", "#/ung-dung"); // lần sau tìm lại đúng ứng dụng này vẫn mở
  if (co_) { co_.the.mo(); co_.the.scrollIntoView({ block: "nearest" }); } else if (can) moNoi(can);
  // Trang Dọn bớt công cụ nằm trong ba chấm, ở đây chỉ nhắc khi thật sự có nhiều công cụ
}
