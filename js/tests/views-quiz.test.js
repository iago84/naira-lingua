// js/tests/views-quiz.test.js
import { test } from "node:test";
import assert from "node:assert/strict";
import { renderQuiz, buildQuestions } from "../views/quiz.js";
import { t } from "../i18n.js";
const tt = (k) => t("es", k);

const PAIRS = [
  { concept: "a", domain: "saludos", src: "hola", tgt: "bonjour" },
  { concept: "b", domain: "saludos", src: "gracias", tgt: "merci" },
  { concept: "c", domain: "numeros", src: "uno", tgt: "un" },
];

test("buildQuestions usa el mismo dominio para los distractores", () => {
  const qs = buildQuestions(PAIRS, () => 0.5);
  assert.equal(qs.length, 3);
  const q = qs[0];
  assert.equal(q.answer, "bonjour");
  assert.ok(q.options.includes("bonjour"));
  assert.equal(new Set(q.options).size, q.options.length); // sin repetidos
});

test("buildQuestions completa con otros dominios si el dominio es pequeño", () => {
  const qs = buildQuestions(PAIRS, () => 0.5);
  const q = qs[0];
  // 'saludos' sólo aporta 1 distractor ('merci'); se rellena con 'un' (numeros).
  assert.ok(q.options.includes("un"));
});

test("renderQuiz muestra pregunta y opciones", () => {
  const q = { prompt: "hola", answer: "bonjour", options: ["bonjour", "merci"] };
  const html = renderQuiz({ t: tt, q, i: 0, total: 3, chosen: null });
  assert.match(html, /hola/);
  assert.match(html, /data-opt="bonjour"/);
});

const PAIRS_TL = [
  { concept: "a", domain: "saludos", src: "こんにちは", srcTranslit: "konnichiwa",
    tgt: "Dzień dobry", tgtTranslit: "djen dobre" },
  { concept: "b", domain: "despedidas", src: "adiós", srcTranslit: "",
    tgt: "こんばんは", tgtTranslit: "konbanwa" },
];

test("buildQuestions adjunta lecturas a prompt y opciones", () => {
  const qs = buildQuestions(PAIRS_TL, () => 0.5);
  assert.equal(qs[0].promptTranslit, "konnichiwa");
  assert.equal(qs[0].optionTranslit["Dzień dobry"], "djen dobre");
});

test("renderQuiz muestra la transliteración si está activada", () => {
  const q = { prompt: "こんにちは", promptTranslit: "konnichiwa",
              answer: "こんばんは", options: ["こんばんは", "さようなら"],
              optionTranslit: { "こんばんは": "konbanwa", "さようなら": "sayōnara" } };
  const on = renderQuiz({ t: tt, q, i: 0, total: 2, chosen: null, translit: true });
  assert.match(on, /konnichiwa/);
  assert.match(on, /opt-translit/);
});

test("renderQuiz oculta la transliteración si está desactivada", () => {
  const q = { prompt: "こんにちは", promptTranslit: "konnichiwa",
              answer: "こんばんは", options: ["こんばんは", "さようなら"],
              optionTranslit: { "こんばんは": "konbanwa", "さようなら": "sayōnara" } };
  const off = renderQuiz({ t: tt, q, i: 0, total: 2, chosen: null, translit: false });
  assert.doesNotMatch(off, /konnichiwa/);
  assert.doesNotMatch(off, /opt-translit/);
});


test("buildQuestions carries lexical stress into prompt and option hints", () => {
  const pairs = [
    { concept: "a", domain: "saludos", src: "молоко", srcStress: "молоко́",
      tgt: "milk", tgtStress: "" },
    { concept: "b", domain: "saludos", src: "вода", srcStress: "вода́",
      tgt: "water", tgtStress: "" },
    { concept: "c", domain: "saludos", src: "дом", srcStress: "дом",
      tgt: "house", tgtStress: "" },
  ];
  const question = buildQuestions(pairs, () => 0.5)[0];
  assert.equal(question.promptStress, "молоко́");
});

test("renderQuiz displays explicit lexical stress annotations", () => {
  const q = { prompt: "молоко", promptStress: "молоко́", answer: "milk",
    options: ["milk", "water"], optionStress: { water: "вода́" } };
  const html = renderQuiz({ t: tt, q, i: 0, total: 1, chosen: null });
  assert.match(html, /молоко́/);
  assert.match(html, /вода́/);
});


test("renderQuiz exposes progress and selected-answer state accessibly", () => {
  const q = { prompt: "hola", answer: "bonjour", options: ["bonjour", "merci", "salut", "coucou"] };
  const html = renderQuiz({ t: tt, q, i: 1, total: 4, chosen: "merci" });
  assert.match(html, /role="progressbar"/);
  assert.match(html, /aria-valuenow="2"/);
  assert.match(html, /aria-pressed="true"/);
  assert.match(html, /class="btn option wrong"/);
  assert.match(html, /class="btn option correct"/);
});
