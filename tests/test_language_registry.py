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
