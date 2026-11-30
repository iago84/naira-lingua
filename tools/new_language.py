"""Create a safe, declarative NAIRA-LINGUA Language Pack scaffold.

Dry-run is the default. Apply is preflighted: existing content is never
silently overwritten, and exact matches are treated as idempotent.
"""
from __future__ import annotations

import argparse
import json
import re
import string
import sys
from pathlib import Path

from . import language_registry

CODE_RE = re.compile(r"^[a-z]{2,3}$")
SUPPORTED_MODES = {"none", "manual", "provider"}
PROVIDER_SCRIPTS = language_registry.PROVIDER_SCRIPTS


def build_descriptor(*, code: str, name: str, name_en: str, locale: str,
                     script: str, direction: str, flag: str,
                     transliteration_mode: str, provider: str | None,
                     status: str, notes: str | None = None) -> dict:
    descriptor = {
        "schema_version": 1,
        "code": code,
        "name": name,
        "name_en": name_en,
        "flag": flag,
        "locale": locale,
        "script": script,
        "direction": direction,
        "transliteration": {"mode": transliteration_mode},
        "status": status,
    }
    if transliteration_mode == "provider":
        descriptor["transliteration"]["provider"] = provider
    if notes:
        descriptor["notes"] = notes
    return descriptor


def alphabet_scaffold(code: str, name: str, name_en: str,
                      script: str, direction: str) -> dict:
    """Return a metadata-only alphabet for non-Latin scripts.

    No glyphs, readings or orthographic inventory are fabricated.
    """
    return {
        "lang": code,
        "script": script,
        "direction": direction,
        "title": {"es": f"Escritura de {name}", "en": f"{name_en} writing system"},
        "intro": {
            "es": "Plantilla inicial. Completa este inventario con fuentes lingüísticas fiables; no se han inventado signos ni lecturas.",
            "en": "Starter template. Complete this inventory from reliable linguistic sources; no glyphs or readings have been invented.",
        },
        "sections": [],
    }


def latin_alphabet(code: str, name: str, name_en: str) -> dict:
    return {
        "lang": code,
        "script": "latin",
        "direction": "ltr",
        "title": {"es": f"Alfabeto de {name}", "en": f"{name_en} alphabet"},
        "intro": {
            "es": "Inventario inicial A–Z. Revisa y amplía las letras, diacríticos y reglas ortográficas propias del idioma.",
            "en": "Initial A–Z inventory. Review and extend language-specific letters, diacritics and orthographic rules.",
        },
        "sections": [{
            "title": {"es": "Alfabeto latino básico", "en": "Basic Latin alphabet"},
            "columns": [
                {"key": "char", "label": {"es": "Signo", "en": "Glyph"}},
                {"key": "translit", "label": {"es": "Letra", "en": "Letter"}},
            ],
            "items": [{"char": char, "translit": char}
                      for char in string.ascii_lowercase],
        }],
    }


def _json_text(value: dict) -> str:
    return json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def _validate_request(descriptor: dict, alphabet: dict) -> list[str]:
    errors = language_registry.validate_descriptor(
        descriptor, descriptor.get("code", ""), alphabet
    )
    if descriptor.get("transliteration", {}).get("mode") == "provider":
        provider = descriptor["transliteration"].get("provider")
        expected = PROVIDER_SCRIPTS.get(provider)
        if expected != descriptor.get("script"):
            errors.append(
                f"el proveedor '{provider}' requiere script '{expected}', "
                f"no '{descriptor.get('script')}'"
            )
    return errors


def scaffold(repo_dir: str | Path, *, code: str, name: str, name_en: str,
             locale: str, script: str = "latin", direction: str = "ltr",
             flag: str = "🌐", transliteration_mode: str = "none",
             provider: str | None = None, status: str = "draft",
             notes: str | None = None, apply: bool = False) -> int:
    repo = Path(repo_dir)
    code, script = code.strip(), script.strip().lower()
    direction = direction.strip().lower()
    transliteration_mode = transliteration_mode.strip().lower()
    status = status.strip().lower()

    if not CODE_RE.fullmatch(code):
        print(f"ERROR: código inválido '{code}'; usa 2–3 letras minúsculas.")
        return 1
    if transliteration_mode not in SUPPORTED_MODES:
        print(f"ERROR: modo de transliteración no válido: {transliteration_mode}")
        return 1

    descriptor = build_descriptor(
        code=code, name=name.strip(), name_en=name_en.strip(),
        locale=locale.strip(), script=script, direction=direction, flag=flag,
        transliteration_mode=transliteration_mode, provider=provider,
        status=status, notes=notes,
    )
    alphabet = (latin_alphabet(code, name.strip(), name_en.strip())
                if script == "latin" and direction == "ltr"
                else alphabet_scaffold(code, name.strip(), name_en.strip(),
                                       script, direction))
    errors = _validate_request(descriptor, alphabet)
    if errors:
        for error in errors:
            print("ERROR:", error)
        return 1

    lang_dir = repo / "corpus" / "languages" / code
    alphabet_path = repo / "corpus" / "alphabets" / f"{code}.json"
    descriptor_path = lang_dir / "language.json"
    terms_path = lang_dir / "terms.jsonl"
    lessons_readme = lang_dir / "lessons" / "README.md"

    planned = {
        descriptor_path: _json_text(descriptor),
        alphabet_path: _json_text(alphabet),
        terms_path: "",
        lessons_readme: (
            f"# {name} ({code}) lessons\n\n"
            "This directory is intentionally empty until lesson content is "
            "authored and reviewed. Do not mark AI-assisted translations as "
            "linguistically verified.\n"
        ),
    }
    conflicts = []
    already = []
    missing = []
    for path, expected in planned.items():
        if path.exists():
            if path.is_file() and path.read_text(encoding="utf-8") == expected:
                already.append(path)
            else:
                conflicts.append(path)
        else:
            missing.append(path)

    print(f"Language Pack {code}: {name} / {name_en}")
    print(f"  locale={locale} | script={script} | direction={direction}")
    print(f"  transliteration={transliteration_mode}"
          + (f" ({provider})" if provider else "")
          + f" | status={status}")
    print("Plan:")
    for path in planned:
        state = "idéntico (sin cambios)" if path in already else (
            "CONFLICTO" if path in conflicts else "crear")
        print(f"  - {path.relative_to(repo).as_posix()}: {state}")
    if conflicts:
        print("ABORTADO: hay archivos existentes distintos. No se ha escrito nada.")
        return 1
    if not apply:
        print("\nDry-run: no se ha modificado el repositorio. Añade --apply para crear.")
        _print_checklist(code, script, transliteration_mode, provider)
        return 0

    # All conflicts are checked before the first write.
    for path in missing:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(planned[path], encoding="utf-8", newline="\n")
    print(f"\nAplicado: {len(missing)} archivo(s) creado(s), "
          f"{len(already)} coincidencia(s) conservada(s).")
    _print_checklist(code, script, transliteration_mode, provider)
    print("\nSiguiente comando: python -m tools.build .")
    return 0


def _print_checklist(code: str, script: str, mode: str,
                     provider: str | None) -> None:
    print("\nChecklist editorial y técnico:")
    print(f"  1. Completar corpus/languages/{code}/terms.jsonl con fuentes y licencias.")
    print(f"  2. Completar corpus/languages/{code}/lessons/; validar ejercicios y flashcards.")
    if script == "latin":
        print("  3. Revisar A–Z y añadir letras/diacríticos propios del idioma.")
    else:
        print(f"  3. Autorizar el inventario real de escritura '{script}' con fuentes fiables.")
    if mode == "manual":
        print("  4. Definir lecturas/transliteraciones manuales y sus reglas.")
    elif mode == "provider":
        print(f"  4. Verificar cobertura y resultados del proveedor local '{provider}'.")
    else:
        print("  4. Confirmar que no se requiere transliteración.")
    print("  5. Ejecutar: python -m tools.language_registry --check-generated .")
    print("  6. Regenerar registros/datasets: python -m tools.build .")
    print("  7. Ejecutar: python -m tools.check_all . && python -m pytest tests -q")
    print("  8. Revisar lingüísticamente antes de cambiar status a 'active'.")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", nargs="?", default=".")
    parser.add_argument("--code", required=True)
    parser.add_argument("--name", required=True, help="Nombre endónimo")
    parser.add_argument("--name-en", required=True, help="Nombre en inglés")
    parser.add_argument("--locale", required=True, help="Locale BCP-47, p. ej. ru-RU")
    parser.add_argument("--script", default="latin")
    parser.add_argument("--direction", choices=("ltr", "rtl"), default="ltr")
    parser.add_argument("--flag", default="🌐")
    parser.add_argument("--transliteration-mode", choices=sorted(SUPPORTED_MODES),
                        default="none")
    parser.add_argument("--provider", default=None)
    parser.add_argument("--status", choices=("draft", "active", "deprecated"),
                        default="draft")
    parser.add_argument("--notes", default=None)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args(argv)
    return scaffold(
        args.repo, code=args.code, name=args.name, name_en=args.name_en,
        locale=args.locale, script=args.script, direction=args.direction,
        flag=args.flag, transliteration_mode=args.transliteration_mode,
        provider=args.provider, status=args.status, notes=args.notes,
        apply=args.apply,
    )


if __name__ == "__main__":
    sys.exit(main())
