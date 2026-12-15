# Editorial audit snapshot: ES → ZH

Date: 2026-12-15  
Base reviewed: `main` at `e374b4f2d117acf3f72a4fbe35c4b5967f0dc874`

## Scope and limitations

This is a focused, read-only inspection of the canonical corpus, not a complete linguistic certification. The active registry currently lists 13 active languages, which implies 156 directed active-language pairs. This pass inspected `u1-l1.json` through `u9-l1.json` in both Spanish and Chinese lesson packs.

No corpus content was changed by this audit.

## Findings

### 1. Chinese exercise-title localization is incorrect (confirmed)

In `corpus/languages/zh/lessons/u1-l1.json`, the `title.zh` values are Spanish strings, including:

- `choice.title.zh`: `Elige la palabra correcta`
- `listening.title.zh`: `Escucha y elige el significado`
- `matching.title.zh`: `Relaciona las expresiones`
- `ordering.title.zh`: `Ordena las palabras`
- `typing.title.zh`: `Escribe la traducción`

This is a confirmed localization defect, not a linguistic judgement.

**Root cause identified:** `tools/add_exercise_matrix.py` and `tools/add_exercise_types.py` define exercise-title dictionaries with only Spanish and English values. Their `localize_text()` helpers fall back to Spanish for missing locales. The matrix generator also explicitly fills a missing lesson-language title key with the Spanish fallback. Thus the defect is systemic for packs outside `es` and `en`, not unique to Chinese. The correction belongs in the generator/source layer, followed by regeneration and regression tests.

### 2. Chinese typing exercises are directionally ambiguous for ES → ZH (high-priority review)

Across the nine inspected Chinese lessons, the typing exercise consistently uses `Traduce al inglés` and an English expected answer while its audio input is Chinese (`audioLang: zh`, `audioText` in Chinese). Examples:

| Lesson | Concept | Prompt | Expected answer | Chinese audio |
|---|---|---|---|---|
| u1-l1 | hola | Traduce al inglés | Hello. | 你好 |
| u2-l1 | cero | Traduce al inglés | zero | 零 |
| u3-l1 | rojo | Traduce al inglés | red | 红色 |
| u4-l1 | familia | Traduce al inglés | Family | 家庭 |
| u5-l1 | cuerpo | Traduce al inglés | body | 身体 |
| u6-l1 | comida / comer | Traduce al inglés | food / to eat | 食物 / 吃 |
| u7-l1 | casa / hogar | Traduce al inglés | home / household | 家 / 家庭 |
| u8-l1 | tiempo | Traduce al inglés | time | 时间 |
| u9-l1 | animal | Traduce al inglés | animal | 动物 |

The source implementation in `tools/add_exercise_matrix.py` confirms that typing is deliberately generated from the English gloss (`line.en`) with an English answer. This may be a valid reverse-comprehension exercise in a bilingual course, but it does not practice producing Chinese. The product's pair-selection contract must decide whether reverse-direction exercises are intentionally included. Do not silently rewrite these answers until that contract is settled.

### 3. No answer/options structural mismatch found in the sampled choice/listening items

In the same nine-lesson sample, the deterministic check found no item whose `answer` was absent from its `options` array. This does not establish semantic correctness or validate the remaining lessons.

## Recommended correction sequence

1. Correct generator localization centrally; do not hand-edit generated lesson JSON.
2. Add translations for exercise titles and instructions for every supported UI language, or explicitly mark an intentional fallback instead of writing Spanish into another locale key.
3. Confirm whether each exercise is expected to test target-language production, source-language comprehension, or both.
4. Decide whether ES → ZH typing should expect Chinese production, retain an explicitly labelled English-comprehension task, or expose both directions as separate exercise modes.
5. Add regression tests for localized titles and pair-direction semantics.
6. Extend the audit to all 20 lessons for ES ↔ ZH, then all 156 active directed pairs.

## Evidence boundary

The nine-lesson inspection is a sample, not the promised full export or all-pairs review. The GitHub Actions workflow `Editorial pair exports` is enabled, but no `workflow_dispatch` run or editorial ZIP artifact was visible during this audit. The workflow must still be run to produce the complete workbook set.
