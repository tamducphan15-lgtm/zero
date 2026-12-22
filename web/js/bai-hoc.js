// Trang Bài học: những điều Zero đã nhớ, sửa được, tắt được, thử lại được.
import { h, bieu, nut, congTac, khoiLoi, bieuMau, oNhap, hoiXoa, baoLoi, lucNao } from "./dom.js";
import { goi, lay } from "./goi.js";
import { veVao } from "./markdown.js";

export async function trangBaiHoc(goc) {
  const ds = h("div", { class: "ds-the" });
  goc.append(h("p", { class: "dan" }, "Những điều Zero đã nhớ từ lời sửa. Bài đang bật được dùng ở mọi câu trả lời."), ds);
  const trong = () => ds.replaceChildren(h("div", { class: "trong" }, bieu("bai_hoc", 28), h("h2", {}, "Chưa có bài học nào"),
    h("ol", {}, h("li", {}, "Khi Zero trả lời chưa đúng, bấm ", h("strong", {}, "Sửa"), " ngay dưới câu đó."), h("li", {}, "Viết thế nào mới đúng, ví dụ: Giá phải viết 1.250.000đ."), h("li", {}, "Zero trả lời lại và nhớ cho lần sau.")),
    h("p", { class: "nho" }, "Nói thẳng trong chat cũng được: Lần sau nhớ xưng em với khách."), h("a", { class: "nut", href: "#/tro-chuyen" }, "Mở trò chuyện")));

  function the(b) {
    const duong = "/bai-hoc/" + b.ma, el = h("article", { class: "the-kinh bai" });
    let thu = null; // {dang} | {dat, vi_sao, tra_loi} | {loi}
    const ve = () => { el.classList.toggle("tat", !b.bat); el.replaceChildren(...xem()); };
    const ketQua = () => {
      if (thu?.dang) return h("p", { class: "nho ket-qua", role: "status" }, h("span", { class: "xoay" }), "Đang hỏi lại câu cũ, có thể mất một phút");
      if (thu?.loi) return khoiLoi(thu);
      const k = thu || b.lan_thu;
      if (!k) return null;
      const chiTiet = thu?.tra_loi && h("div", { class: "van-ban" });
      if (chiTiet) veVao(chiTiet, thu.tra_loi);
      return h("div", { class: "ket-qua" }, h("p", { role: "status" }, h("span", { class: "huy " + (k.dat ? "tot" : "loi") }, k.dat ? "Đạt" : "Chưa đạt"), " ", k.vi_sao, k.luc && h("span", { class: "nho" }, " " + lucNao(k.luc, true))),
        chiTiet && h("details", {}, h("summary", {}, bieu("mui_ten", 16), "Xem câu trả lời lúc thử"), chiTiet));
    };
    const xem = () => [
      h("div", { class: "ud-dau" }, h("div", {}, b.nguon === "ai" && !b.bat && h("span", { class: "huy cho" }, "Zero đề nghị, bật lên mới dùng"), b.khi_nao && h("p", { class: "nho" }, b.khi_nao), h("h2", {}, b.dung_la)), congTac(b.bat, "Dùng bài học: " + b.dung_la, async (v) => { b = { ...b, ...(await goi("PATCH", duong, { bat: v })) }; ve(); })),
      b.sai_gi && h("p", { class: "nho" }, "Lần đó sai: ", b.sai_gi),
      b.cau_hoi && h("p", { class: "nho" }, "Câu đã hỏi: ", b.cau_hoi),
      ketQua(),
      h("div", { class: "hang" }, nut("Thử lại", async () => {
        thu = { dang: true }; ve();
        try { thu = { ...(await goi("POST", duong + "/thu")), luc: Date.now() }; } catch (e) { thu = { loi: e.loi, cach_sua: e.cach_sua }; }
        ve();
      }, { bt: "thu_lai", disabled: !!thu?.dang, title: "Hỏi lại câu cũ xem Zero đã làm đúng chưa" }), nut("Sửa", sua, { bt: "sua" }),
      nut("Xoá", () => hoiXoa("Xoá bài học này?", `Zero sẽ quên: ${b.dung_la}`, "Xoá", async () => { await goi("DELETE", duong); el.remove(); if (!ds.children.length) trong(); }), { bt: "xoa", kieu: "nut-nguy" }),
      h("span", { class: "nho day" }, lucNao(b.luc))),
    ].filter(Boolean);
    function sua() {
      const khi = h("input", { type: "text", name: "khi_nao", value: b.khi_nao || "", maxlength: "500" }), dung = h("textarea", { name: "dung_la", rows: "3", required: true, value: b.dung_la });
      el.replaceChildren(bieuMau([oNhap("Khi nào", khi, "Để trống thì áp dụng mọi lúc."), oNhap("Thế nào mới đúng", dung)], "Lưu",
        async () => { b = { ...b, ...(await goi("PATCH", duong, { khi_nao: khi.value.trim(), dung_la: dung.value.trim() })) }; thu = null; ve(); }, nut("Thôi", ve)));
      dung.focus();
    }
    ve();
    return el;
  }
  try { const co = await lay("/bai-hoc"); co.length ? ds.append(...co.map(the)) : trong(); } catch (e) { ds.append(khoiLoi(e)); }
}
