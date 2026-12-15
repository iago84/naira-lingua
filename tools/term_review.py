"""Create a read-only review queue for unverified target-language terms.

The report links each target term to the verified Spanish concept anchor.
It never edits corpus data or promotes review states.
"""
from __future__ import annotations

import argparse
import csv
import json
from collections import Counter
from pathlib import Path

ACTIVE_LANGUAGES = ("de", "en", "es", "fr", "gl", "hi", "it", "ja", "pt", "ru", "sw", "ur", "zh")
FIELDS = (
    "language", "concept", "source_es_term", "target_term", "review",
    "source", "source_ref", "script", "translit", "reviewer", "notes",
)


def collect_term_review(repo_root: Path, languages: tuple[str, ...] = ACTIVE_LANGUAGES) -> dict:
    unknown = set(languages) - set(ACTIVE_LANGUAGES)
    if unknown:
        raise ValueError(f"Unknown active language(s): {', '.join(sorted(unknown))}")
    data = repo_root / "data"
    spanish_rows = json.loads((data / "terms.es.json").read_text(encoding="utf-8"))
    spanish = {row.get("concept"): row for row in spanish_rows}
    records = []
    by_language = {}
    by_review = Counter()
    for lang in languages:
        rows = json.loads((data / f"terms.{lang}.json").read_text(encoding="utf-8"))
        counts = Counter()
        for row in rows:
            state = row.get("review") or "missing"
            counts[state] += 1
            if state == "verified":
                continue
            anchor = spanish.get(row.get("concept"), {})
            records.append({
                "language": lang,
                "concept": row.get("concept", ""),
                "source_es_term": anchor.get("term", ""),
                "target_term": row.get("term", ""),
                "review": state,
                "source": row.get("source", ""),
                "source_ref": row.get("source_ref", ""),
                "script": row.get("script", ""),
                "translit": row.get("translit", ""),
                "reviewer": row.get("reviewer", ""),
                "notes": row.get("notes", ""),
            })
            by_review[state] += 1
        by_language[lang] = {
            "total": len(rows),
            "verified": counts.get("verified", 0),
            "auto_imported": counts.get("auto_imported", 0),
            "needs_review": counts.get("needs_review", 0),
            "missing_state": counts.get("missing", 0),
        }
    return {
        "schema_version": 1,
        "policy": "read-only; no term or review-state mutation",
        "summary": {
            "active_languages": len(languages),
            "total_terms": sum(item["total"] for item in by_language.values()),
            "verified_terms": sum(item["verified"] for item in by_language.values()),
            "unverified_terms": len(records),
            "by_review": dict(sorted(by_review.items())),
            "by_language": by_language,
        },
        "records": records,
    }


def render_markdown(report: dict) -> str:
    summary = report["summary"]
    lines = [
        "# Unverified term review queue", "",
        "Read-only report. Do not promote terms to verified without competent linguistic review.",
        "", "## Summary", "",
        f"- Active languages: {summary['active_languages']}",
        f"- Total terms: {summary['total_terms']}",
        f"- Verified terms: {summary['verified_terms']}",
        f"- Terms requiring review: {summary['unverified_terms']}",
        *([f"- Records in this export: {summary['records_exported']} of {summary['records_available']} (offset {summary['record_offset']})"] if "records_exported" in summary else []),
        "", "## By language", "",
        "| Language | Total | Verified | Auto-imported | Needs review |",
        "|---|---:|---:|---:|---:|",
    ]
    for lang, row in summary["by_language"].items():
        lines.append(f"| {lang} | {row['total']} | {row['verified']} | {row['auto_imported']} | {row['needs_review']} |")
    lines += ["", "## Review guidance", "",
              "Use the Spanish concept anchor only as a semantic reference, not as proof that the target translation is correct. Check context, part of speech, register, regional usage, script and reading. Preserve the existing term and evidence until the reviewer approves a change."]
    return "\n".join(lines) + "\n"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", nargs="?", default=".")
    parser.add_argument("--format", choices=("json", "csv", "markdown"), default="markdown")
    parser.add_argument("--output")
    parser.add_argument("--languages", help="Comma-separated active language codes; defaults to all active languages.")
    parser.add_argument("--limit", type=int, help="Maximum number of review records to export.")
    parser.add_argument("--offset", type=int, default=0, help="Zero-based offset into the selected review queue.")
    args = parser.parse_args(argv)
    if args.offset < 0 or (args.limit is not None and args.limit < 1):
        parser.error("--offset must be non-negative and --limit must be positive.")
    selected = tuple(dict.fromkeys(part.strip() for part in args.languages.split(",") if part.strip())) if args.languages else ACTIVE_LANGUAGES
    unknown = set(selected) - set(ACTIVE_LANGUAGES)
    if unknown:
        parser.error(f"Unknown active language(s): {', '.join(sorted(unknown))}")
    report = collect_term_review(Path(args.repo), selected)
    available = len(report["records"])
    report["summary"]["records_available"] = available
    report["summary"]["record_offset"] = args.offset
    report["records"] = report["records"][args.offset:args.offset + args.limit if args.limit is not None else None]
    report["summary"]["records_exported"] = len(report["records"])
    if args.format == "json":
        rendered = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    elif args.format == "csv":
        import io
        stream = io.StringIO(newline="")
        writer = csv.DictWriter(stream, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(report["records"])
        rendered = stream.getvalue()
    else:
        rendered = render_markdown(report)
    if args.output:
        destination = Path(args.output)
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(rendered, encoding="utf-8", newline="\n")
        print(f"Term review queue: {destination}; unverified={report['summary']['unverified_terms']}; exported={len(report['records'])}")
    else:
        print(rendered, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
