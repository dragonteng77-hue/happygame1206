/**
 * ==========================================
 *  Service Worker — 生日蛋糕大作戰 PWA
 *  功能：靜態資源離線快取、CDN 資源背景更新
 *  提醒：修改任何資源後，請將 CACHE_NAME 版本號 +1
 * ==========================================
 */

// 快取版本（更新內容時請改版本號，觸發使用者端快取更新）
const CACHE_NAME = 'cake-party-v1';

// 安裝階段預先快取的同源核心資源
const PRECACHE_ASSETS = [
    './',
    './index.html',
    './manifest.json',
    './icons/icon-192x192.png',
    './icons/icon-512x512.png'
];

/**
 * 安裝：寫入核心快取後立即啟用新版 SW
 */
self.addEventListener('install', (event) => {
    event.waitUntil(
        caches.open(CACHE_NAME)
            .then((cache) => cache.addAll(PRECACHE_ASSETS))
            .then(() => self.skipWaiting())
            .catch((err) => console.warn('[SW] 預快取失敗:', err))
    );
});

/**
 * 啟用：清除所有舊版快取，接管所有用戶端分頁
 */
self.addEventListener('activate', (event) => {
    event.waitUntil(
        caches.keys()
            .then((cacheNames) =>
                Promise.all(
                    cacheNames
                        .filter((name) => name !== CACHE_NAME)
                        .map((name) => caches.delete(name))
                )
            )
            .then(() => self.clients.claim())
    );
});

/**
 * 攔截網路請求
 *  - 同源資源：Cache First（優先離線快取，背景補更新）
 *  - 跨域 CDN（Three.js、字體）：Stale-While-Revalidate
 *  - 頁面導覽離線時：回退到首頁 index.html
 */
self.addEventListener('fetch', (event) => {
    const request = event.request;

    // 僅處理 GET 請求，其餘交給瀏覽器預設行為
    if (request.method !== 'GET') return;

    const url = new URL(request.url);
    const isSameOrigin = url.origin === self.location.origin;

    // ===== 同源資源：Cache First =====
    if (isSameOrigin) {
        event.respondWith(
            caches.match(request, { ignoreSearch: true })
                .then((cached) => {
                    if (cached) {
                        // 命中快取：背景重新抓取最新版本更新快取
                        fetch(request)
                            .then((networkRes) => {
                                if (networkRes && networkRes.status === 200) {
                                    caches.open(CACHE_NAME)
                                        .then((cache) => cache.put(request, networkRes.clone()));
                                }
                            })
                            .catch(() => { /* 離線時忽略背景更新失敗 */ });
                        return cached;
                    }

                    // 無快取：發起網路請求並寫入快取
                    return fetch(request).then((networkRes) => {
                        if (networkRes && networkRes.status === 200) {
                            const clone = networkRes.clone();
                            caches.open(CACHE_NAME).then((cache) => cache.put(request, clone));
                        }
                        return networkRes;
                    });
                })
                .catch(() => {
                    // 離線且無快取：頁面導覽回退首頁
                    if (request.mode === 'navigate') {
                        return caches.match('./index.html');
                    }
                })
        );
        return;
    }

    // ===== 跨域 CDN 資源：Stale-While-Revalidate =====
    event.respondWith(
        caches.match(request).then((cached) => {
            const networkFetch = fetch(request)
                .then((networkRes) => {
                    if (networkRes && (networkRes.status === 200 || networkRes.type === 'opaque')) {
                        const clone = networkRes.clone();
                        caches.open(CACHE_NAME).then((cache) => cache.put(request, clone));
                    }
                    return networkRes;
                })
                .catch(() => cached); // 離線時回傳既有快取

            return cached || networkFetch;
        })
    );
});
