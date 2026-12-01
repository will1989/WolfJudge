const CACHE = 'wolf-guide-v4';
const ASSETS = ['./', './index.html', './manifest.webmanifest', './icon.svg', './vendor/pdf-lib.min.js', './vendor/html2canvas.min.js'];

self.addEventListener('install', (e) => {
  e.waitUntil(
    caches.open(CACHE).then((c) => c.addAll(ASSETS)).then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', (e) => {
  e.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k)))
    ).then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (e) => {
  if (e.request.method !== 'GET') return;
  const url = new URL(e.request.url);
  // 只接管 http/https 请求；chrome-extension / data / blob 等协议（常见于
  // 浏览器扩展注入脚本）一律放行，不尝试缓存，否则 Cache.put 会抛 TypeError
  if (url.protocol !== 'http:' && url.protocol !== 'https:') return;

  // 导航请求（HTML 页面）走网络优先，确保重新部署后用户拿到最新内容
  const isNavigation = e.request.mode === 'navigate' || url.pathname.endsWith('.html');
  if (isNavigation) {
    e.respondWith(
      fetch(e.request)
        .then((resp) => {
          const copy = resp.clone();
          caches.open(CACHE).then((c) => c.put(e.request, copy)).catch(() => {});
          return resp;
        })
        .catch(() => caches.match(e.request).then((c) => c || caches.match('./index.html')))
    );
    return;
  }
  // 其余同源静态资源（图标/清单）走缓存优先，仅缓存 http(s) 的基本响应
  e.respondWith(
    caches.match(e.request).then((cached) => {
      if (cached) return cached;
      return fetch(e.request)
        .then((resp) => {
          if (resp && resp.status === 200 && resp.type === 'basic') {
            const copy = resp.clone();
            caches.open(CACHE).then((c) => c.put(e.request, copy)).catch(() => {});
          }
          return resp;
        })
        .catch(() => cached);
    })
  );
});
