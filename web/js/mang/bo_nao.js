// Trang Các bộ não: tạo, xếp, cho người vào, xuất, nhập, thùng rác. Tải cả một thư mục lên thành bộ não mới.
import { h, bieu, nut, nutHinh, khoiLoi, bieuMau, oNhap, congTac, hop, hoiXoa, bao, baoLoi } from "../dom.js";
import { goi, lay, phien } from "../goi.js";
import { taiLen, tepThat } from "./tep.js";
import { anh, Anh } from "../xung-ho.js";

const coDoc = (n) => (n < 1e6 ? `${Math.max(1, Math.round(n / 1e3))} KB` : n < 1e9 ? `${(n / 1e6).toFixed(1).replace(".", ",")} MB` : `${(n / 1e9).toFixed(1).replace(".", ",")} GB`);

// Đi từng thư mục bằng cách bấm, hoặc dán đường dẫn. xong(đường dẫn) ném lỗi thì hộp còn mở để chọn lại.
export function chonThuMuc(tieuDe, nhan, xong) {
  const o = h("input", { type: "text", "aria-label": "Đường dẫn", placeholder: "Dán đường dẫn, hoặc bấm chọn ở dưới", spellcheck: "false", onkeydown: (e) => { if (e.key === "Enter") { e.preventDefault(); xem(o.value); } } });
  const ds = h("div", { class: "tm-ds" }), loi = h("div");
  const chon = nut(nhan, async () => {
    chon.disabled = true; loi.replaceChildren();
    try { await xong(o.value.trim()); d.close(); } catch (e) { loi.replaceChildren(khoiLoi(e)); }
    chon.disabled = false;
  }, { kieu: "nut-xac-nhan" });
  async function xem(duong) {
    loi.replaceChildren();
    try {
      const r = await lay("/thu-muc?duong=" + encodeURIComponent(duong));
      o.value = r.duong; chon.disabled = !r.duong;
      ds.replaceChildren(...[r.cha !== null && h("button", { type: "button", class: "tm-dong", onclick: () => xem(r.cha) }, bieu("len", 16), "Lên một cấp"),
        ...r.con.map((c) => h("button", { type: "button", class: "tm-dong", onclick: () => xem(c.duong) }, bieu("thu_muc", 16), h("span", {}, c.ten)))].filter(Boolean));
      if (!r.con.length) ds.append(h("p", { class: "nho" }, "Trong này không có thư mục con nào."));
      ds.scrollTop = 0;
    } catch (e) { loi.replaceChildren(khoiLoi(e)); }
  }
  const d = hop(tieuDe, h("div", { class: "khoi" }, h("div", { class: "hang-lien" }, o, nut("Mở", () => xem(o.value))), ds, loi, h("div", { class: "hang cuoi" }, nut("Thôi", () => d.close()), chon)));
  xem("");
}

async function ve(goc) {
  const laChu = phien.toi.nguoi.la_chu, ds = h("ul", { class: "ds-the" }), oRac = h("div");
  const chonZip = h("input", { type: "file", accept: ".zip", class: "an-mat", tabindex: "-1", "aria-hidden": "true", onchange: () => { nhapZip(chonZip.files[0]); chonZip.value = ""; } });
  const nutZip = nut("Nhập từ tệp zip", () => chonZip.click(), { bt: "nhap_vao" });
  goc.append(h("p", { class: "dan" }, "Trí nhớ, ghi chú và ứng dụng cũng riêng từng bộ não. ", laChu ? `Chỉ ${anh()} hỏi chéo được: đang ở bộ não này, nhắc tên bộ não kia trong câu hỏi.` : "Đổi bộ não: bấm tên mình ở cuối thanh bên."));
  const cThuMuc = h("input", { type: "file", webkitdirectory: "", class: "an-mat", tabindex: "-1", "aria-hidden": "true", onchange: () => { const ds = [...cThuMuc.files].filter((f) => tepThat(f.webkitRelativePath)); cThuMuc.value = ""; ds.length ? hopTaiLen(ds) : bao("Thư mục này không có tệp nào."); } });
  const nutTai = nut("Tải thư mục lên", () => cThuMuc.click(), { bt: "tai_len" });
  goc.append(h("div", { class: "hang" }, laChu && nut("Tạo bộ não", hopTao, { bt: "them" }), nutTai, cThuMuc, laChu && [nut("Mở thư mục có sẵn", () => chonThuMuc("Mở thư mục có sẵn", "Dùng thư mục này", moThuMuc), { bt: "thu_muc" }), nutZip, chonZip]));
  if (laChu) goc.append(h("p", { class: "nho" }, "Tải lên thì Zero chép một bản, thư mục gốc không đổi. Mở thư mục có sẵn thì Zero dùng thẳng thư mục đó trên máy. Tệp zip là bộ não đã xuất ra trước đây."));
  goc.append(ds, oRac);

  async function nap() {
    let r;
    try { r = await lay("/bo-nao"); } catch (e) { return ds.replaceChildren(h("li", {}, khoiLoi(e, nap))); }
    const cua = r.ds.filter((b) => b.cua_toi), nay = cua.map(({ ma, ten, nguoi }) => ({ ma, ten, rieng: nguoi.length === 1, quan_ly: nguoi.some((n) => n.ma === phien.toi.nguoi.ma && n.vai === "quan_ly") })), dau = (ds) => JSON.stringify(ds.map((b) => [b.ma, b.ten, b.rieng]));
    if (dau(nay) !== dau(phien.toi.bo_nao)) {
      const mat = !cua.some((b) => b.ma === phien.boNao);
      phien.napNao(nay);
      if (mat) return; // bộ não đang mở vừa mất: cả trang đã dựng lại
    }
    ds.replaceChildren(...r.ds.map((b) => the(b, cua, r.nguoi)));
    oRac.replaceChildren(...(r.rac.length ? [h("section", { class: "the-kinh khoi" }, h("h2", {}, "Thùng rác bộ não"), h("ul", { class: "ds-nguoi" }, r.rac.map((b) => h("li", {}, h("div", {}, h("strong", {}, b.ten),
      h("p", { class: "nho" }, `Bỏ hẳn ngày ${new Date(b.bo_han).toLocaleDateString("vi-VN")}`)), nut("Lấy lại", async () => { try { await goi("POST", `/bo-nao/${b.ma}/lay-lai`); await nap(); } catch (e) { baoLoi(e); } })))))] : []));
  }

  function the(b, cua, moiNguoi) {
    const i = cua.indexOf(b), dang = b.ma === phien.boNao, oCo = h("span", {}), oTen = h("span", {});
    const veTen = () => { oTen.textContent = b.nguoi.map((n) => n.ten).join(", ") || "Chưa có ai"; };
    veTen();
    lay(`/bo-nao/${b.ma}/co`).then((c) => { oCo.textContent = c.so_tep ? `${c.so_tep.toLocaleString("vi-VN")} tệp, ${coDoc(c.tep)}` : "Chưa có tệp"; }, (e) => { oCo.textContent = e.loi; });
    const xep = (toi) => async () => { const m = cua.map((x) => x.ma); m.splice(toi, 0, ...m.splice(i, 1)); try { await goi("POST", "/bo-nao/thu-tu", { ds: m }); await nap(); } catch (e) { baoLoi(e); } };
    const vao = (n) => h("li", {}, h("span", {}, n.ten), congTac(b.nguoi.some((x) => x.ma === n.ma), `${n.ten} dùng ${b.ten}`, async (v) => { await goi("POST", `/bo-nao/${b.ma}/nguoi`, { nguoi: n.ma, vao: v });
      b.nguoi = v ? [...b.nguoi, n] : b.nguoi.filter((x) => x.ma !== n.ma); veTen(); if (n.ma === phien.toi.nguoi.ma) await nap(); }));
    return h("li", { class: "the-kinh khoi bn" }, h("div", { class: "ud-dau" }, h("div", {}, h("h2", {}, b.ten), h("p", { class: "nho" }, [oTen, " · ", oCo]), b.thu_muc && h("p", { class: "nho" }, "Thư mục có sẵn: " + b.thu_muc)),
      dang ? h("span", { class: "huy tot" }, "Đang mở") : b.cua_toi && nut("Mở", () => phien.doiNao(b.ma))),
    h("div", { class: "hang" }, i > 0 ? nut("Đặt làm mặc định", xep(0), { title: "Lần đầu đăng nhập ở một máy hay điện thoại thì mở bộ não này" }) : i === 0 && cua.length > 1 && h("span", { class: "huy", title: "Lần đầu đăng nhập ở một máy hay điện thoại thì mở bộ não này" }, "Mặc định, mở đầu tiên khi đăng nhập"),
      i > 0 && nutHinh("len", `Đưa ${b.ten} lên trên`, xep(i - 1)), i >= 0 && i < cua.length - 1 && nutHinh("xuong", `Đưa ${b.ten} xuống dưới`, xep(i + 1)),
      b.quan && [nut("Đổi tên", () => hopTen(b), { bt: "sua" }), h("a", { class: "nut", href: `/api/bo-nao/${b.ma}/xuat`, download: "", onclick: () => bao("Đang đóng gói, trình duyệt sẽ tải về. Tệp không kèm khoá, mật khẩu, kết nối Telegram.") }, bieu("tai_ve"), "Xuất ra tệp zip"),
        nut("Xoá", () => hoiXoa(`Xoá ${b.ten}?`, [laChu ? "Bộ não vào thùng rác 30 ngày, lấy lại ở mục Thùng rác bộ não cuối trang này. Việc theo lịch và bot Telegram của nó ngừng ngay." : "Bộ não vào thùng rác 30 ngày. Chỉ Chủ lấy lại được.", dang && cua.length > 1 && ` ${Anh()} đang mở bộ não này, xoá xong Zero chuyển sang ${cua.find((x) => x !== b).ten}.`], "Xoá", async () => { await goi("DELETE", "/bo-nao/" + b.ma); await nap(); }), { bt: "xoa", kieu: "nut-nguy" })]),
    moiNguoi.length > 1 && h("details", { class: "nho" }, h("summary", {}, "Ai dùng được"), h("ul", { class: "ds-nguoi" }, moiNguoi.map(vao))));
  }

  function hopTen(b) {
    const o = h("input", { type: "text", name: "ten", required: true, maxlength: "60", value: b?.ten || "", autocomplete: "off" });
    const d = hop(b ? "Đổi tên" : "Tạo bộ não", bieuMau([oNhap("Tên", o)], b ? "Lưu" : "Tạo", async () => {
      if (b) await goi("PATCH", "/bo-nao/" + b.ma, { ten: o.value }); else moi(await goi("POST", "/bo-nao", { ten: o.value }), o.value.trim());
      d.close(); await nap();
    }, nut("Thôi", () => d.close())));
    o.focus(); o.select();
  }
  function hopTao() { hopTen(null); }
  const moi = (r, ten) => bao(`Đã có bộ não ${ten}.`, { nutThem: ["Mở", () => phien.doiNao(r.ma)], lau: 9000 });
  async function moThuMuc(duong) {
    const r = await goi("POST", "/bo-nao", { thu_muc: duong });
    moi(r, duong.split(/[\\/]/).filter(Boolean).pop()); await nap();
  }
  // Trình duyệt đưa cả thư mục: hỏi vào đâu rồi tải. Vào bộ não mới thì bỏ lớp thư mục ngoài cùng, vì tên nó đã là tên bộ não.
  function hopTaiLen(tep) {
    const ten = tep[0].webkitRelativePath.split("/")[0], dang = phien.toi.bo_nao.find((b) => b.ma === phien.boNao)?.ten;
    const oTen = h("input", { type: "text", maxlength: "60", value: ten, autocomplete: "off" }), oNhanTen = oNhap("Tên bộ não mới", oTen);
    const oNao = (v, chu, chon) => h("label", { class: "o-chon" }, h("input", { type: "radio", name: "vao", value: v, checked: chon, onchange: () => { oNhanTen.hidden = v !== "moi"; } }), h("span", {}, chu));
    const d = hop("Tải lên " + ten, h("p", {}, `${tep.length.toLocaleString("vi-VN")} tệp, ${coDoc(tep.reduce((t, f) => t + f.size, 0))}. Zero chép vào kho của mình, thư mục gốc không đổi.`),
      bieuMau(laChu ? [h("fieldset", { class: "cac-thu bn-vao" }, h("legend", {}, "Tải vào đâu"), oNao("moi", "Thành một bộ não mới", true), oNao("dang", `Vào ${dang}, bộ não đang mở`, false)), oNhanTen] : [h("p", {}, `Tệp sẽ nằm trong thư mục ${ten} của ${dang}.`)], "Tải lên", async (f) => {
        if (!laChu || f.elements.vao.value === "dang") taiLen(tep.map((t) => ({ f: t, duong: t.webkitRelativePath })), () => false);
        else {
          const tenMoi = oTen.value.trim() || ten, r = await goi("POST", "/bo-nao", { ten: tenMoi });
          await nap();
          taiLen(tep.map((t) => ({ f: t, duong: t.webkitRelativePath.slice(ten.length + 1) })), (n) => { bao(`Đã tải ${n.toLocaleString("vi-VN")} tệp vào bộ não ${tenMoi}.`, { nutThem: phien.boNao !== r.ma && ["Mở", () => phien.doiNao(r.ma)], lau: 9000 }); return true; }, r.ma);
        }
        d.close();
      }, nut("Thôi", () => d.close())));
  }
  async function nhapZip(tep) {
    if (!tep) return;
    nutZip.disabled = true; nutZip.lastChild.data = "Đang nhập";
    const f = new FormData(); f.append("tep", tep);
    try {
      const r = await goi("POST", "/bo-nao/nhap", f);
      await nap();
      hop("Đã nhập " + r.ten, h("p", {}, "Việc theo lịch và ứng dụng đang tắt, vì máy cũ có thể vẫn chạy. Bật từng cái ở trang Việc và trang Ứng dụng, nhập lại khoá nếu cần."),
        r.khong_kem.length > 0 && h("div", {}, h("p", {}, `${r.khong_kem.length} tệp không đi kèm vì có vẻ chứa khoá, mật khẩu, hoặc lúc xuất không mở được:`), h("ul", { class: "nho tm-ds" }, r.khong_kem.map((t) => h("li", {}, t)))),
        h("div", { class: "hang cuoi" }, nut("Mở bộ não này", (e) => { e.currentTarget.closest("dialog").close(); phien.doiNao(r.ma); }, { kieu: "nut-xac-nhan" })));
    } catch (e) { baoLoi(e); }
    nutZip.disabled = false; nutZip.lastChild.data = "Nhập từ tệp zip";
  }
  await nap();
  const tepLen = () => (goc.isConnected ? nap() : removeEventListener("tep-len", tepLen)); // cỡ và số tệp đổi sau mỗi lần tải lên
  addEventListener("tep-len", tepLen);
}

export const trang = [{ ma: "bo-nao", ten: "Các bộ não", bt: "bo_nao", trong: "nguoi", thu: 80, ta: "Mỗi bộ não là một kho riêng: tệp, trí nhớ, trò chuyện không lẫn sang nhau.", ve }];
