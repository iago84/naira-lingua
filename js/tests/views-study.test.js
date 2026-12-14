// js/tests/views-study.test.js
import { test } from "node:test";
import assert from "node:assert/strict";
import { renderStudy } from "../views/study.js";
import { t } from "../i18n.js";
const tt = (k) => t("es", k);

const PAIRS = [
  { concept: "c:saludos.hola", domain: "saludos", src: "hola", tgt: "bonjour", tgtTranslit: "", srcIpa: "ˈola", tgtIpa: "bɔ̃.ʒuʁ" },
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

test("renderStudy oculta la transliteración hasta que se solicita la pista", () => {
  const hidden = renderStudy({ t: tt, pairs: TL_PAIRS, i: 0, flipped: false, translit: true });
  assert.doesNotMatch(hidden, /konnichiwa/);
  const html = renderStudy({ t: tt, pairs: TL_PAIRS, i: 0, flipped: false, translit: true, showTransliteration: true });
  assert.match(html, /konnichiwa/);
  assert.match(html, /translit/);
});

test("renderStudy oculta la transliteración si está desactivada", () => {
  const html = renderStudy({ t: tt, pairs: TL_PAIRS, i: 0, flipped: false, translit: false, showTransliteration: true });
  assert.doesNotMatch(html, /konnichiwa/);
});


test("renderStudy ofrece selector bidireccional y marca la dirección activa", () => {
  const html = renderStudy({ t: tt, pairs: PAIRS, i: 0, flipped: false, src: "es", tgt: "fr", direction: "reverse" });
  assert.match(html, /data-study-direction="forward"/);
  assert.match(html, /data-study-direction="reverse" aria-pressed="true"/);
  assert.match(html, /fr → es/);
});


test("renderStudy keeps IPA hidden until its independent hint is requested", () => {
  const hidden = renderStudy({ t: tt, pairs: PAIRS, i: 0, flipped: false });
  assert.doesNotMatch(hidden, /ˈola/);
  const visibleFront = renderStudy({ t: tt, pairs: PAIRS, i: 0, flipped: false, showIPA: true });
  assert.match(visibleFront, /ˈola/);
  assert.doesNotMatch(visibleFront, /bɔ̃\.ʒuʁ/);
  const visibleBack = renderStudy({ t: tt, pairs: PAIRS, i: 0, flipped: true, showIPA: true });
  assert.match(visibleBack, /bɔ̃\.ʒuʁ/);
});


test("renderStudy displays optional Russian stress and grammar hints", () => {
  const pair = { ...PAIRS[0], tgt: "молоко", tgtStress: "молоко́",
    tgtGrammar: "sustantivo · neutro" };
  const hidden = renderStudy({ t: tt, pairs: [pair], i: 0, flipped: true });
  assert.doesNotMatch(hidden, /молоко́/);
  const visible = renderStudy({ t: tt, pairs: [pair], i: 0, flipped: true,
    showStress: true, showGrammar: true });
  assert.match(visible, /молоко́/);
  assert.match(visible, /sustantivo · neutro/);
});


test("renderStudy exposes session progress and a clear reveal affordance", () => {
  const html = renderStudy({ t: tt, pairs: [...PAIRS, ...PAIRS], i: 0, flipped: false, src: "es", tgt: "fr" });
  assert.match(html, /role="progressbar"/);
  assert.match(html, /aria-valuemax="2"/);
  assert.match(html, /aria-valuenow="1"/);
  assert.match(html, /Toca la tarjeta para revelar la respuesta/);
});

test("renderStudy keeps the answer out of the card until reveal", () => {
  const html = renderStudy({ t: tt, pairs: PAIRS, i: 0, flipped: false, src: "es", tgt: "fr" });
  assert.match(html, /flashcard-editorial/);
  assert.doesNotMatch(html, /bonjour/);
});
