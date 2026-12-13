import { esc, shuffle, translitFor } from "../util.js";
import { page } from "./common.js";
import { toHash } from "../router.js";
import { speakText, isTtsSupported } from "../services/tts.js";
import { readingInfo } from "../core/reading.js";

const N = 4;

export function buildQuestions(pairs, rng = Math.random) {
  const pool = [...new Set(pairs.map((pair) => pair.tgt))];
  const transliterations = new Map(pairs.map((pair) => [pair.tgt, pair.tgtTranslit || ""]));
  const stresses = new Map(pairs.map((pair) => [pair.tgt, pair.tgtStress || ""]));

  return pairs.map((pair) => {
    const sameDomain = pairs
      .filter((other) => other.concept !== pair.concept && other.domain === pair.domain)
      .map((other) => other.tgt);
    let distractors = shuffle([...new Set(sameDomain)], rng).slice(0, N - 1);
    if (distractors.length < N - 1) {
      const used = new Set([pair.tgt, ...distractors]);
      distractors = [
        ...distractors,
        ...shuffle(pool.filter((value) => !used.has(value)), rng).slice(0, N - 1 - distractors.length),
      ];
    }

    const options = shuffle([pair.tgt, ...distractors], rng);
    const optionTranslit = {};
    const optionStress = {};
    for (const option of options) {
      const reading = translitFor(option, transliterations.get(option));
      if (reading) optionTranslit[option] = reading;
      const stress = stresses.get(option);
      if (stress && stress !== option) optionStress[option] = stress;
    }

    return {
      concept: pair.concept,
      prompt: pair.src,
      promptTranslit: translitFor(pair.src, pair.srcTranslit) || "",
      promptStress: pair.srcStress && pair.srcStress !== pair.src ? pair.srcStress : "",
      answer: pair.tgt,
      options,
      optionTranslit,
      optionStress,
    };
  });
}

export function renderQuiz({ t, q, i, total, chosen, translit = true, src, tgt }) {
  const on = translit !== false;
  const reading = on ? translitFor(q.prompt, q.promptTranslit) : "";
  const audio = (value, lang) => isTtsSupported()
    ? `<span class="audio-btn" role="button" tabindex="0" data-speak="${esc(value)}" data-lang="${esc(lang)}" aria-label="Escuchar ${esc(value)}">🔊</span>`
    : "";
  const options = q.options.map((option) => {
    const cls = "btn option" + (chosen ? (option === q.answer ? " correct" : " wrong") : "");
    const optionReading = on ? translitFor(option, q.optionTranslit?.[option]) : "";
    const stress = q.optionStress?.[option]
      ? `<span class="opt-translit muted">Acento: ${esc(q.optionStress[option])}</span>`
      : "";
    return `<button class="${cls}" data-opt="${esc(option)}" dir="auto" ${chosen ? "disabled" : ""}>
      <span>${esc(option)}</span>${audio(option, tgt)}
      ${optionReading ? `<span class="opt-translit muted">${esc(optionReading)} · ${esc(readingInfo(tgt).label)}</span>` : ""}
      ${stress}
    </button>`;
  }).join("");
  const feedback = chosen
    ? `<p class="${chosen === q.answer ? "ok" : "bad"}">${esc(chosen === q.answer ? t("quiz.correct") : t("quiz.wrong"))}</p>
       <button class="btn primary" id="next">${esc(i + 1 >= total ? t("quiz.finish") : t("quiz.next"))}</button>`
    : "";

  return page(t("quiz.title"), `
    <p class="muted">${i + 1} / ${total}</p>
    <p>${esc(t("quiz.question"))}</p>
    <div class="card flashcard">
      <div class="term" dir="auto">${esc(q.prompt)} ${audio(q.prompt, src)}</div>
      ${reading ? `<div class="sub translit">${esc(reading)} · ${esc(readingInfo(src).label)}</div>` : ""}
      ${q.promptStress ? `<div class="sub stress-hint">Acento: <strong>${esc(q.promptStress)}</strong></div>` : ""}
    </div>
    <div class="row" id="options">${options}</div>
    ${feedback}`);
}

export function mountQuiz(root, { pairs, store, src, tgt, t, translit = true, onDone }) {
  if (!pairs?.length) {
    root.innerHTML = page(t("quiz.title"), `<p class="muted">${esc(t("study.empty"))}</p><a class="btn" href="${toHash("pick")}">${esc(t("pick.title"))}</a>`);
    return;
  }
  const questions = buildQuestions(pairs);
  let index = 0;
  let chosen = null;
  let score = 0;

  function draw() {
    root.innerHTML = renderQuiz({ t, q: questions[index], i: index, total: questions.length, chosen, translit, src, tgt });
    root.querySelectorAll(".option").forEach((button) => button.addEventListener("click", () => choose(button.dataset.opt)));
    root.querySelectorAll("[data-speak]").forEach((button) => {
      button.addEventListener("click", (event) => {
        event.stopPropagation();
        speakText(button.dataset.speak, button.dataset.lang);
      });
      button.addEventListener("keydown", (event) => {
        if (event.key === "Enter" || event.key === " ") {
          event.preventDefault();
          event.stopPropagation();
          speakText(button.dataset.speak, button.dataset.lang);
        }
      });
    });
    root.querySelector("#next")?.addEventListener("click", next);
  }

  function choose(value) {
    if (chosen) return;
    chosen = value;
    const correct = value === questions[index].answer;
    if (correct) score++;
    store.recordQuiz(src, tgt, correct);
    draw();
  }

  function next() {
    if (index + 1 >= questions.length) {
      root.innerHTML = page(t("quiz.title"), `<p class="term">${esc(t("quiz.score"))}: ${score} / ${questions.length}</p><a class="btn" href="${toHash("quiz")}">${esc(t("quiz.again"))}</a>`);
      onDone?.({ score, total: questions.length });
      return;
    }
    index++;
    chosen = null;
    draw();
  }

  draw();
}
