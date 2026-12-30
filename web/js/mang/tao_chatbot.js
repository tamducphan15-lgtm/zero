// Tạo chatbot một mạch: khách nhắn vào đâu, bot nói gì, thử, nối kênh, bật. Nối đứng gần cuối: thấy bot nói đúng giá tiệm mình rồi thì mới có sức qua chỗ khó. Máy chủ giữ bản dở nên bỏ giữa chừng, mở máy khác, vẫn quay lại đúng bước.
import { h, bieu, nut, khoiLoi, bieuMau, oNhap, bao, baoLoi, datTieuDe } from "../dom.js";
import { goi, lay, phien } from "../goi.js";
import { nutTaiTep } from "../rieng.js";
import { chonO, bam } from "./cong_su.js";
import { khungThu, chonViec } from "./bot_khach.js";
import { veTra } from "./bot_tra.js";
import { TEN_KENH } from "./khach.js";
import { luoiKenh, hinhKenh, bangKiem, formDien } from "./noi_kenh.js";
import { Anh } from "../xung-ho.js";

const D = "/bot-khach", T = "/tao-chatbot", BUOC = ["Nơi trực", "Bot nói gì", "Thử", "Nối kênh", "Bật"];
let veMoTra = false; // vừa bấm "Lưu rồi chọn thứ bot được tra": vẽ lại bước này với phần đó mở sẵn
const dat = (t) => goi("PUT", T, t);
const boDo = () => goi("DELETE", T);

// Dải nhắc ở thẻ Bot và thẻ Kênh khi còn một bản dở
export async function daiDo(than) {
  const t = await lay(T).catch(() => null);
  if (!t?.dang_do) return;
  const el = h("div", { class: "con-nghi tb-do" }, bieu("bot", 17), h("p", {}, t.buoc === 4 ? `Bot đã sẵn sàng, còn nối ${TEN_KENH[t.loai]}.` : t.buoc === 5 ? `Bot đã nối ${t.ten_kenh}, còn bấm bật.` : `Đang tạo chatbot dở, tới bước ${t.buoc}: ${BUOC[t.buoc - 1].toLowerCase()}.`), h("a", { class: "nut", href: "#/khach/tao" }, "Làm tiếp"), nut("Bỏ", bam(async () => { await boDo(); el.remove(); }), { kieu: "nut-chu" }));
  than.prepend(el);
}

// noiKenh(l, xong): mọi cách nối một loại kênh, như ở thẻ Kênh
export async function veTao(goc, con, noiKenh) {
  goc.classList.add("trang-con");
  const [t, k, b] = await Promise.all([lay(T), lay("/khach/kenh"), lay(D)]);
  if (!goc.isConnected) return;
  if (!k.quan_ly) return goc.append(h("p", {}, "Chỉ Quản lý tạo được chatbot."));
  const buoc = Math.min(t.buoc, Number(con) || t.buoc), loai = Object.fromEntries(k.loai.map((l) => [l.ma, l])), l = loai[t.loai];
  const lai = (b_) => { const d = "#/khach/tao" + (b_ ? "/" + b_ : ""); if (location.hash === d) { goc.replaceChildren(); return veTao(goc, b_ && String(b_), noiKenh).catch(baoLoi); } location.hash = d; };
  const than = h("section", { class: "the-kinh khoi tb-than" });
  goc.append(h("a", { class: "nut-chu cg-ve", href: "#/khach/bot" }, bieu("mui_ten", 14), "Mọi bot"), h("h2", { class: "tb-trang" }, "Tạo chatbot"), h("ol", { class: "tb-buoc", "aria-label": "Các bước" }, BUOC.map((ten, i) => {
    const so = i + 1, da = so < t.buoc, trong_ = [h("span", { class: "so-buoc", "aria-hidden": "true" }, da ? bieu("xong", 14) : String(so)), h("span", {}, ten)];
    return h("li", { class: so === buoc ? "toi" : da ? "da" : "", "aria-current": so === buoc ? "step" : null }, so <= t.buoc && so !== buoc ? h("a", { href: "#/khach/tao/" + so }, trong_) : trong_);
  })), than);
  datTieuDe({ muc: "Tạo chatbot · Khách" });
  await [veNoi, veNoiGi, veThu, veKenh, veBat][buoc - 1]();
  vaoBuoc(`Bước ${buoc} trên ${BUOC.length}: ${BUOC[buoc - 1]}. `);

  // Nút vừa bấm đã đi mất cùng bước trước: con trỏ sang tiêu đề của bước mới, máy đọc nói đang ở bước nào
  function vaoBuoc(loi) { const d = than.querySelector("h2"); if (!d) return; d.tabIndex = -1; d.prepend(h("span", { class: "an-mat" }, loi)); d.focus({ preventScroll: true }); }

  // Kênh ma còn điều nào khiến khách chưa nhắn tới được không: {mien: thiếu tên miền, so: mấy điều phải sửa}, trống là không còn
  async function conThieu(ma) {
    const kn = k.ds.find((x) => x.ma === ma), r = await lay(`/khach/kenh/${ma}/soat`).catch(() => ({ dong: l.nhan !== "hoi" && kn && !kn.ngoai_duoc ? [{ dat: false, tu_xa: true }] : [] })), ds = r.dong.filter((x) => x.dat === false);
    return ds.length ? { mien: ds.some((x) => x.tu_xa), so: ds.length } : null;
  }

  function veNoi() {
    const ranh = k.ds.filter((x) => !x.bot);
    than.append(...[ranh.length > 0 && h("div", { class: "kh-nhom" }, h("h2", {}, "Kênh đã nối, chưa có bot"), h("ul", { class: "nk-luoi" }, ranh.map((x) => h("li", {}, h("button", { type: "button", class: "nk-the bam-duoc", onclick: bam(async () => { await dat({ kenh: x.ma }); lai(); }) }, hinhKenh(loai[x.loai]), h("span", { class: "nk-than" }, h("strong", {}, x.ten), h("span", { class: "nho" }, TEN_KENH[x.loai]))))))),
      h("div", { class: "kh-nhom" }, h("h2", {}, ranh.length ? "Hoặc nối nơi mới" : "Khách nhắn vào đâu?"), luoiKenh(k.loai, (x) => async () => { await dat({ loai: x.ma }); lai(); }))].filter(Boolean));
  }

  // Bot có sẵn đang bật: nối xong là trực luôn, không hỏi lại
  async function trucLuon(ten) { const thieu = await conThieu(t.kenh); await boDo(); bao(!thieu ? `${ten} trực ở ${t.ten_kenh}.` : `Đã giao ${t.ten_kenh} cho ${ten}. ${thieu.mien ? "Bật tên miền" : `Sửa nốt ${thieu.so} điều ở kênh`} xong thì khách mới nhắn tới được.`); location.hash = "#/khach/kenh"; }
  function botDangCo() { return t.co_san && b.ds.find((x) => x.ma === t.bot && x.che_do !== "tat"); }

  function veKenh() {
    const co = k.ds.find((x) => x.ma === t.kenh);
    if (!co) {
      const xong = async (ds) => { Object.assign(t, await dat({ kenh: ds[0], kenh_them: ds.slice(1) })); if (l.nhan !== "hoi") return lai(4); const x = botDangCo(); return x ? trucLuon(x.ten) : lai(5); };
      than.append(h("div", { class: "tb-ten" }, hinhKenh(l), h("h2", {}, "Nối " + l.ten)), ...noiKenh(l, xong), h("p", { class: "nho" }, "Bot đã lưu, nối lúc khác cũng được. ", h("a", { href: "#/khach/tao/1" }, "Chọn nơi khác")));
      return;
    }
    const oDien = h("div"), x = botDangCo(), tiep = x ? nut(`Cho ${x.ten} trực`, bam(() => trucLuon(x.ten))) : h("a", { class: "nut", href: "#/khach/tao/5" }, "Tiếp");
    const sauKiem = (hong) => tiep.classList.toggle("nut-xac-nhan", !hong); // còn điều phải sửa thì đi tiếp không phải là việc chính
    sauKiem(l.nhan !== "hoi" && !co.ngoai_duoc);
    than.append(...[h("div", { class: "tb-ten" }, hinhKenh(l), h("h2", {}, `Đã nối ${co.ten}${t.kenh_them?.length ? ` và ${t.kenh_them.length} nơi nữa` : ""}`)), l.nhan !== "hoi" && co.dia_chi && co.ngoai_duoc && l.ma === "zalo_oa" && noiKenh.diaChi(co, l), oDien, bangKiem(co, { dien: () => { oDien.replaceChildren(formDien(co, l, () => lai(4))); oDien.querySelector("input").focus(); }, sauKiem }),
      h("div", { class: "hang" }, tiep)].filter(Boolean));
  }

  async function veNoiGi() {
    const d = t.dien || {}, ho = t.dien ? { o: {} } : await lay(T + "/dien-ho").catch(() => ({ o: {} })), o = (v, them = {}) => h("input", { type: "text", value: v || "", ...them });
    const san = (!t.bot || t.co_san) && b.ds.length > 0 && h("div", { class: "kh-nhom" }, h("h2", {}, "Dùng bot đang có"), h("ul", { class: "nk-luoi" }, b.ds.map((x) => h("li", {}, h("button", { type: "button", class: "nk-the bam-duoc", onclick: bam(async () => { await dat({ bot: x.ma, thu: true }); if (t.kenh && x.che_do !== "tat") return trucLuon(x.ten); lai(t.kenh ? 5 : 4); }) }, h("span", { class: "hinh-ud nk-hinh", style: "--co-ud:40px" }, bieu("bot", 20)), h("span", { class: "nk-than" }, h("strong", {}, `Giao cho ${x.ten}`), h("span", { class: "nho" }, x.che_do === "tat" ? "Đang tắt" : "Đang bật")))))));
    if (!than.isConnected) return;
    const v = (k_) => d[k_] || ho.o[k_]?.chu.replace(/(\d)đ(?!\p{L})/gu, "$1 đ") || "", tu = (k_, ghi) => (ho.o[k_] || ho.bo?.[k_] ? [ho.o[k_] ? `Lấy từ ${ho.o[k_].tu.join(" và ")}, soát lại giúp.` : ghi, (ho.bo?.[k_] || []).slice(0, 3).map((x) => [" ", x.ca ? `Trang ${x.ten} chưa lấy vì ${x.vi_sao}. ` : `Trang ${x.ten} còn ${x.so} dòng chưa lấy vì ${x.vi_sao}. `, h("a", { href: "#/wiki/" + encodeURIComponent(x.duong), target: "_blank" }, "Mở xem")])] : ghi); // chỉ là chữ để sẵn trong ô, bấm Lưu thì mới tới bot
    const shop = o(d.shop || ho.shop, { required: true, maxlength: "80", autocomplete: "organization" }), ban = h("textarea", { rows: "5", placeholder: "Cà phê sữa đá 29.000 đ\nBạc xỉu 32.000 đ" }, v("ban")), gio = o(v("gio"), { placeholder: "7 giờ tới 22 giờ, Chủ nhật nghỉ" }), dc = o(v("dia_chi"), { placeholder: "48 Nguyễn Văn Trỗi, có chỗ gửi xe" }), giao = o(v("giao"), { placeholder: "Miễn phí trong 2 km, xa hơn 25.000 đ" }), khac = h("textarea", { rows: "3" }, v("khac")), ten = o(d.ten, { maxlength: "60", placeholder: "Bot của tiệm" });
    // Hai nơi trong tiệm ghi hai số cho một thứ: hỏi một dòng, chọn rồi số đó mới vào ô. Bỏ qua thì ô không có thứ đó, bot sẽ hỏi người trực chứ không nói bừa
    const lech = (k_, oChu) => (ho.lech || []).filter((x) => x.o === k_).map((x) => ({ ...x, chon: x.chon.map((c) => ({ ...c, chu: c.chu.replace(/(\d)đ(?!\p{L})/gu, "$1 đ") })) })).map((x) => {
      const cho = h("div", { class: "con-nghi tao-lech", role: "group", "aria-label": `Chọn số đúng cho ${x.ten}` });
      const chon = (c) => { oChu.value = [oChu.value.trim(), c.chu].filter(Boolean).join(oChu.tagName === "TEXTAREA" ? "\n" : ". "); cho.replaceChildren(bieu("xong", 16), h("p", {}, `Đã lấy theo ${c.tu}: ${c.chu}`)); };
      cho.append(bieu("hoi", 16), h("div", { class: "khoi" }, h("p", {}, h("strong", {}, `${x.ten} đang ghi hai kiểu. Bot nói theo số nào?`)), h("div", { class: "hang" }, x.chon.map((c) => h("button", { type: "button", class: "nut", onclick: () => chon(c) }, c.chu.startsWith(x.ten + ": ") ? c.chu.slice(x.ten.length + 2) : c.chu, h("span", { class: "nho" }, ` theo ${c.tu}`))))));
      return cho;
    });
    const cg = chonO([["", "Dùng các ô ở trên"], ...b.chuyen_gia.map((c) => [c.ma, c.ten])], d.chuyen_gia || "");
    const viec = b.viec && chonViec(b.viec, d.viec), daThem = h("p", { class: "nho", role: "status" });
    // Tra cứu gắn với một bot đã có, nên bot chưa lưu thì lưu luôn các ô vừa điền rồi mới chọn
    const luu = (co_tep) => goi("POST", T + "/bot", { co_tep, ...(viec && { viec: viec.value }), shop: shop.value, ban: ban.value, gio: gio.value, dia_chi: dc.value, giao: giao.value, khac: khac.value, ten: ten.value, chuyen_gia: cg.value });
    const coBot = Boolean(t.bot && !t.co_san), moTra = coBot && veMoTra; veMoTra = false;
    // Tệp thả vào thì nằm trong việc bot đọc, nên bot phải có trước
    const catTep = async (tep) => {
      if (!shop.value.trim()) { shop.focus(); throw { loi: "Ghi tên tiệm trước đã." }; }
      Object.assign(t, await luu(true)); viec.value = t.dien.viec;
      if (viec.value !== t.dien.viec) { viec.append(h("option", { value: t.dien.viec }, "Bán hàng")); viec.value = t.dien.viec; }
      const ds = [];
      for (const x of tep) {
        const tra = await fetch(`/api/tep/len?${new URLSearchParams({ duong: `${t.dien.viec}/_du-lieu/${x.name}`, thay: true })}`, { method: "PUT", headers: { "X-Bo-Nao": phien.boNao }, body: x }).catch(() => { throw { loi: "Mất kết nối, chưa cất được " + x.name + "." }; }), r = await tra.json().catch(() => ({}));
        if (!tra.ok) throw { loi: r.loi || "Chưa cất được " + x.name + ".", cach_sua: r.cach_sua };
        await goi("POST", T + "/tep", { duong: r.duong }); ds.push(x.name);
      }
      return ds;
    }, daCat = (ds) => { daThem.textContent = [daThem.textContent.replace(/^Đã thêm |\.$/g, ""), ...ds].filter(Boolean).join(", ").replace(/^/, "Đã thêm ") + "."; };
    const oTep = viec && h("div", { class: "khoi tb-tha", role: "group", "aria-label": "Tài liệu có sẵn", ondragover: (e) => e.preventDefault(), ondrop: async (e) => { e.preventDefault(); e.stopPropagation(); try { daCat(await catTep([...e.dataTransfer.files])); } catch (x) { baoLoi(x); } } },
      h("p", {}, "Có sẵn bảng giá Excel, Word, PDF thì thả vào đây, khỏi gõ lại."), nutTaiTep(daCat, { nhieu: true, kieu: "", cat: catTep }), daThem);
    const oTra = h("div", { class: "khoi" }, !coBot && [h("p", { class: "nho" }, "Không bắt buộc. Bot chỉ xem đúng thứ được chọn, không sửa, không gửi, không đặt gì thay khách."), h("div", {}, nut("Lưu rồi chọn thứ bot được tra", bam(async () => { if (!shop.value.trim()) return shop.focus(); await luu(); veMoTra = true; lai(2); })))]);
    const tren = [oNhap("Tên tiệm", shop), oNhap("Bán gì, giá bao nhiêu", ban, tu("ban", "Mỗi dòng một món kèm giá.")), ...lech("ban", ban), oNhap("Giờ mở cửa", gio, tu("gio")), ...lech("gio", gio), oNhap("Địa chỉ", dc, tu("dia_chi")), oNhap("Giao hàng", giao, tu("giao")), ...lech("giao", giao)];
    than.append(...[san, bieuMau([h("h2", {}, san ? "Hoặc lập bot mới" : "Bot soạn theo điều gì?"), h("p", { class: "nho" }, "Khách sẽ được nghe những điều này. Đừng ghi giá vốn hay chuyện trong nhà."), oTep, ...tren,
      h("details", { class: "cong-cu", open: !!(v("khac") || d.chuyen_gia) }, h("summary", {}, bieu("mui_ten", 16), "Thêm"), h("div", { class: "khoi" }, oNhap("Khách hay hỏi gì nữa", khac, tu("khac")), oNhap("Tên bot", ten, "Chỉ người trong nhà thấy."), viec ? oNhap("Việc bot đọc", viec, "Tài liệu ở đây cất vào việc này. Bot theo cả quy định của việc.") : b.chuyen_gia.length > 0 && oNhap("Lấy tài liệu của chuyên gia", cg, "Chọn thì bot đọc tài liệu của người đó, bỏ qua các ô ở trên."))),
      h("details", { class: "cong-cu", open: moTra }, h("summary", {}, bieu("mui_ten", 16), "Cho bot tra tồn kho, đơn hàng"), oTra)],
    "Lưu và thử", async () => { await luu(!!daThem.textContent); lai(3); })].filter(Boolean));
    if (coBot) veTra(oTra, t.bot);
  }

  async function veThu() {
    const x = b.ds.find((y) => y.ma === t.bot), o = h("div", { class: "khoi" }), oMay = h("div", { class: "bk-cho-may" }), hoi = await lay(`${D}/${x.ma}/cau-thu`).catch(() => []);
    if (!than.isConnected) return;
    than.append(h("div", { class: "bk-thu-may" }, h("div", { class: "khoi" }, h("p", {}, x.mon ? `Bot đọc được ${x.mon} món có giá.` : "Bot chưa đọc được món nào có giá nên hỏi giá thì bot sẽ hỏi người trực."), o,
      h("div", { class: "bk-tr-thanh" }, nut("Bot nói ổn, tiếp", bam(async () => { const r = await dat({ thu: true }); lai(r.buoc); }), { kieu: "nut-xac-nhan" }), h("a", { class: "nut", href: "#/khach/tao/2" }, "Sửa lời bot"))), oMay));
    khungThu(o, `${D}/${x.ma}`, { hoi, quan: true, may: { o: oMay, kenh: t.loai, ten: t.ten_kenh && t.loai !== "web" ? t.ten_kenh : x.dat.shop, ten_kenh: TEN_KENH[l.ma], hinh: hinhKenh(l, 16) } });
  }

  function veBat() {
    const x = b.ds.find((y) => y.ma === t.bot);
    than.append(h("h2", {}, `Bật ${x.ten}`), h("p", {}, `Khách nhắn vào ${t.ten_kenh} là bot soạn sẵn câu trả lời ở Hộp thư. ${Anh()} đọc rồi bấm Gửi, khách mới nhận.`), h("div", { class: "hang" }, nut("Bật bot", bam(async () => {
      const r = await goi("POST", T + "/xong");
      const thieu = await conThieu(r.kenh), di = (kieu, den, chu) => h("a", { class: kieu, href: "#/" + den }, chu);
      than.replaceChildren(h("div", { class: "tb-ten" }, hinhKenh(l), h("h2", {}, !thieu ? `${x.ten} đang trực ở ${t.ten_kenh}` : thieu.mien ? "Bot đã sẵn sàng, còn thiếu tên miền" : `Bot đã sẵn sàng, còn ${thieu.so} điều phải sửa ở ${t.ten_kenh}`)),
        ...(thieu ? [h("p", {}, `Khách chưa nhắn tới được. ${thieu.mien ? "Bật tên miền" : "Sửa"} xong là ${x.ten} trực ở ${t.ten_kenh}.`), h("div", { class: "hang" }, thieu.mien ? di("nut nut-xac-nhan", "tu-xa", "Bật tên miền") : di("nut nut-xac-nhan", "khach/kenh", "Xem chỗ phải sửa"), di("nut", "khach/bot", "Để sau"))]
          : [h("p", {}, "Nhờ người khác nhắn thử một câu. Câu trả lời hiện ở Hộp thư, đợi bấm Gửi."), h("div", { class: "hang" }, di("nut nut-xac-nhan", "khach", "Mở Hộp thư"), di("nut", "khach/tao/1", "Nối thêm kênh"), di("nut-chu", "khach/bot/" + r.bot, "Xem bot"))]));
      goc.querySelector(".tb-buoc").remove(); vaoBuoc("");
    }), { kieu: "nut-xac-nhan" })));
  }
}

// ---------- câu bot chưa biết ----------
// Gom theo điều khách hỏi. Dạy ở đây là vào cùng chỗ với ô "Zero chưa biết" lúc trả lời khách
export async function khoiBi(el, quan, bot = "") {
  let ca = false;
  const nap = async () => { const ds = (await lay(D + "/bi")).filter((x) => !bot || x.bot === bot); el.hidden = !ds.length; ve(ds); };
  const dong = (x) => {
    const o = h("input", { type: "text", required: true, placeholder: "Câu trả lời", "aria-label": "Trả lời cho: " + x.y, maxlength: "400" }), day = h("input", { type: "text", maxlength: "200", value: x.y });
    return h("li", {}, h("div", {}, h("strong", {}, x.y), h("p", { class: "nho" }, `${x.lan > 1 ? `${x.lan} khách hỏi` : "1 khách hỏi"}. `, x.hoi && x.hoi !== x.y && `“${x.hoi}” `, x.cuoc && h("a", { href: "#/khach/" + x.cuoc }, "Mở cuộc chat"))),
      quan && h("form", { novalidate: true, onsubmit: async (e) => { e.preventDefault(); if (!o.value.trim()) return o.focus(); const n = e.submitter; if (n) n.disabled = true; try { const r = await goi("POST", `${D}/bi/${x.ma}`, { dap: o.value, day: day.value }); bao(r.toi_bot ? "Bot biết rồi, khách sau hỏi là có sẵn câu trả lời." : `Zero đã nhớ, nhưng bot không dùng vì câu này giống chuyện trong nhà. ${Anh()} viết lại cho khách đọc thì bot dùng được.`); await nap(); } catch (y) { baoLoi(y); if (n) n.disabled = false; } } }, oNhap("Nhớ khi khách hỏi", day), h("div", { class: "hang" }, o, h("button", { type: "submit", class: "nut" }, "Dạy"),
        nut("Bỏ qua", bam(async () => { await goi("DELETE", `${D}/bi/${x.ma}`); await nap(); bao("Đã bỏ qua.", { hoanTac: async () => { await goi("POST", `${D}/bi/${x.ma}/lay-lai`); await nap(); } }); }), { kieu: "nut-chu" }))));
  };
  const ve = (ds) => el.replaceChildren(...[h("h2", {}, `Khách hỏi mà bot chưa biết (${ds.length})`), h("ul", { class: "tb-bi" }, (ca ? ds : ds.slice(0, 3)).map(dong)), !ca && ds.length > 3 && nut(`Xem cả ${ds.length}`, () => { ca = true; ve(ds); }, { kieu: "nut-chu" })].filter(Boolean));
  try { await nap(); } catch (e) { el.hidden = false; el.replaceChildren(khoiLoi(e, () => nap().catch(baoLoi))); }
}
