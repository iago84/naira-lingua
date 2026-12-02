# Localization batch 21 — U15-L1 targeted language QA

## Scope
Targeted quality corrections for the existing U15-L1 lesson (Travel, shopping and services), limited to Galician (gl), Hindi (hi) and Urdu (ur). The lesson already existed in all 12 language files; this batch does not claim to create a new lesson or complete the remaining corpus.

## Changes
- Galician: replaced two Spanish-shaped vocabulary strings with natural Galician forms where applicable; refined the explanation and learning objectives.
- Hindi: corrected the Latin transliteration of शॉपिंग मॉल to a consistent pronunciation-oriented form.
- Urdu: replaced Hindi-influenced romanization with Urdu-oriented romanization for all 12 dialogue concepts, including qīmat, bhāratī rūpiyā and naqd raqam.
- Preserved concept IDs, lesson identity, level metadata and the existing exercise structure.

## Validation
- Updated the three target JSON files on branch `content/localization-batch-21`.
- JSON serialization was performed after parsing each source file.
- Structural validation and the full repository test suite remain to be run locally/through CI.
- This is not a certified native-speaker review. Urdu and Hindi transliteration should receive competent human review; all other languages were left unchanged.

## Merge / deployment
No merge and no deployment performed.
