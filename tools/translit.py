"""Transliteración y escritura del corpus.

Rellena dos campos del schema de términos:

* ``translit`` — romanización legible para quien no lee el alfabeto: rōmaji
  (Hepburn) para japonés, pinyin con tonos para chino, y tablas sin dependencias
  para cirílico y griego. Los idiomas que ya traen transliteración curada
  (``hi``, ``ur``) no se tocan.
* ``script`` — familia de escritura del idioma (``latin``, ``devanagari``,
  ``arabic``, ``japanese``, ``han``, ``cyrillic``, ``greek``), útil para elegir
  fuente y dirección.

El **script se toma del alfabeto** (``corpus/alphabets/<lang>.json``): el alta de
un idioma nuevo no requiere tocar este módulo mientras exista su alfabeto, y los
scripts romanizables se descubren por sí solos. ``SCRIPT_BY_LANG`` queda sólo
como respaldo cuando no hay fichero de alfabeto.

Es idempotente: sólo rellena ``translit`` en los scripts con proveedor (donde el
valor se recalcula siempre, así que reejecutar nunca deja valores obsoletos) y
fija ``script`` si falta o difiere. Por defecto **no escribe** (dry-run); hay que
pasar ``--apply``.

Uso::

    python -m tools.translit .            # informe en seco
    python -m tools.translit . --apply    # escribe el corpus
"""
from __future__ import annotations
import sys
from pathlib import Path
from . import common

# Respaldo si un idioma no tiene fichero de alfabeto. El alfabeto manda.
SCRIPT_BY_LANG = {
    "es": "latin", "en": "latin", "fr": "latin", "it": "latin",
    "pt": "latin", "de": "latin", "gl": "latin", "sw": "latin",
    "hi": "devanagari", "ur": "arabic", "ja": "japanese", "zh": "han",
}

# Tablas sin dependencias para los scripts romanizables más comunes. Añadir un
# script nuevo es añadir su tabla aquí (o su proveedor en ``PROVIDERS``).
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
    """Romaniza japonés con Hepburn (kanji → lectura → rōmaji).

    Los tokens se separan con un espacio para que los compuestos
    (``正式な挨拶`` → ``seishiki na aisatsu``) sean legibles.
    """
    global _ja
    if _ja is None:
        import pykakasi
        _ja = pykakasi.kakasi()
    parts = [item.get("hepburn", "") for item in _ja.convert(term)]
    return " ".join(p for p in (s.strip() for s in parts) if p)


def pinyin(term: str) -> str:
    """Romaniza chino con pinyin y tonos (``nǐ hǎo``)."""
    global _zh
    if _zh is None:
        from pypinyin import Style, lazy_pinyin
        _zh = (lazy_pinyin, Style.TONE)
    lazy, style = _zh
    return " ".join(lazy(term, style=style))


def table_translit(term: str, table: dict[str, str]) -> str:
    """Romaniza carácter a carácter con una tabla, preservando mayúsculas."""
    out = []
    for ch in term:
        low = ch.lower()
        if low in table:
            val = table[low]
            out.append(val.capitalize() if ch.isupper() and val else val)
        else:
            out.append(ch)
    return "".join(out)


# Script → proveedor de romanización. Sólo estos scripts se recalculan siempre;
# el resto (devanagari, arabic, latin) llega curado o no necesita translit.
PROVIDERS = {
    "japanese": romaji,
    "han": pinyin,
    "cyrillic": lambda t: table_translit(t, CYRILLIC),
    "greek": lambda t: table_translit(t, GREEK),
}


def transliterate(term: str, lang: str, script: str | None = None) -> str:
    script = script or SCRIPT_BY_LANG.get(lang, "")
    provider = PROVIDERS.get(script)
    if not provider:
        return ""
    try:
        return provider(str(term or ""))
    except Exception:
        return ""


def apply_lang(rows, lang, script=None):
    """Devuelve ``(filas_nuevas, n_cambiadas)`` sin escribir nada.

    En los scripts con proveedor el campo ``translit`` se recalcula siempre desde
    el término, así que reejecutar nunca deja valores obsoletos.
    """
    script = script or SCRIPT_BY_LANG.get(lang)
    generates = script in PROVIDERS
    changed = 0
    out = []
    for r in rows:
        row = dict(r)
        if script and row.get("script") != script:
            row["script"] = script
        if generates:
            value = transliterate(str(row.get("term") or ""), lang, script)
            if value and row.get("translit") != value:
                row["translit"] = value
        if row != r:
            changed += 1
        out.append(row)
    return out, changed


def scripts_from_alphabets(repo) -> dict:
    """Mapa ``lang -> script`` leyendo ``corpus/alphabets/<lang>.json``."""
    adir = Path(repo) / "corpus" / "alphabets"
    mapping = {}
    if adir.exists():
        for fp in sorted(adir.glob("*.json")):
            obj = common.read_json(fp, default={}) or {}
            if obj.get("script"):
                mapping[fp.stem] = obj["script"]
    return mapping


def coverage(rows, script) -> tuple[int, int]:
    """``(con_proveedor, sin_translit)`` para un idioma no latino."""
    if script in ("latin", ""):
        return 0, 0
    missing = sum(1 for r in rows if not r.get("translit"))
    return len(rows) - missing, missing


def run(repo_dir, apply: bool = False, langs=None) -> int:
    repo = Path(repo_dir)
    langs_dir = repo / "corpus" / "languages"
    smap = scripts_from_alphabets(repo)
    langs = langs or sorted(p.name for p in langs_dir.iterdir() if p.is_dir())
    total = 0
    gaps: list[str] = []
    for lg in langs:
        path = langs_dir / lg / "terms.jsonl"
        rows = common.read_jsonl(path)
        if not rows:
            continue
        script = smap.get(lg) or SCRIPT_BY_LANG.get(lg, "")
        out, changed = apply_lang(rows, lg, script)
        total += changed
        ready, missing = coverage(out, script)
        print(f"{lg}: {changed} filas ({'escrito' if apply else 'en seco'})"
              + (f" | translit {ready}/{ready + missing}" if script not in
                 ("latin", "") else ""))
        if missing:
            gaps.append(f"{lg} ({missing} sin translit)")
        if apply and changed:
            common.write_jsonl(path, out)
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
    langs = [x.strip() for x in args.langs.split(",") if x.strip()] or None
    return run(args.repo, apply=args.apply, langs=langs)


if __name__ == "__main__":
    sys.exit(main())
