# tests/test_validate_lessons.py
from tools import validate_lessons

GOOD = {
    "id": "fr-u1-l1", "lang": "fr", "unit": 1, "lesson": 1,
    "title": {"fr": "Salutations", "es": "Saludos"},
    "dialogue": [{"speaker": "A", "fr": "Bonjour !", "es": "¡Hola!"}],
    "tables": [{"type": "verb", "title": "être", "columns": ["persona", "presente"],
                "rows": [["je", "suis"]]}],
}


def test_valid_lesson_has_no_errors():
    assert validate_lessons.validate_lesson(GOOD) == []


def test_missing_dialogue_speaker_is_error():
    bad = dict(GOOD, dialogue=[{"fr": "Bonjour !"}])
    assert any("speaker" in error for error in validate_lessons.validate_lesson(bad))


def test_table_rows_must_match_columns():
    bad = dict(GOOD, tables=[{"type": "verb", "title": "x",
                              "columns": ["a", "b"], "rows": [["only-one"]]}])
    assert any("columnas" in error for error in validate_lessons.validate_lesson(bad))


def test_choice_requires_unique_options_and_answer_in_options():
    bad = dict(GOOD, exercises=[{"type": "choice", "items": [{
        "prompt": "Choose", "options": ["one", "one", "two"], "answer": "three"
    }]}])
    errors = validate_lessons.validate_lesson(bad)
    assert any("distractores duplicados" in error for error in errors)
    assert any("respuesta ausente" in error for error in errors)


def test_typing_requires_an_explicit_answer():
    bad = dict(GOOD, exercises=[{"type": "typing", "items": [{"prompt": "Write it"}]}])
    assert any("answer o answers" in error for error in validate_lessons.validate_lesson(bad))


def test_listening_requires_options_and_answer():
    bad = dict(GOOD, exercises=[{"type": "listening", "items": [{
        "prompt": "Listen", "options": ["a", "b"], "answer": "c"
    }]}])
    errors = validate_lessons.validate_lesson(bad)
    assert any("respuesta ausente" in error for error in errors)


def test_matching_requires_unambiguous_pairs():
    bad = dict(GOOD, exercises=[{"type": "matching", "items": [{
        "prompt": "Match", "pairs": [
            {"left": "a", "right": "x"}, {"left": "b", "right": "x"}
        ]
    }]}])
    assert any("duplicadas o ambiguas" in error for error in validate_lessons.validate_lesson(bad))


def test_ordering_answer_must_be_exact_permutation():
    bad = dict(GOOD, exercises=[{"type": "ordering", "items": [{
        "prompt": "Order", "tokens": ["a", "b"], "answer": ["a", "c"]
    }]}])
    assert any("permutación exacta" in error for error in validate_lessons.validate_lesson(bad))


def test_unknown_concept_and_prerequisite_are_reported():
    lesson = dict(GOOD, concepts=["missing"], prerequisites=["missing"])
    errors = validate_lessons.validate_lesson(
        lesson, known_concepts={"known"}, known_lesson_ids={"other"}
    )
    assert any("concepto desconocido" in error for error in errors)
    assert any("prerrequisito desconocido" in error for error in errors)


def test_cefr_level_requires_allowed_value_and_review_status():
    bad = dict(GOOD, level="C7", level_review="pending")
    errors = validate_lessons.validate_lesson(bad)
    assert any("nivel CEFR inválido" in error for error in errors)
    assert any("level_review inválido" in error for error in errors)

    missing_status = dict(GOOD, level="A1")
    assert any("nivel sin estado de revisión" in error
               for error in validate_lessons.validate_lesson(missing_status))


def test_prerequisite_graph_detects_cycles_per_language():
    lessons = [
        ("es", {"id": "es-u1-l1", "prerequisites": ["es-u1-l2"]}),
        ("es", {"id": "es-u1-l2", "prerequisites": ["es-u1-l1"]}),
        ("fr", {"id": "fr-u1-l1", "prerequisites": []}),
    ]
    errors = validate_lessons.validate_prerequisite_graph(lessons)
    assert len(errors) == 1
    assert "ciclo de prerrequisitos" in errors[0]


def test_prerequisite_graph_accepts_acyclic_progression():
    lessons = [
        ("es", {"id": "es-u1-l1", "prerequisites": []}),
        ("es", {"id": "es-u1-l2", "prerequisites": ["es-u1-l1"]}),
        ("es", {"id": "es-u1-l3", "prerequisites": ["es-u1-l2"]}),
    ]
    assert validate_lessons.validate_prerequisite_graph(lessons) == []
