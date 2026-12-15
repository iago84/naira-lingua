import { test } from "node:test";
import assert from "node:assert/strict";
import { adaptLessonExercises } from "../lesson-pairs.js";

const normalizeTerm = value => String(value ?? "").normalize("NFC").trim().toLocaleLowerCase();
const normalizeMatchingLabel = value => normalizeTerm(value)
  .replace(/^[.,!?;:。！？、，؛؟।]+|[.,!?;:。！？、，؛؟।]+$/g, "");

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

test("adapta typing a la lengua objetivo y conserva el prompt de origen", () => {
  const [typing] = adaptLessonExercises([{ type: "typing", items: [
    { concept: "hello", prompt: "hola", answer: "Hello.", answers: ["Hello."] },
  ] }], { lessonConcepts: ["hello", "morning"], sourceTerms, targetTerms, sourceLang: "fr", targetLang: "zh" });
  assert.equal(typing.items[0].prompt, "bonjour");
  assert.equal(typing.items[0].answer, "你好");
  assert.deepEqual(typing.items[0].answers, ["你好"]);
  assert.equal(typing.items[0].audioLang, "zh");
});

test("adapta listening: audio en destino y significado en origen", () => {
  const [listening] = adaptLessonExercises([{ type: "listening", items: [
    { concept: "hello", prompt: "你好", answer: "Hello.", audioLang: "zh", audioText: "你好",
      options: ["Hello.", "Good morning.", "Thank you."] },
  ] }], { lessonConcepts: ["hello", "morning", "thanks"], sourceTerms, targetTerms, sourceLang: "fr", targetLang: "zh" });
  assert.equal(listening.items[0].prompt, "你好");
  assert.equal(listening.items[0].answer, "bonjour");
  assert.ok(listening.items[0].options.includes("bonjour"));
  assert.ok(listening.items[0].options.every(option => ["bonjour", "bonjour matin", "merci"].includes(option)));
  assert.equal(listening.items[0].audioLang, "zh");
});

test("reconstruye matching en el sentido origen-destino seleccionado", () => {
  const [matching] = adaptLessonExercises([{ type: "matching", items: [{ pairs: [
    { left: "你好", right: "hola" },
    { left: "早上好", right: "buenos días" },
  ] }] }], { lessonConcepts: ["hello", "morning"], sourceTerms, targetTerms, sourceLang: "fr", targetLang: "zh" });
  // Only concepts represented in the authored matching exercise are retained.
  assert.deepEqual(matching.items[0].pairs, [
    { left: "bonjour", right: "你好" },
    { left: "bonjour matin", right: "早上好" },
  ]);
  assert.deepEqual(matching.items[0].options, ["你好", "早上好"]);
});

test("choice mantiene opciones objetivo y sustituye la respuesta por el término destino", () => {
  const [choice] = adaptLessonExercises([{ type: "choice", items: [
    { concept: "hello", prompt: "hola", answer: "你好", options: ["你好", "早上好"] },
  ] }], { lessonConcepts: ["hello", "morning"], sourceTerms, targetTerms, sourceLang: "fr", targetLang: "zh" });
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
      const [choice, listening, typing, matching] = adaptLessonExercises([
        { type: "choice", items: [{ concept: "hello", prompt: "hola", answer: "en:hello", options: ["en:hello", "en:morning"] }] },
        { type: "listening", items: [{ concept: "hello", prompt: "en:hello", answer: "en:hello", audioLang: targetLang, audioText: "en:hello", options: ["en:hello", "en:morning", "hola", "buenos días", `${targetLang}:hello`] }] },
        { type: "typing", items: [{ concept: "hello", prompt: "hola", answer: "en:hello", answers: ["en:hello"] }] },
        { type: "matching", items: [{ pairs: [
          { left: `${targetLang}:hello`, right: `${sourceLang}:hello` },
          { left: `${targetLang}:morning`, right: `${sourceLang}:morning` },
        ] }] },
      ], {
        lessonConcepts: ids,
        sourceTerms,
        targetTerms,
        sourceLang,
        targetLang,
      });
      assert.equal(choice.items[0].prompt, `${sourceLang}:hello`);
      assert.equal(choice.items[0].answer, `${targetLang}:hello`);
      assert.equal(listening.items[0].prompt, `${targetLang}:hello`);
      assert.equal(listening.items[0].answer, `${sourceLang}:hello`);
      assert.equal(listening.items[0].audioLang, targetLang);
      assert.equal(listening.items[0].options.length, 2);
      assert.ok(listening.items[0].options.includes(`${sourceLang}:hello`));
      assert.ok(listening.items[0].options.every(option => [`${sourceLang}:hello`, `${sourceLang}:morning`].includes(option)));
      assert.equal(typing.items[0].prompt, `${sourceLang}:hello`);
      assert.equal(typing.items[0].answer, `${targetLang}:hello`);
      assert.deepEqual(matching.items[0].pairs, [
        { left: `${sourceLang}:hello`, right: `${targetLang}:hello` },
        { left: `${sourceLang}:morning`, right: `${targetLang}:morning` },
      ]);
    }
  }
});


test("choice rebuilds options from canonical target terms, including Chinese variants", () => {
  const target = [
    { concept: "hello", term: "你好", lang: "zh", review: "verified", translit: "nǐ hǎo" },
    { concept: "yes", term: "是", lang: "zh", review: "verified", translit: "shì" },
    { concept: "no", term: "不", lang: "zh", review: "verified", translit: "bù" },
  ];
  const [choice] = adaptLessonExercises([{ type: "choice", items: [
    { concept: "yes", prompt: "sí", answer: "是的", options: ["是的", "不是", "你好"] },
  ] }], {
    lessonConcepts: ["hello", "yes", "no"],
    sourceTerms: [
      { concept: "hello", term: "hola", review: "verified" },
      { concept: "yes", term: "sí", review: "verified" },
      { concept: "no", term: "no", review: "verified" },
    ],
    targetTerms: target,
    sourceLang: "es",
    targetLang: "zh",
  });
  assert.equal(choice.items[0].answer, "是");
  assert.ok(choice.items[0].options.includes("是"));
  assert.ok(choice.items[0].options.every(option => ["你好", "是", "不"].includes(option)));
  assert.equal(choice.items[0].optionTranslit["是"], "shì");
});

test("matching conserva los conceptos incluidos en el ejercicio original", () => {
  const [matching] = adaptLessonExercises([{ type: "matching", items: [{
    concept: "hello",
    pairs: [
      { left: "你好", right: "hola" },
      { left: "早上好", right: "buenos días" },
    ],
  }] }], {
    lessonConcepts: ["hello", "morning", "thanks"],
    sourceTerms: [
      { concept: "hello", term: "bonjour", review: "verified" },
      { concept: "morning", term: "bon matin", review: "verified" },
      { concept: "thanks", term: "merci", review: "verified" },
    ],
    targetTerms: [
      { concept: "hello", term: "你好", review: "verified" },
      { concept: "morning", term: "早上好", review: "verified" },
      { concept: "thanks", term: "谢谢", review: "verified" },
    ],
    sourceLang: "fr",
    targetLang: "zh",
  });
  assert.deepEqual(matching.items[0].pairs, [
    { left: "bonjour", right: "你好" },
    { left: "bon matin", right: "早上好" },
  ]);
});

test("no conserva opciones ni respuestas de otro idioma si falta un término", () => {
  const [listening, typing, choice] = adaptLessonExercises([
    { type: "listening", items: [{ concept: "hello", answer: "Hello.", options: ["Hello.", "Bye."] }] },
    { type: "typing", items: [{ concept: "hello", answer: "Hello.", answers: ["Hello."] }] },
    { type: "choice", items: [{ concept: "hello", answer: "Hello.", options: ["Hello.", "Bye."] }] },
  ], {
    lessonConcepts: ["hello"],
    sourceTerms: [],
    targetTerms: [{ concept: "hello", term: "你好", review: "verified" }],
    sourceLang: "es",
    targetLang: "zh",
  });
  assert.equal(listening.items.length, 0);
  assert.equal(typing.items.length, 0);
  assert.equal(choice.items.length, 0);
});


test("matching reconoce variantes autorizadas del término objetivo", () => {
  const [matching] = adaptLessonExercises([{ type: "matching", items: [{
    pairs: [
      { left: "你好呀", right: "hola" },
      { left: "早上好", right: "buenos días" },
    ],
  }] }], {
    lessonConcepts: ["hello", "morning"],
    sourceTerms: [
      { concept: "hello", term: "bonjour", review: "verified" },
      { concept: "morning", term: "bonjour matin", review: "verified" },
    ],
    targetTerms: [
      { concept: "hello", term: "你好", review: "verified" },
      { concept: "hello", term: "你好呀", review: "verified" },
      { concept: "morning", term: "早上好", review: "verified" },
    ],
    sourceLang: "fr",
    targetLang: "zh",
  });
  assert.deepEqual(matching.items[0].pairs, [
    { left: "bonjour", right: "你好" },
    { left: "bonjour matin", right: "早上好" },
  ]);
});

test("no crea preguntas de elección con una sola opción", () => {
  const [choice] = adaptLessonExercises([{ type: "choice", items: [
    { concept: "hello", prompt: "hola", answer: "你好", options: ["你好"] },
  ] }], {
    lessonConcepts: ["hello"],
    sourceTerms: [{ concept: "hello", term: "hola", review: "verified" }],
    targetTerms: [{ concept: "hello", term: "你好", review: "verified" }],
    sourceLang: "es",
    targetLang: "zh",
  });
  assert.equal(choice.items.length, 0);
});

import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { resolve } from "node:path";

const activeLanguages = ["de", "en", "es", "fr", "gl", "hi", "it", "ja", "pt", "ru", "sw", "ur", "zh"];
const repoRoot = resolve(fileURLToPath(new URL("../../", import.meta.url)));
const readPack = name => JSON.parse(readFileSync(resolve(repoRoot, name), "utf8"));
const termPacks = Object.fromEntries(activeLanguages.map(lang => [lang, readPack(`data/terms.${lang}.json`)]));
const lessonPacks = Object.fromEntries(activeLanguages.map(lang => [lang, readPack(`data/lessons.${lang}.json`)]));
const preferredTerms = rows => {
  const index = new Map();
  for (const row of rows) {
    const current = index.get(row.concept);
    if (!current || (row.review === "verified" && current.review !== "verified")) index.set(row.concept, row);
  }
  return index;
};

test("integra los 13 paquetes reales en las 156 parejas dirigidas", t => {
  let checkedLessons = 0;
  let checkedItems = 0;
  let originalItems = 0;
  const droppedByType = {};
  const droppedBySource = {};
  const droppedByTarget = {};
  const droppedByPair = {};
  const droppedMatchingLessons = {};
  for (const targetLang of activeLanguages) {
    const targetTerms = termPacks[targetLang];
    const targetTermByConcept = new Map([...preferredTerms(targetTerms)].map(([concept, row]) => [concept, row.term]));
    const targetTermSet = new Set(targetTerms.map(row => row.term).filter(Boolean));
    const verifiedTargetTermsByConcept = new Map();
    for (const row of targetTerms) if (row.review === "verified" && row.term) {
      const values = verifiedTargetTermsByConcept.get(row.concept) || [];
      values.push(row.term);
      verifiedTargetTermsByConcept.set(row.concept, values);
    }
    for (const sourceLang of activeLanguages) {
      if (sourceLang === targetLang) continue;
      const sourceTerms = termPacks[sourceLang];
      const sourceTermByConcept = new Map([...preferredTerms(sourceTerms)].map(([concept, row]) => [concept, row.term]));
      const sourceTermSet = new Set(sourceTerms.map(row => row.term).filter(Boolean));
      for (const lesson of lessonPacks[targetLang]) {
        const adapted = adaptLessonExercises(lesson.exercises, {
          lessonConcepts: lesson.concepts || [],
          sourceTerms,
          targetTerms,
          sourceLang,
          targetLang,
          referenceTerms: [...termPacks.es, ...termPacks.en],
        });
        checkedLessons += 1;
        for (let exerciseIndex = 0; exerciseIndex < (lesson.exercises || []).length; exerciseIndex += 1) {
          const original = lesson.exercises[exerciseIndex];
          const current = adapted[exerciseIndex];
          const originalCount = (original.items || []).length;
          const adaptedCount = (current.items || []).length;
          originalItems += originalCount;
          const dropped = originalCount - adaptedCount;
          droppedByType[original.type] = (droppedByType[original.type] || 0) + dropped;
          droppedBySource[sourceLang] = (droppedBySource[sourceLang] || 0) + dropped;
          droppedByTarget[targetLang] = (droppedByTarget[targetLang] || 0) + dropped;
          const pairKey = sourceLang + "->" + targetLang;
          droppedByPair[pairKey] = (droppedByPair[pairKey] || 0) + dropped;
          if (original.type === "matching" && dropped > 0) {
            const rows = droppedMatchingLessons[targetLang] || [];
            if (!rows.some(row => row.lesson === lesson.id)) {
              rows.push({ lesson: lesson.id, pairs: (original.items || []).map(item => (item.pairs || []).map(pair => pair.left)) });
            }
            droppedMatchingLessons[targetLang] = rows;
          }
        }
        for (const exercise of adapted) {
          for (const item of exercise.items || []) {
            checkedItems += 1;
            if (exercise.type === "choice") {
              assert.equal(item.prompt, sourceTermByConcept.get(item.concept), `${sourceLang}→${targetLang} choice prompt ${item.concept}`);
              assert.equal(item.answer, targetTermByConcept.get(item.concept), `${sourceLang}→${targetLang} choice answer ${item.concept}`);
              assert.ok(item.options.length >= 2 && item.options.every(value => targetTermSet.has(value)), `${sourceLang}→${targetLang} choice options`);
              const choiceOptions = item.options.map(normalizeTerm);
              assert.equal(new Set(choiceOptions).size, choiceOptions.length, `${sourceLang}→${targetLang} choice options must be unique`);
              assert.equal(choiceOptions.filter(value => value === normalizeTerm(item.answer)).length, 1, `${sourceLang}→${targetLang} choice must contain exactly one correct option`);
            } else if (exercise.type === "listening") {
              assert.equal(item.prompt, targetTermByConcept.get(item.concept), `${sourceLang}→${targetLang} listening prompt`);
              assert.equal(item.audioText, targetTermByConcept.get(item.concept), `${sourceLang}→${targetLang} listening audio`);
              assert.equal(item.audioLang, targetLang);
              assert.equal(item.answer, sourceTermByConcept.get(item.concept), `${sourceLang}→${targetLang} listening answer`);
              assert.ok(item.options.length >= 2 && item.options.every(value => sourceTermSet.has(value)), `${sourceLang}→${targetLang} listening options`);
              const listeningOptions = item.options.map(normalizeTerm);
              assert.equal(new Set(listeningOptions).size, listeningOptions.length, `${sourceLang}→${targetLang} listening options must be unique`);
              assert.equal(listeningOptions.filter(value => value === normalizeTerm(item.answer)).length, 1, `${sourceLang}→${targetLang} listening must contain exactly one correct option`);
            } else if (exercise.type === "typing") {
              assert.equal(item.prompt, sourceTermByConcept.get(item.concept), `${sourceLang}→${targetLang} typing prompt`);
              assert.equal(item.answer, targetTermByConcept.get(item.concept), `${sourceLang}→${targetLang} typing answer`);
              assert.ok(item.answers.includes(targetTermByConcept.get(item.concept)));
              const allowedAnswers = new Set([targetTermByConcept.get(item.concept), ...(verifiedTargetTermsByConcept.get(item.concept) || [])]);
              assert.ok(item.answers.every(value => allowedAnswers.has(value)), `${sourceLang}→${targetLang} typing accepted variants must be canonical or verified`);
              assert.equal(item.audioLang, targetLang);
            } else if (exercise.type === "matching") {
              assert.ok(item.pairs.length >= 2);
              assert.equal(new Set(item.pairs.map(pair => normalizeMatchingLabel(pair.left))).size, item.pairs.length, `${sourceLang}→${targetLang} matching source terms must be unique`);
              assert.equal(new Set(item.pairs.map(pair => normalizeMatchingLabel(pair.right))).size, item.pairs.length, `${sourceLang}→${targetLang} matching target terms must be unique`);
              for (const pair of item.pairs) {
                assert.ok(sourceTermSet.has(pair.left), `${sourceLang}→${targetLang} matching source`);
                assert.ok(targetTermSet.has(pair.right), `${sourceLang}→${targetLang} matching target`);
              }
            }
          }
        }
      }
    }
  }
  assert.equal(checkedLessons, 13 * 12 * 20);
  assert.ok(checkedItems > 0, "la integración debe validar ejercicios reales");
  assert.equal(checkedItems, originalItems, "ningún ítem de ejercicio debe perderse en las 156 parejas");
  assert.equal(droppedByType.matching || 0, 0, "todos los ejercicios de asociación originales deben reconstruirse");
  t.diagnostic("real-corpus pair audit: lessons=" + checkedLessons + ", originalItems=" + originalItems + ", adaptedItems=" + checkedItems + ", droppedByType=" + JSON.stringify(droppedByType) + ", droppedBySource=" + JSON.stringify(droppedBySource) + ", droppedByTarget=" + JSON.stringify(droppedByTarget) + ", droppedByPair=" + JSON.stringify(droppedByPair) + ", droppedMatchingLessons=" + JSON.stringify(droppedMatchingLessons));
});


test("typing acepta variantes explícitamente verificadas del idioma objetivo", () => {
  const [typing] = adaptLessonExercises([{ type: "typing", items: [
    { concept: "hello", prompt: "hola", answer: "Hello.", answers: ["Hello."] },
  ] }], {
    lessonConcepts: ["hello"],
    sourceTerms: [{ concept: "hello", term: "hola", review: "verified" }],
    targetTerms: [
      { concept: "hello", term: "你好", review: "verified" },
      { concept: "hello", term: "您好", review: "verified" },
      { concept: "hello", term: "你好呀", review: "needs_review" },
    ],
    sourceLang: "es",
    targetLang: "zh",
  });
  assert.equal(typing.items[0].answer, "你好");
  assert.deepEqual(typing.items[0].answers, ["你好", "您好"]);
  assert.ok(!typing.items[0].answers.includes("你好呀"));
});


test("matching resuelve puntuación editorial alrededor de los términos", () => {
  const [matching] = adaptLessonExercises([{ type: "matching", items: [{
    pairs: [
      { left: "Hallo.", right: "hola" },
      { left: "Guten Morgen!", right: "buenos días" },
      { left: "Danke.", right: "gracias" },
    ],
  }] }], {
    lessonConcepts: ["hello", "morning", "thanks"],
    sourceTerms: [
      { concept: "hello", term: "bonjour", review: "verified" },
      { concept: "morning", term: "bon matin", review: "verified" },
      { concept: "thanks", term: "merci", review: "verified" },
    ],
    targetTerms: [
      { concept: "hello", term: "Hallo", review: "verified" },
      { concept: "morning", term: "Guten Morgen", review: "verified" },
      { concept: "thanks", term: "Danke", review: "verified" },
    ],
    sourceLang: "fr",
    targetLang: "de",
  });
  assert.deepEqual(matching.items[0].pairs, [
    { left: "bonjour", right: "Hallo" },
    { left: "bon matin", right: "Guten Morgen" },
    { left: "merci", right: "Danke" },
  ]);
});



test("matching resuelve variantes separadas por barra en las anclas editoriales", () => {
  const [matching] = adaptLessonExercises([{ type: "matching", items: [{
    pairs: [
      { left: "viaggio", right: "viaje" },
      { left: "tragitto", right: "trayecto" },
    ],
  }] }], {
    lessonConcepts: ["trip", "journey"],
    sourceTerms: [
      { concept: "trip", term: "voyage", review: "verified" },
      { concept: "journey", term: "trajet", review: "verified" },
    ],
    targetTerms: [
      { concept: "trip", term: "viaggio", review: "verified" },
      { concept: "journey", term: "viaggio / viaggi", review: "auto_imported" },
    ],
    referenceTerms: [
      { concept: "trip", term: "viaje", review: "verified" },
      { concept: "journey", term: "viaje / trayecto", review: "verified" },
    ],
    sourceLang: "fr",
    targetLang: "it",
  });
  assert.deepEqual(matching.items[0].pairs, [
    { left: "voyage", right: "viaggio" },
    { left: "trajet", right: "viaggio / viaggi" },
  ]);
});



test("matching prioriza el ancla bilingüe cuando una variante objetivo colisiona", () => {
  const [matching] = adaptLessonExercises([{ type: "matching", items: [{
    pairs: [
      { left: "tempo", right: "tiempo / hora" },
      { left: "reloxo / hora", right: "reloj / hora" },
      { left: "segundo", right: "segundo (unidad de tiempo)" },
    ],
  }] }], {
    lessonConcepts: ["time", "clock", "second"],
    sourceTerms: [
      { concept: "time", term: "temps", review: "verified" },
      { concept: "clock", term: "horloge", review: "verified" },
      { concept: "second", term: "seconde", review: "verified" },
    ],
    targetTerms: [
      { concept: "time", term: "Hora / hora", review: "auto_imported" },
      { concept: "clock", term: "Reloxo / Tempo", review: "auto_imported" },
      { concept: "second", term: "Segundo (tempo)", review: "auto_imported" },
    ],
    referenceTerms: [
      { concept: "time", term: "tiempo / hora", review: "verified" },
      { concept: "clock", term: "reloj / hora", review: "verified" },
      { concept: "second", term: "segundo (tiempo)", review: "verified" },
    ],
    sourceLang: "fr",
    targetLang: "gl",
  });
  assert.deepEqual(matching.items[0].pairs, [
    { left: "temps", right: "Hora / hora" },
    { left: "horloge", right: "Reloxo / Tempo" },
    { left: "seconde", right: "Segundo (tempo)" },
  ]);
});



test("matching rechaza anclas exactas que apuntan a conceptos distintos", () => {
  const [matching] = adaptLessonExercises([{ type: "matching", items: [{
    pairs: [
      { left: "eins", right: "dos" },
      { left: "zwei", right: "uno" },
    ],
  }] }], {
    lessonConcepts: ["one", "two"],
    sourceTerms: [
      { concept: "one", term: "un", review: "verified" },
      { concept: "two", term: "deux", review: "verified" },
    ],
    targetTerms: [
      { concept: "one", term: "eins", review: "verified" },
      { concept: "two", term: "zwei", review: "verified" },
    ],
    referenceTerms: [
      { concept: "one", term: "uno", review: "verified" },
      { concept: "two", term: "dos", review: "verified" },
    ],
    sourceLang: "fr",
    targetLang: "de",
  });
  assert.equal(matching.items.length, 0);
});



test("typing conserva respuestas inglesas alineadas con el diálogo solo para destino inglés", () => {
  const exercise = [{ type: "typing", items: [{
    concept: "work", prompt: "trabajo", answer: "work", answers: ["work"],
  }] }];
  const lessonDialogue = [{ concept: "work", en: "work" }];
  const [english] = adaptLessonExercises(exercise, {
    lessonConcepts: ["work"],
    sourceTerms: [{ concept: "work", term: "trabajo", review: "verified" }],
    targetTerms: [{ concept: "work", term: "work /", review: "auto_imported" }],
    sourceLang: "es",
    targetLang: "en",
    lessonDialogue,
  });
  assert.deepEqual(english.items[0].answers, ["work /", "work"]);

  const [german] = adaptLessonExercises(exercise, {
    lessonConcepts: ["work"],
    sourceTerms: [{ concept: "work", term: "trabajo", review: "verified" }],
    targetTerms: [{ concept: "work", term: "Arbeit", review: "verified" }],
    sourceLang: "es",
    targetLang: "de",
    lessonDialogue,
  });
  assert.deepEqual(german.items[0].answers, ["Arbeit"]);
});



test("matching elimina homónimos que harían ambiguo el lado de origen", () => {
  const [matching] = adaptLessonExercises([{ type: "matching", items: [{
    pairs: [
      { left: "Hallo.", right: "hola" },
      { left: "Guten Morgen.", right: "buenos días" },
      { left: "Guten Tag.", right: "buenas tardes" },
    ],
  }] }], {
    lessonConcepts: ["hello", "morning", "afternoon", "thanks", "night"],
    sourceTerms: [
      { concept: "hello", term: "bonjour", review: "verified" },
      { concept: "morning", term: "Bonjour.", review: "auto_imported" },
      { concept: "afternoon", term: "Bonjour.", review: "auto_imported" },
      { concept: "thanks", term: "merci", review: "verified" },
      { concept: "night", term: "bonne nuit", review: "verified" },
    ],
    targetTerms: [
      { concept: "hello", term: "Hallo.", review: "verified" },
      { concept: "morning", term: "Guten Morgen.", review: "verified" },
      { concept: "afternoon", term: "Guten Tag.", review: "verified" },
      { concept: "thanks", term: "Danke.", review: "verified" },
      { concept: "night", term: "Gute Nacht.", review: "verified" },
    ],
    referenceTerms: [
      { concept: "hello", term: "hola", review: "verified" },
      { concept: "morning", term: "buenos días", review: "verified" },
      { concept: "afternoon", term: "buenas tardes", review: "verified" },
      { concept: "thanks", term: "gracias", review: "verified" },
      { concept: "night", term: "buenas noches", review: "verified" },
    ],
    sourceLang: "fr",
    targetLang: "de",
  });
  assert.deepEqual(matching.items[0].pairs, [
    { left: "bonjour", right: "Hallo." },
    { left: "merci", right: "Danke." },
    { left: "bonne nuit", right: "Gute Nacht." },
  ]);
});
