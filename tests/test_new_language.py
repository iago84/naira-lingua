# tests/test_new_language.py
import json

from tools import new_language, validate_alphabets


def _repo(tmp_path):
    (tmp_path / "corpus" / "languages").mkdir(parents=True, exist_ok=True)
    (tmp_path / "js").mkdir(parents=True, exist_ok=True)
    (tmp_path / "js" / "langs.js").write_text(
        "export const LANGS = {\n"
        '  es: { name: "Español", flag: "🇪🇸", rtl: false },\n'
        "};\n\n"
        'const FALLBACK = { name: "", flag: "🌐", rtl: false };\n',
        encoding="utf-8", newline="\n")
    return tmp_path


def test_latin_alphabet_is_valid(tmp_path):
    obj = new_language.latin_alphabet("ru", "Ruso: el alfabeto", "Russian")
    assert validate_alphabets.validate_alphabet(obj) == []
    chars = [i["char"] for s in obj["sections"] for i in s["items"]]
    assert len(chars) == 26  # A–Z


def test_scaffold_dry_run_writes_nothing(tmp_path):
    repo = _repo(tmp_path)
    assert new_language.scaffold(repo, "ru", "Русский") == 0
    assert not (repo / "corpus" / "languages" / "ru").exists()
    assert not (repo / "corpus" / "alphabets" / "ru.json").exists()


def test_scaffold_apply_creates_and_patches(tmp_path):
    repo = _repo(tmp_path)
    assert new_language.scaffold(repo, "ru", "Русский", script="latin",
                                flag="🇷🇺", apply=True) == 0
    assert (repo / "corpus" / "languages" / "ru" / "terms.jsonl").exists()
    assert (repo / "corpus" / "languages" / "ru" / "lessons").is_dir()
    alpha = repo / "corpus" / "alphabets" / "ru.json"
    assert validate_alphabets.validate_alphabet(
        json.loads(alpha.read_text(encoding="utf-8"))) == []
    js = (repo / "js" / "langs.js").read_text(encoding="utf-8")
    assert "\n  ru:" in js and "Русский" in js


def test_scaffold_non_latin_leaves_alphabet_pending(tmp_path):
    repo = _repo(tmp_path)
    new_language.scaffold(repo, "ru", "Русский", script="cyrillic", apply=True)
    assert not (repo / "corpus" / "alphabets" / "ru.json").exists()


def test_scaffold_is_idempotent_for_langs_js(tmp_path):
    repo = _repo(tmp_path)
    new_language.scaffold(repo, "ru", "Русский", apply=True)
    first = (repo / "js" / "langs.js").read_text(encoding="utf-8")
    new_language.scaffold(repo, "ru", "Русский", apply=True)
    assert (repo / "js" / "langs.js").read_text(encoding="utf-8") == first


def test_scaffold_rejects_bad_code(tmp_path):
    assert new_language.scaffold(_repo(tmp_path), "RUS", "x") == 1


def test_patch_langs_js_skips_existing(tmp_path):
    repo = _repo(tmp_path)
    msg = new_language.patch_langs_js(repo / "js" / "langs.js", "es",
                                      "Español", "🇪🇸", False, False)
    assert "ya presente" in msg
