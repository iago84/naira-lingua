"""Propaga metadatos editoriales ya traducidos entre los archivos de cada lección.

No traduce ni genera contenido: toma cada valor de la clave de idioma declarada
en su archivo de origen y lo copia a los otros archivos de la misma unidad/lección.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

LANGUAGES = ("de", "en", "es", "fr", "gl", "hi", "it", "ja", "pt", "sw", "ur", "zh")
FIELDS = ("title", "objectives", "explanation")


def _present(value) -> bool:
    if isinstance(value, str):
        return bool(value.strip())
    if isinstance(value, list):
        return any(isinstance(item, str) and item.strip() for item in value)
    return False


def propagate(repo_dir: str | Path, *, check: bool = False, units: set[int] | None = None) -> tuple[int, int]:
    root = Path(repo_dir) / "corpus" / "languages"
    files = sorted(root.glob("*/lessons/*.json"))
    sources: dict[tuple[int, int], dict[str, dict[str, object]]] = {}

    for path in files:
        try:
            lesson = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        unit, number, lang = lesson.get("unit"), lesson.get("lesson"), lesson.get("lang")
        if not isinstance(unit, int) or not isinstance(number, int) or lang not in LANGUAGES:
            continue
        if units is not None and unit not in units:
            continue
        key = (unit, number)
        bucket = sources.setdefault(key, {field: {} for field in FIELDS})
        for field in FIELDS:
            value = (lesson.get(field) or {}).get(lang) if isinstance(lesson.get(field), dict) else None
            if _present(value):
                bucket[field][lang] = value

    changed = 0
    missing = 0
    for path in files:
        try:
            lesson = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        unit, number = lesson.get("unit"), lesson.get("lesson")
        if not isinstance(unit, int) or not isinstance(number, int):
            continue
        if units is not None and unit not in units:
            continue
        bucket = sources.get((unit, number), {})
        file_changed = False
        for field in FIELDS:
            values = lesson.setdefault(field, {})
            if not isinstance(values, dict):
                values = {}
                lesson[field] = values
            for lang in LANGUAGES:
                source_value = bucket.get(field, {}).get(lang)
                if _present(source_value):
                    if values.get(lang) != source_value:
                        if check:
                            missing += 1
                        else:
                            values[lang] = source_value
                            file_changed = True
                elif not _present(values.get(lang)):
                    missing += 1
        if file_changed and not check:
            path.write_text(json.dumps(lesson, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
            changed += 1
    return changed, missing


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", nargs="?", default=".")
    parser.add_argument("--check", action="store_true", help="solo informa de diferencias o metadatos ausentes")
    parser.add_argument("--units", help="unidades separadas por comas, por ejemplo 11,12,13,14,15")
    args = parser.parse_args(argv)
    units = {int(value) for value in args.units.split(",")} if args.units else None
    changed, missing = propagate(args.repo, check=args.check, units=units)
    print(f"Archivos actualizados: {changed}; metadatos pendientes o divergentes: {missing}")
    return 1 if args.check and missing else 0


if __name__ == "__main__":
    raise SystemExit(main())
