"""Andamiaje de un idioma nuevo en el corpus naira-lingua.

Da de alta un idioma con un solo comando y deja el corpus listo para rellenar sus
términos. Por defecto **no escribe nada** (dry-run): muestra los ficheros que
crearía y el plan de trabajo. Con ``--apply`` materializa lo que puede
automatizarse de forma segura e idempotente:

* ``corpus/languages/<code>/terms.jsonl`` (vacío) y su carpeta ``lessons/``.
* ``corpus/alphabets/<code>.json`` cuando el script es ``latin`` (se genera el
  abecedario completo A–Z, válido para ``validate_alphabets``). Para scripts no
  latinos se imprime una plantilla para rellenar a mano (no se inventa contenido).
* la entrada correspondiente en el registro de la UI ``js/langs.js``.

El resto del alta es determinista y no requiere tocar código: el **script** se
lee del alfabeto (``tools/translit``), las lecciones se generan desde el corpus
(``tools/build_lessons``) y el dataset se compila con ``tools/build``.

Uso::

    python -m tools.new_language . --code ru --name "Русский" --script cyrillic \
        --flag 🇷🇺 --title-es "Ruso: el alfabeto" --title-en "Russian: the alphabet"
    python -m tools.new_language . --code ru --name "Русский" --script cyrillic --apply
"""
from __future__ import annotations
import argparse, json, re, string, sys
from pathlib import Path
from . import common

LATIN = "latin"
CODE_RE = re.compile(r"^[a-z]{2,3}$")

NON_LATIN_TEMPLATE = {
    "lang": "<code>",
    "script": "<script>",
    "direction": "<ltr|rtl>",
    "title": {"es": "<Título en español>", "en": "<English title>"},
    "intro": {"es": "<descripción breve>", "en": "<short description>"},
    "sections": [
        {
            "title": {"es": "Alfabeto", "en": "Alphabet"},
            "columns": [
                {"key": "char", "label": {"es": "Signo", "en": "Glyph"}},
                {"key": "translit", "label": {"es": "Romanización", "en": "Romanisation"}},
            ],
            "items": [{"char": "<letra>", "translit": "<romanización>"}],
        }
    ],
}


def latin_alphabet(code: str, title_es: str, title_en: str) -> dict:
    """Abecedario A–Z válido para ``validate_alphabets`` (script latino)."""
    return {
        "lang": code,
        "script": LATIN,
        "direction": "ltr",
        "title": {"es": title_es, "en": title_en},
        "intro": {
            "es": "Alfabeto latino básico. Amplía la sección con las letras "
                  "propias del idioma (diéresis, tildes, signos especiales).",
            "en": "Basic Latin alphabet. Extend the section with the language's "
                  "own letters (umlauts, accents, special signs).",
        },
        "sections": [
            {
                "title": {"es": "Alfabeto", "en": "Alphabet"},
                "columns": [
                    {"key": "char", "label": {"es": "Signo", "en": "Glyph"}},
                    {"key": "translit", "label": {"es": "Letra", "en": "Letter"}},
                ],
                "items": [{"char": c, "translit": c} for c in string.ascii_lowercase],
            }
        ],
    }


def langs_entry(code: str, name: str, flag: str, rtl: bool) -> str:
    return (f'  {code}: {{ name: {json.dumps(name, ensure_ascii=False)}, '
            f'flag: {json.dumps(flag, ensure_ascii=False)}, '
            f'rtl: {"true" if rtl else "false"} }},\n')


def patch_langs_js(path: Path, code: str, name: str, flag: str, rtl: bool,
                   apply: bool) -> str:
    text = path.read_text(encoding="utf-8")
    if re.search(rf"(?m)^\s*{re.escape(code)}\s*:", text):
        return f"js/langs.js: '{code}' ya presente (sin cambios)"
    entry = langs_entry(code, name, flag, rtl)
    m = re.search(r"(export const LANGS = \{.*?\n)\};\n", text, re.S)
    if not m:
        raise RuntimeError("no encontrado el objeto LANGS en js/langs.js")
    if not apply:
        return f"js/langs.js: + línea {entry.strip()}"
    path.write_text(text[:m.end(1)] + entry + text[m.end(1):],
                    encoding="utf-8", newline="\n")
    return f"js/langs.js: entrada '{code}' añadida"


def scaffold(repo_dir, code: str, name: str, script: str = LATIN,
             direction: str = "ltr", flag: str = "🌐",
             title_es: str | None = None, title_en: str | None = None,
             apply: bool = False) -> int:
    repo = Path(repo_dir)
    if not CODE_RE.match(code):
        print(f"ERROR: código inválido '{code}' (usa 2–3 letras minúsculas)")
        return 1
    script = (script or LATIN).lower()
    direction = (direction or "ltr").lower()
    title_es = title_es or f"{name}: el alfabeto"
    title_en = title_en or f"{name}: the alphabet"

    lang_dir = repo / "corpus" / "languages" / code
    terms_path = lang_dir / "terms.jsonl"
    lessons_dir = lang_dir / "lessons"
    alpha_path = repo / "corpus" / "alphabets" / f"{code}.json"
    langs_js = repo / "js" / "langs.js"

    actions = []
    actions.append(f"{(terms_path.relative_to(repo)).as_posix()}: crear si falta")
    actions.append(f"{(lessons_dir.relative_to(repo)).as_posix()}/: crear carpeta")
    if script == LATIN:
        actions.append(f"{(alpha_path.relative_to(repo)).as_posix()}: generar A–Z")
    else:
        actions.append(f"{(alpha_path.relative_to(repo)).as_posix()}: PENDIENTE "
                       "(rellenar a mano con la plantilla de abajo)")
    actions.append(patch_langs_js(langs_js, code, name, flag,
                                  direction == "rtl", apply=False))

    print("plan de alta del idioma "
          f"'{code}' ({name}, script={script}, {direction}, flag={flag})")
    for a in actions:
        print("  -", a)

    if not apply:
        print("\n(dry-run) añade --apply para escribir lo que puede automatizarse.")
        _print_next_steps(code, script, alpha_path, repo)
        return 0

    lang_dir.mkdir(parents=True, exist_ok=True)
    lessons_dir.mkdir(parents=True, exist_ok=True)
    if not terms_path.exists():
        terms_path.write_text("", encoding="utf-8", newline="\n")
    if script == LATIN and not alpha_path.exists():
        common.write_json(alpha_path, latin_alphabet(code, title_es, title_en))
    print("\nescrito:")
    print("  -", patch_langs_js(langs_js, code, name, flag,
                                direction == "rtl", apply=True))
    if script != LATIN and not alpha_path.exists():
        print(f"  - {alpha_path.relative_to(repo)} pendiente: copia la plantilla "
              "impresa abajo.")
        print("\nplantilla de alfabeto (corpus/alphabets/"
              f"{code}.json):\n{_render_template(code, script, direction)}")
    _print_next_steps(code, script, alpha_path, repo)
    return 0


def _render_template(code, script, direction) -> str:
    obj = json.loads(json.dumps(NON_LATIN_TEMPLATE))
    obj["lang"] = code
    obj["script"] = script
    obj["direction"] = direction
    return json.dumps(obj, ensure_ascii=False, indent=2)


def _print_next_steps(code, script, alpha_path, repo) -> None:
    alpha_rel = alpha_path.relative_to(repo).as_posix()
    print("\nsiguientes pasos:")
    print(f"  1. rellena los términos del corpus (traducción por lotes):")
    print(f"       python -m tools.translate_seed . {code} --engine argo")
    if script != LATIN:
        print(f"  2. completa el alfabeto {alpha_rel} (script {script}).")
        print(f"  3. recalcula la transliteración (se lee el script del alfabeto):")
    else:
        print(f"  2. recalcula la transliteración (no aplica en latino):")
    print(f"       python -m tools.translit . --apply")
    print(f"  4. genera las lecciones y compila el dataset:")
    print(f"       python -m tools.build_lessons .   # regenera las lecciones (todos los idiomas)")
    print(f"       python -m tools.check_all .")
    print(f"  5. tests: python -m pytest tests -q  ·  "
          f"(en js/tests) node --test")
    print(f"  6. actualiza el recuento en js/tests/langs.test.js si cambia.")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("repo", nargs="?", default=".")
    parser.add_argument("--code", required=True, help="código ISO de 2–3 letras (p. ej. ru)")
    parser.add_argument("--name", required=True, help="nombre endónimo (p. ej. Русский)")
    parser.add_argument("--script", default=LATIN,
                        help="latin|devanagari|arabic|japanese|han|cyrillic|greek")
    parser.add_argument("--direction", default="ltr", choices=("ltr", "rtl"))
    parser.add_argument("--flag", default="🌐", help="emoji de bandera/idioma")
    parser.add_argument("--title-es", default=None)
    parser.add_argument("--title-en", default=None)
    parser.add_argument("--apply", action="store_true",
                        help="escribe el andamiaje (por defecto sólo planifica)")
    args = parser.parse_args(argv)
    return scaffold(args.repo, args.code, args.name, script=args.script,
                    direction=args.direction, flag=args.flag,
                    title_es=args.title_es, title_en=args.title_en, apply=args.apply)


if __name__ == "__main__":
    sys.exit(main())
