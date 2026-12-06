// 快取版本（修改資源後請更新版本號，觸發使用者端更新）
const CACHE_NAME = 'pwa-rwd-v1';
// 預先快取的靜態資源清單
const ASSETS_TO_CACHE = [
    './',
    './index.html',
    './manifest.json',
    './icons/icon-192x192.png',
    './icons/icon-512x512.png'
];

// 安裝階段：寫入靜態資源快取
self.addEventListener('install', (event) => {
    event.waitUntil(
        caches.open(CACHE_NAME)
            .then((cache) => {
                console.log('[SW] 快取靜態資源中...');
                return cache.addAll(ASSETS_TO_CACHE);
            })
            .then(() => self.skipWaiting()) // 立即啟用新版 Service Worker
    );
});

// 啟用階段：清理過期的舊版快取
self.addEventListener('activate', (event) => {
    event.waitUntil(
        caches.keys().then((cacheNames) => {
            return Promise.all(
                cacheNames
                    .filter(name => name !== CACHE_NAME)
                    .map(name => caches.delete(name))
            );
        }).then(() => self.clients.claim())
    );
});

// 攔截網路請求：優先回傳快取，無快取則發起請求並動態快取
self.addEventListener('fetch', (event) => {
    event.respondWith(
        caches.match(event.request)
            .then((cachedResponse) => {
                // 命中快取直接回傳，否則發起網路請求
                if (cachedResponse) return cachedResponse;

                return fetch(event.request).then((networkResponse) => {
                    // 請求成功且狀態為 200 時，動態加入快取
                    if (networkResponse && networkResponse.status === 200) {
                        const responseClone = networkResponse.clone();
                        caches.open(CACHE_NAME).then((cache) => {
                            cache.put(event.request, responseClone);
                        });
                    }
                    return networkResponse;
                });
            }).catch(() => {
                // 離線且無快取時，回傳首頁作為備用
                return caches.match('./index.html');
            })
    );
});
