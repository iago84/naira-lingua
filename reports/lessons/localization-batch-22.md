# Localization batch 22 — U1-L1 complete exercise coverage

## Scope
Completed the missing exercise coverage for U1-L1 — Greetings and courtesy — across all 12 supported languages: de, en, es, fr, gl, hi, it, ja, pt, sw, ur and zh.

## Findings
The 12 existing U1-L1 files contained 11 concepts, 11 dialogue entries and 11 vocabulary rows, but only 8 exercise items. The concepts for “hasta luego”, “sí” and “no” were therefore absent from the choice exercise in every language.

## Changes
- Added one choice exercise for each of the three missing concepts in all 12 language files (36 new items total).
- Reused the localized dialogue vocabulary to keep exercise answers consistent with the lesson.
- Each new item has four distinct options and includes its correct answer.
- Added answer and option transliteration metadata for Hindi, Japanese, Urdu and Chinese.
- Preserved concept IDs, lesson identity, metadata, existing dialogue and vocabulary rows.

## Validation
Fetched and parsed all 12 updated JSON files from this branch.
For every language:
- 11 concepts, 11 dialogue entries and 11 vocabulary rows.
- 11 exercise items covering all 11 concept IDs.
- Four distinct options per exercise, with the correct answer included.
- Required transliteration fields present for hi, ja, ur and zh.
- Title, explanation and objectives present.

This was structural validation against GitHub branch contents. The local test suite and GitHub Actions have not yet been run. This is not a certified native-speaker review.

## Merge / deployment
No merge and no deployment performed.
