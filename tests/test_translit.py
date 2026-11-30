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


def test_descriptor_policy_manual_preserves_curated_readings():
    rows = [{"term": "Москва", "translit": "Moskva", "script": None}]
    out, changed = translit.apply_lang(
        rows, "ru", "cyrillic", provider=None, mode="manual"
    )
    assert out[0]["translit"] == "Moskva"
    assert out[0]["script"] == "cyrillic"
    assert changed == 1


def test_descriptor_policy_provider_uses_named_provider():
    rows = [{"term": "Москва", "translit": None}]
    out, changed = translit.apply_lang(
        rows, "ru", "cyrillic", provider="cyrillic-table", mode="provider"
    )
    assert out[0]["translit"] == "Moskva"
    assert changed == 1


def test_provider_name_cannot_be_used_with_incompatible_script():
    assert translit.transliterate(
        "こんにちは", "ja", "cyrillic", provider="pykakasi-hepburn"
    ) == ""


def test_none_policy_does_not_generate_automatic_reading():
    rows = [{"term": "Москва", "translit": None}]
    out, changed = translit.apply_lang(
        rows, "ru", "cyrillic", provider="cyrillic-table", mode="none"
    )
    assert out[0]["translit"] is None
    assert out[0]["script"] == "cyrillic"
    assert changed == 1


def test_translit_cli_uses_language_descriptor_mode(tmp_path):
    from tools import common

    lang_dir = tmp_path / "corpus/languages/ru"
    lang_dir.mkdir(parents=True)
    (tmp_path / "corpus/alphabets").mkdir(parents=True)
    common.write_json(lang_dir / "language.json", {
        "code": "ru", "script": "cyrillic",
        "transliteration": {"mode": "manual"},
    })
    common.write_json(tmp_path / "corpus/alphabets/ru.json", {
        "lang": "ru", "script": "cyrillic", "direction": "ltr",
    })
    common.write_jsonl(lang_dir / "terms.jsonl", [
        {"term": "Москва", "translit": "Moskva", "script": None},
    ])
    assert translit.run(tmp_path, apply=True) == 0
    row = common.read_jsonl(lang_dir / "terms.jsonl")[0]
    assert row["translit"] == "Moskva"
    assert row["script"] == "cyrillic"


def test_translit_cli_uses_declared_provider_not_language_code(tmp_path):
    from tools import common

    lang_dir = tmp_path / "corpus/languages/xx"
    lang_dir.mkdir(parents=True)
    (tmp_path / "corpus/alphabets").mkdir(parents=True)
    common.write_json(lang_dir / "language.json", {
        "code": "xx", "script": "cyrillic",
        "transliteration": {"mode": "provider", "provider": "cyrillic-table"},
    })
    common.write_json(tmp_path / "corpus/alphabets/xx.json", {
        "lang": "xx", "script": "cyrillic", "direction": "ltr",
    })
    common.write_jsonl(lang_dir / "terms.jsonl", [
        {"term": "Привет", "translit": None, "script": None},
    ])
    assert translit.run(tmp_path, apply=True) == 0
    row = common.read_jsonl(lang_dir / "terms.jsonl")[0]
    assert row["translit"] == "Privet"
    assert row["script"] == "cyrillic"
