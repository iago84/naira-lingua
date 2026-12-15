import json
from pathlib import Path

import pytest

from tools.editorial_export import collect_pair, write_csv_package, write_xlsx_package


def _write(path: Path, payload):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")


def _repo(tmp_path):
    for code, name in (("es", "Español"), ("zh", "中文")):
        folder = tmp_path / "corpus" / "languages" / code
        _write(folder / "language.json", {
            "schema_version": 1, "code": code, "name": name, "name_en": name,
            "flag": "🌐", "locale": code, "script": "latin" if code == "es" else "han",
            "direction": "ltr", "transliteration": {"mode": "none"}, "status": "active",
        })
        (folder / "terms.jsonl").write_text(
            json.dumps({"concept": "c:g.hello", "lang": code, "term": "hola" if code == "es" else "你好",
                        "source": "fixture", "license": "CC-BY-SA-4.0", "review": "verified",
                        "translit": "nǐ hǎo" if code == "zh" else ""}, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
    lesson_es = {
        "id": "es-u1-l1", "lang": "es", "unit": 1, "lesson": 1, "level": "A1",
        "concepts": ["c:g.hello"], "title": {"es": "Saludos"}, "objectives": {"es": ["Saludar"]},
        "explanation": {"es": "Expresiones básicas."},
        "dialogue": [{"concept": "c:g.hello", "es": "hola", "zh": "你好", "speaker": "A"}],
        "tables": [], "exercises": [],
    }
    lesson_zh = {
        "id": "zh-u1-l1", "lang": "zh", "unit": 1, "lesson": 1, "level": "A1",
        "concepts": ["c:g.hello"], "title": {"zh": "问候"}, "objectives": {"zh": ["打招呼"]},
        "explanation": {"zh": "基本表达。"},
        "dialogue": [{"concept": "c:g.hello", "es": "hola", "zh": "你好", "translit": "nǐ hǎo", "speaker": "A"}],
        "tables": [{"type": "vocabulary", "columns": ["es", "zh"], "rows": [["hola", "你好"]]}],
        "exercises": [{"type": "choice", "title": {"zh": "选择"}, "items": [
            {"concept": "c:g.hello", "prompt": "hola", "answer": "你好", "options": ["你好", "再见"]}
        ]}, {"type": "typing", "items": [
            {"concept": "c:g.hello", "prompt": "Traduce al chino", "answer": "你好", "answers": ["你好"]}
        ]}],
    }
    _write(tmp_path / "corpus/languages/es/lessons/u1-l1.json", lesson_es)
    _write(tmp_path / "corpus/languages/zh/lessons/u1-l1.json", lesson_zh)
    alphabets = tmp_path / "corpus" / "alphabets"
    alphabets.mkdir(parents=True)
    for code, script in (("es", "latin"), ("zh", "han")):
        _write(alphabets / f"{code}.json", {"lang": code, "script": script, "direction": "ltr"})
    return tmp_path


def test_collect_pair_aligns_dialogue_vocabulary_and_exercises(tmp_path):
    root = _repo(tmp_path)
    package = collect_pair(root, "es", "zh")
    assert package["lesson_count"] == 1
    assert package["sheets"]["DIALOGOS"][0]["source_text"] == "hola"
    assert package["sheets"]["DIALOGOS"][0]["target_text"] == "你好"
    assert package["sheets"]["VOCABULARIO"][0]["target_text"] == "你好"
    assert package["sheets"]["QUIZ"][0]["expected_answer"] == "你好"
    assert package["sheets"]["WRITING"][0]["accepted_answers"] == '["你好"]'


def test_pair_export_is_read_only_and_reports_structure_issues(tmp_path):
    root = _repo(tmp_path)
    before = (root / "corpus/languages/zh/lessons/u1-l1.json").read_text(encoding="utf-8")
    package = collect_pair(root, "es", "zh")
    assert package["sheets"]["ISSUES"] == []
    assert (root / "corpus/languages/zh/lessons/u1-l1.json").read_text(encoding="utf-8") == before


def test_pair_rejects_same_language(tmp_path):
    root = _repo(tmp_path)
    with pytest.raises(ValueError, match="different"):
        collect_pair(root, "es", "es")


def test_csv_export_uses_utf8_bom_and_creates_sheet_files(tmp_path):
    root = _repo(tmp_path)
    package = collect_pair(root, "es", "zh")
    files = write_csv_package(package, tmp_path / "out")
    assert files
    assert files[0].read_bytes().startswith(b"\xef\xbb\xbf")


def test_xlsx_export_contains_review_sheets(tmp_path):
    pytest.importorskip("openpyxl")
    root = _repo(tmp_path)
    package = collect_pair(root, "es", "zh")
    path = write_xlsx_package(package, tmp_path / "ES-ZH.xlsx")
    from openpyxl import load_workbook
    workbook = load_workbook(path, read_only=True)
    assert "00_RESUMEN" in workbook.sheetnames
    assert any(name.endswith("QUIZ") for name in workbook.sheetnames)
    assert any(name.endswith("REVIEW") for name in workbook.sheetnames)


def test_unknown_exercise_types_are_preserved_in_other_sheet(tmp_path):
    root = _repo(tmp_path)
    lesson_path = root / "corpus/languages/zh/lessons/u1-l1.json"
    lesson = json.loads(lesson_path.read_text(encoding="utf-8"))
    lesson["exercises"].append({
        "type": "cloze", "title": {"zh": "填空"},
        "items": [{"concept": "c:g.hello", "prompt": "Fill it", "answer": "你好",
                   "customField": {"keep": True}}],
    })
    lesson_path.write_text(json.dumps(lesson, ensure_ascii=False), encoding="utf-8")
    package = collect_pair(root, "es", "zh")
    other = package["sheets"]["OTROS"][0]
    assert other["exercise_type"] == "cloze"
    assert json.loads(other["raw_item"])["customField"] == {"keep": True}


def test_choice_answer_mismatch_is_flagged_without_rewriting_corpus(tmp_path):
    root = _repo(tmp_path)
    lesson_path = root / "corpus/languages/zh/lessons/u1-l1.json"
    lesson = json.loads(lesson_path.read_text(encoding="utf-8"))
    lesson["exercises"][0]["items"][0]["answer"] = "不匹配"
    lesson_path.write_text(json.dumps(lesson, ensure_ascii=False), encoding="utf-8")
    package = collect_pair(root, "es", "zh")
    assert any(issue["issue_type"] == "answer_not_in_options"
               for issue in package["sheets"]["ISSUES"])


def test_approved_dialogue_correction_requires_apply_and_creates_backup(tmp_path):
    import csv
    from tools.editorial_import import build_patch, apply_patch
    root = _repo(tmp_path)
    lesson_path = root / "corpus/languages/zh/lessons/u1-l1.json"
    original = lesson_path.read_text(encoding="utf-8")
    review_csv = root / "review.csv"
    with review_csv.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=[
            "item_id", "lesson_id", "target_language", "editorial_status",
            "target_field", "correction",
        ])
        writer.writeheader()
        writer.writerow({
            "item_id": "zh-u1-l1:dialogue:001", "lesson_id": "zh-u1-l1",
            "target_language": "zh", "editorial_status": "APPROVED",
            "target_field": "target_text", "correction": "您好",
        })
        writer.writerow({
            "item_id": "zh-u1-l1:choice:01:001", "lesson_id": "zh-u1-l1",
            "target_language": "zh", "editorial_status": "APPROVED",
            "target_field": "answer", "correction": "您好",
        })
        writer.writerow({
            "item_id": "zh-u1-l1:dialogue:001:card", "lesson_id": "zh-u1-l1",
            "target_language": "zh", "editorial_status": "PENDING",
            "target_field": "target_text", "correction": "ignored",
        })
    patch = build_patch(root, review_csv)
    assert patch["approved_rows"] == 2
    assert lesson_path.read_text(encoding="utf-8") == original
    written = apply_patch(root, patch, root / "backups")
    assert written == [lesson_path]
    updated = json.loads(lesson_path.read_text(encoding="utf-8"))
    assert updated["dialogue"][0]["zh"] == "您好"
    assert updated["exercises"][0]["items"][0]["answer"] == "您好"
    assert (root / "backups/corpus/languages/zh/lessons/u1-l1.json").read_text(encoding="utf-8") == original


def test_importer_refuses_unapproved_or_unsafe_corrections(tmp_path):
    import csv
    from tools.editorial_import import build_patch, apply_patch
    root = _repo(tmp_path)
    review_csv = root / "review.csv"
    with review_csv.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=[
            "item_id", "lesson_id", "target_language", "editorial_status",
            "target_field", "correction",
        ])
        writer.writeheader()
        writer.writerow({
            "item_id": "zh-u1-l1:dialogue:001", "lesson_id": "zh-u1-l1",
            "target_language": "zh", "editorial_status": "APPROVED",
            "target_field": "generator", "correction": "unsafe",
        })
    patch = build_patch(root, review_csv)
    assert patch["error_count"] == 1
    with pytest.raises(ValueError, match="resolve all"):
        apply_patch(root, patch, root / "backups")
