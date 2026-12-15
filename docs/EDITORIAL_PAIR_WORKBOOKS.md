# NAIRA-LINGUA Editorial Pair Workbooks

## Purpose

This tool creates a human-review package for every directed language pair.
It reads the canonical corpus and never modifies it. The target-language lesson
pack supplies the exercise definitions; matching source-language lesson files
are used for source-side metadata. Terms are aligned by stable concept IDs.

## Export

Install the workbook dependency:

```bash
python -m pip install openpyxl
```

Export one directed pair:

```bash
python -m tools.editorial_export . --source es --target zh --format both --output reports/editorial
```

Export all directed pairs among active language packs:

```bash
python -m tools.editorial_export . --all --format both --output reports/editorial
```

Formats:
- `xlsx`: one workbook per pair, with a summary and dedicated review sheets.
- `csv`: one UTF-8-with-BOM CSV per populated sheet and pair.
- `both`: both representations.

Generated files are review artifacts, not canonical content. Keep large exports
out of the web root and publish them as CI artifacts or release attachments.

## Workbook sheets

`00_RESUMEN`, `LECCIONES`, `VOCABULARIO`, `FLASHCARDS`, `QUIZ`,
`DIALOGOS`, `LISTENING`, `MATCHING`, `ORDERING`, `WRITING`, `OTROS` (unknown or future exercise types),
`ISSUES`, and `REVIEW`. The exporter includes the section sheets even when
they are empty, so the review template remains consistent across pairs.

## Editorial statuses

Use `PENDING`, `IN_REVIEW`, `ISSUE_FOUND`, `CORRECTED`, `VERIFIED`,
and `APPROVED`. A correction is not approved merely because a reviewer typed
it into the workbook. Review decisions must be reconciled into the canonical
corpus through a separate, explicit change and the normal validation/PR flow.

## Structural checks versus linguistic review

The `ISSUES` sheet detects only objective structural conditions, such as a
missing homologous lesson, concept-set drift, missing prompt/concept, or a
choice answer absent from its options. These checks do not determine whether
a translation is natural, idiomatic, culturally appropriate, or pedagogically
well-phrased. Those require a competent human review.

## Data safety

- Original exercises are never deleted or rewritten.
- Exports preserve lesson IDs, concept IDs, exercise types and answer fields.
- JSON/list values are serialized as JSON strings in CSV/XLSX cells.
- Source/target direction is explicit: ES→ZH and ZH→ES are separate packages.
- XLSX is the multi-sheet review format; CSV is the interoperable flat format.


## Import approved corrections

The `REVIEW` sheet includes `target_field`. After editing the review sheet,
export that sheet as CSV and mark only fully checked rows as `APPROVED`.
The importer defaults to dry-run:

```bash
python -m tools.editorial_import . --input reviewed-ES-ZH.csv
```

Inspect `reports/editorial/import-preview.json`. To apply the approved rows:

```bash
python -m tools.editorial_import . --input reviewed-ES-ZH.csv --apply
```

Before writing, the importer creates byte-for-byte backups under
`reports/editorial/backups/`. It refuses the entire apply operation if any
APPROVED row is invalid. Non-approved rows are ignored. Only a narrow field
allowlist is supported; unsupported fields are rejected rather than guessed.
Run `python -m tools.check_all .` and the test suite after applying changes,
then commit through a normal review PR.
