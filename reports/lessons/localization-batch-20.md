# Localization batch 20 — U20-L1: Extra vocabulary and useful phrases

## Scope
Completed the static localization of U20-L1 for de, en, es, fr, gl, hi, it, ja, pt, sw, ur and zh.

## Source findings
- Each source file had 12 concepts, dialogue entries and vocabulary rows, but only 8 exercise items.
- Several entries used a sentence or verb where the concept requires a noun (for example, "I hate it" for hatred, "to lie" for a lie, and "she is a liar" for lie).
- German used `Lehne` for lie; Italian used `bugiarda` (a female liar) and `paura tem`; Galician/Portuguese used sentence-like translations for hatred.
- Swahili had incorrect meanings for courage, disappointment and anger (including a shrub/brush term for anger).
- Urdu romanization was copied from Hindi for several concepts; some Urdu spellings were also malformed.

## Changes
- Normalized the 12 concepts as concise vocabulary items: love, hatred, honesty, lie, truth, justice, injustice, courage, fear, hope, disappointment and anger.
- Reworked all dialogue entries to align with the existing concept IDs and grammatical category.
- Localized title, explanation and two learning objectives in all 12 languages.
- Expanded the choice exercise from 8 to 12 items, one per concept, with four distinct choices and the correct answer included.
- Rebuilt each vocabulary table with 12 rows and explicit es/en/target-language columns.
- Replaced romanization/transliteration for Hindi, Japanese, Urdu and Chinese dialogue and exercise answers/options.
- Preserved concept IDs, unit/lesson identity and provisional level; `level_review` remains `needs_review`.

## Structural validation
All 12 branch JSON files were fetched and parsed successfully. Each passed:
- 12 concepts, 12 dialogue entries, 12 vocabulary rows and 12 exercise items.
- Four distinct options per exercise item, with the answer present.
- Localized title, explanation and objectives present.
- Transliteration present for Hindi, Japanese, Urdu and Chinese dialogue and exercise choices.

## Review limitations
Structural validation is not a substitute for native-speaker review. Japanese, Chinese, Hindi, Urdu and Swahili vocabulary and romanization should receive competent human review. The provisional level also remains subject to curricular review.

## Merge / release
Run the repository's full CI/test suite and review the PR diff before merge. No merge or deployment is included in this batch.
