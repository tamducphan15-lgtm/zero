// Giao diện riêng của người dùng, đặt trước khi trang vẽ để không nháy: tông, màu nhấn, cỡ chữ, bề rộng cột. Bản gốc nằm ở máy chủ (mảng `giao_dien`), đây là bản nhớ của trình duyệt.
// Mặc định là theo máy, màu cam đất nung, chữ vừa như DESIGN.md. Mỗi lần vẽ lại phát sự kiện `tong`.
(() => {
  const may = matchMedia("(prefers-color-scheme: light)"), goc = document.documentElement, doc = (k) => { try { return JSON.parse(localStorage.getItem(k)) || {}; } catch { return {}; } };
  const g = window.giaoDien = {
    dat: doc("zero.giao_dien"), cot: doc("zero.cot"),
    luu: null, hong: null, lan: 0, // mảng giao_dien đặt vào: gửi phần vừa đổi lên máy chủ; báo khi không gửi được
    ve() {
      const chon = localStorage.getItem("zero.tong") || goc.dataset.tong || "may", { mau, co } = g.dat;
      goc.dataset.theme = chon === "sang" || (chon === "may" && may.matches) ? "light" : "dark";
      document.querySelector("meta[name=theme-color]")?.setAttribute("content", goc.dataset.theme === "light" ? "#FAF9F5" : "#262624");
      mau && mau !== "cam" ? (goc.dataset.mau = mau) : delete goc.dataset.mau;
      co && co !== "vua" ? (goc.dataset.co = co) : delete goc.dataset.co;
      dispatchEvent(new Event("tong"));
    },
    veCot() { if (g.cot.ben) g.cot.ben = Math.min(360, Math.max(240, g.cot.ben)); for (const k of ["ben", "xem"]) g.cot[k] ? goc.style.setProperty(`--cot-${k}`, g.cot[k] + "px") : goc.style.removeProperty(`--cot-${k}`); },
    // d: trọn bộ lựa chọn máy chủ vừa trả. Y như đang dùng thì không vẽ lại: khối Giao diện đang mở mà thay hết nút dưới tay người ta là bấm hụt
    nhan(d) {
      const gon = (x) => JSON.stringify(Object.entries(x).filter(([, v]) => v && (typeof v === "string" || Object.keys(v).length)).sort()), nhuCu = gon(d) === gon(g.dat) && (!d.tong || d.tong === localStorage.getItem("zero.tong"));
      g.dat = d;
      localStorage.setItem("zero.giao_dien", JSON.stringify(d));
      if (d.tong) localStorage.setItem("zero.tong", d.tong);
      if (!nhuCu) g.ve();
    },
    // Đổi thấy ngay rồi mới gửi đi. Giá trị trống là về như ban đầu
    doi(moi) {
      const cu = { ...g.dat, tong: localStorage.getItem("zero.tong") || "may" };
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
