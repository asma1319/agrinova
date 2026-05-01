const CACHE_NAME = 'agrinova-cache-v1';
const urlsToCache = [
  '/',
  '/static/manifest.json',
  '/static/images/bg.png',
  '/static/images/about.png',
  '/static/images/service1.png',
  '/static/images/service2.png',
  '/static/images/service3.png',
  '/static/images/service4.png'
];

self.addEventListener('install', event => {
  event.waitUntil(
    caches.open(CACHE_NAME)
      .then(cache => {
        return cache.addAll(urlsToCache);
      })
  );
});

self.addEventListener('fetch', event => {
  event.respondWith(
    caches.match(event.request)
      .then(response => {
        // Cache hit - return response
        if (response) {
          return response;
        }
        return fetch(event.request).catch(() => {
            // Fallback for offline mode if fetch fails
            if (event.request.mode === 'navigate') {
                return caches.match('/');
            }
        });
      }
    )
  );
});
