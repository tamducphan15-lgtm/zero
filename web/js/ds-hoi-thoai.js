// Cột các cuộc trò chuyện: tìm, mở, đổi tên tại chỗ, xoá có hoàn tác.
import { h, bieu, nut, nutHinh, bao, baoLoi, lucNao } from "./dom.js";
import { goi, lay } from "./goi.js";

const CHUA_TEN = "Cuộc trò chuyện mới";

// baoTen(ten): tên cuộc đang mở, để thanh trên hiện theo
export function taoDsHoiThoai(moCuoc, baoTen) {
  let ds = [], cua = null, chon = null, // cua: đang xem các cuộc với chuyên gia này, trống là với Zero
     tenChon = null, hen = 0, lanTai = 0, dangSua = null;
  const oTim = h("input", { type: "search", placeholder: "Tìm cuộc trò chuyện", "aria-label": "Tìm cuộc trò chuyện", oninput: () => { clearTimeout(hen); hen = setTimeout(lamMoi, 200); } });
  const khung = h("div", { class: "ht-ds" });
  const nutMoi = nut("Cuộc mới", () => moCuoc(cua ? "cg." + cua.ma : null), { bt: "them", kieu: "nut-moi" });
  const oCua = h("div", { class: "ht-cua", hidden: true });
  const el = h("aside", { class: "cot-ht", "aria-label": "Các cuộc trò chuyện" }, oCua, nutMoi, oTim, khung);

  const tim = (ma) => ds.find((c) => c.ma === ma);
  // Thay bằng bản mới chứ không sửa vào `c`: dòng đang đổi tên còn cần tên cũ để trả lại khi lỗi.
  function datTen(ma, ten) {
    ds = ds.map((c) => (c.ma === ma ? { ...c, ten } : c));
    if (ma === chon) tenChon = ten;
    if (dangSua === null) ve();
  }
  const nhom = (luc) => { const c = Math.round((new Date().setHours(0, 0, 0, 0) - new Date(luc).setHours(0, 0, 0, 0)) / 864e5); return c <= 0 ? "Hôm nay" : c === 1 ? "Hôm qua" : c <= 7 ? "7 ngày qua" : "Cũ hơn"; };

  function veDong(c) {
    const ten = c.ten || CHUA_TEN;
    if (dangSua === c.ma) {
      let xong = false;
      const o = h("input", { type: "text", value: c.ten || "", "aria-label": "Tên mới", maxlength: "200", class: "ht-sua" });
      const thoi = async (ghi) => {
        if (xong) return; xong = true; dangSua = null;
        const moi = o.value.trim();
        if (!ghi || !moi || moi === c.ten) return ve();
        datTen(c.ma, moi);
        try { await goi("PATCH", "/hoi-thoai/" + encodeURIComponent(c.ma), { ten: moi }); } catch (e) { datTen(c.ma, c.ten); baoLoi(e); }
        lamMoi(); // danh sách tải lại lúc đang gõ còn mang tên cũ
      };
      o.addEventListener("keydown", (e) => { if (e.isComposing) return; if (e.key === "Enter") thoi(true); if (e.key === "Escape") { e.stopPropagation(); thoi(false); } });
      o.addEventListener("blur", () => thoi(true));
      setTimeout(() => { o.focus(); o.select(); });
      return h("li", { class: "ht-dong" }, o);
    }
    return h("li", { class: "ht-dong" + (c.ma === chon ? " dang-chon" : "") },
      h("a", { href: "#/tro-chuyen/" + encodeURIComponent(c.ma), title: ten, "aria-current": c.ma === chon ? "page" : null },
        h("span", { class: "ht-ten" }, ten), c.dang_chay ? h("span", { class: "ht-chay" }, h("i"), "Đang làm") : h("span", { class: "ht-luc" }, [!cua && c.chuyen_gia, lucNao(c.luc)].filter(Boolean).join(" · "))),
      !cua?.phong && h("span", { class: "ht-nut" }, nutHinh("sua", "Đổi tên " + ten, () => { dangSua = c.ma; ve(); }), nutHinh("xoa", "Xoá " + ten, () => xoa(c))));
  }

  function ve() {
    const cuon = khung.scrollTop, con = [];
    let ten = "", ul;
    for (const c of ds) {
      const n = nhom(c.luc);
      if (n !== ten) con.push(h("h3", {}, (ten = n)), (ul = h("ul", {})));
      ul.append(veDong(c));
    }
    khung.replaceChildren(...(con.length ? con : [h("p", { class: "nho giua" }, oTim.value ? "Không thấy cuộc nào khớp." : "Chưa có cuộc nào.")]));
    khung.scrollTop = cuon;
    if (chon) baoTen((tenChon = tim(chon)?.ten || tenChon) || CHUA_TEN);
  }

  async function xoa(c) {
    const duong = "/hoi-thoai/" + encodeURIComponent(c.ma), dangMo = c.ma === chon;
    try { await goi("DELETE", duong); } catch (e) { return baoLoi(e); }
    ds = ds.filter((x) => x !== c); ve();
    if (dangMo) moCuoc(cua ? "cg." + cua.ma : null);
    bao(`Đã xoá "${(c.ten || CHUA_TEN).slice(0, 40)}"`, { hoanTac: async () => { await goi("POST", duong + "/lay-lai"); await lamMoi(); if (dangMo) moCuoc(c.ma); } });
  }

  async function lamMoi() {
    const lan = ++lanTai;
    try {
      const r = cua?.phong ? (await lay("/team")).ds.map((p) => ({ ma: p.ma, ten: p.ten, luc: p.luc, dang_chay: p.dang })) : await lay((cua ? `/chuyen-gia/${cua.ma}/cuoc` : "/hoi-thoai") + "?tim=" + encodeURIComponent(oTim.value.trim()));
      if (lan !== lanTai) return;
      ds = r.map((c) => ({ ...c, ma: String(c.ma) })); if (dangSua === null) ve();
    } catch (e) { if (lan === lanTai && !ds.length && e.ma !== 401) khung.replaceChildren(h("p", { class: "nho giua" }, e.loi), nut("Thử lại", lamMoi)); }
  }
  // Cuộc khác còn chạy nền thì lâu lâu xem lại để dấu "Đang làm" tắt đúng lúc.
  setInterval(() => { if (!document.hidden && ds.some((c) => c.dang_chay && c.ma !== chon)) lamMoi(); }, 4000);

  return {
    el, lamMoi, datTen,
    cua(c) {
      if (c?.ma === cua?.ma) return;
      cua = c; ds = []; oTim.value = "";
      oCua.hidden = !c; nutMoi.hidden = oTim.hidden = !!c?.phong;
      oCua.replaceChildren(...(c ? [h("a", { class: "nut-chu", href: "#/tro-chuyen" }, bieu("mui_ten", 14), "Về Zero"), h("strong", {}, c.ten)] : []));
      khung.replaceChildren(); lamMoi();
    },
    chon(ma) { if (ma !== chon) tenChon = null; chon = ma; if (dangSua === null) ve(); },
    dangChay(ma, co) { const c = tim(ma); if (c && c.dang_chay !== co) { c.dang_chay = co; if (dangSua === null) ve(); } },
  };
}
