# NAIRA LINGUA — Localization batch 16: U16-L1

**Scope:** `u16-l1` across 12 locales (de, en, es, fr, gl, hi, it, ja, pt, sw, ur, zh).  
**Topic:** transport and travel.  
**Editorial status:** `needs_review`; AI-assisted localization is not native-speaker certification.

## Audit findings

The existing lesson had only eight exercise items for twelve concepts and several poor or incorrect target-language forms. Examples included German `Busbus`, `Reise/Reise` and `Schiff/Schiff`; Japanese `旅行案内` for travel, duplicated `車/車`, `バスバス` and punctuation artifacts; and Chinese `旅费` (travel expenses) for travel. The lesson also used inconsistent or overly literal labels for aircraft, boat, subway and journey.

## Changes

- Localized `title`, two distinct `objectives` and `explanation` in all 12 languages.
- Rebuilt all 12 dialogue target-language values against the stable concept IDs.
- Rebuilt the vocabulary table with 12 aligned rows in every locale.
- Expanded the choice exercise from 8 to 12 items, covering every concept.
- Each exercise item has four distinct choices and includes its correct answer.
- Added/normalized romanization aids for Hindi, Urdu, Japanese and Chinese, including answer and option hints.
- Preserved concept IDs, provisional level and `level_review: needs_review`.
- Kept the content static; no runtime translation, external translation service or model call is introduced.

## Validation boundary

The authoring transformation was applied to all 12 locale files. Repository CI and the corpus validators must pass on the PR head before integration. This report does not claim native-speaker verification or release readiness.

## Remaining work

- Continue with U17-L1 through U20-L1 (48 locale files).
- Audit and correct existing vocabulary and exercise quality in those lessons; do not assume metadata completion alone is sufficient.
- Add broader exercise types in a separate pedagogical pass; this batch retains the currently supported `choice` format.
- Keep all assisted translations at `needs_review` pending competent human review.

## Release boundary

Content and report changes only. No manual deployment is requested or performed.
