import json

from tools.term_review import ACTIVE_LANGUAGES, collect_term_review, render_markdown


def test_term_review_exports_unverified_terms_with_spanish_concept_anchor(tmp_path):
    data = tmp_path / "data"
    data.mkdir()
    for lang in ACTIVE_LANGUAGES:
        (data / f"terms.{lang}.json").write_text("[]", encoding="utf-8")
    (data / "terms.es.json").write_text(json.dumps([
        {"concept": "c:hello", "term": "hola", "review": "verified"},
    ]), encoding="utf-8")
    (data / "terms.zh.json").write_text(json.dumps([
        {"concept": "c:hello", "term": "你好", "review": "auto_imported"},
        {"concept": "c:thanks", "term": "谢谢", "review": "needs_review"},
        {"concept": "c:bye", "term": "再见", "review": "verified"},
    ], ensure_ascii=False), encoding="utf-8")

    report = collect_term_review(tmp_path)
    assert report["summary"]["total_terms"] == 4
    assert report["summary"]["verified_terms"] == 2
    assert report["summary"]["unverified_terms"] == 2
    assert report["summary"]["by_review"] == {"auto_imported": 1, "needs_review": 1}
    hello = next(row for row in report["records"] if row["concept"] == "c:hello")
    assert hello["source_es_term"] == "hola"
    assert hello["target_term"] == "你好"
    assert "Read-only report" in render_markdown(report)



def test_term_review_can_filter_languages_for_small_batches(tmp_path):
    data = tmp_path / "data"
    data.mkdir()
    for lang in ACTIVE_LANGUAGES:
        (data / f"terms.{lang}.json").write_text("[]", encoding="utf-8")
    (data / "terms.es.json").write_text(json.dumps([
        {"concept": "c:hello", "term": "hola", "review": "verified"},
    ]), encoding="utf-8")
    (data / "terms.ja.json").write_text(json.dumps([
        {"concept": "c:hello", "term": "こんにちは", "review": "auto_imported"},
        {"concept": "c:thanks", "term": "ありがとう", "review": "needs_review"},
    ], ensure_ascii=False), encoding="utf-8")
    (data / "terms.zh.json").write_text(json.dumps([
        {"concept": "c:hello", "term": "你好", "review": "auto_imported"},
    ], ensure_ascii=False), encoding="utf-8")

    report = collect_term_review(tmp_path, ("ja", "zh"))
    assert report["summary"]["active_languages"] == 2
    assert report["summary"]["total_terms"] == 3
    assert report["summary"]["unverified_terms"] == 3
    assert {row["language"] for row in report["records"]} == {"ja", "zh"}
