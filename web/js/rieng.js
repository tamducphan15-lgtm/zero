// Tài liệu, bài học, trí nhớ riêng của một chuyên gia hay một phòng Team. Cả hai trang dùng chung khối này.
import { h, bieu, nut, nutHinh, bao, baoLoi, hop, lucNao, khoiLoi } from "./dom.js";
import { goi, lay } from "./goi.js";

const HINH = { tep: "tep", thu_muc: "thu_muc", web: "lien_ket" };

function chonTaiLieu(them) {
  const oDs = h("ul", { class: "ds-gan rieng-chon" }), oWeb = h("input", { type: "url", placeholder: "https://", "aria-label": "Địa chỉ trang web" });
  const xong = async (duong) => { try { await them(duong); d.close(); } catch (e) { baoLoi(e); } };
  const mo = async (duong) => {
    try {
      const r = await lay("/tep/mo?duong=" + encodeURIComponent(duong)), truoc = duong && duong + "/";
      const muc = r.muc.sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0], "vi"));
      oDs.replaceChildren(...[duong && h("li", {}, nut(duong, () => mo(duong.split("/").slice(0, -1).join("/")), { kieu: "nut-chu rieng-len" }), nut("Thêm cả thư mục này", () => xong(duong))),
        ...muc.map(([ten, laThuMuc]) => h("li", {}, h("button", { type: "button", class: "cg-mo cg-chon", onclick: () => (laThuMuc ? mo(truoc + ten) : xong(truoc + ten)) }, bieu(laThuMuc ? "thu_muc" : "tep", 18), h("span", {}, ten)))), !muc.length && h("li", { class: "nho" }, "Thư mục trống.")].filter(Boolean));
    } catch (e) { oDs.replaceChildren(h("li", {}, khoiLoi(e))); }
  };
  const d = hop("Thêm tài liệu", h("p", { class: "nho" }, "Bấm một tệp để thêm, bấm thư mục để mở. Tệp chưa có thì tải lên ở trang Tệp trước."), oDs,
    h("form", { class: "hang rieng-web", onsubmit: (e) => { e.preventDefault(); xong(oWeb.value); } }, oWeb, h("button", { type: "submit" }, "Thêm trang web")));
  mo("");
}

// duong: đường API của chủ, như "/chuyen-gia/<mã>". ten: tên chủ. quan: được thêm, bỏ tài liệu và bài học
export async function khoiRieng(o, duong, ten, quan) {
  const r = await lay(duong + "/rieng"), lai = () => khoiRieng(o, duong, ten, quan).catch(baoLoi);
  const bo = (nhan, viec, laiViec) => nutHinh("xoa", nhan, async () => { try { await viec(); await lai(); bao("Đã bỏ.", { hoanTac: async () => { await laiViec(); await lai(); } }); } catch (e) { baoLoi(e); } });
  const them = async (d) => { await goi("POST", duong + "/tai-lieu", { duong: d }); await lai(); }, boTep = (d) => goi("POST", duong + "/tai-lieu/bo", { duong: d });
  const ds = (muc, trong) => (muc.length ? h("ul", { class: "ds-gan" }, muc) : h("p", { class: "nho" }, trong));
  o.replaceChildren(h("div", { class: "ud-ten" }, h("h2", {}, "Tài liệu riêng"), quan && nut("Thêm tài liệu", () => chonTaiLieu(them), { bt: "them" })),
    ds(r.tai_lieu.map((t) => h("li", {}, h("div", { class: "rieng-dong" }, bieu(HINH[t.kieu], 18), h("div", {}, t.kieu === "web" ? h("a", { href: t.duong, target: "_blank", rel: "noopener noreferrer" }, t.duong) : h("a", { href: "#/tep/" + encodeURIComponent(t.duong) }, t.duong),
      !t.con ? h("p", { class: "nho nhac" }, "Không còn ở chỗ này.") : t.kieu === "web" ? h("p", { class: "nho" }, "Mở ra đọc khi cần.") : !t.tim_duoc && h("p", { class: "nho" }, "Loại tệp này không tìm sẵn theo câu hỏi được, chỉ mở khi cần."))),
      quan && bo("Bỏ tài liệu " + t.duong, () => boTep(t.duong), () => them(t.duong)))), `Chưa có. Thêm bảng giá, quy định, mẫu: câu hỏi khớp đoạn nào thì ${ten} được đưa sẵn đoạn đó.`),
    h("h3", {}, "Điều đã dặn"), ds(r.bai_hoc.map((b) => h("li", { class: b.bat ? "" : "tat" }, h("div", {}, h("strong", {}, b.dung_la), h("p", { class: "nho" }, b.khi_nao + (b.bat ? "" : " · Bản nháp, chưa dùng"))),
      quan && bo("Bỏ điều đã dặn", () => goi("DELETE", "/bai-hoc/" + b.ma), () => goi("POST", `/bai-hoc/${b.ma}/lay-lai`)))), `Chưa có. Sửa một câu trả lời của ${ten}, hay dặn ngay trong cuộc trò chuyện.`),
    h("h3", {}, "Điều đã nhớ"), ds(r.dieu.map((d) => h("li", {}, h("div", {}, d.ten && h("strong", {}, d.ten + ": "), d.chu, h("p", { class: "nho" }, d.hoi ? "Đang chờ anh chị trả lời: " + d.hoi : lucNao(d.luc, true))),
      bo("Quên điều này", () => goi("DELETE", "/tri-nho/" + d.ma), () => goi("POST", `/tri-nho/${d.ma}/lay-lai`)))), "Chưa có."));
}
