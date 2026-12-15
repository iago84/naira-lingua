const norm = value => String(value ?? "").normalize("NFC").trim().toLocaleLowerCase();

function indexTerms(rows = []) {
  const index = new Map();
  for (const row of rows) {
    const current = index.get(row.concept);
    if (!current || (row.review === "verified" && current.review !== "verified")) {
      index.set(row.concept, row);
    }
  }
  return index;
}

function acceptedTerms(concept, termRows, canonical) {
  const values = [canonical, ...termRows
    .filter(row => row.concept === concept && row.review === "verified")
    .map(row => row.term)]
    .filter(Boolean);
  return [...new Map(values.map(value => [norm(value), value])).values()];
}

function optionsFor(concept, lessonConcepts, termIndex, limit = 4) {
  const available = [...new Set(lessonConcepts)]
    .filter(id => termIndex.has(id) && termIndex.get(id)?.term)
    .map(id => ({ concept: id, term: termIndex.get(id).term }));
  const answer = termIndex.get(concept)?.term;
  if (!answer || !available.some(row => row.concept === concept)) return [];
  const seed = [...String(concept || "")].reduce((sum, char) => sum + char.charCodeAt(0), 0);
  const distractors = available.filter(row => row.concept !== concept && norm(row.term) !== norm(answer));
  const uniqueDistractors = [...new Map(distractors.map(row => [norm(row.term), row])).values()];
  const start = uniqueDistractors.length ? seed % uniqueDistractors.length : 0;
  const rotated = [...uniqueDistractors.slice(start), ...uniqueDistractors.slice(0, start)];
  const selected = [{ concept, term: answer }, ...rotated.slice(0, Math.max(0, limit - 1))];
  if (selected.length < 2) return [];
  const shift = seed % selected.length;
  return [...selected.slice(shift), ...selected.slice(0, shift)].map(row => row.term);
}

function optionTransliterations(options, termIndex, lessonConcepts) {
  const byTerm = new Map(lessonConcepts.map(id => [norm(termIndex.get(id)?.term), termIndex.get(id)?.translit || ""]));
  return Object.fromEntries(options.map(term => [term, byTerm.get(norm(term)) || ""]));
}

function matchingPairsForItem(item, lessonConcepts, sourceIndex, targetIndex, targetTerms) {
  const targetConceptByTerm = new Map();
  for (const row of targetTerms) {
    if (!lessonConcepts.includes(row.concept) || !row.term) continue;
    const key = norm(row.term);
    const previous = targetConceptByTerm.get(key);
    if (!previous || (row.review === "verified" && previous.review !== "verified")) {
      targetConceptByTerm.set(key, row);
    }
  }
  return (item.pairs || []).flatMap(pair => {
    const targetRow = targetConceptByTerm.get(norm(pair.left));
    const source = targetRow && sourceIndex.get(targetRow.concept);
    const target = targetRow && targetIndex.get(targetRow.concept);
    return source?.term && target?.term ? [{ left: source.term, right: target.term }] : [];
  });
}

/**
 * Rebuild language-bearing exercise fields for the active source/target pair.
 * Editorial source files remain untouched; only the runtime lesson copy is adapted.
 * Items requiring a missing source or target term are omitted rather than shown
 * with stale English/Spanish answers from the original static lesson.
 */
export function adaptLessonExercises(exercises = [], {
  lessonConcepts = [],
  sourceTerms = [],
  targetTerms = [],
  sourceLang = "es",
  targetLang = "",
} = {}) {
  const sourceIndex = indexTerms(sourceTerms);
  const targetIndex = indexTerms(targetTerms);

  return exercises.map(exercise => ({
    ...exercise,
    items: (exercise.items || []).flatMap(item => {
      const source = sourceIndex.get(item.concept);
      const target = targetIndex.get(item.concept);
      const sourceFields = source ? {
        prompt: source.term,
        promptTranslit: source.translit || "",
        promptLang: sourceLang,
      } : {};

      if (exercise.type === "listening") {
        if (!source?.term || !target?.term) return [];
        const options = optionsFor(item.concept, lessonConcepts, sourceIndex);
        if (!options.length) return [];
        return [{
          ...item,
          prompt: target.term,
          promptTranslit: target.translit || "",
          promptLang: targetLang,
          audioText: target.term,
          audioLang: targetLang,
          answer: source.term,
          options,
          optionTranslit: optionTransliterations(options, sourceIndex, lessonConcepts),
        }];
      }

      if (exercise.type === "typing") {
        if (!source?.term || !target?.term) return [];
        return [{
          ...item,
          ...sourceFields,
          answer: target.term,
          answers: acceptedTerms(item.concept, targetTerms, target.term),
          answerTranslit: target.translit || "",
          audioText: target.term,
          audioLang: targetLang,
        }];
      }

      if (exercise.type === "matching") {
        const pairs = matchingPairsForItem(item, lessonConcepts, sourceIndex, targetIndex, targetTerms);
        if (!pairs.length) return [];
        return [{
          ...item,
          pairs,
          options: pairs.map(pair => pair.right),
        }];
      }

      if (exercise.type === "choice") {
        if (!source?.term || !target?.term) return [];
        const options = optionsFor(item.concept, lessonConcepts, targetIndex);
        if (!options.length) return [];
        return [{
          ...item,
          ...sourceFields,
          answer: target.term,
          answerTranslit: target.translit || "",
          options,
          optionTranslit: optionTransliterations(options, targetIndex, lessonConcepts),
        }];
      }

      // Ordering is intentionally target-language-only; preserve its authored sequence.
      return [{ ...item }];
    }),
  }));
}
