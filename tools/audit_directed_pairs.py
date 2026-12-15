"""Read-only audit of all active directed language pairs in the lesson corpus.

This tool checks deterministic structural consistency and pair-field coverage.
It does not certify translation quality, grammar, cultural suitability, or audio
pronunciation. Those require qualified human review.
"""
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path


def load_active_languages(repo: Path) -> list[str]:
    codes = []
    root = repo / "corpus" / "languages"
    for folder in sorted(root.iterdir()):
        descriptor = folder / "language.json"
        if not descriptor.is_file():
            continue
        try:
            data = json.loads(descriptor.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, json.JSONDecodeError):
            continue
        if isinstance(data, dict) and data.get("status") == "active":
            codes.append(folder.name)
    return codes


def _issue(items: list[dict], severity: str, code: str, path: str,
           message: str, **extra) -> None:
    row = {"severity": severity, "code": code, "path": path, "message": message}
    row.update(extra)
    items.append(row)


def audit_lesson(lesson: dict, target: str, sources: list[str],
                 path: str) -> tuple[dict, list[dict]]:
    issues: list[dict] = []
    dialogue = lesson.get("dialogue")
    if not isinstance(dialogue, list):
        dialogue = []
        _issue(issues, "error", "dialogue_invalid", path,
               "dialogue debe ser una lista")

    pair_stats = {}
    for source in sources:
        if source == target:
            continue
        complete = 0
        missing = 0
        for index, line in enumerate(dialogue):
            if not isinstance(line, dict):
                missing += 1
                continue
            source_text = line.get(source)
            target_text = line.get(target)
            if isinstance(source_text, str) and source_text.strip() and isinstance(target_text, str) and target_text.strip():
                complete += 1
            else:
                missing += 1
                absent = []
                if not isinstance(source_text, str) or not source_text.strip():
                    absent.append(source)
                if not isinstance(target_text, str) or not target_text.strip():
                    absent.append(target)
                _issue(issues, "warning", "pair_text_missing", path,
                       f"Fila de diálogo {index} sin texto para: {', '.join(absent)}",
                       source=source, target=target, row=index)
        pair_stats[source] = {
            "dialogue_rows": len(dialogue),
            "complete_rows": complete,
            "incomplete_rows": missing,
        }

    lesson_lang = lesson.get("lang")
    if lesson_lang != target:
        _issue(issues, "error", "lesson_language_mismatch", path,
               f"lang={lesson_lang!r} no coincide con carpeta {target!r}")

    groups = lesson.get("exercises")
    if not isinstance(groups, list):
        _issue(issues, "error", "exercises_invalid", path,
               "exercises debe ser una lista")
        groups = []

    concept_rows = {
        row.get("concept"): row for row in dialogue
        if isinstance(row, dict) and isinstance(row.get("concept"), str)
    }
    exercise_counts = Counter()
    exercise_items = 0

    for group_index, group in enumerate(groups):
        if not isinstance(group, dict):
            _issue(issues, "error", "exercise_group_invalid", path,
                   f"Grupo {group_index} no es un objeto")
            continue
        kind = group.get("type", "choice")
        exercise_counts[str(kind)] += 1
        title = group.get("title")
        if isinstance(title, dict) and target not in title:
            _issue(issues, "warning", "exercise_title_missing_target_locale", path,
                   f"El título del ejercicio {group_index} no contiene locale {target}",
                   exercise_type=kind)
        items = group.get("items")
        if not isinstance(items, list):
            _issue(issues, "error", "exercise_items_invalid", path,
                   f"items del grupo {group_index} debe ser una lista")
            continue
        for item_index, item in enumerate(items):
            exercise_items += 1
            if not isinstance(item, dict):
                _issue(issues, "error", "exercise_item_invalid", path,
                       f"Item {group_index}:{item_index} no es un objeto")
                continue
            label = f"{group_index}:{item_index}"
            options = item.get("options")
            answer = item.get("answer")
            if isinstance(options, list):
                if answer is not None and answer not in options:
                    _issue(issues, "error", "answer_not_in_options", path,
                           f"Respuesta ausente de options en item {label}",
                           exercise_type=kind, item=label)
                normalized = [str(option).strip() for option in options]
                if len(normalized) != len(set(normalized)):
                    _issue(issues, "warning", "duplicate_options", path,
                           f"Opciones duplicadas en item {label}",
                           exercise_type=kind, item=label)
            if kind == "ordering":
                tokens = item.get("tokens")
                if isinstance(tokens, list) and isinstance(answer, list):
                    if Counter(tokens) != Counter(answer):
                        _issue(issues, "error", "ordering_answer_mismatch", path,
                               f"tokens y answer no contienen los mismos elementos en item {label}",
                               item=label)
            if kind == "matching":
                pairs = item.get("pairs")
                if isinstance(pairs, list):
                    seen = set()
                    for pair_index, pair in enumerate(pairs):
                        if not isinstance(pair, dict) or not str(pair.get("left", "")).strip() or not str(pair.get("right", "")).strip():
                            _issue(issues, "error", "matching_pair_incomplete", path,
                                   f"Pareja {pair_index} incompleta en item {label}")
                            continue
                        key = (pair["left"], pair["right"])
                        if key in seen:
                            _issue(issues, "warning", "matching_pair_duplicate", path,
                                   f"Pareja duplicada en item {label}")
                        seen.add(key)
            audio_lang = item.get("audioLang")
            audio_text = item.get("audioText")
            if audio_lang is not None or audio_text is not None:
                if not isinstance(audio_lang, str) or not isinstance(audio_text, str) or not audio_text.strip():
                    _issue(issues, "error", "audio_metadata_incomplete", path,
                           f"audioLang/audioText incompletos en item {label}")
                else:
                    concept = item.get("concept")
                    source_row = concept_rows.get(concept)
                    if source_row and isinstance(source_row.get(audio_lang), str):
                        expected = source_row[audio_lang].strip()
                        if audio_text.strip() != expected:
                            _issue(issues, "warning", "audio_text_concept_mismatch", path,
                                   f"audioText no coincide con dialogue[{audio_lang}] para {concept}",
                                   item=label, audio_lang=audio_lang)

    return {
        "path": path,
        "target_language": target,
        "lesson_id": lesson.get("id"),
        "dialogue_rows": len(dialogue),
        "exercise_groups": sum(exercise_counts.values()),
        "exercise_items": exercise_items,
        "exercise_types": dict(sorted(exercise_counts.items())),
        "pair_coverage": pair_stats,
    }, issues


def collect_report(repo_dir: str | Path) -> dict:
    repo = Path(repo_dir)
    active = load_active_languages(repo)
    lessons_report = []
    issues: list[dict] = []
    pair_totals = {
        (source, target): {"lessons": 0, "dialogue_rows": 0,
                           "complete_rows": 0, "incomplete_rows": 0}
        for target in active for source in active if source != target
    }
    language_counts = {}

    for target in active:
        lesson_dir = repo / "corpus" / "languages" / target / "lessons"
        files = sorted(lesson_dir.glob("*.json")) if lesson_dir.is_dir() else []
        language_counts[target] = {"lesson_files": len(files), "readable_lessons": 0}
        if not lesson_dir.is_dir():
            _issue(issues, "error", "lessons_directory_missing",
                   f"corpus/languages/{target}/lessons", "Falta la carpeta lessons")
            continue
        for file in files:
            rel = file.relative_to(repo).as_posix()
            try:
                lesson = json.loads(file.read_text(encoding="utf-8"))
            except (OSError, UnicodeError, json.JSONDecodeError) as exc:
                _issue(issues, "error", "lesson_json_invalid", rel, str(exc))
                continue
            if not isinstance(lesson, dict):
                _issue(issues, "error", "lesson_not_object", rel,
                       "La lección debe ser un objeto JSON")
                continue
            language_counts[target]["readable_lessons"] += 1
            item, found = audit_lesson(lesson, target, active, rel)
            lessons_report.append(item)
            issues.extend(found)
            for source, stats in item["pair_coverage"].items():
                total = pair_totals[(source, target)]
                total["lessons"] += 1
                total["dialogue_rows"] += stats["dialogue_rows"]
                total["complete_rows"] += stats["complete_rows"]
                total["incomplete_rows"] += stats["incomplete_rows"]

    pairs = []
    for (source, target), stats in sorted(pair_totals.items()):
        rows = stats["dialogue_rows"]
        pairs.append({
            "source": source, "target": target, **stats,
            "coverage_percent": round(100 * stats["complete_rows"] / rows, 2) if rows else None,
        })
    severity = Counter(issue["severity"] for issue in issues)
    issue_codes = Counter(issue["code"] for issue in issues)
    return {
        "schema_version": 1,
        "audit_type": "deterministic_directed_pair_structure",
        "active_languages": active,
        "directed_pair_count": len(pairs),
        "lesson_count": len(lessons_report),
        "language_counts": language_counts,
        "pair_matrix": pairs,
        "issue_summary": {
            "by_severity": dict(sorted(severity.items())),
            "by_code": dict(sorted(issue_codes.items())),
            "total": len(issues),
        },
        "issues": issues,
        "lessons": lessons_report,
        "limitations": [
            "No certifica traducción, gramática, naturalidad, adecuación cultural ni pronunciación.",
            "La cobertura mide presencia de texto en ambos campos del diálogo, no equivalencia semántica.",
            "La dirección pedagógica de typing requiere un contrato editorial explícito; no se infiere automáticamente.",
            "Los pares matching no se comparan semánticamente porque el esquema no etiqueta el idioma de cada lado.",
        ],
    }


def render_markdown(report: dict) -> str:
    lines = [
        "# NAIRA-LINGUA — Auditoría de pares dirigidos",
        "",
        f"- Idiomas activos: {len(report['active_languages'])} ({', '.join(report['active_languages'])})",
        f"- Pares dirigidos examinados: {report['directed_pair_count']}",
        f"- Archivos de lección legibles: {report['lesson_count']}",
        f"- Incidencias deterministas: {report['issue_summary']['total']}",
        "",
        "## Matriz de cobertura",
        "",
        "| Origen | Destino | Lecciones | Filas diálogo | Filas completas | Filas incompletas | Cobertura |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    for pair in report["pair_matrix"]:
        coverage = "N/D" if pair["coverage_percent"] is None else f"{pair['coverage_percent']:.2f}%"
        lines.append(
            f"| {pair['source']} | {pair['target']} | {pair['lessons']} "
            f"| {pair['dialogue_rows']} | {pair['complete_rows']} "
            f"| {pair['incomplete_rows']} | {coverage} |"
        )
    lines += ["", "## Incidencias por tipo", ""]
    for code, count in report["issue_summary"]["by_code"].items():
        lines.append(f"- {code}: {count}")
    lines += ["", "## Límites de esta auditoría", ""]
    lines.extend(f"- {limitation}" for limitation in report["limitations"])
    lines += ["", "Este informe es de diagnóstico; no modifica el corpus ni certifica calidad lingüística.", ""]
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
        print(f"Informe guardado: {destination}")
    else:
        print(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
