"""Tests for static lesson enrichment from the Russian lexicon."""
from tools.build import attach_lexical_metadata


def test_attach_lexical_metadata_links_by_concept_without_changing_lesson_vocab():
    lessons = [{
        "id": "ru-u1-l1",
        "lang": "ru",
        "concepts": ["c:milk", "c:water"],
        "dialogue": [{"concept": "c:milk", "ru": "молоко"}],
    }]
    terms = [
        {"concept": "c:milk", "lang": "ru", "term": "молоко",
         "stress_marked": "молоко́", "stress_type": "explicit_dictionary_mark",
         "pos": "noun", "gender": "neuter", "morphology": {"kind": "noun"}},
        {"concept": "c:water", "lang": "ru", "term": "вода",
         "stress_marked": "вода́", "stress_type": "explicit_dictionary_mark",
         "pos": "noun", "gender": "feminine"},
    ]
    result = attach_lexical_metadata(lessons, terms)
    assert result[0]["dialogue"][0]["ru"] == "молоко"
    assert result[0]["lexical_metadata"]["c:milk"]["stress_marked"] == "молоко́"
    assert result[0]["lexical_metadata"]["c:milk"]["morphology"] == {"kind": "noun"}
    assert result[0]["lexical_metadata"]["c:water"]["gender"] == "feminine"
