"""Regression tests for the first Russian A1 corpus delivery."""
import json
from pathlib import Path

from tools import common, translit, validate, validate_lessons

ROOT = Path(__file__).parents[1]
RU = ROOT / "corpus" / "languages" / "ru"


def test_russian_terms_are_static_linked_and_unverified():
    concepts = common.read_jsonl(ROOT / "corpus" / "concepts.jsonl")
    concept_ids = {row["id"] for row in concepts}
    terms = common.read_jsonl(RU / "terms.jsonl")

    assert len(terms) == 240
    assert len({row["concept"] for row in terms}) == len(terms)
    assert all(row["concept"] in concept_ids for row in terms)
    assert all(row["lang"] == "ru" for row in terms)
    assert all(row["script"] == "cyrillic" for row in terms)
    assert all(row["review"] == "needs_review" for row in terms)
    assert all(row["source_ref"] and row["license"] == "CC-BY-SA-4.0" for row in terms)
    assert all(row["translit"] for row in terms)
    assert all(row["ipa"] for row in terms[:24])
    assert all(row["ipa"] is None and "IPA pendiente" in row["notes"] for row in terms[24:])
    assert all(translit.transliterate(row["term"], lang="ru", script="cyrillic", provider="cyrillic-table") == row["translit"] for row in terms)
    assert validate.validate_terms(
        terms, concept_ids,
        policies={"ru": {"script": "cyrillic", "transliteration_mode": "provider"}},
    ) == []


def test_russian_all_twenty_lessons_have_linked_vocab_and_exercises():
    concepts = {row["id"] for row in common.read_jsonl(ROOT / "corpus" / "concepts.jsonl")}
    terms = {row["concept"]: row for row in common.read_jsonl(RU / "terms.jsonl")}
    lesson_files = sorted((RU / "lessons").glob("u*-l1.json"))

    assert len(lesson_files) == 20
    for path in lesson_files:
        lesson = common.read_json(path)
        assert lesson["lang"] == "ru"
        assert lesson["id"].startswith("ru-u")
        assert lesson["level"] in {"A1", "A2", "B1", "B2", "C1", "C2"}
        assert lesson["level_review"] == "needs_review"
        assert isinstance(lesson["title"].get("ru"), str) and lesson["title"]["ru"]
        assert len(lesson["objectives"].get("ru", [])) >= 2
        assert lesson["explanation"].get("ru")
        assert lesson["language_notes"].get("ru")
        assert all(group["title"].get("ru") for group in lesson["exercises"])
        assert all(isinstance(value, str) and value.strip() for value in lesson["language_notes"].get("en", []))
        assert len(lesson["dialogue"]) >= 8
        assert lesson["tables"][0]["columns"] == ["es", "en", "ru"]
        assert len(lesson["tables"][0]["rows"]) == len(lesson["concepts"])
        assert lesson["exercises"]
        assert all(cid in concepts and cid in terms for cid in lesson["concepts"])
        assert all(line.get("translit") == terms[line["concept"]]["translit"] for line in lesson["dialogue"])
        assert validate_lessons.validate_lesson(lesson, known_concepts=concepts) == []
        for group in lesson["exercises"]:
            for item in group["items"]:
                if group["type"] == "choice":
                    assert item["answer"] in item["options"]
                    assert len(item["options"]) == len(set(item["options"]))


def test_russian_a1_source_register_has_primary_references():
    sources = json.loads((ROOT / "corpus" / "sources.json").read_text(encoding="utf-8"))
    assert {"ru-un-curriculum", "ru-msu-mezhdunami",
            "ru-beginners-russian", "ru-cambridge-jipa"} <= set(sources)
