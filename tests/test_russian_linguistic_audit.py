"""Tests for the read-only Russian linguistic metadata audit."""
from tools.russian_linguistic_audit import audit_terms


def test_audit_reports_missing_stress_ipa_and_morphology_without_guessing():
    report = audit_terms([
        {
            "concept": "c:test.word",
            "term": "молоко",
            "stress_marked": "молоко́",
            "ipa": None,
            "pos": "noun",
            "gender": None,
            "review": "needs_review",
        },
        {
            "concept": "c:test.verb",
            "term": "говорить",
            "ipa": "[ɡəvɐˈrʲitʲ]",
            "pos": "verb",
            "review": "needs_review",
        },
    ])

    assert report["summary"]["terms"] == 2
    assert report["summary"]["with_stress"] == 1
    assert report["summary"]["with_ipa"] == 1
    assert report["summary"]["with_pos"] == 2
    assert report["gaps"][0]["missing"] == ["ipa", "gender"]
    assert report["gaps"][1]["missing"] == ["stress_marked"]


def test_audit_flags_stress_form_that_does_not_match_lemma():
    report = audit_terms([{
        "concept": "c:test.word",
        "term": "молоко",
        "stress_marked": "мОлоко",
        "ipa": None,
        "pos": "noun",
        "gender": "neuter",
        "review": "needs_review",
    }])
    assert report["gaps"][0]["missing"] == [
        "stress_marked_mismatch", "ipa"
    ]
