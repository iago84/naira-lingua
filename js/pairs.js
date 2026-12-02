// js/pairs.js
import { uniqSorted } from "./util.js";

export function indexTerms(terms) {
  const map = new Map();
  for (const term of terms) {
    if (!map.has(term.concept)) map.set(term.concept, []);
    map.get(term.concept).push(term);
  }
  return map;
}

export function pickTerm(list) {
  if (!list || list.length === 0) return null;
  return list.find((term) => term.review === "verified") || list[0];
}

export function translitOf(term) {
  if (!term || term.script === "latin") return "";
  return term.translit || "";
}

function grammarSummary(term) {
  if (!term) return "";
  const pos = ({ noun: "sustantivo", adjective: "adjetivo", verb: "verbo", numeral: "numeral" })[term.pos] || "";
  const gender = ({ masculine: "masculino", feminine: "femenino", neuter: "neutro" })[term.gender] || "";
  const aspect = ({ perfective: "aspecto perfectivo", imperfective: "aspecto imperfectivo" })[term.morphology?.aspect] || "";
  return [pos, gender, aspect].filter(Boolean).join(" · ");
}

export function buildPair(concepts, srcTerms, tgtTerms) {
  const src = indexTerms(srcTerms);
  const tgt = indexTerms(tgtTerms);
  const out = [];
  for (const concept of concepts) {
    const source = pickTerm(src.get(concept.id));
    const target = pickTerm(tgt.get(concept.id));
    if (!source || !target) continue;
    out.push({
      concept: concept.id,
      domain: concept.domain,
      icon: concept.icon || "",
      gloss_es: concept.gloss_es || "",
      src: source.term,
      tgt: target.term,
      srcTranslit: translitOf(source),
      tgtTranslit: translitOf(target),
      srcIpa: source.ipa || "",
      tgtIpa: target.ipa || "",
      srcStress: source.stress_marked || "",
      tgtStress: target.stress_marked || "",
      srcGrammar: grammarSummary(source),
      tgtGrammar: grammarSummary(target),
      contentVersion: JSON.stringify([source.term, target.term, source.translit || "", target.translit || "", source.ipa || "", target.ipa || "", source.stress_marked || "", target.stress_marked || "", source.gender || "", target.gender || "", source.morphology?.aspect || "", target.morphology?.aspect || ""]),
    });
  }
  return out;
}

/**
 * Return a new oriented pair without mutating the canonical source pair.
 * Direction-specific schedules are stored under the matching language pair.
 */
export function orientPair(pair, direction = "forward") {
  if (!pair || direction !== "reverse") return pair ? { ...pair } : null;
  return {
    ...pair,
    src: pair.tgt,
    tgt: pair.src,
    srcTranslit: pair.tgtTranslit || "",
    tgtTranslit: pair.srcTranslit || "",
    srcIpa: pair.tgtIpa || "",
    tgtIpa: pair.srcIpa || "",
    srcStress: pair.tgtStress || "",
    tgtStress: pair.srcStress || "",
    srcGrammar: pair.tgtGrammar || "",
    tgtGrammar: pair.srcGrammar || "",
  };
}

export function orientPairs(pairs, direction = "forward") {
  return (pairs || []).map((pair) => orientPair(pair, direction));
}

export function domainsOf(pairs) {
  return uniqSorted(pairs.map((pair) => pair.domain).filter(Boolean));
}

export function filterByDomain(pairs, domain) {
  return !domain ? pairs : pairs.filter((pair) => pair.domain === domain);
}

export function termsForConcept(conceptId, termsByLang) {
  const out = {};
  for (const [lang, list] of Object.entries(termsByLang)) {
    const term = pickTerm(list.filter((item) => item.concept === conceptId));
    if (term) out[lang] = term;
  }
  return out;
}
