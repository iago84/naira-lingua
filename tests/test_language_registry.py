"""Tests for language-pack registry validation."""
import json
from pathlib import Path

from tools import language_registry

ROOT = Path(__file__).parents[1]


def valid_pack():
    return {
        "schema_version": 1,
        "code": "xx",
        "name": "Example",
        "name_en": "Example",
        "flag": "🌐",
        "locale": "xx-XX",
        "script": "latin",
        "direction": "ltr",
        "transliteration": {"mode": "none"},
        "status": "draft",
    }


def test_current_repository_registry_is_valid():
    errors, total, active = language_registry.audit_registry(ROOT)
    assert errors == []
    assert total == 12
    assert active == 12
    assert language_registry.check_generated_registry(ROOT) == []


def test_descriptor_accepts_extensible_script_identifiers():
    pack = valid_pack()
    pack["script"] = "syllabics-cherokee"
    alphabet = {"lang": "xx", "script": "syllabics-cherokee", "direction": "ltr"}
    assert language_registry.validate_descriptor(pack, "xx", alphabet) == []


def test_descriptor_rejects_directory_code_mismatch():
    errors = language_registry.validate_descriptor(valid_pack(), "zz")
    assert any("no coincide con carpeta" in error for error in errors)


def test_descriptor_rejects_unknown_transliteration_provider():
    pack = valid_pack()
    pack["script"] = "japanese"
    pack["transliteration"] = {"mode": "provider", "provider": "unknown-provider"}
    errors = language_registry.validate_descriptor(pack, "xx")
    assert any("proveedor de transliteración desconocido" in error for error in errors)


def test_descriptor_rejects_provider_for_wrong_script():
    pack = valid_pack()
    pack["transliteration"] = {"mode": "provider", "provider": "pykakasi-hepburn"}
    errors = language_registry.validate_descriptor(pack, "xx")
    assert any("requiere script 'japanese'" in error for error in errors)


def test_descriptor_rejects_alphabet_metadata_mismatch():
    pack = valid_pack()
    alphabet = {"lang": "xx", "script": "arabic", "direction": "rtl"}
    errors = language_registry.validate_descriptor(pack, "xx", alphabet)
    assert any("script no coincide" in error for error in errors)
    assert any("direction no coincide" in error for error in errors)


def test_descriptor_rejects_unsupported_schema_and_invalid_locale():
    pack = valid_pack()
    pack["schema_version"] = 2
    pack["locale"] = "not a locale"
    errors = language_registry.validate_descriptor(pack, "xx")
    assert any("schema_version" in error for error in errors)
    assert any("BCP-47" in error for error in errors)


def test_registry_detects_missing_descriptor_and_orphan_alphabet(tmp_path):
    languages = tmp_path / "corpus" / "languages"
    alphabets = tmp_path / "corpus" / "alphabets"
    (languages / "xx" / "lessons").mkdir(parents=True)
    (languages / "xx" / "terms.jsonl").write_text("", encoding="utf-8")
    alphabets.mkdir(parents=True)
    (alphabets / "or.json").write_text(json.dumps({
        "lang": "or", "script": "latin", "direction": "ltr"
    }), encoding="utf-8")

    errors, total, active = language_registry.audit_registry(tmp_path)
    assert total == 1
    assert active == 0
    assert any("falta corpus/languages/xx/language.json" in e for e in errors)
    assert any("alfabeto huérfano" in e for e in errors)


def test_descriptor_reports_wrong_json_types_without_crashing():
    pack = valid_pack()
    pack["direction"] = []
    pack["status"] = {}
    pack["transliteration"] = {"mode": [], "provider": {}}
    errors = language_registry.validate_descriptor(pack, "xx")
    assert any("direction" in error for error in errors)
    assert any("status" in error for error in errors)
    assert any("transliteration.mode" in error for error in errors)


def test_data_registry_retains_draft_metadata_but_ui_registry_excludes_it():
    active = {
        "code": "es", "name": "Español", "flag": "🇪🇸",
        "direction": "ltr", "status": "active",
    }
    draft = {
        "code": "abc", "name": "Example", "flag": "🌐",
        "direction": "rtl", "status": "draft",
    }
    data = json.loads(language_registry.render_data_registry([active, draft]))
    js = language_registry.render_js_registry([active, draft])
    assert [item["code"] for item in data["languages"]] == ["es", "abc"]
    assert "es: { name:" in js
    assert "abc: { name:" not in js


def test_generated_registry_drift_is_reported_without_rewriting(tmp_path):
    from tools import common

    lang_dir = tmp_path / "corpus" / "languages" / "xx"
    (lang_dir / "lessons").mkdir(parents=True)
    common.write_json(lang_dir / "language.json", valid_pack())
    common.write_json(tmp_path / "corpus" / "alphabets" / "xx.json", {
        "lang": "xx", "script": "latin", "direction": "ltr"
    })
    common.write_jsonl(lang_dir / "terms.jsonl", [])
    (tmp_path / "data").mkdir()
    (tmp_path / "js").mkdir()
    (tmp_path / "data" / "languages.json").write_text("{}\\n", encoding="utf-8")
    (tmp_path / "js" / "langs.js").write_text("// stale\\n", encoding="utf-8")
    before = (tmp_path / "js" / "langs.js").read_text(encoding="utf-8")
    errors = language_registry.check_generated_registry(tmp_path)
    assert any("desactualizado" in error for error in errors)
    assert (tmp_path / "js" / "langs.js").read_text(encoding="utf-8") == before
