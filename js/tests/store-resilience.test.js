import { test } from "node:test";
import assert from "node:assert/strict";
import { createStore, memoryStorage, StorageRecoveryError, StorageConflictError, StorageQuotaError } from "../store.js";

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


test("detects a concurrent write between read and save", () => {
  const storage = memoryStorage();
  const originalGet = storage.getItem, originalSet = storage.setItem;
  let reads = 0, inject = false;
  storage.getItem = key => {
    const value = originalGet(key);
    if (inject && key === "naira-lingua:progress:v1" && ++reads === 2) {
      originalSet(key, JSON.stringify({ pairs: { "es>fr": { known: ["bonjour"] } } }));
      return originalGet(key);
    }
    return value;
  };
  const store = createStore(storage);
  inject = true;
  assert.throws(() => store.markKnown("es", "ja", "こんにちは"), StorageConflictError);
  assert.deepEqual(createStore(storage).getPair("es", "fr").known, ["bonjour"]);
  assert.equal(createStore(storage).getPair("es", "ja"), null);
});

test("preserves quota-failed changes for export and blocks further writes", () => {
  const storage = memoryStorage();
  const originalSet = storage.setItem;
  let quota = false;
  storage.setItem = (key, value) => {
    if (quota && key === "naira-lingua:progress:v1") {
      const error = new Error("quota");
      error.name = "QuotaExceededError";
      throw error;
    }
    return originalSet(key, value);
  };
  const store = createStore(storage);
  quota = true;
  assert.throws(() => store.markKnown("es", "fr", "hola"), StorageQuotaError);
  assert.equal(store.getStorageMetrics().pendingWrite, true);
  const exported = JSON.parse(store.exportData());
  assert.deepEqual(exported.state.pairs["es>fr"].known, ["hola"]);
  assert.throws(() => store.markKnown("es", "ja", "hello"), StorageQuotaError);
  store.discardPendingWrite();
  quota = false;
  store.markKnown("es", "ja", "hello");
  assert.deepEqual(createStore(storage).getPair("es", "ja").known, ["hello"]);
});


test("imports a validated backup to recover a corrupt progress key", () => {
  const storage = memoryStorage();
  storage.setItem("naira-lingua:progress:v1", "{broken");
  const store = createStore(storage);
  store.getState();
  const backup = JSON.stringify({ schemaVersion: 1, state: { pairs: { "es>ja": { known: ["こんにちは"] } } } });
  store.importData(backup);
  assert.equal(store.getStorageMetrics().corrupted, false);
  assert.deepEqual(store.getPair("es", "ja").known, ["こんにちは"]);
  assert.equal(storage.getItem("naira-lingua:progress:v1:recovery"), null);
});
