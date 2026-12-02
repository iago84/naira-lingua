# tests/test_build.py
import json
from tools import build, common


def _corpus(tmp_path):
    lang_dir = tmp_path / "corpus" / "languages" / "fr"
    (lang_dir / "lessons").mkdir(parents=True)
    common.write_json(lang_dir / "language.json", {
        "schema_version": 1,
        "code": "fr",
        "name": "Français",
        "name_en": "French",
        "flag": "🇫🇷",
        "locale": "fr-FR",
        "script": "latin",
        "direction": "ltr",
        "transliteration": {"mode": "none"},
        "status": "active",
    })
    common.write_json(tmp_path / "corpus" / "alphabets" / "fr.json", {
        "lang": "fr", "script": "latin", "direction": "ltr",
        "title": {"es": "Alfabeto", "en": "Alphabet"},
        "intro": {"es": "Prueba", "en": "Test"}, "sections": [],
    })
    common.write_jsonl(tmp_path / "corpus" / "concepts.jsonl",
                       [{"id": "c:saludos.hola", "domain": "saludos",
                         "gloss_es": "hola", "icon": "👋"}])
    common.write_jsonl(lang_dir / "terms.jsonl",
                       [{"concept": "c:saludos.hola", "lang": "fr", "term": "bonjour",
                         "source": "manual", "license": "CC-BY-SA-4.0",
                         "review": "verified"}])


def test_build_writes_manifest_language_files_and_generated_registries(tmp_path):
    _corpus(tmp_path)
    build.run(tmp_path)
    manifest = json.loads((tmp_path / "data" / "manifest.json").read_text(encoding="utf-8"))
    languages = json.loads((tmp_path / "data" / "languages.json").read_text(encoding="utf-8"))
    langs_js = (tmp_path / "js" / "langs.js").read_text(encoding="utf-8")
    assert manifest["concepts"] == 1
    assert "fr" in manifest["languages"]
    assert (tmp_path / "data" / "terms.fr.json").exists()
    assert manifest["multilingual_content"] == "multilingual-content.json"
    assert (tmp_path / "data" / "multilingual-content.json").exists()
    assert languages["languages"][0]["code"] == "fr"
    assert "fr: { name: \"Français\"" in langs_js


def test_build_generated_is_deterministic(tmp_path, monkeypatch):
    _corpus(tmp_path)
    monkeypatch.setenv("SOURCE_DATE_EPOCH", "1700000000")
    build.run(tmp_path)
    first_manifest = (tmp_path / "data" / "manifest.json").read_bytes()
    first_registry = (tmp_path / "data" / "languages.json").read_bytes()
    first_js = (tmp_path / "js" / "langs.js").read_bytes()
    build.run(tmp_path)
    assert first_manifest == (tmp_path / "data" / "manifest.json").read_bytes()
    assert first_registry == (tmp_path / "data" / "languages.json").read_bytes()
    assert first_js == (tmp_path / "js" / "langs.js").read_bytes()
