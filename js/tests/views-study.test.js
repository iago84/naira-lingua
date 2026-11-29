// js/tests/views-study.test.js
import { test } from "node:test";
import assert from "node:assert/strict";
import { renderStudy } from "../views/study.js";
import { t } from "../i18n.js";
const tt = (k) => t("es", k);

const PAIRS = [
  { concept: "c:saludos.hola", domain: "saludos", src: "hola", tgt: "bonjour", tgtTranslit: "", tgtIpa: "bɔ̃.ʒuʁ" },
];

test("renderStudy muestra el término origen y oculta la respuesta", () => {
  const html = renderStudy({ t: tt, pairs: PAIRS, i: 0, flipped: false });
  assert.match(html, /hola/);
  assert.doesNotMatch(html, /bonjour/);
});

test("renderStudy al voltear muestra el destino y botones", () => {
  const html = renderStudy({ t: tt, pairs: PAIRS, i: 0, flipped: true });
  assert.match(html, /bonjour/);
  assert.match(html, /Ya la sabía/);
  assert.match(html, /Repasar/);
});

test("renderStudy avisa si no hay tarjetas", () => {
  const html = renderStudy({ t: tt, pairs: [], i: 0, flipped: false });
  assert.match(html, /No hay tarjetas/);
});

const TL_PAIRS = [
  { concept: "c:saludos.hola", domain: "saludos", src: "こんにちは",
    srcTranslit: "konnichiwa", tgt: "hola", tgtTranslit: "" },
];

test("renderStudy muestra la transliteración del origen cuando aporta", () => {
  const html = renderStudy({ t: tt, pairs: TL_PAIRS, i: 0, flipped: false, translit: true });
  assert.match(html, /konnichiwa/);
  assert.match(html, /translit/);
});

test("renderStudy oculta la transliteración si está desactivada", () => {
  const html = renderStudy({ t: tt, pairs: TL_PAIRS, i: 0, flipped: false, translit: false });
  assert.doesNotMatch(html, /konnichiwa/);
});


test("renderStudy ofrece selector bidireccional y marca la dirección activa", () => {
  const html = renderStudy({ t: tt, pairs: PAIRS, i: 0, flipped: false, src: "es", tgt: "fr", direction: "reverse" });
  assert.match(html, /data-study-direction="forward"/);
  assert.match(html, /data-study-direction="reverse" aria-pressed="true"/);
  assert.match(html, /fr → es/);
});
