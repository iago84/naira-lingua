import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ABSTRACT = "c:vocabulario-extra-y-frases-utiles."


def terms(lang):
    path = ROOT / "corpus" / "languages" / lang / "terms.jsonl"
    return {row["concept"]: row for row in
            (json.loads(line) for line in path.read_text(encoding="utf-8").splitlines())}


def lesson(lang):
    path = ROOT / "corpus" / "languages" / lang / "lessons" / "u20-l1.json"
    return json.loads(path.read_text(encoding="utf-8"))


def test_japanese_abstract_noun_proposals_are_static_and_unverified():
    data = terms("ja")
    expected = {
        "amor": ("愛", "ai"),
        "odio": ("憎しみ", "nikushimi"),
        "honestidad": ("誠実さ", "seijitsusa"),
        "mentira": ("嘘", "uso"),
        "injusticia": ("不公正", "fukousei"),
        "miedo": ("恐怖", "kyoufu"),
        "esperanza": ("希望", "kibou"),
        "decepcion": ("失望", "shitsubou"),
        "ira-enfado": ("怒り", "ikari"),
    }
    for key, (term, translit) in expected.items():
        row = data[ABSTRACT + key]
        assert (row["term"], row["translit"], row["review"]) == (term, translit, "needs_review")


def test_chinese_abstract_noun_proposals_are_static_and_unverified():
    data = terms("zh")
    expected = {
        "odio": ("憎恨", "zēnghèn"),
        "verdad": ("真相", "zhēnxiàng"),
        "justicia": ("正义", "zhèngyì"),
        "esperanza": ("希望", "xīwàng"),
        "decepcion": ("失望", "shīwàng"),
        "ira-enfado": ("愤怒", "fènnù"),
    }
    for key, (term, translit) in expected.items():
        row = data[ABSTRACT + key]
        assert (row["term"], row["translit"], row["review"]) == (term, translit, "needs_review")


def test_unit_twenty_lessons_use_corrected_terms_and_answer_keys():
    for lang in ("ja", "zh"):
        data = terms(lang)
        lesson_data = lesson(lang)
        for line in lesson_data["dialogue"]:
            concept = line.get("concept")
            if concept in data and concept in {ABSTRACT + key for key in (
                "amor", "odio", "honestidad", "mentira", "verdad", "justicia",
                "injusticia", "valor-coraje", "miedo", "esperanza", "decepcion", "ira-enfado"
            )}:
                assert line[lang] == data[concept]["term"]
                assert line.get("translit", "") == data[concept].get("translit", "")
        for group in lesson_data.get("exercises", []):
            for item in group.get("items", []):
                concept = item.get("concept")
                if concept in data and concept in {ABSTRACT + key for key in (
                    "amor", "odio", "honestidad", "mentira", "verdad", "justicia",
                    "injusticia", "valor-coraje", "miedo", "esperanza", "decepcion", "ira-enfado"
                )}:
                    assert item["answer"] == data[concept]["term"]
                    assert item.get("answerTranslit", "") == data[concept].get("translit", "")
