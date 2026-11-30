# tests/test_validate_alphabets.py
from tools import validate_alphabets

JA_POLICY = {"script": "japanese", "direction": "ltr", "transliteration": {"mode": "provider"}}

GOOD = {
    "lang": "ja", "script": "japanese", "direction": "ltr",
    "title": {"es": "Kanas"},
    "sections": [{
        "title": {"es": "Hiragana"},
        "columns": [{"key": "char", "label": {"es": "Signo"}},
                    {"key": "romaji", "label": {"es": "Lectura"}}],
        "items": [{"char": "あ", "romaji": "a"}, {"char": "い", "romaji": "i"}],
        "order": 1,
    }],
}


def test_alphabet_ok():
    assert validate_alphabets.validate_alphabet(GOOD, descriptor=JA_POLICY) == []


def test_alphabet_requires_fields():
    errs = validate_alphabets.validate_alphabet({"lang": "ja"})
    assert any("falta" in error for error in errs)


def test_alphabet_bad_direction():
    bad = {**GOOD, "direction": "up"}
    assert any("direction" in error for error in validate_alphabets.validate_alphabet(bad, descriptor=JA_POLICY))


def test_alphabet_duplicate_char():
    dup = {**GOOD, "sections": [{
        "title": {"es": "Duplicados"},
        "columns": [{"key": "char"}, {"key": "romaji"}],
        "items": [{"char": "あ", "romaji": "a"}, {"char": "あ", "romaji": "a"}],
    }]}
    assert any("duplicado" in error for error in validate_alphabets.validate_alphabet(dup))


def test_alphabet_item_missing_column_key():
    bad = {**GOOD, "sections": [{
        "title": {"es": "Hiragana"},
        "columns": [{"key": "char"}, {"key": "romaji"}],
        "items": [{"char": "あ"}],
    }]}
    assert any("romaji" in error for error in validate_alphabets.validate_alphabet(bad, descriptor=JA_POLICY))


def test_non_latin_alphabet_requires_readings():
    bad = {**GOOD, "sections": [{
        "title": {"es": "Hiragana"},
        "columns": [{"key": "char"}],
        "items": [{"char": "あ"}],
    }]}
    assert any("columna de lectura" in error for error in validate_alphabets.validate_alphabet(bad, descriptor=JA_POLICY))


def test_alphabet_section_without_items():
    bad = {**GOOD, "sections": [{
        "title": {"es": "Vacía"},
        "columns": [{"key": "char"}, {"key": "romaji"}],
        "items": [],
    }]}
    assert any("sin items" in error for error in validate_alphabets.validate_alphabet(bad))


def test_alphabet_section_order_must_be_unique_and_ascending():
    bad = {**GOOD, "sections": [
        {"title": {"es": "A"}, "order": 2, "columns": [{"key": "char"}], "items": [{"char": "あ"}]},
        {"title": {"es": "B"}, "order": 1, "columns": [{"key": "char"}], "items": [{"char": "い"}]},
    ]}
    assert any("único y ascendente" in error for error in validate_alphabets.validate_alphabet(bad))


def test_japanese_and_chinese_script_policies_are_explicit():
    bad = {**GOOD, "script": "latin"}
    assert any("script inválido" in error for error in validate_alphabets.validate_alphabet(bad, descriptor=JA_POLICY))

    chinese = {**GOOD, "lang": "zh", "script": "han"}
    assert validate_alphabets.validate_alphabet(chinese, descriptor={"script": "han", "direction": "ltr", "transliteration": {"mode": "provider"}}) == []


def test_urdu_requires_rtl_and_arabic_script_metadata():
    urdu = {
        "lang": "ur", "script": "arabic", "direction": "rtl",
        "title": {"es": "Urdu"},
        "sections": [{
            "title": {"es": "Letras"},
            "columns": [{"key": "char"}, {"key": "translit"}],
            "items": [{"char": "ا", "translit": "alif"}],
        }],
    }
    assert validate_alphabets.validate_alphabet(urdu, descriptor={"script": "arabic", "direction": "rtl", "transliteration": {"mode": "manual"}}) == []
    wrong_direction = {**urdu, "direction": "ltr"}
    assert any("direction inválida para ur" in error
               for error in validate_alphabets.validate_alphabet(wrong_direction, descriptor={"script": "arabic", "direction": "rtl"}))
    wrong_script = {**urdu, "script": "latin"}
    assert any("script inválido para ur" in error
               for error in validate_alphabets.validate_alphabet(wrong_script, descriptor={"script": "arabic", "direction": "rtl"}))
