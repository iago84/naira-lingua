# NAIRA LINGUA 2.0 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Deliver a fully static, quality-controlled 12-language learning corpus with reliable lessons, flashcards, SRS and writing-system practice.

**Architecture:** Keep the existing vanilla JS/Python/JSON architecture. Treat `corpus/` as the source of truth and `data/` as deterministic compiled output; remove the active LM Studio review path and replace it with static editorial/review metadata and deterministic validators. Work incrementally so each subsystem can be tested independently.

**Tech Stack:** Vanilla JavaScript ES Modules, Node built-in test runner, Python 3, pytest, JSON/JSONL, browser APIs (SpeechSynthesis, localStorage, service worker).

**Spec:** `docs/superpowers/specs/2026-11-28-naira-lingua-static-learning-design.md`

## Global Constraints

- Preserve the 12 language codes: `de, en, es, fr, gl, hi, it, ja, pt, sw, ur, zh`.
- Preserve stable concept IDs and the any-to-any language-pair architecture.
- Do not require backend, external model endpoint, LM Studio or network service for runtime/build.
- Preserve native script separately from transliteration, IPA and browser TTS.
- Never overwrite verified corpus content with an unreviewed proposal.
- Keep vanilla JS + ES Modules, Python and JSON; avoid framework migration.
- Keep progress local-first and migrate storage explicitly if its schema changes.
- No merge to `main` and no deployment without explicit owner approval.

## Review Focus

- Unicode-equivalent but byte-different answers (NFC/NFD): test normalization without stripping meaningful marks.
- Similar-looking but semantically distinct terms and duplicated distractors: test concept and option uniqueness.
- Urdu RTL text mixed with Latin transliteration: test logical text preservation and direction metadata.
- Chinese tone marks and Japanese long-vowel/voicing distinctions: test that comparison does not erase phonemic distinctions.
- Stale saved lesson/card progress after content revision: test content-version handling and safe migration.

---

## Workstream A — Static corpus and editorial quality

### Task 1: Remove the active external-model review dependency

**Files:**
- Modify: `README.md`
- Modify: `docs/AI_LINGUISTIC_REVIEW.md`
- Modify: `docs/LINGUISTIC_REVIEW.md`
- Modify: `docs/CHECKLIST_IMPROVEMENTS.md`
- Remove or archive after reference search: `tools/ai_content_review.py`, `schemas/ai-review-proposal.schema.json` and related tests if present
- Test: `tests/test_ai_content_review.py` (if present)

**Interfaces:**
- Produces: repository documentation and build workflow that make static corpus review the only supported workflow.
- Preserve `tools/translit_audit.py` as a deterministic, read-only audit; it is not an AI service.

- [x] Search all tracked files for LM Studio, `NAIRA_LLM_`, `ai_content_review` and endpoint references.
- [x] Add/adjust tests proving the ordinary build, validation and static app do not import or call an external model.
- [x] Run the targeted tests and confirm they fail if a runtime/build dependency is introduced.
- [x] Remove active endpoint instructions and remove the unused reviewer, its schema and tests after checking references.
- [x] Update README and docs with the static editorial lifecycle: draft → needs_review → verified; proposals do not self-certify.
- [x] Run `python -m tools.check_all .`, `python -m pytest tests -q` and `node --test js/tests/*.test.js` (CI run `46197731036`, all green).

### Task 2: Formalize linguistic metadata and static quality validation

**Files:**
- Modify: `tools/validate.py`, `tools/quality.py`, `tools/translit_audit.py`
- Modify: `schemas/multilingual-content.schema.json`
- Modify: corpus rows only after schema and migration tests pass
- Create: focused fixtures under `tests/fixtures/linguistic-quality/`
- Test: `tests/test_validate.py`, `tests/test_quality.py`, `tests/test_translit_audit.py`

**Interfaces:**
- Define a reusable validation contract for term records; retain existing fields `concept`, `term`, `script`, `translit`, `ipa`, `review`.
- Any new provenance fields must be optional initially and have documented allowed values.

- [x] Add failing tests for empty/placeholders, duplicate concept rows, invalid script metadata, missing readings for non-Latin scripts and unknown review states.
- [x] Add failing tests ensuring Latin-script terms do not require redundant transliteration and punctuation equality is not treated as a transliteration error.
- [x] Implement deterministic validators without fuzzy translation guesses.
- [x] Add explicit language/script policies for ja, zh, hi and ur; Chinese tone marks and Urdu RTL metadata must survive validation.
- [x] Generate a report of structural corpus violations before modifying data.
- [x] Correct only confirmed, reviewable placeholder issues; preserve original values and proposed values in a JSONL audit record, keeping the new terms `needs_review`.
- [x] Rebuild and synchronize per-language datasets plus `data/multilingual-content.json` through the branch build-data workflow (run `46198200123`, successful).

### Task 3: Audit and complete static translations for 12 languages

**Files:**
- Modify: `corpus/concepts.jsonl` only when canonical concept ambiguity is confirmed
- Modify: `corpus/languages/<lang>/terms.jsonl`
- Modify: `docs/LINGUISTIC_REVIEW.md`
- Create: `reports/static-review/` review batches and summary
- Test: `tests/test_validate.py`, `tests/test_quality.py`

**Interfaces:**
- Input: stable concept IDs and existing per-language term records.
- Output: complete, explicit static term records; no runtime translation function.
- Do not accept changes solely because a literal or sibling-language translation looks similar.

- [ ] Inventory missing, placeholder, duplicate and unverified terms by language and concept.
- [x] Build prioritized review batches; address high-frequency/core vocabulary and known Japanese/Chinese issues first (batches 01–10: 480 records/recommendations (65 greeting proposals + 412 numerals + 3 read-only legacy observations)).
- [ ] Produce static translations and transliterations with separate fields; mark uncertain idioms/variants `needs_review`.
- [ ] Add accepted alternatives only where linguistically valid and scoped to the relevant answer mode.
- [ ] Review Galician vs Portuguese distinctly; review Urdu script separately from Arabic.
- [x] Validate batches 01–10 and record 480 concept IDs/recommendations, original values, proposals and unresolved native review.
- [x] Rebuild datasets and assert 12 languages and stable concept IDs remain intact after batches 01–10.

---

## Workstream B — Lessons and pedagogical progression

### Task 4: Define and validate a lesson curriculum contract

**Files:**
- Modify: `tools/validate_lessons.py`, `tools/build_lessons.py`
- Modify: `docs/LESSON_EXERCISES.md`
- Create: `schemas/lesson.schema.json` (if schema validation is not already available)
- Test: `tests/test_validate_lessons.py`, new `tests/test_lesson_curriculum.py`

**Interfaces:**
- Lesson records retain `id`, `lang`, `unit`, `lesson`, `title`, `dialogue`, `tables`; optional pedagogy fields include objectives, explanation, prerequisites, vocabulary/concept references and exercises.
- Exercise types remain `choice`, `typing`, `listening`, `matching`, `ordering`.

- [ ] Add failing tests for missing prerequisites, unknown concept references, duplicate distractors, answer not in options and ambiguous/empty exercise keys.
- [ ] Add tests for source/target/UI language separation and fallback when a target translation is missing.
- [ ] Implement curriculum validation and explicit level/order metadata without breaking current lesson IDs.
- [ ] Check all 240 existing lessons and produce a gap report before authoring.
- [ ] Define a coherent sequence from beginner foundations to applied dialogue; prevent use of unintroduced grammar.
- [ ] Run lesson validation and full tests.

### Task 5: Prepare and review lesson content across all languages

**Files:**
- Modify: `corpus/languages/<lang>/lessons/*.json`
- Modify: `tools/build_lessons.py` only for deterministic structure, not to fabricate missing translations
- Test: `tests/test_validate_lessons.py`, new fixtures under `tests/fixtures/lessons/`

**Interfaces:**
- Lesson concept references resolve through stable IDs and selected language pair.
- Localized titles/objectives/explanations are static corpus fields.
- Dialogues and exercise answer keys must be linguistically reviewed; machine-generated scaffolding is not proof of correctness.

- [ ] Audit every lesson for objectives, explanation, dialogue, vocabulary, exercises, feedback and level.
- [ ] Prepare lesson content in staged batches, preserving current IDs unless the content version changes.
- [ ] Localize lesson metadata statically for all 12 languages.
- [ ] Add balanced exercise types and curated answer alternatives; avoid duplicate distractors and misleading listening prompts.
- [ ] Check Japanese politeness/particles, Chinese tones/characters, Hindi Devanagari and Urdu Nastaliq/RTL in relevant lesson examples.
- [ ] Validate all lesson files, rebuild datasets and report incomplete or uncertain lessons.

---

## Workstream C — Flashcards and spaced repetition

### Task 6: Correct flashcard direction, reveal flow and language presentation

**Files:**
- Modify: `js/pairs.js`
- Modify: `js/views/study.js`
- Modify: `js/main.js` (study route and direction settings, only where needed)
- Modify: `js/i18n.js`
- Test: create `js/tests/study.test.js`; extend `js/tests/pairs.test.js`

**Interfaces:**
- Keep `buildPair(concepts, srcTerms, tgtTerms)` and its stable concept identity.
- Add a pure card-direction selector that returns prompt and answer records without mutating source pairs.
- Study state must distinguish `direction`, `revealed`, `showTransliteration` and `showPronunciation`.

- [ ] Add failing tests for A→B and B→A prompt/answer selection.
- [ ] Add tests proving target answer, transliteration and IPA are hidden before reveal.
- [ ] Add tests for missing transliteration and for native-script answer priority in ja/zh/hi/ur.
- [ ] Implement explicit reveal control; clicking audio or selecting a hint must not reveal the answer accidentally.
- [ ] Add independent controls for native term, transliteration and pronunciation guidance.
- [ ] Localize every new control label in all 12 UI languages.
- [ ] Run Node tests and manual keyboard/touch checks.

### Task 7: Improve answer checking, SRS semantics and persistence

**Files:**
- Modify: `js/store.js`
- Modify: `js/views/study.js`
- Create: `js/core/answer-normalization.js` (or extend an existing core utility if the codebase pattern favors it)
- Test: `js/tests/srs.test.js`, new `js/tests/answer-normalization.test.js`, `js/tests/store.test.js`

**Interfaces:**
- Answer normalizer accepts `(value, language, policy)` and returns normalized text; it must not remove meaningful tone marks, vowel length or diacritics.
- SRS rating API retains deterministic time injection for tests and stores due date, interval, ease, repetitions, last grade and content version.

- [ ] Add failing tests for NFC/NFD equivalence, whitespace trimming and case handling where appropriate.
- [ ] Add negative tests proving Chinese tone distinctions, Japanese long vowels and meaningful diacritics are not erased.
- [ ] Add tests for explicit accepted alternatives; no generic fuzzy matching.
- [ ] Define four user-facing grades and map them consistently to the existing internal SRS scale.
- [ ] Add content-version handling so changed cards do not restore stale answers or silently reset schedules.
- [ ] Test persistence, reload, due-card selection, failed recall and schedule evolution with fixed timestamps.
- [ ] Verify backward compatibility or add a versioned migration for the existing `naira-lingua:progress:v1` namespace.

---

## Workstream D — Writing systems, QA and release readiness

### Task 8: Complete guided writing-system practice

**Files:**
- Modify: `corpus/alphabets/<lang>.json`
- Modify: `tools/validate_alphabets.py`
- Modify: `js/views/alphabet.js`
- Modify: `js/core/reading.js`
- Test: `tests/test_validate_alphabets.py`, `js/tests/views-alphabet.test.js`

**Interfaces:**
- Keep alphabet catalogues as static content and preserve existing character/glyph IDs where present.
- Add explicit writing-system type, script direction, learning order, reading and examples.
- Chinese data describes characters and Pinyin, not an alphabet.

- [ ] Add failing tests for duplicate glyphs, missing readings, invalid direction and invalid section ordering.
- [ ] Complete Japanese kana coverage including dakuten, handakuten, yōon, sokuon and long vowels.
- [ ] Expand Mandarin Pinyin initials, finals and four tones plus neutral tone where relevant.
- [ ] Validate Devanagari vowels, consonants and matras; validate Urdu Nastaliq metadata, RTL and contextual forms.
- [ ] Add identify, matching and no-hint recall practice in addition to reveal/next.
- [ ] Test keyboard/touch operation and accessible labels.

### Task 9: Full regression, accessibility and offline audit

**Files:**
- Modify: `docs/CHECKLIST_IMPROVEMENTS.md`
- Modify: relevant UI/CSS/service-worker files only for verified defects
- Test: existing JS/Python suites plus focused browser smoke tests

- [ ] Run `node --test js/tests/*.test.js`.
- [ ] Run `python -m pytest tests -q`.
- [ ] Run `python -m tools.check_all .`.
- [ ] Run a clean corpus build and confirm generated files are reproducible.
- [ ] Smoke-test all 12 languages, both study directions, lessons, dictionary, alphabets and progress restoration.
- [ ] Audit widths 320, 390, 768, 1024 and 1440 CSS px.
- [ ] Audit keyboard navigation, focus, accessible names, contrast, RTL rendering and browser TTS fallback.
- [ ] Test install/offline cache and refresh behavior after dataset version changes.
- [ ] Record exact command outputs, counts, known limitations and remaining human linguistic review.
- [ ] Keep changes on the feature branch; request explicit approval before PR merge or deployment.

## Execution order and gates

1. Tasks 1–3 establish the static editorial contract and content quality.
2. Tasks 4–5 establish lesson data and pedagogical completeness.
3. Tasks 6–7 implement and verify flashcards and SRS.
4. Task 8 completes writing-system learning.
5. Task 9 is the release gate.

Each task uses TDD: add a focused failing test, run it to confirm the expected failure, implement the smallest change, rerun the test, then run the relevant full suite. Corpus edits are reviewed in small batches; no batch is accepted solely on automated checks.

## Scope notes

The corpus review and lesson authoring cover 12 languages and are a substantial editorial workload. Completion is measured by per-language/per-lesson audit reports, not by an arbitrary assertion that all translations are native-perfect. Any unresolved ambiguity remains visible as `needs_review`. No source corpus bulk rewrite is performed as part of this planning commit.


### Task 3 progress — 2026-11-28

- Inventory by language: 24,420 term records across 12 languages; see `reports/static-review/INDEX.md`.
- Batch 01 reviewed 28 unverified greeting records in Japanese and Chinese; all proposals remain `needs_review`.
- Batch data regeneration succeeded; versioned Japanese, Chinese and unified datasets were regenerated by the branch workflow.
- Full semantic review of all 12 languages remains in progress; review status is not treated as proof of native-speaker quality.


- Batch 02: 56 numeric entries (12–39) in Japanese and Chinese corrected from unrelated import artifacts; all remain `needs_review`.

- Batch 03: 40 more cardinal numerals (40–59) in ja/zh; all proposals remain `needs_review` and the compiled datasets were regenerated.

- Batch 04: 40 more cardinal numerals (60–79) in ja/zh; all proposals remain `needs_review` and compiled datasets were regenerated.

- Batch 05: 40 more cardinal numerals (80–99) in ja/zh; all proposals remain `needs_review` and compiled datasets were regenerated.

- Batch 06: cardinal 100 in ja/zh; both records corrected, audited and left in `needs_review`.

- Batch 07: 37 high-frequency greeting records across de/en/fr/gl/it/pt; all proposals remain `needs_review`.

- Batch 08: read-only audit of three legacy greeting records in sw/ur; verified corpus entries were preserved and recommendations recorded for human review.

- Batch 09: 114 European number terms (0–19) normalized across de/en/fr/gl/it/pt; prior verified French/Italian records were preserved.

- Batch 10: 120 European cardinal terms (20–39) in de/en/fr/gl/it/pt; prior verified entries were preserved.


## Implementation update — 2026-11-29

### Completed in this continuation
- [x] Added pure, non-mutating pair orientation for A→B and B→A.
- [x] Added an explicit direction selector to flashcard sessions; schedules are stored under the active ordered language pair.
- [x] Added card content versions derived from native terms, transliterations and IPA. When a known version changes, that card's repetition interval restarts without deleting other progress.
- [x] Added tests for orientation, selector state, content-version changes, direction-specific schedules and persistence.
- [x] Extended lesson validation for prerequisite IDs, concept references, duplicate choice distractors, answer membership, typing keys, matching uniqueness and ordering permutations.
- [x] Extended writing-system validation for non-Latin reading columns, non-empty readings and optional monotonic section ordering.
- [x] Added three writing practice modes: guided reveal, glyph recognition and writing from a reading prompt; localized controls for all 12 interface languages.
- [x] Reconciled the editorial index: 477 static proposals + 3 read-only observations = 480 review records; the three Japanese placeholders remain separately traceable.
- [x] Fixed the build-data workflow's zero-pending-commits check to compare the numeric count with zero.

### Remaining release gates (not to be marked complete without execution evidence)
- [ ] Run the complete JavaScript and Python suites on the final branch HEAD and inspect the CI check result.
- [ ] Run `python -m tools.check_all .` and verify the regenerated datasets are reproducible.
- [ ] Audit all 240 lesson files and produce a concrete per-language/per-lesson gap report.
- [ ] Complete the full Japanese kana set (dakuten/handakuten, yōon, sokuon, long-vowel mark), Mandarin Pinyin finals and tone practice, Hindi matras/diacritics, and Urdu contextual forms with expert review.
- [ ] Verify language-pair lesson direction, answer normalization, SRS migration and progress restoration in a browser.
- [ ] Perform responsive, keyboard, screen-reader, RTL, TTS and offline/PWA smoke tests.
- [ ] Resolve the four-commit divergence from `main` only after reviewing the exact merge base and conflicts. No force-push, merge to `main` or deployment is authorized by this implementation task.


### Additional static-only and curriculum audit work — 2026-11-29
- [x] Removed the optional Argos translation engine from the lesson generator, retired its module and tests, and added a regression test preventing external translation flags from returning.
- [x] Added `tools/audit_lessons.py` to report per-language localized metadata gaps, missing objectives/explanations, absent exercises/levels, dialogue/table coverage and exercise type counts.
- [x] Added tests for the lesson coverage audit and included its summary in CI logs.
- [x] Configured the data workflow to generate `reports/lessons/coverage.md` alongside the compiled data.
- [ ] Use the generated report to author and review localized static metadata for all 12 languages; do not bulk-regenerate existing lessons because that could overwrite hand-authored exercise content.


### Curriculum audit result — 2026-11-29
- [x] Audited all 240 lesson files and generated `reports/lessons/coverage.md`.
- [x] Confirmed 20 lessons per language and structural presence of dialogue, vocabulary table and exercise groups in all 240 files.
- [x] Confirmed the authored corpus currently contains 240 exercise groups of type `choice` only; the renderer supports additional types, but those types are not yet authored in lesson content.
- [x] Identified missing localized metadata: each lesson contains Spanish/English title, objectives and explanation, leaving ten locale entries missing for each field.
- [x] Identified missing explicit level metadata in all 240 lessons.
- [ ] Author static metadata translations for all twelve languages, add explicit levels/prerequisites, and author a balanced exercise mix. Keep uncertain translations in `needs_review`.


### CEFR metadata migration — prepared, awaiting execution evidence
- [x] Added an idempotent migration that assigns topic-based provisional A1/A2/B1 levels to lesson units and marks every estimate `needs_review`.
- [x] Extended lesson validation to restrict CEFR values and require an explicit review state.
- [x] Made newly generated lessons include provisional level metadata.
- [x] Confirmed the branch build-data workflow applied provisional CEFR metadata to all 240 lesson files and regenerated the coverage report: 240 levels are present and all remain `needs_review`.


### Flashcard hint controls — 2026-11-29
- [x] Hide transliteration and IPA by default on the card face.
- [x] Add independent user-triggered controls for transliteration and IPA.
- [x] Keep native script as the primary card content and browser TTS as a separate audio action.
- [x] Localize both hint controls across all 12 interface languages and add render tests.


### Verified generated-data state — 2026-11-29
- [x] The generated manifest contains all 12 languages and 20 lessons per language (240 total).
- [x] The coverage report confirms zero missing levels after the CEFR migration; all 240 levels remain provisional in `needs_review`.
- [x] The four writing-system catalogs are compiled: Japanese 5 sections, Chinese 5, Hindi 5, Urdu 4.
- [ ] The remaining release work is localized lesson metadata, additional authored exercise types, full semantic review, full automated test evidence and final browser/offline QA.
