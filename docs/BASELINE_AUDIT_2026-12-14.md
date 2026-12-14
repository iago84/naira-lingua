# NAIRA LINGUA — Baseline audit for roadmap

**Audit date:** 2026-12-14  
**Audited ref:** `main`  
**Audited commit:** `f9bb195ba2eb5ae924df92e981bdd2f80c2831b5`  
**Purpose:** establish the real implementation baseline before starting the next product increments.

## Executive summary

The initial six-phase roadmap must be adjusted. Several capabilities previously described as future work already exist in the repository: dictionary filtering and on-demand language loading, local learning progress, lesson-answer persistence, and an SM-2-inspired spaced-repetition scheduler. Building these again would duplicate existing code.

The immediate work should focus on hardening the current implementation, identifying functional gaps, and validating real browser behavior before adding new persistence or learning features.

## Repository baseline

- Static web application using Vanilla JavaScript and ES Modules.
- PWA with a Service Worker and GitHub Pages deployment.
- Content source of truth in `corpus/`; generated distribution data in `data/`.
- Python build/validation tooling and Node.js browser/application tests.
- 674 paths in the audited Git tree.
- Main application modules include dictionary, lessons, progress, quiz, study and alphabet views.
- CI includes Playwright + axe, Lighthouse CI, JavaScript tests, Python tests, language-registry drift checks and corpus validation.

## Capability inventory

| Area | Evidence in main | Baseline assessment |
|---|---|---|
| Dictionary | `js/views/dictionary.js`, `docs/DATA_LOADING_AUDIT.md`; language packs loaded on demand for the active pair and selected languages | Implemented; inspect persistent caching and search scale before further optimization |
| Data access | `js/data.js` exposes manifest, concepts, per-language terms/lessons, alphabets and aggregate multilingual content; in-memory promise cache deduplicates requests and evicts failed requests | Implemented; cache is per page lifetime |
| Local progress | `js/store.js` stores known/review cards, quiz counters, lesson answers and schedules | Implemented on localStorage |
| SRS | `reviewCard()`, `dueCards()`, schedule tests in `js/tests/srs.test.js` | SM-2-inspired implementation exists; not a full SM-2/FSRS implementation claim |
| Lessons/exercises | `js/views/lessons.js`, lesson data and `recordLessonAnswer()` | Implemented; editorial quality and progress edge cases still need audit |
| Progress dashboard | `js/views/progress.js` displays known/review cards, due reviews, scheduled cards and quiz score | Implemented; current scope is limited |
| Offline/PWA | `service-worker.js`, manifest and Playwright offline shell test | Shell offline behavior exists; this does not prove all lesson/data packages are available offline |
| Performance | Lighthouse CI and prior performance/PWA audit | Automated lab checks exist; real-device and per-route data budgets remain to be established |
| Accessibility | Playwright + axe workflow and responsive/accessibility audit | Automated coverage exists; physical-device and assistive-technology validation remain open |

## Important technical observations

### Storage

- The current store namespace is `naira-lingua:progress:v1`.
- Progress is persisted in `localStorage`; `defaultStorage()` falls back to in-memory storage if browser storage is unavailable.
- The store tolerates malformed JSON by returning an empty state, but it does not currently expose a user-facing recovery/export path.
- The store uses `structuredClone`, which should be included in the supported-browser compatibility matrix.
- IndexedDB is not yet the active progress-storage implementation. Migration should be justified by measured size, quota, performance or data-model requirements, not assumed necessary.

### SRS and learning data

- Card schedules are direction-specific and store repetitions, interval, ease, due date, last grade, review timestamp and content version.
- A content-version change resets repetitions/interval for that card.
- Lesson answers are stored by lesson and question ID; the current method ignores a second answer for an already answered question. This deserves a product decision: immutable first answer versus editable/retryable answer.
- Review logic, session history, daily limits and import/export are not yet established as complete capabilities.

### Offline and cache

- The Service Worker uses a versioned cache (`naira-lingua-v3`) and network-first handling for same-origin GET requests, with cached fallback and an offline navigation shell.
- The shell asset list includes application modules, including the learning and dictionary views.
- Existing offline QA validates shell availability after an online visit; it does not certify complete offline availability for every optional dataset, language pack or lesson.
- The dictionary's on-demand language selection cache is view-scoped; the general data source cache is also in-memory. The Service Worker is the persistent HTTP response cache.

### Documentation consistency

- `VERSION` currently contains `v1.0.0`.
- `docs/ROADMAP.md` still describes the release version as `v0.1.0` and contains historical test totals. This is a documentation drift item; it must be reconciled against release tags and current CI evidence before publishing release claims.
- The existing `docs/ROADMAP.md` already contains substantial product, editorial, quality and language-pack planning. The new master roadmap should coordinate with it rather than replace its detailed editorial roadmap.

## Gaps to investigate next

1. **Storage lifecycle:** quantify localStorage usage, quota behavior, schema migration, malformed-state recovery and cross-tab consistency.
2. **Offline completeness:** define which language packs and lessons should be downloadable and test those exact user journeys.
3. **Learning model:** decide how retries, changed answers, session history, daily targets and reset behavior should work.
4. **SRS correctness:** expand deterministic tests for grades 0–5, repeated failures, interval growth, ease floor, content-version changes and clock boundaries.
5. **Dictionary scale:** benchmark search latency and memory with the largest language packs; only introduce indexes/workers if measurements justify them.
6. **Progress UX:** add meaningful trends and goals only after defining stable event semantics and privacy-preserving local data.
7. **Browser support:** verify `structuredClone`, IndexedDB and Service Worker behavior against the target browser matrix.
8. **Release truth:** reconcile `VERSION`, changelog, roadmap status, Git tags and latest successful CI/deployment runs.

## Recommended next step

Start with **LING-101 — storage and offline lifecycle audit**, not an IndexedDB rewrite. Produce measurements and test cases first. Keep current localStorage data backward compatible; any later IndexedDB migration must include a tested, idempotent migration and rollback/fallback behavior.

## Scope and limitations

This is a repository-source audit of the current `main` tree. It does not claim that all workflows have been executed locally, that deployed production behavior has been manually verified, or that every supported browser has been tested. CI and deployment status must be checked separately when preparing a release.
