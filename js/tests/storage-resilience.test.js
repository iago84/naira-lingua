import { test } from "node:test";
import assert from "node:assert/strict";
import { estimateStorage, requestStoragePersistence } from "../storage-resilience.js";

test("estima uso, cuota y espacio restante cuando el navegador lo permite", async () => {
  const result = await estimateStorage({ storageManager: { async estimate() { return { usage: 40, quota: 100 }; } } });
  assert.deepEqual(result, { supported: true, available: true, usage: 40, quota: 100, remaining: 60 });
});

test("informa de API no disponible sin lanzar errores", async () => {
  const result = await estimateStorage({ storageManager: {} });
  assert.deepEqual(result, { supported: false, available: false, usage: null, quota: null, remaining: null });
});

test("tolera estimaciones parciales o mal formadas", async () => {
  const result = await estimateStorage({ storageManager: { async estimate() { return { usage: -1, quota: "unknown" }; } } });
  assert.deepEqual(result, { supported: true, available: false, usage: null, quota: null, remaining: null });
});

test("expone errores de estimación como estado no disponible", async () => {
  const result = await estimateStorage({ storageManager: { async estimate() { throw new Error("blocked"); } } });
  assert.equal(result.supported, true);
  assert.equal(result.available, false);
  assert.equal(result.error, "blocked");
});

test("solicita persistencia y refleja una concesión explícita", async () => {
  const result = await requestStoragePersistence({ storageManager: { async persist() { return true; } } });
  assert.deepEqual(result, { supported: true, persisted: true });
});

test("distingue persistencia denegada y API no disponible", async () => {
  const denied = await requestStoragePersistence({ storageManager: { async persist() { return false; } } });
  const unsupported = await requestStoragePersistence({ storageManager: {} });
  assert.deepEqual(denied, { supported: true, persisted: false });
  assert.deepEqual(unsupported, { supported: false, persisted: false });
});

test("captura el rechazo de la solicitud de persistencia", async () => {
  const result = await requestStoragePersistence({ storageManager: { async persist() { throw new Error("denied"); } } });
  assert.deepEqual(result, { supported: true, persisted: false, error: "denied" });
});
