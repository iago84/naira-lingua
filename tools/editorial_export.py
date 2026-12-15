"""Export pair-specific editorial review workbooks and CSV sheets.

The corpus remains canonical and this exporter is strictly read-only. Exercises
are read from the target-language lesson pack; source/target text is aligned by
concept and lesson id. Structural diagnostics are suggestions, never linguistic
verdicts.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
from pathlib import Path
from typing import Any

from .language_registry import load_descriptors

SHEET_FIELDS = {
    "LECCIONES": ["item_id", "lesson_id", "unit", "lesson", "level", "title_source", "title_target", "objectives_source", "objectives_target", "explanation_source", "explanation_target", "editorial_status"],
    "VOCABULARIO": ["item_id", "lesson_id", "concept", "source_text", "target_text", "target_transliteration", "target_ipa", "target_review", "notes"],
    "FLASHCARDS": ["item_id", "lesson_id", "concept", "front", "back", "transliteration", "ipa", "speaker", "editorial_status", "raw_item"],
    "QUIZ": ["item_id", "lesson_id", "exercise_type", "exercise_title", "concept", "prompt", "expected_answer", "options", "instruction", "audio_text", "editorial_status", "raw_item"],
    "DIALOGOS": ["item_id", "lesson_id", "concept", "speaker", "source_text", "target_text", "target_transliteration", "editorial_status", "raw_item"],
    "LISTENING": ["item_id", "lesson_id", "concept", "prompt", "expected_answer", "options", "audio_lang", "audio_text", "instruction", "editorial_status", "raw_item"],
    "MATCHING": ["item_id", "lesson_id", "concept", "pairs", "editorial_status", "raw_item"],
    "ORDERING": ["item_id", "lesson_id", "concept", "tokens", "expected_answer", "editorial_status", "raw_item"],
    "WRITING": ["item_id", "lesson_id", "concept", "prompt", "expected_answer", "accepted_answers", "editorial_status", "raw_item"],
    "OTROS": ["item_id", "lesson_id", "exercise_type", "exercise_title", "concept", "raw_item", "editorial_status"],
    "ISSUES": ["issue_id", "lesson_id", "item_id", "severity", "issue_type", "description", "evidence", "editorial_status"],
    "REVIEW": ["item_id", "lesson_id", "source_language", "target_language", "editorial_status", "issue_type", "target_field", "correction", "reviewer_notes", "reviewer", "reviewed_at"],
}
TYPE_TO_SHEET = {
    "choice": "QUIZ", "quiz": "QUIZ", "flashcards": "FLASHCARDS",
    "listening": "LISTENING", "matching": "MATCHING",
    "ordering": "ORDERING", "typing": "WRITING",
}
INITIAL_STATUS = "PENDING"


def _json(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, (dict, list)):
        return json.dumps(value, ensure_ascii=False, sort_keys=True)
    return str(value)


def _lesson_files(root: Path, lang: str) -> dict[str, Path]:
    folder = root / "corpus" / "languages" / lang / "lessons"
    return {path.name: path for path in sorted(folder.glob("*.json"))} if folder.is_dir() else {}


def _localized(value: Any, lang: str) -> str:
    if isinstance(value, dict):
        return _json(value.get(lang, ""))
    if isinstance(value, list):
        return _json(value)
    return _json(value)


def _load_terms(root: Path, lang: str) -> dict[str, dict]:
    path = root / "corpus" / "languages" / lang / "terms.jsonl"
    result: dict[str, dict] = {}
    if not path.is_file():
        return result
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        concept = row.get("concept")
        if not concept:
            continue
        current = result.get(concept)
        if current is None or (row.get("review") == "verified" and current.get("review") != "verified"):
            result[concept] = row
    return result


def collect_pair(root: str | Path, source: str, target: str) -> dict[str, Any]:
    """Collect a read-only editorial package for one directed language pair."""
    root = Path(root)
    if source == target:
        raise ValueError("source and target languages must be different")
    descriptors = {row["code"]: row for row in load_descriptors(root)}
    for code in (source, target):
        if code not in descriptors or descriptors[code].get("status") != "active":
            raise ValueError(f"language is not active or not registered: {code}")

    source_files = _lesson_files(root, source)
    target_files = _lesson_files(root, target)
    source_terms = _load_terms(root, source)
    target_terms = _load_terms(root, target)
    sheets: dict[str, list[dict]] = {name: [] for name in SHEET_FIELDS}
    issues: list[dict] = []
    lesson_count = 0

    for filename, target_path in target_files.items():
        target_lesson = json.loads(target_path.read_text(encoding="utf-8"))
        source_path = source_files.get(filename)
        source_lesson = json.loads(source_path.read_text(encoding="utf-8")) if source_path else {}
        lesson_id = str(target_lesson.get("id") or f"{target}-{filename[:-5]}")
        lesson_count += 1
        source_title = _localized(source_lesson.get("title"), source)
        target_title = _localized(target_lesson.get("title"), target)
        lesson_row = {
            "item_id": f"{lesson_id}:lesson", "lesson_id": lesson_id,
            "unit": target_lesson.get("unit", ""), "lesson": target_lesson.get("lesson", ""),
            "level": target_lesson.get("level", ""), "title_source": source_title,
            "title_target": target_title,
            "objectives_source": _localized(source_lesson.get("objectives"), source),
            "objectives_target": _localized(target_lesson.get("objectives"), target),
            "explanation_source": _localized(source_lesson.get("explanation"), source),
            "explanation_target": _localized(target_lesson.get("explanation"), target),
            "editorial_status": INITIAL_STATUS,
        }
        sheets["LECCIONES"].append(lesson_row)
        if not source_path:
            issues.append(_issue(lesson_id, "", "warning", "missing_source_lesson",
                                 f"No existe el archivo homólogo en {source}.", filename))
        else:
            source_concepts = set(source_lesson.get("concepts", []))
            target_concepts = set(target_lesson.get("concepts", []))
            if source_concepts != target_concepts:
                issues.append(_issue(lesson_id, "", "warning", "concept_set_mismatch",
                                     "Los conjuntos de conceptos difieren entre los paquetes de origen y destino.",
                                     f"source_only={sorted(source_concepts-target_concepts)}; target_only={sorted(target_concepts-source_concepts)}"))

        seen: set[str] = set()
        for index, row in enumerate(target_lesson.get("dialogue", []), 1):
            concept = row.get("concept", "")
            item_id = f"{lesson_id}:dialogue:{index:03d}"
            source_text, target_text = row.get(source, ""), row.get(target, "")
            target_term = target_terms.get(concept, {})
            if concept in seen:
                issues.append(_issue(lesson_id, item_id, "warning", "duplicate_dialogue_concept",
                                     "El concepto aparece más de una vez en el diálogo.", concept))
            seen.add(concept)
            sheets["DIALOGOS"].append({
                "item_id": item_id, "lesson_id": lesson_id, "concept": concept,
                "speaker": row.get("speaker", ""), "source_text": source_text,
                "target_text": target_text, "target_transliteration": row.get("translit", ""),
                "editorial_status": INITIAL_STATUS, "raw_item": _json(row),
            })
            if source_text and target_text:
                sheets["FLASHCARDS"].append({
                    "item_id": f"{item_id}:card", "lesson_id": lesson_id, "concept": concept,
                    "front": source_text, "back": target_text,
                    "transliteration": row.get("translit", ""), "ipa": target_term.get("ipa", ""),
                    "speaker": row.get("speaker", ""), "editorial_status": INITIAL_STATUS,
                    "raw_item": _json(row),
                })
            elif concept:
                issues.append(_issue(lesson_id, item_id, "warning", "missing_pair_text",
                                     "Falta el texto de origen o destino en una línea del diálogo.",
                                     f"{source}={source_text!r}; {target}={target_text!r}"))

        for table_index, table in enumerate(target_lesson.get("tables", []), 1):
            columns = table.get("columns", [])
            if source not in columns or target not in columns:
                continue
            si, ti = columns.index(source), columns.index(target)
            for row_index, values in enumerate(table.get("rows", []), 1):
                if len(values) <= max(si, ti):
                    continue
                source_text, target_text = values[si], values[ti]
                concept = ""
                sheets["VOCABULARIO"].append({
                    "item_id": f"{lesson_id}:vocab:{table_index:02d}:{row_index:03d}",
                    "lesson_id": lesson_id, "concept": concept,
                    "source_text": source_text, "target_text": target_text,
                    "target_transliteration": "", "target_ipa": "", "target_review": "",
                    "notes": _json(table.get("title", "")),
                })

        for group_index, group in enumerate(target_lesson.get("exercises", []), 1):
            exercise_type = str(group.get("type", "unknown")).lower()
            sheet = TYPE_TO_SHEET.get(exercise_type)
            if not sheet:
                sheet = "OTROS"
            exercise_title = _localized(group.get("title"), target)
            for item_index, item in enumerate(group.get("items", []), 1):
                item_id = f"{lesson_id}:{exercise_type}:{group_index:02d}:{item_index:03d}"
                record = {
                    "item_id": item_id, "lesson_id": lesson_id, "exercise_type": exercise_type,
                    "exercise_title": exercise_title, "concept": item.get("concept", ""),
                    "prompt": item.get("prompt", ""), "expected_answer": _json(item.get("answer", "")),
                    "options": _json(item.get("options", [])), "instruction": item.get("instruction", ""),
                    "audio_text": item.get("audioText", ""), "editorial_status": INITIAL_STATUS,
                    "pairs": _json(item.get("pairs", [])), "tokens": _json(item.get("tokens", [])),
                    "accepted_answers": _json(item.get("answers", [])),
                    "audio_lang": item.get("audioLang", ""), "raw_item": _json(item),
                }
                if sheet == "OTROS":
                    sheets[sheet].append({k: record.get(k, "") for k in SHEET_FIELDS[sheet]})
                elif sheet == "FLASHCARDS":
                    sheets[sheet].append({
                        "item_id": item_id, "lesson_id": lesson_id, "concept": item.get("concept", ""),
                        "front": item.get("prompt", ""), "back": _json(item.get("answer", "")),
                        "transliteration": item.get("answerTranslit", ""), "ipa": item.get("ipa", ""),
                        "speaker": item.get("speaker", ""), "editorial_status": INITIAL_STATUS,
                        "raw_item": _json(item),
                    })
                elif sheet == "QUIZ":
                    sheets[sheet].append({k: record.get(k, "") for k in SHEET_FIELDS[sheet]})
                elif sheet == "LISTENING":
                    sheets[sheet].append({k: record.get(k, "") for k in SHEET_FIELDS[sheet]})
                elif sheet == "MATCHING":
                    sheets[sheet].append({k: record.get(k, "") for k in SHEET_FIELDS[sheet]})
                elif sheet == "ORDERING":
                    sheets[sheet].append({k: record.get(k, "") for k in SHEET_FIELDS[sheet]})
                elif sheet == "WRITING":
                    sheets[sheet].append({k: record.get(k, "") for k in SHEET_FIELDS[sheet]})
                if exercise_type in ("choice", "quiz") and item.get("answer") not in item.get("options", []):
                    issues.append(_issue(lesson_id, item_id, "error", "answer_not_in_options",
                                         "La respuesta esperada no aparece entre las opciones.",
                                         f"answer={item.get('answer')!r}; options={item.get('options', [])!r}"))
                if not item.get("concept"):
                    issues.append(_issue(lesson_id, item_id, "warning", "missing_concept",
                                         "El ejercicio no tiene concepto asociado.", exercise_type))
                if not item.get("prompt") and exercise_type not in ("matching", "ordering"):
                    issues.append(_issue(lesson_id, item_id, "warning", "missing_prompt",
                                         "El ejercicio no tiene enunciado explícito.", exercise_type))
                if "answer" not in item and exercise_type not in ("matching",):
                    issues.append(_issue(lesson_id, item_id, "warning", "missing_answer",
                                         "El ejercicio no tiene respuesta esperada.", exercise_type))

        # Source/target terms are useful as a second vocabulary view when lesson
        # tables are not explicitly aligned to this directed pair.
        existing = {(r["source_text"], r["target_text"]) for r in sheets["VOCABULARIO"] if r["lesson_id"] == lesson_id}
        for concept in target_lesson.get("concepts", []):
            left, right = source_terms.get(concept, {}), target_terms.get(concept, {})
            pair = (left.get("term", ""), right.get("term", ""))
            if pair[0] and pair[1] and pair not in existing:
                sheets["VOCABULARIO"].append({
                    "item_id": f"{lesson_id}:term:{len(sheets['VOCABULARIO'])+1:04d}",
                    "lesson_id": lesson_id, "concept": concept,
                    "source_text": pair[0], "target_text": pair[1],
                    "target_transliteration": right.get("translit", ""),
                    "target_ipa": right.get("ipa", ""), "target_review": right.get("review", ""),
                    "notes": "Aligned by canonical concept id; verify natural usage in context.",
                })

    sheets["ISSUES"] = issues
    sheets["REVIEW"] = [{
        "item_id": row["item_id"], "lesson_id": row["lesson_id"],
        "source_language": source, "target_language": target,
        "editorial_status": INITIAL_STATUS, "issue_type": "", "target_field": "", "correction": "",
        "reviewer_notes": "", "reviewer": "", "reviewed_at": "",
    } for name, rows in sheets.items() if name not in ("ISSUES", "REVIEW", "VOCABULARIO") for row in rows]
    return {
        "schema_version": 1, "source_language": source, "target_language": target,
        "source_name": descriptors[source]["name"], "target_name": descriptors[target]["name"],
        "lesson_count": lesson_count, "sheets": sheets,
        "summary": {name: len(rows) for name, rows in sheets.items()},
        "policy": "read-only export; no corpus mutation; structural diagnostics are not linguistic verdicts",
    }


def _issue(lesson_id: str, item_id: str, severity: str, issue_type: str,
           description: str, evidence: str) -> dict:
    key = f"{lesson_id}:{item_id}:{issue_type}"
    return {"issue_id": key, "lesson_id": lesson_id, "item_id": item_id,
            "severity": severity, "issue_type": issue_type, "description": description,
            "evidence": evidence, "editorial_status": "PENDING"}


def write_csv_package(package: dict, output: Path) -> list[Path]:
    output.mkdir(parents=True, exist_ok=True)
    written = []
    prefix = f"{package['source_language'].upper()}-{package['target_language'].upper()}"
    for sheet_name, rows in package["sheets"].items():
        if not rows:
            continue
        path = output / f"{prefix}_{sheet_name.lower()}.csv"
        with path.open("w", encoding="utf-8-sig", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=SHEET_FIELDS[sheet_name], extrasaction="ignore")
            writer.writeheader()
            writer.writerows(rows)
        written.append(path)
    return written


def write_xlsx_package(package: dict, output: Path) -> Path:
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill, Alignment
        from openpyxl.utils import get_column_letter
    except ImportError as exc:
        raise RuntimeError("XLSX export requires openpyxl; install it with: python -m pip install openpyxl") from exc

    output.parent.mkdir(parents=True, exist_ok=True)
    workbook = Workbook()
    summary = workbook.active
    summary.title = "00_RESUMEN"
    summary.append(["NAIRA-LINGUA · PAQUETE EDITORIAL"])
    summary.append(["Par dirigido", f"{package['source_language'].upper()} → {package['target_language'].upper()}"])
    summary.append(["Idioma de origen", package["source_name"]])
    summary.append(["Idioma de destino", package["target_name"]])
    summary.append(["Lecciones", package["lesson_count"]])
    summary.append(["Política", package["policy"]])
    summary.append([])
    summary.append(["Hoja", "Registros"])
    for name, count in package["summary"].items():
        summary.append([name, count])
    for cell in summary[1]:
        cell.font = Font(bold=True, size=14)
    summary.freeze_panes = "A8"
    for row in summary.iter_rows():
        for cell in row:
            cell.alignment = Alignment(vertical="top", wrap_text=True)

    for index, (sheet_name, rows) in enumerate(package["sheets"].items(), 1):
        ws = workbook.create_sheet(f"{index:02d}_{sheet_name}"[:31])
        fields = SHEET_FIELDS[sheet_name]
        ws.append(fields)
        for row in rows:
            ws.append([_json(row.get(field, "")) for field in fields])
        ws.freeze_panes = "A2"
        ws.auto_filter.ref = ws.dimensions
        for cell in ws[1]:
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill("solid", fgColor="24415E")
            cell.alignment = Alignment(wrap_text=True, vertical="top")
        for col_idx, field in enumerate(fields, 1):
            width = min(max(len(field) + 2, 14), 34)
            ws.column_dimensions[get_column_letter(col_idx)].width = width
        for row in ws.iter_rows(min_row=2):
            for cell in row:
                cell.alignment = Alignment(vertical="top", wrap_text=True)
    workbook.save(output)
    return output


def export_pair(root: Path, source: str, target: str, output: Path,
                formats: str = "both") -> dict:
    package = collect_pair(root, source, target)
    written: list[str] = []
    pair_dir = output / f"{source.upper()}-{target.upper()}"
    if formats in ("xlsx", "both"):
        path = write_xlsx_package(package, pair_dir / f"{source.upper()}-{target.upper()}.xlsx")
        written.append(str(path))
    if formats in ("csv", "both"):
        written.extend(str(path) for path in write_csv_package(package, pair_dir / "csv"))
    return {"source": source, "target": target, "lesson_count": package["lesson_count"],
            "summary": package["summary"], "issues": len(package["sheets"]["ISSUES"]),
            "files": written}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", nargs="?", default=".")
    parser.add_argument("--source")
    parser.add_argument("--target")
    parser.add_argument("--all", action="store_true", help="export all directed pairs among active languages")
    parser.add_argument("--format", choices=("xlsx", "csv", "both"), default="both")
    parser.add_argument("--output", default="reports/editorial")
    args = parser.parse_args(argv)
    root, output = Path(args.repo), Path(args.output)
    if args.all:
        active = sorted(row["code"] for row in load_descriptors(root) if row["status"] == "active")
        pairs = [(source, target) for source in active for target in active if source != target]
    else:
        if not args.source or not args.target:
            parser.error("provide --source and --target, or use --all")
        pairs = [(args.source, args.target)]
    results = [export_pair(root, source, target, output, args.format) for source, target in pairs]
    manifest = {
        "schema_version": 1, "pair_count": len(results),
        "lesson_count": sum(row["lesson_count"] for row in results),
        "issue_count": sum(row["issues"] for row in results),
        "pairs": [{k: v for k, v in row.items() if k != "files"} for row in results],
    }
    output.mkdir(parents=True, exist_ok=True)
    (output / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Editorial export: pairs={len(results)} lessons={manifest['lesson_count']} issues={manifest['issue_count']} output={output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
