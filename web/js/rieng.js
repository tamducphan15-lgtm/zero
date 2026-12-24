// Tài liệu, bài học, trí nhớ riêng của một chuyên gia hay một phòng Team. Cả hai trang dùng chung khối này.
import { h, bieu, nut, nutHinh, bao, baoLoi, hop, lucNao, khoiLoi, bieuMau, oNhap } from "./dom.js";
import { goi, lay, dayTep, tenTep } from "./goi.js";

const HINH = { tep: "tep", thu_muc: "thu_muc", web: "lien_ket" };

// Danh sách tệp của bộ não để bấm chọn. chonThuMuc: được chọn cả thư mục
export function dsChonTep(xong, { chonThuMuc } = {}) {
  const oDs = h("ul", { class: "ds-gan rieng-chon" });
  const mo = async (duong) => {
    try {
      const r = await lay("/tep/mo?duong=" + encodeURIComponent(duong)), truoc = duong && duong + "/";
      const muc = r.muc.sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0], "vi"));
      oDs.replaceChildren(...[duong && h("li", {}, nut(duong, () => mo(duong.split("/").slice(0, -1).join("/")), { kieu: "nut-chu rieng-len" }), chonThuMuc && nut("Thêm cả thư mục này", () => xong(duong))),
        ...muc.map(([ten, laThuMuc]) => h("li", {}, h("button", { type: "button", class: "cg-mo cg-chon", onclick: () => (laThuMuc ? mo(truoc + ten) : xong(truoc + ten)) }, bieu(laThuMuc ? "thu_muc" : "tep", 18), h("span", {}, ten)))), !muc.length && h("li", { class: "nho" }, duong ? "Thư mục trống." : "Chưa có tệp nào.")].filter(Boolean));
    } catch (e) { oDs.replaceChildren(h("li", {}, khoiLoi(e))); }
  };
  mo("");
  return oDs;
}

// Một nút mở hộp chọn tệp của máy, tải lên rồi đưa đường dẫn cho xong(). nhieu: chọn được nhiều tệp
export function nutTaiTep(xong, { nhieu, kieu = "nut-xac-nhan" } = {}) {
  const chon = h("input", { type: "file", multiple: !!nhieu, class: "an-mat", tabindex: "-1", "aria-hidden": "true", onchange: async () => {
    const tep = [...chon.files]; chon.value = ""; if (!tep.length) return;
    b.disabled = true; b.lastChild.textContent = "Đang tải lên";
    try { const ds = []; for (const t of tep) ds.push((await dayTep(t)).duong_dan); await xong(nhieu ? ds : ds[0]); } catch (e) { baoLoi(e); }
    b.disabled = false; b.lastChild.textContent = "Tải tệp từ máy";
  } });
  const b = nut("Tải tệp từ máy", () => chon.click(), { bt: "nhap_vao", kieu });
  return h("div", {}, b, chon);
}

function chonTaiLieu(them) {
  const xong = async (ds) => { await them([].concat(ds)); d.close(); }, xongTep = (duong) => xong(duong).catch(baoLoi);
  const oWeb = h("input", { type: "url", placeholder: "https://", required: true }), oDan = h("textarea", { rows: "5", required: true, placeholder: "Bánh sừng bò 30.000đ\nTrà đào 45.000đ" }), oTen = h("input", { type: "text", value: "Bảng giá", required: true, maxlength: "80" });
  const gap = (ten, ...than) => h("details", { class: "cong-cu" }, h("summary", {}, bieu("mui_ten", 16), ten), h("div", { class: "khoi" }, than));
  const d = hop("Thêm tài liệu", h("p", { class: "nho" }, "Tải tệp mới, dán chữ, hoặc bấm một tệp đã có trong Zero. Đọc được Word, Excel, PDF và tệp chữ."), nutTaiTep(xong, { nhieu: true }),
    gap("Dán chữ vào đây", bieuMau([oNhap("Nội dung", oDan, "Bảng giá thì mỗi dòng một món kèm giá."), oNhap("Đặt tên", oTen)], "Lưu và thêm", async () => xong((await dayTep(new File([oDan.value], oTen.value.trim().replace(/[\\/:*?"<>|]+/g, "-") + ".md", { type: "text/markdown" }))).duong_dan))),
    gap("Địa chỉ trang web", bieuMau([oNhap("Địa chỉ", oWeb)], "Thêm trang web", () => xong(oWeb.value))),
    h("div", {}, h("strong", {}, "Tệp đã có trong Zero"), dsChonTep(xongTep, { chonThuMuc: true })));
}

// duong: đường API của chủ, như "/chuyen-gia/<mã>". ten: tên chủ. quan: được thêm, bỏ tài liệu và bài học
// dau(co): khối đứng đầu, gọi lại sau mỗi lần đổi; co: đã có tài liệu nào chưa
export async function khoiRieng(o, duong, ten, quan, dau) {
  const r = await lay(duong + "/rieng"), lai = () => khoiRieng(o, duong, ten, quan, dau).catch(baoLoi);
  const bo = (nhan, viec, laiViec) => nutHinh("xoa", nhan, async () => { try { await viec(); await lai(); bao("Đã bỏ.", { hoanTac: async () => { await laiViec(); await lai(); } }); } catch (e) { baoLoi(e); } });
  const them = async (d) => { await goi("POST", duong + "/tai-lieu", { duong: d }); await lai(); }, themCac = async (ds) => { for (const d of ds) await goi("POST", duong + "/tai-lieu", { duong: d }); await lai(); bao(ds.length > 1 ? `Đã thêm ${ds.length} tài liệu.` : `Đã thêm ${tenTep(ds[0]) || ds[0]}.`); }, boTep = (d) => goi("POST", duong + "/tai-lieu/bo", { duong: d });
  const ds = (muc, trong) => (muc.length ? h("ul", { class: "ds-gan" }, muc) : h("p", { class: "nho" }, trong));
  const tren = await dau?.(r.tai_lieu.length > 0);
  o.replaceChildren(...[tren].filter(Boolean), h("div", { class: "ud-ten" }, h("h2", {}, "Tài liệu riêng"), quan && nut("Thêm tài liệu", () => chonTaiLieu(themCac), { bt: "them", kieu: "rieng-them" })),
    ds(r.tai_lieu.map((t) => h("li", {}, h("div", { class: "rieng-dong" }, bieu(HINH[t.kieu], 18), h("div", {}, t.kieu === "web" ? h("a", { href: t.duong, target: "_blank", rel: "noopener noreferrer" }, t.duong) : h("a", { href: "#/tep/" + encodeURIComponent(t.duong) }, t.duong),
      !t.con ? h("p", { class: "nho nhac" }, "Không còn ở chỗ này.") : t.kieu === "web" ? h("p", { class: "nho" }, "Mở ra đọc khi cần.") : !t.tim_duoc && h("p", { class: "nho" }, "Loại tệp này không tìm sẵn theo câu hỏi được, chỉ mở khi cần."))),
      quan && bo("Bỏ tài liệu " + t.duong, () => boTep(t.duong), () => them(t.duong)))), `Chưa có. Thêm bảng giá, quy định, mẫu: câu hỏi khớp đoạn nào thì ${ten} được đưa sẵn đoạn đó.`),
    h("h3", {}, "Điều đã dặn"), ds(r.bai_hoc.map((b) => h("li", { class: b.bat ? "" : "tat" }, h("div", {}, h("strong", {}, b.dung_la), h("p", { class: "nho" }, b.khi_nao + (b.bat ? "" : " · Bản nháp, chưa dùng"))),
      quan && bo("Bỏ điều đã dặn", () => goi("DELETE", "/bai-hoc/" + b.ma), () => goi("POST", `/bai-hoc/${b.ma}/lay-lai`)))), `Chưa có. Sửa một câu trả lời của ${ten}, hay dặn ngay trong cuộc trò chuyện.`),
    h("h3", {}, "Điều đã nhớ"), ds(r.dieu.map((d) => h("li", {}, h("div", {}, d.ten && h("strong", {}, d.ten + ": "), d.chu, h("p", { class: "nho" }, d.hoi ? "Đang chờ anh chị trả lời: " + d.hoi : lucNao(d.luc, true))),
      bo("Quên điều này", () => goi("DELETE", "/tri-nho/" + d.ma), () => goi("POST", `/tri-nho/${d.ma}/lay-lai`)))), "Chưa có."));
}
