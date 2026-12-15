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

/**
 * Rebuild language-bearing exercise fields for the active source/target pair.
 * Editorial source files remain untouched; only the runtime lesson copy is adapted.
 */
export function adaptLessonExercises(exercises = [], {
  lessonConcepts = [],
  concepts = [],
  sourceTerms = [],
  targetTerms = [],
  englishTerms = [],
  sourceLang = "es",
  targetLang = "",
} = {}) {
  const sourceIndex = indexTerms(sourceTerms);
  const targetIndex = indexTerms(targetTerms);
  const englishIndex = indexTerms(englishTerms);
  const conceptRows = new Map(concepts.map(concept => [concept.id, concept]));
  const sourceGlossIndex = new Map();

  for (const conceptId of lessonConcepts) {
    const concept = conceptRows.get(conceptId);
    if (concept?.gloss_es) sourceGlossIndex.set(norm(concept.gloss_es), conceptId);
    const english = englishIndex.get(conceptId)?.term;
    if (english) sourceGlossIndex.set(norm(english), conceptId);
    const source = sourceIndex.get(conceptId)?.term;
    if (source) sourceGlossIndex.set(norm(source), conceptId);
    const target = targetIndex.get(conceptId)?.term;
    if (target) sourceGlossIndex.set(norm(target), conceptId);
  }

  const sourceMeaning = value => {
    const conceptId = sourceGlossIndex.get(norm(value));
    return conceptId ? (sourceIndex.get(conceptId)?.term || value) : value;
  };

  const matchingPairs = lessonConcepts.flatMap(conceptId => {
    const source = sourceIndex.get(conceptId);
    const target = targetIndex.get(conceptId);
    return source?.term && target?.term
      ? [{ left: source.term, right: target.term }]
      : [];
  });

  return exercises.map(exercise => ({
    ...exercise,
    items: (exercise.items || []).map(item => {
      const source = sourceIndex.get(item.concept);
      const target = targetIndex.get(item.concept);
      const sourceFields = source ? {
        prompt: source.term,
        promptTranslit: source.translit || "",
        promptLang: sourceLang,
      } : {};

      if (exercise.type === "listening") {
        return {
          ...item,
          ...(target ? {
            prompt: target.term,
            promptTranslit: target.translit || "",
            promptLang: targetLang,
            audioText: target.term,
            audioLang: targetLang,
          } : {}),
          ...(source ? { answer: source.term } : {}),
          options: (item.options || []).map(sourceMeaning),
        };
      }

      if (exercise.type === "typing") {
        return {
          ...item,
          ...sourceFields,
          ...(target ? { answer: target.term, answers: [target.term] } : {}),
          ...(target ? { audioText: target.term, audioLang: targetLang } : {}),
        };
      }

      if (exercise.type === "matching") {
        return {
          ...item,
          pairs: matchingPairs,
          options: matchingPairs.map(pair => pair.right),
        };
      }

      if (exercise.type === "choice") {
        return {
          ...item,
          ...sourceFields,
          ...(target ? { answer: target.term } : {}),
        };
      }

      // Ordering is intentionally target-language-only; preserve its authored sequence.
      return { ...item };
    }),
  }));
}
