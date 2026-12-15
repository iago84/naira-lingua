# Lesson Pair Coherence Audit

## Status

Global audit is in progress. This report records a verified structural sample and confirmed runtime defects. It does **not** claim that every translation in all 260 lessons has received human linguistic certification.

- Audited base: `main` at `9924250c28dd42a3fda6099c6b897d54d3ed2f87`
- Audit branch: `audit/lesson-pair-coherence`
- Active lesson languages: 13 (`de, en, es, fr, gl, hi, it, ja, pt, ru, sw, ur, zh`)
- Lesson files: 260 (20 per active language)
- Potential directed source/target pairs: 156 (13 × 12)

## Confirmed runtime defects

### 1. Static exercise content is not pair-aware

The application loads lessons by target language (`getLessons(tgt)`) and then partially adapts the selected lesson to the active source language.

In `js/main.js`, dialogue source terms and vocabulary tables are rebuilt from the selected source and target term indexes. Exercise items, however, are only shallow-copied with `prompt` replaced from the source term index. Other language-bearing fields are left unchanged.

Consequences confirmed in the inspected lesson samples:

- Choice: usually works for the basic direction because the prompt is replaced with the selected source term and the options/answer remain in the target language.
- Listening: the audio remains in the target language, but its answer and options are commonly English glosses. The renderer does not translate these to the selected source language.
- Typing: the prompt is overwritten with the selected source term, but the expected answer and accepted answers remain English in many lesson files. For Chinese target, the visible question can therefore be Spanish `hola` while the accepted answer remains `Hello.`.
- Matching: `pairs` are not rebuilt at all. The inspected Chinese, German, and French samples have target-language terms on the left and Spanish terms on the right; Russian uses English on the right. Changing the selected source language does not update these pairs.
- Ordering: tokens and expected order are target-language content and should remain target-side, but still need structural validation.

### 2. First-lesson sample across all 13 active languages

The first lesson (`u1-l1.json`) was inspected for every active language. All 13 samples include a mix of exercise types with static language fields. Listening and typing content frequently retain English glosses; matching data is statically authored against a particular gloss language rather than the runtime-selected source language.

Representative examples:

| Target | Listening example | Typing example | Matching direction |
|---|---|---|---|
| zh | audio `你好`, answer `Hello.` | prompt `Traduce al inglés`, answer `Hello.` | Chinese → Spanish |
| de | audio `Hallo.`, answer `Hello.` | prompt `Traduce al inglés`, answer `Hello.` | German → Spanish |
| fr | audio `bonjour`, answer `Hello.` | prompt `Traduce al inglés`, answer `Hello.` | French → Spanish |
| hi | audio `नमस्ते`, answer `Hello.` | prompt `Traduce al inglés`, answer `Hello.` | Hindi → Spanish |
| ja | audio `こんにちは`, answer `Hello.` | prompt `Traduce al inglés`, answer `Hello.` | Japanese → Spanish |
| ru | audio `Привет!`, answer `Hello.` | custom Russian typing prompt/answer | Russian → English |

This sample establishes a cross-language schema/runtime problem. It is not a full semantic certification of the 260 files.

### 3. Builder and renderer assumptions

- `tools/build_lessons.py` declares `GLOSS_LANGS = ("es", "en")`.
- Its exercise builder defaults `src="es"` and `build_lesson()` calls it without a selected source language.
- `js/views/lessons.js` contains hard-coded Spanish exercise controls and feedback strings.
- The renderer checks normalized answer strings, but has no explicit per-exercise source/target contract.

### 4. Chinese pack full-file spot check

A previous direct review of all 20 Chinese lesson files found that 19/20 contain a typing exercise with the prompt `Traduce al inglés` and an English expected answer, despite Chinese being the target language. The twentieth lesson did not trigger that exact text check and remains unverified.

## Deterministic corpus-wide structural pass

The compiled lesson packs for all 13 active languages were inspected: **260/260 lessons**. The language term indexes were then checked against the exercise payloads. These are structural checks, not a native-speaker translation certification.

- 260 lessons contain 260 choice exercise blocks.
- 258 listening blocks, 258 matching blocks and 258 typing blocks were found.
- 226 ordering blocks were found; the expected token sequence and token set matched in all 226.
- All 516 listening items in the corpus sample declared an audio language matching the lesson target language.
- 354 typing items were found. **238 contain the instruction “Traduce al inglés” / “Translate to English”; 218 of those belong to non-English target packs.** This is a confirmed direction/instruction defect for those non-English targets.
- An exact normalized comparison against the canonical target term matched 129/354 typing answers. The other 225 are flagged for review, not automatically overwritten: punctuation, variants and editorial alternatives can affect exact matching.
- The 13 language packs have matching exercise blocks, but their pairs are statically authored against the original gloss direction. Runtime reconstruction is now covered by the pair-aware adapter and unit tests.

The full corpus scan also confirmed that Russian uses a different typing pattern: multiple source-to-Russian items per lesson, so the repair must preserve each item and map by concept rather than assume one typing question per lesson.

A first attempt to translate listening distractors by exact English/Spanish string lookup was insufficient: the first six packs alone contained 217/960 option strings that were synonyms or alternative glosses rather than the canonical term. The runtime adapter therefore no longer translates those strings individually. It builds the distractor set from the lesson's shared concept IDs and selected source-language term index, ensuring every displayed option belongs to the active source language. The original distractor wording is not silently treated as a canonical translation.


## Runtime correction added in this branch

The first pair-aware runtime adapter is now implemented in `js/lesson-pairs.js` and called when a lesson is opened:

- Choice prompts use the selected source term and keep the answer in the selected target language.
- Listening audio and prompt remain in the target language; known Spanish/English gloss options are mapped to source-language terms.
- Typing answers and accepted answers are rebuilt from the selected target-language term.
- Matching pairs are rebuilt from concept IDs in source → target direction.
- Ordering exercises retain their authored target-language sequence.
- Prompt audio and transliteration use the declared prompt language.
- The static lesson builder now accepts an explicit `source_lang` / `--source-lang` input (default `es`) and loads that source pack even when only a target pack is being generated.
- Unit tests cover the pair-aware behavior for choice, listening, typing and matching across all 156 directed language pairs.
- A browser regression exercises a real Chinese lesson from Spanish and checks listening, typing and matching directions.

This is an initial runtime repair, not proof that every source/target pair is linguistically correct. Unmapped listening distractors and content-level translation quality remain audit targets. Editorial JSON is not rewritten by this adapter.

## Required pair-aware contract

The runtime must treat the active pair as first-class input:

- `sourceLang`: language the learner sees as the question/meaning side.
- `targetLang`: language being learned and normally used for target answers/audio.
- `uiLang`: language for instructions, labels, feedback, and accessibility text.

Exercise behavior should be explicit and consistent:

- Choice: source prompt → target options/answer.
- Listening: target audio → source-language meaning options/answer (or a separately declared target-side listening task).
- Typing: source prompt → target answer, with accepted variants in target language.
- Matching: source terms ↔ target terms, rebuilt from the selected pair and concept IDs.
- Ordering: target-language tokens and target-language expected sequence.
- Audio: every audio string must carry the language code matching the spoken text.
- Localization: exercise title/instruction must use `uiLang`, with documented fallback behavior.

Do not infer exercise intent from the text of the prompt. Add an explicit exercise direction/mode to the schema where an exercise can legitimately be monolingual (for example, target-language listening or target-language spelling).

## Audit dimensions

For every lesson and supported pair, inspect:

- Prompt language and direction.
- Expected answer and accepted variants.
- Option language, uniqueness, distractor plausibility, and exactly one correct option where required.
- Listening text, audio language, and answer language.
- Matching pair left/right language direction and one-to-one consistency.
- Ordering tokens and expected sequence.
- Typing prompt, expected answer, and accepted alternatives.
- Instruction/title localization versus selected interface language.
- Transliteration and pronunciation metadata alignment.
- Concept IDs and term availability in both languages.

## Execution plan

1. Build a deterministic structural audit over all 260 lesson files and all 156 directed pairs.
2. Separate machine-verifiable errors from semantic/translation review items; never auto-correct uncertain linguistic content.
3. Extend the pair-aware runtime adapter to cover unmapped distractors, transliteration, exercise instructions and missing terms.
4. Add regression tests for all supported lesson types and multiple language pairs.
5. Produce machine-readable JSON, Markdown findings, and a CSV pair matrix.
6. Fix static content in small batches, with linguistic review and CI before merging.

## Severity

- **Critical:** answer cannot be correct for the displayed prompt, wrong target language, or exercise direction is reversed.
- **High:** audio, matching, or typing content contradicts the selected language pair.
- **Medium:** untranslated or misleading instructions, invalid distractors, or missing accepted variants.
- **Low:** formatting, transliteration, or metadata inconsistencies that do not change the answer.

## Safety rules

- Do not bulk-rewrite translations based on language codes or English/Spanish fallbacks.
- Preserve source corpus and progress compatibility.
- Do not merge until the complete CI suite passes and representative lessons have been checked in-browser for multiple source languages and scripts.


## Follow-up defect found in runtime verification

A focused fixture check against `corpus/languages/zh/lessons/u1-l1.json` found two additional structural defects in the first adapter draft:

- Choice answers were canonicalized from the target term index, but their options remained the original authored strings. For example, the canonical target term for the concept “yes” is `是`, while the authored option/answer variant is `是的`; the UI could therefore show no option matching the expected answer.
- Matching rebuilt every concept in the lesson rather than only the concepts represented by the authored matching pairs, changing the exercise scope and potentially introducing unrelated rows.

The adapter now rebuilds choice options from canonical target terms, reconstructs matching pairs by resolving the target-side terms in the original exercise, and omits choice/listening/typing items when either language term is unavailable instead of leaking stale English/Spanish strings. Regression tests cover these cases. This remains a structural correction; it does not certify that all canonical term choices are linguistically ideal.


## Language packages outside the active lesson matrix

The repository contains 19 language directories in `corpus/languages`, but only 13 are active and have lesson content plus non-empty term indexes. The following six are intentionally `draft` in `data/languages.json` and currently have empty `terms.jsonl` files and empty compiled lesson packs:

| Code | Language | Registry status | Current corpus |
|---|---|---|---|
| `bm` | Bamanankan (Bambara) | draft | no terms / no lessons |
| `ha` | Hausa | draft | no terms / no lessons |
| `ny` | Chichewa | draft | no terms / no lessons |
| `wo` | Wolof | draft | no terms / no lessons |
| `yo` | Yorùbá | draft | no terms / no lessons |
| `zu` | isiZulu | draft | no terms / no lessons |

These six packages are not counted among the 13 active targets or the 156 directed active-language pairs. They must not be activated or inserted into the pair matrix until their term corpus, lesson packs, language metadata, and validation fixtures exist. This is a completeness gap, not a lesson answer mismatch that can safely be repaired by copying another language's content.

## Remaining acceptance boundary

- The pair-aware runtime repair prevents stale authored English/Spanish answers from being displayed when the selected pair has canonical terms.
- The synthetic 156-pair contract test is now complemented by an integration regression that loads the real compiled term and lesson packs and exercises all 3,120 target-lesson/source-language combinations (260 lessons × 12 alternative source languages). The latest completed full run retained all 52,584/52,584 original exercise items with zero losses by type. The test now fails if any exercise is dropped. It verifies runtime data alignment, not real-world translation quality or native-speaker certification.
- The typing-answer review identifies 218/354 static English-gloss leaks in non-English target packs (141 match the English term index and 77 match the lesson's English dialogue). The pair-aware adapter replaces those static answers at runtime; editorial JSON remains untouched. The seven non-canonical English-target answers match their lesson dialogue exactly and are classified as dialogue-aligned, not as exercise mismatches. The German term for zero is present as `null` but remains in `needs_review`; it is not promoted to `verified`.
- Exercise controls (typing label/check, listening instruction, matching/order checks, ordering movement labels, and answer-options accessibility label) now use the selected `uiLang` for all 13 active interface languages. The mapping is covered by German and Japanese rendering regressions. Listening fallback support text is localized as well.
- A second corpus-wide title scan found that exercise-title values for the target locale were identical to Spanish placeholders in 87/95 German, 89/97 French, 89/97 Galician, 86/94 Hindi, 90/98 Italian, 87/96 Japanese, 89/97 Portuguese, 56/96 Russian, 91/99 Swahili, 88/96 Urdu, and 87/96 Chinese exercise blocks. The renderer now uses explicit exercise-type titles localized for all 13 active UI languages rather than displaying these placeholder values. Regression coverage includes Japanese and Chinese.
- Lexical metadata hints (stress, gender, aspect and grammatical values) and TTS audio accessibility labels use the selected UI language for all 13 active locales. German and Japanese regression tests cover the lexical labels. The Russian interface locale has also been added to the shared UI catalogue, bringing its 13 locales into parity with the active lesson languages; theme labels are localized in every interface locale.
- Latest branch commits add localized controls, real-corpus integration regression coverage, verified typing-variant acceptance, read-only answer/term review queues, and CI artifacts. The active corpus contains 17,371 terms not yet linguistically verified; a further 4,241 readings/transliterations are flagged for human review. CI must be checked against the latest HEAD before merge; this report does not claim semantic/native-speaker certification.


## Semantic typing review workflow

A read-only review-queue generator now distinguishes three cases without changing editorial data:

1. Answers matching the canonical term.
2. Answers matching another term explicitly marked `verified` for the same concept (valid accepted variant).
3. Remaining candidates requiring contextual linguistic review, including concepts without a target term.

Run from the repository root:

```bash
python -m tools.typing_semantic_review . --format markdown --output reports/typing-semantic-review.md
python -m tools.typing_semantic_review . --format csv --output reports/typing-semantic-review.csv
python -m tools.typing_semantic_review . --format json --output reports/typing-semantic-review.json
```

The pair-aware runtime now accepts all verified target-language variants for typing, while keeping the canonical term as the displayed answer. Terms marked `needs_review`, `auto_imported` or any other non-verified state are not silently accepted as variants. The queue is diagnostic; no candidate is automatically rewritten or certified.


## Active UI locale parity

The interface catalogue now includes all 13 active lesson languages, including Russian. All 13 locale maps expose the same 100 interface keys. Theme labels were corrected from Spanish placeholders in the non-Spanish locales. The regression suite checks locale availability, key parity and translated theme labels.


## Draft package exposure

The first runtime review found that the generated manifest lists all 19 registered languages, including six empty draft packages. The app had been using that manifest list directly in pair selectors and related views. The runtime now uses the generated active-language registry (`js/langs.js`) for default pairs, home, pair selection, TTS controls and data management. The six draft codes are therefore not offered as study choices. Unit and browser regressions assert the active 13-language set and the exclusion of `bm, ha, ny, wo, yo, zu`.


## Offline shell refresh

The active-language selector fix changes `main.js` and the Russian locale changes `i18n.js`. The Service Worker shell cache has therefore been bumped to `naira-lingua-v6`; regression tests verify that v2–v5 shell caches are retired while per-language data-pack caches are preserved.


## Additional closure corrections

- Matching resolution uses the Spanish/English bilingual anchors to disambiguate target-side aliases, splits slash-separated variants and strips parenthetical gloss qualifiers only for unique lookup. This repaired the remaining Galician time/calendar matching item.
- The real-corpus uniqueness assertion exposed a French homonym collision: the same authored source term Bonjour. represented both buenos días and buenas tardes in a German-target matching exercise. Matching labels are now deduplicated after edge-punctuation normalization; when this makes an authored set ambiguous, the missing rows are replaced with unique unused concepts from the same lesson. The exercise remains usable without showing indistinguishable choices. Parenthetical qualifiers are preserved for uniqueness, so explicit disambiguators are not collapsed.
- Russian title, objectives and explanation metadata are merged into non-Russian target packs only when the UI language is Russian, keyed by unit and lesson. The coverage auditor uses the same canonical metadata fallback; the last completed run reported no metadata gaps in 260 lessons across 13 locales.
- The strict transliteration audit completed with zero blocking structural issues and 4,241 human-review warnings. The active term corpus contains 24,660 terms: 7,289 verified and 17,371 awaiting linguistic review. The workflow now uploads machine-readable JSON and CSV queues; warnings remain unverified until competent review.
