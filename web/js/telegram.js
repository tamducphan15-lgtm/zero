// Dòng Telegram ở trang Ứng dụng, bấm mới mở: ba bước tự làm được, trạng thái bot, ai đang gắn.
import { h, nut, oMatKhau, oNhap, khoiLoi, bieuMau, hoiXoa, bao, baoLoi, chepChu, conTroVao } from "./dom.js";
import { goi, lay, phien, laQuanLy } from "./goi.js";
import { khoiNho, dongCua } from "./the-ung-dung.js";
import { ngayGio } from "./ngay-gio.js";
import { hinhUngDung } from "./hinh-ung-dung.js";
import { anh } from "./xung-ho.js";

const TT = { tot: ["Đang chạy", "tot"], mat_mang: ["Mất mạng", "cho"], trung: ["Bị trùng", "loi"], loi: ["Mã của bot hỏng", "loi"] };
const VI_SAO = { mat_mang: "Có mạng lại là Zero tự nối.", trung: "Có chương trình khác đang dùng bot này.", loi: "Telegram không nhận mã của bot nữa." };
const BOTFATHER = "https://t.me/BotFather";

// doi(): bot vừa được nối, bị gỡ, hỏng hay chạy lại. el.hang: chua (chưa nối) | hong | tot
export function theTelegram({ doi: doiHang } = {}) {
  const el = h("article", { class: "ung-dung uc-muc telegram", "aria-label": "Telegram" });
  const hinh = hinhUngDung({ ten: "Telegram", hinh: "/api/ung-dung/hinh/telegram" }, 28);
  let dangMo = false; el.hang = "chua";
  let d = null, ma = null, hetMa = 0, hen; // ma: mã gắn đang hiện

  const buoc = (so, ...than) => h("li", {}, h("span", { class: "so-buoc", "aria-hidden": "true" }, so), h("div", { class: "khoi" }, than));
  const oToken = () => bieuMau([oNhap("Dán tin nhắn của BotFather, hoặc riêng mã của bot", oMatKhau({ name: "token", autocomplete: "off", spellcheck: "false" }))], "Nối bot", async (f) => {
    const nutNoi = f.querySelector("[type=submit]");
    nutNoi.replaceChildren(h("span", { class: "xoay" }), "Đang thử, chừng nửa phút");
    try { d = await goi("POST", "/telegram", { token: f.elements.token.value }); } finally { nutNoi.textContent = "Nối bot"; }
    if (!cuaToi().length) await layMa(); else ve();
    bao(`Đã nối bot ${d.bot.ten}.`);
  });
  const cuaToi = () => d.nguoi.filter((n) => n.nguoi === phien.toi.nguoi.ten);

  async function layMa() {
    ma = await goi("POST", "/telegram/ma"); hetMa = Date.now() + ma.phut * 60000;
    ve(); nap();
    el.querySelector(".ma-gan a")?.focus({ preventScroll: true });
  }
  const oMa = () => h("div", { class: "khoi ma-gan" },
    h("p", {}, "Đang cầm điện thoại này thì bấm Mở Telegram rồi bấm Start. Dùng điện thoại khác thì tìm ", h("strong", {}, "@" + d.bot.ten_dung), " trong Telegram, bấm Start, rồi nhắn mã này cho bot:"),
    h("p", { class: "ma-so" }, ma.ma),
    h("div", { class: "hang" }, h("a", { class: "nut nut-xac-nhan", href: ma.dia_chi, target: "_blank", rel: "noopener" }, "Mở Telegram"), nut("Chép đường dẫn", (e) => chepChu(ma.dia_chi, e.currentTarget), { bt: "chep" })),
    h("p", { class: "nho", role: "status" }, h("span", { class: "xoay" }), ` Đang đợi. Mã dùng một lần, trong ${ma.phut} phút.`));

  const chuaNoi = () => !laQuanLy() ? [khoiNho("Telegram", "Bộ não này chưa có bot Telegram. Chỉ Chủ hay Quản lý tạo bot được.")] : [
    h("p", { class: "nho" }, "Hỏi Zero, nhắn tin thoại, gửi ảnh, gửi tệp, bấm Đồng ý ngay trên điện thoại. Làm một lần, chừng ba phút."),
    h("ol", { class: "cac-buoc" },
      buoc("1", h("p", {}, "Trong Telegram, mở ", h("a", { href: BOTFATHER, target: "_blank", rel: "noopener" }, "BotFather"), " và nhắn ", h("code", {}, "/newbot"), ". Nó hỏi tên, đặt gì cũng được. Nó hỏi tiếp tên đăng nhập, viết liền không dấu và kết thúc bằng ", h("code", {}, "bot"), ".")),
      buoc("2", h("p", {}, "BotFather trả lời một tin có mã của bot (token). Chép cả tin đó, dán vào đây."), oToken()),
      buoc("3", h("p", {}, "Mở bot trên điện thoại rồi bấm Start. Đường dẫn hiện ra ở đây sau bước 2."))),
  ];
  const go = (n) => hoiXoa(`Gỡ ${n.ten}?`, "Tài khoản Telegram này sẽ không nhắn được cho Zero nữa. Các cuộc trò chuyện vẫn còn.", "Gỡ", async () => { await goi("DELETE", "/telegram/nguoi/" + n.ma); await nap(); });
  const noiLai = async (e) => {
    const b = e.currentTarget; b.disabled = true; b.replaceChildren(h("span", { class: "xoay" }), "Đang thử, chừng nửa phút");
    try { d = await goi("POST", "/telegram/thu"); bao("Đã nối lại Telegram."); } catch (x) { baoLoi(x); }
    ve();
  };
  const daNoi = () => [
    h("p", { class: "nho" }, "Bot @" + d.bot.ten_dung),
    d.bot.loi && khoiLoi({ loi: d.bot.loi, cach_sua: d.bot.cach_sua }),
    laQuanLy() && d.bot.trang_thai === "trung" && h("div", { class: "hang" }, nut("Nối lại", noiLai, { bt: "thu_lai" })),
    laQuanLy() && d.bot.trang_thai === "loi" && oToken(),
    d.nguoi.length > 0 && h("ul", { class: "ds-gan" }, d.nguoi.map((n) => h("li", {},
      h("div", {}, h("strong", {}, n.ten), h("p", { class: "nho" }, `${n.ten_dung ? "@" + n.ten_dung + ", " : ""}là ${n.nguoi} trong Zero, gắn ${ngayGio(n.luc)}`)),
      (laQuanLy() || n.nguoi === phien.toi.nguoi.ten) && nut("Gỡ", () => go(n), { kieu: "nut-chu", "aria-label": "Gỡ " + n.ten })))),
    d.nguoi.length > 0 && h("details", { class: "nho" }, h("summary", {}, "Dùng Zero trong nhóm Telegram"),
      h("ol", { class: "cac-buoc" },
        buoc("1", h("p", {}, "Thêm ", h("strong", {}, "@" + d.bot.ten_dung), " vào nhóm như thêm một người.")),
        buoc("2", h("p", {}, "Ai muốn hỏi thì phải gắn Telegram của mình ở trang này trước. Người chưa gắn thì Zero im lặng.")),
        buoc("3", h("p", {}, "Trong nhóm, nhắc ", h("strong", {}, "@" + d.bot.ten_dung), " hoặc trả lời vào tin của Zero. Zero trả lời theo quyền của người hỏi, cả nhóm đọc được. Việc cần bấm Đồng ý thì hỏi ở chat riêng.")),
        buoc("4", h("p", {}, "Muốn gọi bằng tên, như \"Zero ơi\": nhắn ", h("code", {}, "/setprivacy"), " cho ", h("a", { href: BOTFATHER, target: "_blank", rel: "noopener" }, "BotFather"), ", chọn bot này, chọn Disable, rồi đưa bot ra khỏi nhóm và thêm lại. Lúc đó Telegram gửi mọi tin trong nhóm tới máy này; Zero bỏ qua và không lưu tin nào không gọi nó.")))),
    ma ? oMa() : !cuaToi().length && d.bot.trang_thai !== "loi" && h("p", {}, `Chưa gắn điện thoại nào của ${anh()}.`),
    h("div", { class: "hang" }, !ma && d.bot.trang_thai !== "loi" && nut(cuaToi().length ? "Gắn thêm tài khoản" : "Gắn điện thoại", () => layMa().catch(baoLoi), { bt: "them", kieu: cuaToi().length ? "" : "nut-xac-nhan" }),
      laQuanLy() && nut("Gỡ bot", () => hoiXoa("Gỡ bot Telegram?", "Zero thôi nghe bot này, quên mã của bot và các điện thoại đã gắn. Các cuộc trò chuyện vẫn còn.", "Gỡ bot", async () => { await goi("DELETE", "/telegram"); ma = null; await nap(); }), { kieu: "nut-nguy" })),
  ];
  function ve() {
    const b = d?.bot, tot = b?.trang_thai === "tot", mo = (giu) => { dangMo = giu ?? !dangMo; ve(); conTroVao(el.querySelector(".uc-mo"), { preventScroll: true }); };
    const sua = b && laQuanLy() && !dangMo && { trung: nut("Nối lại", noiLai), loi: nut("Nhập lại mã", () => { mo(true); el.querySelector("form input")?.focus(); }) }[b.trang_thai];
    el.replaceChildren(dongCua({ hinh, ten: "Nhắn với Zero qua Telegram", viSao: b && VI_SAO[b.trang_thai], tt: !d ? ["", ""] : !b ? ["Chưa nối", ""] : tot ? ["Đang chạy", ""] : TT[b.trang_thai], nac: "", luc: b ? Array(2).fill(`${d.nguoi.length} người dùng`) : [], sua, mo: () => mo(), dangMo }), ...(dangMo && d ? [h("div", { class: "uc-ruot" }, b ? daNoi() : chuaNoi())] : []));
    const hang = !b ? "chua" : tot ? "tot" : "hong";
    if (hang !== el.hang) { el.hang = hang; doiHang?.(); }
  }

  async function nap() {
    clearTimeout(hen);
    try {
      const moi = await lay("/telegram");
      const gan = d && moi.nguoi.find((n) => !d.nguoi.some((c) => c.ma === n.ma && c.luc === n.luc));
      const het = ma && Date.now() > hetMa, doi = JSON.stringify(moi) !== JSON.stringify(d);
      if (gan) { ma = null; bao(`Đã gắn điện thoại của ${gan.ten}. Nhắn thử cho bot một câu.`); } else if (het) ma = null;
      d = moi;
      if (doi || het) ve();
    } catch (e) { if (!d) { el.replaceChildren(khoiLoi(e, nap)); return; } }
    clearTimeout(hen);
    hen = setTimeout(() => { if (el.isConnected) document.hidden ? nap.sau() : nap(); }, ma ? 1500 : 5000);
  }
  ve();
  nap.sau = () => document.addEventListener("visibilitychange", nap, { once: true });
  nap();
  return el;
}
