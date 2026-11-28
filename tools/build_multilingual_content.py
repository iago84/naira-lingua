"""Build a unified, language-neutral JSON package for all corpus content."""
from __future__ import annotations

import sys
from pathlib import Path
from . import common


def build(repo_dir: str | Path) -> dict:
    repo = Path(repo_dir)
    corpus = repo / "corpus"
    concepts = common.read_jsonl(corpus / "concepts.jsonl")
    languages = {}
    for lang_dir in sorted(p for p in (corpus / "languages").iterdir() if p.is_dir()):
        lang = lang_dir.name
        terms = common.read_jsonl(lang_dir / "terms.jsonl")
        lessons = []
        lesson_dir = lang_dir / "lessons"
        if lesson_dir.exists():
            lessons = [
                common.read_json(path, default={})
                for path in sorted(lesson_dir.glob("*.json"))
            ]
        languages[lang] = {
            "terms": {row["concept"]: row for row in terms},
            "lessons": {lesson.get("id", path.stem): lesson
                        for path, lesson in zip(sorted(lesson_dir.glob("*.json"))
                                                if lesson_dir.exists() else [], lessons)},
        }

    alphabets = {
        path.stem: common.read_json(path, default={})
        for path in sorted((corpus / "alphabets").glob("*.json"))
    }
    concept_index = {row["id"]: row for row in concepts}
    content = {
        "schema_version": 1,
        "languages": sorted(languages),
        "concepts": concept_index,
        "translations": {
            concept_id: {
                lang: bundle["terms"][concept_id]
                for lang, bundle in languages.items()
                if concept_id in bundle["terms"]
            }
            for concept_id in concept_index
        },
        "lessons": {
            lang: bundle["lessons"] for lang, bundle in languages.items()
        },
        "alphabets": alphabets,
    }
    output = repo / "data" / "multilingual-content.json"
    common.write_json(output, content)
    return {
        "output": str(output.relative_to(repo)),
        "concepts": len(concepts),
        "languages": len(languages),
        "translations": sum(len(bundle["terms"]) for bundle in languages.values()),
        "lessons": sum(len(bundle["lessons"]) for bundle in languages.values()),
        "alphabets": len(alphabets),
    }


def main(argv=None) -> int:
    repo = argv[0] if argv else "."
    print(common.json.dumps(build(repo), ensure_ascii=False, indent=2)
          if hasattr(common, "json") else build(repo))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
