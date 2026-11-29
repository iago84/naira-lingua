# NAIRA LINGUA — Improvements checklist

**Branch baseline:** `feat/lingua-core-pronunciation-v2`  
**Baseline commit:** `a553c9c42cee970add152a74e6825f79b68dde45`  
**Scope:** linguistic quality, lesson system, alphabet learning, pronunciation, accessibility and release validation.

> This checklist is an implementation backlog, not a claim that the items are already fixed. Corpus edits require review; generated or machine-imported readings must never be marked verified automatically.

## P0 — Content integrity and learning correctness

- [x] **LING-001 (parcial)** AI review queue with language, issue, concept, input snapshot, proposal, model, confidence, rationale and timestamp. Decision/acceptance UI remains pending.
- [ ] **LING-002** Add a proposal workflow (accept/reject/edit) that writes only after explicit human approval.
- [ ] **LING-003** Preserve verified corpus rows and source/license metadata; make edits atomic and auditable.
- [ ] **LING-004** Add placeholder detection for values such as `?`, `??`, empty terms and punctuation-only strings. Do not treat punctuation equality as a transliteration error.
- [ ] **LING-005** Review Japanese source translations semantically, not only their rōmaji. Initial examples include the concepts `como-estas`, `como-esta-usted` and `bienvenido-a`, whose current Japanese terms appear semantically incorrect or contextually mismatched.
- [ ] **LING-006** Review Mandarin translations for semantic fit, simplified/traditional script policy, punctuation and tone-marked Hanyu Pinyin.
- [ ] **LING-007** Add language-specific linguistic checks and regression fixtures; the AI prompt now covers Japanese, Mandarin, Hindi, Urdu, Galician, Portuguese and other corpus languages, but systematic review runs and fixtures remain pending.
- [x] **LING-008 (AI proposals)** Record source revision, review timestamp, model ID and input snapshots in AI review output. The original transliteration audit exports still need equivalent metadata.

## P1 — Lessons: structure, content and pedagogy\n\n- [x] **CONTENT-001** Add a unified multilingual JSON build containing concepts, all available term translations, lessons and alphabets; preserve per-language JSON files.\n- [x] **CONTENT-002** Add a read-only AI reviewer for concepts, terms, lessons and alphabets, with confidence, explanations, source snapshots, model/revision metadata and resumable JSONL proposals.\n- [ ] **CONTENT-003** Add a controlled proposal acceptance/rejection interface and atomic corpus patching.\n- [ ] **CONTENT-004** Run and reconcile the AI review across all 12 languages; model endpoint and runtime capacity must be configured.\n- [ ] **CONTENT-005** Fill missing localized lesson titles, objectives, explanations and alphabet labels from AI proposals and validate the resulting translations.

- [ ] **LESSON-001** Add a dedicated alphabet/writing-system learning lesson for every language with a defined writing system.
- [x] **LESSON-002 (base)** Structure lessons into objectives, explanation, dialogue/examples, vocabulary tables and practice, with an explicit completion state. Recall and mastery criteria remain pending.
- [x] **LESSON-003 (motor)** Add renderer and answer validation for choice, typing, listening, matching and ordering. The existing corpus still needs authored exercises of each type and linguistic review before those activities are considered content-complete.
- [ ] **LESSON-004** Ensure distractors are unique and semantically plausible; avoid duplicate answer terms and ambiguous questions.
- [ ] **LESSON-005** Validate that lesson concepts exist in both selected languages and show a useful fallback when a translation is missing.
- [ ] **LESSON-006** Fix lesson language presentation: UI language, source language and target language must be distinct and consistently labelled.
- [ ] **LESSON-007** Preserve correct source/target direction when switching language pairs; never silently display an unrelated fallback translation.
- [x] **LESSON-008** Persist answered questions, selected answers, score and completion per lesson and source/target language pair; restore state on revisit.
- [ ] **LESSON-009** Expand tests for lesson routes, empty lessons, missing translations, RTL content, audio and exercises.

## P1 — Alphabet / writing-system course

- [x] **ALPHA-001** Turn the alphabet catalogue into a guided lesson, not only a static reference table.
- [ ] **ALPHA-002** Add sections, learning order, examples, pronunciation audio and short explanations.
- [ ] **ALPHA-003** Add full practice mode: current guided flashcard reveal/next flow is implemented; identify-sound quiz, matching pairs and no-hint recall remain pending.
- [ ] **ALPHA-004** Cover complete basic sets and common combinations: Latin diacritics, Japanese hiragana/katakana (dakuten, handakuten, yōon, sokuon and long vowels), Devanagari, Urdu/Arabic-derived script and Chinese Pinyin initials/finals/tones.
- [ ] **ALPHA-005** Explain writing-system differences accurately: Chinese uses characters and Pinyin, not an alphabet; Japanese uses kana and kanji.
- [ ] **ALPHA-006** Support RTL layout and correct shaping for Urdu and Arabic-derived scripts.
- [ ] **ALPHA-007** Add keyboard/touch navigation, focus management and accessible labels for glyph cards.
- [ ] **ALPHA-008** Add validator tests for duplicate glyphs, missing readings, invalid sections and script metadata.

## P1 — Pronunciation and TTS

- [ ] **TTS-001** Keep voice selection per language and persist rate/preferences safely.
- [ ] **TTS-002** Provide clear fallback and error states when no suitable system voice is installed.
- [ ] **TTS-003** Test Japanese, Mandarin, Hindi, Urdu and RTL language voice selection on supported browsers.
- [ ] **TTS-004** Distinguish romanization from pronunciation guidance; never label browser TTS output as verified native pronunciation.

## P2 — UX, accessibility and quality

- [ ] **UX-001** Add lesson and alphabet loading, empty, error and completion states.
- [ ] **UX-002** Validate mobile layouts at 320, 390, 768, 1024 and 1440 CSS px.
- [ ] **UX-003** Validate keyboard navigation, focus visibility, semantic headings, contrast and screen-reader labels.
- [ ] **UX-004** Ensure tables reflow or scroll accessibly on narrow screens.
- [ ] **UX-005** Add visual regression coverage for lessons and alphabet screens.

## P0 — Verification and release gates

- [ ] **QA-001** Run `python -m tools.translit_audit corpus --format csv --output reports/transliteration-review.csv`.
- [ ] **QA-002** Run `python -m tools.translit_audit corpus --format json --output reports/transliteration-review.json`.
- [ ] **QA-003** Run the Japanese/Chinese CSV export and inspect 30 examples per language.
- [ ] **QA-004** Run `python -m tools.check_all .`, `python -m pytest tests -q` and `node --test js/tests/*.test.js`.
- [ ] **QA-005** Rebuild datasets and verify source corpus / compiled data consistency.
- [x] **QA-006** Verify the latest PR CI run is green before marking this block complete (run 46194273521, JavaScript + Python + corpus validation all passed after the extended exercise changes).
- [ ] **QA-007** Keep PR draft; no merge or deployment without explicit authorization.

## Baseline findings (2026-11-28)

- Current branch contains 12 language term files with 2,035 rows each (24,420 rows total).
- Audit logic over the current branch snapshot: 4,005 diagnostic records across all languages; 4,001 are pending human review and 4 are `same-as-source` placeholder-like values. No missing-reading or script-mismatch records were found.
- Japanese and Chinese together: 4,004 diagnostic records (2,003 Japanese; 2,001 Chinese). These counts are review workload, not a count of confirmed errors.
- The alphabet catalogue currently has 12 files. Japanese has hiragana, katakana and a small voiced-mark sample; Chinese has Pinyin initials, finals and tones. Both are reference tables rather than a complete guided course.
- The current lesson renderer displays dialogue, tables and multiple-choice exercises. The lesson generator's authored title/objective/explanation scaffolding is Spanish/English unless a translation engine is supplied.
- A file named `checklist improvements` was not present in the repository tree on `main` or the current feature branch; this document establishes the tracked checklist going forward.

## Implemented in this branch\n\n- Generated and committed the full CSV/JSON audit reports and the Japanese/Chinese CSV review queue. The audit was executed against the exact branch corpus snapshot; the shell CLI itself could not be launched in the isolated execution container.\n- Added guided alphabet flashcard practice with reveal, next-card and speech controls.\n- Made lesson multiple-choice questions interactive, hiding the correct answer until selection and showing feedback/score.\n- Latest CI run 46191523894 passed JavaScript tests, Python tests and corpus validation.\n\n## Change policy

1. Never modify a corpus row merely to clear an audit warning.
2. Keep proposed corrections separate from accepted corrections.
3. Require explicit human approval for each corpus write or an explicitly approved reviewed batch.
4. Preserve concept IDs, source attribution, licensing and unrelated metadata.
5. Update this checklist with commit/test evidence as each task is completed.
\n\n## New implementation notes\n\n- Unified content export: `data/multilingual-content.json`; generated by `tools/build_multilingual_content.py` during the normal build.\n- AI review runner: `python -m tools.ai_content_review . --types terms,lessons,alphabets`. It requires an OpenAI-compatible multilingual model endpoint and never mutates source content.\n- Initial Japanese AI proposals are in `reports/ai-review/initial-ja-proposals.json`; they are proposals only and have not been applied to the corpus.\n
- Initial GPT-6 proposal batches: `reports/ai-review/initial-ja-proposals.json`, `reports/ai-review/initial-multilingual-proposals.json` (21 suggestions across Galician, German, French, Italian, Portuguese, English, Japanese and Chinese), and `reports/ai-review/initial-concept-proposals.json`.
- The lesson view now shows learning objectives and a staged learning sequence; exercise answers and completion persist locally per language pair.
- The AI reviewer is configured to fill missing lesson and alphabet localization maps across all 12 corpus languages, while preserving existing translations.


## Implementation update — 2026-11-28

- Added five exercise modes to the lesson renderer: multiple choice, free-text typing, listening with browser speech synthesis when available, pair matching and sequence ordering.
- Added answer validation, feedback, disabled-after-submit behavior and reuse of the existing per-language-pair lesson progress store.
- Preserved transliteration rendering for multiple-choice options and exercise prompts.
- Added responsive styling and rendering regression coverage for all new exercise modes.
- Scope limitation: existing lesson JSON has not been bulk-converted to the new types. New exercise content must explicitly declare `type` and the documented fields (`answer`/`answers`, `audioText`, `pairs`, `tokens`/`order`). No claim of native-speaker review or corpus translation verification is made.
