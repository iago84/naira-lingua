# Russian pronunciation and morphology QA

**Status:** implementation phase in progress; the Russian pack remains `draft`.

## Objective

Improve the 240-entry Russian corpus without manufacturing linguistic data.
The editorial source remains `corpus/languages/ru/terms.jsonl`; generated
`data/terms.ru.json` is a build artifact and must not be edited directly.

## Metadata contract

The current term records already contain `pos`, `gender` and `ipa`.
This phase introduces two optional editorial fields:

- `stress_marked`: the complete Russian headword/phrase with combining acute
  accent U+0301 after each explicitly marked stressed vowel (for example
  `молоко́`). Preserve the unaccented display form in `term`.
- `stress_source_ref`: one or more source IDs from `corpus/sources.json`
  that support the stress annotation.

Do not infer stress from spelling, transliteration or an automatic predictor.
Homographs and context-dependent stress require lexical or contextual review.
For multiword expressions, mark only the words whose stress is supported.
IPA must remain null until a source-backed transcription has been checked.
Do not derive IPA mechanically from stress marks and call it verified.

Morphology uses the existing fields first:

- `pos`: controlled part-of-speech value.
- `gender`: `masculine`, `feminine` or `neuter` for nouns where applicable.
- Future extensions may include animacy, aspect, transitivity and inflection
  paradigms, but must be versioned and documented before bulk import.

## Source strategy and licensing

1. **OpenRussian dictionary dump** is a useful candidate for headwords,
   translations, declensions and lexical metadata. Its published data is
   CC BY-SA; attribution is required and redistributed derivatives must retain
   a compatible ShareAlike licence. The project warns that data can contain
   artefacts, so it is a cross-reference, not an unquestioned authority.
2. **Wiktionary-derived stress tables** can supply a candidate stress position.
   They are CC BY-SA 4.0 derivatives and explicitly warn about homographs,
   incomplete coverage and lack of end-to-end proofreading. Use only as a
   candidate annotation, preserving attribution and review state.
3. **OpenCorpora** can support morphological cross-checks. Its corpus and
   dictionary resources have their own CC BY-SA terms; record the exact
   resource and version before importing any derived data.
4. Existing UN, university and Cambridge references remain the pedagogical
   and phonetic references already recorded in `corpus/sources.json`.

Before importing any external dataset, record its exact download URL, retrieval
date, version/commit, licence, attribution text and transformation steps.
Do not combine datasets with incompatible licences without a documented review.

## Audit command

Run:

```bash
python -m tools.russian_linguistic_audit
python -m tools.russian_linguistic_audit --output reports/ru-linguistic-audit.json
```

The report is read-only. It counts missing stress, IPA and part-of-speech
metadata, and flags missing gender only when a record is already classified as
a noun. It does not change terms, add accents, or claim linguistic correctness.

## Acceptance gates

- Every imported stress mark has a source reference and passes exact-form
  consistency checks.
- Every noun has a reviewed gender value; non-nouns are not assigned noun
  gender.
- IPA is independently source-backed; unsupported entries remain null.
- Inflection paradigms are checked for case, number, gender and animacy where
  relevant; verbs are checked for aspect and conjugation.
- Flashcards and lesson exercises resolve to the same canonical concept and
  Russian headword.
- All changes retain `needs_review` until competent independent review.
- The language pack remains `draft` until all release criteria are met.
