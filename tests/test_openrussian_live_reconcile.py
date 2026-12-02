"""Tests for safe OpenRussian live-candidate reconciliation."""
from tools.openrussian_live_reconcile import normalize, pos_compatible, reconcile


def test_normalize_preserves_yo_and_removes_sentence_punctuation():
    assert normalize("Ёлка!") == "ёлка"
    assert normalize("До встречи!") == "до встречи"
    assert normalize("  СЛОВО  ") == "слово"


def test_pos_compatibility_is_conservative():
    assert pos_compatible("noun", "noun")
    assert not pos_compatible("numeral", "noun")
    assert not pos_compatible(None, "noun")


def test_exact_and_inflected_candidates_are_distinguished():
    terms = [
        {"concept": "c:one", "term": "дом", "pos": "noun", "dictionary_match_status": "unmatched"},
        {"concept": "c:two", "term": "домами", "pos": "noun", "dictionary_match_status": "unmatched"},
        {"concept": "c:three", "term": "неизвестно", "pos": "noun", "dictionary_match_status": "unmatched"},
    ]
    tables = {
        "words": [{"id": "1", "bare": "дом", "accented": "до́м", "type": "noun"}],
        "words_forms": [{"id": "10", "word_id": "1", "form_type": "plural_instrumental", "form": "дома́ми", "form_bare": "домами"}],
        "nouns": [{"word_id": "1", "gender": "masculine", "animate": "0"}],
        "verbs": [],
        "adjectives": [],
        "translations": [],
    }
    result = reconcile(terms, tables)
    entries = {row["concept"]: row for row in result["entries"]}
    assert entries["c:one"]["live_match_status"] == "exact_unique"
    assert entries["c:two"]["live_match_status"] == "inflected_form_candidate"
    assert entries["c:three"]["live_match_status"] == "unmatched"
    assert result["summary"]["exact_unique"] == 1
    assert result["summary"]["form_candidates"] == 1
    assert result["summary"]["unmatched"] == 1


def test_duplicate_headwords_are_not_auto_resolved():
    terms = [{"concept": "c:leaf", "term": "лист", "pos": "noun"}]
    tables = {
        "words": [
            {"id": "1", "bare": "лист", "accented": "лист", "type": "noun"},
            {"id": "2", "bare": "лист", "accented": "лист", "type": "noun"},
        ],
        "words_forms": [], "nouns": [], "verbs": [], "adjectives": [], "translations": [],
    }
    result = reconcile(terms, tables)
    assert result["entries"][0]["live_match_status"] == "exact_ambiguous"
    assert len(result["entries"][0]["candidates"]) == 2
