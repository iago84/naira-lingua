import { test } from "node:test";
import assert from "node:assert/strict";
import { createStore, memoryStorage, StorageRecoveryError } from "../store.js";

function blockedStorage() {
  const storage = memoryStorage();
  storage.getItem = () => { const error = new Error("blocked"); error.name = "SecurityError"; throw error; };
  return storage;
}

test("preserves existing progress APIs and persistence", () => {
  const storage = memoryStorage(), store = createStore(storage);
  store.markKnown("es", "fr", "hello");
  store.recordQuiz("es", "fr", true);
  const restored = createStore(storage);
  assert.deepEqual(restored.getPair("es", "fr").known, ["hello"]);
  assert.equal(restored.getPair("es", "fr").correct, 1);
});

test("backs up corrupt JSON and blocks writes until explicit discard", () => {
  const storage = memoryStorage();
  storage.setItem("naira-lingua:progress:v1", "{broken");
  const store = createStore(storage);
  assert.deepEqual(store.getState().pairs, {});
  assert.equal(store.getStorageMetrics().corrupted, true);
  assert.equal(store.getStorageMetrics().recoveryAvailable, true);
  assert.throws(() => store.markKnown("es", "fr", "x"), StorageRecoveryError);
  assert.equal(storage.getItem("naira-lingua:progress:v1:recovery"), "{broken");
  store.discardCorruptedData();
  store.markKnown("es", "fr", "x");
  assert.deepEqual(store.getPair("es", "fr").known, ["x"]);
});

test("exports and imports validated progress", () => {
  const source = createStore(memoryStorage());
  source.markKnown("es", "ja", "c:hello");
  const target = createStore(memoryStorage());
  target.importData(source.exportData());
  assert.deepEqual(target.getPair("es", "ja").known, ["c:hello"]);
  assert.throws(() => target.importData('{"state":{"pairs":[]}}'));
});

test("theme preferences are accessed through the storage adapter", () => {
  const store = createStore(memoryStorage());
  store.setTheme("dark");
  assert.equal(store.getTheme(), "dark");
  assert.throws(() => store.setTheme("blue"), TypeError);
});

test("metrics expose size and status but not learning content", () => {
  const store = createStore(memoryStorage());
  store.markKnown("es", "fr", "hello");
  const metrics = store.getStorageMetrics();
  assert.ok(metrics.bytes > 0);
  assert.ok(metrics.characters > 0);
  assert.equal(Object.hasOwn(metrics, "data"), false);
});

test("blocked theme storage reads fail safely", () => {
  const store = createStore(blockedStorage());
  assert.equal(store.getTheme(), null);
});
