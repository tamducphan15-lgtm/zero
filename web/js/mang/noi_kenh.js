// Nối một kênh khách nhắn tới: lưới chọn kênh, đăng nhập Facebook rồi chọn Trang, cấp quyền Zalo OA, bảng kiểm, và hướng dẫn cho phần chỉ chủ tiệm làm được ở trang của hãng.
import { h, bieu, nut, khoiLoi, oMatKhau, bieuMau, oNhap, bao, baoLoi, chepChu, hoiXoa, NET } from "../dom.js";
import { goi, lay } from "../goi.js";
import { hinhUngDung } from "../hinh-ung-dung.js";
import { bam } from "./model_cuoc.js";

NET.website = "M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0ZM2 12h20M12 2a15 15 0 0 1 0 20 15 15 0 0 1 0-20Z";
const D = "/khach", NOI_NGAY = ["telegram", "zalo_bot", "web", "zalo"]; // tự nối được, đứng trước. Các nơi còn lại cần tên miền và tài khoản nhà phát triển của hãng

// Địa chỉ web trong lời hướng dẫn thành liên kết mở thẻ mới
const coLienKet = (chu) => chu.split(/((?:[\w-]+\.)+(?:com|me|solutions)(?:\/[\w/-]*)?)/).map((x, i) => (i % 2 ? h("a", { href: "https://" + x, target: "_blank", rel: "noopener noreferrer" }, x) : x));
export const cacBuoc = (ds) => h("ol", { class: "kh-buoc" }, ds.map((x) => h("li", {}, typeof x === "string" ? coLienKet(x) : x)));
export const hinhKenh = (l, co = 40) => (l.hinh ? hinhUngDung({ ten: l.ten, hinh: l.hinh }, co) : h("span", { class: "hinh-ud nk-hinh", "aria-hidden": "true", style: `--co-ud:${co}px` }, bieu("website", Math.round(co / 2))));
const chep = (chu, nhan) => { const b = nut(nhan, () => chepChu(chu, b), { bt: "chep" }); return b; };
const oChep = (ten, chu) => h("div", { class: "nk-chep" }, h("span", { class: "nho" }, ten), h("div", { class: "hang" }, h("code", { class: "dia-chi" }, chu), chep(chu, "Chép")));

// Lưới mọi nơi nối được. di: địa chỉ mở ra khi bấm, hay việc phải làm
export function luoiKenh(loai, di) {
  const the = (l) => {
    const than = [hinhKenh(l), h("span", { class: "nk-than" }, h("span", { class: "ud-ten" }, h("strong", {}, l.ten), l.phut <= 5 && !l.can.includes("tên miền") && h("span", { class: "huy tot" }, "Xong trong 5 phút")), h("span", { class: "nho" }, `${l.de} · ${l.phut} phút · ${l.phi}`), h("span", { class: "nho" }, l.can.length ? "Cần " + l.can.join(", ") : "Không cần gì thêm"))], d = di(l);
    return h("li", {}, typeof d === "string" ? h("a", { class: "nk-the bam-duoc", href: d }, than) : h("button", { type: "button", class: "nk-the bam-duoc", onclick: bam(d) }, than));
  }, luoi = (ds) => h("ul", { class: "nk-luoi" }, ds.map(the)), ngay = NOI_NGAY.map((ma) => loai.find((l) => l.ma === ma)).filter(Boolean), sau = loai.filter((l) => !NOI_NGAY.includes(l.ma));
  return h("div", { class: "khoi" }, luoi(ngay), sau.length > 0 && [h("p", { class: "nho" }, "Các nơi dưới đây cần có tên miền và tài khoản nhà phát triển."), luoi(sau)]);
}

// ---------- bảng kiểm ----------
const DAU = { true: ["xong", "tot", "Được"], false: ["canh_bao", "loi", "Phải sửa"], null: ["hoi", "cho", "Nên xem"] };
// sauKiem(còn mấy điều phải sửa): mỗi lần kiểm xong
export function bangKiem(k, { quan = true, dien, sauKiem } = {}) {
  const el = h("div", { class: "nk-kiem", role: "group", "aria-label": "Kiểm tra kết nối" }, h("p", { class: "nho" }, h("span", { class: "xoay" }), "Đang kiểm tra"));
  const ve = (r) => {
    const hong = r.dong.filter((d) => d.dat === false).length; sauKiem?.(hong);
    const dong = (d) => { const [bt, mau, nghia] = DAU[d.dat]; return h("li", { class: mau }, bieu(bt, 16), h("div", {}, h("span", {}, d.ten, h("span", { class: "an-mat" }, `: ${nghia}`)), d.sua && h("span", { class: "nho" }, coLienKet(d.sua)), d.tu_xa && !d.dat && h("a", { href: "#/tu-xa" }, "Mở Dùng từ xa"), d.o && !d.dat && dien && quan && nut("Điền mã", () => dien(d.o)), d.xac_nhan && !d.dat && quan && nut("Đã tắt rồi", bam(async () => { await goi("PATCH", `${D}/kenh/${k.ma}`, { dat: { [d.xac_nhan]: true } }); await nap(); })))); };
    const on = r.dong.filter((d) => d.dat), con = r.dong.filter((d) => !d.dat).sort((a, b) => (a.dat === null) - (b.dat === null)); // điều phải sửa đứng trước, điều đã ổn thì gập lại
    el.replaceChildren(h("p", { role: "status" }, h("strong", {}, hong ? `Còn ${hong} điều phải sửa.` : con.length ? "Kết nối ổn. Nên xem thêm:" : "Kết nối ổn.")), con.length ? h("ul", {}, con.map(dong)) : "", on.length ? h("details", { class: "cong-cu" }, h("summary", {}, bieu("mui_ten", 16), `${on.length} điều đã ổn`), h("ul", {}, on.map(dong))) : "", h("div", { class: "hang" }, r.sua_giup && quan && nut("Sửa giúp", bam(async () => { ve(await goi("POST", `${D}/kenh/${k.ma}/soat`)); }), { kieu: "nut-xac-nhan" }),
      r.gianh && quan && nut("Chuyển về Zero", () => hoiXoa("Chuyển tin về Zero", "Chương trình đang nhận tin của ứng dụng Meta này sẽ thôi nhận ngay. Bot ở bên đó im hẳn.", "Chuyển về Zero", async () => { ve(await goi("POST", `${D}/kenh/${k.ma}/soat`, { gianh: true })); })), nut("Kiểm tra lại", bam(nap), { bt: "thu_lai" })));
  };
  const nap = async () => { try { ve(await lay(`${D}/kenh/${k.ma}/soat`)); } catch (e) { el.replaceChildren(khoiLoi(e, nap)); } };
  nap();
  return el;
}

// Ô điền mã lấy được sau khi nối, như OA Secret Key
export const formDien = (k, l, xong) => { const o = l.o.find((x) => x.ten === "bi_mat_oa"), i = oMatKhau({ autocomplete: "off", required: true }); return bieuMau([oNhap(o.nhan, i, "Ở developers.zalo.me, mục Webhook của ứng dụng.")], "Lưu", async () => { await goi("PATCH", `${D}/kenh/${k.ma}`, { dien: { bi_mat_oa: i.querySelector("input").value } }); bao("Đã lưu."); await xong(); }); };

// ---------- hướng dẫn: phần chỉ chủ tiệm làm được ----------
const GOI_ZALO_OA = "gói Tăng trưởng, 1,4 triệu sáu tháng hoặc 2,5 triệu một năm"; // đúng câu ở zero/kho_ung_dung.py
const TEN_HD = { meta: "Tạo ứng dụng Meta", zalo: "Khai trên Zalo" };
export function buocHang(hang, x, { ig } = {}) {
  const ve = x?.ve ? oChep("Địa chỉ quay về", x.ve) : h("span", { class: "nho" }, "Bật tên miền ở Dùng từ xa trước, địa chỉ sẽ hiện ở đây."), rt = x?.rieng_tu && oChep("Trang quyền riêng tư", x.rieng_tu);
  if (hang === "zalo") return [
    `Zalo OA của tiệm phải ở ${GOI_ZALO_OA}. Mua ở zalo.solutions/oa/pricing.`, "Mở developers.zalo.me bằng nick quản trị OA. Bấm \"Thêm ứng dụng mới\", rồi bật ứng dụng sang trạng thái hoạt động.",
    "Vào \"Cài đặt\", chép ID ứng dụng và Khoá bí mật vào hai ô dưới đây.", "Vào \"Xác thực domain\", gõ tên miền của Zero, chép tên tệp zalo_verifier vào ô thứ ba. Bấm Lưu ở Zero rồi mới bấm \"Xác thực\" ở Zalo.",
    h("div", { class: "khoi" }, h("span", {}, "Vào \"Official Account\", dán địa chỉ này vào ô Callback Url rồi lưu."), ve)];
  return [
    "Mở developers.facebook.com/apps bằng nick đang quản lý Trang. Lần đầu thì bấm \"Get Started\".", "Bấm \"Create App\", đặt tên tuỳ ý, chọn \"Engage with customers on Messenger from Meta\".",
    "Mở \"Use cases\", thêm \"Manage everything on your Page\", bấm \"Customize\" và \"Add\" ba quyền: pages_read_engagement, pages_read_user_content, pages_manage_engagement. Không cần nhận bình luận thì bỏ qua.",
    ig && "Thêm \"Manage messaging & content on Instagram\" và ba quyền: instagram_basic, instagram_manage_messages, instagram_manage_comments. Trên điện thoại, bật \"Cho phép truy cập vào tin nhắn\" trong Cài đặt của Instagram.",
    h("div", { class: "khoi" }, h("span", {}, "Mở \"Facebook Login for Business\", mục \"Settings\". Dán địa chỉ này vào \"Valid OAuth Redirect URIs\", bấm \"Save changes\"."), ve),
    h("div", { class: "khoi" }, h("span", {}, "Mở \"App settings\", \"Basic\". Dán trang quyền riêng tư vào \"Privacy policy URL\" và \"User data deletion\", bấm lưu. Chép App ID và App secret vào hai ô dưới đây."), rt)].filter(Boolean);
}
const SAU_META = ["Lúc này chỉ người có tên trong ứng dụng nhắn được. Mở \"App Review\", xin quyền pages_messaging.", "Meta duyệt trong vài ngày. Duyệt xong, bấm \"Publish\" ở cột trái là khách nào cũng nhắn được."];
const SAU_ZALO = ["Trên thẻ của kênh, bấm Kiểm tra kết nối để lấy địa chỉ nhận tin.", "Ở developers.zalo.me, mục \"Webhook\", dán địa chỉ đó vào \"Webhook URL\", bấm \"Kiểm tra\" rồi lưu.", "Bật các sự kiện người dùng gửi tin và OA gửi tin.", "Chép OA Secret Key ở cùng trang, dán vào Zero."];

export async function veHuongDan(than, hang) {
  hang = TEN_HD[hang] ? hang : "meta";
  const x = await lay(`${D}/noi/${hang}`).catch(() => null), ds = buocHang(hang, x, { ig: true }), sau = hang === "zalo" ? SAU_ZALO : SAU_META;
  than.append(h("a", { class: "nut-chu cg-ve", href: "#/khach/kenh/" + (hang === "zalo" ? "zalo_oa" : "messenger") }, bieu("mui_ten", 14), "Về chỗ nối"), h("section", { class: "the-kinh khoi" }, h("h1", {}, TEN_HD[hang]), h("p", {}, hang === "zalo" ? "Làm một lần, chừng 20 phút." : "Làm một lần, dùng cho mọi Trang. Chừng 20 phút, không mất tiền."), cacBuoc(ds), h("h2", {}, hang === "zalo" ? "Sau khi cấp quyền" : "Mở cho khách thật"), cacBuoc(sau),
    h("div", {}, chep([TEN_HD[hang], ...[...ds, ...sau].map((b, i) => `${i + 1}. ${typeof b === "string" ? b : b.firstChild.textContent + (b.querySelector("code") ? " " + b.querySelector("code").textContent : "")}`)].join("\n"), "Chép gửi người làm giúp"))));
}

// ---------- nối bằng nút của hãng ----------
// xong(cacKenh): vừa nối được những kênh nào. thoi: nút bỏ ra ngoài, trống là chỗ gọi tự có. tay: khối dán mã, cho người không bấm được nút
export function noiBangNut(l, { xong, thoi, tay }) {
  const hang = l.dang_nhap, el = h("div", { class: "khoi" }), laZalo = hang === "zalo", ig = l.ma === "instagram"; let hen, x, bl = true, igNua = ig, mo = null, suaApp = false, lien = "";
  const D_ = `${D}/noi/${hang}`, phuTay = () => tay && h("details", { class: "cong-cu" }, h("summary", {}, bieu("mui_ten", 16), "Không dùng được nút? Dán mã"), tay());
  const nap = async () => { x = await lay(D_); ve(); };
  const cho = () => { clearTimeout(hen); if (el.isConnected || !el.dataset.da) hen = setTimeout(async () => { try { const moi = await lay(D_); if (moi.trang_thai !== x.trang_thai) { x = moi; ve(); if (x.trang_thai === "xong") return xong([x.kenh]); } } catch { /* lần sau hỏi lại */ } if (el.isConnected && x.trang_thai === "cho") cho(); }, 1500); };
  const batDau = async () => {
    const w = open("about:blank", "_blank"); // mở ngay trong cú bấm, đợi máy chủ rồi mới mở thì trình duyệt chặn
    try { lien = (await goi("POST", D_ + "/mo", laZalo ? {} : { binh_luan: bl, instagram: igNua })).url; if (w) { w.opener = null; w.location = lien; } x.trang_thai = "cho"; x.loi = ""; ve(); } catch (e) { w?.close(); throw e; }
  };
  function veApp() {
    const app = h("input", { type: "text", inputmode: "numeric", autocomplete: "off", required: true, value: x.app }), mat = oMatKhau({ autocomplete: "off", required: !x.co_bi_mat }), xt = h("input", { type: "text", autocomplete: "off", value: x.xac_thuc });
    mo ??= !x.app;
    const hd = h("details", { class: "cong-cu", open: mo, ontoggle: (e) => { mo = e.target.open; } }, h("summary", {}, bieu("mui_ten", 16), laZalo ? "Khai trên Zalo, 5 bước" : "Tạo ứng dụng Meta, làm một lần"), cacBuoc(buocHang(hang, x, { ig })), h("a", { href: "#/khach/huong-dan/" + hang }, "Mở trang hướng dẫn"));
    el.replaceChildren(...[hd, bieuMau([oNhap("App ID", app), oNhap(laZalo ? "Khoá bí mật của ứng dụng" : "App secret", mat, x.co_bi_mat ? "Để trống là giữ mã đang có." : ""), laZalo && oNhap("Tên tệp xác thực tên miền", xt, "Dạng zalo_verifier....html")].filter(Boolean), "Lưu và tiếp", async () => { await goi("PUT", D_, { app: app.value, bi_mat_app: mat.querySelector("input").value, ...(laZalo ? { xac_thuc: xt.value } : {}) }); mo = false; suaApp = false; await nap(); }, thoi && nut("Thôi", thoi)), phuTay()].filter(Boolean));
  }
  function veNut() {
    const oBl = h("input", { type: "checkbox", checked: bl, onchange: () => { bl = oBl.checked; } }), oIg = h("input", { type: "checkbox", checked: igNua, onchange: () => { igNua = oIg.checked; } }), dang = x.trang_thai === "cho";
    el.replaceChildren(...[x.loi && khoiLoi({ loi: x.loi }), x.tam && h("p", { class: "con-nghi" }, bieu("canh_bao", 16), h("span", {}, "Đang dùng địa chỉ tạm, tắt Zero là đổi. Nên bật tên miền riêng ở ", h("a", { href: "#/tu-xa" }, "Dùng từ xa"), ".")),
      !laZalo && !ig && h("label", { class: "o-chon" }, oBl, "Nhận cả bình luận dưới bài đăng"), !laZalo && !ig && h("label", { class: "o-chon" }, oIg, "Nối cả Instagram"),
      dang && h("p", { role: "status" }, h("span", { class: "xoay" }), ` Đang đợi bấm đồng ý ở thẻ ${laZalo ? "Zalo" : "Facebook"} vừa mở. `, lien && h("a", { href: lien, target: "_blank", rel: "noopener noreferrer" }, "Không thấy thẻ đó")),
      h("div", { class: "hang" }, !x.goc ? h("a", { class: "nut nut-xac-nhan", href: "#/tu-xa" }, "Bật tên miền trước") : nut(dang ? "Mở lại" : laZalo ? "Cấp quyền bằng Zalo" : "Đăng nhập Facebook", bam(batDau), { kieu: dang ? "" : "nut-xac-nhan" }), nut("Sửa App ID", () => { suaApp = true; ve(); }, { kieu: "nut-chu" }), thoi && nut("Thôi", thoi, { kieu: "nut-chu" })),
      !laZalo && h("p", { class: "nho" }, "Facebook báo \"Invalid Scopes\" là ứng dụng thiếu quyền ghi trong dòng đó. Thêm quyền, hoặc bỏ tích ở trên rồi bấm lại."), phuTay()].filter(Boolean));
    if (dang) cho();
  }
  function veChon() {
    const o = [], dong = (t, loai, ten, phu) => { const c = h("input", { type: "checkbox", checked: !t.da_noi.includes(loai) }); o.push([c, loai, t.ma]); return h("li", {}, h("label", { class: "o-chon nk-trang" }, c, h("span", {}, h("strong", {}, ten), h("span", { class: "nho" }, phu + (t.da_noi.includes(loai) ? ", đang nối rồi" : ""))))); };
    const ds = x.trang.flatMap((t) => [!ig && dong(t, "messenger", t.ten, "Trang Facebook"), t.ig && (ig || igNua) && dong(t, "instagram", "@" + t.ig, "Instagram của " + t.ten)].filter(Boolean));
    if (!ds.length) { x.loi = "Không Trang nào đã nối với Instagram. Mở Trang trên Facebook, vào Cài đặt, nối tài khoản Instagram rồi đăng nhập lại."; x.trang_thai = ""; return veNut(); }
    el.replaceChildren(h("h3", {}, "Nối những Trang nào?"), h("ul", { class: "nk-ds" }, ds), h("div", { class: "hang" }, nut("Nối", bam(async () => {
      const chon = (loai) => o.filter(([c, l_]) => c.checked && l_ === loai).map(([, , m]) => m), r = await goi("POST", D_ + "/chon", { messenger: chon("messenger"), instagram: chon("instagram") }), duoc = r.filter((k) => k.ma), hong = r.filter((k) => k.loi);
      if (hong.length) bao(hong.map((k) => `${k.ten}: ${k.loi}`).join(" "), { loi: true });
      if (duoc.length) { if (!hong.length) bao(`Đã nối ${duoc.map((k) => k.ten).join(", ")}.`); await xong(duoc.map((k) => k.ma)); }
    }), { kieu: "nut-xac-nhan" }), nut("Đăng nhập lại", () => { x.trang_thai = ""; ve(); }, { kieu: "nut-chu" })));
  }
  function ve() { clearTimeout(hen); el.dataset.da = "1"; !x.app || suaApp ? veApp() : x.trang_thai === "chon" ? veChon() : veNut(); }
  nap().catch((e) => el.replaceChildren(khoiLoi(e, () => nap().catch(baoLoi))));
  return el;
}
