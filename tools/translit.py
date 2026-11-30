"""Deterministic transliteration driven by Language Pack capabilities.

The language descriptor selects script, direction and transliteration mode.
Providers are local deterministic adapters; manual and none policies are never
overwritten by an automatic romanizer.
"""
from __future__ import annotations

import sys
from pathlib import Path

from . import common, language_registry

CYRILLIC = {
    "а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "е": "e", "ё": "yo",
    "ж": "zh", "з": "z", "и": "i", "й": "y", "к": "k", "л": "l", "м": "m",
    "н": "n", "о": "o", "п": "p", "р": "r", "с": "s", "т": "t", "у": "u",
    "ф": "f", "х": "kh", "ц": "ts", "ч": "ch", "ш": "sh", "щ": "shch",
    "ъ": "", "ы": "y", "ь": "", "э": "e", "ю": "yu", "я": "ya",
    "і": "i", "ї": "yi", "є": "ye", "ґ": "g", "ў": "u",
}
GREEK = {
    "α": "a", "β": "v", "γ": "g", "δ": "d", "ε": "e", "ζ": "z", "η": "i",
    "θ": "th", "ι": "i", "κ": "k", "λ": "l", "μ": "m", "ν": "n", "ξ": "x",
    "ο": "o", "π": "p", "ρ": "r", "σ": "s", "ς": "s", "τ": "t", "υ": "y",
    "φ": "f", "χ": "ch", "ψ": "ps", "ω": "o",
    "ά": "a", "έ": "e", "ή": "i", "ί": "i", "ό": "o", "ύ": "y", "ώ": "o",
    "ϊ": "i", "ϋ": "y", "ΐ": "i", "ΰ": "y",
}

_ja = None
_zh = None


def romaji(term: str) -> str:
    """Romanize Japanese with Hepburn (kanji -> reading -> romaji)."""
    global _ja
    if _ja is None:
        import pykakasi
        _ja = pykakasi.kakasi()
    parts = [item.get("hepburn", "") for item in _ja.convert(term)]
    return " ".join(part for part in (value.strip() for value in parts) if part)


def pinyin(term: str) -> str:
    """Romanize Chinese with tone-marked pinyin."""
    global _zh
    if _zh is None:
        from pypinyin import Style, lazy_pinyin
        _zh = (lazy_pinyin, Style.TONE)
    lazy, style = _zh
    return " ".join(lazy(term, style=style))


def table_translit(term: str, table: dict[str, str]) -> str:
    """Romanize character by character, preserving uppercase initials."""
    out = []
    for char in term:
        low = char.lower()
        if low in table:
            value = table[low]
            out.append(value.capitalize() if char.isupper() and value else value)
        else:
            out.append(char)
    return "".join(out)


PROVIDERS = {
    "pykakasi-hepburn": romaji,
    "pypinyin-tone": pinyin,
    "cyrillic-table": lambda value: table_translit(value, CYRILLIC),
    "greek-table": lambda value: table_translit(value, GREEK),
}
DEFAULT_PROVIDER_BY_SCRIPT = {
    "japanese": "pykakasi-hepburn",
    "han": "pypinyin-tone",
    "cyrillic": "cyrillic-table",
    "greek": "greek-table",
}


def transliterate(term: str, lang: str = "", script: str | None = None,
                  provider: str | None = None) -> str:
    """Run a named local provider; script defaults are a compatibility helper."""
    provider_name = provider or DEFAULT_PROVIDER_BY_SCRIPT.get(script or "")
    expected_script = language_registry.PROVIDER_SCRIPTS.get(provider_name or "")
    if provider_name and (expected_script is None or (script and script != expected_script)):
        return ""
    function = PROVIDERS.get(provider_name or "")
    if function is None:
        return ""
    try:
        return function(str(term or ""))
    except Exception:
        return ""


def apply_lang(rows, lang: str, script: str | None = None,
               provider: str | None = None, mode: str | None = None):
    """Return (updated rows, count); manual/none policies preserve authored values.

    Omitting mode retains the historical script-based behavior for callers that
    use this helper directly. The repository CLI always passes descriptor mode.
    """
    generates = (
        mode == "provider" if mode is not None
        else bool(provider or DEFAULT_PROVIDER_BY_SCRIPT.get(script or ""))
    )
    changed = 0
    out = []
    for original in rows:
        row = dict(original)
        if script and row.get("script") != script:
            row["script"] = script
        if generates:
            value = transliterate(str(row.get("term") or ""), lang, script, provider)
            if value and row.get("translit") != value:
                row["translit"] = value
        if row != original:
            changed += 1
        out.append(row)
    return out, changed


def scripts_from_alphabets(repo) -> dict:
    """Return language -> script from alphabet metadata."""
    directory = Path(repo) / "corpus" / "alphabets"
    mapping = {}
    if directory.exists():
        for path in sorted(directory.glob("*.json")):
            obj = common.read_json(path, default={}) or {}
            if obj.get("script"):
                mapping[path.stem] = obj["script"]
    return mapping


def coverage(rows, script) -> tuple[int, int]:
    """Return (rows with reading, rows missing reading) for non-Latin scripts."""
    if script in ("latin", ""):
        return 0, 0
    missing = sum(1 for row in rows if not row.get("translit"))
    return len(rows) - missing, missing


def _language_policy(repo: Path, code: str, alphabet_scripts: dict) -> dict:
    descriptor_path = repo / "corpus" / "languages" / code / "language.json"
    descriptor = common.read_json(descriptor_path, default={}) or {}
    return {
        "script": descriptor.get("script") or alphabet_scripts.get(code, ""),
        "mode": (descriptor.get("transliteration") or {}).get("mode", "manual"),
        "provider": (descriptor.get("transliteration") or {}).get("provider"),
    }


def run(repo_dir, apply: bool = False, langs=None) -> int:
    repo = Path(repo_dir)
    languages_dir = repo / "corpus" / "languages"
    alphabet_scripts = scripts_from_alphabets(repo)
    selected = langs or sorted(path.name for path in languages_dir.iterdir() if path.is_dir())
    total = 0
    gaps: list[str] = []
    for code in selected:
        terms_path = languages_dir / code / "terms.jsonl"
        rows = common.read_jsonl(terms_path)
        if not rows:
            continue
        policy = _language_policy(repo, code, alphabet_scripts)
        script, mode, provider = policy["script"], policy["mode"], policy["provider"]
        updated, changed = apply_lang(
            rows, code, script, provider=provider, mode=mode
        )
        total += changed
        ready, missing = coverage(updated, script)
        print(f"{code}: {changed} filas ({'escrito' if apply else 'en seco'})"
              + (f" | translit {ready}/{ready + missing}" if script not in
                 ("latin", "") else ""))
        if mode in {"manual", "provider"} and missing:
            gaps.append(f"{code} ({missing} sin translit)")
        if apply and changed:
            common.write_jsonl(terms_path, updated)
    print(f"total: {total} filas {'escritas' if apply else 'por escribir'}")
    if gaps:
        print("AVISO cobertura de transliteración pendiente:", ", ".join(gaps))
    return 0


def main(argv=None) -> int:
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", nargs="?", default=".")
    parser.add_argument("--apply", action="store_true",
                        help="escribe el corpus (por defecto sólo informa)")
    parser.add_argument("--langs", default="",
                        help="lista separada por comas para acotar idiomas")
    args = parser.parse_args(argv)
    selected = [value.strip() for value in args.langs.split(",") if value.strip()] or None
    return run(args.repo, apply=args.apply, langs=selected)


if __name__ == "__main__":
    sys.exit(main())
