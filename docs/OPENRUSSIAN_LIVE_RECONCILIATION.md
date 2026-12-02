# Live OpenRussian reconciliation

**Status:** tooling prepared; live snapshot and lexical decisions still pending.
The Russian pack remains \`draft\`.

## Purpose

Replace the historical CSV backup as the current cross-reference with a
reproducible, read-only snapshot of OpenRussian's public TogetherDB export.
The script does not modify \`corpus/languages/ru/terms.jsonl\`, translations,
stress annotations, gender or paradigms. It creates a source snapshot and a
candidate report for editorial review.

## Run

From the repository root with Python 3.12+ (standard library only):

\`\`\`bash
python -m tools.openrussian_live_reconcile
\`\`\`

Optional paths:

\`\`\`bash
python -m tools.openrussian_live_reconcile \\
  --terms corpus/languages/ru/terms.jsonl \\
  --output-dir reports/openrussian-live
\`\`\`

The script discovers the current table list, exports the six required tables
(\`words\`, \`translations\`, \`words_forms\`, \`nouns\`, \`verbs\`, \`adjectives\`),
stores their CSV bytes and SHA-256 hashes, and emits:

- \`source-manifest.json\`: UTC retrieval time, source, licence, attribution,
  table filenames, byte counts and SHA-256 checksums.
- \`reconciliation.json\`: exact headword matches, homographic ambiguity,
  inflected-form candidates, POS compatibility and manual-review actions.

The TogetherDB export API is undocumented and may change. The script fails
closed if required tables or export keys are absent. It does not silently fall
back to the historical CSV backup.

## Matching policy

1. Exact normalized headword matches are candidates, not automatic approvals.
2. Multiple exact entries remain ambiguous and must be disambiguated by POS,
   meaning and usage.
3. Inflected-form matches are reported separately from lemma matches.
4. POS mismatches are flagged; they are not silently accepted.
5. No fuzzy spelling, machine translation, inferred gender, stress or IPA is
   imported.
6. No candidate changes the corpus until it has been checked against the
   concept's Spanish meaning and teaching context.

## Source and licence

OpenRussian publishes its full dictionary data, including words, translations
and declensions, with nightly exports through TogetherDB. Its data page states
that the data is licensed under CC BY-SA and requires attribution; modifications
must remain available under the same licence.

- Source: https://en.openrussian.org/dictionary-data
- Attribution: OpenRussian.org and contributors to its public dictionary data
- Licence: CC BY-SA 4.0 (recorded here as the current upstream data-page licence)
- Retrieval details and per-table checksums: generated \`source-manifest.json\`

The historical \`Badestrand/russian-dictionary\` CSV backup remains documented
as an earlier source only. It must not be presented as the live dataset.

## Next editorial pass

After a successful run, review the output in this order:

1. All 46 previously unmatched terms, including multiword phrases and
   inflected plurals.
2. The two duplicate-POS candidates (\`ужин\`, \`лист\`) by lexical sense.
3. The 12 missing noun genders.
4. Existing 131 imported genders and all 177 paradigms.
5. Translation sense and context.

Only after the live snapshot is available and reviewed should a separate
corpus-import change be proposed. All imported material remains
\`needs_review\`; no automatic verification or publication is permitted.
