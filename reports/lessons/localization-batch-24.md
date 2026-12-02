# Localization batch 24 — U3-L1 colours

## Scope
Completed U3-L1 — Colours — across all 12 supported languages.

## Findings
All 12 files contained 12 concepts, 12 dialogue entries and 12 vocabulary rows, but only 8 exercise items. The four final concepts (purple/violet, brown, grey and gold) were missing from the choice exercises in every language. Two duplicated target-language forms were also found in German and Galician; Urdu had spelling and romanization problems in several colour terms.

## Changes
- Added exercises for purple/violet, brown, grey and gold in all 12 languages (48 new items).
- Corrected duplicated German and Galician violet entries.
- Corrected Urdu forms for orange (نارنجی), purple (جامنی), grey (سرمئی) and gold (سنہرا), with Urdu-oriented romanization.
- Synchronized vocabulary table entries and exercise answers/options with dialogue values.
- Added answer and option transliteration metadata for Hindi, Japanese, Urdu and Chinese.

## Validation
Fetched and parsed all 12 updated JSON files from this branch. For every language:
- 12 concepts, dialogue entries, vocabulary rows and exercises.
- Exercise coverage includes all 12 concept IDs.
- Every exercise has four distinct options and includes its correct answer.
- Vocabulary table values match dialogue values.
- Required transliteration fields are present for hi, ja, ur and zh.

Structural validation was performed against GitHub branch contents. Local test suite and GitHub Actions remain pending. This is not a certified native-speaker review.

## Merge / deployment
No merge and no deployment performed.
