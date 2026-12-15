import { test } from "node:test";
import assert from "node:assert/strict";
import { adaptLessonExercises } from "../lesson-pairs.js";

const concepts = [
  { id: "hello", gloss_es: "hola" },
  { id: "morning", gloss_es: "buenos días" },
  { id: "thanks", gloss_es: "gracias" },
];
const sourceTerms = [
  { concept: "hello", term: "bonjour", lang: "fr", review: "verified" },
  { concept: "morning", term: "bonjour matin", lang: "fr", review: "verified" },
  { concept: "thanks", term: "merci", lang: "fr", review: "verified" },
];
const targetTerms = [
  { concept: "hello", term: "你好", lang: "zh", review: "verified", translit: "nǐ hǎo" },
  { concept: "morning", term: "早上好", lang: "zh", review: "verified", translit: "zǎo shàng hǎo" },
  { concept: "thanks", term: "谢谢", lang: "zh", review: "verified", translit: "xiè xiè" },
];
const englishTerms = [
  { concept: "hello", term: "Hello.", lang: "en", review: "verified" },
  { concept: "morning", term: "Good morning.", lang: "en", review: "verified" },
  { concept: "thanks", term: "Thank you.", lang: "en", review: "verified" },
];

test("adapta typing a la lengua objetivo y conserva el prompt de origen", () => {
  const [typing] = adaptLessonExercises([{ type: "typing", items: [
    { concept: "hello", prompt: "hola", answer: "Hello.", answers: ["Hello."] },
  ] }], { lessonConcepts: ["hello"], concepts, sourceTerms, targetTerms, englishTerms, sourceLang: "fr", targetLang: "zh" });
  assert.equal(typing.items[0].prompt, "bonjour");
  assert.equal(typing.items[0].answer, "你好");
  assert.deepEqual(typing.items[0].answers, ["你好"]);
  assert.equal(typing.items[0].audioLang, "zh");
});

test("adapta listening: audio en destino y significado en origen", () => {
  const [listening] = adaptLessonExercises([{ type: "listening", items: [
    { concept: "hello", prompt: "你好", answer: "Hello.", audioLang: "zh", audioText: "你好",
      options: ["Hello.", "Good morning.", "Thank you."] },
  ] }], { lessonConcepts: ["hello", "morning", "thanks"], concepts, sourceTerms, targetTerms, englishTerms, sourceLang: "fr", targetLang: "zh" });
  assert.equal(listening.items[0].prompt, "你好");
  assert.equal(listening.items[0].answer, "bonjour");
  assert.deepEqual(listening.items[0].options, ["bonjour", "bonjour matin", "merci"]);
  assert.equal(listening.items[0].audioLang, "zh");
});

test("reconstruye matching en el sentido origen-destino seleccionado", () => {
  const [matching] = adaptLessonExercises([{ type: "matching", items: [{ pairs: [
    { left: "你好", right: "hola" },
  ] }] }], { lessonConcepts: ["hello", "morning"], concepts, sourceTerms, targetTerms, englishTerms, sourceLang: "fr", targetLang: "zh" });
  assert.deepEqual(matching.items[0].pairs, [
    { left: "bonjour", right: "你好" },
    { left: "bonjour matin", right: "早上好" },
  ]);
  assert.deepEqual(matching.items[0].options, ["你好", "早上好"]);
});

test("choice mantiene opciones objetivo y sustituye la respuesta por el término destino", () => {
  const [choice] = adaptLessonExercises([{ type: "choice", items: [
    { concept: "hello", prompt: "hola", answer: "你好", options: ["你好", "早上好"] },
  ] }], { lessonConcepts: ["hello"], concepts, sourceTerms, targetTerms, englishTerms, sourceLang: "fr", targetLang: "zh" });
  assert.equal(choice.items[0].prompt, "bonjour");
  assert.equal(choice.items[0].answer, "你好");
});

test("la adaptación mantiene la dirección correcta en las 156 parejas de idiomas activas", () => {
  const languages = ["de", "en", "es", "fr", "gl", "hi", "it", "ja", "pt", "ru", "sw", "ur", "zh"];
  const ids = ["hello", "morning"];
  const rows = lang => ids.map(id => ({
    concept: id,
    lang,
    term: `${lang}:${id}`,
    review: "verified",
  }));
  for (const sourceLang of languages) {
    for (const targetLang of languages) {
      if (sourceLang === targetLang) continue;
      const sourceTerms = rows(sourceLang);
      const targetTerms = rows(targetLang);
      const englishTerms = rows("en");
      const [choice, listening, typing, matching] = adaptLessonExercises([
        { type: "choice", items: [{ concept: "hello", prompt: "hola", answer: "en:hello", options: ["en:hello", "en:morning"] }] },
        { type: "listening", items: [{ concept: "hello", prompt: "en:hello", answer: "en:hello", audioLang: targetLang, audioText: "en:hello", options: ["en:hello", "en:morning", "hola", "buenos días", `${targetLang}:hello`] }] },
        { type: "typing", items: [{ concept: "hello", prompt: "hola", answer: "en:hello", answers: ["en:hello"] }] },
        { type: "matching", items: [{ pairs: [] }] },
      ], {
        lessonConcepts: ids,
        concepts: [{ id: "hello", gloss_es: "hola" }, { id: "morning", gloss_es: "buenos días" }],
        sourceTerms,
        targetTerms,
        englishTerms,
        sourceLang,
        targetLang,
      });
      assert.equal(choice.items[0].prompt, `${sourceLang}:hello`);
      assert.equal(choice.items[0].answer, `${targetLang}:hello`);
      assert.equal(listening.items[0].prompt, `${targetLang}:hello`);
      assert.equal(listening.items[0].answer, `${sourceLang}:hello`);
      assert.equal(listening.items[0].audioLang, targetLang);
      assert.deepEqual(listening.items[0].options, [
        `${sourceLang}:hello`,
        `${sourceLang}:morning`,
        `${sourceLang}:hello`,
        `${sourceLang}:morning`,
        `${sourceLang}:hello`,
      ]);
      assert.equal(typing.items[0].prompt, `${sourceLang}:hello`);
      assert.equal(typing.items[0].answer, `${targetLang}:hello`);
      assert.deepEqual(matching.items[0].pairs, [
        { left: `${sourceLang}:hello`, right: `${targetLang}:hello` },
        { left: `${sourceLang}:morning`, right: `${targetLang}:morning` },
      ]);
    }
  }
});
