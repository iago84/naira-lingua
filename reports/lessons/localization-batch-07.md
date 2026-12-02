# NAIRA LINGUA — Localization batch 07: U7-L1

**Scope:** `u7-l1` across 12 course languages.  
**Topic:** Home, rooms and basic building features.  
**Editorial status:** `needs_review` in every language; AI-assisted localization is not native-speaker certification.

## Audit findings

The source lesson contained 12 concepts, but the authored multiple-choice exercise covered only the first 8. Four concepts (toilet/sink, balcony, roof/rooftop and wall) were absent from practice.

The existing localization also contained semantic and language-contamination defects, including:
- Galician and Portuguese strings mixed with English (for example, English “Home” and “Rooftop”).
- French “Accueil” used where “maison”/“foyer” was intended, and duplicated “toit / toit”.
- Swahili “ghala” (warehouse) used for apartment.
- German “Toilette/Sink” mixing German and English, and “Dach/Dach” duplicating the same word.
- Italian “Home” retained in the translation and “tetto / tetti” confusing roof with plural roofs.
- Japanese and Chinese duplicate or noisy labels, including explanatory metadata accidentally embedded in the Chinese home translation.
- Urdu spellings/transliterations and Hindi lexical choices needing normalization.

The lesson metadata was only present in English and Spanish before this batch.

## Changes

For each of the 12 language files:
- Localized `title`, `objectives` and `explanation` in all 12 languages.
- Rebuilt the 12 dialogue records with aligned Spanish, English and target-language equivalents.
- Rebuilt the vocabulary table with 12 rows and language-appropriate columns.
- Expanded the authored `choice` exercise from 8 to 12 items, covering every concept.
- Ensured each item has four distinct options and that the correct answer is one of them.
- Added/normalized romanization support for Hindi, Urdu, Japanese and Chinese exercise choices.
- Preserved the 12 concept IDs and the provisional A1 level.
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
| Editorial state | `needs_review` |

A structural inspection of all 12 branch files found no missing metadata, dialogue records, table rows or exercise answers.

## Review still required

Native or otherwise competent linguistic review remains necessary, especially for Japanese, Chinese, Hindi, Urdu and Swahili. Portuguese regional vocabulary should also be checked for the intended locale. The current transliterations are editorial aids, not certified phonetic transcriptions.

## Release boundary

This batch changes static corpus content and documentation only. It does not use runtime translation or an external LLM, does not alter production deployment settings, and does not authorize a manual deployment.
