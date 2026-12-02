"""Gate diagnóstico de calidad léxica; informa sin reescribir el corpus."""
from __future__ import annotations

import re
import sys
from collections import Counter
from pathlib import Path

from . import common

CJK_LANGS = ("zh", "ja")
COGNATE_OK = {"es", "en", "gl", "pt", "it", "fr", "ca", "de"}
SPLIT = re.compile(r"[,;/|，、;；]+")
PAREN_ONLY = re.compile(r"^[(\[].*[)\]]\.?$")
PUNCT = " .,;:!?¡¿\"'()[]"


def _norm(text) -> str:
    return re.sub(r"\s+", " ", str(text or "").strip().lower()).strip(PUNCT)


def _segments(term: str) -> list[str]:
    return [part for part in (_norm(part) for part in SPLIT.split(term)) if part]


def issues(term_row: dict, gloss_es: str | None = None,
           lang: str | None = None) -> list[str]:
    """Return deterministic diagnostics for one term without modifying it."""
    term = term_row.get("term")
    lang = lang or term_row.get("lang")
    if not isinstance(term, str) or not term.strip():
        return ["vacío"]

    text = term.strip()
    out: list[str] = []
    if not any(char.isalnum() for char in text):
        out.append("placeholder")
    if PAREN_ONLY.match(text):
        out.append("solo-paréntesis")

    if "/" not in str(gloss_es or ""):
        segments = _segments(text)
        if len(segments) >= 2 and len(set(segments)) < len(segments):
            out.append("repetición")

    if "\n" in term:
        out.append("salto-de-línea")
    if lang in CJK_LANGS and re.search(r"[,，、;；]", text):
        out.append("posible-run-on")
    if len(text.split()) >= 9:
        out.append("frase-larga")
    if gloss_es and lang not in COGNATE_OK and len(gloss_es) >= 4 \
            and _norm(text) == _norm(gloss_es):
        out.append("sin-traducir")
    return out


def analyze(corpus_dir, show=0) -> dict:
    """Return diagnostic counts by language and optional examples."""
    corpus = Path(corpus_dir)
    concepts = {
        concept["id"]: concept
        for concept in common.read_jsonl(corpus / "concepts.jsonl")
    }
    languages_dir = corpus / "languages"
    by_lang: dict[str, Counter] = {}
    samples: dict[str, list] = {}
    for language_dir in sorted(path for path in languages_dir.iterdir() if path.is_dir()):
        lang = language_dir.name
        counts: Counter = Counter()
        picked: list = []
        for row in common.read_jsonl(language_dir / "terms.jsonl"):
            found = issues(
                row, concepts.get(row.get("concept"), {}).get("gloss_es"), lang
            )
            if found:
                counts.update(found)
                if len(picked) < show:
                    picked.append((row.get("concept"), row.get("term"), found))
        by_lang[lang] = counts
        samples[lang] = picked
    return {"by_lang": by_lang, "samples": samples}


def run(corpus_dir, show=0, fail_on=None) -> int:
    report = analyze(corpus_dir, show=show)
    by_lang = report["by_lang"]
    total = sum(sum(counts.values()) for counts in by_lang.values())
    print(f"calidad: {total} avisos en {sum(1 for counts in by_lang.values() if counts)} idiomas")
    for lang in sorted(by_lang):
        counts = by_lang[lang]
        if counts:
            print(f"  {lang}: {sum(counts.values())} {dict(counts)}")
    for lang in sorted(report["samples"]):
        for concept, term, found in report["samples"][lang]:
            print(f"    [{lang}] {concept} = {term!r} -> {found}")
    if fail_on is not None and total > fail_on:
        return 1
    return 0


def main(argv=None) -> int:
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", nargs="?", default="corpus")
    parser.add_argument("--show", type=int, default=0,
                        help="muestras por idioma (0 = ninguna)")
    parser.add_argument("--strict", action="store_true",
                        help="falla si hay cualquier aviso")
    args = parser.parse_args(argv)
    return run(args.corpus, show=args.show, fail_on=0 if args.strict else None)


if __name__ == "__main__":
    sys.exit(main())
