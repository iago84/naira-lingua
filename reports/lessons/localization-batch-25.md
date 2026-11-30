# Localization batch 25 — U4-L1 family and people

## Scope
Completed U4-L1 — Family and people — across de, en, es, fr, gl, hi, it, ja, pt, sw, ur and zh.

## Findings
The original 12 files each contained 12 concepts, dialogue entries and vocabulary rows, but only 8 exercise items. The four final concepts (sister, siblings, paternal grandfather and paternal grandmother) were missing from exercises. Several translations also had semantic or grammatical errors, including “child” used for “son”, a Portuguese word for priest used for “father”, an incorrect Galician maternal/paternal grandparent label, malformed Japanese family terms, and Urdu spelling errors.

## Changes
- Rebuilt the choice exercise to cover all 12 concepts in every language (48 additional concept-aligned items relative to the original 8).
- Corrected son/daughter/child distinctions and sibling terminology.
- Corrected paternal-grandparent terminology across languages, including German, Galician, Italian, Portuguese, Japanese and Chinese.
- Corrected Japanese family terms (家族, 父, 両親, 息子, 子ども, 父方の祖父/祖母).
- Corrected Urdu forms including والدین, بچہ and بہن بھائی.
- Synchronized dialogue, vocabulary tables and exercises.
- Added answer/option transliteration metadata for Hindi, Japanese, Urdu and Chinese.

## Validation
Fetched and parsed all 12 updated JSON files from this branch. For every language:
- 12 concepts, 12 dialogue entries, 12 vocabulary rows and 12 exercises.
- Exercise coverage includes all 12 concept IDs.
- Every exercise has four distinct options and includes its correct answer.
- Vocabulary table values match dialogue values.
- Required transliteration fields are present for hi, ja, ur and zh.

Structural validation was performed against GitHub branch contents. Local test suite and GitHub Actions remain pending. This is not a certified native-speaker review, especially for Japanese, Urdu and Swahili.

## Merge / deployment
No merge and no deployment performed.
