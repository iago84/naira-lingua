// js/tests/i18n.test.js
import { test } from "node:test";
import assert from "node:assert/strict";
import { STRINGS, normalizeLang, t, availableLangs } from "../i18n.js";

test("normalizeLang reduce y cae a español", () => {
  assert.equal(normalizeLang("en-US"), "en");
  assert.equal(normalizeLang("ES"), "es");
  assert.equal(normalizeLang("zz-ZZ"), "es");
  assert.equal(normalizeLang(undefined), "es");
});

test("t devuelve el texto del idioma pedido", () => {
  assert.equal(t("es", "nav.home"), STRINGS.es["nav.home"]);
  assert.equal(t("en", "nav.home"), STRINGS.en["nav.home"]);
});

test("t cae a español y luego a la clave", () => {
  assert.equal(t("en", "clave.inexistente"), "clave.inexistente");
});

test("availableLangs lista los idiomas de UI", () => {
  assert.deepEqual(availableLangs().sort(),
    ["de", "en", "es", "fr", "gl", "hi", "it", "ja", "pt", "ru", "sw", "ur", "zh"]);
});

test("todas las lenguas comparten las mismas claves de UI", () => {
  const base = Object.keys(STRINGS.es).sort();
  for (const [lang, table] of Object.entries(STRINGS)) {
    assert.deepEqual(Object.keys(table).sort(), base, `claves distintas en ${lang}`);
  }
});


test("la interfaz rusa está disponible y no hereda etiquetas de tema en español", () => {
  assert.equal(normalizeLang("ru-RU"), "ru");
  assert.equal(t("ru", "nav.home"), "Главная");
  assert.equal(t("ru", "lessons.title"), "Уроки");
  assert.equal(t("ru", "common.theme"), "Тема");
  assert.equal(t("ru", "common.theme.light"), "Светлая");
  assert.equal(t("ru", "common.theme.dark"), "Тёмная");
});

test("las etiquetas de tema están localizadas en todos los idiomas de interfaz", () => {
  const expected = {
    es: ["Tema", "Claro", "Oscuro"], en: ["Theme", "Light", "Dark"],
    fr: ["Thème", "Clair", "Sombre"], it: ["Tema", "Chiaro", "Scuro"],
    pt: ["Tema", "Claro", "Escuro"], de: ["Darstellung", "Hell", "Dunkel"],
    gl: ["Tema", "Claro", "Escuro"], sw: ["Mandhari", "Mwanga", "Giza"],
    hi: ["थीम", "हल्का", "गहरा"], ja: ["テーマ", "ライト", "ダーク"],
    zh: ["主题", "浅色", "深色"], ur: ["تھیم", "روشن", "تاریک"],
    ru: ["Тема", "Светлая", "Тёмная"],
  };
  for (const [lang, values] of Object.entries(expected)) {
    assert.deepEqual(["common.theme", "common.theme.light", "common.theme.dark"].map(key => t(lang, key)), values, lang);
  }
});
