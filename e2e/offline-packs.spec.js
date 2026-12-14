import { test, expect } from "@playwright/test";

test("descarga un paquete de idioma y sirve sus datos sin conexión", async ({ page, context }) => {
  await page.goto("/#/data");
  await expect(page.getByRole("heading", { name: "Contenido sin conexión" })).toBeVisible();
  await page.waitForFunction(() => Boolean(navigator.serviceWorker?.controller));
  await page.locator("#offlineLanguage").selectOption("en");
  await page.locator("#offlineDownload").click();
  await expect(page.locator("#offlinePackStatus")).toContainText("Paquete disponible sin conexión.");

  const cached = await page.evaluate(async () => {
    const cache = await caches.open("naira-lingua-pack-en-v1");
    return {
      terms: Boolean(await cache.match("./data/terms.en.json")),
      lessons: Boolean(await cache.match("./data/lessons.en.json")),
      manifest: Boolean(await cache.match("./data/manifest.json")),
      concepts: Boolean(await cache.match("./data/concepts.json")),
    };
  });
  expect(cached).toEqual({ terms: true, lessons: true, manifest: true, concepts: true });

  await context.setOffline(true);
  const offlineResponse = await page.evaluate(async () => {
    const response = await fetch("./data/terms.en.json");
    return { ok: response.ok, status: response.status, rows: (await response.json()).length };
  });
  expect(offlineResponse.ok).toBe(true);
  expect(offlineResponse.rows).toBeGreaterThan(0);

  await context.setOffline(false);
  await page.locator("#offlineRemove").click();
  await expect(page.locator("#offlinePackStatus")).toContainText("Paquete no descargado.");
  const remaining = await page.evaluate(async () => caches.has("naira-lingua-pack-en-v1"));
  expect(remaining).toBe(false);
});
