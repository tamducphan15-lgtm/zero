// Đặt tông màu trước khi trang vẽ, để không nháy. Mặc định là tối như DESIGN.md.
(() => {
  const may = matchMedia("(prefers-color-scheme: light)");
  const ve = () => {
    const chon = localStorage.getItem("zero.tong") || document.documentElement.dataset.tong || "toi";
    document.documentElement.dataset.theme = chon === "sang" || (chon === "may" && may.matches) ? "light" : "dark";
    dispatchEvent(new Event("tong"));
  };
  window.datTong = (t) => { localStorage.setItem("zero.tong", t); ve(); };
  may.addEventListener("change", ve);
  ve();
})();
