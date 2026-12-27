// Trang Dùng từ xa (chỉ Chủ): ba cách mở Zero ra ngoài máy này. Khối Đăng nhập ở Cài đặt (mọi người): thiết bị đang vào, mã sáu số.
import { h, bieu, nut, NET, khoiLoi, bao, baoLoi, hop, oNhap, bieuMau, chepChu, congTac } from "../dom.js";
import { goi, lay } from "../goi.js";
import { veQr } from "../qr.js";
import { anh } from "../xung-ho.js";
import { ngayGio } from "../ngay-gio.js";

NET.tu_xa = "M12 20h.01M2 8.82a15 15 0 0 1 20 0M5 12.86a10 10 0 0 1 14 0M8.5 16.43a5 5 0 0 1 7 0";
const ra = (url, chu) => h("a", { href: url, target: "_blank", rel: "noopener" }, chu);
const ma = (chu) => { const n = nut("Sao chép", () => chepChu(chu, n), { bt: "chep", kieu: "nut-chu" }); return h("div", { class: "lenh-chep" }, h("code", {}, chu), n); };
const buoc = (ds) => h("ol", { class: "cac-buoc-cai" }, ds.map((b) => h("li", {}, b)));

const CACH = {
  nha: { ten: "Trong mạng nhà", hop: "Dùng điện thoại, máy tính khác khi đang ở nhà, chung Wi-Fi với máy tính chạy Zero.", duoc: "Không phải cài gì. Ra khỏi nhà thì không vào được. Địa chỉ không có https nên không cài được như ứng dụng, không có thông báo đẩy và không nói bằng mic." },
  tailscale: { ten: "Tailscale", get hop() { return `Dùng ở bất cứ đâu, chỉ những thiết bị của ${anh()} vào được.`; }, duoc: "Miễn phí cho cá nhân, có https nên đủ mọi tính năng. Mỗi thiết bị phải cài ứng dụng Tailscale, nên liên kết chia sẻ gửi cho khách thì khách không mở được." },
  mien: { ten: "Tên miền riêng", hop: "Dùng ở bất cứ đâu, không phải cài gì trên điện thoại, gửi được liên kết cho khách.", duoc: "Cần một tên miền đã đưa vào Cloudflare (miễn phí, trừ tiền mua tên miền). Ai có địa chỉ cũng tới được trang đăng nhập, nên đặt mật khẩu dài và bật mã sáu số ở Cài đặt." },
};
const TT = { dang: ["Đang mở", ""], thong: ["Đã thông", "tot"], loi: ["Chưa được", "loi"] };

const huongDan = {
  nha: (cong) => buoc([`Bấm Mở cho mạng nhà. Nếu Windows hỏi về tường lửa thì chọn Cho phép, tích ô Mạng riêng tư.`, "Quét mã QR bằng điện thoại đang chung Wi-Fi.", `Điện thoại không mở được: vào cài đặt Wi-Fi của Windows, đổi mạng này sang Riêng tư, và xem tường lửa có chặn cổng ${cong} không.`]),
  tailscale: () => buoc([["Cài Tailscale trên máy tính chạy Zero: ", ra("https://tailscale.com/download/windows", "tải ở trang của Tailscale"), ", hoặc dán lệnh này vào PowerShell.", ma("winget install Tailscale.Tailscale")],
    "Mở Tailscale, đăng nhập bằng tài khoản Google hay Microsoft.", "Cài ứng dụng Tailscale trên điện thoại, đăng nhập đúng tài khoản đó.", "Bấm Mở qua Tailscale ở đây. Lần đầu Tailscale có thể hỏi bật https, Zero sẽ hiện nút."]),
  mien: (cong) => buoc([["Cài cloudflared trên máy tính chạy Zero: dán lệnh sau vào PowerShell.", ma("winget install Cloudflare.cloudflared")],
    ["Có tên miền trong Cloudflare rồi thì mở ", ra("https://one.dash.cloudflare.com/", "trang Zero Trust"), ", vào Networks, Tunnels, bấm Create a tunnel, chọn Cloudflared, đặt tên tuỳ ý."],
    "Trang đó hiện một câu lệnh cài. Chép cả câu lệnh, dán vào ô Mã đường hầm ở dưới. Không cần chạy câu lệnh đó.",
    [`Bấm tiếp tới Public hostname: gõ tên muốn dùng, ví dụ zero.tenmien.com. Type chọn HTTP, URL gõ `, h("code", {}, "localhost:" + cong), "."],
    "Gõ đúng tên đó vào ô Tên miền ở dưới rồi bấm Mở bằng tên miền này."]),
};

async function trangTuXa(goc) {
  let hen;
  const khung = h("div", { class: "khoi" }), mo = new Set();
  goc.append(khung);
  const dung = new MutationObserver(() => { if (!goc.isConnected) { clearTimeout(hen); dung.disconnect(); } });
  dung.observe(document.body, { childList: true, subtree: true });
  const nap = async () => {
    clearTimeout(hen);
    try { ve(await lay("/tu-xa")); } catch (e) { khung.replaceChildren(khoiLoi(e, nap)); }
  };
  const lam = (viec) => async (e) => { const n = e?.currentTarget; if (n) n.disabled = true; try { ve(await viec()); } catch (x) { baoLoi(x); if (n) n.disabled = false; } };
  let truoc = "";
  function ve(r) {
    clearTimeout(hen);
    if (!goc.isConnected) return;
    hen = setTimeout(nap, r.ds.some((c) => c.bat && c.trang_thai !== "thong") ? 2500 : 15000);
    const nay = JSON.stringify(r);
    if (nay === truoc || khung.contains(document.activeElement) && document.activeElement.matches("input") && truoc) return; // đang gõ thì không vẽ lại
    truoc = nay;
    const dangMo = r.ds.filter((c) => c.bat);
    khung.replaceChildren(
      h("div", { class: "ud-dau" }, h("div", {}, h("p", {}, dangMo.length ? `Đang mở: ${dangMo.map((c) => CACH[c.ma].ten).join(", ")}.` : "Zero đang chỉ mở được ngay trên máy tính đang chạy nó."),
        h("p", { class: "nho" }, "Vào từ ngoài vẫn phải đăng nhập, và Zero không chạy lệnh máy. Lệnh máy chỉ chạy khi ngồi ở máy tính chạy Zero.")),
        dangMo.length > 0 && nut("Tắt hết", lam(() => goi("DELETE", "/tu-xa")), { kieu: "nut-nguy" })),
      h("div", { class: "the-kinh khoi" }, h("h2", {}, "Nên chọn cách nào"), h("ul", { class: "chon-cach" }, h("li", {}, h("strong", {}, "Chỉ dùng ở nhà: "), "trong mạng nhà."), h("li", {}, h("strong", {}, `Một mình ${anh()}, đi đâu cũng dùng: `), "Tailscale."),
        h("li", {}, h("strong", {}, "Nhiều người cùng dùng, hay cần gửi liên kết cho khách: "), "tên miền riêng."))),
      ...r.ds.map((c) => theCach(c, r.cong)));
  }
  function theCach(c, cong) {
    const { ten, hop: hop_, duoc } = CACH[c.ma], [chu, loai] = TT[c.trang_thai] || [];
    const tat = () => { if (c.url && c.url.includes(location.host)) bao("Đang vào Zero bằng chính địa chỉ này nên trang sẽ mất kết nối.", { lau: 9000 }); return goi("DELETE", "/tu-xa/" + c.ma); };
    const xemBuoc = h("details", { class: "chia-them", open: mo.has(c.ma), ontoggle: (e) => { e.target.open ? mo.add(c.ma) : mo.delete(c.ma); } }, h("summary", { class: "nut-chu" }, bieu("mui_ten", 14), "Cách làm từng bước"), h("div", { class: "khoi" }, huongDan[c.ma](cong), c.ma === "mien" && !c.bat && formMien(c)));
    return h("section", { class: "the-kinh khoi tu-xa-the" }, ...[h("div", { class: "ud-ten" }, h("h2", {}, ten), chu && c.bat && h("span", { class: "huy " + loai }, chu), !c.bat && c.ma !== "nha" && c.co_cai && h("span", { class: "huy" }, "Đã cài trên máy tính chạy Zero")),
      h("p", {}, hop_), h("p", { class: "nho" }, duoc),
      c.bat && c.loi && h("div", { class: "con-nghi" }, bieu("canh_bao", 16), h("div", {}, h("p", {}, c.loi), c.cach_sua && h("p", { class: "nho" }, c.cach_sua), c.bam && h("a", { class: "nut", href: c.bam[1], target: "_blank", rel: "noopener" }, c.bam[0]))),
      c.bat && c.url && h("div", { class: "tu-xa-dia-chi" }, veQr(c.url, "Mã QR mở " + c.url), h("div", { class: "khoi" }, h("p", { class: "dia-chi" }, c.url), chepNut(c.url),
        h("p", { class: "nho" }, c.khach ? `Máy khác vào bằng địa chỉ này lần cuối: ${ngayGio(c.khach)}.` : "Chưa có máy nào khác vào bằng địa chỉ này. Quét mã bằng điện thoại để thử."))),
      h("div", { class: "hang" }, c.bat ? [nut("Tắt", lam(tat), { kieu: "nut-nguy" }), c.url ? nut("Kiểm tra lại", lam(() => goi("POST", `/tu-xa/${c.ma}/kiem`)), { bt: "thu_lai" }) : c.trang_thai === "loi" && nut("Mở lại", lam(() => goi("POST", "/tu-xa/" + c.ma)), { bt: "thu_lai" })]
        : c.ma === "mien" ? c.co_khoa && nut("Mở " + c.ten_mien, lam(() => goi("POST", "/tu-xa/mien")), { kieu: "nut-xac-nhan" }) : nut(c.ma === "nha" ? "Mở cho mạng nhà" : "Mở qua Tailscale", lam(() => goi("POST", "/tu-xa/" + c.ma)), { kieu: "nut-xac-nhan" })), !c.bat && (c.ma !== "mien" || c.co_khoa) && h("p", { class: "nho" }, "Bấm là mở ngay. Muốn thôi thì bấm Tắt."), xemBuoc].filter(Boolean));
  }
  const chepNut = (url) => { const n = nut("Sao chép", () => chepChu(url, n), { bt: "chep" }); return h("div", { class: "hang" }, n); };
  function formMien(c) {
    const f = bieuMau([oNhap("Tên miền", h("input", { type: "text", name: "ten_mien", required: true, value: c.ten_mien, placeholder: "zero.tenmien.com", autocomplete: "off", autocapitalize: "none", spellcheck: "false" })),
      oNhap("Mã đường hầm", h("input", { type: "password", name: "ma", required: !c.co_khoa, autocomplete: "off", placeholder: c.co_khoa ? "Đã lưu, chỉ dán khi muốn đổi" : "Dán cả câu lệnh cũng được" }), "Zero giữ mã này đã mã hoá, không hiện lại.")],
    "Mở bằng tên miền này", async (x) => { const g = (k) => x.elements[k].value.trim() || undefined; document.activeElement?.blur(); ve(await goi("POST", "/tu-xa/mien", { ten_mien: g("ten_mien"), ma_duong_ham: g("ma") })); });
    return h("div", { class: "khoi" }, f, h("p", { class: "nho" }, "Chưa có tên miền thì mở thử bằng địa chỉ tạm của Cloudflare. Địa chỉ đổi mỗi lần mở lại, nên đừng dùng để chia sẻ lâu dài."),
      h("div", { class: "hang" }, nut("Mở bằng địa chỉ tạm", lam(() => goi("POST", "/tu-xa/mien", { tam: true })))));
  }
  await nap();
}
export const trang = [{ ta: "Mở Zero cho điện thoại và máy khác vào được. Chưa bật thì chỉ dùng được trên máy tính chạy Zero.", ma: "tu-xa", ten: "Dùng từ xa", bt: "tu_xa", trong: "cai-dat", thu: 30, chiChu: true, ve: trangTuXa }];

// ---------- khối Đăng nhập ở Cài đặt ----------
function moHaiLop(xong) {
  goi("POST", "/hai-lop").then((r) => {
    const d = hop("Bật mã sáu số", h("p", {}, "Quét mã này bằng ứng dụng xác thực trên điện thoại: Google Authenticator, Microsoft Authenticator hay ứng dụng mật khẩu có sẵn của iPhone."), h("div", { class: "chia-qr" }, veQr(r.uri, "Mã QR cho ứng dụng xác thực")),
      h("details", { class: "nho" }, h("summary", {}, "Không quét được thì gõ tay"), ma(r.khoa.match(/.{1,4}/g).join(" "))),
      bieuMau([oNhap("Mã đang hiện trong ứng dụng", h("input", { type: "text", name: "ma", required: true, inputmode: "numeric", autocomplete: "one-time-code", maxlength: "7", placeholder: "123456" }))], "Bật", async (f) => {
        await goi("POST", "/hai-lop/bat", { ma: f.elements.ma.value }); d.close(); bao("Đã bật mã sáu số. Mở ứng dụng xác thực mỗi khi đăng nhập từ ngoài."); xong(true); }));
  }, baoLoi);
}
function khoiDangNhap() {
  const o = h("div", {}), ds = h("ul", { class: "ds-nguoi" });
  const veHai = (bat) => o.replaceChildren(congTac(bat, "Hỏi mã sáu số khi vào từ ngoài", async (moi) => {
    if (moi) { moHaiLop(veHai); veHai(false); } else { await goi("DELETE", "/hai-lop"); bao("Đã tắt mã sáu số."); }
  }));
  const vePhien = (r) => ds.replaceChildren(...r.map((p) => h("li", {}, h("div", {}, h("strong", {}, p.ten), h("p", { class: "nho" }, [p.may_nay ? "Thiết bị này" : p.dung ? "Dùng lần cuối " + ngayGio(p.dung) : "", p.tu].filter(Boolean).join(" · "))),
    !p.may_nay && nut("Đăng xuất", async (e) => { e.currentTarget.disabled = true; try { vePhien(await goi("DELETE", "/phien/" + p.ma)); } catch (x) { baoLoi(x); nap(); } }, { "aria-label": "Đăng xuất " + p.ten }))),
    ...(r.length > 2 ? [h("li", {}, nut("Đăng xuất mọi thiết bị khác", async () => { try { vePhien(await goi("DELETE", "/phien")); } catch (x) { baoLoi(x); } }, { kieu: "nut-nguy" }))] : []));
  const nap = () => lay("/phien").then(vePhien, (e) => ds.replaceChildren(h("li", {}, khoiLoi(e, nap))));
  nap(); lay("/hai-lop").then((r) => veHai(r.bat), (e) => o.replaceChildren(khoiLoi(e)));
  return h("div", { class: "khoi" }, h("div", { class: "ud-dau" }, h("div", {}, h("strong", {}, "Mã sáu số khi vào từ ngoài"), h("p", { class: "nho" }, "Ngoài mật khẩu, Zero hỏi thêm mã trên điện thoại. Đăng nhập ngay trên máy chạy Zero thì không hỏi.")), o),
    h("div", {}, h("strong", {}, "Đang đăng nhập"), h("p", { class: "nho" }, "Mất máy hay lỡ đăng nhập ở máy lạ thì đăng xuất nó ở đây.")), ds);
}
export const caiDat = [{ ten: "Đăng nhập và thiết bị", thu: 40, ve: khoiDangNhap }];
