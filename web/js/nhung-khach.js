// Chạy trên website của tiệm: một nút tròn ở góc, bấm thì mở khung chat của Zero. Không đọc gì của website.
(() => {
  const goc = new URL(document.currentScript.src).origin;
  if (document.getElementById("zero-khung-chat")) return;
  const nut = document.createElement("button"), khung = document.createElement("iframe");
  nut.id = "zero-khung-chat"; nut.type = "button"; nut.setAttribute("aria-label", "Mở khung chat"); nut.setAttribute("aria-expanded", "false");
  nut.innerHTML = '<svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg>';
  nut.style.cssText = "position:fixed;right:18px;bottom:18px;z-index:2147483000;width:56px;height:56px;display:grid;place-items:center;border:0;border-radius:50%;background:#B5552F;color:#fff;box-shadow:0 4px 20px rgba(0,0,0,.16);cursor:pointer";
  khung.title = "Khung chat";
  khung.style.cssText = "display:none;position:fixed;right:18px;bottom:86px;z-index:2147483000;width:min(380px,calc(100vw - 24px));height:min(560px,calc(100dvh - 110px));border:0;border-radius:16px;box-shadow:0 0 0 1px rgba(31,30,29,.12),0 4px 20px rgba(0,0,0,.12);background:#FAF9F5";
  const mo = (co) => { if (co && !khung.src) khung.src = goc + "/s/khung/{MA}"; khung.style.display = co ? "block" : "none"; nut.setAttribute("aria-expanded", String(co)); nut.setAttribute("aria-label", co ? "Đóng khung chat" : "Mở khung chat"); };
  nut.onclick = () => mo(khung.style.display === "none");
  addEventListener("message", (e) => { if (e.origin === goc && e.source === khung.contentWindow && e.data === "zero-dong") mo(false); });
  document.body.append(khung, nut);
})();
