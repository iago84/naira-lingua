// js/tests/views-lessons.test.js
import { test } from "node:test";
import assert from "node:assert/strict";
import { renderLessonList, renderLesson } from "../views/lessons.js";
import { t } from "../i18n.js";
const tt = (k) => t("es", k);

const LESSON = {
  id: "fr-u1-l1", lang: "fr", unit: 1, lesson: 1,
  title: { fr: "Salutations", es: "Saludos" },
  dialogue: [{ speaker: "A", fr: "Bonjour !", es: "¡Hola!" }],
  explanation: { es: "Texto **markdown**" },
  tables: [{ type: "verb", title: "être", columns: ["persona", "presente"],
             rows: [["je", "suis"]] }],
};

test("renderLessonList enlaza cada lección", () => {
  const html = renderLessonList({ t: tt, lessons: [LESSON], uiLang: "es" });
  assert.match(html, /Saludos/);
  assert.match(html, /#\/lessons\/fr-u1-l1/);
});

test("renderLesson muestra diálogo y tabla", () => {
  const html = renderLesson({ t: tt, lesson: LESSON, uiLang: "es", srcLang: "es" });
  assert.match(html, /Bonjour !/);
  assert.match(html, /¡Hola!/);
  assert.match(html, /<td>je<\/td>/);
});

test("renderLessonList avisa si está vacío", () => {
  const html = renderLessonList({ t: tt, lessons: [], uiLang: "es" });
  assert.match(html, /no hay lecciones/i);
});

test("renderLesson presenta ejercicios interactivos sin revelar la respuesta", () => {
  const lesson = {
    ...LESSON,
    exercises: [{
      type: "choice",
      title: { es: "Elige" },
      items: [{ concept: "c:x", prompt: "rojo", answer: "rouge",
                options: ["rouge", "bleu", "vert", "noir"] }],
    }],
  };
  const html = renderLesson({ t: tt, lesson, uiLang: "es", srcLang: "es" });
  assert.match(html, /Ejercicios/);
  assert.match(html, /rojo/);
  assert.match(html, /rouge/);
  assert.match(html, /lesson-option/);
  assert.match(html, /data-correct="true"/);
  assert.doesNotMatch(html, /— Respuesta/);
});

test("renderLesson sin ejercicios no muestra la sección", () => {
  const html = renderLesson({ t: tt, lesson: LESSON, uiLang: "es", srcLang: "es" });
  assert.doesNotMatch(html, /Ejercicios/);
});

const LESSON_TL = {
  ...LESSON,
  lang: "ja",
  dialogue: [{ speaker: "A", ja: "こんにちは", translit: "konnichiwa", es: "¡Hola!" }],
  exercises: [{
    type: "choice",
    title: { es: "Elige" },
    items: [{ concept: "c:x", prompt: "hola", answer: "こんにちは",
              options: ["こんにちは", "さようなら"],
              optionTranslit: { "こんにちは": "konnichiwa", "さようなら": "sayōnara" } }],
  }],
};

test("renderLesson muestra transliteración en diálogo y ejercicios", () => {
  const html = renderLesson({ t: tt, lesson: LESSON_TL, uiLang: "es", srcLang: "es", translit: true });
  assert.match(html, /konnichiwa/);
  assert.match(html, /sayōnara/);
});

test("renderLesson omite la transliteración si está desactivada", () => {
  const html = renderLesson({ t: tt, lesson: LESSON_TL, uiLang: "es", srcLang: "es", translit: false });
  assert.doesNotMatch(html, /konnichiwa/);
  assert.doesNotMatch(html, /sayōnara/);
});

test("renderLesson presenta objetivos antes de la práctica", () => {
  const lesson = {
    ...LESSON,
    objectives: { es: ["Saludar", "Despedirse"] },
    explanation: { es: "Practica expresiones cotidianas." },
    exercises: [{ title: { es: "Practica" }, items: [{ prompt: "hola", answer: "bonjour", options: ["bonjour", "salut"] }] }],
  };
  const html = renderLesson({ t: tt, lesson, uiLang: "es", srcLang: "es" });
  assert.match(html, /Objetivos/);
  assert.match(html, /Saludar/);
  assert.ok(html.indexOf("Objetivos") < html.indexOf("Diálogo"));
  assert.match(html, /data-lesson-stage="practice"/);
  assert.match(html, /lessonCompletion/);
});


test("renderLesson admite escritura, escucha, asociación y ordenación", () => {
  const lesson = {
    ...LESSON,
    exercises: [
      { type: "typing", title: { es: "Escribe" }, items: [{ prompt: "Traduce hola", answer: "bonjour", answers: ["bonjour", "salut"] }] },
      { type: "listening", title: { es: "Escucha" }, items: [{ instruction: "Identifica el saludo", audioText: "Bonjour", audioLang: "fr", answer: "saludo", options: ["saludo", "despedida"] }] },
      { type: "matching", title: { es: "Relaciona" }, items: [{ pairs: [{ left: "hola", right: "bonjour" }, { left: "adiós", right: "au revoir" }] }] },
      { type: "ordering", title: { es: "Ordena" }, items: [{ tokens: ["soir", "Bonsoir", "!"], answer: ["Bonsoir", "soir", "!"] }] },
    ],
  };
  const html = renderLesson({ t: tt, lesson, uiLang: "es", srcLang: "es" });
  assert.match(html, /data-exercise-type="typing"/);
  assert.match(html, /data-typing-check/);
  assert.match(html, /data-exercise-type="listening"/);
  assert.match(html, /Texto de apoyo/);
  assert.match(html, /data-exercise-type="matching"/);
  assert.match(html, /data-matching-check/);
  assert.match(html, /data-exercise-type="ordering"/);
  assert.match(html, /data-order-check/);
});


test("renderLesson normalizes NFC but preserves tone and accent distinctions", () => {
  const lesson = {
    ...LESSON,
    exercises: [{
      type: "choice",
      title: { es: "Unicode" },
      items: [
        { prompt: "Acento", answer: "Cafe\u0301", options: ["Café", "Cafe"] },
        { prompt: "Tono", answer: "mā", options: ["mā", "ma"] },
      ],
    }],
  };
  const html = renderLesson({ t: tt, lesson, uiLang: "es", srcLang: "es" });
  assert.match(html, /data-correct="true" data-option-label="Café"/);
  assert.match(html, /data-correct="false" data-option-label="Cafe"/);
  assert.match(html, /data-correct="true" data-option-label="mā"/);
  assert.match(html, /data-correct="false" data-option-label="ma"/);
});


test("renderLesson labels provisional CEFR level as indicative", () => {
  const lesson = { ...LESSON, level: "A1" };
  const html = renderLesson({ t: tt, lesson, uiLang: "es", srcLang: "es" });
  assert.match(html, /Nivel orientativo: A1/);
});


test("renderLesson shows source-backed stress and morphology hints when available", () => {
  const lesson = {
    ...LESSON,
    concepts: ["c:milk"],
    dialogue: [{ speaker: "A", concept: "c:milk", ru: "молоко", es: "leche" }],
    tables: [{ type: "vocabulary", title: "es · ru", columns: ["es", "ru"],
      rows: [["leche", "молоко"]] }],
    lexical_metadata: { "c:milk": { term: "молоко", stress_marked: "молоко́",
      pos: "noun", gender: "neuter", morphology: { kind: "noun", gender: "neuter" } } },
    exercises: [{ type: "choice", title: { es: "Elige" }, items: [{
      concept: "c:milk", prompt: "leche", answer: "молоко",
      options: ["молоко", "вода"] }] }],
  };
  const html = renderLesson({ t: tt, lesson, uiLang: "es", srcLang: "es" });
  assert.match(html, /Acento: молоко́/);
  assert.match(html, /Género: neutro/);
});


test("renderLesson localiza las pistas léxicas según el idioma de interfaz", () => {
  const lesson = {
    ...LESSON,
    concepts: ["c:milk"],
    lexical_metadata: { "c:milk": { term: "молоко", stress_marked: "молоко́",
      gender: "neuter", morphology: { aspect: "perfective" } } },
    exercises: [{ type: "choice", items: [{ concept: "c:milk", prompt: "leche",
      answer: "молоко", options: ["молоко", "вода"] }] }],
  };
  const german = renderLesson({ t: tt, lesson, uiLang: "de", srcLang: "es" });
  assert.match(german, /Betonung: молоко́/);
  assert.match(german, /Genus: Neutrum/);
  assert.match(german, /Aspekt: perfektiv/);
  const japanese = renderLesson({ t: tt, lesson, uiLang: "ja", srcLang: "es" });
  assert.match(japanese, /アクセント: молоко́/);
  assert.match(japanese, /性: 中性/);
  assert.match(japanese, /アスペクト: 完了相/);
});

test("renderLessonList agrupa unidades y refleja el progreso persistido", () => {
  const lessons = [
    { ...LESSON, id: "fr-u1-l1", unit: 1, lesson: 1 },
    { ...LESSON, id: "fr-u1-l2", unit: 1, lesson: 2, title: { es: "Despedidas" } },
    { ...LESSON, id: "fr-u2-l1", unit: 2, lesson: 1, title: { es: "La ciudad" } },
  ];
  const store = { getLessonProgress: (_s, _t, id) => id === "fr-u1-l1" ? { answered: 2, completed: true } : { answered: 0, completed: false } };
  const html = renderLessonList({ t: tt, lessons, uiLang: "es", store, srcLang: "es", targetLang: "fr" });
  assert.match(html, /lesson-unit/);
  assert.match(html, /lesson-editorial-card is-complete/);
  assert.match(html, /Progreso de unidades/);
  assert.match(html, /fr-u1-l2/);
});

test("renderLesson muestra portada editorial, progreso y navegación secuencial", () => {
  const lesson = { ...LESSON, id: "fr-u1-l2", unit: 1, lesson: 2, level: "A1", exercises: [{ items: [{ prompt: "hola", answer: "bonjour", options: ["bonjour", "salut"] }] }] };
  const lessons = [{ ...LESSON, id: "fr-u1-l1", lesson: 1 }, lesson, { ...LESSON, id: "fr-u1-l3", lesson: 3 }];
  const html = renderLesson({ t: tt, lesson, uiLang: "es", srcLang: "es", lessons, progress: { answered: 1, completed: false } });
  assert.match(html, /lesson-cover/);
  assert.match(html, /lesson-progress-panel/);
  assert.match(html, /fr-u1-l1/);
  assert.match(html, /fr-u1-l3/);
  assert.match(html, /Anterior/);
  assert.match(html, /Siguiente/);
});

test("renderLesson localiza los controles de ejercicio según el idioma de interfaz", () => {
  const lesson = { ...LESSON, exercises: [
    { type: "typing", title: { es: "Escritura" }, items: [{ prompt: "bonjour", answer: "hello" }] },
    { type: "listening", title: { es: "Escucha" }, items: [{ prompt: "bonjour", audioText: "bonjour", audioLang: "fr", answer: "hello", options: ["hello", "goodbye"] }] },
    { type: "ordering", title: { es: "Orden" }, items: [{ tokens: ["bonjour", "!"], answer: ["bonjour", "!"] }] },
  ] };
  const german = renderLesson({ t: tt, lesson, uiLang: "de", srcLang: "es" });
  assert.match(german, /Schreibe deine Antwort/);
  assert.match(german, /Prüfen/);
  assert.match(german, /Höre zu und antworte/);
  assert.match(german, /Nach oben/);
  const japanese = renderLesson({ t: tt, lesson, uiLang: "ja", srcLang: "es" });
  assert.match(japanese, /答えを入力してください/);
  assert.match(japanese, /聞いて答えてください/);
  assert.match(japanese, /訳を書いてください/);
  const chinese = renderLesson({ t: tt, lesson, uiLang: "zh", srcLang: "es" });
  assert.match(chinese, /写出翻译/);
});


test("renderLesson локализует упражнения и лексические подсказки на русском", () => {
  const lesson = {
    ...LESSON,
    concepts: ["c:milk"],
    lexical_metadata: { "c:milk": { term: "молоко", stress_marked: "молоко́",
      gender: "neuter", morphology: { aspect: "perfective" } } },
    exercises: [
      { type: "choice", items: [{ concept: "c:milk", prompt: "leche", answer: "молоко", options: ["молоко", "вода"] }] },
      { type: "typing", items: [{ concept: "c:milk", prompt: "молоко", answer: "milk" }] },
      { type: "listening", items: [{ concept: "c:milk", prompt: "молоко", audioText: "молоко", audioLang: "ru", answer: "milk", options: ["milk", "water"] }] },
    ],
  };
  const html = renderLesson({ t: tt, lesson, uiLang: "ru", srcLang: "es" });
  assert.match(html, /Напишите перевод/);
  assert.match(html, /Введите ответ/);
  assert.match(html, /Прослушайте и ответьте/);
  assert.match(html, /Ударение: молоко́/);
  assert.match(html, /Род: средний/);
  assert.match(html, /Вид: совершенный/);
});
