# tests/test_validate.py
from tools import validate

CONCEPTS = [
    {"id": "c:x", "domain": "saludos", "gloss_es": "hola", "icon": "👋"},
    {"id": "c:x", "domain": "saludos", "gloss_es": "duplicado", "icon": "👋"},
]

TERMS = [
    {"concept": "c:x", "lang": "fr", "term": "bonjour", "script": "latin", "source": "manual",
     "license": "CC-BY-SA-4.0", "review": "verified"},
    {"concept": "c:zzz", "lang": "fr", "term": "fantasma", "script": "latin", "source": "manual",
     "license": "CC-BY-SA-4.0", "review": "nope"},
]

def test_concepts_detects_duplicate_id():
    errs = validate.validate_concepts(CONCEPTS)
    assert any("duplicado" in e for e in errs)

def test_terms_detects_unknown_concept_and_bad_review():
    errs = validate.validate_terms(TERMS, concept_ids={"c:x"})
    assert any("desconocido" in e for e in errs)
    assert any("review" in e for e in errs)

def test_terms_ok():
    ok = [{"concept": "c:x", "lang": "fr", "term": "bonjour", "script": "latin", "source": "manual",
           "license": "CC-BY-SA-4.0", "review": "verified"}]
    assert validate.validate_terms(ok, concept_ids={"c:x"}) == []

def test_review_report_counts():
    rep = validate.review_report(TERMS)
    assert rep["verified"] == 1
    assert rep["otros"] == 1


def test_terms_rejects_placeholder_and_punctuation_only_values():
    rows = [
        {"concept": "c:x", "lang": "fr", "term": "??", "script": "latin", "source": "manual",
         "license": "CC-BY-SA-4.0", "review": "verified"},
        {"concept": "c:x", "lang": "fr", "term": "!!!", "script": "latin", "source": "manual",
         "license": "CC-BY-SA-4.0", "review": "verified"},
    ]
    errors = validate.validate_terms(rows, concept_ids={"c:x"})
    assert sum("placeholder" in error for error in errors) == 2


def test_terms_rejects_duplicate_concept_language_even_with_different_terms():
    rows = [
        {"concept": "c:x", "lang": "fr", "term": "bonjour", "script": "latin", "source": "manual",
         "license": "CC-BY-SA-4.0", "review": "verified"},
        {"concept": "c:x", "lang": "fr", "term": "salut", "script": "latin", "source": "manual",
         "license": "CC-BY-SA-4.0", "review": "needs_review"},
    ]
    errors = validate.validate_terms(rows, concept_ids={"c:x"})
    assert any("concept/lang duplicado" in error for error in errors)


def test_non_latin_terms_require_valid_script_and_reading():
    rows = [
        {"concept": "c:x", "lang": "ja", "term": "こんにちは", "script": "latin",
         "source": "manual", "license": "CC-BY-SA-4.0", "review": "verified"},
        {"concept": "c:y", "lang": "zh", "term": "你好", "script": "han",
         "translit": "", "source": "manual", "license": "CC-BY-SA-4.0",
         "review": "verified"},
    ]
    errors = validate.validate_terms(rows, concept_ids={"c:x", "c:y"})
    assert any("script" in error and "ja" in error for error in errors)
    assert any("lectura" in error and "zh" in error for error in errors)


def test_latin_terms_do_not_require_transliteration():
    rows = [
        {"concept": "c:x", "lang": "fr", "term": "bonjour", "script": "latin",
         "translit": None, "source": "manual", "license": "CC-BY-SA-4.0",
         "review": "verified"},
        {"concept": "c:y", "lang": "fr", "term": "déjà vu", "script": "latin",
         "translit": "déjà vu", "source": "manual", "license": "CC-BY-SA-4.0",
         "review": "verified"},
    ]
    assert validate.validate_terms(rows, concept_ids={"c:x", "c:y"}) == []
