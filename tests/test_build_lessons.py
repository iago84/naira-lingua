# tests/test_build_lessons.py
from tools import build_lessons, validate_lessons

CONCEPTS = [
    {"id": "c:g.hola", "domain": "g", "gloss_es": "hola", "icon": "👋"},
    {"id": "c:g.adios", "domain": "g", "gloss_es": "adiós", "icon": "👋"},
]

THEME = {
    "unit": 1, "lesson": 1, "domain": "g", "glosses": ["hola", "adiós"],
    "title": {"es": "Saludos", "en": "Greetings"},
    "objectives": {"es": ["Saludar"], "en": ["Greet"]},
    "explanation": {"es": "Básico", "en": "Basic"},
}


def _term(concept, lang, term):
    return {"concept": concept, "lang": lang, "term": term, "source": "s",
            "license": "CC-BY-SA-4.0", "review": "verified"}


def test_build_lesson_is_data_driven_and_valid():
    terms = {
        "es": [_term("c:g.hola", "es", "hola"), _term("c:g.adios", "es", "adiós")],
        "fr": [_term("c:g.hola", "fr", "bonjour")],
    }
    lesson = build_lessons.build_lesson(CONCEPTS, terms, "fr", THEME)
    assert lesson["id"] == "fr-u1-l1"
    assert lesson["lang"] == "fr"
    assert lesson["generator"] == "build_lessons"
    # Sólo se incluye 'hola': 'adiós' aún no tiene término en francés.
    assert [l["concept"] for l in lesson["dialogue"]] == ["c:g.hola"]
    assert lesson["dialogue"][0]["fr"] == "bonjour"
    assert lesson["dialogue"][0]["es"] == "hola"
    table = lesson["tables"][0]
    assert table["columns"] == ["es", "fr"]
    assert table["rows"] == [["hola", "bonjour"]]
    # Sin traductor, el andamiaje sólo trae los idiomas redactados a mano.
    assert lesson["title"] == {"es": "Saludos", "en": "Greetings"}
    assert validate_lessons.validate_lesson(lesson) == []


def test_build_lesson_prefers_verified_term():
    terms = {
        "es": [_term("c:g.hola", "es", "hola")],
        "fr": [
            {"concept": "c:g.hola", "lang": "fr", "term": "machine",
             "source": "s", "license": "L", "review": "auto_imported"},
            _term("c:g.hola", "fr", "bonjour"),
        ],
    }
    lesson = build_lessons.build_lesson(CONCEPTS, terms, "fr", THEME)
    assert lesson["dialogue"][0]["fr"] == "bonjour"


def test_scaffolding_remains_static_without_external_translation():
    terms = {
        "es": [_term("c:g.hola", "es", "hola")],
        "ja": [_term("c:g.hola", "ja", "こんにちは")],
    }
    lesson = build_lessons.build_lesson(CONCEPTS, terms, "ja", THEME)
    assert lesson["title"] == {"es": "Saludos", "en": "Greetings"}
    assert "ja" not in lesson["title"]
    assert validate_lessons.validate_lesson(lesson) == []


def test_builder_has_no_external_translation_engine():
    import inspect
    source = inspect.getsource(build_lessons)
    assert "ArgoTranslator" not in source
    assert "--engine" not in source
    assert "translate_for" not in source


def test_themes_have_distinct_ids_and_scaffolding():
    ids = [(t["unit"], t["lesson"]) for t in build_lessons.THEMES]
    assert len(ids) == len(set(ids))
    for t in build_lessons.THEMES:
        assert t["title"]["es"] and t["explanation"]["es"]


def _prepare_builder_repo(tmp_path):
    import json
    lang_dir = tmp_path / "corpus" / "languages" / "fr"
    (lang_dir / "lessons").mkdir(parents=True)
    (lang_dir / "terms.jsonl").write_text(
        "\n".join(json.dumps(row, ensure_ascii=False) for row in [
            _term("c:g.hola", "fr", "bonjour"),
            _term("c:g.adios", "fr", "au revoir"),
        ]) + "\n", encoding="utf-8"
    )
    (tmp_path / "corpus" / "concepts.jsonl").write_text(
        "\n".join(json.dumps(row, ensure_ascii=False) for row in CONCEPTS) + "\n",
        encoding="utf-8"
    )
    return lang_dir


def test_run_preserves_existing_lesson_files_by_default(tmp_path):
    import json
    lang_dir = _prepare_builder_repo(tmp_path)
    existing = {"id": "fr-u1-l1", "lang": "fr", "custom_exercises": ["preserve-me"]}
    target = lang_dir / "lessons" / "u1-l1.json"
    target.write_text(json.dumps(existing), encoding="utf-8")

    build_lessons.run(tmp_path, langs=["fr"], themes=[THEME])
    assert json.loads(target.read_text(encoding="utf-8")) == existing


def test_run_can_overwrite_only_when_explicitly_requested(tmp_path):
    import json
    lang_dir = _prepare_builder_repo(tmp_path)
    target = lang_dir / "lessons" / "u1-l1.json"
    target.write_text(json.dumps({"id": "old"}), encoding="utf-8")

    build_lessons.run(tmp_path, langs=["fr"], themes=[THEME], overwrite=True)
    generated = json.loads(target.read_text(encoding="utf-8"))
    assert generated["id"] == "fr-u1-l1"
    assert generated["generator"] == "build_lessons"


def test_build_lesson_accepts_an_explicit_source_language():
    terms = {
        "es": [_term("c:g.hola", "es", "hola"), _term("c:g.adios", "es", "adiós")],
        "fr": [_term("c:g.hola", "fr", "bonjour"), _term("c:g.adios", "fr", "au revoir")],
        "ja": [_term("c:g.hola", "ja", "こんにちは"), _term("c:g.adios", "ja", "さようなら")],
    }
    lesson = build_lessons.build_lesson(CONCEPTS, terms, "ja", THEME, source_lang="fr")
    assert lesson["dialogue"][0]["fr"] == "bonjour"
    assert lesson["dialogue"][0]["ja"] == "こんにちは"
    assert lesson["tables"][0]["columns"] == ["es", "fr", "ja"]
    assert lesson["tables"][0]["rows"][0] == ["hola", "bonjour", "こんにちは"]
