# AI linguistic and pedagogical review

NAIRA LINGUA uses a model-assisted review pipeline for all corpus languages: `de, en, es, fr, gl, hi, it, ja, pt, sw, ur, zh`.

## Review principles

- The Spanish and English concept glosses are semantic pivots, not unquestionable ground truth.
- Sibling-language translations are supporting context, never a majority vote.
- Review vocabulary, register, dialect, grammar, script, transliteration/romanization, IPA when present, lesson meaning, exercise answer keys and distractors, and alphabet facts.
- Japanese: natural expressions, politeness, particles and Hepburn rōmaji.
- Mandarin: simplified-character policy and tone-marked Hanyu Pinyin.
- Hindi: Devanagari and IAST.
- Urdu: Urdu orthography and Roman Urdu; preserve right-to-left script.
- Galician and Portuguese must be distinguished. The reviewer must not accept Portuguese text as Galician merely because it is understandable.
- Never mark model output as native-speaker verified.
- Low confidence or cultural/idiomatic ambiguity must be returned as `uncertain`.

## Run with LM Studio or another OpenAI-compatible endpoint

Start the local model server and load a multilingual instruction model with adequate context. Example for LM Studio:

```bash
export NAIRA_LLM_BASE_URL="http://127.0.0.1:1234/v1"
export NAIRA_LLM_MODEL="your-loaded-multilingual-model"
# Optional; many local servers do not require a key.
export NAIRA_LLM_API_KEY="lm-studio"
python -m tools.ai_content_review . --types terms --langs ja,zh --max-items 100
```

Review all pending vocabulary, lessons and alphabet content:

```bash
python -m tools.ai_content_review . --types concepts,terms,lessons,alphabets
```

Review all vocabulary including already verified rows:

```bash
python -m tools.ai_content_review . --types terms --all
```

The runner uses `/v1/chat/completions`, JSON mode, temperature 0, validates response IDs and fields, records the original input snapshot and resumes by skipping IDs already present in the output file. Lessons and alphabet files are reviewed one at a time to keep context sizes manageable.

Default output: `reports/ai-review/proposals.jsonl`. No corpus file is ever written by this command.

## Proposal lifecycle

1. `correct`: model found no material issue; this is not a native-speaker certificate.
2. `minor_issue`: style, register or small orthographic improvement.
3. `major_issue`: likely semantic mistranslation, incorrect answer, broken grammar or factual error.
4. `uncertain`: evidence is insufficient; do not guess.

Each proposal contains confidence, issue explanations, a complete proposed record (when appropriate), model identifier and immutable input/reference snapshots. Proposed content is never silently copied to the corpus. A separate acceptance workflow must validate the proposal and record the actor, timestamp, original hash and accepted diff.

## Unified JSON content

The regular build now also generates `data/multilingual-content.json`:

- `concepts`: canonical concept IDs and semantic glosses.
- `translations`: every available language term indexed by concept ID and language.
- `lessons`: all lessons grouped by language.
- `alphabets`: writing-system catalogues grouped by language.
- `languages`: language codes represented in the package.

Schema: `schemas/multilingual-content.schema.json`. AI proposal schema: `schemas/ai-review-proposal.schema.json`.

This is an additional unified export; the existing per-language files remain supported for compatibility.
