// js/views/alphabet.js
// Catálogo de escritura y práctica guiada: revelar, reconocer y escribir.
import { esc } from "../util.js";
import { page } from "./common.js";
import { toHash } from "../router.js";
import { LANGS, langLabel } from "../langs.js";
import { speakText, isTtsSupported } from "../services/tts.js";

function textFor(map, lang, fallback = "es") {
  if (typeof map === "string") return map;
  if (!map) return "";
  return map[lang] ?? map[fallback] ?? Object.values(map)[0] ?? "";
}

export function renderAlphabetList({ t, alphabets, uiLang }) {
  const langs = Object.keys(alphabets || {}).filter(code => Object.hasOwn(LANGS, code));
  if (langs.length === 0) {
    return page(t("alphabet.title"),
      `<p class="muted">${esc(t("alphabet.empty"))}</p>`);
  }
  const items = langs.map((lg) => `
    <a class="card" href="${toHash("alphabet", lg)}">
      <h3>${esc(textFor(alphabets[lg].title, uiLang))}</h3>
      <p class="muted">${esc(langLabel(lg))}</p>
    </a>`).join("");
  return page(t("alphabet.title"), `
    <p class="muted">${esc(t("alphabet.list"))}</p>
    <div class="grid">${items}</div>`);
}

export function renderAlphabet({ t, lang, alphabet, uiLang }) {
  if (!alphabet) {
    return page(t("alphabet.title"),
      `<p class="muted">${esc(t("alphabet.empty"))}</p>`);
  }
  const code = alphabet.lang || lang || "";
  const dir = alphabet.direction === "rtl" ? "rtl" : "ltr";
  const script = esc(alphabet.script || "latin");
  const sections = (alphabet.sections || []).map((section) => {
    const columns = section.columns || [];
    const head = columns
      .map((column) => `<th>${esc(textFor(column.label, uiLang) || column.key)}</th>`).join("");
    const rows = (section.items || []).map((item) => {
      const cells = columns.map((column) => {
        const value = item[column.key] ?? "";
        if (column.key === "char") {
          const note = item.note
            ? ` <span class="muted note">${esc(textFor(item.note, uiLang))}</span>` : "";
          return `<td><button type="button" class="glyph" dir="${dir}"
            data-glyph="${esc(value)}" aria-label="${esc(value)}">${esc(value)}</button>${note}</td>`;
        }
        return `<td dir="${dir}">${esc(textFor(value, uiLang) || value)}</td>`;
      }).join("");
      return `<tr>${cells}</tr>`;
    }).join("");
    return `<h2>${esc(textFor(section.title, uiLang))}</h2>
      <div class="table-wrap script-${script}" lang="${esc(code)}"><table class="alphabet" dir="${dir}">
        <thead><tr>${head}</tr></thead><tbody>${rows}</tbody></table></div>`;
  }).join("");
  return page(textFor(alphabet.title, uiLang), `
    <a class="muted" href="${toHash("alphabet")}">← ${esc(t("alphabet.back"))}</a>
    <p>${esc(textFor(alphabet.intro, uiLang))}</p>
    <section class="card alphabet-lesson" aria-labelledby="alphabetLessonTitle" lang="${esc(code)}">
      <h2 id="alphabetLessonTitle">${esc(t("alphabet.practice.mode"))}</h2>
      <label class="alphabet-practice-mode">
        <span>${esc(t("alphabet.practice.mode"))}</span>
        <select id="alphabetPracticeMode">
          <option value="guided">${esc(t("alphabet.practice.guided"))}</option>
          <option value="identify">${esc(t("alphabet.practice.identify"))}</option>
          <option value="write">${esc(t("alphabet.practice.write"))}</option>
        </select>
      </label>
      <div id="alphabetStudy" aria-live="polite">
        <p id="alphabetStudyStatus" class="muted"></p>
        <div class="alphabet-study-card">
          <div id="alphabetStudyGlyph" class="glyph-big" dir="${dir}"></div>
          <p id="alphabetStudyReading" class="alphabet-study-reading" hidden></p>
          <p id="alphabetStudySection" class="muted"></p>
        </div>
        <div id="alphabetStudyChoices" class="alphabet-practice-choices" role="group" aria-label="${esc(t("alphabet.practice.identify"))}" hidden></div>
        <label id="alphabetStudyWriteWrap" class="alphabet-practice-answer" hidden>
          <span>${esc(t("alphabet.practice.write"))}</span>
          <input id="alphabetStudyAnswer" type="text" autocomplete="off" placeholder="${esc(t("alphabet.practice.placeholder"))}" />
        </label>
        <p id="alphabetStudyFeedback" class="lesson-answer-feedback muted" aria-live="polite"></p>
        <div class="actions">
          <button type="button" class="btn" id="alphabetStudyStart">${esc(t("alphabet.practice.start"))}</button>
          <button type="button" class="btn" id="alphabetStudyReveal" disabled>${esc(t("alphabet.practice.reveal"))}</button>
          <button type="button" class="btn" id="alphabetStudyAudio" disabled aria-label="Audio">🔊</button>
          <button type="button" class="btn primary" id="alphabetStudyCheck" hidden>${esc(t("alphabet.practice.check"))}</button>
          <button type="button" class="btn" id="alphabetStudyNext" disabled>${esc(t("alphabet.practice.next"))}</button>
        </div>
      </div>
    </section>
    <p class="muted">${esc(t("alphabet.hint"))}</p>
    ${sections}
    <div id="glyphBox" class="glyph-box script-${script}" hidden>
      <div class="glyph-big" id="glyphBig" dir="${dir}"></div>
      <button type="button" class="btn" id="glyphClose">${esc(t("alphabet.close"))}</button>
    </div>`);
}

export function mountAlphabet(root, alphabet = null, t = (key) => key) {
  const box = root.querySelector("#glyphBox");
  const big = root.querySelector("#glyphBig");
  if (box && big) {
    const onKey = (event) => { if (event.key === "Escape") close(); };
    function open(glyph) {
      big.textContent = glyph;
      box.hidden = false;
      document.addEventListener("keydown", onKey);
      root.querySelector("#glyphClose")?.focus();
    }
    function close() {
      box.hidden = true;
      big.textContent = "";
      document.removeEventListener("keydown", onKey);
    }
    root.querySelectorAll("[data-glyph]").forEach((button) => {
      button.addEventListener("click", () => open(button.dataset.glyph));
    });
    box.addEventListener("click", (event) => { if (event.target === box) close(); });
    root.querySelector("#glyphClose")?.addEventListener("click", close);
  }

  const study = root.querySelector("#alphabetStudy");
  if (!study || !alphabet) return;
  const deck = (alphabet.sections || []).flatMap((section) => {
    const readingKey = (section.columns || []).find((column) =>
      ["translit", "reading", "romaji", "pinyin", "ipa"].includes(column.key)
    )?.key;
    return (section.items || []).filter((item) => item.char).map((item) => ({
      glyph: String(item.char),
      reading: readingKey ? String(item[readingKey] ?? "") : "",
      note: textFor(item.note, "es"),
      section: textFor(section.title, "es"),
    }));
  }).filter((item) => item.glyph);

  const modeSelect = root.querySelector("#alphabetPracticeMode");
  const start = root.querySelector("#alphabetStudyStart");
  const reveal = root.querySelector("#alphabetStudyReveal");
  const audio = root.querySelector("#alphabetStudyAudio");
  const next = root.querySelector("#alphabetStudyNext");
  const check = root.querySelector("#alphabetStudyCheck");
  const glyph = root.querySelector("#alphabetStudyGlyph");
  const reading = root.querySelector("#alphabetStudyReading");
  const sectionLabel = root.querySelector("#alphabetStudySection");
  const status = root.querySelector("#alphabetStudyStatus");
  const choices = root.querySelector("#alphabetStudyChoices");
  const writeWrap = root.querySelector("#alphabetStudyWriteWrap");
  const answer = root.querySelector("#alphabetStudyAnswer");
  const feedback = root.querySelector("#alphabetStudyFeedback");
  if (!deck.length || !modeSelect || !start || !reveal || !audio || !next ||
      !check || !glyph || !reading || !choices || !writeWrap || !answer) return;

  let index = 0;
  let active = false;
  let answered = false;
  let revealed = false;
  let completed = false;
  const mode = () => modeSelect.value;
  const current = () => deck[index];
  const uniqueGlyphs = [...new Set(deck.map((item) => item.glyph))];

  function showFeedback(ok, selected = null) {
    answered = true;
    feedback.textContent = t(ok ? "alphabet.practice.correct" : "alphabet.practice.wrong");
    feedback.classList.toggle("is-correct", ok);
    feedback.classList.toggle("is-wrong", !ok);
    choices.querySelectorAll("button").forEach((button) => {
      button.disabled = true;
      if (button.dataset.choiceGlyph === current().glyph) button.classList.add("is-correct");
      else if (button.dataset.choiceGlyph === selected) button.classList.add("is-wrong");
    });
    answer.disabled = true;
    check.disabled = true;
    next.disabled = false;
  }

  function paintChoices() {
    choices.replaceChildren();
    const candidates = [current().glyph];
    for (let offset = 1; offset <= deck.length && candidates.length < 4; offset += 1) {
      const candidate = deck[(index + offset) % deck.length].glyph;
      if (!candidates.includes(candidate)) candidates.push(candidate);
    }
    if (candidates.length < 2) {
      choices.textContent = t("alphabet.empty");
      return;
    }
    const shift = index % candidates.length;
    const orderedCandidates = [...candidates.slice(shift), ...candidates.slice(0, shift)];
    orderedCandidates.forEach((value) => {
      const button = document.createElement("button");
      button.type = "button";
      button.className = "btn lesson-option";
      button.dataset.choiceGlyph = value;
      button.dir = alphabet.direction || "ltr";
      button.textContent = value;
      button.addEventListener("click", () => showFeedback(value === current().glyph, value));
      choices.append(button);
    });
  }

  function paint() {
    const item = current();
    const selectedMode = mode();
    answered = false;
    revealed = false;
    feedback.textContent = "";
    feedback.classList.remove("is-correct", "is-wrong");
    glyph.textContent = item.glyph;
    glyph.hidden = selectedMode !== "guided";
    reading.textContent = item.reading || item.note || "";
    reading.hidden = selectedMode === "guided" || !reading.textContent;
    sectionLabel.textContent = item.section;
    status.textContent = completed ? t("alphabet.practice.complete") : `${index + 1} / ${deck.length}`;
    reveal.hidden = selectedMode !== "guided";
    reveal.disabled = !active;
    audio.disabled = !active || !isTtsSupported();
    next.disabled = !active || (selectedMode !== "guided" && !answered);
    choices.hidden = selectedMode !== "identify" || !active;
    writeWrap.hidden = selectedMode !== "write" || !active;
    answer.value = "";
    answer.disabled = !active;
    check.hidden = selectedMode !== "write" || !active;
    check.disabled = !active;
    if (selectedMode === "identify" && active) paintChoices();
    else choices.replaceChildren();
  }

  start.addEventListener("click", () => {
    active = true;
    completed = false;
    index = 0;
    paint();
  });
  modeSelect.addEventListener("change", () => {
    active = false;
    completed = false;
    index = 0;
    paint();
  });
  reveal.addEventListener("click", () => {
    if (!active || mode() !== "guided") return;
    revealed = true;
    reading.hidden = false;
    reveal.disabled = true;
  });
  audio.addEventListener("click", () => {
    if (active) speakText(current().glyph, alphabet.lang || "");
  });
  check.addEventListener("click", () => {
    if (!active || mode() !== "write") return;
    const ok = answer.value.normalize("NFC") === current().glyph.normalize("NFC");
    showFeedback(ok);
  });
  answer.addEventListener("keydown", (event) => {
    if (event.key === "Enter") check.click();
  });
  next.addEventListener("click", () => {
    if (!active || next.disabled) return;
    completed = false;
    index += 1;
    if (index >= deck.length) {
      index = 0;
      completed = true;
    }
    paint();
  });
  paint();
}
