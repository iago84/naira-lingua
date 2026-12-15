from pathlib import Path

from tools.exercise_localization import LANGUAGES, TEXT, exercise_text, validate_catalog
from tools.add_exercise_matrix import add_exercises_to_lesson


def test_catalog_is_complete_for_all_supported_languages():
    assert validate_catalog()
    assert len(LANGUAGES) == 13
    assert all(set(values) == set(LANGUAGES) for values in TEXT.values())


def test_exercise_titles_match_the_existing_interface_localization():
    interface_source = Path("js/views/lessons.js").read_text(encoding="utf-8")
    for key in ("choice_title", "typing_title", "listening_title", "matching_title", "ordering_title"):
        for lang in LANGUAGES:
            assert exercise_text(key, lang) in interface_source


def test_typing_prompt_is_localized_without_changing_its_direction():
    assert exercise_text("typing_prompt", "es") == "Traduce al inglés"
    assert exercise_text("typing_prompt", "en") == "Translate into English"
    assert exercise_text("typing_prompt", "zh") == "翻译成英语"
    assert exercise_text("typing_prompt", "de") == "Übersetze ins Englische"


def test_matrix_generator_repairs_legacy_spanish_fallback_title():
    lesson = {
        "lang": "zh",
        "exercises": [{
            "type": "listening",
            "title": {
                "es": "Escucha y responde",
                "en": "Listen and answer",
                "zh": "Escucha y responde",
            },
            "items": [],
        }],
    }
    add_exercises_to_lesson(lesson)
    assert lesson["exercises"][0]["title"]["zh"] == exercise_text("listening_title", "zh")
