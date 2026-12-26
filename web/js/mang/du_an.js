// Trang một dự án: tên, hình, hướng dẫn riêng, thư mục, chuyên gia mặc định, người được mời, tài liệu và điều đã học riêng.
import { h, bieu, nut, NET, khoiLoi, bieuMau, oNhap, bao, baoLoi, thuong, khungDs, conTrong } from "../dom.js";
import { goi, lay } from "../goi.js";
import { khoiRieng } from "../rieng.js";
import { hinhDuAn } from "../du-an.js";

NET.cua_hang = "M3 9l1.5-5h15L21 9M3 9v11a1 1 0 0 0 1 1h16a1 1 0 0 0 1-1V9M3 9a3 3 0 0 0 6 0 3 3 0 0 0 6 0 3 3 0 0 0 6 0M9 21v-6h6v6";
NET.nha = "M3 11l9-8 9 8M5 10v10a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1V10M10 21v-6h4v6";
NET.tim_yeu = "M19 14c1.5-1.5 3-3.2 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.8 0-3 .5-4.5 2-1.5-1.5-2.7-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4 3 5.5l7 7Z";
const HINH = { thu_muc: "Thư mục", dich: "Mục tiêu", cua_hang: "Cửa hàng", chat: "Trò chuyện", wiki: "Sách", bang: "Bảng số", nha: "Nhà", tim_yeu: "Trái tim" };
const chonO = (cap, chon) => h("select", {}, cap.map(([v, t]) => h("option", { value: v, selected: v === chon }, t)));

async function mau(d, kho, gui, nhanNut, phu) {
  const ten = h("input", { type: "text", required: true, maxlength: "80", value: d.ten || "" }), hd = h("textarea", { rows: "6", maxlength: "8000", value: d.huong_dan || "", placeholder: "Dự án này làm gì, cho ai. Xưng hô thế nào. Luôn giữ điều gì, không làm gì." });
  const thuMuc = await lay("/tep/thu-muc"), oThuMuc = chonO([["", "Không gắn"], ...thuMuc.map((t) => [t, t])], d.thu_muc), oCg = chonO([["", "Zero"], ...kho.chuyen_gia.map((c) => [c.ma, c.ten])], d.chuyen_gia?.ma);
  const hinh = h("fieldset", { class: "tm-nhom" }, h("legend", {}, "Biểu tượng"), h("div", { class: "da-hinh" }, Object.entries(HINH).map(([k, t]) => h("label", { title: t }, h("input", { type: "radio", name: "da-hinh", value: k, checked: (d.hinh || "thu_muc") === k, "aria-label": t }), h("span", {}, bieu(NET[k] ? k : "thu_muc", 20))))));
  const co = (d.nguoi || []).map((n) => n.ma), moi = h("div", { class: "tm-chon" }, kho.nguoi.map((n) => h("label", {}, h("input", { type: "checkbox", value: n.ma, checked: co.includes(n.ma) }), h("span", {}, n.ten))));
  return bieuMau([oNhap("Tên dự án", ten), hinh, oNhap("Hướng dẫn riêng", hd, "Mọi cuộc trong dự án đều theo đoạn này."), h("div", { class: "cg-hai" }, oNhap("Thư mục của dự án", oThuMuc, "Tệp làm ra để ở đây, và được tìm sẵn theo câu hỏi."), oNhap("Ai trả lời cuộc mới", oCg)),
    kho.nguoi.length > 0 && h("fieldset", { class: "tm-nhom" }, h("legend", {}, "Mời người dùng"), moi, h("p", { class: "nho" }, "Ai được mời thì đọc được mọi cuộc và tài liệu trong dự án, và nhắn tiếp được. Khi đó Zero không mang trí nhớ riêng của ai vào các cuộc này."))].filter(Boolean),
  nhanNut, () => gui({ ten: ten.value, hinh: hinh.querySelector(":checked").value, huong_dan: hd.value, thu_muc: oThuMuc.value, chuyen_gia: oCg.value, nguoi: [...moi.querySelectorAll(":checked")].map((x) => x.value) }), phu);
}

async function ve(goc, ma) {
  try {
    const kho = await lay("/du-an");
    if (!goc.isConnected) return;
    if (ma && ma !== "moi") return await veMot(goc, ma, kho);
    if (ma === "moi") {
      const f = await mau({}, kho, async (t) => { const d = await goi("POST", "/du-an", t); location.hash = "#/du-an/" + d.ma; }, "Tạo dự án", h("a", { class: "nut", href: "#/tro-chuyen" }, "Thôi"));
      goc.append(h("section", { class: "the-kinh khoi" }, h("h1", {}, "Dự án mới"), h("p", { class: "nho" }, trang[0].ta), f));
      return f.querySelector("input").focus();
    }
    const moi = () => { location.hash = "#/du-an/moi"; }, tim = h("input", { type: "search", placeholder: "Tìm dự án", "aria-label": "Tìm dự án", oninput: () => bay() }), o = h("div");
    const khung = khungDs({ tim, nut: nut("Dự án mới", moi, { bt: "them", kieu: "nut-xac-nhan" }) });
    const the = (d) => h("li", { class: "the-kinh da-the" }, h("a", { class: "cg-mo", href: "#/du-an/" + d.ma }, hinhDuAn(d, 24), h("div", {}, h("strong", {}, d.ten), h("p", {}, d.so_cuoc ? `${d.so_cuoc} cuộc` : "Chưa có cuộc nào"))), h("a", { class: "nut-chu", href: "#/tro-chuyen/da." + d.ma, "aria-label": "Trò chuyện trong " + d.ten }, "Trò chuyện"));
    function bay() {
      const t = thuong(tim.value.trim()), ds = kho.ds.filter((d) => thuong(d.ten).includes(t));
      o.replaceChildren(ds.length ? h("ul", { class: "cg-luoi" }, ds.map(the)) : t ? conTrong("Không có dự án nào khớp.") : conTrong("Chưa có dự án nào. Dự án gom các cuộc cùng một việc lớn, dùng chung tài liệu và lời dặn.", nut("Dự án mới", moi)));
    }
    bay(); khung.ds.append(o); goc.append(khung.el);
    if (kho.rac.length) khung.ds.append(h("details", { class: "viec-xong" }, h("summary", {}, bieu("mui_ten", 16), `Dự án đã bỏ (${kho.rac.length})`), h("ul", { class: "ds-gan" }, kho.rac.map((d) => h("li", {}, h("strong", {}, d.ten), nut("Lấy lại", async () => { try { await goi("POST", `/du-an/${d.ma}/lay-lai`); location.hash = "#/du-an/" + d.ma; } catch (e) { baoLoi(e); } }))))));
  } catch (e) { goc.replaceChildren(khoiLoi(e, () => { goc.replaceChildren(); ve(goc, ma); })); }
}

async function veMot(goc, ma, kho) {
  const d = await lay("/du-an/" + ma), rieng = h("section", { class: "the-kinh ung-dung" });
  const boDuAn = async () => {
    try { await goi("DELETE", "/du-an/" + ma); } catch (e) { return baoLoi(e); }
    location.hash = "#/du-an"; bao(`Đã bỏ dự án ${d.ten}. Các cuộc về lại danh sách chung.`, { hoanTac: async () => { await goi("POST", `/du-an/${ma}/lay-lai`); location.hash = "#/du-an/" + ma; } });
  };
  goc.append(h("section", { class: "the-kinh khoi" }, h("div", { class: "hang" }, hinhDuAn(d, 26), h("h1", {}, d.ten), h("a", { class: "nut nut-xac-nhan day", href: "#/tro-chuyen/da." + ma }, "Trò chuyện trong dự án")),
    d.cua_toi ? await mau(d, kho, async (t) => { await goi("PATCH", "/du-an/" + ma, t); bao("Đã lưu. Áp dụng từ câu sau."); }, "Lưu") : [d.huong_dan && h("p", { class: "van-tho" }, d.huong_dan), h("p", { class: "nho" }, "Người trong dự án: " + d.nguoi.map((n) => n.ten).join(", ") + ".")],
    d.cua_toi && h("div", { class: "hang" }, nut("Bỏ dự án", boDuAn, { bt: "xoa", kieu: "nut-nguy" }))), rieng);
  khoiRieng(rieng, "/du-an/" + ma, "dự án này", true).catch((e) => rieng.replaceChildren(khoiLoi(e)));
}

export const trang = [{ ma: "du-an", ten: "Dự án", bt: "thu_muc", trong: "tro-chuyen", an: true, timRa: true, ta: "Gom các cuộc cùng một việc lớn, dùng chung hướng dẫn, tài liệu, điều đã dặn.", ve }];
