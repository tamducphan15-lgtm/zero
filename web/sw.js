// Thợ của ứng dụng: nhận thông báo đẩy, và giữ vỏ trang để lúc mất mạng còn mở ra được.
// Tệp có dấu của chính nội dung nó trong địa chỉ (`?v=`, máy chủ gắn) thì bản giữ lại dùng được ngay, khỏi hỏi. Mọi thứ khác luôn hỏi máy chủ trước, bản giữ lại chỉ dùng khi không hỏi được, nên không bao giờ kẹt bản cũ.
// Mỗi tệp giữ một bản: tệp có dấu mới thì thay bản cũ. Không giữ thứ gì ở /api: chat và tệp không nằm lại trên máy lạ.
const KHO = "vo";

addEventListener("install", () => skipWaiting());
addEventListener("activate", (e) => e.waitUntil(clients.claim()));

addEventListener("fetch", (e) => {
  const u = new URL(e.request.url);
  if (e.request.method !== "GET" || u.origin !== location.origin || !(u.pathname === "/" || u.pathname.startsWith("/web/"))) return;
  e.respondWith((async () => {
    const kho = await caches.open(KHO), khoa = u.origin + u.pathname;
    const cu = await kho.match(khoa);
    if (cu && cu.url === u.href && cu.headers.get("Cache-Control")?.includes("immutable")) return cu;
    let tra;
    try { tra = await fetch(e.request); } catch { tra = null; }
    if (tra?.ok) e.waitUntil(kho.put(khoa, tra.clone()));
    return tra && tra.status < 500 ? tra : cu || tra || Response.error();
  })());
});

addEventListener("push", (e) => {
  const t = e.data.json();
  e.waitUntil(registration.showNotification(t.tieu_de, { body: t.chu, tag: t.nhan, renotify: true, requireInteraction: t.giu, lang: "vi", icon: "/web/anh/bieu-tuong-192.png", badge: "/web/anh/huy-hieu.png", data: { di: t.di, nao: t.nao } }));
});

addEventListener("notificationclick", (e) => {
  e.notification.close();
  const { di, nao } = e.notification.data;
  e.waitUntil((async () => {
    const mo = (await clients.matchAll({ type: "window", includeUncontrolled: true })).find((c) => new URL(c.url).pathname === "/");
    if (!mo) return clients.openWindow("/" + (nao ? "?nao=" + nao : "") + di);
    mo.postMessage({ di, nao });
    return mo.focus();
  })());
});
