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

function acceptedTerms(concept, termRows, canonical, item, lessonDialogue, targetLang) {
  const values = [canonical, ...termRows
    .filter(row => row.concept === concept && row.review === "verified")
    .map(row => row.term)]
    .filter(Boolean);
  // Preserve an authored English answer when it exactly matches the same
  // lesson's English dialogue. This is not a verified lexical variant; it is
  // a context-backed accepted answer for the English target only.
  if (targetLang === "en") {
    const dialogueAnswer = lessonDialogue.find(row => row.concept === concept)?.en;
    if (dialogueAnswer) {
      const authored = item.answers || [item.answer];
      for (const value of authored) {
        if (value && norm(value) === norm(dialogueAnswer)) values.push(value);
      }
    }
  }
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

function matchingLookupKey(value) {
  return norm(value).replace(/\s*\([^)]*\)/gu, "").replace(/^[.,!?;:。！？、，؛؟।]+|[.,!?;:。！？、，؛؟।]+$/g, "");
}

function matchingUniquenessKey(value) {
  // Ignore decorative edge punctuation but retain parenthetical qualifiers
  // that may be essential to distinguish homonyms such as bank (river/bank).
  return norm(value).replace(/^[.,!?;:。！？、，؛؟।]+|[.,!?;:。！？、，؛؟।]+$/g, "");
}

function matchingAliases(value) {
  const full = String(value ?? "");
  return [...new Set([full, ...full.split(/[\/／]/u)].map(matchingLookupKey).filter(Boolean))];
}

function matchingPairsForItem(item, lessonConcepts, sourceIndex, targetIndex, targetTerms, referenceTerms) {
  const exact = new Map();
  const relaxed = new Map();
  const referenceExact = new Map();
  const referenceRelaxed = new Map();
  const add = (map, key, concept) => {
    if (!key) return;
    if (!map.has(key)) map.set(key, new Set());
    map.get(key).add(concept);
  };
  for (const row of targetTerms) {
    if (!lessonConcepts.includes(row.concept) || !row.term) continue;
    add(exact, norm(row.term), row.concept);
    for (const alias of matchingAliases(row.term)) add(relaxed, alias, row.concept);
  }
  for (const row of referenceTerms || []) {
    if (!lessonConcepts.includes(row.concept) || !row.term) continue;
    add(referenceExact, norm(row.term), row.concept);
    for (const alias of matchingAliases(row.term)) add(referenceRelaxed, alias, row.concept);
  }
  const resolveFrom = (value, exactIndex, relaxedIndex) => {
    const exactMatches = exactIndex.get(norm(value));
    if (exactMatches?.size === 1) return { concept: [...exactMatches][0], strength: "exact" };
    const matches = relaxedIndex.get(matchingLookupKey(value));
    return matches?.size === 1 ? { concept: [...matches][0], strength: "relaxed" } : null;
  };
  const seen = new Set();
  const seenSource = new Set();
  const seenTarget = new Set();
  let duplicateLabel = false;
  const pairs = (item.pairs || []).flatMap(pair => {
    const targetMatch = resolveFrom(pair.left, exact, relaxed);
    const referenceMatch = resolveFrom(pair.right, referenceExact, referenceRelaxed);
    let concept = referenceMatch?.concept || targetMatch?.concept || null;
    if (targetMatch && referenceMatch && targetMatch.concept !== referenceMatch.concept) {
      // A unique exact match outranks a relaxed alias. Conflicting exact
      // anchors are rejected instead of silently teaching a cross-concept pair.
      if (targetMatch.strength === "exact" && referenceMatch.strength === "exact") return [];
      if (targetMatch.strength === "exact") concept = targetMatch.concept;
      else if (referenceMatch.strength === "exact") concept = referenceMatch.concept;
      else return [];
    }
    if (!concept || seen.has(concept)) return [];
    const source = sourceIndex.get(concept);
    const target = targetIndex.get(concept);
    if (!source?.term || !target?.term) return [];
    const sourceKey = matchingUniquenessKey(source.term);
    const targetKey = matchingUniquenessKey(target.term);
    // Homonyms can be valid in a language but make a matching exercise
    // ambiguous. Keep the first authored concept and omit later collisions.
    if (!sourceKey || !targetKey) return [];
    if (seenSource.has(sourceKey) || seenTarget.has(targetKey)) {
      duplicateLabel = true;
      return [];
    }
    seen.add(concept);
    seenSource.add(sourceKey);
    seenTarget.add(targetKey);
    return [{ left: source.term, right: target.term }];
  });
  // If an authored matching item contains homonyms, replace only the
  // ambiguous pair rows with other unique concepts from the same lesson.
  // This keeps the exercise usable without teaching indistinguishable labels.
  if (duplicateLabel) {
    const desiredPairCount = (item.pairs || []).length;
    for (const concept of lessonConcepts) {
      if (pairs.length >= desiredPairCount) break;
      if (seen.has(concept)) continue;
      const source = sourceIndex.get(concept);
      const target = targetIndex.get(concept);
      if (!source?.term || !target?.term) continue;
      const sourceKey = matchingUniquenessKey(source.term);
      const targetKey = matchingUniquenessKey(target.term);
      if (!sourceKey || !targetKey || seenSource.has(sourceKey) || seenTarget.has(targetKey)) continue;
      seen.add(concept);
      seenSource.add(sourceKey);
      seenTarget.add(targetKey);
      pairs.push({ left: source.term, right: target.term });
    }
  }
  return pairs.length >= 2 ? pairs : [];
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
  referenceTerms = [],
  lessonDialogue = [],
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
          answers: acceptedTerms(item.concept, targetTerms, target.term, item, lessonDialogue, targetLang),
          answerTranslit: target.translit || "",
          audioText: target.term,
          audioLang: targetLang,
        }];
      }

      if (exercise.type === "matching") {
        const pairs = matchingPairsForItem(item, lessonConcepts, sourceIndex, targetIndex, targetTerms, referenceTerms);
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
