// js/tests/store.test.js
import { test } from "node:test";
import assert from "node:assert/strict";
import { createStore, memoryStorage } from "../store.js";

test("marca conocidas y las persiste", () => {
  const s = createStore(memoryStorage());
  s.markKnown("es", "fr", "c:saludos.hola");
  assert.deepEqual(s.getPair("es", "fr").known, ["c:saludos.hola"]);
  // Persistencia: un store nuevo sobre el mismo storage
  const s2 = createStore(s._storage);
  assert.deepEqual(s2.getPair("es", "fr").known, ["c:saludos.hola"]);
});

test("mover a repasar quita de conocidas y no duplica", () => {
  const s = createStore(memoryStorage());
  s.markKnown("es", "fr", "a");
  s.markReview("es", "fr", "a");
  s.markReview("es", "fr", "a");
  const p = s.getPair("es", "fr");
  assert.deepEqual(p.known, []);
  assert.deepEqual(p.review, ["a"]);
});

test("recordQuiz acumula aciertos y fallos", () => {
  const s = createStore(memoryStorage());
  s.recordQuiz("es", "fr", true);
  s.recordQuiz("es", "fr", false);
  const p = s.getPair("es", "fr");
  assert.equal(p.correct, 1);
  assert.equal(p.wrong, 1);
});

test("guarda y lee preferencias de UI", () => {
  const s = createStore(memoryStorage());
  s.setUiLang("en");
  s.setLastPair("es", "it");
  const s2 = createStore(s._storage);
  assert.equal(s2.getState().ui.lang, "en");
  assert.deepEqual(s2.getState().lastPair, { src: "es", tgt: "it" });
});

test("resetPair limpia solo ese par", () => {
  const s = createStore(memoryStorage());
  s.markKnown("es", "fr", "a");
  s.markKnown("es", "it", "b");
  s.resetPair("es", "fr");
  assert.equal(s.getPair("es", "fr"), null);
  assert.deepEqual(s.getPair("es", "it").known, ["b"]);
});

test("persiste progreso de lección por par y restaura respuestas", () => {
  const storage = memoryStorage();
  const store = createStore(storage);
  store.recordLessonAnswer("es", "ja", "ja-u1-l1", "0-0", "こんにちは", true, 2);
  store.recordLessonAnswer("es", "ja", "ja-u1-l1", "0-1", "おはよう", false, 2);
  const restored = createStore(storage);
  const progress = restored.getLessonProgress("es", "ja", "ja-u1-l1");
  assert.equal(progress.answered, 2);
  assert.equal(progress.correct, 1);
  assert.equal(progress.completed, true);
  assert.equal(progress.answers["0-0"].selected, "こんにちは");
});


test("SRS persists direction-specific schedules and resets repetitions on content change", () => {
  const storage = memoryStorage();
  const store = createStore(storage);
  const first = store.reviewCard("es", "ja", "c:hello", 4, 1000, "v1");
  assert.equal(first.interval, 1);
  assert.equal(first.contentVersion, "v1");
  const second = store.reviewCard("es", "ja", "c:hello", 5, 86401000, "v1");
  assert.equal(second.interval, 6);
  assert.equal(second.repetitions, 2);

  const revised = store.reviewCard("es", "ja", "c:hello", 3, 86401000 * 2, "v2");
  assert.equal(revised.repetitions, 1);
  assert.equal(revised.interval, 1);
  assert.equal(revised.contentVersion, "v2");

  store.reviewCard("ja", "es", "c:hello", 4, 2000, "v2");
  assert.equal(store.getPair("ja", "es").schedules["c:hello"].contentVersion, "v2");
  assert.equal(store.getPair("es", "ja").schedules["c:hello"].repetitions, 1);

  const restored = createStore(storage);
  assert.equal(restored.getPair("es", "ja").schedules["c:hello"].contentVersion, "v2");
});
