import json
import tempfile
import unittest
from pathlib import Path

from tools import ai_content_review, build_multilingual_content


class AIContentReviewTests(unittest.TestCase):
    def test_concept_review_is_supported(self):
        self.assertIn("concepts", ai_content_review.REVIEW_TYPES)

    def test_system_prompt_requires_uncertain_when_evidence_is_insufficient(self):
        prompt = ai_content_review._system_prompt()
        self.assertIn("verdict uncertain", prompt)
        self.assertIn("Do not claim native-speaker verification", prompt)
        self.assertIn("localize title", prompt)
        self.assertIn("ambiguous or merged senses", prompt)

    def test_collects_pending_terms_and_language_context(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "corpus" / "languages" / "es").mkdir(parents=True)
            (root / "corpus" / "languages" / "ja").mkdir(parents=True)
            (root / "corpus" / "concepts.jsonl").write_text(
                json.dumps({"id": "c:hello", "gloss_es": "hola", "gloss_en": "hello"}) + "\n",
                encoding="utf-8",
            )
            (root / "corpus" / "languages" / "es" / "terms.jsonl").write_text(
                json.dumps({"concept": "c:hello", "term": "hola", "review": "verified"}) + "\n",
                encoding="utf-8",
            )
            (root / "corpus" / "languages" / "ja" / "terms.jsonl").write_text(
                json.dumps({"concept": "c:hello", "term": "こんにちは", "review": "auto_imported"}) + "\n",
                encoding="utf-8",
            )
            items = ai_content_review._load_inputs(root, {"terms"})
            self.assertEqual(len(items), 1)
            self.assertEqual(items[0]["lang"], "ja")
            self.assertEqual(items[0]["reference"]["gloss_en"], "hello")
            self.assertEqual(items[0]["reference"]["other_language_terms"]["es"], "hola")

    def test_multilingual_package_groups_terms_lessons_and_alphabets(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            corpus = root / "corpus"
            (corpus / "languages" / "es" / "lessons").mkdir(parents=True)
            (corpus / "alphabets").mkdir(parents=True)
            (corpus / "concepts.jsonl").write_text(
                json.dumps({"id": "c:hello", "gloss_es": "hola"}) + "\n",
                encoding="utf-8",
            )
            (corpus / "languages" / "es" / "terms.jsonl").write_text(
                json.dumps({"concept": "c:hello", "lang": "es", "term": "hola"}) + "\n",
                encoding="utf-8",
            )
            lesson = {"id": "es-u1-l1", "lang": "es", "title": {"es": "Saludos"}}
            (corpus / "languages" / "es" / "lessons" / "u1-l1.json").write_text(
                json.dumps(lesson), encoding="utf-8"
            )
            (corpus / "alphabets" / "es.json").write_text(
                json.dumps({"lang": "es", "sections": []}), encoding="utf-8"
            )
            result = build_multilingual_content.build(root)
            payload = json.loads((root / "data" / "multilingual-content.json").read_text(encoding="utf-8"))
            self.assertEqual(result["languages"], 1)
            self.assertIn("c:hello", payload["translations"])
            self.assertIn("es-u1-l1", payload["lessons"]["es"])
            self.assertIn("es", payload["alphabets"])


if __name__ == "__main__":
    unittest.main()
