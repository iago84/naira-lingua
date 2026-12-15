function cacheName(lang) {
  const safe = String(lang || "").toLowerCase();
  if (!/^[a-z]{2}$/.test(safe)) throw new TypeError("Código de idioma no válido.");
  return `naira-lingua-pack-${safe}-v1`;
}

function languageUrls(lang) {
  const safe = String(lang || "").toLowerCase();
  if (!/^[a-z]{2}$/.test(safe)) throw new TypeError("Código de idioma no válido.");
  return [
    "./data/manifest.json",
    "./data/concepts.json",
    "./data/alphabets.json",
    `./data/terms.${safe}.json`,
    `./data/lessons.${safe}.json`,
  ];
}

export async function downloadLanguagePack(lang, {
  cacheStorage = globalThis.caches,
  fetchFn = globalThis.fetch,
} = {}) {
  if (!cacheStorage?.open || typeof fetchFn !== "function") {
    throw new Error("Este navegador no permite gestionar contenido sin conexión.");
  }
  const name = cacheName(lang);
  const urls = languageUrls(lang);
  const cache = await cacheStorage.open(name);
  const previous = new Map();
  for (const url of urls) previous.set(url, await cache.match(url));
  try {
    for (const url of urls) {
      const response = await fetchFn(url, { cache: "no-store" });
      if (!response.ok || response.type === "opaque") {
        throw new Error(`No se pudo descargar ${url} (HTTP ${response.status}).`);
      }
      await cache.put(url, response.clone());
    }
    return { language: lang, files: urls.length };
  } catch (error) {
    for (const url of urls) {
      const old = previous.get(url);
      if (old) await cache.put(url, old);
      else await cache.delete(url);
    }
    throw error;
  }
}

export async function getLanguagePackStatus(lang, { cacheStorage = globalThis.caches } = {}) {
  if (!cacheStorage?.open) return { supported: false, available: false, cached: 0, total: 2 };
  const name = cacheName(lang);
  const urls = languageUrls(lang).slice(3);
  // A status check must be read-only: opening a missing cache creates it.
  if (typeof cacheStorage.has === "function" && !(await cacheStorage.has(name))) {
    return { supported: true, available: false, cached: 0, total: urls.length };
  }
  const cache = await cacheStorage.open(name);
  const cached = await Promise.all(urls.map(url => cache.match(url)));
  const count = cached.filter(Boolean).length;
  return { supported: true, available: count === urls.length, cached: count, total: urls.length };
}

export async function removeLanguagePack(lang, { cacheStorage = globalThis.caches } = {}) {
  if (!cacheStorage?.delete) throw new Error("Este navegador no permite gestionar contenido sin conexión.");
  await cacheStorage.delete(cacheName(lang));
  return { language: lang, removed: true };
}
