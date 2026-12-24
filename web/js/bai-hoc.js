// Trang Bài học: Zero đang giỏi lên tới đâu, đề xuất sửa hẳn, và những điều đã nhớ: sửa được, tắt được, thử lại được.
import { h, bieu, nut, congTac, khoiLoi, bieuMau, oNhap, bao, baoLoi, chepChu, lucNao } from "./dom.js";
import { goi, lay } from "./goi.js";
import { veVao } from "./markdown.js";

const DU_CAU = 20; // tuần có ít câu hơn thì tỷ lệ chưa nói lên điều gì
const tyLe = (t) => Math.round((t.sua / t.tra_loi) * 100);
const ngayThang = (iso) => iso.slice(8, 10) + "/" + iso.slice(5, 7);

function loiTomTat(tuan) {
  const nay = tuan.at(-1), truoc = tuan.at(-2);
  if (!tuan.some((t) => t.tra_loi)) return "Chưa có câu trả lời nào để đo.";
  if (!nay.tra_loi) return "Tuần này chưa có câu trả lời nào.";
  const dem = `Tuần này anh chị phải sửa ${nay.sua} trong ${nay.tra_loi} câu trả lời.`;
  if (nay.tra_loi < DU_CAU) return dem + " Còn ít câu quá, chưa đủ để nói Zero khá lên hay kém đi.";
  if (truoc.tra_loi < DU_CAU) return `${dem} Tức ${tyLe(nay)} trên 100 câu.`;
  const lech = tyLe(nay) - tyLe(truoc);
  return `${dem} Tức ${tyLe(nay)} trên 100 câu, ` + (lech < 0 ? `ít hơn tuần trước (${tyLe(truoc)}).` : lech > 0 ? `nhiều hơn tuần trước (${tyLe(truoc)}).` : "bằng tuần trước.");
}

function bieuDo(tuan) {
  const co = tuan.slice(tuan.findIndex((t) => t.tra_loi)), cao = Math.max(10, ...co.filter((t) => t.tra_loi >= DU_CAU).map(tyLe));
  if (co.filter((t) => t.tra_loi >= DU_CAU).length < 2) return null; // một cột thì chưa có gì để so
  return h("figure", { class: "bieu-do" }, h("figcaption", { class: "nho" }, "Số câu phải sửa trên 100 câu trả lời, theo tuần" + (co.some((t) => t.tra_loi < DU_CAU) ? `. Tuần dưới ${DU_CAU} câu ghi là ít.` : "")),
    h("ol", {}, co.map((t) => {
      const du = t.tra_loi >= DU_CAU;
      return h("li", { title: `Tuần từ ${ngayThang(t.tu)}: sửa ${t.sua} trong ${t.tra_loi} câu` }, h("span", { class: "bd-so" }, du ? tyLe(t) : "ít"),
        h("span", { class: "bd-cot" + (du ? "" : " it"), style: `height:${du ? Math.max(2, (tyLe(t) / cao) * 64) : 2}px` }), h("span", { class: "bd-ngay" }, ngayThang(t.tu)));
    })));
}

export async function trangBaiHoc(goc) {
  const ds = h("div", { class: "ds-the" }), tienBo = h("section", { class: "the-kinh khoi", "aria-label": "Zero đang giỏi lên tới đâu" }), deXuat = h("div", { class: "ds-the" }), cac = new Map();
  const cachLam = h("div", { class: "ds-the", hidden: true });
  goc.append(h("p", { class: "dan" }, "Những điều Zero đã nhớ từ lời sửa, và cách làm sẵn cho việc lặp lại."), tienBo, deXuat, cachLam, ds);
  tienBo.hidden = true;
  const trong = () => ds.replaceChildren(h("div", { class: "trong" }, bieu("bai_hoc", 28), h("h2", {}, "Chưa có bài học nào"),
    h("ol", {}, h("li", {}, "Khi Zero trả lời chưa đúng, bấm ", h("strong", {}, "Sửa"), " ngay dưới câu đó."), h("li", {}, "Viết thế nào mới đúng, ví dụ: Giá phải viết 1.250.000đ."), h("li", {}, "Zero trả lời lại và nhớ cho lần sau.")),
    h("p", { class: "nho" }, "Nói thẳng trong chat cũng được: Lần sau nhớ xưng em với khách."), h("a", { class: "nut", href: "#/tro-chuyen" }, "Mở trò chuyện")));

  // ---------- đo và chạy cả bộ ca ----------
  function veTienBo(t) {
    const c = t.thu_het, soBat = [...cac.values()].filter((x) => x.bat()).length;
    tienBo.hidden = !cac.size && !t.tuan.some((x) => x.tra_loi);
    const nutChay = nut(c?.dang ? "Đang chạy thử" : "Chạy thử tất cả", async () => {
      nutChay.disabled = true;
      try { await goi("POST", "/bai-hoc/thu-het"); } catch (e) { baoLoi(e); }
      capNhat();
    }, { bt: "thu_lai", disabled: !!c?.dang || !soBat, title: "Hỏi lại câu cũ của từng bài đang bật, model khác chấm" });
    const cho = c?.dang ? `Xong ${c.xong} trong ${c.tong} bài, đạt ${c.dat}. Rời trang cũng không sao, Zero vẫn chạy tiếp.` : c ? `Lần vừa chạy: ${c.dat} trong ${c.tong} bài đạt.` : `Hỏi lại câu cũ của ${soBat} bài đang bật rồi chấm. Mỗi bài mất chừng nửa phút.`;
    tienBo.replaceChildren(...[h("h2", {}, loiTomTat(t.tuan)), bieuDo(t.tuan),
      t.nhac && h("p", { class: "con-nghi", role: "note" }, bieu("canh_bao", 16), h("span", {}, h("strong", {}, "Model hoặc Claude Code vừa đổi. "), `Lần chạy thử trước là ${t.nhac.cu}, nay là ${t.nhac.moi}. Chạy thử lại để chắc nó còn làm đúng những điều đã dặn.`)),
      soBat > 0 && h("div", { class: "hang" }, nutChay, h("span", { class: "nho", role: "status" }, cho)),
      c?.dang && h("progress", { max: c.tong, value: c.xong, "aria-label": "Tiến độ chạy thử" }),
      c?.loi && !c.dang && khoiLoi({ loi: c.loi })].filter(Boolean));
  }

  // ---------- đề xuất sửa hẳn ----------
  function veDeXuat(d) {
    const code = d.kieu === "code", daNhan = d.trang_thai === "nhan";
    const quyet = (nhan, noi) => async (e) => {
      e.currentTarget.disabled = true;
      try { await goi("POST", "/de-xuat/" + d.ma, { nhan }); bao(noi); await napBai(); } catch (x) { baoLoi(x); }
      capNhat();
    };
    const chep = nut("Sao chép yêu cầu", () => chepChu(d.yeu_cau, chep), { bt: "chep" });
    return h("article", { class: "the-kinh khoi de-xuat" },
      h("div", {}, h("span", { class: "huy cho" }, daNhan ? "Yêu cầu đã lưu, chờ viết code" : "Zero đề xuất"), h("h2", {}, code ? "Dặn thêm không đủ, chỗ này cần code giữ" : "Viết lại bài học này cho rõ hơn")),
      h("p", { class: "nho ba-dong", title: d.bai_cu }, "Bài đã phải nhắc nhiều lần: ", d.bai_cu), h("p", {}, d.vi_sao),
      code ? h("div", { class: "ban-moi" }, d.yeu_cau) : h("div", { class: "ban-moi" }, h("strong", {}, d.khi_nao), "\n", d.dung_la),
      h("div", { class: "hang" }, daNhan ? [chep, nut("Xong rồi, cất đi", quyet(false, "Đã cất yêu cầu."))]
        : [nut(code ? "Lưu yêu cầu" : "Dùng bản mới", quyet(true, code ? "Đã lưu yêu cầu. Zero không tự sửa code của mình." : "Đã thay bài học bằng bản mới."), { kieu: "nut-xac-nhan" }), nut("Bỏ", quyet(false, "Đã bỏ đề xuất."))]));
  }

  let xongCu = -1, hen;
  async function capNhat() {
    clearTimeout(hen);
    let t;
    try { t = await lay("/hoc"); } catch { hen = setTimeout(() => goc.isConnected && capNhat(), 4000); return; }
    if (t.thu_het && t.thu_het.xong !== xongCu) { if (xongCu >= 0) await napBai().catch(() => {}); xongCu = t.thu_het.xong; }
    veTienBo(t);
    deXuat.replaceChildren(...t.de_xuat.map(veDeXuat));
    deXuat.hidden = !t.de_xuat.length;
    if (t.thu_het?.dang) hen = setTimeout(() => goc.isConnected && capNhat(), 1500);
  }

  // ---------- cách làm sẵn ----------
  function theCach(c) {
    const duong = "/cach-lam/" + c.ma, el = h("article", { class: "the-kinh bai" });
    const doi = async (than) => { c = await goi("PATCH", duong, than); ve(); };
    const quyet = (luu) => async (e) => {
      e.currentTarget.disabled = true;
      try { await goi("POST", duong, { luu }); bao(luu ? "Đã lưu cách làm." : "Zero không hỏi lại việc này nữa."); } catch (x) { baoLoi(x); }
      napCach();
    };
    const xoa = async () => {
      await goi("DELETE", duong); napCach();
      bao("Đã xoá cách làm.", { hoanTac: async () => { await goi("POST", duong + "/lay-lai"); napCach(); } });
    };
    const ve = () => {
      el.classList.toggle("tat", !c.bat && !c.nhap);
      el.replaceChildren(h("div", { class: "ud-dau" }, h("div", {}, h("span", { class: "huy" + (c.nhap ? " cho" : "") }, c.nhap ? "Zero đề nghị lưu cách làm" : "Cách làm sẵn"), h("h2", {}, c.ten), h("p", { class: "nho" }, c.khi_nao)),
        !c.nhap && congTac(c.bat, "Dùng cách làm: " + c.ten, async (v) => { await doi({ bat: v }); el.querySelector(".cong-tac").focus(); })),
      h("div", { class: "ket-qua" }, h("details", { open: c.nhap }, h("summary", {}, bieu("mui_ten", 16), "Các bước"), h("div", { class: "ban-moi" }, c.cac_buoc))),
      h("div", { class: "hang" }, c.nhap ? [nut("Lưu", quyet(true), { kieu: "nut-xac-nhan" }), nut("Không", quyet(false))] : [nut("Sửa", sua, { bt: "sua" }), nut("Xoá", () => xoa().catch(baoLoi), { bt: "xoa", kieu: "nut-nguy" })],
        h("span", { class: "nho day" }, c.so_lan ? `Đã dùng ${c.so_lan} lần` : c.nhap ? "" : "Chưa dùng lần nào")));
    };
    function sua() {
      const ten = h("input", { type: "text", value: c.ten, required: true, maxlength: "100" }), khi = h("textarea", { rows: "2" }, c.khi_nao), buoc = h("textarea", { rows: "10", required: true }, c.cac_buoc);
      el.replaceChildren(bieuMau([oNhap("Tên", ten), oNhap("Khi nào dùng", khi), oNhap("Các bước", buoc, "Chỗ thay đổi mỗi lần thì viết trong ngoặc nhọn, như {tháng}.")], "Lưu",
        () => doi({ ten: ten.value, khi_nao: khi.value, cac_buoc: buoc.value }), nut("Thôi", ve)));
      ten.focus();
    }
    ve();
    return el;
  }
  async function napCach() {
    try { const co = await lay("/cach-lam"); cachLam.replaceChildren(...co.map(theCach)); cachLam.hidden = !co.length; } catch (e) { cachLam.hidden = false; cachLam.replaceChildren(khoiLoi(e, napCach)); }
  }

  // ---------- từng bài ----------
  function the(b) {
    const duong = "/bai-hoc/" + b.ma, el = h("article", { class: "the-kinh bai" });
    let thu = null, dangSua = false; // thu: {dang} | {dat, vi_sao, tra_loi} | {loi}
    const ve = () => { dangSua = false; el.classList.toggle("tat", !b.bat); el.replaceChildren(...xem()); };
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
    const xoa = async () => {
      await goi("DELETE", duong);
      el.remove(); cac.delete(b.ma);
      if (!ds.children.length) trong();
      bao("Đã xoá bài học.", { hoanTac: async () => { await goi("POST", duong + "/lay-lai"); await napBai(); capNhat(); } });
      capNhat();
    };
    // Zero chỉ đề nghị, người bấm mới đổi
    const goiY = () => {
      const lam = (duongDi, than, noi) => async (e) => { e.currentTarget.disabled = true; try { await goi("PATCH", "/bai-hoc/" + duongDi, than); bao(noi); } catch (x) { baoLoi(x); } await napBai(); capNhat(); };
      const trung = b.goi_y.kieu === "trung";
      return h("div", { class: "con-nghi" }, bieu("canh_bao", 16), h("div", { class: "khoi" }, h("p", {}, trung ? "Gần giống một bài cũ hơn: " : "Ba tháng nay không câu hỏi nào khớp với bài này.", trung && h("strong", {}, b.goi_y.dung_la)),
        h("div", { class: "hang" }, trung ? nut("Giữ bài này, tắt bài kia", lam(b.goi_y.voi, { bat: false }, "Đã tắt bài cũ.")) : nut("Tắt bài này", lam(b.ma, { bat: false }, "Đã tắt bài học.")), nut(trung ? "Để cả hai" : "Vẫn cần", lam(b.ma, { giu: true }, "Đã để nguyên.")))));
    };
    const xem = () => [
      h("div", { class: "ud-dau" }, h("div", {}, b.nguon === "ai" && !b.bat && h("span", { class: "huy cho" }, "Zero đề nghị, bật lên mới dùng"), b.khi_nao && h("p", { class: "nho" }, b.khi_nao), h("h2", { class: "nhieu-dong" + (b.dung_la.includes("\n") ? " dai" : "") }, b.dung_la)), congTac(b.bat, "Dùng bài học: " + b.dung_la, async (v) => { b = { ...b, ...(await goi("PATCH", duong, { bat: v })) }; ve(); capNhat(); el.querySelector(".cong-tac").focus(); })),
      b.goi_y && goiY(),
      b.ngoai && b.bat && h("p", { class: "nho" }, "Đang có nhiều bài quá, bài này chỉ được nhắc tới khi câu hỏi có chữ khớp với nó. Tắt bớt bài thừa thì bài này lại được dùng cho mọi câu."),
      b.tai_pham > 0 && h("p", { class: "nho nhac" }, bieu("thu_lai", 14), `Đã dặn rồi mà vẫn phải nhắc lại ${b.tai_pham} lần.`),
      b.sai_gi && h("p", { class: "nho" }, "Lần đó sai: ", b.sai_gi),
      b.cau_hoi && h("p", { class: "nho" }, "Câu đã hỏi: ", b.cau_hoi),
      ketQua(),
      h("div", { class: "hang" }, nut("Thử lại", async () => {
        thu = { dang: true }; ve();
        try { thu = { ...(await goi("POST", duong + "/thu")), luc: Date.now() }; } catch (e) { thu = { loi: e.loi, cach_sua: e.cach_sua }; }
        ve(); capNhat();
      }, { bt: "thu_lai", disabled: !!thu?.dang || !b.bat, title: "Hỏi lại câu cũ xem Zero đã làm đúng chưa" }), nut("Sửa", sua, { bt: "sua" }),
      nut("Xoá", () => xoa().catch(baoLoi), { bt: "xoa", kieu: "nut-nguy" }),
      h("span", { class: "nho day" }, lucNao(b.luc))),
    ].filter(Boolean);
    function sua() {
      dangSua = true;
      const khi = h("input", { type: "text", name: "khi_nao", value: b.khi_nao || "", maxlength: "500" }), dung = h("textarea", { name: "dung_la", rows: "3", required: true, value: b.dung_la });
      el.replaceChildren(bieuMau([oNhap("Khi nào", khi, "Để trống thì áp dụng mọi lúc."), oNhap("Thế nào mới đúng", dung)], "Lưu",
        async () => { b = { ...b, ...(await goi("PATCH", duong, { khi_nao: khi.value.trim(), dung_la: dung.value.trim() })) }; thu = null; ve(); }, nut("Thôi", ve)));
      dung.focus();
    }
    ve();
    return { el, bat: () => b.bat, moi(m) { if (dangSua || thu?.dang) return; if (m.lan_thu?.luc !== b.lan_thu?.luc) thu = null; b = m; ve(); } };
  }
  async function napBai() {
    const co = await lay("/bai-hoc");
    for (const b of co) cac.has(b.ma) ? cac.get(b.ma).moi(b) : cac.set(b.ma, the(b));
    co.length ? ds.replaceChildren(...co.map((b) => cac.get(b.ma).el)) : trong();
  }
  napCach();
  try { await napBai(); } catch (e) { ds.append(khoiLoi(e)); return; }
  capNhat();
}
