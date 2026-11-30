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
    policies = {
        "ja": {"script": "japanese", "transliteration_mode": "provider"},
        "zh": {"script": "han", "transliteration_mode": "provider"},
    }
    errors = validate.validate_terms(rows, concept_ids={"c:x", "c:y"}, policies=policies)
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


def test_linguistic_quality_fixture_flags_only_the_known_placeholder():
    import json
    from pathlib import Path

    fixture = Path(__file__).parent / "fixtures" / "linguistic-quality" / "terms.jsonl"
    rows = [json.loads(line) for line in fixture.read_text(encoding="utf-8").splitlines()]
    concept_ids = {row["concept"] for row in rows}
    errors = validate.validate_terms(rows, concept_ids=concept_ids)
    assert len([error for error in errors if "placeholder" in error]) == 1
    assert not [error for error in errors if "script inválido" in error]
    assert not [error for error in errors if "lectura/transliteración" in error]


def test_multilingual_schema_requires_script_and_non_latin_reading():
    import json
    from pathlib import Path

    schema_path = Path(__file__).parents[1] / "schemas" / "multilingual-content.schema.json"
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    term_schema = schema["$defs"]["term"]
    assert "script" in term_schema["required"]
    conditions = term_schema.get("allOf", [])
    assert conditions == []


def test_hindi_and_urdu_term_script_policies_are_explicit():
    rows = [
        {"concept": "c:hi", "lang": "hi", "term": "नमस्ते", "script": "devanagari",
         "translit": "namaste", "source": "manual", "license": "CC-BY-SA-4.0",
         "review": "needs_review"},
        {"concept": "c:ur", "lang": "ur", "term": "سلام", "script": "arabic",
         "translit": "salaam", "source": "manual", "license": "CC-BY-SA-4.0",
         "review": "needs_review"},
    ]
    policies = {
        "hi": {"script": "devanagari", "transliteration_mode": "manual"},
        "ur": {"script": "arabic", "transliteration_mode": "manual"},
    }
    assert validate.validate_terms(rows, concept_ids={"c:hi", "c:ur"},
                                   policies=policies) == []


def test_non_latin_script_with_none_policy_does_not_require_reading():
    row = {"concept": "c:x", "lang": "xx", "term": "слово",
           "script": "cyrillic", "translit": None, "source": "manual",
           "license": "CC-BY-SA-4.0", "review": "verified"}
    policies = {"xx": {"script": "cyrillic", "transliteration_mode": "none"}}
    assert validate.validate_terms([row], concept_ids={"c:x"},
                                   policies=policies) == []
