# Localization batch 09 — U9-L1: Animals

**Branch:** `content/localization-batch-09`  
**Scope:** `u9-l1` in 12 language files (de, en, es, fr, gl, hi, it, ja, pt, sw, ur, zh).

## Findings and corrections

The source lesson contained material semantic errors, not merely missing metadata. Examples included Japanese phrases such as `犬の猫` for dog, `牛の` for cow and `チャイブ` for pig; Chinese `水牛队` (a team) for buffalo and `鸡肉` (chicken meat) for hen; French `ânes / cul` for donkey; Galician `burro / rabo`; Italian `asino / culo`; Portuguese `boi/boi`; and Urdu spellings/transliterations with incorrect or malformed characters. German also used plural forms where the lesson teaches singular animal names.

The lesson has been rebuilt around twelve stable concepts: animal, dog, cat, cow, ox/bull, buffalo, horse, donkey, goat, sheep, pig and hen/chicken. Vocabulary, dialogue and table entries now use consistent target-language forms. The exercise bank covers all twelve concepts, with four distinct choices and a correct answer for each item.

## Localization and structure

- Static `title`, `objectives` and `explanation` are supplied for all 12 interface languages in every language file.
- Twelve vocabulary concepts, dialogue entries and table rows per language.
- Twelve multiple-choice items per language, with four distinct options and the correct answer included.
- Hindi, Urdu, Japanese and Chinese include romanization/transliteration for answer and option hints.
- All lesson files retain `level_review: needs_review`; no AI-assisted translation is certified as native-reviewed.

## QA performed during authoring

- Rebuilt all 12 JSON documents from a shared concept index to prevent cross-language concept drift.
- Ensured identical concept ordering and twelve rows/items in every locale.
- Ensured four distinct distractor choices per item and that the correct answer is among the choices.
- Preserved Spanish prompts and English/Spanish exercise instructions for compatibility with the current lesson schema.

## Editorial limitations

These corrections are AI-assisted editorial proposals. Hindi, Urdu, Japanese, Chinese, Swahili and regional Portuguese usage still require competent human review. Some animal terms vary by region and by whether the lesson means a species, sex, or farm-animal role. The English label uses “hen” while the Spanish source concept is “gallina”; this distinction should be reviewed against the product's intended usage.

## Outcome

U9-L1 content authoring is complete in the working branch. It is not considered merged, native-certified, or release-ready until automated CI, corpus validation and pull-request review are complete.
