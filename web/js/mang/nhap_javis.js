// Trang Nhập từ Javis: chọn thư mục, xem từng nhóm, tích, nhập ở nền, xem kết quả, hoàn tác cả lần.
import { h, nut, khoiLoi, hop, hoiXoa, baoLoi, lucNao, thuong } from "../dom.js";
import { goi, lay, phien } from "../goi.js";
import { chonThuMuc, coDoc } from "./bo_nao.js";

const NHOM = { tri_nho: "điều nhớ", bai_hoc: "bài học", ghi_chu: "ghi chú", tep: "tệp", cach_lam: "kỹ năng", chuyen_gia: "chuyên gia", quy_trinh: "quy trình", viec: "việc theo lịch", hoi_thoai: "ngày hội thoại" };
const so = (n) => n.toLocaleString("vi-VN"), MOI_LAN = 100;

async function ve(goc) {
  const dich = phien.toi.bo_nao.find((b) => b.ma === phien.boNao)?.ten, oLan = h("div", { class: "ds-the" }), oQuet = h("div", { class: "ds-the" });
  const nutChon = nut("Chọn thư mục Javis", () => chonThuMuc("Chọn thư mục bộ não Javis", "Quét thư mục này", quet), { bt: "thu_muc", kieu: "nut-xac-nhan" });
  goc.append(h("p", { class: "dan" }, "Chọn thư mục của một bộ não Javis, tích thứ muốn mang sang. Bản ở Javis chỉ được đọc, không đổi gì. Tệp có vẻ chứa khoá hay mật khẩu thì không mang."),
    h("p", { class: "dan" }, "Đang nhập vào bộ não ", h("strong", {}, dich), ". Muốn nhập vào chỗ khác thì đổi ở góc trên, hoặc tạo mới ở trang ", h("a", { href: "#/bo-nao" }, "Các bộ não"), "."), h("div", { class: "hang" }, nutChon), oLan, oQuet);

  // ---------- quét, tích ----------
  async function quet(duong) {
    const r = await goi("POST", "/nhap-javis/quet", { thu_muc: duong });
    const chon = new Set(), veLai = [], duoc = (m) => m.la !== "co" && !m.kin;
    const nutNhap = nut("Nhập", nhap, { kieu: "nut-xac-nhan" }), dem = h("span", { class: "nho" }), tatCa = r.nhom.flatMap((n) => n.muc);
    const capNhat = () => {
      const ds = tatCa.filter((m) => chon.has(m.khoa));
      nutNhap.disabled = !ds.length;
      dem.textContent = ds.length ? `Đã tích ${so(ds.length)} mục, ${coDoc(ds.reduce((t, m) => t + m.co, 0))}` : "Chưa tích mục nào";
      veLai.forEach((f) => f());
    };
    const dat = (ds, bat) => { ds.forEach((m) => (bat ? chon.add(m.khoa) : chon.delete(m.khoa))); capNhat(); };
    const huy = (m) => { const [chu, kieu] = m.kin ? ["Có khoá, không mang", "loi"] : { co: ["Đã có ở Zero", "tot"], doi: ["Javis đã sửa", "cho"], bo: ["Đã xoá ở Zero", ""] }[m.la] || (m.xa ? ["Chưa tải về máy", "cho"] : []); return chu && h("span", { class: "huy " + kieu }, chu); };

    function dong(m) {
      const o = h("input", { type: "checkbox", disabled: !duoc(m), checked: chon.has(m.khoa), onchange: () => dat([m], o.checked) });
      veLai.push(() => { o.checked = chon.has(m.khoa); });
      return h("li", { class: "nj-dong" }, h("label", { class: "o-chon" }, o, h("span", { class: "nj-chu" }, h("span", {}, m.ten), m.mo_ta && h("span", { class: "nho" }, m.mo_ta))), huy(m), nut("Xem", () => xem(m), { kieu: "nut-chu", "aria-label": "Xem " + m.ten }));
    }
    async function xem(m) {
      const o = h("pre", { class: "nj-xem", tabindex: "0" }, "Đang mở");
      hop(m.ten, o);
      try { o.textContent = (await goi("POST", "/nhap-javis/xem", { thu_muc: r.duong, khoa: m.khoa })).chu; } catch (e) { o.replaceWith(khoiLoi(e)); }
    }
    // Một khối tích được cả lượt; bấm mở mới dựng các dòng bên trong, vài nghìn tệp cũng không nặng trang.
    function khoi(ten, ghi, muc, con) {
      const nen = muc.filter((m) => duoc(m) && !m.xa && m.la !== "bo"), than = h("div", { class: "khoi" });
      const o = h("input", { type: "checkbox", "aria-label": "Tích hết " + ten, disabled: !nen.length, onchange: () => dat(nen, o.checked) }), sl = h("span", { class: "nho" });
      const veO = () => { const n = muc.filter((m) => chon.has(m.khoa)).length; o.checked = n > 0 && n >= nen.length; o.indeterminate = n > 0 && !o.checked; sl.textContent = n ? `${so(n)} trên ${so(muc.length)}` : so(muc.length); };
      veLai.push(veO); veO();
      const mo = () => {
        if (con) return than.replaceChildren(...con());
        const ds = h("ul", {}), tim = h("input", { type: "search", placeholder: "Lọc theo tên", "aria-label": "Lọc " + ten, oninput: () => veDs(MOI_LAN) });
        const veDs = (toi) => { const k = thuong(tim.value.trim()), hop_ = muc.filter((m) => thuong(m.ten + " " + m.mo_ta).includes(k)); ds.replaceChildren(...hop_.slice(0, toi).map(dong), ...(hop_.length > toi ? [h("li", {}, nut(`Xem thêm ${so(Math.min(MOI_LAN, hop_.length - toi))} trong ${so(hop_.length - toi)} mục còn lại`, () => veDs(toi + MOI_LAN), { kieu: "nut-chu" }))] : [])); };
        veDs(MOI_LAN);
        than.replaceChildren(...(muc.length > 12 ? [tim] : []), ds);
      };
      return h("div", { class: "nj-khoi" }, h("label", { class: "o-chon" }, o, h("strong", {}, ten), sl), ghi && h("p", { class: "nho" }, ghi), h("details", { class: "nho", ontoggle: (e) => { if (e.target.open && !than.children.length) mo(); } }, h("summary", {}, con ? "Xem từng thư mục" : "Xem từng mục"), than));
    }
    const nhom = (n) => {
      const thu = Map.groupBy(n.muc, (m) => (m.khoa.includes("/") ? m.khoa.split("/")[0] : "Ngoài thư mục")), chia = ["ghi_chu", "tep"].includes(n.ma) && thu.size > 1;
      return h("section", { class: "the-kinh" }, khoi(n.ten, n.ghi, n.muc, chia && (() => [...thu].sort(([a], [b]) => a.localeCompare(b, "vi", { numeric: true })).map(([t, ds]) => khoi(t, "", ds)))));
    };
    async function nhap() {
      nutNhap.disabled = true;
      try { await goi("POST", "/nhap-javis", { thu_muc: r.duong, chon: [...chon] }); oQuet.replaceChildren(); await napLan(); oLan.scrollIntoView({ block: "nearest" }); } catch (e) { baoLoi(e); nutNhap.disabled = false; }
    }
    nutChon.lastChild.data = "Chọn thư mục khác"; nutChon.classList.remove("nut-xac-nhan");
    oQuet.replaceChildren(h("div", { class: "ud-dau nj-dau" }, h("div", {}, h("h2", {}, r.ten), h("p", { class: "nho" }, r.duong)), nut("Tích hết", () => dat(tatCa.filter((m) => duoc(m) && !m.xa && m.la !== "bo"), true))),
      ...r.nhom.map(nhom), ...(r.khong.length ? [h("section", { class: "the-kinh khoi" }, h("h2", {}, "Không mang sang"), r.khong.map((k) => h("details", { class: "nho" }, h("summary", {}, `${k.vi_sao}: ${so(k.ten.length)}`), h("ul", { class: "tm-ds" }, k.ten.map((t) => h("li", {}, t))))))] : []),
      h("div", { class: "nj-chan" }, dem, nutNhap));
    capNhat();
  }

  // ---------- các lần nhập ----------
  function motLan(l) {
    const dang = l.trang_thai === "dang" || l.trang_thai === "dang_bo", kq = l.kq, moi = Object.keys(NHOM).filter((k) => kq.moi?.[k]).map((k) => [k, kq.moi[k]]);
    const nhieu = (chu, ds) => ds?.length > 0 && h("details", { class: "nho" }, h("summary", {}, `${chu}: ${so(ds.length)}`), h("ul", { class: "tm-ds" }, ds.map((t) => h("li", {}, t))));
    const dau = { dang: ["Đang nhập", "cho"], dang_bo: ["Đang hoàn tác", "cho"], xong: ["Đã nhập", "tot"], dut: ["Dừng giữa chừng", "loi"], bo: ["Đã hoàn tác", ""] }[l.trang_thai];
    return h("section", { class: "the-kinh khoi", "aria-live": dang ? "polite" : null }, h("div", { class: "ud-dau" }, h("div", {}, h("h2", {}, l.nguon.split(/[\\/]/).pop()), h("p", { class: "nho" }, `${lucNao(l.luc, true)} · ${l.nguon}`)), h("span", { class: "huy " + dau[1] }, dau[0])),
      dang && [h("progress", { max: String(l.tong || 1), value: l.xong }), h("p", { class: "nho" }, `${so(l.xong)} trên ${so(l.tong)} mục. Đóng trang này thì Zero vẫn làm tiếp.`)],
      !dang && l.trang_thai !== "bo" && h("p", {}, moi.length ? "Mang sang " + moi.map(([k, n]) => `${so(n)} ${NHOM[k]}`).join(", ") + "." : "Không có mục nào mới.", kq.co > 0 && ` ${so(kq.co)} mục đã có từ trước nên bỏ qua.`, kq.cap_nhat > 0 && ` ${so(kq.cap_nhat)} mục cập nhật theo bản mới ở Javis.`),
      l.trang_thai === "dut" && h("p", {}, (kq.loi || "Zero tắt lúc đang làm.") + " Quét lại rồi nhập tiếp, mục đã xong không bị trùng."),
      l.trang_thai === "bo" && h("p", {}, `Đã bỏ ${so(kq.da_bo || 0)} mục.`),
      l.trang_thai === "xong" && moi.some(([k]) => k === "viec") && h("p", { class: "nho" }, "Việc theo lịch đang tắt. Tắt việc đó bên Javis rồi mới bật ở trang ", h("a", { href: "#/viec" }, "Việc"), ", để không chạy hai lần."),
      nhieu("Không mang vì có vẻ chứa khoá, mật khẩu", kq.kin), nhieu(l.trang_thai === "bo" ? "Giữ lại vì đã sửa ở Zero" : "Giữ bản ở Zero vì đã sửa ở cả hai bên", kq.giu), nhieu("Không đọc được", kq.hong),
      ["xong", "dut"].includes(l.trang_thai) && moi.length > 0 && h("div", { class: "hang" }, nut("Hoàn tác lần nhập này", () => hoiXoa("Hoàn tác lần nhập này?", "Mọi thứ lần này mang sang sẽ bỏ khỏi Zero, trừ thứ anh chị đã sửa. Bản ở Javis vẫn còn nguyên, nhập lại lúc nào cũng được.", "Hoàn tác", async () => { await goi("DELETE", "/nhap-javis/" + l.ma); await napLan(); }), { bt: "thu_lai" })));
  }
  async function napLan() {
    let ds;
    try { ds = await lay("/nhap-javis"); } catch (e) { return oLan.replaceChildren(khoiLoi(e, napLan)); }
    const cu = ds.filter((l, i) => i > 0 && !l.trang_thai.startsWith("dang"));
    oLan.replaceChildren(...ds.filter((l) => !cu.includes(l)).map(motLan), ...(cu.length ? [h("details", { class: "nho nj-cu" }, h("summary", {}, `Các lần trước: ${cu.length}`), h("div", { class: "ds-the" }, cu.map(motLan)))] : []));
    if (goc.isConnected && ds.some((l) => l.trang_thai.startsWith("dang"))) setTimeout(napLan, 500);
  }
  await napLan();
}

export const trang = [{ ma: "nhap-javis", ten: "Nhập từ Javis", bt: "nhap_vao", nhom: "nao", thu: 85, chiChu: true, ve }];
