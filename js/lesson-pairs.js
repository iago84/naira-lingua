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

function listeningOptions(item, lessonConcepts, sourceIndex) {
  const answer = sourceIndex.get(item.concept)?.term;
  if (!answer) return item.options || [];
  const unique = new Map();
  for (const conceptId of lessonConcepts) {
    if (conceptId === item.concept) continue;
    const term = sourceIndex.get(conceptId)?.term;
    if (term && norm(term) !== norm(answer) && !unique.has(norm(term))) {
      unique.set(norm(term), term);
    }
  }
  const candidates = [...unique.values()];
  if (!candidates.length) return [answer];
  const wanted = Math.max(2, Math.min(4, (item.options || []).length || 4));
  const seed = [...String(item.concept || "")].reduce((sum, char) => sum + char.charCodeAt(0), 0);
  const start = seed % candidates.length;
  const rotated = [...candidates.slice(start), ...candidates.slice(0, start)];
  const choices = [answer, ...rotated.slice(0, wanted - 1)];
  const shift = seed % choices.length;
  return [...choices.slice(shift), ...choices.slice(0, shift)];
}

/**
 * Rebuild language-bearing exercise fields for the active source/target pair.
 * Editorial source files remain untouched; only the runtime lesson copy is adapted.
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
          options: listeningOptions(item, lessonConcepts, sourceIndex),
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
