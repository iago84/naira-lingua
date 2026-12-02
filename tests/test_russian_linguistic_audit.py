"""Tests for the read-only Russian linguistic metadata audit."""
from tools.russian_linguistic_audit import audit_terms


def test_audit_reports_missing_stress_ipa_and_morphology_without_guessing():
    report = audit_terms([
        {
            "concept": "c:test.word",
            "term": "молоко",
            "stress_marked": "молоко́",
            "stress_source_ref": "ru-wiktionary-stress",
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
    assert report["gaps"][1]["missing"] == ["stress_marked", "ipa_source_ref"]


def test_audit_flags_stress_form_that_does_not_match_lemma():
    report = audit_terms([{
        "concept": "c:test.word",
        "term": "молоко",
        "stress_marked": "мО́локо",
        "ipa": None,
        "pos": "noun",
        "gender": "neuter",
        "review": "needs_review",
    }])
    assert report["gaps"][0]["missing"] == [
        "stress_marked_mismatch", "ipa"
    ]



def test_audit_requires_real_accent_and_source_reference():
    report = audit_terms([
        {
            "concept": "c:test.no-accent",
            "term": "молоко",
            "stress_marked": "молоко",
            "stress_source_ref": "ru-wiktionary-stress",
            "ipa": None,
            "pos": "noun",
            "gender": "neuter",
        },
        {
            "concept": "c:test.no-source",
            "term": "молоко",
            "stress_marked": "молоко́",
            "ipa": None,
            "pos": "noun",
            "gender": "neuter",
        },
    ])
    assert report["summary"]["with_stress"] == 0
    assert report["gaps"][0]["missing"] == [
        "stress_mark_missing_accent", "ipa"
    ]
    assert report["gaps"][1]["missing"] == [
        "stress_source_ref", "ipa"
    ]


def test_audit_accepts_source_backed_implicit_stress_for_monosyllables_and_yo():
    report = audit_terms([
        {
            "concept": "c:test.monosyllable",
            "term": "дом",
            "stress_marked": "дом",
            "stress_type": "monosyllabic",
            "stress_source_ref": "ru-openrussian-csv-backup",
            "ipa": None,
            "pos": "noun",
            "gender": "masculine",
        },
        {
            "concept": "c:test.yo",
            "term": "ёлка",
            "stress_marked": "ёлка",
            "stress_type": "ё_implicit",
            "stress_source_ref": "ru-openrussian-csv-backup",
            "ipa": None,
            "pos": "noun",
            "gender": "feminine",
        },
    ])
    assert report["summary"]["with_stress"] == 2
    assert [gap["missing"] for gap in report["gaps"]] == [["ipa"], ["ipa"]]


def test_audit_accepts_source_backed_implicit_stress_for_monosyllables_and_yo():
    report = audit_terms([
        {
            "concept": "c:test.monosyllable",
            "term": "дом",
            "stress_marked": "дом",
            "stress_type": "monosyllabic",
            "stress_source_ref": "ru-openrussian-csv-backup",
            "ipa": None,
            "pos": "noun",
            "gender": "masculine",
        },
        {
            "concept": "c:test.yo",
            "term": "ёлка",
            "stress_marked": "ёлка",
            "stress_type": "ё_implicit",
            "stress_source_ref": "ru-openrussian-csv-backup",
            "ipa": None,
            "pos": "noun",
            "gender": "feminine",
        },
    ])
    assert report["summary"]["with_stress"] == 2
    assert [gap["missing"] for gap in report["gaps"]] == [["ipa"], ["ipa"]]
