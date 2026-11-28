# tests/test_translit.py
from tools import translit


def test_cyrillic_table_romanises():
    assert translit.transliterate("Москва", "ru", "cyrillic") == "Moskva"


def test_greek_table_romanises():
    assert translit.transliterate("Αθήνα", "el", "greek") == "Athina"


def test_uppercase_is_preserved_by_table():
    assert translit.transliterate("Москва", "ru", "cyrillic").startswith("M")
    assert translit.transliterate("Привет", "ru", "cyrillic") == "Privet"


def test_latin_and_arabic_have_no_provider():
    assert translit.transliterate("hola", "es", "latin") == ""
    assert translit.transliterate("سُبہ", "ur", "arabic") == ""


def test_apply_lang_generates_and_sets_script_for_romanisable():
    rows = [{"term": "привет", "translit": None}]
    out, changed = translit.apply_lang(rows, "ru", "cyrillic")
    assert out[0]["translit"] == "privet"
    assert out[0]["script"] == "cyrillic"
    assert changed == 1


def test_apply_lang_keeps_curated_translit_for_arabic():
    rows = [{"term": "سُبہ", "translit": "subah", "script": None}]
    out, changed = translit.apply_lang(rows, "ur", "arabic")
    assert out[0]["translit"] == "subah"  # no se recalcula: llega curado
    assert out[0]["script"] == "arabic"
    assert changed == 1


def test_scripts_from_alphabets_reads_alphabet_files(tmp_path):
    from tools import common
    common.write_json(tmp_path / "corpus" / "alphabets" / "ru.json",
                      {"lang": "ru", "script": "cyrillic"})
    common.write_json(tmp_path / "corpus" / "alphabets" / "el.json",
                      {"lang": "el", "script": "greek"})
    mapping = translit.scripts_from_alphabets(tmp_path)
    assert mapping == {"ru": "cyrillic", "el": "greek"}
