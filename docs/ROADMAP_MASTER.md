# NAIRA LINGUA — Master roadmap

**Status:** planning baseline established; implementation increments pending  
**Baseline audit:** [BASELINE_AUDIT_2026-12-14.md](BASELINE_AUDIT_2026-12-14.md)  
**Product principles:** local-first, static-first, privacy-conscious, offline-capable, free core learning experience.

## 1. Product direction

Evolve NAIRA LINGUA into a multilingual learning platform combining:
- multilingual dictionary and language reference;
- flashcards and adaptive review;
- lessons and varied exercises;
- personal learning progress;
- downloadable/offline learning content;
- accessible, responsive and measurable user experience.

The platform should continue to work without a mandatory account or backend. Cloud sync, accounts, teacher tools and paid services remain optional future adapters, not prerequisites for learning.

## 2. Current baseline — do not rebuild existing capabilities

The repository already includes:
- dictionary filtering and on-demand language-pack loading;
- a data-source abstraction with in-memory request deduplication;
- local progress storage using localStorage;
- lesson-answer persistence and a progress dashboard;
- an SM-2-inspired card scheduler with due-card calculation and content-version awareness;
- lesson content and multiple exercise types;
- a versioned Service Worker, PWA shell and offline-shell browser test;
- CI with JavaScript/Python tests, Playwright + axe and Lighthouse CI.

See the baseline audit for evidence and limitations. The roadmap below describes **hardening and extensions**, not greenfield replacements.

## 3. Delivery phases

### Phase I — Storage, cache and offline reliability

**Goal:** make local data lifecycle measurable, recoverable and predictable.

| ID | Increment | Scope | Exit criteria |
|---|---|---|---|
| LING-101 | Storage/offline audit | Measure localStorage usage, data growth, quota handling, cache behavior, browser support and offline journeys | Baseline report, target browser matrix, test scenarios and migration decision |
| LING-102 | Storage adapter contract | Define versioned read/write/export/import interface around current store; keep localStorage adapter first | Existing state remains readable; adapter contract tested |
| LING-103 | IndexedDB evaluation and migration | Introduce IndexedDB only if audit justifies it; idempotent migration and fallback | Migration/recovery tests, no loss of existing progress |
| LING-104 | Offline package lifecycle | Define downloadable language/lesson packs, cache size visibility, removal and update behavior | Explicit offline pack tests; no stale content after version update |

### Phase II — Dictionary and data-query performance

**Goal:** scale lookup without duplicating data or adding speculative complexity.

| ID | Increment | Scope | Exit criteria |
|---|---|---|---|
| LING-201 | Search benchmark | Establish latency/memory baseline with realistic largest packs | Reproducible benchmark and thresholds |
| LING-202 | Search normalization | Validate Unicode normalization, diacritics, scripts and prefix/partial matching | Cross-script correctness tests |
| LING-203 | Search index strategy | Add indexes, Web Worker or compact structures only where benchmark identifies bottlenecks | Measurable improvement with equivalent results |
| LING-204 | Dictionary UX | History, favorites, related terms and combined filters, reusing current view | Keyboard/mobile tests and persistent state |

### Phase III — Learning progress and learner goals

**Goal:** turn current counters and states into a reliable learning history.

| ID | Increment | Scope | Exit criteria |
|---|---|---|---|
| LING-301 | Learning event model | Define stable events for reviews, quiz attempts and lesson answers | Versioned schema and deterministic event tests |
| LING-302 | Progress dashboard | Add trends, activity summaries and per-language progress | Metrics reconcile with stored events |
| LING-303 | Goals and streaks | Daily/weekly goals, timezone-safe day boundaries and opt-in streaks | Boundary, reset and no-activity tests |
| LING-304 | Data portability | Export/import, validation, duplicate handling and backup/restore | Round-trip and malformed-import tests |

### Phase IV — Spaced repetition and study sessions

**Goal:** improve the existing scheduler, not replace it without evidence.

| ID | Increment | Scope | Exit criteria |
|---|---|---|---|
| LING-401 | SRS specification | Specify current SM-2-inspired behavior, grades, intervals and content-change policy | Reference examples and edge-case tests |
| LING-402 | Session engine | Due queue, session limits, resume and completion summary | Deterministic session lifecycle |
| LING-403 | SRS evaluation | Compare current scheduler with SM-2/FSRS on synthetic histories | Decision record; no algorithm swap without evidence |
| LING-404 | Review controls | Retry/edit policy, suspend/reset, daily limits and review history | UX and persistence tests |

### Phase V — Educational platform

**Goal:** extend existing lessons and exercises into structured learning paths.

| ID | Increment | Scope | Exit criteria |
|---|---|---|---|
| LING-501 | Curriculum model | Define language, level, unit, prerequisites and learning outcomes | Schema and corpus validation |
| LING-502 | Exercise framework | Normalize choice, typing, listening, matching and ordering behavior | Type-specific grading and accessibility tests |
| LING-503 | Learning paths | Sequence lessons by level and prerequisite, using existing content | Path completion and resume tests |
| LING-504 | Audio and pronunciation | Improve TTS fallback, audio assets and pronunciation practice | Offline/accessibility/per-language tests |

### Phase VI — Quality, accessibility and release

**Goal:** establish reliable release criteria based on actual user journeys.

| ID | Increment | Scope | Exit criteria |
|---|---|---|---|
| LING-601 | End-to-end journeys | Test first visit, language selection, study, lesson, progress, update and offline recovery | Critical journeys pass in supported browsers |
| LING-602 | Accessibility | Keyboard, focus, screen readers, contrast, zoom and reduced motion | Automated and manual audit with tracked findings |
| LING-603 | Performance budgets | Per-route and per-dataset budgets, mobile measurements and regression gates | Baselines and thresholds justified by measurements |
| LING-604 | Release readiness | Version/changelog consistency, migration notes, licenses, backup and deployment verification | Release checklist complete and evidence attached |

## 4. Cross-cutting engineering rules

1. **Audit before implementation.** Inspect current code and tests before adding a module.
2. **Measure before optimizing.** No IndexedDB, Web Worker, partitioning or algorithm replacement without evidence.
3. **Preserve user data.** Schema changes require versioning, migration tests and recovery paths.
4. **Keep content static and reviewable.** No runtime machine translation or automatic promotion of AI-generated text to verified status.
5. **Keep app logic independent.** Storage, audio and future sync are adapters behind stable interfaces.
6. **Protect offline semantics.** State exactly which resources are available offline; never claim full offline support from a shell-only test.
7. **Accessibility is part of acceptance.** Each new interactive feature includes keyboard, semantics and reduced-motion considerations.
8. **No silent data deletion.** Reset, import, migration and cache eviction must be explicit and tested.
9. **PR-based integration.** Small branches, CI green, reviewed diffs and no force-push to main.
10. **Release evidence.** Do not call a release ready based only on source files or a version string.

## 5. Increment delivery template

Every increment must include:
- problem and user impact;
- baseline evidence;
- scope and non-goals;
- architecture/data changes;
- compatibility and migration plan;
- affected files;
- unit/integration/browser tests;
- measurable acceptance criteria;
- risks and rollback strategy;
- documentation and changelog update.

## 6. Dependency order

- Phase I establishes storage and offline guarantees used by all later features.
- Phase II can run alongside Phase I after benchmark fixtures are prepared.
- Phase III defines learning events consumed by Phase IV and Phase V.
- Phase IV depends on the event model and existing card scheduler.
- Phase V reuses the event model, lesson store and SRS rather than creating parallel progress systems.
- Phase VI validates the integrated product and may run continuously as quality gates.

## 7. Immediate execution queue

1. LING-101 — audit storage, cache and offline lifecycle.
2. LING-201 — establish dictionary search benchmark (can proceed in parallel after fixtures).
3. LING-401 — specify and test the existing SRS algorithm before changing it.
4. Resolve documentation drift between `VERSION`, `CHANGELOG.md` and `docs/ROADMAP.md`.
5. Only then approve IndexedDB migration or broader data-model changes.

## 8. Definition of done

An increment is complete only when its code and tests are merged through a reviewed PR, CI passes, documentation is current, migration/recovery behavior is covered where applicable, and deployment status is verified when deployment is part of the change.
