"""Download a reproducible OpenRussian/TogetherDB snapshot and reconcile RU terms.

This command is deliberately read-only with respect to the NAIRA-LINGUA corpus.
It downloads current public CSV exports, records provenance/checksums, and writes
a review report. It never imports candidate data into the teaching corpus.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

CONNECTION = "fwoedz5fvtwvq03v"
DATABASE = "openrussian_public"
BASE = f"https://worker.togetherdb.com/connections/{CONNECTION}/databases/{DATABASE}"
SOURCE_URL = "https://en.openrussian.org/dictionary-data"
LICENSE = "CC BY-SA (upstream data page does not specify a version)"
REQUIRED_TABLES = ("words", "translations", "words_forms", "nouns", "verbs", "adjectives")


def request_json(url: str, *, data: bytes | None = None) -> dict[str, Any]:
    req = urllib.request.Request(
        url, data=data,
        headers={"User-Agent": "NAIRA-LINGUA/1.0 (OpenRussian attribution; read-only)"},
        method="POST" if data is not None else "GET",
    )
    with urllib.request.urlopen(req, timeout=90) as response:
        return json.loads(response.read().decode("utf-8-sig"))


def download_bytes(url: str) -> bytes:
    req = urllib.request.Request(
        url, headers={"User-Agent": "NAIRA-LINGUA/1.0 (OpenRussian attribution; read-only)"}
    )
    with urllib.request.urlopen(req, timeout=180) as response:
        return response.read()


def export_table(table: str) -> bytes:
    endpoint = f"{BASE}/tables/{urllib.parse.quote(table, safe='')}/export"
    query = urllib.parse.urlencode({"expand": "false", "filter": "", "separator": ","})
    payload = request_json(f"{endpoint}?{query}", data=b"")
    export_key = payload.get("result", {}).get("exportKey")
    if not export_key:
        raise RuntimeError(f"TogetherDB did not return exportKey for table {table!r}: {payload}")
    return download_bytes(f"https://worker.togetherdb.com/exports/{urllib.parse.quote(export_key)}")


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def normalize(value: str | None) -> str:
    value = unicodedata.normalize("NFC", value or "").casefold().strip()
    value = re.sub(r"[!?,.;:]+$", "", value)
    value = re.sub(r"\s+", " ", value)
    return value


def pos_compatible(curriculum_pos: str | None, dictionary_pos: str | None) -> bool:
    aliases = {
        "noun": {"noun", "сущ.", "существительное"},
        "verb": {"verb", "глагол"},
        "adjective": {"adjective", "прилагательное"},
        "numeral": {"numeral", "числительное"},
        "pronoun": {"pronoun", "местоимение"},
        "adverb": {"adverb", "наречие"},
        "other": {"other", "частица", "междометие", "предлог", "союз"},
    }
    left, right = normalize(curriculum_pos), normalize(dictionary_pos)
    if not left or not right:
        return False
    return right in aliases.get(left, {left})


def reconcile(terms: list[dict[str, Any]], tables: dict[str, list[dict[str, str]]]) -> dict[str, Any]:
    words = tables["words"]
    words_by_id = {row.get("id", ""): row for row in words}
    by_bare: dict[str, list[dict[str, str]]] = {}
    by_accented: dict[str, list[dict[str, str]]] = {}
    for row in words:
        by_bare.setdefault(normalize(row.get("bare")), []).append(row)
        by_accented.setdefault(normalize(row.get("accented")), []).append(row)

    forms_by_bare: dict[str, list[tuple[dict[str, str], dict[str, str]]]] = {}
    for form in tables["words_forms"]:
        lemma = words_by_id.get(form.get("word_id", ""))
        if not lemma:
            continue
        key = normalize(form.get("form_bare") or form.get("form"))
        if key:
            forms_by_bare.setdefault(key, []).append((lemma, form))

    translations_by_word: dict[str, list[dict[str, str]]] = {}
    for translation in tables["translations"]:
        translations_by_word.setdefault(translation.get("word_id", ""), []).append(translation)

    nouns = {row.get("word_id"): row for row in tables["nouns"]}
    verbs = {row.get("word_id"): row for row in tables["verbs"]}
    adjectives = {row.get("word_id"): row for row in tables["adjectives"]}

    results = []
    summary = {
        "terms": len(terms), "exact_unique": 0, "exact_ambiguous": 0,
        "form_candidates": 0, "pos_mismatch": 0, "unmatched": 0,
    }
    for term in terms:
        form_details: dict[str, dict[str, str]] = {}
        surface = normalize(term.get("term"))
        exact = list({r.get("id"): r for r in (
            by_bare.get(surface, []) + by_accented.get(surface, [])
        )}.values())
        candidates: list[dict[str, Any]] = []
        match_type = "unmatched"
        if len(exact) == 1:
            candidates = exact
            match_type = "exact_unique"
        elif len(exact) > 1:
            candidates = exact
            match_type = "exact_ambiguous"
        else:
            form_matches = forms_by_bare.get(surface, [])
            unique = {lemma.get("id"): (lemma, form) for lemma, form in form_matches}
            if len(unique) == 1:
                lemma, form = next(iter(unique.values()))
                candidates = [lemma]
                match_type = "inflected_form_candidate"
                form_details = {lemma.get("id"): form}
            elif len(unique) > 1:
                candidates = [pair[0] for pair in unique.values()]
                match_type = "form_ambiguous"
                form_details = {lemma_id: form for lemma_id, (lemma, form) in unique.items()}

        serialized = []
        compatible = []
        for candidate in candidates:
            wid = candidate.get("id", "")
            candidate_pos = candidate.get("type", "")
            noun = nouns.get(wid, {})
            verb = verbs.get(wid, {})
            adjective = adjectives.get(wid, {})
            matched_form = form_details.get(wid, {})
            item = {
                "word_id": wid,
                "matched_form": matched_form.get("form"),
                "matched_form_type": matched_form.get("form_type"),
                "headword": candidate.get("bare"),
                "accented": candidate.get("accented"),
                "dictionary_pos": candidate_pos,
                "pos_compatible": pos_compatible(term.get("pos"), candidate_pos),
                "noun_gender_candidate": noun.get("gender") or None,
                "noun_animate_candidate": noun.get("animate") or None,
                "verb_aspect_candidate": verb.get("aspect") or None,
                "adjective_incomparable_candidate": adjective.get("incomparable") or None,
                "translation_candidates": [
                    {"lang": tr.get("lang"), "text": tr.get("tl")}
                    for tr in translations_by_word.get(wid, [])[:12]
                ],
            }
            serialized.append(item)
            if item["pos_compatible"]:
                compatible.append(item)

        if match_type == "exact_unique":
            summary["exact_unique"] += 1
        elif match_type == "exact_ambiguous" or match_type == "form_ambiguous":
            summary["exact_ambiguous"] += 1
        elif match_type == "inflected_form_candidate":
            summary["form_candidates"] += 1
        else:
            summary["unmatched"] += 1
        if candidates and not compatible and term.get("pos"):
            summary["pos_mismatch"] += 1

        results.append({
            "concept": term.get("concept"),
            "term": term.get("term"),
            "curriculum_pos": term.get("pos"),
            "previous_status": term.get("dictionary_match_status"),
            "live_match_status": match_type,
            "candidates": serialized,
            "editorial_action": (
                "review_exact_match" if match_type == "exact_unique"
                else "disambiguate" if "ambiguous" in match_type
                else "review_inflected_form" if match_type == "inflected_form_candidate"
                else "review_pos_or_add_exception" if candidates
                else "manual_lookup_required"
            ),
        })

    return {"summary": summary, "entries": results}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--terms", type=Path, default=Path("corpus/languages/ru/terms.jsonl"))
    parser.add_argument("--output-dir", type=Path, default=Path("reports/openrussian-live"))
    parser.add_argument("--delay", type=float, default=0.25, help="Seconds between TogetherDB export requests")
    args = parser.parse_args()

    try:
        structure = request_json(f"{BASE}/structure")
        available = [row["name"] for row in structure.get("result", {}).get("tables", [])]
        missing = sorted(set(REQUIRED_TABLES) - set(available))
        if missing:
            raise RuntimeError(f"OpenRussian schema is missing required tables: {missing}")
        args.output_dir.mkdir(parents=True, exist_ok=True)

        manifest: dict[str, Any] = {
            "source": "OpenRussian.org / TogetherDB",
            "source_url": SOURCE_URL,
            "database": DATABASE,
            "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
            "license": LICENSE,
            "attribution": "OpenRussian.org and contributors to its public dictionary data",
            "acquisition": "TogetherDB public CSV export API (undocumented; may change)",
            "tables": {},
        }
        tables = {}
        for table in REQUIRED_TABLES:
            raw = export_table(table)
            target = args.output_dir / f"{table}.csv"
            target.write_bytes(raw)
            manifest["tables"][table] = {
                "file": target.name,
                "sha256": hashlib.sha256(raw).hexdigest(),
                "bytes": len(raw),
            }
            tables[table] = read_csv(target)
            time.sleep(max(0.0, args.delay))

        manifest_path = args.output_dir / "source-manifest.json"
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        with args.terms.open("r", encoding="utf-8") as handle:
            terms = [json.loads(line) for line in handle if line.strip()]
        report = reconcile(terms, tables)
        report["source_manifest"] = manifest_path.name
        report["source_retrieved_at_utc"] = manifest["retrieved_at_utc"]
        report_path = args.output_dir / "reconciliation.json"
        report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(report["summary"], ensure_ascii=False, indent=2))
        print(f"Source manifest: {manifest_path}")
        print(f"Review report: {report_path}")
        return 0
    except (OSError, urllib.error.URLError, json.JSONDecodeError, RuntimeError, KeyError) as exc:
        print(f"OpenRussian live reconciliation failed: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
