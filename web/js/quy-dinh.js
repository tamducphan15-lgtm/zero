// Trang Quy định của thư mục trợ lý: mỗi mảng việc một nhóm, mỗi dòng một quy định, bấm là sửa. Đọc và ghi thẳng tệp trong thư mục.
import { h, conTrong, khungDs, CHUA_BIET, thuong, bieu, nut, bieuMau, oNhap, hop, bao, baoLoi } from "./dom.js";
import { hoiHop } from "./dau-hoi.js";
import { goi, lay, laQuanLy } from "./goi.js";
import { anh } from "./xung-ho.js";
import { ngayGio } from "./ngay-gio.js";
import { mangSang } from "./mang-loi-dan.js";
import { veCoSan } from "./co-san.js";

// Zero hay ghi "làm theo `ban-hang/_skill/bao-gia.md`": người đọc chỉ cần tên tờ đó
const choDoc = (chu) => chu.replace(/`?(?:[\w.-]+\/)*_(skill|du-lieu|du-an)\/(?:[^\s`\/]+\/)*([^\s`\/]+?)(\.md)?`?(?=[\s.,;)]|$)/g, (_, loai, ten, md) => (loai === "skill" ? `cách làm "${ten.replaceAll("-", " ")}"` : `"${ten}"`));
const kep = (ds) => ds.map((x) => `"${x}"`).join(", ");
// "Tuyệt đối không hứa hoàn tiền cho khách" thì chữ đáng cấm là "hoàn tiền": bỏ lời cấm, động từ dẫn và phần nói cho ai
const goiCam = (chu) => {
  const m = /^\s*(?:tuyệt đối\s+)?(?:không(?:\s+(?:được|bao giờ|nên))?|cấm|đừng)\s+(.+)/i.exec(chu.split(/[.;,\n]/)[0]);
  const x = m?.[1].replace(/^(?:(?:hứa|nói|nhắc|nhận|cam kết|báo|kể|viết|dùng|gửi|ghi|chữ|từ|là|về|tới|đến|tự|chuyện|câu)\s+)+/i, "").replace(/\s+(?:cho|với|khi|nếu|ngoài|trước|sau|vì|mà|ở)(?:\s.*)?$/i, "").replace(/["“”[\]]/g, "").trim();
  return x && x.split(/\s+/).length <= 6 && x.length > 2 ? x : "";
};
const tach = (o) => o.value.split("\n").map((x) => x.trim()).filter(Boolean);

// chi: chỉ bày quy định của mảng việc này, khi khối nằm trong trang của chính mảng đó
export function trangQuyDinh(goc, dau, chi) {
  const sua = laQuanLy(); // quy định áp cho mọi người dùng chung trợ lý này
  const Anh = anh()[0].toUpperCase() + anh().slice(1);
  const oTim = h("input", { type: "search", placeholder: "Tìm quy định", "aria-label": "Tìm quy định", oninput: () => ve(dau) }), khung = chi ? null : khungDs({ nhan: "Lọc quy định", tim: oTim, nut: sua && nut("Mang từ ChatGPT, Claude", () => mangSang(nap), { bt: "nhap_vao", kieu: "hep-hinh" }), doi: (ma) => { loc = ma; ve(dau); } }), than = khung ? khung.ds : h("div", { class: "ds-the" });
  let loc = "", san = [];
  const nap = async () => { dau = await lay("/quy-dinh"); ve(dau); };
  const napSan = async () => { try { san = (await lay("/cach-lam-rieng")).san.filter((x) => x.trang === "bai-hoc"); ve(dau); } catch (e) { baoLoi(e); } };

  function mau(nhom, q, xong) {
    const chu = h("textarea", { name: "chu", rows: "3", required: true, maxlength: "1000", value: q?.chu || "" }), cam = h("textarea", { name: "cam", rows: "2", maxlength: "500", placeholder: "hoàn tiền 100%", value: (q?.cam || []).join("\n") });
    // Câu cấm thì mời chặn luôn bằng máy. Người bấm mới nhận, không tự thêm
    const oGoi = h("div", { class: "qd-goi", role: "status" }), veGoi = () => {
      const x = goiCam(chu.value), roi = tach(cam).some((c) => c.toLowerCase() === x.toLowerCase());
      oGoi.replaceChildren(...(x && !roi ? [h("span", {}, `Chặn luôn tin nào có chữ «${x}»?`), nut("Chặn", () => { cam.value = [...tach(cam), x].join("\n"); cam.closest("details").open = true; veGoi(); cam.focus(); }, { bt: "khoa" })] : []));
    };
    chu.addEventListener("input", veGoi); cam.addEventListener("input", veGoi);
    const o = [oNhap("Quy định", chu, "Viết như dặn một người mới vào làm."), oGoi, h("details", { class: "viec-xong", open: !!q?.cam.length }, h("summary", {}, bieu("mui_ten", 16), "Thêm chữ cấm gửi ra ngoài"), oNhap("Chữ cấm", cam, "Mỗi dòng một chữ hay một câu. Tin nhắn, thư nào có chữ này thì Zero không gửi."))];
    const chon = !q && !chi && dau.nhom.length > 1 && h("select", { name: "tep" }, dau.nhom.map((n) => h("option", { value: n.tep, selected: n === nhom }, n.ten)));
    if (chon) o.unshift(oNhap("Áp dụng cho", chon));
    veGoi();
    return bieuMau(o, q ? "Lưu" : "Thêm", async () => {
      await goi(q ? "PATCH" : "POST", "/quy-dinh", { tep: chon ? chon.value : nhom.tep, ...(q && { so: q.so, goc: q.goc }), chu: chu.value, cam: tach(cam) });
      xong(); await nap(); bao(q ? "Đã sửa quy định." : "Đã thêm quy định. Zero theo từ câu kế tiếp.");
    });
  }
  const moHop = (ten, nhom, q) => { const d = hoiHop(hop(ten, mau(nhom, q, () => d.close())), "quy-dinh"); d.querySelector("textarea").focus(); };

  function dong(nhom, q) {
    const xoa = async () => {
      try { await goi("DELETE", "/quy-dinh", { tep: nhom.tep, so: q.so, goc: q.goc }); await nap(); } catch (e) { return baoLoi(e); }
      bao("Đã bỏ quy định.", { hoanTac: async () => { await goi("POST", "/quy-dinh", { tep: nhom.tep, chu: q.chu, cam: q.cam }); await nap(); } });
    };
    return h("li", { class: "qd-dong" }, h("div", {}, h("p", {}, choDoc(q.chu.replace(/\s*\[kh[^\]]*\]/i, ""))),
      q.hong ? h("p", { class: "nho nhac" }, bieu("canh_bao", 14), "Khoá của quy định này viết dở nên máy chưa chặn được gì. Bấm Sửa để ghi lại.") : (q.cam.length || q.may_giu) && h("p", { class: "nho nhac" }, bieu("khoa", 14), q.cam.length ? `Máy chặn, không gửi thứ gì có chữ ${kep(q.cam)}.` : "Máy đang giữ quy định này.")),
      sua && h("div", { class: "hang" }, nut("Sửa", () => moHop("Sửa quy định", nhom, q), { bt: "sua" }), nut("Bỏ", xoa, { bt: "xoa", kieu: "nut-nguy" })));
  }

  function trongNha() {
    const o = h("input", { type: "text", name: "ds", maxlength: "2000", value: dau.trong_nha, placeholder: "ten@cua-hang.vn, mẹ 0903 123 456" });
    return h("section", { class: "the-kinh khoi" }, h("h2", {}, "Người trong nhà"), h("p", { class: "nho" }, `Zero gửi cho những người này luôn, không hỏi ${anh()}. Người ngoài thì lần nào cũng hỏi.`),
      bieuMau([oNhap("Email, số điện thoại, hay tên dạng @ten", o, "Cách nhau bằng dấu phẩy.")], "Lưu", async () => { await goi("PUT", "/quy-dinh/trong-nha", { chu: o.value }); await nap(); bao("Đã lưu người trong nhà."); }));
  }

  // Bỏ nhầm mấy quy định liền, hay tệp bị đè ở ngoài: quay về được cả nhóm
  async function cacBan(n) {
    let ds;
    try { ds = await lay("/quy-dinh/ban?tep=" + encodeURIComponent(n.tep)); } catch (e) { return baoLoi(e); }
    const d = hop("Quy định " + (n.ten || "của mảng này") + " trước đây", ds.length ? h("ul", { class: "tep-ban" }, ds.map((b) => h("li", {}, h("div", {}, h("strong", {}, ngayGio(b.luc)), h("ul", { class: "nho" }, b.dong.map((x) => h("li", {}, x)))),
      sua && nut("Dùng lại bản này", async () => { try { await goi("POST", "/quy-dinh/ban", { tep: n.tep, ma: b.ma }); d.close(); await nap(); bao("Đã dùng lại bản cũ. Bản vừa thay vẫn nằm trong Các bản trước."); } catch (e) { baoLoi(e); } })))) : h("p", {}, "Chưa có bản nào khác bản đang dùng."));
  }
  const khoiNhom = (n, ds, lop, tieu) => h("section", { class: lop, "aria-label": chi ? "Quy định" : n.ten }, h("div", { class: "ud-dau" }, h("div", {}, tieu, h("p", { class: "nho" }, (n.cho ? "Chỉ áp dụng cho mảng việc này." : "Áp dụng cho mọi việc.") + (sua ? "" : " Chỉ Chủ hay Quản lý sửa được."))), sua && nut("Thêm", () => moHop("Thêm quy định", n), { bt: "them", "aria-label": "Thêm quy định cho " + n.ten })),
    ds.length ? h("ul", { class: "qd-ds" }, ds.map((x) => dong(n, x))) : h("p", { class: "nho" }, `Chưa có quy định nào. ${Anh} nói "từ nay..." trong lúc trò chuyện, Zero tự ghi vào đây.`), h("div", { class: "hang" }, nut("Các bản trước", () => cacBan(n), { kieu: "nut-chu", "aria-label": "Các bản trước của quy định " + n.ten })));

  function ve(d) {
    if (chi) { const n = d.nhom.find((x) => x.cho === chi) || { tep: chi + "/QUY-DINH.md", ten: "", cho: chi, dong: [] }; return than.replaceChildren(khoiNhom(n, n.dong, "mv-phan", h("h2", {}, bieu("bai_hoc", 18), "Quy định", n.dong.length > 0 && h("small", {}, n.dong.length)))); }
    khung.datLoc([{ ma: "", ten: "Của tôi", so: d.nhom.reduce((n, x) => n + x.dong.length, 0) }, { ma: "co-san", ten: "Có sẵn", so: san.length || CHUA_BIET }]);
    if (loc) return than.replaceChildren(...(san.length ? veCoSan(san, "bai-hoc", oTim.value, napSan) : []));
    const q = thuong(oTim.value.trim()), khop = (x) => thuong(x.chu + " " + x.cam.join(" ")).includes(q);
    const nhom = d.nhom.map((n) => [n, n.dong.filter(khop)]).filter(([, ds]) => ds.length || !q);
    than.replaceChildren(...nhom.map(([n, ds]) => khoiNhom(n, ds, "the-kinh khoi", h("h2", {}, n.ten))),
      q && !nhom.length ? conTrong("Không có quy định nào khớp.") : q || !sua ? "" : trongNha());
  }
  goc.append(khung ? khung.el : than);
  ve(dau);
  if (khung) napSan();
}
