import { test } from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import vm from "node:vm";

const source = await readFile(new URL("../../service-worker.js", import.meta.url), "utf8");

function harness({ network = async () => ({ ok: true, type: "basic", clone() { return this; }, body: "fresh" }) } = {}) {
  const listeners = new Map();
  const entries = new Map();
  const deleted = [];
  let skipped = false;
  let claimed = false;
  const cache = {
    async addAll(paths) { for (const path of paths) entries.set(path, { body: path }); },
    async match(request) { return entries.get(typeof request === "string" ? request : request.url); },
    async put(request, response) { entries.set(typeof request === "string" ? request : request.url, response); },
    async keys() { return [...entries.keys()].map(key => ({ url: new URL(key, "https://example.test").href })); },
    async delete(request) { return entries.delete(typeof request === "string" ? request : request.url); },
  };
  const context = {
    URL,
    location: { origin: "https://example.test" },
    fetch: network,
    caches: {
      async open() { return cache; },
      async keys() { return ["naira-lingua-v2", "naira-lingua-v3", "naira-lingua-v4", "naira-lingua-v5", "naira-lingua-v6", "naira-lingua-pack-en-v1"]; },
      async match(request) { return cache.match(request); },
      async delete(key) { deleted.push(key); return true; },
    },
    self: {
      addEventListener(name, callback) { listeners.set(name, callback); },
      async skipWaiting() { skipped = true; },
      clients: { async claim() { claimed = true; } },
    },
  };
  vm.runInNewContext(source, context);
  return {
    listeners, entries, deleted,
    get skipped() { return skipped; },
    get claimed() { return claimed; },
    cache,
  };
}

test("la versión de caché incluye el adaptador de lecciones por pareja", () => {
  assert.match(source, /const CACHE = "naira-lingua-v7"/);
  assert.match(source, /"\.\/js\/lesson-pairs\.js"/);
});

test("instala el shell en una nueva versión de caché", async () => {
  const h = harness();
  let completion;
  h.listeners.get("install")({ waitUntil(promise) { completion = promise; } });
  await completion;
  assert.ok(h.entries.has("./index.html"));
  assert.ok(h.entries.has("./js/views/lessons.js"));
  assert.ok(h.entries.has("./js/lesson-pairs.js"));
  assert.equal(h.skipped, true);
});

test("elimina cachés antiguas y reclama las pestañas al activar", async () => {
  const h = harness();
  let completion;
  h.listeners.get("activate")({ waitUntil(promise) { completion = promise; } });
  await completion;
  assert.deepEqual(h.deleted, ["naira-lingua-v2", "naira-lingua-v3", "naira-lingua-v4", "naira-lingua-v5", "naira-lingua-v6"]);
  assert.equal(h.claimed, true);
});

test("prioriza red y actualiza la copia local incluso si ya existía", async () => {
  const h = harness();
  h.entries.set("https://example.test/js/main.js", { body: "old" });
  const request = { url: "https://example.test/js/main.js", method: "GET", mode: "cors" };
  let responsePromise;
  h.listeners.get("fetch")({ request, respondWith(promise) { responsePromise = promise; } });
  const response = await responsePromise;
  assert.equal(response.body, "fresh");
  assert.equal(h.entries.get(request.url).body, "fresh");
});

test("usa la copia local cuando no hay red y sirve index.html para navegación", async () => {
  const h = harness({ network: async () => { throw new Error("offline"); } });
  h.entries.set("https://example.test/js/main.js", { body: "cached-module" });
  const moduleRequest = { url: "https://example.test/js/main.js", method: "GET", mode: "cors" };
  let modulePromise;
  h.listeners.get("fetch")({ request: moduleRequest, respondWith(promise) { modulePromise = promise; } });
  assert.equal((await modulePromise).body, "cached-module");

  h.entries.set("./index.html", { body: "offline-shell" });
  const navigation = { url: "https://example.test/naira-lingua/", method: "GET", mode: "navigate" };
  let navigationPromise;
  h.listeners.get("fetch")({ request: navigation, respondWith(promise) { navigationPromise = promise; } });
  assert.equal((await navigationPromise).body, "offline-shell");
});

test("no intercepta peticiones externas ni métodos distintos de GET", () => {
  const h = harness();
  let intercepted = false;
  h.listeners.get("fetch")({
    request: { url: "https://cdn.example.test/app.js", method: "GET" },
    respondWith() { intercepted = true; },
  });
  h.listeners.get("fetch")({
    request: { url: "https://example.test/api", method: "POST" },
    respondWith() { intercepted = true; },
  });
  assert.equal(intercepted, false);
});
