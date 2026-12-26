const CACHE_NAME = "aol-course-map-v89";
const CACHE_PREFIX = "aol-course-map-";

// Keep installation lightweight: large course datasets are cached after
// first use rather than downloaded as part of service-worker installation.
const CORE_ASSETS = [
  "/",
  "/index.html",
  "/manifest.json",
  "/ashram-landmark.jpg",
  "/icons/icon-192.png",
  "/icons/icon-512.png"
];

const CORE_ASSET_PATHS = new Set(CORE_ASSETS);
const DATA_ASSET_PATHS = new Set([
  "/course_map_data.json",
  "/india-boundary-simplified.geojson"
]);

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

  // Versioned, compressed campus photos are cached on demand, never precached.
  if (/^\/ashram-covers\/v1\/[a-z]+\.webp$/.test(requestUrl.pathname)) {
    event.respondWith((async () => {
      const cache = await caches.open(CACHE_NAME);
      const cached = await cache.match(event.request);
      if (cached) return cached;
      const response = await fetch(event.request);
      if (response.ok && response.type !== "opaque") {
        try { await cache.put(event.request, response.clone()); } catch (_) { /* storage may be full */ }
      }
      return response;
    })());
    return;
  }

  // Course locations can change materially between refreshes. Online visitors
  // must see the latest feed on this visit, not the next visit.
  if (requestUrl.pathname === "/course_map_data.json") {
    event.respondWith((async () => {
      try {
        const response = await fetch(event.request, {cache: "no-cache"});
        if (!response.ok || response.type === "opaque") throw new Error("Map feed unavailable");
        try {
          const cache = await caches.open(CACHE_NAME);
          await cache.put(event.request, response.clone());
        } catch (_) { /* Storage failure must not discard fresh data. */ }
        return response;
      } catch (error) {
        const cached = await caches.match(event.request);
        if (cached) return cached;
        throw error;
      }
    })());
    return;
  }

  // Other large datasets use stale-while-revalidate: show the last cached copy
  // immediately on repeat visits while refreshing it for the next visit.
  if (DATA_ASSET_PATHS.has(requestUrl.pathname)) {
    const refreshPromise = fetch(event.request).then(async response => {
      if (response && response.ok && response.type !== "opaque") {
        const cache = await caches.open(CACHE_NAME);
        await cache.put(event.request, response.clone());
      }
      return response;
    });
    event.waitUntil(refreshPromise.then(() => undefined).catch(() => undefined));
    event.respondWith((async () => {
      const cached = await caches.match(event.request);
      if (cached) return cached;
      return refreshPromise;
    })());
    return;
  }

  // App-shell assets remain network-first, with an offline cache fallback.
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
