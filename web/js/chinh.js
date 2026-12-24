// Khởi động: hỏi máy chủ mình là ai, dựng khung, đổi trang theo địa chỉ.
import { h, bieu, nut, nutHinh, khoiLoi, bao } from "./dom.js";
import { lay, phien } from "./goi.js";
import { moCua } from "./cua.js";
import { taoDsHoiThoai } from "./ds-hoi-thoai.js";
import { taoKhungChat } from "./khung-chat.js";
import { trangUngDung } from "./ung-dung.js";
import { trangViec } from "./viec.js";
import { taoChuong } from "./chuong.js";
import { trangBaiHoc } from "./bai-hoc.js";
import { trangCaiDat, trangNguoi, trangModel, dangXuat } from "./cai-dat.js";
import { gop, napMang } from "./mang.js";
import { timNhanh } from "./tim-nhanh.js";

const CO_SAN = [{ ma: "viec", ten: "Việc", tenThe: "Mọi việc", ta: "Việc Zero làm thay anh chị: làm ngay, tới giờ, lặp lại, hay khi có chuyện xảy ra.", bt: "viec", nhom: "lam", thu: 10, taCaCon: true, ve: trangViec }, { ma: "ung-dung", ten: "Ứng dụng", tenThe: "Mọi ứng dụng", ta: "Nối lịch, email, phần mềm bán hàng, bảng tính. Nối xong, hỏi câu sau là Zero dùng được.", bt: "ung_dung", nhom: "may", thu: 10, ve: trangUngDung },
  { ma: "bai-hoc", ten: "Bài học", ta: "Điều Zero rút ra khi anh chị sửa câu trả lời. Điều về anh chị thì nằm ở Trí nhớ.", bt: "bai_hoc", trong: "tri-nho", thu: 10, ve: trangBaiHoc }, { ma: "cai-dat", ten: "Cài đặt", tenThe: "Chung", ta: "Màu sắc, cỡ chữ, linh vật và cách Zero báo tin. Thứ khác nằm ở các thẻ bên trên.", bt: "cai_dat", nhom: "may", thu: 99, taCaCon: true, ve: trangCaiDat },
  { ma: "nguoi", ten: "Người dùng, đăng nhập", tenThe: "Người dùng", ta: "Ai được vào Zero này, mật khẩu của anh chị, và những máy đang đăng nhập.", tu: "tài khoản thành viên mật khẩu", bt: "cai_dat", trong: "cai-dat", thu: 1, taCaCon: true, ve: trangNguoi },
  { ma: "model", ten: "Model, giọng nói", tenThe: "Model", ta: "Bộ máy Zero dùng để nghĩ và để nói. Đổi lúc nào cũng được, trí nhớ và tệp giữ nguyên.", bt: "cai_dat", trong: "cai-dat", thu: 2, taCaCon: true, ve: trangModel }];
const HAY = ["tro-chuyen", "cua-toi", "khach", "viec"]; // bốn trang đứng yên một chỗ trong ngăn kéo điện thoại
let NGOAI = "tep"; // ô thứ năm: trang ngoài bốn trang đó, mở gần nhất
const NHOM = [["lam", "Làm việc"], ["nao", "Bộ não"], ["may", "Hệ thống"]];
let TRANG = [], MUC = []; // TRANG: mọi trang mở được. MUC: các mục trên thanh bên, trang có `trong` thì nằm ở thẻ đầu trang mẹ
const xepTrang = () => { // các nhóm theo thứ tự cố định, trong nhóm theo số thứ tự của từng trang
  const ds = [...CO_SAN, ...gop.trang].filter((t) => !t.chiChu || phien.toi.nguoi.la_chu).sort((a, b) => (a.thu ?? 50) - (b.thu ?? 50)), la = (t) => !ds.some((m) => m.ma === t.trong);
  MUC = [{ ma: "tro-chuyen", ten: "Trò chuyện", bt: "chat" }, ...NHOM.flatMap(([n]) => ds.filter((t) => !t.an && la(t) && (t.nhom || "lam") === n))];
  TRANG = [...MUC.flatMap((m) => [m, ...ds.filter((t) => !t.an && t.trong === m.ma)]), ...ds.filter((t) => t.an)];
};
// Địa chỉ không mở được thì nói vì sao, không lẳng lặng đưa về màn chào
const khongVao = (ma) => {
  const co = [...CO_SAN, ...gop.trang].find((t) => t.ma === ma);
  return { ma, ten: co?.ten || "Không có trang này", ve: (goc) => goc.append(h("div", { class: "trong" }, h("h2", {}, co ? `Trang ${co.ten} chỉ Chủ mở được` : "Không có trang này"),
    h("p", {}, co ? "Tài khoản của anh chị vẫn dùng đủ phần Trò chuyện, tệp và việc của mình. Cần xem trang này thì nhờ Chủ." : "Địa chỉ có thể đã đổi hoặc gõ thiếu."), h("a", { class: "nut", href: "#/tro-chuyen" }, "Về Trò chuyện"))) };
};
const meCua = (t) => MUC.find((m) => m.ma === t.trong) || t;
const goc = document.getElementById("goc");
const hienCua = (lanDau) => { document.querySelectorAll("dialog").forEach((d) => d.close()); goc.replaceChildren(moCua(lanDau, vao)); };

// Đợi phông chữ về rồi mới dựng trang: dựng bằng phông của máy trước thì lúc đổi phông mọi hàng xê dịch. Chậm quá thì thôi đợi
const chuVe = Promise.all([400, 500, 600].map((d) => document.fonts.load(`${d} 16px "Be Vietnam Pro"`, "aạưđ"))).catch(() => {});

async function vao(toi) {
  phien.toi = toi;
  if (localStorage.getItem("zero.lv_mep") === null) document.documentElement.classList.add("lv-phai", "lv-co"); // máy mới: chừa sẵn dải cho linh vật ở chỗ mặc định, những lần sau tong.js chừa
  await Promise.all([napMang(), Promise.race([chuVe, new Promise((r) => setTimeout(r, 800))])]);
  xepTrang();
  const cu = localStorage.getItem("zero.bo_nao");
  phien.boNao = String((toi.bo_nao.find((b) => String(b.ma) === cu) || toi.bo_nao[0])?.ma ?? "");
  phien.hetPhien = () => { boNghe.abort(); phien.toi = null; hienCua(false); };
  dungKhung();
}

let boNghe = new AbortController();
function dungKhung() {
  boNghe.abort(); boNghe = new AbortController(); // đăng nhập lại thì khung cũ thôi nghe địa chỉ
  const tieuDe = h("h1", { class: "tieu-de" }), trang = h("main", { class: "trang", id: "trang" });
  const di = (ma) => { const d = "#/tro-chuyen" + (ma ? "/" + encodeURIComponent(ma) : ""); if (location.hash === d) doiTrang(); else location.hash = d; dongNgan(); };
  const ds = taoDsHoiThoai(di, (ten) => { tieuDe.textContent = ten; });
  const chat = taoKhungChat(ds, (ma) => { history.replaceState(null, "", "#/tro-chuyen/" + encodeURIComponent(ma)); ds.chon(ma); });

  const muc = MUC.map(({ ma, ten, bt }) => h("a", { class: "muc", href: "#/" + ma, title: ten }, bieu(bt, 19), h("span", {}, ten)));
  const cacMuc = h("div", { class: "cac-muc" }, muc[0], NHOM.map(([n, ten]) => { const ds = muc.filter((_, i) => i && (MUC[i].nhom || "lam") === n); return ds.length && h("div", { class: "nhom-muc" + (n === "may" ? " cuoi" : "") }, n === "nao" ? h("a", { class: "nhom-ten", href: "#/bo-nao", title: "Xem, tạo, đổi các bộ não" }, ten, bieu("mui_ten", 12)) : h("p", { class: "nhom-ten" }, ten), ds); }));
  // Ngăn kéo ở điện thoại là để đổi cuộc trò chuyện: các trang gọn thành một hàng, trang đang mở luôn có trong hàng, "Trang khác" bung đủ lưới
  const bungMuc = (co) => { cacMuc.classList.toggle("het", co); nutHet.setAttribute("aria-expanded", String(co)); nutHet.replaceChildren(bieu(co ? "mui_len" : "luoi", 19), h("span", {}, co ? "Thu gọn" : "Trang khác")); };
  const nutHet = h("button", { type: "button", class: "muc muc-het", "aria-expanded": "false", onclick: () => bungMuc(!cacMuc.classList.contains("het")) });
  cacMuc.append(nutHet); bungMuc(false);
  const thu = () => { const t = document.body.classList.toggle("thu-ben"); localStorage.setItem("zero.thu_ben", t ? "1" : ""); };
  document.body.classList.toggle("thu-ben", !!localStorage.getItem("zero.thu_ben"));
  // Điện thoại: thanh trên không đủ chỗ nên ai đang dùng, ô đổi bộ não, tông và Đăng xuất nằm ở chân ngăn kéo; tên bộ não đang mở thì luôn hiện dưới tên trang
  const { nguoi } = phien.toi, tenNao = h("p", { class: "ten-nao" }), oNao = h("div", { class: "o-nao" }), tongNho = nutHinh("sang", "Đổi tông sáng, tối", () => tong.click());
  const chan = h("div", { class: "chan-ngan" }, h("div", { class: "chan-ai" }, h("strong", {}, nguoi.ten), oNao), tongNho, nut("Đăng xuất", dangXuat, { bt: "ra", kieu: "nut-chu", title: "Đăng xuất" }));
  const ngan = h("div", { class: "ngan", id: "ngan", onclick: (e) => { if (e.target.closest("a")) dongNgan(); } }, h("nav", { class: "ben", "aria-label": "Các trang" }, h("div", { class: "hieu" }, "ZERO"),
    h("button", { type: "button", class: "muc muc-tim", title: "Tìm trang, cuộc trò chuyện, tệp, lệnh (Ctrl K)", onclick: () => { dongNgan(); moTim(); } }, bieu("tim", 19), h("span", {}, "Tìm"), h("kbd", {}, "Ctrl K")), cacMuc, nutHinh("thu_cot", "Thu gọn hoặc mở thanh bên", thu, { class: "nut-thu" })), ds.el, chan);
  const nutNgan = nutHinh("thuc_don", "Mở danh sách", () => dongNgan(false), { class: "chi-nho", "aria-expanded": "false", "aria-controls": "ngan" });
  const nho = matchMedia("(max-width: 860px)");
  // Mục nào trên thanh bên có thứ mới thì nút mở ngăn kéo mang chấm: ở điện thoại thanh bên nằm khuất
  const coMoi = () => { const ds = muc.filter((m) => m.dataset.moi != null).map((m) => m.title), nhan = ["Mở danh sách", ...ds].join(", "); nutNgan.classList.toggle("co-moi", ds.length > 0); if (nutNgan.title !== nhan) { nutNgan.title = nhan; nutNgan.setAttribute("aria-label", nhan); } };
  new MutationObserver(coMoi).observe(cacMuc, { subtree: true, attributes: true, attributeFilter: ["data-moi", "title"] });
  function dongNgan(dong = true) {
    if (!nho.matches && !dong) return;
    document.body.classList.toggle("mo-ngan", !dong);
    nutNgan.setAttribute("aria-expanded", String(!dong));
    ngan.inert = nho.matches && dong;
    if (!dong) bungMuc(false);
    if (!dong) ngan.querySelector("[aria-current]")?.focus();
  }
  nho.addEventListener("change", () => dongNgan(), { signal: boNghe.signal });
  document.addEventListener("keydown", (e) => { if (e.key === "Escape" && document.body.classList.contains("mo-ngan")) { dongNgan(); nutNgan.focus(); } }, { signal: boNghe.signal });

  const moTim = () => timNhanh(TRANG.filter((t) => !t.an), chat.soan, { cuocMoi: () => di(null), doiTong: () => tong.click(), dangXuat, doiNao: (b) => phien.doiNao(b) });
  document.addEventListener("keydown", (e) => { if ((e.ctrlKey || e.metaKey) && !e.shiftKey && !e.altKey && e.code === "KeyK") { e.preventDefault(); moTim(); } }, { signal: boNghe.signal });

  const veNao = () => {
    const ds = phien.toi.bo_nao, tenDang = ds.find((b) => String(b.ma) === phien.boNao)?.ten;
    tenNao.textContent = tenNao.title = tenDang;
    oNao.replaceChildren(h("select", { "aria-label": "Bộ não đang mở", title: "Bộ não đang mở: " + tenDang, class: "chon-nao", onchange: (e) => { if (e.target.value) return phien.doiNao(e.target.value); e.target.value = phien.boNao; location.hash = "#/bo-nao"; dongNgan(); } },
      ds.map((b) => h("option", { value: String(b.ma), selected: String(b.ma) === phien.boNao }, b.ten)), h("option", { value: "" }, "Quản lý các bộ não...")));
  };
  veNao();
  // Đổi bộ não không tải lại trang. Chữ đang gõ dở đi theo, tệp đính kèm ở lại vì tệp nằm trong bộ não cũ.
  phien.doiNao = async (moi) => {
    await Promise.all(gop.roiNao.map((f) => f())); // lưu nốt vào bộ não cũ: từ dòng `phien.boNao = moi` mọi lời gọi là của bộ não mới
    if (document.body.classList.contains("o-chat")) {
      const cu = `zero.nhap.${phien.boNao}.${chat.ma || "moi"}`, den = `zero.nhap.${moi}.moi`, n = JSON.parse(localStorage.getItem(cu) || "{}");
      if (n.chu && localStorage.getItem(den)) bao("Chữ đang gõ còn nguyên ở bộ não " + phien.toi.bo_nao.find((b) => b.ma === phien.boNao)?.ten + ".");
      else if (n.chu) {
        localStorage.setItem(den, JSON.stringify({ chu: n.chu, tep: [] }));
        n.tep?.length ? localStorage.setItem(cu, JSON.stringify({ chu: "", tep: n.tep })) : localStorage.removeItem(cu);
      }
      history.replaceState(null, "", "#/tro-chuyen");
    }
    chat.thoat();
    phien.boNao = moi;
    localStorage.setItem("zero.bo_nao", moi);
    dungKhung();
  };
  phien.napNao = (ds) => { phien.toi.bo_nao = ds; ds.some((b) => b.ma === phien.boNao) ? veNao() : phien.doiNao(ds[0].ma); };
  const tong = nutHinh("sang", "Đổi tông sáng, tối", () => { window.datTong(document.documentElement.dataset.theme === "light" ? "toi" : "sang"); }, { class: "chi-to" });
  const veTong = () => {
    for (const n of [tong, tongNho]) n.replaceChildren(bieu(document.documentElement.dataset.theme === "light" ? "toi" : "sang"));
    const o = document.querySelector(`[name=tong][value=${localStorage.getItem("zero.tong") || "toi"}]`);
    if (o) o.checked = true;
  };
  addEventListener("tong", veTong, { signal: boNghe.signal }); veTong();
  const dauPhai = h("div", { class: "dau-phai" }, nutHinh("them", "Cuộc mới", () => di(null), { class: "chi-nho" }), taoChuong(chat, () => document.body.classList.contains("o-chat"), ds.lamMoi, boNghe.signal), tong, h("span", { class: "dau-ten" }, nguoi.ten), nutHinh("ra", "Đăng xuất", dangXuat, { class: "chi-to" }), h("span", { class: "cho-lv" }));
  const dau = h("header", { class: "dau" }, nutNgan, h("div", { class: "ten-trang" }, tieuDe, tenNao), dauPhai);
  const datNao = () => (nho.matches ? chan.firstChild.append(oNao) : dauPhai.querySelector(".chuong").before(oNao)); // một ô chọn, hai chỗ đứng. Dòng việc đứng trước nó nên hiện ra muộn cũng không đẩy nó sang bên
  nho.addEventListener("change", datNao, { signal: boNghe.signal }); datNao();
  goc.replaceChildren(h("a", { class: "bo-qua", href: "#trang", onclick: (e) => { e.preventDefault(); trang.querySelector("textarea,input,button,a")?.focus(); } }, "Tới nội dung chính"), ngan, h("div", { class: "man-che", onclick: () => dongNgan() }), h("div", { class: "than" }, dau, trang));

  let maTruoc;
  function doiTrang() {
    const [, ma_, con, tin] = location.hash.split("/"), ma = ma_ || "tro-chuyen"; // "#/" trơ cũng là Trò chuyện
    if (ma !== maTruoc) document.querySelectorAll("dialog[open]:not(.tim-nhanh)").forEach((d) => d.close()); // sang trang khác thì hộp thoại của trang cũ không được che trang mới. Trừ ô tìm nhanh: Ctrl K bấm ngay sau một cú đổi trang thì ô tìm mở trước khi tới dòng này, đóng nó là chữ đang gõ rơi vào ô soạn
    maTruoc = ma;
    const t = TRANG.find((x) => x.ma === ma) || khongVao(ma), laChat = t === TRANG[0], me = meCua(t), the = TRANG.filter((x) => !x.an && meCua(x) === me);
    muc.forEach((m, i) => (MUC[i] === me ? m.setAttribute("aria-current", "page") : m.removeAttribute("aria-current")));
    if (MUC.includes(me) && !HAY.includes(me.ma)) NGOAI = me.ma;
    muc.forEach((m, i) => { m.classList.toggle("it", ![...HAY, NGOAI].includes(MUC[i].ma)); m.classList.toggle("nam", MUC[i].ma === NGOAI); });
    document.body.classList.toggle("o-chat", laChat);
    tieuDe.textContent = me.ten;
    const ht = laChat && con ? decodeURIComponent(con) : null;
    ds.chon(laChat ? ht : null);
    if (laChat) { if (chat.el.parentNode !== trang || ht === null || chat.ma !== ht || tin) {
      trang.replaceChildren(chat.el); chat.mo(ht, { tin });
      if (tin) history.replaceState(null, "", "#/tro-chuyen/" + con); // bấm lại đúng dòng đó ở chuông vẫn mở được
    } } else {
      const khung = h("div", { class: "trang-cuon" }, t.ta && (!con || t.taCaCon) && !t.tuThe && h("p", { class: "trang-ta" }, t.ta), h("div", { class: "trang-cot" }));
      trang.replaceChildren(...(the.length > 1 && !me.tuThe ? [h("nav", { class: "the-trang", "aria-label": "Các phần của " + me.ten }, the.map((x) => h("a", { href: "#/" + x.ma, "aria-current": x === t ? "page" : null }, x.tenThe || x.ten)))] : []), khung); trang.querySelector(".the-trang [aria-current]")?.scrollIntoView({ inline: "nearest" });
      const hang = trang.querySelector(".the-trang"), conThe = () => hang.classList.toggle("con", hang.scrollLeft + hang.clientWidth < hang.scrollWidth - 4); if (hang) { hang.onscroll = conThe; new ResizeObserver(conThe).observe(hang); } // còn thẻ khuất bên phải thì mờ dần ở mép
      t.ve(khung.lastChild, con);
    }
  }
  addEventListener("hashchange", doiTrang, { signal: boNghe.signal });
  dongNgan(); doiTrang(); ds.lamMoi();
}

async function mo() {
  try {
    const toi = await lay("/toi");
    toi.lan_dau ? hienCua(true) : await vao(toi);
  } catch (e) { e.ma === 401 ? hienCua(false) : goc.replaceChildren(h("main", { class: "cua" }, h("div", { class: "hop-cua" }, h("div", { class: "hieu" }, "ZERO"), khoiLoi(e, mo)))); }
}
mo();
