# Editorial audit snapshot: ES → ZH

Date: 2026-12-15  
Base reviewed: `main` at `e374b4f2d117acf3f72a4fbe35c4b5967f0dc874`

## Scope and limitations

This is a focused structural/editorial inspection, not a complete linguistic certification. The active registry lists 13 active languages, implying 156 directed active-language pairs. This pass inspected all 20 lesson files in both `corpus/languages/es/lessons/` and `corpus/languages/zh/lessons/` (40 files total).

No canonical corpus content was changed.

## Findings

### 1. Chinese exercise-title localization is incorrect (confirmed)

In `corpus/languages/zh/lessons/u1-l1.json`, the `title.zh` values are Spanish strings, including:

- `choice.title.zh`: `Elige la palabra correcta`
- `listening.title.zh`: `Escucha y elige el significado`
- `matching.title.zh`: `Relaciona las expresiones`
- `ordering.title.zh`: `Ordena las palabras`
- `typing.title.zh`: `Escribe la traducción`

This is a confirmed localization defect.

**Root cause identified:** `tools/add_exercise_matrix.py` and `tools/add_exercise_types.py` define exercise-title dictionaries with only Spanish and English values. Their `localize_text()` helpers fall back to Spanish for missing locales. The matrix generator also explicitly fills a missing lesson-language title key with the Spanish fallback. The defect is therefore systemic for packs outside `es` and `en`, not unique to Chinese. The correction belongs in the generator/source layer, followed by regeneration and regression tests.

### 2. Typing exercise direction in the Chinese pack needs a product decision

All 19 Chinese lesson files that contain a typing exercise (`u1-l1` through `u19-l1`) use the prompt `Traduce al inglés` and an English expected answer while their audio input is Chinese (`audioLang: zh`, `audioText` in Chinese). Examples:

| Lesson | Prompt | Expected answer | Chinese audio |
|---|---|---|---|
| u1-l1 | Traduce al inglés | Hello. | 你好 |
| u2-l1 | Traduce al inglés | zero | 零 |
| u3-l1 | Traduce al inglés | red | 红色 |
| u4-l1 | Traduce al inglés | Family | 家庭 |
| u5-l1 | Traduce al inglés | body | 身体 |
| u6-l1 | Traduce al inglés | food / to eat | 食物 / 吃 |
| u7-l1 | Traduce al inglés | home / household | 家 / 家庭 |
| u8-l1 | Traduce al inglés | time | 时间 |
| u9-l1 | Traduce al inglés | animal | 动物 |
| u10-l1 | Traduce al inglés | city | 城市 |
| u11-l1 | Traduce al inglés | clothing | 衣服 |
| u12-l1 | Traduce al inglés | work | 工作 |
| u13-l1 | Traduce al inglés | be | 是 / 在 / 有 |
| u14-l1 | Traduce al inglés | good | 好 |
| u15-l1 | Traduce al inglés | shopping | 购物 |
| u16-l1 | Traduce al inglés | travel | 旅行 |
| u17-l1 | Traduce al inglés | education | 教育 |
| u18-l1 | Traduce al inglés | technology | 技术 |
| u19-l1 | Traduce al inglés | nature | 自然 |

The source implementation in `tools/add_exercise_matrix.py` confirms that typing is deliberately generated from the English gloss (`line.en`) with an English answer. This may be a valid reverse-comprehension exercise in a bilingual course, but it does not practice producing Chinese. The product's pair-selection contract must decide whether reverse-direction exercises are intentionally included. Do not silently rewrite these answers until that contract is settled. The ZH `u20-l1` file has no typing exercise.

### 3. No answer/options structural mismatch found in this sample

Across all 20 lessons in both packs, the deterministic check found no item with an `answer` value absent from its `options` array. This does not establish semantic correctness, translation quality, or consistency of prompts with their concepts.

## Recommended correction sequence

1. Correct generator localization centrally; do not hand-edit generated lesson JSON.
2. Add verified exercise-title and instruction translations for every supported UI language, or use an explicit neutral fallback rather than writing Spanish into another locale key.
3. Confirm whether each exercise is expected to test target-language production, source-language comprehension, or both.
4. Decide whether ES → ZH typing should expect Chinese production, retain an explicitly labelled English-comprehension task, or expose both directions as separate exercise modes.
5. Add regression tests for localized titles and pair-direction semantics.
6. Extend this structural and editorial audit to all remaining active directed pairs.

## Evidence boundary

The 40-file ES/ZH inspection is complete for the 20 lesson files in those two packs, but it is not the promised all-pairs review. The GitHub Actions workflow `Editorial pair exports` is enabled, but no `workflow_dispatch` run or editorial ZIP artifact was visible during this audit. The workflow must still be run to produce the complete workbook set.
