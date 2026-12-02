"""Structural checks for the v1 language-pack descriptors."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).parents[1]
LANGUAGES = ROOT / "corpus" / "languages"
ALPHABETS = ROOT / "corpus" / "alphabets"
VALID_DIRECTIONS = {"ltr", "rtl"}
VALID_MODES = {"none", "manual", "provider"}


def test_every_existing_language_has_a_valid_pack_descriptor():
    folders = sorted(path for path in LANGUAGES.iterdir() if path.is_dir())
    assert folders, "language corpus is empty"
    codes = set()
    for folder in folders:
        descriptor_path = folder / "language.json"
        assert descriptor_path.is_file(), f"missing {descriptor_path}"
        pack = json.loads(descriptor_path.read_text(encoding="utf-8"))
        code = folder.name
        assert pack["schema_version"] == 1
        assert pack["code"] == code
        assert re.fullmatch(r"[a-z]{2,3}", code)
        assert pack["name"].strip()
        assert pack["name_en"].strip()
        assert pack["flag"].strip()
        assert re.fullmatch(r"[A-Za-z]{2,3}(-[A-Za-z0-9]{2,8})*", pack["locale"])
        assert re.fullmatch(r"[a-z][a-z0-9-]*", pack["script"])
        assert pack["direction"] in VALID_DIRECTIONS
        assert pack["status"] in {"draft", "active", "deprecated"}
        transliteration = pack["transliteration"]
        assert transliteration["mode"] in VALID_MODES
        if transliteration["mode"] == "provider":
            assert transliteration.get("provider")
        else:
            assert "provider" not in transliteration
        alphabet = json.loads((ALPHABETS / f"{code}.json").read_text(encoding="utf-8"))
        assert alphabet["lang"] == code
        assert alphabet["script"] == pack["script"]
        assert alphabet["direction"] == pack["direction"]
        assert (folder / "terms.jsonl").is_file()
        assert (folder / "lessons").is_dir()
        assert code not in codes
        codes.add(code)


def test_language_pack_inventory_matches_the_ui_registry():
    source = (ROOT / "js" / "langs.js").read_text(encoding="utf-8")
    registry = source.split("export const LANGS = {", 1)[1].split("\n};", 1)[0]
    ui_codes = {
        line.strip().split(":", 1)[0]
        for line in registry.splitlines()
        if re.match(r"^[a-z]{2,3}:", line.strip())
    }
    active_codes = {
        json.loads((path / "language.json").read_text(encoding="utf-8"))["code"]
        for path in LANGUAGES.iterdir()
        if path.is_dir()
        and json.loads((path / "language.json").read_text(encoding="utf-8"))["status"] == "active"
    }
    assert ui_codes == active_codes
