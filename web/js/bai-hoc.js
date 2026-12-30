// Trang Quy định: Zero đang giỏi lên tới đâu, đề xuất sửa hẳn, và những điều đã nhớ: sửa được, tắt được, thử lại được.
import { h, conTrong, khungDs, thuong, bieu, nut, congTac, khoiLoi, bieuMau, oNhap, bao, baoLoi, chepChu } from "./dom.js";
import { goi, lay } from "./goi.js";
import { veVao } from "./markdown.js";
import { anh } from "./xung-ho.js";
import { ngayGio } from "./ngay-gio.js";
import { trangQuyDinh } from "./quy-dinh.js";

const TAT_CA = "", CAN_XEM = "can-xem";
const DU_CAU = 20; // tuần có ít câu hơn thì tỷ lệ chưa nói lên điều gì
const tyLe = (t) => Math.round((t.sua / t.tra_loi) * 100);
const ngayThang = (iso) => iso.slice(8, 10) + "/" + iso.slice(5, 7);

function loiTomTat(tuan) {
  const nay = tuan.at(-1), truoc = tuan.at(-2);
  if (!tuan.some((t) => t.tra_loi)) return "Chưa có câu trả lời nào để đo.";
  if (!nay.tra_loi) return "Tuần này chưa có câu trả lời nào.";
  if (!nay.sua && nay.tra_loi) return `Tuần này chưa phải sửa câu nào, trên ${nay.tra_loi} câu trả lời.`;
  const dem = `Tuần này ${anh()} phải sửa ${nay.sua} trong ${nay.tra_loi} câu trả lời.`;
  if (nay.tra_loi < DU_CAU) return dem + " Còn ít câu quá, chưa đủ để nói Zero khá lên hay kém đi.";
  if (truoc.tra_loi < DU_CAU) return `${dem} Tính ra ${tyLe(nay)} trên 100 câu.`;
  const lech = tyLe(nay) - tyLe(truoc);
  return `${dem} Tính ra ${tyLe(nay)} trên 100 câu, ` + (lech < 0 ? `ít hơn tuần trước (${tyLe(truoc)}).` : lech > 0 ? `nhiều hơn tuần trước (${tyLe(truoc)}).` : "bằng tuần trước.");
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

const kep = (ds) => ds.map((x) => `"${x}"`).join(", ");
const mayGiu = (k) => (k.cam?.length || k.khi_co) && h("p", { class: "nho nhac" }, bieu("khoa", 14), [k.cam?.length && `Không gửi đi thứ gì có chữ ${kep(k.cam)}.`, k.khi_co && `Có "${k.khi_co}" thì phải có ${kep(k.phai_co)}.`].filter(Boolean).join(" "));

export async function trangBaiHoc(goc) {
  const moi = await lay("/quy-dinh").catch(() => null); // ai đã chuyển sang thư mục trợ lý thì quy định nằm trong tệp
  if (moi) return trangQuyDinh(goc, moi);
  const ds = h("div", { class: "ds-the" }), tienBo = h("section", { class: "the-kinh khoi", "aria-label": "Zero đang giỏi lên tới đâu" }), deXuat = h("div", { class: "ds-the" }), cac = new Map();
  let loc = TAT_CA, soDeXuat = 0;
  const oTim = h("input", { type: "search", placeholder: "Tìm quy định", "aria-label": "Tìm quy định", oninput: () => khung.chon(TAT_CA) }), oKhong = h("div");
  const nutChay = nut("Chạy thử tất cả", async () => {
    nutChay.disabled = true;
    try { await goi("POST", "/bai-hoc/thu-het"); } catch (e) { baoLoi(e); }
    capNhat();
  }, { bt: "thu_lai", disabled: true });
  const khung = khungDs({ nhan: "Lọc quy định", tim: oTim, nut: nutChay, doi: (ma) => { loc = ma; if (ma) oTim.value = ""; bay(); } });
  goc.append(khung.el);
  tienBo.hidden = deXuat.hidden = true;
  const THUOC = { [TAT_CA]: () => true, bat: (b) => b.bat, tat: (b) => !b.bat, [CAN_XEM]: (b) => b.goi_y || b.nguon === "ai" && !b.bat };
  // Bày đúng những gì dòng lọc và ô tìm đang chọn, kèm số đếm mới
  function bay() {
    const q = thuong(oTim.value.trim()), het = [...cac.values()], dem = (k) => het.filter((x) => THUOC[k](x.bai())).length;
    khung.datLoc([{ ma: TAT_CA, ten: "Tất cả", bt: "luoi", so: het.length }, { ma: CAN_XEM, ten: "Cần xem", bt: "hoi", so: dem(CAN_XEM) + soDeXuat }, { ma: "bat", ten: "Đang dùng", bt: "xong", so: dem("bat") }, { ma: "tat", ten: "Đang tắt", bt: "dung", so: dem("tat") }]);
    for (const x of het) { const b = x.bai(); x.el.hidden = !THUOC[loc](b) || !thuong([b.khi_nao, b.dung_la, b.sai_gi].join(" ")).includes(q); }
    tienBo.classList.toggle("an-loc", !!loc || !!q); deXuat.classList.toggle("an-loc", !!q || ![TAT_CA, CAN_XEM].includes(loc));
    oKhong.replaceChildren(...(het.length && het.every((x) => x.el.hidden) && !(loc === CAN_XEM && soDeXuat) ? [conTrong(q ? "Không có quy định nào khớp." : "Mục này chưa có quy định nào.")] : []));
  }
  const trong = () => ds.replaceChildren(conTrong(`Chưa có quy định nào. ${anh()[0].toUpperCase() + anh().slice(1)} chỉ cần nói "từ nay..." trong lúc trò chuyện, hay bấm Chưa đúng dưới một câu trả lời. Zero tự ghi vào đây.`, h("a", { class: "nut", href: "#/tro-chuyen" }, "Mở trò chuyện")));

  // ---------- đo và chạy cả bộ ca ----------
  function veTienBo(t) {
    const c = t.thu_het, soBat = [...cac.values()].filter((x) => x.bat()).length;
    const coDo = t.tuan.some((x) => x.tra_loi);
    tienBo.hidden = !coDo && !c && !(t.nhac && cac.size);
    nutChay.lastChild.textContent = c?.dang ? "Đang chạy thử" : "Chạy thử tất cả"; nutChay.disabled = !!c?.dang || !soBat;
    nutChay.title = `Hỏi lại câu cũ của ${soBat} bài đang bật rồi để model khác chấm. Mỗi bài mất chừng nửa phút.`;
    const cho = c?.dang ? `Xong ${c.xong} trong ${c.tong} bài, đạt ${c.dat}. Rời trang cũng không sao, Zero vẫn chạy tiếp.` : c && `Lần vừa chạy: ${c.dat} trong ${c.tong} bài đạt.`;
    tienBo.replaceChildren(...[coDo && h("h2", {}, loiTomTat(t.tuan)), bieuDo(t.tuan),
      t.nhac && h("p", { class: "con-nghi", role: "note" }, bieu("canh_bao", 16), h("span", {}, h("strong", {}, "Model hoặc Claude Code vừa đổi. "), `Lần chạy thử trước là ${t.nhac.cu}, nay là ${t.nhac.moi}. Chạy thử lại để chắc nó còn làm đúng những điều đã dặn.`)),
      cho && h("p", { class: "nho", role: "status" }, cho),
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
      h("div", {}, h("span", { class: "huy cho" }, daNhan ? "Yêu cầu đã lưu, chờ viết code" : "Zero đề xuất"), h("h2", {}, code ? "Dặn thêm không đủ, chỗ này cần code giữ" : "Viết lại quy định này cho rõ hơn")),
      h("p", { class: "nho ba-dong", title: d.bai_cu }, "Bài đã phải nhắc nhiều lần: ", d.bai_cu), h("p", {}, d.vi_sao),
      code ? h("div", { class: "ban-moi" }, d.yeu_cau) : h("div", { class: "ban-moi" }, h("strong", {}, d.khi_nao), "\n", d.dung_la),
      h("div", { class: "hang" }, daNhan ? [chep, nut("Xong rồi, cất đi", quyet(false, "Đã cất yêu cầu."))]
        : [nut(code ? "Lưu yêu cầu" : "Dùng bản mới", quyet(true, code ? "Đã lưu yêu cầu. Zero không tự sửa code của mình." : "Đã thay quy định bằng bản mới."), { kieu: "nut-xac-nhan" }), nut("Bỏ", quyet(false, "Đã bỏ đề xuất."))]));
  }

  let xongCu = -1, hen;
  async function capNhat(t) {
    clearTimeout(hen);
    try { t ??= await lay("/hoc"); } catch { hen = setTimeout(() => goc.isConnected && capNhat(), 4000); return; }
    if (t.thu_het && t.thu_het.xong !== xongCu) { if (xongCu >= 0) await napBai().catch(() => {}); xongCu = t.thu_het.xong; }
    veTienBo(t);
    deXuat.replaceChildren(...t.de_xuat.map(veDeXuat));
    deXuat.hidden = !t.de_xuat.length; soDeXuat = t.de_xuat.length;
    bay();
    if (t.thu_het?.dang) hen = setTimeout(() => goc.isConnected && capNhat(), 1500);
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
      return h("div", { class: "ket-qua" }, h("p", { role: "status" }, h("span", { class: "huy " + (k.dat ? "tot" : "loi") }, k.dat ? "Đạt" : "Chưa đạt"), " ", k.vi_sao, k.luc && h("span", { class: "nho" }, " " + ngayGio(k.luc))),
        chiTiet && h("details", {}, h("summary", {}, bieu("mui_ten", 16), "Xem câu trả lời lúc thử"), chiTiet));
    };
    const xoa = async () => {
      await goi("DELETE", duong);
      el.remove(); cac.delete(b.ma);
      if (!cac.size) trong();
      bao("Đã xoá quy định.", { hoanTac: async () => { await goi("POST", duong + "/lay-lai"); await napBai(); capNhat(); } });
      capNhat();
    };
    // Zero chỉ đề nghị, người bấm mới đổi
    const goiY = () => {
      const lam = (duongDi, than, noi) => async (e) => { e.currentTarget.disabled = true; try { await goi("PATCH", "/bai-hoc/" + duongDi, than); bao(noi); } catch (x) { baoLoi(x); } await napBai(); capNhat(); };
      const trung = b.goi_y.kieu === "trung";
      return h("div", { class: "con-nghi" }, bieu("canh_bao", 16), h("div", { class: "khoi" }, h("p", {}, trung ? "Gần giống một bài cũ hơn: " : "Ba tháng nay không câu hỏi nào khớp với bài này.", trung && h("strong", {}, b.goi_y.dung_la)),
        h("div", { class: "hang" }, trung ? nut("Giữ bài này, tắt bài kia", lam(b.goi_y.voi, { bat: false }, "Đã tắt bài cũ.")) : nut("Tắt bài này", lam(b.ma, { bat: false }, "Đã tắt quy định.")), nut(trung ? "Để cả hai" : "Vẫn cần", lam(b.ma, { giu: true }, "Đã để nguyên.")))));
    };
    const xem = () => [
      h("div", { class: "ud-dau" }, h("div", {}, b.nguon === "ai" && !b.bat && h("span", { class: "huy cho" }, "Zero đề nghị, bật lên mới dùng"), b.khi_nao && h("p", { class: "nho" }, b.khi_nao), h("h2", { class: "nhieu-dong" + (b.dung_la.includes("\n") ? " dai" : "") }, b.dung_la)), congTac(b.bat, "Dùng quy định: " + b.dung_la, async (v) => { b = { ...b, ...(await goi("PATCH", duong, { bat: v })) }; ve(); capNhat(); el.querySelector(".cong-tac").focus(); })),
      b.goi_y && goiY(),
      b.ngoai && b.bat && h("p", { class: "nho" }, "Đang có nhiều bài quá, bài này chỉ được nhắc tới khi câu hỏi có chữ khớp với nó. Tắt bớt bài thừa thì bài này lại được dùng cho mọi câu."),
      mayGiu(b.khoa),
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
      h("span", { class: "nho day" }, ngayGio(b.luc, { gon: true }))),
    ].filter(Boolean);
    function sua() {
      dangSua = true;
      const khi = h("input", { type: "text", name: "khi_nao", value: b.khi_nao || "", maxlength: "500" }), dung = h("textarea", { name: "dung_la", rows: "3", required: true, value: b.dung_la });
      const cam = h("input", { type: "text", name: "cam", value: (b.khoa.cam || []).join(", "), maxlength: "500" });
      el.replaceChildren(bieuMau([oNhap("Khi nào", khi, "Để trống thì áp dụng mọi lúc."), oNhap("Thế nào mới đúng", dung), oNhap("Chữ không bao giờ được gửi đi", cam, "Cách nhau bằng dấu phẩy. Có chữ này thì Zero không gửi được, dù ai nhờ. Để trống thì chỉ dặn.")], "Lưu",
        async () => { b = { ...b, ...(await goi("PATCH", duong, { khi_nao: khi.value.trim(), dung_la: dung.value.trim(), khoa: { ...b.khoa, cam: cam.value.split(",") } })) }; thu = null; ve(); }, nut("Thôi", ve)));
      dung.focus();
    }
    ve();
    return { el, bai: () => b, bat: () => b.bat, moi(m) { if (dangSua || thu?.dang) return; if (m.lan_thu?.luc !== b.lan_thu?.luc) thu = null; b = m; ve(); } };
  }
  async function napBai() {
    const co = await lay("/bai-hoc");
    for (const b of co) cac.has(b.ma) ? cac.get(b.ma).moi(b) : cac.set(b.ma, the(b));
    co.length ? ds.replaceChildren(...co.map((b) => cac.get(b.ma).el)) : trong();
    bay();
  }
  // Đợi đủ cả hai rồi bày một lượt: phần đo nằm trên danh sách, về sau thì đẩy danh sách xuống
  const doDuoc = lay("/hoc").catch(() => null);
  try { await napBai(); } catch (e) { khung.ds.append(khoiLoi(e)); return; }
  await capNhat(await doDuoc);
  khung.ds.append(tienBo, deXuat, ds, oKhong);
}
