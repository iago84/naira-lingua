"""Aplica niveles CEFR provisionales a las lecciones existentes, sin sobrescribirlos."""
from __future__ import annotations

import argparse
from pathlib import Path
from . import common

LEVEL_BY_UNIT = {
    **{unit: "A1" for unit in range(1, 15)},
    15: "A2",
    16: "A2",
    17: "A1",
    18: "A2",
    19: "A1",
    20: "B1",
}
ALLOWED_LEVELS = set(LEVEL_BY_UNIT.values())


def apply_levels(repo_dir) -> dict:
    root = Path(repo_dir) / "corpus" / "languages"
    summary = {"updated": 0, "preserved": 0, "unknown_unit": 0}
    for lang_dir in sorted(path for path in root.iterdir() if path.is_dir()):
        lesson_dir = lang_dir / "lessons"
        if not lesson_dir.exists():
            continue
        for path in sorted(lesson_dir.glob("*.json")):
            lesson = common.read_json(path, default={})
            if lesson.get("level"):
                summary["preserved"] += 1
                continue
            unit = lesson.get("unit")
            level = LEVEL_BY_UNIT.get(unit)
            if not level:
                summary["unknown_unit"] += 1
                continue
            lesson["level"] = level
            lesson["level_review"] = "needs_review"
            lesson["level_basis"] = "estimación editorial por temática; pendiente de validación curricular"
            common.write_json(path, lesson)
            summary["updated"] += 1
    return summary


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", nargs="?", default=".")
    args = parser.parse_args(argv)
    result = apply_levels(args.repo)
    print(
        f"niveles provisionales: {result['updated']} añadidos, "
        f"{result['preserved']} preservados, {result['unknown_unit']} unidades sin mapear"
    )
    return 1 if result["unknown_unit"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
