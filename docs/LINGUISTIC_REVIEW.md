# Linguistic review queue

## Purpose

The transliteration audit is a diagnostic queue, not a pronunciation certification system. A flagged row is not automatically wrong. In particular, `auto_imported` and `needs_review` mean that a human has not verified the reading yet.

The export command is read-only. It never rewrites `corpus/languages/*/terms.jsonl`, replaces a verified reading, or changes review state.

## Export the review queue

Run from the repository root:

```bash
# Full corpus, CSV for LibreOffice / Excel
python -m tools.translit_audit corpus --format csv --output reports/transliteration-review.csv

# Full corpus, structured JSON for scripts and dashboards
python -m tools.translit_audit corpus --format json --output reports/transliteration-review.json

# Focus the first review batch on Japanese and Mandarin
python -m tools.translit_audit corpus --langs ja,zh --format csv --output reports/transliteration-review-ja-zh.csv

# Print more examples per language without writing a file
python -m tools.translit_audit corpus --langs ja,zh --show 30
```

The CSV contains the language, zero-based row index in that language's `terms.jsonl`, concept ID, source term, reading, script, review state, issue, severity and source metadata. The row index is a navigation aid for the exact corpus snapshot used to create the report; regenerate the report after any corpus change.

JSON contains the same records plus a summary and `schema_version`. Both formats are UTF-8 and preserve native scripts and diacritics.

## Issue categories

| Issue | Meaning | Action |
|---|---|---|
| `missing-reading` | A non-Latin term has no romanized reading | Add a conventional reading, then obtain human review |
| `same-as-source` | Reading duplicates the source script | Check whether this is a genuine transliteration omission |
| `script-mismatch` | Corpus script metadata differs from the expected script | Verify metadata; do not alter the term just to silence the warning |
| `unverified-reading-needs-human-review` | Reading is machine-imported or pending | Review against a trusted dictionary / native speaker |

`blocking` is reserved for missing, identical or mismatched data. `human-review` is a curation reminder, not proof of an error.

## Review protocol

1. Work from a freshly generated export and keep its source commit recorded.
2. Review one language and a manageable batch at a time. Start with Japanese, then Mandarin.
3. Check the original script, reading convention, context and part of speech. For Japanese, check particles, long vowels and kanji readings. For Mandarin, check lexical tones and context; tone sandhi belongs to spoken realization and should not be improvised as a spelling change.
4. Verify against a reputable dictionary and, for uncertain or high-impact entries, a native speaker.
5. Change only the reviewed corpus row. Preserve its concept ID, source, license and unrelated metadata.
6. Set `review: "verified"` and record the reviewer according to the corpus contribution policy only after the reading is actually checked. Never promote a machine-generated reading merely to clear the queue.
7. Re-run validators, audit, build and tests. Regenerate the export after edits.

## Safety and scope

- Do not bulk-apply pykakasi or pypinyin output over verified readings.
- Do not treat all pending records as incorrect.
- Do not conflate Urdu written in an Arabic-derived script with Arabic.
- The current export is a review queue; it does not contain audio recordings or guarantee TTS accuracy.
- A future reviewer UI should propose diffs and require explicit human approval before writing corpus data.
