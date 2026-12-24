// Đặt tông màu trước khi trang vẽ, để không nháy. Mặc định là tối như DESIGN.md.
(() => {
  const may = matchMedia("(prefers-color-scheme: light)");
  const ve = () => {
    const chon = localStorage.getItem("zero.tong") || document.documentElement.dataset.tong || "toi";
    document.documentElement.dataset.theme = chon === "sang" || (chon === "may" && may.matches) ? "light" : "dark";
    document.querySelector("meta[name=theme-color]")?.setAttribute("content", document.documentElement.dataset.theme === "light" ? "#fbf9f7" : "#0e0e16");
    dispatchEvent(new Event("tong"));
  };
  window.datTong = (t) => { localStorage.setItem("zero.tong", t); ve(); };
  may.addEventListener("change", ve);
  ve();
  // Trình duyệt mời cài đúng một lần, sớm hơn lúc các mảng được nạp: giữ lời mời lại cho nút Cài ở Cài đặt
  addEventListener("beforeinstallprompt", (e) => { e.preventDefault(); window.moiCai = e; dispatchEvent(new Event("moi-cai")); });
})();
