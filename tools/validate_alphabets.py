"""Validación de catálogos de escritura, lecturas y dirección."""
from __future__ import annotations

import sys
from pathlib import Path

from . import common

REQUIRED = ("lang", "script", "direction", "title", "sections")
DIRECTIONS = ("ltr", "rtl")
READING_KEYS = {"translit", "reading", "romaji", "pinyin", "ipa"}


def validate_alphabet(obj: dict, name: str = "",
                      descriptor: dict | None = None) -> list[str]:
    errors = []
    tag = name or obj.get("lang", "?")
    for field in REQUIRED:
        if field not in obj or obj[field] is None:
            errors.append(f"{tag}: falta '{field}'")

    lang = obj.get("lang")
    expected_script = (descriptor or {}).get("script")
    if expected_script and obj.get("script") != expected_script:
        errors.append(
            f"{tag}: script inválido para {lang}: esperado '{expected_script}', "
            f"recibido '{obj.get('script')}'"
        )

    expected_direction = (descriptor or {}).get("direction")
    if obj.get("direction") and obj["direction"] not in DIRECTIONS:
        errors.append(f"{tag}: direction inválida '{obj['direction']}'")
    elif expected_direction and obj.get("direction") and obj["direction"] != expected_direction:
        errors.append(
            f"{tag}: direction inválida para {lang}: "
            f"esperado '{expected_direction}', recibido '{obj['direction']}'"
        )

    title = obj.get("title")
    if not isinstance(title, (str, dict)) or not title:
        errors.append(f"{tag}: title debe ser texto o mapa localizado")
    elif isinstance(title, dict) and not any(
        isinstance(value, str) and value.strip() for value in title.values()
    ):
        errors.append(f"{tag}: title sin traducciones")

    sections = obj.get("sections") or []
    draft_metadata_only = (
        isinstance(descriptor, dict)
        and descriptor.get("status") == "draft"
        and sections == []
    )
    if not isinstance(sections, list) or (not sections and not draft_metadata_only):
        errors.append(f"{tag}: sections debe contener al menos una sección")
        sections = []

    section_orders = []
    for section_index, section in enumerate(sections):
        if not isinstance(section, dict):
            errors.append(f"{tag}: sección[{section_index}] no es un objeto")
            continue
        if not section.get("title"):
            errors.append(f"{tag}: sección[{section_index}] sin título")
        if "order" in section:
            order = section["order"]
            if not isinstance(order, int) or order < 0:
                errors.append(f"{tag}: sección[{section_index}] order debe ser entero >= 0")
            else:
                section_orders.append(order)

        items = section.get("items") or []
        if not items:
            errors.append(f"{tag}: sección[{section_index}] sin items")
            continue
        columns = section.get("columns") or []
        keys = [column.get("key") for column in columns if isinstance(column, dict)]
        if not keys:
            errors.append(f"{tag}: sección[{section_index}] sin columnas")

        reading_keys = [key for key in keys if key in READING_KEYS]
        transliteration = (descriptor or {}).get("transliteration") or {}
        requires_reading = (
            obj.get("script") != "latin"
            and transliteration.get("mode") in {"manual", "provider"}
        )
        if requires_reading and not reading_keys:
            errors.append(
                f"{tag}: sección[{section_index}] sin columna de lectura/romanización"
            )

        seen = set()
        for item_index, item in enumerate(items):
            if not isinstance(item, dict):
                errors.append(
                    f"{tag}: sección[{section_index}] item[{item_index}] no es un objeto"
                )
                continue
            glyph = item.get("char")
            if not isinstance(glyph, str) or not glyph.strip():
                errors.append(
                    f"{tag}: sección[{section_index}] item[{item_index}] sin 'char'"
                )
            elif glyph in seen:
                errors.append(
                    f"{tag}: sección[{section_index}] char duplicado '{glyph}'"
                )
            seen.add(glyph)
            for key in keys:
                if key not in item:
                    errors.append(
                        f"{tag}: sección[{section_index}] item[{item_index}] sin '{key}'"
                    )
            for key in reading_keys:
                value = item.get(key)
                if not isinstance(value, str) or not value.strip():
                    errors.append(
                        f"{tag}: sección[{section_index}] item[{item_index}] sin lectura '{key}'"
                    )

    if section_orders and (
        len(section_orders) != len(set(section_orders))
        or section_orders != sorted(section_orders)
    ):
        errors.append(f"{tag}: section order debe ser único y ascendente")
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
        descriptor_path = languages_dir / path.stem / "language.json"
        descriptor = common.read_json(descriptor_path, default={})
        count += 1
        errors.extend(validate_alphabet(obj, path.stem, descriptor))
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
