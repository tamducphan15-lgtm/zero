// Trang của trợ lý đang mở: có gì, ai dùng được, ứng dụng nào, đổi tên, hình. Rồi phần chung của máy: thêm trợ lý, trợ lý khác, đã cất, thùng rác. Cuối trang là cất hay xoá trợ lý đang mở.
import { h, bieu, nut, hop, hoiXoa, bieuMau, oNhap, bao, baoLoi, khoiLoi, thuong } from "../dom.js";
import { goi, lay, phien } from "../goi.js";
import { anh, Anh } from "../xung-ho.js";
import { matTroLy, tenKem } from "../doi-tro-ly.js";
import { chonHinh, taoTroLy } from "../tao-tro-ly.js";
import { chonThuMuc } from "../chon-thu-muc.js";
import { co as coTep } from "../tep/xem.js";
import { moThuMuc } from "../cho-tai-lieu.js";
import { dongCanh } from "../lop-canh.js";

const ngay = (l) => new Date(l).toLocaleDateString("vi-VN"), ke = (ds) => (ds.length < 2 ? ds.join("") : `${ds.slice(0, -1).join(", ")} và ${ds.at(-1)}`);
const phan = (ten, ...than) => h("section", { class: "khoi tl-phan", "aria-label": ten }, h("h2", {}, ten), than);
const so = (n) => n.toLocaleString("vi-VN");
// Thứ tự chạy của một trợ lý (`dang_bat`): [gọi là gì, chuyện gì xảy ra khi bỏ nó đi]
const TU_CHAY = { viec: ["việc đặt giờ", "thôi chạy"], su_kien: ["việc chạy theo sự kiện", "thôi chạy"], kenh: ["kênh khách", "thôi nhận và trả lời tin"], telegram: ["bot Telegram", "thôi trả lời"], lien_ket: ["liên kết chia sẻ", "không mở được nữa"] };
const keBat = (bat) => Object.entries(bat).map(([k, n]) => `${so(n)} ${TU_CHAY[k][0]}`);

// Lấy lại một trợ lý. Lúc bỏ đi nó đang có thứ tự chạy thì hỏi trước khi bật lại
function hoiLayLai(x, lai) {
  const lay_ = async (bat_lai) => { try { await goi("POST", `/tro-ly/${x.ma}/lay-lai`, { bat_lai }); await phien.napTroLy(); bao(`Đã lấy lại ${x.ten}.`, { nutThem: ["Mở", () => phien.doiNao(x.ma)] }); await lai(); } catch (e) { baoLoi(e); } };
  const ds = keBat(x.dang_bat);
  if (!ds.length) return lay_(false);
  const d = hop(`Lấy lại ${x.ten}`, h("p", {}, `Trước đây ${x.ten} có ${ke(ds)} đang bật. Bật lại luôn không?`), h("p", { class: "nho" }, "Để tắt thì tài liệu và trò chuyện vẫn về đủ. Cần cái nào, bật cái đó ở trang của nó."),
    h("div", { class: "hang cuoi" }, nut("Cứ để tắt", async () => { d.close(); await lay_(false); }), nut("Bật lại luôn", async () => { d.close(); await lay_(true); }, { kieu: "nut-xac-nhan" })));
}

// Xoá phải gõ lại tên. Không cần gõ dấu
function hopGoTen(tieuDe, ten, than, nhanNut, lam) {
  const o = h("input", { type: "text", required: true, autocomplete: "off" });
  const f = bieuMau([...than, oNhap(`Gõ lại tên ${ten}`, o)], nhanNut, async () => {
    if (thuong(o.value.trim()) !== thuong(ten.trim())) throw { loi: "Tên chưa khớp.", cach_sua: `Gõ đúng ${ten}.` };
    await lam(); d.close();
  }, nut("Giữ lại", () => d.close()));
  f.querySelector("[type=submit]").className = "nut nut-nguy";
  const d = hop(tieuDe, f); o.focus();
}
const hoiXoaHan = (x, lai) => hopGoTen(`Xoá hẳn ${x.ten}?`, x.ten, [h("p", {}, `Tài liệu, trò chuyện và mọi thứ của trợ lý này mất khỏi máy, không lấy lại được. Thư mục cũ mà ${anh()} từng chép vào đây thì còn nguyên.`), h("p", { class: "nho" }, "Bản sao lưu làm trước hôm nay vẫn còn giữ dữ liệu này, tới khi bản đó tự hết hạn.")], "Xoá hẳn",
  async () => { await goi("DELETE", `/tro-ly/${x.ma}/han`); bao(`Đã xoá hẳn ${x.ten}.`); await lai(); });

async function ve(goc) {
  const lai = async () => { try { goc.replaceChildren(...veTrang(await lay("/tro-ly/" + phien.boNao), await lay("/tro-ly"), lai)); } catch (e) { goc.replaceChildren(khoiLoi(e, lai)); } };
  await lai();
}

function veTrang(b, may, lai) {
  const toi = phien.toi.nguoi, laChu = toi.la_chu;
  const lam = (viec) => async () => { try { await viec(); await phien.napTroLy(); await lai(); } catch (e) { baoLoi(e); } };
  const sua = (moi) => goi("PATCH", "/tro-ly/" + b.ma, moi);

  const hopTen = () => {
    const o = h("input", { type: "text", required: true, maxlength: "60", value: b.ten, autocomplete: "off" });
    const d = hop("Đổi tên", bieuMau([oNhap("Tên", o)], "Lưu", async () => { await sua({ ten: o.value }); d.close(); await phien.napTroLy(); await lai(); }, nut("Thôi", () => d.close())));
    o.focus(); o.select();
  };
  const dau = h("header", { class: "tl-ten" }, matTroLy(b, 72), h("div", {}, h("h2", {}, b.ten), h("p", { class: "nho" }, b.loai === "khach" ? "Trả lời khách" : "Làm việc với người trong nhà")),
    b.quan && h("div", { class: "hang" }, nut("Đổi tên", hopTen, { bt: "sua" }), nut("Đổi hình", () => chonHinh(b, async (moi) => { await sua(moi); await phien.napTroLy(); await lai(); }))));

  // Người vừa vào thấy gì: nói đủ trước khi bấm
  const seThay = (ten) => [h("p", {}, h("strong", {}, ten), ` sẽ thấy ${b.so_tep ? `${so(b.so_tep)} tài liệu` : "mọi tài liệu"}${b.loai === "khach" ? ", quy định, khách và đơn" : " và mọi quy định"} ở đây${b.ung_dung.length ? `, và dùng được ${ke(b.ung_dung)} đã nối` : ""}.`), h("p", {}, `${ten} không thấy trò chuyện riêng của ${anh()}.`)];
  const ngoai = may.nguoi.filter((n) => !b.nguoi.some((x) => x.ma === n.ma));
  const themNguoi = () => {
    const chon = h("select", { onchange: () => bieuThay() }, ngoai.map((n) => h("option", { value: n.ma }, n.ten))), thay = h("div", { class: "tl-thay" }), ten = () => ngoai.find((n) => n.ma === chon.value).ten;
    const bieuThay = () => thay.replaceChildren(...seThay(ten()));
    const d = hop("Thêm người", bieuMau([oNhap("Ai?", chon), thay], "Thêm", async () => { const t = ten(); await goi("POST", `/tro-ly/${b.ma}/nguoi`, { nguoi: chon.value, vao: true }); d.close(); bao(`${t} đã vào ${b.ten}.`); await phien.napTroLy(); await lai(); }, nut("Thôi", () => d.close())));
    bieuThay(); chon.focus();
  };
  const bot = (n) => hoiXoa(`Bỏ ${n.ten} khỏi ${b.ten}?`, `${n.ten} hết thấy mọi thứ ở đây ngay. Việc theo lịch của ${n.ten} ở đây cũng dừng.`, "Bỏ", lam(() => goi("POST", `/tro-ly/${b.ma}/nguoi`, { nguoi: n.ma, vao: false })));

  const cua = phien.toi.bo_nao, dungDau = cua[0].ma === b.ma;
  const boDi = async (cat) => { await goi("DELETE", `/tro-ly/${b.ma}${cat ? "?cat=true" : ""}`); await phien.napTroLy(); bao(cat ? `Đã cất ${b.ten}.` : `Đã bỏ ${b.ten} vào thùng rác.`, { hoanTac: async () => { await goi("POST", `/tro-ly/${b.ma}/lay-lai`, { bat_lai: true }); await phien.napTroLy(); } }); };
  const dungChung = b.nguoi.filter((n) => n.ma !== toi.ma).map((n) => n.ten);
  const seNgung = () => { const ds = [...Object.entries(b.dang_bat).map(([k, n]) => `${so(n)} ${TU_CHAY[k][0]} ${TU_CHAY[k][1]}.`), dungChung.length && `${ke(dungChung)} hết vào được, và được báo.`].filter(Boolean); return ds.length > 0 && h("ul", { class: "tl-mat" }, ds.map((x) => h("li", {}, x))); };
  const xoa = () => hopGoTen(`Xoá ${b.ten}?`, b.ten, [h("p", {}, `${ke([`${so(b.so_tep)} tài liệu`, `${so(b.cuoc)} cuộc trò chuyện`])} vào thùng rác. Lấy lại được trong 30 ngày, sau đó mất hẳn.`), seNgung()].filter(Boolean), "Xoá trợ lý", () => boDi(false));
  const cat = () => { const d = hop(`Cất ${b.ten}?`, h("p", {}, "Trợ lý này ẩn khỏi danh sách và ngừng làm việc. Tài liệu, trò chuyện giữ nguyên, để bao lâu cũng được."), seNgung() || "", h("div", { class: "hang cuoi" }, nut("Thôi", () => d.close()), nut("Cất trợ lý", async () => { try { await boDi(true); } catch (e) { baoLoi(e); } d.close(); }, { kieu: "nut-xac-nhan" }))); };
  const phanBo = () => b.quan && phan("Không dùng trợ lý này nữa", ...(b.ket.length ? [h("p", {}, b.ket.includes(toi.ten) ? `Đây là trợ lý duy nhất của ${anh()} nên chưa cất hay xoá được. Tạo một trợ lý khác trước.` : `${ke(b.ket)} chỉ có trợ lý này nên chưa cất hay xoá được. Cho ${b.ket.length > 1 ? "họ" : b.ket[0]} vào một trợ lý khác trước.`)] : [
    h("p", {}, "Cất là ẩn đi, giữ nguyên mọi thứ. Xoá là vào thùng rác 30 ngày rồi mất hẳn."), h("div", { class: "hang" }, nut("Cất trợ lý", cat, { bt: "cat" }), nut("Xoá trợ lý", xoa, { bt: "xoa", kieu: "nut-nguy" }))]));
  const dongBo = (x) => h("li", {}, h("div", {}, h("strong", {}, x.ten), h("p", { class: "nho" }, x.cat ? "Đang ngừng, giữ nguyên mọi thứ" : `Bỏ hẳn ngày ${ngay(x.bo_han)}`)), h("div", { class: "hang" }, nut("Lấy lại", () => hoiLayLai(x, lai), { "aria-label": `Lấy lại ${x.ten}` }), !x.cat && nut("Xoá hẳn", () => hoiXoaHan(x, lai), { kieu: "nut-chu", "aria-label": `Xoá hẳn ${x.ten}` })));
  const daCat = may.rac.filter((x) => x.cat), rac = may.rac.filter((x) => !x.cat);

  const khac = may.ds.filter((x) => !x.cua_toi), chonZip = h("input", { type: "file", accept: ".zip", class: "an-mat", tabindex: "-1", "aria-hidden": "true", onchange: () => { nhapZip(chonZip.files[0]); chonZip.value = ""; } });
  const moiVao = async (r, ten) => { await phien.napTroLy(); bao(`Đã có trợ lý ${ten}.`, { nutThem: ["Mở", () => phien.doiNao(r.ma)], lau: 9000 }); await lai(); };
  async function nhapZip(tep) {
    if (!tep) return;
    const f = new FormData(); f.append("tep", tep);
    try {
      const r = await goi("POST", "/tro-ly/nhap", f); await moiVao(r, r.ten);
      hop("Đã nhập " + r.ten, h("p", {}, "Việc theo lịch và ứng dụng đang tắt, vì máy cũ có thể vẫn chạy. Bật từng cái ở trang Việc và trang Ứng dụng, nhập lại khoá nếu cần."),
        r.khong_kem.length > 0 && h("div", {}, h("p", {}, `${r.khong_kem.length} tệp không đi kèm vì có vẻ chứa khoá, mật khẩu, hoặc lúc xuất không mở được:`), h("ul", { class: "nho tm-ds" }, r.khong_kem.map((t) => h("li", {}, t)))));
    } catch (e) { baoLoi(e); }
  }

  return [dau,
    phan("Có gì ở đây", h("p", {}, b.so_tep ? `${so(b.so_tep)} tài liệu, ${coTep(b.tep)}.` : "Chưa có tài liệu nào."), h("div", { class: "hang" }, h("a", { class: "nut", href: "#/tep" }, bieu("tep"), "Tài liệu"), nut("Mở thư mục", () => moThuMuc("/cho-tai-lieu/mo"), { bt: "thu_muc" }), h("a", { class: "nut", href: "#/bai-hoc" }, bieu("bai_hoc"), "Quy định"))),
    phan("Ai dùng được", h("ul", { class: "ds-nguoi" }, b.nguoi.map((n) => h("li", {}, h("div", {}, h("strong", {}, n.ten), h("p", { class: "nho" }, n.vai === "quan_ly" ? "Quản lý" : "Dùng chung")), b.quan && b.nguoi.length > 1 && n.vai !== "quan_ly" && nut("Bỏ", () => bot(n), { kieu: "nut-chu", "aria-label": `Bỏ ${n.ten}` })))),
      h("p", { class: "nho" }, `Mọi người ở đây cùng thấy tài liệu, quy định và dùng chung ứng dụng. Trò chuyện của ai người nấy thấy.`), b.quan && (ngoai.length ? nut("Thêm người", themNguoi, { bt: "them" }) : laChu && h("a", { class: "nut", href: "#/nguoi/them-chung" }, bieu("them"), "Tạo tài khoản cho người khác"))),
    phan("Ứng dụng đã nối", h("p", {}, b.ung_dung.length ? ke(b.ung_dung) + "." : "Chưa nối ứng dụng nào."), h("a", { class: "nut", href: "#/ung-dung" }, bieu("ung_dung"), "Ứng dụng")),
    phan("Lớp canh", dongCanh(b.ma)),
    phan("Không thấy gì", h("p", {}, `${b.ten} không đọc được tài liệu, trò chuyện, ứng dụng hay sổ gửi của trợ lý khác.`)),
    h("div", { class: "hang tl-cuoi" }, !dungDau && nut("Mở đầu tiên khi đăng nhập", lam(() => goi("POST", "/tro-ly/thu-tu", { ds: [b.ma, ...cua.map((x) => x.ma).filter((m) => m !== b.ma)] }))),
      b.xuat && h("a", { class: "nut", href: `/api/tro-ly/${b.ma}/xuat`, download: "", onclick: () => bao("Đang đóng gói, trình duyệt sẽ tải về. Tệp không kèm khoá, mật khẩu, kết nối Telegram.") }, bieu("tai_ve"), "Xuất ra tệp zip")),
    khac.length > 0 && phan("Trợ lý khác trên máy này", h("p", { class: "nho" }, `${Anh()} không ở trong các trợ lý này nên chỉ thấy tên và ai dùng.`), h("ul", { class: "ds-nguoi" }, khac.map((x) => h("li", {}, h("div", {}, h("strong", {}, x.ten), h("p", { class: "nho" }, ke(x.nguoi.map((n) => n.ten)) || "Chưa có ai")),
      x.nguoi.length ? nut("Xoá", () => hoiXoa(`Xoá ${tenKem(x.ten, x.nguoi.map((n) => n.ten))}?`, `Vào thùng rác 30 ngày. ${ke(x.nguoi.map((n) => n.ten))} hết vào được ngay.`, "Xoá", lam(() => goi("DELETE", "/tro-ly/" + x.ma))), { kieu: "nut-chu", "aria-label": `Xoá ${tenKem(x.ten, x.nguoi.map((n) => n.ten))}` }) : nut("Nhận về", lam(() => goi("POST", `/tro-ly/${x.ma}/nguoi`, { nguoi: toi.ma, vao: true }))))))),
    daCat.length > 0 && phan("Đã cất", h("ul", { class: "ds-nguoi" }, daCat.map(dongBo))),
    rac.length > 0 && phan("Thùng rác", h("ul", { class: "ds-nguoi" }, rac.map(dongBo))),
    phan("Thêm trợ lý", h("div", { class: "hang" }, nut("Tạo trợ lý", taoTroLy, { bt: "them" }), laChu && [nut("Từ thư mục trên máy", () => chonThuMuc("Tạo từ thư mục", "Dùng thư mục này", async (duong) => moiVao(await goi("POST", "/tro-ly", { thu_muc: duong }), duong.split(/[\\/]/).filter(Boolean).pop())), { bt: "thu_muc" }), nut("Từ tệp zip", () => chonZip.click(), { bt: "nhap_vao" }), chonZip]),
      laChu && h("p", { class: "nho" }, "Từ thư mục thì Zero chép một bản, thư mục gốc để nguyên. Tệp zip là trợ lý đã xuất ra trước đây.")),
    phanBo()].filter(Boolean);
}

export const trang = [{ ma: "tro-ly", bt: "tai_khoan", tu: "trợ lý bộ não thêm người dùng chung đổi tên cất xoá trợ lý thùng rác khôi phục xuất nhập zip", ve }];
