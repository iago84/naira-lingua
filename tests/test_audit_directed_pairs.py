import json
from pathlib import Path

from tools.audit_directed_pairs import audit_lesson, collect_report


def test_audit_lesson_detects_missing_pair_text_and_answer_mismatch():
    lesson = {
        "lang": "zh",
        "dialogue": [
            {"concept": "greeting", "es": "hola", "zh": "你好"},
            {"concept": "thanks", "es": "gracias"},
        ],
        "exercises": [{
            "type": "choice",
            "title": {"es": "Elige"},
            "items": [{"answer": "错误", "options": ["你好", "再见"]}],
        }, {
            "type": "ordering",
            "items": [{"tokens": ["a", "b"], "answer": ["a", "c"]}],
        }],
    }
    result, issues = audit_lesson(lesson, "zh", ["es", "zh"], "lesson.json")
    codes = {issue["code"] for issue in issues}
    assert result["pair_coverage"]["es"]["complete_rows"] == 1
    assert result["pair_coverage"]["es"]["incomplete_rows"] == 1
    assert "pair_text_missing" in codes
    assert "answer_not_in_options" in codes
    assert "exercise_title_missing_target_locale" in codes
    assert "ordering_answer_mismatch" in codes


def test_audit_lesson_checks_audio_against_concept_dialogue():
    lesson = {
        "lang": "zh",
        "dialogue": [{"concept": "greeting", "es": "hola", "zh": "你好"}],
        "exercises": [{
            "type": "listening",
            "items": [{
                "concept": "greeting", "audioLang": "zh",
                "audioText": "再见", "answer": "Hello",
            }],
        }],
    }
    _, issues = audit_lesson(lesson, "zh", ["es", "zh"], "lesson.json")
    assert any(issue["code"] == "audio_text_concept_mismatch" for issue in issues)


def test_collect_report_builds_all_ordered_pairs(tmp_path: Path):
    root = tmp_path / "corpus" / "languages"
    for code, name in (("es", "Español"), ("zh", "中文")):
        folder = root / code
        (folder / "lessons").mkdir(parents=True)
        (folder / "language.json").write_text(json.dumps({
            "code": code, "name": name, "status": "active"
        }), encoding="utf-8")
        lesson = {
            "id": f"{code}-u1-l1", "lang": code,
            "dialogue": [{"concept": "hello", "es": "hola", "zh": "你好"}],
            "exercises": [],
        }
        (folder / "lessons" / "u1-l1.json").write_text(
            json.dumps(lesson, ensure_ascii=False), encoding="utf-8"
        )
    draft = root / "ha"
    (draft / "lessons").mkdir(parents=True)
    (draft / "language.json").write_text(json.dumps({
        "code": "ha", "name": "Hausa", "status": "draft"
    }), encoding="utf-8")

    report = collect_report(tmp_path)
    assert report["active_languages"] == ["es", "zh"]
    assert report["directed_pair_count"] == 2
    assert {pair["source"] + pair["target"] for pair in report["pair_matrix"]} == {"eszh", "zhes"}
    assert report["pair_matrix"][0]["coverage_percent"] == 100.0
