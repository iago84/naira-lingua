# NAIRA LINGUA — Localization batch 08: U8-L1

**Scope:** `u8-l1` across 12 course languages.  
**Actual topic:** time, clock/time units and times of day.  
**Level:** provisional A1.  
**Editorial status:** `needs_review` in every language; AI-assisted localization is not native-speaker certification.

## Audit findings

The original title and learning objectives described a calendar lesson (days, months and seasons), but the actual 12 concept IDs and vocabulary covered time, clock, minute, second, hour/duration, morning, noon/afternoon, evening, night, midnight, day and today. This mismatch was corrected by aligning all 12 localized titles, objectives and explanations with the actual lesson content.

The original exercise had only 8 items for 12 concepts. Four concepts had no practice. Translation defects included:
- German `zweite (Zeit)` used for a time-unit second instead of `Sekunde`.
- French `deuxième (temps)` used instead of `seconde`.
- Galician `mañá` used for morning, although it can mean tomorrow; duplicated `Hoxe hoxe`; inconsistent capitalisation.
- Italian `seconda (tempo)` confused an ordinal with the unit `secondo`.
- Portuguese `segunda (hora)` was incorrect for a second; `meio- dia` had a broken space.
- Swahili `kesho` (tomorrow) was used for morning; `makundi usiku` was incorrect for midnight; `wa pili` was used for second.
- Urdu included malformed spellings, embedded Spanish explanations in some entries and inaccurate transliterations.
- Chinese used `第二次` (second time/second occurrence) instead of `秒`, `日数` (number of days) instead of day, and duplicated/noisy evening/night strings.
- Japanese contained unrelated or mistranslated labels such as `ツイート`, `夜行` and `日頃から`.

## Changes

For each of the 12 language files:
- Localized `title`, two distinct `objectives` and `explanation` in all 12 languages.
- Rebuilt 12 dialogue entries with aligned Spanish, English and target-language equivalents.
- Rebuilt the vocabulary table with 12 rows and explicit target-language columns.
- Expanded the authored `choice` exercise from 8 to 12 items, covering every concept.
- Ensured each item has four distinct options and the correct answer is included.
- Added/normalized romanization aids for Hindi, Urdu, Japanese and Chinese in dialogue and exercise options.
- Preserved concept IDs and provisional A1 level.
- Kept `level_review=needs_review`; no language is marked as natively verified.

## Validation performed on the branch

| Check | Result |
|---|---:|
| Language files | 12/12 |
| Concept IDs per file | 12 |
| Dialogue records per file | 12 |
| Vocabulary rows per file | 12 |
| Choice items per file | 12 |
| Options per item | 4 distinct |
| Correct answer included | 12/12 per file |
| Metadata locales | 12/12 |
| Distinct learning objectives per locale | 2 |
| Editorial state | `needs_review` |

Structural checks cover all 144 authored exercise items and their links to the concept IDs, dialogue and table. The CI pipeline remains the final repository-level validation gate.

## Review still required

Native or otherwise competent linguistic review remains necessary, especially for Japanese, Chinese, Hindi, Urdu and Swahili. Portuguese regional vocabulary should be checked for the intended locale. The current transliterations are learning aids, not certified phonetic transcriptions. Confirm the use of `mañana` in Spanish and `mañá` in Galician against the intended learner-facing context.

## Release boundary

This batch changes static corpus content and documentation only. It does not use runtime translation or an external LLM, does not alter production deployment settings, and does not authorize a manual deployment.
