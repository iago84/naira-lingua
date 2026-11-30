"""Exportable transliteration audit with review queues for linguistic curation.

The audit is diagnostic only: it never rewrites corpus entries or claims
that a machine-generated reading is linguistically correct.
"""
from __future__ import annotations

import argparse
import csv
import json
import unicodedata
from collections import Counter
from pathlib import Path

from . import common

HUMAN_REVIEW_STATES = {"auto_imported", "needs_review"}
BLOCKING_ISSUES = {"missing-reading", "same-as-source", "script-mismatch"}


def _comparison_form(value: str) -> str:
    """Canonical Unicode comparison that preserves tones and diacritics."""
    return unicodedata.normalize("NFC", value).casefold()


CSV_FIELDS = [
    "lang", "row_index", "concept", "term", "translit", "script", "review",
    "issue", "severity", "reviewer", "source", "source_ref", "notes",
]


def audit_rows(rows, lang, script=None, transliteration_mode=None):
    """Return (row_index, row, issue_code) tuples without modifying rows.

    Expectations come from the language descriptor/alphabet, not language
    code lists. Mode "none" deliberately does not require a romanized reading.
    """
    issues = []
    non_latin = bool(script and script != "latin")
    requires_reading = non_latin and transliteration_mode in {"manual", "provider"}
    for index, row in enumerate(rows):
        term = str(row.get("term") or "").strip()
        reading = str(row.get("translit") or "").strip()
        if requires_reading and term and not reading:
            issues.append((index, row, "missing-reading"))
        if non_latin and reading and term and _comparison_form(reading) == _comparison_form(term):
            issues.append((index, row, "same-as-source"))
        if script and row.get("script") != script:
            issues.append((index, row, "script-mismatch"))
        if requires_reading and row.get("review") in HUMAN_REVIEW_STATES:
            issues.append((index, row, "unverified-reading-needs-human-review"))
    return issues

def collect_issues(corpus_dir, langs=None):
    """Collect deterministic issue records for all or selected languages."""
    root = Path(corpus_dir) / "languages"
    if not root.exists():
        raise FileNotFoundError(f"Corpus languages directory not found: {root}")
    selected = set(langs or [])
    records = []
    for folder in sorted(path for path in root.iterdir() if path.is_dir()):
        lang = folder.name
        if selected and lang not in selected:
            continue
        descriptor = common.read_json(folder / "language.json", default={}) or {}
        alphabet = common.read_json(
            Path(corpus_dir) / "alphabets" / f"{lang}.json", default={}
        ) or {}
        script = descriptor.get("script") or alphabet.get("script")
        policy = descriptor.get("transliteration") or {}
        mode = policy.get("mode", "manual")
        for index, row, issue in audit_rows(
            common.read_jsonl(folder / "terms.jsonl"), lang, script, mode
        ):
            records.append({
                "lang": lang,
                "row_index": index,
                "concept": row.get("concept", ""),
                "term": row.get("term", ""),
                "translit": row.get("translit", ""),
                "script": row.get("script", ""),
                "review": row.get("review", ""),
                "issue": issue,
                "severity": "blocking" if issue in BLOCKING_ISSUES else "human-review",
                "reviewer": row.get("reviewer", ""),
                "source": row.get("source", ""),
                "source_ref": row.get("source_ref", ""),
                "notes": row.get("notes", ""),
            })
    if selected:
        found = {record["lang"] for record in records}
        # A selected language with no issues is valid; validate its folder exists.
        missing = selected - {p.name for p in root.iterdir() if p.is_dir()}
        if missing:
            raise ValueError("Unknown corpus language(s): " + ", ".join(sorted(missing)))
    return records


def write_report(records, output_format="text", output=None, show=5):
    """Write JSON/CSV or a concise human-readable report."""
    counts = Counter(record["issue"] for record in records)
    lang_counts = Counter(record["lang"] for record in records)
    if output_format == "json":
        payload = {
            "schema_version": 1,
            "diagnostic_only": True,
            "summary": {"total_issues": len(records), "by_issue": dict(sorted(counts.items())),
                        "by_language": dict(sorted(lang_counts.items()))},
            "records": records,
        }
        rendered = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
    elif output_format == "csv":
        from io import StringIO
        buffer = StringIO(newline="")
        writer = csv.DictWriter(buffer, fieldnames=CSV_FIELDS, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(records)
        rendered = buffer.getvalue()
    else:
        lines = []
        for lang in sorted(lang_counts):
            subset = [record for record in records if record["lang"] == lang]
            lines.append(f"{lang}: {len(subset)} avisos")
            for record in subset[:max(0, show)]:
                lines.append(
                    f"  {record['issue']}: {record['concept']} -> "
                    f"{record['term']!r} / {record['translit']!r}"
                )
        lines.append(f"total: {len(records)} avisos | {dict(sorted(counts.items()))}")
        rendered = "\n".join(lines) + "\n"
    if output:
        destination = Path(output)
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(rendered, encoding="utf-8", newline="\n")
    else:
        print(rendered, end="")
    return counts


def run(corpus_dir, show=5, strict=False, langs=None, output_format="text", output=None):
    records = collect_issues(corpus_dir, langs=langs)
    counts = write_report(records, output_format=output_format, output=output, show=show)
    if output:
        print(f"Informe {output_format.upper()} guardado: {output} ({len(records)} avisos)")
    blocking = sum(counts[issue] for issue in BLOCKING_ISSUES)
    return 1 if strict and blocking else 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", nargs="?", default="corpus")
    parser.add_argument("--show", type=int, default=5, help="Muestras por idioma en salida de texto")
    parser.add_argument("--strict", action="store_true")
    parser.add_argument("--langs", default="", help="Idiomas separados por coma, por ejemplo ja,zh")
    parser.add_argument("--format", choices=("text", "json", "csv"), default="text")
    parser.add_argument("--output", help="Ruta de salida; si se omite, imprime en stdout")
    args = parser.parse_args(argv)
    langs = [value.strip() for value in args.langs.split(",") if value.strip()] or None
    return run(args.corpus, args.show, args.strict, langs, args.format, args.output)


if __name__ == "__main__":
    raise SystemExit(main())
