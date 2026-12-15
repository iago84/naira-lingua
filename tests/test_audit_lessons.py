from tools.audit_lessons import UI_LANGUAGES, audit_lesson, collect_report


def test_audit_lesson_reports_missing_localized_fields_and_pedagogy():
    lesson = {
        "id": "ja-u1-l1", "lang": "ja", "unit": 1, "lesson": 1,
        "title": {"es": "Saludos", "en": "Greetings"},
        "objectives": {"es": ["Saludar"], "en": ["Greet"]},
        "explanation": {"es": "Expresiones básicas", "en": "Basic expressions"},
        "dialogue": [{"speaker": "A", "ja": "こんにちは"}],
        "tables": [{"rows": [["hola", "こんにちは"]]}],
        "exercises": [{"type": "choice", "items": [{"prompt": "hola"}]}],
    }
    result = audit_lesson(lesson, ui_languages=("es", "en", "ja"))
    assert "title:ja" in result["gaps"]
    assert "objectives:ja" in result["gaps"]
    assert "explanation:ja" in result["gaps"]
    assert "level:missing" in result["gaps"]
    assert result["exercise_types"] == {"choice": 1}


def test_audit_report_counts_lessons_per_language(tmp_path):
    languages = tmp_path / "corpus" / "languages"
    lesson_dir = languages / "es" / "lessons"
    lesson_dir.mkdir(parents=True)
    (lesson_dir / "u1-l1.json").write_text(
        '{"id":"es-u1-l1","lang":"es","unit":1,"lesson":1,"title":{"es":"Saludos"},"objectives":{"es":["Saludar"]},"explanation":{"es":"Base"},"dialogue":[{"speaker":"A","es":"Hola"}],"tables":[{"rows":[["hola"]]}],"exercises":[{"type":"choice","items":[{"prompt":"Hola"}]}],"level":"A1","level_review":"needs_review"}',
        encoding="utf-8",
    )
    report = collect_report(tmp_path)
    assert report["total_lessons"] == 1
    assert report["by_language"]["es"]["lessons"] == 1
    assert report["level_review"]["needs_review"] == 1


def test_localization_audit_covers_all_active_ui_languages():
    assert UI_LANGUAGES == ("de", "en", "es", "fr", "gl", "hi", "it", "ja", "pt", "ru", "sw", "ur", "zh")



def test_audit_lesson_accepts_shared_russian_metadata_fallback():
    lesson = {
        "id": "ja-u1-l1", "lang": "ja", "unit": 1, "lesson": 1,
        "title": {"es": "Saludos", "en": "Greetings"},
        "objectives": {"es": ["Saludar"], "en": ["Greet"]},
        "explanation": {"es": "Expresiones básicas", "en": "Basic expressions"},
        "dialogue": [{"speaker": "A", "ja": "こんにちは"}],
        "tables": [{"rows": [["hola", "こんにちは"]]}],
        "exercises": [{"type": "choice", "items": [{"prompt": "hola"}]}],
        "level": "A1",
    }
    fallback = {
        "title": "Приветствия и вежливость",
        "objectives": ["Приветствовать и прощаться"],
        "explanation": "Основные выражения вежливости.",
    }
    result = audit_lesson(lesson, ui_languages=("es", "en", "ru"), metadata_fallback=fallback)
    assert "title:ru" not in result["gaps"]
    assert "objectives:ru" not in result["gaps"]
    assert "explanation:ru" not in result["gaps"]
