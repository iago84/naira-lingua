"""Validación estructural y pedagógica determinista del corpus de lecciones."""
from __future__ import annotations

import sys
import unicodedata
from pathlib import Path
from . import common

LESSON_REQUIRED = ("id", "lang", "unit", "lesson", "title", "dialogue", "tables")
EXERCISE_TYPES = {"choice", "typing", "listening", "matching", "ordering"}
CEFR_LEVELS = {"A1", "A2", "B1", "B2", "C1", "C2"}
REVIEW_STATES = {"draft", "needs_review", "verified"}


def _key(value):
    return unicodedata.normalize("NFC", str(value or "")).strip().casefold()


def validate_lesson(
    lesson: dict,
    known_concepts: set[str] | None = None,
    known_lesson_ids: set[str] | None = None,
) -> list[str]:
    errors: list[str] = []
    lesson_id = str(lesson.get("id") or "?")
    for field in LESSON_REQUIRED:
        if field not in lesson or lesson[field] is None:
            errors.append(f"lección {lesson_id}: falta '{field}'")

    if not isinstance(lesson.get("title"), (str, dict)) or not lesson.get("title"):
        errors.append(f"lección {lesson_id}: title debe ser texto o mapa localizado")
    elif isinstance(lesson.get("title"), dict) and not any(
        isinstance(value, str) and value.strip() for value in lesson["title"].values()
    ):
        errors.append(f"lección {lesson_id}: title no contiene traducciones")

    level = lesson.get("level")
    if level and level not in CEFR_LEVELS:
        errors.append(f"lección {lesson_id}: nivel CEFR inválido '{level}'")
    level_review = lesson.get("level_review")
    if level_review and level_review not in REVIEW_STATES:
        errors.append(f"lección {lesson_id}: level_review inválido '{level_review}'")
    if level and not level_review:
        errors.append(f"lección {lesson_id}: nivel sin estado de revisión")

    concepts = lesson.get("concepts") or []
    if not isinstance(concepts, list):
        errors.append(f"lección {lesson_id}: concepts debe ser una lista")
        concepts = []
    if len(concepts) != len(set(concepts)):
        errors.append(f"lección {lesson_id}: concepts contiene referencias duplicadas")

    prerequisites = lesson.get("prerequisites") or []
    if not isinstance(prerequisites, list):
        errors.append(f"lección {lesson_id}: prerequisites debe ser una lista")
        prerequisites = []
    if lesson_id in prerequisites:
        errors.append(f"lección {lesson_id}: no puede ser prerrequisito de sí misma")
    if len(prerequisites) != len(set(prerequisites)):
        errors.append(f"lección {lesson_id}: prerequisites contiene duplicados")
    if known_lesson_ids is not None:
        for prerequisite in prerequisites:
            if prerequisite not in known_lesson_ids:
                errors.append(
                    f"lección {lesson_id}: prerrequisito desconocido '{prerequisite}'"
                )

    for concept_id in concepts:
        if known_concepts is not None and concept_id not in known_concepts:
            errors.append(f"lección {lesson_id}: concepto desconocido '{concept_id}'")

    dialogue = lesson.get("dialogue") or []
    for index, line in enumerate(dialogue):
        if not isinstance(line, dict):
            errors.append(f"lección {lesson_id}: diálogo[{index}] no es un objeto")
            continue
        if not line.get("speaker"):
            errors.append(f"lección {lesson_id}: diálogo[{index}] sin speaker")
        texts = [
            value for key, value in line.items()
            if key not in {"speaker", "concept", "translit", "sourceTranslit"}
            and isinstance(value, str) and value.strip()
        ]
        if not texts:
            errors.append(f"lección {lesson_id}: diálogo[{index}] sin texto")
        concept_id = line.get("concept")
        if concept_id and known_concepts is not None and concept_id not in known_concepts:
            errors.append(
                f"lección {lesson_id}: diálogo[{index}] referencia concepto desconocido '{concept_id}'"
            )

    for index, table in enumerate(lesson.get("tables") or []):
        columns = table.get("columns", [])
        rows = table.get("rows", [])
        if not isinstance(columns, list) or not columns:
            errors.append(f"lección {lesson_id}: tabla[{index}] sin columnas")
            continue
        for row_index, row in enumerate(rows):
            if not isinstance(row, list) or len(row) != len(columns):
                errors.append(
                    f"lección {lesson_id}: tabla[{index}] fila[{row_index}] no coincide con columnas"
                )

    for exercise_index, exercise in enumerate(lesson.get("exercises") or []):
        if not isinstance(exercise, dict):
            errors.append(f"lección {lesson_id}: ejercicio[{exercise_index}] no es un objeto")
            continue
        exercise_type = exercise.get("type", "choice")
        if exercise_type not in EXERCISE_TYPES:
            errors.append(
                f"lección {lesson_id}: ejercicio[{exercise_index}] tipo desconocido '{exercise_type}'"
            )
            continue
        items = exercise.get("items")
        if not isinstance(items, list) or not items:
            errors.append(f"lección {lesson_id}: ejercicio[{exercise_index}] sin items")
            continue

        for item_index, item in enumerate(items):
            tag = f"lección {lesson_id}: ejercicio[{exercise_index}] item[{item_index}]"
            if not isinstance(item, dict):
                errors.append(f"{tag} no es un objeto")
                continue
            if not str(item.get("prompt") or item.get("concept") or "").strip():
                errors.append(f"{tag} sin prompt ni concepto")
            concept_id = item.get("concept")
            if concept_id and known_concepts is not None and concept_id not in known_concepts:
                errors.append(f"{tag} referencia concepto desconocido '{concept_id}'")

            if exercise_type in {"choice", "listening"}:
                options = item.get("options")
                answer = item.get("answer")
                if not isinstance(options, list) or len(options) < 2:
                    errors.append(f"{tag} necesita al menos dos opciones")
                    continue
                normalized = [_key(option) for option in options]
                if any(not value for value in normalized):
                    errors.append(f"{tag} contiene opciones vacías")
                if len(normalized) != len(set(normalized)):
                    errors.append(f"{tag} contiene distractores duplicados")
                if answer is None or _key(answer) not in normalized:
                    errors.append(f"{tag} respuesta ausente de las opciones")

            elif exercise_type == "typing":
                answers = item.get("answers")
                if answers is None:
                    answers = [item.get("answer")] if item.get("answer") is not None else []
                if not isinstance(answers, list) or not any(
                    isinstance(answer, str) and answer.strip() for answer in answers
                ):
                    errors.append(f"{tag} necesita answer o answers no vacíos")

            elif exercise_type == "matching":
                pairs = item.get("pairs")
                if not isinstance(pairs, list) or len(pairs) < 2:
                    errors.append(f"{tag} necesita al menos dos parejas")
                    continue
                left = [_key(pair.get("left")) for pair in pairs if isinstance(pair, dict)]
                right = [_key(pair.get("right")) for pair in pairs if isinstance(pair, dict)]
                if len(left) != len(pairs) or len(right) != len(pairs):
                    errors.append(f"{tag} contiene parejas incompletas")
                elif any(not value for value in left + right):
                    errors.append(f"{tag} contiene valores vacíos")
                elif len(left) != len(set(left)) or len(right) != len(set(right)):
                    errors.append(f"{tag} contiene asociaciones duplicadas o ambiguas")

            elif exercise_type == "ordering":
                tokens = item.get("tokens") or item.get("options") or []
                answer = item.get("answer") or item.get("order") or []
                normalized_tokens = [_key(value) for value in tokens]
                normalized_answer = [_key(value) for value in answer]
                if len(tokens) < 2 or any(not value for value in normalized_tokens):
                    errors.append(f"{tag} necesita al menos dos tokens no vacíos")
                elif len(normalized_tokens) != len(set(normalized_tokens)):
                    errors.append(f"{tag} contiene tokens duplicados")
                if sorted(normalized_tokens) != sorted(normalized_answer):
                    errors.append(f"{tag} answer/order debe ser una permutación exacta de tokens")

    return errors


def validate_prerequisite_graph(lessons: list[tuple[str, dict]]) -> list[str]:
    """Detecta ciclos en los prerrequisitos dentro de cada idioma."""
    graph = {}
    for lang, lesson in lessons:
        lesson_id = str(lesson.get("id") or "")
        if lesson_id:
            graph[(lang, lesson_id)] = [
                (lang, str(value)) for value in (lesson.get("prerequisites") or [])
            ]
    visiting, visited, errors = set(), set(), []

    def visit(node, trail):
        if node in visiting:
            cycle = trail[trail.index(node):] + [node] if node in trail else trail + [node]
            rendered = " -> ".join(f"{lang}:{lesson_id}" for lang, lesson_id in cycle)
            errors.append(f"ciclo de prerrequisitos: {rendered}")
            return
        if node in visited:
            return
        visiting.add(node)
        for dependency in graph.get(node, []):
            if dependency in graph:
                visit(dependency, trail + [node])
        visiting.remove(node)
        visited.add(node)

    for node in graph:
        visit(node, [])
    return errors


def run(corpus_dir) -> int:
    root = Path(corpus_dir)
    langs_dir = root / "languages"
    concepts_file = root / "concepts.jsonl"
    known_concepts = None
    if concepts_file.exists():
        known_concepts = {
            row.get("id") for row in common.read_jsonl(concepts_file) if row.get("id")
        }

    lesson_files = []
    if langs_dir.exists():
        for lang_dir in sorted(path for path in langs_dir.iterdir() if path.is_dir()):
            lesson_dir = lang_dir / "lessons"
            if lesson_dir.exists():
                lesson_files.extend((lang_dir.name, path) for path in sorted(lesson_dir.glob("*.json")))

    ids_by_lang: dict[str, set[str]] = {}
    loaded = []
    errors = []
    for lang, path in lesson_files:
        lesson = common.read_json(path, default={})
        lesson_id = str(lesson.get("id") or path.stem)
        ids = ids_by_lang.setdefault(lang, set())
        if lesson_id in ids:
            errors.append(f"{lang}: id de lección duplicado '{lesson_id}'")
        ids.add(lesson_id)
        if lesson.get("lang") != lang:
            errors.append(f"{path}: lang '{lesson.get('lang')}' no coincide con carpeta '{lang}'")
        loaded.append((lang, path, lesson))

    for lang, path, lesson in loaded:
        errors.extend(validate_lesson(lesson, known_concepts, ids_by_lang.get(lang, set())))
    errors.extend(validate_prerequisite_graph([(lang, lesson) for lang, _, lesson in loaded]))

    for error in errors:
        print("ERROR:", error)
    print(f"lecciones: {len(loaded)} archivos en {len(ids_by_lang)} idiomas")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(run(sys.argv[1] if len(sys.argv) > 1 else "corpus"))
