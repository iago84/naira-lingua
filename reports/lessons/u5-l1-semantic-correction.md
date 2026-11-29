# U5-L1 — Semantic vocabulary correction

**Scope:** repair of the pre-existing semantic corruption in the human-body lesson across all 12 language editions.

## Corrections applied

- Replaced the erroneous English gloss `Beef` for `ceja` with `eyebrow`; corrected the corresponding German, French, Galician, Italian, Portuguese, Chinese and other language values.
- Corrected the concept glosses `front` → `forehead`, `face / side` → `face`, `eyelid / tab` → `eyelid / eyelash`, and the malformed hair gloss.
- Replaced mistranslations and unnatural forms in the local vocabulary, including the Japanese, Chinese, Hindi, Urdu and Swahili entries.
- Standardized Japanese kana/kanji vocabulary and romanization, Mandarin simplified characters and pinyin, Hindi Devanagari and transliteration, and Urdu script and transliteration.
- Rebuilt each language's vocabulary table from the corrected 12-concept list.
- Rebuilt the authored multiple-choice exercise to cover all 12 concepts, with four options per item and matching transliteration hints where applicable.

## Validation performed

For each of the 12 language JSON files:
- JSON parsed successfully.
- 12 dialogue records, 12 vocabulary rows and 12 exercise items.
- 12 unique concept IDs in the exercise.
- Dialogue, table and exercise answers agree.
- Every correct answer is present in its option list.
- The known `Beef` / `牛肉` corruption no longer occurs.

## Editorial limitations

This is an AI-assisted semantic correction, not native-speaker certification. Keep the lesson and its CEFR estimate in `needs_review`. In particular, Japanese, Mandarin, Hindi, Urdu and Swahili should receive competent language review before the lesson is marked `verified`. The combined concept `eyelid / eyelash` remains a paired vocabulary item rather than two separately taught concepts.

## Source note

The Japanese Ministry of Health, Labour and Welfare multilingual anatomical vocabulary list provides a cross-check for Japanese, Chinese, English, Portuguese and Spanish terms, including hair, eyebrow, forehead, ear, face, eye, nose and mouth. See https://www.mhlw.go.jp/content/10800000/001381289.pdf.
