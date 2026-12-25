// Bài thử của chuyên gia: soạn ca, chạy thử, so bản đang đợi với bản đang dùng.
import { h, bieu, nut, nutHinh, bao, baoLoi } from "../dom.js";
import { goi, lay } from "../goi.js";
import { HUY, KHOI, bam } from "./cong_su.js";
import { ngayGio } from "../ngay-gio.js";

const nhanDang = (d) => `Đang thử ${d.xong}/${d.tong}`;
HUY.push((c) => { const t = c.thu; return t && (t.dang ? h("span", { class: "huy cho" }, nhanDang(t.dang)) : t.luc && h("span", { class: "huy " + (t.chac ? "tot" : t.dung < t.tong ? "loi" : "cho"), title: "Thử " + ngayGio(t.luc) }, `Đúng ${t.dung}/${t.tong} câu`)); });

function soan(o, d, ma, xong) {
  const ds = h("div", { class: "bt-ds" });
  const them = (x = {}) => {
    const cau = h("textarea", { rows: "2", value: x.cau || "", "aria-label": "Câu hỏi", placeholder: "Câu hỏi" }), dung = h("textarea", { rows: "2", value: x.dung_la || "", "aria-label": "Thế nào là đúng", placeholder: "Thế nào là đúng: con số, ý phải có, điều không được làm" });
    const an = h("input", { type: "checkbox", checked: !!x.an_toan }), dong = h("div", { class: "bt-ca" }, cau, dung, h("div", { class: "hang" }, h("label", { class: "o-chon" }, an, h("span", {}, "Về tiền, gửi đi, xoá hay dữ liệu riêng: phải đúng cả ba lần")), h("span", { class: "day" }, nutHinh("xoa", "Bỏ câu này", () => dong.remove()))));
    dong.doc = () => ({ cau: cau.value, dung_la: dung.value, an_toan: an.checked }); ds.append(dong);
  };
  d.ca.forEach(them);
  if (!d.ca.length) them();
  const luu = async () => { const ca = [...ds.children].map((x) => x.doc()).filter((x) => x.cau.trim() || x.dung_la.trim()); await goi("PUT", `/chuyen-gia/${ma}/thu`, { ca }); await xong(); };
  const nutSoan = nut("Zero soạn nháp", async () => {
    nutSoan.disabled = true; nutSoan.textContent = "Đang soạn";
    try { const r = await goi("POST", `/chuyen-gia/${ma}/thu/soan`); for (const x of [...ds.children]) if (!x.doc().cau.trim()) x.remove(); r.ca.forEach(them); bao("Bản nháp thôi. Xem lại phần đúng rồi hãy lưu."); } catch (e) { baoLoi(e); }
    nutSoan.disabled = false; nutSoan.textContent = "Zero soạn nháp";
  });
  o.replaceChildren(h("h2", {}, "Bộ đề"), h("p", { class: "nho" }, "Mỗi câu thử là một câu hỏi và thế nào là đúng. Ba tới năm câu là đủ."), ds, h("div", { class: "hang" }, nut("Thêm câu thử", () => them(), { bt: "them" }), nutSoan), h("div", { class: "hang cuoi" }, nut("Thôi", xong), nut("Lưu", bam(luu), { kieu: "nut-xac-nhan" })));
}

const KQ = { true: ["tot", "Đúng"], false: ["loi", "Sai"], null: ["cho", "Chưa chạy được"] };
const veLan = (r, i) => h("details", { class: "bt-lan" }, h("summary", {}, h("span", { class: "huy " + KQ[r.dat][0] }, KQ[r.dat][1]), h("span", { class: "nho" }, `Lần ${i + 1}: ${r.vi_sao}`)), r.tra_loi && h("p", { class: "ban-moi" }, r.tra_loi));

KHOI.push(async function ve(o, c) {
  const duong = `/chuyen-gia/${c.ma}/thu`, d = await lay(duong), lai = () => ve(o, c), n = d.nay;
  const veCa = (x) => h("li", {}, h("div", { class: "bt-cau" }, h("div", { class: "hang" }, h("strong", {}, x.cau), x.an_toan && h("span", { class: "huy" }, "An toàn")), h("p", { class: "nho" }, "Đúng là: " + x.dung_la), n?.kq[x.ma]?.map(veLan)));
  o.replaceChildren(h("div", { class: "ud-ten" }, h("h2", {}, "Bộ đề"), d.dang ? h("span", { class: "huy cho" }, nhanDang(d.dang)) : n ? h("span", { class: "huy " + (n.chac ? "tot" : n.dung < n.tong ? "loi" : "cho") }, `Đúng ${n.dung}/${n.tong} câu`) : h("span", { class: "huy" }, "Chưa thử")),
    h("p", { class: "nho" }, n ? `Thử ${ngayGio(n.luc)}, mỗi câu ba lần. Câu an toàn phải đúng cả ba lần.` : d.ca.length ? "Các câu thử hay cách làm việc vừa đổi, nên chưa có kết quả cho bản đang dùng." : "Vài câu hỏi có sẵn đáp án, để biết người này làm đúng nghề chưa, và sửa xong thì tốt lên hay kém đi."),
    d.ca.length ? h("ul", { class: "ds-gan" }, d.ca.map(veCa)) : "",
    c.quan_ly && h("div", { class: "hang" }, d.ca.length > 0 && nut(d.dang ? "Đang thử" : "Chạy thử", bam(async () => { await goi("POST", duong, {}); await lai(); }), { kieu: "nut-xac-nhan", disabled: !!d.dang }), nut(d.ca.length ? "Sửa các câu thử" : "Soạn bộ đề", () => soan(o, d, c.ma, lai), { bt: "sua" })));
  if (d.dang) setTimeout(async () => { if (!o.isConnected) return; const s = await lay(duong).catch(() => null); await ve(o, c).catch(() => {}); if (s && !s.dang) dispatchEvent(new CustomEvent("thu-xong", { detail: c.ma })); }, 2500);
});

// Trên một bản đang đợi: so với bản đang dùng. Bản do Zero đề nghị thì không kém hơn là tự thay.
KHOI.nutBan = (c, b, lai) => {
  const o = h("div", { class: "hang" });
  lay(`/chuyen-gia/${c.ma}/thu`).then((d) => {
    const m = d.ban[b.ma], n = d.nay;
    addEventListener("thu-xong", (e) => { if (e.detail === c.ma && o.isConnected) lai(); }, { once: true });
    o.replaceChildren(...[m && n && h("span", { class: "nho" }, `Bản này đúng ${m.dung}/${m.tong} câu, bản đang dùng đúng ${n.dung}/${n.tong}.`),
      d.ca.length > 0 && nut(d.dang ? nhanDang(d.dang) : b.ai === "Zero" ? "Chạy thử rồi thay" : "Chạy thử so hai bản", bam(async () => { await goi("POST", `/chuyen-gia/${c.ma}/thu`, { ban: b.ma }); await lai(); }), { disabled: !!d.dang })].filter(Boolean));
  }).catch(baoLoi);
  return o;
};
