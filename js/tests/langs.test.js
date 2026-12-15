// js/tests/langs.test.js
import { test } from "node:test";
import assert from "node:assert/strict";
import { LANGS, langInfo, langLabel, isRtl } from "../langs.js";

test("langInfo devuelve nombre y bandera endónimos", () => {
  assert.equal(langInfo("es").name, "Español");
  assert.equal(langInfo("ja").name, "日本語");
  assert.equal(langInfo("en-US").name, "English"); // normaliza a 2 letras
});

test("langInfo cae a un descriptor seguro para códigos desconocidos", () => {
  const info = langInfo("zz");
  assert.equal(info.name, "ZZ");
  assert.equal(info.flag, "🌐");
  assert.equal(info.rtl, false);
});

test("isRtl marca las direcciones derecha-a-izquierda", () => {
  assert.equal(isRtl("ur"), true);
  assert.equal(isRtl("es"), false);
});

test("langLabel combina bandera y nombre", () => {
  assert.equal(langLabel("fr"), "🇫🇷 Français");
});

test("el corpus de idiomas cubre 13 lenguas", () => {
  assert.equal(Object.keys(LANGS).length, 13);
});


test("langInfo admite códigos de idioma de tres letras", () => {
  LANGS.abc = { name: "Example", flag: "🌐", rtl: false };
  try {
    assert.equal(langInfo("abc").name, "Example");
    assert.equal(langInfo("abc-XY").name, "Example");
  } finally {
    delete LANGS.abc;
  }
});


test("el registro público de idiomas no expone paquetes en borrador", () => {
  const draftCodes = ["bm", "ha", "ny", "wo", "yo", "zu"];
  assert.deepEqual(draftCodes.filter(code => Object.hasOwn(LANGS, code)), []);
  assert.deepEqual(Object.keys(LANGS).sort(), ["de", "en", "es", "fr", "gl", "hi", "it", "ja", "pt", "ru", "sw", "ur", "zh"]);
});
