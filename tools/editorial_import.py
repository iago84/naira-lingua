"""Safely reconcile approved editorial CSV corrections into lesson JSON.

Dry-run is the default. Applying changes requires --apply and creates backups
before writing. Only explicit APPROVED rows and whitelisted target fields apply.
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any

from .language_registry import load_descriptors

LESSON_FIELDS = {"title", "objectives", "explanation"}
DIALOGUE_FIELDS = {"target_text", "target_transliteration"}
EXERCISE_FIELDS = {"prompt", "answer", "options", "answers", "instruction",
                   "audioText", "answerTranslit"}
LIST_FIELDS = {"options", "answers"}


def _parse_correction(field: str, value: str) -> Any:
    if field in LIST_FIELDS:
        try:
            parsed = json.loads(value)
        except json.JSONDecodeError as exc:
            raise ValueError(f"{field} correction must be a JSON array") from exc
        if not isinstance(parsed, list):
            raise ValueError(f"{field} correction must be a JSON array")
        return parsed
    return value


def _find_lesson(root: Path, target: str, lesson_id: str) -> Path:
    folder = root / "corpus" / "languages" / target / "lessons"
    for path in sorted(folder.glob("*.json")):
        payload = json.loads(path.read_text(encoding="utf-8"))
        if payload.get("id") == lesson_id:
            return path
    raise ValueError(f"lesson not found for {target}/{lesson_id}")


def _locate_record(lesson: dict, item_id: str, target: str) -> tuple[dict, str]:
    parts = item_id.split(":")
    if len(parts) == 2 and parts[1] == "lesson":
        return lesson, "lesson"
    if len(parts) >= 3 and parts[1] == "dialogue":
        index = int(parts[2]) - 1
        rows = lesson.get("dialogue", [])
        if index < 0 or index >= len(rows):
            raise ValueError(f"dialogue index out of range: {item_id}")
        return rows[index], "dialogue"
    if len(parts) == 4:
        exercise_type, group_index, item_index = parts[1], int(parts[2]) - 1, int(parts[3]) - 1
        groups = lesson.get("exercises", [])
        if group_index < 0 or group_index >= len(groups):
            raise ValueError(f"exercise group index out of range: {item_id}")
        group = groups[group_index]
        if str(group.get("type", "")).lower() != exercise_type:
            raise ValueError(f"exercise type no longer matches exported item id: {item_id}")
        items = group.get("items", [])
        if item_index < 0 or item_index >= len(items):
            raise ValueError(f"exercise item index out of range: {item_id}")
        return items[item_index], "exercise"
    raise ValueError(f"unsupported or malformed item_id: {item_id}")


def build_patch(root: str | Path, csv_path: str | Path) -> dict:
    root, csv_path = Path(root), Path(csv_path)
    descriptors = {row["code"]: row for row in load_descriptors(root)}
    changes = []
    errors = []
    seen = set()
    working: dict[str, dict] = {}
    with csv_path.open(encoding="utf-8-sig", newline="") as stream:
        for line_number, row in enumerate(csv.DictReader(stream), 2):
            status = str(row.get("editorial_status", "")).strip().upper()
            if status != "APPROVED":
                continue
            target = str(row.get("target_language", "")).strip()
            lesson_id = str(row.get("lesson_id", "")).strip()
            item_id = str(row.get("item_id", "")).strip()
            field = str(row.get("target_field", "")).strip()
            correction = str(row.get("correction", ""))
            try:
                if target not in descriptors or descriptors[target].get("status") != "active":
                    raise ValueError(f"target language is not active: {target}")
                if not lesson_id or not item_id or not field or correction == "":
                    raise ValueError("approved row requires lesson_id, item_id, target_field and correction")
                path = _find_lesson(root, target, lesson_id)
                lesson = working.get(str(path))
                if lesson is None:
                    lesson = json.loads(path.read_text(encoding="utf-8"))
                record, kind = _locate_record(lesson, item_id, target)
                if kind == "lesson":
                    if field not in LESSON_FIELDS:
                        raise ValueError(f"field not allowed for lesson metadata: {field}")
                    current = record.get(field)
                    if isinstance(current, dict):
                        current[target] = correction
                    elif current is None:
                        record[field] = {target: correction}
                    else:
                        raise ValueError(f"cannot safely localize scalar lesson field: {field}")
                elif kind == "dialogue":
                    if field == "target_text":
                        record[target] = correction
                    elif field == "target_transliteration":
                        record["translit"] = correction
                    else:
                        raise ValueError(f"field not allowed for dialogue: {field}")
                else:
                    if field not in EXERCISE_FIELDS:
                        raise ValueError(f"field not allowed for exercise: {field}")
                    record[field] = _parse_correction(field, correction)
                item_parts = item_id.split(":")
                canonical_item_id = ":".join(item_parts[:3]) if kind == "dialogue" else item_id
                key = (str(path), canonical_item_id, field)
                if key in seen:
                    raise ValueError(f"duplicate approved correction for {item_id}/{field}")
                seen.add(key)
                working[str(path)] = lesson
                changes.append({"path": str(path.relative_to(root)), "item_id": item_id,
                                "target_language": target, "target_field": field,
                                "line": line_number, "lesson": lesson})
            except (ValueError, KeyError, json.JSONDecodeError) as exc:
                errors.append({"line": line_number, "item_id": item_id, "error": str(exc)})
    grouped = {str(Path(path).relative_to(root)): payload for path, payload in working.items()}
    return {
        "schema_version": 1, "mode": "approved-only",
        "approved_rows": len(changes), "error_count": len(errors),
        "errors": errors,
        "files": [{"path": path, "content": json.dumps(payload, ensure_ascii=False, indent=2) + "\n"}
                  for path, payload in sorted(grouped.items())],
        "changes": [{k: v for k, v in row.items() if k != "lesson"} for row in changes],
    }


def apply_patch(root: Path, patch: dict, backup_dir: Path) -> list[Path]:
    if patch["errors"]:
        raise ValueError("refusing to apply: resolve all invalid approved rows first")
    backup_dir.mkdir(parents=True, exist_ok=True)
    written = []
    for entry in patch["files"]:
        path = root / entry["path"]
        backup = backup_dir / entry["path"]
        backup.parent.mkdir(parents=True, exist_ok=True)
        backup.write_bytes(path.read_bytes())
        path.write_text(entry["content"], encoding="utf-8", newline="\n")
        written.append(path)
    return written


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", nargs="?", default=".")
    parser.add_argument("--input", required=True, help="CSV exported from the REVIEW worksheet")
    parser.add_argument("--report", default="reports/editorial/import-preview.json")
    parser.add_argument("--apply", action="store_true", help="write approved changes after creating backups")
    parser.add_argument("--backup-dir", default="reports/editorial/backups")
    args = parser.parse_args(argv)
    root = Path(args.repo)
    patch = build_patch(root, Path(args.input))
    report = {k: v for k, v in patch.items() if k != "files"}
    report["files"] = [{"path": row["path"]} for row in patch["files"]]
    report_path = root / args.report
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Approved corrections: {patch['approved_rows']}; errors: {patch['error_count']}; report: {report_path}")
    if args.apply:
        written = apply_patch(root, patch, root / args.backup_dir)
        print(f"Applied {len(written)} lesson file(s); backups: {root / args.backup_dir}")
    else:
        print("Dry run only. Re-run with --apply after reviewing the report.")
    return 1 if patch["errors"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
