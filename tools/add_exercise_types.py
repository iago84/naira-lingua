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


def add_exercises_to_lesson(lesson):
    exercises = lesson.get("exercises") or []
    existing_types = {g.get("type", "choice") for g in exercises if isinstance(g, dict)}
    if existing_types - {"choice"}:
        return False, "ya tiene tipos variados"

    dialogue = lesson.get("dialogue") or []
    tables = lesson.get("tables") or []
    concepts = lesson.get("concepts") or []
    lang = lesson.get("lang", "es")

    new_exercises = list(exercises)

    if dialogue:
        items = []
        seen_answers = set()
        for line in dialogue:
            target = line.get(lang) or line.get("es") or ""
            answer = localize_text(line.get("en", ""), lang)
            if not target or answer in seen_answers:
                continue
            seen_answers.add(answer)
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
        if items:
            new_exercises.append({
                "title": {
                    "es": "Escucha y elige el significado",
                    "en": "Listen and choose the meaning",
                },
                "type": "listening",
                "items": items,
            })

    first_concept = concepts[0] if concepts else ""
    if tables:
        rows = tables[0].get("rows", [])
        if len(rows) >= 2:
            cols = tables[0].get("columns", [])
            lang_col_idx = None
            for i, c in enumerate(cols):
                if c == lang:
                    lang_col_idx = i
                    break
            if lang_col_idx is None:
                lang_col_idx = 0
            other_col_idx = 1 if lang_col_idx == 0 else 0
            pairs = []
            seen_left = set()
            for row in rows:
                if len(row) > max(lang_col_idx, other_col_idx):
                    left, right = row[lang_col_idx], row[other_col_idx]
                    if left and right and left != right and left not in seen_left:
                        seen_left.add(left)
                        pairs.append({"left": left, "right": right})
                if len(pairs) >= 3:
                    break
            if len(pairs) >= 2:
                new_exercises.append({
                    "title": {
                        "es": "Relaciona las expresiones",
                        "en": "Match the expressions",
                    },
                    "type": "matching",
                    "items": [{"concept": first_concept, "pairs": pairs}],
                })

    if dialogue:
        first = dialogue[0]
        target = first.get(lang) or first.get("es") or ""
        tokens = dedup_preserve_order(tokenize(target, lang))
        if len(tokens) >= 2:
            new_exercises.append({
                "title": {
                    "es": "Ordena las palabras",
                    "en": "Order the words",
                },
                "type": "ordering",
                "items": [{
                    "concept": first.get("concept", ""),
                    "tokens": tokens,
                    "answer": tokens,
                    "order": tokens,
                }],
            })

    lesson["exercises"] = new_exercises
    return True, f"añadidos {len(new_exercises) - len(exercises)} ejercicios"


def main():
    root = Path("corpus/languages")
    modified = 0
    skipped = 0
    skip_keys = {("ja", "u20-l1.json"), ("zh", "u20-l1.json")}
    for lang_dir in sorted(root.iterdir()):
        if not lang_dir.is_dir():
            continue
        lesson_dir = lang_dir / "lessons"
        if not lesson_dir.exists():
            continue
        for path in sorted(lesson_dir.glob("*.json")):
            if (lang_dir.name, path.name) in skip_keys:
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
                print(f"MODIFICADO: {path.relative_to(Path('.'))} — {reason}")
            else:
                skipped += 1
    print(f"\nResumen: {modified} lecciones modificadas, {skipped} saltadas")


if __name__ == "__main__":
    main()
