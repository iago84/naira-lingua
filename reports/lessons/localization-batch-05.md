# Localization batch 05 — U5-L1

- Lesson: U5-L1, The human body / El cuerpo humano.
- Scope completed: static root metadata `title`, `objectives`, and `explanation` in 12 languages.
- Files changed: 12 lesson JSON files, one per language.
- Editorial status: `needs_review`; no language is certified as natively reviewed.
- Preserved: concepts, dialogues, tables, exercise definitions, answers, distractors, identifiers, CEFR estimate and source metadata.

## Important content-quality findings

The existing vocabulary payload has serious semantic corruption and must not be treated as publishable. Examples found in the source files include:

- The English gloss for Spanish `ceja` is `Beef`, and the German gloss is `Rindfleisch`.
- Chinese maps `ceja` to `牛肉` (beef), while the pinyin/gloss pair is also wrong.
- The Chinese entry for `cuerpo` uses `体型` (body shape/build), not the intended general word for the human body.
- Several entries conflate distinct concepts (for example, eye/eyes and eyelid/eyelash) or use unrelated glosses such as `front` for `frente`.
- Existing Japanese, Hindi and Urdu vocabulary/transliteration have not been independently certified in this batch.

These defects are pre-existing in the lesson source and were deliberately not silently rewritten as part of a metadata-only batch. They require a separate concept-by-concept correction with authoritative dictionaries, language-aware checks and native-speaker review. Do not mark U5-L1 as linguistically complete or release-ready.

## Validation boundary

This batch changes lesson metadata only. It does not claim that dialogue, vocabulary tables, exercise prompts/options/answers, transliterations or audio are fully localized or correct. Keep CEFR at `needs_review`.
\n\n## Seguimiento de corrección\n\nLos defectos semánticos descritos en este informe se corrigieron posteriormente en los 12 archivos de U5-L1. La evidencia y el alcance de esa reparación están en `reports/lessons/u5-l1-semantic-correction.md`. La corrección sigue pendiente de revisión lingüística nativa.\n