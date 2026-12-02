import json
from pathlib import Path
from tools.apply_lesson_levels import apply_levels


def test_applies_provisional_levels_and_preserves_existing_metadata(tmp_path):
    lessons = tmp_path / "corpus" / "languages" / "ja" / "lessons"
    lessons.mkdir(parents=True)
    (lessons / "u1-l1.json").write_text(
        json.dumps({"id": "ja-u1-l1", "unit": 1}), encoding="utf-8"
    )
    (lessons / "u20-l1.json").write_text(
        json.dumps({"id": "ja-u20-l1", "unit": 20, "level": "B1", "level_review": "verified"}),
        encoding="utf-8",
    )
    result = apply_levels(tmp_path)
    beginner = json.loads((lessons / "u1-l1.json").read_text(encoding="utf-8"))
    advanced = json.loads((lessons / "u20-l1.json").read_text(encoding="utf-8"))
    assert beginner["level"] == "A1"
    assert beginner["level_review"] == "needs_review"
    assert advanced["level_review"] == "verified"
    assert result == {"updated": 1, "preserved": 1, "unknown_unit": 0}
