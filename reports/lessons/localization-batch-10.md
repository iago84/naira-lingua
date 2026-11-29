# Localization batch 10 — U10-L1: City and places

**Branch:** `content/localization-batch-10`  
**Scope:** `u10-l1` across de, en, es, fr, gl, hi, it, ja, pt, sw, ur and zh.

## Editorial findings

The previous lesson had incomplete metadata (only English and Spanish), only eight exercise items despite twelve vocabulary concepts, and serious false-friend/semantic errors. Examples: German `Kapital` for a city capital and `Quadrat` for a town square; French `capitaux`, `Croix` and `carré`; Galician `Alley` and `Interseccional`; Italian `Paese` used ambiguously for country and `quadrato` for square; Portuguese `quadrado`; Japanese loanword noise such as `カントリー`, `資本金`, `セイア`; Urdu malformed spellings such as `گاںو`, `راجی`, `سڈک`; and Chinese `资本` (financial capital) and `平方圆`.

## Corrections

- Rebuilt the shared concept set around city, village/town, country, state/province, capital city, area, street/road, alley, intersection, bridge, square/plaza and market.
- Replaced inaccurate target-language entries in all twelve locales.
- Completed static `title`, `objectives` and `explanation` in all twelve interface languages in every locale file.
- Expanded the choice exercise to all twelve concepts, each with four distinct choices and a correct answer.
- Added/normalized romanization for Hindi, Japanese, Urdu and Chinese.
- Aligned dialogue, vocabulary tables and exercises to the same concept order.

## QA

- Twelve locale JSON files parsed during editing.
- Twelve concepts, dialogue entries, table rows and choice items in every locale.
- Twelve metadata keys for title, objectives and explanation in every file.
- Table row widths match their declared columns.
- Every choice has four distinct options and contains its correct answer.
- `level_review` remains `needs_review`; no translation is represented as native-certified.

## Review caveat

AI-assisted editorial work is not native certification. Japanese, Chinese, Hindi, Urdu, Swahili and regional Portuguese should receive competent human review. Some administrative terms (for example state/province) vary by country, and the intended sense of “square” is an urban public plaza rather than a geometric square.

## Outcome

U10-L1 is ready for automated CI and pull-request review. It is not marked production-ready or native-certified.
