// js/views/alphabet.js
// Lecciones de escritura: catálogo, referencia y práctica guiada por tarjetas.
import { esc } from "../util.js";
import { page } from "./common.js";
import { toHash } from "../router.js";
import { langLabel } from "../langs.js";
import { speakText, isTtsSupported } from "../services/tts.js";

function textFor(map, lang, fallback = "es") {
  if (typeof map === "string") return map;\n  if (!map) return "";
  return map[lang] ?? map[fallback] ?? Object.values(map)[0] ?? "";
}

export function renderAlphabetList({ t, alphabets, uiLang }) {
  const langs = Object.keys(alphabets || {});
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
  const sections = (alphabet.sections || []).map((sec) => {
    const cols = sec.columns || [];
    const head = cols
      .map((c) => `<th>${esc(textFor(c.label, uiLang) || c.key)}</th>`).join("");
    const rows = (sec.items || []).map((it) => {
      const cells = cols.map((c) => {
        const value = it[c.key] ?? "";
        if (c.key === "char") {
          const note = it.note
            ? ` <span class="muted note">${esc(textFor(it.note, uiLang))}</span>` : "";
          return `<td><button type="button" class="glyph" dir="${dir}"
            data-glyph="${esc(value)}" aria-label="${esc(value)}">${esc(value)}</button>${note}</td>`;
        }
        return `<td dir="${dir}">${esc(value)}</td>`;
      }).join("");
      return `<tr>${cells}</tr>`;
    }).join("");
    return `<h2>${esc(textFor(sec.title, uiLang))}</h2>
      <div class="table-wrap script-${script}" lang="${esc(code)}"><table class="alphabet" dir="${dir}">
        <thead><tr>${head}</tr></thead><tbody>${rows}</tbody></table></div>`;
  }).join("");
  return page(textFor(alphabet.title, uiLang), `
    <a class="muted" href="${toHash("alphabet")}">← ${esc(t("alphabet.back"))}</a>
    <p>${esc(textFor(alphabet.intro, uiLang))}</p>
    <section class="card alphabet-lesson" aria-labelledby="alphabetLessonTitle" lang="${esc(code)}">
      <h2 id="alphabetLessonTitle">Lección guiada</h2>
      <p class="muted">Aprende cada signo, descubre su lectura y practica su reconocimiento.</p>
      <div id="alphabetStudy" aria-live="polite">
        <p id="alphabetStudyStatus" class="muted">La práctica utiliza los signos y lecturas de las secciones de esta página.</p>
        <div class="alphabet-study-card">
          <div id="alphabetStudyGlyph" class="glyph-big" dir="${dir}">あ</div>
          <p id="alphabetStudyReading" class="alphabet-study-reading" hidden></p>
          <p id="alphabetStudySection" class="muted"></p>
        </div>
        <div class="actions">
          <button type="button" class="btn" id="alphabetStudyStart">Comenzar práctica</button>
          <button type="button" class="btn" id="alphabetStudyReveal" disabled>Mostrar lectura</button>
          <button type="button" class="btn" id="alphabetStudyAudio" disabled aria-label="Escuchar signo">🔊</button>
          <button type="button" class="btn" id="alphabetStudyNext" disabled>Siguiente</button>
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

export function mountAlphabet(root, alphabet = null) {
  const box = root.querySelector("#glyphBox");
  const big = root.querySelector("#glyphBig");
  if (box && big) {
    const onKey = (e) => { if (e.key === "Escape") close(); };
    function open(ch) {
      big.textContent = ch;
      box.hidden = false;
      document.addEventListener("keydown", onKey);
      root.querySelector("#glyphClose")?.focus();
    }
    function close() {
      box.hidden = true;
      big.textContent = "";
      document.removeEventListener("keydown", onKey);
    }
    root.querySelectorAll("[data-glyph]").forEach((btn) => {
      btn.addEventListener("click", () => open(btn.dataset.glyph));
    });
    box.addEventListener("click", (e) => { if (e.target === box) close(); });
    root.querySelector("#glyphClose")?.addEventListener("click", close);
  }

  const study = root.querySelector("#alphabetStudy");
  if (!study || !alphabet) return;
  const deck = (alphabet.sections || []).flatMap((section) => {
    const readingKey = (section.columns || []).find((column) => column.key !== "char")?.key;
    return (section.items || []).filter((item) => item.char).map((item) => ({
      glyph: String(item.char),
      reading: readingKey ? String(item[readingKey] ?? "") : "",
      note: textFor(item.note, "es"),
      section: textFor(section.title, "es"),
    }));
  });
  const start = root.querySelector("#alphabetStudyStart");
  const reveal = root.querySelector("#alphabetStudyReveal");
  const audio = root.querySelector("#alphabetStudyAudio");
  const next = root.querySelector("#alphabetStudyNext");
  const glyph = root.querySelector("#alphabetStudyGlyph");
  const reading = root.querySelector("#alphabetStudyReading");
  const sectionLabel = root.querySelector("#alphabetStudySection");
  const status = root.querySelector("#alphabetStudyStatus");
  if (!deck.length || !start || !reveal || !audio || !next || !glyph || !reading) return;
  let index = 0;
  let active = false;
  function paint() {
    const item = deck[index];
    glyph.textContent = item.glyph;
    reading.textContent = item.reading || item.note || "Lectura no disponible";
    reading.hidden = true;
    sectionLabel.textContent = item.section;
    status.textContent = `Signo ${index + 1} de ${deck.length}`;
    reveal.disabled = !active;
    audio.disabled = !active || !isTtsSupported();
    next.disabled = !active;
  }
  start.addEventListener("click", () => {
    active = true;
    index = 0;
    start.textContent = "Reiniciar práctica";
    paint();
  });
  reveal.addEventListener("click", () => { reading.hidden = false; });
  audio.addEventListener("click", () => speakText(deck[index].glyph, alphabet.lang || ""));
  next.addEventListener("click", () => {
    index = (index + 1) % deck.length;
    paint();
    if (index === 0) status.textContent = `Vuelta completada · ${deck.length} signos. Puedes continuar practicando.`;
  });
  paint();
}
