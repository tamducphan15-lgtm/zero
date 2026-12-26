// Thẻ nối ứng dụng ngay dưới câu trả lời. Khoá chỉ nhập ở đây, không đi qua chat.
import { h, khoiLoi, bieuMau } from "../dom.js";
import { goi, lay } from "../goi.js";
import { hinhUngDung } from "../hinh-ung-dung.js";
import { theUngDung, formNoi, formTaiKhoan } from "../the-ung-dung.js";

const khung = (ten, than, ud = { ten }) => h("article", { class: "the-kinh ung-dung", "aria-label": "Nối " + ten }, h("div", { class: "ud-ten" }, hinhUngDung(ud), h("h2", {}, "Nối " + ten)), than);

async function ve(goc, cac) {
  const [co, kho] = await Promise.all([lay("/ket-noi"), cac.some((t) => t.kho) ? lay("/ung-dung/kho") : []]);
  goc.replaceChildren(...cac.map((t) => {
    const cho = h("div"), doi = (k) => cho.replaceChildren(theUngDung(k, { vuaNoi: true })), m = t.kho && kho.find((x) => x.ma === t.kho);
    const k = t.ma ? co.find((x) => x.ma === t.ma) : m ? co.find((x) => x.dich_vu && m.cac_dich_vu.includes(x.dich_vu)) : t.dia_chi && co.find((x) => x.dia_chi === t.dia_chi);
    if (k) doi(k);
    else if (m) cho.append(khung(m.ten, formNoi(m, doi), m));
    else if (t.them) { const goc = co.find((x) => x.ma === t.them); if (goc) cho.append(khung("thêm tài khoản " + goc.ten, formTaiKhoan(goc, doi), goc)); }
    else if (t.dia_chi) cho.append(khung(t.ten, bieuMau([h("p", {}, "Zero sẽ nối tới địa chỉ này. Xem có đúng trang của hãng không rồi bấm Nối."), h("p", { class: "nho dia-chi" }, t.dia_chi)], "Nối", async () => doi(await goi("POST", "/ket-noi", { dan_vao: t.dia_chi, ten: t.ten })))));
    return cho;
  }).filter((x) => x.firstChild));
}

const da = new Map(); // tin vẽ lại nhiều lần: giữ nguyên thẻ đang nhập dở
export function duoiTin(tin) {
  const cac = tin.trang_thai !== "dang" && tin.mang?.ung_dung;
  if (!cac?.length) return null;
  const khoa = tin.ma + JSON.stringify(cac);
  if (!da.has(khoa)) {
    const goc = h("div", { class: "noi-trong-chat" });
    ve(goc, cac).catch((e) => goc.replaceChildren(khoiLoi(e)));
    da.set(khoa, goc);
  }
  return da.get(khoa);
}
