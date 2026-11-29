"""AI-assisted multilingual review. Read-only by default; never rewrites the corpus."""
from __future__ import annotations

import argparse
import datetime
import json
import os
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

from . import common

DEFAULT_BASE_URL = "http://127.0.0.1:1234/v1"
DEFAULT_BATCH = 8
REVIEW_TYPES = {"concepts", "terms", "lessons", "alphabets"}


def _load_inputs(repo: Path, kinds: set[str], pending_only: bool = True) -> list[dict]:
    corpus = repo / "corpus"
    concepts = {row["id"]: row for row in common.read_jsonl(corpus / "concepts.jsonl")}
    languages_dir = corpus / "languages"
    term_maps: dict[str, dict[str, dict]] = {}
    for lang_dir in sorted(p for p in languages_dir.iterdir() if p.is_dir()):
        lang = lang_dir.name
        term_maps[lang] = {
            row["concept"]: row
            for row in common.read_jsonl(lang_dir / "terms.jsonl")
        }

    items: list[dict] = []
    if "concepts" in kinds:
        for concept_id, concept in concepts.items():
            translations = {
                lang: mapping[concept_id].get("term", "")
                for lang, mapping in term_maps.items()
                if concept_id in mapping
            }
            items.append({
                "id": f"concept:{concept_id}",
                "content_type": "concept",
                "lang": "es",
                "reference": {"translations_by_language": translations},
                "current": concept,
            })

    if "terms" in kinds:
        for lang in sorted(term_maps):
            for concept_id, row in term_maps[lang].items():
                if pending_only and row.get("review") == "verified":
                    continue
                concept = concepts.get(concept_id, {})
                siblings = {
                    other_lang: other.get("term", "")
                    for other_lang, mapping in term_maps.items()
                    if other_lang != lang and (other := mapping.get(concept_id))
                }
                items.append({
                    "id": f"term:{lang}:{concept_id}",
                    "content_type": "term",
                    "lang": lang,
                    "reference": {
                        "concept_id": concept_id,
                        "domain": concept.get("domain"),
                        "gloss_es": concept.get("gloss_es"),
                        "gloss_en": concept.get("gloss_en"),
                        "other_language_terms": siblings,
                    },
                    "current": row,
                })

    if "lessons" in kinds:
        for lang_dir in sorted(p for p in languages_dir.iterdir() if p.is_dir()):
            lesson_dir = lang_dir / "lessons"
            if not lesson_dir.exists():
                continue
            for path in sorted(lesson_dir.glob("*.json")):
                lesson = common.read_json(path, default={})
                items.append({
                    "id": f"lesson:{lang_dir.name}:{path.stem}",
                    "content_type": "lesson",
                    "lang": lang_dir.name,
                    "source_path": str(path.relative_to(repo)),
                    "reference": {"available_languages": sorted(term_maps)},
                    "current": lesson,
                })

    if "alphabets" in kinds:
        alphabet_dir = corpus / "alphabets"
        for path in sorted(alphabet_dir.glob("*.json")):
            alphabet = common.read_json(path, default={})
            items.append({
                "id": f"alphabet:{path.stem}",
                "content_type": "alphabet",
                "lang": path.stem,
                "source_path": str(path.relative_to(repo)),
                "reference": {"available_languages": sorted(term_maps)},
                "current": alphabet,
            })
    return items


def _system_prompt() -> str:
    return (
        "You are a senior multilingual lexicographer, translator and language teacher. "
        "Audit the supplied language-learning content against its meaning, not merely "
        "surface similarity. For canonical concepts, detect ambiguous or merged senses, "
        "unclear register labels and source glosses that cannot be translated consistently; "
        "do not change concept IDs and recommend splitting a concept in rationale when "
        "one ID mixes unrelated senses. Use Spanish and English glosses as semantic pivots and "
        "sibling translations only as supporting evidence; never assume a majority vote "
        "is correct. For Japanese assess natural usage, politeness, particles and Hepburn "
        "romaji; for Mandarin assess simplified characters and tone-marked Hanyu Pinyin; "
        "for Hindi assess Devanagari and IAST; for Urdu assess Urdu usage, Nastaliq script "
        "content and Roman Urdu; for other languages assess grammar, register, dialect and "
        "idiomatic usage. Check lesson prompts, answers, distractors, consistency, "
        "explanations and level appropriateness. For lesson records, localize title, "
        "objectives, explanation and exercise titles into EVERY locale listed in "
        "reference.available_languages when keys are missing; preserve every existing "
        "locale value and keep learner prompts in their intended source language. Verify "
        "target-language dialogue and answer values against the canonical concept. For "
        "alphabet records, localize title, intro, section titles and column labels into "
        "EVERY locale listed in reference.available_languages when missing, preserving "
        "existing locales. Check alphabet facts and writing-system claims. "
        "Do not invent IPA or transliterations when uncertain. Return ONLY one "
        "JSON object with key 'reviews', containing exactly one result per input item. "
        "Each result must contain id, verdict (correct|minor_issue|major_issue|uncertain), "
        "confidence (0..1), issues (array of short objects with code, severity, explanation), "
        "proposed_record (complete corrected record or null), and rationale. "
        "A proposal must preserve unrelated metadata and concept IDs. If evidence is "
        "insufficient, use verdict uncertain, confidence <= 0.6 and proposed_record null. "
        "Do not claim native-speaker verification."
    )


def _call_model(items: list[dict], *, base_url: str, model: str,
                api_key: str | None, timeout: int) -> list[dict]:
    payload = {
        "model": model,
        "temperature": 0,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": _system_prompt()},
            {"role": "user", "content": json.dumps(
                {"task": "Review every item independently.", "items": items},
                ensure_ascii=False,
            )},
        ],
    }
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    request = urllib.request.Request(
        base_url.rstrip("/") + "/chat/completions",
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers=headers,
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            result = json.loads(response.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError) as exc:
        raise RuntimeError(f"LLM endpoint unavailable: {exc}") from exc
    try:
        content = result["choices"][0]["message"]["content"]
        decoded = json.loads(content)
        reviews = decoded["reviews"]
    except (KeyError, IndexError, TypeError, json.JSONDecodeError) as exc:
        raise ValueError("LLM response is not the expected JSON reviews object") from exc
    if not isinstance(reviews, list):
        raise ValueError("LLM response 'reviews' must be an array")
    for review in reviews:
        if not isinstance(review, dict):
            raise ValueError("Each review must be a JSON object")
        if review.get("verdict") not in {"correct", "minor_issue", "major_issue", "uncertain"}:
            raise ValueError(f"Invalid verdict for {review.get('id')}")
        confidence = review.get("confidence")
        if not isinstance(confidence, (int, float)) or not 0 <= confidence <= 1:
            raise ValueError(f"Invalid confidence for {review.get('id')}")
        if not isinstance(review.get("issues"), list):
            raise ValueError(f"Invalid issues list for {review.get('id')}")
        if review.get("proposed_record") is not None and not isinstance(review["proposed_record"], dict):
            raise ValueError(f"Invalid proposed_record for {review.get('id')}")
    expected = {item["id"] for item in items}
    actual = {review.get("id") for review in reviews if isinstance(review, dict)}
    if expected != actual:
        raise ValueError(
            f"LLM returned mismatched item IDs: missing={sorted(expected-actual)}, "
            f"unexpected={sorted(actual-expected)}"
        )
    return reviews


def run(repo_dir: str | Path, *, kinds: set[str], langs: set[str] | None = None,
        pending_only: bool = True, base_url: str = DEFAULT_BASE_URL,
        model: str = "", api_key: str | None = None, output: str | Path | None = None,
        batch_size: int = DEFAULT_BATCH, max_items: int = 0, timeout: int = 180) -> dict:
    if not kinds or not kinds <= REVIEW_TYPES:
        raise ValueError(f"kinds must be selected from {sorted(REVIEW_TYPES)}")
    if not model:
        raise ValueError("Set --model or NAIRA_LLM_MODEL")
    repo = Path(repo_dir)
    items = _load_inputs(repo, kinds, pending_only=pending_only)
    if langs:
        items = [item for item in items if item["lang"] in langs]
    if max_items > 0:
        items = items[:max_items]
    output_path = Path(output) if output else repo / "reports" / "ai-review" / "proposals.jsonl"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    completed = set()
    if output_path.exists():
        for line in output_path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                completed.add(json.loads(line).get("id"))
    todo = [item for item in items if item["id"] not in completed]
    counts = {"correct": 0, "minor_issue": 0, "major_issue": 0, "uncertain": 0}
    try:
        source_revision = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=repo, capture_output=True,
            text=True, timeout=5, check=True
        ).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        source_revision = None
    with output_path.open("a", encoding="utf-8", newline="\n") as stream:
        for content_type in sorted({item["content_type"] for item in todo}):
            typed = [item for item in todo if item["content_type"] == content_type]
            effective_batch = batch_size if content_type == "term" else 1
            for offset in range(0, len(typed), effective_batch):
                batch = typed[offset:offset + effective_batch]
                reviews = _call_model(batch, base_url=base_url, model=model,
                                      api_key=api_key, timeout=timeout)
                snapshots = {item["id"]: item for item in batch}
                for review in reviews:
                    original = snapshots[review["id"]]
                    review["content_type"] = original["content_type"]
                    review["lang"] = original["lang"]
                    review["input_snapshot"] = original["current"]
                    review["reference_snapshot"] = original["reference"]
                    review["reviewer"] = "ai-assisted"
                    review["model"] = model
                    review["reviewed_at"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
                    review["source_revision"] = source_revision
                    review["review_status"] = "proposal_only"
                    review["corpus_modified"] = False
                    stream.write(json.dumps(review, ensure_ascii=False) + "\n")
                    verdict = review.get("verdict")
                    if verdict in counts:
                        counts[verdict] += 1
                stream.flush()
    return {
        "selected": len(items),
        "already_reviewed": len(completed),
        "processed_this_run": len(todo),
        "output": str(output_path),
        "verdicts_this_run": counts,
        "corpus_modified": False,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", nargs="?", default=".")
    parser.add_argument("--types", default="concepts,terms,lessons,alphabets")
    parser.add_argument("--langs", default="", help="Comma-separated language codes")
    parser.add_argument("--all", action="store_true", help="Include verified term rows")
    parser.add_argument("--base-url", default=os.environ.get("NAIRA_LLM_BASE_URL", DEFAULT_BASE_URL))
    parser.add_argument("--model", default=os.environ.get("NAIRA_LLM_MODEL", ""))
    parser.add_argument("--api-key", default=os.environ.get("NAIRA_LLM_API_KEY", ""))
    parser.add_argument("--output", default="")
    parser.add_argument("--batch-size", type=int, default=DEFAULT_BATCH)
    parser.add_argument("--max-items", type=int, default=0)
    parser.add_argument("--timeout", type=int, default=180)
    args = parser.parse_args(argv)
    try:
        result = run(
            args.repo,
            kinds={value.strip() for value in args.types.split(",") if value.strip()},
            langs={value.strip() for value in args.langs.split(",") if value.strip()} or None,
            pending_only=not args.all,
            base_url=args.base_url,
            model=args.model,
            api_key=args.api_key or None,
            output=args.output or None,
            batch_size=args.batch_size,
            max_items=args.max_items,
            timeout=args.timeout,
        )
    except (ValueError, RuntimeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
