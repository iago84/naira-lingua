# NAIRA LINGUA — Localization batch 17: U17-L1

**Scope:** `u17-l1` across 12 locales (de, en, es, fr, gl, hi, it, ja, pt, sw, ur, zh).  
**Topic:** education and learning.  
**Editorial status:** `needs_review`; AI-assisted localization is not native-speaker certification.

## Audit findings

The previous lesson had only eight exercise items for twelve concepts and its localized metadata was missing. The audit also found semantic and script problems in several locales: German used `Schuljahr` for school and duplicated terms; French used `historique` for history; Italian used `storia della città`; Japanese used `言語/舌` (language/tongue literally); Urdu content incorrectly contained Devanagari-derived Hindi forms and transliterations; Chinese used `地理情况` and `语言/舌头` in contexts where standard subject terms are expected.

## Changes

- Added localized title, two learning objectives and explanation in all 12 locales.
- Rebuilt all 12 dialogue target-language terms against stable concept IDs.
- Rebuilt the vocabulary table with 12 aligned rows per locale.
- Expanded the choice exercise from 8 to 12 items, covering every concept.
- Each question has four distinct choices and includes its correct answer.
- Added/normalized romanization aids for Hindi, Urdu, Japanese and Chinese.
- Corrected obvious semantic issues and separated Urdu script/content from Hindi.
- Preserved concept IDs, provisional CEFR level and `level_review: needs_review`.
- Kept the content static; no runtime translation or external model is introduced.

## Validation boundary

Structural checks must pass for all 12 locale files on the PR head. This report does not claim native-speaker verification or release readiness. Human linguistic review remains required, particularly for Urdu, Hindi, Japanese, Chinese and Swahili.

## Remaining work

- Continue with U18-L1 through U20-L1 (36 locale files).
- Audit and correct existing vocabulary and exercise quality in those lessons.
- Add broader exercise types in a separate pedagogical pass; this batch retains the currently supported `choice` format.
- Keep assisted translations at `needs_review` pending competent human review.

## Release boundary

Content and report changes only. No deployment is requested or performed.
