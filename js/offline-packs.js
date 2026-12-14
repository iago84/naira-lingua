export const OFFLINE_CACHE_NAME = "naira-lingua-v4";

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
  const urls = languageUrls(lang);
  const cache = await cacheStorage.open(OFFLINE_CACHE_NAME);
  const downloaded = [];
  try {
    for (const url of urls) {
      const response = await fetchFn(url, { cache: "no-store" });
      if (!response.ok || response.type === "opaque") {
        throw new Error(`No se pudo descargar ${url} (HTTP ${response.status}).`);
      }
      await cache.put(url, response.clone());
      downloaded.push(url);
    }
    return { language: lang, files: downloaded.length };
  } catch (error) {
    // Roll back only entries created/updated by this attempt. Shared files
    // are intentionally retained if they were already cached beforehand.
    for (const url of downloaded) await cache.delete(url);
    throw error;
  }
}

export async function getLanguagePackStatus(lang, { cacheStorage = globalThis.caches } = {}) {
  if (!cacheStorage?.open) return { supported: false, available: false, cached: 0, total: 2 };
  const cache = await cacheStorage.open(OFFLINE_CACHE_NAME);
  const urls = languageUrls(lang).slice(3);
  const cached = await Promise.all(urls.map(url => cache.match(url)));
  const count = cached.filter(Boolean).length;
  return { supported: true, available: count === urls.length, cached: count, total: urls.length };
}

export async function removeLanguagePack(lang, { cacheStorage = globalThis.caches } = {}) {
  if (!cacheStorage?.open) throw new Error("Este navegador no permite gestionar contenido sin conexión.");
  const cache = await cacheStorage.open(OFFLINE_CACHE_NAME);
  const urls = languageUrls(lang).slice(3);
  await Promise.all(urls.map(url => cache.delete(url)));
  return { language: lang, removed: urls.length };
}
