# Editorial audit snapshot: ES → ZH

Date: 2026-12-15  
Base reviewed: `main` at `e374b4f2d117acf3f72a4fbe35c4b5967f0dc874`

## Scope and limitations

This is a focused, read-only inspection of the canonical corpus, not a complete linguistic certification. The active registry currently lists 13 active languages, which implies 156 directed active-language pairs. This pass inspected the first nine lesson files (`u1-l1.json` through `u9-l1.json`) in both `corpus/languages/es/lessons/` and `corpus/languages/zh/lessons/`.

No corpus content was changed by this audit.

## Findings

### 1. Chinese exercise-title localization is incorrect (confirmed)

In `corpus/languages/zh/lessons/u1-l1.json`, the `title.zh` values are Spanish strings, for example:

- `choice.title.zh`: `Elige la palabra correcta`
- `listening.title.zh`: `Escucha y elige el significado`
- `matching.title.zh`: `Relaciona las expresiones`
- `ordering.title.zh`: `Ordena las palabras`
- `typing.title.zh`: `Escribe la traducción`

These values are not Chinese localization. This is a confirmed metadata/localization defect. It should be corrected at the lesson-generation/source layer and regenerated, rather than hand-editing generated lesson JSON.

### 2. Typing exercise direction in the Chinese pack is inconsistent with ES → ZH (high-priority review)

Across the nine inspected Chinese lessons, the typing exercise consistently uses the prompt `Traduce al inglés` and an English expected answer, while its audio input is Chinese (`audioLang: zh`, `audioText` in Chinese). Examples:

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

For a Spanish-to-Chinese learning path, this appears directionally inverted: the exercise presents Chinese audio but asks for English rather than Chinese. The intended exercise semantics must be confirmed against the product's pair-selection contract before changing answers. The Chinese dialogue entries provide candidate Chinese answers and transliterations, but this report does not apply them automatically.

### 3. No answer/options structural mismatch found in the sampled choice/listening items

In the same nine-lesson sample, the deterministic check found no item whose `answer` was absent from its `options` array. This does not establish semantic correctness or validate the remaining lessons.

## Recommended correction sequence

1. Trace the canonical lesson-generation source for exercise titles and typing items.
2. Confirm whether each exercise is expected to test target-language production, source-language comprehension, or both.
3. Correct Chinese `title.zh` localization at the source layer.
4. For ES → ZH, align typing prompt, expected answer, and accepted answers with the intended direction; use concept-linked Chinese dialogue data only after validating the exercise contract.
5. Add regression tests that validate localized exercise titles and pair-direction consistency.
6. Extend the same audit to all 20 lessons for ES ↔ ZH, then all 156 active directed pairs.

## Evidence boundary

The nine-lesson inspection is a sample, not the promised full export or all-pairs review. The GitHub Actions workflow `Editorial pair exports` is enabled, but no `workflow_dispatch` run or editorial ZIP artifact was visible during this audit. The workflow must still be run to produce the complete workbook set.
