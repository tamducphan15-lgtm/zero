// Trang Code: mỗi phiên làm trong một thư mục mã. Bên trái là khung trò chuyện thường ngày, bên phải là thay đổi, tệp, mốc, cửa sổ lệnh.
import { h, bieu, nut, nutHinh, NET, khoiLoi, bao, baoLoi, hop, hoiXoa, oNhap, bieuMau, thuong, khungDs, conTrong } from "../dom.js";
import { goi, lay, phien } from "../goi.js";
import { taoKhungChat } from "../khung-chat.js";
import { oSua, veKhac } from "../to-mau.js";
import { chonThuMuc } from "./bo_nao.js";
import { anh } from "../xung-ho.js";
import { ngayGio } from "../ngay-gio.js";

Object.assign(NET, { ma_nguon: "m16 18 6-6-6-6M8 6l-6 6 6 6", nhanh: "M6 3v12M18 9a3 3 0 1 0 0-6 3 3 0 0 0 0 6ZM6 21a3 3 0 1 0 0-6 3 3 0 0 0 0 6ZM18 9a9 9 0 0 1-9 9" });
const MUC = [["doc", "Lập kế hoạch", "Chỉ đọc và lên kế hoạch, không đổi tệp nào."], ["de_xuat", "Hỏi khi cần", "Tự sửa trong thư mục, gửi hay đẩy ra ngoài thì hỏi."], ["toan_quyen", "Toàn quyền", "Tự làm hết. Gộp vào bản chính vẫn hỏi."]];
const CI = { dang: ["Đang kiểm tra", "cho"], do: ["Kiểm tra đỏ", "loi"], xanh: ["Kiểm tra xanh", "tot"], khong: ["Kho không có kiểm tra tự động", ""], gop: ["Đã gộp", "tot"], bo: ["Đề xuất đã đóng", ""] };
const VI = { dau: "Lúc mở phiên", luot: "Trước lượt", truoc_khi_ve: "Trước khi trả về", get nguoi() { return `Mốc ${anh()} đặt`; } };
const huy = ([chu, lop]) => h("span", { class: "huy " + lop }, chu);
const khoaNut = (viec) => async (e) => { const b = e.currentTarget; b.disabled = true; try { await viec(); } catch (x) { baoLoi(x); } b.disabled = false; };
const thu = (duong) => duong.split(/[\\/]/).filter(Boolean).pop() || duong;

// ---------- danh sách phiên ----------
async function trangCode(goc, ma) {
  if (ma) return trangPhien(goc, decodeURIComponent(ma));
  let r;
  const oTim = h("input", { type: "search", placeholder: "Tìm phiên", "aria-label": "Tìm phiên", oninput: () => r && bay() });
  const khung = khungDs({ tim: oTim, nut: [nut("Đưa phiên Claude Code sang", hopClaude, { bt: "nhap_vao", kieu: "hep-hinh" }), nut("Phiên mới", () => hopMoi(r?.goc || []), { bt: "them", kieu: "nut-xac-nhan" })] }), oDs = khung.ds;
  goc.append(khung.el);
  async function nap() {
    try { r = await lay("/ma-nguon"); } catch (e) { return oDs.replaceChildren(khoiLoi(e, nap)); }
    bay();
  }
  function bay() {
    const q = thuong(oTim.value.trim()), ds = r.phien.filter((p) => thuong(p.ten + " " + p.goc).includes(q));
    oDs.replaceChildren(ds.length ? h("div", { class: "mn-luoi" }, ds.map((p) => h("div", { class: "the-kinh mn-phien" },
      h("a", { href: "#/code/" + p.ma }, h("h2", {}, p.ten), h("p", { class: "nho" }, p.goc), h("p", { class: "nho" }, [MUC.find(([m]) => m === p.muc)[1], p.nhanh && "bản nháp riêng", ngayGio(p.luc)].filter(Boolean).join(" · "))),
      h("div", { class: "hang" }, p.dang_chay && huy(["Đang làm", "cho"]), p.pr && p.ci && huy(CI[p.ci]), nutHinh("xoa", "Xoá phiên " + p.ten, () => hoiXoa(`Xoá phiên ${p.ten}?`, p.nhanh ? "Bản nháp riêng cũng được dọn. Còn tệp chưa lưu thì Zero để nguyên và báo lại." : "Tệp trong thư mục giữ nguyên, chỉ bỏ cuộc trò chuyện và các mốc.", "Xoá", async () => {
        const { con } = await goi("DELETE", "/ma-nguon/" + p.ma); if (con) bao(con, { lau: 12000 }); await nap(); }))))))
      : conTrong(q ? "Không có phiên nào khớp." : "Chưa có phiên nào. Bấm Phiên mới rồi chọn thư mục của một dự án."));
  }
  await nap();
}

function hopMoi(goc) {
  const oDuong = h("input", { type: "text", required: true, spellcheck: "false", autocomplete: "off", value: goc[0] || "", placeholder: "Dán đường dẫn hoặc bấm Chọn", onchange: xem }), oViec = h("textarea", { rows: "2", placeholder: "Ví dụ: sửa lỗi tính thuế" });
  const oCay = h("input", { type: "checkbox" }), nhanCay = h("span", { class: "nho mn-cay" }), saiThuMuc = h("p", { class: "mn-sai", role: "alert" });
  const muc = h("fieldset", { class: "mn-muc" }, h("legend", {}, "Zero được làm tới đâu"), MUC.map(([m, ten, giai]) => h("label", { class: "o-chon" }, h("input", { type: "radio", name: "muc", value: m, checked: m === (localStorage.getItem("zero.code.muc") || "de_xuat") }), h("span", {}, h("strong", {}, ten), h("span", { class: "nho" }, giai)))));
  let lanXem = 0;
  async function xem(giuChon) {
    const lan = ++lanXem, dangChon = oCay.checked; oCay.disabled = true;
    try {
      const t = oDuong.value.trim() ? await lay("/ma-nguon/thu-muc-git?duong=" + encodeURIComponent(oDuong.value.trim())) : { git: false };
      if (lan !== lanXem) return !t.loi; // đã dò lại thư mục khác: kết quả cũ không được đổi ô người dùng vừa chọn
      saiThuMuc.textContent = t.loi ? `${t.loi} ${t.cach_sua}` : ""; oDuong.setAttribute("aria-invalid", String(!!t.loi));
      oCay.disabled = !t.git; oCay.checked = t.git && (giuChon === true ? dangChon : true);
      nhanCay.textContent = t.loi ? "" : t.git ? `Zero làm trên một bản chép, thư mục của ${anh()} giữ nguyên tới khi bấm gộp.${t.sua ? ` ${t.sua} tệp đang sửa dở không theo sang bản chép.` : ""}` : "Thư mục này không theo dõi thay đổi bằng git nên Zero sửa thẳng vào đó, vẫn có mốc để quay lại.";
      return !t.loi;
    } catch (e) { nhanCay.textContent = e.loi; }
  }
  const d = hop("Phiên code mới", bieuMau([
    oNhap("Thư mục", h("div", { class: "hang-lien" }, oDuong, nut("Chọn", () => chonThuMuc("Chọn thư mục mã", "Dùng thư mục này", async (x) => { oDuong.value = x; xem(); }))), "Thư mục của riêng một dự án, ví dụ trong Documents, Desktop hoặc ổ D."), saiThuMuc,
    goc.length > 1 && h("div", { class: "hang mn-gan" }, goc.slice(0, 5).map((g) => nut(thu(g), () => { oDuong.value = g; xem(); }, { kieu: "nut-chu", title: g }))),
    oNhap("Việc gì", oViec, "Zero bắt tay vào làm ngay khi mở phiên. Để trống thì nhắn sau."), muc, h("details", { class: "cong-cu" }, h("summary", {}, bieu("mui_ten", 16), "Thêm lựa chọn"), h("label", { class: "o-chon" }, oCay, h("span", {}, h("strong", {}, "Làm trên bản nháp riêng, xong mới gộp"), nhanCay)))], "Mở phiên", async (f) => {
    if (await xem(true) === false) { oDuong.focus(); throw { loi: "Chọn thư mục khác ở ô Thư mục phía trên." }; }
    const chu = oViec.value.trim(), r = await goi("POST", "/ma-nguon", { thu_muc: oDuong.value, ten: chu.split("\n")[0].slice(0, 120), muc: f.elements.muc.value, cay: oCay.checked && !oCay.disabled });
    localStorage.setItem("zero.code.muc", f.elements.muc.value);
    if (chu) try { await goi("POST", `/hoi-thoai/${r.ma}/tin`, { chu, tep: [] }); } catch (e) { localStorage.setItem(`zero.nhap.${phien.boNao}.${r.ma}`, JSON.stringify({ chu, tep: [] })); baoLoi(e); } // chưa gửi được thì việc nằm sẵn ở ô soạn của phiên
    d.close(); location.hash = "#/code/" + r.ma;
  }, nut("Thôi", () => d.close())));
  xem();
}

async function hopClaude() {
  const than = h("div", { class: "khoi" }, h("p", { class: "nho" }, "Đang xem các phiên trên máy")), d = hop("Đưa phiên Claude Code sang", than);
  try {
    const ds = await lay("/ma-nguon/claude");
    than.replaceChildren(h("p", {}, "Zero nhận lời đã nhờ, kế hoạch và chỗ đang làm dở, rồi làm tiếp ngay trong thư mục đó. Phiên cũ không bị đổi."),
      ds.length ? h("ul", { class: "mn-claude" }, ds.map((x) => h("li", {}, h("div", {}, h("strong", {}, x.ten), h("p", { class: "nho" }, `${x.thu_muc} · ${ngayGio(x.luc)}`)), nut("Đưa sang", khoaNut(async () => {
        const r = await goi("POST", "/ma-nguon/claude", { phien: x.ma });
        d.close(); location.hash = "#/code/" + r.ma;
      }))))) : h("p", {}, "Máy này chưa có phiên Claude Code nào."));
  } catch (e) { than.replaceChildren(khoiLoi(e)); }
}

// ---------- một phiên ----------
let chat = null, dang = null; // khung trò chuyện dùng chung cho mọi phiên; dang: phiên đang mở trên trang
// Trang này có danh sách phiên riêng, nên mọi việc khung trò chuyện nhờ cột bên trái làm (xem taoKhungChat) đều để trống, trừ lúc một lượt xong
function layChat() {
  if (chat) return chat;
  chat = taoKhungChat({ lamMoi() {}, datTen() {}, daDoc() {}, cua() {}, dangChay(ma, chay) { if (!chay && dang?.ma === ma) dang.lamMoi(); } }, () => {});
  chat.soan.el.setAttribute("data-o-day", "");
  return chat;
}
addEventListener("hashchange", () => { if (dang && !dang.goc.isConnected) { dang.roi(); dang = null; chat?.thoat(); } });
export const roiNao = () => { dang?.roi(); dang = null; chat?.thoat(); };

const TAB = [["chat", "Trò chuyện"], ["doi", "Thay đổi"], ["tep", "Tệp"], ["moc", "Mốc"], ["lenh", "Dòng lệnh"]];

async function trangPhien(goc, ma) {
  let p, tab = matchMedia("(max-width: 860px)").matches ? "chat" : "doi", tu = null, suaDo = false, cuaSo = null;
  try { p = await lay("/ma-nguon/" + ma); } catch (e) { return goc.append(h("a", { class: "nut-chu", href: "#/code" }, "Về danh sách phiên"), khoiLoi(e, () => { goc.replaceChildren(); trangPhien(goc, ma); })); }
  if (!goc.isConnected) return;
  const oDau = h("div", { class: "mn-dau" }), oTab = h("div", { class: "mn-tab", role: "tablist", "aria-label": "Phần của phiên" }), oPhai = h("section", { class: "mn-phai" }), khung = layChat();
  const el = h("div", { class: "mn-khung" }, h("div", { class: "mn-trai" }, khung.el), oPhai);
  goc.append(h("div", { class: "mn" }, oDau, oTab, el));

  const nap = async () => { p = await lay("/ma-nguon/" + ma); if (goc.isConnected) veDau(); };
  const lamMoi = async () => { try { await nap(); if (tab === "doi" || tab === "moc") await veTab(); } catch (e) { baoLoi(e); } };

  function veDau() {
    const chon = h("select", { "aria-label": "Zero được làm tới đâu", title: MUC.find(([m]) => m === p.muc)[2], onchange: async () => { try { await goi("PATCH", "/ma-nguon/" + ma, { muc: chon.value }); await nap(); bao(MUC.find(([m]) => m === p.muc)[2]); } catch (e) { baoLoi(e); } } }, MUC.map(([m, ten]) => h("option", { value: m, selected: m === p.muc }, ten)));
    const gopDuoc = p.git && p.ci !== "gop" && (p.pr || p.cay && (p.hon || p.sua));
    oDau.replaceChildren(...[h("a", { class: "nut-hinh", href: "#/code", "aria-label": "Về danh sách phiên", title: "Về danh sách phiên" }, bieu("len", 18)),
      h("div", { class: "mn-ten" }, h("h1", {}, p.ten), h("p", { class: "nho", title: p.nhanh ? `${p.thu_muc}, nhánh ${p.nhanh}` : p.thu_muc }, p.cay ? `Đang làm trên bản nháp riêng${gopDuoc ? ". Tệp chưa vào thư mục chính, bấm Gộp để đưa vào" : p.ci === "gop" ? ", đã gộp vào bản chính" : ""}.` : p.git ? [bieu("nhanh", 13), p.nhanh || "không ở nhánh nào", p.sua ? `, ${p.sua} tệp chưa lưu` : ""] : p.goc)),
      p.pr && h("a", { class: "nut-chu", href: p.pr_url, target: "_blank", rel: "noopener noreferrer" }, `Đề xuất ${p.pr}`), p.pr && p.ci && huy(CI[p.ci]), chon,
      p.git && nut("Đẩy lên", hopDay, { bt: "len" }), gopDuoc && nut("Gộp", hopGop, { bt: "nhanh" })].filter(Boolean));
    for (const b of oTab.children) b.setAttribute("aria-selected", String(b.dataset.tab === tab));
    el.dataset.tab = tab;
  }

  function hopDay() {
    const o = h("textarea", { rows: "3", required: true, value: p.ten });
    const d = hop("Đẩy nhánh lên", h("p", {}, p.nhanh === p.chinh || !p.nhanh ? `Đang ở bản chính (${p.chinh}) nên Zero tách một nhánh riêng rồi mới đẩy.` : `Đẩy nhánh ${p.nhanh}. Bản chính không đổi.`), bieuMau([oNhap("Đã đổi gì", o, "Dòng đầu là tên của bản lưu và của đề xuất gộp.")], "Đẩy lên", async () => {
      const r = await goi("POST", `/ma-nguon/${ma}/day`, { loi: o.value }); d.close(); bao(r.ghi_chu, { lau: 9000 }); await lamMoi();
    }, nut("Thôi", () => d.close())));
  }
  function hopGop() {
    const oLoi = h("div"), d = hop("Gộp vào bản chính?", h("p", {}, p.pr ? `Đề xuất số ${p.pr}, nhánh ${p.nhanh}, sẽ vào ${p.chinh} trên GitHub.` : `Nhánh ${p.nhanh} sẽ vào ${p.chinh} trong thư mục ${p.goc}. ${p.hon} bản lưu${p.sua ? ` và ${p.sua} tệp chưa lưu` : ""}.`),
      p.pr && p.ci !== "xanh" && h("p", { class: "con-nghi" }, bieu("canh_bao", 16), h("span", {}, p.ci === "do" ? "Kiểm tra tự động đang đỏ." : "Kiểm tra tự động chưa báo xanh.")), oLoi,
      h("div", { class: "hang cuoi" }, nut("Thôi", () => d.close()), nut("Gộp", async (e) => { const b = e.currentTarget; b.disabled = true; oLoi.replaceChildren(); try { bao((await goi("POST", `/ma-nguon/${ma}/gop`)).ghi_chu, { lau: 9000 }); d.close(); await lamMoi(); } catch (x) { oLoi.replaceChildren(khoiLoi(x)); b.disabled = false; } }, { kieu: "nut-xac-nhan" })));
  }

  // ---------- các phần bên phải ----------
  let lanVe = 0;
  async function veTab() {
    const lan = ++lanVe, dat = (...con) => lan === lanVe && oPhai.replaceChildren(...con.filter(Boolean));
    if (tab !== "lenh") roiLenh();
    if (tab === "chat") return dat();
    try { await { doi: veDoi, tep: veTep, moc: veMoc, lenh: veLenh }[tab](dat); } catch (e) { dat(khoiLoi(e, veTab)); }
  }
  async function chuyen(sang) {
    if (sang === tab) return;
    if (suaDo && !confirm("Tệp đang sửa chưa lưu. Bỏ phần vừa gõ?")) return;
    suaDo = false; tab = sang; veDau(); await veTab();
  }

  async function veDoi(dat) {
    const r = await lay(`/ma-nguon/${ma}/doi${tu ? "?tu=" + tu : ""}`), moc = p.moc.find((m) => m.so === r.tu);
    const cong = r.tep.reduce((t, x) => t + (x.cong || 0), 0), tru = r.tep.reduce((t, x) => t + (x.tru || 0), 0);
    const dau = h("div", { class: "hang mn-doi-dau" }, h("strong", {}, r.tep.length ? `${r.tep.length} tệp` : "Chưa có gì đổi"), r.tep.length > 0 && soDong({ cong, tru }), h("span", { class: "nho" }, tu ? `so với ${moc?.ten || VI[moc?.vi]?.toLowerCase() || "mốc"} ${ngayGio(moc?.luc)}` : "từ lúc mở phiên"), tu && nut("Xem cả phiên", () => { tu = null; veTab(); }, { kieu: "nut-chu" }),
      nut("Xem lại", veTab, { bt: "thu_lai", kieu: "nut-chu day" }));
    dat(dau, h("div", { class: "mn-ds" }, r.tep.map((t) => {
      const than = h("div"), dt = h("details", { ontoggle: async () => { if (!dt.open || than.firstChild) return; than.append(h("p", { class: "nho" }, "Đang mở")); try { than.replaceChildren(veKhac((await lay(`/ma-nguon/${ma}/khac?tu=${r.tu}&nay=${r.nay}&tep=${encodeURIComponent(t.tep)}`)).khac, t.tep)); } catch (e) { than.replaceChildren(khoiLoi(e)); } } },
        h("summary", {}, bieu("mui_ten", 14), h("span", { class: "mn-duong" }, t.tep), t.kieu !== "sua" && h("span", { class: "huy" }, t.kieu === "them" ? "mới" : "xoá"), soDong(t)), than);
      if (r.tep.length === 1) dt.open = true;
      return dt;
    })));
  }

  async function veMoc(dat) {
    await nap();
    dat(h("div", { class: "hang mn-doi-dau" }, h("strong", {}, "Các mốc"), h("span", { class: "nho" }, "Trả về mốc nào thì lúc này cũng được giữ lại."), nut("Đặt mốc", khoaNut(async () => { const { so } = await goi("POST", `/ma-nguon/${ma}/moc`); await veTab(); const oTen = oPhai.querySelector(`[data-moc="${so}"]`); oTen ? oTen.focus() : bao("Chưa có gì đổi từ mốc gần nhất, dùng luôn mốc đó."); }), { bt: "them", kieu: "nut-chu day" })),
      h("ul", { class: "mn-moc" }, p.moc.map((m) => h("li", {}, h("div", {}, m.vi === "nguoi" ? h("input", { type: "text", class: "mn-ten-moc", "data-moc": m.so, value: m.ten, maxlength: "80", placeholder: `Mốc ${ngayGio(m.luc, { gon: true })}, gõ tên cho dễ nhớ`, "aria-label": "Tên mốc", onkeydown: (e) => { if (e.key === "Enter") e.target.blur(); }, onchange: async (e) => { try { await goi("PATCH", `/ma-nguon/${ma}/moc`, { so: m.so, ten: e.target.value }); m.ten = e.target.value.trim(); bao("Đã đặt tên mốc."); } catch (x) { baoLoi(x); } } }) : h("strong", {}, VI[m.vi] || "Mốc"), h("p", { class: "nho" }, [ngayGio(m.luc), m.cau].filter(Boolean).join(" · "))),
        nut("Xem khác", () => { tu = m.so; chuyen("doi"); }, { kieu: "nut-chu" }), nut("Trả về", () => hoiVe(m.so), { kieu: "nut-chu" })))));
  }
  function hoiVe(so) {
    hoiXoa("Trả các tệp về mốc này?", "Tệp đổi sau mốc này trở lại như cũ, tệp mới thêm sau đó bị bỏ. Lúc này cũng được giữ thành một mốc nên đổi ý vẫn quay lại được.", "Trả về", async () => {
      const { truoc } = await goi("POST", `/ma-nguon/${ma}/ve`, { moc: so });
      bao("Đã trả về.", { hoanTac: async () => { await goi("POST", `/ma-nguon/${ma}/ve`, { moc: truoc }); await lamMoi(); khung.mo(ma, { giu: true }); } });
      tu = null; await lamMoi(); khung.mo(ma, { giu: true });
    });
  }

  let duong = "";
  async function veTep(dat, mo) {
    if (mo !== undefined) duong = mo;
    const phan = duong.split("/").filter(Boolean), di = (d) => () => { if (suaDo && !confirm("Tệp đang sửa chưa lưu. Bỏ phần vừa gõ?")) return; suaDo = false; duong = d; veTab(); };
    const t = await lay(`/ma-nguon/${ma}/tep?duong=${encodeURIComponent(duong)}`);
    const nav = h("nav", { class: "mn-nav", "aria-label": "Đang ở" }, nut(thu(p.goc), di(""), { kieu: "nut-chu" }), phan.map((x, i) => [h("span", { "aria-hidden": "true" }, "/"), nut(x, di(phan.slice(0, i + 1).join("/")), { kieu: "nut-chu" })]));
    if (t.con) return dat(nav, h("div", { class: "tm-ds mn-cac-tep" }, t.con.length ? t.con.map((c) => h("button", { type: "button", class: "tm-dong", onclick: di((duong ? duong + "/" : "") + c.ten) }, bieu(c.thu_muc ? "thu_muc" : "tep", 16), h("span", {}, c.ten))) : h("p", { class: "nho" }, "Thư mục trống.")));
    let moc = t.moc;
    const nutLuu = nut("Lưu", () => luu(), { kieu: "nut-xac-nhan", disabled: true });
    const luu = async () => { nutLuu.disabled = true; const chu = s.o.value; try { moc = (await goi("PUT", `/ma-nguon/${ma}/tep`, { ten: duong, chu, moc })).moc; suaDo = s.o.value !== chu; nutLuu.disabled = !suaDo; bao("Đã lưu " + phan.at(-1)); nap(); } catch (e) { nutLuu.disabled = false; baoLoi(e); } };
    const s = oSua(t.chu, duong, { doi: () => { suaDo = true; nutLuu.disabled = false; }, luu });
    dat(h("div", { class: "hang mn-tep-dau" }, nav, nutLuu), s.el);
  }

  // ---------- cửa sổ lệnh ----------
  function roiLenh() { cuaSo?.(); cuaSo = null; }
  async function veLenh(dat) {
    roiLenh();
    await (napXterm.dang ??= napXterm());
    const o = h("div", { class: "mn-lenh" }), bien = (t) => getComputedStyle(document.documentElement).getPropertyValue(t).trim();
    dat(h("div", { class: "hang mn-doi-dau" }, h("strong", {}, "PowerShell"), h("span", { class: "nho" }, "Đổi trang thì lệnh vẫn chạy tiếp."), nut("Đóng cửa sổ này", () => o_.readyState === 1 && o_.send('{"dong":true}'), { kieu: "nut-chu day" })), o);
    const x = new Terminal({ fontFamily: "Consolas, monospace", fontSize: 14, cursorBlink: true, scrollback: 5000, theme: { background: bien("--code-bg"), foreground: bien("--code-ink"), cursor: bien("--accent"), selectionBackground: bien("--accent2") } }), vua = new FitAddon.FitAddon();
    x.loadAddon(vua); x.open(o);
    const o_ = new WebSocket(`${location.origin.replace("http", "ws")}/api/ma-nguon/${ma}/lenh?bo_nao=${encodeURIComponent(phien.boNao)}`);
    const co = () => { if (o.isConnected && o.clientWidth) { vua.fit(); if (o_.readyState === 1) o_.send(JSON.stringify({ co: [x.rows, x.cols] })); } };
    const canh = new ResizeObserver(co); canh.observe(o);
    o_.onopen = () => { co(); x.focus(); };
    o_.onmessage = (e) => x.write(e.data);
    o_.onclose = (e) => { if (cuaSo === roi) o.append(h("div", { class: "mn-lenh-het" }, h("p", {}, e.code === 4000 ? "Cửa sổ lệnh đã đóng." : "Chưa nối được cửa sổ lệnh. Nó chỉ mở được trên chính máy đang chạy Zero."), nut("Mở lại", veTab))); };
    x.onData((go) => o_.readyState === 1 && o_.send(JSON.stringify({ go })));
    const roi = () => { canh.disconnect(); o_.close(); x.dispose(); };
    cuaSo = roi;
  }

  oTab.append(...TAB.map(([m, ten]) => h("button", { type: "button", role: "tab", "data-tab": m, class: m === "chat" ? "chi-hep" : null, onclick: () => chuyen(m) }, ten)));
  dang = { ma, goc, lamMoi, roi: roiLenh, xemMoc: (so) => { tu = so; tab === "doi" ? veTab() : chuyen("doi"); }, hoiVe, daVe: (tin) => p.da_ve[tin] };
  veDau(); veTab();
  khung.mo(ma);
}

const soDong = (t) => t.cong == null ? h("span", { class: "nho" }, "không phải chữ") : h("span", { class: "mn-so" }, h("span", { class: "cong" }, `+${t.cong}`), " ", h("span", { class: "tru" }, `-${t.tru}`));

function napXterm() {
  document.head.append(h("link", { rel: "stylesheet", href: "/web/js/ngoai/xterm-5.5.0.css" }));
  const nap = (src) => new Promise((duoc, hong) => document.head.append(h("script", { src, onload: duoc, onerror: () => hong({ loi: "Không nạp được cửa sổ lệnh." }) })));
  return nap("/web/js/ngoai/xterm-5.5.0.min.js").then(() => nap("/web/js/ngoai/xterm-addon-fit-0.10.0.min.js"));
}

// Dưới câu trả lời trong phiên code: lượt này đổi tệp nào, xem, trả về.
export const duoiTin = (tin) => {
  const d = tin.mang?.ma_nguon;
  if (!d) return null;
  const daVe = dang?.daVe(tin.ma);
  return h("div", { class: "mn-duoi" + (daVe ? " da-ve" : "") }, h("div", { class: "hang" }, h("strong", {}, `Đã đổi ${d.tong} tệp`), daVe && h("span", { class: "nho" }, `Đã trả về lúc ${ngayGio(daVe)}`), dang && !daVe && [nut("Xem từng dòng", () => dang?.xemMoc(d.moc), { kieu: "nut-chu" }), nut("Trả về trước lượt này", () => dang?.hoiVe(d.moc), { kieu: "nut-chu" })]),
    h("ul", {}, d.tep.slice(0, 6).map((t) => h("li", {}, h("span", { class: "mn-duong" }, t.tep), soDong(t))), d.tong > 6 && h("li", { class: "nho" }, `và ${d.tong - 6} tệp nữa`)));
};

export const trang = [{ ta: "Nhờ Zero viết và sửa mã trong thư mục của một dự án. Việc hằng ngày thì dùng Trò chuyện.", ma: "code", ten: "Code", bt: "ma_nguon", nhom: "nang", thu: 3, rong: true, chiChu: true, cach: ["Bấm Phiên mới, chọn một thư mục mã rồi nói việc cần làm.", "Zero sửa tệp ngay trong đó và giữ mốc trước mỗi lượt.", "Chưa ưng thì trả các tệp về mốc trước."], ve: trangCode }];
