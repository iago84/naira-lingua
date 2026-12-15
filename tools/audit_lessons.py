"""Auditoría de cobertura y estructura pedagógica de las lecciones estáticas."""
from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path
from . import common

UI_LANGUAGES = ("de", "en", "es", "fr", "gl", "hi", "it", "ja", "pt", "ru", "sw", "ur", "zh")


def audit_lesson(lesson: dict, ui_languages=UI_LANGUAGES, metadata_fallback: dict | None = None) -> dict:
    gaps = []
    for field in ("title", "objectives", "explanation"):
        value = lesson.get(field)
        for lang in ui_languages:
            localized = value.get(lang) if isinstance(value, dict) else None
            if not localized and lang == "ru" and isinstance(metadata_fallback, dict):
                localized = metadata_fallback.get(field)
            if isinstance(localized, str):
                present = bool(localized.strip())
            elif isinstance(localized, list):
                present = any(isinstance(item, str) and item.strip() for item in localized)
            else:
                present = False
            if not present:
                gaps.append(f"{field}:{lang}")

    dialogue = lesson.get("dialogue") or []
    tables = lesson.get("tables") or []
    exercises = lesson.get("exercises") or []
    if not dialogue:
        gaps.append("dialogue:missing")
    if not tables:
        gaps.append("tables:missing")
    if not exercises:
        gaps.append("exercises:missing")
    if not lesson.get("level"):
        gaps.append("level:missing")

    exercise_types = Counter()
    exercise_items = 0
    for group in exercises:
        kind = group.get("type", "choice") if isinstance(group, dict) else "invalid"
        exercise_types[kind] += 1
        if isinstance(group, dict):
            exercise_items += len(group.get("items") or [])

    return {
        "id": lesson.get("id", ""),
        "lang": lesson.get("lang", ""),
        "unit": lesson.get("unit"),
        "lesson": lesson.get("lesson"),
        "level": lesson.get("level"),
        "level_review": lesson.get("level_review"),
        "gaps": gaps,
        "exercise_types": dict(exercise_types),
        "exercise_items": exercise_items,
        "dialogue_lines": len(dialogue),
        "vocabulary_rows": sum(len(table.get("rows") or []) for table in tables if isinstance(table, dict)),
    }


def collect_report(repo_dir) -> dict:
    root = Path(repo_dir) / "corpus" / "languages"
    lessons = []
    russian_metadata = {}
    russian_dir = root / "ru" / "lessons"
    if russian_dir.exists():
        for path in sorted(russian_dir.glob("*.json")):
            row = common.read_json(path, default={})
            russian_metadata[(row.get("unit"), row.get("lesson"))] = {field: (row.get(field) or {}).get("ru") for field in ("title", "objectives", "explanation")}
    for lang_dir in sorted(path for path in root.iterdir() if path.is_dir()):
        lesson_dir = lang_dir / "lessons"
        if not lesson_dir.exists():
            continue
        for path in sorted(lesson_dir.glob("*.json")):
            lesson = common.read_json(path, default={})
            item = audit_lesson(lesson, metadata_fallback=russian_metadata.get((lesson.get("unit"), lesson.get("lesson"))))
            item["path"] = path.relative_to(Path(repo_dir)).as_posix()
            lessons.append(item)

    by_lang = defaultdict(Counter)
    global_gaps = Counter()
    exercise_types = Counter()
    level_review = Counter()
    for item in lessons:
        lang = item["lang"]
        by_lang[lang]["lessons"] += 1
        by_lang[lang]["lessons_with_gaps"] += bool(item["gaps"])
        for gap in item["gaps"]:
            key = gap.split(":", 1)[0]
            by_lang[lang][f"missing_{key}"] += 1
            global_gaps[key] += 1
        exercise_types.update(item["exercise_types"])
        if item.get("level_review"):
            level_review.update([item["level_review"]])

    return {
        "schema_version": 1,
        "total_lessons": len(lessons),
        "languages": sorted(by_lang),
        "by_language": {lang: dict(counts) for lang, counts in sorted(by_lang.items())},
        "global_gaps": dict(sorted(global_gaps.items())),
        "exercise_groups_by_type": dict(sorted(exercise_types.items())),
        "level_review": dict(sorted(level_review.items())),
        "lessons": lessons,
    }


def render_markdown(report: dict) -> str:
    lines = [
        "# NAIRA LINGUA — Auditoría de cobertura de lecciones",
        "",
        f"Lecciones auditadas: {report['total_lessons']}",
        f"Idiomas: {len(report['languages'])}",
        "",
        "## Resumen por idioma",
        "",
        "| Idioma | Lecciones | Con huecos | Locales de título ausentes | Locales de objetivos ausentes | Locales de explicación ausentes | Lecciones sin ejercicios | Lecciones sin nivel |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for lang, counts in report["by_language"].items():
        lines.append(
            f"| {lang} | {counts.get('lessons', 0)} | {counts.get('lessons_with_gaps', 0)} "
            f"| {counts.get('missing_title', 0)} | {counts.get('missing_objectives', 0)} "
            f"| {counts.get('missing_explanation', 0)} | {counts.get('missing_exercises', 0)} "
            f"| {counts.get('missing_level', 0)} |"
        )
    lines += ["", "## Tipos de ejercicios", ""]
    if report["exercise_groups_by_type"]:
        for kind, count in report["exercise_groups_by_type"].items():
            lines.append(f"- {kind}: {count} grupos")
    else:
        lines.append("- No hay grupos de ejercicios.")
    lines += ["", "## Estado de revisión de niveles", ""]
    for state, count in report.get("level_review", {}).items():
        lines.append(f"- {state}: {count} lecciones")
    lines += [
        "",
        "## Interpretación",
        "",
        "Este informe detecta cobertura y estructura; no certifica naturalidad, corrección gramatical, calidad de traducción ni adecuación cultural. Los huecos localizados deben completarse con contenido estático revisado. No se deben generar traducciones en tiempo de build ni elevar propuestas a verified automáticamente.",
        "",
    ]
    return "\n".join(lines)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", nargs="?", default=".")
    parser.add_argument("--format", choices=("json", "markdown"), default="markdown")
    parser.add_argument("--output")
    args = parser.parse_args(argv)
    report = collect_report(args.repo)
    rendered = json.dumps(report, ensure_ascii=False, indent=2) + "\n" if args.format == "json" else render_markdown(report)
    if args.output:
        destination = Path(args.output)
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(rendered, encoding="utf-8", newline="\n")
        print(f"Informe guardado: {destination} ({report['total_lessons']} lecciones)")
    else:
        print(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
