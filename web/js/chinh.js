// Khởi động: hỏi máy chủ mình là ai, dựng khung, đổi trang theo địa chỉ.
import { h, bieu, nut, nutHinh, nutI, khoiLoi, bao, datTieuDe } from "./dom.js";
import { lay, phien } from "./goi.js";
import { moCua } from "./cua.js";
import { taoDsHoiThoai } from "./ds-hoi-thoai.js";
import { taoKhungChat } from "./khung-chat.js";
import { trangUngDung } from "./ung-dung.js";
import { trangViec } from "./viec.js";
import { taoChuong } from "./chuong.js";
import { trangBaiHoc } from "./bai-hoc.js";
import { trangCaiDat, trangNguoi, trangKhoi, dangXuat } from "./cai-dat.js";
import { gop, napMang } from "./mang.js";
import { timNhanh } from "./tim-nhanh.js";

const CO_SAN = [
  { ma: "viec", ten: "Việc", tenThe: "Mọi việc", ta: "Việc Zero làm thay anh chị: làm ngay, tới giờ, lặp lại, hay khi có chuyện xảy ra.", cach: ["Bấm Giao việc, gõ việc cần làm. Zero làm nền, xong báo ở chuông. Câu có giờ như \"7 giờ tối mỗi ngày\" thì Zero mời đặt lịch.", "Muốn có giờ thì bấm Đặt theo giờ: một lần, mỗi ngày, mỗi tuần.", "Nhắc một câu cũng được, như \"15 phút nữa nhắc tôi gọi lại cho kho\"."], bt: "viec", nhom: "lam", thu: 1, taCaCon: true, ve: trangViec },
  { ma: "ung-dung", ten: "Ứng dụng", tenThe: "Mọi ứng dụng", ta: "Nối lịch, email, phần mềm bán hàng, bảng tính. Nối xong, hỏi câu sau là Zero dùng được.", tu: "kết nối tài khoản ngoài liên kết", taCaCon: true, bt: "ung_dung", nhom: "nang", thu: 2, ve: trangUngDung },
  { ma: "bai-hoc", ten: "Bài học", ta: "Điều Zero rút ra khi anh chị sửa câu trả lời. Điều về anh chị thì ở Trí nhớ, cách làm sẵn cho việc lặp lại thì ở Kỹ năng.", cach: ["Khi Zero trả lời chưa đúng, bấm Chưa đúng ngay dưới câu đó.", "Viết thế nào mới đúng, ví dụ: Giá phải viết 1.250.000đ.", "Zero trả lời lại và nhớ cho lần sau. Nói thẳng trong chat cũng được."], bt: "bai_hoc", trong: "tri-nho", thu: 10, ve: trangBaiHoc },
  { ma: "model", ten: "Model, chi phí", tenThe: "Chọn model", tu: "tiền tốn claude chatgpt trí tuệ", ta: "Bộ máy Zero dùng để nghĩ. Đổi lúc nào cũng được, trí nhớ và tệp giữ nguyên.", bt: "model", nhom: "may", thu: 1, taCaCon: true, chiChu: true, ve: trangKhoi("model") },
  { ma: "cai-dat", ten: "Cài đặt", tenThe: "Chung", ta: "Màu sắc, cỡ chữ, linh vật và cách Zero báo tin.", bt: "cai_dat", nhom: "may", thu: 3, taCaCon: true, ve: trangCaiDat },
  { ma: "giong-noi", ten: "Giọng nói", ta: "Giọng Zero dùng để đọc và để nghe anh chị nói.", bt: "mic", trong: "cai-dat", thu: 10, taCaCon: true, ve: trangKhoi("giong-noi") },
  { ma: "cap-nhat", ten: "Cập nhật", ta: "Xem Zero có bản mới không, kiểm trước rồi mới chuyển. Dữ liệu giữ nguyên.", tu: "phiên bản mới nâng cấp", bt: "thu_lai", trong: "cai-dat", thu: 40, taCaCon: true, chiChu: true, ve: trangKhoi("cap-nhat") },
  { ma: "nguoi", ten: "Tài khoản", tenThe: "Người dùng", ta: "Ai được vào Zero này, mật khẩu của anh chị, và những máy đang đăng nhập.", tu: "người dùng đăng nhập thành viên mật khẩu", bt: "tai_khoan", nhom: "may", thu: 4, taCaCon: true, ve: trangNguoi }];
const HAY = ["tro-chuyen", "cua-toi", "khach", "viec"]; // bốn trang đứng yên một chỗ trong ngăn kéo điện thoại
let NGOAI = "tep"; // ô thứ năm: trang ngoài bốn trang đó, mở gần nhất
const NHOM = [["lam", "Làm việc", "lam_viec"], ["nao", "Bộ não", "bo_nao"], ["nang", "Năng lực", "nang_luc"], ["may", "Hệ thống", "he_thong"]];
let TRANG = [], MUC = []; // TRANG: mọi trang mở được. MUC: các mục trên thanh bên, trang có `trong` thì nằm ở thẻ đầu trang mẹ
const khai = (ma) => [...CO_SAN, ...gop.trang].find((t) => t.ma === ma), nhomCua = (t) => t.nhom || khai(t.trong)?.nhom || "lam"; // người ít quyền không có trang mẹ thì thẻ con lên thanh bên, đúng nhóm của mẹ
const xepTrang = () => { // các nhóm theo thứ tự cố định, trong nhóm theo số thứ tự của từng trang
  const ds = [...CO_SAN, ...gop.trang].filter((t) => !t.chiChu || phien.toi.nguoi.la_chu).sort((a, b) => (a.thu ?? 50) - (b.thu ?? 50)), la = (t) => !ds.some((m) => m.ma === t.trong);
  MUC = [{ ma: "tro-chuyen", ten: "Trò chuyện", bt: "chat" }, ...NHOM.flatMap(([n]) => ds.filter((t) => !t.an && la(t) && nhomCua(t) === n))];
  TRANG = [...MUC.flatMap((m) => [m, ...ds.filter((t) => !t.an && t.trong === m.ma)]), ...ds.filter((t) => t.an)];
};
// Địa chỉ không mở được thì nói vì sao, không lẳng lặng đưa về màn chào
const khongVao = (ma) => {
  const co = khai(ma);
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
  const ds = taoDsHoiThoai(di, (ten) => { tieuDe.textContent = ten; datTieuDe({ muc: ten }); });
  const chat = taoKhungChat(ds, (ma) => { history.replaceState(null, "", "#/tro-chuyen/" + encodeURIComponent(ma)); ds.chon(ma); });

  const muc = MUC.map(({ ma, ten, bt }) => h("a", { class: "muc", href: "#/" + ma, title: ten }, bieu(bt, 19), h("span", {}, ten)));
  // Bốn nhóm, mỗi lúc một nhóm mở. Nhóm đang gập mà có trang đang mở hay có thứ mới thì tên nhóm mang dấu đó
  const nhom = NHOM.map(([ma, ten, bt]) => {
    const ds = muc.filter((_, i) => i && nhomCua(MUC[i]) === ma), nutNhom = h("button", { type: "button", class: "nhom-ten", title: ten, "aria-controls": "nhom-" + ma, onclick: () => moNhom(el.classList.contains("mo") ? "" : ma, true) }, bieu(bt, 19), h("span", {}, ten), bieu("mui_ten", 14));
    const el = h("div", { class: "nhom-muc" + (ma === "may" ? " cuoi" : "") }, nutNhom, h("div", { class: "nhom-ds", id: "nhom-" + ma }, ds));
    return { ma, el, nutNhom, ds };
  }).filter((n) => n.ds.length);
  // bam: người ta vừa bấm tên nhóm, khi đó các dòng mới hiện dần ra; đổi trang thì mở ngay
  function moNhom(ma, bam = false) {
    localStorage.setItem("zero.nhom", ma);
    for (const n of nhom) { n.el.classList.toggle("mo", n.ma === ma); n.el.classList.toggle("vua-mo", bam && n.ma === ma); n.nutNhom.setAttribute("aria-expanded", String(n.ma === ma)); }
  }
  moNhom(localStorage.getItem("zero.nhom") ?? "lam");
  const cacMuc = h("div", { class: "cac-muc" }, muc[0], nhom.map((n) => n.el));
  HAY.forEach((ma, i) => cacMuc.querySelector(`[href="#/${ma}"]`)?.style.setProperty("--o", i));
  // Ngăn kéo ở điện thoại là để đổi cuộc trò chuyện: các trang gọn thành một hàng, trang đang mở luôn có trong hàng, "Trang khác" bung đủ bốn nhóm
  const bungMuc = (co) => { cacMuc.classList.toggle("het", co); nutHet.setAttribute("aria-expanded", String(co)); nutHet.replaceChildren(bieu(co ? "mui_len" : "luoi", 19), h("span", {}, co ? "Thu gọn" : "Trang khác")); };
  const nutHet = h("button", { type: "button", class: "muc muc-het", "aria-expanded": "false", onclick: () => bungMuc(!cacMuc.classList.contains("het")) });
  cacMuc.append(nutHet); bungMuc(false);
  const thu = () => { const t = document.body.classList.toggle("thu-ben"); localStorage.setItem("zero.thu_ben", t ? "1" : ""); };
  document.body.classList.toggle("thu-ben", !!localStorage.getItem("zero.thu_ben"));
  // Điện thoại: thanh trên không đủ chỗ nên ai đang dùng, ô đổi bộ não, tông và Đăng xuất nằm ở chân ngăn kéo; tên bộ não đang mở thì luôn hiện dưới tên trang
  const { nguoi } = phien.toi, tenNao = h("p", { class: "ten-nao" }), oNao = h("div", { class: "o-nao" }), tongNho = nutHinh("sang", "Đổi tông sáng, tối", () => tong.click());
  const chan = h("div", { class: "chan-ngan" }, h("div", { class: "chan-ai" }, h("strong", {}, nguoi.ten), oNao), tongNho, nut("Đăng xuất", dangXuat, { bt: "ra", kieu: "nut-chu", title: "Đăng xuất" }));
  const ngan = h("div", { class: "ngan", id: "ngan", onclick: (e) => { if (e.target.closest("a")?.hash === location.hash) dongNgan(); } }, h("nav", { class: "ben", "aria-label": "Các trang" }, h("div", { class: "hieu" }, "ZERO"),
    h("button", { type: "button", class: "muc muc-tim", title: "Tìm trang, cuộc trò chuyện, tệp, lệnh (Ctrl K)", onclick: () => { dongNgan(); moTim(); } }, bieu("tim", 19), h("span", {}, "Tìm"), h("kbd", {}, "Ctrl K")), cacMuc, nutHinh("thu_cot", "Thu gọn hoặc mở thanh bên", thu, { class: "nut-thu" })), ds.el, chan);
  const nutNgan = nutHinh("thuc_don", "Mở danh sách", () => dongNgan(false), { class: "chi-nho", "aria-expanded": "false", "aria-controls": "ngan" });
  const nho = matchMedia("(max-width: 860px)");
  // Mục nào trên thanh bên có thứ mới thì nút mở ngăn kéo mang chấm: ở điện thoại thanh bên nằm khuất
  const coMoi = () => {
    for (const { nutNhom, ds } of nhom) { const co = ds.filter((m) => m.dataset.moi != null), so = co.length ? String(co.reduce((t, m) => t + (+m.dataset.moi || 0), 0) || "") : null; if (so === null) nutNhom.removeAttribute("data-moi"); else if (nutNhom.dataset.moi !== so) nutNhom.dataset.moi = so; }
    const ds = muc.filter((m) => m.dataset.moi != null).map((m) => m.title), nhan = ["Mở danh sách", ...ds].join(", "); nutNgan.classList.toggle("co-moi", ds.length > 0); if (nutNgan.title !== nhan) { nutNgan.title = nhan; nutNgan.setAttribute("aria-label", nhan); }
  };
  new MutationObserver(coMoi).observe(cacMuc, { subtree: true, attributes: true, attributeFilter: ["data-moi", "title"] });
  // Ngăn kéo mở ra là thêm một bước vào lịch sử ({ ngan }): bấm lùi thì chỉ đóng nó. Đóng cách khác, hay lùi từ trang sau về trúng bước đó, thì tự bỏ qua. Bấm một trang trong ngăn kéo thì để lúc đổi trang mới đóng, lùi ngay ở đây là lùi mất trang vừa bấm
  let dangLui = false;
  function dongNgan(dong = true) {
    if (!nho.matches && !dong) return;
    document.body.classList.toggle("mo-ngan", !dong);
    if (!dong && !history.state?.ngan) history.pushState({ ngan: 1 }, ""); else if (dong && history.state?.ngan && !dangLui) { dangLui = true; history.back(); }
    nutNgan.setAttribute("aria-expanded", String(!dong));
    ngan.inert = nho.matches && dong;
    if (!dong) bungMuc(false);
    if (!dong) ngan.querySelector("[aria-current]")?.focus();
  }
  nho.addEventListener("change", () => dongNgan(), { signal: boNghe.signal });
  document.addEventListener("keydown", (e) => { if (e.key === "Escape" && document.body.classList.contains("mo-ngan")) { dongNgan(); nutNgan.focus(); } }, { signal: boNghe.signal });

  const moTim = () => timNhanh(TRANG.filter((t) => !t.an || t.timRa), chat.soan, { ganDay: ds.ganDay, cuocMoi: () => di(null), doiTong: () => tong.click(), dangXuat, doiNao: (b) => phien.doiNao(b) });
  document.addEventListener("keydown", (e) => { if ((e.ctrlKey || e.metaKey) && !e.shiftKey && !e.altKey && e.code === "KeyK") { e.preventDefault(); moTim(); } }, { signal: boNghe.signal });

  const veNao = () => {
    const ds = phien.toi.bo_nao, tenDang = ds.find((b) => String(b.ma) === phien.boNao)?.ten;
    tenNao.textContent = tenNao.title = tenDang;
    oNao.replaceChildren(bieu("bo_nao", 17), h("select", { "aria-label": "Bộ não đang mở", title: "Bộ não đang mở: " + tenDang, class: "chon-nao", onchange: (e) => { if (e.target.value) return phien.doiNao(e.target.value); e.target.value = phien.boNao; location.hash = "#/bo-nao"; dongNgan(); } },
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
  const [dongViec, chuong] = taoChuong(chat, () => document.body.classList.contains("o-chat"), ds.lamMoi, boNghe.signal);
  const choI = h("span", { class: "cho-i" }), dauPhai = h("div", { class: "dau-phai" }, choI, nutHinh("them", "Cuộc mới", () => di(null), { class: "chi-nho" }), chuong, tong, h("span", { class: "dau-ten" }, nguoi.ten), nutHinh("ra", "Đăng xuất", dangXuat, { class: "chi-to" }), h("span", { class: "cho-lv" }));
  const dau = h("header", { class: "dau" }, nutNgan, h("div", { class: "ten-trang" }, tieuDe, tenNao), dongViec, dauPhai);
  const datNao = () => { nho.matches ? chan.firstChild.append(oNao) : nutNgan.after(oNao); for (const n of nhom) n.nutNhom.disabled = nho.matches; }; // một ô chọn, hai chỗ đứng. Ở điện thoại các nhóm bung hết, tên nhóm chỉ là chữ
  nho.addEventListener("change", datNao, { signal: boNghe.signal }); datNao();
  const docTrang = h("p", { class: "an-mat", role: "status" }); // đọc tên trang vừa mở cho người dùng trình đọc màn hình
  goc.replaceChildren(docTrang, h("a", { class: "bo-qua", href: "#trang", onclick: (e) => { e.preventDefault(); trang.querySelector("textarea,input,button,a")?.focus(); } }, "Tới nội dung chính"), ngan, h("div", { class: "man-che", onclick: () => dongNgan() }), h("div", { class: "than" }, dau, trang));

  let maTruoc, meTruoc;
  function doiTrang() {
    const [, ma_, con, tin] = location.hash.replace(/[?&]loc=[^&]*$/, "").split("/"), ma = ma_?.split("?")[0] || "tro-chuyen"; // "#/" trơ cũng là Trò chuyện
    if (ma !== maTruoc) document.querySelectorAll("dialog[open]:not(.tim-nhanh)").forEach((d) => d.close()); // sang trang khác thì hộp thoại của trang cũ không được che trang mới. Trừ ô tìm nhanh: Ctrl K bấm ngay sau một cú đổi trang thì ô tìm mở trước khi tới dòng này, đóng nó là chữ đang gõ rơi vào ô soạn
    maTruoc = ma; dongNgan(); // tới bằng đường nào ngăn kéo cũng không che trang mới
    const t = TRANG.find((x) => x.ma === ma) || khongVao(ma), laChat = t === TRANG[0], me = meCua(t), the = TRANG.filter((x) => !x.an && meCua(x) === me);
    muc.forEach((m, i) => (MUC[i] === me ? m.setAttribute("aria-current", "page") : m.removeAttribute("aria-current")));
    const nha = MUC.indexOf(me) > 0 && nhomCua(me);
    for (const n of nhom) n.nutNhom.classList.toggle("co-trang", n.ma === nha);
    if (nha && me !== meTruoc) moNhom(nha); // trang đang mở luôn nằm trong nhóm mở; cùng một trang thì người ta gập lại được
    meTruoc = me;
    if (MUC.includes(me) && !HAY.includes(me.ma)) NGOAI = me.ma;
    muc.forEach((m, i) => { m.classList.toggle("it", ![...HAY, NGOAI].includes(MUC[i].ma)); m.classList.toggle("nam", MUC[i].ma === NGOAI); });
    document.body.classList.toggle("o-chat", laChat);
    choI.replaceChildren(...(t.ta && (!con || t.taCaCon) && !t.tuThe && !laChat ? [nutI(t.ta, t.cach)] : [])); // một chỗ cho mọi trang, không trang nào phải chừa chỗ
    tieuDe.textContent = me.ten;
    if (docTrang.textContent !== t.ten) docTrang.textContent = t.ten;
    datTieuDe({ trang: t.ten, muc: "" });
    const ht = laChat && con ? decodeURIComponent(con) : null;
    ds.chon(laChat ? ht : null);
    if (laChat) { if (chat.el.parentNode !== trang || ht === null || chat.ma !== ht || tin) {
      trang.replaceChildren(chat.el); chat.mo(ht, { tin });
      if (tin) history.replaceState(null, "", "#/tro-chuyen/" + con); // bấm lại đúng dòng đó ở chuông vẫn mở được
    } } else {
      const cot = h("div", { class: "trang-cot" }), khung = h("div", { class: "trang-cuon" }, cot);
      if (the.length > 1 && !me.tuThe) {
        const hang = h("nav", { "aria-label": "Các phần của " + me.ten }, the.map((x) => h("a", { href: "#/" + x.ma, "aria-current": x === t ? "page" : null }, x.tenThe || x.ten))), conThe = () => hang.classList.toggle("con", hang.scrollLeft + hang.clientWidth < hang.scrollWidth - 4);
        trang.replaceChildren(h("div", { class: "the-trang" }, hang), khung);
        hang.querySelector("[aria-current]")?.scrollIntoView({ inline: "nearest" }); hang.onscroll = conThe; new ResizeObserver(conThe).observe(hang); // còn thẻ khuất bên phải thì mờ dần ở mép
        t.ve(cot, con);
      } else {
        trang.replaceChildren(khung); t.ve(cot, con);
      }
    }
  }
  addEventListener("hashchange", doiTrang, { signal: boNghe.signal });
  addEventListener("popstate", () => { dangLui = false; if (!history.state?.ngan) dongNgan(); }, { signal: boNghe.signal });
  dongNgan(); doiTrang(); ds.lamMoi();
}

async function mo() {
  try {
    const toi = await lay("/toi");
    toi.lan_dau ? hienCua(true) : await vao(toi);
  } catch (e) { e.ma === 401 ? hienCua(false) : goc.replaceChildren(h("main", { class: "cua" }, h("div", { class: "hop-cua" }, h("div", { class: "hieu" }, "ZERO"), khoiLoi(e, mo)))); }
}
mo();
