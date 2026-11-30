"""Validación determinista de conceptos y términos del corpus."""
from __future__ import annotations

import sys
from pathlib import Path

from . import common


def _has_alphanumeric(value: str) -> bool:
    """Unicode-aware check: scripts such as Han, Kana and Devanagari count."""
    return any(char.isalnum() for char in value)


def validate_concepts(rows: list[dict]) -> list[str]:
    errors, seen = [], set()
    for i, row in enumerate(rows):
        for field in common.CONCEPT_REQUIRED:
            if not row.get(field):
                errors.append(f"concept[{i}]: falta '{field}'")
        concept_id = row.get("id")
        if concept_id in seen:
            errors.append(f"concept[{i}]: id duplicado '{concept_id}'")
        seen.add(concept_id)
    return errors


def validate_terms(rows: list[dict], concept_ids: set[str],
                   policies: dict | None = None) -> list[str]:
    errors = []
    seen_concept_lang = set()
    seen_exact = set()

    for i, row in enumerate(rows):
        for field in common.TERM_REQUIRED:
            if not row.get(field):
                errors.append(f"term[{i}]: falta '{field}'")

        term = row.get("term")
        if not isinstance(term, str):
            errors.append(f"term[{i}]: 'term' debe ser texto")
            term_text = ""
        else:
            term_text = term.strip()
            if not _has_alphanumeric(term_text):
                errors.append(f"term[{i}]: placeholder o valor sin contenido léxico")

        if row.get("review") not in common.REVIEW_STATES:
            errors.append(f"term[{i}]: review inválido '{row.get('review')}'")

        concept_id = row.get("concept")
        lang = row.get("lang")
        if concept_id and concept_id not in concept_ids:
            errors.append(f"term[{i}]: concept desconocido '{concept_id}'")

        concept_lang = (concept_id, lang)
        if concept_id and lang and concept_lang in seen_concept_lang:
            errors.append(
                f"term[{i}]: concept/lang duplicado '{concept_id}' / '{lang}'; "
                "usa un único registro con alternativas explícitas"
            )
        seen_concept_lang.add(concept_lang)

        exact_key = (concept_id, lang, term_text)
        if exact_key in seen_exact:
            errors.append(f"term[{i}]: duplicado {exact_key}")
        seen_exact.add(exact_key)

        policy = (policies or {}).get(lang, {})
        expected_script = policy.get("script")
        actual_script = row.get("script")
        if expected_script and actual_script != expected_script:
            errors.append(
                f"term[{i}]: script inválido para {lang}: "
                f"esperado '{expected_script}', recibido '{actual_script}'"
            )

        mode = policy.get("transliteration_mode", "none")
        if expected_script and expected_script != "latin" and mode in {"manual", "provider"}:
            reading = row.get("translit")
            if not isinstance(reading, str) or not reading.strip():
                errors.append(
                    f"term[{i}]: falta lectura/transliteración para idioma {lang}"
                )

    return errors


def review_report(terms: list[dict]) -> dict:
    report = {state: 0 for state in common.REVIEW_STATES}
    report["otros"] = 0
    for row in terms:
        state = row.get("review")
        if state in report:
            report[state] += 1
        else:
            report["otros"] += 1
    return report


def run(corpus_dir) -> int:
    corpus = Path(corpus_dir)
    concepts = common.read_jsonl(corpus / "concepts.jsonl")
    concept_ids = {concept.get("id") for concept in concepts}
    errors = validate_concepts(concepts)
    all_terms = []
    languages_dir = corpus / "languages"
    if languages_dir.exists():
        for language_dir in sorted(path for path in languages_dir.iterdir() if path.is_dir()):
            terms = common.read_jsonl(language_dir / "terms.jsonl")
            all_terms.extend(terms)
            descriptor = common.read_json(language_dir / "language.json", default={}) or {}
            transliteration = descriptor.get("transliteration") or {}
            policy = {
                "script": descriptor.get("script"),
                "transliteration_mode": transliteration.get("mode", "none"),
            }
            errors.extend(validate_terms(
                terms, concept_ids, policies={language_dir.name: policy}
            ))
    report = review_report(all_terms)
    print(f"conceptos: {len(concepts)} | términos: {len(all_terms)}")
    print("revisión:", report)
    for error in errors:
        print("ERROR:", error)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(run(sys.argv[1] if len(sys.argv) > 1 else "corpus"))
