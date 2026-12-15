# Lesson Pair Coherence Audit

## Status

Initial audit scope and confirmed findings. This document does not claim that all 260 lessons have been linguistically reviewed yet.

- Base: `main` at `9924250c28dd42a3fda6099c6b897d54d3ed2f87`
- Audit branch: `audit/lesson-pair-coherence`
- Language packs: 19 registered; 13 active packs currently contain lessons.
- Lesson corpus: 260 lesson JSON files (20 per active language).
- Potential directed source/target combinations among active lesson languages: 156 (13 × 12).

## Confirmed defects

1. `tools/build_lessons.py` has a hard-coded Spanish source language (`src="es"`). This makes lesson generation source-language dependent in the wrong way.
2. The Chinese lesson `corpus/languages/zh/lessons/u1-l1.json` includes listening and typing exercises whose prompts/answers are in English (for example, `Traduce al inglés` → `Hello.`), while the lesson vocabulary and matching exercise use Spanish as the source language.
3. `js/views/lessons.js` contains Spanish literals in exercise controls and feedback, so interface language selection is not consistently applied.
4. The current lesson renderer checks answer strings but does not validate that prompt, expected answer, options, audio text, and pair directions agree semantically.

## Audit dimensions

For every lesson and exercise, inspect:

- Prompt language and direction (source → target).
- Expected answer and accepted variants.
- Option language, uniqueness, distractor plausibility, and exactly one correct option where required.
- Listening text, audio language, and answer language.
- Matching pair left/right language direction and one-to-one consistency.
- Ordering tokens and expected sequence.
- Typing prompt, expected answer, and accepted alternatives.
- Instruction/title localization versus the selected interface language.
- Transliteration and pronunciation metadata alignment.
- Concept IDs and term availability in both languages.

## Execution plan

1. Build a deterministic structural audit over all 260 lesson files and all 156 directed pairs.
2. Separate machine-verifiable errors from semantic/translation review items; never auto-correct uncertain linguistic content.
3. Correct the lesson builder and renderer so source/target/interface languages are explicit inputs rather than implicit Spanish/English fallbacks.
4. Add regression tests for pair direction, answer language, option consistency, exercise-specific invariants, and UI localization.
5. Produce machine-readable JSON, Markdown findings, and a CSV pair matrix.
6. Fix content in small batches, with CI and human review before merging.

## Severity

- **Critical:** answer cannot be correct for the displayed prompt, wrong target language, or exercise direction is reversed.
- **High:** audio, matching, or typing content contradicts the lesson's language pair.
- **Medium:** untranslated or misleading instructions, invalid distractors, or missing accepted variants.
- **Low:** formatting, transliteration, or metadata inconsistencies that do not change the answer.

## Safety rules

- Do not bulk-rewrite translations based on language codes or English/Spanish fallbacks.
- Preserve source corpus and progress compatibility.
- Do not merge until the complete CI suite passes and representative lessons have been checked in-browser for multiple source languages and scripts.
