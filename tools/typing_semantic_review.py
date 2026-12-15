"""Build a read-only semantic review queue for authored typing answers."""
from __future__ import annotations

import argparse
import csv
import json
import unicodedata
from pathlib import Path

ACTIVE_LANGUAGES = ("de", "en", "es", "fr", "gl", "hi", "it", "ja", "pt", "ru", "sw", "ur", "zh")


def normalize(value: object) -> str:
    return unicodedata.normalize("NFC", str(value or "")).strip().casefold()


def preferred_terms(rows: list[dict]) -> dict[str, dict]:
    index: dict[str, dict] = {}
    for row in rows:
        concept = row.get("concept")
        current = index.get(concept)
        if current is None or (row.get("review") == "verified" and current.get("review") != "verified"):
            index[concept] = row
    return index


def collect_typing_review(repo_root: Path) -> dict:
    candidates = []
    verified_aliases = []
    totals = {"typing_items": 0, "canonical_matches": 0, "verified_variant_matches": 0, "english_gloss_leak": 0, "english_term_gloss_leak": 0, "english_dialogue_gloss_leak": 0, "dialogue_aligned": 0, "semantic_review": 0, "missing_target_term": 0}
    english_terms_path = repo_root / "data" / "terms.en.json"
    english_rows = json.loads(english_terms_path.read_text(encoding="utf-8"))
    english_by_concept: dict[str, set[str]] = {}
    for row in english_rows:
        if row.get("term"):
            english_by_concept.setdefault(row.get("concept", ""), set()).add(normalize(row["term"]))
    for lang in ACTIVE_LANGUAGES:
        terms_path = repo_root / "data" / f"terms.{lang}.json"
        lessons_path = repo_root / "data" / f"lessons.{lang}.json"
        terms = json.loads(terms_path.read_text(encoding="utf-8"))
        lessons = json.loads(lessons_path.read_text(encoding="utf-8"))
        index = preferred_terms(terms)
        by_concept: dict[str, list[dict]] = {}
        for row in terms:
            by_concept.setdefault(row.get("concept", ""), []).append(row)
        for lesson in lessons:
            english_dialogue_by_concept = {
                row.get("concept", ""): normalize(row.get("en", ""))
                for row in lesson.get("dialogue", [])
                if row.get("en")
            }
            for group in lesson.get("exercises", []):
                if group.get("type") != "typing":
                    continue
                for item in group.get("items", []):
                    totals["typing_items"] += 1
                    concept = item.get("concept", "")
                    canonical_row = index.get(concept)
                    canonical = canonical_row.get("term", "") if canonical_row else ""
                    authored = item.get("answers") or ([item.get("answer", "")] if item.get("answer") else [])
                    if canonical and any(normalize(value) == normalize(canonical) for value in authored):
                        totals["canonical_matches"] += 1
                        continue
                    verified = list(dict.fromkeys(
                        row.get("term", "") for row in by_concept.get(concept, [])
                        if row.get("review") == "verified" and row.get("term")
                    ))
                    matched = [value for value in authored if any(normalize(value) == normalize(alias) for alias in verified)]
                    base = {
                        "language": lang,
                        "lesson_id": lesson.get("id", ""),
                        "concept": concept,
                        "prompt": item.get("prompt", ""),
                        "authored_answer": item.get("answer", ""),
                        "authored_answers": authored,
                        "canonical_term": canonical,
                        "canonical_review": canonical_row.get("review", "") if canonical_row else "missing",
                        "verified_variants": verified,
                    }
                    if matched:
                        totals["verified_variant_matches"] += 1
                        verified_aliases.append({**base, "matched_verified_variants": matched})
                    else:
                        if not canonical:
                            totals["missing_target_term"] += 1
                        english_term_matches = [
                            value for value in authored
                            if normalize(value) in english_by_concept.get(concept, set())
                        ]
                        dialogue_gloss = english_dialogue_by_concept.get(concept, "")
                        english_dialogue_matches = [
                            value for value in authored
                            if dialogue_gloss and normalize(value) == dialogue_gloss
                        ]
                        english_matches = list(dict.fromkeys(english_term_matches + english_dialogue_matches))
                        if lang != "en" and english_matches:
                            totals["english_gloss_leak"] += 1
                            if english_term_matches:
                                totals["english_term_gloss_leak"] += 1
                            else:
                                totals["english_dialogue_gloss_leak"] += 1
                            candidates.append({
                                **base,
                                "diagnosis": "english-gloss-leak",
                                "matched_english_glosses": english_matches,
                                "english_gloss_source": "term-index" if english_term_matches else "lesson-dialogue",
                            })
                        elif lang == "en" and english_dialogue_matches:
                            totals["dialogue_aligned"] += 1
                            candidates.append({
                                **base,
                                "diagnosis": "dialogue-aligned",
                                "matched_english_glosses": english_dialogue_matches,
                                "english_gloss_source": "lesson-dialogue",
                            })
                        else:
                            totals["semantic_review"] += 1
                            candidates.append({**base, "diagnosis": "semantic-review", "matched_english_glosses": []})
    return {
        "schema_version": 1,
        "policy": "read-only; no answer or corpus mutation",
        "summary": totals,
        "verified_variant_matches": verified_aliases,
        "candidates": candidates,
    }


def render_markdown(report: dict) -> str:
    summary = report["summary"]
    lines = [
        "# Typing answer semantic review queue", "",
        "This report is diagnostic only. It never rewrites answers or promotes unreviewed terms.",
        "", "## Summary", "",
        f"- Typing items: {summary['typing_items']}",
        f"- Canonical matches: {summary['canonical_matches']}",
        f"- Authored answers matching verified variants: {summary['verified_variant_matches']}",
        f"- Static answers matching an English gloss for a non-English target: {summary['english_gloss_leak']}",
        f"  - English term-index matches: {summary['english_term_gloss_leak']}",
        f"  - English lesson-dialogue matches: {summary['english_dialogue_gloss_leak']}",
        f"- English answers aligned with their lesson dialogue: {summary['dialogue_aligned']}",
        f"- Remaining semantic review candidates: {summary['semantic_review']}",
        f"- Missing target terms: {summary['missing_target_term']}",
        "", "## Review protocol", "",
        "For each candidate, compare the authored answer with the concept, lesson context, target-language term and verified variants. Accept natural synonyms only after a competent language review. Preserve valid variants and record evidence before changing editorial data.",
        "", "## Candidate sample", "",
        "| Language | Lesson | Diagnosis | Concept | Authored answer | Canonical term | Review state |",
        "|---|---|---|---|---|---|---|",
    ]
    for row in report["candidates"]:
        def cell(value: object) -> str:
            return str(value or "").replace("|", "\\|").replace("\n", " ")
        lines.append(f"| {cell(row['language'])} | {cell(row['lesson_id'])} | {cell(row.get('diagnosis', 'verified-variant'))} | {cell(row['concept'])} | {cell(row['authored_answer'])} | {cell(row['canonical_term'])} | {cell(row['canonical_review'])} |")
    return "\n".join(lines) + "\n"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", nargs="?", default=".")
    parser.add_argument("--format", choices=("json", "markdown", "csv"), default="markdown")
    parser.add_argument("--output")
    args = parser.parse_args(argv)
    report = collect_typing_review(Path(args.repo))
    if args.format == "json":
        rendered = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    elif args.format == "csv":
        import io
        stream = io.StringIO(newline="")
        fields = ["language", "lesson_id", "diagnosis", "concept", "prompt", "authored_answer", "authored_answers", "canonical_term", "canonical_review", "verified_variants", "matched_english_glosses", "english_gloss_source"]
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        for row in report["candidates"]:
            writer.writerow({**row, "authored_answers": json.dumps(row["authored_answers"], ensure_ascii=False), "verified_variants": json.dumps(row["verified_variants"], ensure_ascii=False), "matched_english_glosses": json.dumps(row.get("matched_english_glosses", []), ensure_ascii=False)})
        rendered = stream.getvalue()
    else:
        rendered = render_markdown(report)
    if args.output:
        destination = Path(args.output)
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(rendered, encoding="utf-8", newline="\n")
        print(f"Review queue: {destination}; total={len(report['candidates'])}; English gloss leaks={report['summary']['english_gloss_leak']}; dialogue-aligned English answers={report['summary']['dialogue_aligned']}; semantic review={report['summary']['semantic_review']}; verified variants={report['summary']['verified_variant_matches']}")
    else:
        print(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
