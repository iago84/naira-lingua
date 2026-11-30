"""Validate the declarative language-pack registry against corpus files."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

CODE_RE = re.compile(r"^[a-z]{2,3}$")
LOCALE_RE = re.compile(r"^[A-Za-z]{2,3}(-[A-Za-z0-9]{2,8})*$")
SCRIPT_RE = re.compile(r"^[a-z][a-z0-9-]*$")
DIRECTIONS = {"ltr", "rtl"}
STATUSES = {"draft", "active", "deprecated"}
TRANSLITERATION_MODES = {"none", "manual", "provider"}
PROVIDER_SCRIPTS = {
    "pykakasi-hepburn": "japanese",
    "pypinyin-tone": "han",
}


def validate_descriptor(pack: object, directory_code: str,
                         alphabet: object | None = None) -> list[str]:
    """Return actionable errors for one descriptor and its alphabet metadata."""
    errors: list[str] = []
    tag = f"language[{directory_code}]"
    if not isinstance(pack, dict):
        return [f"{tag}: language.json debe contener un objeto JSON"]

    required = ("schema_version", "code", "name", "name_en", "flag",
                "locale", "script", "direction", "transliteration", "status")
    for field in required:
        if field not in pack:
            errors.append(f"{tag}: falta '{field}'")

    if pack.get("schema_version") != 1:
        errors.append(f"{tag}: schema_version debe ser 1")
    code = pack.get("code")
    if not isinstance(code, str) or not CODE_RE.fullmatch(code):
        errors.append(f"{tag}: code debe tener 2–3 letras minúsculas")
    elif code != directory_code:
        errors.append(f"{tag}: code '{code}' no coincide con carpeta '{directory_code}'")

    for field in ("name", "name_en", "flag"):
        value = pack.get(field)
        if not isinstance(value, str) or not value.strip():
            errors.append(f"{tag}: '{field}' debe ser texto no vacío")

    locale = pack.get("locale")
    if not isinstance(locale, str) or not LOCALE_RE.fullmatch(locale):
        errors.append(f"{tag}: locale no tiene formato BCP-47 básico válido")

    script = pack.get("script")
    if not isinstance(script, str) or not SCRIPT_RE.fullmatch(script):
        errors.append(f"{tag}: script debe ser un identificador en minúsculas")

    direction = pack.get("direction")
    if not isinstance(direction, str) or direction not in DIRECTIONS:
        errors.append(f"{tag}: direction debe ser 'ltr' o 'rtl'")

    status = pack.get("status")
    if not isinstance(status, str) or status not in STATUSES:
        errors.append(f"{tag}: status debe ser draft, active o deprecated")

    transliteration = pack.get("transliteration")
    if not isinstance(transliteration, dict):
        errors.append(f"{tag}: transliteration debe ser un objeto")
    else:
        mode = transliteration.get("mode")
        provider = transliteration.get("provider")
        if not isinstance(mode, str) or mode not in TRANSLITERATION_MODES:
            errors.append(f"{tag}: transliteration.mode inválido")
        elif mode == "provider":
            expected_script = PROVIDER_SCRIPTS.get(provider) if isinstance(provider, str) else None
            if not expected_script:
                errors.append(f"{tag}: proveedor de transliteración desconocido '{provider}'")
            elif script != expected_script:
                errors.append(
                    f"{tag}: proveedor '{provider}' requiere script "
                    f"'{expected_script}', recibido '{script}'"
                )
        elif provider is not None:
            errors.append(f"{tag}: provider sólo se permite con mode='provider'")

    if alphabet is not None:
        if not isinstance(alphabet, dict):
            errors.append(f"{tag}: el alfabeto debe contener un objeto JSON")
        else:
            for field in ("lang", "script", "direction"):
                if alphabet.get(field) != pack.get("code" if field == "lang" else field):
                    errors.append(
                        f"{tag}: {field} no coincide con corpus/alphabets/{directory_code}.json"
                    )
    return errors


def audit_registry(repo_dir: str | Path) -> tuple[list[str], int, int]:
    """Audit descriptors, required corpus paths and orphan alphabet files."""
    repo = Path(repo_dir)
    languages_dir = repo / "corpus" / "languages"
    alphabets_dir = repo / "corpus" / "alphabets"
    errors: list[str] = []
    if not languages_dir.is_dir():
        return ["corpus/languages: carpeta ausente"], 0, 0
    if not alphabets_dir.is_dir():
        return ["corpus/alphabets: carpeta ausente"], 0, 0

    language_dirs = sorted(path for path in languages_dir.iterdir() if path.is_dir())
    known_codes = {path.name for path in language_dirs}
    seen_codes: set[str] = set()
    active_count = 0

    for folder in language_dirs:
        code = folder.name
        descriptor_path = folder / "language.json"
        if not descriptor_path.is_file():
            errors.append(f"{code}: falta corpus/languages/{code}/language.json")
            continue
        try:
            pack = json.loads(descriptor_path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, json.JSONDecodeError) as exc:
            errors.append(f"{code}: no se puede leer language.json ({exc})")
            continue

        alphabet_path = alphabets_dir / f"{code}.json"
        alphabet = None
        if not alphabet_path.is_file():
            errors.append(f"{code}: falta corpus/alphabets/{code}.json")
        else:
            try:
                alphabet = json.loads(alphabet_path.read_text(encoding="utf-8"))
            except (OSError, UnicodeError, json.JSONDecodeError) as exc:
                errors.append(f"{code}: no se puede leer alfabeto ({exc})")

        errors.extend(validate_descriptor(pack, code, alphabet))
        if isinstance(pack, dict):
            pack_code = pack.get("code")
            if isinstance(pack_code, str):
                if pack_code in seen_codes:
                    errors.append(f"{code}: código de idioma duplicado '{pack_code}'")
                seen_codes.add(pack_code)
            if pack.get("status") == "active":
                active_count += 1

        if not (folder / "terms.jsonl").is_file():
            errors.append(f"{code}: falta terms.jsonl")
        if not (folder / "lessons").is_dir():
            errors.append(f"{code}: falta carpeta lessons/")

    for alphabet_path in sorted(alphabets_dir.glob("*.json")):
        if alphabet_path.stem not in known_codes:
            errors.append(
                f"{alphabet_path.name}: alfabeto huérfano, no existe corpus/languages/{alphabet_path.stem}/"
            )

    return errors, len(language_dirs), active_count


def run(repo_dir: str | Path) -> int:
    errors, total, active = audit_registry(repo_dir)
    print(f"language packs: {total} | activos: {active}")
    for error in errors:
        print("ERROR:", error)
    if errors:
        print(f"language registry: {len(errors)} error(es)")
        return 1
    print("language registry: OK")
    return 0


if __name__ == "__main__":
    sys.exit(run(sys.argv[1] if len(sys.argv) > 1 else "."))
