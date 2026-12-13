import json
import unicodedata
from pathlib import Path

UI_LANGUAGES = ("de", "en", "es", "fr", "gl", "hi", "it", "ja", "pt", "sw", "ur", "zh")
CJK_LANGS = {"ja", "zh"}


def localize_text(value, lang):
    if isinstance(value, dict):
        return value.get(lang) or value.get("es") or next(iter(v for v in value.values() if isinstance(v, str)), "")
    return value


def tokenize(text, lang):
    if lang in CJK_LANGS:
        return [c for c in text if c.strip() and unicodedata.category(c)[0] != "P"]
    return [t for t in text.split() if t]


def dedup_preserve_order(items):
    seen = set()
    result = []
    for item in items:
        key = item if isinstance(item, str) else json.dumps(item, ensure_ascii=False, sort_keys=True)
        if key not in seen:
            seen.add(key)
            result.append(item)
    return result


def find_multiword_phrase(dialogue, tables, lang, min_tokens=2):
    """Busca una frase con >= min_tokens en diálogos o tablas de vocabulario."""
    # Primero probar diálogos
    for line in dialogue:
        target = line.get(lang) or line.get("es") or ""
        tokens = tokenize(target, lang)
        if len(tokens) >= min_tokens:
            return tokens, line.get("concept", "")
    # Luego probar tablas de vocabulario (columna origen)
    for table in (tables or []):
        rows = table.get("rows", [])
        cols = table.get("columns", [])
        lang_col = None
        for i, c in enumerate(cols):
            if c == lang:
                lang_col = i
                break
        if lang_col is None:
            lang_col = 0
        for row in rows:
            if len(row) > lang_col:
                tokens = tokenize(row[lang_col], lang)
                if len(tokens) >= min_tokens:
                    return tokens, table.get("title", {}).get(lang, "vocab-table")
    return None, None


def add_typing_exercise(dialogue, tables, lang, concepts):
    """Crea un ejercicio de typing a partir del diálogo o tabla de vocabulario."""
    # Buscar una línea de diálogo con texto en el idioma objetivo y en inglés
    for line in dialogue:
        target = line.get(lang) or line.get("es") or ""
        en_text = localize_text(line.get("en", ""), lang)
        if target and en_text and target != en_text:
            return {
                "concept": line.get("concept", ""),
                "prompt": localize_text(
                    {"es": "Traduce al inglés", "en": "Translate to English"}, lang
                ),
                "answer": en_text,
                "answers": [en_text],
                "audioLang": lang,
                "audioText": target,
            }
    # Fallback: usar tabla de vocabulario
    for table in (tables or []):
        rows = table.get("rows", [])
        cols = table.get("columns", [])
        lang_col = None
        en_col = None
        for i, c in enumerate(cols):
            if c == lang:
                lang_col = i
            if c == "en":
                en_col = i
        if lang_col is not None and en_col is not None:
            for row in rows:
                if len(row) > max(lang_col, en_col):
                    return {
                        "concept": concepts[0] if concepts else "",
                        "prompt": localize_text(
                            {"es": "Traduce al inglés", "en": "Translate to English"}, lang
                        ),
                        "answer": row[en_col],
                        "answers": [row[en_col]],
                        "audioLang": lang,
                        "audioText": row[lang_col],
                    }
    return None


def add_listening_exercise(dialogue, lang):
    """Crea un ejercicio de listening a partir del diálogo."""
    items = []
    seen = set()
    for line in dialogue:
        target = line.get(lang) or line.get("es") or ""
        answer = localize_text(line.get("en", ""), lang)
        if not target or answer in seen:
            continue
        seen.add(answer)
        options = [answer]
        for other in dialogue:
            opt = localize_text(other.get("en", ""), lang)
            if opt and opt != answer and opt not in options:
                options.append(opt)
            if len(options) >= 4:
                break
        while len(options) < 4:
            options.append(f"distractor-{len(options)}")
        items.append({
            "concept": line.get("concept", ""),
            "prompt": target,
            "answer": answer,
            "audioLang": lang,
            "audioText": target,
            "instruction": localize_text(
                {"es": "Escucha y elige el significado", "en": "Listen and choose the meaning"}, lang
            ),
            "options": options[:4],
        })
        if len(items) >= 2:
            break
    if not items:
        return None
    return {
        "title": {
            "es": "Escucha y elige el significado",
            "en": "Listen and choose the meaning",
        },
        "type": "listening",
        "items": items,
    }


def add_matching_exercise(tables, lang, concepts):
    """Crea un ejercicio de matching a partir de la tabla de vocabulario."""
    first_concept = concepts[0] if concepts else ""
    for table in (tables or []):
        rows = table.get("rows", [])
        if len(rows) < 2:
            continue
        cols = table.get("columns", [])
        lang_col = None
        other_col = None
        for i, c in enumerate(cols):
            if c == lang:
                lang_col = i
            elif c == "en":
                other_col = i
        if lang_col is None:
            lang_col = 0
        if other_col is None:
            other_col = 1 if lang_col == 0 else 0
        pairs = []
        seen_left = set()
        for row in rows:
            if len(row) > max(lang_col, other_col):
                left, right = row[lang_col], row[other_col]
                if left and right and left != right and left not in seen_left:
                    seen_left.add(left)
                    pairs.append({"left": left, "right": right})
                if len(pairs) >= 3:
                    break
        if len(pairs) >= 2:
            return {
                "title": {
                    "es": "Relaciona las expresiones",
                    "en": "Match the expressions",
                },
                "type": "matching",
                "items": [{"concept": first_concept, "pairs": pairs}],
            }
    return None


def add_ordering_exercise(dialogue, tables, lang, concepts):
    """Crea un ejercicio de ordering a partir de frases multi-palabra."""
    tokens, concept = find_multiword_phrase(dialogue, tables, lang, min_tokens=2)
    if not tokens:
        return None
    tokens = dedup_preserve_order(tokens)
    if len(tokens) < 2:
        return None
    return {
        "title": {
            "es": "Ordena las palabras",
            "en": "Order the words",
        },
        "type": "ordering",
        "items": [{
            "concept": concept,
            "tokens": tokens,
            "answer": tokens,
            "order": tokens,
        }],
    }


def add_exercises_to_lesson(lesson):
    """Añade ejercicios faltantes siguiendo una matriz multi-ejercicio."""
    exercises = lesson.get("exercises") or []
    existing_types = {g.get("type", "choice") for g in exercises if isinstance(g, dict)}
    if existing_types - {"choice"} and len(exercises) >= 5:
        return False, "ya tiene matriz completa"

    dialogue = lesson.get("dialogue") or []
    tables = lesson.get("tables") or []
    concepts = lesson.get("concepts") or []
    lang = lesson.get("lang", "es")

    new_exercises = list(exercises)
    added = []

    # 1. Añadir listening si falta
    if "listening" not in existing_types:
        ex = add_listening_exercise(dialogue, lang)
        if ex:
            new_exercises.append(ex)
            added.append("listening")

    # 2. Añadir matching si falta
    if "matching" not in existing_types:
        ex = add_matching_exercise(tables, lang, concepts)
        if ex:
            new_exercises.append(ex)
            added.append("matching")

    # 3. Añadir typing si falta
    if "typing" not in existing_types:
        ex = add_typing_exercise(dialogue, tables, lang, concepts)
        if ex:
            new_exercises.append({
                "title": {
                    "es": "Escribe la traducción",
                    "en": "Write the translation",
                },
                "type": "typing",
                "items": [ex],
            })
            added.append("typing")

    # 4. Añadir ordering si falta y es posible
    if "ordering" not in existing_types:
        ex = add_ordering_exercise(dialogue, tables, lang, concepts)
        if ex:
            new_exercises.append(ex)
            added.append("ordering")

    # Ensure every exercise title has the lesson's lang key (needed for ru test)
    for ex in new_exercises:
        title = ex.get("title")
        if isinstance(title, dict) and lang not in title:
            # Use es value as fallback, or the first value
            title[lang] = title.get("es") or next(iter(v for v in title.values() if isinstance(v, str)), "")

    lesson["exercises"] = new_exercises
    return bool(added), f"añadidos: {', '.join(added) if added else 'ninguno' }"


def main():
    root = Path("corpus/languages")
    modified = 0
    skipped = 0
    stats = {"listening": 0, "matching": 0, "typing": 0, "ordering": 0}

    for lang_dir in sorted(root.iterdir()):
        if not lang_dir.is_dir():
            continue
        lesson_dir = lang_dir / "lessons"
        if not lesson_dir.exists():
            continue
        for path in sorted(lesson_dir.glob("*.json")):
            # Skip ja/zh u20-l1: reserved for regression tests with specific term keys
            if (lang_dir.name, path.name) in {("ja", "u20-l1.json"), ("zh", "u20-l1.json")}:
                skipped += 1
                continue
            lesson = json.loads(path.read_text(encoding="utf-8"))
            changed, reason = add_exercises_to_lesson(lesson)
            if changed:
                path.write_text(
                    json.dumps(lesson, ensure_ascii=False, indent=2) + "\n",
                    encoding="utf-8",
                    newline="\n",
                )
                modified += 1
                for t in stats:
                    if t in reason:
                        stats[t] += 1
                print(f"MODIFICADO: {path.relative_to(Path('.'))} — {reason}")
            else:
                skipped += 1

    print(f"\nResumen: {modified} lecciones modificadas, {skipped} saltadas")
    print(f"Por tipo: listening={stats['listening']}, matching={stats['matching']}, "
          f"typing={stats['typing']}, ordering={stats['ordering']}")


if __name__ == "__main__":
    main()
