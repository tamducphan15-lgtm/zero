// Trang Sao lưu: tình trạng, sao lưu ngay, bản mã hoá ra thư mục khác, khôi phục một trợ lý hay cả máy.
import { h, bieu, nut, NET, khoiLoi, bao, baoLoi, hop, oNhap, bieuMau, oMatKhau, hoiXoa } from "../dom.js";
import { goi, lay, tenTep } from "../goi.js";
import { co } from "../tep/xem.js";
import { chonThuMuc } from "../chon-thu-muc.js";
import { ngayGio } from "../ngay-gio.js";
import { tenKem } from "../doi-tro-ly.js";

NET.sao_luu = "M12 13v8M8 17l4 4 4-4M4.4 15.3A7 7 0 1 1 15.7 8h1.8a4.5 4.5 0 0 1 2.4 8.3";
const VI = { dem: "Tự động", tay: "Bấm tay", truoc_khoi_phuc: "Trước khi khôi phục", truoc_cap_nhat: "Trước khi cập nhật", mo: "Lúc mở bản mới" };

async function ve(goc) {
  const than = h("div", { class: "khoi" });
  goc.append(h("p", { class: "dan" }, "Gồm trò chuyện, quy định, tài liệu, việc, khoá ứng dụng. Giữ bảy ngày gần nhất, rồi mỗi tuần một bản trong 30 ngày."), than);
  let hen;
  async function nap() {
    clearTimeout(hen);
    if (!goc.isConnected) return;
    let r;
    try { r = await lay("/sao-luu"); } catch (e) { return than.replaceChildren(khoiLoi(e, nap)); }
    than.replaceChildren(tinhTrang(r), raNgoai(r), cacBan(r));
    if (r.dang.length) hen = setTimeout(nap, 2000);
  }

  const dong = (ten, l, tot) => h("li", {}, bieu(!l ? "hoi" : l.loi ? "canh_bao" : "xong", 18), h("div", {}, h("strong", {}, ten), h("p", { class: l?.loi ? "sl-loi" : "nho" }, !l ? "Chưa có lần nào." : l.loi ? `${ngayGio(l.luc)}: ${l.loi}` : `${ngayGio(l.luc)}. ${tot(l)}`)));
  function tinhTrang(r) {
    const l = r.lan, lam = (duong, xong) => async (e) => { const b = e.currentTarget; b.disabled = true; setTimeout(nap, 400); try { const k = await goi("POST", duong); bao(Object.values(k).some((x) => x.loi) ? "Có phần chưa được, xem ở trên." : xong); } catch (x) { bao(x.loi, { loi: true }); } nap(); };
    return h("section", { class: "the-kinh khoi", "aria-label": "Tình trạng" }, h("h2", {}, "Tình trạng"), h("ul", { class: "sl-tt" },
      dong("Bản trong máy", l.trong, (x) => `Thêm ${co(x.moi)} mới.${x.bo_lai.length ? ` ${x.bo_lai.length} tệp chưa chụp được.` : ""}`), r.ngoai && dong("Bản mã hoá ở ngoài", l.ngoai, () => "Đã chép đủ."),
      dong("Mở lại thử bản trong máy", l.thu_trong, (x) => `Đọc đủ ${x.so_tep.toLocaleString("vi-VN")} tệp, sổ nào cũng mở được.`), r.ngoai && dong("Mở lại thử bản ở ngoài", l.thu_ngoai, (x) => `Giải mã và đọc đủ ${x.so_tep.toLocaleString("vi-VN")} tệp.`)),
      l.trong?.bo_lai?.length > 0 && h("details", { class: "nho" }, h("summary", {}, "Xem tệp chưa chụp được"), h("ul", { class: "mn2-tam" }, l.trong.bo_lai.map(([t, vi]) => h("li", {}, `${t}: ${vi}`)))),
      r.dang.length > 0 && h("p", { class: "nho", role: "status" }, h("span", { class: "xoay" }), ` ${r.dang.join(", ")}: đang làm`),
      h("div", { class: "hang" }, nut("Sao lưu ngay", lam("/sao-luu", "Đã sao lưu xong."), { bt: "sao_luu", kieu: "nut-xac-nhan", disabled: r.dang.length > 0 }), nut("Mở lại thử", lam("/sao-luu/thu", "Bản sao lưu mở lại được."), { disabled: r.dang.length > 0 })));
  }

  function raNgoai(r) {
    const n = r.ngoai;
    return h("section", { class: "the-kinh khoi", "aria-label": "Bản ở ngoài" }, h("h2", {}, "Một bản ở ngoài máy này"), n ? [h("p", { class: "sl-noi" }, `Mỗi đêm chép một bản mã hoá vào ${n.thu_muc}.`), !n.co && h("p", { class: "con-nghi" }, bieu("canh_bao", 16), h("span", {}, "Lúc này không thấy thư mục đó. Mở Google Drive trên máy, hoặc chọn lại."))]
      : h("p", {}, "Máy hỏng hay mất thì bản trong máy cũng mất theo. Chọn một thư mục Google Drive đang đồng bộ, Zero chép vào đó bản đã mã hoá, không có mật khẩu thì không ai đọc được."),
    h("div", { class: "hang" }, nut(n ? "Đổi thư mục hay mật khẩu" : "Chọn thư mục", () => chonThuMuc("Chép bản sao lưu vào đâu", "Dùng thư mục này", async (d) => { hopMatKhau(d); }), { bt: "thu_muc" }),
      n && nut("Thôi chép ra ngoài", () => hoiXoa("Thôi chép ra ngoài?", "Các bản đã chép vẫn nằm trong thư mục đó.", "Thôi chép", async () => { await goi("DELETE", "/sao-luu/ngoai"); await nap(); }), { kieu: "nut-chu" })));
  }
  function hopMatKhau(duong) {
    const a = oMatKhau({ name: "a", minlength: "8", autocomplete: "new-password" }), b = oMatKhau({ name: "b", minlength: "8", autocomplete: "new-password" });
    const d = hop("Đặt mật khẩu cho bản sao lưu", h("p", { class: "con-nghi" }, bieu("canh_bao", 16), h("span", {}, "Ghi mật khẩu này ra chỗ khác ngoài máy. Quên thì không ai mở được bản sao lưu, kể cả Zero.")), bieuMau([oNhap("Mật khẩu", a, "Ít nhất 8 ký tự. Thư mục đã có bản sao lưu cũ thì nhập đúng mật khẩu cũ."), oNhap("Nhập lại", b)], "Bật", async (f) => {
      if (f.elements.a.value !== f.elements.b.value) throw { loi: "Hai lần nhập không giống nhau." };
      const r = await goi("PUT", "/sao-luu/ngoai", { thu_muc: duong, mat_khau: f.elements.a.value });
      d.close(); bao(`Đã bật, chép vào thư mục ${tenTep(r.thu_muc)}. Bấm Sao lưu ngay để có bản đầu tiên, không thì đêm nay Zero tự chép.`, { lau: 9000 }); await nap();
    }, nut("Thôi", () => d.close())));
  }

  const dsBan = (ds, them) => h("ul", { class: "cl-ds" }, ds.map((b) => h("li", { class: "sl-ban" }, h("div", {}, h("strong", {}, ngayGio(b.luc)), h("p", { class: "nho" }, [VI[b.vi] || b.vi, `${b.so_tep.toLocaleString("vi-VN")} tệp, ${co(b.co)}`, b.chi_so && "chỉ có sổ, không kèm tệp"].filter(Boolean).join(" · "))), nut("Khôi phục", () => hopKhoiPhuc(b, them), { kieu: "nut-chu" }))));
  function cacBan(r) {
    return h("section", { class: "the-kinh khoi", "aria-label": "Khôi phục" }, h("h2", {}, "Khôi phục"), r.ban.length ? dsBan(r.ban, {}) : h("p", {}, "Chưa có bản nào."),
      h("div", { class: "hang" }, r.ngoai && nut("Từ bản ở ngoài", () => hopTuNgoai("ngoai", ""), { bt: "nhap_vao" }), nut("Từ một thư mục khác", () => chonThuMuc("Thư mục có bản sao lưu", "Mở", async (d) => hoiMatKhau(d)), { bt: "thu_muc" })),
      h("p", { class: "nho" }, "Sang máy mới: cài Zero, tạo tài khoản, rồi bấm Từ một thư mục khác và chọn thư mục Google Drive cũ."));
  }
  function hoiMatKhau(duong) {
    const d = hop("Mật khẩu của bản sao lưu", bieuMau([oNhap("Mật khẩu", oMatKhau({ name: "mk", autocomplete: "off" }))], "Mở", async (f) => { await hopTuNgoai(duong, f.elements.mk.value); d.close(); }));
  }
  async function hopTuNgoai(thu_muc, mat_khau) {
    let ds;
    try { ds = await goi("POST", "/sao-luu/xem", { thu_muc, mat_khau }); } catch (e) { if (thu_muc !== "ngoai") throw e; return bao(e.loi, { loi: true }); }
    hop("Các bản ở ngoài", ds.length ? dsBan(ds, { thu_muc, mat_khau }) : h("p", {}, "Chưa có bản nào."));
  }

  // Khôi phục luôn tắt việc nền. Không nói ngay ở đây thì người dùng tưởng việc hằng ngày vẫn chạy
  function viecTat(ds) {
    if (!ds.length) return null;
    const tong = (k) => ds.reduce((a, t) => a + t[k], 0), so = tong("so"), qua = tong("qua");
    const o = h("div", { class: "khoi", role: "status" }, h("p", {}, h("strong", {}, "Việc nền đang tắt."), ` Zero tắt để khỏi làm lại việc đã làm sau lúc sao lưu.${so ? ` ${so} việc hẹn giờ sẽ không chạy cho tới khi bật lại.` : ""}`),
      qua > 0 && h("p", { class: "con-nghi" }, bieu("canh_bao", 16), h("span", {}, `${qua} việc đã qua giờ, bật lại là chạy ngay.`)),
      h("div", {}, nut("Bật lại", async (e) => {
        const n = e.currentTarget; n.disabled = true;
        try { await goi("POST", "/sao-luu/bat-lai", { bo_nao: ds.map((t) => t.ma) }); o.replaceChildren(h("p", {}, bieu("xong", 16), " Đã bật lại việc nền.")); } catch (x) { n.disabled = false; baoLoi(x); }
      })));
    return o;
  }

  async function hopKhoiPhuc(b, them) {
    const cua = await lay("/tro-ly").catch(() => ({ ds: [], rac: [] })), ten = (n) => tenKem(n.ten, [...cua.ds, ...cua.rac].find((x) => x.ma === n.ma)?.nguoi.map((x) => x.ten));
    const chon = (v, chu, giai, c) => h("label", { class: "o-chon" }, h("input", { type: "radio", name: "gi", value: v, checked: c }), h("span", {}, h("strong", {}, chu), h("span", { class: "nho sl-giai" }, giai)));
    const d = hop("Khôi phục về " + ngayGio(b.luc), bieuMau([h("fieldset", { class: "mn-muc" }, h("legend", {}, "Khôi phục phần nào"), b.bo_nao.map((n, i) => chon(n.ma, /^trợ lý/i.test(n.ten) ? ten(n) : "Trợ lý " + ten(n), "Các trợ lý khác giữ nguyên.", i === 0)), chon("", "Cả máy", "Mọi trợ lý, người dùng, khoá ứng dụng. Có thể phải đăng nhập lại.", !b.bo_nao.length)),
      h("p", {}, "Những gì có sau lúc đó sẽ không còn. Zero chụp lại lúc này trước, nên đổi ý thì khôi phục về bản \"Trước khi khôi phục\"."), h("p", { class: "nho" }, "Xong thì việc nền tạm tắt, để việc hẹn giờ khỏi làm lại việc đã làm. Bật lại ngay ở hộp báo xong, hay ở trang Việc.")], "Khôi phục", async (f) => {
      const r = await goi("POST", "/sao-luu/khoi-phuc", { ban: b.ten, bo_nao: f.elements.gi.value || null, ...them });
      d.close(); hop("Đã khôi phục", h("p", {}, `Đã đưa về ${ngayGio(b.luc)}: ghi lại ${r.ghi.toLocaleString("vi-VN")} tệp, bỏ ${r.bo.toLocaleString("vi-VN")} tệp có sau đó.`), viecTat(r.tat), h("div", { class: "hang cuoi" }, nut("Tải lại trang", () => location.reload(), { kieu: "nut-xac-nhan" })));
    }, nut("Thôi", () => d.close())));
  }
  await nap();
}

export const trang = [{ ma: "sao-luu", bt: "sao_luu", trong: "cai-dat", thu: 20, ve }];
