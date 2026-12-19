const CACHE_NAME = "aol-course-map-v22";
const CACHE_PREFIX = "aol-course-map-";

const CORE_ASSETS = [
  "/",
  "/index.html",
  "/manifest.json",
  "/courses_for_map_final.json",
  "/ashrams.json",
  "/ashram_programs.json",
  "/ashram-landmark.jpg",
  "/icons/icon-192.png",
  "/icons/icon-512.png"
];

const CORE_ASSET_PATHS = new Set(CORE_ASSETS);

self.addEventListener("install", event => {
  event.waitUntil(
    caches.open(CACHE_NAME).then(cache => cache.addAll(CORE_ASSETS))
  );
  self.skipWaiting();
});

self.addEventListener("activate", event => {
  event.waitUntil(
    caches.keys().then(keys =>
      Promise.all(
        keys
          .filter(key => key.startsWith(CACHE_PREFIX) && key !== CACHE_NAME)
          .map(key => caches.delete(key))
      )
    )
  );
  self.clients.claim();
});

self.addEventListener("fetch", event => {
  if (event.request.method !== "GET") return;

  const requestUrl = new URL(event.request.url);

  // Do not cache third-party resources such as OpenStreetMap tiles or CDN scripts.
  if (requestUrl.origin !== self.location.origin) return;

  // Cache only the app shell and its essential data/assets.
  if (!CORE_ASSET_PATHS.has(requestUrl.pathname)) return;

  event.respondWith(
    (async () => {
      try {
        const response = await fetch(event.request);

        if (response && response.ok && response.type !== "opaque") {
          const cache = await caches.open(CACHE_NAME);
          await cache.put(event.request, response.clone());
        }

        return response;
      } catch (error) {
        const cached = await caches.match(event.request);
        if (cached) return cached;
        throw error;
      }
    })()
  );
});
