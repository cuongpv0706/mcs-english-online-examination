// Service worker MCE: mạng ưu tiên (luôn lấy bản mới nhất), mất mạng thì dùng bản đã lưu.
// Chỉ xử lý yêu cầu GET cùng domain; Firebase, Google, CDN... đi thẳng ra mạng, không cache.
const CACHE = "mce-shell-v2";
self.addEventListener("install", (e) => { self.skipWaiting(); });
self.addEventListener("activate", (e) => {
  e.waitUntil(caches.keys().then((ks) => Promise.all(ks.filter((k) => k !== CACHE).map((k) => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener("fetch", (e) => {
  const r = e.request;
  if (r.method !== "GET") return;
  const u = new URL(r.url);
  if (u.origin !== location.origin) return;
  // Thư viện, biểu tượng: lấy ngay từ bộ nhớ máy rồi cập nhật ngầm (mở lần sau nhanh hơn)
  if (/\/(vendor|icons)\//.test(u.pathname)) {
    e.respondWith(caches.open(CACHE).then((ch) => ch.match(r).then((m) => {
      const net = fetch(r).then((res) => { if (res && res.ok) ch.put(r, res.clone()); return res; }).catch(() => m);
      return m || net;
    })));
    return;
  }
  e.respondWith(
    fetch(r).then((res) => {
      if (res && res.ok) { const c = res.clone(); caches.open(CACHE).then((ch) => ch.put(r, c)); }
      return res;
    }).catch(() => caches.match(r).then((m) => m || (r.mode === "navigate" ? caches.match("./") || caches.match("index.html") : undefined)))
  );
});
