import json

from tools.propagate_lesson_metadata import propagate


def test_propagates_static_metadata_between_locale_files(tmp_path):
    root = tmp_path / "corpus" / "languages"
    source = {
        "unit": 11,
        "lesson": 1,
        "lang": "de",
        "title": {"de": "Kleidung"},
        "objectives": {"de": ["Kleidung benennen"]},
        "explanation": {"de": "Wörter für Kleidung."},
    }
    target = {
        "unit": 11,
        "lesson": 1,
        "lang": "en",
        "title": {"en": "Clothing"},
        "objectives": {"en": ["Name clothes"]},
        "explanation": {"en": "Words for clothes."},
    }
    paths = [
        root / "de" / "lessons" / "u11-l1.json",
        root / "en" / "lessons" / "u11-l1.json",
    ]
    for path, data in zip(paths, (source, target)):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")

    changed, _ = propagate(tmp_path, units={11})

    assert changed == 2
    for path in paths:
        result = json.loads(path.read_text(encoding="utf-8"))
        assert result["title"]["de"] == "Kleidung"
        assert result["title"]["en"] == "Clothing"
        assert result["objectives"]["de"] == ["Kleidung benennen"]
        assert result["objectives"]["en"] == ["Name clothes"]
        assert result["explanation"]["de"] == "Wörter für Kleidung."
        assert result["explanation"]["en"] == "Words for clothes."
