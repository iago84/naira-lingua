import { esc, translitFor } from "../util.js";
import { page } from "./common.js";
import { toHash } from "../router.js";
import { speakText, isTtsSupported } from "../services/tts.js";
import { readingInfo } from "../core/reading.js";
import { orientPairs } from "../pairs.js";

export function renderStudy({ t, pairs, i, flipped, translit = true, src, tgt, schedule = null, direction = "forward", showTransliteration = false, showIPA = false, showStress = false, showGrammar = false }) {
  if (!pairs?.length) {
    return page(t("study.title"), `<p class="muted">${esc(t("study.empty"))}</p><a class="btn" href="${toHash("pick")}">${esc(t("pick.title"))}</a>`);
  }
  const card = pairs[i];
  const on = translit !== false && showTransliteration;
  const audio = (value, lang) => isTtsSupported()
    ? `<button class="audio-btn" type="button" data-speak="${esc(value)}" data-lang="${esc(lang)}" aria-label="Escuchar ${esc(value)}">🔊</button>`
    : "";
  const reading = (value, lang) => value
    ? `<div class="reading-line"><span class="translit">${esc(value)}</span><small>${esc(readingInfo(lang).label)}</small></div>`
    : "";
  const stress = (value, original) => showStress && value && value !== original
    ? `<div class="sub stress-hint">Acentuación: <strong>${esc(value)}</strong></div>`
    : "";
  const grammar = (value) => showGrammar && value
    ? `<div class="sub grammar-hint">Gramática: ${esc(value)}</div>`
    : "";
  const front = `<div class="term" dir="auto">${esc(card.src)} ${audio(card.src, src)}</div>${reading(on ? translitFor(card.src, card.srcTranslit) : "", src)}${stress(card.srcStress, card.src)}${grammar(card.srcGrammar)}${showIPA && card.srcIpa ? `<div class="sub ipa">${esc(card.srcIpa)}</div>` : ""}<div class="sub">${esc(card.icon)} ${esc(card.domain)}</div>`;
  const back = `<div class="term" dir="auto">${esc(card.tgt)} ${audio(card.tgt, tgt)}</div>${reading(on ? translitFor(card.tgt, card.tgtTranslit) : "", tgt)}${stress(card.tgtStress, card.tgt)}${grammar(card.tgtGrammar)}${showIPA && card.tgtIpa ? `<div class="sub ipa">${esc(card.tgtIpa)}</div>` : ""}`;
  const actions = flipped
    ? `<div class="row rating-row"><button class="btn" title="Repasar" data-grade="1">${esc(t("study.review"))}</button><button class="btn" data-grade="3">Difícil</button><button class="btn primary" title="Ya la sabía" data-grade="4">${esc(t("study.knew"))}</button><button class="btn" data-grade="5">Fácil</button></div>`
    : `<p class="muted">${esc(t("study.flip"))}</p>`;
  const forwardLabel = direction === "forward" ? `${src} → ${tgt}` : `${tgt} → ${src}`;
  const reverseLabel = direction === "reverse" ? `${src} → ${tgt}` : `${tgt} → ${src}`;
  return page(t("study.title"), `
    <div class="study-direction" role="group" aria-label="Dirección de estudio">
      <button type="button" class="btn" data-study-direction="forward" aria-pressed="${direction === "forward"}">${esc(forwardLabel)}</button>
      <button type="button" class="btn" data-study-direction="reverse" aria-pressed="${direction === "reverse"}">${esc(reverseLabel)}</button>
    </div>
    <section class="learning-session" aria-label="Sesión de tarjetas">
      <div class="session-meta"><span class="session-step">${String(i + 1).padStart(2, "0")} <span>/ ${String(pairs.length).padStart(2, "0")}</span></span><span class="session-caption">${esc(src)} → ${esc(tgt)}</span></div>
      <div class="session-progress" role="progressbar" aria-label="Progreso de tarjetas" aria-valuemin="0" aria-valuemax="${pairs.length}" aria-valuenow="${i + 1}"><span style="width:${((i + 1) / pairs.length) * 100}%"></span></div>
    </section>
    <div class="card flashcard flashcard-editorial ${flipped ? "is-flipped" : ""}" id="card" tabindex="0" role="button" aria-pressed="${flipped ? "true" : "false"}" aria-label="${esc(flipped ? "Respuesta. " + card.tgt : "Pregunta. " + card.src + ". Mostrar respuesta")}">
      <span class="flashcard-overline">${flipped ? "02 · RESPUESTA" : "01 · RECUERDA"}</span><div class="flashcard-face">${flipped ? back : front}</div>
      <span class="flashcard-footnote">${flipped ? "Valora cuánto recordabas" : "Toca la tarjeta para revelar la respuesta"}</span>
    </div>
    <div class="study-hints" role="group" aria-label="Pistas de pronunciación">
      <button type="button" class="btn" data-study-hint="transliteration" aria-pressed="${showTransliteration}" ${translit === false ? "disabled" : ""}>${esc(t("study.showTranslit"))}</button>
      <button type="button" class="btn" data-study-hint="ipa" aria-pressed="${showIPA}">${esc(t("study.showIpa"))}</button>
      <button type="button" class="btn" data-study-hint="stress" aria-pressed="${showStress}">Acentuación</button>
      <button type="button" class="btn" data-study-hint="grammar" aria-pressed="${showGrammar}">Gramática</button>
    </div>
    ${actions}
    <p class="muted">${schedule ? `Próximo repaso: ${schedule.interval} día(s) · facilidad ${schedule.ease}` : ""}</p>`);
}

export function mountStudy(root, { pairs, store, src, tgt, t, translit = true }) {
  let direction = "forward";
  let idx = 0;
  let flipped = false;
  let showTransliteration = false;
  let showIPA = false;
  let showStress = false;
  let showGrammar = false;
  let last = null;

  const activeLanguages = () => direction === "reverse"
    ? { src: tgt, tgt: src }
    : { src, tgt };
  const activePairs = () => orientPairs(pairs, direction);
  const orderedPairs = () => {
    const langs = activeLanguages();
    const schedules = store.getPair(langs.src, langs.tgt)?.schedules || {};
    return activePairs().sort((a, b) =>
      (schedules[a.concept]?.dueAt ?? Infinity) - (schedules[b.concept]?.dueAt ?? Infinity));
  };
  let list = orderedPairs();

  const draw = () => {
    const langs = activeLanguages();
    root.innerHTML = renderStudy({
      t, pairs: list, i: idx, flipped, translit,
      src: langs.src, tgt: langs.tgt, schedule: last, direction,
      showTransliteration, showIPA, showStress, showGrammar,
    });
    const card = root.querySelector("#card");
    card?.addEventListener("click", () => { flipped = !flipped; draw(); });
    card?.addEventListener("keydown", (event) => {
      if (event.key === " " || event.key === "Enter") {
        event.preventDefault();
        flipped = !flipped;
        draw();
      }
    });
    root.querySelectorAll("[data-study-hint]").forEach((button) => {
      button.addEventListener("click", () => {
        if (button.dataset.studyHint === "transliteration") showTransliteration = !showTransliteration;
        if (button.dataset.studyHint === "ipa") showIPA = !showIPA;
        if (button.dataset.studyHint === "stress") showStress = !showStress;
        if (button.dataset.studyHint === "grammar") showGrammar = !showGrammar;
        draw();
      });
    });
    root.querySelectorAll("[data-study-direction]").forEach((button) => {
      button.addEventListener("click", () => {
        const nextDirection = button.dataset.studyDirection;
        if (nextDirection === direction) return;
        direction = nextDirection;
        idx = 0;
        flipped = false;
        last = null;
        list = orderedPairs();
        draw();
      });
    });
    root.querySelectorAll("[data-speak]").forEach((button) => {
      button.addEventListener("click", (event) => {
        event.stopPropagation();
        speakText(button.dataset.speak, button.dataset.lang);
      });
    });
    root.querySelectorAll("[data-grade]").forEach((button) => {
      button.addEventListener("click", () => {
        handleGrade(button.dataset.grade);
      });
      button.addEventListener("keydown", (event) => {
        if (event.key === "Enter" || event.key === " ") {
          event.preventDefault();
          handleGrade(button.dataset.grade);
        }
      });
    });
  };
  function handleGrade(grade) {
    const langs = activeLanguages();
    last = store.reviewCard(langs.src, langs.tgt, list[idx].concept, Number(grade), Date.now(), list[idx].contentVersion || null);
    idx += 1;
    flipped = false;
    if (idx >= list.length) {
      root.innerHTML = page(t("study.title"), `<section class="learning-result"><span class="eyebrow">SESIÓN COMPLETADA</span><div class="result-score">${list.length}</div><h2>${esc(t("study.done"))}</h2><p class="muted">Tarjetas revisadas en esta sesión</p><a class="btn primary" href="${toHash("study")}">${esc(t("study.restart"))} ↗</a></section>`);
      return;
    }
    draw();
  };
  draw();
}
