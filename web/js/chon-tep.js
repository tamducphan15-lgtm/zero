// Chọn một tệp đã có trong Zero, hay tải tệp mới từ máy. Vài trang dùng chung.
import { h, bieu, nut, baoLoi, khoiLoi } from "./dom.js";
import { lay, dayTep } from "./goi.js";

// Danh sách tệp của trợ lý để bấm chọn. chonThuMuc: được chọn cả thư mục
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
// cat: cất các tệp vào đâu, trả về các đường dẫn; bỏ trống là vào chỗ của tệp gửi trong trò chuyện
export function nutTaiTep(xong, { nhieu, kieu = "nut-xac-nhan", cat = async (tep) => { const ds = []; for (const t of tep) ds.push((await dayTep(t)).duong_dan); return ds; } } = {}) {
  const chon = h("input", { type: "file", multiple: !!nhieu, class: "an-mat", tabindex: "-1", "aria-hidden": "true", onchange: async () => {
    const tep = [...chon.files]; chon.value = ""; if (!tep.length) return;
    b.disabled = true; b.lastChild.textContent = "Đang tải lên";
    try { const ds = await cat(tep); if (ds) await xong(nhieu ? ds : ds[0]); } catch (e) { baoLoi(e); }
    b.disabled = false; b.lastChild.textContent = "Tải tệp từ máy";
  } });
  const b = nut("Tải tệp từ máy", () => chon.click(), { bt: "len", kieu });
  return h("div", {}, b, chon);
}
