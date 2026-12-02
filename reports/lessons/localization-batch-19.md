# Localization batch 19 — U19-L1: Nature and climate

## Scope
Completed the static localization of U19-L1 for de, en, es, fr, gl, hi, it, ja, pt, sw, ur and zh.

## Source findings
- All language files had 12 vocabulary concepts and 12 dialogue entries, but the choice exercise stopped at 8 items.
- Several target-language entries were semantically inaccurate or unnatural. Examples included German `Naturschutz` ("nature conservation") for "nature", Japanese loanword substitutions such as `ツリー` and `プラント` where ordinary Japanese terms are preferable, and Chinese `性质` ("nature/character") and `工厂` ("factory") for the concepts nature and plant.
- Urdu transliteration fields contained Hindi romanization rather than Urdu pronunciation.

## Changes
- Reworked all 12 target-language vocabulary terms and aligned dialogue entries to the existing concept IDs.
- Localized lesson title, explanation and two learning objectives in all 12 languages.
- Expanded the choice exercise from 8 to 12 items, one per concept, with four distinct choices and the correct answer included.
- Rebuilt the vocabulary table with 12 rows and explicit Spanish, English and target-language columns.
- Replaced Hindi, Japanese, Urdu and Chinese romanization/transliteration values with language-appropriate forms in dialogue and exercise answer/option metadata.
- Preserved concept IDs, unit/lesson identity and provisional A2 status; `level_review` remains `needs_review`.

## Structural validation
All 12 branch JSON files were fetched and parsed successfully. Each passed:
- 12 concepts, 12 dialogue entries, 12 vocabulary rows and 12 exercise items.
- Four distinct options per exercise item, with the answer present.
- Localized title, explanation and objectives present.
- Transliteration present for Hindi, Japanese, Urdu and Chinese dialogue and exercise choices.

## Review limitations
Structural validation does not certify linguistic quality. A competent human review is still required, especially for Japanese, Chinese, Hindi and Urdu vocabulary and romanization, as well as Swahili terminology. The A2 classification remains provisional.

## Merge / release
Run the repository's full CI/test suite and review the PR diff before merge. No merge or deployment is included in this batch.
