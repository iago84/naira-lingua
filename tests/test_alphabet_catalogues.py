import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ALPHABETS = ROOT / "corpus" / "alphabets"


def load(lang):
    return json.loads((ALPHABETS / f"{lang}.json").read_text(encoding="utf-8"))


def section(alphabet, order):
    return next(item for item in alphabet["sections"] if item.get("order") == order)


def test_japanese_catalogue_covers_core_kana_and_combinations():
    ja = load("ja")
    assert len(section(ja, 1)["items"]) == 46
    assert len(section(ja, 2)["items"]) == 46
    assert len(section(ja, 3)["items"]) == 50
    assert len(section(ja, 4)["items"]) == 66
    special = {item["char"] for item in section(ja, 5)["items"]}
    assert {"っ", "ッ", "ー"} <= special


def test_mandarin_catalogue_covers_initials_finals_and_tones():
    zh = load("zh")
    assert len(section(zh, 1)["items"]) == 21
    assert len(section(zh, 2)["items"]) == 16
    assert len(section(zh, 4)["items"]) == 20
    assert len(section(zh, 3)["items"]) == 5
    assert len(section(zh, 5)["items"]) == 3


def test_devanagari_catalogue_includes_vowels_consonants_matras_and_marks():
    hi = load("hi")
    assert len(section(hi, 1)["items"]) >= 11
    assert len(section(hi, 2)["items"]) >= 33
    assert len(section(hi, 4)["items"]) >= 12
    assert len(section(hi, 5)["items"]) >= 5
    matras = {item["char"] for item in section(hi, 4)["items"]}
    assert {"ा", "ि", "ी", "ु", "ू", "े", "ै", "ो", "ौ"} <= matras


def test_urdu_catalogue_includes_contextual_forms_and_nonjoining_letters():
    ur = load("ur")
    assert len(section(ur, 1)["items"]) >= 39
    assert len(section(ur, 3)["items"]) == 4
    assert len(section(ur, 4)["items"]) == 9
    forms = {item["char"] for item in section(ur, 3)["items"]}
    assert {"ب", "بـ", "ـبـ", "ـب"} <= forms


def test_russian_catalogue_covers_all_33_letters_and_two_signs():
    ru = load("ru")
    vowels = section(ru, 1)["items"]
    consonants = section(ru, 2)["items"]
    signs = section(ru, 3)["items"]

    assert len(vowels) == 10
    assert len(consonants) == 21
    assert len(signs) == 2

    all_letters = [item["char"] for group in (vowels, consonants, signs)
                   for item in group]
    assert len(all_letters) == 33
    assert len(set(all_letters)) == 33
    assert set("аеёиоуыэюя") == {item["char"] for item in vowels}
    assert {"ъ", "ь"} == {item["char"] for item in signs}
    assert all(item.get("name") and item.get("translit") and item.get("upper")
               for item in vowels + consonants + signs)
    assert {item["upper"] for item in vowels + consonants + signs} == set(
        "АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ"
    )
