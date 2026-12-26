// Trang Quy trình: lập bằng lời hoặc tự xếp từng bước, chạy, xem các lần đã chạy, xuất ra và nhập về bằng một tệp.
import { h, bieu, nut, nutHinh, khoiLoi, bieuMau, oNhap, bao, baoLoi, gonTen, escDong, conTrong, thuong } from "../dom.js";
import { escForm } from "../esc-form.js";
import { goi, lay } from "../goi.js";
import { veBuoc, LOAI } from "../chay-buoc.js";
import { thucDon } from "../tep/xem.js";
import { hangDau, chuGon } from "./cong_su.js";
import { anh, Anh } from "../xung-ho.js";
import { ngayGio } from "../ngay-gio.js";

const VI_DU = ["Ra bài mới: tìm ý, viết, kiểm chính tả, chờ tôi duyệt, rồi soạn bản đăng", "Báo cáo tuần: gom số liệu, viết tóm tắt, kiểm số khớp nguồn, chờ tôi xem"];
const RA_SAO = { dang: "Đang chạy", xong: "Xong", hong: "Chưa làm được", dung: "Đã dừng", cho_lai: "Sẽ thử lại", get cho_nguoi() { return `Đợi ${anh()}`; } };

async function ve(goc, con) {
  let [maTim, viec] = (con || "").split("?");
  let nguoiLam = [];
  const cau = h("textarea", { rows: "3", required: true, maxlength: "4000", placeholder: VI_DU[0] });
  const loi = bieuMau([oNhap("Quy trình gồm những bước nào?", cau, `Kể như nói với người mới vào làm. Zero xếp thành bước rồi kể lại để ${anh()} xem.`)], "Nhờ Zero lập", async () => {
    await noiVoiZero("Lập quy trình: " + cau.value.trim());
  }, nut("Thôi", () => dongLoi()));
  const tep = h("input", { type: "file", accept: ".json,application/json", hidden: true, onchange: nhapTep });
  const oMoi = h("div", { hidden: true }), ds = h("div", { class: "ds-the qt-ds" }), dangMo = new Set(), oLoi = h("div", { class: "the-kinh", hidden: true }, loi);
  const tim = h("input", { type: "search", placeholder: "Tìm quy trình", "aria-label": "Tìm quy trình", oninput: () => loc() });
  const nutLap = nut(chuGon("Lập", "quy trình"), () => (oLoi.hidden ? moLoi() : dongLoi()), { bt: "them", kieu: "nut-xac-nhan", "aria-expanded": "false" });
  const moLoi = (chu) => { if (chu) cau.value = chu; oMoi.hidden = true; oLoi.hidden = false; nutLap.setAttribute("aria-expanded", "true"); cau.focus(); }, dongLoi = () => { oLoi.hidden = true; nutLap.setAttribute("aria-expanded", "false"); nutLap.focus(); };
  escDong(oLoi, dongLoi);
  goc.append(hangDau(tim, nut("Tự xếp từng bước", () => moSoan(), { bt: "quy_trinh", kieu: "bv-nut-gio", title: "Tự xếp từng bước" }), nutLap, thucDon("Việc khác", "ba_cham", () => [["bai_hoc", "Lập từ cách làm đã lưu", chonCach], ["nhap_vao", "Nhập từ tệp", () => tep.click()]])), tep, oLoi, oMoi, ds);
  const khongKhop = conTrong("Không có quy trình nào khớp.");
  function loc() {
    const t = thuong(tim.value.trim()), cac = [...ds.querySelectorAll(":scope > article")];
    for (const e of cac) e.hidden = !thuong(e.dataset.tim).includes(t);
    if (cac.length && cac.every((e) => e.hidden)) ds.after(khongKhop); else khongKhop.remove();
  }

  async function nap() {
    if (!goc.isConnected) return;
    try {
      const [q, n] = await Promise.all([lay("/quy-trinh"), lay("/quy-trinh/nguoi-lam")]);
      nguoiLam = n;
      ds.replaceChildren(...(q.length ? q.map(the) : [conTrong("Chưa có quy trình nào. Bấm thử:", nut("Báo cáo tuần: gom số, viết tóm tắt, chờ tôi xem", () => moLoi(VI_DU[1])))]));
      loc();
    } catch (e) { ds.replaceChildren(khoiLoi(e, nap)); }
    if (maTim) { const e = document.getElementById("qt-" + maTim); maTim = null; e?.scrollIntoView({ block: "start" }); e?.classList.add("chi-vao"); e?.mo(true); if (viec === "chay") e?.chay(); viec = ""; }
  }
  const noiVoiZero = async (chu) => {
    const ht = (await goi("POST", "/hoi-thoai")).ma;
    await goi("POST", `/hoi-thoai/${ht}/tin`, { chu, tep: [] });
    location.hash = "#/tro-chuyen/" + ht;
  };
  async function chonCach() {
    try {
      const cac = (await lay("/cach-lam")).filter((c) => c.bat);
      oLoi.hidden = true; oMoi.hidden = false;
      if (!cac.length) oMoi.replaceChildren(h("div", { class: "the-kinh khoi" }, h("p", {}, "Chưa có cách làm nào được lưu. Việc nhờ tới lần thứ ba thì Zero hỏi có lưu không."), h("div", { class: "hang" }, nut("Đóng", () => { oMoi.hidden = true; }))));
      else {
        const chon = h("select", {}, cac.map((c) => h("option", { value: c.ma }, c.ten)));
        oMoi.replaceChildren(h("div", { class: "the-kinh" }, bieuMau([oNhap("Lấy từ cách làm nào?", chon)], "Nhờ Zero lập", () => noiVoiZero(`Lập quy trình từ cách làm đã lưu "${cac.find((c) => c.ma === chon.value).ten}": mở cách làm đó ra rồi xếp thành các bước.`), nut("Thôi", () => { oMoi.hidden = true; }))));
      }
    } catch (x) { baoLoi(x); }
  }
  const thoi = () => { oMoi.hidden = true; document.querySelector(".bv-nut-gio")?.focus({ preventScroll: true }); }; // máy tính thì nút này nằm ở đầu trang, ngoài khung
  function moSoan() { oLoi.hidden = true; nutLap.setAttribute("aria-expanded", "false"); oMoi.hidden = false; oMoi.replaceChildren(h("div", { class: "the-kinh" }, escForm(soan(null, thoi), thoi))); oMoi.querySelector("input").focus(); oMoi.scrollIntoView({ block: "nearest" }); }

  // Một quy trình là một dòng: tên, mấy bước, chạy lần gần nhất, nút Chạy. Bấm vào tên mới mở các bước, ô dặn riêng và các lần đã chạy
  function the(q) {
    const el = h("article", { class: "the-kinh qt-dong", id: "qt-" + q.ma, "data-tim": q.ten + " " + q.mo_ta }), oLan = h("div", { class: "khoi" });
    // Bấm Chạy là chạy luôn. Điều muốn dặn riêng cho lần này nằm sẵn ngay cạnh nút, Enter cũng là chạy.
    const vao = h("textarea", { rows: "1", maxlength: "20000", placeholder: "Ví dụ: áo thun mùa hè. Không cần thì để trống", onkeydown: (e) => { if (e.key === "Enter" && !e.shiftKey && !e.isComposing) { e.preventDefault(); nutChay.click(); } } });
    const nutChay = nut("Chạy", async () => {
      if (nutChay.disabled) return;
      nutChay.disabled = true;
      try {
        const r = await goi("POST", `/quy-trinh/${q.ma}/chay`, { dau_vao: vao.value });
        location.hash = "#/viec/" + r.viec;
        bao(`Đã bắt đầu chạy. Theo dõi từng bước ngay ở đây, tới bước duyệt thì việc đứng lại đợi ${anh()}.`, { lau: 7000 });
      } catch (x) { baoLoi(x); }
      nutChay.disabled = false;
    }, { bt: "chay", kieu: "nut-xac-nhan" }), oChay = h("div", { class: "qt-chay" }, oNhap("Lần này làm về gì?", vao), nutChay);
    const napLan = async () => {
      try {
        const lan = await lay(`/quy-trinh/${q.ma}/lan`);
        oLan.replaceChildren(...(lan.length ? lan.map((c) => h("details", { class: "viec-xong" }, h("summary", {}, bieu("mui_ten", 16), `${ngayGio(c.luc)}: ${RA_SAO[c.trang_thai]}`), h("div", {}, h("a", { class: "nut-chu", href: "#/viec/" + c.viec }, "Mở ở trang Việc", bieu("mui_ten", 14))), veBuoc(c.buoc, napLan))) : [h("p", { class: "nho" }, `${Anh()} chưa chạy lần nào.`)]));
      } catch (e) { oLan.replaceChildren(khoiLoi(e, napLan)); }
    };
    const bam = (viec) => async (e) => { const b = e.currentTarget; b.disabled = true; try { await viec(); } catch (x) { baoLoi(x); } b.disabled = false; };
    const noi = (b) => (b.loai === "kiem" ? b.can_co.join("; ") : b.giao).replaceAll("`", "");
    const mo = (co) => { co ? dangMo.add(q.ma) : dangMo.delete(q.ma); than.hidden = !co; nutMo.setAttribute("aria-expanded", String(co)); if (q.trang_thai !== "nhap") (co ? oChay : dau).insertBefore(nutChay, co ? null : nutKhac); };
    const nutMo = h("button", { type: "button", class: "qt-mo", onclick: () => mo(than.hidden) }, bieu("mui_ten", 16), h("span", { class: "bv-ten" }, h("strong", {}, q.ten), h("span", { class: "an-mat" }, ", "), h("span", { class: "nho" }, `${q.buoc.length} bước, ` + (q.trang_thai === "nhap" ? "Zero đề xuất, chưa bật" : q.so_lan ? `chạy gần nhất ${ngayGio(q.gan_nhat).replace("Hôm", "hôm")}` : "chưa chạy"))));
    const nutKhac = thucDon("Tuỳ chọn cho quy trình " + q.ten, "ba_cham", () => [["sua", "Sửa", () => { el.replaceChildren(soan(q, xem)); el.querySelector("input").focus(); }], ["ra", "Xuất ra tệp", () => xuat(q).catch(baoLoi)], ["xoa", "Xoá", () => xoa(q).catch(baoLoi)]]);
    const dau = h("div", { class: "qt-dau" }, h("h2", {}, nutMo), q.trang_thai === "nhap" ? nut("Bật", bam(async () => { await goi("POST", `/quy-trinh/${q.ma}/bat`); await nap(); }), { bt: "xong", kieu: "nut-xac-nhan" }) : nutChay, nutKhac), than = h("div", { class: "khoi qt-than", hidden: true });
    const xem = () => { el.replaceChildren(dau, than); mo(dangMo.has(q.ma)); };
    than.append(...[
      q.mo_ta && h("p", { class: "nho" }, q.mo_ta.replaceAll("`", "")),
      h("ol", { class: "ds-buoc" }, q.buoc.map((b, i) => h("li", { class: "buoc-chay" }, h("span", { class: "so-buoc" }, String(i + 1)), h("div", { class: "bc-than" }, h("p", {}, h("strong", {}, b.ten)),
        h("p", { class: "nho" }, [LOAI[b.loai], b.loai !== "duyet" && b.nguoi_lam, b.cung && "cùng lúc với bước trên"].filter(Boolean).join(", "), noi(b) && ": " + noi(b)))))),
      q.ket_ca.length > 0 && h("p", { class: "nho nhieu-dong" }, `Zero đã chạy thử ${q.ket_ca.length} lần: ` + (q.ket_ca.every((k) => k.dat) ? "lần nào cũng đúng." : "chưa đạt. " + q.ket_ca.find((k) => !k.dat).vi_sao)), q.trang_thai !== "nhap" && oChay,
      q.so_lan > 0 && h("details", { class: "viec-xong", ontoggle: (e) => { if (e.target === e.currentTarget && e.currentTarget.open) napLan(); } }, h("summary", {}, bieu("mui_ten", 16), `Các lần đã chạy: ${q.so_lan}`), oLan),
    ].filter(Boolean));
    xem();
    el.mo = mo; el.chay = () => vao.focus();
    return el;
  }
  async function xoa(q) {
    await goi("DELETE", "/quy-trinh/" + q.ma);
    bao(`Đã xoá quy trình "${gonTen(q.ten)}".`, { hoanTac: async () => { await goi("POST", `/quy-trinh/${q.ma}/lay-lai`); await nap(); } });
    await nap();
  }
  async function xuat(q) {
    const url = URL.createObjectURL(new Blob([JSON.stringify(await lay(`/quy-trinh/${q.ma}/xuat`), null, 2)], { type: "application/json" }));
    h("a", { href: url, download: `Quy trình ${q.ten}.json` }).click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }
  async function nhapTep() {
    const t = tep.files[0];
    tep.value = "";
    if (!t) return;
    try {
      let goi_;
      try { goi_ = JSON.parse(await t.text()); } catch { throw { loi: "Tệp này không phải công thức quy trình của Zero." }; }
      const q = await goi("POST", "/quy-trinh/nhap", { goi: goi_ });
      bao(`Đã lấy quy trình "${q.ten}"${q.chuyen_gia_moi.length ? `, kèm chuyên gia ${q.chuyen_gia_moi.join(", ")}` : ""}.`);
      await nap();
    } catch (e) { baoLoi(e); }
  }

  // Xếp từng bước. q trống là lập mới.
  function soan(q, thoi) {
    const ten = h("input", { type: "text", required: true, maxlength: "100", value: q?.ten || "" }), moTa = h("textarea", { rows: "2", maxlength: "600", value: q?.mo_ta || "" });
    const buoc = (q?.buoc || [{ loai: "lam" }]).map((b) => ({ ten: "", giao: "", can_co: [], chuyen_gia: "", cung: false, ...b })), khung = h("ol", { class: "ds-buoc" });
    const chon = (co, cap, doi, nhan) => h("select", { "aria-label": nhan, onchange: (e) => doi(e.target.value) }, cap.map(([ma, t]) => h("option", { value: ma, selected: ma === co }, t)));
    const doiCho = (i, j) => { [buoc[i], buoc[j]] = [buoc[j], buoc[i]]; veSoan(); };
    function mot(b, i) {
      const go = (k, the = "input", them = {}) => h(the, { ...(the === "input" ? { type: "text" } : { rows: "2" }), value: k === "can_co" ? b.can_co.join("\n") : b[k], oninput: (e) => { b[k] = k === "can_co" ? e.target.value.split("\n") : e.target.value; }, ...them });
      return h("li", { class: "buoc-chay buoc-soan" }, h("span", { class: "so-buoc" }, String(i + 1)), h("div", { class: "khoi" },
        h("div", { class: "buoc-dau" }, chon(b.loai, Object.entries(LOAI), (v) => { b.loai = v; veSoan(); }, "Loại bước"), go("ten", "input", { maxlength: "80", placeholder: "Tên bước", "aria-label": "Tên bước", required: true })),
        b.loai !== "kiem" && oNhap(b.loai === "lam" ? "Bước này làm gì" : `Hỏi ${anh()} câu gì`, go("giao", "textarea", { required: b.loai === "lam", maxlength: "8000" })),
        b.loai !== "duyet" && oNhap(b.loai === "kiem" ? "Tiêu chí phải đạt" : "Kết quả phải có, nếu cần", go("can_co", "textarea", { required: b.loai === "kiem" }), "Mỗi dòng một điều."),
        b.loai !== "duyet" && nguoiLam.length > 0 && oNhap("Ai làm", chon(b.chuyen_gia, [["", "Zero"], ...nguoiLam.map((c) => [c.ma, c.ten])], (v) => { b.chuyen_gia = v; }, "Ai làm")),
        b.loai !== "duyet" && i > 0 && buoc[i - 1].loai === b.loai && h("label", { class: "o-chon" }, h("input", { type: "checkbox", checked: b.cung, onchange: (e) => { b.cung = e.target.checked; } }), "Làm cùng lúc với bước trên"),
        h("div", { class: "hang" }, nutHinh("len", "Đưa bước lên", () => doiCho(i, i - 1), { disabled: i === 0 }), nutHinh("xuong", "Đưa bước xuống", () => doiCho(i, i + 1), { disabled: i === buoc.length - 1 }),
          nutHinh("xoa", "Bỏ bước", () => { buoc.splice(i, 1); veSoan(); }, { disabled: buoc.length === 1 }))));
    }
    const veSoan = () => khung.replaceChildren(...buoc.map(mot));
    veSoan();
    return bieuMau([oNhap("Tên quy trình", ten), oNhap("Quy trình này để làm gì", moTa, "Điều chung mọi bước phải biết. Để trống cũng được."), khung,
      nut("Thêm bước", () => { buoc.push({ ten: "", loai: "lam", giao: "", can_co: [], chuyen_gia: "", cung: false }); veSoan(); khung.lastChild.querySelector("input").focus(); }, { bt: "them" })], "Lưu", async () => {
      await goi(q ? "PATCH" : "POST", "/quy-trinh" + (q ? "/" + q.ma : ""), { ten: ten.value, mo_ta: moTa.value, buoc });
      bao("Đã lưu quy trình."); thoi(); await nap();
    }, nut("Thôi", thoi));
  }
  await nap();
}

// ---------- dưới câu trả lời vừa lập quy trình ----------
export function duoiTin(tin) {
  const cac = tin.trang_thai !== "dang" && tin.mang?.quy_trinh;
  return cac?.length ? h("div", {}, cac.map((q) => h("div", { class: "da-nho" }, bieu("quy_trinh", 16), h("span", {}, q.sua ? "Đã sửa quy trình " : "Đã lập quy trình ", h("strong", {}, q.ten), "."),
    h("a", { class: "nut-chu", href: `#/quy-trinh/${q.ma}?chay` }, "Mở để chạy")))) : null;
}

export const trang = [{ ma: "quy-trinh", ten: "Quy trình", bt: "quy_trinh", trong: "viec", thu: 20, taCaCon: true, tu: "các bước duyệt workflow", ta: "Việc gồm nhiều bước, lần nào cũng làm theo một trình tự. Zero làm từng bước, tới bước cần duyệt thì dừng chờ anh chị.", cach: ["Bấm Lập quy trình, kể các bước như nói với người mới vào làm.", "Xem lại các bước Zero xếp, sửa chỗ chưa đúng rồi bật.", "Bấm Chạy, theo dõi từng bước ở trang Việc."], ve }];
