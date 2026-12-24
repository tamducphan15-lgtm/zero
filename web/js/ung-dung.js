// Trang Ứng dụng: ứng dụng đã nối, kho có sẵn, và ô dán cho thứ ngoài kho.
import { h, bieu, nut, oNhap, khoiLoi, hop, bao, thuong } from "./dom.js";
import { goi, lay, phien } from "./goi.js";
import { theTelegram } from "./telegram.js";
import { theUngDung, formNoi } from "./the-ung-dung.js";

const CACH = { dang_nhap: "Đăng nhập là xong", khoa: "Cần chép một mã từ trang của hãng", lenh: "Cần cài thêm trên máy này", ma_rieng: "Cần tạo mã ở trang của hãng rồi đăng nhập" };

export async function trangUngDung(goc) {
  const ds = h("div", { class: "ds-the" }), kho = h("div", { class: "kho" }), khung = h("section", { class: "khoi", "aria-label": "Thêm ứng dụng" });
  goc.append(khung, ds, theTelegram());
  const moiNoi = (k) => {
    ds.querySelector(`[data-ma="${k.ma}"]`)?.remove();
    ds.prepend(theUngDung(k, { vuaNoi: true, them: moiNoi }));
    if (k.trang_thai === "tot") bao(`Đã nối ${k.ten}. Dùng được ngay trong chat.`);
    ds.firstChild.scrollIntoView({ block: "nearest" });
    ds.firstChild.querySelector("form input")?.focus();
  };

  // ---------- kho ----------
  const mo = (m) => { const d = hop("Nối " + m.ten, formNoi(m, (k) => { d.close(); moiNoi(k); })); };
  const tim = h("input", { type: "search", placeholder: "Ví dụ Gmail, KiotViet", oninput: () => loc() });
  function loc() {
    const t = thuong(tim.value.trim());
    for (const n of kho.children) {
      for (const b of n.querySelectorAll("button")) b.hidden = !b.dataset.tim.includes(t);
      n.hidden = !n.querySelector("button:not([hidden])");
    }
    khongCo.hidden = [...kho.children].some((n) => !n.hidden);
  }
  const khongCo = h("div", { class: "trong", hidden: true }, h("p", {}, "Ở đây chưa có sẵn ứng dụng này."), nut("Nhờ Zero tìm cách nối", () => {
    localStorage.setItem(`zero.nhap.${phien.boNao}.moi`, JSON.stringify({ chu: `Tìm giúp tôi cách nối ${tim.value.trim()} với Zero.`, tep: [] })); location.hash = "#/tro-chuyen";
  }, { bt: "chat", kieu: "nut-xac-nhan" }));

  // ---------- ô dán ----------
  const loi = h("div"), o = h("textarea", { rows: "3", required: true, spellcheck: "false", autocapitalize: "off", placeholder: "https://mcp.vidu.com/mcp", class: "o-dan" });
  const nutNoi = h("button", { type: "submit", class: "nut nut-xac-nhan" }, "Nối");
  const f = h("form", { class: "khoi", onsubmit: noi }, oNhap("Dán địa chỉ, câu lệnh, đoạn JSON, hoặc lệnh curl mẫu", o), loi, h("div", { class: "hang" }, nutNoi, h("span", { class: "nho", role: "status" })),
    h("div", { class: "nho khoi" }, h("p", {}, "Mở tài liệu của ứng dụng, chép nguyên phần họ đưa. Dạng nào dưới đây cũng được:"),
      h("ul", { class: "cac-dang" }, h("li", {}, "Địa chỉ MCP, hoặc địa chỉ tài liệu API (OpenAPI, Swagger)"), h("li", {}, "Câu lệnh bắt đầu bằng npx, uvx"), h("li", {}, "Đoạn JSON có chữ mcpServers"), h("li", {}, "Vài lệnh curl mẫu trong tài liệu API, kèm khoá của anh chị"))));
  const dan = h("details", { class: "the-kinh dan-rieng" }, h("summary", {}, bieu("mui_ten", 16), "Tự nối bằng địa chỉ hay câu lệnh, cho người rành kỹ thuật"), f);
  o.addEventListener("keydown", (e) => { if (e.key === "Enter" && !e.shiftKey && !e.isComposing && /^(https?:\/\/\S+|\S+ [^\n]*)$/.test(o.value.trim()) && !/^(\{|curl)/.test(o.value.trim())) { e.preventDefault(); f.requestSubmit(); } });

  async function noi(e) {
    e.preventDefault();
    if (!o.value.trim()) return o.focus();
    const tt = f.querySelector("[role=status]");
    loi.replaceChildren(); nutNoi.disabled = o.disabled = true;
    tt.replaceChildren(h("span", { class: "xoay" }), "Đang nối và đọc danh sách việc làm được");
    try {
      const moi = [].concat(await goi("POST", "/ket-noi", { dan_vao: o.value.trim() }));
      o.value = "";
      moi.forEach(moiNoi);
    } catch (x) { loi.replaceChildren(khoiLoi(x)); }
    nutNoi.disabled = o.disabled = false; tt.replaceChildren();
  }

  // Việc dọn bớt nằm ở Cài đặt, ở đây chỉ nhắc khi thật sự có chỗ nên tắt
  if (phien.toi.nguoi.la_chu) lay("/bo-cong-cu").then(({ dong, con }) => dong.length && ds.after(h("p", { class: "da-nho" }, bieu("hoi", 16), h("span", {}, `Có ${dong.length + con} chỗ nên tắt bớt để Zero chọn đúng hơn.`), h("a", { class: "nut-chu", href: "#/ra-cong-cu" }, "Xem"))), () => {});
  try { ds.append(...(await lay("/ket-noi")).map((k) => theUngDung(k, { them: moiNoi }))); } catch (e) { ds.append(khoiLoi(e)); }
  try {
    const cac = await lay("/ung-dung/kho"), coRoi = ds.children.length > 0;
    for (const nhom of new Set(cac.map((m) => m.nhom))) kho.append(h("section", {}, h("h3", {}, nhom), h("div", { class: "kho-luoi" }, cac.filter((m) => m.nhom === nhom).map((m) =>
      h("button", { type: "button", class: "kho-muc", onclick: () => mo(m), "data-tim": thuong(`${m.ten} ${m.mo_ta} ${m.ten_khac} ${m.nhom}`) }, h("strong", {}, m.ten), h("span", { class: "nho" }, m.mo_ta), h("span", { class: "kho-cach" }, CACH[m.cach]))))));
    const than = h("div", { class: "khoi" }, oNhap("Tìm ứng dụng", tim), khongCo, kho, dan);
    if (coRoi) { than.hidden = true; const b = nut("Thêm ứng dụng", () => { than.hidden = false; b.remove(); tim.focus(); }, { bt: "them", kieu: "nut-xac-nhan nut-them" }); khung.append(b); }
    khung.append(than);
  } catch (e) { khung.append(khoiLoi(e), dan); }
}
