"""Validación de catálogos de escritura y dirección."""
from __future__ import annotations

import sys
from pathlib import Path

from . import common
from .translit import SCRIPT_BY_LANG

REQUIRED = ("lang", "script", "direction", "title", "sections")
DIRECTIONS = ("ltr", "rtl")
DIRECTION_BY_LANG = {"ur": "rtl"}


def validate_alphabet(obj: dict, name: str = "") -> list[str]:
    errors = []
    tag = name or obj.get("lang", "?")
    for field in REQUIRED:
        if not obj.get(field):
            errors.append(f"{tag}: falta '{field}'")

    lang = obj.get("lang")
    expected_script = SCRIPT_BY_LANG.get(lang)
    if expected_script and obj.get("script") != expected_script:
        errors.append(
            f"{tag}: script inválido para {lang}: esperado '{expected_script}', "
            f"recibido '{obj.get('script')}'"
        )

    expected_direction = DIRECTION_BY_LANG.get(lang, "ltr")
    if obj.get("direction") and obj["direction"] not in DIRECTIONS:
        errors.append(f"{tag}: direction inválida '{obj['direction']}'")
    elif obj.get("direction") and obj["direction"] != expected_direction:
        errors.append(
            f"{tag}: direction inválida para {lang}: "
            f"esperado '{expected_direction}', recibido '{obj['direction']}'"
        )

    if not (obj.get("title") or {}).get("es"):
        errors.append(f"{tag}: title sin 'es'")

    for section_index, section in enumerate(obj.get("sections") or []):
        if not section.get("items"):
            errors.append(f"{tag}: sección[{section_index}] sin items")
            continue
        keys = [column.get("key") for column in (section.get("columns") or [])]
        if not keys:
            errors.append(f"{tag}: sección[{section_index}] sin columnas")
        seen = set()
        for item_index, item in enumerate(section["items"]):
            if not item.get("char"):
                errors.append(
                    f"{tag}: sección[{section_index}] item[{item_index}] sin 'char'"
                )
            if item.get("char") in seen:
                errors.append(
                    f"{tag}: sección[{section_index}] char duplicado '{item['char']}'"
                )
            seen.add(item.get("char"))
            for key in keys:
                if key not in item:
                    errors.append(
                        f"{tag}: sección[{section_index}] item[{item_index}] sin '{key}'"
                    )
    return errors


def run(corpus_dir) -> int:
    corpus = Path(corpus_dir)
    alphabet_dir = corpus / "alphabets"
    languages_dir = corpus / "languages"
    known = {
        path.name for path in languages_dir.iterdir() if path.is_dir()
    } if languages_dir.exists() else set()
    errors, count = [], 0
    if not alphabet_dir.exists():
        print("alfabetos: carpeta ausente")
        return 1
    for path in sorted(alphabet_dir.glob("*.json")):
        obj = common.read_json(path, default={})
        count += 1
        errors.extend(validate_alphabet(obj, path.stem))
        if path.stem != obj.get("lang"):
            errors.append(
                f"{path.stem}: 'lang' ({obj.get('lang')}) no coincide con el nombre del archivo"
            )
        if known and obj.get("lang") not in known:
            errors.append(f"{path.stem}: idioma desconocido '{obj.get('lang')}'")
    missing = known - {path.stem for path in alphabet_dir.glob("*.json")}
    print(
        f"alfabetos: {count} archivos"
        + (f" | faltan: {sorted(missing)}" if missing else "")
    )
    for error in errors:
        print("ERROR:", error)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(run(sys.argv[1] if len(sys.argv) > 1 else "corpus"))
