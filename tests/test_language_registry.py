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
    assert total == 28  # 13 active + 15 draft language packs
    assert active == 13
    assert language_registry.check_generated_registry(ROOT) == []
    assert language_registry.run(ROOT, check_generated=True) == 0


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
    (tmp_path / "data" / "languages.json").write_text("{}\n", encoding="utf-8")
    (tmp_path / "js" / "langs.js").write_text("// stale\n", encoding="utf-8")
    before = (tmp_path / "js" / "langs.js").read_text(encoding="utf-8")
    errors = language_registry.check_generated_registry(tmp_path)
    assert any("desactualizado" in error for error in errors)
    assert (tmp_path / "js" / "langs.js").read_text(encoding="utf-8") == before


def test_new_language_scaffold_dry_run_apply_and_idempotency(tmp_path):
    from tools import new_language

    kwargs = dict(code="ru", name="Русский", name_en="Russian",
                  locale="ru-RU", script="cyrillic", direction="ltr",
                  flag="🇷🇺", transliteration_mode="manual",
                  provider=None, status="draft", notes=None)
    assert new_language.scaffold(tmp_path, **kwargs, apply=False) == 0
    assert not (tmp_path / "corpus").exists()
    assert new_language.scaffold(tmp_path, **kwargs, apply=True) == 0
    descriptor_path = tmp_path / "corpus/languages/ru/language.json"
    alphabet_path = tmp_path / "corpus/alphabets/ru.json"
    descriptor = json.loads(descriptor_path.read_text(encoding="utf-8"))
    alphabet = json.loads(alphabet_path.read_text(encoding="utf-8"))
    assert descriptor["status"] == "draft"
    assert alphabet["sections"] == []
    assert (tmp_path / "corpus/languages/ru/terms.jsonl").read_text(encoding="utf-8") == ""
    assert (tmp_path / "corpus/languages/ru/lessons/README.md").is_file()
    assert language_registry.audit_registry(tmp_path)[0] == []
    before = descriptor_path.read_bytes()
    assert new_language.scaffold(tmp_path, **kwargs, apply=True) == 0
    assert descriptor_path.read_bytes() == before


def test_new_language_scaffold_conflict_is_atomic(tmp_path):
    from tools import new_language

    lang = tmp_path / "corpus/languages/ru"
    lang.mkdir(parents=True)
    (lang / "language.json").write_text('{"different": true}\\n', encoding="utf-8")
    result = new_language.scaffold(
        tmp_path, code="ru", name="Русский", name_en="Russian",
        locale="ru-RU", script="cyrillic", direction="ltr", flag="🇷🇺",
        transliteration_mode="manual", provider=None, status="draft",
        notes=None, apply=True,
    )
    assert result == 1
    assert not (tmp_path / "corpus/alphabets/ru.json").exists()
    assert not (lang / "terms.jsonl").exists()


def test_new_language_scaffold_rejects_provider_script_mismatch(tmp_path):
    from tools import new_language

    result = new_language.scaffold(
        tmp_path, code="ru", name="Русский", name_en="Russian",
        locale="ru-RU", script="cyrillic", direction="ltr", flag="🇷🇺",
        transliteration_mode="provider", provider="pykakasi-hepburn",
        status="draft", notes=None, apply=True,
    )
    assert result == 1
    assert not (tmp_path / "corpus").exists()


def test_new_language_latin_alphabet_is_explicitly_basic(tmp_path):
    from tools import new_language

    result = new_language.scaffold(
        tmp_path, code="fr", name="Français", name_en="French",
        locale="fr-FR", script="latin", direction="ltr", flag="🇫🇷",
        transliteration_mode="none", provider=None, status="draft",
        notes=None, apply=True,
    )
    assert result == 0
    alphabet = json.loads((tmp_path / "corpus/alphabets/fr.json").read_text(encoding="utf-8"))
    assert len(alphabet["sections"][0]["items"]) == 26
    assert alphabet["sections"][0]["items"][0] == {"char": "a", "translit": "a"}


def test_draft_metadata_only_alphabet_is_allowed_but_active_is_not(tmp_path):
    from tools import validate_alphabets, common

    lang_dir = tmp_path / "corpus/languages/xx"
    (lang_dir / "lessons").mkdir(parents=True)
    pack = valid_pack()
    pack["status"] = "draft"
    common.write_json(lang_dir / "language.json", pack)
    common.write_json(lang_dir / "terms.jsonl", [])
    alphabet = {
        "lang": "xx", "script": "latin", "direction": "ltr",
        "title": {"es": "Escritura", "en": "Writing"},
        "intro": {"es": "Pendiente", "en": "Pending"}, "sections": [],
    }
    alpha_path = tmp_path / "corpus/alphabets/xx.json"
    common.write_json(alpha_path, alphabet)
    assert validate_alphabets.run(tmp_path / "corpus") == 0

    pack["status"] = "active"
    common.write_json(lang_dir / "language.json", pack)
    assert validate_alphabets.run(tmp_path / "corpus") == 1


def test_alphabet_validation_uses_descriptor_script_and_direction(tmp_path):
    from tools import validate_alphabets, common

    lang_dir = tmp_path / "corpus/languages/ar"
    (lang_dir / "lessons").mkdir(parents=True)
    pack = valid_pack()
    pack.update({"code": "ar", "script": "arabic", "direction": "rtl"})
    common.write_json(lang_dir / "language.json", pack)
    common.write_json(lang_dir / "terms.jsonl", [])
    alphabet = {
        "lang": "ar", "script": "arabic", "direction": "rtl",
        "title": {"es": "Escritura árabe", "en": "Arabic writing"},
        "intro": {"es": "Pendiente", "en": "Pending"}, "sections": [],
    }
    common.write_json(tmp_path / "corpus/alphabets/ar.json", alphabet)
    assert validate_alphabets.run(tmp_path / "corpus") == 0


def test_descriptor_accepts_named_cyrillic_and_greek_providers():
    for provider, script, code in (
        ("cyrillic-table", "cyrillic", "ru"),
        ("greek-table", "greek", "el"),
    ):
        pack = valid_pack()
        pack.update({
            "code": code,
            "script": script,
            "transliteration": {"mode": "provider", "provider": provider},
        })
        alphabet = {"lang": code, "script": script, "direction": "ltr"}
        assert language_registry.validate_descriptor(pack, code, alphabet) == []


def test_alphabet_reading_column_requirement_comes_from_descriptor_policy():
    from tools.validate_alphabets import validate_alphabet

    alphabet = {
        "lang": "xx", "script": "cyrillic", "direction": "ltr",
        "title": {"es": "Escritura", "en": "Writing"},
        "sections": [{
            "title": {"es": "Signos", "en": "Glyphs"},
            "columns": [{"key": "char", "label": {"es": "Signo", "en": "Glyph"}}],
            "items": [{"char": "а"}],
        }],
    }
    pack = valid_pack()
    pack.update({"code": "xx", "script": "cyrillic"})
    pack["transliteration"] = {"mode": "manual"}
    errors = validate_alphabet(alphabet, "xx", pack)
    assert any("sin columna de lectura/romanización" in error for error in errors)

    pack["transliteration"] = {"mode": "none"}
    assert validate_alphabet(alphabet, "xx", pack) == []


def test_russian_pack_is_registered_and_selectable():
    from tools import common

    descriptors = language_registry.load_descriptors(ROOT)
    russian = next(item for item in descriptors if item["code"] == "ru")
    assert russian["status"] == "active"
    assert russian["script"] == "cyrillic"
    assert russian["transliteration"] == {
        "mode": "provider", "provider": "cyrillic-table"
    }
    generated_data = json.loads((ROOT / "data/languages.json").read_text(encoding="utf-8"))
    assert any(item["code"] == "ru" for item in generated_data["languages"])
    js_registry = language_registry.render_js_registry(descriptors)
    assert "ru: { name:" in js_registry

    terms = common.read_jsonl(ROOT / "corpus/languages/ru/terms.jsonl")
    assert len(terms) == 240
    assert all(row["review"] == "needs_review" for row in terms)
    lessons = sorted(path.name for path in
                     (ROOT / "corpus/languages/ru/lessons").glob("*.json"))
    assert lessons == sorted([f"u{unit}-l1.json" for unit in range(1, 21)])


def test_bambara_and_chewa_draft_packs_are_registered_but_not_selectable():
    descriptors = language_registry.load_descriptors(ROOT)
    by_code = {item["code"]: item for item in descriptors}
    for code, script, locale in (
        ("bm", "latin", "bm-ML"),
        ("ny", "latin", "ny-MW"),
    ):
        assert by_code[code]["status"] == "draft"
        assert by_code[code]["script"] == script
        assert by_code[code]["locale"] == locale
        assert by_code[code]["transliteration"] == {"mode": "none"}
    ui = language_registry.render_js_registry(descriptors)
    assert "bm: { name:" not in ui
    assert "ny: { name:" not in ui


def test_bambara_and_chewa_alphabet_scaffolds_include_language_specific_graphemes():
    bm = json.loads((ROOT / "corpus/alphabets/bm.json").read_text(encoding="utf-8"))
    ny = json.loads((ROOT / "corpus/alphabets/ny.json").read_text(encoding="utf-8"))
    bm_chars = {item["char"] for section in bm["sections"] for item in section["items"]}
    ny_chars = {item["char"] for section in ny["sections"] for item in section["items"]}
    assert {"ɛ", "ɔ", "ŋ", "ɲ"} <= bm_chars
    assert "ŵ" in ny_chars
    assert {"ch", "ph", "th", "ng’", "ny"} <= ny_chars


def test_wolof_yoruba_hausa_zulu_draft_packs_match_scaffold(tmp_path):
    from tools import new_language

    expected = {
        "wo": ("Wolof", "Wolof", "wo-SN", "🇸🇳"),
        "yo": ("Yorùbá", "Yoruba", "yo-NG", "🇳🇬"),
        "ha": ("Hausa", "Hausa", "ha-Latn-NG", "🇳🇬"),
        "zu": ("isiZulu", "Zulu", "zu-ZA", "🇿🇦"),
    }
    for code, (name, name_en, locale, flag) in expected.items():
        target = tmp_path / code
        assert new_language.scaffold(
            target, code=code, name=name, name_en=name_en,
            locale=locale, script="latin", direction="ltr", flag=flag,
            transliteration_mode="none", provider=None,
            status="draft", notes=None, apply=True,
        ) == 0
        actual = json.loads(
            (ROOT / "corpus/languages" / code / "language.json").read_text(encoding="utf-8")
        )
        generated = json.loads(
            (target / "corpus/languages" / code / "language.json").read_text(encoding="utf-8")
        )
        assert generated == actual
        assert (target / "corpus/alphabets" / f"{code}.json").read_bytes() == (
            ROOT / "corpus/alphabets" / f"{code}.json"
        ).read_bytes()
        assert (target / "corpus/languages" / code / "terms.jsonl").read_text(encoding="utf-8") == ""
        assert not list((target / "corpus/languages" / code / "lessons").glob("*.json"))


def test_african_draft_packs_are_registered_but_not_selectable():
    descriptors = language_registry.load_descriptors(ROOT)
    new_codes = {"bm", "ny", "wo", "yo", "ha", "zu"}
    by_code = {item["code"]: item for item in descriptors}
    assert new_codes <= by_code.keys()
    assert all(by_code[code]["status"] == "draft" for code in new_codes)
    ui = language_registry.render_js_registry(descriptors)
    assert all(f"{code}: {{ name:" not in ui for code in new_codes)
