from tools.translit_audit import audit_rows
def test_missing_reading_is_reported_for_non_latin():
    rows=[{"term":"こんにちは","translit":"","script":"japanese","review":"verified"}]
    assert audit_rows(rows,"ja")[0][2]=="missing-reading"
def test_machine_imported_reading_is_flagged_for_human_review():
    rows=[{"term":"早安","translit":"zǎo ān","script":"han","review":"auto_imported"}]
    assert "unverified-reading-needs-human-review" in [x[2] for x in audit_rows(rows,"zh")]
def test_script_mismatch_is_reported():
    rows=[{"term":"你好","translit":"nǐ hǎo","script":"latin","review":"verified"}]
    assert "script-mismatch" in [x[2] for x in audit_rows(rows,"zh")]

def test_latin_script_identity_is_not_a_transliteration_error():
    rows=[{"term":"habari","translit":"habari","script":"latin","review":"verified"}]
    assert audit_rows(rows,"sw")==[]
