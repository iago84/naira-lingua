"""Regression tests for the source-backed Russian lexicon enrichment."""
import json
from pathlib import Path

from tools import common
from tools.russian_linguistic_audit import audit_terms

ROOT = Path(__file__).parents[1]
RU = ROOT / "corpus" / "languages" / "ru"


def test_openrussian_crosscheck_preserves_all_240_concepts_and_review_state():
    terms = common.read_jsonl(RU / "terms.jsonl")
    assert len(terms) == 240
    assert all(row["review"] == "needs_review" for row in terms)
    statuses = {}
    for row in terms:
        statuses[row["dictionary_match_status"]] = statuses.get(row["dictionary_match_status"], 0) + 1
    assert statuses == {
        "matched": 188,
        "stress_only_pos_mismatch": 4,
        "ambiguous": 2,
        "unmatched": 46,
    }


def test_dictionary_morphology_is_source_attributed_and_static():
    terms = common.read_jsonl(RU / "terms.jsonl")
    concepts = {row["concept"] for row in terms}
    morphology = common.read_jsonl(RU / "morphology.jsonl")
    assert len(morphology) == 177
    assert all(row["concept"] in concepts for row in morphology)
    assert all(row["source_ref"] == "ru-openrussian-csv-backup" for row in morphology)
    assert all(row["license"] == "CC-BY-SA-4.0" for row in morphology)
    assert all(row["review"] == "needs_review" for row in morphology)
    assert sum(1 for row in terms if row.get("gender")) == 131
    assert all(row.get("morphology") for row in terms if row["dictionary_match_status"] == "matched" and row["pos"] in {"noun", "verb", "adjective"} and row["term"] not in {"ужин", "лист"})


def test_source_backed_stress_annotations_are_unicode_consistent():
    terms = common.read_jsonl(RU / "terms.jsonl")
    annotated = [row for row in terms if row.get("stress_marked")]
    assert len(annotated) == 191
    assert all(row["stress_source_ref"] == "ru-openrussian-csv-backup" for row in annotated)
    assert all(row["stress_type"] in {"explicit_dictionary_mark", "ё_implicit", "monosyllabic"} for row in annotated)
    assert all(row["stress_marked"].replace("\u0301", "") == row["term"] for row in annotated)


def test_russian_lexical_audit_reports_imported_coverage_without_ipa_fabrication():
    terms = common.read_jsonl(RU / "terms.jsonl")
    report = audit_terms(terms)
    assert report["summary"]["terms"] == 240
    assert report["summary"]["with_stress"] == 191
    assert report["summary"]["with_ipa"] == 24
    assert report["summary"]["ipa_provisional"] == 24
    assert report["summary"]["ipa_source_backed"] == 0
    assert report["summary"]["without_ipa"] == 216
    assert report["summary"]["without_source_backed_ipa"] == 240
    assert all(row["ipa_status"] == ("provisional_unverified" if row["ipa"] else "missing") for row in terms)
    assert report["summary"]["nouns_with_gender"] == 131
