import json
import tempfile
import unittest
from pathlib import Path

from tools import build_multilingual_content


class MultilingualContentBuildTests(unittest.TestCase):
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
