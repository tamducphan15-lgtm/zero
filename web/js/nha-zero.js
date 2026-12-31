// Trang Máy này, khối "Zero nằm ở đâu": một thư mục chứa mọi thứ, những gì buộc phải nằm ngoài, chỗ lưu riêng cho Claude, dời cả Zero sang chỗ khác, và gỡ Zero.
import { h, nut, hop, bao, baoLoi, khoiLoi } from "./dom.js";
import { chonThuMuc } from "./chon-thu-muc.js";
import { goi, lay } from "./goi.js";
import { moThuMuc } from "./cho-tai-lieu.js";

export function oNhaZero() {
  const o = h("section", { class: "the-kinh khoi", "aria-label": "Zero nằm ở đâu" });
  const dau = h("h2", {}, "Zero nằm ở đâu");
  async function nap() {
    let r; try { r = await lay("/nha-zero"); } catch (e) { return o.replaceChildren(dau, khoiLoi(e, nap)); }
    if (r.doi.buoc) return doiTiep(r.doi);
    const doiDuoc = r.ban_cai && r.tai_cho;
    o.replaceChildren(...[dau, r.doi.loi ? khoiLoi(r.doi) : r.lan_truoc && khoiLoi({ loi: `Lần dời trước chưa xong, Zero vẫn ở chỗ cũ. ${r.lan_truoc}`, cach_sua: "Bấm lại để dời tiếp, không hỏng gì thêm." }), ...cho(r), !r.claude_rieng && noiRieng(nap, r), ngoaiLe(r.ngoai_le, r.go_duoc),
      h("div", { class: "hang" }, doiDuoc && nut(r.goc ? "Dời Zero sang chỗ khác" : "Gom vào một thư mục", () => (r.goc ? chonCho() : hoiDoi(r.nen_cho).catch(baoLoi)), { bt: r.goc ? "" : "thu_muc" }), r.tai_cho && nut("Mở thư mục", () => moThuMuc("/nha-zero/mo"), { bt: "thu_muc" }), doiDuoc && r.go_duoc && nut("Gỡ Zero", () => hoiGo(r), { kieu: "nut-chu" }))].filter(Boolean));
  }
  nap();
  return o;
}

const dong = (ten, duong) => h("li", {}, h("div", {}, h("strong", {}, ten), h("p", { class: "nho nz-duong" }, duong)));
const cho = (r) => (r.goc ? [h("p", {}, "Tài liệu, phần mềm và dữ liệu nằm chung trong một thư mục."), h("p", { class: "ctl-duong" }, r.goc)]
  : [h("p", {}, "Zero đang nằm rải ở mấy nơi."), h("ul", { class: "mn2-ds" }, dong("Tài liệu", r.tai_lieu), dong("Phần mềm", r.ma), dong("Trò chuyện, sổ đã gửi, sao lưu", r.du_lieu))]);

const ngoaiLe = (ds, goDuoc) => ds.length > 0 && h("details", {}, h("summary", {}, `Còn ${ds.length} thứ nằm ngoài`), h("ul", { class: "mn2-ds" }, ds.map((x) => h("li", {}, h("div", {}, h("strong", {}, x.ten), h("p", { class: "nho" }, `${x.vi_sao}.${!goDuoc ? "" : x.go ? " Gỡ Zero thì dọn luôn." : " Gỡ Zero thì để nguyên."}`), x.duong.map((d) => h("p", { class: "nho nz-duong" }, d)))))));

// Claude Code đang dùng chung đăng nhập với máy. Đăng nhập một lần ở chỗ riêng, xong mới đổi sang nên giữa chừng không câu nào bị đứt
function noiRieng(nap, r) {
  const o = h("div", { class: "khoi" }), giai = h("p", {}, "Zero đang dùng chung đăng nhập Claude với máy, các phiên ghi vào thư mục .claude của máy. Muốn để riêng trong Zero thì đăng nhập Claude lại một lần.");
  const b = nut("Đăng nhập riêng cho Zero", async () => {
    b.disabled = true;
    try {
      let d = await goi("POST", "/claude/dang-nhap");
      while (d.buoc && o.isConnected) {
        o.replaceChildren(h("p", { role: "status" }, "Đang đợi đăng nhập ở trang của Claude."), d.url && h("a", { href: d.url, target: "_blank", rel: "noopener" }, "Trang không tự mở thì bấm đây"));
        await new Promise((xong) => { setTimeout(xong, 1500); });
        d = await lay("/claude/dang-nhap");
      }
      if (d.loi) throw d;
      bao("Từ giờ Zero giữ đăng nhập Claude ở chỗ riêng.");
      return nap();
    } catch (e) { baoLoi(e); b.disabled = false; o.replaceChildren(giai, h("div", { class: "hang" }, b)); }
  });
  o.replaceChildren(giai, h("div", { class: "hang" }, r.tai_cho && b));
  return o;
}

function hoiGo(r) {
  const chon = (gia, ten, giai, san) => h("label", { class: "o-chon" }, h("input", { type: "radio", name: "nz-go", value: gia, checked: san }), h("span", {}, h("strong", {}, ten), h("span", { class: "nho nz-giai" }, giai)));
  const o = h("input", { type: "text", "aria-label": "Gõ chữ gỡ để xác nhận", autocomplete: "off", oninput: () => { lam.disabled = o.value.trim().toLowerCase().normalize("NFC") !== "gỡ"; } });
  const loi = h("div"), nhom = h("div", { class: "khoi", role: "radiogroup", "aria-label": "Tài liệu" }, chon("giu", "Giữ tài liệu", `Thư mục của từng trợ lý ở lại chỗ cũ: ${r.tai_lieu}`, true), chon("bo", "Bỏ cả tài liệu", "Vào Thùng rác của máy, lỡ tay thì lấy lại ở đó.", false));
  const lam = nut("Gỡ Zero", async () => {
    lam.disabled = true; loi.replaceChildren();
    try { await goi("POST", "/nha-zero/go", { bo_tai_lieu: nhom.querySelector("input:checked").value === "bo" }); } catch (e) { loi.replaceChildren(khoiLoi(e)); lam.disabled = false; return; }
    document.body.replaceChildren(h("main", { class: "the-kinh khoi mn2-tat" }, h("h2", {}, "Đang gỡ Zero"), h("p", {}, "Chừng một phút nữa máy hiện hộp báo đã gỡ xong. Đóng trang này được rồi.")));
  }, { kieu: "nut-nguy" });
  lam.disabled = true;
  const d = hop("Gỡ Zero khỏi máy này?", h("div", { class: "khoi" }, nhom, h("p", {}, "Mất hẳn, không lấy lại được: các cuộc trò chuyện, sổ đã gửi, ứng dụng đã nối, việc đặt giờ và bản sao lưu trong máy."),
    h("label", {}, h("span", {}, "Gõ chữ ", h("strong", {}, "gỡ"), " để xác nhận"), o), loi, h("div", { class: "hang cuoi" }, nut("Giữ lại", () => d.close()), lam)));
}

// ---------- dời cả Zero ----------
const chonCho = () => chonThuMuc("Để Zero ở đâu", "Để ở đây", hoiDoi);

// cho: thư mục người dùng chọn. Không dùng được thì ném lỗi để hộp chọn còn mở
async function hoiDoi(cho) {
  const x = await goi("POST", "/nha-zero/xem-cho", { cho }), loi = h("div");
  const d = hop("Gom cả Zero vào một thư mục", h("div", { class: "khoi" }, h("p", { class: "ctl-duong" }, x.cho),
    h("p", {}, "Mở ra thấy ngay tài liệu của từng trợ lý. Phần mềm, trò chuyện, sổ đã gửi nằm gọn trong he-thong."),
    h("p", {}, `Zero nghỉ chừng ${x.phut} phút rồi tự mở lại, máy cứ để bật. Trong lúc đó việc đặt giờ, bot và kênh khách tạm ngừng.`),
    h("p", { class: "nho" }, "Zero sao lưu, chép sang, so từng tệp, chạy thử ở chỗ mới rồi mới đổi hẳn. Đứt giữa chừng thì mở lại vẫn ở chỗ cũ. Bản cũ tự bỏ ở lần mở Zero sau. Đăng nhập Claude giữ nguyên."), loi,
    h("div", { class: "hang cuoi" }, nut("Thôi", () => d.close()), nut("Chọn chỗ khác", () => { d.close(); chonCho(); }), nut("Dời Zero", async (e) => {
      const b = e.currentTarget; b.disabled = true; loi.replaceChildren();
      try { await goi("POST", "/nha-zero/doi", { cho: x.cho }); } catch (y) { loi.replaceChildren(khoiLoi(y)); b.disabled = false; return; }
      d.close(); doiTiep({ buoc: "tai_lieu" });
    }, { kieu: "nut-xac-nhan" }))));
}

const BUOC = { tai_lieu: "Đang đưa tài liệu của từng trợ lý sang.", sao_luu: "Đang sao lưu trước khi dời.", tat: "Đang dời phần mềm và dữ liệu. Zero đang tắt, xong thì tự mở lại." };
// Zero tắt giữa chừng nên trang này tự đợi: hỏi mãi tới khi có Zero trả lời lại, ở chỗ mới hay chỗ cũ
async function doiTiep(viec) {
  const chu = h("p", { role: "status" }, BUOC[viec.buoc]), lau = h("p", { class: "nho" }), tu = Date.now();
  document.body.replaceChildren(h("main", { class: "the-kinh khoi mn2-tat" }, h("h2", {}, "Đang dời Zero"), chu, lau, h("p", { class: "nho" }, "Đừng tắt máy. Đóng trang này thì lát nữa mở Zero bằng biểu tượng.")));
  for (;;) {
    await new Promise((xong) => { setTimeout(xong, 1500); });
    const phut = Math.floor((Date.now() - tu) / 60000);
    if (phut) lau.textContent = `Đã ${phut} phút.`;
    let r; try { r = await lay("/nha-zero"); } catch { chu.textContent = BUOC.tat; continue; }
    if (!r.doi.buoc) { location.hash = "#/may-nay"; return location.reload(); }
    chu.textContent = BUOC[r.doi.buoc];
  }
}
