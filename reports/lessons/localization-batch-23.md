# Localization batch 23 — U2-L1 numbers 0–11

## Scope
Completed U2-L1 number vocabulary and exercise coverage across de, en, es, fr, gl, hi, it, ja, pt, sw, ur and zh.

## Findings
The original lesson contained 12 concepts and 12 vocabulary rows but only 8 exercise items in every language. In addition, several target-language dialogue/table entries used Arabic numerals (for example 4, 5, 6) instead of the written number words, and some forms needed normalization.

## Changes
- Added choice exercises for 8, 9, 10 and 11 in all 12 languages (48 new items).
- Normalized the complete number sequence from zero to eleven in dialogue and vocabulary tables.
- Updated existing exercise answers/options to match the normalized target-language words.
- Added answer and option transliteration metadata for Hindi, Japanese, Urdu and Chinese.
- Used standalone number forms where gender/usage required it (for example Galician un and Portuguese um); used common standalone Japanese readings for 4 and 7.

## Validation
Fetched and parsed all 12 updated JSON files from this branch. For every language:
- 12 concepts, 12 dialogue entries, 12 vocabulary rows and 12 exercises.
- Exercise coverage includes all 12 concept IDs.
- Every exercise has four distinct options and contains its correct answer.
- Vocabulary table values match the dialogue values.
- No target-language dialogue values remain in the form of digits in the 0–11 sequence.
- Required transliteration fields are present for hi, ja, ur and zh.

Structural validation was performed against GitHub branch contents. Local test suite and GitHub Actions remain pending. This is not a certified native-speaker review.

## Merge / deployment
No merge and no deployment performed.
