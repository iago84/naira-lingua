import json
from pathlib import Path

from tools.typing_semantic_review import collect_typing_review, normalize, preferred_terms, render_markdown


def test_normalize_uses_unicode_nfc_and_casefold():
    assert normalize("  E\u0301COLE ") == "école"


def test_preferred_terms_selects_verified_record():
    rows = [
        {"concept": "hello", "term": "salut", "review": "auto_imported"},
        {"concept": "hello", "term": "bonjour", "review": "verified"},
    ]
    assert preferred_terms(rows)["hello"]["term"] == "bonjour"


def test_typing_queue_separates_verified_variants_from_unreviewed_candidates(tmp_path):
    data = tmp_path / "data"
    data.mkdir()
    for lang in ("de", "en", "es", "fr", "gl", "hi", "it", "ja", "pt", "ru", "sw", "ur", "zh"):
        (data / f"terms.{lang}.json").write_text("[]", encoding="utf-8")
        (data / f"lessons.{lang}.json").write_text("[]", encoding="utf-8")
    (data / "terms.zh.json").write_text(json.dumps([
        {"concept": "hello", "term": "你好", "review": "verified"},
        {"concept": "hello", "term": "您好", "review": "verified"},
        {"concept": "thanks", "term": "谢谢", "review": "verified"},
        {"concept": "goodbye", "term": "再见", "review": "verified"},
        {"concept": "sorry", "term": "对不起", "review": "verified"},
    ], ensure_ascii=False), encoding="utf-8")
    (data / "terms.en.json").write_text(json.dumps([
        {"concept": "goodbye", "term": "Goodbye", "review": "verified"},
    ], ensure_ascii=False), encoding="utf-8")
    (data / "lessons.zh.json").write_text(json.dumps([{
        "id": "zh-u1-l1",
        "dialogue": [
            {"concept": "thanks", "en": "Many thanks."},
            {"concept": "sorry", "en": "Sorry."},
        ],
        "exercises": [{"type": "typing", "items": [
            {"concept": "hello", "prompt": "hello", "answer": "您好", "answers": ["您好"]},
            {"concept": "thanks", "prompt": "thanks", "answer": "Many thanks.", "answers": ["Many thanks."]},
            {"concept": "goodbye", "prompt": "adiós", "answer": "Goodbye", "answers": ["Goodbye"]},
            {"concept": "sorry", "prompt": "sorry", "answer": "不好意思", "answers": ["不好意思"]},
        ]}],
    }], ensure_ascii=False), encoding="utf-8")

    report = collect_typing_review(tmp_path)
    assert report["summary"]["typing_items"] == 4
    assert report["summary"]["canonical_matches"] == 0
    assert report["summary"]["verified_variant_matches"] == 1
    assert report["summary"]["semantic_review"] == 1
    assert report["summary"]["english_gloss_leak"] == 2
    assert report["summary"]["english_term_gloss_leak"] == 1
    assert report["summary"]["english_dialogue_gloss_leak"] == 1
    assert report["candidates"][0]["diagnosis"] == "english-gloss-leak"
    assert report["candidates"][0]["english_gloss_source"] == "lesson-dialogue"
    assert report["candidates"][1]["english_gloss_source"] == "term-index"
    assert report["verified_variant_matches"][0]["matched_verified_variants"] == ["您好"]
    assert report["candidates"][0]["canonical_term"] == "谢谢"
    assert "never rewrites" in render_markdown(report)


def test_english_typing_answer_matching_dialogue_is_not_a_semantic_mismatch(tmp_path):
    data = tmp_path / "data"
    data.mkdir()
    for lang in ("de", "en", "es", "fr", "gl", "hi", "it", "ja", "pt", "ru", "sw", "ur", "zh"):
        (data / f"terms.{lang}.json").write_text("[]", encoding="utf-8")
        (data / f"lessons.{lang}.json").write_text("[]", encoding="utf-8")
    (data / "terms.en.json").write_text(json.dumps([
        {"concept": "work", "term": "work /", "review": "auto_imported"},
    ]), encoding="utf-8")
    (data / "lessons.en.json").write_text(json.dumps([{
        "id": "en-u1-l1",
        "dialogue": [{"concept": "work", "en": "work"}],
        "exercises": [{"type": "typing", "items": [
            {"concept": "work", "prompt": "trabajo", "answer": "work", "answers": ["work"]},
        ]}],
    }]), encoding="utf-8")
    report = collect_typing_review(tmp_path)
    assert report["summary"]["dialogue_aligned"] == 1
    assert report["summary"]["semantic_review"] == 0
    assert report["candidates"][0]["diagnosis"] == "dialogue-aligned"


def test_real_corpus_queue_accounts_for_all_active_typing_items():
    repo_root = Path(__file__).resolve().parents[1]
    report = collect_typing_review(repo_root)
    summary = report["summary"]
    assert summary["typing_items"] == 354
    assert summary["canonical_matches"] == 129
    assert summary["verified_variant_matches"] == 0
    assert summary["english_gloss_leak"] == 218
    assert summary["english_term_gloss_leak"] == 141
    assert summary["english_dialogue_gloss_leak"] == 77
    assert summary["dialogue_aligned"] == 7
    assert summary["semantic_review"] == 0
    assert summary["missing_target_term"] == 0
    assert summary["canonical_matches"] + summary["verified_variant_matches"] + summary["english_gloss_leak"] + summary["dialogue_aligned"] + summary["semantic_review"] == 354
    assert len(report["candidates"]) == summary["semantic_review"] + summary["english_gloss_leak"] + summary["dialogue_aligned"]
    assert len(report["verified_variant_matches"]) == summary["verified_variant_matches"]
