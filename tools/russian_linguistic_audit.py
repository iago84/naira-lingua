"""Read-only coverage audit for Russian pronunciation and morphology metadata.

The audit never guesses stress, IPA or grammatical features. It reports gaps in
editorial metadata so they can be filled from licensed dictionaries and reviewed.
"""
from __future__ import annotations

import argparse
import json
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TERMS_PATH = ROOT / "corpus" / "languages" / "ru" / "terms.jsonl"


def _without_stress(value: str) -> str:
    decomposed = unicodedata.normalize("NFD", value)
    return unicodedata.normalize(
        "NFC", "".join(char for char in decomposed if char != "\u0301")
    )


def audit_terms(rows: list[dict]) -> dict:
    entries = []
    counts = {
        "terms": len(rows),
        "with_stress": 0,
        "with_ipa": 0,
        "ipa_source_backed": 0,
        "ipa_provisional": 0,
        "with_pos": 0,
        "nouns_with_gender": 0,
        "needs_review": 0,
    }

    for row in rows:
        term = row.get("term", "")
        stress_marked = row.get("stress_marked")
        pos = row.get("pos")
        gender = row.get("gender")
        missing = []

        if isinstance(stress_marked, str) and stress_marked.strip():
            stress_type = row.get("stress_type")
            normalized = unicodedata.normalize("NFD", stress_marked)
            has_acute = "\u0301" in normalized
            implicit_valid = (
                stress_type == "monosyllabic" and len([
                    char for char in term.lower() if char in "аеёиоуыэюя"
                ]) == 1
            ) or (
                stress_type == "ё_implicit" and ("ё" in term.lower())
            )
            if not has_acute and not implicit_valid:
                missing.append("stress_mark_missing_accent")
            elif _without_stress(stress_marked) != _without_stress(term):
                missing.append("stress_marked_mismatch")
            elif not row.get("stress_source_ref"):
                missing.append("stress_source_ref")
            else:
                counts["with_stress"] += 1
        else:
            missing.append("stress_marked")

        if row.get("ipa"):
            counts["with_ipa"] += 1
            if row.get("ipa_source_ref"):
                counts["ipa_source_backed"] += 1
            else:
                counts["ipa_provisional"] += 1
                missing.append("ipa_source_ref")
        else:
            missing.append("ipa")

        if pos:
            counts["with_pos"] += 1
        else:
            missing.append("pos")

        if str(pos).lower() in {"noun", "sustantivo"}:
            if gender:
                counts["nouns_with_gender"] += 1
            else:
                missing.append("gender")

        if row.get("review") == "needs_review":
            counts["needs_review"] += 1

        if missing:
            entries.append({
                "concept": row.get("concept"),
                "term": term,
                "missing": missing,
                "review": row.get("review"),
            })

    counts["without_stress"] = counts["terms"] - counts["with_stress"]
    counts["without_ipa"] = counts["terms"] - counts["with_ipa"]
    counts["without_source_backed_ipa"] = counts["terms"] - counts["ipa_source_backed"]
    counts["without_pos"] = counts["terms"] - counts["with_pos"]
    return {"summary": counts, "gaps": entries}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--terms", type=Path, default=TERMS_PATH)
    parser.add_argument("--output", type=Path, help="Optional JSON report path")
    args = parser.parse_args()

    rows = []
    with args.terms.open(encoding="utf-8") as handle:
        rows = [json.loads(line) for line in handle if line.strip()]
    report = audit_terms(rows)
    rendered = json.dumps(report, ensure_ascii=False, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered + "\n", encoding="utf-8")
    print(json.dumps(report["summary"], ensure_ascii=False, indent=2))
    if args.output:
        print(f"Informe detallado: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
