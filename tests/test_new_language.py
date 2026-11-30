"""Tests for the declarative Language Pack scaffold."""
import json

from tools import language_registry, new_language


def call(tmp_path, **overrides):
    args = {
        "code": "ru", "name": "Русский", "name_en": "Russian",
        "locale": "ru-RU", "script": "cyrillic", "direction": "ltr",
        "flag": "🇷🇺", "transliteration_mode": "manual",
        "provider": None, "status": "draft", "notes": None, "apply": False,
    }
    args.update(overrides)
    return new_language.scaffold(tmp_path, **args)


def test_dry_run_does_not_modify_filesystem(tmp_path):
    assert call(tmp_path) == 0
    assert not (tmp_path / "corpus").exists()


def test_apply_creates_valid_non_latin_draft_without_fabricated_glyphs(tmp_path):
    assert call(tmp_path, apply=True) == 0
    lang = tmp_path / "corpus/languages/ru"
    descriptor = json.loads((lang / "language.json").read_text(encoding="utf-8"))
    alphabet = json.loads((tmp_path / "corpus/alphabets/ru.json").read_text(encoding="utf-8"))
    assert descriptor["status"] == "draft"
    assert descriptor["transliteration"] == {"mode": "manual"}
    assert alphabet["sections"] == []
    assert (lang / "terms.jsonl").read_text(encoding="utf-8") == ""
    assert (lang / "lessons/README.md").is_file()
    errors, total, active = language_registry.audit_registry(tmp_path)
    assert errors == []
    assert (total, active) == (1, 0)


def test_latin_scaffold_generates_only_basic_a_to_z(tmp_path):
    assert call(tmp_path, script="latin", locale="fr-FR", code="fr",
                name="Français", name_en="French", flag="🇫🇷",
                transliteration_mode="none", apply=True) == 0
    alphabet = json.loads((tmp_path / "corpus/alphabets/fr.json").read_text(encoding="utf-8"))
    chars = alphabet["sections"][0]["items"]
    assert len(chars) == 26
    assert chars[0] == {"char": "a", "translit": "a"}
    assert chars[-1] == {"char": "z", "translit": "z"}


def test_apply_is_idempotent_for_exact_existing_pack(tmp_path):
    assert call(tmp_path, apply=True) == 0
    descriptor = tmp_path / "corpus/languages/ru/language.json"
    before = descriptor.read_bytes()
    assert call(tmp_path, apply=True) == 0
    assert descriptor.read_bytes() == before


def test_conflict_aborts_before_creating_other_files(tmp_path):
    existing = tmp_path / "corpus/languages/ru/language.json"
    existing.parent.mkdir(parents=True)
    existing.write_text('{"different": true}\\n', encoding="utf-8")
    assert call(tmp_path, apply=True) == 1
    assert not (tmp_path / "corpus/alphabets/ru.json").exists()
    assert not (tmp_path / "corpus/languages/ru/terms.jsonl").exists()


def test_provider_script_mismatch_is_rejected(tmp_path):
    assert call(tmp_path, script="cyrillic", transliteration_mode="provider",
                provider="pykakasi-hepburn", apply=True) == 1
    assert not (tmp_path / "corpus").exists()


def test_descriptor_mismatch_is_rejected(tmp_path):
    assert call(tmp_path, apply=True) == 0
    assert call(tmp_path, name="Русский язык", apply=True) == 1


def test_repository_russian_curated_alphabet_is_not_overwritten_by_scaffold(capsys):
    from pathlib import Path

    root = Path(__file__).parents[1]
    alphabet_path = root / "corpus/alphabets/ru.json"
    before = alphabet_path.read_bytes()

    result = new_language.scaffold(
        root, code="ru", name="Русский", name_en="Russian",
        locale="ru-RU", script="cyrillic", direction="ltr", flag="🇷🇺",
        transliteration_mode="provider", provider="cyrillic-table",
        status="draft", notes=None, apply=False,
    )

    assert result == 1
    assert "corpus/alphabets/ru.json: CONFLICTO" in capsys.readouterr().out
    assert alphabet_path.read_bytes() == before
