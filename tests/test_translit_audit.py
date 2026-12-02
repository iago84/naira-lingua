import csv
import json

from tools.translit_audit import audit_rows, collect_issues, write_report


def test_missing_reading_is_reported_for_non_latin():
    rows = [{"term": "こんにちは", "translit": "", "script": "japanese", "review": "verified"}]
    assert audit_rows(rows, "ja", script="japanese", transliteration_mode="provider")[0][2] == "missing-reading"


def test_machine_imported_reading_is_flagged_for_human_review():
    rows = [{"term": "早安", "translit": "zǎo ān", "script": "han", "review": "auto_imported"}]
    assert "unverified-reading-needs-human-review" in [x[2] for x in audit_rows(rows, "zh", script="han", transliteration_mode="provider")]


def test_script_mismatch_is_reported():
    rows = [{"term": "你好", "translit": "nǐ hǎo", "script": "latin", "review": "verified"}]
    assert "script-mismatch" in [x[2] for x in audit_rows(rows, "zh", script="han", transliteration_mode="provider")]


def test_latin_script_identity_is_not_a_transliteration_error():
    rows = [{"term": "habari", "translit": "habari", "script": "latin", "review": "verified"}]
    assert audit_rows(rows, "sw", script="latin", transliteration_mode="none") == []


def test_collect_issues_exports_traceable_records_without_mutating_corpus(tmp_path):
    import json
    from tools.common import write_jsonl

    terms = [
        {"concept": "greeting", "term": "こんにちは", "translit": "konnichiwa",
         "script": "japanese", "review": "verified", "source": "dictionary",
         "license": "CC-BY-SA"},
        {"concept": "morning", "term": "おはよう", "translit": "ohayou",
         "script": "japanese", "review": "auto_imported", "source": "import",
         "license": "CC-BY-SA"},
    ]
    write_jsonl(tmp_path / "languages" / "ja" / "terms.jsonl", terms)
    from tools.common import write_json
    write_json(tmp_path / "languages" / "ja" / "language.json", {
        "code": "ja", "script": "japanese",
        "transliteration": {"mode": "provider"},
    })
    write_json(tmp_path / "alphabets" / "ja.json", {
        "lang": "ja", "script": "japanese", "direction": "ltr",
    })
    before = (tmp_path / "languages" / "ja" / "terms.jsonl").read_text(encoding="utf-8")
    records = collect_issues(tmp_path, langs=["ja"])
    assert len(records) == 1
    assert records[0]["row_index"] == 1
    assert records[0]["concept"] == "morning"
    assert records[0]["severity"] == "human-review"
    assert (tmp_path / "languages" / "ja" / "terms.jsonl").read_text(encoding="utf-8") == before


def test_json_and_csv_reports_are_machine_readable(tmp_path):
    records = [{
        "lang": "zh", "row_index": 3, "concept": "hello", "term": "你好",
        "translit": "nǐ hǎo", "script": "han", "review": "needs_review",
        "issue": "unverified-reading-needs-human-review", "severity": "human-review",
        "reviewer": "", "source": "dictionary", "source_ref": "", "notes": "",
    }]
    json_path = tmp_path / "audit.json"
    csv_path = tmp_path / "audit.csv"
    write_report(records, "json", json_path)
    write_report(records, "csv", csv_path)
    payload = json.loads(json_path.read_text(encoding="utf-8"))
    assert payload["diagnostic_only"] is True
    assert payload["records"][0]["row_index"] == 3
    with csv_path.open(encoding="utf-8", newline="") as stream:
        row = next(csv.DictReader(stream))
    assert row["lang"] == "zh"
    assert row["row_index"] == "3"


def test_unknown_language_filter_fails_clearly(tmp_path):
    import pytest
    from tools.translit_audit import collect_issues

    (tmp_path / "languages").mkdir(parents=True)
    with pytest.raises(ValueError, match="Unknown corpus language"):
        collect_issues(tmp_path, langs=["xx"])


def test_punctuation_difference_is_not_same_as_source():
    rows = [{"term": "你好。", "translit": "你好", "script": "han",
             "review": "verified"}]
    assert "same-as-source" not in [issue for _, _, issue in audit_rows(rows, "zh", script="han", transliteration_mode="provider")]


def test_unicode_diacritics_are_not_stripped_from_reading_comparison():
    rows = [{"term": "你好", "translit": "nǐ hǎo", "script": "han",
             "review": "verified"}]
    assert "same-as-source" not in [issue for _, _, issue in audit_rows(rows, "zh", script="han", transliteration_mode="provider")]


def test_canonical_unicode_equivalence_is_detected_without_stripping_marks():
    rows = [{"term": "が", "translit": "か" + chr(0x3099), "script": "japanese",
             "review": "verified"}]
    assert "same-as-source" in [issue for _, _, issue in audit_rows(rows, "ja", script="japanese", transliteration_mode="provider")]


def test_mandarin_tone_marks_are_not_removed_during_comparison():
    rows = [{"term": "你好", "translit": "nǐ hǎo", "script": "han",
             "review": "verified"}]
    assert "same-as-source" not in [issue for _, _, issue in audit_rows(rows, "zh", script="han", transliteration_mode="provider")]


def test_none_policy_does_not_require_reading_or_human_transliteration_review():
    rows = [{"term": "word", "translit": "", "script": "cyrillic",
             "review": "needs_review"}]
    assert audit_rows(rows, "xx", script="cyrillic",
                      transliteration_mode="none") == []
