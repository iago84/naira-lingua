#!/usr/bin/env python3
"""Agente de estimación de niveles CEFR basado en reglas lingüísticas.

Analiza cada lección y estima el nivel CEFR (A1-C2) basado en:
- Longitud promedio de palabras en el idioma objetivo
- Palabras por frase en el idioma objetivo
- Conectores y discursores por nivel CEFR
- Escritura no latina (factor informativo)

Solo analiza texto en el idioma objetivo (diálogo y columna objetivo de tablas),
no traducciones al inglés ni instrucciones fijas de ejercicios.
"""
from __future__ import annotations

import json
import re
import unicodedata
from pathlib import Path
from typing import Any

UI_LANGUAGES = ("de", "en", "es", "fr", "gl", "hi", "it", "ja", "pt", "ru", "sw", "ur", "zh")

# Escrituras que presentan dificultad adicional para hispanohablantes
NON_LATIN_SCRIPTS = {"ja", "zh", "hi", "ur", "ru"}

# Conectores por nivel CEFR (aproximación para lenguas romances y similares)
CONNECTORS_A1 = {"y", "o", "pero", "porque", "entonces", "ahora", "aquí", "allí"}
CONNECTORS_A2 = {
    "aunque", "si", "cuando", "después", "antes", "mientras", "también", "tampoco",
    "aunque", "pero", "sin embargo", "por lo tanto", "además", "sin embargo"
}
CONNECTORS_B1 = {
    "no obstante", "por supuesto", "en cambio", "por otro lado", "a pesar de",
    "debido a", "gracias a", "en lugar de", "aunque", "mientras que", "según"
}
CONNECTORS_B2 = {
    "no obstante", "sin embargo", "por consiguiente", "en consecuencia",
    "dado que", "puesto que", "aunque", "incluso si", "salvo que", "a condición de"
}
CONNECTORS_C1 = {
    "es decir", "o sea", "en otras palabras", "concretamente", "precisamente",
    "específicamente", "particularmente", "notablemente", "curiosamente"
}
CONNECTORS_C2 = {
    "en síntesis", "en resumen", "en conclusión", "por último", "en definitiva",
    "a fin de cuentas", "en última instancia", "más allá de"
}

# Palabras de función comunes (artículos, preposiciones, pronombres)
FUNCTION_WORDS = {
    "es": {"el", "la", "los", "las", "un", "una", "unos", "unas", "y", "o", "pero",
           "en", "de", "a", "por", "para", "con", "sin", "sobre", "entre", "hasta",
           "desde", "que", "quien", "cual", "cuales", "cuyo", "cuya", "cuyos", "cuyas",
           "se", "me", "te", "nos", "os", "les", "lo", "la", "los", "las"},
    "en": {"the", "a", "an", "and", "or", "but", "in", "of", "to", "for", "with",
           "without", "on", "at", "by", "from", "as", "is", "are", "was", "were",
           "be", "been", "being", "have", "has", "had", "do", "does", "did",
           "will", "would", "could", "should", "may", "might", "can", "must",
           "i", "you", "he", "she", "it", "we", "they", "me", "him", "her", "us", "them"},
    "fr": {"le", "la", "les", "un", "une", "des", "et", "ou", "mais", "parce",
           "en", "de", "à", "pour", "avec", "sans", "sur", "sous", "chez",
           "que", "qui", "quel", "quelle", "quels", "quelles", "je", "tu",
           "il", "elle", "nous", "vous", "ils", "elles", "me", "te", "se", "nous", "vous"},
    "de": {"der", "die", "das", "ein", "eine", "und", "oder", "aber", "weil",
           "in", "von", "zu", "für", "mit", "ohne", "auf", "unter", "zwischen",
           "bis", "seit", "dass", "wer", "welcher", "welche", "welches", "ich",
           "du", "er", "sie", "wir", "ihr", "sie", "mich", "dich", "uns", "euch", "sie"},
    "it": {"il", "la", "le", "gli", "i", "un", "una", "uno", "e", "o", "ma",
           "perché", "in", "di", "a", "per", "con", "senza", "su", "tra",
           "fra", "fino", "da", "che", "chi", "quale", "quali", "io", "tu",
           "lui", "lei", "noi", "voi", "loro", "mi", "ti", "si", "ci", "vi", "li", "le"},
    "pt": {"o", "a", "os", "as", "um", "uma", "uns", "umas", "e", "ou", "mas",
           "porque", "em", "de", "a", "para", "com", "sem", "sobre", "entre",
           "até", "desde", "que", "quem", "qual", "quais", "cujo", "cuja", "cujos", "cujas",
           "eu", "tu", "ele", "ela", "nós", "vós", "eles", "elas", "me", "te", "se", "nos", "vos", "os", "as"},
    "ru": {"и", "или", "но", "потому", "в", "на", "с", "без", "по", "для",
           "из", "от", "до", "перед", "после", "что", "кто", "какой", "какая",
           "какое", "какие", "я", "ты", "он", "она", "мы", "вы", "они", "меня", "тебя", "себя"},
    "ja": {},
    "zh": {},
    "hi": {},
    "ur": {},
    "sw": {},
    "wo": {},
    "zu": {},
    "ha": {},
    "ny": {},
}


def strip_accents(text: str) -> str:
    """Elimina acentos para comparación."""
    return "".join(c for c in unicodedata.normalize("NFD", text) if unicodedata.category(c) != "Mn")


def tokenize_words(text: str, lang: str) -> list[str]:
    """Tokeniza texto en palabras."""
    if lang in {"ja", "zh"}:
        return [c for c in text if c.strip() and unicodedata.category(c)[0] != "P"]
    text = re.sub(r"[^\w\s\u00C0-\u024F\u1E00-\u1EFF\u0590-\u05FF\u0600-\u06FF\u0900-\u097F\u0E00-\u0E7F\u4E00-\u9FFF\u3040-\u30FF\uAC00-\uD7AF]", " ", text)
    return [w for w in text.split() if w]


def count_connectors(text: str, lang: str) -> dict[str, int]:
    """Cuenta conectores por nivel CEFR."""
    text_lower = strip_accents(text.lower())
    words = set(text_lower.split())
    counts = {}
    for level, connectors in [
        ("A1", CONNECTORS_A1), ("A2", CONNECTORS_A2), ("B1", CONNECTORS_B1),
        ("B2", CONNECTORS_B2), ("C1", CONNECTORS_C1), ("C2", CONNECTORS_C2),
    ]:
        count = sum(1 for c in connectors if c in words or c in text_lower)
        counts[level] = count
    return counts


def estimate_level(
    dialogue: list[dict],
    tables: list[dict],
    lang: str,
) -> dict[str, Any]:
    """Estima el nivel CEFR de una lección.

    Solo analiza texto en el idioma objetivo (diálogo + columna objetivo de tablas).
    """
    all_text_parts = []

    # 1. Diálogo: solo la columna del idioma objetivo
    for line in dialogue or []:
        target = line.get(lang) or line.get("es") or ""
        if target:
            all_text_parts.append(target)

    # 2. Tablas: solo la columna del idioma objetivo
    for table in tables or []:
        cols = table.get("columns", [])
        lang_col = None
        for i, c in enumerate(cols):
            if c == lang:
                lang_col = i
                break
        if lang_col is None:
            lang_col = 0
        for row in table.get("rows", []):
            if isinstance(row, list) and len(row) > lang_col:
                cell = row[lang_col]
                if isinstance(cell, str):
                    all_text_parts.append(cell)

    all_text = " ".join(all_text_parts)
    if not all_text.strip():
        return {"level": "A1", "confidence": 0.0, "factors": ["sin texto en idioma objetivo"]}

    words = tokenize_words(all_text, lang)
    if not words:
        return {"level": "A1", "confidence": 0.0, "factors": ["sin palabras"]}

    total_chars = sum(len(w) for w in words)
    avg_word_len = total_chars / len(words)
    # Contar oraciones: cada línea de diálogo es una oración, más las filas de tabla
    num_dialogue_lines = len([l for l in (dialogue or []) if l.get(lang) or l.get("es")])
    num_table_rows = sum(1 for t in (tables or []) for r in (t.get("rows") or []) if isinstance(r, list) and len(r) > 0)
    num_sentences = max(1, num_dialogue_lines + num_table_rows)
    avg_sentence_len = len(words) / num_sentences

    connector_counts = count_connectors(all_text, lang)

    func_words = FUNCTION_WORDS.get(lang, set())
    func_word_count = sum(1 for w in words if strip_accents(w.lower()) in func_words)
    func_ratio = func_word_count / len(words) if words else 0

    non_latin = lang in NON_LATIN_SCRIPTS

    score = 0
    factors = []

    # 1. Longitud promedio de palabras
    if avg_word_len > 8:
        score += 4
        factors.append("palabras muy largas")
    elif avg_word_len > 6.5:
        score += 3
        factors.append("palabras largas")
    elif avg_word_len > 5.5:
        score += 2
        factors.append("palabras medianas-largas")
    elif avg_word_len > 4.8:
        score += 1
        factors.append("palabras medianas")

    # 2. Palabras por frase
    if avg_sentence_len > 20:
        score += 4
        factors.append("frases muy largas y complejas")
    elif avg_sentence_len > 15:
        score += 3
        factors.append("frases largas")
    elif avg_sentence_len > 11:
        score += 2
        factors.append("frases medianas")
    elif avg_sentence_len > 7:
        score += 1
        factors.append("frases cortas")

    # 3. Conectores avanzados (B2+)
    b2_plus = connector_counts.get("B2", 0) + connector_counts.get("C1", 0) + connector_counts.get("C2", 0)
    if b2_plus >= 5:
        score += 4
        factors.append("conectores avanzados frecuentes")
    elif b2_plus >= 3:
        score += 3
        factors.append("conectores avanzados")
    elif b2_plus >= 1:
        score += 2
        factors.append("algunos conectores avanzados")
    elif connector_counts.get("B1", 0) >= 3:
        score += 1
        factors.append("conectores intermedios")

    # 4. Ratio de palabras de función
    if func_ratio < 0.30:
        score += 2
        factors.append("muy alto contenido léxico")
    elif func_ratio < 0.40:
        score += 1
        factors.append("alto contenido léxico")

    # 5. Escritura no latina (dificultad adicional para hispanohablantes)
    if non_latin:
        score += 1
        factors.append("escritura no latina")

    # --- Mapeo de puntuación a nivel CEFR ---
    if score <= 3:
        level = "A1"
    elif score <= 7:
        level = "A2"
    elif score <= 11:
        level = "B1"
    elif score <= 13:
        level = "B2"
    elif score <= 16:
        level = "C1"
    else:
        level = "C2"

    word_count = len(words)
    if word_count < 20:
        confidence = 0.3
    elif word_count < 50:
        confidence = 0.5
    elif word_count < 100:
        confidence = 0.7
    else:
        confidence = 0.85

    return {
        "level": level,
        "confidence": confidence,
        "score": score,
        "factors": factors,
        "stats": {
            "avg_word_len": round(avg_word_len, 2),
            "avg_sentence_len": round(avg_sentence_len, 2),
            "word_count": word_count,
            "connectors": connector_counts,
            "non_latin_script": non_latin,
        },
    }


def process_lesson(lesson: dict, lang: str) -> dict:
    result = estimate_level(
        lesson.get("dialogue", []),
        lesson.get("tables", []),
        lang,
    )
    result["lesson_id"] = lesson.get("id", "unknown")
    result["unit"] = lesson.get("unit", 0)
    result["current_level"] = lesson.get("level", "MISSING")
    result["current_review"] = lesson.get("level_review", "MISSING")
    result["lang"] = lang
    return result


def main():
    root = Path("corpus/languages")
    results = []

    for lang_dir in sorted(root.iterdir()):
        if not lang_dir.is_dir():
            continue
        lang = lang_dir.name
        lesson_dir = lang_dir / "lessons"
        if not lesson_dir.exists():
            continue
        for path in sorted(lesson_dir.glob("*.json")):
            lesson = json.loads(path.read_text(encoding="utf-8"))
            result = process_lesson(lesson, lang)
            results.append(result)

    print("=" * 80)
    print("ESTIMACIÓN CEFR - RESULTADOS")
    print("=" * 80)

    from collections import Counter, defaultdict
    by_lang = defaultdict(list)
    for r in results:
        by_lang[r["lang"]].append(r)

    total_diff = 0
    for lang in sorted(by_lang):
        lang_results = by_lang[lang]
        levels = Counter(r["level"] for r in lang_results)
        current_levels = Counter(r["current_level"] for r in lang_results)
        mismatches = sum(1 for r in lang_results if r["level"] != r["current_level"])
        total_diff += mismatches
        print(f"\n{lang.upper()} ({len(lang_results)} lecciones):")
        print(f"  Estimados: {dict(sorted(levels.items()))}")
        print(f"  Actuales:  {dict(sorted(current_levels.items()))}")
        print(f"  Diferencias: {mismatches}/{len(lang_results)}")

    print("\n" + "=" * 80)
    print(f"TOTAL DIFERENCIAS: {total_diff}/{len(results)}")
    print("=" * 80)

    # Guardar reporte JSON
    report_path = Path("reports/cefr_estimation.json")
    report_path.parent.mkdir(exist_ok=True)
    report_path.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nReporte guardado en: {report_path}")

    # Mostrar diferencias significativas (solo las primeras 30)
    print("\nLECCIONES CON DIFERENCIA NIVEL ESTIMADO vs ACTUAL (primeras 30):")
    count = 0
    for r in sorted(results, key=lambda x: x["lesson_id"]):
        if r["level"] != r["current_level"]:
            count += 1
            if count <= 30:
                print(f"  {r['lesson_id']}: actual={r['current_level']}, estimado={r['level']}, "
                      f"confianza={r['confidence']:.2f}, factores={', '.join(r['factors'])}")
    if count > 30:
        print(f"  ... y {count - 30} más")


if __name__ == "__main__":
    main()
