import { test } from "node:test";
import assert from "node:assert/strict";
import { downloadLanguagePack } from "../offline-packs.js";

function responseText(response) {
  return response ? response.clone().text() : Promise.resolve(null);
}

test("un fallo durante una descarga restaura el paquete anterior completo", async () => {
  const entries = new Map([
    ["./data/terms.en.json", new Response("previous terms", { status: 200 })],
    ["./data/lessons.en.json", new Response("previous lessons", { status: 200 })],
  ]);
  const cache = {
    async match(url) { return entries.get(url)?.clone(); },
    async put(url, response) { entries.set(url, response.clone()); },
    async delete(url) { return entries.delete(url); },
  };
  const cacheStorage = { async open() { return cache; } };
  const fetchFn = async url => {
    if (url.endsWith("lessons.en.json")) return new Response("temporary failure", { status: 503 });
    return new Response(`new content: ${url}`, { status: 200 });
  };

  await assert.rejects(
    downloadLanguagePack("en", { cacheStorage, fetchFn }),
    /No se pudo descargar .*lessons\.en\.json \(HTTP 503\)/
  );

  assert.equal(await responseText(await cache.match("./data/terms.en.json")), "previous terms");
  assert.equal(await responseText(await cache.match("./data/lessons.en.json")), "previous lessons");
  assert.deepEqual([...entries.keys()].sort(), [
    "./data/lessons.en.json",
    "./data/terms.en.json",
  ]);
});

test("un código de idioma inválido se rechaza antes de abrir una caché", async () => {
  let opened = false;
  const cacheStorage = { async open() { opened = true; throw new Error("must not open"); } };
  await assert.rejects(downloadLanguagePack("../en", { cacheStorage, fetchFn: async () => new Response("unused") }), /Código de idioma no válido/);
  assert.equal(opened, false);
});
