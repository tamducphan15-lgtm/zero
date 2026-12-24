// Giao diện riêng của người dùng, đặt trước khi trang vẽ để không nháy: tông, màu nhấn, cỡ chữ, bề rộng cột. Bản gốc nằm ở máy chủ (mảng `giao_dien`), đây là bản nhớ của trình duyệt.
// Mặc định là tối, màu cam, chữ vừa như DESIGN.md. Mỗi lần vẽ lại phát sự kiện `tong`.
(() => {
  const may = matchMedia("(prefers-color-scheme: light)"), goc = document.documentElement, doc = (k) => { try { return JSON.parse(localStorage.getItem(k)) || {}; } catch { return {}; } };
  const mep = localStorage.getItem("zero.lv_mep"); // linh vật lần trước đứng mép nào: chừa dải cho nó ngay, không đợi nó nạp xong rồi mới xô trang đi 60px
  if (mep === "phai" || mep === "trai") goc.classList.add("lv-" + mep, "lv-co");
  const g = window.giaoDien = {
    dat: doc("zero.giao_dien"), cot: doc("zero.cot"),
    luu: null, hong: null, lan: 0, // mảng giao_dien đặt vào: gửi phần vừa đổi lên máy chủ; báo khi không gửi được
    ve() {
      const chon = localStorage.getItem("zero.tong") || goc.dataset.tong || "toi", { mau, co } = g.dat;
      goc.dataset.theme = chon === "sang" || (chon === "may" && may.matches) ? "light" : "dark";
      document.querySelector("meta[name=theme-color]")?.setAttribute("content", goc.dataset.theme === "light" ? "#fbf9f7" : "#0e0e16");
      mau && mau !== "cam" ? (goc.dataset.mau = mau) : delete goc.dataset.mau;
      co && co !== "vua" ? (goc.dataset.co = co) : delete goc.dataset.co;
      dispatchEvent(new Event("tong"));
    },
    veCot() { for (const k of ["ben", "ds", "xem"]) g.cot[k] ? goc.style.setProperty(`--cot-${k}`, g.cot[k] + "px") : goc.style.removeProperty(`--cot-${k}`); },
    // d: trọn bộ lựa chọn máy chủ vừa trả
    nhan(d) {
      g.dat = d;
      localStorage.setItem("zero.giao_dien", JSON.stringify(d));
      if (d.tong) localStorage.setItem("zero.tong", d.tong);
      g.ve();
    },
    // Đổi thấy ngay rồi mới gửi đi. Giá trị trống là về như ban đầu
    doi(moi) {
      const cu = { ...g.dat, tong: localStorage.getItem("zero.tong") || "toi" };
      g.nhan(Object.fromEntries(Object.entries({ ...g.dat, ...moi }).filter(([, v]) => v !== "")));
      const lan = ++g.lan; // đổi liền mấy lần thì chỉ nghe câu trả lời của lần cuối
      return g.luu?.(moi).then((d) => { if (lan === g.lan) g.nhan(d); }, (e) => { if (lan === g.lan) g.nhan(cu); g.hong(e); });
    },
  };
  window.datTong = (tong) => g.doi({ tong });
  may.addEventListener("change", g.ve);
  g.veCot(); g.ve();
  // Trình duyệt mời cài đúng một lần, sớm hơn lúc các mảng được nạp: giữ lời mời lại cho nút Cài ở Cài đặt
  addEventListener("beforeinstallprompt", (e) => { e.preventDefault(); window.moiCai = e; dispatchEvent(new Event("moi-cai")); });
})();
