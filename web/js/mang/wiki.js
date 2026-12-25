// Wiki: xem, tìm ghi chú; chỗ cần người xem; dòng "Đã ghi vào Wiki" dưới câu trả lời.
import { h, bieu, nut, nutHinh, khoiLoi, bieuMau, oNhap, bao, baoLoi, hop, lucNao } from "../dom.js";
import { goi, lay, phien } from "../goi.js";
import { veVao, nutTep, noiWiki } from "../markdown.js";
import { thucDon, taoXem, doiTen, chuyenCho, boTep, diaTrang } from "../tep/xem.js";

const ngay = (iso) => iso.slice(8, 10) + "/" + iso.slice(5, 7) + "/" + iso.slice(0, 4);
const dia = (duong) => "#/wiki/" + encodeURIComponent(duong);
const sangSua = (duong) => location.replace(dia(duong) + "?sua"); // thay địa chỉ chứ không thêm, để nút lùi về thẳng chỗ trước đó
const thuMuc = (duong) => duong.split("/").slice(0, -1).join(" / ");
const lamNut = (viec) => async (e) => { const b = e.currentTarget; b.disabled = true; try { await viec(); } catch (x) { baoLoi(x); b.disabled = false; } };
const moHomNay = async () => { location.hash = dia((await goi("POST", "/wiki/hom-nay")).duong); };

// ---------- dưới câu trả lời ----------
export function duoiTin(tin) {
  if (!tin.mang?.wiki) return null;
  const o = h("div", { "aria-live": "polite" });
  const xem = async (lan) => {
    let r;
    try { r = await lay("/wiki/cua-tin?tin=" + encodeURIComponent(tin.ma)); } catch { return; } // dòng phụ, hỏng thì trang Wiki vẫn có đủ
    if (r.dang && lan < 3 && o.isConnected) return xem(lan + 1);
    if (!r.trang.length) return;
    const dong = h("div", { class: "da-nho" }, bieu("wiki", 16), h("span", { class: "ba-dong" }, h("strong", {}, r.trang.every((t) => t.moi) ? "Đã ghi vào Wiki: " : "Đã bổ sung Wiki: "),
      r.trang.map((t, i) => [i ? ", " : "", noiWiki(t.duong, t.ten)])), nut("Hoàn tác", lamNut(async () => {
      await goi("POST", "/wiki/hoan-tac", { ma: tin.ma });
      dong.replaceChildren(bieu("dong", 16), h("span", { class: "ba-dong" }, "Đã đưa Wiki về như trước câu này."));
    }), { kieu: "nut-chu" }));
    o.replaceChildren(dong);
  };
  setTimeout(xem, 20, 0);
  return o;
}

// ---------- một ghi chú ----------
async function veSua(goc, duong) {
  let t;
  try { t = await lay("/tep/mo?duong=" + encodeURIComponent(duong)); } catch (e) { goc.append(khoiLoi(e, () => { goc.replaceChildren(); veSua(goc, duong); })); return; }
  if (!goc.isConnected) return;
  goc.append(taoXem(t, { sua: true, xong: () => location.replace(dia(duong)), dia: (d) => dia(d) + "?sua", ve: "#/wiki" }).el);
}

async function veMot(goc, ten) {
  const khung = h("article", { class: "ds-the" });
  goc.append(h("nav", { class: "hang wiki-dau" }, h("a", { class: "nut-chu", href: "#/wiki" }, h("span", { class: "quay" }, bieu("mui_ten", 16)), "Wiki")), khung);
  async function nap() {
    let t;
    try { t = await lay("/wiki/trang?ten=" + encodeURIComponent(ten)); } catch (e) { khung.replaceChildren(khoiLoi(e, nap)); return; }
    khung.replaceChildren(...(t.co ? co(t) : chua(t)));
  }
  const chua = (t) => [h("h2", { class: "wiki-ten" }, t.ten), h("div", { class: "trong" }, bieu("wiki", 28), h("h2", {}, "Chưa có ghi chú này"),
    t.gan.length > 0 && h("p", {}, "Tên gần giống: ", t.gan.map((g, i) => [i ? ", " : "", noiWiki(g.duong, g.ten)])),
    t.nhac_o.length > 0 && h("p", {}, "Được nhắc ở: ", t.nhac_o.map((g, i) => [i ? ", " : "", noiWiki(g.duong, g.ten)])),
    nut("Tạo ghi chú", lamNut(async () => { const { duong } = await goi("POST", "/wiki/xu-ly", { viec: "tao", den: t.ten }); sangSua(duong); }), { bt: "them", kieu: "nut-xac-nhan" }))];
  function co(t) {
    const than = h("div", { class: "van-ban" }), dc = [t.duong];
    veVao(than, t.chu, t.duong.split("/").slice(0, -1).join("/"));
    const thieu = new Set(t.thieu);
    than.querySelectorAll(".noi-wiki").forEach((a) => { if (thieu.has(a.dataset.ten)) { a.classList.add("thieu"); a.title = "Chưa có ghi chú này, bấm để tạo"; } });
    const nguon = t.nguon.map((n) => h("li", { id: "nguon-" + n.so, tabindex: "-1" }, h("span", { class: "so-nguon" }, n.so), h("div", {},
      h("div", { class: "hang" }, !n.tep ? h("strong", {}, n.ten) : /^https?:/.test(n.tep) ? h("a", { href: n.tep, target: "_blank", rel: "noopener noreferrer" }, n.ten) : n.con ? nutTep(n.tep, n.ten) : h("span", {}, n.ten, h("span", { class: "nho" }, " (tệp không còn)")), h("span", { class: "nho" }, n.ghi)),
      n.trich && h("blockquote", {}, n.trich))));
    gan(than, t.nguon);
    const laNgay = /^Ghi chú ngày\//.test(t.duong), dauTrang = /^# (.+)\n?/.exec(t.chu);
    if (dauTrang) than.firstChild?.remove();
    return [h("header", { class: "wiki-dau-trang" }, h("h2", { class: "wiki-ten" }, dauTrang ? dauTrang[1] : t.ten),
      h("p", { class: "nho" }, [thuMuc(t.duong), t.sua ? `sửa ${lucNao(t.sua, true)}` : "chưa có chữ nào", t.ten_khac.length && "còn gọi: " + t.ten_khac.join(", ")].filter(Boolean).join(" · "), t.xem_lai && [" · ", h("span", { class: t.qua_han ? "huy cho" : "" }, (t.qua_han ? "Quá hạn xem lại từ " : "xem lại ") + ngay(t.xem_lai))]),
      h("div", { class: "hang" }, !t.chua_co_tep && nut("Sửa", () => sangSua(t.duong), { bt: "sua" }),
        t.qua_han && nut("Vẫn đúng", lamNut(async () => { await goi("POST", "/wiki/xu-ly", { viec: "van_dung", duong: t.duong }); nap(); }), { bt: "xong" }), !t.chua_co_tep && [h("a", { class: "nut", href: "#/do-thi/" + encodeURIComponent(t.duong) }, bieu("do_thi"), "Xem trong đồ thị"),
          thucDon("Việc với ghi chú này", "ba_cham", () => [["sua", "Đổi tên", () => doiTen(t.duong, (d) => location.replace(dia(d)))], ["thu_muc", "Chuyển chỗ", () => chuyenCho(dc, (d) => location.replace(dia(d)))],
            ["tep", "Mở ở trang Tệp", () => { location.hash = diaTrang(t.duong); }], ["xoa", "Xoá", () => boTep(dc, (coLai) => { location.hash = coLai ? dia(t.duong) : "#/wiki"; })]])])),
    t.chu.trim() ? than : h("p", { class: "nho" }, "Ghi chú còn trống. Bấm Sửa để viết."),
    laNgay && ghiNhanh(nap),
    nguon.length > 0 && h("section", { class: "wiki-phan", "aria-label": "Nguồn" }, h("h3", {}, "Nguồn"), h("ol", { class: "wiki-nguon" }, nguon)),
    t.nhac_toi.length > 0 && h("section", { class: "wiki-phan", "aria-label": "Được nhắc ở" }, h("h3", {}, `${t.nhac_toi.length} ghi chú khác nhắc tới ghi chú này`),
      h("ul", { class: "wiki-ds" }, t.nhac_toi.map((n) => h("li", {}, h("a", { href: dia(n.duong) }, h("strong", {}, n.ten), n.doan && h("span", { class: "nho" }, doanVan(n.doan)))))))].filter(Boolean);
  }
  await nap();
}

const doanVan = (s) => s.replace(/!?\[\[([^\]|]+)(?:\|([^\]]*))?\]\]/g, (_, a, b) => b || a).replace(/\*\*|__|`/g, "");

// Số nguồn `[^1]` trong chữ thành nút nhỏ: bấm thì xuống đúng dòng nguồn.
function gan(than, nguon) {
  const biet = new Map(nguon.map((n) => [String(n.so), n])), nut = document.createTreeWalker(than, NodeFilter.SHOW_TEXT), ds = [];
  while (nut.nextNode()) if (/\[\^\d+\]/.test(nut.currentNode.data) && !nut.currentNode.parentElement.closest("pre, code")) ds.push(nut.currentNode);
  for (const n of ds) n.replaceWith(...n.data.replace(/ (?=\[\^)/g, "\u00a0").split(/(\[\^\d+\])/).map((c) => {
    const so = /^\[\^(\d+)\]$/.exec(c)?.[1];
    return so ? h("button", { type: "button", class: "so-nguon", "aria-label": "Nguồn " + so, title: biet.get(so)?.trich || "", onclick: () => { const o = document.getElementById("nguon-" + so); o?.scrollIntoView({ block: "center" }); o?.focus({ preventScroll: true }); } }, so) : c;
  }));
}

function ghiNhanh(xong) {
  const o = h("input", { type: "text", placeholder: "Ghi nhanh một dòng", "aria-label": "Ghi nhanh một dòng", maxlength: "2000" });
  const f = h("form", { class: "wiki-tim", onsubmit: async (e) => { e.preventDefault(); if (!o.value.trim()) return; try { await goi("POST", "/wiki/hom-nay", { chu: o.value }); await xong(); document.querySelector(".wiki-tim input")?.focus(); } catch (x) { baoLoi(x); } } }, o, h("button", { class: "nut", type: "submit" }, "Ghi"));
  return f;
}

// ---------- danh sách ----------
async function veDanhSach(goc, xemTruoc) {
  const than = h("div", { class: "ds-the" });
  let hen, lan = 0;
  const oTim = h("input", { type: "search", placeholder: "Tìm trong ghi chú", "aria-label": "Tìm trong ghi chú", oninput: () => { clearTimeout(hen); hen = setTimeout(napDs, 160); } });
  const dem = h("span", { class: "huy cho", hidden: true });
  const chon = h("div", { class: "chon-tong", role: "radiogroup", "aria-label": "Phần đang xem" }, [["ds", "Ghi chú"], ["xem", "Cần xem"]].map(([m, ten]) =>
    h("label", {}, h("input", { type: "radio", name: "wiki-phan", value: m, checked: (m === "xem") === xemTruoc, onchange: () => { oTim.parentNode.hidden = m === "xem"; m === "xem" ? napSoat() : napDs(); } }), h("span", {}, ten, m === "xem" && [" ", dem]))));
  goc.append(h("div", { class: "hang" }, chon, h("span", { class: "day hang" }, nut("Hôm nay", lamNut(moHomNay), { bt: "viec", title: "Mở ghi chú hôm nay" }), nut("Thêm", moi, { bt: "them", title: "Tạo một ghi chú mới" }))),
    h("div", { class: "wiki-tim", hidden: xemTruoc }, oTim), than);

  function moi() {
    const ten = h("input", { type: "text", required: true, maxlength: "90" });
    const d = hop("Ghi chú mới", bieuMau([oNhap("Tên ghi chú", ten, "Lưu trong thư mục Wiki của trang Tệp.")], "Tạo", async () => { const { duong } = await goi("POST", "/wiki/xu-ly", { viec: "tao", den: ten.value }); d.close(); location.hash = dia(duong) + "?sua"; }));
    ten.focus();
  }

  async function napDs() {
    const nay = ++lan, q = oTim.value.trim();
    let r;
    try { r = await lay("/wiki?q=" + encodeURIComponent(q)); } catch (e) { than.replaceChildren(khoiLoi(e, napDs)); return; }
    if (nay !== lan) return;
    than.replaceChildren(...(r.ds.length ? [
      h("ul", { class: "wiki-ds" }, r.ds.map((t) => h("li", {}, h("a", { href: dia(t.duong) }, h("strong", {}, t.ten), t.qua_han && h("span", { class: "huy cho" }, "Quá hạn"), h("span", { class: "nho phu" }, [thuMuc(t.duong), lucNao(t.sua)].filter(Boolean).join(" · ")), t.doan && h("span", { class: "nho" }, doanVan(t.doan)))))),
      !q && r.tong > r.ds.length && h("p", { class: "nho giua" }, `Đang hiện ${r.ds.length} ghi chú mới sửa trong ${r.tong.toLocaleString("vi-VN")}. Gõ vào ô tìm để thấy ghi chú khác.`)].filter(Boolean)
      : [q ? h("p", { class: "nho giua" }, "Không có ghi chú nào khớp.") : h("div", { class: "trong" }, bieu("wiki", 28), h("h2", {}, "Wiki còn trống"),
        h("p", {}, "Wiki là tập ghi chú để dùng lại: công thức, quy định, kinh nghiệm. Tài liệu gốc như Excel, PDF thì bỏ vào ", h("a", { href: "#/tep" }, "Tệp"), "."),
        h("ol", {}, h("li", {}, "Bấm Thêm để tự viết một ghi chú."), h("li", {}, "Hoặc gửi một tài liệu vào trò chuyện rồi bảo \"đưa vào Wiki\", Zero chắt ra ghi chú có ghi nguồn."), h("li", {}, "Lần sau hỏi, Zero trả lời theo các ghi chú này.")), h("a", { class: "nut", href: "#/tro-chuyen" }, "Mở trò chuyện"))]));
    if (r.tai_lieu) than.append(h("p", { class: "nho giua" }, `${r.tai_lieu.toLocaleString("vi-VN")} tài liệu của bot và chuyên gia nằm ở `, h("a", { href: diaTrang("Tài liệu") }, "trang Tệp, thư mục Tài liệu"), "."));
  }

  // Mỗi loại: tên, giải thích, một dòng cho mỗi chỗ. Nút nào cũng chỉ đụng một chỗ và hoàn tác được.
  async function napSoat() {
    const nay = ++lan;
    let s;
    try { s = await lay("/wiki/soat"); } catch (e) { than.replaceChildren(khoiLoi(e, napSoat)); return; }
    datDem(s);
    if (nay !== lan || oTim.parentNode.hidden === false) return;
    const lam = (chu, than_, bt) => nut(chu, lamNut(async () => { const { ma } = await goi("POST", "/wiki/xu-ly", than_); await napSoat(); bao("Đã xong.", { hoanTac: async () => { await goi("POST", "/wiki/hoan-tac", { ma }); napSoat(); } }); }), { bt });
    const trang = (d) => h("a", { class: "noi-wiki", href: dia(d.duong) }, d.ten);
    const LOAI = [
      ["mau_thuan", "Hai nguồn nói khác nhau", "Zero giữ cả hai và nói rõ khi trả lời. Chọn bên đúng thì bên kia bị gạch, vẫn xem lại được.", (d) => [h("p", {}, trang(d)), h("ul", { class: "wiki-hai" }, h("li", {}, d.cu), h("li", {}, d.moi)),
        h("div", { class: "hang" }, lam("Dòng trên đúng", { viec: "chon", duong: d.duong, so: d.so, giu: "cu" }), lam("Dòng dưới đúng", { viec: "chon", duong: d.duong, so: d.so, giu: "moi" }), lam("Cả hai đều đúng", { viec: "chon", duong: d.duong, so: d.so, giu: "ca_hai" }))]],
      ["trung", "Hai ghi chú nói gần như cùng một chuyện", "Gộp thì ý và nguồn dồn về một ghi chú, tên kia thành tên gọi khác.", (d) => [h("p", {}, trang(d), " và ", trang({ duong: d.vao, ten: d.ten_vao })), h("div", { class: "hang" }, lam(`Gộp vào ${d.ten_vao}`, { viec: "gop", duong: d.duong, den: d.vao }), lam(`Gộp vào ${d.ten}`, { viec: "gop", duong: d.vao, den: d.duong }))]],
      ["qua_han", "Tới hạn xem lại", "Zero vẫn dùng nhưng nói rõ là ghi từ lâu.", (d) => [h("p", {}, trang(d), h("span", { class: "nho" }, ` hạn ${ngay(d.tu)}`)), h("div", { class: "hang" }, lam("Vẫn đúng", { viec: "van_dung", duong: d.duong }, "xong"))]],
      ["lien_ket_chet", "Liên kết tới ghi chú chưa có", "", (d) => [h("p", {}, h("strong", {}, d.ten), h("span", { class: "nho" }, " nhắc ở "), d.o.map((o, i) => [i ? ", " : "", trang(o)]), d.so > d.o.length && h("span", { class: "nho" }, ` và ${d.so - d.o.length} chỗ nữa`)),
        h("div", { class: "hang" }, d.gan.map((g) => lam(`Nối sang ${g.ten}`, { viec: "noi_sang", duong: g.duong, den: d.ten }, "wiki")), lam("Tạo ghi chú", { viec: "tao", den: d.ten }, "them"), d.so === 1 && lam("Bỏ liên kết", { viec: "bo_lien_ket", duong: d.o[0].duong, den: d.ten }))]],
      ["khong_nguon", "Ghi chú Zero viết mà không ghi nguồn", "Chưa rõ điều này lấy từ đâu. Anh chị đọc lại, đúng thì xác nhận là hết báo.", (d) => [h("p", {}, trang(d)), h("div", { class: "hang" }, lam("Đúng rồi", { viec: "xac_nhan", duong: d.duong }, "xong"), nut("Nhờ Zero tìm nguồn", () => {
        localStorage.setItem(`zero.nhap.${phien.boNao}.moi`, JSON.stringify({ chu: `Tìm trong các tệp của tôi xem ghi chú [[${d.ten}]] lấy từ đâu, rồi ghi nguồn vào ghi chú đó.`, tep: [] })); location.hash = "#/tro-chuyen"; }, { bt: "chat" }))]],
      ["mo_coi", "Ghi chú đứng một mình", "Chưa nối với ghi chú nào nên khó gặp lại.", (d) => [h("p", {}, trang(d)), d.gan && h("div", { class: "hang" }, lam(`Nối với ${d.gan.ten}`, { viec: "noi", duong: d.duong, den: d.gan.duong }))]]];
    const co = LOAI.filter(([k]) => s[k].length);
    than.replaceChildren(...(co.length ? co.map(([k, ten, giai, ve]) => {
      const ul = h("ul", {}), them = (tu) => { ul.append(...s[k].slice(tu, tu + 20).map((d) => h("li", {}, ve(d)))); con.hidden = ul.children.length >= s[k].length; };
      const con = nut("Xem thêm", () => them(ul.children.length), { kieu: "nut-chu" });
      them(0);
      return h("section", { class: "the-kinh wiki-soat", "aria-label": ten }, h("h2", {}, ten, " ", h("span", { class: "huy" }, s[k].length)), giai && h("p", { class: "nho" }, giai), ul, con);
    }) : [h("div", { class: "trong" }, bieu("xong", 28), h("h2", {}, "Wiki đang gọn gàng"), h("p", {}, "Không có liên kết hỏng, ghi chú quá hạn hay chỗ nào nói khác nhau."))]));
  }
  const datDem = (s) => { const n = Object.values(s).reduce((a, x) => a + x.length, 0); dem.textContent = n; dem.hidden = !n; };
  if (xemTruoc) await napSoat(); else { await napDs(); lay("/wiki/soat").then(datDem, () => {}); }
}

const ve = (goc, con) => { const [d, kem] = (con || "").split("?"), ten = decodeURIComponent(d); return !ten || ten === "can-xem" ? veDanhSach(goc, ten === "can-xem") : kem === "sua" ? veSua(goc, ten) : veMot(goc, ten); };
export const trang = [{ ma: "wiki", ten: "Wiki", tenThe: "Mọi ghi chú", bt: "wiki", nhom: "nao", thu: 1, ta: "Sổ ghi chú của anh chị: công thức, quy định, kinh nghiệm. Ghi chú này nhắc tới ghi chú kia thì bấm qua lại được. Mỗi ghi chú cũng là một tệp ở trang Tệp.", ve }];
export const lenh = [{ ma: "hom-nay", ten: "Mở ghi chú hôm nay", chay: () => moHomNay().catch(baoLoi) }];
