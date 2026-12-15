# NAIRA LINGUA — Lesson exercise formats

Lesson exercises are stored in the language lesson JSON files. Each exercise group has a \`type\`, a localized \`title\`, and an \`items\` array. Existing records without a type continue to use \`choice\`.

## Supported types

### Multiple choice (\`choice\`)
Each item uses \`prompt\`, \`options\` and \`answer\`. The answer must be one of the options.

\`\`\`json
{
  "type": "choice",
  "title": { "es": "Elige la traducción" },
  "items": [
    {
      "prompt": "Buenos días",
      "options": ["おはようございます", "こんばんは", "さようなら"],
      "answer": "おはようございます"
    }
  ]
}
\`\`\`

### Free text (\`typing\`)
Each item uses \`prompt\` and either \`answer\` or \`answers\` (accepted alternatives). Comparison trims surrounding whitespace, normalizes Unicode to NFC and ignores letter case. It does not apply fuzzy matching or ignore accents.

\`\`\`json
{
  "type": "typing",
  "title": { "es": "Escribe la expresión" },
  "items": [
    {
      "prompt": "Escribe «bonjour»",
      "answer": "bonjour",
      "answers": ["bonjour"]
    }
  ]
}
\`\`\`

### Listening (\`listening\`)
Each item uses \`audioText\` (text spoken by browser speech synthesis), optional \`audioLang\`, \`options\` and \`answer\`. \`instruction\` is the learner-facing instruction. This is device/browser TTS, not a recorded native-speaker audio asset. If browser speech synthesis is unavailable, the UI shows the transcript as an accessible fallback so the question remains answerable.

\`\`\`json
{
  "type": "listening",
  "title": { "es": "Escucha y reconoce" },
  "items": [
    {
      "instruction": "Escucha y elige el significado",
      "audioText": "Bonjour",
      "audioLang": "fr",
      "options": ["Buenos días / hola", "Adiós"],
      "answer": "Buenos días / hola"
    }
  ]
}
\`\`\`

### Matching (\`matching\`)
Each item uses \`pairs\`, an array of \`{ "left": "...", "right": "..." }\`. Optional \`options\` supplies the right-hand choices; otherwise the right-hand values are used.

\`\`\`json
{
  "type": "matching",
  "title": { "es": "Relaciona las expresiones" },
  "items": [
    {
      "pairs": [
        { "left": "Hola", "right": "Bonjour" },
        { "left": "Adiós", "right": "Au revoir" }
      ]
    }
  ]
}
\`\`\`

### Ordering (\`ordering\`)
Each item uses \`tokens\` and an \`answer\` array containing the exact correct token sequence. \`order\` is accepted as a compatibility alias for \`answer\`.

\`\`\`json
{
  "type": "ordering",
  "title": { "es": "Ordena la frase" },
  "items": [
    {
      "tokens": ["です", "学生", "私は"],
      "answer": ["私は", "学生", "です"]
    }
  ]
}
\`\`\`

## Authoring and quality rules

- Keep the exercise prompt in the intended learner/source language and answers in the lesson target language where appropriate.
- Generator UI labels are localized independently from lesson content; they must never be copied from Spanish as a silent fallback.
- Exercise generators may only use content explicitly present under the lesson's target-language key. If that field or table column is missing, skip the generated item instead of substituting Spanish.
- A localized instruction does not change exercise direction. In particular, prompts such as “Translate into English” retain their existing English-answer contract until the exercise-direction model is deliberately revised.
- Every item must have one unambiguous answer. Avoid duplicate distractors and ambiguous translations.
- For \`typing\`, list only orthographic variants that are genuinely accepted.
- For Japanese, Chinese, Hindi and Urdu, decide explicitly whether the answer requires native script, transliteration, or either; do not silently accept romanization as equivalent.
- Listening exercises must specify the correct BCP-47-compatible language code in \`audioLang\` when it differs from the lesson language.
- Do not use browser TTS as evidence that pronunciation has been validated by a native speaker.
- Existing lesson progress is keyed by lesson ID and language pair. If an exercise is rewritten after a learner has answered it, increment/change the lesson ID or introduce a progress-version field before release to avoid restoring stale answers.
- New content must pass corpus validation and linguistic review. The exercise engine does not certify the correctness of lesson translations.
