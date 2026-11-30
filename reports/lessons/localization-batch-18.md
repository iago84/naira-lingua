# Localization batch 18 — U18-L1: Technology and communication

## Scope
Completed the static localization of U18-L1 for all 12 supported languages: de, en, es, fr, gl, hi, it, ja, pt, sw, ur and zh.

## Findings in the source lesson
- Vocabulary already covered 12 concepts, but the choice exercise contained only 8 questions.
- Some source strings contained duplicated or unnatural forms (for example, repeated laptop labels and overly literal device terminology).
- Lesson metadata was incomplete for most target languages.

## Changes
- Normalized the 12 vocabulary entries for everyday technology devices.
- Aligned all 12 dialogue entries with the existing concept IDs.
- Added localized title, explanation and two learning objectives in every language.
- Expanded the choice exercise to 12 items, one per concept, with four distinct options and the correct answer included.
- Rebuilt each vocabulary table with 12 rows and explicit es/en/target-language columns.
- Added romanization/transliteration for Hindi, Japanese, Urdu and Chinese dialogue and exercise answers/options.
- Preserved concept IDs, unit/lesson identity and the provisional A2 level marker; `level_review` remains `needs_review`.

## Structural validation
All 12 JSON files were fetched from the branch and parsed successfully. Each passed these checks:
- 12 concepts, 12 dialogue entries, 12 vocabulary rows and 12 exercise items.
- Four distinct options per exercise item, with the answer present.
- Localized title, explanation and objectives present.
- Transliteration fields present for hi, ja, ur and zh.

## Review limitations
This is an editorial and structural pass, not a certified native-speaker review. Hindi, Japanese, Urdu and Chinese romanization and vocabulary should receive competent human review before the lesson is marked linguistically approved. The A2 classification also remains provisional.

## Merge / release
Do not merge or deploy solely on the basis of this report. Run the repository's full CI/test suite and review the PR diff before merge.
