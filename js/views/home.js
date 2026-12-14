// js/views/home.js
import { esc } from "../util.js";
import { toHash } from "../router.js";
import { langInfo } from "../langs.js";

const MODES = [
  ["study", "nav.study", "▤"],
  ["quiz", "nav.quiz", "✳"],
  ["lessons", "nav.lessons", "▧"],
  ["alphabet", "nav.alphabet", "文"],
  ["dictionary", "nav.dictionary", "⌕"],
  ["progress", "nav.progress", "↗"],
];

export function renderHome({ t, langs = [], counts = {}, lessons = {} }) {
  const activeLanguages = langs
    .filter((code) => Number(counts[code] || 0) > 0)
    .map((code) => ({ code, ...langInfo(code), count: Number(counts[code] || 0), lessons: Number(lessons[code] || 0) }))
    .sort((a, b) => a.name.localeCompare(b.name));

  const cards = MODES.map(([route, key, icon]) => `
    <a class="mode-card" href="${toHash(route)}">
      <span class="mode-icon" aria-hidden="true">${icon}</span>
      <span class="mode-card-copy"><strong>${esc(t(key))}</strong><span class="mode-card-arrow" aria-hidden="true">↗</span></span>
    </a>`).join("");

  const languageCards = activeLanguages.map((lang) => `
    <a class="language-card" href="${toHash("alphabet", lang.code)}" lang="${esc(lang.code)}" dir="${lang.rtl ? "rtl" : "ltr"}">
      <span class="language-flag" aria-hidden="true">${lang.flag}</span>
      <span class="language-name">${esc(lang.name)}</span>
      <span class="language-meta">${lang.count.toLocaleString()} concepts</span>
    </a>`).join("");

  return `
    <div class="home-shell">
      <section class="home-hero" aria-labelledby="home-title">
        <div class="hero-copy">
          <span class="eyebrow">NAIRA STUDIO · LANGUAGE LEARNING</span>
          <h1 id="home-title">naira<span>·</span>lingua</h1>
          <p class="lead">${esc(t("home.lead"))}</p>
          <div class="hero-actions">
            <a class="btn primary hero-cta" href="${toHash("pick")}">${esc(t("home.start"))}<span aria-hidden="true"> ↗</span></a>
            <a class="hero-secondary" href="${toHash("alphabet")}">${esc(t("nav.alphabet"))}</a>
          </div>
          <div class="home-stats" aria-label="Platform content">
            <div><strong>${activeLanguages.length}</strong><span>languages</span></div>
            <div><strong>${Math.max(0, ...activeLanguages.map((x) => x.count)).toLocaleString()}</strong><span>shared concepts</span></div>
            <div><strong>${activeLanguages.reduce((n, x) => n + x.lessons, 0).toLocaleString()}</strong><span>lessons</span></div>
          </div>
        </div>
        <div class="hero-art" aria-hidden="true">
          <span class="script script-one">あ</span>
          <span class="script script-two">Ж</span>
          <span class="script script-three">ع</span>
          <span class="script script-four">文</span>
          <span class="hero-orbit"></span>
          <span class="hero-caption">WORDS CONNECT WORLDS</span>
        </div>
      </section>

      <section class="home-section" aria-labelledby="modes-title">
        <div class="section-heading">
          <div><span class="eyebrow">${esc(t("home.start"))}</span><h2 id="modes-title">${esc(t("nav.study"))}</h2></div>
          <span class="section-index">01 / 02</span>
        </div>
        <div class="mode-grid">${cards}</div>
      </section>

      <section class="home-section languages-section" aria-labelledby="languages-title">
        <div class="section-heading">
          <div><span class="eyebrow">DISCOVER</span><h2 id="languages-title">${esc(t("nav.alphabet"))}</h2></div>
          <span class="section-index">${activeLanguages.length} LANGUAGES</span>
        </div>
        <div class="language-grid">${languageCards}</div>
      </section>
    </div>`;
}
