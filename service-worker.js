const CACHE = "naira-lingua-v4";
const SHELL = [
  "./",
  "./index.html",
  "./studio.html",
  "./app.css",
  "./manifest.webmanifest",
  "./assets/icons/icon.svg",
  "./js/main.js",
  "./js/util.js",
  "./js/i18n.js",
  "./js/langs.js",
  "./js/store.js",
  "./js/router.js",
  "./js/data.js",
  "./js/offline-packs.js",
  "./js/storage-resilience.js",
  "./js/pairs.js",
  "./js/core/reading.js",
  "./js/services/tts.js",
  "./js/views/common.js",
  "./js/views/home.js",
  "./js/views/pick.js",
  "./js/views/study.js",
  "./js/views/quiz.js",
  "./js/views/lessons.js",
  "./js/views/alphabet.js",
  "./js/views/dictionary.js",
  "./js/views/progress.js",
  "./js/views/data-management.js"
];

self.addEventListener("install", event => {
  event.waitUntil(
    caches.open(CACHE)
      .then(cache => cache.addAll(SHELL))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener("activate", event => {
  event.waitUntil(
    caches.keys()
      .then(keys => Promise.all(
        keys.filter(key => key !== CACHE && !key.startsWith("naira-lingua-pack-")).map(key => caches.delete(key))
      ))
      .then(async () => { const shell = await caches.open(CACHE); const requests = await shell.keys(); await Promise.all(requests.filter(request => new URL(request.url).pathname.includes("/data/")).map(request => shell.delete(request))); })
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", event => {
  const request = event.request;
  const url = new URL(request.url);

  if (request.method !== "GET" || url.origin !== location.origin) return;

  event.respondWith((async () => {
    const cache = await caches.open(CACHE);

    // Network-first keeps deployed HTML, modules, styles and lesson data fresh.
    // Successful responses are cached so the app remains usable offline.
    try {
      const response = await fetch(request);
      if (response.ok && response.type !== "opaque" && !url.pathname.includes("/data/")) {
        await cache.put(request, response.clone());
      }
      return response;
    } catch (error) {
      const cached = await caches.match(request);
      if (cached) return cached;

      // GitHub Pages serves the app shell for the site root; use it as the
      // offline fallback for navigation requests that were not cached yet.
      if (request.mode === "navigate") {
        const shell = await cache.match("./index.html");
        if (shell) return shell;
      }

      throw error;
    }
  })());
});
